"""Pet set pieces (added 2026-11-20 for films/swiss-guinea-pig): a roomy raised guinea-pig habitat with hay,
hides, bowls, water bottle and a sliding divider; a pet carrier with an opening wire door; a parakeet; a goldfish;
a big filtered goldfish bowl with moving water; a wooden aviary with perches and a lifting shutter.

All return a root Empty (local front = -Y) plus a dict of animatable parts. Pure procedural, deterministic.
    from lib import pets as PT
    H = PT.habitat('Pen', (x, y, 0), length=2.4, depth=0.85, top=0.78, coll=c)   # H['floor_z'], H['divider'], ...
    car = PT.carrier('Carrier', coll=c)          # car['door'] rotates about local Z (open = -1.6 rad)
    bird = PT.parakeet('Kiwi', '#7ccf4a', coll=c); PT.bird_pose(bird, f, t, hop=0, flap=0, look=0)
    fish = PT.goldfish('Goldie', coll=c);  PT.fish_pose(fish, f, t, pos, heading)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from . import materials as M, props as P
from .core import link
from .props import MeshBuilder


def _mat(name, col, rough=0.5, **kw):
    return bpy.data.materials.get(name) or M.principled(name, col, rough=rough, **kw)


def _sph(name, r, loc, scale, mat, parent, coll, seg=20, cut_z=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    if cut_z is not None:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > cut_z], context='FACES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o, coll); o.parent = parent; o.location = loc; o.scale = scale
    if mat: me.materials.append(mat)
    return o


def _outline(o, t=0.006):
    from . import ink as INK
    INK.hull(o, t)


def hay_material(name='Hay'):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, N, L, p = M._new(name)
    p.inputs['Roughness'].default_value = 0.75; p.inputs['Sheen Weight'].default_value = 0.4
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = M.hexc('#b88a3a'); cr.color_ramp.elements[1].color = M.hexc('#ead28a')
    L.new(n.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color'])
    return m


def hay_fibres(obj, count=1500, length=0.06, seed=3, mat=None, children=4):
    """Loose straw strands on a surface (particle hair, random directions)."""
    mat = mat or hay_material()
    if mat.name not in [m.name for m in obj.data.materials]: obj.data.materials.append(mat)
    md = obj.modifiers.new('Hay', 'PARTICLE_SYSTEM'); ps = md.particle_system; s = ps.settings; ps.seed = seed
    s.type = 'HAIR'; s.count = count; s.hair_length = length; s.use_advanced_hair = True
    s.normal_factor = length * 0.12; s.factor_random = length * 0.3; s.object_align_factor = (0, 0, 0)
    s.material_slot = mat.name; s.child_type = 'SIMPLE'; s.rendered_child_count = children; s.child_percent = children
    s.child_radius = 0.03; s.roughness_1 = 0.01; s.roughness_endpoint = 0.01
    s.root_radius = 1.0; s.tip_radius = 0.6; s.radius_scale = 0.004
    return ps


def bedding_material(name='Bedding'):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, N, L, p = M._new(name)
    p.inputs['Roughness'].default_value = 0.9
    tc = N.new('ShaderNodeTexCoord')
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 70; L.new(tc.outputs['Object'], v.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 8; L.new(tc.outputs['Object'], n.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = M.hexc('#d9b77a'); cr.color_ramp.elements[1].color = M.hexc('#f3e2b4')
    L.new(v.outputs['Distance'], cr.inputs['Fac'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.85; mr.inputs['To Max'].default_value = 1.05
    L.new(n.outputs['Fac'], mr.inputs['Value'])
    L.new(cr.outputs['Color'], mx.inputs[6]); L.new(mr.outputs['Result'], mx.inputs['Factor'])
    mx.inputs[7].default_value = M.hexc('#c79a55')
    L.new(mx.outputs[2], p.inputs['Base Color'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; L.new(v.outputs['Distance'], bump.inputs['Height'])
    L.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


def acrylic(name='Acrylic'):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = M.principled(name, '#eef6ff', rough=0.04, spec=1.0, coat=1.0)
    m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.12
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    return m


def hide(name, color='#c98a4f', roof='#7a4a2e', coll=None, size=(0.42, 0.32, 0.24), sign=None):
    """Little wooden guinea-pig house with an arched doorway (front = -Y) and a gabled roof."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    w, d, h = size; wm = _mat(name + '.wood', color, 0.55); rm = _mat(name + '.roof', roof, 0.6)
    dark = _mat('Hide.inside', '#2a1c14', 0.9)
    mb = MeshBuilder(name + '.geo')
    t = 0.025
    mb.box((w, t, h), (0, d / 2 - t / 2, h / 2), wm)                 # back
    for sx in (-1, 1): mb.box((t, d, h), (sx * (w / 2 - t / 2), 0, h / 2), wm)
    dw, dh = 0.18, 0.15                                                 # door opening
    mb.box(((w - dw) / 2, t, h), (-(w + dw) / 4, -d / 2 + t / 2, h / 2), wm)
    mb.box(((w - dw) / 2, t, h), ((w + dw) / 4, -d / 2 + t / 2, h / 2), wm)
    mb.box((dw, t, h - dh), (0, -d / 2 + t / 2, dh + (h - dh) / 2), wm)
    mb.box((w - 2 * t, d - 2 * t, 0.004), (0, 0, 0.002), dark)
    for sx in (-1, 1):  # roof slabs
        mb.box((w * 0.62, d + 0.08, 0.03), (sx * w * 0.24, 0, h + w * 0.17), rm, rot=(0, -sx * math.radians(34), 0))
    # gable triangles (approx with stepped boxes)
    for k in range(4):
        ww = w * (1 - k / 4) * 0.95
        mb.box((ww, t, w * 0.09), (0, d / 2 - t / 2, h + w * 0.045 + k * w * 0.09), wm)
        mb.box((ww, t, w * 0.09), (0, -d / 2 + t / 2, h + w * 0.045 + k * w * 0.09), wm)
    o = mb.build(g, coll, bevel=0.006)
    # arch top over the door
    arch = P.cylinder(name + '.arch', dw / 2, t * 1.02, (0, -d / 2 + t / 2, dh), dark, g, coll, seg=24, rot=(math.radians(90), 0, 0))
    arch.scale = (1, 1, 1)
    _outline(o, 0.006)
    if sign:
        P.text(name + '.sign', sign, 0.045, _mat('Hide.signm', '#fff4dc', 0.6), (0, -d / 2 - 0.006, dh + (h - dh) / 2 + 0.01), parent=g, coll=coll, extrude=0.002,
               font='/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf')
    return g


