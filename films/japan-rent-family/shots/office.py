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

# ---------------------------------------------------------------- cast
L = 'L'; R = 'R'
def to_local(pos, hd, world, offz=0.0):
    d = Vector(world) - Vector((pos[0], pos[1], A.STAND + offz))
    return tuple(Matrix.Rotation(-hd, 3, 'Z') @ d)

agent_b = person('Agent', '#f6f4ee', '#3a3d46', 'bun', '#1a1a1e', c, glasses=True)
dad_b = hero(c, tag='DAD', side=-1)
son_b = person('Son', '#f6f4ee', '#2c3550', 'crop', '#2a1a12', c, tie='#e8503a')
friend_b = person('Friend', '#ffd23f', '#5b6b8a', 'curly', '#4a2c1c', c)
role_tag(friend_b, 'FRIEND', '#3fa7d6', side=-1)
loner_b = person('Loner', '#d8c8a8', '#7a5a3a', 'crop', '#1a1a1e', c, glasses=True)
husb_b = person('Husband', '#f6f4ee', '#1b1d24', 'crop', '#1a1a1e', c, tie='#2f6fd6')
role_tag(husb_b, 'HUSBAND', '#2c3550', side=-1)
wife_b = person('Wife', '#e8a0b4', '#f4efe4', 'long', '#2a1a12', c)
stub_h = hold(agent_b, stub, R, (0, -0.06, 0.08))
AG = (DESK.x, DESK.y + 0.55)
agent = Actor(agent_b, AG, 0.0)
slide = [to_local(AG, 0, (DESK.x - 0.55 + k * 0.55, DESK.y + 0.05, DH + 0.1)) for k in range(3)]
agent.add(0, 30, keyed([
    (0.0, dict(hands={L: (0.3, -0.35, 0.2), R: (-0.3, -0.35, 0.2)}, mouth='smile')),
    (t_send - 0.2, dict(hands={R: slide[0], L: slide[2]}, torso=(0.2, 0, 0), head=(0.2, 0, 0))),
    (t_send + 0.7, dict(hands={R: (slide[0][0], slide[0][1] - 0.15, slide[0][2]), L: (slide[2][0], slide[2][1] - 0.15, slide[2][2])})),
    (W('actors') + 0.4, dict(hands={L: (0.36, 0.02, 0.2), R: (-0.36, 0.02, 0.2)}, torso=(0, 0, 0), head=(0, 0, -0.5))),     # presents the actors
    (W('one') - 0.5, dict(hands={R: (-0.25, -0.35, 0.3), L: (0.0, -0.4, 0.3)}, head=(0.2, 0, 0), mouth='smile')),
    (W('one') - 0.05, dict(hands={R: (-0.35, -0.38, 0.45), L: (0.1, -0.35, 0.28)})),                                         # tears the stub
    (W('day') + 0.1, dict(hands={R: (-0.25, -0.42, 0.72)}, head=(-0.05, 0, 0), brow=(0.6, 0.6))),                            # holds up 1 DAY
    (W('Others') - 0.2, dict(hands={R: (-0.3, -0.35, 0.25), L: to_local(AG, 0, ROLL + Vector((0.05, 0, 0.05)))}, head=(0.2, 0, -0.3))),
    (W('years') + 0.2, dict(hands={L: to_local(AG, 0, ROLL + Vector((0.6, -0.05, 0.03)))}, head=(0.15, 0, -0.6), mouth='o', brow=(0.8, 0.8))),
]), AG, 0.0)
key_vis(stub_h, FR, lambda t: W('one') - 0.05 <= t < W('Others') + 0.2)

def pair(a_b, b_b, xa, xb, t_act, act_a, act_b, y=0.85, hd=0.9):
    pa = Actor(a_b, (xa, y), hd); pb = Actor(b_b, (xb, y), -hd)
    return pa, pb

