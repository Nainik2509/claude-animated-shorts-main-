"""Penetration check (BVH, world space, outlines disabled) for the Japan: Rent a Family shot scripts.

For each sampled frame: every character vertex (evaluated meshes + bevelled limb curves, held props included)
is tested against every other character and every set mesh. A vertex counts as penetrating when it lies
inside the other surface (nearest-face normal points away) deeper than TOL. Self-contact is ignored; hands
and thumbs may touch/press up to HAND_TOL (intended contacts: shaking hands, hugs, grips on chairs).
Called from common.render() when a shot script runs with --overlap.
"""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TOL = 0.01
HAND_TOL = 0.04


def _mesh_world(o, dg):
    ev = o.evaluated_get(dg)
    try:
        me = ev.to_mesh()
    except Exception:
        return None
    if me is None or not len(me.vertices):
        ev.to_mesh_clear(); return None
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); ev.to_mesh_clear()
    bmesh.ops.triangulate(bm, faces=bm.faces)
    return bm


def _visible(o):
    if o.hide_render: return False
    p = o.parent
    while p:
        if p.hide_render and p.type == 'MESH': return False
        p = p.parent
    return o.matrix_world.translation.z > -20


def run(actors, frames, out_path, label=''):
    scene = bpy.context.scene
    # disable ink outlines (inverted hulls are cosmetic)
    toggled = []
    for o in scene.objects:
        for m in o.modifiers:
            if m.name == 'Outline' and m.show_viewport:
                m.show_viewport = False; toggled.append(m)
    roots = {a.b.root: a.b.name for a in actors}
    def owner(o):
        p = o
        while p:
            if p in roots: return roots[p]
            p = p.parent
        return None
    fails = []; checked = 0
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        chars = {}; sets = []
        for o in scene.objects:
            if o.type not in ('MESH', 'CURVE', 'FONT') or not _visible(o): continue
            if o.users_collection and o.users_collection[0].name == 'LibCache': continue
            ow = owner(o)
            if ow is None and o.type != 'MESH': continue
            bm = _mesh_world(o, dg)
            if bm is None: continue
            if ow: chars.setdefault(ow, []).append((o, bm))
            else: sets.append((o, bm))
        # obstacle BVHs
        obst = [(o.name, None, BVHTree.FromBMesh(bm), bm) for o, bm in sets]
        for ow, parts in chars.items():
            for o, bm in parts:
                obst.append((o.name, ow, BVHTree.FromBMesh(bm), bm))
        bbox = {}
        for name, ow, tree, bm in obst:
            xs = [v.co for v in bm.verts]
            bbox[name] = (Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs))),
                          Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs))))
        for ow, parts in chars.items():
            for o, bm in parts:
                hand = '.hand' in o.name or '.thumb' in o.name
                tol = HAND_TOL if hand else TOL
                vs = [v.co.copy() for v in bm.verts]
                for name, ow2, tree, _ in obst:
                    if ow2 == ow: continue
                    lo, hi = bbox[name]
                    worst = 0.0
                    for v in vs:
                        if not (lo.x - 0.01 <= v.x <= hi.x + 0.01 and lo.y - 0.01 <= v.y <= hi.y + 0.01 and lo.z - 0.01 <= v.z <= hi.z + 0.01):
                            continue
                        loc, nor, idx, d = tree.find_nearest(v)
                        if loc is None: continue
                        if (v - loc).dot(nor) < 0 and d > worst: worst = d
                    checked += 1
                    if worst > tol:
                        fails.append((f - 1, ow, o.name, name, round(worst * 100, 1)))
        for _, bm in sets: bm.free()
        for parts in chars.values():
            for _, bm in parts: bm.free()
    for m in toggled: m.show_viewport = True
    lines = [f'overlap check {label}: {len(frames)} frames sampled, {checked} part/obstacle tests, tolerance {TOL * 100:.0f} cm '
             f'(hands {HAND_TOL * 100:.0f} cm), FAILURES: {len(fails)}']
    for fl in fails:
        lines.append(f'  film frame {fl[0]:4d}  {fl[1]:<10} {fl[2]:<22} inside {fl[3]:<26} by {fl[4]} cm')
    open(out_path, 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:60]))
    return fails
