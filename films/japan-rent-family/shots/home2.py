"""HOME v2 (bean2/anim2 cast, stylised palette). HOME: a Japanese family home (genkan doorway, dining table, tatami corner, shoji, noren, paper lantern).
Film frames 0-94 (L1 doorway greeting) and 634-1321 (L7-L13: the real reason, the hug, chosen family).
  Blender -b -P films/japan-rent-family/shots/home.py -- --stills 20,60,700 --tag t1
  Blender -b -P films/japan-rent-family/shots/home.py -- --preset preview --anim --start 1 --end 95 --out frames/s01
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

a = args()
setup(a, saturation=1.1, bloom=0.32)
FR = a.frames
c = core.collection('Home')

# ================================================================== world + light
core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.35, background_strength=1.0)
EVE = W('Sometimes') - 0.1                      # L12: later that evening (hard cut)
sun = core.sun('Sun', rot_deg=(0, 58, 12), energy=4.2, color=(1.0, 0.86, 0.66), angle_deg=2.5)
fill = core.area('Fill', (0.6, -2.5, 2.7), (70, 0, 0), energy=260, color=(1.0, 0.9, 0.8), size=4.0)
core.compositor(bloom=0.35, bloom_size=0.6, threshold=1.0, vignette=0.26, saturation=1.1,
                mist_fog=dict(color=(1.0, 0.85, 0.7), strength=0.18, start=3, depth=12))
rim = core.area('ShojiGlow', (-4.0, 2.6, 1.6), (0, -90, 0), energy=120, color=(1.0, 0.85, 0.65), size=3.0)


def eve(t): return 1.0 if t >= EVE else 0.0


for f in FR:
    e = eve((f - 1) / FPS)
    sun.data.energy = 4.2 * (1 - e); sun.data.keyframe_insert('energy', frame=f)
    fill.data.energy = 260 * (1 - e) + 90 * e; fill.data.color = (1.0, 0.9 - 0.15 * e, 0.8 - 0.3 * e)
    fill.data.keyframe_insert('energy', frame=f); fill.data.keyframe_insert('color', frame=f)

# ================================================================== room shell
WALL = M.textured('H.wall', LIB.texture_dir('painted_plaster_wall'), 0.4, tint='#efe0c6', tint_amount=0.75, normal_strength=0.3)
FLOOR = M.textured('H.floor', LIB.texture_dir('Planks037B'), 0.55, tint='#c4925f', tint_amount=0.35)
WOOD = mat('H.wood', '#6e4528', rough=0.45, coat=0.2)          # dark posts/beams (Japanese timber frame)
LWOOD = mat('H.lwood', '#c89a68', rough=0.5)
TILE = P.tiles('H.tile', '#5a5a60', '#4a4a52', 0.3, grout='#2a2a2e', rough=0.4)
TATAMI = cloth('H.tatami', '#cdbf7a', rough=0.8)
TBORDER = cloth('H.tborder', '#2a3a2a', rough=0.7)
X0, X1, YB, H = -4.6, 4.6, 6.0, 3.0
mb = P.MeshBuilder('H.shell')
mb.box((X1 - X0, YB + 5, 0.1), (0, (YB - 5) / 2, -0.05), FLOOR)
mb.box((X1 - X0, YB + 5, 0.08), (0, (YB - 5) / 2, H + 0.04), mat('H.ceil', '#d9b88c', rough=0.6))
for k in range(9):  # ceiling battens
    mb.box((0.06, YB + 5, 0.05), (X0 + 0.5 + k * 1.05, (YB - 5) / 2, H - 0.02), WOOD)
# back wall with door (x 2.35..3.45) and kitchen pass (x -1.5..0.1)
DOOR = (2.35, 3.45); PASS = (-1.5, 0.1)
for xa, xb in ((X0, PASS[0]), (PASS[1], DOOR[0]), (DOOR[1], X1)):
    mb.box((xb - xa, 0.2, H), ((xa + xb) / 2, YB + 0.1, H / 2), WALL)
mb.box((PASS[1] - PASS[0], 0.2, H - 2.25), ((PASS[0] + PASS[1]) / 2, YB + 0.1, (H + 2.25) / 2), WALL)
mb.box((DOOR[1] - DOOR[0], 0.2, H - 2.4), ((DOOR[0] + DOOR[1]) / 2, YB + 0.1, (H + 2.4) / 2), WALL)
# left wall (shoji wall) and right wall with a window (y 1.4..3.6, z 0.9..2.4)
mb.box((0.2, YB + 5, H), (X0 - 0.1, (YB - 5) / 2, H / 2), WALL)
WY = (1.4, 3.6); WZ = (0.9, 2.4)
mb.box((0.2, WY[0] + 5, H), (X1 + 0.1, (WY[0] - 5) / 2, H / 2), WALL)
mb.box((0.2, YB - WY[1], H), (X1 + 0.1, (YB + WY[1]) / 2, H / 2), WALL)
mb.box((0.2, WY[1] - WY[0], WZ[0]), (X1 + 0.1, (WY[0] + WY[1]) / 2, WZ[0] / 2), WALL)
mb.box((0.2, WY[1] - WY[0], H - WZ[1]), (X1 + 0.1, (WY[0] + WY[1]) / 2, (H + WZ[1]) / 2), WALL)
for y in (WY[0], (WY[0] + WY[1]) / 2, WY[1]): mb.box((0.12, 0.06, WZ[1] - WZ[0]), (X1 - 0.02, y, (WZ[0] + WZ[1]) / 2), LWOOD)
for z in WZ: mb.box((0.16, WY[1] - WY[0] + 0.1, 0.07), (X1 - 0.02, (WY[0] + WY[1]) / 2, z), LWOOD)
# timber frame: posts, nageshi beam, skirting
for x in (X0 + 0.08, PASS[0] - 0.06, PASS[1] + 0.06, DOOR[0] - 0.07, DOOR[1] + 0.07, X1 - 0.08):
    mb.box((0.14, 0.14, H), (x, YB - 0.05, H / 2), WOOD)
mb.box((X1 - X0, 0.12, 0.14), (0, YB - 0.04, 2.42), WOOD)
for sx in (X0 + 0.04, X1 - 0.04): mb.box((0.1, YB + 5, 0.14), (sx, (YB - 5) / 2, 2.42), WOOD)
mb.box((X1 - X0, 0.04, 0.1), (0, YB - 0.02, 0.05), WOOD)
# genkan: lower stone-tile entry + raised wooden step edge (agarikamachi)
mb.box((DOOR[1] - DOOR[0] + 0.9, 1.15, 0.03), ((DOOR[0] + DOOR[1]) / 2 + 0.3, YB - 0.57, 0.015), TILE)
mb.box((DOOR[1] - DOOR[0] + 0.9, 0.14, 0.09), ((DOOR[0] + DOOR[1]) / 2 + 0.3, YB - 1.16, 0.045), WOOD)
# tatami corner (left back), flush mats with dark borders + tokonoma alcove
for i in range(2):
    for j in range(2):
        cx, cy = -3.75 + i * 1.0, 3.2 + j * 1.9
        mb.box((0.96, 1.86, 0.03), (cx, cy, 0.015), TATAMI)
        mb.box((0.96, 0.05, 0.035), (cx, cy - 0.93, 0.017), TBORDER); mb.box((0.96, 0.05, 0.035), (cx, cy + 0.93, 0.017), TBORDER)
mb.box((1.5, 0.45, 0.16), (-3.6, YB - 0.24, 0.08), LWOOD)        # tokonoma dais
mb.build(None, c, bevel=0.012)

# kitchen beyond the pass: counter + cabinets + fridge
KC = core.collection('HomeKitchen')
P.box('H.kfloor', (3.0, 2.0, 0.1), (-0.7, YB + 1.1, -0.04), P.tiles('H.ktile', '#e8e2d6', '#d6cfc2', 0.3), coll=c)
P.box('H.kwall', (3.2, 0.2, H), (-0.7, YB + 2.0, H / 2), mat('H.kwallm', '#e6efe9', rough=0.5), coll=c)
for k in range(3):
    LIB.import_model('furn.kitchenCabinet' if k != 1 else 'furn.kitchenSink', (-1.8 + k * 0.95, YB + 1.75, 0), (0, 0, math.pi), 2.2, c)
    LIB.import_model('furn.kitchenCabinetUpper', (-1.8 + k * 0.95, YB + 1.85, 1.65), (0, 0, math.pi), 2.2, c)
LIB.import_model('furn.kitchenFridge', (0.75, YB + 1.6, 0), (0, 0, math.pi), 2.2, c)
P.box('H.klight', (1.8, 0.4, 0.04), (-0.8, YB + 1.3, 2.9), emis('H.klightm', '#fff4e0', 3.0), coll=c)
# noren curtain in the kitchen pass (three indigo panels with a white circle print), gently swaying
NOREN = []
nm = M.cloth('H.noren', '#24325e', pattern='#f4efe4', scale=3.0)
for k in range(3):
    o = P.box(f'H.noren{k}', (0.5, 0.012, 0.85), (PASS[0] + 0.27 + k * 0.53, YB + 0.02, 2.25 - 0.43), nm, coll=c, bevel=0.004)
    NOREN.append(o)
P.cylinder('H.norenrod', 0.02, PASS[1] - PASS[0], ((PASS[0] + PASS[1]) / 2, YB + 0.02, 2.27), WOOD, coll=c, rot=(0, math.pi / 2, 0))
for k, o in enumerate(NOREN):
    key_tf(o, FR, lambda t, o=o, k=k: (o.location, (0, 0.0, 0), None) if False else (o.location, (0.06 * math.sin(t * 1.3 + k), 0, 0)))

# front door (hinged, open toward the corridor) + outside: corridor railing, sky, potted plant
door = bpy.data.objects.new('H.door', None); core.link(door, c); door.location = (DOOR[1], YB + 0.12, 0)
P.box('H.doorleaf', (1.1, 0.06, 2.35), (-0.55, 0, 1.175), mat('H.doorm', '#8a5a36', rough=0.45, coat=0.2), door, c, bevel=0.01)
P.box('H.doorglass', (0.2, 0.07, 1.2), (-0.8, 0, 1.35), emis('H.frost', '#fff3df', 1.5, base='#e8e2d6'), door, c)
P.cylinder('H.knob', 0.035, 0.12, (-0.95, -0.05, 1.05), mat('Brass', '#d8a84a', rough=0.25, metal=1.0), door, c, rot=(math.pi / 2, 0, 0))
key_tf(door, FR, lambda t: (door.location, (0, 0, math.radians(-100) * (1 - core.smoothstep(3.6, 4.4, t)) if t < 30 else
                                              math.radians(-100) * core.smoothstep(EVE - 0.3, EVE + 0.1, t) * (1 - core.smoothstep(43.0, 43.6, t)))))
P.box('H.corr', (5, 3, 0.1), (DOOR[0] + 0.5, YB + 1.6, -0.05), mat('H.corrm', '#b8b0a4', rough=0.7), coll=c)
P.box('H.rail', (5, 0.08, 1.1), (DOOR[0] + 0.5, YB + 2.6, 0.55), mat('H.railm', '#e8e4dc', rough=0.4), coll=c)
SKY = emis('H.sky', '#cfe6ff', 2.2, base='#cfe6ff')
P.box('H.outsky', (8, 0.1, 6), (DOOR[0] + 0.5, YB + 4.0, 2.0), SKY, coll=c)
P.box('H.winsky', (0.1, 4.0, 3.0), (X1 + 1.5, (WY[0] + WY[1]) / 2, 1.6), SKY, coll=c)
for f in FR:
    e = eve((f - 1) / FPS); n = SKY.node_tree.nodes['Principled BSDF']
    n.inputs['Emission Color'].default_value = M.hexc('#cfe6ff') if not e else M.hexc('#ff9a6a')
    n.inputs['Emission Strength'].default_value = 2.2 if not e else 1.3
    n.inputs['Emission Color'].keyframe_insert('default_value', frame=f); n.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
LIB.import_model('ph.potted_plant_04', (DOOR[0] - 0.6, YB + 1.0, 0), (0, 0, 0), 4.0, c)

# genkan furniture: getabako shoe cabinet with flowers + photo, shoes on tiles, slippers on the step, calendar
mbg = P.MeshBuilder('H.geta')
mbg.box((0.5, 1.1, 1.05), (X1 - 0.3, YB - 0.62, 0.525), LWOOD)
for k in range(2): mbg.box((0.02, 0.5, 0.9), (X1 - 0.56, YB - 0.9 + k * 0.55, 0.52), WOOD)
mbg.build(None, c, bevel=0.015)
P.cylinder('H.vase', 0.08, 0.3, (X1 - 0.3, YB - 0.4, 1.2), mat('H.vasem', '#2f4a7a', rough=0.2, coat=0.8), coll=c)
for k in range(5):
    P.tube(f'H.branch{k}', [(X1 - 0.3, YB - 0.4, 1.3), (X1 - 0.3 + 0.15 * math.cos(k * 1.3), YB - 0.4 + 0.15 * math.sin(k * 1.3), 1.6 + 0.08 * k)],
           0.012, WOOD, coll=c)
    CA._sph(f'H.bloom{k}', 0.06, None, c, loc=(X1 - 0.3 + 0.15 * math.cos(k * 1.3), YB - 0.4 + 0.15 * math.sin(k * 1.3), 1.6 + 0.08 * k),
            mat=mat('Blossom1', '#f7b8cc', rough=0.7))
SHOE = [mat('H.shoe1', '#2a2228', rough=0.4, coat=0.5), mat('H.shoe2', '#e8e2d6', rough=0.6), mat('H.shoe3', '#c0582f', rough=0.5)]
for k, (x, y) in enumerate(((2.55, 5.55), (3.0, 5.7), (3.5, 5.5))):
    for s in (-1, 1):
        o = CA._sph(f'H.shoe{k}{s}', 0.07, None, c, loc=(x + s * 0.09, y, 0.05), scale=(0.8, 1.6, 0.6), mat=SHOE[k], seg=16)
for k, x in enumerate((2.45, 2.85, 3.25)):
    for s in (-1, 1):
        P.box(f'H.slip{k}{s}', (0.12, 0.26, 0.04), (x + s * 0.08, YB - 1.35, 0.03), cloth('H.slipm' + str(k % 2), ['#e8a0a8', '#9ac0d8'][k % 2]), coll=c, bevel=0.02)
cal = bpy.data.objects.new('H.cal', None); core.link(cal, c); cal.location = (1.65, YB - 0.01, 1.75)
P.box('H.calp', (0.42, 0.01, 0.56), (0, 0, 0), mat('H.calpm', '#fbf8f0', rough=0.8), cal, c)
P.box('H.calt', (0.42, 0.012, 0.16), (0, -0.002, 0.2), mat('H.caltm', '#c8343a', rough=0.6), cal, c)
label('H.calx', 'NOV', 0.08, '#fbf8f0', (0, -0.01, 0.2), parent=cal, coll=c)
for i in range(5):
    for j in range(4):
        P.box(f'H.cald{i}{j}', (0.05, 0.012, 0.04), (-0.15 + i * 0.075, -0.004, 0.06 - j * 0.075),
              mat('H.cald' + ('r' if (i, j) == (3, 2) else ''), '#c8343a' if (i, j) == (3, 2) else '#8a8a92', rough=0.6), cal, c)

# left wall shoji + tokonoma scroll and ikebana
for k in range(4):
    shoji(f'H.shoji{k}', (X0 + 0.02, 0.6 + k * 0.95, 0), (0.95, 2.35), c, rot=-math.pi / 2, lit=0.9)
scroll = bpy.data.objects.new('H.scroll', None); core.link(scroll, c); scroll.location = (-3.6, YB - 0.03, 1.55)
P.box('H.scrollp', (0.55, 0.01, 1.2), (0, 0, 0), mat('H.scrollpm', '#f4ecd8', rough=0.8), scroll, c)
P.box('H.scrollb', (0.62, 0.012, 1.35), (0, 0.004, 0), mat('H.scrollbm', '#3a5a4a', rough=0.7), scroll, c)
for z in (-0.68, 0.68): P.cylinder(f'H.scrollr{z}', 0.02, 0.7, (0, -0.01, z), WOOD, scroll, c, rot=(0, math.pi / 2, 0))
# enso (ink circle) as an open torus curve
pts = [(0.2 * math.cos(u), -0.012, 0.15 + 0.2 * math.sin(u)) for u in [0.3 + i * 0.27 for i in range(22)]]
P.tube('H.enso', pts, 0.018, mat('Ink2', '#1a1a1e', rough=0.8), scroll, c)
P.cylinder('H.ikepot', 0.12, 0.12, (-3.2, YB - 0.25, 0.22), mat('H.ikem', '#3a3a40', rough=0.3, coat=0.6), coll=c)
for k in range(3):
    P.tube(f'H.ike{k}', [(-3.2, YB - 0.25, 0.25), (-3.2 + 0.2 * (k - 1), YB - 0.3, 0.7 + 0.15 * k)], 0.012, WOOD, coll=c)
    CA._sph(f'H.ikeb{k}', 0.07, None, c, loc=(-3.2 + 0.2 * (k - 1), YB - 0.3, 0.72 + 0.15 * k), mat=mat('Camellia', '#d23c4c', rough=0.5))
# chabudai low table + zabuton cushions on the tatami
mbc = P.MeshBuilder('H.chab')
mbc.cyl(0.55, 0.05, (-3.3, 3.6, 0.36), LWOOD, 32); mbc.cyl(0.08, 0.32, (-3.3, 3.6, 0.17), WOOD, 12)
mbc.build(None, c, bevel=0.01)
for k, (x, y) in enumerate(((-3.3, 2.8), (-2.6, 3.7), (-3.9, 4.3))):
    P.box(f'H.zab{k}', (0.55, 0.55, 0.08), (x, y, 0.07), cloth('H.zabm', '#b23a48'), coll=c, bevel=0.035)
# shelf with books, radio, plant by the right wall
LIB.import_model('furn.bookcaseOpenLow', (X1 - 0.35, 0.6, 0), (0, 0, -math.pi / 2), 2.2, c)
LIB.import_model('furn.books', (X1 - 0.35, 0.4, 0.9), (0, 0, -math.pi / 2), 2.0, c)
LIB.import_model('furn.radio', (X1 - 0.35, 0.95, 0.9), (0, 0, -math.pi / 2), 1.6, c)
LIB.import_model('furn.pottedPlant', (X1 - 0.5, 4.1, 0), (0, 0, 0), 2.4, c)
LIB.import_model('ph.wall_clock', (-1.0, YB - 0.02, 2.75), (math.pi / 2, 0, 0), 1.0, c)

# paper lanterns over the table + tatami
lanA, lightA = lantern('H.lantern', (0.6, 3.1, 2.55), c, r=0.22, strength=3.0, light=70)
lanB, lightB = lantern('H.lanternB', (-3.3, 3.6, 2.25), c, r=0.24, strength=3.0, light=35)
for f in FR:
    e = eve((f - 1) / FPS)
    lightA.data.energy = 70 + 150 * e; lightA.data.keyframe_insert('energy', frame=f)
    lightB.data.energy = 35 + 60 * e; lightB.data.keyframe_insert('energy', frame=f)

# dining table + three chairs (separate objects so they can move)
TBL = Vector((0.6, 2.8)); TH = 0.5      # v2: r6 beans are shorter (seat top 0.31)
mbt = P.MeshBuilder('H.table')
mbt.box((2.0, 1.05, 0.07), (TBL.x, TBL.y, TH - 0.035), mat('H.tabletop', '#9a6a40', rough=0.3, coat=0.4))
for sx in (-1, 1):
    for sy in (-1, 1): mbt.box((0.08, 0.08, TH - 0.07), (TBL.x + sx * 0.9, TBL.y + sy * 0.42, (TH - 0.07) / 2), WOOD)
mbt.box((1.85, 0.04, 0.1), (TBL.x, TBL.y - 0.45, TH - 0.12), WOOD)
mbt.build(None, c, bevel=0.012)
P.box('H.runner', (0.5, 1.05, 0.006), (TBL.x, TBL.y, TH + 0.003), cloth('H.runnerm', '#3a5a8a', pattern='#f4efe4', scale=8), coll=c)
SEAT = 0.27
SEAT_TOP = SEAT + 0.04
CHY = 3.92        # chair centre y (clear of the table edge); sitters' pelvis sits 0.14 forward of it


def chair(name, loc, rot):
    g = bpy.data.objects.new(name, None); core.link(g, c); g.location = (loc[0], loc[1], 0); g.rotation_euler = (0, 0, rot)
    m2 = P.MeshBuilder(name + '.m')
    m2.box((0.5, 0.5, 0.05), (0, 0, SEAT - 0.025), LWOOD); m2.box((0.46, 0.46, 0.05), (0, 0, SEAT + 0.015), cloth('H.cush', '#e8c04a'))
    for sx in (-1, 1):
        for sy in (-1, 1): m2.box((0.05, 0.05, SEAT - 0.05), (sx * 0.21, sy * 0.21, (SEAT - 0.05) / 2), WOOD)
        m2.box((0.05, 0.05, 0.55), (sx * 0.21, 0.23, SEAT + 0.27), WOOD)
    m2.box((0.48, 0.04, 0.16), (0, 0.23, SEAT + 0.45), WOOD)
    m2.build(g, c, bevel=0.01)
    return g


CH_MOM = chair('H.chairMom', (0.1, CHY), 0)
CH_EMPTY = chair('H.chairEmpty', (1.3, CHY), 0)
CH_END = chair('H.chairEnd', (2.0, 2.2), math.radians(-60))
# the empty chair: pulled alongside hers on L8, tucked at L12 then pulled out by the child
T_PULL0, T_PULL1 = W('pressure') + 0.2, W('pressure') + 0.9
def chair_fn(t):
    if t < EVE:
        x = core.lerp(1.3, 0.95, core.smoothstep(T_PULL0, T_PULL1, t)); y = CHY
    else:
        x = 0.95; y = core.lerp(CHY - 0.25, CHY, core.smoothstep(W('shows') - 0.35, W('shows') + 0.05, t))
    return ((x, y, 0), None)
key_tf(CH_EMPTY, FR, chair_fn)

# table props: tea, timer, envelope, tag, photo frame, invitation, lunchbox
TOP = TH + 0.006
cupM = mat('Yunomi', '#e8e0cc', rough=0.3, coat=0.5)


def yunomi(name, loc):
    g = bpy.data.objects.new(name, None); core.link(g, c); g.location = loc
    o = P.cylinder(name + '.c', 0.055, 0.12, (0, 0, 0.06), cupM, g, c, seg=24); B.outline(o, 0.006)
    P.cylinder(name + '.band', 0.057, 0.02, (0, 0, 0.09), mat('YunomiBand', '#2f4a7a', rough=0.4), g, c, seg=24)
    P.cylinder(name + '.tea', 0.05, 0.004, (0, 0, 0.112), mat('Tea', '#8a9a3a', rough=0.05), g, c, seg=24)
    return g


CUP1 = yunomi('H.cup1', (0.05, 3.22, TOP))
CUP2 = yunomi('H.cup2', (1.2, 3.22, TOP))       # the untouched second cup
pot = bpy.data.objects.new('H.pot', None); core.link(pot, c); pot.location = (1.0, 2.98, TOP)
o = CA._sph('H.potb', 0.11, pot, c, loc=(0, 0, 0.1), scale=(1, 1, 0.85), mat=mat('H.potm', '#3a4a3a', rough=0.25, coat=0.8)); B.outline(o, 0.006)
P.cylinder('H.potspout', 0.02, 0.12, (-0.12, 0, 0.12), mat('H.potm', '#3a4a3a'), pot, c, rot=(0, math.radians(-60), 0))
P.cylinder('H.pothandle', 0.022, 0.2, (0.08, -0.12, 0.12), WOOD, pot, c, rot=(math.radians(70), 0, math.radians(30)))
P.cylinder('H.senbei', 0.13, 0.05, (0.3, 2.65, TOP + 0.025), mat('H.bowl', '#c8343a', rough=0.3, coat=0.7), coll=c)
for k in range(4):
    P.cylinder(f'H.cracker{k}', 0.045, 0.012, (0.27 + 0.05 * (k % 2), 2.63 + 0.04 * (k // 2), TOP + 0.06 + 0.01 * k), mat('H.crk', '#d8a05a', rough=0.7), coll=c, rot=(0.3, 0.2 * k, 0))

# timer: counts, then SESSION ENDED from f900 (rings: small wobble)
timer = bpy.data.objects.new('H.timer', None); core.link(timer, c); timer.location = (1.25, 2.62, TOP); timer.rotation_euler = (0, 0, 0.35); timer.scale = (0.75, 0.75, 0.75)
P.box('H.timerb', (0.36, 0.1, 0.16), (0, 0, 0.08), mat('H.timerm', '#f4efe6', rough=0.3, coat=0.5), timer, c, bevel=0.02)
P.box('H.timers', (0.32, 0.01, 0.1), (0, -0.05, 0.085), mat('H.timersm', '#1d2a2a', rough=0.2), timer, c)
T_END = F(872)          # SESSION ENDED rings on 'the strangest part'
t_count = label('H.tcount', '00:01', 0.06, '#7cf0c8', (0, -0.058, 0.085), parent=timer, coll=c, font=FUTURA, emit=3.0)
t_ended = label('H.tended', 'SESSION\nENDED', 0.036, '#ff6a5a', (0, -0.058, 0.085), parent=timer, coll=c, emit=4.0)
key_vis(t_count, FR, lambda t: F(633) < t < T_END); key_vis(t_ended, FR, lambda t: t >= T_END)
key_tf(timer, FR, lambda t: ((1.25, 2.62, TOP) if F(600) < t < F(1042) else (0, 0, -50), (0, 0, 0.35 + 0.05 * math.sin(t * 40) * (1 - core.smoothstep(T_END, T_END + 0.6, t)) * (t > T_END))))

# family photo frame (FAMILY on the base): old photo (mom + child), new snapshot (three) slides in on L11
def photo(name, figs, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.p', (0.26, 0.006, 0.19), (0, 0, 0), mat('Photo' + str(len(figs)), '#bfe0f0' if len(figs) == 3 else '#f2d8b0', rough=0.3), g, coll)
    P.box(name + '.gr', (0.26, 0.007, 0.06), (0, -0.001, -0.065), mat('PhotoGr', '#7aa86a', rough=0.5), g, coll)
    for k, (x, sc, col) in enumerate(figs):
        CA._sph(f'{name}.b{k}', 0.026 * sc, g, coll, loc=(x, -0.005, -0.06 + 0.02 * sc), scale=(0.9, 0.2, 1.35), mat=mat('PhotoB' + col, col, rough=0.5), seg=16)
        CA._sph(f'{name}.h{k}', 0.024 * sc, g, coll, loc=(x, -0.006, -0.06 + 0.075 * sc), scale=(1, 0.2, 1), mat=mat('PhotoHead', '#fbfaf6', rough=0.5), seg=16)
        CA._sph(f'{name}.hr{k}', 0.025 * sc, g, coll, loc=(x, -0.0062, -0.06 + 0.085 * sc), scale=(1, 0.2, 0.55), mat=mat('PhotoHair', '#2a1c14', rough=0.5), seg=16)
    return g


frameG = bpy.data.objects.new('H.frame', None); core.link(frameG, c)
P.box('H.framef', (0.34, 0.03, 0.27), (0, 0, 0.17), mat('H.framem', '#3a2a22', rough=0.35, coat=0.5), frameG, c, bevel=0.01)
P.box('H.frameb', (0.38, 0.12, 0.05), (0, 0.02, 0.025), mat('H.framebase', '#f4ecd8', rough=0.4), frameG, c, bevel=0.01)
label('H.familyL', 'FAMILY', 0.032, '#3a2a22', (0, -0.042, 0.025), parent=frameG, coll=c)
oldp = photo('H.photoOld', [(-0.05, 1.0, '#c0582f'), (0.05, 0.7, '#7fd1b9')], c); oldp.parent = frameG; oldp.location = (0, -0.018, 0.17)
newp = photo('H.photoNew', [(-0.08, 1.0, '#c0582f'), (0.0, 0.7, '#7fd1b9'), (0.08, 1.05, '#1f9e94')], c)
FRAME_POS = Vector((0.36, 3.12, TOP)); frameG.location = FRAME_POS; frameG.rotation_euler = (0, 0, 0.15)
T_SLIDE0, T_SLIDE1 = W('Japan', 1) - 0.4, W('family', 1) - 0.1
def newp_fn(t):
    u = core.smoothstep(T_SLIDE0, T_SLIDE1, t)
    base = FRAME_POS + Vector((0, -0.024, 0.17))
    start = base + Vector((-0.2, -0.05, 0.3))
    mid = base + Vector((0, -0.02, 0.24))
    p = start.lerp(mid, min(1, u * 1.6)) if u < 0.62 else mid.lerp(base, (u - 0.62) / 0.38)
    return (p, (0, 0, 0.15 + 0.4 * (1 - u)))
key_tf(newp, FR, newp_fn)
key_vis(newp, FR, lambda t: t >= T_SLIDE0 - 0.2 and t < EVE + 50)
key_tf(frameG, FR, lambda t: (FRAME_POS, (0, 0, 0.15 + 0.12 * (1 - core.smoothstep(W('who', 1) - 0.4, W('who', 1) + 0.3, t)) * (t > T_SLIDE1))))

# ================================================================== v2: stylise + cast (bean2/anim2)
from c2 import *
# the empty chair stays put (the hero sits in it); a static copy of every prop the old rig held
for f in FR:
    CH_EMPTY.location = (0.95, CHY, 0); CH_EMPTY.keyframe_insert('location', frame=f)
stylise([c], mood='dusk', saturation=1.45, glow=2.4,
        practicals=[((0.6, 3.1, 2.3), 90), ((2.9, 5.6, 2.2), 60), ((-3.3, 3.6, 2.0), 50), ((4.2, 2.5, 1.8), 70, (1.0, 0.6, 0.3))],
        key_dir=(0.7, -1.0, 0.7))
STY.pattern(bpy.data.materials['H.floor'], 'checker', ('#7a3a2a', '#e9c68a'), scale=0.6) if 'H.floor' in bpy.data.materials else None
cc = core.collection('Cast2')
for o in [o for o in bpy.data.objects if o.name.startswith(('H.shoe', 'H.chairEnd'))]: bpy.data.objects.remove(o, do_unlink=True)
if 'H.wall' in bpy.data.materials: STY.pattern(bpy.data.materials['H.wall'], 'stripes', ('#f1dfa6', '#9cc08c'), scale=0.22)   # warm cream/green wallpaper
pot.location = (1.5, 2.72, TOP)
for o in bpy.data.objects:   # clear the photo-frame inserts (rice crackers) and the lineup floor (low table, cushions, ikebana)
    if o.name.startswith(('H.senbei', 'H.cracker')): o.location.x -= 0.6
for o in [o for o in bpy.data.objects if o.name.startswith(('H.chab', 'H.zab', 'H.ike', 'H.familyL', 'H.calx'))]: bpy.data.objects.remove(o, do_unlink=True)
F2B = lambda film: film + 1          # film frame -> blender frame
tS = lambda w, n=0: W(w, n)
# ---------------- L1 doorway (film 0-94): dad walks in, greets grandpa (wave, thumbs-up), mom actor arrives
dad1 = hero2('Dad1', cc)
gpa = char('Gramps', 'dad', props=(), glasses=False, colors={'body': '#6a4a8a', 'hair': '#9a9a9a'}, hair='sidepart', coll=cc)
momA = char('MomActor', 'mom', colors={'body': '#7a3b8e', 'skirt': '#3f6fb0', 'hair': '#2a1a12'}, hair='bun', coll=cc)
HP1 = (2.62, 5.05); GP = (2.05, 4.42)
hd_g = math.atan2(HP1[0] - GP[0], -(HP1[1] - GP[1])); hd_d = hd_g + math.pi
T1 = tl(dad1, 2.75, 5.75, hd_d, ground=0.03)
T1.add(0.0, 0.75, A2.walk_along([None, HP1], speed=1.6))
T1.add(0.75, 1.0, A2.turn(to_heading=-0.4))
T1.add(1.0, 1.75, A2.wave())
T1.add(1.75, 2.45, A2.thumbs_up())
T1.add(2.45, 3.3, A2.point(world=(3.05, 5.3, 1.1)))
TG = tl(gpa, GP[0], GP[1], 0.6)   # 3/4 to the lens while greeting
TG.add(0.0, 1.0, A2.idle(E('happy')))
TG.add(1.0, 1.9, A2.clap(times=2))
TG.add(1.9, 3.3, A2.idle(E('happy')))
TM = tl(momA, 2.95, 6.5, math.pi, ground=0.03)
TM.add(0.0, 1.6, A2.idle())
TM.add(1.6, 2.6, A2.walk_along([None, (3.05, 5.3)], speed=1.5))
TM.add(2.6, 3.3, A2.wave(hand='R'))
group([T1, TG, TM], 1, 96)
# ---------------- L7-L10 (film 634-1041)
t7 = F(634)
dadA = hero2('DadA', cc)
cliA = client2('ClientA', cc)
kidA = kid2('KidA', cc)
SEAT_M = (0.1, CHY - 0.06); SEAT_E = (0.95, CHY - 0.06)
STAND_E = (0.95, 3.58)
cl_pos = (0.1, 3.58)
def side_hug(ch, hand, sx, mood):
    """Side-by-side hug, both facing the lens: the hand wraps behind the partner's far shoulder blade, head leans in."""
    at = Vector((sx * 0.5, 0.1, ch.dims['ztop'] - 0.14))
    h = A2.hold(hand=hand, at=at)
    def f(t, d, ctx):
        p = h(t, d, ctx); g = A2.snap(t, ant=0.08, act=0.16, settle=0.3)
        p['head_rot'] = (p['head_rot'][0], p['head_rot'][1] + 0.25 * sx * A2.clamp01(g), p['head_rot'][2] - 0.18 * sx * A2.clamp01(g))
        p['face'] = dict(p['face'], **mood); return p
    return f
