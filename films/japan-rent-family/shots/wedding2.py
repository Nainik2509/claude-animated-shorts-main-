"""WEDDING HALL (shared wedding_hall recipe + Japanese dressing: gold byobu screen, kohaku curtains, paper-crane
garlands, sake barrels). Film frames 95-192 (L2: hired guests fill the rows, the groom pays) and 400-503 (L5: rented
coworkers fill the empty row; STICKY TALES welcome easel = the middle-third brand mark).
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import sets as SETS

a = args()
setup(a, saturation=1.1, bloom=0.35)
FR = a.frames
S = SETS.wedding_hall(palette=('#ffffff', '#e8a0b4', '#f2c14e'))
c = S['coll']
core.area('WD.warm', (0, -1.5, 3.4), (60, 0, 0), energy=300, color=(1.0, 0.85, 0.7), size=5)
core.area('WD.ceilbounce', (0, 5.0, 3.3), (180, 0, 0), energy=60, color=(1.0, 0.86, 0.7), size=9)
# pilot-like lighting: dim the flat top key, warm practicals along the string lights, a golden spot on the byobu,
# window backlight + haze for depth
bpy.data.objects['WD.key'].data.energy = 90
for n in bpy.context.scene.world.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= 0.45
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = 2.6; o.data.color = (1.0, 0.8, 0.6)
for sx in (-1, 1):
    for k in range(4):
        core.point(f'WD.string{sx}{k}', (sx * 3.4, 1.5 + k * 2.8, 3.4), energy=70, color=(1.0, 0.72, 0.42), radius=0.15, shadow=False)
core.spot('WD.byobuspot', (0, 6.5, 4.0), (60, 0, 0), energy=900, color=(1.0, 0.78, 0.5), size_deg=40)
core.area('WD.windowback', (0, 12.8, 2.4), (-90, 0, 0), energy=400, color=(1.0, 0.9, 0.75), size=4)
core.spot('WD.easelspot', (2.0, 1.0, 3.9), (55, 0, -32), energy=350, color=(1.0, 0.85, 0.65), size_deg=30)
core.compositor(bloom=0.45, bloom_size=0.7, threshold=1.0, vignette=0.3, saturation=1.1,
                mist_fog=dict(color=(1.0, 0.8, 0.62), strength=0.16, start=5, depth=18))

# ---------------------------------------------------------------- Japanese dressing
kohaku = P.stripes('WD.kohaku', '#c8343a', '#fbfaf6', 0.35, axis='Y', rough=0.75)
for sx in (-1, 1):
    P.box(f'WD.curt{sx}', (0.06, 11.0, 2.6), (sx * 6.85, 5.5, 1.3), kohaku, coll=c)
gold = mat('Byobu', '#d9a93a', rough=0.25, metal=0.85)
mbb = P.MeshBuilder('WD.byobu')
for k in range(6):
    ang = 0.35 if k % 2 == 0 else -0.35
    mbb.box((0.8, 0.04, 2.2), (-2.0 + k * 0.78, 11.3, 1.45), gold, rot=(0, 0, ang))
    mbb.box((0.84, 0.06, 0.05), (-2.0 + k * 0.78, 11.3, 0.36), mat('ByobuEdge', '#1a1a1e', rough=0.4), rot=(0, 0, ang))
mbb.build(None, c, bevel=0.0)
for k in range(3):  # pine motif painted on the screen
    CA._sph(f'WD.pine{k}', 0.3, None, c, loc=(-1.5 + k * 1.3, 11.24, 1.9 + 0.2 * (k % 2)), scale=(1.4, 0.1, 0.5), mat=mat('Pine', '#2f6a4a', rough=0.6), seg=16)
cranes = [mat(f'Crane{i}', col, rough=0.6) for i, col in enumerate(('#e8503a', '#f2c14e', '#3fa7d6', '#7fd1b9', '#e8a0b4', '#fbfaf6'))]
rnd = random.Random(4)
mbc = P.MeshBuilder('WD.cranes')
for g_ in range(10):
    x = -5.5 + g_ * 1.2; y = rnd.uniform(3, 9)
    for k in range(7):
        mbc.box((0.08, 0.13, 0.06), (x, y, 3.95 - k * 0.22), rnd.choice(cranes), rot=(0, 0, rnd.uniform(0, 3)))
    mbc.box((0.006, 0.006, 1.7), (x, y, 3.3), mat('String', '#fbfaf6'))
mbc.build(None, c, bevel=0.0)
taru = mat('Taru', '#f4ecd8', rough=0.6); rope = mat('Rope', '#c8a060', rough=0.8)
for k, (x, z) in enumerate(((-5.4, 0.4), (-4.7, 0.4), (-5.05, 1.15))):
    P.cylinder(f'WD.taru{k}', 0.38, 0.75, (x, 9.6, z), taru, coll=c)
    for dz in (-0.28, 0.28): P.cylinder(f'WD.rope{k}{dz}', 0.395, 0.05, (x, 9.6, z + dz), rope, coll=c)
    label(f'WD.kotobuki{k}', '寿', 0.36, '#c8343a', (x, 9.2, z), coll=c, font=HIRAGINO)

# welcome easel = in-world STICKY TALES mark (L5, middle third)
EASEL = (3.45, 3.3); EZ = 1.05
ez = bpy.data.objects.new('WD.easel', None); core.link(ez, c); ez.location = (*EASEL, 0); ez.rotation_euler = (0, 0, -0.2)
wood = mat('EaselWood', '#8a5a36', rough=0.5)
for sx in (-1, 1): P.box(f'WD.eleg{sx}', (0.05, 0.05, 1.9 + EZ), (sx * 0.38, 0.08, (1.9 + EZ) / 2), wood, ez, c, rot=(0.1, sx * 0.08, 0))
P.box('WD.eboard', (0.95, 0.04, 1.15), (0, 0, 1.35 + EZ), mat('EaselBoard', '#fbf6ec', rough=0.5), ez, c, bevel=0.01)
P.box('WD.eframe', (1.02, 0.03, 1.22), (0, 0.015, 1.35 + EZ), mat('EaselFrame', '#d9a93a', rough=0.3, metal=0.7), ez, c)
label('WD.ewelcome', 'WELCOME', 0.09, '#8a5a36', (0, -0.03, 1.75 + EZ), parent=ez, coll=c, font=FUTURA)
BRAND = label('WD.ebrand', 'STICKY\nTALES', 0.17, '#1f9e94', (0, -0.03, 1.36 + EZ), parent=ez, coll=c)
label('WD.edate', '- 11 . 2026 -', 0.06, '#8a5a36', (0, -0.03, 0.98 + EZ), parent=ez, coll=c, font=FUTURA)
for k in range(9):
    CA._sph(f'WD.efl{k}', 0.07, ez, c, loc=(-0.45 + k * 0.11, -0.04, 0.82 + EZ + 0.03 * math.sin(k)), mat=cranes[k % 5], seg=12)
# COWORKERS reserved card on a stand at the row end
cw = bpy.data.objects.new('WD.cwcard', None); core.link(cw, c); cw.location = (3.25, 2.05, 0); cw.rotation_euler = (0, 0, -0.2)
P.cylinder('WD.cwpole', 0.02, 0.9, (0, 0, 0.45), mat('Brass', '#d8a84a', rough=0.25, metal=1.0), cw, c)
P.box('WD.cwboard', (0.62, 0.02, 0.22), (0, 0, 0.98), mat('EaselBoard', '#fbf6ec'), cw, c, bevel=0.01)
label('WD.cwtxt', 'COWORKERS', 0.075, '#c8343a', (0, -0.015, 0.98), parent=cw, coll=c)
# photographer's tripod camera + flash
tri = bpy.data.objects.new('WD.tripod', None); core.link(tri, c); tri.location = (-2.6, 0.2, 0); tri.rotation_euler = (0, 0, 2.6)
for k in range(3):
    a_ = k * 2.1
    P.tube(f'WD.tleg{k}', [(0.3 * math.cos(a_), 0.3 * math.sin(a_), 0), (0, 0, 1.35)], 0.015, mat('TripodM', '#1a1a1e', rough=0.4), tri, c)
P.box('WD.cambody', (0.22, 0.14, 0.15), (0, 0, 1.45), mat('CamBody', '#1a1a1e', rough=0.3, coat=0.5), tri, c, bevel=0.02)
P.cylinder('WD.lens', 0.05, 0.12, (0, -0.12, 1.45), mat('CamLens', '#2a2a30', rough=0.2), tri, c, rot=(math.pi / 2, 0, 0))
flash = core.point('WD.flash', (-2.4, 0.6, 1.6), energy=0, color=(1, 0.97, 0.9), radius=0.1)
T_FLASH = W('empty') + 0.05
for f in FR:
    t = (f - 1) / FPS
    flash.data.energy = 900 * max(0.0, 1 - abs(t - T_FLASH) / 0.07); flash.data.keyframe_insert('energy', frame=f)

# ================================================================== v2: stylise + cast (bean2/anim2)
from c2 import *
for n in ('WD.floor',):
    pass
stylise([c], mood='dusk', saturation=1.45, glow=2.6,
        practicals=[((0, 9.5, 2.6), 160), ((-2.5, 3.0, 2.8), 80), ((2.5, 3.0, 2.8), 80), ((3.4, 2.4, 2.6), 90, (1.0, 0.6, 0.3))],
        key_dir=(0.4, -1.0, 0.7))
for m in list(bpy.data.materials):
    if m.name.startswith('WD.') and 'wall' in m.name.lower() and m.use_nodes:
        try: STY.pattern(m, 'stripes', ('#f6e7c2', '#e9c46a'), scale=0.3)   # cream/gold
        except StopIteration: pass
print('[mats]', [m.name for m in bpy.data.materials if m.name.startswith('WD.')][:40])
if 'WD.floor' in bpy.data.materials: STY.pattern(bpy.data.materials['WD.floor'], 'checker', ('#e88a74', '#f7e4c6'), scale=0.7)
cc = core.collection('Cast2')
for o in [o for o in bpy.data.objects if o.name.startswith('WD.cw')]: bpy.data.objects.remove(o, do_unlink=True)   # no paper cards
SEAT_TOP = 0.31   # v2: chairs lowered for the r6 beans (0.51 -> 0.31)
_fit = bpy.data.objects['WD.fit'].data
for v in _fit.vertices:
    if 1.6 < v.co.y < 8.2 and abs(v.co.x) > 0.95: v.co.z *= 0.61
def row_y(r): return 2.2 + r * 1.1
def seat_xy(sx, r): return (sx, row_y(r) - 0.04)
def stand_xy(sx, r): return (sx, row_y(r) - 0.5)
GUEST_LOOK = [('office', {'body': '#e8503a', 'tie': '#1d1f26'}), ('mom', {'body': '#3fa7d6', 'skirt': '#1d2a4a'}),
              ('office', {'body': '#f2c14e', 'tie': '#2c3550'}), ('mom', {'body': '#8a3a9a', 'skirt': '#f2c14e'}),
              ('office', {'body': '#4caf6a', 'tie': '#c0392b'}), ('mom', {'body': '#ff7a9a', 'skirt': '#2c3550'}),
              ('office', {'body': '#5b7cff', 'tie': '#f2c14e'}), ('mom', {'body': '#e8662b', 'skirt': '#3a2a5a'})]
HAIRS = ['crop', 'bun', 'sidepart', 'bob', 'crop', 'long', 'buzz', 'bun']
HCOL = ['#1a1a1e', '#2a1a12', '#4a2c1c', '#1a1a1e', '#6a4a2a', '#2a1a12', '#1a1a1e', '#5a3a26']
def guest(name, k):
    o, col = GUEST_LOOK[k % len(GUEST_LOOK)]
    col = dict(col, hair=HCOL[k % 8], shoes='#2a2228')
    return char(name, o, colors=col, hair=HAIRS[k % 8], glasses=False, coll=cc)
t2 = F(95); t5 = F(400)
# ---------------- L2 (film 95-192): hired guests file up the aisle and sit; the groom pays the usher
TL2 = []
seats2 = [(1.3, 0), (-1.3, 0), (2.0, 1), (-2.0, 1)]          # walk DOWN the aisle toward the camera (faces read)
T_Q = t2 - 1.6
for k, (sx, r) in enumerate(seats2):
    g = guest(f'Guest{k}', k)
    start = (0.0, 6.6 + 0.7 * k)
    T = tl(g, start[0], start[1], 0.0)
    lane = row_y(r) - 0.52
    path = [None, (0.0, lane), (sx, lane)]
    L_ = abs(lane - start[1]) + abs(sx); tw = L_ / 2.0 + 0.5
    T.add(0.0, T_Q, A2.idle())
    T.add(T_Q, T_Q + tw, A2.walk_along(path, speed=2.0))
    T.add(T_Q + tw, T_Q + tw + 0.25, A2.turn(to_heading=0.0, dur=0.22))
    T.add(T_Q + tw + 0.25, T_Q + tw + 0.85, A2.sit(seat_xy(sx, r), SEAT_TOP, facing=0.0))
    T.add(T_Q + tw + 0.85, 30.0, A2.seated(seat_xy(sx, r), SEAT_TOP, facing=0.0, then=A2.idle(E('content'))))
    TL2.append(T)
for k, (sx, r) in enumerate(((1.3, 2), (-1.3, 2), (-2.0, 3), (1.3, 3), (2.7, 3), (-1.3, 4), (2.0, 4), (-2.7, 4))):
    g = guest(f'Seated{k}', k + 3)
    T = tl(g, *seat_xy(sx, r), 0.0)
    T.add(0.0, 4.2 + 0.4 * k, A2.seated(seat_xy(sx, r), SEAT_TOP, facing=0.0, then=A2.idle({'smile': 0.5})))
    T.add(4.2 + 0.4 * k, 30.0, A2.seated(seat_xy(sx, r), SEAT_TOP, facing=0.0, then=A2.look_at((0.0, 0.4, 1.2))))
    TL2.append(T)
bride = char('Bride', 'bride', coll=cc)
TBr = tl(bride, 0.6, 10.0, 0.0, ground=0.35)
TBr.add(0.0, 4.6, A2.idle({'smile': 0.7})); TBr.add(4.6, 5.6, A2.wave(hand='L')); TBr.add(5.6, 30, A2.idle({'smile': 0.7}))
groomS = char('GroomS', 'groom', coll=cc)
TGs = tl(groomS, -0.6, 10.0, 0.0, ground=0.35)
TGs.add(0.0, 30, A2.idle({'smile': 0.6}))
dadW = hero2('DadW', cc)
groom = char('Groom', 'groom', coll=cc)
HP0 = (1.15, 0.35); HP = (0.3, 0.45); GP0 = (-1.15, 0.5); GPOS = (-0.3, 0.45)
TD = tl(dadW, HP0[0], HP0[1], -0.6)
TD.add(t2 - 0.2, 4.3, A2.wave(hand='L', waves=3))
TD.add(4.3, 4.95, A2.point(world=(0.0, 3.5, 0.9)))
TD.add(4.95, 5.6, A2.walk_along([None, HP], speed=1.5))
TD.add(5.6, 5.85, A2.turn(to_heading=-math.pi / 2 + 1.05))
TD.add(5.85, 6.6, A2.thumbs_up())
TD.add(6.6, 13.3, A2.idle(E('smug')))
TG = tl(groom, GP0[0], GP0[1], 0.6)
TG.add(t2 - 0.2, 4.95, A2.clap(times=3))
TG.add(4.95, 5.6, A2.walk_along([None, GPOS], speed=1.5))
TG.add(5.6, 5.85, A2.turn(to_heading=math.pi / 2 - 1.1))
TG.add(5.85, 6.6, A2.point(world=(0.0, 3.5, 0.9)))
TG.add(6.6, 13.3, A2.idle(E('content')))
group(TL2 + [TBr, TGs, TD, TG], 96, 193)
# ---------------- L5 (film 400-503): the groom points at the empty row; the usher leads three actor coworkers in
TL5 = []
for k, (sx, r) in enumerate(((-1.3, 0), (-2.0, 0), (-2.7, 0), (-1.3, 1), (-2.7, 1), (2.0, 2), (1.3, 2), (-2.0, 2), (2.7, 3), (-1.3, 3))):
    g = guest(f'Row{k}', k + 1)
    T = tl(g, *seat_xy(sx, r), 0.0)
    T.add(0.0, 30.0, A2.seated(seat_xy(sx, r), SEAT_TOP, facing=0.0, then=A2.idle({'smile': 0.5})))
    TL5.append(T)
groom5 = char('Groom5', 'groom', coll=cc)
G5 = (0.55, 0.95)
TG5 = tl(groom5, G5[0], G5[1], 1.25)
TG5.add(t5, 14.6, A2.point(world=(2.0, 2.2, 0.6), mood=E('worried')))
TG5.add(14.6, 15.5, A2.look_at((4.0, 1.6, 1.2), then=A2.idle(E('surprised'))))
TG5.add(15.5, 16.4, A2.clap(times=2))
TG5.add(16.4, 17.0, A2.thumbs_up())
dad5 = hero2('Dad5', cc)
H5 = (3.6, 0.95)
TD5 = tl(dad5, H5[0], H5[1], -1.2)
TD5.add(t5, 14.4, A2.wave(hand='L'))
TD5.add(14.4, 15.5, A2.point(world=(2.0, 2.2, 0.7)))
TD5.add(15.5, 16.2, A2.look_at((0.55, 0.95, 1.3), then=A2.idle({'smile': 0.7})))
TD5.add(16.2, 17.0, A2.thumbs_up())
FLUTE_T = W('empty') - 0.4
for k, sx in enumerate((1.3, 2.0, 2.7)):
    cw = char(f'Cowork{k}', 'office', colors={'body': ['#f2f2ee', '#3fa7d6', '#e8503a'][k], 'tie': ['#2f6fd6', '#1d1f26', '#1d1f26'][k],
                                             'hair': ['#1a1a1e', '#2a1a12', '#4a2c1c'][k]},
              hair=['crop', 'bob', 'sidepart'][k], glasses=k == 2, coll=cc)
    st = (4.3 + 0.75 * k, 1.68)
    T = tl(cw, st[0], st[1], -math.pi / 2)
    t0 = W('coworkers') - 0.3 + 0.12 * k
    T.add(t5, t0, A2.idle())
    tw = (st[0] - sx) / 1.9 + 0.55
    T.add(t0, t0 + tw, A2.walk_along([None, (sx, 1.68)], speed=1.9))
    T.add(t0 + tw, t0 + tw + 0.22, A2.turn(to_heading=0.0, dur=0.2))
    T.add(t0 + tw + 0.22, t0 + tw + 0.8, A2.sit(seat_xy(sx, 0), SEAT_TOP, facing=0.0))
    T.add(t0 + tw + 0.8, FLUTE_T, A2.seated(seat_xy(sx, 0), SEAT_TOP, facing=0.0, then=A2.idle({'smile': 0.6})))
    T.add(FLUTE_T, 17.0, A2.seated(seat_xy(sx, 0), SEAT_TOP, facing=0.0, then=A2.hands_up()))
    TL5.append(T)
group(TL5 + [TG5, TD5], 401, 504)
bake_all()

# ================================================================== camera
cam = camera(lens=30, fstop=2.8)
ek, lk = orbit_keys([
    (t2, (0.0, 3.2, 0.9), -78, 5.2, 2.1), (W('party') + 0.2, (0.1, 1.9, 1.0), -88, 4.2, 1.0), (W('business'), (0.0, 0.8, 1.05), -94, 3.0, 0.45),
    (6.45, (0.0, 0.6, 1.05), -97, 2.7, 0.4),
    ('cut', t5),
    (t5, (1.6, 1.6, 0.95), -110, 4.4, 0.7), (W('coworkers') + 0.2, (2.3, 1.8, 0.95), -98, 4.2, 0.6), (W('empty') - 0.3, (2.45, 2.3, 1.15), -88, 4.0, 0.5),
    (16.85, (2.5, 2.4, 1.2), -84, 3.8, 0.45)])
bake_cam(cam, FR, ek, lk, shake=0.004)
qa_and_render(a, cam, contacts=[(r'\.(body|skirt|leg\.[LR]|leg)$', r'(?i)chair|WD\.', 0.03), (r'\.(hand|mitt)', r'.', 0.03)],
              brand_objs=[BRAND])
