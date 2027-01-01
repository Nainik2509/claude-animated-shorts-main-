"""Bean acting library (IK-driven, deterministic, keyed per frame). Every action is a pure function of time
returning a Pose; poses blend with mix(); perform() keys a whole timeline.

    from lib import actions as A
    tl = A.Timeline(bean, fps=30)
    tl.add(0.0, 2.0, A.walk_along(path=[(x0, y0), (x1, y1)], speed=1.3))     # root travels, feet planted
    tl.add(2.0, 3.5, A.talk(words, base=A.idle()))                            # words from timing.json
    tl.add(3.5, 5.0, A.phone())
    tl.bake(range(1, 151), ground_z=0.0)
Blends 0.25 s between consecutive actions. Coordinates: hands in torso space, feet in root space,
root on the ground plane (z from ground_z + stance height); bean faces -Y locally (yaw rotates it).
"""
import math
from mathutils import Vector

STAND = 0.72  # pelvis height above the ground for a standing bean (leg 0.78)


class Pose(dict):
    """keys: off (Vector root offset, local), yaw (rad), hands{L,R}, feet{L,R}, head(p,y,r), torso(p,y,r),
    brow(l,r), mouth(str), eyes(0 open .. 1 closed, -1 wide), hand_rot{L,R}, travel(Vector world pos), heading(rad)"""


def _v(x): return Vector(x)


def base(**kw):
    p = Pose(off=Vector((0, 0, 0)), yaw=0.0,
             hands={'L': _v((0.36, 0.02, 0.2)), 'R': _v((-0.36, 0.02, 0.2))},
             feet={'L': _v((0.13, 0.0, -0.66)), 'R': _v((-0.13, 0.0, -0.66))},
             head=(0.0, 0.0, 0.0), torso=(0.0, 0.0, 0.0), brow=(0.0, 0.0), mouth='smile', eyes=0.0,
             hand_rot={'L': (0, 0, 0), 'R': (0, 0, 0)})
    p.update(kw); return p


def mix(a, b, w):
    if w <= 0: return a
    if w >= 1: return b
    out = Pose(a)
    lerp = lambda x, y: x + (y - x) * w
    out['off'] = a['off'].lerp(b['off'], w); out['yaw'] = lerp(a['yaw'], b['yaw'])
    for k in ('hands', 'feet'):
        out[k] = {s: a[k][s].lerp(b[k][s], w) for s in ('L', 'R')}
    for k in ('head', 'torso', 'brow'):
        out[k] = tuple(lerp(x, y) for x, y in zip(a[k], b[k]))
    out['hand_rot'] = {s: tuple(lerp(x, y) for x, y in zip(a['hand_rot'][s], b['hand_rot'][s])) for s in ('L', 'R')}
    out['eyes'] = lerp(a['eyes'], b['eyes'])
    out['mouth'] = b['mouth'] if w > 0.5 else a['mouth']
    for k in ('travel', 'heading'):
        if k in a and k in b:
            out[k] = (a[k].lerp(b[k], w) if k == 'travel' else lerp(a[k], b[k]))
        elif k in b: out[k] = b[k]
        elif k in a: out[k] = a[k]
    return out

# ------------------------------------------------------------------ actions: fn(t_local, dur) -> Pose

def idle(mood='smile'):
    def f(t, d):
        br = 0.012 * math.sin(t * 2.4)
        return base(off=_v((0, 0, br)), head=(0.03 * math.sin(t * 1.1), 0.05 * math.sin(t * 0.7), 0.02 * math.sin(t * 0.9)),
                    hands={'L': _v((0.36, 0.02, 0.2 + br)), 'R': _v((-0.36, 0.02, 0.2 + br))}, mouth=mood)
    return f


def _gait(ph, stride, lift, swing, lean, bob, run=False):
    feet = {}
    for k, side, o in (('L', 1, 0.0), ('R', -1, 0.5)):
        u = (ph - o) % 1.0
        if u < 0.5:  # stance: foot moves back under the body (no sliding when ph = distance/stride)
            y = (u - 0.25) * stride; h = 0.0
        else:
            w = (u - 0.5) / 0.5; w = w * w * (3 - 2 * w)
            y = 0.25 * stride - w * stride; h = lift * math.sin(math.pi * (u - 0.5) / 0.5)
        feet[k] = _v((side * 0.13, y, -0.66 + h))
    s = math.sin(2 * math.pi * ph)
    b_ = bob * abs(math.cos(2 * math.pi * ph))
    if run:
        hands = {'L': _v((0.3, -0.18 * s, 0.38)), 'R': _v((-0.3, 0.18 * s, 0.38))}
    else:
        hands = {'L': _v((0.36, swing * s, 0.2)), 'R': _v((-0.36, -swing * s, 0.2))}
    return base(off=_v((0, 0, b_ - (0.05 if run else 0.0))), feet=feet, hands=hands, torso=(lean, 0, 0.06 * s),
                head=(-lean * 0.6 + 0.02 * math.sin(4 * math.pi * ph), 0, 0))


