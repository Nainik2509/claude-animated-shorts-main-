"""Swiss Guinea Pig ("In Switzerland, owning one guinea pig is illegal"), 1122 frames @30.
renderq contract:  Blender -b -P shots/film.py -- --preset preview --anim --start A --end B --out DIR
stills:            Blender -b -P shots/film.py -- --preset preview --stills 1,60,200 [--out DIR] [--brand]
Location comes from the frame: home 1-373, shop 374-456, home 457-663, shop 664-850, home 851-1122
(a render job must not cross a location boundary). Plan: review/action-board.md."""
import sys, os, math, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender')); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from lib import core, camera as C, cast as CA, guinea_pig as GP, pets as PT, props as P, materials as M
import world as WD, drive as D
from drive import K, V, window

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--preset', default='preview'); ap.add_argument('--anim', action='store_true')
ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=1)
ap.add_argument('--out', default=os.path.join(HERE, '..', 'stills')); ap.add_argument('--stills', default='')
ap.add_argument('--brand', action='store_true'); ap.add_argument('--check', action='store_true'); ap.add_argument('--overlap', default=''); ap.add_argument('--tag', default='s')
a = ap.parse_args(argv)
FPS, TOTAL = 30, 1122
T0 = time.time()
frames = [int(x) for x in a.stills.split(',')] if a.stills else list(range(a.start, a.end + 1))
SHOP = [(374, 456), (664, 850)]
loc = 'shop' if any(s <= frames[0] <= e for s, e in SHOP) else 'home'
assert all(('shop' if any(s <= f <= e for s, e in SHOP) else 'home') == loc for f in frames), 'frames cross a location boundary'
tt = lambda f: (f - 1) / FPS

core.reset_scene(); core.preset(a.preset, FPS, TOTAL)
FZ = 0.792  # home pen bedding height
BAKE = []   # (fn(f, t)) called per frame


def hero_bean():
    b = CA.cast('Hero', 'hero', hair='curly', hair_color='#3a2416', hat='',
                   overrides={'tee': '#f4ead6', 'outer': '#8fb08a', 'outer_print': None, 'brand_color': '#24342a', 'chain': False})
    b.brand.scale = (0.8, 0.8, 0.8); return b


def worker_bean():
    return CA.cast('Worker', 'casual', hair='bun', hair_color='#4a2c1c', overrides={'tee': '#23365e', 'outer': '#d9c9a8'})


def friend_bean():
    return CA.cast('Friend', 'casual', hair='crop', hair_color='#5a3a26', overrides={'tee': '#b5532f', 'outer': '#4a78b8'})


def carrier_door(car, f, ang):
    car['door'].rotation_euler = (0, 0, ang); car['door'].keyframe_insert('rotation_euler', frame=f)


def place(o, f, loc_, rot=None):
    o.location = loc_; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)


def flip(page, f, amt):
    """amt 0 = page showing, 1 = flipped away (hidden)."""
    page.rotation_euler = (-2.6 * core.ease_in_out(amt), 0, 0); page.keyframe_insert('rotation_euler', frame=f)
    D.vis(page, f, amt < 0.98)


def pendant(name, loc, coll, energy=150, shade='#f2c27a'):
    """Warm practical: cord + glowing conical shade + point light under it."""
    P.tube(name + '.cord', [(loc[0], loc[1], loc[2] + 0.6), (loc[0], loc[1], loc[2] + 0.1)], 0.006, WD.mat('Cord', '#1a1a1e', 0.5), None, coll)
    sh = P.cylinder(name + '.shade', 0.16, 0.18, loc, M.emissive(name + '.glow', shade, 3.0, base=shade), None, coll, seg=24)
    core.point(name + '.light', (loc[0], loc[1], loc[2] - 0.15), energy=energy, color=(1.0, 0.72, 0.42), radius=0.12)
    return sh


def aim_sun(direction, energy, color):
    sun = bpy.data.objects.get('Sun')
    if sun:
        sun.rotation_euler = Vector(direction).normalized().to_track_quat('-Z', 'Y').to_euler()
        sun.data.energy = energy; sun.data.color = color; sun.data.angle = math.radians(4)