TA = tl(dadA, 1.85, 3.3, -1.84)
TA.add(t7, 22.25, A2.talk(words_between(21.0, 22.3), t0=t7, base_action=A2.wave(hand='L')))
TA.add(22.25, 23.3, A2.look_at((1.2, 3.22, 0.75), then=A2.idle(E('curious'))))
TA.add(23.3, 24.6, A2.point(world=(1.2, 3.22, TOP + 0.1)))
TA.add(24.6, 25.4, A2.shrug())
TA.add(25.4, 26.95, A2.walk_along([None, (1.85, 3.58), STAND_E], speed=1.4, mood={'smile': 0.1}))
TA.add(26.95, 27.6, A2.sit(SEAT_E, SEAT_TOP, facing=0.0))
TA.add(27.6, 29.15, A2.seated(SEAT_E, SEAT_TOP, facing=0.0, then=A2.look_at((0.1, 3.84, 1.05))))
TA.add(29.15, 30.9, A2.walk_along([None, STAND_E, (1.85, 3.72), (2.32, 4.22)], speed=1.5, mood=E('bored')))
TA.add(30.9, 31.25, A2.idle({'frown': 0.2}))
TA.add(31.25, 31.6, A2.turn(to_heading=-0.3))
TA.add(31.6, 32.05, A2.idle(E('surprised')))
TA.add(32.05, 32.4, A2.look_at((1.86, 4.22, 1.2), then=A2.idle(E('surprised'))))
TA.add(32.4, 34.75, side_hug(dadA, 'R', -1, E('happy')))
TC = tl(cliA, SEAT_M[0], SEAT_M[1], 0.0)
TC.add(t7, 23.3, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.look_at((1.85, 3.3, 1.35))))
TC.add(23.3, 25.4, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.idle(E('worried'))))
TC.add(25.4, 25.95, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.facepalm()))
TC.add(25.95, 26.9, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.look_at((0.95, 3.9, 0.7), then=A2.idle(E('tired')))))
TC.add(26.9, 28.3, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.shrug()))
TC.add(28.3, 30.4, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.look_at((0.95, 3.84, 1.05), then=A2.idle({'smile': 0.4}))))
TC.add(30.4, 31.65, A2.walk_along([None, cl_pos, (1.6, 3.6), (1.86, 4.22)], speed=2.3, mood={'brow_sad': 0.5}))
TC.add(31.65, 32.05, A2.turn(to_heading=0.3, dur=0.3))
TC.add(32.05, 34.75, side_hug(cliA, 'L', 1, E('happy')))
TK = tl(kidA, -0.7, 5.6, -math.pi / 2)
TK.add(t7, 32.3, A2.idle())
TK.add(32.3, 33.45, A2.run_along([None, (0.2, 4.75), (1.45, 4.75)], speed=2.6))
TK.add(33.45, 33.7, A2.turn(face_point=(2.1, 4.22)))
TK.add(33.7, 34.75, A2.clap(times=2))
group([TA, TC, TK], 635, 1042, vis={'KidA': (F2B(966), 1042)})
# ---------------- L11-L13 (film 1042-1321): seated family; evening (L12) the hero comes home with groceries
t11 = F(1042)
dadB = hero2('DadB', cc)
cliB = client2('ClientB', cc)
kidB = kid2('KidB', cc)
dadC = hero2('DadC', cc)
bag = bpy.data.objects.new('DadC.bag', None); core.link(bag, cc)
hcL = hand_c(dadC, 'L')
P.box('DadC.bagb', (0.24, 0.15, 0.28), (hcL.x + 0.02, hcL.y, hcL.z - 0.17), mat('Kraft', '#c89a68', rough=0.8), bag, cc, bevel=0.01)
P.tube('DadC.leek', [(hcL.x - 0.03, hcL.y, hcL.z - 0.1), (hcL.x - 0.06, hcL.y, hcL.z + 0.08)], 0.022, mat('LeekG', '#4a9a3a', rough=0.5), bag, cc)
bind(bag, dadC, 'L')
T13 = F(1203)
TB = tl(dadB, SEAT_E[0], SEAT_E[1], 0.0)
TB.add(t11, 35.9, A2.seated(SEAT_E, SEAT_TOP, facing=0.0, then=A2.look_at((0.36, 3.12, TOP + 0.15), then=A2.idle({'smile': 0.6}))))
TB.add(35.9, 36.85, A2.seated(SEAT_E, SEAT_TOP, facing=0.0, then=A2.point(world=(0.36, 3.12, TOP + 0.2))))
TB.add(36.85, 38.0, A2.seated(SEAT_E, SEAT_TOP, facing=0.0, then=A2.thumbs_up()))
TCB = tl(cliB, SEAT_M[0], SEAT_M[1], 0.0)
TCB.add(t11, 35.0, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.idle({'happy': 0.6, 'smile': 0.7})))
TCB.add(35.0, 36.0, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.look_at((0.36, 3.12, TOP + 0.15))))
TCB.add(36.0, 38.0, A2.seated(SEAT_M, SEAT_TOP, facing=0.0, then=A2.look_at((0.95, 3.84, 1.05), then=A2.idle({'happy': 0.7, 'grin': 0.5}))))
KB = (-0.72, 3.3)
TKB = tl(kidB, KB[0], KB[1], math.pi / 2 + 0.25)
TKB.add(t11, 36.0, A2.look_at((0.36, 3.12, TOP + 0.1)))
TKB.add(36.0, 37.0, A2.hands_up())
TKB.add(37.0, 38.0, A2.clap(times=2))
# L12 night: the actor arrives at the open front door from the dark corridor, warm light spills onto him (low angle from inside)
TDC = tl(dadC, 2.45, 8.05, math.pi)
TDC.add(t11, 37.9, A2.idle())
TDC.add(37.9, 40.4, A2.walk_along([None, (2.75, 6.7), (2.75, 5.25)], speed=1.25, mood=E('content')))
TDC.add(39.3, 40.4, A2.wave(hand='R'))
# L13 the payoff: a lineup of four candidate dads slides in, the hero is PICKED (spotlight + gold disc), smug thumbs-up
LY = 5.0; SPOTS = [-3.75, -3.25, -2.75, -2.25]; HERO_I = 2
cands = [char('CandA', 'dad', colors={'body': '#4f8f5a', 'hair': '#4a3020'}, face_style='glasses', coll=cc),
         char('CandB', 'office', colors={'body': '#5b7cff', 'tie': '#f2c14e', 'hair': '#1a1a1e'}, hair='buzz', glasses=False, face_style='halfmoon', coll=cc),
         hero2('DadD', cc),
         char('CandC', 'ceo', colors={'hair': '#9a9a9a'}, props=(), face_style='brow', coll=cc)]
