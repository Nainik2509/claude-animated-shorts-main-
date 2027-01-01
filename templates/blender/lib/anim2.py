"""Snappy action library for bean2 characters (armature + IK), deterministic, keyed per frame.

Timing rule (owner: "movement too slow"): every gesture = anticipation 2-4 f -> fast action 4-8 f -> overshoot and
settle 6-10 f (see snap()). Clips cross-fade in 0.12 s. Walks are bouncy (head bob, arms swinging OUTSIDE the torso),
feet are phase-locked to the travelled distance (no sliding) and finish with a settle step. Head turns lead the body.

    from lib import anim2 as A
    tl = A.Timeline(hero, ground_z=0.18, start=(x, y), heading=math.radians(90))
    tl.add(0.0, None, A.walk_along([(x0, y0), (x1, y1)], speed=1.25))      # None = action's natural duration
    tl.add(None, 2.6, A.wave())                                            # None = right after the previous clip
    tl.add(None, 3.6, A.talk(words, t0=2.6))                               # words: timing.json [{'start','end'}] absolute s
    tl.add(None, 4.3, A.point(world=(x, y, z)))
    tl2 = A.Timeline(friend, ...)
    tl.add(4.4, 5.4, A.hug(friend))                                         # partner-aware wrap, guard keeps hands outside
    A.bake([tl, tl2], range(1, 211), fps=30)                                # keys armature, IK targets, face; guards hands

Coordinates: hands = WRIST targets in the character's REST body frame (metres, the unposed standing body: x left,
-y forward, z up from the ground); they follow the posed spine automatically (bob, lean, sit). feet = ankle targets in
character space (root on the ground). travel = world ground position, heading = yaw (0 faces -Y).
SELF-COLLISION GUARD: every frame each wrist/hand and the analytic elbow chain are pushed outside the own torso
(+ open garment) and head volumes and outside every other baked character's torso and head (hand margin 1.2 cm).
"""
import math, random
from mathutils import Vector, Matrix, Euler

FPS = 30
BLEND = 0.12

# ---------------------------------------------------------------------------------------------- curves

def clamp01(x): return max(0.0, min(1.0, x))


def sstep(x): x = clamp01(x); return x * x * (3 - 2 * x)


def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3


def snap(t, ant=0.10, act=0.20, settle=0.30, a_amt=0.18, over=0.14):
    """0 -> anticipation (-a_amt) -> fast action -> overshoot (1+over) -> damped settle at 1.
    Defaults: 3 f anticipation, 6 f action, 9 f settle at 30 fps."""
    if t <= 0: return 0.0
    if t < ant: return -a_amt * sstep(t / ant)
    t -= ant
    if t < act:
        u = t / act; u = u * u * (3 - 2 * u) * 0.35 + (1 - (1 - u) ** 2) * 0.65
        return -a_amt + (1 + over + a_amt) * u
    t -= act
    w = 2 * math.pi / (settle * 0.9)
    return 1 + over * math.exp(-5.0 * t / settle) * math.cos(w * t)


def release(t, dur=0.18):
    """1 -> 0 quick release with a small undershoot."""
    if t <= 0: return 1.0
    if t >= dur * 1.8: return 0.0
    if t < dur: return 1 - sstep(t / dur) * 1.06
    return -0.06 * (1 - sstep((t - dur) / (dur * 0.8)))


def gesture_env(t, d, out=0.2, **kw):
    """snap in at 0, release over the last `out` seconds of the clip."""
    g = snap(t, **kw)
    if d and t > d - out: g *= release(t - (d - out), out * 0.8)
    return g

# ---------------------------------------------------------------------------------------------- pose

FACE_KEYS = ('blink', 'half', 'wide', 'happy', 'smile', 'open', 'o', 'frown', 'grin', 'brow_up', 'brow_angry', 'brow_sad')


class Pose(dict):
    pass


def base(ch, **kw):
    r = ch.rest
    p = Pose(hips=Vector((0, 0, 0)), hips_rot=(0.0, 0.0, 0.0), spine_rot=(ch.stoop, 0.0, 0.0), head_rot=(-ch.stoop * 0.8, 0.0, 0.0),
             hands={'L': r['WL'].copy(), 'R': r['WR'].copy()},
             hand_rot={'L': (0.0, 0.0, 0.0), 'R': (0.0, 0.0, 0.0)},
             feet={'L': r['AL'].copy(), 'R': r['AR'].copy()}, foot_rot={'L': 0.0, 'R': 0.0},
             elbow={'L': Vector((0, 0, 0)), 'R': Vector((0, 0, 0))}, knee={'L': Vector((0, 0, 0)), 'R': Vector((0, 0, 0))},
             face=dict(getattr(ch, 'face_default', {'smile': 0.25})))
    if getattr(ch, 'r6', False):   # r6 default 'relaxed': both arms hang at the sides, soft bend, hands slightly forward
        r_ = ch.rest
        for k, sx in (('L', 1), ('R', -1)):
            p['hands'][k] = r_['W' + k] + Vector((sx * 0.008, -0.035, 0.03)); p['elbow'][k] = Vector((sx * 0.25, 0.3, -0.2))
        if any(k_ in ch.props for k_ in ('cup', 'phone', 'clipboard')):   # prop idle: hold it at the chest
            d = ch.dims
            p['hands']['R'] = Vector((-0.06 * d['bs'], -(d['D'] / 2 + 0.08 * d['bs']), d['z0'] + 0.3 * d['bs'])); p['elbow']['R'] = Vector((-0.45, 0.2, -0.3))
    p.update(kw); return p


def _idle_pose(ch, p, pose):
    """optional idle variants: 'hip' (right hand on the hip), 'chest' (left hand resting at the chest), 'hip_chest' (both)."""
    d = ch.dims; a_ = ch.vol_ab(d['z0'] + 0.13 * d['bs'])
    if True:
        if a_ and pose in ('hip', 'hip_chest'):
            p['hands']['R'] = Vector((-(a_[0] + 0.022 * d['bs']), 0.03, d['z0'] + 0.17 * d['bs'])); p['elbow']['R'] = Vector((-0.55, 0.35, -0.35))
        if pose in ('chest', 'hip_chest'):
            p['hands']['L'] = Vector((0.045 * d['bs'], -(d['D'] / 2 + 0.06 * d['bs']), d['z0'] + 0.3 * d['bs'])); p['elbow']['L'] = Vector((0.45, 0.2, -0.3))
    return p


def _lerp(a, b, w): return a + (b - a) * w


