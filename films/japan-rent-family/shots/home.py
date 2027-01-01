"""HOME: a Japanese family home (genkan doorway, dining table, tatami corner, shoji, noren, paper lantern).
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
                                              math.radians(-100) * core.smoothstep(EVE - 0.3, EVE + 0.1, t) * (1 - core.smoothstep(EVE + 1.8, EVE + 2.4, t)))))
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
TBL = Vector((0.6, 2.9)); TH = 0.74
mbt = P.MeshBuilder('H.table')
mbt.box((2.0, 1.05, 0.07), (TBL.x, TBL.y, TH - 0.035), mat('H.tabletop', '#9a6a40', rough=0.3, coat=0.4))
for sx in (-1, 1):
    for sy in (-1, 1): mbt.box((0.08, 0.08, TH - 0.07), (TBL.x + sx * 0.9, TBL.y + sy * 0.42, (TH - 0.07) / 2), WOOD)
mbt.box((1.85, 0.04, 0.1), (TBL.x, TBL.y - 0.45, TH - 0.12), WOOD)
mbt.build(None, c, bevel=0.012)
P.box('H.runner', (0.5, 1.05, 0.006), (TBL.x, TBL.y, TH + 0.003), cloth('H.runnerm', '#3a5a8a', pattern='#f4efe4', scale=8), coll=c)
SEAT = 0.42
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
timer = bpy.data.objects.new('H.timer', None); core.link(timer, c); timer.location = (1.6, 3.15, TOP); timer.rotation_euler = (0, 0, 0.35); timer.scale = (0.75, 0.75, 0.75)
P.box('H.timerb', (0.36, 0.1, 0.16), (0, 0, 0.08), mat('H.timerm', '#f4efe6', rough=0.3, coat=0.5), timer, c, bevel=0.02)
P.box('H.timers', (0.32, 0.01, 0.1), (0, -0.05, 0.085), mat('H.timersm', '#1d2a2a', rough=0.2), timer, c)
T_END = F(872)          # SESSION ENDED rings on 'the strangest part'
t_count = label('H.tcount', '00:01', 0.06, '#7cf0c8', (0, -0.058, 0.085), parent=timer, coll=c, font=FUTURA, emit=3.0)
t_ended = label('H.tended', 'SESSION\nENDED', 0.036, '#ff6a5a', (0, -0.058, 0.085), parent=timer, coll=c, emit=4.0)
key_vis(t_count, FR, lambda t: F(633) < t < T_END); key_vis(t_ended, FR, lambda t: t >= T_END)
key_tf(timer, FR, lambda t: ((1.6, 3.15, TOP) if F(600) < t < F(1042) else (0, 0, -50), (0, 0, 0.35 + 0.05 * math.sin(t * 40) * (1 - core.smoothstep(T_END, T_END + 0.6, t)) * (t > T_END))))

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

ink([c])
# ================================================================== cast
import common
def home_ground(x, y):
    if 2.2 <= x <= 4.2 and 4.77 <= y <= 4.91: return 0.09          # wooden step edge
    if 2.2 <= x <= 4.2 and 4.91 < y <= 6.0: return 0.03            # stone genkan tiles
    if x < -2.2 and 2.25 < y < 6.05: return 0.035                  # tatami
    return 0.0
common.GROUND = home_ground
hero_b = hero(c)
gpa_b = person('Gramps', '#d8c8a8', '#6a5a7a', 'bald', '#b8b8b8', c, glasses=True)
momA_b = person('MomActor', '#7a3b6e', '#3f6fb0', 'bun', '#2a1a12', c)
role_tag(momA_b, 'MOM', '#7a3b6e')
client_b = person('Client', '#c0582f', '#3a3d46', 'long', '#2a1c14', c)
kid_b = person('Kid', '#7fd1b9', '#f2c14e', 'crop', '#3a2418', c)

# hero props
bagH = hold(hero_b, satchel('H.bagH', c), 'L', (0, 0, -0.02))
bagFloor = satchel('H.bagF', c)
envH = hold(hero_b, envelope('H.envH', None, c, color='#d8b88a'), 'R', (0, -0.06, 0.03))
envT = envelope('H.envT', None, c, color='#d8b88a'); envT.location = (1.75, 2.62, TOP + 0.005); envT.rotation_euler = (math.radians(90), 0, 0.3)
tagH = loose_tag('H.tagH', 'DAD', None, '#e8503a', c); hold(hero_b, tagH, 'L', (0, -0.08, 0.04), (math.radians(80), 0, 0))
tagT = loose_tag('H.tagT', 'ACTOR', None, '#e8503a', c); tagT.location = (1.55, 2.6, TOP + 0.008); tagT.rotation_euler = (0, 0, 0.35)
groc = bpy.data.objects.new('H.groc', None); core.link(groc, c)
o = P.box('H.grocb', (0.32, 0.2, 0.36), (0, 0, -0.2), mat('Kraft', '#c89a68', rough=0.8), groc, c, bevel=0.01); B.outline(o, 0.006)
P.tube('H.leek', [(-0.08, 0, -0.1), (-0.12, 0.01, 0.22), (-0.15, 0.02, 0.38)], 0.025, mat('Leek', '#e8f0d8', rough=0.5), groc, c)
P.tube('H.leekg', [(-0.15, 0.02, 0.38), (-0.18, 0.03, 0.5)], 0.03, mat('LeekG', '#4a9a3a', rough=0.5), groc, c)
CA._sph('H.apple', 0.07, groc, c, loc=(0.08, 0, 0.0), mat=mat('Apple', '#c8343a', rough=0.3))
hold(hero_b, groc, 'L', (0, 0, -0.02))
boxT = lunchbox('H.bentoT', c); boxT.location = (1.25, 2.95, TOP)
boxH = hold(hero_b, lunchbox('H.bentoH', c), 'L', (0, -0.12, -0.05))
# phones: the client's (DAD? with two portraits) and the hero's (SHARE)


def phone_big(name, kind):
    g = bpy.data.objects.new(name, None); core.link(g, c)
    P.box(name + '.b', (0.2, 0.025, 0.36), (0, 0, 0.12), mat('PhoneBody', '#1c1c22', rough=0.25, coat=1.0), g, c, bevel=0.02)
    P.box(name + '.s', (0.18, 0.005, 0.33), (0, -0.014, 0.12), emis('PhoneScr', '#f4f8ff', 1.2, base='#f4f8ff'), g, c)
    if kind == 'pick':
        label(name + '.t', 'DAD?', 0.05, '#1d1a22', (0, -0.018, 0.25), parent=g, coll=c, emit=0)
        for k, x in enumerate((-0.045, 0.045)):
            CA._sph(f'{name}.ph{k}', 0.035, g, c, loc=(x, -0.02, 0.15), scale=(1, 0.2, 1), mat=mat('PhotoHead', '#fbfaf6'), seg=16)
            CA._sph(f'{name}.phh{k}', 0.036, g, c, loc=(x, -0.021, 0.165), scale=(1, 0.2, 0.5), mat=mat('PhotoHair', '#2a1c14'), seg=16)
            P.box(f'{name}.pb{k}', (0.075, 0.004, 0.05), (x, -0.019, 0.095), mat('PhotoB' + ['#1f9e94', '#5b6b8a'][k], ['#1f9e94', '#5b6b8a'][k]), g, c)
        P.box(name + '.star', (0.03, 0.006, 0.03), (-0.045, -0.022, 0.05), mat('Star', '#f2c14e', rough=0.4), g, c, rot=(0, math.radians(45), 0))
    else:
        CA._sph(f'{name}.ph', 0.05, g, c, loc=(0, -0.02, 0.2), scale=(1, 0.2, 1), mat=mat('PhotoHead', '#fbfaf6'), seg=16)
        CA._sph(f'{name}.phh', 0.051, g, c, loc=(0, -0.021, 0.22), scale=(1, 0.2, 0.5), mat=mat('PhotoHair', '#2a1c14'), seg=16)
        P.box(name + '.btn', (0.16, 0.008, 0.07), (0, -0.018, 0.06), mat('ShareBtn', '#e8503a', rough=0.4), g, c, bevel=0.01)
        label(name + '.t', 'SHARE', 0.036, '#ffffff', (0, -0.024, 0.06), parent=g, coll=c)
    return g


phM = hold(client_b, phone_big('H.phoneM', 'pick'), 'R', (0, -0.05, 0.0))
phH = hold(hero_b, phone_big('H.phoneH', 'share'), 'R', (0, -0.05, 0.0))
invit = bpy.data.objects.new('H.invit', None); core.link(invit, c)
P.box('H.invp', (0.3, 0.008, 0.21), (0, 0, 0.1), mat('Invite', '#fbf3e2', rough=0.6), invit, c, bevel=0.004)
P.box('H.invb', (0.3, 0.009, 0.04), (0, -0.001, 0.18), mat('InviteB', '#e8503a', rough=0.5), invit, c)
label('H.invt', 'FAMILY\nDAY', 0.045, '#3a2a22', (0, -0.008, 0.08), parent=invit, coll=c)
hold(client_b, invit, 'R', (0, -0.04, 0.02))
cupH = hold(client_b, yunomi('H.cupH', (0, 0, 0)), 'L', (0, -0.04, -0.04))

# ================================================================== acting (global seconds)
def to_local(pos, hd, world, offz=0.0):
    """World point -> torso-local hand target for a bean at ground pos facing heading hd (no torso rotation)."""
    d = Vector(world) - Vector((pos[0], pos[1], A.STAND + offz))
    return tuple(Matrix.Rotation(-hd, 3, 'Z') @ d)


L = 'L'; R = 'R'
IDLE_H = {L: (0.36, 0.02, 0.2), R: (-0.36, 0.02, 0.2)}

# ---- L1 doorway: Dad actor steps in, handshake with the grandfather, shoulder pat, Mom actor follows
HP1 = (2.62, 5.18); HD1 = -0.3
GP = (2.1, 4.45); GD = math.atan2(HP1[0] - GP[0], -(HP1[1] - GP[1]))
SHAKE = ((HP1[0] + GP[0]) / 2, (HP1[1] + GP[1]) / 2 - 0.12, 1.12)
GSH = Vector(GP) + Matrix.Rotation(GD, 2) @ Vector((0.0, 0.0)) if False else None
g_should = Vector((GP[0], GP[1], 0)) + Matrix.Rotation(GD, 3, 'Z') @ Vector((-0.24, -0.02, A.STAND + 0.52))
hs = to_local(HP1, HD1, SHAKE); gs = to_local(GP, GD, SHAKE)
pat = to_local(HP1, HD1, g_should + Vector((0, 0, 0.1)))
t_dad = W('dad'); t_mom = W('mom')
dad = Actor(hero_b, (2.68, 5.75), HD1, visible=lambda t: True)
dad.walk(0.0, 0.62, [HP1], speed=1.5)
sh = lambda z: (hs[0], hs[1], hs[2] + z)
dad.add(0.62, 3.5, keyed([
    (0.0, dict(hands={R: sh(0.08)}, mouth='smile', brow=(0.4, 0.4))),
    (0.25, dict(hands={R: sh(0.0)})), (0.45, dict(hands={R: sh(0.05)})), (0.65, dict(hands={R: sh(-0.03)})),
    (0.85, dict(hands={R: sh(0.03)}, head=(0.15, 0, 0))),                               # little bow
    (t_dad - 0.62 - 0.2, dict(hands={R: (pat[0], pat[1], pat[2] + 0.1)}, head=(0.0, 0, -0.15))),
    (t_dad - 0.62 + 0.05, dict(hands={R: pat})), (t_dad - 0.62 + 0.22, dict(hands={R: (pat[0], pat[1], pat[2] + 0.08)})),
    (t_dad - 0.62 + 0.38, dict(hands={R: pat})),
    (t_mom - 0.62 - 0.35, dict(hands={R: (-0.36, 0.02, 0.2)}, head=(0.05, 0, 0.45))),   # turns to the Mom actor
    (t_mom - 0.62 + 0.3, dict(head=(0.0, 0, 0.3))),
]), HP1, HD1)
dad.add(3.5, 21.0, keyed([(0, {})]), HP1, HD1)
gpa = Actor(gpa_b, GP, GD, visible=lambda t: t < 3.5)
gpa.add(0, 3.5, keyed([
    (0.0, dict(hands={R: (gs[0], gs[1] + 0.15, gs[2] - 0.05)}, mouth='o', brow=(0.6, 0.6))),
    (0.62, dict(hands={R: (gs[0], gs[1], gs[2] + 0.08)}, mouth='smile')),
    (0.87, dict(hands={R: (gs[0], gs[1], gs[2])})), (1.07, dict(hands={R: (gs[0], gs[1], gs[2] + 0.05)})),
    (1.27, dict(hands={R: (gs[0], gs[1], gs[2] - 0.03)})), (1.47, dict(hands={R: (gs[0], gs[1], gs[2] + 0.03)}, head=(0.15, 0, 0))),
    (t_dad - 0.1, dict(hands={R: (-0.36, 0.02, 0.2)}, head=(-0.08, 0, 0), eyes=0.6)),   # warmed by the pat
    (t_mom, dict(head=(-0.05, 0.0, 0.3), eyes=0.0, mouth='o')), (t_mom + 0.5, dict(mouth='smile')),
], sway=0.6), GP, GD)
momA = Actor(momA_b, (2.9, 6.6), 3.1, visible=lambda t: t < 3.5)
momA.add(0, t_mom - 1.3, keyed([(0, {})]), (2.9, 6.6), 0.0)
momA.walk(t_mom - 1.3, t_mom + 0.4, [(3.0, 5.75), (3.65, 5.1)], speed=1.7)
momA.add(t_mom + 0.4, 3.5, keyed([(0, dict(hands={L: (0.12, -0.3, 0.35), R: (-0.12, -0.3, 0.35)}, brow=(0.5, 0.5))),
                                  (0.3, dict(head=(0.15, 0, -0.2)))]), (3.65, 5.1), -0.35)

# ---- L7-L13 at the table
MOMP = (0.1, CHY - 0.14); KIDS = 0.62
T_HANDS = {L: (0.25, -0.42, 0.33), R: (-0.25, -0.42, 0.33)}     # hands resting on the table top
cl = Actor(client_b, MOMP, 0.0)
t7 = F(634)
inv = to_local(MOMP, 0.0, (0.1, 3.2, 1.15), SEAT_TOP + 0.03 - A.STAND)
CHAIR_TOUCH = (0.8, 0.12, 0.32)
cl.add(t7, W('pressure') + 0.6, keyed([
    (0.0, sit_pose(SEAT_TOP, hands=T_HANDS, mood='smile')),
    (W('why') - t7, dict(mouth='flat', head=(0.1, 0, -0.15))),
    (W('Shame') - t7 - 0.6, dict(hands={R: inv, L: (0.25, -0.42, 0.36)}, head=(0.25, 0, 0), mouth='worried', brow=(0.3, 0.3))),
    (W('Shame') - t7 + 0.05, dict(hands={R: (-0.26, -0.1, 0.4)}, head=(0.3, 0, 0.1))),
    (W('Shame') - t7 + 0.3, dict(hands={R: (-0.24, -0.2, 0.02)}, head=(0.35, 0, 0.1), eyes=0.5)),     # hides the invitation in her lap
    (W('loneliness') - t7 - 0.1, dict(hands={L: CHAIR_TOUCH}, torso=(0.05, 0.22, 0.25), head=(0.2, 0, 0.5), eyes=0.3)),
    (W('loneliness') - t7 + 0.9, dict(hands={L: CHAIR_TOUCH})),
    (W('pressure') - t7 - 0.1, dict(hands={L: (0.25, -0.4, 0.75), R: (-0.25, -0.42, 0.33)}, torso=(-0.1, 0, 0), head=(-0.1, 0, 0),
                                   mouth='smile', eyes=0.0, brow=(0.9, 0.9))),       # forced posed smile
]), MOMP, 0.0, cut=True)
# hero at the table end: rehearsed bow, notices the cup, sets the fee aside, removes the tag, pulls the chair, sits
HP7 = (2.05, 3.3); HD7 = -1.0
env_set = to_local(HP7, HD7, (1.78, 2.62, TOP + 0.1)); tag_set = to_local(HP7, HD7, (1.6, 2.62, TOP + 0.1))
dad.add(t7, W('pressure') - 0.5, keyed([
    (0.0, dict(hands={L: (0.25, -0.2, 0.15), R: (-0.25, -0.2, 0.15)}, mouth='smile', brow=(0.6, 0.6))),
    (0.4, dict(torso=(0.45, 0, 0), head=(0.2, 0, 0))), (0.9, dict(torso=(0.45, 0, 0))),          # polished bow
    (1.3, dict(torso=(0.0, 0, 0), head=(0, 0, 0), hands={R: (-0.38, -0.3, 0.42), L: (0.38, -0.3, 0.42)})),   # open-armed greeting
    (W('until') - t7, dict(hands={R: (-0.3, -0.3, 0.38), L: (0.36, 0.02, 0.2)})),
    (W('why') - t7, dict(head=(0.3, 0, 0.3), mouth='flat', brow=(0.0, 0.0), hands={R: (-0.1, -0.2, 0.42)})),  # sees the second cup
    (W('money') - t7 - 0.2, dict(hands={R: env_set}, torso=(0.25, 0, 0))),
    (W('money') - t7 + 0.5, dict(hands={R: (-0.36, 0.02, 0.2)}, torso=(0.05, 0, 0))),
    (W('tricks') - t7 - 0.45, dict(hands={L: (0.17, -0.3, 0.3)}, head=(0.35, 0, 0))),          # unclips the tag
    (W('tricks') - t7 + 0.1, dict(hands={L: tag_set}, torso=(0.25, 0, 0))),
    (W('tricks') - t7 + 0.6, dict(hands={L: (0.36, 0.02, 0.2)}, torso=(0.15, 0, 0), head=(0.1, 0, 0.0))),   # leans in, listening
    (W('loneliness') - t7, dict(head=(0.15, 0, 0.25), brow=(0.3, 0.3), mouth='flat')),
]), HP7, HD7, cut=True)
PULLP = (1.88, 3.98); PULLE = (1.53, 3.98)
ch_grip = [to_local(PULLP, -math.pi / 2, (1.6, CHY + 0.23, 0.97)), to_local(PULLP, -math.pi / 2, (1.53, CHY - 0.2, 0.5))]
CH_HANDS = {R: ch_grip[0], L: ch_grip[1]}
dad.walk(W('pressure') - 0.5, T_PULL0, [(2.0, 3.7), PULLP], speed=1.6)
dad.add(T_PULL0, T_PULL1 + 0.1, keyed([(0, dict(hands=CH_HANDS, torso=(0.2, 0, 0))), (0.6, dict(hands=CH_HANDS))]),
        lambda t: tuple(Vector(PULLP).lerp(Vector(PULLE), core.smoothstep(0, T_PULL1 - T_PULL0, t))), -math.pi / 2)
dad.walk(T_PULL1 + 0.1, T_PULL1 + 0.55, [(1.45, 3.62)], speed=1.6)
HS = (0.95, CHY - 0.14)
t_sit = T_PULL1 + 0.55
dad.add(t_sit, T_END - 0.1, keyed([
    (0.0, sit_pose(SEAT_TOP, hands=T_HANDS, mood='flat', head=(0.05, 0, -0.35))),
    (0.6, dict(head=(0.1, 0, -0.45), brow=(0.3, 0.3))),
    (W('actors') - t_sit, dict(mouth='smile', head=(0.05, 0, -0.3))),
]), HS, 0.0)
T_ST = T_END + 0.55
cl.add(W('pressure') + 0.6, T_ST - 0.4, keyed([
    (0.0, sit_pose(SEAT_TOP, hands={L: (0.25, -0.4, 0.75), R: (-0.25, -0.42, 0.33)}, mood='smile')),
    (0.7, dict(hands=T_HANDS, head=(0.05, 0, 0.4), brow=(0.2, 0.2))),    # turns to him
    (W('actors') - W('pressure') - 0.6, dict(mouth='smile', head=(0.0, 0, 0.35), eyes=0.2)),
    (T_END - W('pressure') - 0.6, dict(head=(0.2, 0, 0.1), mouth='worried')),                     # the timer rings
]), MOMP, 0.0)
# L9: session ends -> picks up the bag, walks to the door; she follows with the second cup, takes his sleeve; he stays
DOORSTOP = (2.5, 4.35)
dad.add(T_END - 0.1, T_END + 0.7, keyed([
    (0.0, sit_pose(SEAT_TOP, mood='worried', head=(0.3, 0, -0.2), hands=T_HANDS)),
    (0.5, dict(off=(0, 0, -0.15), feet={L: (0.15, -0.2, -0.57), R: (-0.15, -0.2, -0.57)}, torso=(0.4, 0, 0), hands={L: (0.35, -0.1, -0.2)})),
]), HS, 0.0)
dad.walk(T_END + 0.7, W('mean') - 0.45, [(1.55, 4.2), DOORSTOP], speed=2.0, mood='flat')
HDS = math.atan2(-0.6, 0.45)
dad.add(W('mean') - 0.45, W('hugs') - 0.25, keyed([
    (0.0, dict(head=(0.0, 0, 0.0), mouth='o', eyes=-0.6, brow=(0.8, 0.8))),                         # surprised blink
    (0.35, dict(hands={L: (0.4, -0.12, -0.12)}, torso=(0.25, 0, 0), mouth='flat', eyes=0.0)),       # sets the bag down
    (0.8, dict(hands={L: (0.36, 0.02, 0.2)}, torso=(0.0, 0, 0), mouth='smile', brow=(0.4, 0.4))),
]), DOORSTOP, HDS)
cl.add(T_ST - 0.4, T_ST, keyed([(0, sit_pose(SEAT_TOP, mood='worried')), (0.3, dict(off=(0, 0, -0.05), torso=(0.3, 0, 0)))]), MOMP, 0.0)
FWD = Vector((math.sin(HDS), -math.cos(HDS))); LEFT = Vector((math.cos(HDS), math.sin(HDS)))
CLS = tuple(Vector(DOORSTOP) - LEFT * 0.72 + FWD * 0.25)
cl.walk(T_ST, W('mean') - 0.2, [(0.3, 4.5), (1.4, 4.85), CLS], speed=2.0, mood='worried')
cld = math.atan2(DOORSTOP[0] - CLS[0], -(DOORSTOP[1] - CLS[1]))
sleeve = to_local(CLS, cld, tuple(Vector(DOORSTOP) - LEFT * 0.3) + (1.12,))
cl.add(W('mean') - 0.2, W('hugs') - 0.9, keyed([
    (0.0, dict(hands={R: sleeve, L: (0.22, -0.42, 0.32)}, mouth='worried', brow=(0.5, 0.5), head=(-0.1, 0, 0))),
    (0.9, dict(mouth='smile', eyes=0.4)),
]), CLS, cld)
MOM10 = (1.3, 5.3)
cl.walk(W('hugs') - 0.9, W('hugs') - 0.2, [MOM10], speed=1.6)
# L10: the child runs in and hugs him; he kneels and hugs back (eyes closed, a squeeze)
KIDP = (DOORSTOP[0] + 0.39 * math.sin(HDS), DOORSTOP[1] - 0.39 * math.cos(HDS))
kid = Actor(kid_b, (-2.6, 5.25), 0.0, scale=KIDS)
kid.add(0, W('hugs') - 1.7, keyed([(0, {})]), (-2.6, 5.25), -math.pi / 2)
KIDF = (DOORSTOP[0] + 0.66 * math.sin(HDS), DOORSTOP[1] - 0.66 * math.cos(HDS))
kid.walk(W('hugs') - 1.75, W('hugs') - 0.05, [(-1.0, 4.55), (1.0, 4.55), KIDF], speed=4.2, run=True, mood='smile')
kd = HDS + math.pi
dad.add(W('hugs') - 0.25, F(1042), keyed([
    (0.0, kneel_pose(hands={L: (0.36, -0.15, 0.25), R: (-0.36, -0.15, 0.25)}, mouth='o', eyes=-0.4)),
    (0.35, dict(mouth='smile', eyes=0.0)),
    (W('real') - W('hugs') + 0.0, dict(hands={L: (0.2, -0.36, 0.33), R: (-0.2, -0.36, 0.35)}, head=(0.03, 0, 0.3), eyes=1.0, torso=(0.0, 0, 0))),
    (W('real') - W('hugs') + 1.0, dict(hands={L: (0.19, -0.38, 0.33), R: (-0.19, -0.38, 0.35)}, torso=(0.0, 0, 0.04))),   # squeeze
    (W('real') - W('hugs') + 1.6, dict(hands={L: (0.2, -0.36, 0.33), R: (-0.2, -0.36, 0.35)}, torso=(0.0, 0, 0))),
], breathe=0.02), DOORSTOP, HDS)
kid.add(W('hugs') - 0.05, F(1042), keyed([
    (0.0, dict(hands={L: (0.3, -0.35, 0.55), R: (-0.3, -0.35, 0.55)}, mouth='smile', head=(-0.2, 0, 0))),
    (0.4, dict(hands={L: (0.45, -0.45, 0.44), R: (-0.45, -0.45, 0.44)}, head=(-0.1, 0, -0.45), eyes=1.0, torso=(0.0, 0, 0))),
], breathe=0.02), lambda t: tuple(Vector(KIDF).lerp(Vector(KIDP), core.smoothstep(0.1, 0.45, t))), kd)
cl.add(W('hugs') - 0.2, F(1042), keyed([
    (0.0, dict(hands={L: (0.1, -0.3, 0.45), R: (-0.1, -0.3, 0.45)}, mouth='o', brow=(0.6, 0.6))),
    (0.8, dict(mouth='smile', eyes=0.6, head=(0.15, 0, 0.1))),
]), MOM10, -2.6)
# L11: at the table, the new snapshot slides into the FAMILY frame; he straightens it; the child leans in
t11 = F(1042)
cl.add(t11, EVE, keyed([
    (0.0, sit_pose(SEAT_TOP, hands=T_HANDS, mood='smile', head=(0.1, 0, 0.3))),
    (T_SLIDE0 - t11, dict(hands={R: to_local(MOMP, 0, (0.18, 3.15, 1.4), SEAT_TOP + 0.03 - A.STAND)}, head=(0.25, 0, -0.1))),
    (T_SLIDE1 - t11, dict(hands={R: to_local(MOMP, 0, (0.32, 3.2, 1.36), SEAT_TOP + 0.03 - A.STAND)})),
    (T_SLIDE1 - t11 + 0.5, dict(hands={R: (-0.22, -0.42, 0.36)}, head=(0.05, 0, 0.35), eyes=0.5)),
]), MOMP, 0.0, cut=True)
straight = to_local(HS, 0, (0.5, 3.14, 1.04), SEAT_TOP + 0.03 - A.STAND)
dad.add(t11, EVE, keyed([
    (0.0, sit_pose(SEAT_TOP, hands=T_HANDS, mood='smile', head=(0.2, 0, -0.2))),
    (W('who', 1) - t11 - 0.5, dict(hands={R: (straight[0] - 0.05, straight[1], straight[2]), L: (straight[0] + 0.25, straight[1], straight[2])}, torso=(0.2, 0, 0))),
    (W('who', 1) - t11 + 0.4, dict(hands={R: (straight[0] - 0.05, straight[1], straight[2]), L: (straight[0] + 0.25, straight[1], straight[2])})),
    (W('who', 1) - t11 + 0.9, dict(hands=T_HANDS, torso=(0.0, 0, 0), head=(0.05, 0, 0.3))),   # quiet grin at her
]), HS, 0.0, cut=True)
KID11 = (1.95, 3.25)
kid.add(t11, EVE, keyed([
    (0.0, dict(hands={L: (0.3, -0.5, 0.64), R: (-0.3, -0.5, 0.64)}, torso=(0.15, 0, 0), head=(0.2, 0, 0), mouth='smile')),
    (1.5, dict(head=(0.1, 0, -0.3))), (2.6, dict(head=(0.2, 0, 0.1), eyes=0.5)),
]), KID11, -math.pi / 2 - 0.4, cut=True)
# L12: evening; he comes in with groceries, the child pulls out his chair, she waves
dad.add(EVE, EVE + 0.05, keyed([(0, {})]), (2.9, 6.5), 0.0, cut=True)
dad.walk(EVE + 0.05, F(1203), [(2.85, 4.6), (2.0, 3.75), (1.5, 3.62)], speed=2.0)
cl.add(EVE, F(1203), keyed([
    (0.0, sit_pose(SEAT_TOP, mood='smile', head=(0.0, 0, 0.0))),
    (W('shows') - EVE - 0.6, dict(hands={L: (0.35, -0.3, 0.75)}, head=(-0.05, 0, 0.45))),
    (W('shows') - EVE - 0.3, dict(hands={L: (0.45, -0.3, 0.72)})), (W('shows') - EVE, dict(hands={L: (0.33, -0.3, 0.76)})),
    (W('shows') - EVE + 0.3, dict(hands={L: (0.45, -0.3, 0.72)})), (W('up') - EVE + 0.2, dict(hands={L: (0.25, -0.42, 0.36)})),
]), MOMP, 0.0, cut=True)
KID12 = (0.95, 4.42)
kid.add(EVE, F(1203), keyed([
    (0.0, dict(hands={L: (0.3, -0.3, 0.3), R: (-0.3, -0.3, 0.3)}, head=(0.0, 0, 0.5), mouth='smile')),
    (W('shows') - EVE - 0.5, dict(hands={L: (0.48, -0.44, 0.55), R: (-0.48, -0.44, 0.55)}, head=(0.1, 0, 0))),
    (W('shows') - EVE + 0.05, dict(hands={L: (0.48, -0.44, 0.55), R: (-0.48, -0.44, 0.55)})),
    (W('up') - EVE + 0.3, dict(hands={L: (0.36, 0.02, 0.25), R: (-0.36, 0.02, 0.25)}, head=(-0.15, 0, 0.3))),
]), lambda t: (0.95, 4.42 - 0.25 + 0.25 * core.smoothstep(W('shows') - EVE - 0.35, W('shows') - EVE + 0.05, t)), 0.0, cut=True)
# L13: serious fake-dad face, breaks into a grin with the lunchbox; picks + SHARE on the phone toward the viewer
t13 = F(1203)
bento_offer = (0.55, -0.4, 0.3)
dad.add(t13, 45.0, keyed([
    (0.0, sit_pose(SEAT_TOP, hands={L: (0.12, -0.32, 0.36), R: (-0.12, -0.3, 0.33)}, mood='flat', brow=(-0.6, -0.6), head=(-0.08, 0, 0))),   # arms crossed, stern
    (W('who\'d') - t13, dict(head=(-0.12, 0, 0.1))),
    (W('pick') - t13 - 0.3, dict(mouth='smile', brow=(0.7, 0.7), head=(0.05, 0, 0.3))),        # breaks
    (W('pick') - t13 + 0.15, dict(hands={L: bento_offer})),
    (W('best') - t13 - 0.1, dict(hands={L: (0.3, -0.35, 0.18), R: (-0.05, -0.5, 0.42)}, head=(0.1, 0, 0.35))),     # takes the phone
    (W('fake', 1) - t13 - 0.1, dict(hands={R: (-0.02, -0.62, 0.48)}, head=(0.0, 0, 0.0), brow=(0.5, 0.5))),            # holds it toward the viewer
    (W('dad', 1) - t13 + 0.3, dict(hands={R: (-0.02, -0.6, 0.5), L: (0.08, -0.55, 0.42)}, head=(0.0, 0, -0.08))),       # taps SHARE
    (W('dad', 1) - t13 + 0.6, dict(hands={L: (0.3, -0.35, 0.18)}, head=(0.05, 0, 0.1), mouth='smirk')),
]), HS, 0.0, cut=True)
cl.add(t13, 45.0, keyed([
    (0.0, sit_pose(SEAT_TOP, mood='smile', hands={L: (0.25, -0.42, 0.36), R: (-0.2, -0.45, 0.35)}, head=(0.05, 0, 0.35))),
    (W('friend', 1) - t13, dict(hands={R: (0.0, -0.45, 0.42)}, head=(0.2, 0, 0.0))),
    (W('best') - t13 - 0.1, dict(hands={R: (0.38, -0.45, 0.55)}, head=(0.1, 0, 0.4))),          # hands the phone over
    (W('fake', 1) - t13, dict(hands={R: (-0.25, -0.42, 0.36)}, head=(0.0, 0, 0.45), mouth='smile', eyes=0.5)),
]), MOMP, 0.0, cut=True)
KID13 = (1.75, 3.7)
kid.add(t13, 45.0, keyed([
    (0.0, dict(hands={L: (0.3, -0.4, 0.4), R: (-0.3, -0.4, 0.4)}, torso=(0.15, 0, 0), head=(0.1, 0, -0.4), mouth='smile')),
    (W('pick') - t13, dict(hands={R: (-0.5, -0.55, 0.65)}, head=(0.0, 0, -0.3), brow=(0.8, 0.8), mouth='o')),        # points at his portrait
    (W('fake', 1) - t13, dict(mouth='smile', eyes=0.6)),
    (W('dad', 1) - t13 + 0.3, dict(hands={R: (-0.36, 0.02, 0.4), L: (0.36, -0.1, 0.65)}, head=(0.0, 0, 0.0))),         # little cheer
]), KID13, -0.6, cut=True)

# prop visibility (hand copies vs placed copies)
key_vis(bagH, FR, lambda t: t < 3.5 or (T_END + 1.25 <= t < W('mean')))
key_vis(bagFloor, FR, lambda t: (t7 <= t < T_END + 1.25) or (W('mean') <= t < t11))
key_tf(bagFloor, FR, lambda t: ((1.2, 4.52, 0.27), (0, 0, 0.3)) if t < T_END + 1.25 else ((2.98, 4.21, 0.27), (0, 0, 0.8)))
key_vis(envH, FR, lambda t: W('not') - 0.3 <= t < W('money') + 0.05 if False else (W('Not') - 0.25 <= t < W('money') + 0.05))
key_vis(envT, FR, lambda t: t7 > 99 or (W('money') + 0.05 <= t < EVE))
key_vis(hero_b.tag, FR, lambda t: t < W('tricks') - 0.2 or (t7 > t >= 3.5))
key_vis(tagH, FR, lambda t: W('tricks') - 0.2 <= t < W('tricks') + 0.25)
key_vis(tagT, FR, lambda t: W('tricks') + 0.25 <= t < EVE)
key_vis(CUP2, FR, lambda t: t < W('clients') + 0.05 or t >= t11)
key_vis(cupH, FR, lambda t: W('clients') + 0.05 <= t < t11)
key_vis(invit, FR, lambda t: t7 <= t < W('loneliness') - 0.2)
key_vis(groc, FR, lambda t: EVE <= t < F(1203))
key_vis(boxT, FR, lambda t: EVE <= t < W('pick') or t >= W('best') - 0.1)
key_tf(boxT, FR, lambda t: ((1.25, 2.95, TOP), (0, 0, 0)) if t < W('pick') else ((1.45, 2.75, TOP), (0, 0, 0.4)))
key_vis(frameG, FR, lambda t: t >= t11 - 0.5)
key_vis(boxH, FR, lambda t: W('pick') <= t < W('best') - 0.1)
key_vis(phM, FR, lambda t: W('friend', 1) - 0.3 <= t < W('best') + 0.1)
key_vis(phH, FR, lambda t: t >= W('best') + 0.1)

for act in (dad, gpa, momA, cl, kid):
    act.bake(FR)

# ================================================================== camera
cam = camera(lens=30, fstop=2.4)
CUT = 0.0005
ek = [(0.0, V(1.55, 1.35, 1.75)), (3.15, V(2.15, 2.25, 1.6)),
      (t7 - CUT, V(2.15, 2.25, 1.6)), (t7, V(0.95, 1.75, 1.6)), (W('why'), V(0.55, 1.45, 1.55)), (W('tricks') + 0.5, V(-0.75, 1.05, 1.55)),
      (W('Shame') + 0.15, V(-0.1, 2.3, 1.45)), (W('loneliness') + 0.7, V(0.05, 2.1, 1.5)), (F(846), V(0.65, 0.75, 1.6)),
      (T_END + 0.9, V(0.7, 0.7, 1.6)), (W('mean') - 0.2, V(0.9, 1.8, 1.65)), (W('hugs'), V(2.0, 2.3, 1.5)), (W('real') + 0.4, V(3.3, 2.75, 1.2)), (t11 - CUT, V(3.15, 3.05, 1.28)),
      (t11, V(0.3, 1.45, 1.25)), (W('who', 1) + 0.6, V(0.75, 0.75, 1.5)), (EVE - CUT, V(0.75, 0.75, 1.5)),
      (EVE, V(0.9, 1.7, 1.6)), (W('shows'), V(0.5, 1.2, 1.55)), (F(1203) - CUT, V(0.45, 1.1, 1.55)),
      (t13, V(0.75, 0.6, 1.45)), (W('fake', 1) - 0.3, V(0.9, 0.95, 1.4)), (44.1, V(0.95, 1.25, 1.38))]
lk = [(0.0, V(2.7, 5.15, 1.15)), (3.15, V(3.15, 5.2, 1.15)),
      (t7 - CUT, V(3.05, 5.2, 1.3)), (t7, V(2.05, 3.3, 1.35)), (W('why'), V(1.95, 3.3, 1.3)), (W('tricks') + 0.5, V(1.1, 3.5, 1.1)),
      (W('Shame') + 0.15, V(0.15, 3.6, 1.3)), (W('loneliness') + 0.7, V(0.55, 3.7, 1.15)), (F(846), V(0.85, 3.75, 1.15)),
      (T_END + 0.9, V(0.9, 3.7, 1.15)), (W('mean') - 0.2, V(2.5, 4.7, 1.3)), (W('hugs'), V(2.3, 4.3, 1.1)), (W('real') + 0.4, V(2.35, 4.3, 1.0)), (t11 - CUT, V(2.3, 4.25, 1.08)),
      (t11, V(0.45, 2.7, 0.98)), (W('who', 1) + 0.6, V(1.0, 3.45, 1.2)), (EVE - CUT, V(0.9, 3.4, 1.2)),
      (EVE, V(2.85, 5.6, 1.35)), (W('shows'), V(1.4, 4.2, 1.2)), (F(1203) - CUT, V(1.1, 3.9, 1.15)),
      (t13, V(0.95, 3.6, 1.2)), (W('fake', 1) - 0.3, V(1.0, 3.5, 1.25)), (44.1, V(1.0, 3.5, 1.28))]
bake_cam(cam, FR, ek, lk)
if a.brand:
    brand_check([hero_b.brand], cam, a)
render(a, cam)
