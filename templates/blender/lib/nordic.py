"""Nordic street pieces (new, 2026-11-20, finland-day-fine): birch trees, modern Finnish apartment/shop
blocks (white render + larch cladding + black-framed glazing), Finnish speed-limit sign (yellow disc, red ring),
blue info plaque, glass bus shelter with an image poster, red bike lane street strip.

    from lib import nordic as N
    N.birch('B1', (x, y, z), height=9, seed=3, coll=c)          -> root empty ('canopy' child empty for sway)
    N.modern_block('M1', origin, facing_deg, width, depth, floors, shop='KAHVILA', seed=1, coll=c)
    N.speed_sign('S50', '50', loc, rot_z, coll=c)
    N.bus_shelter('Shelter', loc, rot_z, poster_img='/abs/poster.png', coll=c)
All fronts face local -Y; origins at ground. Deterministic (seeded)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
from . import materials as M
from .core import link
from .props import MeshBuilder, box, cylinder, text, _kitmats, stripes

FONT_B = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
FONT_D = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'


def _m(name, fn):
    return bpy.data.materials.get(name) or fn()


# ---------------------------------------------------------------- birch

def birch_bark():
    def mk():
        m, N, L, p = M._new('BirchBark')
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (3.0, 3.0, 22.0)
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 4
        n.inputs['Roughness'].default_value = 0.6
        L.new(mp.outputs['Vector'], n.inputs['Vector'])
        cr = N.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.36; cr.color_ramp.elements[0].color = M.hexc('#25211d')
        cr.color_ramp.elements[1].position = 0.40; cr.color_ramp.elements[1].color = M.hexc('#efede6')
        L.new(n.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.7
        return m
    return _m('BirchBark', mk)


def leaf_mats():
    out = []
    for i, (c, s) in enumerate((('#78a83a', '#a8d060'), ('#8fbc45', '#c4e070'), ('#5f9230', '#8cbc48'))):
        nm = f'BirchLeaf{i}'
        if nm in bpy.data.materials: out.append(bpy.data.materials[nm]); continue
        m, N, L, p = M._new(nm)
        tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.0
        L.new(tc.outputs['Object'], n.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(n.outputs['Fac'], mx.inputs['Factor'])
        mx.inputs[6].default_value = M.hexc(c); mx.inputs[7].default_value = M.hexc(s)
        L.new(mx.outputs[2], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.6; p.inputs['Sheen Weight'].default_value = 0.4
        p.inputs['Subsurface Weight'].default_value = 0.15
        out.append(m)
    return out


def _blob_mesh(name, seed):
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        d = v.co.normalized()
        k = 1 + 0.12 * math.sin(4 * d.x + ph[0]) * math.sin(5 * d.y + ph[1]) + 0.1 * math.sin(7 * d.z + ph[2]) \
            + 0.06 * math.sin(11 * d.x + 9 * d.z + ph[3])
        v.co = d * k
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _leaf_mesh(v, height):
    nm = f'BirchLeaves{v}'
    if nm in bpy.data.meshes: return bpy.data.meshes[nm]
    rnd = random.Random(100 + v); H = 10.0
    verts, faces, mids = [], [], []
    clusters = []
    for k in range(16):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.2, 1.5); z = H * rnd.uniform(0.05, 0.55)
        clusters.append((Vector((math.cos(a) * r, math.sin(a) * r, z)), rnd.uniform(0.55, 0.95)))
    for c, cr in clusters:
        n = 150
        for i in range(n):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * cr * rnd.random() ** 0.4
            d.z *= 1.3
            p = c + d - Vector((0, 0, 0.35 * (d.x * d.x + d.y * d.y)))   # drooping skirt
            s = rnd.uniform(0.09, 0.15)
            q = Euler((rnd.uniform(-1.2, 1.2), rnd.uniform(-1.2, 1.2), rnd.uniform(0, 6.28))).to_matrix()
            base = len(verts)
            for lv in ((0, -s, 0), (s * 0.55, 0, 0), (0, s, 0), (-s * 0.55, 0, 0)):
                verts.append(p + q @ Vector(lv))
            faces.append((base, base + 1, base + 2, base + 3)); mids.append(rnd.randrange(3))
    me = bpy.data.meshes.new(nm); me.from_pydata([tuple(v_) for v_ in verts], [], faces)
    for m in leaf_mats(): me.materials.append(m)
    for p, mi in zip(me.polygons, mids): p.material_index = mi
    return me


def birch(name, loc, height=9.0, seed=1, coll=None, lean=None):
    rnd = random.Random(seed)
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc
    bark = birch_bark(); leaves = leaf_mats()
    lx, ly = lean if lean else (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4))
    # trunk: tapered NURBS tube
    cu = bpy.data.curves.new(name + '.trunk', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.16; cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); pts = 5; sp.points.add(pts - 1)
    for i, p in enumerate(sp.points):
        u = i / (pts - 1)
        p.co = (lx * u * u + 0.08 * math.sin(u * 5 + seed), ly * u * u + 0.06 * math.cos(u * 4 + seed), u * height * 0.92, 1)
        p.radius = 1.05 - 0.75 * u
    sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 8
    cu.materials.append(bark)
    tr = bpy.data.objects.new(name + '.trunk', cu); link(tr, coll); tr.parent = g
    canopy = bpy.data.objects.new(name + '.canopy', None); link(canopy, coll); canopy.parent = g
    canopy.location = (lx * 0.5, ly * 0.5, height * 0.42); canopy.scale = (height / 10,) * 3
    dark = M.principled('BirchTwig', '#3a3530', rough=0.8) if 'BirchTwig' not in bpy.data.materials else bpy.data.materials['BirchTwig']
    # branches
    for k in range(5):
        a = rnd.uniform(0, 6.28); z0 = height * rnd.uniform(0.45, 0.75)
        bcu = bpy.data.curves.new(name + '.br', 'CURVE'); bcu.dimensions = '3D'; bcu.bevel_depth = 0.035
        s2 = bcu.splines.new('POLY'); s2.points.add(2)
        ln = rnd.uniform(1.2, 2.0)
        s2.points[0].co = (lx * (z0 / height) ** 2, ly * (z0 / height) ** 2, z0, 1)
        s2.points[1].co = (math.cos(a) * ln * 0.6, math.sin(a) * ln * 0.6, z0 + ln * 0.5, 1)
        s2.points[2].co = (math.cos(a) * ln, math.sin(a) * ln, z0 + ln * 0.6, 1)
        s2.points[2].radius = 0.4
        bcu.materials.append(bark)
        bo = bpy.data.objects.new(name + '.br', bcu); link(bo, coll); bo.parent = g
    # canopy: thousands of small leaf cards in airy clusters (shared mesh per variant)
    me = _leaf_mesh(seed % 4, height)
    o = bpy.data.objects.new(name + '.leaf', me); link(o, coll); o.parent = canopy
    o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    g['canopy'] = canopy.name
    return g


def sway(tree_root, frames, fps, amp=0.02, freq=0.4, phase=0.0):
    c = bpy.data.objects[tree_root['canopy']]
    for f in frames:
        t = (f - 1) / fps
        c.rotation_euler = (amp * math.sin(t * freq * 6.28 + phase), amp * 0.7 * math.sin(t * freq * 5.1 + phase * 1.7), 0)
        c.keyframe_insert('rotation_euler', frame=f)

# ---------------------------------------------------------------- modern Finnish block

def nordic_mats():
    K = _kitmats()
    def g(name, fn):
        return bpy.data.materials.get(name) or fn()
    tex = None
    try:
        from . import library as LIB
        tex = LIB.texture_dir('painted_plaster_wall')
    except Exception:
        pass
    mats = dict(
        render=g('NB.render', lambda: M.textured('NB.render', tex, 0.35, tint='#f4f2ee', tint_amount=0.6, normal_strength=0.3) if tex else M.principled('NB.render', '#f2f0ea', rough=0.8)),
        grey=g('NB.grey', lambda: M.textured('NB.grey', tex, 0.35, tint='#9fa6ad', tint_amount=0.7, normal_strength=0.3) if tex else M.principled('NB.grey', '#a0a6ac', rough=0.8)),
        larch=g('NB.larch', lambda: stripes('NB.larch', '#b98a58', '#a5784a', 0.045, 'X', 0.7)),
        larch2=g('NB.larch2', lambda: stripes('NB.larch2', '#b98a58', '#a5784a', 0.045, 'Y', 0.7)),
        dark=g('NB.dark', lambda: M.principled('NB.dark', '#22252a', rough=0.45, metal=0.3)),
        glass=g('NB.glass', lambda: M.principled('NB.glass', '#2b3c4e', rough=0.04, coat=1.0, spec=1.0)),
        glasslit=g('NB.glasslit', lambda: M.emissive('NB.glasslit', '#ffd9a8', 1.2, base='#3a3026')),
        ceil=K['ceil'], shopglass=K['shopglass'],
        rail=g('NB.rail', lambda: M.principled('NB.rail', '#9fc3d6', rough=0.05, coat=1.0, spec=1.0)),
        shop=K['warm'], shelf=K['shelf'], white=K['white'], steel=K['steel'],
        accent_teal=g('NB.teal', lambda: M.principled('NB.teal', '#2f8f8a', rough=0.5)),
        accent_blue=g('NB.blue', lambda: M.principled('NB.blue', '#3b6ea5', rough=0.5)),
        accent_ochre=g('NB.ochre', lambda: M.principled('NB.ochre', '#d9a441', rough=0.5)),
    )
    return mats


def modern_block(name, origin, facing_deg, width, depth, floors, shop=None, seed=1, coll=None, floor_h=3.0,
                 cladding='render', accent='teal', lit=0.15, sign_color='#20242a'):
    """Modern Finnish block: flat roof + dark parapet, a ground-floor shop with big glazing, lit interior,
    shelves and a fascia sign; upper floors with black-framed windows, a vertical larch-clad bay, recessed
    glass-railed balconies and coloured balcony panels. Front = local -Y, origin = front-centre at ground."""
    rnd = random.Random(seed); X = nordic_mats()
    g = bpy.data.objects.new(name, None); link(g, coll)
    g.location = origin; g.rotation_euler = (0, 0, math.radians(facing_deg))
    wall = X[cladding]; acc = X['accent_' + accent]
    gh = 3.6; H = gh + (floors - 1) * floor_h + 0.6
    mb = MeshBuilder(name + '.geo')
    mb.box((width, depth, H - gh), (0, depth / 2, gh + (H - gh) / 2), wall)
    sw = width - 1.2; ID = 3.2  # shop interior depth
    if shop:
        mb.box((width, depth - ID, gh), (0, ID + (depth - ID) / 2, gh / 2), X['grey'])
        mb.box((sw, ID, 0.1), (0, ID / 2, 0.05), X['white'])                      # interior floor
        mb.box((sw, ID, 0.1), (0, ID / 2, gh - 0.55), X['white'])                 # ceiling
        mb.box((sw, 0.1, gh), (0, ID - 0.05, gh / 2), X['larch2'])               # warm timber back wall
        for k in range(3): mb.box((sw * 0.9, 0.12, 0.04), (0, 0.8 + k * 0.9, gh - 0.62), X['ceil'])  # light strips
        for sx in (-1, 1): mb.box((0.3, ID, gh), (sx * (width / 2 - 0.15), ID / 2, gh / 2), X['grey'])
        for k in range(int(sw / 1.5)):  # shelves / counter seen through the glass
            x = -sw / 2 + 0.8 + k * 1.5
            mb.box((1.1, 0.35, 1.7), (x, ID - 0.35, 0.95), X['shelf'])
            for j in range(4):
                for r in range(3):
                    mb.box((0.2, 0.22, 0.22), (x - 0.38 + j * 0.25, ID - 0.55, 0.45 + r * 0.5), rnd.choice(_prod_mats()))
        mb.box((sw * 0.4, 0.6, 1.0), (sw * 0.15, 1.4, 0.5), X['white'])           # counter
        glazing = X['shopglass']
    else:
        mb.box((width, depth - 0.6, gh), (0, depth / 2 + 0.3, gh / 2), X['grey'])
        glazing = X['glass']
    mb.box((width + 0.1, 0.5, 0.35), (0, 0.0, gh - 0.1), X['dark'])          # slab edge
    mb.box((width + 0.2, depth + 0.2, 0.35), (0, depth / 2, H + 0.17), X['dark'])  # parapet cap
    # larch bay
    bay_x = rnd.choice((-1, 1)) * width * 0.28; bay_w = min(3.2, width * 0.24)
    mb.box((bay_w, 0.25, H - gh - 0.2), (bay_x, -0.1, gh + (H - gh) / 2), X['larch'])
    # ground floor glazing with mullions
    mb.box((sw, 0.04, gh - 0.9), (0, 0.32, 0.2 + (gh - 0.9) / 2), glazing)
    n_m = int(sw / 1.6)
    for k in range(n_m + 1):
        mb.box((0.08, 0.12, gh - 0.9), (-sw / 2 + k * sw / n_m, 0.3, 0.2 + (gh - 0.9) / 2), X['dark'])
    mb.box((sw, 0.14, 0.1), (0, 0.3, gh - 0.7), X['dark']); mb.box((sw, 0.3, 0.2), (0, 0.25, 0.1), X['dark'])
    # upper floors
    bays = max(3, int(width / 2.6)); bw = width / bays
    for fl in range(1, floors):
        z0 = gh + (fl - 1) * floor_h
        for b in range(bays):
            x = -width / 2 + bw * (b + 0.5)
            if abs(x - bay_x) < bay_w / 2 + 0.3:
                ww, wh = bay_w * 0.5, floor_h * 0.62  # narrow window in the larch bay
                mb.box((ww, 0.05, wh), (bay_x, -0.24, z0 + floor_h * 0.5), X['glasslit'] if rnd.random() < lit else X['glass'])
                mb.box((ww + 0.1, 0.08, 0.08), (bay_x, -0.26, z0 + floor_h * 0.5 + wh / 2), X['dark'])
                continue
            balcony = (b + fl + seed) % 3 == 0
            ww, wh = bw * (0.7 if balcony else 0.55), floor_h * (0.78 if balcony else 0.6)
            wz = z0 + floor_h * (0.44 if balcony else 0.5)
            gm = X['glasslit'] if rnd.random() < lit else X['glass']
            mb.box((ww, 0.05, wh), (x, -0.01, wz), gm)
            for sx in (-1, 1): mb.box((0.07, 0.1, wh + 0.07), (x + sx * ww / 2, -0.04, wz), X['dark'])
            mb.box((ww, 0.1, 0.07), (x, -0.04, wz + wh / 2), X['dark']); mb.box((ww + 0.1, 0.18, 0.06), (x, -0.08, wz - wh / 2), X['dark'])
            mb.box((0.05, 0.08, wh), (x + ww * 0.18, -0.04, wz), X['dark'])
            if balcony:
                bz = z0 + 0.1
                mb.box((bw * 0.95, 1.2, 0.16), (x, -0.6, bz), X['white'])
                mb.box((bw * 0.95, 0.04, 1.0), (x, -1.18, bz + 0.58), X['rail'])
                mb.box((bw * 0.95, 0.06, 0.06), (x, -1.18, bz + 1.1), X['dark'])
                for sx in (-1, 1): mb.box((0.05, 1.2, 1.0), (x + sx * bw * 0.47, -0.6, bz + 0.58), acc)
    mb.build(g, coll, bevel=0.02)
    if shop:
        sg = bpy.data.objects.new(name + '.sign', None); link(sg, coll); sg.parent = g; sg.location = (0, -0.2, gh - 0.42)
        tm = M.principled(name + '.signm', sign_color, rough=0.4)
        text(name + '.signt', shop, 0.42, tm, (0, -0.02, 0), parent=sg, coll=coll, extrude=0.03, font=FONT_B)
    return g


def _prod_mats():
    from .props import _products
    return _products()

# ---------------------------------------------------------------- signs, shelter

def speed_sign(name, value='50', loc=(0, 0, 0), rot_z=0.0, coll=None, size=0.75, pole_h=2.3):
    """Finnish speed limit: yellow disc, red ring, black numerals; front = local -Y."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot_z)
    grey = bpy.data.materials.get('NB.pole') or M.principled('NB.pole', '#8c9298', rough=0.35, metal=0.7)
    cylinder(name + '.pole', 0.04, pole_h, (0, 0.05, pole_h / 2), grey, g, coll, seg=16)
    r = size / 2; zc = pole_h + r * 0.9
    red = bpy.data.materials.get('NB.red') or M.principled('NB.red', '#d4202a', rough=0.35, coat=0.4)
    yel = bpy.data.materials.get('NB.yel') or M.principled('NB.yel', '#ffd21f', rough=0.35, coat=0.4)
    blk = bpy.data.materials.get('NB.blk') or M.principled('NB.blk', '#121214', rough=0.4)
    cylinder(name + '.ring', r, 0.03, (0, 0, zc), red, g, coll, seg=48, rot=(math.pi / 2, 0, 0))
    cylinder(name + '.disc', r * 0.78, 0.034, (0, 0, zc), yel, g, coll, seg=48, rot=(math.pi / 2, 0, 0))
    cylinder(name + '.back', r * 1.01, 0.02, (0, 0.02, zc), grey, g, coll, seg=48, rot=(math.pi / 2, 0, 0))
    t = text(name + '.num', value, r * 0.95, blk, (0, -0.021, zc - r * 0.02), parent=g, coll=coll, extrude=0.004, font=FONT_D)
    g['text'] = t.name
    return g


