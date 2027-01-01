"""Procedural smooth cars (no faceting): lofted cross-sections -> subdivision surface -> wheel-arch booleans,
baked to a plain mesh (so linked copies are free), plus chrome bumpers/trim, round glass headlights,
whitewall wheels with chrome rims, optional open cockpit (convertible) with leather interior, or a hardtop cabin.

    rig, parts = build_car('Hero', paint='#18b8b0', convertible=True)
Car faces -Y, origin on the ground at the car centre. parts['wheels'] are the wheel spin pivots
(rotate about local X), parts['lightbar'] = (red_mat, blue_mat) when police=True.
"""
import bpy, bmesh, math
from mathutils import Vector
from . import materials as M
from .core import link

_TEMPLATE = {}


def _lerp_keys(ks, y):
    if y <= ks[0][0]: return ks[0][1]
    for (y0, v0), (y1, v1) in zip(ks, ks[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0); t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return ks[-1][1]


def _body_mesh(name, L=4.8, convertible=True, style=0):
    hl = L / 2
    ys = [-hl + L * i / 22 for i in range(23)]
    W = [(-hl, 0.80), (-hl + 0.35, 0.92), (-hl + 1.0, 0.95), (hl - 0.9, 0.95), (hl - 0.25, 0.9), (hl, 0.78)]
    zb = [(-hl, 0.36), (-hl + 0.4, 0.3), (hl - 0.4, 0.3), (hl, 0.38)]
    zs = [(-hl, 0.70), (-hl + 0.3, 0.82), (-hl + 1.2, 0.88), (hl - 1.0, 0.92), (hl - 0.2, 0.9), (hl, 0.8)]  # shoulder line
    crown = 0.05
    cock = (-0.55, 1.05) if convertible else None  # open cockpit along y
    zf = 0.42
    verts, sections = [], []
    for y in ys:
        w = _lerp_keys(W, y); b = _lerp_keys(zb, y); s = _lerp_keys(zs, y)
        open_f = 0.0
        if cock:
            open_f = min(1.0, max(0.0, min((y - cock[0]) / 0.25, (cock[1] - y) / 0.35)))
        inner = s + crown - open_f * (s + crown - zf)
        half = [(0.0, b), (w * 0.82, b), (w, b + 0.16), (w * 1.0, s - 0.14), (w * 0.96, s),
                (w - 0.1 - 0.15 * (1 - open_f), s + crown * 0.4 * (1 - open_f)),
                (w - 0.13 - 0.25 * (1 - open_f), inner), (0.0, inner)]
        ring = half[:] + [(-x, z) for x, z in reversed(half[1:-1])]
        sections.append([(x, y, z) for x, z in ring])
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rows[0])
    for a, b_ in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b_[j], b_[i]))
    bm.faces.new(list(reversed(rows[0]))); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _bake_body(name, convertible, wheel_y, wheel_r, L):
    key = (convertible, L)
    if key in _TEMPLATE: return _TEMPLATE[key]
    me = _body_mesh(name + '.src', L, convertible)
    o = bpy.data.objects.new(name + '.src', me); link(o)
    ss = o.modifiers.new('S', 'SUBSURF'); ss.levels = 2; ss.render_levels = 2
    cutters = []
    for y in wheel_y:
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=wheel_r + 0.07, depth=3.0, location=(0, y, wheel_r), rotation=(0, math.pi / 2, 0))
        c = bpy.context.active_object; cutters.append(c)
        b = o.modifiers.new('B', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    baked = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    baked.name = name + '.body'
    for p in baked.polygons: p.use_smooth = True
    for c in cutters: bpy.data.objects.remove(c)
    bpy.data.objects.remove(o)
    _TEMPLATE[key] = baked
    return baked


def _cyl(name, r, depth, loc, rot, mat, parent, coll, seg=40, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new(name, me); link(o, coll); o.parent = parent; o.location = loc; o.rotation_euler = rot
    me.materials.append(mat)
    if bevel:
        b = o.modifiers.new('Bv', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    return o


def _torus(name, R, r, loc, rot, mat, parent, coll):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    nu, nv = 48, 16
    vs = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
           for b in [2 * math.pi * j / nv for j in range(nv)]] for a in [2 * math.pi * i / nu for i in range(nu)]]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vs[i][j], vs[(i + 1) % nu][j], vs[(i + 1) % nu][(j + 1) % nv], vs[i][(j + 1) % nv]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o, coll); o.parent = parent; o.location = loc; o.rotation_euler = rot
    me.materials.append(mat)
    return o


def _tube(name, pts, r, mat, parent, coll, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.order_u = min(4, len(pts)); sp.use_endpoint_u = not cyclic
    sp.use_cyclic_u = cyclic; sp.resolution_u = 12
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); link(o, coll); o.parent = parent
    return o


