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

# ---------------------------------------------------------------- cast
import common
def wd_ground(x, y):
    if abs(x) <= 2.5 and 9.15 <= y <= 11.65: return 0.35      # stage
    if abs(x) <= 0.8 and 0.5 <= y <= 10.5: return 0.02        # aisle carpet
    return 0.0
common.GROUND = wd_ground
SEAT = 0.51
SEAT_TOP = 0.51
def row_y(r): return 2.2 + r * 1.1
dad_b = hero(c, tag='GUEST')
groom_b = person('Groom', '#f6f0e2', '#1d2a4a', 'crop', '#1a1a1e', c, tie='#c8343a')
bride_b = CA.cast('Bride', 'bride', hair='bun', hair_color='#1a1a1e', coll=c)
OUTERS = ['#5b6b8a', '#7a5a3a', '#3a5a4a', '#8a3a4a', '#4a4a5a', '#6a6a7a', '#7a6a4a', '#3a4a6a']
TEES = ['#f4efe4', '#e8d6c8', '#d8e4ec', '#f2e2b0', '#e0d0e8', '#f4efe4', '#d8ecd8', '#f0d8d0']
HAIRS = ['bun', 'crop', 'long', 'curly', 'crop', 'bun', 'long', 'crop']
HCOL = ['#1a1a1e', '#2a1a12', '#4a2c1c', '#1a1a1e', '#6a4a2a', '#2a1a12', '#1a1a1e', '#9a9a9a']
# single-file queue up the aisle (0.85 m apart, same speed), front of the queue takes the deepest row and,
# within a row, the farthest seat -> nobody crosses anybody
seatsL2 = [(1.3, 2), (-1.3, 2), (2.0, 1), (1.3, 1), (-2.0, 1), (-1.3, 1), (-2.0, 0), (-1.3, 0)]
guests = []
t2 = F(95)
T_Q = t2 - 1.5
for k, (sx, r) in enumerate(seatsL2):
    b = person(f'Guest{k}', TEES[k], OUTERS[k], HAIRS[k], HCOL[k], c)
    if k % 2 == 0: role_tag(b, 'GUEST', '#e8a0b4')
    y = row_y(r); side = 1 if sx > 0 else -1
    start = (0.0, 0.6 - 0.85 * k)
    ac = Actor(b, start, math.pi)
    path = [(0.0, y - 0.55), (sx, y - 0.55)]
    L_ = (y - 0.55 - start[1]) + abs(sx)
    t_sit = T_Q + L_ / 2.0 + 0.22
    ac.add(0, T_Q, keyed([(0, {})]), start, math.pi)
    ac.walk(T_Q, t_sit, path, speed=2.0, hands={'L': (0.15, -0.25, 0.3), 'R': (-0.15, -0.25, 0.3)})   # hands in, squeezing along the row
    ac.add(t_sit, t_sit + 0.3, keyed([(0, dict(hands={'L': (0.15, -0.25, 0.3), 'R': (-0.15, -0.25, 0.3)}))]), (sx, y - 0.55), 0.0)   # turn to face out
    t_sit += 0.3
    ac.add(t_sit, 30.0, keyed([(0, sit_pose(SEAT_TOP, mood='smile', hands={'L': (0.2, -0.32, 0.12), 'R': (-0.2, -0.32, 0.12)})), (0.8, dict(head=(0.05, 0, 0.2 * side))), (3.0, dict(head=(0.0, 0, -0.1 * side)))]), (sx, y - 0.12), 0.0)
    guests.append(ac)
# seated background guests (rows 3-5)
rnd = random.Random(9)
for k in range(9):
    r = 3 + k // 3; sx = [-2.7, 1.3, 2.7, -1.3, 2.0, -2.0, 1.3, -2.7, 2.7][k]
    b = person(f'Seated{k}', rnd.choice(TEES), rnd.choice(OUTERS), rnd.choice(HAIRS), rnd.choice(HCOL), c)
    ac = Actor(b, (sx, row_y(r) - 0.08), 0.0)
    ac.add(0, 30, keyed([(0, sit_pose(SEAT_TOP, mood='smile', head=(0, 0, rnd.uniform(-0.3, 0.3)))), (2.0 + rnd.random(), dict(head=(0.05, 0, rnd.uniform(-0.3, 0.3))))]), (sx, row_y(r) - 0.08), 0.0)
    guests.append(ac)
bride = Actor(bride_b, (0.7, 10.0), 0.0)
bride.add(0, 30, keyed([(0, dict(hands={'L': (0.15, -0.3, 0.25), 'R': (-0.15, -0.3, 0.25)})), (2.5, dict(head=(0, 0, 0.3)))]), (0.7, 10.0), 0.0)
bou = CA.prop('flowers', 'WD.bouquet', c); hold(bride_b, bou, 'R')

