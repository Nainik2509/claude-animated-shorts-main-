"""Cast builder: house-style beans from outfit presets + hair/hat + archetype props, and a crowd helper.

    hero = cast('Hero', 'hero')                                  # coral open shirt over STICKY TALES tee, backwards cap
    mom  = cast('Mom', 'casual', hair='bun', hair_color='#5a3a26', props=['phone'])
    cop  = cast('Cop', 'cop')                                    # navy shirt + tan vest, peaked cap
    extras = crowd('Extra', 6, seed=3)                           # outfit/hair variants, no brand text
Each returns a lib.bean.Bean with .props {name: object} parented to the right hand (phone, cup, ...).
"""
import bpy, bmesh, math, random
from mathutils import Vector
from . import materials as M, bean as B
from .core import link

OUTFITS = {
    # tee/garment, outer layer (None = no outer), print colours, brand text
    'hero':      dict(tee='#26232e', outer='#ff6a3d', outer_print='#ffd23f', outer_print2='#fff2d8', brand_text='STICKY\nTALES', chain=True, hat='cap'),
    'casual':    dict(tee='#3fa7d6', outer='#f4f1ea', outer_print=None, brand_text=None, chain=False),
    'hoodie':    dict(tee='#e8e4dc', outer='#5b6b8a', outer_print=None, brand_text=None, chain=False),
    'office':    dict(tee='#f6f4ee', outer='#2c3550', outer_print=None, brand_text=None, chain=False, tie='#c0392b'),
    'exec':      dict(tee='#f6f4ee', outer='#1b1d24', outer_print=None, brand_text=None, chain=False, tie='#2f6fd6'),
    'doctor':    dict(tee='#7fc8c0', outer='#fbfbf8', outer_print=None, brand_text=None, chain=False),
    'scientist': dict(tee='#3a4a78', outer='#fbfbf8', outer_print=None, brand_text=None, chain=False, glasses=True),
    'cop':       dict(tee='#23365e', outer='#c9a66b', outer_print=None, brand_text=None, chain=False, hat='peaked'),
    'student':   dict(tee='#ffd23f', outer='#2f6fd6', outer_print=None, brand_text=None, chain=False),
    'pharmacist':dict(tee='#c8f0d2', outer='#fbfbf8', outer_print=None, brand_text=None, chain=False, glasses=True),
    'bride':     dict(tee='#fbfaf6', outer='#f3eee4', outer_print=None, brand_text=None, chain=False, hat='veil'),
    'groom':     dict(tee='#f6f4ee', outer='#1b1d24', outer_print=None, brand_text=None, chain=False, tie='#1b1d24'),
    'grandpa':   dict(tee='#d8c8a8', outer='#7a5a3a', outer_print=None, brand_text=None, chain=False, glasses=True),
    'pajamas':   dict(tee='#8fb8e8', outer='#5b7cff', outer_print='#fff2d8', brand_text=None, chain=False),
    'guard':     dict(tee='#1b1d24', outer='#30343e', outer_print=None, brand_text=None, chain=False, hat='peaked'),
}
HAIR_COLS = ['#2a1a12', '#4a2c1c', '#6a4a2a', '#1a1a1e', '#8a5a2a', '#c8a060', '#9a9a9a']


def _sph(name, r, parent, coll, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, cut_z=None, seg=40):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    if cut_z is not None:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < cut_z], context='FACES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o, coll); o.parent = parent; o.location = loc; o.scale = scale
    if mat: me.materials.append(mat)
    return o


def add_hair(b, style='crop', color='#2a1a12'):
    """Sculpted hair: crop (short cap of hair), bun, long (bob to the jaw), curly (lumps), bald (none)."""
    if style in (None, 'bald'): return None
    r = b.s['head_r']; hc = b.hc; m = M.cloth(b.name + '.hair', color, rough=0.55)
    g = bpy.data.objects.new(b.name + '.hairg', None); link(g, b.coll); g.parent = b.head; g.location = hc
    cap = _sph(b.name + '.hair', r * 1.05, g, b.coll, mat=m, cut_z=r * 0.28, loc=(0, 0.02, 0))
    cap.rotation_euler = (math.radians(-14), 0, 0)
    so = cap.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 1; B.outline(cap, b.s['ink_w'])
    if style == 'bun':
        bn = _sph(b.name + '.bun', r * 0.33, g, b.coll, loc=(0, r * 0.55, r * 0.95), mat=m); B.outline(bn, b.s['ink_w'])
    elif style == 'long':
        bk = _sph(b.name + '.long', r * 1.07, g, b.coll, mat=m, loc=(0, 0.04, -0.02), cut_z=-r * 0.75)
        bme = bk.data; bm = bmesh.new(); bm.from_mesh(bme)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -r * 0.25], context='FACES'); bm.to_mesh(bme); bm.free()
        so = bk.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 1; B.outline(bk, b.s['ink_w'])
    elif style == 'curly':
        rnd = random.Random(len(b.name))
        for i in range(14):
            a = 2 * math.pi * i / 14; z = r * (0.55 + 0.25 * rnd.random())
            l = _sph(b.name + '.curl', r * 0.22, g, b.coll, mat=m, seg=16,
                     loc=(math.cos(a) * r * 0.8, math.sin(a) * r * 0.8 + 0.02, z))
    return g


