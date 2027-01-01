"""Sticky Tales: In Singapore, you can't buy chewing gum (39.03 s, 1171 frames). One Blender scene, three sets:
shop + pharmacy shell (origin), metro carriage + platform (x=60), HDB lift lobby (x=-60). Film frame f (0-based, as in
timing.json) renders as Blender frame f+1. Everything is keyed per frame -> any range renders identically.

  B=/Applications/Blender.app/Contents/MacOS/Blender
  $B -b -P films/singapore-gum/shots/film.py -- --preset preview --stills 10,120,300,410,700 --tag a
  $B -b -P films/singapore-gum/shots/film.py -- --preset preview --anim --start 1 --end 1171 --out films/singapore-gum/frames/all
  $B -b -P films/singapore-gum/shots/film.py -- --preset preview --checkbrand
"""
import sys, os, math, time, random, argparse, json
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(FILM, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender'))
import bpy
from mathutils import Vector, Matrix, Euler
from lib import core, materials as M, library as LIB, camera as C, props as P, cast as CA, keyact as KA, ink as INK
from lib.props import MeshBuilder, tiles, stripes, _products
from sets import _room

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--preset', default='preview'); ap.add_argument('--width', type=int, default=0)
ap.add_argument('--stills', default=''); ap.add_argument('--tag', default='v1')
ap.add_argument('--anim', action='store_true'); ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=1171)
ap.add_argument('--out', default=os.path.join(FILM, 'stills')); ap.add_argument('--checkbrand', action='store_true')
ap.add_argument('--save', default=''); ap.add_argument('--events', action='store_true')
ap.add_argument('--probe', default='');
ap.add_argument('--overlap', action='store_true'); ap.add_argument('--ostep', type=int, default=2); ap.add_argument('--orange', default='0,1170')
a = ap.parse_args(argv)

FPS, N = 30, 1171
T0 = time.time()

def _render_anim(scene):
    os.makedirs(a.out, exist_ok=True)
    scene.frame_start, scene.frame_end = a.start, a.end
    scene.render.filepath = os.path.join(os.path.abspath(a.out), 'f_')
    t1 = time.time(); bpy.ops.render.render(animation=True)
    n = a.end - a.start + 1; print(f'[anim] {n} frames {time.time() - t1:.1f}s = {(time.time() - t1) / n:.2f}s/frame')

# scene cache: the queue renders 30-frame chunks, each in a fresh Blender; reuse the built scene when the
# sources + preset are unchanged (hash of this script and every templates/blender module it uses)
import hashlib, glob as _glob
_h = hashlib.sha1()
for _p in [__file__] + sorted(_glob.glob(os.path.join(REPO, 'templates', 'blender', 'lib', '*.py'))) + [os.path.join(REPO, 'templates', 'blender', 'sets', '__init__.py')]:
    _h.update(open(_p, 'rb').read())
_h.update(f'{a.preset}-{a.width}'.encode())
CACHE = os.path.join(FILM, 'cache', f'scene-{_h.hexdigest()[:12]}.blend')
if a.anim and not a.stills and not a.checkbrand and os.path.exists(CACHE):
    bpy.ops.wm.open_mainfile(filepath=CACHE)
    print(f'[cache] loaded {CACHE} in {time.time() - T0:.1f}s')
    _render_anim(bpy.context.scene)
    raise SystemExit(0)

scene = core.reset_scene()
PR = core.preset(a.preset, FPS, N, width=a.width or None)
scene.frame_start, scene.frame_end = 1, N
FR = range(0, N)
AB = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
DIN = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'
FUT = '/System/Library/Fonts/Supplemental/Futura.ttc'
pm = M.principled
R90 = math.radians(90)
EVENTS = []
def ev(name, f): EVENTS.append(dict(event=name, frame=int(f)))

# ------------------------------------------------------------------ world / grade
core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.35, background_strength=1.0)
core.compositor(bloom=0.4, bloom_size=0.6, threshold=1.0, vignette=0.32, saturation=1.12,
                mist_fog=dict(color=(1.0, 0.86, 0.72), strength=0.22, start=2.5, depth=14))
scene.view_settings.exposure = -0.55

# ------------------------------------------------------------------ helpers
def mat_txt(name, color, emit=0.0):
    return M.emissive(name, color, emit, base=color) if emit else pm(name, color, rough=0.45)

def T(name, body, size, color, loc, parent=None, coll=None, font=AB, emit=0.0, extrude=0.003, rot=(R90, 0, 0), align='CENTER'):
    return P.text(name, body, size, mat_txt(name + '.m', color, emit), loc, rot=rot, parent=parent, coll=coll,
                  extrude=extrude, font=font, align=align)

def grp(name, loc, rot_z=0.0, parent=None, coll=None):
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot_z)
    if parent: g.parent = parent
    return g

def sign(name, lines, size, txt, board, loc, w, h, rot_z=0.0, coll=None, emit=0.0, parent=None, font=AB, d=0.04, border=None):
    """Board (local front = -Y) with text; returns (group, text_obj)."""
    g = grp(name, loc, rot_z, parent, coll)
    P.box(name + '.b', (w, d, h), (0, 0, 0), pm(name + '.bm', board, rough=0.4, coat=0.3), g, coll, bevel=0.01)
    if border: P.box(name + '.br', (w + 0.04, d * 0.6, h + 0.04), (0, 0.006, 0), pm(name + '.brm', border, rough=0.3, metal=0.6), g, coll, bevel=0.008)
    t = T(name + '.t', lines, size, txt, (0, -d / 2 - 0.002, 0), parent=g, coll=coll, emit=emit, font=font)
    return g, t

def keyv(o, f, loc=None, rot=None, scale=None):
    core.key_obj(o, f + 1, loc=loc, rot=rot, scale=scale)

def vis(objs, intervals):
    KA.visibility(objs if isinstance(objs, (list, tuple)) else [objs], lambda f: any(a_ <= f < b_ for a_, b_ in intervals), FR)

def tr(keys, f): return KA.track(keys, f)

GUM = pm('Gum', '#ff6fa5', rough=0.3, coat=0.4)
def gum_blob(name, r, loc, parent=None, coll=None, scale=(1, 0.8, 0.7)):
    from lib.cast import _sph
    o = _sph(name, r, parent, coll, loc=loc, scale=scale, mat=GUM, seg=16); return o

def strand(name, coll):
    """Stretchy gum strand between two points (keyed by set_strand)."""
    o = P.cylinder(name, 0.012, 1.0, (0, 0, 0), GUM, None, coll, seg=10); o.data.transform(Matrix.Translation((0, 0, 0.5)))
    return o

def set_strand(o, f, p0, p1, thick=1.0):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = max(1e-3, d.length)
    q = d.normalized().to_track_quat('Z', 'Y')
    o.location = p0; o.rotation_euler = q.to_euler(); o.scale = (thick, thick, L)
    keyv(o, f, loc=o.location, rot=o.rotation_euler, scale=o.scale)

K = {'steel': pm('steel', '#a9b0b8', rough=0.3, metal=0.85), 'dark': pm('dark', '#24242c', rough=0.45),
     'white': pm('white', '#f6f4ef', rough=0.4), 'wood': M.textured('wood', LIB.texture_dir('painted_plaster_wall'), 0.5, tint='#a8754a', tint_amount=0.85, normal_strength=0.2) if False else pm('wood', '#9a6a44', rough=0.45, coat=0.3),
     'paper': pm('paper', '#fbfaf4', rough=0.85), 'card': pm('cardboard', '#c69a63', rough=0.8),
     'light': M.emissive('lightstrip', '#fff2dc', 4.0, base='#ffffff')}

# ================================================================== SHOP + PHARMACY (origin)
shop = core.collection('Shop')
floor_m = tiles('SH.floor', '#e2d8c8', '#a99c88', 0.5)
_room('SH', 13.0, 5.2, 3.3, '#a9d6c8', floor_m, shop, window=None)
mb = MeshBuilder('SH.fit')
teal = pm('SH.teal', '#1f9e94', rough=0.35, coat=0.5); top = pm('SH.top', '#efe8dc', rough=0.25, coat=0.6)
white = pm('SH.white', '#f7f7f4', rough=0.3, coat=0.5); green = pm('SH.green', '#1e8f52', rough=0.35, coat=0.4)
shelf_m = pm('SH.shelf', '#f2ede4', rough=0.5)
# shop counter x[-4.6,-1.2], pharmacy counter x[-0.6,3.8]; both y[2.45,3.15], h 1.0
for x0, x1, front, stripe in ((-4.6, -1.2, teal, '#ffd23f'), (-0.6, 3.8, white, None)):
    cx, L_ = (x0 + x1) / 2, x1 - x0
    mb.box((L_, 0.7, 0.92), (cx, 2.8, 0.46), front)
    mb.box((L_ + 0.06, 0.78, 0.06), (cx, 2.79, 0.97), top)
    mb.box((L_ - 0.04, 0.02, 0.08), (cx, 2.44, 0.05), K['dark'])
    if stripe: mb.box((L_ - 0.02, 0.02, 0.05), (cx, 2.442, 0.82), pm('SH.stripe', stripe, rough=0.4))
    else: mb.box((L_ - 0.02, 0.02, 0.07), (cx, 2.442, 0.8), green)
    for k in range(int(L_ / 0.9)):  # panel grooves
        mb.box((0.012, 0.02, 0.7), (x0 + 0.45 + k * 0.9, 2.442, 0.42), K['dark'] if front is teal else pm('SH.groove', '#d8dcd6', rough=0.4))
# back-wall shelving (shop: products; pharmacy: boxed medicine)
prods = _products(); rnd = random.Random(5)
pharm_cols = [pm(f'SH.ph{i}', c, rough=0.4, coat=0.3) for i, c in enumerate(['#ffffff', '#e8f4ff', '#5aa9e6', '#2bb673', '#f4f4f4', '#ffcf5a', '#ff8fa3'])]
for r_ in range(5):
    z = 0.35 + r_ * 0.47
    mb.box((12.6, 0.42, 0.04), (0, 4.95, z), shelf_m)
    for j in range(60):
        x = -6.1 + j * 0.205
        if -0.9 < x < -0.4 or rnd.random() < 0.12: continue
        if x < -0.6:
            h = rnd.uniform(0.15, 0.36); mb.box((0.17, 0.26, h), (x, 4.95, z + 0.02 + h / 2), rnd.choice(prods))
        else:
            h = rnd.uniform(0.1, 0.2)
            for q in range(2): mb.box((0.085, 0.2, h), (x - 0.045 + q * 0.095, 4.95, z + 0.02 + h / 2), rnd.choice(pharm_cols))
mb.box((0.06, 0.45, 2.4), (-0.65, 4.95, 1.2), K['dark'])
# ceiling light strips
for y in (1.2, 3.6):
    mb.box((11.5, 0.22, 0.04), (0, y, 3.27), K['light'])
# left gondola (depth, shop side)
for side in (-1, 1):
    mb.box((0.9, 3.2, 1.5), (-5.9, 1.2, 0.75), shelf_m)
    for r_ in range(3):
        z = 0.3 + r_ * 0.45
        mb.box((0.05, 3.1, 0.03), (-5.9 + side * 0.47, 1.2, z), K['steel'])
        for j in range(14):
            if rnd.random() < 0.15: continue
            h = rnd.uniform(0.14, 0.3); mb.box((0.17, 0.18, h), (-5.9 + side * 0.36, -0.2 + j * 0.21, z + 0.02 + h / 2), rnd.choice(prods))
# drinks fridge on the right wall (pharmacy side, cool light)
mb.box((0.7, 1.6, 2.1), (6.05, 2.4, 1.05), pm('SH.fridge', '#e9eef2', rough=0.3, metal=0.2))
mb.box((0.04, 1.4, 1.8), (5.69, 2.4, 1.1), M.emissive('SH.fridgeglow', '#dff4ff', 1.5, base='#cfe8f5'))
for r_ in range(4):
    for j in range(6):
        mb.box((0.08, 0.12, 0.26), (5.75, 1.85 + j * 0.22, 0.4 + r_ * 0.45), rnd.choice(prods))
mb.build(None, shop, bevel=0.012)

# front wall (y=-2.4) with a glass shopfront looking onto a bright street
fw = MeshBuilder('SH.front'); wallf = pm('SH.fwall', '#a9d6c8', rough=0.6)
fw.box((13, 0.2, 0.6), (0, -2.4, 0.3), wallf); fw.box((13, 0.2, 0.7), (0, -2.4, 2.95), wallf)
for x in (-6.4, -3.2, 0.0, 3.2, 6.4): fw.box((0.14, 0.24, 2.0), (x, -2.4, 1.6), K['dark'])
fw.box((13, 0.24, 0.1), (0, -2.4, 2.6), K['dark']); fw.box((13, 0.24, 0.08), (0, -2.4, 0.62), K['dark'])
outside = M.emissive('SH.outside', '#fff1d6', 2.2, base='#fff1d6')
fw.box((14, 0.05, 3.2), (0, -3.6, 1.6), outside)
rnd2 = random.Random(9)
for i in range(9):  # street facades in silhouette beyond the glass
    w_, h_ = rnd2.uniform(1.0, 2.0), rnd2.uniform(1.2, 2.6)
    fw.box((w_, 0.1, h_), (-6 + i * 1.5, -3.4, 0.6 + h_ / 2), pm(f'SH.fac{i % 3}', ['#f2c9a0', '#cfe3d8', '#f5dcc4'][i % 3], rough=0.7))
    for r_ in range(int(h_ / 0.45)):
        fw.box((w_ * 0.7, 0.12, 0.18), (-6 + i * 1.5, -3.38, 0.95 + r_ * 0.45), pm('SH.facwin', '#6f8fa8', rough=0.2))