def walk_along(path, speed=1.3, run=False, stop_ease=0.4, mood='smile'):
    """Travel along a polyline [(x,y),...] (world, ground) at speed m/s; facing follows the path.
    Stride/cadence match the distance so feet stay planted; eases in/out of the stop."""
    pts = [Vector((p[0], p[1], 0)) for p in path]
    segs = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in segs)
    stride = 1.6 if run else 0.66
    def at(dist):
        for a, b, l in segs:
            if dist <= l: return a.lerp(b, dist / l if l else 0), math.atan2((b - a).x, -(b - a).y)
            dist -= l
        a, b, l = segs[-1]; return b, math.atan2((b - a).x, -(b - a).y)
    def f(t, d):
        T = total / speed + stop_ease * 0.5
        u = min(1.0, t / T) if T else 1.0
        # trapezoid-ish distance with eased ends
        dist = total * (u * u * (3 - 2 * u) * 0.35 + u * 0.65)
        pos, hd = at(min(total, dist))
        ph = dist / stride
        moving = 1.0 - (1.0 if u >= 1 else 0.0)
        p = _gait(ph, stride, 0.2 if run else 0.12, 0.16, 0.18 if run else 0.04, 0.07 if run else 0.03, run)
        if not moving: p = mix(p, base(), 1.0)
        p['travel'] = pos; p['heading'] = hd; p['mouth'] = mood
        return p
    f.total = total
    return f


def run_along(path, speed=4.0, mood='worried'):
    return walk_along(path, speed, run=True, mood=mood)


def talk(words, t0=0.0, base_action=None, gesture=True, rate=7.0):
    """Mouth flaps during each word (timing.json words: {'start','end'} in seconds, absolute) + small
    head nods on word onsets and an open-hand beat gesture. t0 = absolute time of the action start."""
    b0 = base_action or idle()
    def f(t, d):
        p = b0(t, d); T = t0 + t
        talking = any(w['start'] <= T <= w['end'] for w in words)
        onset = max([0.0] + [max(0.0, 1 - abs(T - w['start']) / 0.15) for w in words])
        if talking:
            p['mouth'] = 'o' if math.sin(T * rate * 2 * math.pi) > -0.2 else 'smile'
        h = p['head']; p['head'] = (h[0] - 0.06 * onset, h[1], h[2]); p['brow'] = (0.4 * onset, 0.4 * onset)
        if gesture:
            g = 0.5 + 0.5 * math.sin(T * 2.1)
            p['hands'] = dict(p['hands']); p['hands']['R'] = p['hands']['R'].lerp(_v((-0.38, -0.32, 0.45 + 0.05 * onset)), 0.7 * g)
        return p
    return f


def point(target_local=(-0.9, -0.9, 0.25), hand='R', mood='smile'):
    def f(t, d):
        p = idle(mood)(t, d); tv = _v(target_local).normalized() * 0.6 + _v((0.3 if hand == 'L' else -0.3, 0, 0.55))
        p['hands'] = dict(p['hands']); p['hands'][hand] = p['hands'][hand].lerp(tv, min(1, t / 0.3))
        p['head'] = (0.0, 0.25 if hand == 'R' else -0.25, 0); return p
    return f


def shrug():
    def f(t, d):
        k = math.sin(min(1, t / 0.35) * math.pi / 2)
        return base(hands={'L': _v((0.5, -0.25, 0.42 * k + 0.2 * (1 - k))), 'R': _v((-0.5, -0.25, 0.42 * k + 0.2 * (1 - k)))},
                    hand_rot={'L': (0, -0.6 * k, 0), 'R': (0, 0.6 * k, 0)}, head=(0, 0, 0.18 * k), brow=(k, k), mouth='worried',
                    off=_v((0, 0, 0.03 * k)))
    return f


def sit(seat_h=0.45, mood='smile'):
    """Sit on a seat whose top is seat_h above the ground (root offset handles it); knees forward."""
    def f(t, d):
        dz = seat_h + 0.1 - STAND
        return base(off=_v((0, 0, dz)), feet={'L': _v((0.15, -0.5, -seat_h - 0.08)), 'R': _v((-0.15, -0.5, -seat_h - 0.08))},
                    hands={'L': _v((0.3, -0.3, 0.06)), 'R': _v((-0.3, -0.3, 0.06))}, mouth=mood,
                    head=(0.03 * math.sin(t * 1.2), 0, 0))
    return f


def sleep(lying=True):
    """Lying on a bed (root rotated onto its back by the caller with pitch) or slumped; eyes closed, breathing."""
    def f(t, d):
        br = 0.02 * math.sin(t * 1.6)
        return base(eyes=1.0, mouth='flat', off=_v((0, 0, br)), head=(0.0, 0.0, 0.15),
                    hands={'L': _v((0.3, -0.12, 0.25)), 'R': _v((-0.3, -0.12, 0.25))})
    return f