def add_hat(b, kind='cap', color='#e8343a'):
    r = b.s['head_r']
    if kind == 'cap':
        return b.add_cap()
    g = bpy.data.objects.new(b.name + '.hat', None); link(g, b.coll); g.parent = b.head; g.location = b.hc
    if kind == 'peaked':  # police / guard: navy crown, black visor, no badge
        cm = M.cloth(b.name + '.hatc', '#1d2c4c', rough=0.6)
        cr = _sph(b.name + '.crown', r * 1.1, g, b.coll, mat=cm, cut_z=r * 0.25, scale=(1.05, 1.1, 0.9), loc=(0, 0.02, r * 0.18))
        so = cr.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 1; B.outline(cr, b.s['ink_w'])
        vm = M.principled(b.name + '.visor', '#14141a', rough=0.15, coat=1.0)
        vi = _sph(b.name + '.visor', r * 0.7, g, b.coll, mat=vm, scale=(1.0, 0.75, 0.12), loc=(0, -r * 0.62, r * 0.42))
        B.outline(vi, 0.01)
        band = _sph(b.name + '.band', r * 1.02, g, b.coll, mat=M.cloth(b.name + '.bandm', '#121a2c'), scale=(1, 1, 0.18), loc=(0, 0.01, r * 0.42))
    elif kind == 'beanie':
        cr = _sph(b.name + '.beanie', r * 1.07, g, b.coll, mat=M.cloth(b.name + '.bm', color), cut_z=r * 0.2)
        so = cr.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.04; so.offset = 1; B.outline(cr, b.s['ink_w'])
    elif kind == 'hardhat':
        cr = _sph(b.name + '.hard', r * 1.1, g, b.coll, mat=M.principled(b.name + '.hm', '#ffc21a', rough=0.3, coat=0.6), cut_z=r * 0.2)
        so = cr.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 1; B.outline(cr, b.s['ink_w'])
    elif kind == 'veil':
        vm = M.principled(b.name + '.veilm', '#ffffff', rough=0.6); vm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.55
        vm.surface_render_method = 'BLENDED'
        v = _sph(b.name + '.veil', r * 1.15, g, b.coll, mat=vm, cut_z=-r * 0.9, loc=(0, 0.06, 0))
        bm = bmesh.new(); bm.from_mesh(v.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -r * 0.2], context='FACES'); bm.to_mesh(v.data); bm.free()
        _sph(b.name + '.tiara', r * 0.6, g, b.coll, mat=M.principled('Pearl', '#f4efe6', rough=0.2, coat=1.0), scale=(1, 0.3, 0.12), loc=(0, -0.05, r * 0.8))
    return g


def add_glasses(b, frame='#1a1a1e'):
    on = b._on; m = M.principled(b.name + '.gl', frame, rough=0.3)
    for sx in (-1, 1):
        pts = [on(sx * 0.26 + 0.09 * math.cos(a), 0.03 + 0.08 * math.sin(a), 0.01) for a in [2 * math.pi * i / 12 for i in range(12)]]
        c = B._curve(b.name + '.rim', pts, 0.008, m, b.head, b.coll, order=4)
        c.data.splines[0].use_cyclic_u = True; c.data.splines[0].use_endpoint_u = False
    B._curve(b.name + '.br', [on(-0.17, 0.05, 0.012), on(0, 0.07, 0.014), on(0.17, 0.05, 0.012)], 0.007, m, b.head, b.coll)


def add_tie(b, color):
    h = b.s['torso_h']; d = b.s['torso_d']
    m = M.cloth(b.name + '.tie', color, rough=0.5)
    _sph(b.name + '.tie', 0.05, b.torso, b.coll, mat=m, loc=(0, -d * 0.98, h * 1.45), scale=(0.7, 0.25, 2.6))