L = 'L'; R = 'R'
def to_local(pos, hd, world, offz=0.0):
    d = Vector(world) - Vector((pos[0], pos[1], A.STAND + offz))
    return tuple(Matrix.Rotation(-hd, 3, 'Z') @ d)

# hero (usher) + groom, L2: wave guests in from the sides of the aisle, then meet in the aisle for the envelope
HP0 = (1.1, 0.35); HDH = -0.6
GP0 = (-1.1, 0.5); GDH0 = 0.6
HP = (0.42, 0.42); GPOS = (-0.42, 0.55); hd2 = -1.0; GDH = 1.0
dad = Actor(dad_b, HP0, HDH)
mid = ((HP[0] + GPOS[0]) / 2, (HP[1] + GPOS[1]) / 2 - 0.2, 1.15)
dad.add(0, W('It\'s') - 0.25, keyed([
    (0.0, dict(hands={R: (-0.1, -0.4, 0.45), L: (0.5, -0.1, 0.42)}, head=(0, 0, -0.6), mouth='smile')),   # waving guests in
    (0.4, dict(hands={L: (0.52, 0.1, 0.48)})), (0.8, dict(hands={L: (0.5, -0.1, 0.42)})),
    (1.2, dict(hands={L: (0.52, 0.1, 0.48)}, head=(0, 0, 0.5))), (1.6, dict(hands={L: (0.36, 0.02, 0.2), R: (-0.36, 0.02, 0.2)})),
]), HP0, HDH)
dad.walk(W('It\'s') - 0.25, W('It\'s') + 0.4, [HP], speed=1.6)
envP = to_local(HP, hd2, mid)
dad.add(W('It\'s') + 0.4, 13.0, keyed([
    (0.0, dict(head=(0.05, 0, 0.0), mouth='smile')),
    (W('business') - W('It\'s') - 0.5, dict(hands={R: envP}, head=(0.2, 0, 0.0))),
    (W('business') - W('It\'s') + 0.1, dict(hands={R: (-0.3, -0.3, 0.3)}, head=(0.1, 0, 0.0), brow=(0.5, 0.5))),
]), HP, hd2)
groom = Actor(groom_b, GP0, GDH0)
genv = to_local(GPOS, GDH, mid)
groom.add(0, W('It\'s') - 0.25, keyed([(0.0, dict(hands={L: (0.15, -0.3, 0.35), R: (-0.15, -0.3, 0.35)}, mouth='smile', head=(0.0, 0, 0.3)))]), GP0, GDH0)
groom.walk(W('It\'s') - 0.25, W('It\'s') + 0.4, [GPOS], speed=1.6)
groom.add(W('It\'s') + 0.4, 13.0, keyed([
    (0.0, dict(hands={R: (-0.25, -0.4, 0.3)}, head=(0.1, 0, 0))),
    (W('business') - W('It\'s') - 0.75, dict(hands={R: genv}, head=(0.2, 0, 0))),
    (W('business') - W('It\'s') - 0.1, dict(hands={R: (-0.36, 0.02, 0.2)}, head=(0.0, 0, 0), mouth='smirk')),
]), GPOS, GDH)
envG = hold(groom_b, envelope('WD.envG', 'WEDDING\nPARTY', c, color='#fbf3e2', size=(0.34, 0.22)), R, (0, -0.06, 0.03))
envH = hold(dad_b, envelope('WD.envH', 'WEDDING\nPARTY', c, color='#fbf3e2', size=(0.34, 0.22)), R, (0, -0.06, 0.03))
key_vis(envG, FR, lambda t: t < W('business') - 0.3)
key_vis(envH, FR, lambda t: W('business') - 0.3 <= t < 13.0)