def mix(a, b, w):
    if w <= 0: return a
    if w >= 1: return b
    o = Pose(a)
    o['hips'] = a['hips'].lerp(b['hips'], w)
    for k in ('hips_rot', 'spine_rot', 'head_rot'): o[k] = tuple(_lerp(x, y, w) for x, y in zip(a[k], b[k]))
    for k in ('hands', 'feet', 'elbow', 'knee'): o[k] = {s: a[k][s].lerp(b[k][s], w) for s in ('L', 'R')}
    o['hand_rot'] = {s: tuple(_lerp(x, y, w) for x, y in zip(a['hand_rot'][s], b['hand_rot'][s])) for s in ('L', 'R')}
    o['foot_rot'] = {s: _lerp(a['foot_rot'][s], b['foot_rot'][s], w) for s in ('L', 'R')}
    fk = set(a['face']) | set(b['face'])
    o['face'] = {k: _lerp(a['face'].get(k, 0.0), b['face'].get(k, 0.0), w) for k in fk}
    for k in ('travel', 'heading'):
        if k in a and k in b: o[k] = a[k].lerp(b[k], w) if k == 'travel' else _ang_lerp(a[k], b[k], w)
        elif k in b: o[k] = b[k]
    for k in ('hug', 'look'):
        if k in b: o[k] = (b[k][0], b[k][1] * w)
        elif k in a: o[k] = (a[k][0], a[k][1] * (1 - w))
    return o


def _ang_lerp(a, b, w):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * w


def _add(p, key, vec, side=None):
    if side: p[key] = dict(p[key]); p[key][side] = p[key][side] + vec
    else: p[key] = p[key] + vec


def _rot_add(p, key, d):
    p[key] = tuple(x + y for x, y in zip(p[key], d))

# ---------------------------------------------------------------------------------------------- actions
# action signature: fn(t, d, ctx) -> Pose ; ctx = {'ch', 'travel', 'heading', 't0'} (state at clip start)

def idle(mood=None, sway=1.0, pose='relaxed'):
    """pose: 'relaxed' (default: arms at the sides, soft bend) | 'hip' | 'chest' | 'hip_chest'."""
    mood = mood or {}
    def f(t, d, ctx):
        ch = ctx['ch']; br = 0.006 * math.sin(t * 2.6) * sway
        p = base(ch); p['hips'] = Vector((0, 0, br))
        p['head_rot'] = (p['head_rot'][0] + 0.025 * math.sin(t * 1.3) * sway, 0.04 * math.sin(t * 0.8) * sway, 0.03 * math.sin(t * 1.1) * sway)
        p['face'] = dict(getattr(ch, 'face_default', {'smile': 0.25}), **mood)
        if pose != 'relaxed': _idle_pose(ch, p, pose)
        return p
    return f


def _gait(ch, ph, stride, run=False, amp=1.0):
    r = ch.rest; d = ch.dims; p = base(ch)
    lift = (0.16 if run else 0.10) * d['bs']
    for k, side, o in (('L', 1, 0.0), ('R', -1, 0.5)):
        u = (ph - o) % 1.0
        if u < 0.5:
            y = (u - 0.25) * stride; h = 0.0; rot = 0.0
        else:
            w = (u - 0.5) / 0.5; ws = w * w * (3 - 2 * w)
            y = 0.25 * stride - ws * stride; h = lift * math.sin(math.pi * w) ** 1.3
            rot = -0.5 * math.sin(math.pi * w) * (1 if w < 0.5 else 0.3)
        p['feet'][k] = Vector((r['A' + k].x, y * amp, r['A' + k].z + h * amp)); p['foot_rot'][k] = rot * amp
    s = math.sin(2 * math.pi * ph)
    bounce = 0.5 + 0.5 * math.cos(4 * math.pi * (ph - 0.25))
    drop = (0.075 if run else 0.045) * d['bs'] * amp
    p['hips'] = Vector((0.012 * s * amp, 0, -drop + (0.05 if run else 0.034) * d['bs'] * bounce * amp))
    p['hips_rot'] = (0.0, 0.10 * s * amp, 0.05 * s * amp)
    lean = (0.22 if run else 0.07) * amp
    p['spine_rot'] = (ch.stoop + lean, -0.12 * s * amp, 0.0)
    p['head_rot'] = (-lean * 0.7 - ch.stoop * 0.8 + 0.05 * (bounce - 0.5) * amp, 0.0, 0.03 * s * amp)
    W = d['W']; xo = ch.prof(d['z0'] + 0.15 * d['bs'])[0] + 0.05 * d['bs']
    for k, sx, sg in (('L', 1, -1), ('R', -1, 1)):
        sw = sg * s  # left hand forward when right foot forward
        if run:
            p['hands'][k] = Vector((sx * (xo - 0.01), -0.17 * sw * d['bs'], r['S' + k].z - 0.30 * d['bs'] + 0.08 * max(0, sw) * d['bs']))
            p['elbow'][k] = Vector((sx * 0.2, 0.5, -0.2))
        else:
            p['hands'][k] = Vector((sx * xo, -0.16 * sw * d['bs'], r['W' + k].z + 0.03 + 0.06 * max(0.0, sw) * d['bs'] + 0.02 * abs(sw)))
        p['hands'][k] = r['W' + k].lerp(p['hands'][k], amp) if amp < 1 else p['hands'][k]
    p['face'] = {'smile': 0.35}
    return p