# ============================================================== HOME
if loc == 'home':
    W = WD.build_home(); c = W['coll']
    core.compositor(bloom=0.35, threshold=1.0, vignette=0.3, saturation=1.12, mist_fog=dict(color=(1.0, 0.86, 0.7), strength=0.22, start=2.5, depth=14))
    # pilot-like light: low warm afternoon sun through the alpine window, warm practicals, less flat fill
    aim_sun((-0.25, -0.85, -0.45), 4.5, (1.0, 0.8, 0.6))
    bpy.data.objects['Home.fill'].data.energy = 25
    bpy.data.objects['LR.window'].data.energy = 220
    pendant('Pend1', (-1.9, 2.0, 2.15), c, energy=160)
    pendant('Pend2', (0.35, 3.0, 2.35), c, energy=90, shade='#ffd9a0')
    core.point('SideLamp', (2.1, 3.25, 1.05), energy=35, color=(1.0, 0.7, 0.4), radius=0.08)
    pen = W['pen']; card = W['card']; cal = W['calendar']
    hideA, hideB = W['hides']; (bowlA, foodA), (bowlB, foodB) = W['bowls']
    car = W['carrier']
    car2 = PT.carrier('Carrier2', c, shell='#ff9f43', size=(0.6, 0.4, 0.36))   # the matching service's carrier
    hero = hero_bean(); worker = worker_bean(); friend = friend_bean()
    pip = GP.GuineaPig('Pip', 'cream_cocoa', c, scale=0.85)
    bruno = GP.GuineaPig('Bruno', 'cocoa_white', c, scale=0.85)
    lulu = GP.GuineaPig('Lulu', 'ginger_white', c, scale=0.85)
    need = WD.card('NeedSign', (0.26, 0.17), '#fff3d6', [('NEEDS', 0.05, '#c46a12', (0, 0.03), WD.F_BLACK), ('COMPANY', 0.044, '#c46a12', (0, -0.035), WD.F_BLACK)], c)
    check = WD.card('Checklist', (0.26, 0.34), '#fffaf0', [('CARE CHECK', 0.03, '#2a2a30', (0, 0.13), WD.F_BLACK), ('COMPANY', 0.034, '#1f9d55', (-0.03, 0.04), WD.F_BLACK),
                                                         ('SPACE', 0.034, '#1f9d55', (-0.03, -0.05), WD.F_BLACK)], c)
    ticks = [P.text(f'Tick{i}', 'v', 0.07, WD.mat('TickInk', '#1f9d55', 0.5), (0.09, -0.004, 0.035 - i * 0.09), parent=check, coll=c, extrude=0.002, font=WD.F_BLACK) for i in range(2)]
    ph = WD.phone('Phone', c)
    scoop = W['scoop']; mugA, mugB = W['mugs']; chairA, chairB = W['chairs']; mem = W['mem']; leaflet = W['leaflet']
    divider = pen['divider']
    PX = WD.PX

    # ---------------- pen layout (inner x -0.78..1.48, y 2.55..3.45; pigs 0.42 x 0.25 at scale 0.75)
    for n in ('Pen.bottle',):
        o = bpy.data.objects.get(n)
        if o:
            for q in [o] + list(o.children_recursive): q.hide_render = True; q.hide_viewport = True
    for n in ('Pen.haypile', 'Pen.rack'):
        bpy.data.objects[n].location.x = 0.62 - PX + (bpy.data.objects[n].location.x if n == 'Pen.rack' else 0.0)
    hideA.location = (-0.5 - PX, 0.24, 0.012); hideA.rotation_euler = (0, 0, 0)
    HIDEB = V(-0.02, 3.24, FZ)
    BOWLS = {  # (A, B) world positions per segment; B is absent in L1-L3
        'S1': (V(0.12, 3.0, FZ), None), 'S4': (V(0.25, 2.95, FZ), V(0.78, 3.22, FZ)), 'S6': (V(-0.55, 2.8, FZ), V(0.1, 2.8, FZ))}
    def seg(t): return 'S1' if t < 15 else 'S4' if t < 28 else 'S6'
    CAR = V(1.12, 3.24, FZ)          # carriers sit in the pen's right end, door facing the front (-Y)
    car_h = 0.43
    def car_loc(t):
        if t < 15.0: return V(1.12, 3.24, K([(0, 1.0), (0.8, FZ)], t))
        return V(3.05, 3.55, 0.0)    # L7: the empty blue carrier waits on the floor by the side table
    def car2_loc(t): return V(1.12, 3.24, K([(28.33, 0.9), (29.0, FZ)], t))
    def latch(cl): return cl + V(0.22, 0.0, 0.405)
    def door_ang(t): return K([(3.95, 0.0), (4.35, -1.9)], t) if t < 15 else 0.0
    def car2_door(t): return K([(29.35, 0.0), (29.75, -1.9)], t)
    DIVX = 0.62
    def div_z(t): return K([(7.35, 0.42), (7.85, 0.0), (10.55, 0.0), (11.05, 0.45)], t)
    def div_post(t): return V(DIVX, 3.42, FZ + div_z(t) + 0.39)
    def scoop_loc(t):
        if t < 15.0 or t > 28: return V(-0.55, 2.44, 0.955)
        return V(K([(15.2, 0.45), (15.4, 0.25), (15.8, 0.25), (16.1, 0.75), (16.5, 0.6)], t), K([(15.2, 3.5), (15.4, 3.2), (16.1, 3.33), (16.5, 3.5)], t),
                 K([(15.2, 1.12), (15.4, 1.16), (15.8, 1.16), (16.1, 1.15), (16.5, 1.12)], t))
    def mem_loc(t):
        return V(K([(17.45, 2.2), (17.95, 1.98)], t), K([(17.45, 3.72), (17.95, 3.42)], t), K([(17.45, 1.05), (17.95, 0.86)], t))
    def need_loc(t):
        return V(K([(19.85, 2.2), (20.35, 2.0)], t), K([(19.85, 3.72), (20.35, 3.42)], t), K([(19.85, 1.08), (20.35, 0.81)], t))
    def leaf_loc(t):
        if t < 20.75: return V(2.1, 3.53, 0.727)
        return H.world_hand(t, 'R') + V(0, -0.03, 0.05) if t < 22.2 else V(2.1, 3.53, 0.727)
    mugA_home = V(-2.35, 1.9, 0.78); mugB_home = V(-1.6, 2.0, 0.78)
    def mugA_loc(t):
        return mugA_home + V(K([(32.15, 0.0), (32.6, 0.2), (33.3, 0.2), (33.6, 0.0)], t), K([(32.15, 0.0), (32.6, -0.1), (33.3, -0.1), (33.6, 0.0)], t),
                             K([(32.15, 0.0), (32.6, 0.4), (33.3, 0.4), (33.6, 0.0)], t))
    def chairB_loc(t): return V(-1.0, 2.02, 0)
    def mugB_loc(t):
        return mugB_home + V(K([(36.55, 0.0), (36.95, 0.2)], t), K([(36.55, 0.0), (36.95, -0.15)], t), K([(36.55, 0.0), (36.95, 0.3)], t))
    LIFT = V(0, 0, 0.035)   # hands rest on top of what they hold (mitten surface, not inside it)
    def REL(t, t0):          # after letting go, hands lift up and back over the prop before returning
        return V(0, K([(t0, 0.0), (t0 + 0.3, 0.25)], t), K([(t0, 0.0), (t0 + 0.3, 0.2)], t))

    hero_tr = dict(
        pos=[(0, (1.1, 3.9)), (4.5, (1.1, 3.9)), (4.75, (0.98, 4.04)), (5.0, (0.85, 3.95)), (15.0, (0.85, 3.9)), (15.1, (0.6, 3.9)), (16.6, (0.6, 3.9)), (16.85, (0.72, 4.08)), (17.05, (1.0, 4.1)),
             (17.45, (2.38, 3.95)), (28.0, (2.38, 3.95)), (28.1, (-2.7, 2.0))],
        heading=[(0, 0.0), (17.3, 0.0), (17.5, -0.45), (19.4, -0.45), (19.6, -0.3), (22.2, -0.3), (28.0, -0.3), (28.1, math.pi / 2)],
        lean=[(0, 0.28), (0.9, 0.28), (1.3, 0.05), (3.7, 0.05), (3.9, 0.22), (4.3, 0.22), (4.6, 0.05), (5.0, 0.2), (5.55, 0.2), (5.85, 0.05),
              (7.25, 0.05), (7.4, 0.25), (7.9, 0.2), (8.2, 0.05), (10.4, 0.05), (10.55, 0.25), (11.1, 0.2), (11.4, 0.05),
              (15.1, 0.25), (16.2, 0.25), (16.6, 0.05), (17.45, 0.1), (17.6, 0.28), (18.0, 0.25), (18.3, 0.08), (19.8, 0.08), (19.95, 0.28),
              (20.4, 0.25), (20.7, 0.25), (21.1, 0.08), (28.0, 0.08), (28.1, 0.0), (35.2, 0.0), (35.5, 0.1), (36.2, 0.1), (36.4, 0.0)],
        sit=[(0, 0.0), (28.0, 0.0), (28.1, 1.0)], seat_h=0.52,
        head=[(0, (-0.4, 0.0, -0.3)), (2.3, (-0.35, 0.15, -0.3)), (2.6, (-0.4, 0.1, -0.75)), (3.3, (-0.4, 0.0, -0.7)), (3.6, (-0.35, 0.0, 0.1)),
              (4.6, (-0.3, 0.0, -0.2)), (5.9, (-0.2, 0.0, -0.2)), (6.3, (-0.3, 0.0, -0.1)), (7.4, (-0.35, 0.0, -0.15)), (8.4, (-0.3, 0.15, -0.5)),
              (9.8, (-0.3, 0.1, -0.6)), (10.1, (-0.45, 0.0, -0.75)), (10.5, (-0.3, 0.0, -0.1)), (11.6, (-0.25, 0.0, -0.3)), (15.1, (-0.4, 0.0, -0.2)),
              (15.9, (-0.35, 0.0, 0.15)), (16.1, (-0.3, 0.25, 0.2)), (16.6, (-0.2, 0.2, 0.1)), (17.0, (0.0, 0.0, 0.3)), (17.6, (-0.35, 0.0, 0.0)),
              (18.1, (-0.45, 0.0, 0.0)), (18.7, (-0.3, 0.1, -0.6)), (19.4, (-0.3, 0.0, -0.5)), (20.0, (-0.35, 0.0, 0.0)), (20.6, (-0.25, 0.0, 0.0)),
              (21.0, (-0.35, 0.0, 0.0)), (21.6, (-0.15, 0.0, 0.5)), (22.1, (-0.3, 0.0, 0.6)), (28.0, (0.0, 0.0, 0.0)), (28.4, (0.0, 0.0, 0.0)),
              (30.0, (-0.1, 0.0, 0.0)), (32.2, (0.0, 0.0, 0.0)), (32.8, (0.05, 0.0, 0.0)), (33.15, (0.0, 0.0, -0.9)), (33.6, (0.0, 0.0, -0.7)),
              (33.9, (-0.05, 0.0, -0.9)), (35.0, (0.0, 0.0, -1.0)), (35.6, (0.0, 0.0, 0.0)), (36.2, (0.0, 0.0, 0.1))],
        mood=[(0, 'worried'), (3.9, 'smile'), (7.6, 'worried'), (10.9, 'smile'), (15.9, 'flat'), (16.4, 'worried'), (19.9, 'flat'), (21.0, 'smile'),
              (28.0, 'smile'), (32.9, 'flat'), (33.6, 'smile'), (34.9, 'o'), (35.1, 'smile')],
        brow=[(0, (0.5, 0.5)), (3.9, (0.0, 0.0)), (7.6, (0.6, 0.6)), (10.9, (0.0, 0.0)), (16.0, (0.8, 0.1)), (16.6, (0.0, 0.0)), (17.6, (0.5, 0.5)),
              (19.9, (0.0, 0.0)), (32.9, (0.0, 0.0)), (33.1, (0.9, 0.0)), (33.6, (0.0, 0.0)), (33.8, (0.7, 0.7)), (34.6, (0.0, 0.0))],
        eyes=[(0, 0.0), (17.9, 0.0), (18.1, 0.55), (18.5, 0.55), (18.7, 0.0), (32.95, 0.0), (33.1, 0.45), (33.5, 0.45), (33.6, 0.0)],
        hands={'R': [(0.0, 0.85, lambda t: car_loc(t) + V(-0.07, 0, car_h) + LIFT + REL(t, 0.8)), (5.0, 5.55, lambda t: V(0.6, 3.42, K([(5.0, 1.32), (5.55, 1.22)], t))),
                     (7.4, 7.85, div_post), (10.55, 11.05, div_post),
                     (15.1, 16.5, lambda t: scoop_loc(t) + V(0, 0.09, 0.04)), (17.5, 17.95, lambda t: mem_loc(t) + V(0, 0, 0.16)),
                     (19.7, 20.35, lambda t: need_loc(t) + V(0, 0, 0.12)), (20.75, 22.2, lambda t: V(2.1, K([(20.75, 3.56), (21.2, 3.7)], t), K([(20.75, 0.79), (21.2, 1.18)], t))),
                     (28.1, 31.9, lambda t: mugA_home + V(0.0, -0.11, 0.05)), (32.0, 33.6, lambda t: mugA_loc(t) + V(0.0, -0.11, 0.05)), (36.1, 40, lambda t: V(-2.3, 1.72, 0.865)),
                     (33.7, 36.0, lambda t: V(K([(33.7, -2.4), (34.8, -2.3)], t), K([(33.7, 1.72), (34.8, 1.62)], t), K([(33.7, 1.26), (34.8, 1.3)], t)))],
               'L': [(0.0, 0.85, lambda t: car_loc(t) + V(0.07, 0, car_h) + LIFT + REL(t, 0.8)), (3.85, 4.45, lambda t: latch(CAR) + LIFT + V(0, K([(3.55, 0.2), (3.85, 0.0), (4.2, 0.0), (4.45, 0.25)], t), K([(3.55, 0.25), (3.85, 0.0), (4.2, 0.0), (4.45, 0.18)], t))),
                     (5.0, 5.55, lambda t: V(0.76, 3.42, K([(5.0, 1.32), (5.55, 1.22)], t))), (28.1, 40, lambda t: V(-2.38, 2.2, 0.865))]})
    H = D.Human(hero, **hero_tr)
    work_tr = dict(pos=[(0, (1.1, 3.9))], heading=[(0, 0.0), (29.9, 0.0), (30.2, -0.2)],
                   lean=[(0, 0.28), (29.0, 0.28), (29.2, 0.22), (29.6, 0.22), (29.9, 0.05)],
                   head=[(0, (-0.4, 0, 0.0)), (29.9, (-0.4, 0, 0.0)), (30.3, (-0.3, 0.0, -0.3)), (31.4, (-0.35, 0.0, -0.3)), (31.9, (-0.25, 0.0, -0.7))],
                   mood=[(0, 'smile')],
                   hands={'R': [(28.33, 29.0, lambda t: car2_loc(t) + V(-0.07, 0, car_h) + LIFT + REL(t, 28.95)), (30.05, 37.5, lambda t: V(0.98, 3.52, 1.2))],
                          'L': [(28.33, 29.0, lambda t: car2_loc(t) + V(0.07, 0, car_h) + LIFT + REL(t, 28.95)), (29.2, 29.8, lambda t: latch(CAR) + LIFT + V(0, K([(29.55, 0.0), (29.8, 0.25)], t), K([(29.55, 0.0), (29.8, 0.18)], t))),
                                (30.3, 31.5, lambda t: V(1.12 + 0.04 * math.sin(t * 9), 3.5, 1.24 + 0.03 * math.cos(t * 9)))]})
    WK = D.Human(worker, **work_tr)
    fr_tr = dict(pos=[(0, (-0.2, 0.6)), (34.3, (-0.2, 0.6)), (35.2, (-1.0, 1.45)), (35.5, (-1.0, 1.45)), (36.0, (-1.0, 1.97))],
                 heading=[(0, -2.36), (35.1, -2.36), (35.4, 0.0)], sit=[(0, 0.0), (35.55, 0.0), (36.0, 1.0)], seat_h=0.52,
                 head=[(0, (0, 0, 0.4)), (35.4, (0, 0, 0.2)), (36.2, (0, 0, -0.9)), (37.0, (0.0, 0, -1.0))], mood=[(0, 'smile')],
                 hands={'R': [(35.75, 36.15, lambda t: V(-1.38, 1.95, 0.865)), (36.4, 37.5, lambda t: mugB_loc(t) + V(0.11, 0.0, 0.05))]})
    FRD = D.Human(friend, **fr_tr)

    # ---------------- pigs (roots >= 0.27 m from bowl centres, >= 0.5 m nose-to-nose, clear of hides/carriers)
    PIP = dict(pos=[(0, (0.62, 2.9)), (2.6, (0.62, 2.9)), (3.3, (0.45, 2.8)), (5.4, (0.45, 2.8)), (6.2, (0.4, 2.92)), (6.95, (0.4, 2.92)),
                    (7.3, (0.33, 3.1)), (7.9, (0.33, 3.1)), (8.3, (0.33, 2.75)), (8.7, (-0.3, 2.75)), (9.0, (-0.05, 2.75)), (9.35, (-0.45, 2.78)),
                    (11.0, (-0.45, 2.78)), (11.4, (-0.4, 2.75)), (15.1, (-0.02, 2.95)), (16.8, (-0.02, 2.95)), (17.6, (-0.02, 2.78)), (28.0, (-0.02, 2.78)),
                    (28.2, (-0.5, 2.85)), (29.6, (-0.5, 2.85)), (30.3, (-0.28, 2.8)), (40, (-0.28, 2.8))],
               head=[(0, math.pi / 2), (2.6, math.pi / 2), (2.9, 0.6), (3.3, 0.3), (5.4, 0.6), (6.2, math.pi / 2), (6.95, math.pi / 2), (7.3, 2.2), (7.9, 2.2),
                     (8.0, 1.0), (8.25, -1.3), (8.4, -1.57), (8.75, 1.57), (9.05, -1.57), (9.4, 1.3), (11.0, 1.3), (11.3, 1.57), (15.1, 1.57), (16.8, 1.57),
                     (17.1, math.pi), (28.0, math.pi), (28.2, 0.3), (29.6, 0.3), (30.0, 1.2), (30.3, -1.57), (36.0, -1.57), (36.3, -0.5), (40, -0.5)],
               sniff=[(0, 1.0), (2.5, 1.0), (3.0, 0.6), (6.2, 0.6), (6.3, 1.0), (6.9, 1.0), (7.1, 0.0), (7.9, 0.0), (8.0, 1.0), (9.2, 1.0), (9.3, 0.0),
                      (11.0, 0.0), (11.1, 1.0), (12.0, 0.3), (17.5, 0.3), (17.6, 1.0), (19.9, 1.0), (20.2, 0.3), (36.0, 0.3), (36.2, 1.0), (40, 1.0)],
               eat=[(0, 0.0), (7.3, 0.0), (7.45, 1.0), (7.85, 1.0), (7.95, 0.0), (15.1, 0.0), (15.3, 1.0), (16.7, 1.0), (16.85, 0.0), (30.3, 0.0),
                    (30.5, 1.0), (35.9, 1.0), (36.0, 0.0)],
               squash=[(0, 0.0), (9.3, 0.0), (9.5, -0.8), (11.0, -0.8), (11.2, 0.0)],
               blink=[(0, 0.0), (9.3, 0.0), (9.5, 0.55), (11.0, 0.55), (11.15, 0.0)],
               hop=[(0, 0.0), (11.7, 0.0), (11.75, 0.7), (12.4, 0.7), (12.45, 0.0), (31.0, 0.0), (31.05, 0.6), (31.6, 0.6), (31.65, 0.0)],
               look=[(0, 0.0), (10.0, 0.0), (10.4, 0.5), (11.0, 0.5), (11.3, 0.0)])
    BRU = dict(pos=[(0, (1.12, 3.24)), (4.3, (1.12, 3.24)), (4.95, (1.12, 2.88)), (5.6, (0.95, 2.75)), (6.2, (0.92, 2.92)), (6.95, (0.92, 2.92)),
                    (7.3, (0.95, 2.82)), (10.95, (0.95, 2.82)), (11.6, (0.12, 2.75)), (40, (0.12, 2.75))],
               head=[(0, -1.57), (4.2, -1.57), (4.45, 0.0), (4.95, 0.0), (5.3, -1.57), (5.6, -1.57), (6.2, -math.pi / 2), (6.95, -math.pi / 2), (7.3, 0.6), (10.95, -0.9),
                     (11.2, -1.57), (40, -1.57)],
               sniff=[(0, 0.4), (6.3, 1.0), (6.9, 1.0), (7.1, 0.0), (8.5, 0.0), (8.7, 0.8), (40, 0.8)],
               eat=[(0, 0.0), (7.3, 0.0), (7.45, 1.0), (10.9, 1.0), (11.0, 0.0)],
               hop=[(0, 0.0), (11.75, 0.0), (11.8, 0.7), (12.4, 0.7), (12.45, 0.0)])
    LUL = dict(pos=[(0, (1.12, 3.24)), (29.7, (1.12, 3.24)), (30.3, (1.12, 2.8)), (31.0, (0.37, 2.8)), (40, (0.37, 2.8))],
               head=[(0, -1.57), (29.6, -1.57), (29.8, 0.0), (30.3, 0.0), (30.6, -1.57), (40, -1.57)],
               sniff=[(0, 0.6), (30.7, 1.0), (31.0, 0.3), (40, 0.3)], eat=[(0, 0.0), (31.0, 0.0), (31.2, 1.0), (40, 1.0)],
               hop=[(0, 0.0), (31.05, 0.0), (31.1, 0.6), (31.6, 0.6), (31.65, 0.0)])
    pip.root.scale = bruno.root.scale = lulu.root.scale = (0.75,) * 3

    def pig_key(pig, tr, f, t, base=None):
        st = D.pig_state(t, tr['pos'], tr['head'], {k: v for k, v in tr.items() if k not in ('pos', 'head')}, z=FZ)
        if base is not None: st['pos'] = tuple(base)
        pig.pose(f, t, st)

    def frame_fn(f, t):
        H.key(f, t)
        D.vis(worker.root, f, t >= 28.3); D.vis(friend.root, f, t >= 34.2)
        if t >= 28.3: WK.key(f, t)
        if t >= 34.2: FRD.key(f, t)
        D.vis(bruno.root, f, t < 15.0); D.vis(lulu.root, f, t >= 28.3)
        if t < 15.0:
            cl = car_loc(t)
            pig_key(bruno, BRU, f, t, (cl.x, cl.y, cl.z + 0.03) if t < 4.3 else None)
        pig_key(pip, PIP, f, t)
        if t >= 28.3:
            cl = car2_loc(t)
            pig_key(lulu, LUL, f, t, (cl.x, cl.y, cl.z + 0.03) if t < 29.7 else None)
        cl = car_loc(t); place(car['root'], f, cl); carrier_door(car, f, door_ang(t)); D.vis(car['root'], f, t < 15.0 or 19.0 < t < 28.0)
        cl2 = car2_loc(t); place(car2['root'], f, cl2); carrier_door(car2, f, car2_door(t)); D.vis(car2['root'], f, t >= 28.3)
        place(hideB, f, HIDEB, (0, 0, 0)); D.vis(hideB, f, True)
        place(divider, f, V(DIVX - PX, 0, div_z(t))); D.vis(divider, f, 7.3 < t < 11.1)
        pg = card['pages']
        fl = ([K([(6.3, 0.0), (6.6, 1.0)], t), K([(7.5, 0.0), (7.8, 1.0)], t), K([(10.6, 0.0), (10.9, 1.0)], t), K([(19.95, 0.0), (20.3, 1.0)], t), 0.0]
              if t < 28.0 else [1.0, 1.0, 1.0, 0.0, 0.0])
        for p_, a_ in zip(pg, fl): flip(p_, f, a_)
        flip(cal['pages'][0], f, K([(15.25, 0.0), (15.6, 1.0)], t) if t < 28 else 1.0)
        bA, bB = BOWLS[seg(t)]
        place(bowlA, f, bA - pen['root'].location)
        place(bowlB, f, (bB if bB else V(0.9, 2.95, FZ)) - pen['root'].location); D.vis(bowlB, f, bB is not None)
        fb = K([(15.85, 0.05), (16.15, 1.0)], t) if 15 <= t < 28 else 1.0
        foodB.scale = (max(0.05, fb),) * 3; foodB.keyframe_insert('scale', frame=f); D.vis(foodB, f, bB is not None and fb > 0.06)
        place(scoop, f, scoop_loc(t), (0.35 if 15.35 < t < 16.15 else 0.0, 0, 0))
        place(mem, f, mem_loc(t) if t < 28 else V(1.98, 3.42, 0.86)); D.vis(mem, f, t > 16.9)
        place(need, f, need_loc(t), (0, 0, -0.2)); D.vis(need, f, 19.6 < t < 28.0)
        place(leaflet, f, leaf_loc(t), (WD.math.radians(-88) if t < 20.75 else 0.0, 0, 0)); D.vis(leaflet, f, t < 28.0)
        place(mugA, f, mugA_loc(t)); place(mugB, f, mugB_loc(t)); place(chairB, f, chairB_loc(t))
        hp = H.world_hand(t, 'R') + V(0, -0.075, 0.05)
        place(ph['root'], f, hp, (0, 0, -0.35)); ph['root'].scale = (1.7,) * 3; D.vis(ph['root'], f, 33.65 < t < 36.1)
        D.vis(ph['screens'][0], f, 33.65 < t < 34.8); D.vis(ph['screens'][1], f, 34.8 <= t < 36.1)
        place(check, f, V(0.98, 3.48, 1.25), (WD.math.radians(-15), 0, 0.2)); D.vis(check, f, t > 30.05)
        D.vis(ticks[0], f, t > 30.55); D.vis(ticks[1], f, t > 31.05)
        pd = W['clock']['pend']; pd.rotation_euler = (0, 0.3 * math.sin(t * 4.4), 0); pd.keyframe_insert('rotation_euler', frame=f)

    cam = C.make_camera('Cam', lens=28, fstop=2.8)
    CUT = 0.001
    CAMS = [  # (t, eye, target, lens); duplicate times 1 ms apart = a cut
        (0.0, (0.5, 1.75, 1.3), (0.85, 3.1, 1.2), 28), (1.8, (0.55, 1.65, 1.35), (0.9, 3.15, 1.22), 28),
        (2.6, (0.0, 1.0, 1.85), (0.4, 3.1, 1.3), 26), (3.6, (0.6, 1.3, 1.65), (0.95, 3.1, 1.15), 28), (4.4, (0.85, 1.45, 1.5), (1.1, 3.1, 1.05), 30),
        (5.6, (1.45, 1.35, 1.5), (0.8, 3.3, 1.3), 28), (7.3, (1.05, 1.2, 1.55), (0.7, 3.3, 1.25), 28),
        (7.45 - CUT, (1.04, 1.2, 1.55), (0.7, 3.3, 1.25), 28), (7.45, (-0.3, 1.45, 1.25), (-0.1, 3.0, 0.92), 30), (9.9, (-0.25, 1.8, 1.15), (-0.2, 3.0, 0.88), 30),
        (9.95, (0.6, 2.3, 1.75), (0.85, 3.9, 1.6), 36), (10.9, (0.2, 1.7, 1.75), (0.6, 3.4, 1.35), 30),
        (11.6, (0.1, 1.3, 1.6), (0.3, 3.0, 1.05), 28), (12.43, (0.05, 1.15, 1.65), (0.35, 3.0, 1.05), 28)]
    CAM4 = [(15.2, (-1.0, 1.3, 1.75), (-1.45, 5.2, 1.6), 30), (15.6, (-0.9, 1.3, 1.75), (-1.3, 5.2, 1.55), 30), (16.4, (0.3, 1.35, 1.7), (0.5, 3.3, 1.2), 28),
            (17.0, (1.0, 1.6, 1.75), (1.75, 3.7, 1.25), 28), (17.95 - CUT, (1.1, 1.7, 1.75), (1.85, 3.65, 1.2), 28),
            (17.95, (1.75, 2.55, 1.7), (2.3, 3.9, 1.45), 32), (18.75, (1.72, 2.5, 1.68), (2.3, 3.9, 1.42), 32),
            (18.75 + CUT, (0.3, 1.45, 1.3), (0.0, 3.1, 0.95), 30), (19.75, (0.05, 1.6, 1.25), (-0.02, 3.1, 0.92), 30),
            (19.75 + CUT, (1.6, 2.1, 1.6), (2.1, 3.6, 1.15), 30), (22.1, (1.85, 2.2, 1.65), (2.3, 3.8, 1.3), 32)]
    CAM6 = [(28.33, (1.0, 1.6, 1.6), (1.05, 3.4, 1.2), 30), (29.4, (1.0, 1.5, 1.35), (1.0, 2.95, 0.95), 32), (30.0, (0.9, 1.55, 1.35), (0.8, 2.9, 0.95), 32),
            (30.9, (0.7, 2.55, 1.9), (0.98, 3.48, 1.3), 35), (31.65, (0.72, 2.6, 1.9), (0.98, 3.48, 1.3), 35),
            (31.65 + CUT, (0.2, 1.3, 1.4), (0.0, 2.9, 0.95), 28), (33.2, (-1.85, -0.5, 1.6), (-1.75, 2.3, 0.98), 18), (33.7 - CUT, (-1.86, -0.52, 1.6), (-1.76, 2.3, 0.98), 18),
            (33.7, (-1.95, 0.75, 1.5), (-2.55, 2.0, 1.25), 26), (34.9, (-2.0, 0.65, 1.5), (-2.5, 2.0, 1.25), 26),
            (34.9 + CUT, (-1.8, -0.6, 1.62), (-1.7, 2.3, 0.98), 18), (37.4, (-1.6, -0.65, 1.6), (-1.65, 2.35, 0.98), 18)]
    def cam_at(t):
        tr = CAMS if t < 15 else CAM4 if t < 28 else CAM6
        eye = K([(x[0], V(x[1])) for x in tr], t); tgt = K([(x[0], V(x[2])) for x in tr], t); lens = K([(x[0], float(x[3])) for x in tr], t)
        return eye, tgt, lens
    FOCUS = lambda t: cam_at(t)[1]

