"""Self-collision + overlap QA for bean2 characters (extends the idea of qa_overlap.py to the armature rig).

    from lib import qa_body as QB
    rep = QB.check([hero, friend], frames=range(1, 241, 2), contacts=[(r'\\.(body|skirt)$', r'Bench', 0.03)])
    QB.write(rep, 'films/<film>/review/qa_body.txt', title='motion test')     # rep['fail'] True on any FAIL

Checks per sampled frame (evaluated meshes, world space):
1. SELF: hand/thumb vertices and arm-tube vertices (vertex group 'qa': the part buried in the shoulder is skipped)
   against the character's own closed torso ('.body') and head ('.skull'). The open outer garment is accounted for
   by an outward allowance (probes within the jacket offset of the shirt count as inside the jacket).
2. OTHERS: the same probes against every other character's torso + head (hug / handshake / crowd).
3. SET: hands, thumbs, shoes, torso, head and leg vertices against every visible set mesh shell (ray parity, as in
   qa_overlap.py). Hands/shoes resting on surfaces are allowed up to contact_tol; add `contacts` for seats/beds.
FAIL when penetration > tol (default 1 cm).
"""
import bpy, re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import qa_overlap as QO

PROBE_SELF = ('.hand.', '.thumb.', '.arm.')
PROBE_SET = ('.hand.', '.thumb.', '.shoe.', '.body', '.skull', '.leg.', '.skirt', '.outer')


def _world_verts(o, dg, qa_only=False):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
    if qa_only and 'qa' in o.vertex_groups:
        gi = o.vertex_groups['qa'].index
        keep = {v.index for v in o.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)}
        vs = [mw @ v.co for v in me.vertices if v.index in keep]
    else:
        vs = [mw @ v.co for v in me.vertices]
    ps = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    return vs, ps


def _raw(o):
    mw = o.matrix_world
    return [mw @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]


def _owned(chars):
    s = set()
    for c in chars:
        s.add(c.arm.name)
        for o in c.arm.children_recursive: s.add(o.name)
    return s


def check(chars, frames, contacts=(), tol=0.01, contact_tol=0.025, set_check=True, skip=None, step=2):
    scene = bpy.context.scene
    owned = _owned(chars)
    rx = [(re.compile(a), re.compile(b), t) for a, b, t in contacts]
    sets = []
    if set_check:
        pool = [o for o in scene.objects if o.type == 'MESH' and o.name not in owned and o.data.polygons and not o.get('qa_ignore')
                and not (skip and skip(o))]
        sets = [QO.SetObj(o) for o in pool]
    fails, okc, n_probe = {}, {}, 0
    selfmax = {c.name: 0.0 for c in chars}
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        shells, probes, setprobes = {}, {}, {}
        for c in chars:
            if c.arm.hide_render: continue
            body = c.parts['body']; sk = c.parts['skull']
            shells[c.name] = [(QO.Shell(body.name, *_raw(body)), 0.019 * c.dims['bs'] if 'outer' in c.parts else 0.0),
                              (QO.Shell(sk.name, *_raw(sk)), 0.0)]
            pr = []
            for o in c.arm.children_recursive:
                if o.type != 'MESH' or not o.name.startswith(c.name + '.'): continue
                n = o.name[len(c.name):]
                if n.startswith(PROBE_SELF):
                    vs, _ = _world_verts(o, dg, qa_only=True); pr += [(v, o.name) for v in vs]
            probes[c.name] = pr; n_probe += len(pr)
            if set_check:
                sp = []
                for o in c.arm.children_recursive:
                    if o.type != 'MESH' or not o.name.startswith(c.name + '.'): continue
                    n = o.name[len(c.name):]
                    if n.startswith(PROBE_SET):
                        vs, _ = _world_verts(o, dg, qa_only=n.startswith(('.arm.', '.leg.')))
                        st = 1 if n.startswith(('.hand.', '.thumb.', '.shoe.')) else step
                        sp += [(v, o.name) for v in vs[::st]]
                setprobes[c.name] = sp
        # 1+2: hands/arms vs bodies
        for c in chars:
            for v, part in probes.get(c.name, []):
                for oname, shs in shells.items():
                    for sh, grow in shs:
                        if not sh.near(v, grow): continue
                        d = sh.depth(v)
                        if d <= 0 and grow > 0:
                            loc, nor, idx, dist = sh.bvh.find_nearest(v)
                            d = (grow - dist) if (dist is not None and dist < grow and _in_jacket(sh, v, loc, nor)) else 0.0
                        if d <= 0.002: continue
                        key = (c.name, part, sh.name, 'self' if oname == c.name else 'other')
                        book = fails if d > tol else okc
                        e = book.setdefault(key, {'frames': set(), 'max': 0.0, 'allow': tol}); e['frames'].add(f); e['max'] = max(e['max'], d)
                        if oname == c.name: selfmax[c.name] = max(selfmax[c.name], d)
        # 2b: head vs other characters' heads (hugs, crowds)
        for c in chars:
            sk = c.parts['skull']
            for v in _raw(sk)[0][::3]:
                for oname, shs in shells.items():
                    if oname == c.name: continue
                    sh = shs[1][0]
                    if not sh.near(v): continue
                    d = sh.depth(v)
                    if d <= 0.002: continue
                    book = fails if d > tol else okc
                    e = book.setdefault((c.name, sk.name, sh.name, 'head'), {'frames': set(), 'max': 0.0, 'allow': tol})
                    e['frames'].add(f); e['max'] = max(e['max'], d)
        # 3: set overlap
        if set_check:
            for so in sets:
                if QO._visible(so.o): so.update()
            for c in chars:
                pts = setprobes.get(c.name, [])
                if not pts: continue
                lo = Vector((min(v.x for v, _ in pts), min(v.y for v, _ in pts), min(v.z for v, _ in pts)))
                hi = Vector((max(v.x for v, _ in pts), max(v.y for v, _ in pts), max(v.z for v, _ in pts)))
                tg = [sh for so in sets if QO._visible(so.o) for sh in so.shells
                      if all(sh.lo[i] <= hi[i] and lo[i] <= sh.hi[i] for i in range(3))]
                for v, part in pts:
                    for sh in tg:
                        if not sh.near(v): continue
                        d = sh.depth(v)
                        if d <= 0.002: continue
                        allow = contact_tol if any(k in part for k in ('.hand.', '.thumb.', '.shoe.')) else tol
                        for a_, b_, t_ in rx:
                            if a_.search(part) and b_.search(sh.name): allow = max(allow, t_)
                        book = fails if d > allow else okc
                        e = book.setdefault((c.name, part, sh.name, 'set'), {'frames': set(), 'max': 0.0, 'allow': allow})
                        e['frames'].add(f); e['max'] = max(e['max'], d)
    return dict(fails=fails, contacts=okc, frames=list(frames), tol=tol, fail=bool(fails), probes=n_probe, selfmax=selfmax)