def plaque(name, body, loc, rot_z=0.0, coll=None, w=1.6, h=0.7, pole_h=2.0, bg='#1f5aa6', fg='#ffffff', size=0.2):
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot_z)
    grey = bpy.data.materials.get('NB.pole') or M.principled('NB.pole', '#8c9298', rough=0.35, metal=0.7)
    for sx in (-1, 1): cylinder(name + '.pole', 0.035, pole_h + h, (sx * w * 0.35, 0.04, (pole_h + h) / 2), grey, g, coll, seg=12)
    bm_ = M.principled(name + '.bg', bg, rough=0.4, coat=0.3)
    box(name + '.board', (w, 0.04, h), (0, 0, pole_h + h / 2), M.principled(name + '.edge', fg, rough=0.4), g, coll, bevel=0.02)
    box(name + '.face', (w - 0.08, 0.05, h - 0.08), (0, -0.003, pole_h + h / 2), bm_, g, coll, bevel=0.015)
    t = text(name + '.t', body, size, M.principled(name + '.fg', fg, rough=0.4), (0, -0.03, pole_h + h / 2), parent=g, coll=coll,
             extrude=0.003, font=FONT_B)
    return g


def image_mat(name, path, emission=0.0):
    m, N, L, p = M._new(name)
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    t.interpolation = 'Cubic'
    L.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.35
    if emission:
        L.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emission
    return m


