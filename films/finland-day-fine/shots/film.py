"""Finland: The Day Fine (Sticky Tales, Blender). One script, two sets:
  street (frames 1-179 and 390-1223): a clean Nordic birch-lined street, police stop of a student's scooter and
          an executive's convertible, receipt gag, the 2002 case file on the hood, equal-days demo, share gag.
  office (frames 180-389): police desk explanation of the day fine (folder, FIXED PRICE stamp, day tabs, income stacks).
Frame f (1-based) = voice time (f-1)/30 s (board frames are f-1).

renderq contract:  Blender -b -P films/finland-day-fine/shots/film.py -- --preset preview --anim --start A --end B --out DIR
stills:            Blender -b -P films/finland-day-fine/shots/film.py -- --preset preview --stills 30,120 --out DIR --tag v1
"""
import sys, os, math, time, random, argparse, json
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(FILM, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender'))
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
from lib import core, materials as M, library as LIB, bean as B, camera as C, props as P, vehicles as V, ink as INK
from lib import cast as CAST, nordic as N, paperwork as PW, keypose as KP
from lib.actions import STAND

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--preset', default='preview'); ap.add_argument('--anim', action='store_true')
ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=1223)
ap.add_argument('--out', default=os.path.join(FILM, 'review', 'stills')); ap.add_argument('--stills', default='')
ap.add_argument('--tag', default='v1'); ap.add_argument('--width', type=int, default=0)
ap.add_argument('--save', default=''); ap.add_argument('--brandcheck', action='store_true'); ap.add_argument('--clipcheck', action='store_true'); ap.add_argument('--overlap', type=int, default=0)
a = ap.parse_args(argv)

FPS, TOTAL = 30, 1223
OFFICE = (180, 389)
LIB.EXTRA_DIRS.append(os.path.join(REPO, 'films', '_blender-pilot', 'downloads'))
POSTER = os.path.join(FILM, 'assets', 'sticky-tales-poster.png')
T0 = time.time()

def tf(f): return (f - 1) / FPS
def fr(t): return int(round(t * FPS)) + 1
ease = core.ease_in_out
K = core.keys

# =============================================================== shared: cast
def make_cast(coll):
    hero = CAST.cast('Exec', 'hero', hair='crop', hair_color='#2b1b14', hat='', coll=coll, expression='smirk',
                     overrides=dict(tee='#1d5d63', outer='#5e2a5f', outer_print=None, chain=False, pants='#2a2d3a'))
    stu = CAST.cast('Student', 'student', hair='curly', hair_color='#3a2618', coll=coll, expression='smile',
                    overrides=dict(tee='#f1e7d2', outer='#d9a136', outer_print=None, pants='#3a4a78'))
    cop = CAST.cast('Officer', 'cop', coll=coll, expression='flat', overrides=dict(tee='#8d96a0', outer='#23324f'))
    # student ID badge on a lanyard (STUDENT label)
    bt = stu.torso; h = stu.s['torso_h']; d = stu.s['torso_d']
    P.box('Stu.badge', (0.15, 0.01, 0.1), (0.07, -d - 0.04, h * 1.15), M.principled('BadgeW', '#ffffff', rough=0.5), bt, coll, bevel=0.005,
          rot=(math.radians(8), 0, 0))
    P.text('Stu.badget', 'STUDENT', 0.026, M.principled('BadgeT', '#1f5aa6', rough=0.5), (0.07, -d - 0.047, h * 1.15), parent=bt, coll=coll,
           extrude=0.0005, font=N.FONT_B, rot=(math.radians(98), 0, 0))
    bag = P.box('Stu.bag', (0.34, 0.16, 0.4), (0, d + 0.1, h * 1.0), M.principled('BagM', '#3b6ea5', rough=0.6), bt, coll, bevel=0.05)
    B.outline(bag, 0.012)
    return hero, stu, cop


def printer(coll):
    g = bpy.data.objects.new('Printer', None); core.link(g, coll)
    P.box('Printer.b', (0.2, 0.09, 0.13), (0, 0, 0), M.principled('PrinterM', '#2a2d33', rough=0.4, coat=0.4), g, coll, bevel=0.02)
    P.box('Printer.s', (0.16, 0.092, 0.02), (0, -0.005, 0.03), M.emissive('PrinterScr', '#7fe0ff', 2.0, base='#112233'), g, coll)
    return g


def ticket(name, amount, coll, w=0.34, h=0.46, col='#c0392b', head='SPEEDING', sub='FINE'):
    return PW.slip(name, w, h, [(head, 0.045, '#20242a', h * 0.32), (sub, 0.04, '#5a6270', h * 0.2), (amount, 0.115 if len(amount) < 5 else 0.075, col, -0.02),
                                ('POLICE', 0.03, '#5a6270', -h * 0.36)], coll, border='#1f5aa6')


def bake_linear():
    for act in bpy.data.actions:
        for fc in core._fcurves(act):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'


def hand_fn(actor, side):
    return lambda t: actor.hand_matrix(t, side)


def torso_fn(actor, local):
    def f(t):
        R, p = actor.root_matrix(t)
        return R @ Euler(p['torso']).to_matrix().to_4x4() @ Matrix.Translation(Vector(local))
    return f

# =============================================================== camera helpers
def cam_track(keys_eye, keys_tgt, lens_keys=None):
    def move(t):
        return K(keys_eye, t), K(keys_tgt, t), 0.0, (K(lens_keys, t) if lens_keys else None)
    return move


def render_frames(frames, cam):
    s = bpy.context.scene
    os.makedirs(a.out, exist_ok=True)
    if a.stills:
        for f in frames:
            t1 = time.time(); core.render_still(os.path.join(a.out, f'{a.tag}_f{f:04d}.png'), f)
            print(f'[still] {f} {time.time() - t1:.1f}s', flush=True)
    if a.anim:
        s.frame_start, s.frame_end = min(frames), max(frames)
        s.render.filepath = os.path.join(a.out, 'f_')
        bpy.ops.render.render(animation=True)


