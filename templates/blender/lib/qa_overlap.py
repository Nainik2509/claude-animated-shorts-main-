"""Shared character overlap / pose QA for Blender shots (promoted from the car-in-water / singapore-gum / ex-2am checks).

    from lib import qa_overlap as QO
    rep = QO.check({'Hero': hero, 'Friend': friend}, frames=range(1, 400, 3),
                   contacts=[(r'\\.(body|leg[LR]|shoe[LR])$', r'Chair|seat', 0.03),       # seated on the seat surface
                             (r'\\.(body|outer|skull|hair)', r'mattress|duvet|pillow', 0.03)])  # lying on the bed
    QO.write(rep, 'films/<film>/review/overlap.txt', title='room')     # rep['fail'] -> True on any FAIL

Method (robust on merged box meshes such as props.MeshBuilder output):
- Every visible set mesh is split into its loose parts (connected shells); each shell gets its own BVH tree.
  Shells are rebuilt only when the object's world matrix changes.
- Probe points: raw vertices of each bean's body/outer/skull/hair/cap/hands/thumbs/shoes plus the evaluated
  arm/leg tubes (ink hulls ignored). Props in hand are not probes.
- A probe is INSIDE a shell when a ray cast from it crosses the shell an odd number of times, checked along two
  directions that must agree (ray parity, not bounding boxes and not the nearest-face normal, which misfire
  inside merged/overlapping boxes). Depth = distance to the nearest surface of that shell.
- Character vs character: each probe against the other beans' body and skull shells.
- FAIL when depth > tol (default 1 cm). Intended contacts (hands/thumbs/shoes resting on any surface, plus the
  `contacts` list for seats, mattress, held objects) are allowed up to their tolerance and listed as contacts.
- Pose: an arm whose hand is >= 96% of the arm length from the shoulder is reported as STRAIGHT (owner: no
  ruler-straight arms). Straight arms are warnings, not failures.
Report lines are in FILM frames (Blender frame - 1).
"""
import bpy, re, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PROBE = ('.body', '.outer', '.skull', '.hair', '.crown', '.hand', '.thumb', '.shoe', '.bun', '.long', '.curl', '.beanie', '.brim')
LIMB = ('.arm', '.leg')
DIRS = (Vector((0.123, 0.311, 0.942)).normalized(), Vector((-0.71, 0.05, -0.70)).normalized())