def image_plane(name, path, w, h, loc, rot=(0, 0, 0), parent=None, coll=None, emission=0.0):
    """Upright plane facing local -Y showing an image (UV 0..1)."""
    me = bpy.data.meshes.new(name)
    vs = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(image_mat(name + '.m', path, emission))
    o = bpy.data.objects.new(name, me); link(o, coll); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o


def bus_shelter(name, loc, rot_z=0.0, poster_img=None, coll=None, w=3.6, d=1.5, h=2.5):
    """Glass bus shelter (back + side panes, dark frame, slim roof, bench) with a lit poster panel at one end
    (poster faces local -Y, i.e. the street side when rotated so -Y points at the road)."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot_z)
    X = nordic_mats()
    gl = bpy.data.materials.get('NB.shelterglass')
    if not gl:
        gl = M.principled('NB.shelterglass', '#cfe6f0', rough=0.03, spec=1.0); gl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.22
        gl.surface_render_method = 'DITHERED'
    mb = MeshBuilder(name + '.frame')
    mb.box((w + 0.2, d + 0.2, 0.12), (0, 0, h), X['dark'])
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((0.08, 0.08, h), (sx * w / 2, sy * d / 2, h / 2), X['dark'])
    mb.box((w * 0.7, 0.4, 0.06), (-w * 0.1, d / 2 - 0.3, 0.48), X['larch2'])
    mb.box((0.06, 0.3, 0.45), (-w * 0.4, d / 2 - 0.3, 0.24), X['dark']); mb.box((0.06, 0.3, 0.45), (w * 0.2, d / 2 - 0.3, 0.24), X['dark'])
    mb.build(g, coll, bevel=0.01)
    box(name + '.back', (w, 0.02, h - 0.3), (0, d / 2, h / 2 + 0.1), gl, g, coll)
    box(name + '.side', (0.02, d, h - 0.3), (-w / 2, 0, h / 2 + 0.1), gl, g, coll)
    if poster_img:
        pw, ph = 1.2, 1.78
        px = w / 2 - pw / 2 - 0.15
        box(name + '.pframe', (pw + 0.16, 0.12, ph + 0.16), (px, d / 2 + 0.06, h / 2 + 0.05), X['dark'], g, coll, bevel=0.02)
        # poster faces the street (local -Y), lit like a city-light panel; a copy faces the pavement (+Y)
        image_plane(name + '.poster', poster_img, pw, ph, (px, d / 2 - 0.005, h / 2 + 0.05), (0, 0, 0), g, coll, emission=0.5)
        image_plane(name + '.posterB', poster_img, pw, ph, (px, d / 2 + 0.125, h / 2 + 0.05), (0, 0, math.pi), g, coll, emission=0.5)
    return g
