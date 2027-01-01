"""Swiss Guinea Pig: the two locations (cosy Swiss home with an alpine window view; pet-care / matching shop),
built on the shared set recipes (home_living_room, shop_interior) + templates/blender/lib/pets.py + guinea_pig.py.
Everything here is static set dressing plus the animatable parts the film script keys per frame."""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise
from lib import core, materials as M, library as LIB, props as P, pets as PT, ink as INK
from lib.props import MeshBuilder
import sets as SETS

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ASSETS = os.path.join(FILM, 'assets')
F_BOLD = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'
F_BLACK = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
F_COND = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'


def mat(name, col, rough=0.5, **kw):
    return bpy.data.materials.get(name) or M.principled(name, col, rough=rough, **kw)


def txt(name, body, size, col, loc, parent, coll, font=F_BOLD, extrude=0.001, align='CENTER', emit=0.0):
    m = bpy.data.materials.get('T.' + col) or (M.emissive('T.' + col, col, emit, base=col) if emit else M.principled('T.' + col, col, rough=0.6))
    return P.text(name, body, size, m, loc, parent=parent, coll=coll, extrude=extrude, font=font, align=align)


def card(name, size, bg, lines, coll, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), border=None, thick=0.006):
    """Printed card / sign facing -Y: lines = [(text, size, colour, (x, z), font)]. Returns root Empty."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.parent = parent; g.location = loc; g.rotation_euler = rot
    b = P.box(name + '.bg', (size[0], thick, size[1]), (0, 0, 0), mat(name + '.bgm', bg, 0.7), g, coll, bevel=min(0.01, size[0] * 0.04))
    if border:
        P.box(name + '.bd', (size[0] * 1.04, thick * 0.6, size[1] * 1.04), (0, thick * 0.3, 0), mat(name + '.bdm', border, 0.5), g, coll)
    for i, ln in enumerate(lines):
        t, s, c, (x, z) = ln[:4]; f = ln[4] if len(ln) > 4 else F_BOLD
        txt(f'{name}.l{i}', t, s, c, (x, -thick / 2 - 0.0015, z), g, coll, font=f)
    return g


def image_plane(name, path, w, h, coll, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), emit=0.0):
    """Photo / printed image (front = -Y)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); core.link(o, coll); o.parent = parent; o.location = loc; o.rotation_euler = rot
    m = bpy.data.materials.get('Img.' + os.path.basename(path))
    if not m:
        m, N, L, p = M._new('Img.' + os.path.basename(path))
        it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(path, check_existing=True)
        L.new(it.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.35
        if emit:
            L.new(it.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    me.materials.append(m)
    return o


def photo(name, variant, w, coll, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), frame='#f6efe2', caption=None, cap_col='#3a2a20'):
    """Polaroid-style pig photo (assets/photo_<variant>.png) with optional caption under it."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.parent = parent; g.location = loc; g.rotation_euler = rot
    h = w * 1.22
    P.box(name + '.pf', (w, 0.006, h), (0, 0.003, 0), mat('Polaroid.' + frame, frame, 0.6), g, coll, bevel=0.003)
    image_plane(name + '.img', os.path.join(ASSETS, f'photo_{variant}.png'), w * 0.86, w * 0.86, coll, g, (0, -0.0015, h * 0.08))
    if caption:
        txt(name + '.cap', caption, w * 0.13, cap_col, (0, -0.0015, -h * 0.4), g, coll, font=F_BOLD)
    return g

# ------------------------------------------------------------------ alpine view

def alpine_view(coll, centre_x=1.6, y0=7.0):
    """Meadow with pines, a chalet and snowy peaks seen through the back window."""
    rnd = random.Random(21)
    # snowy mountains: displaced grid, snow by height + slope (object space)
    me = bpy.data.meshes.new('Alps'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=90, y_segments=40, size=0.5)
    for v in bm.verts:
        x = v.co.x * 260; y = v.co.y * 80
        n = noise.noise(Vector((x * 0.012, y * 0.02, 0.3)), noise_basis='PERLIN_ORIGINAL')
        ridge = 1 - abs(noise.noise(Vector((x * 0.02 + 3, y * 0.03, 1.1))))
        h = 38 * ridge ** 2.2 + 14 * n + 10 * max(0, 1 - abs(x - 20) / 70) * 2.0
        v.co = Vector((x, y, max(-2, h * (0.4 + 0.6 * (y + 40) / 80))))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    alps = bpy.data.objects.new('Alps', me); core.link(alps, coll); alps.location = (centre_x, y0 + 150, -6)
    m, N, L, p = M._new('AlpsMat')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 10.0
    L.new(nz.outputs['Fac'], add.inputs[0]); L.new(sep.outputs['Z'], add.inputs[2])
    geo = N.new('ShaderNodeNewGeometry'); sn = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sn.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 22; mr.inputs['From Max'].default_value = 26; L.new(add.outputs[0], mr.inputs['Value'])
    sl = N.new('ShaderNodeMapRange'); sl.inputs['From Min'].default_value = 0.55; sl.inputs['From Max'].default_value = 0.75; L.new(sn.outputs['Z'], sl.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mul.inputs[0]); L.new(sl.outputs['Result'], mul.inputs[1])
    rock = N.new('ShaderNodeValToRGB'); rock.color_ramp.elements[0].color = M.hexc('#5d6b7a'); rock.color_ramp.elements[1].color = M.hexc('#8a8f9a')
    L.new(nz.outputs['Fac'], rock.inputs['Fac'])
    low = N.new('ShaderNodeMapRange'); low.inputs['From Min'].default_value = 6; low.inputs['From Max'].default_value = 12; L.new(add.outputs[0], low.inputs['Value'])
    mg = N.new('ShaderNodeMix'); mg.data_type = 'RGBA'; L.new(low.outputs['Result'], mg.inputs['Factor'])
    mg.inputs[6].default_value = M.hexc('#4f7a3a'); L.new(rock.outputs['Color'], mg.inputs[7])
    ms = N.new('ShaderNodeMix'); ms.data_type = 'RGBA'; L.new(mul.outputs[0], ms.inputs['Factor'])
    L.new(mg.outputs[2], ms.inputs[6]); ms.inputs[7].default_value = M.hexc('#f4f8ff')
    L.new(ms.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.8
    me.materials.append(m)
    # meadow hills (green, gentle) between the house and the peaks
    me2 = bpy.data.meshes.new('Meadow'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=40, y_segments=20, size=0.5)
    for v in bm.verts:
        x = v.co.x * 120; y = v.co.y * 60
        h = 4 * noise.noise(Vector((x * 0.03, y * 0.05, 2.0))) + (y + 30) * 0.12
        v.co = Vector((x, y, h))
    bm.to_mesh(me2); bm.free()
    for p in me2.polygons: p.use_smooth = True
    md = bpy.data.objects.new('Meadow', me2); core.link(md, coll); md.location = (centre_x, y0 + 32, -5.5)
    gm = bpy.data.materials.get('MeadowMat') or M.principled('MeadowMat', '#6fae4a', rough=0.85)
    me2.materials.append(gm)
    # pines + a chalet on the meadow (library models)
    for i in range(46):
        x = centre_x + rnd.uniform(-34, 34); y = y0 + rnd.uniform(6, 50)
        if abs(x - centre_x) < 4 and y < y0 + 14: continue
        z = -5.5 + 4 * noise.noise(Vector(((x - centre_x) * 0.03, (y - y0 - 32) * 0.05, 2.0))) + ((y - y0 - 32) + 30) * 0.12
        s = rnd.uniform(3.0, 5.5)
        LIB.import_model(rnd.choice(['nature.tree_pineTallA_detailed', 'nature.tree_pineTallB_detailed', 'nature.tree_pineDefaultA', 'nature.tree_pineRoundC']),
                         location=(x, y, z - 0.3), rotation=(0, 0, rnd.random() * 6), scale=s, coll=coll)
    ch = chalet('Chalet', coll); ch.location = (centre_x + 12, y0 + 34, -1.6); ch.rotation_euler = (0, 0, math.radians(-20))
    ch2 = chalet('Chalet2', coll, wall='#f1e2c8'); ch2.location = (centre_x - 9, y0 + 28, -2.0); ch2.rotation_euler = (0, 0, math.radians(15)); ch2.scale = (0.8,) * 3
    return alps


def chalet(name, coll, wall='#e9d6b4', wood='#8a5230', roof='#5a3424'):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    mb = MeshBuilder(name + '.geo'); wm = mat(name + '.w', wall, 0.7); dm = mat(name + '.d', wood, 0.6); rm = mat(name + '.r', roof, 0.7)
    win = mat('Chalet.win', '#2a3a4a', 0.2, coat=1.0); red = mat('Chalet.flowers', '#e8343a', 0.6)
    mb.box((5, 4, 2.4), (0, 0, 1.2), wm); mb.box((5.1, 4.1, 2.0), (0, 0, 3.4), dm)
    for sx in (-1, 1): mb.box((3.4, 5.2, 0.25), (sx * 1.45, 0, 4.9), rm, rot=(0, -sx * math.radians(32), 0))
    for k in range(4): mb.box((5.0 * (1 - k / 4.2), 0.1, 0.4), (0, -2.05, 4.55 + k * 0.4), dm)
    mb.box((5.6, 0.8, 0.12), (0, -2.4, 2.45), dm)                         # balcony
    for i in range(14): mb.box((0.06, 0.06, 0.7), (-2.7 + i * 0.415, -2.75, 2.8), dm)
    mb.box((5.6, 0.08, 0.08), (0, -2.75, 3.15), dm)
    for x in (-1.4, 0.0, 1.4):
        mb.box((0.7, 0.05, 0.8), (x, -2.03, 1.3), win); mb.box((0.8, 0.3, 0.18), (x, -2.15, 0.85), red)
        mb.box((0.6, 0.05, 0.7), (x, -2.08, 3.5), win)
    mb.build(g, coll, bevel=0.03)
    return g


def dining_table(name, coll, xy, top=0.78, size=(1.25, 0.8)):
    wm = mat('Dining.wood', '#a8703e', 0.45); mb = MeshBuilder(name)
    mb.box((size[0], size[1], 0.06), (xy[0], xy[1], top - 0.03), wm)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((0.07, 0.07, top - 0.06), (xy[0] + sx * (size[0] / 2 - 0.08), xy[1] + sy * (size[1] / 2 - 0.08), (top - 0.06) / 2), wm)
    mb.box((size[0] * 0.7, size[1] * 0.5, 0.004), (xy[0], xy[1], top + 0.002), mat('Dining.runner', '#d63b3b', 0.8))
    o = mb.build(None, coll, bevel=0.01); INK.hull(o, 0.008); return o


def chair(name, coll, xy, yaw, seat=0.48):
    """Wooden chair (front = -Y before yaw). Returns root Empty (animate location to pull it out)."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = (xy[0], xy[1], 0); g.rotation_euler = (0, 0, yaw)
    wm = mat('Chair.wood', '#8a5a34', 0.5); mb = MeshBuilder(name + '.geo')
    mb.box((0.46, 0.44, 0.05), (0, 0, seat), wm)
    mb.box((0.44, 0.4, 0.04), (0, 0, seat + 0.04), mat('Chair.cushion', '#3f7a4a', 0.8))
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((0.045, 0.045, seat), (sx * 0.19, sy * 0.18, seat / 2), wm)
        mb.box((0.045, 0.045, 0.5), (sx * 0.19, 0.2, seat + 0.25), wm)
    for k in range(3): mb.box((0.38, 0.03, 0.06), (0, 0.2, seat + 0.18 + k * 0.13), wm)
    o = mb.build(g, coll, bevel=0.008); INK.hull(o, 0.006); return g


def side_table(name, coll, xy, top=0.72):
    wm = mat('SideT.wood', '#b07a46', 0.5); mb = MeshBuilder(name)
    mb.box((0.5, 0.45, 0.04), (xy[0], xy[1], top - 0.02), wm)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.box((0.04, 0.04, top - 0.04), (xy[0] + sx * 0.2, xy[1] + sy * 0.18, (top - 0.04) / 2), wm)
    mb.box((0.44, 0.38, 0.02), (xy[0], xy[1], 0.25), wm)
    o = mb.build(None, coll, bevel=0.006); INK.hull(o, 0.006); return o

# ------------------------------------------------------------------ HOME

def _strip_faces(obj, test):
    """Delete faces of a merged recipe mesh (used to remove the recipe's back door + window sky card)."""
    bm = bmesh.new(); bm.from_mesh(obj.data)
    mats = [m.name if m else '' for m in obj.data.materials]
    kill = [f for f in bm.faces if test(f, mats[f.material_index] if f.material_index < len(mats) else '')]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(obj.data); bm.free()


PX = 0.35  # pen centre x


def build_home(T=None):
    """Swiss living room. Returns dict of marks + animatable parts."""
    S = SETS.home_living_room(wall='#f3e6cf', sofa='#c0392b', time='day', ink=False, coll_name='Home')
    c = S['coll']
    geo = bpy.data.objects['LR.geo']
    def kill(f, mname):
        cen = f.calc_center_median()
        if mname == 'LR.sky': return True
        if mname == 'LR.door': return True
        if mname == 'LR.trim' and 1.65 < cen.x < 2.95 and cen.y > 5.35 and all(v.co.z < 2.25 for v in f.verts) and all(1.7 < v.co.x < 2.9 for v in f.verts): return True
        return False
    _strip_faces(geo, kill)
    # remove the TV, coffee table, rug (replaced by the habitat + dining nook)
    doomed = set()
    for o in list(c.all_objects):
        if o.parent is None and any(k in o.name for k in ('television', 'tableCoffee', 'rugRectangle')):
            doomed.update([o.name] + [ch.name for ch in o.children_recursive])
    for n in doomed:
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    # warm Swiss pine interior: wainscot panelling, ceiling beams, window shutters + flower box outside
    pine = M.textured('Home.pine', SETS._tex('Planks037B'), 0.6, tint='#d9a066', tint_amount=0.55, normal_strength=0.4)
    beam = mat('Home.beam', '#8a5a34', 0.55)
    mb = MeshBuilder('Home.wood')
    mb.box((6.9, 0.04, 1.0), (0, 5.37, 0.5), pine)                      # back wainscot (window starts at 0.9)
    for sx in (-1, 1): mb.box((0.04, 5.4 + 5, 1.0), (sx * 3.38, (5.5 - 5) / 2, 0.5), pine)
    mb.box((6.9, 0.07, 0.07), (0, 5.33, 1.02), beam)
    for sx in (-1, 1): mb.box((0.07, 10.4, 0.07), (sx * 3.34, 0.25, 1.02), beam)
    for i in range(6): mb.box((0.16, 10.5, 0.2), (-3.0 + i * 1.2, 0.25, 2.8), beam)  # ceiling beams
    mb.box((7.0, 0.16, 0.2), (0, 5.3, 2.8), beam)
    for sx in (-1, 1): mb.box((0.55, 0.05, 1.6), (1.6 + sx * 1.42, 5.62, 1.65), mat('Home.shutter', '#3f7a4a', 0.55))   # green shutters outside
    mb.box((2.3, 0.3, 0.22), (1.6, 5.75, 0.8), mat('Home.flowerbox', '#7a4a2a', 0.6))
    rr = random.Random(3)
    for i in range(16):
        mb.box((0.1, 0.1, 0.1), (0.55 + i * 0.14, 5.75 + rr.uniform(-0.06, 0.06), 0.95 + rr.uniform(0, 0.06)), mat('Home.geranium%d' % (i % 2), ['#e8343a', '#ff6f91'][i % 2], 0.6))
    mb.build(None, c, bevel=0.01)
    # outside wall skin around the window (so the view isn't into a void around the frame)
    P.box('Home.outerwall', (7.2, 0.1, 3.2), (0, 5.62, 1.45), mat('Home.outer', '#f1e4cc', 0.8), None, c).hide_render = True
    alpine_view(c, 1.6, 6.0)
    # dining nook (left): table + two chairs facing each other
    dining_table('Dining', c, (-1.9, 2.0))
    chairA = chair('ChairA', c, (-2.75, 2.0), math.pi / 2)    # hero's chair, faces +X
    chairB = chair('ChairB', c, (-1.0, 2.02), 0.0)   # empty chair at the table's end, faces the camera
    LIB.import_model('furn.lampRoundTable', location=(-2.9, 4.6, 0.0), scale=1.0, coll=c)
    # wall decor: SWITZERLAND travel poster, cuckoo clock, calendar, shelf
    poster = card('Poster', (0.62, 0.86), '#2f6fb0', [('SWITZERLAND', 0.068, '#fff6e6', (0, 0.33), F_BLACK)], c,
                  loc=(-0.75, 5.33, 1.75), border='#5a3a22')
    pm = MeshBuilder('Poster.art')  # stylised peak art (no flag)
    pm.box((0.5, 0.004, 0.36), (0, -0.006, -0.08), mat('Poster.sky', '#7fc4ff', 0.6))
    pm.box((0.36, 0.005, 0.36), (-0.07, -0.008, -0.12), mat('Poster.mtn', '#3f5a7a', 0.6), rot=(0, math.radians(45), 0))
    pm.box((0.12, 0.006, 0.12), (-0.07, -0.01, 0.02), mat('Poster.snow', '#ffffff', 0.6), rot=(0, math.radians(45), 0))
    pm.box((0.5, 0.007, 0.1), (0, -0.012, -0.24), mat('Poster.meadow', '#6fae4a', 0.6))
    pa = pm.build(poster, c, bevel=0); pa.location = (0, 0, 0)
    txt('Poster.sub', 'ALPS', 0.05, '#fff6e6', (0, -0.012, -0.36), poster, c, font=F_BLACK)
    clock = cuckoo_clock('Cuckoo', c); clock['root'].location = (-2.5, 5.33, 2.0)
    cal = calendar('Calendar', c); cal['root'].location = (-1.55, 5.33, 1.7)
    # habitat (raised roomy pen) in the middle of the room
    H = PT.habitat('Pen', (PX, 3.0, 0.78), length=2.3, depth=0.95, top=0.78, coll=c)
    hideA = PT.hide('HideA', '#c98a4f', '#7a4a2e', c, sign='PIP'); hideA.parent = H['root']; hideA.location = (-0.88, 0.12, 0.012); hideA.rotation_euler = (0, 0, math.radians(25))
    hideB = PT.hide('HideB', '#d9b27a', '#8f3a2e', c, sign='BRUNO'); hideB.parent = H['root']; hideB.location = (0.9, 0.12, 0.012); hideB.rotation_euler = (0, 0, math.radians(-25))
    bowlA, foodA = PT.bowl('BowlA', '#e86f5a', c, food='veg'); bowlA.parent = H['root']; bowlA.location = (-0.32, -0.12, 0.012)
    bowlB, foodB = PT.bowl('BowlB', '#3fa7d6', c, food='veg'); bowlB.parent = H['root']; bowlB.location = (0.28, -0.12, 0.012)
    # care card on a little wooden easel at the pen's front-left corner: stacked pages that flip up (hinge at top)
    cc = care_card('Care', c); cc['root'].location = (PX - 0.75, 2.45, 0.95)
    # memorial / side table at the right of the pen
    side_table('SideT', c, (2.05, 3.45))
    vase = flower_vase('Vase', c); vase.location = (2.22, 3.6, 0.72)
    mem = photo('MemPhoto', 'cocoa_white', 0.2, c, loc=(1.98, 3.42, 0.86), rot=(math.radians(-12), 0, math.radians(-15)), caption='BRUNO')
    leaflet = card('Leaflet', (0.2, 0.28), '#ffd23f', [('BUDDY', 0.04, '#2a2a30', (0, 0.07), F_BLACK), ('MATCH', 0.04, '#2a2a30', (0, 0.02), F_BLACK),
                                                       ('pairs for', 0.022, '#2a2a30', (0, -0.04)), ('lonely pets', 0.022, '#2a2a30', (0, -0.07))], c,
                   loc=(2.1, 3.53, 0.727), rot=(math.radians(-88), 0, math.radians(10)))
    # carriers, scoop, mugs, phone (animated by the film script)
    car = PT.carrier('Carrier', c, shell='#4fb3c9', size=(0.6, 0.4, 0.36))
    scoop = hay_scoop('Scoop', c)
    mugA = mug('MugA', '#ff6f61', c); mugB = mug('MugB', '#3fa7d6', c)
    # warm lamp + window light accents for a cosy morning
    core.point('Home.warm', (-2.6, 3.5, 2.3), energy=60, color=(1.0, 0.72, 0.45), radius=0.3)
    core.area('Home.fill', (0.9, 0.5, 2.6), (60, 0, 0), energy=120, color=(1.0, 0.92, 0.85), size=3.0)
    SETS.finish(S, True)
    return dict(S=S, coll=c, pen=H, hides=(hideA, hideB), bowls=((bowlA, foodA), (bowlB, foodB)), card=cc, calendar=cal, clock=clock,
                mem=mem, vase=vase, leaflet=leaflet, carrier=car, scoop=scoop, mugs=(mugA, mugB), chairs=(chairA, chairB), poster=poster)


def care_card(name, coll):
    """Care card clipped to the pen's front rail (root = clip point, card hangs down, front = -Y).
    pages[i] = Empty hinged at the clip (rotate x from 0 to about -2.6 to flip it up, then hide it)."""
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    W, Hh = 0.34, 0.42
    P.box(name + '.back', (W + 0.04, 0.012, Hh + 0.04), (0, 0.01, -Hh / 2 - 0.01), mat('Care.board', '#8a5a34', 0.5), g, coll, bevel=0.006)
    P.box(name + '.clip', (0.14, 0.03, 0.035), (0, -0.012, 0.0), mat('Steel', '#c8ccd2', 0.25, metal=1.0), g, coll, bevel=0.006)
    G, R, INKc = '#1f9d55', '#d63b3b', '#2a2a30'
    pages = []
    defs = [
        ('#fffaf0', [('GUINEA PIGS', 0.04, INKc, (0, 0.15), F_BLACK), ('1 PIG', 0.055, R, (-0.045, 0.055), F_BLACK), ('NO', 0.034, R, (0.115, 0.055), F_BLACK),
                     ('2+ PIGS', 0.055, G, (-0.03, -0.05), F_BLACK), ('YES', 0.034, G, (0.125, -0.05), F_BLACK), ('SWISS RULE', 0.028, '#7a6a5a', (0, -0.15), F_BOLD)]),
        ('#eaf7ee', [('SOCIAL', 0.07, G, (0, 0.07), F_BLACK), ('ANIMALS', 0.056, G, (0, -0.01), F_BLACK), ('need company', 0.032, INKc, (0, -0.11), F_BOLD)]),
        ('#fdecea', [('ALONE', 0.085, R, (0, 0.05), F_BLACK), ('= stressed', 0.036, INKc, (0, -0.06), F_BOLD), ('= sad', 0.036, INKc, (0, -0.12), F_BOLD)]),
        ('#eaf7ee', [('COMPANY', 0.062, G, (0, 0.05), F_BLACK), ('= happy', 0.038, INKc, (0, -0.06), F_BOLD), ('SWISS LAW', 0.03, '#7a6a5a', (0, -0.15), F_BOLD)]),
        ('#fff3d6', [('NEEDS', 0.07, '#c46a12', (0, 0.08), F_BLACK), ('COMPANY', 0.062, '#c46a12', (0, 0.0), F_BLACK), ('by law', 0.034, INKc, (0, -0.11), F_BOLD)]),
    ]
    n = len(defs)
    for i, (bg, lines) in enumerate(defs):
        hinge = bpy.data.objects.new(f'{name}.page{i}', None); core.link(hinge, coll); hinge.parent = g; hinge.location = (0, -0.003 * (n - i), -0.005)
        card(f'{name}.p{i}', (W, Hh), bg, lines, coll, parent=hinge, loc=(0, 0, -Hh / 2 - 0.01), thick=0.002)
        pages.append(hinge)
    return dict(root=g, pages=pages)


def calendar(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.back', (0.42, 0.01, 0.56), (0, 0.005, 0), mat('Cal.back', '#f6efe2', 0.7), g, coll)
    P.box(name + '.ring', (0.36, 0.02, 0.025), (0, -0.01, 0.27), mat('Steel', '#c8ccd2', 0.25, metal=1.0), g, coll)
    pages = []
    for i, (top, big, col) in enumerate((('MARCH', '3', '#d63b3b'), ('LATER', '...', '#2f6fb0'))):
        hinge = bpy.data.objects.new(f'{name}.page{i}', None); core.link(hinge, coll); hinge.parent = g; hinge.location = (0, -0.004 * (2 - i), 0.26)
        card(f'{name}.p{i}', (0.4, 0.5), '#fffaf0', [(top, 0.07, col, (0, 0.15), F_BLACK), (big, 0.17, '#2a2a30', (0, -0.06), F_BLACK)], coll,
             parent=hinge, loc=(0, 0, -0.26), thick=0.003)
        pages.append(hinge)
    return dict(root=g, pages=pages)


def cuckoo_clock(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    wm = mat('Cuckoo.wood', '#6a3d22', 0.55); lm = mat('Cuckoo.leaf', '#3d6a2a', 0.6); face = mat('Cuckoo.face', '#f6efe2', 0.5)
    mb = MeshBuilder(name + '.geo')
    mb.box((0.34, 0.14, 0.36), (0, 0, 0), wm)
    for sx in (-1, 1): mb.box((0.26, 0.18, 0.03), (sx * 0.1, 0, 0.24), wm, rot=(0, -sx * math.radians(38), 0))
    for i in range(5): mb.box((0.06, 0.03, 0.04), (-0.12 + i * 0.06, -0.08, 0.12 + (i % 2) * 0.02), lm)
    mb.box((0.08, 0.02, 0.07), (0, -0.075, 0.13), mat('Cuckoo.door', '#3a2414', 0.6))
    mb.build(g, coll, bevel=0.006)
    P.cylinder(name + '.face', 0.09, 0.012, (0, -0.075, -0.04), face, g, coll, seg=32, rot=(math.radians(90), 0, 0))
    for k, (ln, a) in enumerate(((0.06, 0.4), (0.075, 2.1))):
        hand = P.box(name + f'.hand{k}', (0.008, 0.004, ln), (0, -0.084, -0.04), mat('Cuckoo.hand', '#1a1a1e', 0.4), g, coll)
        hand.rotation_euler = (0, a, 0)
    pend = bpy.data.objects.new(name + '.pend', None); core.link(pend, coll); pend.parent = g; pend.location = (0, -0.02, -0.18)
    P.box(name + '.rod', (0.01, 0.006, 0.3), (0, 0, -0.15), mat('Cuckoo.brass', '#d9a94a', 0.25, metal=1.0), pend, coll)
    P.cylinder(name + '.bob', 0.04, 0.01, (0, 0, -0.31), mat('Cuckoo.brass', '#d9a94a', 0.25, metal=1.0), pend, coll, seg=20, rot=(math.radians(90), 0, 0))
    for sx in (-1, 1):  # pine-cone weights on chains
        P.box(name + '.chain', (0.004, 0.004, 0.4), (sx * 0.07, -0.01, -0.38), mat('Cuckoo.brass', '#d9a94a', 0.25, metal=1.0), g, coll)
        P.cylinder(name + '.cone', 0.022, 0.1, (sx * 0.07, -0.01, -0.6), wm, g, coll, seg=12)
    return dict(root=g, pend=pend)


def flower_vase(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.cylinder(name + '.v', 0.05, 0.16, (0, 0, 0.08), mat('Vase.glaze', '#3fa7d6', 0.2, coat=1.0), g, coll, seg=24)
    sm = mat('Stem', '#3a7a3a', 0.6)
    for i, (dx, dy, col) in enumerate(((-0.03, 0, '#ffffff'), (0.02, 0.02, '#ffd23f'), (0.03, -0.02, '#ffffff'))):
        P.tube(name + '.stem', [(0, 0, 0.12), (dx, dy, 0.3 + 0.03 * i)], 0.004, sm, g, coll)
        for k in range(6):  # edelweiss-like star petals
            a = k * math.pi / 3
            pe = P.box(name + '.pet', (0.012, 0.035, 0.006), (dx + 0.018 * math.cos(a), dy + 0.018 * math.sin(a), 0.3 + 0.03 * i), mat('Petal.' + col, col, 0.6), g, coll)
            pe.rotation_euler = (0, 0, a + math.pi / 2)
        P.cylinder(name + '.ctr', 0.01, 0.01, (dx, dy, 0.305 + 0.03 * i), mat('Petal.c', '#e8b84a', 0.5), g, coll, seg=12)
    return g


def hay_scoop(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.cup', (0.12, 0.16, 0.06), (0, -0.1, 0), mat('Scoop.m', '#ff9f43', 0.35, coat=0.4), g, coll, bevel=0.015)
    P.cylinder(name + '.handle', 0.015, 0.1, (0, 0.01, 0), mat('Scoop.h', '#e8803a', 0.4), g, coll, seg=12, rot=(math.radians(90), 0, 0))
    return g


def mug(name, col, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    m = mat(name + '.m', col, 0.3, coat=0.6)
    o = P.cylinder(name + '.body', 0.045, 0.1, (0, 0, 0.05), m, g, coll, seg=24)
    P.cylinder(name + '.tea', 0.04, 0.005, (0, 0, 0.092), mat('Tea', '#7a4a22', 0.1, coat=1.0), g, coll, seg=20)
    P.tube(name + '.handle', [(0.04, 0, 0.08), (0.075, 0, 0.075), (0.075, 0, 0.03), (0.04, 0, 0.025)], 0.008, m, g, coll)
    INK.hull(o, 0.004)
    return g


def phone(name, coll):
    """Hand phone whose screen shows pages (screens[i] objects; toggle hide_render)."""
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.body', (0.085, 0.012, 0.17), (0, 0, 0.05), mat('PhoneBody', '#1c1c22', 0.25, coat=1.0), g, coll, bevel=0.008)
    screens = []
    for i, (bg, lines) in enumerate((('#ff6f91', [('BUDDY?', 0.018, '#ffffff', (0, 0.05), F_BLACK), ('seeks', 0.011, '#ffffff', (0, 0.02)), ('1 friend', 0.013, '#ffffff', (0, 0.0), F_BLACK), ('likes: tea', 0.01, '#ffffff', (0, -0.025))]),
                                     ('#3fa7d6', [('SHARE', 0.02, '#ffffff', (0, 0.0), F_BLACK), ('>', 0.03, '#ffffff', (0, -0.04), F_BLACK)]))):
        s = card(f'{name}.s{i}', (0.076, 0.158), bg, lines, coll, parent=g, loc=(0, -0.007, 0.05), thick=0.002)
        for o in [s] + list(s.children_recursive):
            if o.type in ('MESH', 'FONT'):
                for m_ in o.data.materials: pass
        screens.append(s)
    return dict(root=g, screens=screens)

# ------------------------------------------------------------------ SHOP

def build_shop(T=None):
    S = SETS.shop_interior(shop_name='PET CARE', wall='#eaf4ea', ink=False, coll_name='Shop')
    c = S['coll']
    # display wall behind the counter: SOCIAL SPECIES with aviary + fish bowl
    wood = mat('Disp.wood', '#c48a52', 0.5)
    mb = MeshBuilder('Disp.geo')
    mb.box((3.4, 0.7, 0.85), (2.6, 5.0, 0.425), wood)                         # low cabinet
    mb.box((3.5, 0.75, 0.05), (2.6, 5.0, 0.875), mat('Disp.top', '#9a6438', 0.45))
    mb.box((3.6, 0.08, 2.6), (2.6, 5.43, 1.3), mat('Disp.back', '#e0efe6', 0.8))    # backboard
    for i in range(6): mb.box((0.5, 0.02, 0.5), (1.1 + i * 0.6, 5.37, 0.42), mat('Disp.door', '#d9a46a', 0.5))
    mb.build(None, c, bevel=0.01)
    sign = card('SocialSign', (2.2, 0.36), '#1f9d55', [('SOCIAL SPECIES', 0.17, '#ffffff', (0, 0.0), F_BLACK)], c, loc=(2.2, 5.37, 2.35), border='#14301f')
    av = PT.aviary('Aviary', c); av['root'].location = (1.6, 5.0, 0.9)
    birds = [PT.parakeet('Kiwi', '#7ccf4a', '#ffe45c', '#2f6b2a', c), PT.parakeet('Sky', '#5b9cff', '#ffffff', '#1a2a5a', c)]
    fb = PT.fish_bowl('Bowl', c, r=0.36); fb['root'].location = (2.75, 4.95, 0.9)
    fish = [PT.goldfish('Goldie', '#ff8a1e', c), PT.goldfish('Sunny', '#ff6a2a', c, scale=0.9)]
    card('BirdsLabel', (0.5, 0.16), '#fffaf0', [('BIRDS', 0.09, '#2a2a30', (0, 0), F_BLACK)], c, loc=(1.6, 5.37, 1.98), border='#2a2a30')
    card('FishLabel', (0.5, 0.16), '#fffaf0', [('FISH', 0.09, '#2a2a30', (0, 0), F_BLACK)], c, loc=(2.75, 5.37, 1.98), border='#2a2a30')
    for x in (1.6, 2.75):
        card(f'Pair{x}', (0.36, 0.11), '#ffd23f', [('2 or more', 0.05, '#2a2a30', (0, 0), F_BLACK)], c, loc=(x, 4.63, 0.82), rot=(math.radians(-60), 0, 0))
    # bowl cover panel (slides sideways to reveal), wooden
    cover = P.box('BowlCover', (0.9, 0.04, 0.95), (2.75, 4.55, 1.38), mat('Disp.cover', '#d9a46a', 0.5), None, c, bevel=0.01)
    txt('BowlCover.t', 'PEEK', 0.08, '#7a4a22', (0, -0.025, 0), cover, c, font=F_BLACK)
    # counter dressing: STICKY TALES counter sign (brand mark #2), profile cards, MATCH sleeve, noticeboard
    brand = brand_sign('BrandSign', c); brand.location = (2.0, 1.97, 1.3)
    # noticeboard on the left of the display (cork) "BUDDY MATCH - dating app for rodents"
    nb = card('Notice', (0.98, 1.12), '#c8955a', [('BUDDY MATCH', 0.1, '#ffffff', (0, 0.45), F_BLACK)], c, loc=(3.88, 5.37, 2.0), border='#6a3d22')
    card('Notice.sub', (0.92, 0.09), '#ff6f91', [('DATING APP FOR RODENTS', 0.042, '#ffffff', (0, 0), F_BLACK)], c, loc=(3.88, 5.34, 2.31))
    for i, v in enumerate(('ginger_white', 'golden', 'tricolor', 'grey_white')):
        x = -0.36 + (i % 2) * 0.36 + (i // 2) * 0.38; z = 1.72 - (i // 2) * 0.0
        photo(f'NB.ph{i}', v, 0.24, c, loc=(3.88 - 0.19 + (i % 2) * 0.38, 5.32, 2.14 - (i // 2) * 0.36), rot=(0, ((i % 2) - 0.5) * 0.1, 0), caption=['LULU', 'MAX', 'COCO', 'NOOK'][i])
    for i in range(5):
        P.box(f'NB.heart{i}', (0.05, 0.01, 0.05), (3.88 - 0.36 + i * 0.18, 5.315, 1.53), mat('Heart', '#ff4f6d', 0.4), None, c).rotation_euler = (0, math.radians(45), 0)
    # introduction pen on a low table at the counter's right (front): roomy, two hides
    IP = PT.habitat('IntroPen', (3.6, 0.8, 0.72), length=1.4, depth=0.95, top=0.72, coll=c, wood='#d4a06a', rim='#a87040', wall_h=0.26, front_h=0.12)
    ih = PT.hide('IntroHide', '#e0b07a', '#4f7a3a', c); ih.parent = IP['root']; ih.location = (-0.5, 0.25, 0.012); ih.rotation_euler = (0, 0, 0)
    ib, ifood = PT.bowl('IntroBowl', '#ffd23f', c, food='veg'); ib.parent = IP['root']; ib.location = (0.0, 0.3, 0.012)
    card('IntroSign', (0.62, 0.14), '#fffaf0', [('MEET & GREET', 0.06, '#1f9d55', (0, 0), F_BLACK)], c, loc=(3.6, 1.31, 1.12), border='#1f9d55')
    sleeve = card('Sleeve', (0.44, 0.32), '#ff4f6d', [('MATCH', 0.08, '#ffffff', (0, 0.02), F_BLACK), ('<3', 0.05, '#ffffff', (0, -0.07), F_BLACK)], c,
                  rot=(math.radians(-90), 0, 0))
    cards = {}
    for key, v, nm in (('pip', 'cream_cocoa', 'PIP'), ('c1', 'ginger_white', 'LULU'), ('c2', 'golden', 'MAX'), ('c3', 'grey_white', 'NOOK')):
        cards[key] = photo('Card.' + key, v, 0.24, c, rot=(math.radians(-90), 0, 0), caption=nm)
    car = PT.carrier('ShopCarrier', c, shell='#ff9f43', size=(0.6, 0.4, 0.36))
    car2 = PT.carrier('HomeCarrierS', c, shell='#4fb3c9', size=(0.6, 0.4, 0.36))
    core.point('Shop.warm', (2.6, 3.0, 2.6), energy=120, color=(1.0, 0.82, 0.6), radius=0.3)
    core.area('Shop.disp', (2.6, 3.4, 2.9), (25, 0, 0), energy=160, color=(1.0, 0.95, 0.9), size=2.5)
    SETS.finish(S, True)
    return dict(S=S, coll=c, aviary=av, birds=birds, bowl=fb, fish=fish, cover=cover, brand=brand, intro=IP, sleeve=sleeve, cards=cards,
                carrier=car, home_carrier=car2, social=sign)


def brand_sign(name, coll):
    """STICKY TALES counter sign (brand mark): cream board, dark text, wooden frame; faces -Y."""
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.board', (0.9, 0.04, 0.3), (0, 0, 0), mat('Brand.board', '#26232e', 0.4), g, coll, bevel=0.01)
    P.box(name + '.frame', (0.96, 0.03, 0.36), (0, 0.012, 0), mat('Brand.frame', '#ffd23f', 0.4), g, coll, bevel=0.01)
    t = P.text(name + '.txt', 'STICKY TALES', 0.105, M.principled('Brand.txt', '#ffe9c2', rough=0.6), (0, -0.022, 0), parent=g, coll=coll,
               extrude=0.004, font=F_BLACK)
    for sx in (-1, 1):
        P.box(name + '.foot', (0.05, 0.12, 0.05), (sx * 0.35, 0.0, -0.17), mat('Brand.frame', '#ffd23f', 0.4), g, coll)
    g['brand_text'] = t.name
    return g