def walk_along(path, speed=1.25, run=False, mood=None, accel=0.22, decel=0.25, settle=0.32):
    """Travel along a world polyline [(x, y), ...] (first point = start; None = current position). Bouncy, feet locked
    to distance, quick turn into the path direction (head leads), settle step at the end. f.duration = total time."""
    stride = (1.5 if run else 0.92)
    def prep(ctx):
        pts = [Vector((q[0], q[1], 0)) if q is not None else ctx['travel'].copy() for q in path]
        segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
        return pts, segs, sum(s[2] for s in segs)
    def at(segs, dist):
        for a, b, l in segs:
            if dist <= l: return a.lerp(b, dist / l if l else 0), math.atan2((b - a).x, -(b - a).y)
            dist -= l
        a, b, l = segs[-1]; return b.copy(), math.atan2((b - a).x, -(b - a).y)
    def dist_at(t, L):
        v = speed; ta, td = accel, decel
        T = L / v + (ta + td) / 2
        if t <= 0: return 0.0, T
        if t < ta: return 0.5 * v * t * t / ta, T
        d1 = 0.5 * v * ta
        if t < T - td: return d1 + v * (t - ta), T
        tt = min(td, t - (T - td)); d2 = d1 + v * (T - td - ta)
        return min(L, d2 + v * tt - 0.5 * v * tt * tt / td), T
    def f(t, d, ctx):
        ch = ctx['ch']
        if 'walk' not in ctx: ctx['walk'] = prep(ctx)
        pts, segs, L = ctx['walk']
        dist, T = dist_at(t, L)
        pos, hd = at(segs, dist)
        ph = dist / stride
        amp = min(1.0, dist / 0.12, (L - dist) / 0.10 + 0.25) if L > 0 else 0.0
        amp = clamp01(amp)
        p = _gait(ch, ph, stride, run, 1.0)
        if t > T:  # settle step: feet return to neutral one after the other, body overshoot then upright
            x = t - T; g = base(ch)
            for i, k in enumerate(('L', 'R') if (ph % 1.0) < 0.5 else ('R', 'L')):
                w = sstep((x - i * 0.09) / 0.16)
                p['feet'][k] = p['feet'][k].lerp(g['feet'][k], w) + Vector((0, 0, 0.05 * ch.dims['bs'] * math.sin(math.pi * clamp01((x - i * 0.09) / 0.16))))
                p['foot_rot'][k] = p['foot_rot'][k] * (1 - w)
            w = sstep(x / 0.2)
            q = mix(p, g, w); q['feet'] = p['feet']; q['foot_rot'] = p['foot_rot']
            ov = math.exp(-x * 9) * math.sin(x * 22)
            q['spine_rot'] = (q['spine_rot'][0] - 0.10 * ov, q['spine_rot'][1], q['spine_rot'][2])
            q['head_rot'] = (q['head_rot'][0] + 0.12 * ov, q['head_rot'][1], q['head_rot'][2])
            q['hips'] = q['hips'] + Vector((0, 0, -0.02 * ch.dims['bs'] * math.exp(-x * 10) * math.sin(x * 20 + 0.3)))
            p = q
        # quick turn into the path heading over the first 0.2 s, head leading by ~3 frames
        h0 = ctx['heading']; dh = (hd - h0 + math.pi) % (2 * math.pi) - math.pi
        if abs(dh) > 0.05:
            body = sstep(t / 0.22); head = sstep((t + 0.1) / 0.22)
            hd = h0 + dh * body
            p['head_rot'] = (p['head_rot'][0], p['head_rot'][1] + dh * (head - body), p['head_rot'][2])
        p['travel'] = pos; p['heading'] = hd
        p['face'] = dict(p['face'], **(mood or {}))
        return p
    f.natural = None
    def duration(ctx):
        pts, segs, L = prep(ctx); return dist_at(0, L)[1] + settle
    f.duration = duration
    return f


def run_along(path, speed=3.2, mood=None):
    return walk_along(path, speed, run=True, mood=mood or {'o': 0.4, 'brow_up': 0.5}, accel=0.15, decel=0.2)


def turn(to_heading=None, face_point=None, dur=0.3, then=None):
    """Snap the body to a new heading (rad) or to face a world point; head leads, a small step in place."""
    b = then or idle()
    def f(t, d, ctx):
        ch = ctx['ch']; p = b(t, d, ctx); h0 = ctx['heading']
        tgt = to_heading
        if face_point is not None:
            v = Vector(face_point[:2]) - ctx['travel'].to_2d(); tgt = math.atan2(v.x, -v.y)
        dh = (tgt - h0 + math.pi) % (2 * math.pi) - math.pi
        body = snap(t - 0.06, ant=0.05, act=dur * 0.55, settle=dur, a_amt=0.06, over=0.08)
        head = snap(t, ant=0.04, act=dur * 0.45, settle=dur, a_amt=0.05, over=0.12)
        p['heading'] = h0 + dh * body
        p['head_rot'] = (p['head_rot'][0], p['head_rot'][1] + dh * (head - body), p['head_rot'][2])
        # little step: alternate feet lift during the turn
        for i, k in enumerate(('L', 'R')):
            w = clamp01((t - 0.05 - i * 0.08) / 0.14)
            p['feet'][k] = p['feet'][k] + Vector((0, 0, 0.04 * ch.dims['bs'] * math.sin(math.pi * w)))
        p['travel'] = ctx['travel']
        return p
    return f


def wave(hand='R', waves=3, mood=None):
    """Hand flies up beside the head (anticipation dip, overshoot), wrist waves side to side, head tilts, smiles."""
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx); sx = 1 if hand == 'L' else -1
        g = gesture_env(t, d, out=0.22, ant=0.1, act=0.18, settle=0.3)
        up = Vector((sx * (dm['W'] / 2 + 0.17 * dm['bs']), -0.06 * dm['bs'], r['S' + hand].z + 0.23 * dm['bs']))
        dip = Vector((r['W' + hand].x + sx * 0.02, 0.04, r['W' + hand].z - 0.03))
        tgt = dip.lerp(up, g) if g >= 0 else dip + (dip - up).normalized() * (-g) * 0.12
        osc = math.sin(max(0.0, t - 0.25) * 2 * math.pi * 3.2) * clamp01((t - 0.25) / 0.1) * (1 if t < d - 0.25 else 0)
        tgt = tgt + Vector((sx * 0.055 * osc * dm['bs'], 0, 0.012 * abs(osc)))
        p['hands'][hand] = tgt
        p['elbow'][hand] = Vector((sx * 0.3, 0.1, -0.5)) * clamp01(g)
        p['head_rot'] = (p['head_rot'][0] - 0.05 * g, p['head_rot'][1] - sx * 0.08 * g, p['head_rot'][2] - sx * 0.12 * g)
        p['spine_rot'] = (p['spine_rot'][0], p['spine_rot'][1], p['spine_rot'][2] - sx * 0.05 * g)
        p['hips'] = p['hips'] + Vector((0, 0, 0.015 * max(0, g - 0.5)))
        p['face'] = dict({'smile': 0.9 * clamp01(g), 'brow_up': 0.7 * clamp01(g), 'wide': 0.1}, **(mood or {}))
        return p
    return f