# pair 1: father straightens the son's collar
P1A, P1B = (-1.07, 0.85), (-0.17, 0.85)
collar = (P1B[0] - 0.12, P1B[1] - 0.12, 1.4)
dad = Actor(dad_b, P1A, 0.7); son = Actor(son_b, P1B, -0.7)
cl1 = to_local(P1A, 0.7, collar)
catch = [to_local(P1A, 0.7, (ROLL.x + SL + dx, ROLL.y, ROLL.z + 0.05)) for dx in (-0.05, 0.1)]
tf = W('father')
dad.add(0, 30, keyed([
    (0.0, dict(head=(0.0, 0, 0.2), mouth='smile', hands={L: (0.26, -0.12, 0.25), R: (-0.3, 0.0, 0.2)})),
    (tf - 0.5, dict(hands={L: (cl1[0] + 0.12, cl1[1], cl1[2]), R: (cl1[0] - 0.05, cl1[1] + 0.1, cl1[2])}, head=(0.15, 0, 0), brow=(0.4, 0.4))),
    (tf - 0.1, dict(hands={L: (cl1[0] + 0.12, cl1[1], cl1[2] - 0.04), R: (cl1[0] - 0.05, cl1[1] + 0.1, cl1[2] - 0.04)})),
    (tf + 0.25, dict(hands={L: (cl1[0] + 0.12, cl1[1], cl1[2]), R: (cl1[0] - 0.05, cl1[1] + 0.1, cl1[2])})),
    (tf + 0.8, dict(hands={L: (0.26, -0.12, 0.25), R: (-0.3, 0.0, 0.2)}, head=(0.08, 0, 0.0), mouth='smile')),              # practised dad nod
    (tf + 1.0, dict(head=(0.2, 0, 0.0))), (tf + 1.25, dict(head=(0.0, 0, 0.0))),
    (W('friend') - 0.2, dict(head=(0.0, 0, -0.6), mouth='smirk')),                                                             # watches the others
    (W('Others') - 0.3, dict(head=(0.05, 0, 0.6), mouth='smile')),
    (W('years') - 0.2, dict(hands={R: catch[0], L: catch[1]}, head=(0.25, 0, -0.3), mouth='o', brow=(0.9, 0.1), torso=(0.15, 0, 0))),   # catches the strip, one brow up
]), P1A, 0.7)
son.add(0, 30, keyed([
    (0.0, dict(mouth='worried', head=(0.1, 0, 0), brow=(0.5, 0.5))),
    (tf + 0.3, dict(mouth='smile', head=(-0.08, 0, 0), brow=(0.2, 0.2), eyes=0.4)),
    (tf + 1.2, dict(eyes=0.0)),
]), P1B, -0.7)
# pair 2: friend fist bump
P2A, P2B = (0.87, 0.85), (1.67, 0.85)
bump = Vector(((P2A[0] + P2B[0]) / 2, 0.68, 1.22))
fr = Actor(friend_b, P2A, 0.7); lo = Actor(loner_b, P2B, -0.7)
b2a, b2b = to_local(P2A, 0.7, bump + Vector((-0.06, 0, 0))), to_local(P2B, -0.7, bump + Vector((0.06, 0, 0)))
tF = W('friend')
fr.add(0, 30, keyed([(0.0, dict(mouth='smile')), (tF - 0.45, dict(hands={R: (b2a[0] - 0.1, b2a[1] + 0.15, b2a[2] - 0.05)}, brow=(0.6, 0.6))),
                     (tF, dict(hands={R: b2a})), (tF + 0.15, dict(hands={R: (b2a[0] - 0.05, b2a[1] + 0.05, b2a[2])})),
                     (tF + 0.6, dict(hands={R: (-0.3, -0.3, 0.75)}, mouth='o')), (tF + 1.3, dict(hands={R: (-0.36, 0.02, 0.2)}, mouth='smile'))]), P2A, 0.7)
lo.add(0, 30, keyed([(0.0, dict(mouth='flat', head=(0.2, 0, 0))), (tF - 0.35, dict(hands={L: (b2b[0] + 0.1, b2b[1] + 0.15, b2b[2] - 0.05)}, head=(0.0, 0, 0))),
                     (tF, dict(hands={L: b2b}, mouth='smile')), (tF + 0.15, dict(hands={L: (b2b[0] + 0.05, b2b[1] + 0.05, b2b[2])})),
                     (tF + 0.8, dict(hands={L: (0.36, 0.02, 0.2)}, eyes=0.5))]), P2B, -0.7)