def yawn():
    def f(t, d):
        k = math.sin(min(1.0, t / max(0.1, d)) * math.pi)
        return base(mouth='o' if k > 0.3 else 'flat', eyes=0.8 * k, head=(0.3 * k, 0, 0),
                    hands={'L': _v((0.3 + 0.1 * k, 0.05, 0.2 + 0.85 * k)), 'R': _v((-0.3 - 0.1 * k, 0.05, 0.2 + 0.85 * k))})
    return f


def phone(mood='smile', glance_up=None):
    """Hold the phone in front of the chest with the right hand (cast props=['phone']), head down to it."""
    def f(t, d):
        p = idle(mood)(t, d)
        up = 0.0 if not glance_up else max(0.0, 1 - abs(t - glance_up) / 0.4)
        p['hands'] = {'L': _v((0.1, -0.33, 0.4)), 'R': _v((-0.06, -0.38, 0.47))}
        p['hand_rot'] = {'L': (0, 0, 0), 'R': (0.4, 0, 0)}
        p['head'] = (-0.32 * (1 - up), 0, 0.04); return p
    return f


def hug(partner_side=-1.0):
    """Arms wrap forward around a partner standing ~0.55 m in front."""
    def f(t, d):
        k = min(1.0, t / 0.4)
        return base(hands={'L': _v((0.1, -0.5 * k - 0.05, 0.42)), 'R': _v((-0.1, -0.5 * k - 0.05, 0.4))},
                    head=(0.05, 0, 0.25 * k), mouth='smile', eyes=0.7 * k, torso=(0.12 * k, 0, 0))
    return f


def surprised():
    def f(t, d):
        k = min(1.0, t / 0.2)
        return base(eyes=-1.0 * k, mouth='o', brow=(k, k), head=(0.1 * k, 0, 0), off=_v((0, 0, 0.04 * k)),
                    hands={'L': _v((0.42, -0.25, 0.2 + 0.4 * k)), 'R': _v((-0.42, -0.25, 0.2 + 0.4 * k))})
    return f


def look_at(yaw=0.4, pitch=0.2, then=None):
    b0 = then or idle()
    def f(t, d):
        p = b0(t, d); k = min(1.0, t / 0.3); k = k * k * (3 - 2 * k)
        p['head'] = (p['head'][0] + pitch * k, p['head'][1], p['head'][2] + yaw * k); return p
    return f

# ------------------------------------------------------------------ timeline

class Timeline:
    def __init__(self, bean, fps=30, blend=0.25):
        self.b = bean; self.fps = fps; self.blend = blend; self.clips = []

    def add(self, t0, t1, action):
        self.clips.append((t0, t1, action)); return self

    def pose_at(self, t):
        cur = None; prev = None
        for i, (a, b, fn) in enumerate(self.clips):
            if a <= t < b or (i == len(self.clips) - 1 and t >= a):
                cur = (a, b, fn); prev = self.clips[i - 1] if i else None
        if cur is None: cur = self.clips[0]
        a, b, fn = cur
        p = fn(max(0.0, t - a), b - a)
        if prev and t - a < self.blend:
            pa, pb, pfn = prev
            p = mix(pfn(pb - pa, pb - pa), p, (t - a) / self.blend)
        return p

    def bake(self, frames, ground_z=0.0, start=(0, 0), heading=0.0, seat=False):
        """Keys the bean root (travel/heading from walk actions persist), limbs, face. start = initial ground xy."""
        b = self.b; last_pos = Vector((start[0], start[1], 0)); last_hd = heading; mouth_now = None
        for f in frames:
            t = (f - 1) / self.fps
            p = self.pose_at(t)
            if 'travel' in p: last_pos = p['travel']
            if 'heading' in p: last_hd = p['heading']
            yaw = last_hd + p['yaw']
            from mathutils import Matrix
            off = Matrix.Rotation(yaw, 3, 'Z') @ p['off']
            b.root.location = (last_pos.x + off.x, last_pos.y + off.y, ground_z + STAND + off.z)
            b.root.rotation_euler = (0, 0, yaw)
            b.root.keyframe_insert('location', frame=f); b.root.keyframe_insert('rotation_euler', frame=f)
            b.pose(f, hands=p['hands'], feet=p['feet'], head=p['head'], torso=p['torso'], brow=p['brow'],
                   hand_rot=p['hand_rot'], elbow_pole={'L': b.shoulder['L'] + Vector((0.6, 0.4, -0.5)),
                                                       'R': b.shoulder['R'] + Vector((-0.6, 0.4, -0.5))})
            if hasattr(b, '_mouths') and p['mouth'] in b._mouths and p['mouth'] != mouth_now:
                b.show_mouth(p['mouth'], f); mouth_now = p['mouth']
            e = p['eyes']
            for o in b.head.children:
                if o.name.startswith(b.name + '.eye'):
                    o.scale = (0.95 * (1 + 0.3 * max(0, -e)), 0.5, max(0.12, 1.15 * (1 - e) if e > 0 else 1.15 * (1 + 0.5 * -e)))
                    o.keyframe_insert('scale', frame=f)
                if o.name.startswith(b.name + '.lid'):
                    o.hide_render = e < -0.3; o.keyframe_insert('hide_render', frame=f)
