"""Overlap + pose QA (exec'd inside shots/film.py --check --overlap OUT).

For every sampled frame:
- PENETRATION: each character vertex (beans: body, outer layer, skull, hair, hands, shoes, limb tubes; pigs: body,
  head, paws) is tested against every other visible solid mesh (sets, props, other characters) with a BVH nearest
  + normal inside test on the un-modified (no outline/bevel) geometry. Depth > 1 cm = FAIL, except intended
  contacts: a seated character on its chair, hands gripping the prop they hold (<= 3 cm), pigs on their pen floor.
- STRAIGHT ARM: shoulder->hand distance > 96% of the arm length = FAIL (IK would lock the elbow straight).
- FRAMING: a visible bean whose head is inside the frame but whose body box is cut by > 25% = WARN.
Writes a summary + every failure to OUT."""
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

TOL = 0.01
scene = bpy.context.scene
OUT = a.overlap
beans = [b for b in (globals().get('hero'), globals().get('worker'), globals().get('friend')) if b is not None]
pigs = [p for p in (globals().get('pip'), globals().get('bruno'), globals().get('lulu')) if p is not None]
for o in bpy.data.objects:   # fur/hay are irrelevant to collisions and slow to evaluate
    for m in o.modifiers:
        if m.type == 'PARTICLE_SYSTEM': m.show_viewport = False

def tree_of(objs):
    return set(n for o in objs for n in [o.name] + [c.name for c in o.children_recursive])

char_names = {}
for b in beans: char_names[b.name] = tree_of([b.root])
for p in pigs: char_names[p.name] = tree_of([p.root])
all_char = set().union(*char_names.values())

def visible(o):
    return not o.hide_render and not o.hide_viewport

def world_mesh(o, dg, evaluated=False):
    if o.type == 'MESH' and not evaluated:
        me = o.data; M = o.matrix_world
        return [M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
    ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world
    vs = [M @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]; ev.to_mesh_clear()
    return vs, ps

def solid(o):
    if o.type != 'MESH' or len(o.data.polygons) < 6: return False
    d = o.dimensions
    return min(d) > 0.02

KEEP = ('.body', '.outer', '.skull', '.hair', '.curl', '.bun', '.long', '.hand', '.thumb', '.shoe', '.arm', '.leg', '.crown',
        '.headm', '.paw')
def char_parts(name):
    out = []
    for n in char_names[name]:
        o = bpy.data.objects[n]
        if o.type not in ('MESH', 'CURVE'): continue
        if any(k in n for k in KEEP) and not n.endswith('.brand'): out.append(o)
    return out

cache = {}
def obstacle_tree(o, dg):
    key = (o.name, tuple(round(x, 4) for r in o.matrix_world for x in r))
    t = cache.get(key)
    if t is None:
        vs, ps = world_mesh(o, dg)
        t = cache[key] = (BVHTree.FromPolygons(vs, ps), vs)
    return t[0]

RAY = Vector((0.31, 0.43, 0.85)).normalized()
def inside_parity(tr, v):
    """Odd number of crossings along a fixed ray = inside (confirms the nearest-normal test)."""
    n = 0; o = v.copy()
    for _ in range(40):
        h = tr.ray_cast(o, RAY)
        if h[0] is None: break
        n += 1; o = h[0] + RAY * 1e-4
    return n % 2 == 1

def bbox(vs):
    xs, ys, zs = zip(*vs); return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))

def boxes_hit(a0, a1, b0, b1, pad=0.0):
    return all(a0[i] - pad <= b1[i] and b0[i] - pad <= a1[i] for i in range(3))

fails, warns, n_frames = [], [], 0
step = int(__import__('os').environ.get('OVL_STEP', '2'))
check_frames = frames[::step]
for f in check_frames:
    scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); t = (f - 1) / FPS; n_frames += 1
    obst = [o for o in scene.objects if visible(o) and solid(o) and o.name not in all_char]
    obst_bb = {}
    for o in obst:
        vs = [o.matrix_world @ Vector(c) for c in o.bound_box]; obst_bb[o.name] = bbox(vs)
    for cname, names in char_names.items():
        root = bpy.data.objects[cname]
        if not visible(root): continue
        others = [bpy.data.objects[n] for k, ns in char_names.items() if k != cname for n in ns
                  if bpy.data.objects[n].type == 'MESH' and visible(bpy.data.objects[n]) and any(s in n for s in ('.body', '.skull', '.headm'))]
        for part in char_parts(cname):
            if not visible(part): continue
            vs, _ = world_mesh(part, dg, evaluated=(part.type == 'CURVE'))
            if not vs: continue
            p0, p1 = bbox(vs)
            for o in obst + others:
                ob = obst_bb.get(o.name)
                if ob is None:
                    ob = bbox([o.matrix_world @ Vector(c) for c in o.bound_box])
                if not boxes_hit(p0, p1, ob[0], ob[1], TOL): continue
                tr = obstacle_tree(o, dg); worst = 0.0
                for v in vs:
                    if not (ob[0].x - TOL <= v.x <= ob[1].x + TOL and ob[0].y - TOL <= v.y <= ob[1].y + TOL and ob[0].z - TOL <= v.z <= ob[1].z + TOL): continue
                    hitp, nor, idx, d = tr.find_nearest(v)
                    if hitp is None or (v - hitp).dot(nor) >= 0 or d <= worst or d > 0.25: continue
                    if inside_parity(tr, v): worst = d
                if worst <= TOL: continue
                on = o.name; pn = part.name
                seated = ('Chair' in on) and cname in ('Hero', 'Friend')
                grip = any(k in pn for k in ('.hand', '.thumb')) and worst <= 0.03
                is_pig = cname in ('Pip', 'Bruno', 'Lulu')
                container = is_pig and ('Carrier' in on and on.endswith('.body'))
                hay = is_pig and ('haypile' in on or on == 'Pen.bed' or on == 'IntroPen.bed')
                if seated or grip or container or hay: continue
                fails.append((f, round(t, 2), pn, on, round(worst * 100, 1)))
    # straight arms
    for b in beans:
        if not visible(b.root): continue
        for s in ('L', 'R'):
            sh = b.torso.matrix_world @ b.shoulder[s]; hd = b.hands[s].matrix_world.translation
            r = (hd - sh).length / b.s['arm']
            if r > 0.96: fails.append((f, round(t, 2), f'{b.name}.arm{s}', 'STRAIGHT', round(r, 3)))
        # framing: head in frame but body box cut
        cam = scene.camera
        pts = [world_to_camera_view(scene, cam, o.matrix_world @ Vector(c)) for o in (b.body, b.skull) for c in o.bound_box]
        hc = world_to_camera_view(scene, cam, b.skull.matrix_world.translation)
        if 0 < hc.x < 1 and 0 < hc.y < 1 and hc.z > 0:
            xs = [p.x for p in pts]; w = max(xs) - min(xs)
            cut = (max(0, -min(xs)) + max(0, max(xs) - 1)) / max(w, 1e-6)
            if cut > 0.25: warns.append((f, round(t, 2), b.name, 'CUT', round(cut, 2)))

with open(OUT, 'a') as fh:
    fh.write(f'## {loc} frames {frames[0]}-{frames[-1]} (every {step}), {n_frames} checked: {len(fails)} FAIL, {len(warns)} WARN\n')
    for x in fails: fh.write('FAIL f%d t%.2f %s vs %s %s\n' % x)
    for x in warns: fh.write('WARN f%d t%.2f %s %s %s\n' % x)
print(f'[overlap] {loc} {frames[0]}-{frames[-1]}: {len(fails)} FAIL, {len(warns)} WARN')