def bowl(name, color='#e86f5a', coll=None, food='pellets', r=0.085):
    """Heavy ceramic bowl with food (returns root, food object: scale it to 'eat'/'fill')."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    prof = [(r * 0.75, 0), (r, 0.02), (r * 1.02, 0.055), (r * 0.9, 0.06), (r * 0.78, 0.02)]
    verts = []
    seg = 32
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append([bm.verts.new((x * math.cos(a), x * math.sin(a), z)) for x, z in prof])
    for i in range(seg):
        A, B = verts[i], verts[(i + 1) % seg]
        for j in range(len(prof) - 1): bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bmesh.ops.contextual_create(bm, geom=[v[0] for v in verts]); bmesh.ops.contextual_create(bm, geom=[v[-1] for v in verts])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name + '.bowl', me); link(o, coll); o.parent = g
    me.materials.append(_mat(name + '.glaze', color, 0.25, coat=0.6)); _outline(o, 0.004)
    fg = bpy.data.objects.new(name + '.food', None); link(fg, coll); fg.parent = g; fg.location = (0, 0, 0.03)
    rnd = random.Random(len(name))
    pm = _mat('Food.pellet', '#8a6a3a', 0.8); cm = _mat('Food.carrot', '#ff8a2a', 0.5); lm = _mat('Food.lettuce', '#8fd14f', 0.6)
    fb = MeshBuilder(name + '.foodm')
    for i in range(26):
        a = rnd.random() * 6.28; rr = rnd.random() ** 0.5 * r * 0.65
        fb.box((0.016, 0.03, 0.014), (math.cos(a) * rr, math.sin(a) * rr, 0.012 + rnd.random() * 0.02), pm, rot=(0, 0, rnd.random() * 3))
    if food != 'pellets':
        for i in range(3):
            a = rnd.random() * 6.28
            fb.box((0.018, 0.08, 0.018), (math.cos(a) * r * 0.3, math.sin(a) * r * 0.3, 0.04), cm, rot=(0.3, 0, a))
        for i in range(3):
            a = rnd.random() * 6.28
            fb.box((0.07, 0.05, 0.006), (math.cos(a) * r * 0.35, math.sin(a) * r * 0.35, 0.045 + i * 0.008), lm, rot=(0.4, 0.2, a))
    fo = fb.build(fg, coll, bevel=0.003)
    return g, fg


def water_bottle(name, coll=None):
    g = bpy.data.objects.new(name, None); link(g, coll)
    P.cylinder(name + '.btl', 0.04, 0.24, (0, 0, 0.12), acrylic(), g, coll, seg=24)
    w = P.cylinder(name + '.water', 0.036, 0.16, (0, 0, 0.09), _mat('BottleWater', '#7fc4ff', 0.05, coat=1.0), g, coll, seg=24)
    P.cylinder(name + '.cap', 0.043, 0.04, (0, 0, 0.0), _mat('BottleCap', '#3fa7d6', 0.4), g, coll, seg=24)
    P.cylinder(name + '.spout', 0.007, 0.12, (0, -0.03, -0.05), _mat('Steel', '#c8ccd2', 0.25, metal=1.0), g, coll, seg=10, rot=(0.5, 0, 0))
    return g


def habitat(name, loc, length=2.4, depth=0.85, top=0.78, coll=None, wood='#c48a52', rim='#9a6438', wall_h=0.3, front_h=0.14):
    """Raised roomy guinea-pig habitat on a wooden stand. Local origin at floor centre; returns dict:
    root, floor_z (world z of the bedding), divider (object at x=0; animate location.z / x), bowls [(root, food)],
    hides [root, root], bottle, card_anchor (front-left corner, world), extents (x0, x1, y0, y1)."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc
    wm = _mat(name + '.wood', wood, 0.5); rm = _mat(name + '.rim', rim, 0.45)
    L_, D = length, depth
    mb = MeshBuilder(name + '.stand')
    mb.box((L_ + 0.16, D + 0.16, 0.06), (0, 0, top - 0.03), rm)                       # table top
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((0.07, 0.07, top - 0.06), (sx * (L_ / 2), sy * (D / 2), (top - 0.06) / 2), wm)
    mb.box((L_, D, 0.03), (0, 0, 0.18), wm)                                           # lower shelf
    mb.box((L_ + 0.04, 0.05, 0.08), (0, -D / 2 - 0.02, top - 0.1), rm)               # apron
    # tray walls: back + sides tall wood, front low rim (acrylic above)
    mb.box((L_ + 0.1, 0.04, wall_h), (0, D / 2 + 0.02, top + wall_h / 2), wm)
    for sx in (-1, 1): mb.box((0.04, D + 0.06, wall_h), (sx * (L_ / 2 + 0.03), 0, top + wall_h / 2), wm)
    mb.box((L_ + 0.1, 0.04, front_h), (0, -D / 2 - 0.02, top + front_h / 2), wm)
    mb.box((L_ + 0.14, 0.06, 0.025), (0, -D / 2 - 0.02, top + front_h + 0.012), rm)  # front cap rail
    for sx in (-1, 1): mb.box((0.06, D + 0.1, 0.025), (sx * (L_ / 2 + 0.03), 0, top + wall_h + 0.012), rm)
    mb.box((L_ + 0.14, 0.06, 0.025), (0, D / 2 + 0.02, top + wall_h + 0.012), rm)
    st = mb.build(g, coll, bevel=0.008); st.location = (0, 0, -top)
    _outline(st, 0.008)
    # bedding (slightly mounded) + straw
    me = bpy.data.meshes.new(name + '.bed'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=24, y_segments=10, size=0.5)
    for v in bm.verts:
        v.co.x *= L_; v.co.y *= D
        v.co.z = 0.012 + 0.01 * math.sin(v.co.x * 9) * math.cos(v.co.y * 11)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    bed = bpy.data.objects.new(name + '.bed', me); link(bed, coll); bed.parent = g
    me.materials.append(bedding_material())
    hay_fibres(bed, count=int(900 * L_), length=0.07, seed=11)
    # hay rack on the back wall (wood slats + hay)
    rk = MeshBuilder(name + '.rack')
    for i in range(7): rk.box((0.015, 0.12, 0.2), (-0.18 + i * 0.06, D / 2 - 0.08, 0.17), wm, rot=(0.35, 0, 0))
    rk.box((0.42, 0.14, 0.02), (0, D / 2 - 0.07, 0.07), wm)
    rko = rk.build(g, coll, bevel=0.003); rko.location = (0.0, 0, 0)
    hp = _sph(name + '.haypile', 0.13, (0.0, D / 2 - 0.1, 0.16), (1.5, 0.55, 0.7), hay_material(), g, coll, seg=16)
    hay_fibres(hp, count=500, length=0.09, seed=4)
    # bottle on the back wall
    bt = water_bottle(name + '.bottle', coll); bt.parent = g; bt.location = (-0.55, D / 2 - 0.05, 0.12)
    # divider (slatted wooden board with a knob), spans the depth at x=0; rest position = lifted out (z = +0.5)
    dv = MeshBuilder(name + '.divider')
    for i in range(4): dv.box((0.03, D - 0.04, 0.05), (0, 0, 0.035 + i * 0.065), wm)
    for sy in (-1, 1): dv.box((0.035, 0.04, 0.27), (0, sy * (D / 2 - 0.05), 0.135), rm)
    dv.cyl(0.025, 0.05, (0, -D / 2 + 0.1, 0.29), rm, seg=12)
    div = dv.build(g, coll, bevel=0.004); _outline(div, 0.005)
    return dict(root=g, floor_z=loc[2] + 0.012 if len(loc) > 2 else 0.012, top=top, divider=div, bottle=bt, bed=bed,
                extents=(loc[0] - L_ / 2, loc[0] + L_ / 2, loc[1] - D / 2, loc[1] + D / 2), length=L_, depth=D, haypile=hp)