# L5: groom points at the empty front-right row; hero leads three coworker actors in; glasses up for the photo
t5 = F(400)
G5 = (0.6, 0.9); GD5 = math.atan2(1.6, -1.25)
groom.add(13.0, 30, keyed([
    (0.0, dict(hands={R: (-0.1, -0.6, 0.45), L: (0.3, -0.25, 0.4)}, mouth='worried', brow=(0.8, 0.8), head=(0.05, 0, 0))),
    (0.4, dict(hands={R: (-0.05, -0.62, 0.5)})), (0.8, dict(hands={R: (-0.1, -0.6, 0.43)})),
    (W('coworkers') - t5 + 0.6, dict(hands={R: (-0.36, 0.02, 0.2), L: (0.36, 0.02, 0.2)}, mouth='o', head=(0, 0, -0.2))),
    (W('wedding', 1) - 13.0 + 0.4, dict(hands={L: (0.12, -0.35, 0.45), R: (-0.12, -0.35, 0.45)}, mouth='smile', brow=(0.4, 0.4), eyes=0.5)),  # relief
]), G5, GD5, cut=True)
H5 = (3.55, 0.85); HD5 = math.atan2(-1.0, 0.35)
dad.add(13.0, 30, keyed([
    (0.0, dict(hands={L: (0.5, -0.1, 0.42), R: (-0.3, -0.3, 0.3)}, head=(0, 0, 0.6), mouth='smile')),       # beckons the coworkers
    (0.5, dict(hands={L: (0.55, 0.1, 0.48)})), (0.9, dict(hands={L: (0.5, -0.1, 0.42)})),
    (W('coworkers') - 13.0, dict(hands={R: (-0.6, -0.2, 0.4), L: (0.36, 0.02, 0.2)}, head=(0, 0, -0.3))),      # this way
    (W('wedding', 1) - 13.0, dict(hands={R: (-0.36, 0.02, 0.2)}, head=(0.05, 0, -0.5), mouth='smile', brow=(0.3, 0.3))),
    (W('empty') - 13.0, dict(head=(0.0, 0, -0.2), eyes=0.4)),
]), H5, HD5, cut=True)
FLUTE = []
for k, (sx, st) in enumerate(((1.3, (4.0, 1.62)), (2.0, (4.85, 1.62)), (2.7, (5.7, 1.62)))):
    b = person(f'Cowork{k}', ['#f6f4ee', '#eef2f6', '#f6f4ee'][k], ['#2c3550', '#3a3d46', '#4a5a6a'][k], ['crop', 'bun', 'crop'][k],
               ['#1a1a1e', '#2a1a12', '#4a2c1c'][k], c, tie=['#2f6fd6', None, '#c8343a'][k], glasses=k == 2)
    role_tag(b, 'ACTOR', '#3fa7d6')
    fl = bpy.data.objects.new(f'WD.flute{k}', None); core.link(fl, c)
    P.cylinder(f'WD.fst{k}', 0.008, 0.12, (0, 0, 0.0), mat('Glass', '#e8f0f4', rough=0.05), fl, c)
    P.cylinder(f'WD.fbowl{k}', 0.03, 0.14, (0, 0, 0.13), mat('Champagne', '#f2d46a', rough=0.05, coat=1.0), fl, c)
    hold(b, fl, R, (0, -0.03, 0.05)); FLUTE.append(fl)
    ac = Actor(b, st, -math.pi / 2, visible=lambda t: t >= 13.0)
    t0 = W('coworkers') - 0.75
    ac.add(0, t0, keyed([(0, {})]), st, -math.pi / 2)
    ac.walk(t0, W('wedding', 1) + 0.2 * k, [(sx, 1.62)], speed=2.2)
    up = W('empty') - 0.35 + 0.08 * k
    ac.add(W('wedding', 1) + 0.2 * k, 30, keyed([
        (0.0, sit_pose(SEAT_TOP, hands={L: (0.3, -0.3, 0.08), R: (-0.25, -0.35, 0.25)}, mood='smile')),
        (up - W('wedding', 1) - 0.2 * k, dict(hands={R: (-0.22, -0.4, 0.78)}, brow=(0.7, 0.7), head=(-0.08, 0, 0))),   # glasses up
        (up - W('wedding', 1) - 0.2 * k + 0.6, dict(hands={R: (-0.22, -0.4, 0.8)}, eyes=0.5)),
    ]), (sx, row_y(0) - 0.08), 0.0)
    guests.append(ac)

for ac in [dad, groom, bride] + guests:
    ac.bake(FR)

# ---------------------------------------------------------------- camera
cam = camera(lens=30, fstop=2.0)
CUT = 0.0005
ek = [(t2, V(1.7, -1.9, 3.0)), (W('party') + 0.2, V(0.6, -1.9, 2.2)), (W('business') + 0.4, V(0.45, -1.75, 1.65)), (13.0 - CUT, V(0.45, -1.75, 1.65)),
      (t5, V(0.4, -1.2, 1.75)), (W('coworkers') + 0.3, V(1.0, -1.6, 1.72)), (W('empty') + 0.3, V(2.15, -1.85, 1.62)), (16.9, V(2.2, -1.9, 1.6))]
lk = [(t2, V(-0.2, 4.5, 0.8)), (W('party') + 0.2, V(0.3, 2.6, 0.95)), (W('business') + 0.4, V(0.35, 1.2, 1.2)), (13.0 - CUT, V(0.35, 1.2, 1.2)),
      (t5, V(2.0, 2.1, 1.0)), (W('coworkers') + 0.3, V(2.4, 2.1, 1.2)), (W('empty') + 0.3, V(2.6, 2.3, 1.25)), (16.9, V(2.6, 2.3, 1.25))]
bake_cam(cam, FR, ek, lk)
if a.brand:
    brand_check([BRAND], cam, a)
render(a, cam)
