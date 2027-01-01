"""Finland: The Day Fine, v2 (2026-11-20): bean2 cast + anim2 snappy actions + stylise palette (dusk street with warm
practicals, warm office). Replaces film.py (old cast). Frame f (1-based) = voice time (f-1)/30 s.
  street: frames 1-179 and 390-1223      office: frames 180-389
renderq:  Blender -b -P films/finland-day-fine/shots/film2.py -- --preset final --anim --start A --end B --out DIR
          (--greedy: one Blender process renders the rest of the segment; later chunk calls exit at once)
stills:   Blender -b -P .../film2.py -- --preset preview --stills 30,120 --out DIR --tag v2
qa:       Blender -b -P .../film2.py -- --preset preview --qa street|office [--step 3]
"""
import sys, os, math, time, random, argparse, json
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(FILM, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender'))
import bpy
from mathutils import Vector, Matrix, Euler
from lib import core, materials as M, library as LIB, camera as C, props as P, ink as INK
from lib import nordic as N, paperwork as PW, bean2 as B2, anim2 as A, qa_body as QB, stylise as STY

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--preset', default='preview'); ap.add_argument('--anim', action='store_true')
ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=1223)
ap.add_argument('--out', default=os.path.join(FILM, 'review', 'stills2')); ap.add_argument('--stills', default='')
ap.add_argument('--tag', default='v2'); ap.add_argument('--width', type=int, default=0); ap.add_argument('--greedy', action='store_true')
ap.add_argument('--qa', default=''); ap.add_argument('--step', type=int, default=3); ap.add_argument('--save', default='')
a = ap.parse_args(argv)

FPS, TOTAL = 30, 1223
OFFICE = (180, 389)
LIB.EXTRA_DIRS.append(os.path.join(REPO, 'films', '_blender-pilot', 'downloads'))
POSTER = os.path.join(FILM, 'assets', 'sticky-tales-poster.png')
FONT_B = N.FONT_B
T0 = time.time()
TIM = json.load(open(os.path.join(FILM, 'timing.json')))
WORDS = [dict(word=w['text'], start=w['start'], end=w['end']) for s in TIM['shots'] for w in s['words']]
def words(t0, t1): return [w for w in WORDS if t0 <= w['start'] < t1]
def tf(f): return (f - 1) / FPS
def X(name, **kw): return dict(B2.EXPRESSIONS[name], **kw)    # r6c expression preset as a numeric face dict (blends)
ease = core.ease_in_out
K = core.keys


def segment_of(f):
    if OFFICE[0] <= f <= OFFICE[1]: return 'office', OFFICE
    return ('street', (1, 179)) if f < OFFICE[0] else ('street', (390, TOTAL))


def fpath(f): return os.path.join(a.out, f'f_{f:04d}.png')


# ======================================================================== shared helpers
def make_cast(coll):
    hero = B2.make_character('Exec', 'hero', hair='sidepart', colors={'body': '#7b3a8c', 'hair': '#2b1b14', 'shoes': '#1e1a26'},
                             tee_brand=True, props=('phone', 'briefcase'), coll=coll)
    stu = B2.make_character('Student', 'student', hair='curls', colors={'body': '#2f8fd6', 'hair': '#3a2618'}, coll=coll)
    cop = B2.make_character('Officer', 'police', props=('clipboard',), coll=coll)
    return hero, stu, cop


class Follow:
    """A prop that follows a character's hand (position) with the character's heading, or sits in the world."""
    def __init__(self, obj, sched, tilt=(0, 0, 0)):
        self.o, self.s, self.tilt = obj, sched, tilt
        obj.rotation_mode = 'XYZ'

    def key(self, f, t, HW):
        cur = None
        for e in self.s:
            if e[0] <= t: cur = e
        o = self.o
        if cur is None or cur[1] == 'hide':
            o.location = (0, 0, -20); o.rotation_euler = (0, 0, 0)
        elif cur[1] == 'world':
            o.location = Vector(cur[2]); o.rotation_euler = cur[3]
        else:  # ('hand', ch, side, local offset, extra rot)
            _, _, ch, side, off, rot = cur
            pos, head = HW[ch.name][side], HW[ch.name]['h']
            R = Matrix.Rotation(head, 3, 'Z')
            o.location = pos + R @ Vector(off); o.rotation_euler = (rot[0], rot[1], head + rot[2])
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)


def hand_world(chars, frames):
    """{f: {name: {'L': wrist-centre, 'R': ..., 'h': heading}}} from the baked armatures."""
    s = bpy.context.scene; out = {}
    for f in frames:
        s.frame_set(f); d = {}
        for ch in chars:
            arm = ch.arm; mw = arm.matrix_world; e = {}
            for k in ('L', 'R'):
                pb = arm.pose.bones['hand.' + k]
                e[k] = mw @ (pb.head + (pb.tail - pb.head) * 0.6)
            e['h'] = arm.matrix_world.to_euler('XYZ').z
            d[ch.name] = e
        out[f] = d
    return out


def show_keys(objs, frames, fn):
    for f in frames:
        on = fn(tf(f))
        for o in objs:
            for x in [o] + list(o.children_recursive):
                x.hide_render = not on; x.keyframe_insert('hide_render', frame=f)


def lib_car(name, model, center, heading_deg, length, coll, height=1.5):
    root = LIB.import_model(model, coll=coll, parent_name=name)
    lo, hi = LIB.bounds(root); dx, dy = hi.x - lo.x, hi.y - lo.y
    rot = 0.0 if dy >= dx else math.pi / 2
    sc = length / max(dx, dy); sz = height / (hi.z - lo.z)
    root.scale = (sc, sc, sz); root.rotation_euler = (0, 0, rot + math.radians(heading_deg))
    lo, hi = LIB.bounds(root); c = (lo + hi) / 2
    root.location = Vector((center[0] - c.x, center[1] - c.y, -lo.z))
    return root


def screen_text(name, body, size, col, loc, rot, coll, estr=2.5):
    t = P.text(name, body, size, M.emissive(name + '.m', col, estr, base=col), loc, rot=rot, coll=coll, extrude=0.004, font=FONT_B)
    return t