fw.box((14, 0.6, 0.6), (0, -3.0, 0.3), pm('SH.pave', '#c9c2b8', rough=0.8))
fw.build(None, shop, bevel=0.01)
T('SH.door', 'PULL', 0.08, '#e0322f', (-1.6, -2.3, 1.2), coll=shop, rot=(R90, 0, math.pi))
for i, x in enumerate((-4.8, 4.8)):
    sign(f'SH.promo{i}', ['FRESH\nDRINKS', 'OPEN\n7AM-11PM'][i], 0.11, '#ffffff', ['#e0322f', '#1f9e94'][i], (x, -2.27, 1.7), 0.8, 0.5, rot_z=math.pi, coll=shop)
# signage
sign('SH.name', 'CORNER MART', 0.26, '#ffffff', '#1f9e94', (-2.9, 5.05, 2.9), 3.0, 0.5, coll=shop, emit=3.0, border='#ffd23f')
sign('SH.loc', 'SINGAPORE', 0.11, '#1a2a2a', '#ffd23f', (-2.9, 5.0, 2.47), 1.35, 0.22, coll=shop)
sign('SH.ph', 'PHARMACY', 0.26, '#ffffff', '#1e8f52', (1.9, 5.05, 2.9), 2.6, 0.5, coll=shop, emit=3.0)
cross = grp('SH.cross', (3.75, 5.0, 2.9), coll=shop); cm = M.emissive('SH.crossm', '#3df28a', 6)
P.box('SH.c1', (0.5, 0.06, 0.16), (0, 0, 0), cm, cross, shop); P.box('SH.c2', (0.16, 0.06, 0.5), (0, 0, 0), cm, cross, shop)
sign('SH.snk', 'SNACKS', 0.1, '#1a1a1e', '#ffd23f', (-5.9, -0.45, 1.75), 0.8, 0.2, coll=shop)
sign('SH.rx', 'PHARMACIST ON DUTY', 0.055, '#ffffff', '#1e8f52', (2.9, 2.43, 0.62), 1.15, 0.12, coll=shop, d=0.02)
# STICKY TALES brand plaque (in-world mark #2) on the pharmacy counter front
brand_plq, brand_txt = sign('SH.brand', 'STICKY TALES', 0.085, '#ffe39a', '#123c2a', (1.45, 2.42, 0.6), 0.95, 0.17, coll=shop, d=0.02, border='#c9a24a', emit=0.6)
# till
till = grp('SH.till', (-4.1, 2.95, 1.0), coll=shop)
P.box('SH.tillb', (0.36, 0.3, 0.18), (0, 0, 0.09), K['dark'], till, shop, bevel=0.02)
P.box('SH.tills', (0.3, 0.04, 0.2), (0, 0.05, 0.3), K['dark'], till, shop, bevel=0.01, rot=(math.radians(-15), 0, 0))
T('SH.tillt', 'CLOSED', 0.045, '#ff5a5a', (0, 0.02, 0.31), parent=till, coll=shop, emit=4, font=DIN, rot=(math.radians(75), 0, 0))
# potted plants + clock
for i, (x, y) in enumerate(((-6.0, 3.9), (5.9, 4.3), (6.0, -1.8))):
    LIB.import_model('ph.potted_plant_04', location=(x, y, 0), rotation=(0, 0, i), scale=4.5, coll=shop)
try: LIB.import_model('ph.wall_clock', location=(-0.65, 5.08, 2.75), rotation=(R90, 0, 0), scale=1.4, coll=shop)
except Exception as e: print('[warn] clock', e)
for x in (-2.9, 1.6):
    core.area(f'SH.key{x}', (x, 2.0, 3.15), (0, 0, 0), energy=300, color=(1.0, 0.86, 0.68), size=2.0)
core.area('SH.back', (0, 4.2, 3.1), (0, 0, 0), energy=160, color=(1.0, 0.92, 0.82), size=5)
core.area('SH.fill', (0, -3.5, 2.4), (72, 0, 0), energy=170, color=(0.7, 0.82, 1.0), size=6)
core.area('SH.window', (0, -2.2, 1.6), (90, 0, 0), energy=260, color=(1.0, 0.88, 0.7), size=8)
# warm pendant practicals over the counters + table (visible shades + soft point lights)
shade_m = M.emissive('SH.shade', '#ffc27a', 6.0, base='#2a2228'); cordm = K['dark']
for i, (x, y) in enumerate(((-3.6, 2.8), (-2.2, 2.8), (-0.9, 2.8), (0.5, 2.8), (1.9, 2.8), (3.3, 2.8), (3.7, 0.75))):
    P.cylinder(f'SH.cord{i}', 0.006, 0.65, (x, y, 2.98), cordm, None, shop, seg=6)
    sh_ = P.cylinder(f'SH.pend{i}', 0.16, 0.16, (x, y, 2.6), pm('SH.pendm', '#1f4a44', rough=0.35, coat=0.5), None, shop, seg=24)
    P.cylinder(f'SH.bulb{i}', 0.11, 0.02, (x, y, 2.51), shade_m, None, shop, seg=20)
    core.point(f'SH.pl{i}', (x, y, 2.4), energy=55, color=(1.0, 0.72, 0.42), radius=0.12, shadow=(i % 2 == 0))
core.area('SH.table', (3.6, 0.6, 3.1), (0, 0, 0), energy=200, color=(1.0, 0.86, 0.7), size=1.5)

# --- gum display rack with roller shutter (on the shop counter, x=-3.1)
RX = -1.9
rack = grp('SH.rack', (RX, 3.06, 1.0), coll=shop)
mbr = MeshBuilder('SH.rackgeo')
mbr.box((0.66, 0.16, 0.02), (0, 0, 0.01), K['dark']); mbr.box((0.66, 0.02, 0.56), (0, 0.08, 0.28), pm('SH.rackback', '#ffe9b0', rough=0.5))
for sx in (-1, 1): mbr.box((0.02, 0.16, 0.56), (sx * 0.33, 0, 0.28), K['dark'])
mbr.box((0.62, 0.14, 0.015), (0, 0.01, 0.27), K['steel'])
gcol = [pm(f'gum{i}', c, rough=0.35, coat=0.6) for i, c in enumerate(['#ff6fa5', '#46c7ff', '#7be07b', '#ffd23f', '#b38cff'])]
for row, z in enumerate((0.03, 0.29)):
    for j in range(7):
        mbr.box((0.07, 0.03, 0.17), (-0.27 + j * 0.09, -0.02, z + 0.09), gcol[(j + row * 2) % 5])
mbr.box((0.72, 0.18, 0.1), (0, -0.01, 0.6), K['dark'])  # shutter housing
mbr.build(rack, shop, bevel=0.006)
T('SH.racklab', 'GUM', 0.07, '#ffd23f', (0, -0.105, 0.6), parent=rack, coll=shop, emit=2.0)
shut = grp('SH.shutter', (0, -0.09, 0.555), parent=rack, coll=shop)  # pivot at the top; mesh hangs down 0.54
shm = stripes('SH.slats', '#d7dce2', '#b7bec8', width=0.02, axis='Z', rough=0.35)
sh_mesh = P.box('SH.shutmesh', (0.64, 0.012, 0.54), (0, 0, -0.27), shm, shut, shop)
shut_lab = T('SH.shutlab', 'ORDINARY\nGUM', 0.06, '#1b2440', (0, -0.012, -0.3), parent=shut, coll=shop, font=AB)
shut_bar = P.box('SH.shutbar', (0.66, 0.025, 0.03), (0, -0.005, -0.54), K['dark'], shut, shop)
# NO SALE placard that gets hung on the shutter (L5)
nosale_g, _ = sign('SH.nosale', 'NO SALE', 0.075, '#ffffff', '#e0322f', (0, -0.125, 0.36), 0.42, 0.14, parent=rack, coll=shop, d=0.015)