def point(world=None, local=None, hand='R', mood=None):
    """Point at a world point (or a direction in character space): head + eyes lead (2 f), anticipation pull-back,
    fast thrust, overshoot. Arm stops at ~90% reach (never ruler straight)."""
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx); sx = 1 if hand == 'L' else -1
        if world is not None:
            Mw = Matrix.Translation(ctx['travel']) @ Matrix.Rotation(ctx['heading'], 4, 'Z')
            tl = Mw.inverted() @ Vector(world)
        else:
            tl = Vector(local)
        S = r['S' + hand]; dvec = (tl - S); dvec.z *= 0.6; dvec.normalize()
        reach = (dm['ua'] + dm['fa']) * 0.88
        tgt = S + dvec * reach
        g = gesture_env(t - 0.06, d - 0.06, out=0.2, ant=0.09, act=0.16, settle=0.3, a_amt=0.25)
        h = snap(t, ant=0.03, act=0.12, settle=0.25, a_amt=0.0, over=0.1)
        hh = gesture_env(t, d, out=0.2, ant=0.03, act=0.12, settle=0.25, a_amt=0.0, over=0.1)
        rest_w = p['hands'][hand]
        p['hands'][hand] = rest_w.lerp(tgt, g) if g >= 0 else rest_w + Vector((0, 0.08 * -g / 0.25, 0.02))
        p['elbow'][hand] = Vector((sx * 0.2, 0.3, -0.3)) * clamp01(g)
        yaw = math.atan2(tl.x, -tl.y); pitch = -math.atan2(tl.z - ch.head_c.z, max(0.2, Vector((tl.x, tl.y)).length))
        yaw = max(-1.2, min(1.2, yaw))
        p['head_rot'] = (p['head_rot'][0] + 0.6 * pitch * hh, yaw * 0.75 * hh, p['head_rot'][2])
        p['spine_rot'] = (p['spine_rot'][0] - 0.04 * g, yaw * 0.25 * clamp01(g), p['spine_rot'][2])
        p['face'] = dict({'smile': 0.5, 'brow_up': 0.6 * clamp01(g), 'wide': 0.15 * clamp01(g)}, **(mood or {}))
        return p
    return f


def shrug(mood=None):
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx)
        g = gesture_env(t, d, out=0.2, ant=0.08, act=0.15, settle=0.3)
        for k, sx in (('L', 1), ('R', -1)):
            up = Vector((sx * (dm['W'] / 2 + 0.16 * dm['bs']), -0.12 * dm['bs'], r['S' + k].z - 0.12 * dm['bs']))
            p['hands'][k] = p['hands'][k].lerp(up, g); p['elbow'][k] = Vector((sx * 0.1, 0.2, -0.5)) * clamp01(g)
        p['hips'] = p['hips'] + Vector((0, 0, 0.02 * g))
        p['head_rot'] = (p['head_rot'][0], p['head_rot'][1], 0.16 * g)
        p['face'] = dict({'frown': 0.4 * clamp01(g), 'brow_sad': 0.8 * clamp01(g), 'half': 0.2}, **(mood or {}))
        return p
    return f


def hands_up(mood=None):
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx)
        g = gesture_env(t, d, out=0.2, ant=0.07, act=0.13, settle=0.3, over=0.18)
        for k, sx in (('L', 1), ('R', -1)):
            up = Vector((sx * (dm['W'] / 2 + 0.2 * dm['bs']), -0.05, r['S' + k].z + 0.33 * dm['bs']))
            p['hands'][k] = p['hands'][k].lerp(up, g); p['elbow'][k] = Vector((sx * 0.4, 0.1, -0.4)) * clamp01(g)
        p['hips'] = p['hips'] + Vector((0, 0, 0.03 * g))
        p['face'] = dict({'o': 0.8 * clamp01(g), 'wide': 0.9 * clamp01(g), 'brow_up': clamp01(g)}, **(mood or {}))
        return p
    return f


def facepalm(hand='R'):
    def f(t, d, ctx):
        ch = ctx['ch']; dm = ch.dims; p = idle()(t, d, ctx); sx = 1 if hand == 'L' else -1
        g = gesture_env(t, d, out=0.25, ant=0.08, act=0.14, settle=0.25, over=0.06)
        face = ch.head_c + Vector((sx * 0.02, -ch.R - 0.06 * dm['hs'], 0.03))   # guard pushes it onto the face surface
        p['hands'][hand] = p['hands'][hand].lerp(face, clamp01(g)); p['elbow'][hand] = Vector((sx * 0.3, 0.0, -0.6)) * clamp01(g)
        p['head_rot'] = (p['head_rot'][0] + 0.25 * g, p['head_rot'][1], p['head_rot'][2])
        p['spine_rot'] = (p['spine_rot'][0] + 0.1 * g, p['spine_rot'][1], p['spine_rot'][2])
        p['face'] = {'blink': clamp01(g), 'frown': 0.6 * clamp01(g)}
        return p
    return f


def thumbs_up(hand='R'):
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx); sx = 1 if hand == 'L' else -1
        g = gesture_env(t, d, out=0.2, ant=0.08, act=0.14, settle=0.3, over=0.2)
        tgt = Vector((sx * (dm['W'] / 2 + 0.07 * dm['bs']), -0.26 * dm['bs'], r['S' + hand].z - 0.12 * dm['bs']))
        p['hands'][hand] = p['hands'][hand].lerp(tgt, g); p['elbow'][hand] = Vector((sx * 0.4, 0.2, -0.5)) * clamp01(g)
        p['head_rot'] = (p['head_rot'][0] - 0.04 * g, p['head_rot'][1], -sx * 0.1 * g)
        p['face'] = {'grin': 0.8 * clamp01(g), 'half': 0.3 * clamp01(g), 'brow_up': 0.3}
        return p
    return f


def clap(times=3):
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx)
        g = gesture_env(t, d, out=0.2, ant=0.06, act=0.12, settle=0.2, over=0.05)
        c = 0.5 + 0.5 * math.cos(max(0.0, t - 0.2) * 2 * math.pi * 3.0) if 0.2 < t < 0.2 + times / 3.0 else 1.0
        gapx = dm['hand_r'] * 0.6 + 0.004 + 0.07 * c * dm['bs']
        for k, sx in (('L', 1), ('R', -1)):
            tgt = Vector((sx * gapx, -0.24 * dm['bs'], r['S' + k].z - 0.14 * dm['bs']))
            p['hands'][k] = p['hands'][k].lerp(tgt, g); p['elbow'][k] = Vector((sx * 0.5, 0.2, -0.3)) * clamp01(g)
        p['face'] = {'grin': 0.9 * clamp01(g), 'happy': 0.6 * clamp01(g), 'brow_up': 0.5}
        return p
    return f