def scooter(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    body = M.principled(name + '.paint', '#2fc4b2', rough=0.4); dark = M.principled(name + '.dark', '#1d1f24', rough=0.5)
    seatm = M.principled(name + '.seat', '#2a2422', rough=0.5); tyre = M.principled(name + '.tyre', '#151517', rough=0.8)
    P.box(name + '.floor', (0.42, 0.75, 0.08), (0, 0.0, 0.3), body, g, coll, bevel=0.03)
    P.box(name + '.rear', (0.46, 0.75, 0.42), (0, 0.5, 0.5), body, g, coll, bevel=0.16)
    P.box(name + '.shield', (0.44, 0.14, 0.75), (0, -0.42, 0.65), body, g, coll, bevel=0.06, rot=(math.radians(-12), 0, 0))
    P.box(name + '.seat', (0.34, 0.62, 0.1), (0, 0.42, 0.77), seatm, g, coll, bevel=0.05)
    P.cylinder(name + '.stem', 0.035, 0.6, (0, -0.52, 0.85), dark, g, coll, rot=(math.radians(-15), 0, 0))
    P.box(name + '.bar', (0.62, 0.05, 0.05), (0, -0.58, 1.12), dark, g, coll, bevel=0.02)
    P.box(name + '.headl', (0.2, 0.08, 0.12), (0, -0.62, 1.05), M.emissive(name + '.lamp', '#fff4dc', 3.0, base='#ffffff'), g, coll, bevel=0.04)
    for y in (-0.62, 0.62):
        P.cylinder(name + '.tyre', 0.2, 0.12, (0, y, 0.2), tyre, g, coll, seg=32, rot=(0, math.pi / 2, 0))
    return g


def fast_final():
    """FAST CEL FINAL: 1080x1920 EEVEE, few TAA samples, no ray tracing, cheap shadows, no motion blur."""
    s = bpy.context.scene; e = s.eevee
    e.taa_render_samples = 6; e.use_raytracing = False; e.use_fast_gi = False
    e.shadow_ray_count = 1; e.shadow_step_count = 2; e.shadow_resolution_scale = 0.5
    s.render.use_motion_blur = False


CAM_DZ = [0.0]   # camera height follows the cast height (staged on r5 beans: head centre 1.355 m)


def cam_shots(shots, tdz=0.0):
    """shots: [(t0, t1, [(t, eye, tgt, lens), ...])] -> move(t) (eased between keys; hard cut at shot starts)."""
    def move(t):
        sh = shots[0]
        for s_ in shots:
            if s_[0] <= t: sh = s_
        ks = sh[2]
        if t <= ks[0][0]: k0 = k1 = ks[0]; u = 0
        else:
            k0 = ks[-1]; k1 = ks[-1]; u = 0
            for x, y in zip(ks, ks[1:]):
                if x[0] <= t <= y[0]: k0, k1 = x, y; u = ease((t - x[0]) / max(1e-6, y[0] - x[0])); break
        eye = Vector(k0[1]).lerp(Vector(k1[1]), u); tgt = Vector(k0[2]).lerp(Vector(k1[2]), u)
        eye.z += CAM_DZ[0]; tgt.z += CAM_DZ[0] + tdz
        lens = k0[3] + (k1[3] - k0[3]) * u
        return eye, tgt, 0.0, lens
    return move


def static_windows(move, frames, win=90):
    out = []; ev = {f: move(tf(f)) for f in frames}; fs = sorted(frames)
    for i, f in enumerate(fs):
        j = [g for g in fs[i:] if g <= f + win]
        if j[-1] < f + win: break
        e0, t0 = Vector(ev[f][0]), Vector(ev[f][1]); l0 = ev[f][3]
        de = max((Vector(ev[g][0]) - e0).length for g in j); dt = max((Vector(ev[g][1]) - t0).length for g in j)
        dl = max(abs(ev[g][3] - l0) for g in j)
        if de < 0.3 and dt < 0.25 and dl < 2: out.append(f)
    return out


def brand_runs(objs_fwd, cam, frames, min_h=0.018):
    """objs_fwd: [(obj, fn(frame)->world forward of the printed face)]: fully in frame, >= min_h tall, facing the camera
    (dot > 0.35), centre not occluded (ray hits the object or something within 15 cm of it). -> (longest run s, ok frames)"""
    s = bpy.context.scene; ok = []
    for f in frames:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cp = cam.matrix_world.translation
        for o, fwd in objs_fwd:
            x0, y0, x1, y1, z = C.screen_box(o, cam)
            if z <= 0 or x0 < 0 or x1 > 1 or y0 < 0 or y1 > 1 or (y1 - y0) < min_h: continue
            c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            if fwd(f).normalized().dot((cp - c).normalized()) < 0.35: continue
            hit, loc, nor, idx, ho, mx = s.ray_cast(dg, cp, (c - cp).normalized(), distance=(c - cp).length + 0.1)
            if hit and (loc - c).length > 0.15: continue
            ok.append(f); break
    run = best = 0; prev = None
    for f in ok:
        run = run + 1 if prev is not None and f == prev + 1 else 1; best = max(best, run); prev = f
    return best / FPS, ok


def poster_visibility(obj, cam, frames, min_h=0.04):
    s = bpy.context.scene; ok = []
    for f in frames:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cp = cam.matrix_world.translation
        x0, y0, x1, y1, z = C.screen_box(obj, cam)
        if z <= 0 or x0 < 0 or x1 > 1 or y0 < 0 or y1 > 1 or (y1 - y0) < min_h: continue
        n = (obj.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); c = obj.matrix_world.translation
        if n.dot((cp - c).normalized()) < 0.3: continue
        hit, loc, nor, idx, ho, mx = s.ray_cast(dg, cp, (c - cp).normalized(), distance=(c - cp).length + 0.05)
        if hit and ho is not None and ho != obj and (loc - c).length > 0.1: continue
        ok.append(f)
    run = best = 0; prev = None
    for f in ok:
        run = run + 1 if prev is not None and f == prev + 1 else 1; best = max(best, run); prev = f
    return best / FPS, ok


def prime(tls, frames, t_start=0.0):
    """anim2 clip contexts are created sequentially: evaluate every frame from the segment start up to the first
    requested frame (pure python, no keys) so any frame subset gives the same poses as a full pass."""
    f0 = int(round(t_start * FPS)) + 1
    for f in range(f0, max(frames) + 1):
        if OFFICE[0] <= f <= OFFICE[1] and t_start == 0.0: continue
        for tl in tls: tl.pose_at(tf(f))


# ======================================================================== STREET
FACE = 0.49   # heading facing the hook camera (south-east of the group)
ST = Vector((-3.35, -1.35)); OF = Vector((-2.75, -0.45)); HE = Vector((-2.55, 0.95))
CARC = Vector((-3.9, 3.75)); SCC = Vector((-4.45, -2.75))


def build_street(frames):
    env = core.collection('Env'); bld = core.collection('Buildings'); veg = core.collection('Veg')
    props = core.collection('Props'); veh = core.collection('Vehicles')
    core.sun('Sun', rot_deg=(68, 0, 30), energy=3.0, color=(1.0, 0.75, 0.5), angle_deg=2.0)
    L0, L1 = -60, 110; Lc = (L0 + L1) / 2; LL = L1 - L0
    road = M.principled('Road', '#7a7f96', rough=0.9)
    P.box('Road', (12, LL, 0.1), (0, Lc, -0.05), road, coll=env)
    bike = M.principled('BikeLane', '#c0503e', rough=0.9); pave = M.principled('Pave', '#d8c9a8', rough=0.9)
    curb = M.principled('Curb', '#c9c4bc', rough=0.9); grass = M.principled('Grass', '#5fa04a', rough=0.95)
    for sx in (-1, 1):
        P.box('Curb', (0.25, LL, 0.16), (sx * 6.1, Lc, 0.08), curb, coll=env, bevel=0.03)
        P.box('Bike', (1.8, LL, 0.15), (sx * 7.12, Lc, 0.075), bike, coll=env)
        P.box('Grass', (1.3, LL, 0.16), (sx * 8.67, Lc, 0.08), grass, coll=env)
        P.box('Pave', (4.6, LL, 0.15), (sx * 11.6, Lc, 0.075), pave, coll=env)
    yel = M.principled('PaintY', '#ffc21a', rough=0.5); wht = M.principled('PaintW', '#f4f1e6', rough=0.5)
    for i in range(int(LL / 6)): P.box('Dash', (0.13, 3.0, 0.012), (0, L0 + i * 6, 0.006), yel, coll=env)
    for sx in (-1, 1): P.box('Edge', (0.18, LL, 0.012), (sx * 5.7, Lc, 0.006), wht, coll=env)
    for k in range(9): P.box('Zebra', (0.55, 3.2, 0.012), (-4.4 + k * 1.1, -4.6, 0.007), wht, coll=env)
    for k in range(8): P.box('Zebra', (0.55, 3.2, 0.012), (1.1 + k * 1.1, -4.6, 0.007), wht, coll=env)
    for y in (-2.0, 7.5):
        P.box('Stop', (5.6, 0.3, 0.012), (-2.9, y, 0.007), wht, coll=env)
    for k in range(6): P.box('Hatch', (0.18, 1.6, 0.012), (-5.0, -1.0 + k * 1.6, 0.007), yel, coll=env, rot=(0, 0, 0.6))
    shops = ['KAHVILA', 'KIRJAKAUPPA', None, 'LEIPOMO', 'KUKKA', None, 'APTEEKKI', 'KAHVILA', None, 'R-KIOSKI']
    acc = ['teal', 'ochre', 'blue']
    for side, x0, fd in ((-1, -14.2, 90), (1, 14.2, -90)):
        y = -34; i = 0 if side < 0 else 3
        while y < 60:
            wd = [16, 13, 18, 14][i % 4]; fl = [5, 6, 4, 6, 5][i % 5]
            N.modern_block(f'Blk{side}_{i}', (x0, y + wd / 2, 0), fd, wd, 12, fl, shop=shops[i % len(shops)], seed=i * 7 + (side > 0) * 3,
                           coll=bld, cladding='render' if i % 3 else 'grey', accent=acc[i % 3], lit=0.9)
            y += wd + 0.5; i += 1
    for k in range(5):
        N.modern_block(f'Far{k}', (-24 + k * 12, 70, 0), 0, 11, 10, 7 + k % 3, seed=60 + k, coll=bld, cladding='render', accent=acc[k % 3], lit=0.9)
        N.modern_block(f'FarS{k}', (-24 + k * 12, -45, 0), 180, 11, 10, 6 + k % 3, seed=80 + k, coll=bld, cladding='grey', accent=acc[k % 3], lit=0.9)
    rnd = random.Random(5); lamps = []
    for side in (-1, 1):
        for k in range(11):
            y = -30 + k * 8 + rnd.uniform(-1.5, 1.5)
            N.birch(f'Birch{side}_{k}', (side * 8.67 + rnd.uniform(-0.2, 0.2), y, 0.16), height=rnd.uniform(8.5, 11.0), seed=k * 3 + (side > 0), coll=veg)
            if k % 2 == 0:
                LIB.import_model('ph.street_lamp_01', location=(side * 8.67, y + 4, 0.16), rotation=(0, 0, math.radians(90 if side < 0 else -90)), scale=1.1, coll=veg)
                if abs(y) < 26: lamps.append(((side * 8.0, y + 4, 6.2), 380))
    # signs + brand + LED speed board
    N.plaque('Plaque', 'SUOMI\nFINLAND', (-6.9, -0.1, 0.16), math.radians(75), props, w=1.5, h=0.85, pole_h=1.7, size=0.2)
    N.speed_sign('Limit50', '50', (-6.6, 6.6, 0.16), math.radians(95), props, size=0.8, pole_h=2.0)
    ad = bpy.data.objects.new('AdStand', None); core.link(ad, props); ad.location = (-8.0, -1.6, 0.16); ad.rotation_euler = (0, 0, math.radians(60))
    P.box('AdStand.f', (1.42, 0.22, 2.1), (0, 0, 1.55), M.principled('AdFrame', '#2a2e35', rough=0.6), ad, props, bevel=0.03)
    P.box('AdStand.leg', (0.5, 0.2, 0.5), (0, 0, 0.25), M.principled('AdFrame2', '#2a2e35', rough=0.6), ad, props, bevel=0.02)
    poster = N.image_plane('AdStand.poster', POSTER, 1.2, 1.78, (0, -0.115, 1.55), (0, 0, 0), ad, props, emission=0.9)
    N.image_plane('AdStand.posterB', POSTER, 1.2, 1.78, (0, 0.115, 1.55), (0, 0, math.pi), ad, props, emission=0.9)
    led = bpy.data.objects.new('LED', None); core.link(led, props); led.location = (-6.75, 1.6, 0.16); led.rotation_euler = (0, 0, math.radians(100))
    P.cylinder('LED.pole', 0.05, 2.0, (0, 0.12, 1.0), M.principled('LEDPole', '#3a3f48', rough=0.6), led, props)
    P.box('LED.box', (1.5, 0.14, 0.95), (0, 0.0, 2.35), M.principled('LEDBox', '#16181f', rough=0.6), led, props, bevel=0.04)
    P.box('LED.trim', (1.56, 0.12, 0.08), (0, 0.0, 2.86), M.principled('LEDTrim', '#ffc21a', rough=0.6), led, props, bevel=0.02)
    rot_t = (math.radians(90), 0, math.radians(180))   # text faces the board front (local -Y... after board rotation)
    def ltxt(nm, body, size, col, z=2.35):
        t = P.text('LED.' + nm, body, size, M.emissive('LEDm.' + col, col, 2.2, base=col), (0, -0.075, z), rot=(math.radians(90), 0, 0),
                   parent=led, coll=props, extrude=0.002, font=FONT_B)
        return t
    P.box('LED.brandplate', (1.5, 0.1, 0.62), (0, 0.0, 1.52), M.principled('LEDBrandP', '#ffc21a', rough=0.6), led, props, bevel=0.03)
    brand_sign = P.text('LED.brand', 'STICKY\nTALES', 0.25, M.principled('LEDBrandT', '#1a1424', rough=0.6), (0, -0.06, 1.52), rot=(math.radians(90), 0, 0),
                        parent=led, coll=props, extrude=0.003, font=FONT_B)
    led_txt = {'speed': ltxt('speed', 'YOUR SPEED\n75', 0.2, '#ffb02e'), 'y2002': ltxt('y2002', '2002', 0.42, '#7fe8ff'),
               'exec': ltxt('exec', 'PHONE\nEXEC', 0.3, '#7fe8ff'), 'fine': ltxt('fine', '€100,000+', 0.27, '#ff6a4a'),
               'zone': ltxt('zone', '75 IN A\n50 ZONE', 0.24, '#ffb02e'), 'days': ltxt('days', 'FINE =\nDAYS OF PAY', 0.21, '#7fe8ff'),
               'equal': ltxt('equal', 'SAME PAIN\nFOR ALL', 0.22, '#ffb02e')}
    LIB.import_model('ph.fire_hydrant', location=(-7.6, 4.8, 0.15), scale=0.9, coll=props)
    # vehicles: modern hero sedan, police car behind, parked cars, student's scooter
    for k, (x, y, model, hd) in enumerate(((-3.9, 22, 'car.suv', 0), (3.9, -10, 'car.taxi', 180), (3.9, 9, 'car.sedan', 180), (3.9, 26, 'car.suv', 180))):
        lib_car(f'Park{k}', model, (x, y), hd, 4.4, veh)
    car = lib_car('ExecCar', 'car.race' if False else 'car.sedan', CARC, 0, 4.6, veh)
    pol = lib_car('Police', 'car.police', (-3.9, 10.9), 0, 4.6, veh)
    sc = scooter('Scooter', veh); sc.location = (SCC.x, SCC.y, 0)
    rl = core.point('CopRed', (-3.6, 10.6, 1.9), energy=0, color=(1, 0.1, 0.1), radius=0.15, shadow=False)
    bl = core.point('CopBlue', (-4.2, 10.6, 1.9), energy=0, color=(0.1, 0.3, 1), radius=0.15, shadow=False)
    # hero car paint: deep red, glossy-flat
    for o in LIB.meshes(car):
        for i, m in enumerate(o.data.materials):
            if m and any(k in m.name.lower() for k in ('paint', 'body', 'car', 'carmain', 'red', 'main')):
                pass
    # ---- stylise (dusk: painterly sunset sky, deep blue shadows, warm glowing practicals) + bold patterns
    STY.pattern(bpy.data.materials['Pave'], 'checker', ('#f2d7a0', '#2a6f86'), scale=0.6)
    STY.pattern(bpy.data.materials['BikeLane'], 'stripes', ('#d4503e', '#b8402f'), scale=0.5)
    STY.apply([veh], mood='day', saturation=1.25, glow=3.0, flatten=False, ink=False)
    rep = STY.apply([env, bld, props, veg], mood='dusk', saturation=1.45, glow=3.0, ink=False,
                    practicals=lamps + [((-8.0, -1.0, 2.2), 120, (1.0, 0.6, 0.35)), ((-6.0, 1.6, 2.6), 90, (0.5, 0.8, 1.0)),
                                        ((-1.0, -2.0, 3.0), 160, (1.0, 0.62, 0.35)),
                                        ((-1.2, 0.5, 1.6), 260, (1.0, 0.55, 0.25)), ((-1.0, -3.6, 1.6), 260, (1.0, 0.6, 0.3)),
                                        ((1.5, 3.5, 1.4), 220, (1.0, 0.5, 0.25)), ((2.0, -1.5, 1.4), 200, (0.35, 0.6, 1.0))])
    rep['inked'] = INK.ink_world([env, bld, props, veh], thickness=0.02, rel=0.003, max_thickness=0.05)
    print('[stylise]', rep, flush=True)
    # cel key light on the beans: from the warm lamp side, toward camera
    B2.set_key_light(direction=(0.7, -0.6, 0.55))
    cast = core.collection('Cast'); hero, stu, cop = make_cast(cast)
    CAM_DZ[0] = 0.85 * (hero.head_c.z - 1.355); print('[cast] head z', round(hero.head_c.z, 3), flush=True)
    W = dict(brand_sign=brand_sign, led=led_txt, poster=poster, rl=rl, bl=bl, car=car, props=props)
    return stage_street(frames, hero, stu, cop, W)


def stage_street(frames, hero, stu, cop, W):
    props = W['props']; G = 0.0
    car_pt = (CARC.x + 0.2, CARC.y - 1.2, 0.8)
    led_pt = (-6.75, 1.6, 2.35)
    HZ = hero.head_c.z; CZ = hero.dims['z0'] + 0.6 * hero.dims['H']   # head / chest heights from the rig (r6-safe)
    # ---------------- student
    S = A.Timeline(stu, ground_z=G, start=tuple(ST), heading=FACE)
    S.add(0.0, 1.7, A.idle(X('happy'), pose='chest'))
    S.add(1.7, 2.3, A.turn(face_point=tuple(OF)))
    SZ = stu.rest['SR'].z
    S.add(2.3, 3.2, A.hold('R', at=(-0.13, -0.3, SZ - 0.02)))          # pulls out one banknote
    S.add(3.2, 4.4, A.turn(FACE, then=A.hold('R', at=(-0.13, -0.3, SZ - 0.02))))   # shows it on "fifty"
    S.add(4.4, 6.0, A.look_at((HE.x, HE.y, HZ), then=A.idle(X('surprised'))))
    S.add(12.9, 13.6, A.turn(face_point=tuple(OF)))
    S.add(13.6, 14.9, A.hold('R'))                                    # hands the cash over
    S.add(14.9, 16.1, A.shrug(X('nervous')))                        # "stings a little"
    S.add(16.1, 19.3, A.look_at((HE.x, HE.y, HZ), then=A.idle(X('curious'), pose='chest')))
    S.add(19.3, 26.2, A.look_at(led_pt, then=A.idle(X('surprised'), pose='hip')))
    S.add(26.2, 27.9, A.walk_along([None, (-3.65, -0.55), (-3.3, 0.25)], speed=1.4))    # joins the bonnet demo
    S.add(27.9, 28.3, A.turn(face_point=(0.0, -0.6)))
    S.add(28.3, 29.3, A.look_at((CARC.x, CARC.y - 1.8, 0.9)))
    S.add(29.3, 30.6, A.shrug(X('worried')))                                      # "equally"
    S.add(30.6, 32.0, A.facepalm())                                   # can't afford it
    S.add(32.0, 34.7, A.look_at((HE.x, HE.y, HZ), then=A.idle(X('smirk'), pose='hip')))
    S.add(34.7, 36.9, A.clap(times=2))                                # "you always do"
    S.add(36.9, 41.0, A.look_at((HE.x, HE.y, HZ), then=A.idle(X('grinning'), pose='chest')))
    # ---------------- officer
    O = A.Timeline(cop, ground_z=G, start=tuple(OF), heading=FACE)
    O.add(0.0, 1.2, A.talk(words(0, 1.2), t0=0.0))
    O.add(1.2, 1.6, A.turn(face_point=tuple(ST)))
    O.add(1.6, 2.6, A.point(world=(ST.x, ST.y, CZ), hand='L'))     # hands the $50 slip over
    O.add(2.6, 3.4, A.turn(face_point=tuple(HE)))
    O.add(3.4, 4.6, A.point(world=(HE.x, HE.y, CZ), hand='L'))     # hands the receipt
    O.add(4.6, 6.0, A.hold('R'))
    O.add(12.9, 13.4, A.turn(face_point=tuple(ST)))
    O.add(13.4, 14.8, A.talk(words(13.0, 14.8), t0=13.4))
    O.add(14.8, 15.8, A.point(world=(ST.x, ST.y, CZ), hand='L'))   # takes the cash
    O.add(15.8, 16.3, A.turn(face_point=tuple(HE)))
    O.add(16.3, 17.6, A.point(world=(HE.x, HE.y, CZ), hand='L'))    # more receipt
    O.add(17.6, 19.3, A.hold('R'))
    O.add(19.3, 19.7, A.turn(1.2))
    O.add(19.7, 21.0, A.point(local=(0.7, -0.35, 1.9), hand='L'))                # 2002
    O.add(21.0, 22.4, A.talk(words(21.0, 22.4), t0=21.0))
    O.add(22.4, 23.7, A.point(local=(0.7, -0.35, 1.9), hand='L'))                # €100,000+
    O.add(23.7, 24.3, A.hold('R'))
    O.add(24.3, 26.2, A.point(local=(0.7, -0.35, 1.9), hand='L'))                # 75 in a 50
    O.add(26.2, 26.6, A.turn(face_point=(HE.x + 0.4, HE.y - 1.2)))
    O.add(26.6, 28.0, A.talk(words(26.3, 28.0), t0=26.6))            # the idea is simple
    O.add(28.0, 29.3, A.hold('L'))
    O.add(29.3, 32.0, A.talk(words(29.3, 32.0), t0=29.3))
    O.add(32.0, 34.7, A.look_at((HE.x, HE.y, HZ), then=A.idle(X('bored'), pose='hip')))
    O.add(34.7, 35.7, A.turn(FACE))
    O.add(35.7, 36.9, A.thumbs_up())                                  # "you always do"
    O.add(36.9, 38.4, A.hold('R'))
    O.add(38.4, 41.0, A.point(world=car_pt, hand='L'))               # nice car
    # ---------------- hero (receipt in the LEFT hand from 4.4 s)
    H = A.Timeline(hero, ground_z=G, start=tuple(HE), heading=FACE)
    H.add(0.0, 3.0, A.idle(X('smug'), pose='hip'))
    H.add(3.0, 3.6, A.look_at((ST.x, ST.y, HZ), then=A.idle(X('smug'), pose='hip')))                     # smirks at the cheap ticket
    H.add(3.6, 4.1, A.turn(face_point=tuple(OF)))
    H.add(4.1, 5.3, A.hold('R'))                                      # lifts the briefcase: the fine pours out
    H.add(5.3, 6.0, A.turn(FACE, then=A.hands_up(X('shocked'))))                  # unrolls: shock
    H.add(12.9, 16.1, A.look_at((ST.x, ST.y, 1.0), then=A.idle(X('worried'), pose='hip')))
    H.add(16.1, 17.9, A.hold('R'))                                     # more cash pours out
    H.add(17.9, 19.3, A.facepalm('L'))                                 # "hurts"
    H.add(19.3, 22.6, A.look_at(led_pt, then=A.idle(X('worried'), pose='hip'), amount=0.45))
    H.add(22.6, 24.2, A.look_at(led_pt, then=A.idle(X('worried'), pose='hip'), amount=0.45))
    H.add(24.2, 25.3, A.hands_up(X('shocked')))
    H.add(25.3, 26.2, A.look_at(led_pt, then=A.idle(X('worried'), pose='chest')))
    H.add(26.2, 26.6, A.turn(0.86, then=A.idle(X('worried'), pose='hip')))
    H.add(26.6, 29.3, A.idle(X('tired'), pose='chest'))
    H.add(29.3, 30.6, A.shrug(X('nervous')))                                       # equally
    H.add(30.6, 32.0, A.idle(X('sad'), pose='hip'))
    H.add(32.0, 33.9, A.idle(X('tired'), pose='chest'))
    H.add(33.9, 34.7, A.facepalm('L'))                                 # feel it
    H.add(34.7, 36.9, A.talk(words(99, 99), t0=34.7, mood=X('tired')))
    H.add(36.9, 38.5, A.phone('R'))                                    # send this
    H.add(38.5, 39.7, A.point(world=car_pt, hand='R'))
    H.add(39.7, 41.0, A.turn(FACE, then=A.idle(X('grinning'), pose='hip')))     # grins at the camera
    tls = [S, O, H]
    # evaluate from t=0 so clip contexts are sequential, but key only the requested frames
    prime(tls, frames)
    st = A.bake(tls, sorted(set(frames)), fps=FPS)
    print('[bake] guard pushes', st, flush=True)
    chars = [hero, stu, cop]
    HW = hand_world(chars, frames)
    # ---------------- props
    # the student's fine = ONE banknote (pulled out on "fifty"); the CEO's = a cascade of cash bricks from his briefcase
    note = P.box('Cash50', (0.26, 0.006, 0.13), (0, 0, 0), PW.note_mat(), coll=props, bevel=0.002)
    s50 = Follow(note, [(0.0, 'hide'), (2.25, 'hand', stu, 'R', (0.03, -0.06, 0.1), (0, 0, 0.0)), (6.1, 'hide')])
    cash = P.box('Cash', (0.17, 0.006, 0.085), (0, 0, 0), PW.note_mat(), coll=props)
    cs = Follow(cash, [(0.0, 'hide'), (13.6, 'hand', stu, 'R', (0.0, -0.05, 0.06), (0, 0, 0)), (15.2, 'hand', cop, 'L', (0.0, -0.05, 0.06), (0, 0, 0)), (16.0, 'hide')])
    folls = [s50, cs]
    import random as _rnd
    rr = _rnd.Random(11); bm = PW.note_mat(); band = M.principled('MoneyBand', '#f2c14e', rough=0.6)
    PILE = Vector((HE.x + 0.3, HE.y - 0.55, 0.0))
    bricks = []
    launches = [5.3 + 0.05 * i for i in range(14)] + [16.6 + 0.08 * i for i in range(18)]
    for i, tl_ in enumerate(launches):
        b = P.box(f'Money{i}', (0.2, 0.1, 0.05), (0, 0, 0), bm, coll=props, bevel=0.006)
        P.box(f'Money{i}.band', (0.04, 0.104, 0.054), (0, 0, 0), band, parent=b, coll=props)
        lay, k = divmod(i, 7)
        dx = [-0.22, 0.0, 0.22, -0.11, 0.11, -0.22, 0.22][k] * (1 - 0.12 * lay); dy = [0, 0, 0, 0.11, 0.11, -0.11, -0.11][k] * (1 - 0.12 * lay)
        tgt = PILE + Vector((dx + rr.uniform(-0.02, 0.02), dy + rr.uniform(-0.02, 0.02), 0.025 + 0.05 * lay))
        bricks.append((b, tl_, tgt, rr.uniform(-0.5, 0.5), rr.uniform(4, 9)))
    # hood demo (L7-L8): two income stacks + DAY FINE box on the hero's car bonnet
    sc_ = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    hood_xy = Vector((CARC.x, CARC.y - 1.55))
    hit, loc, *_ = sc_.ray_cast(dg, Vector((hood_xy.x, hood_xy.y, 4.0)), Vector((0, 0, -1)))
    hz = loc.z if hit else 0.85
    print('[hood] z', round(hz, 3), flush=True)
    hood_pts = []
    for (dx, yy) in ((0.5, 1.75), (0.5, 2.3), (-0.4, 2.0)):
        p0 = Vector((CARC.x + dx, yy, 4.0)); h_ = sc_.ray_cast(dg, p0, Vector((0, 0, -1)))
        hood_pts.append(Vector((p0.x, p0.y, (h_[1].z if h_[0] else 0.9))))
    print('[hood pts]', [tuple(round(c, 2) for c in v) for v in hood_pts], flush=True)
    stacks = []
    for i, (h1, nm, lab) in enumerate(((0.08, 'StackStu', 'STUDENT'), (0.62, 'StackExec', 'CEO'))):
        g = PW.cash_stack(nm, 0.42, 0.22, props)
        fp = PW.cash_stack(nm + '.fine', 0.42, 0.22, props)
        o = [c for c in bpy.data.objects[fp['body']].children][0]; o.data.materials[0] = M.principled('FineBand', '#e0302a', rough=0.6)
        tx = P.text(nm + '.lab', lab, 0.1, M.principled('StackLab', '#fff4d6', rough=0.5), (0, 0, 0), rot=(math.radians(90), 0, math.radians(90)),
                    coll=props, extrude=0.002, font=FONT_B)
        stacks.append((g, fp, h1, tx))
    box_ = bpy.data.objects.new('FineBox', None); core.link(box_, props)
    P.box('FineBox.b', (0.3, 0.42, 0.22), (0, 0, 0.11), M.principled('FineBoxM', '#1f5aa6', rough=0.5), box_, props, bevel=0.02)
    P.text('FineBox.t', 'DAY\nFINE', 0.07, M.principled('FineBoxT', '#ffffff', rough=0.4), (0.152, 0, 0.11), rot=(math.radians(90), 0, math.radians(90)),
           parent=box_, coll=props, extrude=0.001, font=FONT_B)
    hood_on = lambda t: 27.6 <= t < 32.0
    box_pos = hood_pts[2]
    for f in frames:
        t = tf(f)
        for fo in folls: fo.key(f, t, HW[f])
        # money cascade: bricks fly out of the briefcase (right hand) in an arc and stack into a growing pile
        hand = HW[f]['Exec']['R'] + Vector((0, 0, -0.1))
        for b, tl_, tgt, yaw, spin in bricks:
            u = (t - tl_) / 0.45
            if u < 0: b.location = (0, 0, -20); b.rotation_euler = (0, 0, 0)
            elif u < 1:
                e = core.ease_in_out(u); pos = hand.lerp(tgt, e); pos.z += 0.45 * math.sin(math.pi * u)
                b.location = pos; b.rotation_euler = (spin * u * 0.6, 0.3 * math.sin(u * 6), yaw + spin * u)
            else: b.location = tgt; b.rotation_euler = (0, 0, yaw + spin)
            b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
        # stacks + box
        for i, (g, fp, h1, tx) in enumerate(stacks):
            base = hood_pts[i]
            vis = hood_on(t); grow = ease((t - 27.7) / 0.45)
            g.location = base if vis else Vector((0, 0, -20)); g.keyframe_insert('location', frame=f)
            PW.set_stack_height(g, f, max(0.004, h1 * 0.7 * grow))
            u = ease((t - 29.4) / 0.45)
            top = base + Vector((0, 0, h1 * 0.7 * grow)); pos = top.lerp(box_pos + Vector((0, 0, 0.3)), u)
            pos.z += 0.25 * math.sin(math.pi * u)
            fp.location = pos if (vis and u < 0.97) else Vector((0, 0, -20)); fp.keyframe_insert('location', frame=f)
            PW.set_stack_height(fp, f, max(0.004, h1 * 0.3 * grow))
            tx.location = (base + Vector((0.26, 0, 0.05))) if vis else Vector((0, 0, -20)); tx.keyframe_insert('location', frame=f)
        box_.location = box_pos if hood_on(t) else Vector((0, 0, -20)); box_.keyframe_insert('location', frame=f)
        # LED board text by phrase
        led = W['led']
        cur = ('speed' if t < 19.4 else 'y2002' if t < 20.65 else 'exec' if t < 22.3 else 'fine' if t < 24.4 else 'zone' if t < 26.3
               else 'days' if t < 28.1 else 'equal' if t < 34.7 else 'speed')
        for k, o in led.items():
            o.hide_render = (k != cur); o.keyframe_insert('hide_render', frame=f)
        # police lights
        ph = (t * 1.6) % 1.0
        W['rl'].data.energy = 300 * (1.0 if (ph < 0.12 or 0.2 < ph < 0.32) else 0.0); W['rl'].data.keyframe_insert('energy', frame=f)
        W['bl'].data.energy = 400 * (1.0 if (0.5 < ph < 0.62 or 0.7 < ph < 0.82) else 0.0); W['bl'].data.keyframe_insert('energy', frame=f)
    show_keys([hero.props['phone']], frames, lambda t: 36.8 <= t)
    show_keys([hero.props['briefcase']], frames, lambda t: t < 36.8)
    show_keys([cop.props['clipboard']], frames, lambda t: any(x <= t < y for x, y in ((4.6, 6.0), (17.6, 19.3), (23.7, 24.3), (36.9, 38.4))))
    # ---------------- camera (street): eased travel per phrase, hard cuts on phrase changes
    E = lambda x, y, z: (x, y, z)
    shots = [
        (0.0, [(0.0, E(0.6, -4.9, 1.3), E(-2.8, -0.3, 1.1), 28), (2.2, E(0.0, -4.6, 1.3), E(-2.9, -0.5, 1.1), 28),
               (3.2, E(-0.8, -4.8, 1.35), E(-3.2, -1.0, 1.15), 30)]),                                   # track in: student shows $50
        (3.25, [(3.25, E(-2.0, -3.0, 1.15), E(-3.3, -1.25, 1.05), 32), (4.3, E(-1.9, -2.8, 1.1), E(-3.25, -1.2, 1.05), 32),
                (4.9, E(-1.2, -1.1, 1.2), E(-2.55, 0.9, 1.05), 32), (5.97, E(-1.1, -0.95, 1.15), E(-2.5, 0.9, 0.95), 30)]),                                  # hero + receipt, crane down
        (12.97, [(12.97, E(-3.6, -5.4, 1.4), E(-2.8, -0.8, 1.1), 28), (14.6, E(-3.2, -4.5, 1.35), E(-2.8, -0.8, 1.1), 30),
                 (16.1, E(-3.5, -3.9, 1.3), E(-3.0, -1.0, 1.15), 34)]),                               # student pays (reverse angle)
        (16.1, [(16.1, E(0.8, -2.3, 1.5), E(-2.5, 0.8, 1.05), 30), (17.4, E(0.3, -1.4, 1.45), E(-2.6, 1.0, 1.0), 30),
                (19.27, E(-0.6, -1.05, 1.45), E(-2.6, 1.0, 1.2), 34)]),                                # CEO: receipt grows, hurts
        (19.27, [(19.27, E(1.7, -2.6, 1.7), E(-4.0, 1.0, 1.45), 26), (21.0, E(1.4, -1.0, 1.7), E(-4.6, 1.3, 1.7), 26),
                 (22.5, E(-1.8, 0.2, 2.0), E(-6.4, 1.55, 2.25), 30)]),                                 # LED board: 2002, exec -> push to the fine
        (22.3, [(22.3, E(-2.9, 0.4, 2.15), E(-6.75, 1.6, 2.2), 30), (24.3, E(-3.4, 0.6, 2.2), E(-6.75, 1.6, 2.2), 32)]),   # €100,000+ big, 2 s
        (24.3, [(24.3, E(-0.9, -0.6, 1.25), E(-2.55, 0.95, 1.15), 32), (25.1, E(-1.0, -0.4, 1.2), E(-2.55, 0.95, 1.15), 34)]),   # hero shock CU
        (25.1, [(25.1, E(-1.6, -0.2, 1.8), E(-6.0, 2.6, 1.9), 28), (26.23, E(-2.3, 0.3, 1.85), E(-6.3, 3.2, 1.9), 30)]),           # 75 -> pan to 50 sign
        (26.23, [(26.23, E(0.9, -2.0, 2.2), E(-4.6, 1.4, 1.4), 26), (28.1, E(0.2, -1.2, 2.1), E(-4.4, 1.6, 1.3), 28)]),          # over the bonnet
        (28.1, [(28.1, E(0.5, -1.4, 1.8), E(-3.3, 1.2, 1.0), 26), (30.0, E(0.2, -0.6, 1.7), E(-3.4, 1.4, 1.0), 28),
                (32.07, E(0.3, 0.2, 1.75), E(-3.3, 1.3, 1.0), 28)]),                                   # stacks lose the same share
        (32.07, [(32.07, E(-0.9, -1.0, 1.45), E(-2.6, 0.95, 1.2), 36), (34.73, E(-1.2, -0.6, 1.4), E(-2.6, 0.95, 1.25), 40)]),     # hero CU: feel it
        (34.73, [(34.73, E(-1.0, -3.6, 1.3), E(-2.9, 0.2, 1.15), 26), (36.87, E(0.3, -5.2, 2.6), E(-3.3, -0.1, 1.05), 26)]),        # crane up, FINLAND plaque
        (36.87, [(36.87, E(-0.4, -1.3, 1.45), E(-2.6, 1.0, 1.15), 32), (38.4, E(0.1, -1.0, 1.45), E(-2.9, 1.5, 1.05), 28),
                 (40.8, E(0.5, -0.9, 1.5), E(-3.1, 1.7, 1.0), 26)]),                                    # phone -> nice car
    ]
    def tighten(k):
        t_, e_, g_, l_ = k; e_ = Vector(e_); g_ = Vector(g_)
        if g_.z > 1.5: return k
        h = (e_ - g_).to_2d(); d = h.length
        if d > 3.0: h = h * ((3.0 + (d - 3.0) * 0.3) / d)
        e2 = Vector((g_.x + h.x, g_.y + h.y, 1.0)); g2 = Vector((g_.x, g_.y, 1.12))
        return (t_, tuple(e2), tuple(g2), l_)
    shots = [(s_[0], None, [tighten(k) for k in s_[1]]) for s_ in shots]
    move = cam_shots(shots)   # look a little more level: less empty road, more lit street
    cam = C.make_camera('Cam', lens=30, sensor=36, fstop=4.0)
    def focus(t, e):
        tg = Vector(move(t)[1]); return (tg - Vector(e)).length
    C.bake_camera(cam, move, frames, FPS, focus=focus, shake=0.35)
    bpy.context.scene.camera = cam
    return dict(cam=cam, chars=chars, move=move, brand=[hero.brand], brand2=[W['brand_sign']], poster=W['poster'],
                contacts=[(r'\.(shoe|leg)', r'^(Road|Edge|Dash)', 0.03)])


# ======================================================================== OFFICE
def build_office(frames):
    from sets import office as OFFICE_SET
    S = OFFICE_SET(wall='#e8a25a')
    if 'OF.wbt' in bpy.data.objects: bpy.data.objects['OF.wbt'].data.body = 'DAY FINE'
    coll = core.collection('OfficeProps')
    dk = LIB.import_model('ph.metal_office_desk', location=(0, -0.55, 0), coll=coll)
    lo, hi = LIB.bounds(dk); zt = hi.z
    print('[desk]', tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi), flush=True)
    # notice board on a stand (to the officer's left, facing camera) + speed sign + STICKY TALES poster
    nb = bpy.data.objects.new('Board', None); core.link(nb, coll); nb.location = (1.75, 0.35, 0); nb.rotation_euler = (0, 0, math.radians(-15))
    P.box('Board.b', (1.3, 0.06, 0.9), (0, 0, 1.75), M.principled('BoardM', '#16233f', rough=0.6), nb, coll, bevel=0.03)
    P.box('Board.legs', (0.06, 0.06, 1.3), (0, 0.05, 0.65), M.principled('BoardL', '#3a3f48', rough=0.6), nb, coll)
    bt = {'df': P.text('Board.t1', 'DAY\nFINE', 0.26, M.emissive('BoardT1', '#ffd23f', 2.5, base='#ffd23f'), (0, -0.04, 1.75), rot=(math.radians(90), 0, 0),
                       parent=nb, coll=coll, extrude=0.003, font=FONT_B),
          'inc': P.text('Board.t2', 'FINE =\nDAYS OF\nINCOME', 0.15, M.emissive('BoardT2', '#7fe8ff', 2.5, base='#7fe8ff'), (0, -0.04, 1.75),
                        rot=(math.radians(90), 0, 0), parent=nb, coll=coll, extrude=0.003, font=FONT_B)}
    N.speed_sign('OffSign', '50', (-2.6, 0.4, 0), 0.0, coll, size=0.42, pole_h=1.25)
    ps = bpy.data.objects.new('PosterStand', None); core.link(ps, coll); ps.location = (-1.85, 1.2, 0); ps.rotation_euler = (0, 0, math.radians(12))
    P.box('PosterStand.f', (0.95, 0.1, 1.4), (0, 0.06, 1.55), M.principled('PSF', '#20242c', rough=0.6), ps, coll, bevel=0.02)
    P.box('PosterStand.l', (0.08, 0.08, 0.9), (0, 0.06, 0.45), M.principled('PSF', '#20242c', rough=0.6), ps, coll)
    N.image_plane('OffPoster', POSTER, 0.8, 1.19, (0, -0.0, 1.55), (0, 0, 0), ps, coll, emission=0.6)
    rug = P.box('Rug', (4.2, 3.4, 0.01), (0, -0.9, 0.005), M.principled('RugM', '#c84a3a', rough=0.9), coll=coll)
    STY.pattern(bpy.data.materials['RugM'], 'checker', ('#2a9a96', '#f4e2b8'), scale=0.4)
    rep = STY.apply([S['coll'], coll], mood='day', saturation=1.35, glow=2.5, ink=True, ink_thickness=0.015,
                    practicals=[((-1.2, -0.6, 1.9), 120, (1.0, 0.65, 0.38)), ((1.6, -0.2, 1.9), 80, (1.0, 0.6, 0.35)),
                                ((0.0, -2.8, 2.0), 90, (1.0, 0.82, 0.62))])
    core.area('Key', (-2.0, -3.4, 3.4), (55, 0, -30), energy=300, color=(1.0, 0.82, 0.62), size=3.0)
    core.area('Rim', (2.2, 1.8, 2.8), (60, 0, 140), energy=220, color=(0.45, 0.65, 1.0), size=2.0)
    print('[stylise]', rep, flush=True)
    B2.set_key_light(direction=(-0.6, -0.7, 0.6))
    cast = core.collection('Cast'); hero, stu, cop = make_cast(cast)
    CAM_DZ[0] = 0.85 * (hero.head_c.z - 1.355)
    dpt = lambda x, y: (x, y, zt + 0.02)
    Y0 = -0.65
    O = A.Timeline(cop, ground_z=0.0, start=(0.0, 0.25), heading=0.0)
    S = A.Timeline(stu, ground_z=0.0, start=(-0.85, -1.55), heading=-0.55)
    H = A.Timeline(hero, ground_z=0.0, start=(0.85, -1.55), heading=0.55)
    o0 = 5.97
    O.add(o0, 6.6, A.talk(words(6.0, 6.6), t0=o0))
    O.add(6.6, 7.6, A.point(world=dpt(-0.4, Y0), hand='R'))          # the same two tickets
    O.add(7.6, 8.9, A.point(world=(1.75, 0.35, 1.75), hand='L'))      # "day fine" board
    O.add(8.9, 10.0, A.point(world=dpt(0.0, Y0 - 0.05), hand='R'))   # FIXED PRICE crossed out
    O.add(10.0, 10.6, A.shrug(X('deadpan')))
    O.add(10.6, 11.5, A.point(world=(1.75, 0.35, 1.75), hand='L'))   # days of income
    O.add(11.5, 13.2, A.point(world=dpt(0.35, Y0), hand='R'))         # the CEO stack grows
    S.add(o0, 7.0, A.look_at(dpt(0, Y0)))
    S.add(7.0, 9.5, A.look_at(dpt(0, Y0), then=A.idle(X('curious'), pose='chest')))
    S.add(9.5, 10.6, A.look_at(dpt(0, Y0)))
    S.add(10.6, 11.8, A.point(world=dpt(-0.4, Y0 + 0.1), hand='L'))   # my tiny stack
    S.add(11.8, 13.2, A.hands_up(X('surprised')))                                    # wow (CEO stack)
    H.add(o0, 8.5, A.idle(X('smug'), pose='hip'))
    H.add(8.5, 9.6, A.thumbs_up('L'))                                  # smug: "fixed price, fine by me"
    H.add(9.6, 10.6, A.look_at(dpt(0, Y0)))
    H.add(10.6, 12.2, A.thumbs_up('L'))                                # proud of his income
    H.add(12.2, 13.2, A.facepalm('R'))                                 # ...then realises
    prime([O, S, H], frames, t_start=5.97)
    st = A.bake([O, S, H], sorted(set(frames)), fps=FPS)
    print('[bake] guard pushes', st, flush=True)
    # desk props
    card = bpy.data.objects.new('FixedCard', None); core.link(card, coll); card.location = (0.0, Y0 - 0.02, zt)
    P.box('FixedCard.b', (0.42, 0.012, 0.2), (0, 0, 0.1), M.principled('FixedM', '#fbfaf4', rough=0.6), card, coll, bevel=0.004)
    P.text('FixedCard.t', 'FIXED PRICE', 0.05, M.principled('FixedT', '#20242a', rough=0.5), (0, -0.008, 0.1), rot=(math.radians(90), 0, 0), parent=card, coll=coll, extrude=0.001, font=FONT_B)
    xs = [P.box(f'FixedX{k}', (0.46, 0.006, 0.035), (0, -0.014, 0.1), M.emissive('StampRed', '#ff2a2a', 1.5, base='#ff2a2a'), card, coll, rot=(0, r, 0)) for k, r in enumerate((0.45, -0.45))]
    stacks = []
    for i, (h1, lab) in enumerate(((0.05, 'STUDENT'), (0.62, 'CEO'))):
        g = PW.cash_stack(f'OStack{i}', 0.3, 0.15, coll); g.location = (-0.42 + 0.84 * i, Y0 + 0.2, zt + 0.003)
        P.text(f'OStack{i}.who', lab, 0.06, M.principled('WhoT', '#1a1a2a', rough=0.5), (-0.42 + 0.84 * i, Y0 - 0.02, zt + 0.06), rot=(math.radians(90), 0, 0), coll=coll, extrude=0.002, font=FONT_B)
        stacks.append((g, h1))
    tabs = []
    for i in range(2):
        for k in range(10):
            tb = P.box(f'ODay{i}.{k}', (0.045, 0.012, 0.07), (-0.62 + 0.84 * i + k * 0.05, Y0 + 0.02, zt + 0.0), M.principled(f'OTab{k % 2}', ['#ffd23f', '#f6efe0'][k % 2], rough=0.5), coll=coll, bevel=0.004)
            tabs.append((tb, k))
    for f in frames:
        t = tf(f)
        for x in xs: sc = ease((t - 9.62) / 0.1); x.scale = (sc, 1, sc); x.keyframe_insert('scale', frame=f)
        card.rotation_euler = (0, 0, 0); card.keyframe_insert('rotation_euler', frame=f)
        for tb, k in tabs:
            u = ease((t - (11.4 + 0.05 * k)) / 0.12); tb.rotation_euler = (math.radians(-90) * (1 - u), 0, 0)
            tb.location.z = zt + 0.035 * u; tb.keyframe_insert('rotation_euler', frame=f); tb.keyframe_insert('location', frame=f)
        for i, (g, h1) in enumerate(stacks):
            PW.set_stack_height(g, f, K([(10.4, 0.004), (11.9, 0.004), (12.3 if i == 0 else 12.7, h1, core.ease_out)], t))
        bt['df'].hide_render = t >= 10.55; bt['inc'].hide_render = t < 10.55
        for o in bt.values(): o.keyframe_insert('hide_render', frame=f)
    show_keys([hero.props['phone']], frames, lambda t: False)
    show_keys([cop.props['clipboard']], frames, lambda t: False)
    E = lambda x, y, z: (x, y, z)
    shots = [(5.97, None, [(5.97, E(-0.9, -5.4, 1.8), E(0.0, -0.7, 1.0), 26), (7.5, E(-0.3, -5.2, 1.75), E(0.2, -0.6, 1.05), 26),
                           (8.9, E(0.4, -5.0, 1.75), E(0.25, -0.7, 1.0), 27), (10.43, E(0.0, -4.5, 1.8), E(0.0, -0.8, 0.9), 28)]),
             (10.43, None, [(10.43, E(1.4, -4.9, 1.75), E(0.2, -0.7, 1.05), 27), (11.3, E(0.6, -4.6, 1.8), E(0.0, -0.7, 0.95), 28),
                            (12.97, E(-0.7, -4.8, 1.7), E(0.25, -0.9, 1.0), 28)])]
    move = cam_shots(shots)
    cam = C.make_camera('Cam', lens=30, sensor=36, fstop=4.0)
    C.bake_camera(cam, move, frames, FPS, focus=lambda t, e: (Vector(move(t)[1]) - Vector(e)).length, shake=0.3)
    bpy.context.scene.camera = cam
    return dict(cam=cam, chars=[hero, stu, cop], move=move, brand=[hero.brand], poster=bpy.data.objects.get('OffPoster'),
                contacts=[(r'\.(shoe|leg)', r'^OF\.|Rug', 0.03)])