def _components(vs, ps):
    """split polygons into connected shells -> list of (verts, polys) with local indices."""
    parent = list(range(len(vs)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for p in ps:
        r = find(p[0])
        for v in p[1:]:
            q = find(v)
            if q != r: parent[q] = r
    groups = {}
    for p in ps: groups.setdefault(find(p[0]), []).append(p)
    out = []
    for g in groups.values():
        idx = sorted({i for p in g for i in p}); m = {o: n for n, o in enumerate(idx)}
        out.append(([vs[i] for i in idx], [tuple(m[i] for i in p) for p in g]))
    return out


class Shell:
    def __init__(self, name, vs, ps):
        self.name = name; self.bvh = BVHTree.FromPolygons(vs, ps, epsilon=0.0)
        xs = [v.x for v in vs]; ys = [v.y for v in vs]; zs = [v.z for v in vs]
        self.lo = Vector((min(xs), min(ys), min(zs))); self.hi = Vector((max(xs), max(ys), max(zs)))

    def near(self, v, pad=0.0):
        return (self.lo.x - pad <= v.x <= self.hi.x + pad and self.lo.y - pad <= v.y <= self.hi.y + pad
                and self.lo.z - pad <= v.z <= self.hi.z + pad)

    def _parity(self, v, d):
        n = 0; o = v.copy()
        for _ in range(64):
            loc, nor, idx, dist = self.bvh.ray_cast(o, d)
            if loc is None: break
            n += 1; o = loc + d * 1e-5
        return n % 2 == 1

    def depth(self, v):
        """penetration depth (m) of point v, 0 if outside."""
        if not self.near(v): return 0.0
        if not (self._parity(v, DIRS[0]) and self._parity(v, DIRS[1])): return 0.0
        loc, nor, idx, dist = self.bvh.find_nearest(v)
        return dist or 0.0


def _world_mesh(o, dg=None, evaluated=False):
    if evaluated:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        r = ([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); oe.to_mesh_clear(); return r
    mw = o.matrix_world
    return [mw @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]


def _visible(o):
    while o is not None:
        if o.hide_render: return False
        o = o.parent
    return True


class SetObj:
    def __init__(self, o):
        self.o = o; self.key = None; self.shells = []

    def update(self):
        k = tuple(round(x, 5) for row in self.o.matrix_world for x in row)
        if k == self.key: return
        self.key = k
        vs, ps = _world_mesh(self.o)
        self.shells = [Shell(self.o.name, cv, cp) for cv, cp in _components(vs, ps) if len(cp) >= 4]


def _probes(b):
    out = []
    for o in b.root.children_recursive:
        if not o.name.startswith(b.name): continue
        n = o.name[len(b.name):]
        if o.type == 'MESH' and n.startswith(PROBE): out.append(o)
        elif o.type == 'CURVE' and n.startswith(LIMB): out.append(o)
    return out


def _group(n):
    for k, g in (('.hand', 'hand'), ('.thumb', 'hand'), ('.shoe', 'foot'), ('.leg', 'leg'), ('.arm', 'arm')):
        if k in n: return g
    return 'body'


def check(beans, frames, contacts=(), tol=0.01, contact_tol=0.025, set_objects=None, skip=None, step_body=3, camera=None, cam_clear=0.12):
    """beans: {label: Bean}. frames: Blender frames. contacts: [(part_regex, object_regex, tol)].
    set_objects: meshes to test against (default: every visible mesh in the scene that is not a bean part).
    skip(o) -> True to ignore a set object (glass, light cards, speech bubbles).
    camera: also report frames where the camera is inside (or within cam_clear of) a bean body/head or a set shell."""
    scene = bpy.context.scene
    owned = {o.name for b in beans.values() for o in [b.root] + list(b.root.children_recursive)}
    pool = set_objects if set_objects is not None else [o for o in scene.objects if o.type == 'MESH' and o.name not in owned]
    sets = [SetObj(o) for o in pool if o.data.polygons and not (skip and skip(o)) and not o.get('qa_ignore')]
    rx = [(re.compile(a), re.compile(b), t) for a, b, t in contacts]
    probes = {lab: _probes(b) for lab, b in beans.items()}
    fails, okc, straight, camin = {}, {}, {}, {}
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        live, cshell = {}, {}
        for lab, b in beans.items():
            if not _visible(b.root) or b.root.matrix_world.translation.z < -3: continue
            pts = []
            for o in probes[lab]:
                if not _visible(o): continue
                vs, ps = _world_mesh(o, dg, evaluated=(o.type == 'CURVE'))
                st = 1 if o.type == 'CURVE' or _group(o.name) in ('hand', 'foot') else step_body
                pts += [(v, o.name) for v in vs[::st]]
                if o.name in (b.name + '.body', b.name + '.skull') and ps:
                    cshell.setdefault(lab, []).append(Shell(o.name, vs, ps))
            live[lab] = pts
            for k in ('L', 'R'):
                d = (Vector(b.hands[k].location) - b.shoulder[k]).length / b.s['arm']
                if d >= 0.96: straight.setdefault((lab, k), []).append(f)
        for so in sets:
            if _visible(so.o): so.update()
        if camera is not None:
            cp = camera.matrix_world.translation
            for so in sets:
                if not _visible(so.o): continue
                for sh in so.shells:
                    if sh.near(cp) and sh.depth(cp) > 0: camin.setdefault(sh.name, []).append(f)
            for lab, shs in cshell.items():
                for sh in shs:
                    loc, nor, idx, dist = sh.bvh.find_nearest(cp)
                    if sh.depth(cp) > 0 or (dist is not None and dist < cam_clear): camin.setdefault(sh.name, []).append(f)
        for lab, pts in live.items():
            if not pts: continue
            lo = Vector((min(v.x for v, _ in pts), min(v.y for v, _ in pts), min(v.z for v, _ in pts)))
            hi = Vector((max(v.x for v, _ in pts), max(v.y for v, _ in pts), max(v.z for v, _ in pts)))
            hit = lambda sh: all(sh.lo[i] <= hi[i] and lo[i] <= sh.hi[i] for i in range(3))
            targets = [(sh, False) for so in sets if _visible(so.o) for sh in so.shells if hit(sh)]
            targets += [(sh, True) for l2, shs in cshell.items() if l2 != lab for sh in shs if hit(sh)]
            for v, part in pts:
                for sh, is_char in targets:
                    if not sh.near(v, 0.0): continue
                    d = sh.depth(v)
                    if d <= 0.002: continue
                    g = _group(part); allow = tol
                    if not is_char and g in ('hand', 'foot'): allow = contact_tol
                    for a_, b_, t_ in rx:
                        if a_.search(part) and b_.search(sh.name): allow = max(allow, t_)
                    book = fails if d > allow else okc
                    e = book.setdefault((lab, part, sh.name), {'frames': set(), 'max': 0.0, 'allow': allow})
                    e['frames'].add(f); e['max'] = max(e['max'], d)
    return dict(fails=fails, contacts=okc, straight=straight, camera=camin, frames=list(frames), tol=tol, fail=bool(fails) or bool(camin))


def _runs(fr):
    fr = sorted(fr); out = []; s = p = None
    for x in fr:
        if s is None: s = p = x
        elif x - p <= 3: p = x
        else: out.append((s, p)); s = p = x
    if s is not None: out.append((s, p))
    return ', '.join(f'{a - 1}-{b - 1}' if a != b else f'{a - 1}' for a, b in out)


def write(rep, path, title='', mode='w'):
    fr = rep['frames']
    L = [f'== overlap QA {title}: {"FAIL" if rep["fail"] else "PASS"}  (film frames {fr[0] - 1}..{fr[-1] - 1}, {len(fr)} sampled; '
         f'FAIL = penetration > {rep["tol"] * 100:.0f} cm outside intended contacts)',
         f'FAILURES: {len(rep["fails"])}']
    for (lab, part, obj), e in sorted(rep['fails'].items(), key=lambda kv: -kv[1]['max']):
        L.append(f'  FAIL {lab:8s} {part:20s} into {obj:26s} {e["max"] * 100:5.1f} cm  frames {_runs(e["frames"])}')
    L.append(f'CAMERA INSIDE / TOUCHING (clipping guard): {len(rep.get("camera", {}))}')
    for obj, fr_ in sorted(rep.get('camera', {}).items()):
        L.append(f'  CAM  inside {obj:26s} frames {_runs(fr_)}')
    L.append(f'STRAIGHT ARMS (>= 96% reach, warning): {len(rep["straight"])}')
    for (lab, k), fr_ in sorted(rep['straight'].items()):
        L.append(f'  ARM {lab} {k}  frames {_runs(fr_)}')
    L.append(f'intended contacts within tolerance: {len(rep["contacts"])}')
    for (lab, part, obj), e in sorted(rep['contacts'].items()):
        L.append(f'  ok   {lab:8s} {part:20s} on {obj:26s} {e["max"] * 100:4.1f} cm (allowed {e["allow"] * 100:.1f})')
    with open(path, mode) as fh: fh.write('\n'.join(L) + '\n\n')
    print('\n'.join(L[:40]))
    return path