# ============================================================== SHOP
else:
    W = WD.build_shop(); c = W['coll']
    core.compositor(bloom=0.35, threshold=1.0, vignette=0.3, saturation=1.12, mist_fog=dict(color=(1.0, 0.88, 0.74), strength=0.22, start=2.5, depth=14))
    ceil = bpy.data.materials.get('Kit.ceil')
    if ceil:
        ceil.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2
    for i, x in enumerate((2.1, 3.2)): pendant(f'ShopPend{i}', (x, 2.2, 2.45), c, energy=150)
    core.spot('DispSpot', (2.2, 3.2, 3.0), (35, 0, 180), energy=380, color=(1.0, 0.85, 0.65), size_deg=60, blend=0.6)
    aim_sun((0.3, 0.6, -0.5), 1.5, (1.0, 0.85, 0.7))
    hero = hero_bean(); worker = worker_bean()
    pip = GP.GuineaPig('Pip', 'cream_cocoa', c, scale=0.75); lulu = GP.GuineaPig('Lulu', 'ginger_white', c, scale=0.75)
    av = W['aviary']; fb = W['bowl']; cover = W['cover']; IP = W['intro']; cards = W['cards']; sleeve = W['sleeve']
    scar = W['carrier']; hcar = W['home_carrier']
    IZ = 0.72 + 0.012
    sh = av['shutter']; AV = av['root'].location.copy()
    cover0 = cover.location.copy()
    def shut(t): return K([(13.3, 1.0), (13.85, 0.08)], t)
    def cov(t): return K([(14.05, 1.0), (14.6, 0.3)], t)
    CT = 1.114  # counter top
    HOVER = 0.11  # hand centre above a card lying on the counter
    def card_loc(key, t):
        if key == 'pip':
            return V(K([(22.4, 2.7), (23.0, 2.3)], t), K([(22.4, 2.58), (23.0, 2.48)], t), CT)
        i = {'c1': 0, 'c2': 1, 'c3': 2}[key]
        x = K([(24.3, 3.05), (24.95, 2.6 + 0.28 * i)], t); y = K([(24.3, 2.6), (24.95, 2.48)], t)
        p = V(x, y, CT + 0.002 * i)
        if key == 'c1':
            p = p.lerp(V(3.12, 2.52, CT + 0.004), K([(27.1, 0.0), (27.55, 1.0)], t))
        return p
    def pipcard(t):
        return card_loc('pip', t).lerp(V(3.12, 2.52, CT + 0.006), K([(27.1, 0.0), (27.5, 1.0)], t))
    def sleeve_rot(t): return K([(27.6, -90.0), (28.0, -12.0)], t)
    hero_tr = dict(pos=[(0, (0.95, 4.2)), (16, (0.95, 4.2)), (16.1, (1.15, 2.2))],
                   heading=[(0, 1.05), (16, 1.05), (16.1, math.pi / 2), (26.0, math.pi / 2), (26.3, 1.1)],
                   lean=[(0, 0.0), (24.9, 0.0), (25.1, 0.08), (25.6, 0.08), (25.8, 0.0)], crouch=[(0, 0.0), (26.2, 0.0), (26.5, 0.15), (27.1, 0.15), (27.4, 0.0)],
                   head=[(0, (-0.05, 0, 0.6)), (13.1, (0.05, 0, 0.7)), (13.9, (0.05, 0, 0.3)), (14.4, (0.0, 0, -0.2)), (16.1, (-0.3, 0, 0.0)),
                         (23.2, (-0.35, 0, 0.0)), (24.5, (-0.4, 0, 0.2)), (25.8, (-0.2, 0, -0.1)), (26.3, (-0.25, 0, 0.0)), (27.4, (-0.1, 0, 0.6)),
                         (28.4, (-0.1, 0, 0.6))],
                   mood=[(0, 'smile'), (13.6, 'o'), (13.9, 'smile'), (22.1, 'worried'), (25.3, 'smile')], brow=[(0, (0, 0)), (13.5, (0.8, 0.8)), (14.0, (0, 0))],
                   hands={'R': [(25.0, 25.8, lambda t: V(1.58, 2.25, 1.36))]})
    work3 = dict(pos=[(0, (2.05, 4.25)), (16, (2.05, 4.25)), (16.1, (2.65, 3.08))], heading=[(0, -0.3), (13.0, -1.0), (13.9, -1.0), (14.05, 0.4), (14.8, 0.4), (15.1, 0.0), (16.1, 0.0)],
                 lean=[(0, 0.0), (13.2, 0.0), (13.4, 0.2), (13.9, 0.15), (14.1, 0.05), (16.1, 0.2), (28.4, 0.2)],
                 head=[(0, (-0.1, 0, -0.5)), (13.2, (-0.15, 0, -0.6)), (13.9, (0.0, 0, 0.3)), (14.6, (0.0, 0, 0.5)), (14.9, (0.0, 0, -0.6)),
                       (16.1, (-0.4, 0, 0.0)), (25.7, (-0.3, 0, 0.0)), (26.0, (0.1, 0, -0.3)), (27.0, (-0.4, 0, 0.0))],
                 mood=[(0, 'smile')],
                 hands={'R': [(13.15, 13.85, lambda t: AV + V(0.33, -0.36, 0.06 + 0.85 * (1 - shut(t)) + 0.04)), (22.2, 23.0, lambda t: pipcard(t) + V(0, 0, HOVER))],
                        'L': [(14.15, 14.6, lambda t: V(2.36, 4.47, cover0.z - 0.475 + 0.95 * (1 - cov(t)) + 0.03)), 
                              (24.2, 24.95, lambda t: card_loc('c3', t) + V(0.0, 0.05, HOVER)), (27.0, 27.6, lambda t: card_loc('c1', t) + V(0.04, 0, HOVER))]})
    H = D.Human(hero, **hero_tr); WK = D.Human(worker, **work3)
    PIPS = dict(pos=[(0, (3.35, 0.6)), (26.1, (3.35, 0.6)), (26.8, (3.48, 0.72)), (40, (3.48, 0.72))],
                head=[(0, 1.0), (26.1, 1.0), (26.8, 1.57), (40, 1.57)], sniff=[(0, 0.5), (26.0, 1.0), (40, 1.0)],
                hop=[(0, 0.0), (27.2, 0.0), (27.25, 0.7), (28.1, 0.7), (28.2, 0.0)])
    LULS = dict(pos=[(0, (4.05, 0.88)), (26.0, (4.05, 0.88)), (26.7, (4.0, 0.74)), (40, (4.0, 0.74))],
                head=[(0, -1.57), (40, -1.57)], sniff=[(0, 0.4), (26.6, 1.0), (40, 1.0)],
                hop=[(0, 0.0), (27.3, 0.0), (27.35, 0.7), (28.1, 0.7), (28.2, 0.0)])

    for n in ('SH.aisle0', 'SH.aisle1', 'IntroPen.haypile', 'IntroPen.rack', 'IntroPen.bottle', 'IntroPen.divider'):
        o = bpy.data.objects.get(n)
        if o:
            for q in [o] + list(o.children_recursive): q.hide_render = True
    def frame_fn(f, t):
        H.key(f, t); WK.key(f, t)
        s_ = shut(t); sh.scale = (1, 1, s_); sh.location.z = 0.85 * (1 - s_); sh.keyframe_insert('scale', frame=f); sh.keyframe_insert('location', frame=f)
        v_ = cov(t); cover.scale = (1, 1, v_); cover.location = cover0 + V(0, 0, 0.475 * (1 - v_)); cover.keyframe_insert('scale', frame=f)
        cover.keyframe_insert('location', frame=f)
        for i, b in enumerate(W['birds']):
            p0, p1 = av['perches'][i]
            u = 0.5 + 0.35 * math.sin(t * 0.9 + i * 2.0)
            bl = AV + V(p0).lerp(V(p1), u)
            PT.bird_pose(b, f, t, bl, heading=0.3 * math.sin(t * 0.7 + i), hop=1.0 if s_ < 0.3 and i == 0 else 0.0,
                         flap=1.0 if (s_ < 0.4 and 0 < (t * 0.8 + i) % 2.0 < 0.35) else 0.0)
        for i, fd in enumerate(W['fish']):
            ang = t * (0.9 + 0.2 * i) + i * math.pi
            cen = fb['root'].location + fb['swim_centre'] + V(0, 0, 0.06 * math.sin(t + i) - 0.05 * i)
            r = fb['swim_r'] * (0.8 + 0.15 * i)
            PT.fish_pose(fd, f, t, cen + V(math.cos(ang) * r, math.sin(ang) * r * 0.75, 0), ang + math.pi)
        PT.bowl_anim(fb, f, t)
        # cards + sleeve
        place(cards['pip'], f, pipcard(t)); D.vis(cards['pip'], f, 22.3 < t < 27.55)
        for k in ('c1', 'c2', 'c3'):
            place(cards[k], f, card_loc(k, t)); D.vis(cards[k], f, 24.25 < t and not (k == 'c1' and t > 27.6))
        place(sleeve, f, V(3.12, 2.52, CT + 0.004), (math.radians(sleeve_rot(t)), 0, 0)); D.vis(sleeve, f, t > 22.0)
        # intro pen: Pip waits, Lulu comes out of the service carrier
        place(hcar['root'], f, V(0.65, 1.4, 0.0), (0, 0, 0.4))
        place(scar['root'], f, V(4.05, 0.88, IZ), (0, 0, -math.pi / 2)); carrier_door(scar, f, K([(25.9, 0.0), (26.25, -1.9)], t))
        D.vis(pip.root, f, t > 16); D.vis(lulu.root, f, t > 16)
        for pig, tr in ((pip, PIPS), (lulu, LULS)):
            st = D.pig_state(t, tr['pos'], tr['head'], {k: v for k, v in tr.items() if k not in ('pos', 'head')}, z=IZ)
            pig.pose(f, t, st)

    cam = C.make_camera('Cam', lens=28, fstop=2.8)
    CAM3 = [(12.43, (0.3, 0.6, 2.6), (2.0, 4.8, 1.3), 24), (13.2, (1.25, 2.6, 1.85), (1.4, 4.6, 1.35), 18), (15.2, (2.5, 2.7, 1.75), (2.55, 4.6, 1.3), 20)]
    CAM5 = [(22.1, (2.35, -0.2, 2.05), (1.7, 2.25, 1.2), 22), (24.2, (2.4, -0.05, 2.0), (1.8, 2.25, 1.15), 22), (25.0, (3.05, 1.35, 1.85), (2.75, 2.5, 1.2), 28), (25.5, (3.0, 1.45, 1.82), (2.7, 2.5, 1.2), 28), (25.501, (3.75, -0.55, 1.25), (3.72, 0.85, 0.85), 30), (26.4, (3.7, -0.6, 1.3), (3.75, 0.85, 0.85), 30),
            (26.9, (3.0, -0.8, 1.6), (3.3, 1.3, 1.0), 24), (28.33, (2.3, -1.05, 1.95), (2.4, 1.7, 1.1), 20)]
    FOCUS = lambda t: V(1.9, 4.9, 1.3) if t < 16 else (V(3.8, 0.9, 0.85) if 25.9 < t < 26.8 else V(2.6, 2.2, 1.15))
    def cam_at(t):
        tr = CAM3 if t < 16 else CAM5
        eye = K([(x[0], V(x[1])) for x in tr], t); tgt = K([(x[0], V(x[2])) for x in tr], t); lens = K([(x[0], float(x[3])) for x in tr], t)
        return eye, tgt, lens