T_PICK = tS('pick'); T_BEST = tS('best')
TL13 = []
for k, (ch, sx) in enumerate(zip(cands, SPOTS)):
    x0 = -1.2 + 0.55 * k
    T = tl(ch, x0, LY, -math.pi / 2, ground=0.035)
    T.add(t11, 39.4 + 0.1 * k, A2.idle())
    T.add(39.4 + 0.1 * k, 41.0 + 0.05 * k, A2.walk_along([None, (sx, LY)], speed=2.0, mood=E('smug') if k == HERO_I else E('content')))
    T.add(41.0 + 0.05 * k, 41.25, A2.turn(to_heading=0.0, dur=0.22))
    if k == HERO_I:
        T.add(41.25, T_BEST, A2.idle(E('surprised')))
        T.add(T_BEST, 42.7, A2.thumbs_up())
        T.add(42.7, 43.4, A2.idle(E('smug')))
        T.add(43.4, 44.2, A2.wave())
    else:
        T.add(41.25, T_BEST, A2.look_at((SPOTS[HERO_I], LY, 1.2), then=A2.idle(E('suspicious'))))
        T.add(T_BEST, 42.6, A2.shrug())
        T.add(42.6, 44.2, A2.clap(times=3) if k % 2 else A2.idle(E('bored')))
    TL13.append(T)