def _rbox(name, size, loc, mat, parent, coll, bevel=0.06, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o, coll); o.parent = parent; o.location = loc; o.rotation_euler = rot
    me.materials.append(mat)
    b = o.modifiers.new('Bv', 'BEVEL'); b.width = bevel; b.segments = 4
    for p in me.polygons: p.use_smooth = True
    o.modifiers.new('WN', 'WEIGHTED_NORMAL')
    return o


SHARED = {}


def _shared():
    if not SHARED:
        SHARED.update(chrome=M.chrome('CarChrome', 0.06), tyre=M.principled('CarTyre', '#121214', rough=0.75, spec=0.3),
                      white=M.principled('Whitewall', '#ece8e0', rough=0.5), glass=M.glass('CarGlass'),
                      clear=M.principled('LensGlass', '#ffffff', rough=0.02, coat=1.0, spec=1.0),
                      lamp=M.emissive('CarLamp', '#fff0d0', 4.0, base='#fff8ee'),
                      tail=M.emissive('CarTail', '#ff1828', 6.0, base='#a00010'),
                      leather=M.principled('CarLeather', '#f3e6d2', rough=0.42, coat=0.35),
                      dark=M.principled('CarDark', '#17171b', rough=0.5),
                      carpet=M.principled('CarCarpet', '#3a1f1a', rough=0.9))
    return SHARED