def phone(hand='R', glance_up=None):
    """Hold the phone (props=('phone',)) in front of the chest, head down to it, thumb typing jitter."""
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx); sx = 1 if hand == 'L' else -1
        g = gesture_env(t, d, out=0.2, ant=0.06, act=0.14, settle=0.25, over=0.08)
        tgt = Vector((sx * 0.06 * dm['bs'], -0.24 * dm['bs'], r['S' + hand].z - 0.16 * dm['bs'] + 0.006 * math.sin(t * 25)))
        p['hands'][hand] = p['hands'][hand].lerp(tgt, g); p['elbow'][hand] = Vector((sx * 0.4, 0.3, -0.4)) * clamp01(g)
        o = 'L' if hand == 'R' else 'R'
        tgt2 = Vector((-sx * 0.03 * dm['bs'], -0.25 * dm['bs'], r['S' + o].z - 0.17 * dm['bs']))
        p['hands'][o] = p['hands'][o].lerp(tgt2, g)
        up = 0.0 if glance_up is None else max(0.0, 1 - abs(t - glance_up) / 0.35)
        p['head_rot'] = (p['head_rot'][0] + 0.32 * g * (1 - up), p['head_rot'][1], p['head_rot'][2])
        p['face'] = {'smile': 0.2, 'half': 0.35 * (1 - up)}
        return p
    return f


def hold(hand='R', at=None):
    """Hold a prop out in front (clipboard, tray, cup)."""
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle()(t, d, ctx); sx = 1 if hand == 'L' else -1
        g = gesture_env(t, d, out=0.2, ant=0.06, act=0.14, settle=0.25)
        tgt = Vector(at) if at else Vector((sx * (dm['W'] / 2 + 0.05), -0.2 * dm['bs'], r['S' + hand].z - 0.2 * dm['bs']))
        p['hands'][hand] = p['hands'][hand].lerp(tgt, g); p['elbow'][hand] = Vector((sx * 0.4, 0.3, -0.4)) * clamp01(g)
        return p
    return f


def talk(words, t0=0.0, base_action=None, beats=True, hand='R', mood=None):
    """Mouth flaps from word timings (absolute seconds), head nods on accented onsets, brow lifts and snappy open-hand
    beats on longer words. t0 = absolute start time of this clip."""
    b0 = base_action or idle()
    ws = sorted(words, key=lambda w: w['start'])
    bt = []
    for w in ws:
        if w['end'] - w['start'] >= 0.22 and (not bt or w['start'] - bt[-1] >= 0.55): bt.append(w['start'])
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = b0(t, d, ctx); T = t0 + t
        op = 0.0
        for w in ws:
            if w['start'] - 0.03 <= T <= w['end']:
                x = (T - w['start'] + 0.03) / max(0.08, w['end'] - w['start'] + 0.03)
                syl = max(1, round((w['end'] - w['start']) / 0.16))
                op = max(op, abs(math.sin(math.pi * syl * x)) * (0.55 + 0.4 * (len(w.get('word', 'xx')) > 3)))
        nod = 0.0; beat = 0.0
        for s_ in bt:
            x = T - s_
            if -0.05 < x < 0.6: nod = max(nod, snap(x + 0.05, ant=0.04, act=0.08, settle=0.2, a_amt=0.3, over=0.2) * release(x - 0.15, 0.2))
            if -0.1 < x < 0.7: beat = max(beat, snap(x + 0.1, ant=0.08, act=0.12, settle=0.25, a_amt=0.25, over=0.15) * release(x - 0.3, 0.25))
        p['head_rot'] = (p['head_rot'][0] + 0.07 * nod, p['head_rot'][1], p['head_rot'][2] + 0.03 * nod)
        f_ = dict(p['face']); f_['open'] = max(f_.get('open', 0.0), op); f_['brow_up'] = max(f_.get('brow_up', 0.0), 0.5 * nod)
        f_.update(mood or {})
        p['face'] = f_
        if beats:
            sx = 1 if hand == 'L' else -1
            tgt = Vector((sx * (dm['W'] / 2 + 0.09 * dm['bs']), -0.2 * dm['bs'], r['S' + hand].z - 0.24 * dm['bs']))
            p['hands'] = dict(p['hands']); p['hands'][hand] = p['hands'][hand].lerp(tgt, max(-0.2, beat))
            p['elbow'] = dict(p['elbow']); p['elbow'][hand] = Vector((sx * 0.4, 0.3, -0.3)) * clamp01(beat)
        return p
    return f


def look_at(world, then=None, amount=1.0):
    """Head turns (snappy) toward a world point, eyes lead, body follows a little."""
    b = then or idle()
    def f(t, d, ctx):
        ch = ctx['ch']; p = b(t, d, ctx)
        Mw = Matrix.Translation(ctx['travel']) @ Matrix.Rotation(ctx['heading'], 4, 'Z')
        tl = Mw.inverted() @ Vector(world)
        yaw = max(-1.3, min(1.3, math.atan2(tl.x, -tl.y))); pitch = -math.atan2(tl.z - ch.head_c.z, max(0.2, tl.to_2d().length))
        h = snap(t, ant=0.04, act=0.12, settle=0.25, a_amt=0.0, over=0.12) * amount
        p['head_rot'] = (p['head_rot'][0] + 0.6 * pitch * h, p['head_rot'][1] + yaw * 0.8 * h, p['head_rot'][2])
        p['spine_rot'] = (p['spine_rot'][0], p['spine_rot'][1] + yaw * 0.2 * clamp01(h), p['spine_rot'][2])
        return p
    return f


def hug(partner, then=None, lean_in=0.02, face=None):
    """Arms wrap around a partner standing in front (~0.42 m root to root, facing each other): hands go to the
    partner's back sides (computed from the partner's posed body in bake), heads tilt to opposite sides, eyes close."""
    def f(t, d, ctx):
        ch = ctx['ch']; p = (then or idle())(t, d, ctx)
        g = gesture_env(t, d, out=0.25, ant=0.08, act=0.16, settle=0.3, over=0.08)
        p['hug'] = (partner, clamp01(g))
        # cheek-to-shoulder: body leans and the head tips/turns to the character's own left, so the two heads pass
        # each other side by side (over each other's shoulders) instead of meeting face to face
        p['spine_rot'] = (p['spine_rot'][0] + 0.04 * clamp01(g), p['spine_rot'][1] + 0.12 * clamp01(g), p['spine_rot'][2] + 0.17 * clamp01(g))
        yaw = 0.38
        if face is not None:   # cartoon convention: both hug faces turn toward the camera (world point), clamped
            Mw = Matrix.Translation(ctx['travel']) @ Matrix.Rotation(ctx['heading'], 4, 'Z')
            tl = Mw.inverted() @ Vector(face); yaw = max(-1.15, min(1.15, math.atan2(tl.x, -tl.y)))
        p['head_rot'] = (p['head_rot'][0] - 0.04 * g, p['head_rot'][1] + yaw * clamp01(g), p['head_rot'][2] + 0.36 * clamp01(g))
        p['hips'] = p['hips'] + Vector((0, -lean_in * clamp01(g), 0.02 * max(0, g - 0.6)))   # lean in, feet stay planted
        p['face'] = {'happy': clamp01(g), 'grin': 0.6 * clamp01(g)}
        return p
    return f