group([TB], 1043, 1138)
group([TCB, TKB], 1043, 1139)
group([TDC], 1043, F2B(1205), vis={'DadC': (1139, F2B(1205))})
group(TL13, 1043, 1322, vis={c_.ch.name: (F2B(1205) + 1, 1322) for c_ in TL13})
own_vis(bag); key_vis(bag, FR, lambda t: EVE - 0.1 <= t < 40.25)
# pick highlight: warm spotlight + glowing gold disc under the hero
pk = core.spot('H.pickspot', (SPOTS[HERO_I], LY - 0.6, 3.2), (12, 0, 0), energy=0, color=(1.0, 0.82, 0.45), size_deg=26)
disc = P.cylinder('H.pickdisc', 0.34, 0.012, (SPOTS[HERO_I], LY, 0.045), emis('PickGold', '#ffcc33', 4.0), coll=c, seg=48)
disc['qa_ignore'] = True
for f in FR:
    t = (f - 1) / FPS; g = core.smoothstep(T_PICK - 0.05, T_PICK + 0.2, t) if t < 44.5 else 0
    pk.data.energy = 1400 * g; pk.data.keyframe_insert('energy', frame=f)
    disc.scale = (max(0.001, g),) * 3; disc.keyframe_insert('scale', frame=f)