def build_car(name, paint='#18b8b0', convertible=True, police=False, coll=None, L=4.8, lamp_strength=None):
    S = _shared(); coll = coll or bpy.context.scene.collection
    rig = bpy.data.objects.new(name, None); link(rig, coll)
    wheel_y = (-L / 2 + 1.0, L / 2 - 0.95); wr = 0.36
    pm = M.car_paint(paint, name + '.paint', 0.3) if isinstance(paint, str) else paint
    body = bpy.data.objects.new(name + '.body', _bake_body(name, convertible, wheel_y, wr, L)); link(body, coll); body.parent = rig
    body.data.materials.clear() if body.data.users == 1 else None
    if not body.data.materials: body.data.materials.append(S['dark'])
    body.material_slots[0].link = 'OBJECT'; body.material_slots[0].material = pm
    parts = {'body': body, 'wheels': []}
    hl = L / 2
    # wheels: tyre torus + whitewall + chrome dish + hub dome
    for y in wheel_y:
        for sx in (-1, 1):
            piv = bpy.data.objects.new(name + '.wheel', None); link(piv, coll); piv.parent = rig
            piv.location = (sx * 0.8, y, wr); parts['wheels'].append(piv)
            _torus(name + '.tyre', wr - 0.11, 0.11, (0, 0, 0), (0, math.pi / 2, 0), S['tyre'], piv, coll).scale = (1, 1, 1.15)
            _torus(name + '.ww', wr - 0.13, 0.035, (sx * 0.1, 0, 0), (0, math.pi / 2, 0), S['white'], piv, coll)
            _cyl(name + '.rim', wr - 0.15, 0.14, (sx * 0.03, 0, 0), (0, math.pi / 2, 0), S['chrome'], piv, coll, bevel=0.02)
            hub = bpy.data.meshes.new('hub'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.09); bm.to_mesh(hub); bm.free()
            for p in hub.polygons: p.use_smooth = True
            hub.materials.append(S['chrome'])
            ho = bpy.data.objects.new('hub', hub); link(ho, coll); ho.parent = piv; ho.location = (sx * 0.1, 0, 0); ho.scale = (0.6, 1, 1)
            for k in range(5):  # spokes for motion read
                a = 2 * math.pi * k / 5
                sp = _rbox(name + '.spoke', (0.02, 0.04, wr - 0.17), (sx * 0.09, math.sin(a) * (wr - 0.17) / 2, math.cos(a) * (wr - 0.17) / 2), S['dark'], piv, coll, bevel=0.008, rot=(-a, 0, 0))
    # chrome bumpers (wrap-around), side spear, grille
    fb = [(-0.92, -hl + 0.32, 0.4), (-0.8, -hl + 0.06, 0.4), (0, -hl - 0.03, 0.4), (0.8, -hl + 0.06, 0.4), (0.92, -hl + 0.32, 0.4)]
    _tube(name + '.fbump', fb, 0.065, S['chrome'], rig, coll)
    rb = [(-0.92, hl - 0.3, 0.44), (-0.78, hl - 0.04, 0.44), (0, hl + 0.04, 0.44), (0.78, hl - 0.04, 0.44), (0.92, hl - 0.3, 0.44)]
    _tube(name + '.rbump', rb, 0.06, S['chrome'], rig, coll)
    for sx in (-1, 1):
        _tube(name + '.spear', [(sx * 0.955, -hl + 0.6, 0.66), (sx * 0.965, -0.2, 0.64), (sx * 0.96, hl - 0.5, 0.6)], 0.014, S['chrome'], rig, coll)
    _rbox(name + '.grille', (1.0, 0.08, 0.2), (0, -hl + 0.02, 0.56), S['dark'], rig, coll, bevel=0.03)
    for k in range(7):
        _rbox(name + '.gbar', (0.02, 0.1, 0.18), (-0.45 + k * 0.15, -hl - 0.01, 0.56), S['chrome'], rig, coll, bevel=0.005)
    # round headlights: chrome bezel + emissive reflector + glass dome
    lm = S['lamp'] if lamp_strength is None else M.emissive(name + '.lamp', '#fff0d0', lamp_strength, base='#fff8ee')
    for sx in (-1, 1):
        x = sx * 0.66; y = -hl + 0.2; z = 0.64
        _torus(name + '.bezel', 0.12, 0.025, (x, y, z), (math.radians(90), 0, 0), S['chrome'], rig, coll)
        _cyl(name + '.reflector', 0.11, 0.04, (x, y + 0.02, z), (math.radians(90), 0, 0), lm, rig, coll)
        dm = bpy.data.meshes.new('lens'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.115); bm.to_mesh(dm); bm.free()
        for p in dm.polygons: p.use_smooth = True
        dm.materials.append(S['clear'])
        lo = bpy.data.objects.new('lens', dm); link(lo, coll); lo.parent = rig; lo.location = (x, y - 0.01, z); lo.scale = (1, 0.35, 1)
        # tail fins lights
        _rbox(name + '.tail', (0.16, 0.06, 0.12), (sx * 0.72, hl - 0.03, 0.66), S['tail'], rig, coll, bevel=0.03)
    parts['lamp_pos'] = [(sx * 0.66, -hl + 0.15, 0.64) for sx in (-1, 1)]
    if convertible:
        _rbox(name + '.floor', (1.6, 1.55, 0.06), (0, 0.25, 0.44), S['carpet'], rig, coll, bevel=0.02)
        for sx in (-1, 1):
            _rbox(name + '.seat', (0.62, 0.55, 0.16), (sx * 0.38, 0.12, 0.6), S['leather'], rig, coll, bevel=0.07)
            _rbox(name + '.back', (0.62, 0.18, 0.62), (sx * 0.38, 0.45, 0.88), S['leather'], rig, coll, bevel=0.08, rot=(math.radians(-10), 0, 0))
        _rbox(name + '.dash', (1.7, 0.4, 0.22), (0, -0.62, 0.88), S['dark'], rig, coll, bevel=0.08)
        _rbox(name + '.dashtrim', (1.6, 0.03, 0.04), (0, -0.82, 0.92), S['chrome'], rig, coll, bevel=0.01)
        # windshield: chrome frame + clear glass, raked back
        _tube(name + '.wsframe', [(-0.82, -0.78, 0.9), (-0.8, -0.62, 1.32), (0, -0.6, 1.34), (0.8, -0.62, 1.32), (0.82, -0.78, 0.9)], 0.022, S['chrome'], rig, coll)
        ws = _rbox(name + '.ws', (1.6, 0.012, 0.44), (0, -0.7, 1.11), M.clear_glass('WindGlass'), rig, coll, bevel=0.004, rot=(math.radians(-20), 0, 0))
    else:
        # hardtop cabin: dark glass greenhouse + painted roof
        _rbox(name + '.cabin', (1.62, 2.0, 0.5), (0, 0.3, 1.1), S['glass'], rig, coll, bevel=0.16)
        r = _rbox(name + '.roof', (1.55, 1.7, 0.08), (0, 0.38, 1.36), pm, rig, coll, bevel=0.04)
        for sx in (-1, 1):
            _rbox(name + '.pillar', (0.06, 0.1, 0.5), (sx * 0.78, 0.0, 1.1), pm, rig, coll, bevel=0.02)
    if police:
        red = M.emissive(name + '.red', '#ff1020', 40.0, base='#ff1020'); blue = M.emissive(name + '.blue', '#1050ff', 40.0, base='#1050ff')
        _rbox(name + '.barbase', (1.2, 0.3, 0.06), (0, 0.3, 1.43), S['dark'], rig, coll, bevel=0.02)
        _rbox(name + '.barR', (0.55, 0.26, 0.12), (0.3, 0.3, 1.52), red, rig, coll, bevel=0.04)
        _rbox(name + '.barB', (0.55, 0.26, 0.12), (-0.3, 0.3, 1.52), blue, rig, coll, bevel=0.04)
        parts['lightbar'] = (red, blue)
    return rig, parts
