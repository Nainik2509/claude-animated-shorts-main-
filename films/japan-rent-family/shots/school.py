"""SCHOOL GATE (shared school_gate recipe, recoloured to a cream Japanese school + sakura trees, falling petals,
open sliding gate, vertical SCHOOL plaque). Film frames 504-633 (L6): a single mom, a hesitant child, other
families entering; the hired dad kneels, offers his hand, and they walk in together.
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import sets as SETS

a = args()
setup(a, saturation=1.1, bloom=0.3)
FR = a.frames
S = SETS.school_gate(time='day', school_name='SAKURA ELEMENTARY')
c = S['coll']
core.compositor(bloom=0.3, bloom_size=0.6, threshold=1.1, vignette=0.25, saturation=1.1,
                mist_fog=dict(color=(0.95, 0.88, 0.85), strength=0.3, start=10, depth=60))
# recolour the brick to warm cream concrete (Japanese school), keep the trim
br = bpy.data.materials['SC.brick']
for n in br.node_tree.nodes:
    if n.type == 'MIX' and n.data_type == 'RGBA':
        n.inputs[7].default_value = M.hexc('#efe6d4')
# sink the paved path flush with the lawn (no 12 cm kerb to trip over)
bpy.data.objects['SC.path'].location.z -= 0.11
# open the sliding gate leaves
for o in bpy.data.objects:
    if o.name.startswith('SC.gate'):
        o.location.x = 3.0 if o.location.x > 0 else -3.0
# vertical SCHOOL plaque on the left gate post (Japanese style), petals, sakura trees
pl = bpy.data.objects.new('SC.plaque', None); core.link(pl, c); pl.location = (-2.2, -0.27, 1.25)
P.box('SC.plaqueb', (0.34, 0.04, 1.25), (0, 0, 0), mat('Plaque', '#f4ecd8', rough=0.5), pl, c, bevel=0.01)
P.box('SC.plaquef', (0.38, 0.03, 1.3), (0, 0.012, 0), mat('PlaqueF', '#6e4528', rough=0.4), pl, c)
label('SC.plaquet', 'S\nC\nH\nO\nO\nL', 0.17, '#1d1a22', (0, -0.025, 0.0), parent=pl, coll=c)
for k, (x, y, s_) in enumerate(((-4.6, 1.6, 1.0), (4.4, 1.8, 1.1), (-8.5, 3.0, 1.2), (8.0, 3.5, 1.0), (-3.2, 5.5, 0.9), (3.6, 6.0, 0.95))):
    sakura_tree(f'SC.sakura{k}', (x, y, 0), c, height=4.4, seed=k + 3, scale=s_)
petals('SC.petal', c, (-1.0, 0.5, 0.0), (9.0, 6.0, 4.5), 40, FR, seed=5)
# a few randoseru-carrying kids in the yard, a crossing stripe on the road
for k in range(6): P.box(f'SC.zebra{k}', (0.5, 3.0, 0.012), (-3.0 + k * 1.0, -6.5, 0.012), mat('Zebra', '#f2f0ea', rough=0.5), coll=c)
ink([c])

# ---------------------------------------------------------------- cast
import common
L = 'L'; R = 'R'
KS = 0.62
mom_b = person('Client', '#c0582f', '#3a3d46', 'long', '#2a1c14', c)
kid_b = person('Kid', '#7fd1b9', '#f2c14e', 'crop', '#3a2418', c); randoseru(kid_b, '#c8343a')
dad_b = hero(c, tag='DAD')
t6 = F(504)

def heading(p0, p1): return math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
def leftv(h): return Vector((math.cos(h), math.sin(h)))

# hesitant child + mom at the pavement; the dad actor walks in; kneel; hand; walk to the gate together
KIDP = (-1.35, -1.85); MOMP = (-2.35, -2.25)
mom = Actor(mom_b, MOMP, 0.4)
kid = Actor(kid_b, KIDP, 1.07, scale=KS)
HSTOP = (-0.55, -1.9); HDK = -1.07
dad = Actor(dad_b, (3.6, -2.7), math.pi / 2)
t_dad = W('dad', 1)
dad.add(0, t_dad - 2.2, keyed([(0, {})]), (3.6, -2.7), math.pi / 2)
dad.walk(t_dad - 2.2, t_dad + 0.1, [(1.5, -2.5), HSTOP], speed=2.15)
mom.add(0, 30, keyed([
    (0.0, dict(hands={R: (-0.35, -0.15, 0.1)}, head=(0.1, 0, -0.5), mouth='worried')),     # holding the child's hand, looks at others
    (t_dad - 0.8, dict(head=(0.0, 0, 0.6), mouth='smile', brow=(0.5, 0.5))),
    (t_dad - 0.2, dict(torso=(0.45, 0, 0), head=(0.25, 0, 0.5), hands={R: (-0.2, -0.25, 0.05), L: (0.2, -0.25, 0.05)})),   # bow
    (t_dad + 0.5, dict(torso=(0.0, 0, 0), head=(0.05, 0, 0.4))),
    (W('school') - 0.6, dict(hands={L: (0.35, -0.3, 0.8)}, head=(-0.05, 0, 0.3), mouth='smile', eyes=0.3)),                # waves
    (W('school') - 0.3, dict(hands={L: (0.5, -0.25, 0.75)})), (W('school'), dict(hands={L: (0.33, -0.3, 0.82)})),
    (W('school') + 0.3, dict(hands={L: (0.5, -0.25, 0.75)})),
]), MOMP, 0.4)
kneel_t = W('kid') - 0.2; hand_t = W('treated') + 0.1; go_t = W('differently') + 0.1
kid_hand = to_local = None
def tl(pos, hd, world, offz=0.0, sc=1.0):
    d = (Vector(world) - Vector((pos[0], pos[1], (A.STAND + offz) * sc))) / sc
    return tuple(Matrix.Rotation(-hd, 3, 'Z') @ d)
meet = Vector(((HSTOP[0] + KIDP[0]) / 2, (HSTOP[1] + KIDP[1]) / 2, 0.62))
kid.add(0, go_t, keyed([
    (0.0, dict(hands={L: (0.3, -0.2, 0.3), R: (-0.3, -0.2, 0.3)}, head=(0.25, 0, 0.0), mouth='worried', brow=(0.6, 0.6))),   # fidgets with the straps   # eyes down
    (1.0, dict(head=(0.1, 0, 0.5))), (2.2, dict(head=(0.25, 0, -0.2))),                                                        # watches other kids
    (t_dad - t6 + 0.3, dict(head=(-0.1, 0, -0.4), mouth='o')),                                                                  # looks up at him
    (W('isn\'t') - t6, dict(head=(0.0, 0, -0.5), mouth='worried')),
    (W('treated') - t6 - 0.2, dict(head=(0.25, 0, -0.5))), (W('treated') - t6 + 0.05, dict(head=(-0.05, 0, -0.5))),                 # nods
    (hand_t - t6, dict(hands={R: tl(KIDP, 1.07, meet, sc=KS)}, mouth='smile', brow=(0.4, 0.4))),
]), KIDP, 1.07)
dad.add(t_dad + 0.1, go_t, keyed([
    (0.0, dict(mouth='smile', head=(0.1, 0, 0), brow=(0.4, 0.4))),
    (0.3, dict(torso=(0.35, 0, 0), head=(0.2, 0, 0))), (0.8, dict(torso=(0.0, 0, 0), head=(0.1, 0, 0))),           # returns the bow
    (kneel_t - t_dad, kneel_pose(mouth='smile', head=(0.0, 0, 0))),
    (W('isn\'t') - t_dad, dict(hands={R: tl(HSTOP, HDK, meet, -0.36)}, head=(0.05, 0, 0.1), brow=(0.6, 0.6))),       # offers an open hand
    (hand_t - t_dad + 0.2, dict(eyes=0.4)),
], sway=0.5), HSTOP, HDK)
# walk to the gate hand in hand
H0 = HSTOP; H1 = (0.25, 1.6); hw = heading(H0, H1); lv = leftv(hw)
K0 = tuple(Vector(H0) + lv * 0.62); K1 = tuple(Vector(H1) + lv * 0.62)
dad.walk(go_t, 25.0, [H1], speed=1.05, hands={L: (0.38, -0.05, -0.05)})
kid.walk(go_t, 25.0, [K0, K1], speed=1.05, hands={R: (-0.36, 0.0, 0.36)}, head=(-0.1, 0, -0.35))
# other families entering (parent + child hand in hand)
fam = []
OUT = ['#5b6b8a', '#7a5a3a', '#3a5a4a', '#8a3a4a']
for k, (p0, p1, p2, t0, sd) in enumerate((((-3.6, -1.25), (-0.45, -1.25), (-0.4, 5.5), t6 - 0.5, 1), ((3.4, -1.25), (0.55, -1.25), (0.5, 6.0), t6 + 0.6, -1),
                                           ((-4.2, -1.25), (-0.45, -1.25), (-0.4, 6.0), t6 + 2.6, 1))):
    pb = person(f'Parent{k}', ['#f4efe4', '#d8e4ec', '#f2e2b0'][k], OUT[k], ['crop', 'bun', 'crop'][k], '#1a1a1e', c)
    cb = person(f'Child{k}', ['#ffd23f', '#e8a0b4', '#3fa7d6'][k], ['#3fa7d6', '#7fd1b9', '#e8503a'][k], ['crop', 'bun', 'curly'][k], '#2a1a12', c)
    randoseru(cb, ['#2a2228', '#c8343a', '#3a5a8a'][k])
    h = heading(p0, p1); lv2 = leftv(h) * sd
    pa = Actor(pb, p0, h); ca = Actor(cb, tuple(Vector(p0) + lv2 * 0.62), h, scale=KS)
    pa.add(0, t0, keyed([(0, {})]), p0, h); ca.add(0, t0, keyed([(0, {})]), tuple(Vector(p0) + lv2 * 0.62), h)
    h2 = heading(p1, p2); lv3 = leftv(h2) * sd
    hand_p = {L: (0.38, -0.05, -0.05)} if sd > 0 else {R: (-0.38, -0.05, -0.05)}
    hand_c = {R: (-0.36, 0.0, 0.36)} if sd > 0 else {L: (0.36, 0.0, 0.36)}
    pa.walk(t0, 30, [p1, p2], speed=1.3, hands=hand_p, head=(0.05, 0, 0.3 * sd))
    ca.walk(t0, 30, [tuple(Vector(p1) + lv2 * 0.62), tuple(Vector(p2) + lv3 * 0.62)], speed=1.3, hands=hand_c, head=(-0.15, 0, -0.4 * sd))
    fam += [pa, ca]
for ac in [mom, kid, dad] + fam:
    ac.bake(FR)

# ---------------------------------------------------------------- camera: low medium track, child -> gate
cam = camera(lens=30, fstop=2.2)
ek = [(t6, V(-0.5, -5.60, 1.35)), (t_dad, V(-0.9, -5.00, 1.2)), (W('treated'), V(-0.95, -4.30, 1.0)), (go_t + 0.2, V(-1.0, -4.30, 1.05)), (21.2, V(-2.4, -4.40, 1.45))]
lk = [(t6, V(-1.3, -1.80, 1.1)), (t_dad, V(-1.0, -1.90, 1.0)), (W('treated'), V(-0.95, -1.90, 0.8)), (go_t + 0.2, V(-0.9, -1.70, 0.85)), (21.2, V(-0.2, 0.30, 1.1))]
bake_cam(cam, FR, ek, lk)
render(a, cam)