# --- gum drawer cabinet (x=-1.95)
DX = -2.98
dcab = grp('SH.dcab', (DX, 2.7, 1.0), coll=shop)
P.box('SH.dcabb', (0.52, 0.32, 0.22), (0, 0.0, 0.11), pm('SH.dcabm', '#fff6e6', rough=0.4, coat=0.3), dcab, shop, bevel=0.01)
drawer = grp('SH.drawer', (0, 0, 0), parent=dcab, coll=shop)
mbd = MeshBuilder('SH.drawergeo'); dm = pm('SH.draw', '#fff6e6', rough=0.4)
mbd.box((0.44, 0.3, 0.012), (0, 0.0, 0.035), pm('SH.drawin', '#e8ddd0', rough=0.6))
for sx in (-1, 1): mbd.box((0.012, 0.3, 0.1), (sx * 0.22, 0, 0.08), dm)
mbd.box((0.44, 0.012, 0.1), (0, 0.15, 0.08), dm)
mbd.box((0.5, 0.02, 0.17), (0, 0.165, 0.1), pm('SH.drawface', '#ff6a5a', rough=0.35, coat=0.5))
mbd.build(drawer, shop, bevel=0.004)
P.box('SH.dcabface', (0.5, 0.012, 0.17), (0, -0.165, 0.11), pm('SH.drawface2', '#ff6a5a', rough=0.35, coat=0.5), dcab, shop)
T('SH.drawlab', 'GUM', 0.07, '#ffffff', (0, -0.173, 0.135), parent=dcab, coll=shop)
T('SH.drawns', 'NO SALE', 0.03, '#ffe39a', (0, -0.173, 0.065), parent=dcab, coll=shop)
# history card (x=-3.85), hinged about Z
CX = -2.32
hcard_g = grp('SH.hcard', (CX, 2.92, 1.0), coll=shop)
P.box('SH.hcbase', (0.22, 0.1, 0.03), (0, 0, 0.015), K['dark'], hcard_g, shop)
hcard = grp('SH.hcardpiv', (0, 0, 0.03), parent=hcard_g, coll=shop)
P.box('SH.hcb', (0.36, 0.015, 0.3), (0, 0, 0.15), pm('SH.hcm', '#fff9ec', rough=0.6), hcard, shop, bevel=0.004)
P.box('SH.hcbk', (0.37, 0.01, 0.31), (0, 0.008, 0.15), pm('SH.hcbkm', '#1f9e94', rough=0.5), hcard, shop)
T('SH.hct1', 'SALE BAN SINCE', 0.035, '#1b2440', (0, -0.009, 0.24), parent=hcard, coll=shop)
T('SH.hct2', '1992', 0.12, '#e0322f', (0, -0.009, 0.12), parent=hcard, coll=shop)
# coin
coin_m = pm('Coin', '#e2b04a', rough=0.2, metal=1.0)
coin_hand = P.cylinder('coin_h', 0.03, 0.006, (0, -0.06, 0.02), coin_m, None, shop, seg=20, rot=(R90, 0, 0))
coin_ctr = P.cylinder('coin_c', 0.03, 0.006, (-2.25, 2.5, 1.003), coin_m, None, shop, seg=20)
# cleaner's tray with scraped gum
tray = grp('SH.tray', (0, 0, 0), coll=shop)
P.box('SH.trayb', (0.46, 0.32, 0.03), (0, 0, 0.015), pm('SH.traym', '#5a6a78', rough=0.4), tray, shop, bevel=0.01)
for i in range(6): gum_blob(f'SH.tg{i}', 0.03, (-0.15 + (i % 3) * 0.14, -0.07 + (i // 3) * 0.12, 0.04), tray, shop, scale=(1.3, 1.0, 0.45))
T('SH.traylab', 'SCRAPED GUM', 0.035, '#ffffff', (0, -0.165, 0.016), parent=tray, coll=shop)
# pharmacy: medical gum drawer (x=0.5)
mcab = grp('SH.mcab', (0.5, 2.85, 1.0), coll=shop)
P.box('SH.mcabb', (0.56, 0.32, 0.16), (0, 0, 0.08), white, mcab, shop, bevel=0.01)
mdraw = grp('SH.mdraw', (0, 0, 0), parent=mcab, coll=shop)
mbm = MeshBuilder('SH.mdrawgeo')
mbm.box((0.48, 0.3, 0.012), (0, 0, 0.035), pm('SH.mdin', '#e9f2ee', rough=0.6))
for sx in (-1, 0, 1): mbm.box((0.012, 0.3, 0.08), (sx * 0.24 if sx else 0, 0, 0.07), white)
mbm.box((0.48, 0.012, 0.08), (0, -0.15, 0.07), white)
mbm.box((0.54, 0.02, 0.14), (0, 0.165, 0.075), green)
mbm.build(mdraw, shop, bevel=0.004)
T('SH.mdlab', 'MEDICAL GUM', 0.05, '#ffffff', (0, 0.177, 0.075), parent=mdraw, coll=shop, rot=(R90, 0, math.pi))
def gum_pack(name, label, color, parent, loc, rot=(0, 0, 0)):
    g = grp(name, loc, parent=parent, coll=shop); g.rotation_euler = rot
    P.box(name + '.b', (0.2, 0.13, 0.03), (0, 0, 0.015), pm(name + '.m', color, rough=0.35, coat=0.5), g, shop, bevel=0.006)
    P.box(name + '.w', (0.17, 0.07, 0.002), (0, 0.0, 0.031), K['white'], g, shop)
    T(name + '.t', label, 0.032, '#1b2440', (0, 0.0, 0.034), parent=g, coll=shop, rot=(0, 0, math.pi if parent is not None and parent.name == 'SH.mdraw' else 0))
    return g
# packs lying in the drawer compartments (labels on top)
pk_nic_d = gum_pack('PK.nic_d', 'NICOTINE', '#46a8ff', mdraw, (-0.12, 0.0, 0.042))
pk_den_d = gum_pack('PK.den_d', 'DENTAL', '#7be0b0', mdraw, (0.12, 0.0, 0.042))
# nicotine pack copies: in pharmacist hand / on counter / in hero hand
pk_nic_ctr = gum_pack('PK.nic_c', 'NICOTINE', '#46a8ff', None, (0.72, 2.72, 1.0), rot=(0, 0, 0.15))
pk_nic_ctr2 = gum_pack('PK.nic_c2', 'NICOTINE', '#46a8ff', None, (0.86, 2.6, 1.0), rot=(0, 0, -0.1))
# ledger
ledger = grp('SH.ledger', (1.5, 2.95, 1.0), coll=shop); ledger.rotation_euler = (0, 0, -0.12)
P.box('SH.lgc', (0.56, 0.36, 0.02), (0, 0, 0.01), pm('SH.lgcm', '#7a2338', rough=0.5), ledger, shop, bevel=0.004)
P.box('SH.lgp', (0.53, 0.33, 0.012), (0, 0, 0.026), K['paper'], ledger, shop)
for i in range(6): P.box(f'SH.lgl{i}', (0.22, 0.004, 0.001), (0.13, 0.12 - i * 0.05, 0.033), pm('SH.lgline', '#9aa8c8', rough=0.6), ledger, shop)
for i in range(3): P.box(f'SH.lgw{i}', (0.18, 0.012, 0.001), (-0.14, 0.12 - i * 0.05, 0.034), pm('SH.lgink', '#2a3a6a', rough=0.6), ledger, shop)
T('SH.lgname', 'NAME:', 0.04, '#2a3a6a', (-0.2, -0.06, 0.034), parent=ledger, coll=shop, rot=(0, 0, 0), font=FUT, align='LEFT')
sam = [T(f'SH.lg{c}{i}', c, 0.05, '#1a2a8a', (-0.02 + i * 0.045, -0.06, 0.034), parent=ledger, coll=shop, rot=(0, 0, 0), font=FUT, align='LEFT')
       for i, c in enumerate('SAM')]
pen_hand = P.cylinder('pen_h', 0.008, 0.15, (0, -0.05, 0.03), pm('Pen', '#1a2a8a', rough=0.3, coat=0.6), None, shop, seg=10, rot=(0.5, 0, 0))
# dispensing bag (PHARMACY ONLY)
def make_bag(name, parent=None, loc=(0, 0, 0)):
    g = grp(name, loc, parent=parent, coll=shop)
    P.box(name + '.b', (0.2, 0.12, 0.24), (0, 0, 0.12), pm(name + '.m', '#fbf7ee', rough=0.8), g, shop, bevel=0.006)
    fl = grp(name + '.flp', (0, 0.06, 0.24), parent=g, coll=shop)
    P.box(name + '.f', (0.2, 0.004, 0.07), (0, 0, 0.035), pm(name + '.fm', '#f1ebdc', rough=0.8), fl, shop)
    P.box(name + '.s', (0.16, 0.003, 0.05), (0, -0.062, 0.1), pm(name + '.sm', '#1e8f52', rough=0.4), g, shop)
    T(name + '.t', 'PHARMACY\nONLY', 0.026, '#ffffff', (0, -0.065, 0.1), parent=g, coll=shop)
    return g, fl
bag_ctr, bag_flap = make_bag('BAG.c', loc=(0.5, 2.9, 1.16))
# snack clip-strip by the pharmacy counter end (the habitual reach)
snk = grp('SH.snkrack', (-0.02, 2.8, 1.0), coll=shop)
P.box('SH.snkbase', (0.4, 0.25, 0.03), (0, 0, 0.015), K['steel'], snk, shop)
for i in range(3):
    P.box(f'SH.chip{i}', (0.12, 0.05, 0.17), (-0.13 + i * 0.13, -0.02 + 0.04 * (i % 2), 0.12), [gcol[0], gcol[3], gcol[1]][i], snk, shop, bevel=0.025)
sign('SH.snkh', 'SNACKS', 0.04, '#1a1a1e', '#ffd23f', (0, 0.05, 0.3), 0.3, 0.08, parent=snk, coll=shop, d=0.015)
# back counter (behind pharmacist): carton + roll-shutter cubby + stock hatch
mbk = MeshBuilder('SH.backctr')
mbk.box((2.6, 0.6, 0.95), (2.3, 4.4, 0.475), white); mbk.box((2.66, 0.66, 0.05), (2.3, 4.4, 0.975), top)
mbk.box((0.62, 0.55, 0.04), (1.95, 4.42, 1.5), K['dark'])           # cubby roof
for sx in (1.64, 2.26): mbk.box((0.03, 0.55, 0.5), (sx, 4.42, 1.25), K['dark'])
mbk.box((0.9, 0.06, 0.9), (3.2, 5.08, 1.35), K['dark'])              # hatch frame
mbk.box((0.72, 0.03, 0.62), (3.2, 5.04, 1.35), pm('SH.hatchhole', '#07070a', rough=1.0))
mbk.build(None, shop, bevel=0.008)
sign('SH.hatchl', 'STOCK IN', 0.06, '#ffffff', '#30343e', (3.2, 5.02, 1.92), 0.6, 0.12, coll=shop, d=0.02)
cub_sh = grp('SH.cubsh', (1.95, 4.13, 1.48), coll=shop)
P.box('SH.cubshm', (0.6, 0.01, 0.48), (0, 0, -0.24), shm, cub_sh, shop)
hatch_door = grp('SH.hatchdoor', (3.2, 5.0, 1.66), coll=shop)
P.box('SH.hdm', (0.74, 0.02, 0.62), (0, 0, -0.31), pm('SH.hdmm', '#c8ced6', rough=0.3, metal=0.5), hatch_door, shop)
def carton(name, loc):
    g = grp(name, loc, coll=shop)
    P.box(name + '.b', (0.34, 0.26, 0.24), (0, 0, 0.12), K['card'], g, shop, bevel=0.008)
    P.box(name + '.tp', (0.35, 0.04, 0.005), (0, 0, 0.242), pm('Tape', '#d9c08a', rough=0.5), g, shop)
    T(name + '.t', 'ORDINARY\nGUM', 0.045, '#7a1a1a', (0, -0.132, 0.12), parent=g, coll=shop)
    return g
cart1 = carton('CT.1', (1.35, 4.32, 1.0))
cart2 = carton('CT.2', (3.2, 5.3, 1.06))
# customer table corner (x~3.7, y~0.75)
tbl = grp('SH.tbl', (3.7, 0.75, 0), coll=shop)
P.cylinder('SH.tbltop', 0.48, 0.04, (0, 0, 0.76), pm('SH.tblm', '#f3efe8', rough=0.25, coat=0.6), tbl, shop, seg=40)
P.cylinder('SH.tblped', 0.04, 0.74, (0, 0, 0.37), K['steel'], tbl, shop, seg=16)
P.cylinder('SH.tblbase', 0.25, 0.03, (0, 0, 0.015), K['dark'], tbl, shop, seg=32)
gum_blob('SH.oldgum', 0.022, (0.15, 0.25, 0.735), tbl, shop, scale=(1.2, 1, 0.5))  # someone's old gum under the table
try:
    LIB.import_model('ph.plastic_monobloc_chair_01', location=(4.45, 0.75, 0), rotation=(0, 0, R90), scale=1.15, coll=shop)
except Exception as e: print('[warn] chair', e)
bin_g = grp('SH.bin', (4.8, 1.32, 0), coll=shop)
P.cylinder('SH.binb', 0.17, 0.48, (0, 0, 0.24), pm('SH.binm', '#2f7fd6', rough=0.3, coat=0.5), bin_g, shop, seg=32)
P.cylinder('SH.binrim', 0.175, 0.03, (0, 0, 0.47), K['steel'], bin_g, shop, seg=32)
bin_lid = grp('SH.binlidp', (0, 0.17, 0.49), parent=bin_g, coll=shop)
P.cylinder('SH.binlid', 0.175, 0.025, (0, -0.17, 0.012), K['steel'], bin_lid, shop, seg=32)
bl_g, _ = sign('SH.binl', 'BIN', 0.06, '#ffffff', '#1d4f8f', (0, -0.172, 0.3), 0.18, 0.09, parent=bin_g, coll=shop, d=0.01)
bl_g.rotation_euler = (0, 0, 0)
sign('SH.poster', 'NO LITTERING', 0.09, '#ffffff', '#e0322f', (6.38, 1.2, 1.9), 1.2, 0.3, rot_z=R90, coll=shop)
INK.ink_world([shop], thickness=0.012, rel=0.003, max_thickness=0.03)

# ================================================================== METRO CARRIAGE + PLATFORM (x=60, y=40)
X0, Y0 = 60.0, 40.0
tr_c = core.collection('Train')
mt = MeshBuilder('TR.shell')
body = pm('TR.body', '#e9edf0', rough=0.3); seat = M.cloth('TR.seat', '#2f6fd6', pattern='#ffd23f', scale=12)
trfloor = pm('TR.floor', '#5f6670', rough=0.55); win = M.emissive('TR.win', '#bfe3ff', 1.6, base='#bfe3ff')
Wd, Lc, Hc = 2.9, 16.0, 2.35
y_in, y_out = Y0 - Wd / 2, Y0 + Wd / 2
mt.box((Lc, Wd, 0.1), (X0, Y0, -0.05), trfloor); mt.box((Lc, Wd, 0.1), (X0, Y0, Hc + 0.05), body)
mt.box((Lc, 0.1, Hc), (X0, y_in - 0.05, Hc / 2), body)   # near wall (behind camera)
# far wall (+Y) with a door opening at x in [59.3, 60.7], h 2.0, and windows
for x0_, x1_ in ((X0 - Lc / 2, 59.3), (60.7, X0 + Lc / 2)):
    cx_ = (x0_ + x1_) / 2; L_ = x1_ - x0_
    mt.box((L_, 0.1, 0.85), (cx_, y_out + 0.05, 0.425), body)
    mt.box((L_, 0.1, 0.55), (cx_, y_out + 0.05, Hc - 0.275), body)
    mt.box((L_, 0.04, 0.95), (cx_, y_out + 0.08, 1.325), win)
    for k in range(int(L_ / 1.4) + 1): mt.box((0.12, 0.12, 0.95), (x0_ + 0.2 + k * 1.4, y_out + 0.04, 1.325), body)
    # long bench seats along the far wall
    mt.box((L_ - 0.4, 0.5, 0.1), (cx_, y_out - 0.3, 0.45), seat); mt.box((L_ - 0.4, 0.1, 0.45), (cx_, y_out - 0.06, 0.72), seat)
    mt.box((L_ - 0.4, 0.4, 0.4), (cx_, y_out - 0.3, 0.2), pm('TR.seatbase', '#bfc6ce', rough=0.4, metal=0.4))
mt.box((0.08, 0.14, 2.22), (59.26, y_out + 0.02, 1.11), K['dark']); mt.box((0.08, 0.14, 2.22), (60.74, y_out + 0.02, 1.11), K['dark'])
mt.box((1.56, 0.14, 0.1), (X0, y_out + 0.02, 2.27), K['dark'])
mt.box((1.4, 0.5, 0.004), (X0, y_out - 0.25, 0.002), pm('TR.yellow', '#ffd23f', rough=0.5))
mt.box((0.04, Wd, 0.04), (X0, Y0, 2.25), K['steel'])
for sx in (-1, 1):
    mt.box((Lc, 0.04, 0.04), (X0, Y0 + sx * 0.75, 2.2), K['steel'])
    for k in range(18):
        x = X0 - 7.5 + k * 0.85
        if 57.5 < x < 62.5: continue
        mt.cyl(0.01, 0.24, (x, Y0 + sx * 0.75, 2.07), K['steel'], 8)
        mt.box((0.13, 0.03, 0.14), (x, Y0 + sx * 0.75, 1.9), pm('TR.handle', '#ffd23f', rough=0.4))
for x in (61.0, 63.4, 56.0, 57.6): mt.cyl(0.025, Hc, (x, Y0 + 0.25 if x == 61.0 else Y0 + 0.2, Hc / 2), K['steel'], 14)
for k in range(2): mt.box((Lc, 0.35, 0.03), (X0, Y0 - 0.5 + k * 1.0, Hc - 0.02), K['light'])
# route strip above windows (fictional)
mt.box((5.0, 0.02, 0.18), (56.4, y_out - 0.02, 1.95), K['white']); mt.box((4.8, 0.025, 0.03), (56.4, y_out - 0.03, 1.95), pm('TR.line', '#2bb673', rough=0.4))
for i in range(8): mt.cyl(0.035, 0.03, (54.2 + i * 0.63, y_out - 0.04, 1.95), K['white'], 14, rot=(R90, 0, 0))
# platform beyond the doors
plat = pm('TR.plat', '#cfd3d6', rough=0.5)
mt.box((20, 4.5, 0.1), (X0, y_out + 2.3, -0.05), plat)
mt.box((20, 0.4, 0.004), (X0, y_out + 0.5, 0.002), pm('TR.edge', '#ffd23f', rough=0.5))
mt.box((20, 0.2, 3.2), (X0, y_out + 4.4, 1.6), tiles('TR.wall', '#9fc3d6', '#7fa8c0', 0.3))
mt.box((20, 4.5, 0.1), (X0, y_out + 2.3, 3.0), pm('TR.platceil', '#3a3f48', rough=0.6))
mt.box((20, 0.3, 0.05), (X0, y_out + 2.0, 2.95), K['light'])
mt.build(None, tr_c, bevel=0.01)
sign('TR.stn', 'KAMPONG VIEW', 0.2, '#ffffff', '#2a2f3a', (X0 + 0.9, y_out + 4.28, 2.1), 2.6, 0.42, coll=tr_c, emit=2.0)
board_ok = sign('TR.brd1', 'NEXT TRAIN  2 MIN', 0.1, '#ffb22e', '#101014', (X0 - 0.15, y_out + 4.28, 1.45), 1.5, 0.26, coll=tr_c, emit=6, font=DIN)[0]
board_bad = sign('TR.brd2', 'SERVICE STOPPED', 0.1, '#ff3b30', '#101014', (X0 - 0.15, y_out + 4.26, 1.45), 1.5, 0.26, coll=tr_c, emit=7, font=DIN)[0]
# status LED panel above the door (inside)
st = {}
for k_, (txt, col) in {'open': ('DOORS OPEN', '#7fffa0'), 'closing': ('DOORS CLOSING', '#ffb22e'), 'blocked': ('DOOR BLOCKED', '#ff3b30')}.items():
    st[k_] = sign(f'TR.st_{k_}', txt, 0.085, col, '#101014', (X0, y_out - 0.03 - (0.002 if k_ == 'blocked' else 0), 2.2), 1.2, 0.18, coll=tr_c, emit=6, font=DIN, d=0.03)[0]
# history placard
sign('TR.hist', 'GUM BAN 1992', 0.06, '#1b2440', '#ffd23f', (61.6, y_out - 0.02, 1.95), 0.8, 0.14, coll=tr_c, d=0.02)
# sliding doors (panels just outside the wall plane)
doorm = pm('TR.door', '#c9d0d8', rough=0.25, metal=0.4)
doors = {}
for side in (-1, 1):
    d = grp(f'TR.door{side}', (X0 + side * 0.35, y_out + 0.11, 0), coll=tr_c)
    P.box(f'TR.dp{side}', (0.7, 0.04, 2.2), (0, 0, 1.1), doorm, d, tr_c, bevel=0.01)
    P.box(f'TR.dw{side}', (0.42, 0.045, 0.85), (0, 0, 1.35), M.principled(f'TR.dwin{side}', '#cfe6f5', rough=0.05, spec=0.9), d, tr_c)
    P.box(f'TR.de{side}', (0.03, 0.05, 2.2), (-side * 0.35, 0, 1.1), pm('TR.rubber', '#1a1a1e', rough=0.8), d, tr_c)
    doors[side] = d
door_gum = gum_blob('TR.gum', 0.045, (0.37, -0.03, 1.15), doors[-1], tr_c, scale=(0.9, 1.0, 1.3))
door_strand = strand('TR.strand', tr_c)
for x in (56.5, 60.0, 63.5):
    core.area(f'TR.l{x}', (x, Y0, Hc - 0.05), (0, 0, 0), energy=170, color=(0.88, 0.95, 1.0), size=2.5)
for x in (58.0, 62.0):
    core.point(f'TR.warm{x}', (x, y_out + 1.6, 2.6), energy=120, color=(1.0, 0.7, 0.4), radius=0.2)
core.area('TR.plat', (X0, y_out + 2.0, 2.9), (0, 0, 0), energy=150, color=(1.0, 0.95, 0.85), size=4)
core.area('TR.fill', (X0 - 1.5, Y0 - 1.2, 1.6), (80, 0, -20), energy=120, color=(0.85, 0.9, 1.0), size=2)
INK.ink_world([tr_c], thickness=0.01, rel=0.003, max_thickness=0.025)

# ================================================================== LIFT LOBBY (x=-60)
LX = -60.0
lb = core.collection('Lobby')
lfloor = tiles('LB.floor', '#e4e0d8', '#c9c2b6', 0.6)
_room('LB', 7.0, 3.0, 3.0, '#e9edf2', lfloor, lb, window=None)
for o in lb.objects:
    if o.parent is None: o.location.x += LX
ml = MeshBuilder('LB.fit')
panel = pm('LB.wood', '#a8774e', rough=0.45, coat=0.3)
ml.box((7.0, 0.05, 1.0), (LX, 2.87, 0.5), panel)
ml.box((7.0, 0.07, 0.05), (LX, 2.86, 1.02), K['steel'])
# lift: steel doors + frame
ml.box((1.5, 0.08, 2.3), (LX - 1.9, 2.86, 1.15), K['dark'])
ml.box((0.62, 0.05, 2.1), (LX - 2.22, 2.82, 1.05), K['steel']); ml.box((0.62, 0.05, 2.1), (LX - 1.58, 2.82, 1.05), K['steel'])
ml.box((0.01, 0.06, 2.1), (LX - 1.9, 2.8, 1.05), K['dark'])
# call panel
ml.box((0.18, 0.04, 0.34), (LX - 0.85, 2.84, 1.12), K['steel'])
# mailbox bank 3x4
mbx = pm('LB.mail', '#5b6f8f', rough=0.35, metal=0.3)
ml.box((1.5, 0.3, 1.25), (LX + 0.45, 2.8, 1.12), K['dark'])
for r_ in range(4):
    for c_ in range(4):
        ml.box((0.34, 0.03, 0.27), (LX - 0.06 + c_ * 0.35, 2.645, 0.66 + r_ * 0.3), mbx)
        ml.box((0.2, 0.035, 0.02), (LX - 0.06 + c_ * 0.35, 2.64, 0.73 + r_ * 0.3), K['dark'])
# bench + notice board
ml.box((1.4, 0.4, 0.06), (LX + 2.4, 2.5, 0.45), panel); ml.box((0.06, 0.35, 0.42), (LX + 1.8, 2.5, 0.21), K['steel']); ml.box((0.06, 0.35, 0.42), (LX + 3.0, 2.5, 0.21), K['steel'])
ml.box((0.9, 0.03, 0.6), (LX + 2.4, 2.87, 1.75), pm('LB.cork', '#c9a06a', rough=0.9))
for i in range(5): ml.box((0.2, 0.035, 0.25), (LX + 2.08 + (i % 3) * 0.3, 2.86, 1.62 + (i // 3) * 0.27), [K['white'], pm('LB.pk', '#ffcf5a', rough=.6)][i % 2])
ml.box((5.5, 0.2, 0.03), (LX, 1.4, 2.98), K['light'])
ml.build(None, lb, bevel=0.008)
sign('LB.lift', 'LIFT', 0.14, '#ffffff', '#2a2f3a', (LX - 1.9, 2.82, 2.48), 0.8, 0.26, coll=lb, emit=2.0)
T('LB.floorno', '3', 0.12, '#ff9a2a', (LX - 1.9, 2.79, 2.48), coll=lb, emit=5, font=DIN).location.x += 0.3
sign('LB.mailh', 'MAIL', 0.14, '#ffffff', '#2a2f3a', (LX + 0.45, 2.62, 1.95), 0.75, 0.24, coll=lb, emit=2.0)
sign('LB.blk', 'BLK 27', 0.12, '#1b2440', '#ffd23f', (LX + 2.4, 2.86, 2.35), 0.7, 0.2, coll=lb)
for r_ in range(4):
    for c_ in range(4):
        T(f'LB.no{r_}{c_}', f'{(3 - r_) * 4 + c_ + 1:02d}', 0.035, '#ffffff', (LX - 0.06 + c_ * 0.35 - 0.11, 2.628, 0.58 + r_ * 0.3), coll=lb, font=DIN)
btn_up = P.cylinder('LB.btnup', 0.035, 0.02, (LX - 0.85, 2.815, 1.18), M.emissive('LB.btnm', '#ffcf5a', 1.5, base='#ffffff'), None, lb, seg=20, rot=(R90, 0, 0))
P.cylinder('LB.btndn', 0.035, 0.02, (LX - 0.85, 2.815, 1.06), pm('LB.btn2', '#e8e8e8', rough=0.3), None, lb, seg=20, rot=(R90, 0, 0))
btn_gum = gum_blob('LB.btngum', 0.03, (LX - 0.85, 2.795, 1.18), None, lb, scale=(1.1, 0.6, 0.9))
btn_strand = strand('LB.bstrand', lb)
flap = grp('LB.flap', (LX + 0.29, 2.62, 1.25), coll=lb)   # mailbox 07 slot flap (hinged at top)
P.box('LB.flapm', (0.22, 0.012, 0.05), (0, 0, -0.025), K['steel'], flap, lb)
flap_gum = gum_blob('LB.flapgum', 0.02, (LX + 0.29, 2.61, 1.21), None, lb, scale=(1.4, 0.6, 0.7))
env_strand = strand('LB.estrand', lb)
def envelope(name, parent=None, loc=(0, 0, 0)):
    g = grp(name, loc, parent=parent, coll=lb)
    P.box(name + '.b', (0.2, 0.006, 0.12), (0, 0, 0), pm('Env', '#f4ecd8', rough=0.8), g, lb)
    P.box(name + '.s', (0.035, 0.008, 0.035), (0.07, -0.002, 0.035), pm('Stamp', '#e0322f', rough=0.6), g, lb)
    return g
env_w = envelope('LB.envw')
for p_, (x, y, s_) in {'a': (LX + 3.1, 2.0, 5.0), 'b': (LX - 3.0, 2.3, 5.0)}.items():
    LIB.import_model('ph.potted_plant_04', location=(x, y, 0), scale=s_, coll=lb)
core.area('LB.key', (LX - 0.4, 1.4, 2.9), (0, 0, 0), energy=240, color=(1.0, 0.86, 0.68), size=3)
core.area('LB.fill', (LX + 1.0, -2.5, 2.2), (72, 0, 0), energy=140, color=(0.7, 0.82, 1.0), size=4)
for i, x in enumerate((LX - 2.9, LX - 0.4, LX + 1.6)):  # warm wall sconces
    P.box(f'LB.sc{i}', (0.22, 0.08, 0.3), (x, 2.84, 2.05), M.emissive('LB.scm', '#ffcf8a', 5.0, base='#3a2a1c'), coll=lb, bevel=0.02)
    core.point(f'LB.scl{i}', (x, 2.6, 2.05), energy=45, color=(1.0, 0.72, 0.45), radius=0.1, shadow=False)
INK.ink_world([lb], thickness=0.012, rel=0.003, max_thickness=0.03)

# ================================================================== CAST
cst = core.collection('Cast')
hero = CA.cast('Hero', 'hero', coll=cst, expression='smile', overrides={'tee': '#2f6fd6'})
keeper = CA.cast('Keeper', 'casual', hair='crop', hair_color='#2a1a12', coll=cst, overrides={'tee': '#f1e6cf', 'outer': '#2a9d55'})
cleaner = CA.cast('Cleaner', 'casual', hair='crop', hair_color='#1a1a1e', coll=cst, props=['clipboard'],
                  overrides={'tee': '#e0a030', 'outer': '#23365e'})
pharm = CA.cast('Pharm', 'pharmacist', hair='bun', hair_color='#2a1a12', coll=cst, overrides={'tee': '#23365e'})
commuter = CA.cast('Commuter', 'casual', hair='long', hair_color='#4a2c1c', coll=cst, overrides={'tee': '#9aa0a8', 'outer': '#7a2338'})
friend = CA.cast('Friend', 'hoodie', hair='curly', hair_color='#1a1a1e', coll=cst, overrides={'tee': '#ffd23f', 'outer': '#7b5bd6'})
riders = [CA.cast(f'Rider{i}', o, hair=h, coll=cst, seed=31 + i, overrides={'tee': t})
          for i, (o, h, t) in enumerate((('office', 'bun', '#f6f4ee'), ('student', 'crop', '#ffd23f'), ('casual', 'curly', '#ff6f91')))]
# hand props
clip = cleaner.props['clipboard']
T('CL.head', 'CLEANUP\nBILL', 0.034, '#c0392b', (0, -0.064, 0.1), parent=clip, coll=cst)
for i in range(4): P.box(f'CL.ln{i}', (0.14, 0.002, 0.008), (0, -0.064, 0.03 - i * 0.03), pm('CL.lnm', '#8a94a8', rough=0.6), clip, cst)
bill = grp('CL.bill', (0, -0.06, -0.1), parent=clip, coll=cst)
bm_ = P.box('CL.billm', (0.17, 0.003, 1.0), (0, 0, -0.5), stripes('CL.billlines', '#fbfaf4', '#c9cfdb', width=0.012, axis='Z', rough=0.8), bill, cst)
for o, b, k, loc in ((coin_hand, hero, 'R', (0, -0.05, 0.02)), (pen_hand, pharm, 'L', (0, -0.05, 0.03))):
    o.parent = b.hands[k]; o.location = loc
pk_nic_ph = gum_pack('PK.nic_ph', 'NICOTINE', '#46a8ff', pharm.hands['R'], (0, -0.08, 0.02), rot=(math.radians(-70), 0, 0))
pk_nic_he = gum_pack('PK.nic_he', 'NICOTINE', '#46a8ff', hero.hands['R'], (0, -0.08, 0.02), rot=(math.radians(-70), 0, 0))
bag_he, _ = make_bag('BAG.he', parent=hero.hands['R'], loc=(0.05, -0.08, -0.12))
bag_tbl, _ = make_bag('BAG.tb', loc=(3.48, 0.9, 0.78))
env_h = envelope('LB.envh', parent=hero.hands['R'], loc=(0, -0.08, 0.03))
wrap_h = P.box('WR.h', (0.09, 0.004, 0.07), (0, -0.07, 0.03), pm('Wrap', '#ffffff', rough=0.3, coat=0.5), hero.hands['R'], cst)
wrap_f = P.box('WR.f', (0.09, 0.004, 0.07), (0, -0.06, 0.03), bpy.data.materials['Wrap'], friend.hands['R'], cst)
gum_f = gum_blob('GUM.f', 0.022, (0, -0.06, 0.04), friend.hands['R'], cst)
gum_cm = gum_blob('GUM.cm', 0.022, (0, -0.06, 0.05), commuter.hands['L'], cst)
nos_h = sign('SH.nosaleh', 'NO SALE', 0.075, '#ffffff', '#e0322f', (0, -0.08, 0.05), 0.42, 0.14, parent=keeper.hands['R'], coll=cst, d=0.015)[0]
phone = CA.prop('phone', 'PH.hero', cst); phone.parent = hero.hands['R']; phone.location = (0, 0, 0)
phone.rotation_euler = (0, 0, 0)
T('PH.share', 'SHARE', 0.022, '#ffffff', (0, -0.041, 0.07), parent=phone, coll=cst, emit=3)
P.box('PH.btn', (0.06, 0.003, 0.025), (0, -0.04, 0.02), M.emissive('PH.btnm', '#ff6a3d', 3), phone, cst)
for o in phone.children:
    if o.name.startswith('PH.hero.p') and o.data.materials and 'PhoneScreen' in o.data.materials[0].name:
        pass

# ================================================================== ACTING
A_ = KA
W = lambda *p: Vector(p)
hero_a, keep_a, cl_a, ph_a, cm_a, fr_a = (KA.Actor(b, offstage=(i * 10, 300, -200)) for i, b in enumerate((hero, keeper, cleaner, pharm, commuter, friend)))
fc = lambda dx, dy: KA.face(dx, dy)

# ---------- SHOP L1-L2 [0,229)
STAND_FEET = {'L': [(0, (0.13, 0.0, -0.66))], 'R': [(0, (-0.13, 0.0, -0.66))]}   # behind-counter shuffles: feet hidden, never kick the counter
HS = (-2.42, 2.05)
hero_a.seg(0, 228, swing=0.4, root=[(0, (-4.1, 1.05)), (44, (-2.95, 1.55)), (66, HS)],
           heading=[(0, fc(1, 0.35)), (44, fc(1, 0.5)), (70, fc(0.05, 1)), (100, fc(0.05, 1)), (112, fc(0.7, 0.5)), (150, fc(0.7, 0.6)), (196, fc(0.8, 0.5)), (228, fc(0.9, 0.3))],
           hands={'R': [(0, (-0.22, -0.4, 0.36)), (60, (-0.22, -0.4, 0.38)), (88, (-0.22, -0.4, 0.38)), (100, (-0.34, -0.25, 0.25)), (112, (-0.36, 0.02, 0.2))],
                  'L': [(0, (0.36, 0.02, 0.2)), (104, (0.36, 0.02, 0.2)), (112, (0.3, -0.12, 0.52)), (126, (0.3, -0.12, 0.52)), (136, (0.36, 0.02, 0.2))]},
           hands_world={'R': [(64, (-2.25, 2.5, 1.1)), (76, (-2.25, 2.5, 1.08))], 'L': [(90, (-2.9, 2.45, 1.42)), (100, (-2.9, 2.45, 1.42))]},
           hw={'R': [(62, 0), (68, 1), (78, 1), (86, 0)], 'L': [(86, 0), (92, 1), (100, 1), (106, 0)]},
           head=[(0, (0.05, 0, 0)), (60, (0.1, 0, 0)), (92, (0.12, 0, 0.2)), (100, (0.0, 0.15, 0)), (126, (0.0, 0.18, 0.1)), (140, (0.05, 0, 0.15)), (165, (0.1, 0.1, -0.1)), (195, (0.05, 0, -0.1)), (212, (0.0, 0.0, -0.2)), (228, (0.0, 0.0, -0.15))],
           torso=[(0, (0, 0, 0)), (62, (0, 0, 0)), (68, (0.12, 0, 0)), (80, (0.05, 0, 0)), (205, (0, 0, 0)), (215, (-0.12, 0, 0.15)), (228, (-0.1, 0, 0.12))],
           brow=[(0, (0.3, 0.3)), (96, (0.3, 0.3)), (104, (1.0, 0.2)), (140, (0.9, 0.2)), (160, (0.5, 0.5))],
           mouth=[(0, 'smile'), (98, 'o'), (112, 'worried'), (150, 'flat'), (205, 'worried')],
           eyes=[(0, 0), (98, 0), (102, -0.6), (118, 0)])
KS = (-2.62, 3.45); KR = (-1.24, 3.45); KB = 3.66  # KB: walk-behind lane (clear of the rack)
keep_a.seg(0, 228, root=[(0, KS), (108, KS), (112, (-2.3, KB)), (118, (-1.5, KB)), (122, KR), (150, KR), (154, (-1.5, KB)), (160, (-2.3, KB)), (164, KS)], heading=[(0, 0.0)], feet=STAND_FEET, swing=0.3,
           torso=[(0, (0.1, 0, 0)), (14, (0.1, 0, 0)), (24, (0.03, 0, 0)), (120, (0.03, 0, 0)), (126, (0.12, 0, 0)), (150, (0.12, 0, 0)), (156, (0.03, 0, 0)), (166, (0.03, 0, 0)), (172, (0.08, 0, 0)), (186, (0.03, 0, 0))],
           hands_world={'R': [(0, (DX, 3.18, 1.17)), (12, (DX, 2.93, 1.17)), (124, (RX + 0.38, 2.92, 1.5)), (128, (RX + 0.38, 2.92, 1.48)), (148, (RX + 0.38, 2.92, 1.12))],
                        'L': [(166, (CX - 0.1, 2.9, 1.2)), (180, (CX, 2.88, 1.2))]},
           hw={'R': [(0, 1), (14, 1), (24, 0), (118, 0), (126, 1), (150, 1), (158, 0)], 'L': [(160, 0), (168, 1), (182, 1), (190, 0)]},
           head=[(0, (0.25, 0, 0)), (16, (0.1, 0, 0)), (96, (0.1, 0, 0)), (99, (0.05, 0, 0.25)), (102, (0.05, 0, -0.25)), (105, (0.05, 0, 0.22)), (108, (0.05, 0, -0.1)), (114, (0.1, 0, -0.2)), (150, (0.1, 0, -0.1)), (175, (0.15, 0, 0.3)), (195, (0, 0, -0.1)), (215, (0.15, 0, -0.5))],
           brow=[(0, (0.0, 0.0)), (96, (0.7, 0.7)), (130, (0.2, 0.2))],
           mouth=[(0, 'flat'), (96, 'worried'), (130, 'flat')])
# cleaner comes through the staff gap carrying the tray, sets it on the counter end on 'reason' (f210)
CLS = (-0.9, 3.05)
cl_a.seg(185, 228, root=[(185, (-0.9, 4.35)), (208, CLS)], heading=[(185, fc(0, -1)), (204, fc(0, -1)), (212, fc(-1, -0.5))],
         hands={'L': [(185, (0.2, -0.45, 0.36)), (218, (0.2, -0.45, 0.4)), (222, (0.28, -0.3, 0.55)), (228, (0.36, 0.02, 0.2))], 'R': [(185, (-0.2, -0.45, 0.36)), (218, (-0.2, -0.45, 0.4)), (222, (-0.28, -0.3, 0.55)), (228, (-0.36, 0.02, 0.2))]}, swing=0.1,
         torso=[(205, (0, 0, 0)), (212, (0.1, 0, 0)), (222, (0.03, 0, 0))], head=[(185, (0.1, 0, 0)), (212, (0.25, 0, 0))],
         mouth=[(185, 'smile')])
TRAY_SET = Vector((-1.38, 2.75, 1.0))
def tray_pos(f):
    if f < 208:
        return cl_a.local_to_world(f, (0, -0.45, 0.32)) + Vector((0, 0, -0.04))
    p0 = cl_a.local_to_world(208, (0, -0.45, 0.32)) + Vector((0, 0, -0.04))
    return p0.lerp(TRAY_SET, core.ease_in_out((f - 208) / 8))
def tray_yaw(f):  # carried long-side-forward so it fits through the gap between the counters
    return cl_a.root_at(min(max(f, 185), 208))[1] + math.pi / 2
def tray_hand(f, side):
    return tray_pos(f) + Matrix.Rotation(tray_yaw(f), 3, 'Z') @ Vector((0, -side * 0.2, 0.12))
cl_a.segs[-1].hands_world = {'L': [(f, tray_hand(f, 1)) for f in range(205, 229)], 'R': [(f, tray_hand(f, -1)) for f in range(205, 229)]}
cl_a.segs[-1].hw = {'L': [(205, 0), (208, 1), (217, 1), (224, 0)], 'R': [(205, 0), (208, 1), (217, 1), (224, 0)]}
ev('tray set down', 214)

# ---------- TRAIN L3 [229,366)
HT = (60.57, 40.32)
hero_a.seg(229, 365, root=[(229, HT)], heading=[(229, fc(-0.35, -1)), (318, fc(-0.35, -1)), (330, fc(-0.8, 0.2)), (346, fc(-0.6, -0.6)), (365, fc(-0.4, -1))],
           hands_world={'L': [(229, (60.88, 40.22, 1.45))]}, hw={'L': [(229, 1), (330, 1), (346, 0.0), (365, 0)]},
           hands={'R': [(229, (-0.36, 0.02, 0.2)), (342, (-0.36, 0.02, 0.2)), (350, (-0.45, -0.22, 0.45)), (365, (-0.43, -0.2, 0.42))],
                  'L': [(229, (0.36, 0.02, 0.2)), (342, (0.36, 0.02, 0.2)), (350, (0.45, -0.22, 0.45)), (365, (0.43, -0.2, 0.42))]},
           head=[(229, (0.0, 0, 0)), (248, (0.05, 0, -0.5)), (262, (0.05, 0, -0.45)), (276, (0, 0, 0)), (312, (0, 0, -0.2)), (324, (0.1, 0, -0.35)), (346, (0, 0.15, 0)), (365, (0, 0.18, 0))],
           torso=[(340, (0, 0, 0)), (350, (0, 0.06, 0)), (358, (-0.06, 0.04, 0))],
           brow=[(229, (0.2, 0.2)), (248, (0.9, 0.9)), (262, (0.2, 0.2)), (322, (0.0, 0.9)), (346, (1, 1))],
           mouth=[(229, 'smile'), (248, 'worried'), (270, 'flat'), (322, 'worried'), (346, 'o'), (356, 'worried')],
           eyes=[(229, 0), (322, 0), (326, -0.7), (340, 0)])
CMS = (59.45, 40.95)
cm_a.seg(229, 365, stride=0.4, root=[(229, (58.75, 40.3)), (243, CMS), (258, CMS), (266, (59.95, 40.95)), (278, (60.0, 41.6)), (298, (60.6, 43.3)), (320, (62.5, 44.0))],
         heading=[(229, fc(1, 0.6)), (243, fc(-0.25, 1)), (258, fc(-0.25, 1)), (264, fc(1, 0)), (272, fc(0, 1)), (292, fc(0.6, 1)), (302, fc(1, 0.2))],
         hands_world={'L': [(240, (59.34, 41.3, 1.2)), (248, (59.32, 41.36, 1.18)), (254, (59.32, 41.36, 1.16))]},
         hw={'L': [(238, 0), (246, 1), (254, 1), (260, 0)]},
         head=[(229, (0.1, 0, 0)), (246, (0.1, 0, 0.25)), (258, (0, 0, -0.3)), (270, (0.05, 0, 0))],
         mouth=[(229, 'o'), (234, 'flat'), (240, 'o'), (246, 'smirk')], chew=[(229, 240)])
ev('gum stick', 248)
riders_pos = [((57.9, 41.12), 'sit'), ((57.1, 41.12), 'sit'), ((61.9, 41.12), 'sit')]
rider_as = []
for i, (b, (p, kind)) in enumerate(zip(riders, riders_pos)):
    ra = KA.Actor(b, seed=11 + i * 5, offstage=(100 + i * 10, 300, -200))
    ra.seg(229, 365, root=[(229, p)], heading=[(229, 0.0)], lift=[(229, 0.58 + 0.1 - KA.A.STAND)],
           feet={'L': [(229, (0.15, -0.55, -0.61))], 'R': [(229, (-0.15, -0.55, -0.61))]},
           hands={'L': [(229, (0.3, -0.3, 0.06))], 'R': [(229, (-0.3, -0.3, 0.06))]},
           head=[(229, (0.0, 0, 0.15 * (i - 1))), (322, (0.0, 0, 0.15 * (i - 1))), (334, (0.05, 0, -0.5 + 0.2 * i))],
           mouth=[(229, 'smile'), (330, 'worried')])
    rider_as.append(ra)

# ---------- LOBBY L4 [366,453)
HL = (LX - 0.98, 2.3); HM = (LX + 0.12, 2.2)
BTN = Vector((LX - 0.85, 2.795, 1.18)); SLOT = Vector((LX + 0.29, 2.6, 1.23))
hero_a.seg(366, 452, root=[(366, HL), (416, HL), (430, HM)],
           heading=[(366, fc(0.1, 1)), (410, fc(0.1, 1)), (418, fc(0.45, -0.4)), (424, fc(0.8, 0.3)), (430, fc(0.1, 1)), (440, fc(0.1, 1)), (448, fc(0.5, -0.4))],
           hands_world={'R': [(380, (LX - 0.86, 2.6, 1.2)), (398, BTN + Vector((0, -0.07, 0))), (404, BTN + Vector((0, -0.05, 0))), (414, BTN + Vector((0.02, -0.22, -0.02))),
                              (428, SLOT + Vector((0, -0.25, -0.05))), (434, SLOT + Vector((0, -0.06, 0))), (438, SLOT + Vector((0, -0.06, 0))), (446, SLOT + Vector((0, -0.3, -0.02)))]},
           hw={'R': [(378, 0), (394, 1), (414, 1), (418, 0), (426, 0), (432, 1), (446, 1), (452, 0.6)]},
           hands={'R': [(366, (-0.36, 0.02, 0.2)), (414, (-0.36, 0.02, 0.2)), (416, (-0.2, -0.35, 0.45)), (419, (-0.1, -0.35, 0.45)), (422, (-0.3, -0.35, 0.45)), (428, (-0.36, 0.02, 0.2))]},
           head=[(366, (0.05, 0, 0)), (404, (0.1, 0, 0)), (412, (0.15, 0.1, 0.2)), (420, (0.05, 0.12, 0.4)), (430, (0.1, 0, 0)), (446, (0.05, 0.15, 0.3))],
           brow=[(366, (0.3, 0.3)), (410, (0.0, 0.0)), (418, (0.8, 0.0)), (440, (0.0, 0.0))],
           mouth=[(366, 'smile'), (408, 'worried'), (418, 'flat'), (438, 'worried')])
ev('button press', 404); ev('sticky peel', 410); ev('mail flap', 432); ev('envelope peel', 440)

# ---------- SHOP L5 [453,569): cleanup bill
hero_a.seg(453, 568, root=[(453, HS)], heading=[(453, fc(0.9, 0.5)), (470, fc(1, 0.6)), (520, fc(1, 0.6)), (540, fc(0.5, 1))],
           head=[(453, (0.05, 0, 0.0)), (475, (0.25, 0, 0.0)), (492, (0.4, 0, 0.0)), (505, (0.15, 0, 0.0)), (512, (0.3, 0, 0.0)), (518, (0.12, 0, 0.0)), (530, (0.05, 0, 0.2)), (540, (0.1, 0.05, 0.1))],
           hands={'L': [(453, (0.36, 0.02, 0.2)), (486, (0.36, 0.02, 0.2)), (494, (0.12, -0.24, 0.52)), (512, (0.12, -0.24, 0.52)), (520, (0.36, 0.02, 0.2))]},
           torso=[(453, (0, 0, 0)), (486, (0, 0, 0)), (494, (0.15, 0, 0.1)), (512, (0.15, 0, 0.1)), (522, (0, 0, 0))],
           brow=[(453, (0.3, 0.3)), (488, (1, 1)), (520, (0.4, 0.4))], mouth=[(453, 'flat'), (488, 'o'), (510, 'worried'), (530, 'flat')],
           eyes=[(453, 0), (486, 0), (490, -0.8), (505, 0)])
CL2 = (-0.5, 3.8)
cl_a.seg(453, 568, root=[(453, CL2), (545, CL2), (568, (-0.9, 4.35))], heading=[(453, fc(-0.6, -1)), (540, fc(-0.6, -1)), (548, fc(0, 1))],
         hands={'R': [(453, (-0.06, -0.38, 0.5)), (520, (-0.06, -0.38, 0.5)), (540, (-0.36, 0.02, 0.2))],
                'L': [(453, (0.36, 0.02, 0.2)), (464, (0.2, -0.36, 0.5)), (472, (0.18, -0.36, 0.3)), (486, (0.2, -0.34, 0.12)), (496, (0.36, 0.02, 0.2))]},
         head=[(453, (0.2, 0, 0)), (500, (0.0, 0, 0.3)), (520, (0.1, 0, 0))], mouth=[(453, 'flat'), (488, 'worried')],
         brow=[(453, (0.6, 0.6))], swing=0.5)
keep_a.seg(453, 1170, root=[(453, KS), (504, KS), (508, (-2.3, KB)), (516, (-1.5, KB)), (520, KR), (540, KR), (544, (-1.5, KB)), (552, (-2.3, KB)), (558, KS)], heading=[(453, 0.0), (470, fc(0.5, -1)), (504, fc(0.5, -1)), (512, 0.0)], feet=STAND_FEET, swing=0.3,
           hands_world={'R': [(520, (RX + 0.4, 3.0, 1.75)), (526, (RX + 0.38, 2.92, 1.66)), (531, (RX + 0.38, 2.92, 1.44)), (536, (RX + 0.38, 2.92, 1.44))]},
           hw={'R': [(518, 0), (525, 1), (534, 1), (542, 0)]},
           torso=[(453, (0.03, 0, 0)), (480, (0.08, 0, 0)), (504, (0.08, 0, 0)), (512, (0.03, 0, 0)), (522, (0.12, 0, 0)), (538, (0.12, 0, 0)), (544, (0.03, 0, 0))],
           head=[(453, (0.1, 0, 0)), (480, (0.3, 0, -0.3)), (500, (0.3, 0, -0.3)), (506, (0.0, 0, 0)), (510, (0.12, 0, 0)), (514, (0.0, 0, 0)), (560, (0.1, 0, 0.2))],
           brow=[(453, (0.2, 0.2)), (490, (1, 1)), (520, (0.2, 0.2))], mouth=[(453, 'flat'), (490, 'o'), (515, 'flat')])
ev('invoice unroll', 468); ev('shutter latch', 531)

# ---------- PHARMACY L6-L9 [569, 1051)
HP = (0.46, 2.1)
PS = (0.98, 3.46)
hero_a.seg(569, 820, root=[(569, HS), (574, HS), (590, (-1.6, 1.72)), (608, (-0.2, 1.75)), (626, HP)], stride=0.4,
           heading=[(569, fc(-0.15, 1)), (572, fc(1, -1)), (590, fc(1, 0)), (612, fc(1, 0.3)), (628, fc(0.05, 1)), (680, fc(0.05, 1)), (690, fc(-0.1, 1)), (708, fc(0.05, 1))],
           head=[(569, (0, 0, 0)), (572, (0, 0, -0.5)), (590, (0, 0, -0.2)), (628, (0.1, 0, 0)), (650, (0.25, 0, -0.1)), (676, (0.3, 0, -0.1)), (686, (0, 0.1, 0)), (706, (0.2, 0, -0.1)), (734, (0.25, 0, -0.2)), (760, (0.2, 0, -0.1)), (795, (0.25, 0, -0.35)), (805, (0.32, 0, -0.35)), (812, (0.22, 0, -0.35)), (820, (0.28, 0, -0.35))],
           hands={'R': [(569, (-0.36, 0.02, 0.2)), (690, (-0.36, 0.02, 0.2)), (696, (-0.35, -0.2, 0.55)), (704, (-0.36, 0.02, 0.2)), (796, (-0.36, 0.02, 0.2)), (804, (-0.16, -0.34, 0.38))],
                  'L': [(569, (0.36, 0.02, 0.2)), (690, (0.36, 0.02, 0.2)), (696, (0.35, -0.2, 0.55)), (704, (0.36, 0.02, 0.2))]},
           hands_world={'R': [(782, (0.6, 2.74, 1.38)), (790, (0.6, 2.74, 1.38))]}, hw={'R': [(776, 0), (784, 1), (790, 1), (798, 0)]},
           torso=[(569, (0, 0, 0)), (776, (0, 0, 0)), (784, (0.24, 0, 0)), (792, (0.24, 0, 0)), (802, (0, 0, 0))],
           brow=[(569, (0.4, 0.4)), (632, (0.8, 0.8)), (680, (1, 1)), (720, (0.5, 0.5))],
           mouth=[(569, 'smile'), (580, 'o'), (600, 'smile'), (640, 'o'), (684, 'smile'), (790, 'smile')],
           eyes=[(569, 0), (676, 0), (682, -0.8), (700, -0.3), (720, 0)])
ph_a.seg(569, 1170, stride=0.2, swing=0.5,
         root=[(569, PS), (622, PS), (630, (0.98, 3.62)), (700, (0.98, 3.62)), (708, (0.8, 3.62)), (758, (0.8, 3.62)), (768, (0.9, 3.46)), (796, (0.9, 3.46)), (806, (1.22, 3.46)),
               (862, (1.22, 3.46)), (870, (1.22, 3.6)), (882, (1.0, 3.78)), (886, (1.0, 3.78)), (895, (1.45, 3.78)), (918, (1.45, 3.78)), (926, (1.2, 3.62)), (936, PS), (984, PS), (992, (0.8, 3.46)), (1030, (0.8, 3.46))],
         heading=[(569, fc(-0.4, -1)), (600, 0.0), (868, 0.0), (878, fc(0.2, 1)), (918, fc(0.4, 1)), (928, fc(-0.2, -1)), (936, fc(-0.2, -1)), (950, 0.0)],
         hands={'R': [(569, (-0.36, 0.02, 0.2)), (572, (-0.42, -0.3, 0.45)), (576, (-0.38, -0.26, 0.55)), (580, (-0.42, -0.3, 0.45)), (584, (-0.38, -0.26, 0.55)), (592, (-0.36, 0.02, 0.2))],
                'L': [(569, (0.36, 0.02, 0.2)), (672, (0.36, 0.02, 0.2)), (680, (0.12, -0.36, 0.45)), (702, (0.12, -0.36, 0.45)), (710, (0.36, 0.02, 0.2))]},
         hand_rot={'L': [(672, (0, 0, 0)), (680, (0, -0.8, 0)), (702, (0, -0.8, 0)), (710, (0, 0, 0))]},
         hands_world={'R': [(584, (0.5, 3.1, 1.12)), (632, (0.5, 3.1, 1.12)), (646, (0.5, 3.37, 1.12)), (652, (0.5, 3.37, 1.12)),
                            (706, (0.38, 3.12, 1.12)), (713, (0.38, 3.12, 1.1)), (724, (0.6, 3.25, 1.45)), (758, (0.6, 3.25, 1.45)), (774, (0.6, 2.8, 1.4)), (792, (0.6, 2.8, 1.4)),
                            (878, (1.3, 4.0, 1.4)), (882, (1.08, 4.18, 1.36)), (886, (1.09, 4.3, 1.22)), (895, (1.69, 4.32, 1.22)), (900, (1.62, 4.15, 1.55)), (914, (1.62, 4.15, 1.55)),
                            (944, (0.72, 2.85, 1.4)), (956, (0.72, 2.85, 1.4)), (998, (0.5, 2.94, 1.52)), (1006, (0.5, 2.94, 1.46)), (1014, (0.5, 3.0, 1.54)), (1024, (0.5, 2.94, 1.5))],
                      'L': [(730, (0.68, 3.2, 1.32)), (742, (0.66, 3.18, 1.28)),
                            (806, (1.42, 2.9, 1.1)), (812, (1.46, 2.91, 1.09)), (818, (1.52, 2.89, 1.09)), (824, (1.55, 2.91, 1.09)), (830, (1.6, 2.89, 1.09)), (836, (1.62, 2.91, 1.09)), (846, (1.62, 2.91, 1.14)),
                            (930, (0.98, 3.05, 1.55)), (945, (0.98, 3.05, 1.55))]},
         hw={'R': [(582, 0), (586, 1), (600, 1), (612, 0), (626, 0), (632, 1), (652, 1), (662, 0), (700, 0), (706, 1), (792, 1), (800, 0),
                   (878, 0), (884, 1), (914, 1), (920, 0), (940, 0), (946, 1), (956, 1), (964, 0), (990, 0), (996, 1), (1026, 1), (1034, 0)],
             'L': [(726, 0), (732, 1), (746, 1), (754, 0), (800, 0), (806, 1), (846, 1), (854, 0), (924, 0), (931, 1), (945, 1), (952, 0)]},
         torso=[(569, (0, 0, 0)), (630, (0.12, 0, 0)), (655, (0.05, 0, 0)), (705, (0.15, 0, 0)), (725, (0.05, 0, 0)), (770, (0.18, 0, 0)), (794, (0.18, 0, 0)), (806, (0.12, 0, 0)), (850, (0.05, 0, 0)),
                (940, (0.15, 0, 0)), (958, (0.15, 0, 0)), (966, (0.05, 0, 0)), (994, (0.12, 0, 0)), (1028, (0.12, 0, 0)), (1036, (0.05, 0, 0))],
         head=[(569, (0, 0, -0.3)), (592, (0.1, 0, -0.1)), (630, (0.3, 0, -0.2)), (660, (0.05, 0, -0.25)), (705, (0.3, 0, -0.2)), (730, (0.1, 0, -0.3)), (790, (0.15, 0, 0.0)), (806, (0.4, 0, 0.2)), (850, (0.1, 0, -0.2)),
               (900, (0.0, 0, -0.2)), (930, (0.05, 0, 0)), (980, (0.3, 0, -0.1)), (1040, (0.05, 0, -0.2))],
         brow=[(569, (0.5, 0.5)), (806, (0.1, 0.1)), (900, (0.7, 0.7)), (940, (0.3, 0.3))],
         mouth=[(569, 'smile'), (806, 'flat'), (850, 'smile'), (900, 'flat'), (930, 'smile')])
ev('step', 590); ev('drawer latch', 586); ev('drawer open', 634); ev('pack rustle', 713); ev('pen scratch', 806)
# L8 [821,941): hero chews, watches the blocked cartons, relaxes
hero_a.seg(821, 940, root=[(821, HP), (826, HP), (838, (0.6, 1.75)), (928, (0.6, 1.75)), (940, HP)], stride=0.25,
           heading=[(821, fc(0.05, 1)), (838, fc(0.55, -0.6)), (920, fc(0.55, -0.6)), (934, fc(0.05, 1))],
           hands={'R': [(821, (-0.16, -0.34, 0.38)), (920, (-0.16, -0.34, 0.38)), (930, (-0.16, -0.28, 0.48))]},
           head=[(821, (0.0, 0, 0)), (870, (-0.05, 0.08, 0)), (888, (-0.12, 0, 0.75)), (915, (-0.12, 0, 0.8)), (928, (0.1, 0, 0.2))],
           chew=[(824, 866), (930, 940)], mouth=[(821, 'smile'), (868, 'flat'), (900, 'worried'), (928, 'smile')],
           brow=[(821, (0.3, 0.3)), (895, (1, 0.2)), (925, (0.3, 0.3))])
ev('carton slide', 888); ev('hatch latch', 905)
# L9 [941,1051): hands the pack back, reflex reach to the snacks, receives the pharmacy bag
SNK = (0.12, 2.05)
hero_a.seg(941, 1050, root=[(941, HP), (956, HP), (964, SNK), (982, SNK), (994, HP)], stride=0.25,
           heading=[(941, fc(0.05, 1)), (956, fc(-0.5, 1)), (984, fc(-0.5, 1)), (994, fc(0.1, 1))],
           torso=[(941, (0.24, 0, 0)), (954, (0.24, 0, 0)), (960, (0.05, 0, 0)), (964, (0.18, 0, 0)), (976, (0.18, 0, 0)), (984, (0, 0, 0)), (1030, (0, 0, 0)), (1036, (0.2, 0, 0)), (1044, (0.06, 0, 0))],
           hands_world={'R': [(941, (0.72, 2.8, 1.38)), (950, (0.72, 2.8, 1.38)), (1036, (0.5, 2.76, 1.32)), (1042, (0.5, 2.76, 1.32))],
                        'L': [(962, (0.0, 2.56, 1.2)), (968, (-0.01, 2.6, 1.2)), (974, (-0.01, 2.6, 1.2))]},
           hw={'R': [(941, 1), (950, 1), (958, 0), (1030, 0), (1036, 1), (1041, 1), (1048, 0)], 'L': [(956, 0), (964, 1), (974, 1), (984, 0)]},
           hands={'R': [(941, (-0.16, -0.34, 0.38)), (958, (-0.36, 0.02, 0.2)), (1032, (-0.36, 0.02, 0.2)), (1040, (-0.12, -0.34, 0.52))],
                  'L': [(941, (0.36, 0.02, 0.2)), (1032, (0.36, 0.02, 0.2)), (1040, (0.12, -0.34, 0.52))]},
           head=[(941, (0.2, 0, 0)), (958, (0.1, 0, 0.3)), (975, (0.1, 0, 0.4)), (980, (0.05, 0, -0.3)), (1000, (0.25, 0, -0.2)), (1030, (0.25, 0, -0.1)), (1042, (0.15, 0.15, 0.2))],
           brow=[(941, (0.3, 0.3)), (976, (1, 1)), (1000, (0.5, 0.5)), (1040, (1, 0.3))],
           mouth=[(941, 'smile'), (976, 'o'), (990, 'smirk'), (1040, 'smile')], eyes=[(941, 0), (976, -0.7), (990, 0)])
ev('bag fold', 1020)
# ---------- TABLE L10 [1051,1171)
HB = (3.3, 1.42)
hero_a.seg(1051, 1170, root=[(1051, HP), (1056, HP), (1088, HB)],
           heading=[(1051, fc(0.15, 1)), (1058, fc(1, -0.25)), (1084, fc(1, -0.3)), (1092, fc(1, -0.45)), (1138, fc(1, -0.45)), (1152, fc(0.4, -1))],
           hands={'R': [(1051, (-0.12, -0.38, 0.4)), (1088, (-0.12, -0.38, 0.4)), (1100, (-0.36, 0.02, 0.2)), (1102, (-0.3, -0.1, 0.1)),
                        (1110, (-0.05, -0.42, 0.42)), (1116, (-0.05, -0.42, 0.42)), (1120, (-0.36, 0.02, 0.2)), (1124, (-0.1, -0.5, 0.42)), (1134, (-0.1, -0.5, 0.42)),
                        (1140, (-0.36, 0.02, 0.2)), (1150, (-0.08, -0.42, 0.42))],
                  'L': [(1051, (0.12, -0.38, 0.4)), (1086, (0.12, -0.38, 0.4)), (1092, (0.36, 0.02, 0.2))]},
           hands_world={'R': [(1090, (3.48, 0.92, 1.14)), (1096, (3.48, 0.92, 1.12)), (1106, (3.8, 1.16, 1.1)), (1116, (3.84, 1.14, 1.1))]},
           hw={'R': [(1086, 0), (1092, 1), (1096, 1), (1100, 0), (1102, 0), (1108, 1), (1116, 1), (1120, 0)]},
           torso=[(1051, (0, 0, 0)), (1100, (0, 0, 0)), (1106, (0.2, 0, 0)), (1116, (0.2, 0, 0)), (1124, (0, 0, 0))],
           head=[(1051, (0.05, 0, 0)), (1092, (0.15, 0, 0.0)), (1100, (0.35, 0, -0.1)), (1112, (0.15, 0.1, 0)), (1124, (0.15, 0, -0.3)), (1140, (0.05, 0, 0)), (1152, (0.05, 0.1, 0)), (1158, (0.15, 0.1, 0)), (1164, (0.0, 0.1, 0))],
           brow=[(1051, (0.3, 0.3)), (1100, (1.0, 0.0)), (1140, (0.6, 0.6))],
           mouth=[(1051, 'smile'), (1100, 'smirk'), (1150, 'smile')])
FS = (4.42, 0.75)
fr_a.seg(1051, 1170, root=[(1051, FS)], heading=[(1051, fc(-1, 0))], lift=[(1051, 0.47 + 0.1 - KA.A.STAND)],
         feet={'L': [(1051, (0.15, -0.45, -0.5))], 'R': [(1051, (-0.15, -0.45, -0.5))]},
         hands={'L': [(1051, (0.25, -0.35, 0.2))], 'R': [(1051, (-0.2, -0.4, 0.35)), (1080, (-0.2, -0.4, 0.35)), (1084, (-0.3, -0.1, 0.3)), (1088, (-0.3, -0.05, 0.0))]},
         hands_world={'R': [(1088, (4.36, 0.98, 0.62)), (1094, (4.21, 0.9, 0.62)), (1104, (4.2, 0.92, 0.63)), (1108, (4.25, 1.0, 0.9)), (1112, (3.95, 1.12, 1.05)), (1116, (3.95, 1.12, 1.05)), (1124, (4.3, 1.0, 1.0)), (1132, (4.78, 1.3, 0.84)), (1138, (4.78, 1.3, 0.82))],
                      'L': [(1051, (4.12, 0.55, 0.8)), (1112, (4.12, 0.55, 0.8)), (1118, (4.24, 0.92, 1.0)), (1126, (4.26, 0.94, 1.0)), (1134, (4.12, 0.55, 0.8))]},
         hw={'R': [(1088, 0), (1094, 1), (1140, 1), (1148, 0)], 'L': [(1051, 1)]},
         torso=[(1051, (0, 0, 0)), (1106, (0, 0, 0)), (1112, (0.12, 0, 0)), (1118, (0.12, 0, 0)), (1126, (0.05, 0, 0)), (1130, (0.1, 0, -0.3)), (1140, (0.1, 0, -0.3)), (1148, (0, 0, 0))],
         head=[(1051, (0.05, 0, 0)), (1088, (-0.05, 0, 0.3)), (1104, (0.2, 0, 0)), (1110, (0.3, 0, 0.1)), (1130, (0.25, 0, 0.6)), (1145, (0.1, 0, -0.1))],
         chew=[(1051, 1090)], mouth=[(1051, 'smirk'), (1090, 'smirk'), (1104, 'worried'), (1130, 'flat'), (1145, 'smile')],
         brow=[(1051, (0.2, 0.2)), (1104, (1, 1)), (1140, (0.4, 0.4))], eyes=[(1051, 0), (1104, 0), (1106, -0.6), (1120, 0)])
ev('wrapper crinkle', 1110); ev('bin lid', 1136)

for act in (hero_a, keep_a, cl_a, ph_a, cm_a, fr_a, *rider_as): act.bake(FR)

# ================================================================== PROP ANIMATION (per frame)
def anim(f):
    # gum drawer: open at f0, pushed shut f2-12
    dy = 0.26 * (1 - core.ease_in_out((f - 2) / 10))
    keyv(drawer, f, loc=(0, dy, 0))
    # rack shutter: down 124-148 (slat height scale)
    s = core.ease_in_out((f - 124) / 24) if f < 453 else 1.0
    keyv(shut, f, scale=(1, 1, max(0.04, s)))
    # history card flips 162-174
    keyv(hcard, f, rot=(0, 0, math.radians(82) * (1 - core.ease_out((f - 162) / 12))))
    # tray
    if 185 <= f <= 228:
        keyv(tray, f, loc=tray_pos(f), rot=(0, 0, tray_yaw(f)))
    else:
        keyv(tray, f, loc=tuple(TRAY_SET) if f >= 453 else (0, 0, -50), rot=(0, 0, tray_yaw(208)))
    keyv(bill, f, scale=(1, 1, max(0.01, 0.85 * core.ease_out((f - 466) / 22))))
    # NO SALE placard swing after 531
    if f >= 531:
        u = (f - 531) / FPS; keyv(nosale_g, f, rot=(0.35 * math.exp(-3 * u) * math.cos(9 * u), 0, 0))
    # train doors: open (pocketed) -> close 305-320 -> stuck gap, bounce -> reopen 330-344
    gap = tr([(229, 0.7), (305, 0.7), (320, 0.07, core.ease_in), (324, 0.1, core.ease_out), (330, 0.07), (344, 0.7)], f)
    jit = 0.008 * math.sin(f * 2.3) if 320 <= f < 330 else 0.0
    keyv(doors[-1], f, loc=(X0 - 0.35 - gap + jit, y_out + 0.11, 0)); keyv(doors[1], f, loc=(X0 + 0.35 + gap - jit, y_out + 0.11, 0))
    pl = Vector((X0 - gap + 0.02 + jit, y_out + 0.08, 1.15)); pr = Vector((X0 + gap - jit, y_out + 0.08, 1.15))
    if 316 <= f < 340:
        set_strand(door_strand, f, pl, pr, thick=max(0.25, 1.2 - (pr - pl).length * 1.5))
    else:
        set_strand(door_strand, f, Vector((0, 0, -60)), Vector((0, 0, -59.9)))
    # gum on lift button: pressed 400-404 stays in; strand 406-418
    keyv(btn_up, f, loc=(LX - 0.85, 2.815 + (0.012 if f >= 402 else 0), 1.18))
    hp = hero.hands['R']
    if 405 <= f < 418:
        fp = hero_a.local_to_world(f, hero_a.pose_at(f)['hands']['R'])
        set_strand(btn_strand, f, BTN, fp + Vector((0, 0.03, 0)), thick=max(0.3, 1 - (f - 405) / 13))
    else:
        set_strand(btn_strand, f, Vector((0, 0, -60)), Vector((0, 0, -59.9)))
    # mailbox flap opens 430-438 then snaps; envelope pulled back with a strand 437-448
    keyv(flap, f, rot=(tr([(428, 0.0), (432, -0.9), (438, -0.9), (441, 0.0)], f), 0, 0))
    if 437 <= f < 449:
        fp = hero_a.local_to_world(f, hero_a.pose_at(f)['hands']['R'])
        set_strand(env_strand, f, SLOT + Vector((0, 0.0, -0.02)), fp + Vector((0, 0.02, 0)), thick=max(0.3, 1 - (f - 437) / 12))
    else:
        set_strand(env_strand, f, Vector((0, 0, -60)), Vector((0, 0, -59.9)))
    if 424 <= f < 453:  # envelope in the RIGHT hand (world-keyed: follows the solved hand)
        fp = hero_a.local_to_world(f, hero_a.pose_at(f)['hands']['R'])
        keyv(env_w, f, loc=fp + Vector((0, -0.04, 0.02)), rot=(0, 0, 0))
    else:
        keyv(env_w, f, loc=(0, 0, -60))
    # medical drawer: latch 586, out 632-646
    keyv(mdraw, f, loc=(0, 0.27 * core.ease_in_out((f - 632) / 14), 0))
    # ledger name S-A-M at 800/808/816
    # back counter: carton 1 slides into cubby 886-895, cubby shutter closes 893-901
    keyv(cart1, f, loc=(tr([(886, 1.35), (895, 1.95)], f), 4.32, 1.0))
    keyv(cub_sh, f, scale=(1, 1, max(0.02, core.ease_in_out((f - 893) / 8))))
    # carton 2 pushes through the stock hatch 896-905; hatch door drops 905-910; carton recedes
    keyv(cart2, f, loc=(3.2, tr([(896, 5.3), (905, 4.85), (907, 4.85), (916, 5.3)], f), 1.06))
    keyv(hatch_door, f, scale=(1, 1, max(0.02, tr([(904, 0.0), (909, 1.0, core.ease_in)], f))))
    # bag flap fold 1018-1026; bag slides to hero 1026-1034
    keyv(bag_flap, f, rot=(tr([(1016, 0.0), (1026, -2.6)], f), 0, 0))
    
    # bin lid 1130-1146
    keyv(bin_lid, f, rot=(tr([(1128, 0.0), (1134, -1.3), (1142, -1.3), (1146, 0.0, core.ease_in)], f), 0, 0))

for f in FR: anim(f)
# visibility swaps (film-frame intervals)
vis(coin_hand, [(0, 68)]); vis(coin_ctr, [(68, 229), (453, 569)])
vis(shut_lab, [(130, 229), (453, N)])
vis(nosale_g, [(531, N)]); vis(nos_h, [(453, 531)])
vis(door_gum, [(248, 366)]); vis(gum_cm, [(229, 248)])
vis(st['open'], [(229, 300)]); vis(st['closing'], [(300, 322)])
vis(st['blocked'], [(f, f + 1) for f in range(322, 366) if (f // 6) % 2 == 0 or f > 350])
vis(board_ok, [(229, 349)]); vis(board_bad, [(349, 366)])
vis(btn_gum, [(366, 453)]); vis(env_h, []); vis(env_w, [(424, 453)])
vis(pk_nic_d, [(0, 713)]); vis(pk_nic_ph, [(713, 788)]); vis(pk_nic_ctr, []); vis(pk_nic_he, [(788, 950)])
vis(pk_nic_ctr2, [])
pk_nic_ph2 = gum_pack('PK.nic_ph2', 'NICOTINE', '#46a8ff', pharm.hands['R'], (0, -0.08, 0.02), rot=(math.radians(-70), 0, 0))
vis(pk_nic_ph2, [(950, 1004)])
vis(pen_hand, [(800, 856)])
for i, o in enumerate(sam): vis(o, [(810 + i * 8, N)])
vis(bag_ctr, [(941, 1040)]); vis(bag_he, [(1040, 1094)]); vis(bag_tbl, [(1094, N)])
vis(wrap_h, [(1100, 1116)]); vis(wrap_f, [(1116, 1128)]); vis(gum_f, [(1051, 1128)])
vis(phone, [(1142, N)])
vis(cart2, [(890, 941)])
vis(cleaner.props['clipboard'], [(453, 569)])

# ================================================================== CAMERA (film-frame keys; cuts at 229, 366, 453)
cam = C.make_camera('Cam', lens=30, sensor=36, fstop=1.8)
CAMK = [
    # L1 hook: drawer shut, hero walks in (side angle)
    (0, 58, [(0, W(-0.6, 0.6, 1.62), W(-2.95, 2.7, 1.15), 32), (58, W(-0.25, 0.45, 1.64), W(-2.8, 2.4, 1.2), 30)]),
    # coin + point + head shake: closer three-quarter on both faces
    (59, 107, [(59, W(-0.75, 0.55, 1.7), W(-2.55, 2.55, 1.28), 32), (107, W(-0.95, 0.75, 1.65), W(-2.55, 2.6, 1.32), 34)]),
    # L2 shutter + 1992 card close
    (108, 160, [(108, W(-0.8, 1.25, 1.5), W(-1.65, 2.95, 1.3), 34), (160, W(-0.95, 1.35, 1.45), W(-1.5, 2.85, 1.2), 38)]),
    # cleaner arrives with the tray: side angle widens
    (161, 228, [(161, W(0.3, 0.7, 1.65), W(-1.75, 2.75, 1.28), 30), (228, W(0.55, 0.8, 1.6), W(-1.45, 2.85, 1.3), 30)]),
    # L3 train: high establish -> waist height
    (229, 299, [(229, W(59.3, 38.75, 1.85), W(60.1, 41.3, 1.05), 20), (299, W(59.95, 38.7, 1.4), W(60.15, 41.3, 1.15), 22)]),
    # low close on the door edges closing on the gum
    (300, 339, [(300, W(59.55, 40.15, 0.95), W(60.0, 41.45, 1.2), 26), (339, W(59.7, 40.3, 1.0), W(60.0, 41.45, 1.25), 30)]),
    # hero reaction as the service stops (board through the door)
    (340, 365, [(340, W(60.15, 39.25, 1.5), W(60.55, 40.9, 1.45), 30), (365, W(60.2, 39.4, 1.48), W(60.55, 40.9, 1.5), 33)]),
    # L4 lobby: button close, then lateral track to the mailbox
    (366, 411, [(366, W(LX + 0.45, 1.45, 1.6), W(LX - 0.9, 2.6, 1.42), 24), (411, W(LX + 0.4, 1.55, 1.58), W(LX - 0.9, 2.65, 1.38), 26)]),
    (412, 452, [(412, W(LX + 0.9, 0.7, 1.5), W(LX - 0.4, 2.6, 1.2), 26), (452, W(LX + 1.4, 0.95, 1.5), W(LX + 0.1, 2.6, 1.15), 28)]),
    # L5 cleanup bill (side angle), then close on the NO SALE placard + hero nod
    (453, 505, [(453, W(0.55, 0.5, 1.6), W(-1.2, 2.75, 1.2), 30), (505, W(0.4, 0.6, 1.62), W(-1.3, 2.8, 1.25), 32)]),
    (506, 568, [(506, W(-0.75, 1.3, 1.55), W(-1.9, 2.95, 1.42), 34), (568, W(-0.65, 1.2, 1.6), W(-2.1, 2.8, 1.35), 32)]),
    # L6 walk to the pharmacy
    (569, 639, [(569, W(-0.4, -0.7, 1.6), W(-1.9, 2.1, 1.25), 28), (625, W(0.9, -0.6, 1.6), W(0.5, 2.4, 1.25), 28), (639, W(0.95, -0.55, 1.6), W(0.55, 2.4, 1.25), 28)]),
    # L7 over-the-shoulder reveal, high close on the drawer packs, front-right on the ledger
    (640, 705, [(640, W(-0.35, 4.15, 2.3), W(0.5, 2.0, 1.12), 28), (705, W(-0.25, 4.1, 2.25), W(0.5, 2.15, 1.12), 30)]),
    (706, 767, [(706, W(0.0, 4.1, 1.95), W(0.45, 3.0, 1.15), 30), (767, W(0.05, 4.05, 1.9), W(0.5, 2.6, 1.3), 30)]),
    (768, 820, [(768, W(2.55, 0.85, 2.0), W(1.05, 2.75, 1.1), 28), (820, W(2.45, 1.0, 2.05), W(1.25, 2.85, 1.0), 30)]),
    # L8 chewing, the stock hatch close, back to the calm hero
    (821, 880, [(821, W(1.6, 0.05, 1.55), W(0.6, 2.0, 1.3), 28), (880, W(1.5, 0.3, 1.5), W(0.62, 1.95, 1.35), 32)]),
    (881, 920, [(881, W(2.8, 2.7, 1.62), W(1.9, 4.4, 1.35), 22), (898, W(2.85, 2.75, 1.62), W(2.55, 4.55, 1.35), 22), (920, W(2.9, 2.8, 1.62), W(3.05, 4.75, 1.35), 24)]),
    (921, 940, [(921, W(1.4, 0.35, 1.5), W(0.6, 2.1, 1.35), 32), (940, W(1.35, 0.4, 1.5), W(0.6, 2.2, 1.3), 33)]),
    # L9 over-shoulder snack reach, then front close on the bag fold + two-hand acceptance
    (941, 995, [(941, W(0.45, 4.3, 2.4), W(0.4, 2.1, 1.1), 28), (995, W(0.3, 4.3, 2.4), W(0.2, 2.2, 1.1), 28)]),
    (996, 1050, [(996, W(1.6, 1.2, 1.55), W(0.6, 2.8, 1.32), 28), (1050, W(1.5, 1.3, 1.55), W(0.55, 2.7, 1.35), 30)]),
    # L10 walk to the table, two-shot, push-in to the phone
    (1051, 1092, [(1051, W(4.2, -1.9, 1.55), W(2.6, 1.3, 1.1), 26), (1092, W(4.3, -1.85, 1.52), W(3.75, 1.0, 1.05), 26)]),
    (1093, 1135, [(1093, W(4.6, -0.6, 1.3), W(3.8, 1.0, 1.0), 26), (1135, W(4.5, -0.5, 1.35), W(3.75, 0.95, 1.05), 28)]),
    (1136, 1170, [(1136, W(4.25, -1.5, 1.5), W(3.5, 1.1, 1.15), 28), (1170, W(3.75, -0.25, 1.45), W(3.3, 1.2, 1.3), 30)]),
]
focus_subject = lambda f: (hero_a.root_at(f)[0] + Vector((0, 0, 1.3))) if hero_a.root_at(f)[0] is not None else None
for f0, f1, ks in CAMK:
    for f in range(f0, f1 + 1):
        eye = tr([(k[0], k[1]) for k in ks], f); tgt = tr([(k[0], k[2]) for k in ks], f); lens = tr([(k[0], float(k[3])) for k in ks], f)
        eye = eye + C.handheld(f / FPS, amp=0.006)
        cam.location = eye; cam.rotation_euler = C.look_rotation(eye, tgt)
        cam.data.lens = lens
        cam.data.dof.focus_distance = max(0.3, (tgt - eye).length)
        bf = f + 1
        cam.keyframe_insert('location', frame=bf); cam.keyframe_insert('rotation_euler', frame=bf)
        cam.data.keyframe_insert('lens', frame=bf); cam.data.dof.keyframe_insert('focus_distance', frame=bf)

# exact per-frame values; CONSTANT across cuts so motion blur never smears a teleport
CUTS = {f0 for f0, _, _ in CAMK} - {0}
for act_ in bpy.data.actions:
    for fcu in core._fcurves(act_):
        for kp in fcu.keyframe_points:
            if fcu.data_path == 'hide_render': kp.interpolation = 'CONSTANT'
            elif int(round(kp.co.x)) - 1 + 1 in CUTS: kp.interpolation = 'CONSTANT'
            else: kp.interpolation = 'LINEAR'
for m in bpy.data.materials:
    if m.name.endswith('.hair') and m.node_tree:
        pb = m.node_tree.nodes.get('Principled BSDF')
        if pb: pb.inputs['Sheen Weight'].default_value = 0.0; pb.inputs['Roughness'].default_value = 0.42
print(f'[build] {time.time() - T0:.1f}s')

if a.events:
    json.dump({'events': sorted(EVENTS, key=lambda e: e['frame'])}, open(os.path.join(FILM, 'events.json'), 'w'), indent=1)
if a.checkbrand:
    # hero tee anywhere; plaque in the middle third
    tee = C.assert_brand([hero.brand], cam, range(1, N + 1, 1), FPS, need=1.5)
    teem = C.assert_brand([hero.brand], cam, range(392, 781), FPS, need=1.5)
    plq = C.assert_brand([brand_txt], cam, range(1, N + 1), FPS, need=1.5)
    print(f'[brand] tee {tee:.2f}s  tee(middle third) {teem:.2f}s  plaque {plq:.2f}s')
if a.probe:  # --probe Hero.handL:684,702;Hero.shoeR:936  -> world positions
    for item in a.probe.split(';'):
        nm, frs = item.split(':')
        for fr_ in frs.split(','):
            scene.frame_set(int(fr_) + 1); o = bpy.data.objects[nm]
            print(f'[probe] {nm} f{fr_} world {tuple(round(x, 3) for x in o.matrix_world.translation)}')
if a.overlap:
    from lib import qa_overlap as QO
    r0, r1 = (int(x) for x in a.orange.split(','))
    acts = {'Hero': hero, 'Keeper': keeper, 'Cleaner': cleaner, 'Pharm': pharm, 'Commuter': commuter, 'Friend': friend,
            **{b.name: b for b in riders}}
    for o in bpy.data.objects:
        if o.name.startswith(('TR.strand', 'LB.bstrand', 'LB.estrand', 'SH.cord', 'TR.gum', 'LB.btngum', 'LB.flapgum')): o['qa_ignore'] = True
    frames = range(r0 + 1, r1 + 2, a.ostep)
    contacts = [(r'^(Friend|Rider\d)\.(body|outer|leg[LR]|shoe[LR])', r'(chair|TR\.shell)', 0.03),
                (r'^Hero\.armL$', r'TR\.shell', 0.02)]   # forearm against the pole the hero grips
    rep = QO.check(acts, frames, contacts=contacts, tol=0.01, skip=lambda o: bool(o.get('qa_ignore')))
    QO.write(rep, os.path.join(FILM, 'review', 'overlap.txt'), title='singapore-gum (templates/blender/lib/qa_overlap.py)')
if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
if a.stills:
    os.makedirs(a.out, exist_ok=True)
    for fr in [int(x) for x in a.stills.split(',')]:
        t1 = time.time(); core.render_still(os.path.join(a.out, f'{a.tag}_f{fr:04d}.png'), fr + 1)
        print(f'[still] film frame {fr} {time.time() - t1:.1f}s')
if a.anim:
    if not os.path.exists(CACHE):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        tmp = CACHE + f'.{os.getpid()}.tmp.blend'
        bpy.ops.wm.save_as_mainfile(filepath=tmp, copy=True, compress=False)
        os.replace(tmp, CACHE)
    _render_anim(scene)