def sit(seat_xy, seat_top, ground_z=0.0, facing=None, mood=None, dur_down=0.42):
    """Sit on a seat: root slides from the standing spot (current position) to above the seat centre while the hips
    drop with anticipation (small forward lean), land with a squash and settle. The TORSO BOTTOM rests on seat_top
    (world z); the feet stay planted in the world; hands land on the thighs."""
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle(sway=0.5)(t, d, ctx)
        h0 = ctx['heading'] if facing is None else facing
        st = ctx['travel']; seat = Vector((seat_xy[0], seat_xy[1], 0))
        g = snap(t, ant=0.10, act=dur_down, settle=0.35, a_amt=0.08, over=0.05)
        gc = clamp01(g)
        pos = st.lerp(seat, sstep(t / (dur_down + 0.1)))
        p['travel'] = pos; p['heading'] = h0
        hip_target = (seat_top - ground_z) + (dm['hip_z'] - dm['z0']) + 0.022 - dm['hip_z']
        p['hips'] = Vector((0, 0, hip_target * min(g, 1.0)))  # never below the seat (overshoot goes to the lean)
        # feet stay planted in the world: express the standing feet in the moving root frame
        fwd = Vector((math.sin(h0), -math.cos(h0), 0))
        back = (pos - st).dot(-fwd)
        for k in ('L', 'R'):
            p['feet'][k] = r['A' + k] + Vector((0, -back, 0))
            p['knee'][k] = Vector((0, -0.3, 0.6)) * gc
        lean = 0.35 * math.sin(math.pi * clamp01(t / (dur_down + 0.12)))
        p['spine_rot'] = (p['spine_rot'][0] + lean - 0.04 * gc, p['spine_rot'][1], p['spine_rot'][2])
        p['head_rot'] = (p['head_rot'][0] - lean * 0.6, p['head_rot'][1], p['head_rot'][2])
        for k, sx in (('L', 1), ('R', -1)):
            on_thigh = Vector((sx * (dm['hip_x'] + 0.06 * dm['bs']), -0.16 * dm['bs'], dm['hip_z'] + 0.13 * dm['bs']))
            p['hands'][k] = p['hands'][k].lerp(on_thigh, gc)
            p['elbow'][k] = Vector((sx * 0.3, 0.4, 0.0)) * gc
        p['face'] = dict({'smile': 0.5}, **(mood or {}))
        return p
    return f


def seated(seat_xy, seat_top, ground_z=0.0, facing=None, then=None, mood=None):
    """Hold a seated pose (use after sit); `then` gestures still work with hands in the rest-body frame."""
    def f(t, d, ctx):
        q = sit(seat_xy, seat_top, ground_z, facing, mood)(5.0, 5.0, dict(ctx, travel=Vector((seat_xy[0], seat_xy[1], 0))))
        if then:
            g = then(t, d, ctx)
            for k in ('L', 'R'):
                if (g['hands'][k] - base(ctx['ch'])['hands'][k]).length > 0.01: q['hands'][k] = g['hands'][k]
            q['face'] = g['face']; q['head_rot'] = g['head_rot']
        q['head_rot'] = (q['head_rot'][0] + 0.02 * math.sin(t * 1.4), q['head_rot'][1], q['head_rot'][2])
        return q
    return f


def lie(surface_z, ground_z=0.0, mood=None):
    """Lie on the back on a surface (bed/sofa) whose top is surface_z (world): torso back rests on it."""
    def f(t, d, ctx):
        ch = ctx['ch']; r = ch.rest; dm = ch.dims; p = idle(sway=0.3)(t, d, ctx)
        g = clamp01(snap(t, ant=0.08, act=0.35, settle=0.3, a_amt=0.05, over=0.04))
        p['hips_rot'] = (-math.pi / 2 * g, 0, 0)
        p['hips'] = Vector((0, 0, ((surface_z - ground_z) + dm['D'] / 2 + 0.004 - dm['hip_z']) * g))
        for k in ('L', 'R'):
            p['feet'][k] = r['A' + k].lerp(Vector((r['A' + k].x, -dm['leg'] * 0.98, (surface_z - ground_z) + 0.03)), g)
            p['knee'][k] = Vector((0, 0, 0.8)) * g
        p['face'] = dict({'blink': 0.0}, **(mood or {}))
        return p
    return f

# ---------------------------------------------------------------------------------------------- body volumes + guard

def _R(rot):
    p, y, r = rot
    return (Matrix.Rotation(y, 4, 'Z') @ Matrix.Rotation(p, 4, 'X') @ Matrix.Rotation(r, 4, 'Y'))


def body_transforms(ch, p):
    """Rest-space -> posed character-space transforms for hips, spine, head regions."""
    d = ch.dims; b = ch.arm.data.bones
    hh = b['hips'].head_local; sp = b['spine'].head_local; hd = b['head'].head_local
    Th = Matrix.Translation(hh + p['hips']) @ _R(p['hips_rot']) @ Matrix.Translation(-hh)
    Ts = Th @ Matrix.Translation(sp) @ _R(p['spine_rot']) @ Matrix.Translation(-sp)
    Tk = Ts @ Matrix.Translation(hd) @ _R(p['head_rot']) @ Matrix.Translation(-hd)
    return Th, Ts, Tk


def torso_pen(ch, q, grow):
    """Penetration depth of rest-frame point q into the character's outermost garment volume (pill shirt, open
    jacket/coat, skirt; ch.vol_ab) expanded by grow, and the push-out point (radial, keeps height)."""
    ab = ch.vol_ab(q.z)
    if ab is None:
        return 0.0, q
    a, b = ab[0] + grow, ab[1] + grow; n = ch.n_se
    rr = ((abs(q.x) / a) ** n + (abs(q.y) / b) ** n) ** (1 / n)
    if rr >= 1.0: return 0.0, q
    pen = (1 - rr) * min(a, b)
    if rr < 1e-4: out = Vector((math.copysign(a, q.x or 1), q.y, q.z))
    else: out = Vector((q.x / rr * 1.0001, q.y / rr * 1.0001, q.z))
    return pen, out


def head_pen(ch, q, Tk_rel, grow):
    c = Tk_rel @ ch.head_c; R = ch.R + grow
    v = q - c
    if v.length >= R: return 0.0, q
    if v.length < 1e-5: v = Vector((0, -1, 0))
    return R - v.length, c + v.normalized() * R