# ============================================================== bake + render
for f in frames:
    t = tt(f)
    frame_fn(f, t)
    eye, tgt, lens = cam_at(t)
    eye = eye + C.handheld(t, amp=0.006)
    cam.location = eye; cam.rotation_euler = C.look_rotation(eye, tgt); cam.data.lens = lens
    cam.data.dof.focus_distance = max(0.3, (FOCUS(t) - eye).length)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.keyframe_insert('lens', frame=f); cam.data.dof.keyframe_insert('focus_distance', frame=f)
for act in bpy.data.actions:
    for fc in core._fcurves(act):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if fc.data_path in ('hide_render', 'hide_viewport') else 'LINEAR'
print(f'[film] {loc} build+bake {time.time() - T0:.1f}s for {len(frames)} frames')

if a.brand:
    objs = [bpy.data.objects[n] for n in ('Hero.brand', 'BrandSign.txt') if n in bpy.data.objects]
    C.assert_brand(objs, cam, frames, FPS)
s = bpy.context.scene
os.makedirs(a.out, exist_ok=True)
if a.check:
    if os.environ.get('DBG'): exec(open(os.environ['DBG']).read())
    if a.overlap: exec(open(os.path.join(HERE, '..', 'qa', 'overlap.py')).read())
elif a.stills:
    for f in frames:
        core.render_still(os.path.join(a.out, f'{a.tag}_{f:04d}.png'), f)
elif a.anim:
    s.frame_start, s.frame_end = a.start, a.end
    s.render.filepath = os.path.join(a.out, 'f_')
    bpy.ops.render.render(animation=True)
print(f'[film] total {time.time() - T0:.1f}s')
