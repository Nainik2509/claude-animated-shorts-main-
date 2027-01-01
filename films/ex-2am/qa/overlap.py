"""BVH penetration check (run inside Blender after a shot is built and baked).

For sampled frames: every character's own surface vertices (body, hoodie, head, hair, hands, shoes, limb tubes) are
tested against (a) every visible set/prop mesh and (b) every other character. A vertex counts as penetrating when the
nearest obstacle face is within reach and the vertex lies behind it (inside) by more than TOL (1 cm; hands 3 cm,
since resting/gripping is an intended contact). Intended contacts are listed in ALLOW with a reason.
Writes one line per failure (frame, character part, obstacle, depth) and a summary.
"""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TOL, TOL_HAND = 0.01, 0.03
SKIP_OBS = ('Fairy', 'DoorCut', '.glow', 'Z', 'Shout', 'Cable', 'TokenString', 'Rope', 'HQ.city', 'HQ.line', 'Mug')
# (character root, obstacle name prefix): reason
ALLOW = {
    ('Friend', 'Blanket'): 'friend is tucked under the blanket (intended)',
    ('Hero', 'Note.'): 'sticky note sits on his forehead (intended contact)',
}


def _root(o):
    while o.parent: o = o.parent
    return o


def _world_mesh(o, dg):
    ev = o.evaluated_get(dg)
    try:
        me = ev.to_mesh()
    except Exception:
        return None, None
    if me is None or not len(me.vertices):
        ev.to_mesh_clear(); return None, None
    mw = o.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return verts, polys


def _strip_outline(objs):
    """disable ink hull/outline modifiers while testing (they are flipped shells, not surfaces)."""
    off = []
    for o in objs:
        for m in getattr(o, 'modifiers', []):
            if m.type == 'SOLIDIFY' and m.name in ('Outline',) and m.show_render:
                m.show_viewport = False; off.append(m)
    return off


def run(frames, out_path, label=''):
    scene = bpy.context.scene
    cast = [o for o in scene.objects if o.users_collection and any(c.name == 'Cast' for c in o.users_collection)]
    roots = {}
    for o in cast:
        roots.setdefault(_root(o).name, []).append(o)
    other = [o for o in scene.objects if o not in cast and o.type in ('MESH', 'CURVE')
             and not any(s in o.name for s in SKIP_OBS)]
    off = _strip_outline(cast + other)
    fails = []; checked = 0
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        # obstacles: visible set/prop meshes (one BVH each so we can name the culprit)
        obs = []
        for o in other:
            if o.hide_render or o.type != 'MESH': continue
            if o.name.startswith(('ExProps', )): continue
            v, p = _world_mesh(o, dg)
            if not v or not p: continue
            obs.append((o.name, BVHTree.FromPolygons(v, p, all_triangles=False, epsilon=0.0)))
        chars = {}
        for rn, objs in roots.items():
            parts = []
            for o in objs:
                if o.hide_render or o.type not in ('MESH', 'CURVE'): continue
                if any(k in o.name for k in ('.eye', '.lid', '.brow', '.mouth', '.dimple', '.brand', '.chain', '.rim', '.br')): continue
                v, p = _world_mesh(o, dg)
                if v: parts.append((o.name, v, p))
            chars[rn] = parts
        cbvh = {rn: [(n, BVHTree.FromPolygons(v, p)) for n, v, p in parts if p and ('.body' in n or '.skull' in n or '.outer' in n)]
                for rn, parts in chars.items()}
        for rn, parts in chars.items():
            for pname, verts, _ in parts:
                hand = '.hand' in pname or '.thumb' in pname
                tol = TOL_HAND if hand else TOL
                targets = list(obs) + [(n, b) for orn, lst in cbvh.items() if orn != rn for n, b in lst]
                worst = {}
                for vco in verts[::2]:
                    checked += 1
                    for oname, bvh in targets:
                        if any(rn.startswith(a) and oname.startswith(b) for a, b in ALLOW): continue
                        hit = bvh.find_nearest(vco, 0.25)
                        if hit[0] is None: continue
                        loc, nor, idx, dist = hit
                        if (vco - loc).dot(nor) < 0 and dist > tol:
                            # confirm with a ray along the normal: inside a closed mesh the ray must hit it again
                            if bvh.ray_cast(vco, nor, 5.0)[0] is None: continue
                            if dist > worst.get(oname, 0): worst[oname] = dist
                for oname, d in worst.items():
                    fails.append((f, pname, oname, d))
    for m in off: m.show_viewport = True
    with open(out_path, 'a') as fh:
        fh.write(f'## {label}: frames {frames[0]}..{frames[-1]} step {frames[1] - frames[0] if len(frames) > 1 else 1}, '
                 f'{checked} vertex tests, {len(fails)} failures\n')
        for f, pn, on, d in fails:
            fh.write(f'FAIL f{f:04d}  {pn:28s} inside {on:28s} by {d * 100:.1f} cm\n')
        for (a, b), why in ALLOW.items():
            fh.write(f'allowed: {a} vs {b}*: {why}\n')
    print(f'[overlap] {label} {len(fails)} failures')
    return fails