def _in_jacket(sh, v, loc, nor):
    """probe is outside the shirt but within the jacket allowance: only count it on the sides/back and the upper
    chest edges (the open front strip between the lapels is free space)."""
    c = (sh.lo + sh.hi) / 2; half = (sh.hi - sh.lo) / 2
    if nor is None: return True
    # front-facing normal near the centre line = inside the jacket opening
    local_x = abs((v - c).dot(Vector((1, 0, 0))))
    return not (abs(nor.z) < 0.7 and local_x < half.x * 0.25)


def _runs(fr):
    fr = sorted(fr); out = []; s = p = None
    for x in fr:
        if s is None: s = p = x
        elif x - p <= 3: p = x
        else: out.append((s, p)); s = p = x
    if s is not None: out.append((s, p))
    return ', '.join(f'{a}-{b}' if a != b else f'{a}' for a, b in out)


def write(rep, path, title='', mode='w'):
    fr = rep['frames']
    L = [f'== bean2 body QA {title}: {"FAIL" if rep["fail"] else "PASS"}  (frames {fr[0]}..{fr[-1]}, {len(fr)} sampled, '
         f'{rep["probes"]} hand/arm probes; FAIL = penetration > {rep["tol"] * 100:.0f} cm)',
         f'FAILURES: {len(rep["fails"])}  (self = own torso/head, other = another character, set = environment)']
    for (lab, part, obj, kind), e in sorted(rep['fails'].items(), key=lambda kv: -kv[1]['max']):
        L.append(f'  FAIL [{kind:5s}] {part:24s} into {obj:26s} {e["max"] * 100:5.1f} cm  frames {_runs(e["frames"])}')
    L.append('max self penetration per character: ' + ', '.join(f'{k} {v * 100:.2f} cm' for k, v in rep['selfmax'].items()))
    L.append(f'contacts within tolerance: {len(rep["contacts"])}')
    for (lab, part, obj, kind), e in sorted(rep['contacts'].items()):
        L.append(f'  ok   [{kind:5s}] {part:24s} on {obj:26s} {e["max"] * 100:4.1f} cm (allowed {e["allow"] * 100:.1f})')
    with open(path, mode) as fh: fh.write('\n'.join(L) + '\n\n')
    print('\n'.join(L[:30]))
    return path