def _arm_chain(ch, k, wrist, elbow_off):
    """analytic elbow for shoulder (rest frame) -> wrist with the default pole + pose offset."""
    d = ch.dims; S = ch.rest['S' + k]
    pole = ch.arm.data.bones['pole_arm.' + k].head_local + elbow_off
    l1, l2 = d['ua'], d['fa']
    dv = wrist - S; dist = max(1e-4, min(dv.length, l1 + l2 - 1e-4)); dn = dv.normalized()
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, l1 * l1 - x * x))
    pv = pole - S; pv = pv - dn * pv.dot(dn); pv = pv.normalized() if pv.length > 1e-6 else Vector((0, 0, 1))
    E = S + dn * x + pv * h
    W = S + dn * min(dv.length, l1 + l2 - 1e-4)
    return S, E, W


def guard(ch, p, others=(), world=None, margin=0.010):
    """Push this character's wrist targets so hands + arms stay outside its own torso/head and others' bodies.
    others: [(other_ch, other_pose, other_world_matrix)], world = this character's world matrix. Edits p in place.
    Returns the max push applied (m)."""
    d = ch.dims; hr = d['hand_r']; lr = d['limb_r']
    Th, Ts, Tk = body_transforms(ch, p)
    head_rel = Ts.inverted() @ Tk  # head pose relative to the spine frame (hands live in the spine frame)
    maxpush = 0.0
    for k, sx in (('L', 1), ('R', -1)):
        W = p['hands'][k].copy()
        for it in range(8):
            moved = 0.0
            S, E, Wc = _arm_chain(ch, k, W, p['elbow'][k])
            fdir = (Wc - E).normalized()
            hc = Wc + fdir * hr * 0.95
            for q, gr in ((hc, hr * 0.6 + margin), (Wc, lr + margin)):
                pen, out = torso_pen(ch, q, gr)
                if pen > 0: W += (out - q); moved = max(moved, pen)
                pen, out = head_pen(ch, q, head_rel, gr)
                if pen > 0: W += (out - q); moved = max(moved, pen)
            # arm segments (skip the bit inside the shoulder)
            for a_, b_, s0 in ((S, E, 0.6), (E, Wc, 0.0)):
                for i in range(5):
                    u = s0 + (1 - s0) * (i + 1) / 5; q = a_.lerp(b_, u)
                    pen, out = torso_pen(ch, q, lr + 0.004)
                    if pen > 0:
                        push = Vector((sx * (pen + 0.002), 0, 0)) if abs(out.x) > abs(out.y) else (out - q)
                        W += push * (1.4 if u > 0.5 else 2.0); moved = max(moved, pen)
                        break
            # other characters
            if world is not None:
                Wm = world @ Ts
                for och, op, ow in others:
                    oTh, oTs, oTk = body_transforms(och, op)
                    to_other = (ow @ oTs).inverted() @ Wm
                    back = to_other.inverted()
                    ohead = oTs.inverted() @ oTk
                    om = margin + 0.012   # extra clearance vs OTHER characters (their volumes are approximate)
                    for q, gr in ((hc, hr * 0.6 + om), (Wc, lr + om), (E, lr + om), (E.lerp(Wc, 0.5), lr + om)):
                        qo = to_other @ q
                        pen, out = torso_pen(och, qo, gr)
                        if pen > 0: W += (back @ out) - q; moved = max(moved, pen)
                        pen, out = head_pen(och, qo, ohead, gr)
                        if pen > 0: W += (back @ out) - q; moved = max(moved, pen)
            maxpush = max(maxpush, moved)
            if moved < 1e-4: break
        p['hands'][k] = W
    return maxpush


def _hug_targets(ch, p, partner, pp, world, pworld, w):
    """Wrist targets on the partner's back sides (in this character's rest-spine frame)."""
    d = partner.dims; Th, Ts, Tk = body_transforms(ch, p)
    oTh, oTs, oTk = body_transforms(partner, pp)
    to_me = (world @ Ts).inverted() @ (pworld @ oTs)
    zc = d['ztop'] - 0.15 * d['bs']
    gro = 0.019 * d['bs'] if 'outer' in partner.parts else 0.0
    a = d['W'] / 2 + gro; b = d['D'] / 2 + gro
    for k, sx in (('L', 1), ('R', -1)):
        # my left hand goes to the partner's right side (their -x) at their back (+y), slightly outside
        q = Vector((-sx * (a * 0.80 + ch.dims['hand_r'] * 0.55 + 0.016), b * 0.62, zc - (0.03 if k == 'L' else -0.02)))
        tgt = to_me @ q
        p['hands'][k] = p['hands'][k].lerp(tgt, w)
        p['elbow'][k] = p['elbow'][k].lerp(Vector((sx * 0.5, -0.1, -0.2)), w)

# ---------------------------------------------------------------------------------------------- timeline + bake

class Timeline:
    def __init__(self, ch, ground_z=0.0, start=(0, 0), heading=0.0, blend=BLEND, blink_seed=None, fps=None):
        self.ch = ch; self.ground_z = ground_z; self.blend = blend; self.fps = fps or FPS
        self.clips = []; self.state = dict(travel=Vector((start[0], start[1], 0)), heading=heading)
        rnd = random.Random(blink_seed if blink_seed is not None else sum(map(ord, ch.name)))
        self.blinks = []; t = rnd.uniform(0.6, 1.6)
        while t < 600: self.blinks.append(t); t += rnd.uniform(2.0, 3.6)

    def add(self, t0, t1, action):
        """t0=None -> right after the previous clip; t1=None -> action.duration(ctx) if it has one (else +1 s)."""
        if t0 is None: t0 = self.clips[-1][1] if self.clips else 0.0
        self.clips.append([t0, t1, action, None]); return self

    def _ctx(self, i):
        c = self.clips[i]
        if c[3] is None:
            c[3] = dict(ch=self.ch, travel=self.state['travel'].copy(), heading=self.state['heading'], t0=c[0])
            if c[1] is None:
                c[1] = c[0] + (c[2].duration(c[3]) if hasattr(c[2], 'duration') else 1.0)
                if i + 1 < len(self.clips) and self.clips[i + 1][0] is None: pass
        return c[3]

    def resolve(self):
        """Fill None start times (needs sequential contexts; called by bake)."""
        for i, c in enumerate(self.clips):
            if c[0] is None: c[0] = self.clips[i - 1][1]

    def pose_at(self, t):
        cur = None
        for i, c in enumerate(self.clips):
            if c[0] <= t: cur = i
        if cur is None: cur = 0
        ctx = self._ctx(cur)
        # chain start times of following clips that depend on this one's duration
        for j in range(cur + 1, len(self.clips)):
            if self.clips[j][0] is None and self.clips[j - 1][1] is not None: self.clips[j][0] = self.clips[j - 1][1]
        a, b, fn, _ = self.clips[cur]
        p = fn(max(0.0, t - a), (b - a) if b else 1.0, ctx)
        if cur > 0 and t - a < self.blend:
            pa, pb, pfn, pctx = self.clips[cur - 1]
            if pctx is not None:
                prev = pfn(pb - pa, pb - pa, pctx)
                p = mix(prev, p, sstep((t - a) / self.blend))
        if 'travel' in p: self.state['travel'] = p['travel'].copy()
        if 'heading' in p: self.state['heading'] = p['heading']
        p['travel'] = self.state['travel']; p['heading'] = self.state['heading']
        # automatic blinks (4 frames) on top of the action's face
        bl = 0.0
        for tb in self.blinks:
            x = t - tb
            if -0.01 < x < 0.17: bl = max(bl, math.sin(math.pi * x / 0.16))
            if tb > t + 1: break
        p['face'] = dict(p['face']); p['face']['blink'] = max(p['face'].get('blink', 0.0), bl)
        return p

    def world(self, p):
        return Matrix.Translation(Vector((p['travel'].x, p['travel'].y, self.ground_z))) @ Matrix.Rotation(p['heading'], 4, 'Z')