def poster_visibility(obj, cam, frames, min_h=0.04):
    """Poster image plane (front = local -Y): in frame, >= min_h of frame tall, facing camera, unoccluded centre."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene; ok = []
    for f in frames:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cp = cam.matrix_world.translation
        x0, y0, x1, y1, z = C.screen_box(obj, cam)
        if z <= 0 or x0 < 0 or x1 > 1 or y0 < 0 or y1 > 1 or (y1 - y0) < min_h: continue
        n = (obj.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        c = obj.matrix_world.translation
        if n.dot((cp - c).normalized()) < 0.3: continue
        hit, loc, nor, idx, ho, mx = s.ray_cast(dg, cp, (c - cp).normalized(), distance=(c - cp).length + 0.05)
        if hit and ho is not None and ho != obj and (loc - c).length > 0.1: continue
        ok.append(f)
    run = best = 0; prev = None
    for f in ok:
        run = run + 1 if prev is not None and f == prev + 1 else 1; best = max(best, run); prev = f
    return best / FPS, ok

# =============================================================== STREET
def build_street(frames):
    s = bpy.context.scene
    world = core.collection('World'); env = core.collection('Env')
    sky = LIB.hdri('kloofendal_43d_clear_puresky')
    core.hdri_world(sky, strength=0.5, rotation_deg=120, background_strength=0.95, sky_tint=(0.88, 0.93, 1.05))
    core.sun('Sun', rot_deg=(63, 0, 8), energy=5.0, color=(1.0, 0.8, 0.6), angle_deg=1.5)
    core.compositor(bloom=0.25, bloom_size=0.55, threshold=1.6, vignette=0.22, saturation=1.06,
                    mist_fog=dict(color=(1.0, 0.84, 0.7), strength=0.42, start=12, depth=130))
    tex = lambda n: LIB.texture_dir(n)
    road_m = M.wet_asphalt(tex('asphalt_02'), scale=0.25, wetness=0.12, puddle_scale=0.1, puddle_cover=0.0)
    L0, L1 = -60, 110; Lc = (L0 + L1) / 2; LL = L1 - L0
    P.box('Road', (12, LL, 0.1), (0, Lc, -0.05), road_m, coll=env)
    bike = M.textured('BikeLane', tex('asphalt_02'), 0.3, tint='#b4493e', tint_amount=0.75, rough_mul=1.0)
    pave = M.textured('Pave', tex('PavingStones092'), 0.45, tint='#d9d6d0', tint_amount=0.45)
    curb = M.textured('Curb', tex('Concrete034'), 0.6, tint='#c9c9c6', tint_amount=0.5)
    grass = M.textured('Grass', tex('Ground054'), 0.6, tint='#6f9a3c', tint_amount=0.8) if os.path.isdir(os.path.join(REPO, 'templates/library/textures/Ground054')) else M.principled('Grass', '#6f9a3c', rough=0.9)
    for sx in (-1, 1):
        P.box('Curb', (0.25, LL, 0.16), (sx * 6.1, Lc, 0.08), curb, coll=env, bevel=0.03)
        P.box('Bike', (1.8, LL, 0.15), (sx * 7.12, Lc, 0.075), bike, coll=env)
        P.box('Grass', (1.3, LL, 0.16), (sx * 8.67, Lc, 0.08), grass, coll=env)
        P.box('Pave', (4.6, LL, 0.15), (sx * 11.6, Lc, 0.075), pave, coll=env)
        P.box('Kerb2', (0.12, LL, 0.18), (sx * 8.02, Lc, 0.09), curb, coll=env)
        P.box('Kerb3', (0.12, LL, 0.18), (sx * 9.32, Lc, 0.09), curb, coll=env)
    yel = M.principled('PaintY', '#f0b62e', rough=0.45); wht = M.principled('PaintW', '#efede6', rough=0.45)
    for i in range(int(LL / 6)):
        P.box('Dash', (0.13, 3.0, 0.012), (0, L0 + i * 6, 0.006), yel, coll=env)
    for sx in (-1, 1): P.box('Edge', (0.13, LL, 0.012), (sx * 5.7, Lc, 0.006), wht, coll=env)
    # bike-lane symbols (white bicycle-ish chevrons) every 15 m
    for i in range(10):
        for sx in (-1, 1):
            P.box('BikeMark', (0.5, 0.08, 0.01), (sx * 7.1, L0 + 5 + i * 15, 0.155), wht, coll=env)
    # buildings: modern Finnish blocks both sides
    bld = core.collection('Buildings')
    shops = ['KAHVILA', 'KIRJAKAUPPA', None, 'LEIPOMO', 'KUKKA', None, 'APTEEKKI', 'KAHVILA', None, 'R-KIOSKI']
    acc = ['teal', 'ochre', 'blue']
    for side, x0, fd in ((-1, -14.2, 90), (1, 14.2, -90)):
        y = -40; i = 0 if side < 0 else 3
        while y < 100:
            wd = [16, 13, 18, 14][i % 4]; fl = [5, 6, 4, 6, 5][i % 5]
            N.modern_block(f'Blk{side}_{i}', (x0, y + wd / 2, 0), fd, wd, 12, fl, shop=shops[i % len(shops)], seed=i * 7 + (side > 0) * 3,
                           coll=bld, cladding='render' if i % 3 else 'grey', accent=acc[i % 3], lit=0.12)
            y += wd + 0.5; i += 1
    # far skyline closing the road ends
    for k in range(6):
        N.modern_block(f'Far{k}', (-30 + k * 12, 120, 0), 0, 11, 10, 7 + k % 3, seed=60 + k, coll=bld, cladding='render', accent=acc[k % 3])
        N.modern_block(f'FarS{k}', (-30 + k * 12, -70, 0), 180, 11, 10, 6 + k % 3, seed=80 + k, coll=bld, cladding='grey', accent=acc[k % 3])
    # birches + lamps on the grass strips
    veg = core.collection('Veg'); trees = []
    rnd = random.Random(5)
    for side in (-1, 1):
        for k in range(18):
            y = -38 + k * 8 + rnd.uniform(-1.5, 1.5)
            trees.append(N.birch(f'Birch{side}_{k}', (side * 8.67 + rnd.uniform(-0.2, 0.2), y, 0.16), height=rnd.uniform(8.5, 11.5),
                                 seed=k * 3 + (side > 0), coll=veg))
            if k % 2 == 0:
                LIB.import_model('ph.street_lamp_01', location=(side * 8.67, y + 4, 0.16), rotation=(0, 0, math.radians(90 if side < 0 else -90)), scale=1.1, coll=veg)
                if abs(y) < 30:  # warm practicals: lamps already on in the late-afternoon light
                    core.point(f'LampP{side}_{k}', (side * 8.0, y + 4, 6.2), energy=260, color=(1.0, 0.68, 0.4), radius=0.2, shadow=False)
    near = [t for t in trees if abs(t.location.y) < 30]
    for t in near: N.sway(t, frames, FPS, amp=0.015, freq=0.35, phase=hash(t.name) % 7)
    for k in range(6):
        LIB.import_model('qdt.Prop_Bollard', location=(-6.4, -12 + k * 1.6, 0.15), scale=1.0, coll=env) if False else None
    # signs: FINLAND plaque, two 50 signs, bus shelter with STICKY TALES poster
    props = core.collection('Props')
    N.plaque('Plaque', 'SUOMI\nFINLAND', (-8.0, -9.5, 0.16), math.radians(40), props, w=1.5, h=0.85, pole_h=1.7, size=0.2)
    sA = N.speed_sign('Limit50', '50', (-6.6, -4.2, 0.16), math.radians(122), props, size=0.8, pole_h=2.0)
    sB = N.speed_sign('Limit50b', '50', (-6.6, 3.8, 0.16), math.radians(70), props, size=0.8, pole_h=2.0)
    shel = N.bus_shelter('Shelter', (-11.2, 22.0, 0.15), math.radians(90), poster_img=POSTER, coll=props)
    # city-light advert stand on the verge (STICKY TALES #2), facing down the street toward the stop
    ad = bpy.data.objects.new('AdStand', None); core.link(ad, props); ad.location = (-8.6, 0.0, 0.16); ad.rotation_euler = (0, 0, math.radians(90))
    P.box('AdStand.f', (1.42, 0.22, 2.1), (0, 0, 1.55), M.principled('AdFrame', '#2a2e35', rough=0.35, metal=0.4), ad, props, bevel=0.03)
    P.box('AdStand.leg', (0.5, 0.2, 0.5), (0, 0, 0.25), M.principled('AdFrame2', '#2a2e35', rough=0.35, metal=0.4), ad, props, bevel=0.02)
    N.image_plane('AdStand.poster', POSTER, 1.2, 1.78, (0, -0.115, 1.55), (0, 0, 0), ad, props, emission=0.5)
    N.image_plane('AdStand.posterB', POSTER, 1.2, 1.78, (0, 0.115, 1.55), (0, 0, math.pi), ad, props, emission=0.5)
    LIB.import_model('ph.metal_trash_can', location=(-9.8, 6.5, 0.15), scale=0.55, coll=props)
    for k, y in enumerate((-14, -4, 6, 16, 26)):
        core.point(f'ShopP{k}', (-15.6, y, 2.6), energy=420, color=(1.0, 0.7, 0.45), radius=0.6, shadow=False)
    LIB.import_model('ph.fire_hydrant', location=(-7.9, 5.2, 0.15), scale=0.9, coll=props)
    # parked traffic further along + across
    veh = core.collection('Vehicles')
    for k, (x, y, col, rz) in enumerate(((-3.9, 22, '#e8e6e0', 0), (-3.9, 34, '#2f6fd6', 0), (3.9, -12, '#c0392b', math.pi), (3.9, 8, '#f2f0ea', math.pi),
                                         (3.9, 28, '#3a4048', math.pi))):
        rig, _ = V.build_car(f'Park{k}', paint=col, convertible=False, coll=veh, lamp_strength=0.0)
        rig.location = (x, y, 0); rig.rotation_euler = (0, 0, rz)
    # hero car (sleek graphite convertible), police car behind, student's scooter
    car, cparts = V.build_car('ExecCar', paint=M.car_paint('#b9bec6', 'ExecPaint', 0.6), convertible=True, coll=veh, lamp_strength=1.0)
    CAR = Vector((-3.9, 3.0, 0)); car.location = CAR
    steer = core.empty('Steer', (0.38, -0.38, 1.08), car, veh); steer.rotation_euler = (math.radians(-62), 0, 0)
    rim = P.tube('SteerRim', [(math.cos(2 * math.pi * q / 24) * 0.19, math.sin(2 * math.pi * q / 24) * 0.19, 0) for q in range(24)], 0.022,
                 M.principled('SteerM', '#1c1414', rough=0.35), steer, veh, cyclic=True)
    P.box('SteerCol', (0.05, 0.05, 0.4), (0.38, -0.55, 0.95), M.principled('ColM', '#1a1a1e', rough=0.4), car, veh, rot=(math.radians(-28), 0, 0))
    cop, pparts = V.build_car('Police', paint=M.car_paint('#f4f4f2', 'CopPaint', 0.15), convertible=False, police=True, coll=veh, lamp_strength=2.0)
    cop.location = (-3.9, 10.6, 0)
    for sx in (-1, 1):
        P.box('CopStripe', (0.02, 3.4, 0.16), (sx * 0.968, 0.0, 0.66), M.principled('CopBlue', '#1f4fa8', rough=0.3, coat=1.0), cop, veh, bevel=0.01)
        P.box('CopStripeY', (0.02, 3.4, 0.05), (sx * 0.97, 0.0, 0.55), M.principled('CopYel', '#f2c21a', rough=0.3, coat=1.0), cop, veh, bevel=0.005)
    red_m, blue_m = pparts['lightbar']
    rl = core.point('CopRed', (0.3, 0.3, 1.75), energy=0, color=(1, 0.1, 0.1), radius=0.15); rl.parent = cop
    bl = core.point('CopBlue', (-0.3, 0.3, 1.75), energy=0, color=(0.1, 0.3, 1), radius=0.15); bl.parent = cop
    sc = scooter('Scooter', veh); SC = Vector((-4.6, -2.3, 0)); sc.location = SC
    for f in frames:
        t = tf(f); ph = (t * 1.6) % 1.0
        ron = 1.0 if (ph < 0.12 or 0.2 < ph < 0.32) else 0.0; bon = 1.0 if (0.5 < ph < 0.62 or 0.7 < ph < 0.82) else 0.0
        rl.data.energy = 400 * ron; rl.data.keyframe_insert('energy', frame=f)
        bl.data.energy = 500 * bon; bl.data.keyframe_insert('energy', frame=f)
        for m_, on in ((red_m, ron), (blue_m, bon)):
            e = m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e.default_value = 2 + 30 * on
            e.keyframe_insert('default_value', frame=f)
    INK.ink_world([env, bld, props, veh], thickness=0.02, rel=0.003, max_thickness=0.05)
    INK.ink_world([veg], thickness=0.012, rel=0.0, skip=lambda o: '.leaf' in o.name)

    cast = core.collection('Cast')
    hero, stu, ofc = make_cast(cast)
    W = dict(car=car, CAR=CAR, steer=steer, sc=sc, SC=SC, signA=sA, signB=sB, shelter=shel, props=props, cast=cast)
    acts, cam_move, focus, extra = stage_street(frames, hero, stu, ofc, W)
    return acts, cam_move, focus, W, hero, stu, ofc, extra


def scooter(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    body = M.car_paint('#7fd3c4', name + '.paint', 0.2); dark = M.principled(name + '.dark', '#1d1f24', rough=0.5)
    chrome = M.chrome(name + '.chr', 0.1); seatm = M.principled(name + '.seat', '#2a2422', rough=0.45, coat=0.3)
    tyre = M.principled(name + '.tyre', '#151517', rough=0.8)
    P.box(name + '.floor', (0.42, 0.75, 0.08), (0, 0.0, 0.3), body, g, coll, bevel=0.03)
    P.box(name + '.rear', (0.46, 0.75, 0.42), (0, 0.5, 0.5), body, g, coll, bevel=0.16)
    P.box(name + '.shield', (0.44, 0.14, 0.75), (0, -0.42, 0.65), body, g, coll, bevel=0.06, rot=(math.radians(-12), 0, 0))
    P.box(name + '.seat', (0.34, 0.62, 0.1), (0, 0.42, 0.77), seatm, g, coll, bevel=0.05)
    P.cylinder(name + '.stem', 0.035, 0.6, (0, -0.52, 0.85), chrome, g, coll, rot=(math.radians(-15), 0, 0))
    P.box(name + '.bar', (0.62, 0.05, 0.05), (0, -0.58, 1.12), dark, g, coll, bevel=0.02)
    P.box(name + '.headl', (0.2, 0.08, 0.12), (0, -0.62, 1.05), M.emissive(name + '.lamp', '#fff4dc', 2.0, base='#ffffff'), g, coll, bevel=0.04)
    P.box(name + '.fender', (0.22, 0.4, 0.12), (0, -0.62, 0.36), body, g, coll, bevel=0.05)
    for y in (-0.62, 0.62):
        w = P.cylinder(name + '.tyre', 0.2, 0.12, (0, y, 0.2), tyre, g, coll, seg=32, rot=(0, math.pi / 2, 0))
        P.cylinder(name + '.rim', 0.12, 0.13, (0, y, 0.2), chrome, g, coll, seg=24, rot=(0, math.pi / 2, 0))
    for sx in (-1, 1): P.box(name + '.mirror', (0.08, 0.02, 0.06), (sx * 0.32, -0.58, 1.3), chrome, g, coll, bevel=0.01)
    # L-plate style learner card + plate
    P.box(name + '.plate', (0.24, 0.02, 0.12), (0, 0.88, 0.48), M.principled(name + '.pl', '#ffffff', rough=0.4), g, coll)
    return g

# --------------------------------------------------------------- street staging
def stage_street(frames, hero, stu, ofc, W):
    coll = W['props']; CAR = W['CAR']; SC = W['SC']
    A_h = KP.Actor(hero, FPS, seed=0.7); A_s = KP.Actor(stu, FPS, seed=1.9); A_o = KP.Actor(ofc, FPS, seed=3.1)
    FACE = 0.45  # yaw facing the hook camera (south of the group)
    # -------- roots
    # student: by his scooter; walks to the hood for the demo (L7/L8), back on the scooter for L10/L11
    A_s.root(0, (-3.55, -2.0), FACE).root(26.24, (-3.55, -2.0), FACE).root(26.25, (-5.3, -1.6), 0.3).root(27.6, (-4.2, -0.1), 1.6)
    A_s.root(32.2, (-4.2, -0.1), 1.6).root(34.7, (-4.0, -1.0), 0.6).root(34.75, (SC.x, SC.y + 0.2), 0.0, z=0.0)
    # officer: between them; turns/steps to the hero (L1), faces the student (L4), walks to the hero (L5),
    # to the front-left of the hood (L6-L9), to the driver window (L10-L11)
    A_o.root(0, (-2.0, -1.2), FACE).root(3.45, (-2.0, -1.2), FACE).root(4.2, (-1.4, 1.3), -1.76).root(12.9, (-1.4, 1.3), -1.76)
    A_o.root(12.91, (-2.45, -1.1), -0.88).root(15.8, (-2.45, -1.1), -0.88).root(17.3, (-1.5, 2.35), -0.76)
    A_o.root(19.25, (-1.5, 2.35), -0.76).root(19.26, (-2.6, 0.2), 1.9)
    A_o.root(26.24, (-2.6, 0.2), 1.9).root(26.25, (-5.6, 1.4), 1.0).root(34.7, (-5.6, 1.4), 1.0).root(34.75, (-2.3, 3.7), -1.9).root(36.9, (-2.3, 3.7), -1.9).root(37.7, (-1.9, 4.8), -2.3)
    # hero: beside his car's front fender; turns to the east camera (L5); steps to the door (L6-L9); seated (L10-L11)
    A_h.root(0, (-2.45, 1.5), FACE).root(16.15, (-2.45, 1.5), FACE).root(16.6, (-2.45, 1.5), 0.95).root(19.3, (-2.45, 1.5), 0.95)
    A_h.root(19.9, (-2.35, 1.95), 1.27).root(26.24, (-2.35, 1.95), 1.27).root(26.25, (-2.75, 0.4), -0.64).root(31.9, (-2.75, 0.4), -0.64).root(32.4, (-2.75, 0.4), -0.15).root(34.7, (-2.75, 0.4), -0.15)
    SEAT = CAR + Vector((0.38, 0.12, 0))
    A_h.root(34.75, (SEAT.x, SEAT.y), 0.0, z=0.0)
    # -------- poses (hands torso-local; +x = bean's left)
    hold2 = lambda z=0.5, y=-0.36, w=0.16: {'L': (w, y, z), 'R': (-w, y, z)}
    # officer L1: slips spring from belt printer into both hands, right -> student, left -> hero
    A_o.at(0.0, 0.01, hands={'L': (0.2, -0.25, 0.22), 'R': (-0.2, -0.25, 0.22)}, head=(-0.25, 0, 0))
    A_o.at(0.15, 0.45, over=0.15, hands={'L': (0.3, -0.34, 0.5), 'R': (-0.3, -0.34, 0.5)}, head=(0.05, 0, 0))
    A_o.at(1.9, 0.5, hands={'L': (0.3, -0.3, 0.45), 'R': (-0.55, -0.12, 0.45)}, torso=(0, -0.15, 0), head=(0, -0.6, 0))
    A_o.at(2.75, 0.4, hands={'R': (-0.36, 0.0, 0.2)}, torso=(0, 0, 0), head=(0, 0, 0))
    A_o.at(3.45, 0.5, hands={'L': (0.25, -0.35, 0.45)}, swing=0.0)
    A_o.at(4.15, 0.4, hands={'L': (0.12, -0.56, 0.48)}, head=(0.05, 0, 0))
    A_o.at(4.7, 0.4, hands={'L': (0.36, 0.0, 0.2)}, head=(-0.25, 0.1, 0), swing=1.0)
    # L4: officer takes the cash from the student (right hand), nods
    A_o.at(13.0, 0.4, hands={'R': (-0.25, -0.3, 0.3)}, head=(0, -0.3, 0), torso=(0, -0.15, 0))
    A_o.at(14.3, 0.4, hands={'R': (-0.4, -0.45, 0.42)}, head=(-0.1, -0.35, 0))
    A_o.at(15.1, 0.4, hands={'R': (-0.22, -0.3, 0.36)}, head=(0.12, -0.2, 0))
    A_o.at(15.6, 0.3, head=(-0.05, -0.2, 0))
    # L5: walks to hero, hands him MORE receipt (printer spits), points at it
    A_o.at(16.2, 0.4, hands={'R': (-0.36, 0.02, 0.2), 'L': (0.36, 0.02, 0.2)}, head=(0, 0, 0), torso=(0, 0, 0), swing=1.0)
    A_o.at(17.1, 0.4, hands={'L': (0.25, -0.38, 0.4), 'R': (-0.2, -0.3, 0.32)}, head=(-0.1, 0.2, 0), swing=0.0)
    A_o.at(18.2, 0.3, hands={'R': (-0.35, -0.5, 0.5)}, head=(0, 0.25, 0))
    # L6: case file: folder up (2002), card up (exec), hands assessment to hero, radar slip (75), points to sign (50)
    A_o.at(19.3, 0.5, hands=hold2(0.5, -0.36, 0.2), head=(0.05, 0, 0), swing=0.0)
    A_o.at(20.4, 0.4, hands={'L': (0.22, -0.48, 0.18), 'R': (-0.22, -0.48, 0.18)}, head=(-0.35, 0, 0))
    A_o.at(20.85, 0.35, over=0.1, hands={'R': (-0.18, -0.4, 0.55), 'L': (0.3, -0.25, 0.2)}, head=(0.05, 0, 0))
    A_o.at(21.6, 0.35, hands={'R': (-0.3, -0.2, 0.22), 'L': (0.2, -0.4, 0.5)})
    A_o.at(21.9, 0.4, hands={'L': (0.55, -0.15, 0.45)}, torso=(0, 0.25, 0), head=(0, 0.45, 0))
    A_o.at(22.6, 0.35, hands={'L': (0.33, 0.0, 0.2)}, torso=(0, 0, 0), head=(0, 0.3, 0))
    A_o.at(24.35, 0.35, over=0.15, hands={'R': (-0.2, -0.42, 0.55)}, head=(0.05, -0.1, 0))
    A_o.at(25.5, 0.4, hands={'L': (0.55, 0.1, 0.68)}, head=(0.15, 0.9, 0), torso=(0, 0.3, 0))
    # L7: aligns two DAYS strips, tap on "simple"
    A_o.at(26.4, 0.5, hands={'L': (0.18, -0.5, 0.3), 'R': (-0.18, -0.5, 0.3)}, head=(-0.25, 0, 0), torso=(0.15, 0, 0))
    A_o.at(27.45, 0.12, hands={'L': (0.18, -0.5, 0.22), 'R': (-0.18, -0.5, 0.22)})
    A_o.at(27.62, 0.2, hands={'L': (0.18, -0.48, 0.3), 'R': (-0.18, -0.48, 0.3)})
    # L8: holds the collection box out; L9: steps back
    A_o.at(28.4, 0.5, hands={'L': (0.15, -0.5, 0.25), 'R': (-0.15, -0.5, 0.25)}, head=(-0.15, 0, 0), torso=(0.08, 0, 0))
    A_o.at(31.8, 0.5, hands={'L': (0.36, 0.02, 0.2), 'R': (-0.36, 0.02, 0.2)}, head=(0.0, 0.3, 0), torso=(0, 0, 0))
    # L10-11 at the window: notebook nod
    A_o.at(34.75, 0.01, hands={'L': (0.36, 0.02, 0.2), 'R': (-0.36, 0.02, 0.2)}, head=(0.05, 0, 0), torso=(0, 0, 0))
    A_o.at(35.9, 0.3, head=(0.2, 0, 0)); A_o.at(36.3, 0.3, head=(-0.05, 0, 0))
    A_o.at(38.6, 0.3, head=(-0.1, 0.1, 0.12)); A_o.mouth(38.6, 'smirk')
    A_o.mouth(0, 'flat'); A_o.mouth(15.6, 'smile'); A_o.mouth(16.2, 'flat')

    # student
    A_s.at(0, 0.01, hands={'L': (0.33, -0.1, 0.2), 'R': (-0.33, -0.1, 0.2)})
    A_s.at(2.25, 0.4, hands={'L': (0.5, -0.2, 0.45)}, head=(0, 0.55, 0))       # reaches for the slip (officer on his left)
    A_s.at(2.9, 0.4, over=0.12, hands=hold2(0.52, -0.38, 0.14), head=(-0.1, 0, 0))      # shows $50
    A_s.at(5.0, 0.6, hands={'L': (0.25, -0.3, 0.38), 'R': (-0.25, -0.3, 0.38)}, head=(0.05, 0.6, 0))  # looks over at receipt
    A_s.mouth(0, 'smile'); A_s.mouth(3.3, 'smirk'); A_s.mouth(5.5, 'o'); A_s.eyes(5.5, -1); A_s.eyes(6.0, 0)
    # L4 wallet + notes
    A_s.at(13.0, 0.4, hands={'L': (0.12, -0.38, 0.38), 'R': (-0.14, -0.38, 0.4)}, head=(-0.3, 0, 0))
    A_s.at(13.8, 0.3, hands={'R': (-0.04, -0.4, 0.44)})
    A_s.at(14.15, 0.4, hands={'R': (-0.36, -0.5, 0.45)}, head=(0, -0.25, 0))
    A_s.at(14.9, 0.3, hands={'R': (-0.36, -0.52, 0.42)})
    A_s.at(15.3, 0.25, over=0.1, hands={'R': (-0.2, -0.3, 0.3)}, head=(0.05, 0, 0.1), off=(0, 0, -0.04), brow=(0.8, 0.8))
    A_s.at(16.0, 0.5, off=(0, 0, 0), brow=(0, 0), head=(0, 0.4, 0), hands={'L': (0.33, -0.1, 0.25), 'R': (-0.33, -0.1, 0.22)})
    A_s.mouth(13.0, 'flat'); A_s.mouth(15.25, 'worried'); A_s.eyes(15.25, 0.45, 0.1); A_s.eyes(15.9, 0.0)
    # L7/L8: walks to the hood, slides his DAY FINE portion, flinches on "equally"
    A_s.at(26.4, 0.4, hands={'L': (0.36, 0.02, 0.2), 'R': (-0.36, 0.02, 0.2)}, head=(0, 0, 0), swing=1.0)
    A_s.at(28.0, 0.4, hands={'R': (-0.15, -0.5, 0.25), 'L': (0.3, -0.15, 0.25)}, head=(-0.25, 0, 0), swing=0.0)
    A_s.at(29.0, 0.45, hands={'R': (0.05, -0.55, 0.22)})
    A_s.at(29.45, 0.18, over=0.2, off=(0, 0.05, -0.04), head=(0.15, 0, 0.1), brow=(0.9, 0.9), hands={'R': (-0.2, -0.35, 0.3)})
    A_s.at(30.3, 0.5, off=(0, 0, 0), head=(0, 0.6, 0), brow=(0.2, 0.2))
    A_s.mouth(26.3, 'smile'); A_s.mouth(29.45, 'worried'); A_s.eyes(29.45, 0.5, 0.08); A_s.eyes(30.0, 0.0)
    # L9: puts a CONCERT ticket back in the wallet
    A_s.at(32.3, 0.4, hands={'L': (0.14, -0.4, 0.45), 'R': (-0.12, -0.42, 0.5)}, head=(-0.3, 0, 0))
    A_s.at(33.7, 0.4, hands={'R': (-0.06, -0.38, 0.38)})
    A_s.mouth(32.3, 'flat'); A_s.mouth(34.0, 'worried')
    # L10/L11 seated on the scooter (helmet on), grips bars
    A_s.at(34.75, 0.01, off=(0, 0, 0.16), feet={'L': (0.28, -0.25, -0.62), 'R': (-0.28, -0.25, -0.62)},
           hands={'L': (0.28, -0.55, 0.32), 'R': (-0.28, -0.55, 0.32)}, head=(0, 0, 0), brow=(0, 0))
    A_s.at(35.0, 0.35, hands={'R': (-0.1, -0.3, 0.62)}, head=(0.15, 0, 0))   # clips the helmet strap
    A_s.at(35.65, 0.35, hands={'R': (-0.28, -0.55, 0.32)}, head=(0, 0.6, 0))
    A_s.at(38.9, 0.4, head=(0, 0.75, 0.1)); A_s.mouth(35.7, 'smile'); A_s.mouth(39.0, 'smirk')

    # hero
    A_h.at(0, 0.01, hands={'L': (0.33, -0.08, 0.22), 'R': (-0.33, -0.08, 0.22)}, head=(0.05, 0.2, 0), torso=(-0.05, 0, 0))
    A_h.mouth(0, 'smirk')
    A_h.at(3.0, 0.5, head=(0.0, -0.45, 0))                                        # watches the student's slip, amused
    A_h.at(4.1, 0.4, hands={'L': (0.15, -0.52, 0.45)}, head=(-0.05, 0.0, 0))          # takes receipt (left hand)
    A_h.at(4.7, 0.4, hands={'L': (0.2, -0.38, 0.5), 'R': (-0.18, -0.38, 0.45)}, head=(-0.15, 0, 0))
    A_h.at(5.45, 0.45, over=0.15, head=(-0.55, 0, 0), torso=(0.12, 0, 0), hands={'R': (-0.22, -0.42, 0.3)})   # follows paper down
    A_h.mouth(5.5, 'o'); A_h.eyes(5.5, -1.0, 0.1)
    # L4 (background): sympathetic wince then glance at own receipt
    A_h.at(13.0, 0.4, head=(0, -0.5, 0), torso=(0, 0, 0), hands={'L': (0.33, -0.1, 0.2), 'R': (-0.38, -0.12, 0.3)}, off=(0, 0, 0))
    A_h.mouth(13.0, 'smirk'); A_h.eyes(13.0, 0.0)
    A_h.at(15.3, 0.25, head=(0.05, -0.45, 0.12)); A_h.mouth(15.3, 'worried')
    A_h.at(15.8, 0.4, head=(-0.4, 0, 0)); A_h.mouth(16.0, 'flat')
    # L5: receipt held at his side (tee visible), sags on "hurts"
    A_h.at(16.3, 0.5, head=(0.05, 0.3, 0), hands={'R': (-0.42, -0.2, 0.32), 'L': (0.34, -0.06, 0.2)}, torso=(-0.05, 0, 0))
    A_h.mouth(16.3, 'smirk')
    A_h.at(17.6, 0.4, head=(-0.35, 0.1, 0))
    A_h.at(18.25, 0.3, over=0.1, off=(0, 0, -0.1), torso=(0.25, 0, 0.08), head=(-0.3, 0.1, 0.1), brow=(0.9, 0.9),
           hands={'L': (0.5, 0.15, 0.08), 'R': (-0.38, -0.2, 0.2)})
    A_h.mouth(18.3, 'worried'); A_h.eyes(18.3, 0.35, 0.12)
    # L6: turns to hood; takes the assessment, raises it on "euros", double-checks the zeros
    A_h.at(19.3, 0.5, off=(0, 0, 0), torso=(0, 0, 0), head=(0.0, 0.2, 0), brow=(0.3, 0.3), hands={'L': (0.33, -0.1, 0.22), 'R': (-0.36, -0.16, 0.3)})
    A_h.eyes(19.3, 0.0)
    A_h.at(21.9, 0.4, hands={'R': (-0.55, -0.15, 0.45)}, head=(0, -0.45, 0))
    A_h.at(22.75, 0.4, over=0.1, hands=hold2(0.55, -0.4, 0.2), head=(-0.15, 0, 0))
    A_h.at(23.3, 0.3, head=(-0.05, 0.12, 0)); A_h.at(23.8, 0.3, head=(-0.05, -0.12, 0)); A_h.at(24.3, 0.4, head=(0.08, 0.35, 0))
    A_h.mouth(19.3, 'flat'); A_h.mouth(23.1, 'o'); A_h.eyes(23.1, -1.0); A_h.mouth(24.3, 'worried'); A_h.eyes(24.4, 0.0)
    A_h.at(25.6, 0.4, head=(0.1, -0.6, 0))   # looks at the 50 sign
    # L7: leans in; L8 slides his portion, flinches equally, nods
    A_h.at(26.4, 0.5, hands={'L': (0.33, -0.1, 0.22), 'R': (-0.33, -0.1, 0.22)}, torso=(0.15, 0, 0), head=(-0.2, 0, 0))
    A_h.mouth(26.4, 'flat')
    A_h.at(28.6, 0.4, hands={'L': (0.1, -0.52, 0.3)}, torso=(0.1, 0, 0))
    A_h.at(29.0, 0.45, hands={'L': (-0.08, -0.56, 0.3)})
    A_h.at(29.45, 0.18, over=0.2, off=(0, 0.05, -0.04), head=(0.15, 0, -0.1), brow=(0.9, 0.9), torso=(-0.05, 0, 0), hands={'L': (0.25, -0.3, 0.3)})
    A_h.mouth(29.45, 'worried'); A_h.eyes(29.45, 0.5, 0.08); A_h.eyes(30.0, 0.0)
    A_h.at(30.3, 0.4, off=(0, 0, 0), head=(0, -0.6, 0), brow=(0.2, 0.2))
    A_h.at(30.9, 0.25, head=(0.18, -0.4, 0)); A_h.at(31.2, 0.25, head=(-0.08, -0.4, 0)); A_h.at(31.5, 0.25, head=(0.15, -0.4, 0))
    A_h.mouth(30.9, 'smile')
    # L9: open YACHT brochure -> closes it on "feel", sighs
    A_h.at(32.1, 0.45, hands=hold2(0.42, -0.42, 0.22), head=(-0.25, 0.1, 0), torso=(0, 0, 0))
    A_h.mouth(32.1, 'smirk')
    A_h.at(33.85, 0.3, hands={'L': (0.06, -0.42, 0.42)})
    A_h.at(34.2, 0.35, off=(0, 0, -0.04), head=(-0.15, 0.2, 0), hands={'R': (-0.3, -0.25, 0.25), 'L': (0.3, -0.25, 0.28)})
    A_h.mouth(34.0, 'flat'); A_h.eyes(34.05, 0.9, 0.12); A_h.eyes(34.6, 0.0)
    # L10 seated: hands on wheel, buckles up, sober nod
    wheel = {'L': (0.18, -0.5, 0.4), 'R': (-0.18, -0.5, 0.4)}
    A_h.at(34.75, 0.01, off=(0, 0, 0.0), feet={'L': (0.13, -0.42, -0.15), 'R': (-0.13, -0.42, -0.15)}, hands=wheel,
           head=(0, 0.1, 0), torso=(0.04, 0, 0), brow=(0, 0))
    A_h.mouth(34.75, 'flat')
    A_h.at(34.95, 0.35, hands={'R': (0.2, -0.15, 0.55)}, head=(-0.1, -0.3, 0))
    A_h.at(35.35, 0.35, hands={'R': (-0.22, -0.28, 0.12)}, head=(-0.25, 0.1, 0))
    A_h.at(35.75, 0.4, hands=wheel, head=(0.05, 0.9, 0))
    A_h.at(36.0, 0.25, head=(0.2, 0.9, 0)); A_h.at(36.3, 0.3, head=(-0.02, 0.9, 0))
    # L11: phone out of the window, taps SHARE, tugs receipt from the door, embarrassed grin
    A_h.at(36.95, 0.45, hands={'L': (0.62, -0.25, 0.42), 'R': (-0.17, -0.58, 0.36)}, head=(0, 0.6, 0))
    A_h.mouth(37.0, 'smirk')
    A_h.at(37.55, 0.15, hands={'R': (0.4, -0.38, 0.45)}); A_h.at(37.8, 0.2, hands={'R': (0.05, -0.4, 0.3)})
    A_h.at(38.55, 0.25, hands={'R': (0.45, -0.1, 0.05)}, head=(-0.3, 0.7, 0))
    A_h.at(38.85, 0.18, over=0.25, hands={'R': (0.3, -0.25, 0.4)}, head=(0, 0.5, 0.1), brow=(0.9, 0.5))
    A_h.mouth(38.8, 'o'); A_h.mouth(39.3, 'smile')
    A_h.at(39.6, 0.35, hands={'R': (-0.35, -0.3, 0.45), 'L': (0.5, -0.3, 0.5)}, head=(0.05, 0.7, 0.15), torso=(0.05, 0, 0.06))

    # ---------------------------------------------------------- props
    pr = printer(coll)
    belt = torso_fn(A_o, (0.2, -0.24, 0.1))
    att = []
    att.append(PW.Attach(pr, [(0, ('hand', belt, (0, 0, 0), (0, 0, 0)))]))
    # $50 slip: printer -> officer R -> student two hands (R) -> scooter seat (L4) -> office? (street only)
    t50 = ticket('Slip50', '$50', coll)
    seat_spot = SC + Vector((0, 0.45, 0.83))
    att.append(PW.Attach(t50, [(0, ('hand', belt, (0, 0, 0.05), (0, 0, 0))),
                               (0.15, ('hand', hand_fn(A_o, 'R'), (0.02, -0.02, 0.2), (0, 0, 0))),
                               (2.65, ('hand', hand_fn(A_s, 'L'), (-0.14, -0.02, 0.06), (0, 0, 0))),
                               (12.9, ('world', seat_spot + Vector((0, 0, 0.02)), (math.radians(-80), 0, math.radians(35)))),
                               ], blend=0.3))
    # the long receipt: header in officer L hand -> hero hands; unrolls on "hundred thousand"; grows in L5
    rc = PW.Ribbon('Receipt', width=0.3, seg=0.12, length_max=9.5, header_h=0.5,
                   header=[('SPEEDING', 0.04, '#20242a', 0.07), ('FINE', 0.036, '#5a6270', 0.13), ('$100,000+', 0.058, '#c0392b', 0.26),
                           ('DAY FINE', 0.032, '#1f5aa6', 0.4)], coll=coll)
    def rc_state(t):
        """anchor matrix fn + length + ground dir + hide"""
        if t < 0.15:
            return belt(t), 0.5, True
        oh = lambda t: hand_fn(A_o, 'L')(t) @ Matrix.Translation((0.0, -0.02, 0.24))
        hh = lambda t: hand_fn(A_h, 'L' if t < 16.3 else 'R')(t) @ Matrix.Translation((0.0, -0.03, 0.2))
        if t < 4.45: return oh(t), 0.5, False
        m = hh(t)
        for t0, src in ((4.45, oh), (16.3, lambda t: hand_fn(A_h, 'L')(t) @ Matrix.Translation((0.0, -0.03, 0.2)))):
            if t0 <= t < t0 + 0.3:
                k = core.smoothstep(t0, t0 + 0.3, t); mo = src(t)
                m = Matrix.Translation(mo.translation.lerp(m.translation, k)) @ mo.to_quaternion().slerp(m.to_quaternion(), k).to_matrix().to_4x4()
        return m, None, False
    def rc_len(t):
        return K([(0, 0.5), (5.35, 0.5), (6.05, 3.6, core.ease_out), (16.7, 3.6), (18.3, 6.8, core.ease_out), (40.8, 6.8)], t)
    # L6+ the receipt is dropped on the road beside the car while he handles the case papers
    ext = {}
    # case-file props
    fold = PW.folder('CaseFile', 0.46, 0.34, 'CASE 2002', coll, color='#c8a24a', label_color='#20242a', size=0.075)
    card = PW.slip('ExecCard', 0.3, 0.38, [('PHONE EXEC', 0.04, '#20242a', -0.12), ('2002', 0.035, '#5a6270', -0.16)], coll, color='#f6f2e8')
    # generic bean portrait on the card (no likeness): head circle, eyes, tie
    pt = P.cylinder('ExecCard.face', 0.075, 0.004, (0, -0.005, 0.07), M.principled('CardFace', '#e9e6df', rough=0.6), card, coll, seg=32, rot=(math.pi / 2, 0, 0))
    B.outline(pt, 0.004)
    for sx in (-1, 1): P.cylinder('ExecCard.eye', 0.008, 0.004, (sx * 0.024, -0.009, 0.075), M.principled('CardInk', '#20242a'), card, coll, seg=12, rot=(math.pi / 2, 0, 0))
    P.box('ExecCard.suit', (0.16, 0.004, 0.05), (0, -0.005, -0.04), M.principled('CardSuit', '#2c3550', rough=0.6), card, coll)
    hand_set = bpy.data.objects.new('Handset', None); core.link(hand_set, coll)
    P.box('Handset.b', (0.07, 0.025, 0.17), (0, 0, 0), M.principled('HandsetM', '#4a5058', rough=0.35, coat=0.5), hand_set, coll, bevel=0.012)
    P.box('Handset.s', (0.05, 0.027, 0.045), (0, -0.002, 0.04), M.emissive('HandsetS', '#a8d8a0', 1.5, base='#333344'), hand_set, coll)
    for r in range(4):
        for c in range(3): P.box('Handset.k', (0.012, 0.028, 0.008), (-0.017 + c * 0.017, -0.003, -0.01 - r * 0.014), M.principled('HKey', '#d8d8d0'), hand_set, coll)
    assess = PW.slip('Assess', 0.5, 0.62, [('FINE ASSESSMENT', 0.034, '#20242a', 0.23), ('2002', 0.04, '#5a6270', 0.16),
                                         ('>€100,000', 0.088, '#c0392b', 0.0), ('75 IN A 50', 0.045, '#20242a', -0.14), ('DAY FINE', 0.035, '#1f5aa6', -0.23)], coll, border='#1f5aa6')
    radar = PW.slip('Radar', 0.3, 0.24, [('RADAR', 0.03, '#5a6270', 0.07), ('75 km/h', 0.06, '#c0392b', -0.03)], coll, color='#fff7d6')
    HOOD = CAR + Vector((0.0, -1.55, 0.93))
    hood_rot = (0, 0, math.radians(90))
    att.append(PW.Attach(fold, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                (19.25, ('hand', hand_fn(A_o, 'R'), (0.2, -0.02, -0.05), (math.radians(90), 0, 0))),
                                (20.5, ('world', HOOD + Vector((0.25, -0.15, 0.01)), (0, 0, math.radians(100))))], blend=0.3))
    att.append(PW.Attach(card, [(0, ('world', HOOD + Vector((0.0, 0, -0.02)), (0, 0, 0))),
                                (20.6, ('hand', hand_fn(A_o, 'R'), (0.0, -0.02, 0.17), (0, 0, 0))),
                                (22.55, ('world', HOOD + Vector((0.1, 0.25, 0.02)), (math.radians(-90), 0, math.radians(100))))], blend=0.3))
    att.append(PW.Attach(hand_set, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                    (20.55, ('world', HOOD + Vector((-0.1, -0.35, 0.03)), (math.radians(-90), 0, math.radians(70))))], blend=0.01))
    att.append(PW.Attach(assess, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                  (21.65, ('hand', hand_fn(A_o, 'L'), (0.0, -0.02, 0.24), (0, 0, 0))),
                                  (22.3, ('hand', hand_fn(A_h, 'R'), (0.2, -0.03, 0.12), (0, 0, 0))),
                                  (26.3, ('world', HOOD + Vector((0.45, 0.55, 0.01)), (math.radians(-90), 0, math.radians(110))))], blend=0.3))
    att.append(PW.Attach(radar, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                 (24.2, ('hand', hand_fn(A_o, 'R'), (0.0, -0.02, 0.14), (0, 0, 0))),
                                 (26.3, ('world', HOOD + Vector((0.4, -0.3, 0.01)), (math.radians(-90), 0, math.radians(100))))], blend=0.3))
    # wallet + notes (student, L4) and concert ticket (L9)
    wal = P.box('Wallet', (0.2, 0.04, 0.14), (0, 0, 0), M.principled('WalletM', '#6a3f25', rough=0.5), coll=coll, bevel=0.01)
    notes = []
    for i in range(3):
        nt = P.box(f'Note{i}', (0.19, 0.004, 0.095), (0, 0, 0), PW.note_mat(), coll=coll)
        notes.append(nt)
        att.append(PW.Attach(nt, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                  (13.0, ('hand', hand_fn(A_s, 'L'), (-0.02, -0.03, 0.05 + 0.006 * i), (0, 0, 0))),
                                  (13.8 + 0.12 * i, ('hand', hand_fn(A_s, 'R'), (0.0, -0.03, 0.05 + 0.01 * i), (0, 0, 0.15 * i))),
                                  (14.95, ('hand', hand_fn(A_o, 'R'), (0.0, -0.03, 0.06 + 0.01 * i), (0, 0, 0.15 * i))),
                                  (16.2, ('world', (0, 0, -10), (0, 0, 0)))], blend=0.25))
    att.append(PW.Attach(wal, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                               (12.95, ('hand', hand_fn(A_s, 'L'), (0, -0.03, 0.04), (0, 0, 0))),
                               (16.0, ('world', (0, 0, -10), (0, 0, 0))),
                               (32.25, ('hand', hand_fn(A_s, 'L'), (0, -0.03, 0.04), (0, 0, 0))),
                               (34.7, ('world', (0, 0, -10), (0, 0, 0)))], blend=0.2))
    conc = PW.slip('Concert', 0.16, 0.08, [('CONCERT', 0.022, '#c8357a', 0.0)], coll, color='#ffe9f2')
    att.append(PW.Attach(conc, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                (32.25, ('hand', hand_fn(A_s, 'R'), (0, -0.03, 0.06), (0, 0, 0))),
                                (33.95, ('hand', hand_fn(A_s, 'L'), (0, -0.035, 0.05), (0, 0, 0))),
                                (34.7, ('world', (0, 0, -10), (0, 0, 0)))], blend=0.3))
    # L7/L8 demo on the hood: DAYS strips + income stacks + DAY FINE box
    strips = []
    for i in range(2):
        st = bpy.data.objects.new(f'DayStrip{i}', None); core.link(st, coll)
        tabm = [M.principled(f'Tab{i}a', '#ffd23f', rough=0.5), M.principled(f'Tab{i}b', '#f6efe0', rough=0.5)]
        for k in range(10):
            P.box(f'DayStrip{i}.tab', (0.045, 0.012, 0.07), (-0.23 + k * 0.051, 0, 0), tabm[k % 2], st, coll, bevel=0.004)
        P.box(f'DayStrip{i}.base', (0.54, 0.02, 0.025), (0, 0.01, -0.048), M.principled('StripBase', '#3a3f48', rough=0.5), st, coll)
        P.text(f'DayStrip{i}.lab', '10 DAYS', 0.045, M.principled('StripLab', '#20242a', rough=0.5), (0, -0.008, 0.075), parent=st, coll=coll,
               extrude=0.001, font=N.FONT_B)
        strips.append(st)
    sx_ = [(-0.12), (0.12)]
    for i, st in enumerate(strips):
        slide = (lambda i: (lambda t: HOOD + Vector((K([(26.3, -1.0), (27.2, -0.15 - 0.06 * i), (27.5, -0.15 - 0.06 * i), (27.65, -0.12)], t), -0.4 + 0.42 * i, 0.06 + 0.04 * i))))(i)
        att.append(PW.Attach(st, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                  (26.3, ('world', slide, (0, 0, 0))),
                                  (31.9, ('world', (0, 0, -10), (0, 0, 0)))], blend=0.01))
    stacks = []
    for i, (h0, nm) in enumerate(((0.06, 'StackStu'), (0.75, 'StackExec'))):
        g = PW.cash_stack(nm, 0.3, 0.15, coll); stacks.append((g, h0))
        P.text(nm + '.lab', 'DAILY INCOME' if True else '', 0.035, M.principled('StackLab', '#20242a', rough=0.5), (0, -0.09, 0.03), rot=(math.radians(90), 0, 0),
               parent=g, coll=coll, extrude=0.001, font=N.FONT_B)
    fine_parts = []
    for i, (g, h0) in enumerate(stacks):
        fp = PW.cash_stack(g.name + '.fine', 0.3, 0.15, coll)
        for o in [bpy.data.objects[fp['body']]] + list(bpy.data.objects[fp['body']].children):
            pass
        fine_parts.append(fp)
    box_ = bpy.data.objects.new('FineBox', None); core.link(box_, coll)
    P.box('FineBox.b', (0.42, 0.3, 0.22), (0, 0, 0), M.principled('FineBoxM', '#1f5aa6', rough=0.4, coat=0.3), box_, coll, bevel=0.02)
    P.text('FineBox.t', 'DAY FINE', 0.055, M.principled('FineBoxT', '#ffffff', rough=0.4), (0, -0.152, 0.02), parent=box_, coll=coll, extrude=0.001, font=N.FONT_B)
    att.append(PW.Attach(box_, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                (28.2, ('hand', hand_fn(A_o, 'R'), (0.15, -0.12, 0.05), (0, 0, 0))),
                                (31.9, ('world', (0, 0, -10), (0, 0, 0)))], blend=0.3))
    # brochure (L9)
    bro = PW.folder('Brochure', 0.3, 0.4, 'NEW YACHT', coll, color='#1f8fbf', label_color='#ffffff', size=0.045)
    P.text('Brochure.in', 'YACHT\nSALE', 0.05, M.principled('BroIn', '#1f5aa6', rough=0.5), (0.15, 0.0, 0.0125), rot=(0, 0, 0), parent=bro, coll=coll, extrude=0.0008, font=N.FONT_B)
    P.box('Brochure.pic', (0.22, 0.12, 0.002), (0.15, -0.11, 0.0115), M.principled('BroPic', '#3fb6e0', rough=0.4), bro, coll)
    att.append(PW.Attach(bro, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                               (32.1, ('hand', hand_fn(A_h, 'R'), (0.22, -0.04, 0.1), (math.radians(90), 0, 0))),
                               (34.5, ('world', CAR + Vector((-0.38, 0.12, 0.72)), (0, 0, 0))),
                               (34.74, ('world', (0, 0, -10), (0, 0, 0)))], blend=0.3))
    # helmet for the student: on the scooter's handlebar, then worn (parented to his head) for L10/L11
    hmat = M.principled('HelmetM', '#e8343a', rough=0.25, coat=1.0)
    helm = bpy.data.objects.new('Helmet', None); core.link(helm, coll); helm.location = SC + Vector((0, -0.58, 1.18))
    B.outline(CAST._sph('Helmet.s', 0.3, helm, coll, mat=hmat, cut_z=-0.05), 0.012)
    worn = bpy.data.objects.new('HelmetWorn', None); core.link(worn, coll); worn.parent = stu.head; worn.location = stu.hc
    B.outline(CAST._sph('HelmetWorn.s', 0.37, worn, coll, mat=hmat, cut_z=-0.06), 0.012)
    for f in frames:
        on = tf(f) >= 34.745
        for o in [helm] + list(helm.children): o.hide_render = on; o.keyframe_insert('hide_render', frame=f)
        for o in [worn] + list(worn.children): o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
    # phone with SHARE (L11)
    ph = bpy.data.objects.new('Phone', None); core.link(ph, coll)
    P.box('Phone.b', (0.13, 0.016, 0.26), (0, 0, 0), M.principled('PhoneB', '#16161a', rough=0.25, coat=1.0), ph, coll, bevel=0.015)
    P.box('Phone.s', (0.115, 0.004, 0.24), (0, -0.009, 0), M.emissive('PhoneS', '#2f6fd6', 1.6, base='#2f6fd6'), ph, coll, bevel=0.006)
    btn = P.box('Phone.btn', (0.095, 0.004, 0.05), (0, -0.0115, -0.06), M.emissive('PhoneBtn', '#ffffff', 2.5, base='#ffffff'), ph, coll, bevel=0.01)
    P.text('Phone.t', 'SHARE', 0.036, M.principled('PhoneT', '#1f5aa6', rough=0.4), (0, -0.0145, -0.06), parent=ph, coll=coll, extrude=0.0005, font=N.FONT_B)
    P.text('Phone.h', 'SEND TO\nA FRIEND', 0.022, M.emissive('PhoneHT', '#ffffff', 2.0, base='#ffffff'), (0, -0.0115, 0.05), parent=ph, coll=coll, extrude=0.0005, font=N.FONT_B)
    att.append(PW.Attach(ph, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                              (36.9, ('hand', hand_fn(A_h, 'L'), (0, -0.04, 0.14), (0, 0, math.radians(75)))),
                              ], blend=0.01))
    # seatbelt (L10): strap from left shoulder to right hip, appears as he pulls it across
    belt_c = P.tube('Seatbelt', [(0.2, -0.2, 0.62), (0.0, -0.24, 0.35), (-0.2, -0.22, 0.08)], 0.018, M.principled('BeltM', '#22252b', rough=0.6),
                    hero.torso, W['cast'])
    belt_c.data.bevel_depth = 0.0; belt_c.data.extrude = 0.03

    # ---------------------------------------------------------- bake
    A_o.bake(frames); A_s.bake(frames); A_h.bake(frames)
    for f in frames:
        t = tf(f)
        for at_ in att: at_.key(f, t)
        # receipt
        if t < 19.25:
            Mx, _, hide = rc_state(t)
            anc = Mx.translation; front = (Mx.to_3x3() @ Vector((0, -1, 0))); front.z = 0
            rc.key(f, anc, front if front.length > 1e-3 else Vector((1, -1, 0)), rc_len(t), ground_dir=Vector((-0.2, 1, 0)), sway=0.03 * math.sin(t * 2), hide=hide)
        elif t < 34.74:
            # dropped beside the car door, trailing back along the road
            rc.key(f, Vector((-2.05, 2.6, 0.06)), Vector((1, 0, 0)), rc_len(t), ground_dir=Vector((0.05, 1, 0)))
        else:
            # caught in the closed driver door: hangs from the door seam and trails back; tugged at 38.6-39.1
            tug = K([(38.5, 0.0), (38.85, 1.0, core.ease_out), (39.3, 0.15), (39.6, 0.0)], t)
            anc = CAR + Vector((0.97 + 0.3 * tug, 0.95, 0.62 + 0.18 * tug))
            rc.key(f, anc, Vector((1, -0.2, 0)), rc_len(t) - 0.3 * tug, ground_dir=Vector((0.1, 1, 0)))
        # case folder lid opens on the hood at 20.5
        lid = bpy.data.objects[fold['lid']]; lid.rotation_euler = (0, -math.pi * 0.97 * ease((t - 20.55) / 0.4) if t < 26.3 else 0, 0)
        lid.keyframe_insert('rotation_euler', frame=f)
        blid = bpy.data.objects[bro['lid']]
        blid.rotation_euler = (0, -math.pi * 0.95 * (1 - ease((t - 33.85) / 0.35)), 0); blid.keyframe_insert('rotation_euler', frame=f)
        # stacks on the hood (L8): appear 28.0, fine portion (top 30%) slides into the box on "equally" (29.48)
        for i, ((g, h0), fp) in enumerate(zip(stacks, fine_parts)):
            vis = 27.9 <= t < 31.9
            base_xy = HOOD + Vector(((-0.35, -0.6, 0.005), (0.5, -0.55, 0.005))[i])
            g.location = base_xy if vis else Vector((0, 0, -10)); g.rotation_euler = (0, 0, 0)
            g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
            grow = ease((t - 27.95) / 0.5)
            PW.set_stack_height(g, f, h0 * 0.7 * grow)
            # fine portion
            u = ease((t - 29.2) / 0.45)
            bx = hand_fn(A_o, 'R')(t) @ Vector((0.15, -0.12, 0.05))
            top = base_xy + Vector((0, 0, h0 * 0.7 * grow))
            pos = top.lerp(bx + Vector((0, 0, 0.12)), u)
            fp.location = pos if (vis and u < 0.98) else Vector((0, 0, -10)); fp.rotation_euler = (0, 0, 0)
            fp.keyframe_insert('location', frame=f); fp.keyframe_insert('rotation_euler', frame=f)
            PW.set_stack_height(fp, f, max(0.004, h0 * 0.3 * grow * (1 - 0.6 * u)))
        # seatbelt visible after the click (35.6)
        sc_ = 1.0 if 35.55 <= t else 0.0
        belt_c.scale = (sc_, sc_, sc_); belt_c.keyframe_insert('scale', frame=f)
    # fine-portion material: red band so the DAY FINE share reads
    red = M.principled('FineBand', '#d4483b', rough=0.6)
    for fp in fine_parts:
        o = [c for c in bpy.data.objects[fp['body']].children][0]; o.data.materials[0] = red

    # ---------------------------------------------------------- camera (street)
    cam = C.make_camera('Cam', lens=30, sensor=36, fstop=1.8)
    E = Vector; hc = lambda A, t: A.root_matrix(t)[0].translation + Vector((0, 0, 0.75))
    eye = [
        (0.0, E((-0.6, -8.6, 2.9))), (1.6, E((-1.0, -6.2, 1.9))), (3.3, E((-2.0, -4.7, 1.7))), (4.1, E((-1.0, -3.6, 1.7))),
        (5.97, E((-1.1, -2.6, 1.45))),
        (12.97, E((-1.1, -5.2, 1.65))), (14.2, E((-2.0, -4.2, 1.6))), (15.25, E((-2.55, -3.5, 1.75))), (16.1, E((-1.4, -4.6, 1.65))), (17.6, E((0.5, -1.2, 1.62))), (19.25, E((0.3, -0.3, 1.6))),
        (19.27, E((1.3, 0.7, 1.85))), (22.6, E((1.4, 1.2, 1.8))), (23.4, E((-0.3, 1.5, 1.7))), (24.4, E((0.9, 0.9, 1.8))), (25.2, E((1.3, 1.1, 1.8))), (26.2, E((1.2, 1.5, 1.85))),
        (26.25, E((-3.3, -3.4, 2.45))), (27.9, E((-3.5, -3.1, 2.4))), (28.9, E((-3.05, -2.2, 2.0))), (29.7, E((-3.0, -1.9, 1.85))), (30.6, E((-3.2, -3.0, 2.3))), (31.9, E((-2.6, -3.2, 2.3))),
        (32.07, E((-2.0, -2.5, 1.75))), (33.6, E((-2.25, -1.85, 1.65))), (34.7, E((-2.45, -1.3, 1.75))),
        (34.75, E((-1.6, -0.4, 1.75))), (36.85, E((-1.9, 0.2, 1.65))), (37.7, E((-1.45, 1.35, 1.45))), (38.5, E((-0.55, 1.45, 1.45))), (39.4, E((-0.5, 1.6, 1.5))), (40.8, E((-1.35, 1.7, 1.5))),
    ]
    tgt = [
        (0.0, E((-2.9, -0.5, 1.15))), (1.6, E((-2.9, -0.5, 1.3))), (3.3, E((-3.3, -1.6, 1.45))), (4.1, E((-2.0, 1.2, 1.25))),
        (5.97, E((-2.4, 1.3, 0.9))),
        (12.97, E((-3.1, -1.5, 1.3))), (14.2, E((-3.0, -1.6, 1.3))), (15.25, E((-3.45, -1.95, 1.6))), (16.1, E((-3.0, -1.3, 1.3))), (17.6, E((-2.0, 1.5, 1.3))), (19.25, E((-2.1, 1.6, 1.25))),
        (19.27, E((-2.7, 0.85, 1.35))), (22.6, E((-2.8, 1.05, 1.35))), (23.4, E((-2.3, 1.75, 1.4))), (24.4, E((-2.6, 1.0, 1.4))), (25.2, E((-2.8, 1.1, 1.35))), (26.2, E((-5.0, 3.0, 1.8))),
        (26.25, E((-3.85, 0.8, 1.0))), (27.9, E((-3.9, 0.8, 1.0))), (28.9, E((-3.85, 0.9, 1.05))), (29.7, E((-3.85, 0.9, 1.05))), (30.6, E((-3.7, 0.8, 1.1))), (31.9, E((-3.6, 0.8, 1.1))),
        (32.07, E((-2.8, 0.5, 1.4))), (33.6, E((-2.8, 0.45, 1.35))), (34.7, E((-2.75, 0.4, 1.55))),
        (34.75, E((-3.4, 3.0, 1.15))), (36.85, E((-3.5, 3.1, 1.15))), (37.7, E((-2.9, 3.0, 1.25))), (38.5, E((-3.1, 3.45, 1.1))), (39.4, E((-3.1, 3.4, 1.2))), (40.8, E((-3.0, 3.3, 1.2))),
    ]
    lens = [(0, 26), (1.6, 30), (26.24, 30), (26.25, 26), (32.0, 26), (32.07, 30), (34.7, 30), (34.75, 32), (40.8, 32)]
    # hard cuts at shot boundaries: keys duplicated a hair apart
    move = cam_track(eye, tgt, lens)
    def focus(t, e):
        if t < 3.6: p = hc(A_s, t) if t > 2.4 else hc(A_o, t)
        elif t < 6.0: p = hc(A_h, t)
        elif t < 16.3: p = hc(A_s, t)
        elif t < 26.3: p = hc(A_h, t) if t < 19.3 or 22.4 < t < 25.3 else hc(A_o, t)
        elif t < 34.74: p = hc(A_h, t)
        else: p = hc(A_h, t)
        return (p - e).length
    return (A_h, A_s, A_o), move, focus, dict(cam=cam, rc=rc, hero=hero)

# =============================================================== OFFICE
def build_office(frames):
    from sets import office as OFFICE_SET
    S = OFFICE_SET(wall='#e9edf0')
    core.compositor(bloom=0.25, bloom_size=0.55, threshold=1.6, vignette=0.22, saturation=1.06)
    if 'OF.wbt' in bpy.data.objects: bpy.data.objects['OF.wbt'].data.body = 'DAY FINE'
    coll = core.collection('OfficeProps'); cast = core.collection('Cast')
    core.area('KeyA', (-1.8, -3.2, 3.2), (55, 0, -25), energy=260, color=(1.0, 0.9, 0.8), size=3.0)
    core.area('FillA', (0.0, -0.5, 2.85), (0, 0, 0), energy=60, color=(1.0, 0.97, 0.92), size=4.0)
    core.point('DeskLamp', (-0.85, -0.25, 1.35), energy=60, color=(1.0, 0.62, 0.35), radius=0.08)
    core.point('Practical2', (2.6, 1.0, 2.2), energy=120, color=(1.0, 0.7, 0.45), radius=0.3)
    core.area('RimA', (2.2, 1.5, 2.6), (60, 0, 140), energy=150, color=(0.85, 0.92, 1.0), size=2.0)
    if 'OF.carpet' in bpy.data.materials:
        bpy.data.materials['OF.carpet'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = M.hexc('#8f8478')
    hero, stu, cop = make_cast(cast)
    DESK = Vector((0.0, -0.55, 0))
    dk = LIB.import_model('ph.metal_office_desk', location=DESK, rotation=(0, 0, 0), scale=1.0, coll=coll)
    lo, hi = LIB.bounds(dk); top = hi.z
    print('[desk]', tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi))
    # police notice board behind the officer
    nb = P.box('Notice', (2.2, 0.05, 0.85), (0.0, 1.0, 2.38), M.principled('NoticeM', '#2a3550', rough=0.5), coll=coll, bevel=0.02)
    P.text('Notice.t', 'TRAFFIC POLICE', 0.14, M.principled('NoticeT', '#ffffff', rough=0.4), (0.0, 0.97, 2.58), coll=coll, extrude=0.003, font=N.FONT_B)
    P.text('Notice.t2', 'FINE = DAYS OF INCOME', 0.075, M.principled('NoticeT2', '#ffd23f', rough=0.4), (0.0, 0.97, 2.25), coll=coll, extrude=0.003, font=N.FONT_B)
    N.speed_sign('OffSign', '50', (1.35, 0.95, 0), 0.0, coll, size=0.42, pole_h=1.25)
    INK.ink_world([coll], thickness=0.015, rel=0.002, max_thickness=0.04)
    A_h = KP.Actor(hero, FPS, seed=0.7); A_s = KP.Actor(stu, FPS, seed=1.9); A_o = KP.Actor(cop, FPS, seed=3.1)
    A_o.root(0, (0.0, 0.4), 0.0)
    A_s.root(0, (-0.95, -1.35), 0.75)
    A_h.root(0, (0.95, -1.35), -0.75)
    zt = top  # desk top height
    hl = lambda z: z - STAND  # world z -> torso-local z (no torso tilt)
    # officer: lays slips (6.0-7.0), lifts DAY FINE folder (7.8), stamps FIXED PRICE (9.55), tabs/stacks (10.6+)
    A_o.at(5.9, 0.01, hands={'L': (0.3, -0.42, 0.42), 'R': (-0.3, -0.42, 0.42)}, head=(-0.1, 0, 0))
    A_o.at(6.3, 0.5, hands={'L': (0.35, -0.55, hl(zt) + 0.05), 'R': (-0.3, -0.55, hl(zt) + 0.05)}, head=(-0.35, 0, 0), torso=(0.15, 0, 0))
    A_o.at(7.2, 0.4, hands={'L': (0.2, -0.5, hl(zt) + 0.05), 'R': (-0.2, -0.5, hl(zt) + 0.05)}, head=(-0.3, 0, 0))
    A_o.at(7.6, 0.4, over=0.12, hands={'L': (0.2, -0.42, 0.52), 'R': (-0.2, -0.42, 0.52)}, head=(0.05, 0, 0), torso=(0, 0, 0))
    A_o.at(9.2, 0.25, hands={'R': (-0.35, -0.5, 0.45), 'L': (0.3, -0.2, 0.22)}, head=(-0.3, -0.2, 0), torso=(0.1, 0, 0))
    A_o.at(9.55, 0.12, hands={'R': (-0.35, -0.55, hl(zt) + 0.12)})
    A_o.at(9.8, 0.3, hands={'R': (-0.35, -0.5, 0.35)})
    A_o.at(10.5, 0.4, hands={'L': (0.25, -0.55, hl(zt) + 0.06), 'R': (-0.25, -0.55, hl(zt) + 0.06)}, head=(-0.4, 0, 0), torso=(0.12, 0, 0))
    A_o.at(12.1, 0.4, head=(-0.1, 0.4, 0), hands={'L': (0.3, -0.3, 0.25), 'R': (-0.3, -0.3, 0.25)}, torso=(0, 0, 0))
    A_o.mouth(0, 'flat')
    # student: points at his cheap slip, watches the tabs, small stack
    A_s.at(5.9, 0.01, hands={'L': (0.33, -0.08, 0.2), 'R': (-0.33, -0.08, 0.2)}, head=(-0.2, 0, 0))
    A_s.at(8.0, 0.4, head=(0.05, 0, 0)); A_s.at(11.4, 0.4, head=(-0.3, 0, 0))
    A_s.at(11.95, 0.35, hands={'R': (-0.05, -0.55, hl(zt) + 0.1)}, head=(-0.3, 0.1, 0))
    A_s.at(12.5, 0.35, hands={'R': (-0.33, -0.08, 0.2)}, head=(-0.05, -0.5, 0))
    A_s.mouth(0, 'smile'); A_s.mouth(12.6, 'o')
    # hero: tries to point at the cheap slip, retracts; proud of the tall stack, then the smile drops
    A_h.at(5.9, 0.01, hands={'L': (0.33, -0.08, 0.22), 'R': (-0.33, -0.08, 0.22)}, head=(-0.15, 0, 0)); A_h.mouth(0, 'smirk')
    A_h.at(8.6, 0.35, over=0.1, hands={'R': (-0.15, -0.6, 0.35)}, head=(-0.2, -0.2, 0))
    A_h.at(9.7, 0.3, hands={'R': (-0.33, -0.08, 0.22)}, head=(0, 0, 0)); A_h.mouth(9.7, 'flat')
    A_h.at(11.95, 0.35, hands={'L': (0.05, -0.55, hl(zt) + 0.1)}, head=(-0.25, 0, 0))
    A_h.at(12.3, 0.3, hands={'L': (0.33, -0.08, 0.22), 'R': (-0.2, -0.1, 0.55)}, head=(0.1, 0, 0), torso=(-0.08, 0, 0)); A_h.mouth(12.25, 'smirk')
    A_h.at(12.65, 0.25, hands={'R': (-0.33, -0.08, 0.22)}, head=(-0.25, -0.1, 0), torso=(0, 0, 0)); A_h.mouth(12.7, 'worried'); A_h.eyes(12.7, -1.0)
    # props
    s50 = ticket('OSlip50', '$50', coll); rcpt = PW.slip('ORcpt', 0.3, 0.5, [('SPEEDING', 0.04, '#20242a', 0.18), ('$100,000+', 0.058, '#c0392b', 0.04),
                                                                         ('DAY FINE', 0.032, '#1f5aa6', -0.12)], coll)
    # extra folded receipt pile under the receipt (it is long)
    pile = P.box('ORcptPile', (0.3, 0.25, 0.08), (0, 0, 0), PW.receipt_mat(), coll=coll)
    fold = PW.folder('DayFolder', 0.5, 0.36, 'DAY FINE', coll, color='#1f5aa6', size=0.085)
    card = bpy.data.objects.new('FixedCard', None); core.link(card, coll)
    P.box('FixedCard.b', (0.42, 0.012, 0.2), (0, 0, 0.1), M.principled('FixedM', '#fbfaf4', rough=0.6), card, coll, bevel=0.004)
    P.text('FixedCard.t', 'FIXED PRICE', 0.05, M.principled('FixedT', '#20242a', rough=0.5), (0, -0.008, 0.1), parent=card, coll=coll, extrude=0.001, font=N.FONT_B)
    xs = []
    for k, r in enumerate((0.55, -0.55)):
        x = P.box(f'FixedX{k}', (0.46, 0.006, 0.035), (0, -0.014, 0.1), M.principled('StampRed', '#d42a2a', rough=0.5), card, coll, rot=(0, r, 0))
        xs.append(x)
    stamp = bpy.data.objects.new('Stamp', None); core.link(stamp, coll)
    P.cylinder('Stamp.h', 0.035, 0.12, (0, 0, 0.06), M.principled('StampH', '#5a3a22', rough=0.4), stamp, coll)
    P.box('Stamp.b', (0.09, 0.06, 0.03), (0, 0, -0.01), M.principled('StampB', '#d42a2a', rough=0.5), stamp, coll, bevel=0.005)
    strips = []
    for i in range(2):
        st = bpy.data.objects.new(f'ODays{i}', None); core.link(st, coll); tabs = []
        for k in range(10):
            tb = P.box(f'ODays{i}.tab{k}', (0.045, 0.012, 0.07), (-0.23 + k * 0.051, 0, 0.035), M.principled(f'OTab{k % 2}', ['#ffd23f', '#f6efe0'][k % 2], rough=0.5), st, coll, bevel=0.004)
            tabs.append(tb)
        P.box(f'ODays{i}.base', (0.54, 0.06, 0.02), (0, 0.0, 0.0), M.principled('OStripBase', '#3a3f48', rough=0.5), st, coll)
        P.text(f'ODays{i}.lab', 'DAYS', 0.05, M.principled('OStripLab', '#20242a', rough=0.5), (0, -0.035, 0.012), rot=(math.radians(60), 0, 0),
               parent=st, coll=coll, extrude=0.001, font=N.FONT_B)
        strips.append((st, tabs))
    stacks = []
    for i, h1 in enumerate((0.05, 0.62)):
        g = PW.cash_stack(f'OStack{i}', 0.3, 0.15, coll)
        tray = P.box(f'OTray{i}', (0.38, 0.22, 0.03), (0, 0, -0.015), M.principled('TrayM', '#3a3f48', rough=0.4), g, coll, bevel=0.005)
        P.text(f'OTray{i}.t', 'DAILY INCOME', 0.03, M.principled('TrayT', '#ffffff', rough=0.4), (0, -0.112, -0.015), rot=(math.radians(90), 0, 0),
               parent=g, coll=coll, extrude=0.0005, font=N.FONT_B)
        stacks.append((g, h1))
    who = [P.text(f'OWho{i}', nm, 0.045, M.principled('WhoT', '#20242a', rough=0.5), (0, 0, 0), coll=coll, extrude=0.001, font=N.FONT_B)
           for i, nm in enumerate(('STUDENT', 'CEO'))]
    # placements on the desk (desk top zt; desk spans x -1..1, y around DESK.y)
    Y0 = DESK.y - 0.12
    att = []
    att.append(PW.Attach(s50, [(0, ('hand', hand_fn(A_o, 'R'), (0.0, -0.02, 0.2), (0, 0, 0))),
                               (6.75, ('world', (-0.55, Y0 - 0.15, zt + 0.004), (math.radians(-90), 0, 0)))], blend=0.3))
    att.append(PW.Attach(rcpt, [(0, ('hand', hand_fn(A_o, 'L'), (0.0, -0.02, 0.24), (0, 0, 0))),
                                (6.75, ('world', (0.55, Y0 - 0.15, zt + 0.09), (math.radians(-90), 0, 0)))], blend=0.3))
    att.append(PW.Attach(pile, [(0, ('world', (0.55, Y0 - 0.15, zt + 0.04), (0, 0, 0)))]))
    att.append(PW.Attach(fold, [(0, ('world', (-0.25, Y0 + 0.15, zt + 0.003), (0, 0, 0))),
                                (7.45, ('hand', hand_fn(A_o, 'R'), (0.25, -0.03, 0.0), (math.radians(90), 0, 0))),
                                (9.25, ('world', (-0.25, Y0 + 0.2, zt + 0.003), (0, 0, 0)))], blend=0.3))
    card_rot = lambda t: (math.radians(88) * ease((t - 9.95) / 0.3), 0, 0)
    att.append(PW.Attach(card, [(0, ('world', (0.0, Y0 - 0.05, zt), card_rot))]))
    att.append(PW.Attach(stamp, [(0, ('world', (-0.75, Y0 + 0.2, zt + 0.02), (0, 0, 0))),
                                 (9.15, ('hand', hand_fn(A_o, 'R'), (0, 0, -0.05), (0, 0, 0))),
                                 (10.2, ('world', (-0.75, Y0 + 0.2, zt + 0.02), (0, 0, 0)))], blend=0.2))
    for i, (st, tabs) in enumerate(strips):
        att.append(PW.Attach(st, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                  (10.4, ('world', (lambda i: (lambda t: Vector((-0.42 + 0.84 * i, K([(10.4, Y0 + 0.5), (10.9, Y0 - 0.22)], t), zt + 0.012))))(i), (0, 0, 0)))], blend=0.01))
    for i, (g, h1) in enumerate(stacks):
        att.append(PW.Attach(g, [(0, ('world', (0, 0, -10), (0, 0, 0))),
                                 (10.4, ('world', (-0.42 + 0.84 * i, Y0 + 0.12, zt + 0.03), (0, 0, 0)))], blend=0.01))
        att.append(PW.Attach(who[i], [(0, ('world', (-0.42 + 0.84 * i, Y0 + 0.02, zt + 0.06), (math.radians(90), 0, 0)))]))
    A_o.bake(frames); A_s.bake(frames); A_h.bake(frames)
    for f in frames:
        t = tf(f)
        for at_ in att: at_.key(f, t)
        lid = bpy.data.objects[fold['lid']]; lid.rotation_euler = (0, 0, 0); lid.keyframe_insert('rotation_euler', frame=f)
        for x in xs:
            sc = ease((t - 9.62) / 0.08); x.scale = (sc, 1, sc); x.keyframe_insert('scale', frame=f)
        for i, (st, tabs) in enumerate(strips):
            for k, tb in enumerate(tabs):
                u = ease((t - (11.25 + 0.06 * k)) / 0.12)
                tb.rotation_euler = (math.radians(-90) * (1 - u), 0, 0); tb.keyframe_insert('rotation_euler', frame=f)
        for i, (g, h1) in enumerate(stacks):
            h = K([(10.4, 0.004), (11.85, 0.004), (12.35 if i == 0 else 12.6, h1, core.ease_out)], t)
            PW.set_stack_height(g, f, h)
    cam = C.make_camera('Cam', lens=32, sensor=36, fstop=1.8)
    E = Vector
    eye = [(5.97, E((-1.2, -4.9, 2.05))), (7.6, E((-0.5, -4.6, 2.0))), (9.4, E((0.3, -4.3, 1.95))), (10.45, E((0.4, -4.2, 1.9))),
           (11.2, E((-0.4, -3.5, 1.7))), (12.2, E((-0.1, -3.6, 1.75))), (12.97, E((0.15, -3.75, 1.8)))]
    tgt = [(5.97, E((0.0, -0.4, 1.35))), (7.6, E((0.0, -0.4, 1.4))), (9.4, E((0.0, -0.5, 1.3))), (10.45, E((0.0, -0.5, 1.3))),
           (11.2, E((-0.15, -0.6, 1.1))), (12.2, E((0.2, -0.6, 1.15))), (12.97, E((0.4, -0.8, 1.3)))]
    move = cam_track(eye, tgt)
    def focus(t, e):
        if t < 10.9: p = E((0, -0.5, 1.2))
        elif t < 12.4: p = E((0.2 if t > 11.9 else -0.2, Y0, zt + 0.15))
        else: p = A_h.root_matrix(t)[0].translation + E((0, 0, 0.8))
        return (p - e).length
    return (A_h, A_s, A_o), move, focus, dict(cam=cam, hero=hero)

# =============================================================== QA: overlap + static composition
OBST = ('ExecCar', 'Police', 'Scooter', 'Limit50', 'AdStand', 'Shelter', 'Park', 'metal_office_desk', 'OffSign', 'Notice')
SEATS = {'Exec': ('ExecCar.seat', 'ExecCar.back', 'ExecCar.floor', 'ExecCar.body'), 'Student': ('Scooter.seat', 'Scooter.rear', 'Scooter.floor')}


def _bean_parts(b):
    return [o for o in b.root.children_recursive if o.type in ('MESH', 'CURVE') and not o.name.endswith(('.brand',))
            and not any(k in o.name for k in ('.mouth', '.eye', '.lid', '.brow', '.dimple', '.chain', 'Seatbelt', 'Stu.badge', '.rim', '.br', '.arm.'))]


def _world_mesh(o, dg, evaluated=False):
    from mathutils.bvhtree import BVHTree
    if o.type == 'MESH' and not evaluated:
        me = o.data; mw = o.matrix_world
        vs = [mw @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]
    else:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world
        vs = [mw @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear()
    return vs, ps


HELD = r'Slip|Receipt|ORcpt|Assess|Radar|Note|Wallet|Concert|CaseFile|ExecCard|Handset|DayFolder|Brochure|Phone|Helmet|Printer|FineBox|Stamp|DayStrip|ODays|OStack|Stack|FixedCard|OWho'
CONTACTS = [(r'\.(hand|thumb|arm)', HELD, 0.10),
            (r'\.(body|outer|leg[LR]|shoe[LR])', r'ExecCar\.(seat|back|floor)|Scooter\.(seat|rear|floor)', 0.05),
            # seated driver: shins/shoes go into the convertible's footwell, which the smoothed body mesh closes
            # under the dash cowl (hidden by the door; a real car is hollow there)
            (r'^Exec\.(leg[LR]|shoe[LR])$', r'^ExecCar\.body$', 0.20)]


def overlap_check(acts, frames, kind, step):
    from lib import qa_overlap as QO
    lc = bpy.data.collections.get('LibCache')
    cache = {o.name for o in lc.all_objects} if lc else set()
    beans = {A.b.name: A.b for A in acts}
    rep = QO.check(beans, frames[::step], contacts=CONTACTS, tol=0.01,
                   skip=lambda o: o.name in cache or 'glass' in o.name.lower() or o.name.startswith(('Receipt.s', 'FogBox')))
    QO.write(rep, os.path.join(FILM, 'review', f'overlap-{kind}-{frames[0]}-{frames[-1]}.txt'), f'finland-day-fine {kind}')
    lines = [f"FAIL {k} {e['max'] * 100:.1f} cm" for k, e in rep['fails'].items()]
    return len(rep['fails']), lines


def static_check(move, frames, win=90):
    out = []
    ev = {f: move(tf(f)) for f in frames}
    fs = sorted(frames)
    for i, f in enumerate(fs):
        j = [g for g in fs[i:] if g <= f + win]
        if j[-1] < f + win: break
        e0, t0 = Vector(ev[f][0]), Vector(ev[f][1]); l0 = ev[f][3] or 0
        de = max((Vector(ev[g][0]) - e0).length for g in j); dt = max((Vector(ev[g][1]) - t0).length for g in j)
        dl = max(abs((ev[g][3] or 0) - l0) for g in j)
        if de < 0.35 and dt < 0.3 and dl < 2: out.append(f)
    return out

# =============================================================== main
def main():
    if a.stills:
        req = [int(x) for x in a.stills.split(',')]
    else:
        req = list(range(a.start, a.end + 1))
    groups = {'office': [f for f in req if OFFICE[0] <= f <= OFFICE[1]], 'street': [f for f in req if not (OFFICE[0] <= f <= OFFICE[1])]}
    for kind, frames in groups.items():
        if not frames: continue
        core.reset_scene()
        core.preset(a.preset, FPS, TOTAL, width=a.width or None)
        # bake the requested frames plus one neighbour each side (stable linear interpolation)
        bf = sorted(set(frames))
        if kind == 'street':
            acts, move, focus, W, hero, stu, ofc, extra = build_street(bf)
        else:
            acts, move, focus, extra = build_office(bf)
        cam = extra['cam']
        C.bake_camera(cam, move, bf, FPS, focus=focus, shake=0.6)
        bake_linear()
        print(f'[build {kind}] {time.time() - T0:.1f}s, {len(bf)} frames', flush=True)
        if a.overlap:
            fails, lines = overlap_check(acts, bf, kind, a.overlap)
            sc = static_check(move, bf)
            rep = os.path.join(FILM, 'review', f'overlap-{kind}-{bf[0]}-{bf[-1]}.txt')
            with open(rep, 'a') as fh: fh.write(f'static >3 s camera windows (start frames): {len(sc)} {sc[:20]}\n')
            print(f'[overlap] {kind}: {fails} failures, static windows {len(sc)} -> {rep}', flush=True)
            for l in lines[:40]: print('  ', l)
            if sc: print('   static starts', sc[:10], '...', sc[-3:])
            continue
        if a.clipcheck:
            worst = {}
            for f in bf:
                t = tf(f); e = Vector(move(t)[0])
                for A in acts:
                    Rm = A.root_matrix(t)[0]
                    for nm, lp in (('body', (0, 0, 0.34)), ('head', (0, 0, 0.98))):
                        d = (Rm @ Vector(lp) - e).length
                        k = (A.b.name, nm)
                        if d < worst.get(k, (9, 0))[0]: worst[k] = (d, f)
            for k, (d, f) in sorted(worst.items()):
                print(f'[clip] {k[0]:8s} {k[1]:4s} min dist {d:.2f} m at f{f}' + ('  <-- TOO CLOSE' if d < 0.7 else ''))
            continue
        if a.brandcheck:
            if kind == 'street' and 'Exec.brand' in bpy.data.objects:
                C.assert_brand([bpy.data.objects['Exec.brand']], cam, bf, FPS)
                if 'AdStand.poster' in bpy.data.objects:
                    secs, ok = poster_visibility(bpy.data.objects['AdStand.poster'], cam, bf)
                    print(f'[brand] poster readable {secs:.2f}s longest run, frames {ok[:1]}..{ok[-1:]} ({len(ok)})')
            continue
        if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
        render_frames(bf, cam)
    print(f'[done] {time.time() - T0:.1f}s', flush=True)


main()