def carrier(name, coll=None, shell='#4fb3c9', base='#e9e4da', size=(0.5, 0.34, 0.32)):
    """Pet carrier (front = -Y): two-tone shell, vent slots, top handle, wire door hinged on its left edge.
    Returns dict(root, door (rotate z; open ~ -1.9), handle_local (grip point), door_hinge)."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    w, d, h = size
    sm = _mat(name + '.shell', shell, 0.35, coat=0.5); bm_ = _mat(name + '.base', base, 0.5)
    dark = _mat('Carrier.vent', '#1d2a30', 0.6); steel = _mat('Steel', '#c8ccd2', 0.25, metal=1.0)
    mb = MeshBuilder(name + '.body')
    t = 0.03
    mb.box((w, d, h * 0.45), (0, 0, h * 0.225), bm_)
    mb.box((w, d, h * 0.55), (0, 0, h * 0.45 + h * 0.275), sm)
    for k in range(4):
        for sx in (-1, 1): mb.box((0.012, d * 0.6, 0.03), (sx * (w / 2 + 0.002), 0, h * 0.62 + k * 0.05), dark)
    mb.box((w * 1.02, d * 1.02, 0.025), (0, 0, h * 0.45), _mat(name + '.seam', '#2d3c44', 0.5))
    body = mb.build(g, coll, bevel=0.035); _outline(body, 0.006)
    # hollow look: dark interior plate behind the door
    P.box(name + '.inside', (w - 2 * t, 0.01, h - 2 * t), (0, -d / 2 + 0.005, h / 2), _mat('Carrier.in', '#11181c', 0.9), g, coll)
    # handle
    hd = P.tube(name + '.handle', [(-0.1, 0, h), (-0.09, 0, h + 0.07), (0.09, 0, h + 0.07), (0.1, 0, h)], 0.014, _mat(name + '.hm', '#2d3c44', 0.4), g, coll)
    # wire door, hinge at local x = -w/2+t
    dg = bpy.data.objects.new(name + '.door', None); link(dg, coll); dg.parent = g; dg.location = (-w / 2 + t, -d / 2 - 0.012, t)
    dw, dh = w - 2 * t, h - 2 * t
    wires = MeshBuilder(name + '.wires')
    for i in range(9): wires.cyl(0.004, dh, (dw * (i + 0.5) / 9, 0, dh / 2), steel, seg=6)
    for z in (0.01, dh - 0.01, dh * 0.5): wires.box((dw, 0.012, 0.012), (dw / 2, 0, z), steel)
    for x in (0.006, dw - 0.006): wires.box((0.012, 0.012, dh), (x, 0, dh / 2), steel)
    wires.build(dg, coll, bevel=0)
    return dict(root=g, door=dg, handle_local=Vector((0, 0, h + 0.07)), size=size)


# ------------------------------------------------------------------ birds

def parakeet(name, color='#7ccf4a', face='#ffe45c', wing='#2f6b2a', coll=None, scale=1.0):
    """Budgie: teardrop body, yellow face mask, barred wings, long tail, beak, eyes. Origin = feet on perch.
    Returns dict(root, body, head, wings[L,R], tail)."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.scale = (scale,) * 3
    bm_ = _mat(name + '.body', color, 0.6); fm = _mat(name + '.face', face, 0.6); wm = M.cloth(name + '.wing', wing, rough=0.6, pattern='#1a2a12', scale=30)
    ink = _mat('Bird.eye', '#0a0a0c', 0.1, coat=1.0); beak = _mat('Bird.beak', '#f2c47a', 0.4); cere = _mat(name + '.cere', '#5b7cff', 0.4)
    body = bpy.data.objects.new(name + '.bodyp', None); link(body, coll); body.parent = g; body.location = (0, 0, 0.03)
    b = _sph(name + '.torso', 0.05, (0, 0, 0.05), (0.85, 0.85, 1.25), bm_, body, coll); _outline(b, 0.003)
    head = bpy.data.objects.new(name + '.head', None); link(head, coll); head.parent = body; head.location = (0, -0.01, 0.11)
    hd = _sph(name + '.headm', 0.038, (0, 0, 0.0), (1, 1, 1), fm, head, coll); _outline(hd, 0.003)
    _sph(name + '.crown', 0.036, (0, 0.01, 0.012), (1.02, 1.0, 0.9), bm_, head, coll)
    _sph(name + '.beak', 0.013, (0, -0.036, -0.01), (0.9, 1.0, 1.3), beak, head, coll, seg=12)
    _sph(name + '.cere', 0.009, (0, -0.034, 0.008), (1.2, 0.8, 0.6), cere, head, coll, seg=10)
    for sx in (-1, 1):
        e = _sph(name + '.eye', 0.009, (sx * 0.024, -0.024, 0.01), (1, 1, 1.1), ink, head, coll, seg=10)
        _sph(name + '.hl', 0.003, (0, -0.007, 0.004), (1, 1, 1), M.emissive('Bird.hl', '#ffffff', 2, base='#ffffff'), e, coll, seg=6)
        _sph(name + '.cheek', 0.006, (sx * 0.03, -0.02, -0.018), (1, 0.5, 1), _mat('Bird.spot', '#3a55c8', 0.5), head, coll, seg=8)
    wings = []
    for sx in (-1, 1):
        wp = bpy.data.objects.new(name + '.wingp', None); link(wp, coll); wp.parent = body; wp.location = (sx * 0.035, 0.0, 0.085)
        w = _sph(name + '.wing', 0.045, (0, 0.02, -0.03), (0.3, 0.75, 1.35), wm, wp, coll); w.rotation_euler = (0.35, 0, 0); _outline(w, 0.003)
        wings.append(wp)
    tail = _sph(name + '.tail', 0.04, (0, 0.05, -0.04), (0.35, 0.3, 1.9), _mat(name + '.tailm', '#2a4fa8' if color != '#5b9cff' else '#1a3a8a', 0.6), body, coll)
    tail.rotation_euler = (-0.6, 0, 0)
    for sx in (-1, 1):
        _sph(name + '.foot', 0.01, (sx * 0.018, -0.005, 0.0), (1, 1.6, 0.6), _mat('Bird.foot', '#e9a7a0', 0.5), g, coll, seg=8)
    return dict(root=g, body=body, head=head, wings=wings, tail=tail)