def _basis(ch, bone, T_parent, T_self):
    Mb = ch.arm.data.bones[bone].matrix_local
    return Mb.inverted() @ T_parent.inverted() @ T_self @ Mb


def apply_pose(ch, p, world, frame=None):
    """Write pose p to the armature (object transform + pose bones + face) and key it on frame (if given)."""
    arm = ch.arm; pb = arm.pose.bones
    loc, rot, _ = world.decompose()
    arm.location = loc; arm.rotation_euler = rot.to_euler('XYZ')
    if frame is not None:
        arm.keyframe_insert('location', frame=frame); arm.keyframe_insert('rotation_euler', frame=frame)
    Th, Ts, Tk = body_transforms(ch, p)
    I = Matrix.Identity(4)
    sets = {'hips': _basis(ch, 'hips', I, Th), 'spine': _basis(ch, 'spine', Th, Ts), 'head': _basis(ch, 'head', Ts, Tk)}
    r = ch.rest
    for k in ('L', 'R'):
        W = Ts @ p['hands'][k]
        sets['IK_hand.' + k] = _basis(ch, 'IK_hand.' + k, I, Matrix.Translation(W - r['W' + k]))
        A = p['feet'][k]
        Tf = Matrix.Translation(A) @ Matrix.Rotation(p['foot_rot'][k], 4, 'X') @ Matrix.Translation(-r['A' + k])
        # feet follow the hips' world tilt when lying
        if abs(p['hips_rot'][0]) > 0.3: Tf = Matrix.Translation(A - r['A' + k]) @ Th @ Matrix.Translation(r['A' + k] - Th @ r['A' + k])
        sets['IK_foot.' + k] = _basis(ch, 'IK_foot.' + k, I, Tf)
        sets['pole_arm.' + k] = Matrix.Translation(ch.arm.data.bones['pole_arm.' + k].matrix_local.inverted().to_3x3() @ p['elbow'][k])
        sets['pole_leg.' + k] = _basis(ch, 'pole_leg.' + k, I, Th @ Matrix.Translation(p['knee'][k]))
        hr = p['hand_rot'][k]
        sets['hand.' + k] = Euler(hr, 'XYZ').to_matrix().to_4x4()
    for bn, M in sets.items():
        b = pb[bn]; l, q, s = M.decompose()
        b.location = l; b.rotation_mode = 'XYZ'; b.rotation_euler = q.to_euler('XYZ')
        if frame is not None:
            b.keyframe_insert('location', frame=frame); b.keyframe_insert('rotation_euler', frame=frame)
    ch.face(frame, **p['face'])


def bake(timelines, frames, fps=None, guard_on=True, log=None):
    """Evaluate every timeline per frame (in order), resolve hugs, run the self/other collision guard, key all.
    Returns stats {'pushes': {name: max push m}}."""
    fps = fps or timelines[0].fps
    frames = list(frames); stats = {tl.ch.name: 0.0 for tl in timelines}
    for tl in timelines: tl.resolve() if all(c[0] is not None for c in tl.clips) else None
    for f in frames:
        t = (f - 1) / fps
        poses = [tl.pose_at(t) for tl in timelines]
        worlds = [tl.world(p) for tl, p in zip(timelines, poses)]
        byname = {tl.ch.name: i for i, tl in enumerate(timelines)}
        for i, (tl, p) in enumerate(zip(timelines, poses)):
            if 'hug' in p and p['hug'][1] > 0:
                partner, w = p['hug']; j = byname.get(partner.name)
                if j is not None: _hug_targets(tl.ch, p, partner, poses[j], worlds[i], worlds[j], w)
        if guard_on:
            for i, (tl, p) in enumerate(zip(timelines, poses)):
                others = [(timelines[j].ch, poses[j], worlds[j]) for j in range(len(timelines)) if j != i]
                stats[tl.ch.name] = max(stats[tl.ch.name], guard(tl.ch, p, others, worlds[i]))
        for tl, p, w in zip(timelines, poses, worlds): apply_pose(tl.ch, p, w, f)
    _linear()
    return stats


def _linear():
    import bpy
    for a in bpy.data.actions:
        fcs = []
        try:
            for ly in a.layers:
                for st in ly.strips:
                    for cb in st.channelbags: fcs.extend(cb.fcurves)
        except Exception:
            pass
        try: fcs.extend(a.fcurves)
        except Exception: pass
        for fc in fcs:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'


def static_pose(ch, name='idle', frame=1, world=None):
    """Pose a character for stills (character sheet): idle | wave | point | shrug | thumbs_up | hands_up."""
    fn = {'idle': idle(), 'wave': wave(), 'point': point(local=(-1, -1, 1.2)), 'shrug': shrug(), 'thumbs_up': thumbs_up(),
          'hands_up': hands_up()}[name]
    ctx = dict(ch=ch, travel=Vector((ch.arm.location.x, ch.arm.location.y, 0)), heading=ch.arm.rotation_euler.z, t0=0)
    p = fn(0.9 if name != 'idle' else 0.0, 2.0, ctx)
    guard(ch, p)
    w = world or (Matrix.Translation(ch.arm.location) @ Matrix.Rotation(ch.arm.rotation_euler.z, 4, 'Z'))
    apply_pose(ch, p, w, frame)
    return p