key_vis(disc, FR, lambda t: t >= T_PICK - 0.05)
# night outside the door for L12: cool corridor light + warm spill just inside the door
nite = core.area('H.nightout', (2.9, 7.6, 2.6), (0, 0, 0), energy=0, color=(0.45, 0.55, 1.0), size=3.0)
spill = core.point('H.spill', (2.9, 5.4, 1.9), energy=0, color=(1.0, 0.7, 0.4), radius=0.3)
for f in FR:
    t = (f - 1) / FPS; e = 1.0 if EVE <= t < 40.25 else 0.0
    nite.data.energy = 120 * e; spill.data.energy = 260 * e
    nite.data.keyframe_insert('energy', frame=f); spill.data.keyframe_insert('energy', frame=f)
    n = SKY.node_tree.nodes['Principled BSDF']
    if e:
        n.inputs['Emission Color'].default_value = M.hexc('#1d2a6a'); n.inputs['Emission Strength'].default_value = 1.2
        n.inputs['Emission Color'].keyframe_insert('default_value', frame=f); n.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
bake_all()

# ================================================================== camera (eased travel; hard cuts at the location/time changes)
cam = camera(lens=30, fstop=2.8)
FRP = (0.36, 3.12, TOP + 0.17)          # the FAMILY photo frame
HX = SPOTS[HERO_I]
ek, lk = orbit_keys([
    (0.0, (2.75, 5.0, 1.0), -116, 3.9, 0.55), (1.7, (2.7, 5.0, 1.0), -100, 3.5, 0.45), (3.17, (2.9, 5.1, 1.0), -86, 3.2, 0.4),
    ('cut', t7),
    (t7, (0.98, 3.55, 0.45), 0, 0.06, 2.5), (tS('until') - 0.05, (0.98, 3.55, 0.45), -25, 0.06, 2.5),                  # top-down table
    ('cut', tS('until')),
    (tS('until'), (1.85, 3.3, 1.22), 164, 1.25, 0.12), (tS('Not') - 0.05, (1.85, 3.3, 1.2), 158, 1.15, 0.1),        # his face: why?
    ('cut', tS('Not')),
    (tS('Not'), (1.35, 3.45, 0.9), -82, 3.2, 0.7), (tS('tricks') + 0.5, (1.25, 3.5, 0.9), -86, 3.0, 0.6),
    (tS('Shame') - 0.05, (0.2, 3.8, 1.15), -96, 2.0, 0.25), (tS('loneliness') + 0.4, (0.25, 3.8, 1.12), -88, 1.7, 0.2),
    ('cut', tS('pressure') - 0.05),
    (tS('pressure') - 0.05, FRP, -96, 1.15, 0.12), (F(846), FRP, -92, 0.7, 0.08),                                 # photo insert push-in
    ('cut', F(847)),
    (F(847), (0.55, 3.75, 1.0), -92, 2.9, 0.4), (tS('clients') - 0.05, (1.2, 3.85, 1.0), -80, 3.4, 0.45),
    ('cut', tS('clients')),
    (tS('clients'), (2.15, 4.05, 1.12), 95, 1.65, 0.15), (tS('mean') - 0.05, (2.3, 4.2, 1.12), 92, 1.55, 0.12),        # face walking to the door
    ('cut', tS('mean')),
    (tS('mean'), (2.3, 4.22, 1.2), -98, 1.3, 0.1), (tS('hugs') - 0.05, (2.2, 4.22, 1.18), -94, 1.45, 0.12),        # 'mean it' surprised close-up
    ('cut', tS('hugs')),
    (tS('hugs'), (2.09, 4.22, 1.15), -90, 1.7, 0.15), (tS('even', 1) - 0.05, (2.09, 4.22, 1.15), -88, 1.55, 0.12),    # the hug, close
    (tS('family') + 0.1, (1.85, 4.4, 1.0), -86, 3.0, 0.4), (34.7, (1.85, 4.45, 1.0), -84, 3.2, 0.45),             # pull back: the kid claps
    ('cut', t11),
    (t11, FRP, -94, 0.95, 0.1), (tS('family', 1) + 0.25, FRP, -90, 0.62, 0.06),                                   # new snapshot slides into FAMILY
    ('cut', tS('family', 1) + 0.3),
    (tS('family', 1) + 0.3, (0.2, 3.6, 0.95), -82, 3.0, 0.45), (EVE - 0.05, (0.3, 3.55, 1.0), -98, 2.7, 0.4),
    ('cut', EVE),
    (EVE, (2.75, 6.6, 1.15), -92, 2.6, -0.35), (tS('shows'), (2.75, 6.1, 1.1), -92, 2.4, -0.3), (T13 - 0.05, (2.75, 5.8, 1.1), -92, 2.0, -0.25),
    ('cut', T13),
    (T13, (-3.0, LY, 0.85), -90, 3.4, 0.55), (T_PICK, (-3.0, LY, 0.85), -90, 3.1, 0.5),
    (tS('fake', 1), (HX, LY, 1.15), -90, 1.6, 0.12), (43.2, (HX, LY, 1.12), -92, 1.5, 0.1), (44.1, (-3.0, LY, 0.9), -90, 2.9, 0.3)])
bake_cam(cam, FR, ek, lk, shake=0.004)
qa_and_render(a, cam, contacts=[(r'\.(body|skirt|leg\.[LR]|leg)$', r'(?i)chair', 0.03), (r'\.(shoe|leg)', r'H\.shell', 0.03),
                                (r'\.(hand|mitt)', r'.', 0.03)],
              brand_objs=[dad1.brand, dadA.brand, dadB.brand, dadC.brand, cands[HERO_I].brand])