def bird_pose(b, f, t, base_loc, heading=0.0, hop=0.0, flap=0.0, look=0.0, bob=1.0):
    ph = len(b['root'].name) * 0.7
    u = (t * 1.6 + ph) % 1.0
    hz = hop * 0.06 * 4 * u * (1 - u)
    b['root'].location = Vector(base_loc) + Vector((0, 0, hz)); b['root'].rotation_euler = (0, 0, heading)
    b['head'].rotation_euler = (0.15 * bob * max(0.0, math.sin(t * 7 + ph)) ** 4, 0, look + 0.5 * math.sin(t * 1.3 + ph) * bob)
    b['body'].rotation_euler = (0.05 * math.sin(t * 2 + ph), 0, 0)
    for i, w in enumerate(b['wings']):
        sx = -1 if i == 0 else 1
        a = flap * (0.6 + 0.6 * math.sin(t * 40 + ph))
        w.rotation_euler = (0, sx * a, 0)
        w.keyframe_insert('rotation_euler', frame=f)
    for o in (b['root'],): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    b['head'].keyframe_insert('rotation_euler', frame=f); b['body'].keyframe_insert('rotation_euler', frame=f)


# ------------------------------------------------------------------ fish

def goldfish(name, color='#ff8a1e', coll=None, scale=1.0):
    """Fancy goldfish (front = -Y): round body, big flowing double tail, fins, eyes. Returns dict(root, tail, fins)."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.scale = (scale,) * 3
    bmat = bpy.data.materials.get(name + '.body')
    if not bmat:
        bmat, N, L, p = M._new(name + '.body')
        p.inputs['Roughness'].default_value = 0.3; p.inputs['Coat Weight'].default_value = 0.6
        p.inputs['Subsurface Weight'].default_value = 0.2
        tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.03; mr.inputs['From Max'].default_value = 0.04
        L.new(sep.outputs['Z'], mr.inputs['Value'])
        cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = M.hexc('#ffe7b8'); cr.color_ramp.elements[1].color = M.hexc(color)
        L.new(mr.outputs['Result'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color'])
    fin = M.principled(name + '.fin', color, rough=0.3); fn = fin.node_tree.nodes['Principled BSDF']
    fn.inputs['Alpha'].default_value = 0.75; fin.surface_render_method = 'BLENDED'; fin.use_backface_culling = False
    body = _sph(name + '.bodym', 0.05, (0, 0, 0), (0.75, 1.15, 0.9), bmat, g, coll); _outline(body, 0.003)
    ink = _mat('Fish.eye', '#0a0a0c', 0.05, coat=1.0)
    for sx in (-1, 1):
        e = _sph(name + '.eye', 0.013, (sx * 0.03, -0.035, 0.012), (0.6, 1, 1), _mat('Fish.white', '#ffffff', 0.2), g, coll, seg=10)
        _sph(name + '.pupil', 0.008, (sx * 0.006, -0.002, 0.0), (1, 1, 1), ink, e, coll, seg=8)
    tail = bpy.data.objects.new(name + '.tailp', None); link(tail, coll); tail.parent = g; tail.location = (0, 0.05, 0)
    for sx in (-1, 1):
        lobe = _sph(name + '.tail', 0.05, (sx * 0.012, 0.04, sx * 0.0), (0.12, 1.0, 0.75), fin, tail, coll)
        lobe.rotation_euler = (0, 0, sx * 0.35)
    dors = _sph(name + '.dorsal', 0.035, (0, 0.005, 0.045), (0.1, 1.0, 0.7), fin, g, coll); dors.rotation_euler = (-0.4, 0, 0)
    fins = []
    for sx in (-1, 1):
        pf = _sph(name + '.pec', 0.02, (sx * 0.035, -0.01, -0.02), (0.15, 1.0, 0.6), fin, g, coll); pf.rotation_euler = (0, 0, sx * 0.6); fins.append(pf)
    return dict(root=g, tail=tail, fins=fins)


def fish_pose(fd, f, t, pos, heading, pitch=0.0, speed=1.0):
    ph = len(fd['root'].name) * 1.3
    fd['root'].location = pos; fd['root'].rotation_euler = (pitch, 0.05 * math.sin(t * 3 + ph), heading)
    fd['tail'].rotation_euler = (0, 0, 0.45 * math.sin(t * (6 + 4 * speed) + ph))
    for i, pf in enumerate(fd['fins']):
        sx = -1 if i == 0 else 1
        pf.rotation_euler = (0, 0.4 * math.sin(t * 8 + ph + i), sx * 0.6); pf.keyframe_insert('rotation_euler', frame=f)
    fd['root'].keyframe_insert('location', frame=f); fd['root'].keyframe_insert('rotation_euler', frame=f)
    fd['tail'].keyframe_insert('rotation_euler', frame=f)


def water_material(name='BowlWater', tint='#9fd8ff'):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, N, L, p = M._new(name)
    p.inputs['Base Color'].default_value = M.hexc(tint); p.inputs['Roughness'].default_value = 0.02
    p.inputs['Transmission Weight'].default_value = 0.9; p.inputs['IOR'].default_value = 1.33
    p.inputs['Alpha'].default_value = 0.35
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    try: m.use_raytrace_refraction = True
    except Exception: pass
    return m


def fish_bowl(name, coll=None, r=0.36, water=0.8):
    """Big round goldfish bowl with a lip, gravel, plants, a small filter with a bubble stream and a rippling
    water surface. Origin = bowl bottom centre. Returns dict(root, surface (animate its mapping 'ripple' via
    the node 'Ripple' location keys), bubbles [objects], swim_centre (local), swim_r, water_z)."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    gl = bpy.data.materials.get('BowlGlass')
    if not gl:
        gl = M.principled('BowlGlass', '#f4fbff', rough=0.02, spec=1.0, coat=1.0)
        gl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.1
        gl.surface_render_method = 'BLENDED'; gl.use_backface_culling = False
    cz = r * 0.92
    # glass: sphere cut at the top, flattened bottom
    me = bpy.data.meshes.new(name + '.glass'); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > r * 0.62 or f.calc_center_median().z < -r * 0.9], context='FACES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    go = bpy.data.objects.new(name + '.glass', me); link(go, coll); go.parent = g; go.location = (0, 0, cz); me.materials.append(gl)
    lip = bpy.data.objects.new(name + '.lip', None)
    tor = bpy.data.meshes.new(name + '.lipm'); bm = bmesh.new()
    lr = math.sqrt(r * r - (r * 0.62) ** 2)
    for i in range(48):
        a = 2 * math.pi * i / 48
        for j in range(8):
            b = 2 * math.pi * j / 8
            bm.verts.new(((lr + 0.012 * math.cos(b)) * math.cos(a), (lr + 0.012 * math.cos(b)) * math.sin(a), r * 0.62 + 0.012 * math.sin(b)))
    bm.verts.ensure_lookup_table()
    for i in range(48):
        for j in range(8):
            a0 = i * 8 + j; a1 = ((i + 1) % 48) * 8 + j; b0 = i * 8 + (j + 1) % 8; b1 = ((i + 1) % 48) * 8 + (j + 1) % 8
            bm.faces.new((bm.verts[a0], bm.verts[a1], bm.verts[b1], bm.verts[b0]))
    bm.to_mesh(tor); bm.free()
    for p in tor.polygons: p.use_smooth = True
    lo = bpy.data.objects.new(name + '.lip', tor); link(lo, coll); lo.parent = g; lo.location = (0, 0, cz); tor.materials.append(gl)
    # water body (sphere cut at the water line) + rippling surface disc
    wz = -r + 2 * r * water * 0.78
    me = bpy.data.meshes.new(name + '.water'); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=r * 0.97)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > wz or f.calc_center_median().z < -r * 0.88], context='FACES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    wo = bpy.data.objects.new(name + '.water', me); link(wo, coll); wo.parent = g; wo.location = (0, 0, cz); me.materials.append(water_material())
    sm = bpy.data.materials.get(name + '.surf')
    if not sm:
        sm, N, L, p = M._new(name + '.surf')
        p.inputs['Base Color'].default_value = M.hexc('#bfe8ff'); p.inputs['Roughness'].default_value = 0.02
        p.inputs['Alpha'].default_value = 0.45; p.inputs['Coat Weight'].default_value = 1.0
        sm.surface_render_method = 'BLENDED'; sm.use_backface_culling = False
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'Ripple'
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; n.inputs['Detail'].default_value = 3
        L.new(mp.outputs['Vector'], n.inputs['Vector'])
        bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.35; L.new(n.outputs['Fac'], bu.inputs['Height'])
        L.new(bu.outputs['Normal'], p.inputs['Normal'])
    wr = math.sqrt(max(0.0, (r * 0.97) ** 2 - wz * wz))
    sf = P.cylinder(name + '.surface', wr, 0.004, (0, 0, cz + wz), sm, g, coll, seg=48)
    # gravel + plants + castle-free decor: a smooth stone and two plants
    rnd = random.Random(5)
    gm = [_mat('Gravel%d' % i, c, 0.6) for i, c in enumerate(('#f2e6c8', '#c9b48a', '#8fb1c9', '#e8a07a'))]
    gb = MeshBuilder(name + '.gravel')
    for i in range(160):
        a = rnd.random() * 6.28; rr = rnd.random() ** 0.5 * r * 0.62
        gb.box((0.025, 0.02, 0.016), (math.cos(a) * rr, math.sin(a) * rr, 0.035 + rnd.random() * 0.025), rnd.choice(gm), rot=(rnd.random(), rnd.random(), rnd.random()))
    gb.build(g, coll, bevel=0.006)
    pm = _mat('Plant.leaf', '#3fae5a', 0.5)
    for k, (px, py) in enumerate(((-0.14, 0.1), (0.15, 0.12))):
        for i in range(7):
            a = i * 0.9 + k
            P.tube(name + '.plant', [(px, py, 0.05), (px + 0.03 * math.cos(a), py + 0.03 * math.sin(a), 0.15 + 0.03 * (i % 3)),
                                     (px + 0.05 * math.cos(a), py + 0.05 * math.sin(a), 0.24 + 0.04 * (i % 3))], 0.009, pm, g, coll)
    # filter: small box hanging on the back rim with an outflow tube + bubbles
    fm = _mat('Filter', '#2d3c44', 0.4)
    fl = P.box(name + '.filter', (0.1, 0.06, 0.16), (0, r * 0.62, cz + r * 0.55), fm, g, coll, bevel=0.01)
    P.tube(name + '.ftube', [(0, r * 0.55, cz + r * 0.5), (0, r * 0.5, cz - r * 0.5)], 0.01, fm, g, coll)
    bub = []
    bubm = bpy.data.materials.get('Bubble') or M.principled('Bubble', '#ffffff', rough=0.02, coat=1.0)
    bubm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.6; bubm.surface_render_method = 'BLENDED'
    for i in range(10):
        bub.append(_sph(name + '.bub', 0.006 + 0.004 * (i % 3), (0, r * 0.47, cz - r * 0.5), (1, 1, 1), bubm, g, coll, seg=8))
    return dict(root=g, surface=sf, surf_mat=sm, bubbles=bub, swim_centre=Vector((0, 0, cz - r * 0.1)), swim_r=r * 0.55, water_z=cz + wz,
                bub_base=Vector((0, r * 0.47, cz - r * 0.5)), bub_top=cz + wz, cz=cz, r=r)