# pair 3: husband takes his partner's hand
P3A, P3B = (2.77, 0.85), (3.57, 0.85)
hold3 = Vector(((P3A[0] + P3B[0]) / 2, 0.6, 1.0))
hu = Actor(husb_b, P3A, 0.7); wi = Actor(wife_b, P3B, -0.7)
h3a, h3b = to_local(P3A, 0.7, hold3), to_local(P3B, -0.7, hold3 + Vector((0.03, 0.02, 0.02)))
tH = W('husband')
hu.add(0, 30, keyed([(0.0, dict(mouth='smile')), (tH - 0.5, dict(hands={L: (h3a[0], h3a[1] + 0.1, h3a[2] - 0.05)}, head=(0.1, 0, 0))),
                     (tH, dict(hands={L: h3a}, head=(0.0, 0, 0), brow=(0.5, 0.5))), (tH + 1.5, dict(head=(0.05, 0, 0.1)))]), P3A, 0.7)
wi.add(0, 30, keyed([(0.0, dict(mouth='flat', hands={L: (0.15, -0.3, 0.3), R: (-0.15, -0.3, 0.3)})),
                     (tH - 0.3, dict(hands={R: (h3b[0], h3b[1] + 0.1, h3b[2] - 0.05), L: (0.36, 0.02, 0.2)})),
                     (tH, dict(hands={R: h3b}, mouth='smile', eyes=0.4)), (tH + 1.0, dict(head=(0.0, 0, -0.2), eyes=0.0))]), P3B, -0.7)
# background staff
staff = []
for k, (x, y, hdg) in enumerate(((-0.4, 5.4, 0.6), (0.3, 5.5, -0.8), (3.8, 4.0, -1.2))):
    b = person(f'Staff{k}', ['#f6f4ee', '#d8e4ec', '#f2e2b0'][k], ['#2c3550', '#4a4a5a', '#3a5a4a'][k], ['crop', 'long', 'bun'][k], '#1a1a1e', c,
               glasses=k == 1)
    st = Actor(b, (x, y), hdg)
    st.add(0, 30, keyed([(0, dict(hands={R: (-0.3, -0.3, 0.4)}, mouth='smile')), (1.3 + k, dict(hands={R: (-0.36, 0.02, 0.2)}, head=(0, 0, 0.3))),
                         (3.0 + k, dict(hands={R: (-0.3, -0.3, 0.45)}, head=(0.1, 0, -0.2))), (5.0 + k, dict(head=(0, 0, 0.2)))]), (x, y), hdg)
    staff.append(st)
for ac in [agent, dad, son, fr, lo, hu, wi] + staff:
    ac.bake(FR)

# ---------------------------------------------------------------- camera: desk -> lateral track along the pairs -> back to the strip
cam = camera(lens=30, fstop=1.8)
t3 = F(193)
ek = [(t3, V(-2.6, -1.25, 1.65)), (W('actors') + 0.2, V(-2.1, -1.3, 1.65)), (tf + 0.1, V(-0.62, -1.65, 1.6)), (tF + 0.05, V(1.27, -1.65, 1.6)),
      (tH + 0.05, V(3.17, -1.65, 1.6)), (W('Some') - 0.1, V(3.2, -1.65, 1.6)), (W('one') - 0.3, V(-2.0, -1.55, 1.6)), (W('years') + 0.4, V(-1.45, -1.75, 1.6)),
      (13.4, V(-1.4, -1.8, 1.6))]
lk = [(t3, V(-2.2, 0.8, 1.15)), (W('actors') + 0.2, V(-1.8, 0.8, 1.15)), (tf + 0.1, V(-0.62, 0.85, 1.15)), (tF + 0.05, V(1.27, 0.85, 1.15)),
      (tH + 0.05, V(3.17, 0.85, 1.1)), (W('Some') - 0.1, V(3.2, 0.85, 1.1)), (W('one') - 0.3, V(-2.0, 0.7, 1.15)), (W('years') + 0.4, V(-1.5, 0.65, 1.05)),
      (13.4, V(-1.45, 0.65, 1.05))]
bake_cam(cam, FR, ek, lk)
render(a, cam)
