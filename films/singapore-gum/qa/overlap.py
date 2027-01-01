"""Overlap + pose QA for the Singapore Gum scene (run inside Blender via film.py --overlap).

Penetration test: every probe vertex of a character (body, outer layer, head, hair/cap, hands, shoes, limb tubes) is tested
against the closed set meshes (and other characters' body/head volumes): a vertex is INSIDE when the nearest surface
point's outward normal points away from it; depth = distance to that surface. Depth > 1 cm = FAIL, except intended
contacts: hands/thumbs and shoes up to 3 cm (resting/pressing on a surface), seated characters' body/legs on seats.
Pose test: an arm whose hand is >= 96% of the arm length from the shoulder is reported as a straight (stretched) arm.
"""
import bpy, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TOL, CONTACT_TOL = 0.01, 0.03


def _mesh_world(o, dg=None, evaluated=False):
    if evaluated:
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        mw = oe.matrix_world
        vs = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
        oe.to_mesh_clear(); return vs, polys
    mw = o.matrix_world
    return [mw @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]


class SetVol:
    def __init__(self, o):
        self.o = o; self.key = None; self.bvh = None; self.bb = None

    def update(self):
        k = tuple(round(x, 5) for row in self.o.matrix_world for x in row)
        if k == self.key: return
        vs, ps = _mesh_world(self.o)
        self.key = k
        if not ps: self.bvh = None; return
        self.bvh = BVHTree.FromPolygons(vs, ps, epsilon=0.0)
        a = np.array([tuple(v) for v in vs]); self.bb = (a.min(0), a.max(0))


def _probe_parts(bean):
    out = []
    for o in bean.root.children_recursive:
        n = o.name[len(bean.name):]
        if o.type == 'MESH' and any(n.startswith(p) for p in ('.body', '.outer', '.skull', '.hair', '.crown', '.hand', '.thumb', '.shoe', '.bun', '.long', '.curl', '.beanie')):
            out.append(o)
        elif o.type == 'CURVE' and any(n.startswith(p) for p in ('.arm', '.leg')):
            out.append(o)
    return out


def _group(name):
    if '.hand' in name or '.thumb' in name: return 'hand'
    if '.shoe' in name: return 'foot'
    if '.leg' in name: return 'leg'
    if '.arm' in name: return 'arm'
    return 'body'


def run(actors, set_colls, frames, out_path, seated=(), skip_set=lambda o: False, fps=30):
    """actors: {name: Bean}; frames: Blender frames to test; seated: actor names whose body/legs may rest on seats."""
    scene = bpy.context.scene
    vols = []
    for c in set_colls:
        for o in c.all_objects:
            if o.type == 'MESH' and o.data.polygons and not skip_set(o) and o.data.materials:
                vols.append(SetVol(o))
    probes = {n: _probe_parts(b) for n, b in actors.items()}
    fails, contacts, straight = {}, {}, {}
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        live = {}
        for n, b in actors.items():
            if b.root.matrix_world.translation.z < -50: continue
            pts = []
            for o in probes[n]:
                if o.hide_render: continue
                vs, _ = _mesh_world(o, dg, evaluated=(o.type == 'CURVE'))
                step = 1 if o.type == 'CURVE' or '.hand' in o.name or '.shoe' in o.name or '.thumb' in o.name else 3
                for v in vs[::step]: pts.append((v, _group(o.name), o.name))
            if not pts: continue
            arr = np.array([tuple(p[0]) for p in pts]); live[n] = (pts, arr, arr.min(0), arr.max(0))
            # straight arms
            for k in ('L', 'R'):
                d = (Vector(b.hands[k].location) - b.shoulder[k]).length / b.s['arm']
                if d >= 0.96: straight.setdefault((n, k), []).append(f)
        # character volumes (body + skull) for character-vs-character
        cvol = {}
        for n, b in actors.items():
            if n not in live: continue
            bv = []
            for o in probes[n]:
                nm = o.name[len(b.name):]
                if o.type == 'MESH' and (nm == '.body' or nm == '.skull'):
                    vs, ps = _mesh_world(o); bv.append((o.name, BVHTree.FromPolygons(vs, ps), np.array([tuple(v) for v in vs]).min(0), np.array([tuple(v) for v in vs]).max(0)))
            cvol[n] = bv
        for n, (pts, arr, lo, hi) in live.items():
            targets = []
            for sv in vols:
                if sv.o.hide_render: continue
                sv.update()
                if sv.bvh is None: continue
                if np.any(sv.bb[0] > hi + 0.02) or np.any(sv.bb[1] < lo - 0.02): continue
                targets.append((sv.o.name, sv.bvh, sv.bb[0], sv.bb[1], False))
            for m, bv in cvol.items():
                if m == n: continue
                for nm, bvh, blo, bhi in bv: targets.append((nm, bvh, blo, bhi, True))
            for tname, bvh, blo, bhi, is_char in targets:
                inside = np.all((arr >= blo - 1e-4) & (arr <= bhi + 1e-4), axis=1)
                for i in np.nonzero(inside)[0]:
                    v, grp, part = pts[i]
                    loc, nor, idx, dist = bvh.find_nearest(v)
                    if loc is None or dist <= TOL: continue
                    if (v - loc).dot(nor) >= 0: continue
                    allowed = CONTACT_TOL if (grp in ('hand', 'foot') and not is_char) or (n in seated and not is_char and grp in ('body', 'leg', 'foot')) else TOL
                    key = (n, grp, tname)
                    book = contacts if dist <= allowed else fails
                    e = book.setdefault(key, {'frames': set(), 'max': 0.0, 'part': part})
                    e['frames'].add(f); e['max'] = max(e['max'], dist)
    def runs(fr):
        fr = sorted(fr); out = []; s = p = None
        for x in fr:
            if s is None: s = p = x
            elif x - p <= 3: p = x
            else: out.append((s, p)); s = p = x
        if s is not None: out.append((s, p))
        return ', '.join(f'{a - 1}-{b - 1}' if a != b else f'{a - 1}' for a, b in out)
    lines = [f'Overlap check (film frames, sampled {len(frames)} frames; FAIL = penetration > {TOL * 100:.0f} cm; contacts <= {CONTACT_TOL * 100:.0f} cm allowed for hands/feet/seated)', '']
    lines.append(f'FAILURES: {len(fails)}')
    for (n, g, t), e in sorted(fails.items(), key=lambda kv: -kv[1]['max']):
        lines.append(f'  FAIL {n:10s} {g:5s} into {t:24s} max {e["max"] * 100:5.1f} cm  frames {runs(e["frames"])}')
    lines.append(''); lines.append(f'STRAIGHT ARMS (hand >= 96% of arm length): {len(straight)}')
    for (n, k), fr in sorted(straight.items()):
        lines.append(f'  ARM {n:10s} {k}  frames {runs(fr)}')
    lines.append(''); lines.append(f'intended contacts (within tolerance): {len(contacts)}')
    for (n, g, t), e in sorted(contacts.items()):
        lines.append(f'  ok   {n:10s} {g:5s} on {t:24s} max {e["max"] * 100:4.1f} cm')
    open(out_path, 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:60]))
    return len(fails), len(straight)