def bowl_anim(B, f, t):
    """Ripples + bubble stream for fish_bowl() (call per frame)."""
    mp = B['surf_mat'].node_tree.nodes['Ripple']
    mp.inputs['Location'].default_value = (0.03 * t, 0.02 * math.sin(t * 0.7), 0.25 * t)
    mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    span = B['bub_top'] - B['bub_base'].z
    for i, b in enumerate(B['bubbles']):
        u = (t * 0.45 + i / len(B['bubbles'])) % 1.0
        b.location = B['bub_base'] + Vector((0.01 * math.sin(t * 6 + i), -0.01 * u, u * span))
        b.keyframe_insert('location', frame=f)


def aviary(name, coll=None, size=(1.0, 0.55, 0.85), wood='#b9834f'):
    """Wooden-framed aviary with steel bars, three perches, a swing, seed cup and a lifting front shutter
    (dict['shutter'] object: animate location.z from 0 (closed) to size[2] (open)). Origin = bottom centre.
    Perch world points: dict['perches'] (local Vectors)."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    w, d, h = size
    wm = _mat(name + '.wood', wood, 0.5); steel = _mat('CageBar', '#d7dade', 0.3, metal=0.8)
    mb = MeshBuilder(name + '.frame')
    mb.box((w + 0.06, d + 0.06, 0.06), (0, 0, 0.03), wm); mb.box((w + 0.08, d + 0.08, 0.05), (0, 0, h + 0.025), wm)
    mb.box((w * 0.9, d * 0.9, 0.02), (0, 0, 0.065), _mat('Aviary.sand', '#e9d7a8', 0.9))
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((0.04, 0.04, h), (sx * w / 2, sy * d / 2, h / 2), wm)
    fr = mb.build(g, coll, bevel=0.006); _outline(fr, 0.006)
    bars = MeshBuilder(name + '.bars')
    n = int(w / 0.045)
    for i in range(1, n):
        x = -w / 2 + i * w / n
        bars.cyl(0.003, h - 0.06, (x, -d / 2, h / 2 + 0.03), steel, seg=6); bars.cyl(0.003, h - 0.06, (x, d / 2, h / 2 + 0.03), steel, seg=6)
    m = int(d / 0.045)
    for i in range(1, m):
        y = -d / 2 + i * d / m
        for sx in (-1, 1): bars.cyl(0.003, h - 0.06, (sx * w / 2, y, h / 2 + 0.03), steel, seg=6)
    bars.build(g, coll, bevel=0)
    pm = _mat('Perch', '#8a5a32', 0.6)
    perches = []
    for k, (y, z, x0, x1) in enumerate(((0.0, 0.35, -0.4, 0.05), (0.05, 0.55, -0.05, 0.42), (-0.05, 0.22, 0.1, 0.45))):
        P.cylinder(name + '.perch', 0.012, x1 - x0, ((x0 + x1) / 2, y, z), pm, g, coll, seg=10, rot=(0, math.radians(90), 0))
        perches.append(((x0, y, z + 0.012), (x1, y, z + 0.012)))
    # swing + seed cup + mirror toy
    P.tube(name + '.swing', [(-0.3, 0, h), (-0.3, 0, 0.62), (-0.18, 0, 0.62), (-0.18, 0, h)], 0.004, steel, g, coll)
    P.box(name + '.cup', (0.12, 0.06, 0.07), (0.3, -d / 2 + 0.05, 0.3), _mat('SeedCup', '#ff9f43', 0.4), g, coll, bevel=0.01)
    P.box(name + '.mirror', (0.08, 0.01, 0.1), (0.0, d / 2 - 0.05, 0.65), M.principled('Mirror', '#e8eef4', rough=0.02, metal=1.0), g, coll)
    # shutter (wooden slats) in front, moves up to open
    sh = MeshBuilder(name + '.shutter')
    for i in range(int(h / 0.06)):
        sh.box((w + 0.04, 0.025, 0.055), (0, 0, 0.06 + i * 0.06), _mat(name + '.slat', '#d9a46a', 0.5))
    sho = sh.build(g, coll, bevel=0.004); sho.location = (0, -d / 2 - 0.035, 0)
    return dict(root=g, shutter=sho, perches=perches, size=size)
