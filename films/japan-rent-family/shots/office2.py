"""AGENCY OFFICE (shared office recipe + agency front desk, role cards, booking wall, booking strip).
Film frames 193-399: L3 (agencies send actors: father / friend / husband demonstrated by three pairs) and
L4 (one day: a torn 1 DAY stub; years: a long booking strip unrolls to the dad actor).
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import sets as SETS

a = args()
setup(a, saturation=1.1, bloom=0.3)
FR = a.frames
S = SETS.office(wall='#f1ece2')
c = S['coll']
core.area('OF.warm', (0, -2.0, 2.9), (60, 0, 0), energy=120, color=(1.0, 0.85, 0.7), size=4)
# pilot-like lighting: dim the flat ceiling panels, low warm sun raking through the window, warm desk practicals, haze
ce = bpy.data.materials.get('Kit.ceil')
if ce: ce.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.9
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = 3.2; o.data.color = (1.0, 0.78, 0.55); o.rotation_euler = (math.radians(62), 0, math.radians(200))
w = bpy.context.scene.world
for n in w.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= 0.55
LIB.import_model('ph.desk_lamp_arm_01', (-2.95, 0.8, 0.8), (0, 0, math.radians(-30)), 1.6, c)
core.point('OF.deskpractical', (-2.8, 0.55, 1.3), energy=60, color=(1.0, 0.7, 0.4), radius=0.08)
for i, x in enumerate((-3.2, -0.6, 2.0)):
    core.point(f'OF.screenglow{i}', (x, 2.0, 1.2), energy=25, color=(0.6, 0.8, 1.0), radius=0.2, shadow=False)
core.spot('OF.rimsign', (2.4, 4.5, 2.9), (80, 0, 0), energy=300, color=(1.0, 0.8, 0.6), size_deg=50)
core.compositor(bloom=0.35, bloom_size=0.6, threshold=1.0, vignette=0.28, saturation=1.1,
                mist_fog=dict(color=(1.0, 0.86, 0.72), strength=0.22, start=3, depth=14))

# ---------------------------------------------------------------- agency dressing
DESK = Vector((-2.2, 0.55)); DH = 0.8
mbd = P.MeshBuilder('OF.agdesk')
mbd.box((1.8, 0.75, 0.06), (DESK.x, DESK.y, DH - 0.03), mat('OF.agtop', '#c89a68', rough=0.35, coat=0.4))
mbd.box((1.8, 0.06, DH - 0.06), (DESK.x, DESK.y - 0.34, (DH - 0.06) / 2), mat('OF.agfront', '#1f9e94', rough=0.5))
for sx in (-1, 1): mbd.box((0.06, 0.7, DH - 0.06), (DESK.x + sx * 0.87, DESK.y, (DH - 0.06) / 2), mat('OF.agside', '#8a5a36', rough=0.5))
mbd.build(None, c, bevel=0.012)
label('OF.deskname', 'ROLE AGENCY', 0.09, '#fbf6ec', (DESK.x, DESK.y - 0.38, 0.5), coll=c)
LIB.import_model('furn.computerScreen', (DESK.x - 0.55, DESK.y + 0.15, DH), (0, 0, math.pi + 0.4), 1.5, c)
LIB.import_model('furn.plantSmall1', (DESK.x + 0.7, DESK.y + 0.2, DH), (0, 0, 0), 2.0, c)
LIB.import_model('furn.pottedPlant', (-4.4, 0.8, 0), (0, 0, 0), 2.4, c)
LIB.import_model('ph.potted_plant_04', (4.5, 1.2, 0), (0, 0, 0), 4.5, c)
# back-wall agency sign + booking calendar board with coloured booking blocks
P.box('OF.signb', (3.0, 0.06, 0.7), (2.4, 6.86, 2.35), mat('OF.signbm', '#1f9e94', rough=0.4), coll=c, bevel=0.02)
label('OF.sign', 'RENT  A  FAMILY', 0.24, '#fbf6ec', (2.4, 6.82, 2.35), coll=c)
cal = bpy.data.objects.new('OF.cal', None); core.link(cal, c); cal.location = (2.4, 6.86, 1.3)
P.box('OF.calb', (3.0, 0.03, 1.2), (0, 0, 0), mat('OF.calbm', '#fbfbf8', rough=0.4), cal, c, bevel=0.01)
label('OF.calt', 'BOOKINGS', 0.12, '#2c3550', (0, -0.03, 0.46), parent=cal, coll=c)
rnd = random.Random(2)
cols = ['#e8503a', '#f2c14e', '#3fa7d6', '#7fd1b9', '#e8a0b4']
for r in range(5):
    x = -1.35
    while x < 1.3:
        w = rnd.uniform(0.15, 0.7)
        if rnd.random() < 0.8:
            P.box(f'OF.bk{r}{x:.2f}', (min(w, 1.35 - x), 0.035, 0.12), (x + min(w, 1.35 - x) / 2, -0.02, 0.25 - r * 0.17), mat('OFbk' + cols[(r + int(x * 3)) % 5], cols[(r + int(x * 3)) % 5], rough=0.5), cal, c)
        x += w + 0.04
# role tent cards on the desk (slide forward on 'send')
CARDS = []
for k, (txt, col) in enumerate((('DAD', '#e8503a'), ('FRIEND', '#3fa7d6'), ('HUSBAND', '#2c3550'))):
    g = bpy.data.objects.new(f'OF.card{k}', None); core.link(g, c)
    P.box(f'OF.cardp{k}', (0.42, 0.015, 0.2), (0, 0, 0.1), mat('TagCard', '#fbf7ee', rough=0.4), g, c, rot=(0.25, 0, 0), bevel=0.005)
    P.box(f'OF.cardb{k}', (0.42, 0.017, 0.04), (0, -0.006, 0.18), mat('TagBand' + col, col, rough=0.45), g, c, rot=(0.25, 0, 0))
    label(f'OF.cardt{k}', txt, 0.075 if len(txt) < 5 else 0.06, '#1d1a22', (0, -0.03, 0.085), rot=(math.radians(90) + 0.25, 0, 0), parent=g, coll=c)
    CARDS.append(g)
t_send = W('send')
for k, g in enumerate(CARDS):
    x0 = DESK.x - 0.55 + k * 0.55
    key_tf(g, FR, lambda t, x0=x0, k=k: ((x0, DESK.y + 0.18 - 0.2 * core.smoothstep(t_send + 0.15 * k, t_send + 0.15 * k + 0.4, t), DH), (0, 0, 0)))
# 1 DAY stub (torn off at "one day") and the YEARS strip (unrolls on "years")
stub = bpy.data.objects.new('OF.stub', None); core.link(stub, c)
P.box('OF.stubp', (0.24, 0.006, 0.13), (0, 0, 0.0), mat('Stub', '#f2c14e', rough=0.5), stub, c, bevel=0.004)
label('OF.stubt', '1 DAY', 0.07, '#1d1a22', (0, -0.006, 0.0), parent=stub, coll=c)
ROLL = Vector((DESK.x - 0.75, DESK.y - 0.42, DH + 0.06))
P.cylinder('OF.roll', 0.07, 0.2, (ROLL.x, ROLL.y + 0.05, ROLL.z), mat('Strip', '#fbf6ec', rough=0.5), coll=c)
strip = bpy.data.objects.new('OF.strip', None); core.link(strip, c); strip.location = ROLL; strip.rotation_euler = (math.pi / 2, 0, 0)
SL = 1.95  # full strip length (desk + held end)
sp = P.box('OF.stripp', (1.0, 0.2, 0.006), (0.5, 0, 0), mat('Strip', '#fbf6ec'), strip, c)
yrs = []
for i in range(7):
    t_ = label(f'OF.yr{i}', str(2026 + i), 0.065, '#2c3550', (0.16 + i * 0.27, -0.035, 0.006), rot=(0, 0, 0), parent=strip, coll=c)
    P.box(f'OF.tick{i}', (0.012, 0.18, 0.007), (0.3 + i * 0.27, 0, 0.004), mat('Tick', '#e8503a'), strip, c)
    yrs.append((t_, 0.16 + i * 0.27))
yl = label('OF.years', 'YEARS', 0.075, '#e8503a', (1.0, 0.05, 0.007), rot=(0, 0, 0), parent=strip, coll=c)
T_UN0, T_UN1 = W('Others') - 0.1, W('years') + 0.25
def strip_len(t): return SL * core.smoothstep(T_UN0, T_UN1, t)
ang = math.atan2(0.3, 1.3)
for f in FR:
    t = (f - 1) / FPS; Ls = max(0.001, strip_len(t))
    sp.scale = (Ls, 1, 1); sp.location = (Ls / 2, 0, 0); sp.keyframe_insert('scale', frame=f); sp.keyframe_insert('location', frame=f)
    for o, x in yrs + [(yl, 1.0)]:
        o.hide_render = x > Ls - 0.1; o.keyframe_insert('hide_render', frame=f)

# ================================================================== v2: stylise + cast (bean2/anim2)
from c2 import *
stylise([c], mood='dusk', saturation=1.45, glow=2.6,
        practicals=[((-2.2, 0.4, 2.2), 110), ((1.0, 1.5, 2.6), 90), ((3.4, 1.2, 2.4), 80, (1.0, 0.6, 0.3))], key_dir=(0.5, -1.0, 0.7))
for m in list(bpy.data.materials):
    if m.name.startswith('OF.') and 'wall' in m.name.lower() and m.use_nodes:
        try: STY.pattern(m, 'stripes', ('#1f5a6e', '#24687e'), scale=0.35)
        except StopIteration: pass
print('[mats]', [m.name for m in bpy.data.materials if m.name.startswith(('OF.', 'ST.'))][:40])
cc = core.collection('Cast2')
t3 = F(193)
agent = char('Agent', 'office', colors={'body': '#2c3550', 'tie': '#e8503a', 'hair': '#1a1a1e'}, hair='bun', glasses=True, coll=cc)
AG = (DESK.x, DESK.y + 0.66)
TAg = tl(agent, AG[0], AG[1], 0.0)
TAg.add(t3, W('send') - 0.1, A2.talk(words_between(6.4, 6.9), t0=t3))
TAg.add(W('send') - 0.1, W('actors') + 0.5, A2.point(world=(DESK.x, DESK.y - 0.2, DH + 0.1)))
TAg.add(W('actors') + 0.5, W('one') - 0.2, A2.point(world=(0.0, 0.85, 1.2)))
TAg.add(W('one') - 0.2, W('Others') - 0.15, A2.thumbs_up())
TAg.add(W('Others') - 0.15, W('years') + 0.2, A2.point(world=(ROLL.x + 1.0, ROLL.y, ROLL.z)))
TAg.add(W('years') + 0.2, 14.0, A2.hands_up())
stub_h = bpy.data.objects.new('OF.stubH', None); core.link(stub_h, cc)
stub.parent = stub_h; stub.location = hand_c(agent, 'R') + Vector((0, -0.05, 0.1)); bind(stub_h, agent, 'R')
own_vis(stub_h); key_vis(stub_h, FR, lambda t: False) if False else None
for o in [stub_h] + list(stub_h.children_recursive) + [o for g in CARDS for o in [g] + list(g.children_recursive)]: bpy.data.objects.remove(o, do_unlink=True)   # no paper/text cards
_unused = (FR, lambda t: W('one') - 0.05 <= t < W('Others') + 0.1)
# three demonstration pairs (side by side, revealed one by one)
dadO = hero2('DadO', cc)
son = char('Son', 'student', colors={'body': '#f2c14e', 'hair': '#2a1a12'}, hair='crop', coll=cc)
friend = char('Friend', 'office', colors={'body': '#ffd23f', 'tie': '#3fa7d6', 'hair': '#4a2c1c'}, hair='curls', glasses=False, coll=cc)
loner = char('Loner', 'office', colors={'body': '#8a6a4a', 'tie': '#1d1f26', 'hair': '#1a1a1e'}, hair='crop', glasses=True, coll=cc)
husb = char('Husband', 'groom', colors={'hair': '#1a1a1e'}, coll=cc)
wife = char('Wife', 'mom', colors={'body': '#e8a0b4', 'skirt': '#5b3a8a', 'hair': '#2a1a12'}, hair='long', coll=cc)
P1A, P1B = (-1.0, 0.85), (-0.25, 0.85)
P2A, P2B = (0.9, 0.85), (1.65, 0.85)
P3A, P3B = (2.94, 0.85), (3.40, 0.85)
tf, tF, tH = W('father'), W('friend'), W('husband')
T1 = tl(dadO, *P1A, math.pi / 2 - 0.5)
T1.add(t3, tf - 0.15, A2.look_at((-2.2, 1.1, 1.4)))
T1.add(tf - 0.15, tf + 0.8, A2.point(world=(P1B[0], P1B[1], 1.3)))
T1.add(tf + 0.8, tf + 1.5, A2.thumbs_up())
T1.add(tf + 1.5, W('years') - 0.3, A2.look_at((P2A[0], P2A[1], 1.3), then=A2.idle({'smile': 0.5})))
T1.add(W('years') - 0.3, 14.0, A2.hands_up())
T2 = tl(son, *P1B, -math.pi / 2 + 0.5)
T2.add(t3, tf + 0.1, A2.idle(E('worried')))
T2.add(tf + 0.1, tf + 1.1, A2.clap(times=2))
T2.add(tf + 1.1, 14.0, A2.idle(E('happy')))
T3 = tl(friend, *P2A, math.pi / 2 - 0.5)
T3.add(t3, tF - 0.2, A2.idle({'smile': 0.5}))
T3.add(tF - 0.2, tF + 0.7, A2.thumbs_up())
T3.add(tF + 0.7, 14.0, A2.talk(words_between(9.5, 10.6), t0=tF + 0.7))
T4 = tl(loner, *P2B, -math.pi / 2 + 0.5)
T4.add(t3, tF - 0.1, A2.idle(E('bored')))
T4.add(tF - 0.1, tF + 0.8, A2.thumbs_up(hand='L'))
T4.add(tF + 0.8, 14.0, A2.idle(E('happy')))
T5 = tl(husb, *P3A, math.pi / 2 - 0.6)
T5.add(t3, tH - 0.25, A2.idle({'smile': 0.5}))
T5.add(tH - 0.25, 14.0, A2.hug(wife, face=(3.17, -1.5, 1.4)))
T6 = tl(wife, *P3B, -math.pi / 2 + 0.6)
T6.add(t3, tH - 0.25, A2.idle({'smile': 0.3}))
T6.add(tH - 0.25, 14.0, A2.hug(husb, face=(3.17, -1.5, 1.4)))
TS = []
for k, (x, y, hdg) in enumerate(((-0.4, 5.2, 0.6), (0.4, 5.3, -0.8), (3.9, 4.0, -1.2))):
    stf = char(f'Staff{k}', 'office', colors={'body': ['#5b7cff', '#e8662b', '#4caf6a'][k], 'tie': '#1d1f26', 'hair': '#1a1a1e'},
               hair=['crop', 'bob', 'bun'][k], glasses=k == 1, props=('phone',), coll=cc)
    T = tl(stf, x, y, hdg); T.add(t3, 9.0 + k, A2.phone()); T.add(9.0 + k, 9.8 + k, A2.look_at((x + 1, y - 2, 1.3))); T.add(9.8 + k, 14.0, A2.phone())
    TS.append(T)
group([TAg, T1, T2, T3, T4, T5, T6] + TS, 194, 401)
bake_all()

# ================================================================== camera: desk -> lateral track along the pairs; cut back to the desk for the bookings
cam = camera(lens=30, fstop=2.8)
ek, lk = orbit_keys([
    (t3, (-1.45, 0.9, 1.0), -96, 3.8, 0.55), (W('actors') + 0.2, (-1.7, 0.85, 1.0), -92, 3.0, 0.5),
    (tf + 0.1, (-0.62, 0.85, 1.0), -90, 2.9, 0.4), (tF + 0.05, (1.27, 0.85, 1.0), -90, 2.9, 0.4), (tH + 0.05, (3.17, 0.85, 1.05), -92, 2.7, 0.4),
    (W('Some') - 0.05, (3.17, 0.85, 1.05), -96, 2.3, 0.35),
    ('cut', W('Some')),
    (W('Some'), (-2.1, 0.75, 1.05), -104, 2.6, 0.45), (W('day') + 0.3, (-2.0, 0.7, 1.05), -96, 2.3, 0.4),
    (W('years') + 0.4, (-1.25, 0.65, 1.0), -86, 3.6, 0.55), (13.4, (-1.2, 0.65, 1.0), -84, 3.7, 0.55)])
bake_cam(cam, FR, ek, lk, shake=0.004)
qa_and_render(a, cam, contacts=[(r'\.(hand|mitt)', r'.', 0.03)])