def prop(kind, name='Prop', coll=None):
    """Hand props (local origin = grip point): phone (glowing screen), cup, briefcase, clipboard, gum, keys, flowers."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    def bx(sz, loc, mat, bev=0.01):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=sz, verts=bm.verts); bmesh.ops.translate(bm, vec=loc, verts=bm.verts); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name + '.p', me); link(o, coll); o.parent = g; me.materials.append(mat)
        if bev: bv = o.modifiers.new('B', 'BEVEL'); bv.width = bev; bv.segments = 3
        return o
    if kind == 'phone':
        bx((0.085, 0.012, 0.17), (0, -0.03, 0.05), M.principled('PhoneBody', '#1c1c22', rough=0.25, coat=1.0))
        scr = bx((0.075, 0.004, 0.155), (0, -0.037, 0.05), M.emissive('PhoneScreen', '#9fd4ff', 3.0, base='#9fd4ff'), bev=0.004)
        g['screen'] = scr.name
    elif kind == 'cup':
        c = _sph(name + '.cup', 0.05, g, coll, loc=(0, -0.05, 0.03), scale=(1, 1, 1.6), mat=M.principled('Cup', '#f4f0e6', rough=0.4))
        B.outline(c, 0.008)
    elif kind == 'briefcase':
        o = bx((0.42, 0.1, 0.3), (0, 0, -0.2), M.principled('Case', '#5a3a22', rough=0.5, coat=0.3), 0.02); B.outline(o, 0.01)
    elif kind == 'clipboard':
        bx((0.22, 0.01, 0.3), (0, -0.05, 0.05), M.principled('Clip', '#b88a5a', rough=0.6))
        bx((0.19, 0.012, 0.24), (0, -0.056, 0.03), M.principled('Paper', '#fbfaf4', rough=0.9))
    elif kind == 'gum':
        bx((0.08, 0.02, 0.05), (0, -0.03, 0.02), M.principled('GumPack', '#4ad991', rough=0.4))
    elif kind == 'flowers':
        for i in range(5):
            a = i * 1.25
            _sph(name + '.fl', 0.035, g, coll, loc=(math.cos(a) * 0.04, -0.05, 0.2 + math.sin(a) * 0.04), mat=M.principled(f'Fl{i}', ['#ff6f91', '#ffd23f', '#fff4ea'][i % 3], rough=0.5))
        bx((0.02, 0.02, 0.2), (0, -0.05, 0.08), M.principled('Stem', '#3a7a3a', rough=0.6), 0)
    return g


def hold(b, p, hand='R'):
    p.parent = b.hands[hand]; p.location = (0, 0, 0)


def cast(name, outfit='casual', hair=None, hair_color=None, hat=None, hat_color='#e8343a', props=(), coll=None,
         expression='smile', overrides=None, seed=0):
    o = dict(OUTFITS[outfit]); rnd = random.Random(seed or hash(name) % 9973)
    spec = dict(tee=o['tee'], outer=o['outer'], outer_print=o.get('outer_print'), outer_print2=o.get('outer_print2', '#fff2d8'),
                brand_text=o.get('brand_text'), chain=o.get('chain', False), shades=False, expression=expression)
    spec.update(overrides or {})
    b = B.Bean(name, spec, coll=coll)
    hat = hat if hat is not None else o.get('hat')
    if hat == 'cap': b.add_cap()
    elif hat: add_hat(b, hat, hat_color)
    if hair and hat not in ('peaked', 'beanie', 'hardhat'): add_hair(b, hair, hair_color or rnd.choice(HAIR_COLS))
    elif hair is None and not hat: add_hair(b, rnd.choice(['crop', 'crop', 'bun', 'curly', 'long']), hair_color or rnd.choice(HAIR_COLS))
    if o.get('glasses'): add_glasses(b)
    if o.get('tie'): add_tie(b, o['tie'])
    for k in ('smile', 'o', 'worried', 'flat', 'smirk'):
        if k not in getattr(b, '_mouths', {}): b.set_mouth(k, keep=True)
    b.show_mouth(expression, 1)
    b.props = {}
    for i, pk in enumerate(props):
        p = prop(pk, f'{name}.{pk}', coll); hold(b, p, 'R' if i == 0 else 'L'); b.props[pk] = p
    b.outfit = outfit
    return b


def crowd(prefix, n, seed=1, outfits=('casual', 'hoodie', 'office', 'student', 'grandpa', 'doctor'), coll=None):
    rnd = random.Random(seed); out = []
    for i in range(n):
        out.append(cast(f'{prefix}{i}', rnd.choice(outfits), hair=rnd.choice(['crop', 'bun', 'curly', 'long', 'bald']),
                        coll=coll, seed=seed * 100 + i, overrides={'tee': rnd.choice(['#3fa7d6', '#ff6f91', '#ffd23f', '#7bd389', '#c86bff', '#ff8a3d'])}))
    return out