# ======================================================================== main
def main():
    hold = os.path.join(HERE, 'HOLD')   # queue gate: a chunk waits while the film is being edited
    while a.anim and os.path.exists(hold): time.sleep(5)
    if a.qa:
        kind = a.qa; rng = list(range(OFFICE[0], OFFICE[1] + 1)) if kind == 'office' else [f for f in range(1, TOTAL + 1) if not (OFFICE[0] <= f <= OFFICE[1])]
        groups = {kind: rng}
    elif a.stills:
        req = [int(x) for x in a.stills.split(',')]
        groups = {'office': [f for f in req if OFFICE[0] <= f <= OFFICE[1]], 'street': [f for f in req if not (OFFICE[0] <= f <= OFFICE[1])]}
    else:
        req = list(range(a.start, a.end + 1))
        os.makedirs(a.out, exist_ok=True)
        if all(os.path.exists(fpath(f)) and os.path.getsize(fpath(f)) > 0 for f in req):
            print('[skip] all requested frames exist', flush=True); return
        if a.greedy:
            kind, (s0, s1) = segment_of(a.start); req = list(range(a.start, max(a.end, s1) + 1))
        req = [f for f in req if not (os.path.exists(fpath(f)) and os.path.getsize(fpath(f)) > 0)]
        groups = {'office': [f for f in req if OFFICE[0] <= f <= OFFICE[1]], 'street': [f for f in req if not (OFFICE[0] <= f <= OFFICE[1])]}
    for kind, frames in groups.items():
        if not frames: continue
        core.reset_scene(); core.preset('final' if a.preset == 'final' else a.preset, FPS, TOTAL, width=a.width or None)
        if a.preset == 'final': fast_final()
        bf = sorted(set(frames))
        R = build_street(bf) if kind == 'street' else build_office(bf)
        print(f'[build {kind}] {time.time() - T0:.1f}s, {len(bf)} baked frames', flush=True)
        if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
        if a.qa:
            qf = frames[::a.step]
            rep = QB.check(R['chars'], qf, contacts=R['contacts'],
                           skip=lambda o: o.name.startswith(('Money', 'Cash50', 'Cash', 'Stack', 'FineBox', 'OSlip', 'ORcpt', 'OStack', 'ODay', 'FixedCard', 'FixedX')) or 'glass' in o.name.lower())
            out = os.path.join(FILM, 'review', f'qa_body-{kind}.txt')
            QB.write(rep, out, title=f'finland-day-fine v2 {kind} (every {a.step}rd frame)')
            sw = static_windows(R['move'], frames)
            har = R['chars'][0].arm
            tee = [(R['brand'][0], lambda f: har.matrix_world.to_3x3() @ Vector((0, -1, 0)))]
            secs, ok1 = brand_runs(tee, R['cam'], frames)
            mid1 = [f for f in ok1 if 409 <= f <= 816]
            print(f'[brand tee] {secs:.2f}s longest, middle third {len(mid1)} frames', flush=True)
            s2, ok2 = (0.0, [])
            if R.get('brand2'):
                bo = R['brand2'][0]
                s2, ok2 = brand_runs([(bo, lambda f: bo.parent.matrix_world.to_3x3() @ Vector((0, -1, 0)))], R['cam'], frames)
            mid2 = [f for f in ok2 if 409 <= f <= 816]
            print(f'[brand sign] {s2:.2f}s longest, middle third {len(mid2)} frames', flush=True)
            psecs, pok = poster_visibility(R['poster'], R['cam'], frames) if R.get('poster') else (0, [])
            mid = [f for f in pok if 409 <= f <= 816]
            with open(out, 'a') as fh:
                fh.write(f'brand sign (LED board) longest run {s2:.2f}s, middle-third frames {len(mid2)}\n')
                fh.write(f'static >3 s camera windows: {len(sw)} {sw[:10]}\nbrand tee longest run {secs:.2f}s\n'
                         f'brand poster longest run {psecs:.2f}s, middle-third frames {len(mid)} ({mid[:1]}..{mid[-1:]})\n')
            print(f'[qa {kind}] fail={rep.get("fail")} static={len(sw)} tee={secs:.2f}s poster={psecs:.2f}s mid={len(mid)} -> {out}', flush=True)
            continue
        os.makedirs(a.out, exist_ok=True)
        for f in frames:
            t1 = time.time()
            p = os.path.join(a.out, f'{a.tag}_f{f:04d}.png') if a.stills else fpath(f)
            core.render_still(p, f)
            print(f'[frame] {f} {time.time() - t1:.2f}s', flush=True)
    print(f'[done] {time.time() - T0:.1f}s', flush=True)


main()
