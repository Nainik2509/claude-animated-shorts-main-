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
# ================================================================== v2: stylise + cast (bean2/anim2)
from c2 import *
stylise([c], mood='day', saturation=1.5, glow=2.6,
        practicals=[((-2.2, -0.6, 2.2), 90), ((2.0, 0.5, 2.6), 80), ((0.0, 3.0, 3.0), 120, (1.0, 0.6, 0.3))], key_dir=(0.6, -1.0, 0.8))
STY.pattern(bpy.data.materials['SC.brick'], 'stripes', ('#f4e8cc', '#ead7ae'), scale=0.3)   # cream school building
print('[mats]', [m.name for m in bpy.data.materials if m.name.startswith(('SC.', 'ST.'))][:40])
cc = core.collection('Cast2')
t6 = F(504)
mom = client2('MomS', cc)
kid = kid2('KidS', cc)
dadS = hero2('DadS', cc)
KIDP = (-1.35, -1.85); MOMP = (-2.15, -2.2); HSTOP = (-0.62, -1.95)
t_dad = W('dad', 1); go_t = W('differently') + 0.05
H1 = (0.0, 1.6); K1 = (-0.55, 1.6)
TM = tl(mom, *MOMP, 0.5)
TM.add(t6 - 0.5, t_dad - 0.4, A2.look_at((1.5, -1.25, 1.2), then=A2.idle(E('worried'))))
TM.add(t_dad - 0.4, W('kid') - 0.1, A2.talk(words_between(18.0, 19.3), t0=t_dad - 0.4, base_action=A2.idle({'smile': 0.4})))
TM.add(W('kid') - 0.1, W('school') - 0.3, A2.look_at((-1.0, -1.9, 0.9), then=A2.idle({'smile': 0.6})))
TM.add(W('school') - 0.3, 22.0, A2.wave(hand='L'))
TK = tl(kid, *KIDP, 0.2)
TK.add(t6 - 0.5, 18.0, A2.look_at((0.5, -1.25, 1.0), then=A2.idle(E('nervous'))))
TK.add(18.0, 18.6, A2.turn(to_heading=0.3))
TK.add(18.6, W('treated') - 0.1, A2.look_at((HSTOP[0], HSTOP[1], 1.45), then=A2.idle(E('curious'))))
TK.add(W('treated') - 0.1, go_t, A2.thumbs_up())
TK.add(go_t, 22.0, A2.walk_along([None, (-1.2, -1.2), K1], speed=1.15, mood=E('happy')))
TD = tl(dadS, 3.6, -2.4, -math.pi / 2)
TD.add(t6 - 0.5, t_dad - 2.7, A2.idle())
TD.add(t_dad - 2.7, t_dad + 0.05, A2.walk_along([None, (1.2, -2.3), HSTOP], speed=2.0))
TD.add(t_dad + 0.05, t_dad + 0.3, A2.turn(to_heading=-0.75))
TD.add(t_dad + 0.3, W('kid') + 0.1, A2.wave())
TD.add(W('kid') + 0.1, go_t, A2.hold(hand='L', at=dadS.rest['WL'] + Vector((-0.02, -0.26, 0.1))))
TD.add(go_t, 22.0, A2.walk_along([None, (-0.6, -1.2), H1], speed=1.15, mood={'smile': 0.8}))
TF = []
# background families cross the frame in profile (x direction) in front of the gate, never toward/away from camera
for k, (x0, x1, y, t0) in enumerate(((-4.6, 4.8, -0.55, t6 - 0.4), (-5.2, 4.8, 1.1, t6 + 1.6))):
    sd = 1 if x1 > x0 else -1
    pr = char(f'Parent{k}', 'parent', colors={'body': ['#5b7cff', '#4caf6a', '#8a3a9a'][k], 'skirt': '#2c3550', 'hair': '#1a1a1e'},
              hair=['bun', 'bob', 'crop'][k], coll=cc)
    kd = char(f'Child{k}', 'kid', colors={'body': ['#ffd23f', '#ff7a9a', '#3fa7d6'][k], 'hair': '#2a1a12', 'hat': ['#e8343a', '#2f6fd6', '#f2c14e'][k]},
              hair='crop', coll=cc)
    hd = sd * math.pi / 2
    T = tl(pr, x0, y, hd); T.add(t6 - 0.6, t0, A2.idle()); T.add(t0, 23.0, A2.walk_along([None, (x1, y)], speed=1.2, mood=E('content')))
    T2 = tl(kd, x0 + 0.25 * sd, y - 0.42, hd); T2.add(t6 - 0.6, t0, A2.idle())
    T2.add(t0, 23.0, A2.walk_along([None, (x1 + 0.25 * sd, y - 0.42)], speed=1.2, mood=E('happy')))
    TF += [T, T2]
group([TM, TK, TD] + TF, 505, 635)
bake_all()

cam = camera(lens=30, fstop=2.8)
ek, lk = orbit_keys([
    (t6, (-1.2, -1.9, 0.95), -100, 4.0, 0.5), (t_dad, (-1.0, -1.95, 0.85), -106, 3.3, 0.35), (W('treated'), (-1.0, -1.9, 0.8), -100, 2.6, 0.15),
    (go_t + 0.2, (-0.95, -1.7, 0.85), -90, 2.7, 0.25), (21.2, (-0.5, -0.4, 0.95), -98, 4.0, 0.45)])
bake_cam(cam, FR, ek, lk, shake=0.004)
qa_and_render(a, cam, contacts=[(r'\.(hand|mitt)', r'.', 0.03)], skip=lambda o: o.name.startswith('SC.petal'))
