"""Keyed acting for beans (added 2026-11-20, films/singapore-gum): explicit eased key tracks per shot SEGMENT
(root path + heading + hands/head/torso/brow/mouth/eyes), with an automatic phase-locked gait whenever the root
moves, breathing, blinks and chewing. Segments make hard cuts (teleports between sets) safe: nothing blends across
a segment boundary. Frame numbers are FILM frames (0-based, as in timing.json); Blender frame = film frame + 1.

    from lib import keyact as KA
    a = KA.Actor(bean)
    a.seg(0, 229, root=[(0, (-5, 1)), (60, (-2.3, 2.05))], heading=[(0, KA.face(1, .3)), (64, KA.face(0, 1))],
          hands={'R': [(0, (-.3, -.35, .35)), (70, KA.REST['R'])]}, head=[(90, (0, 0, .3))], mouth=[(0, 'smile'), (95, 'worried')])
    a.bake()

Hand targets are torso-local (bean faces local -Y; 'L' is local +X); a.world_to_local(f, world_xyz) converts a
world point for a given frame (root + heading, torso lean ignored). head/torso tuples are Euler (pitch, roll, yaw):
+pitch looks down, +yaw turns toward the bean's left.
"""
import math
from mathutils import Vector, Matrix
from .core import ease_in_out, lerp, smoothstep
from . import actions as A

REST = {'L': Vector((0.36, 0.02, 0.2)), 'R': Vector((-0.36, 0.02, 0.2))}
FEET = {'L': Vector((0.13, 0.0, -0.66)), 'R': Vector((-0.13, 0.0, -0.66))}


def face(dx, dy):
    """Heading (yaw) that makes a bean face world direction (dx, dy)."""
    return math.atan2(dx, -dy)


def track(keys, f, default=None):
    if not keys: return default
    if f <= keys[0][0]: return keys[0][1]
    for (t0, v0, *_), (t1, v1, *e) in zip(keys, keys[1:]):
        if f <= t1 and t1 > t0:
            u = (f - t0) / (t1 - t0)
            if isinstance(v0, str): return v0 if u < 1 else v1
            return lerp(v0, v1, (e[0] if e else ease_in_out)(u))
    return keys[-1][1]


def step(keys, f, default=None):
    out = default
    for k in keys or []:
        if f >= k[0]: out = k[1]
    return out


def V(x): return Vector(x)


class Seg:
    def __init__(self, f0, f1, **kw):
        self.f0, self.f1 = f0, f1; self.__dict__.update(kw)


class Actor:
    def __init__(self, bean, fps=30, seed=0, offstage=(0, 0, -200)):
        self.b = bean; self.fps = fps; self.segs = []; self.seed = seed or (hash(bean.name) % 97)
        self.offstage = Vector(offstage)

    def seg(self, f0, f1, root, heading, hands=None, head=None, torso=None, brow=None, mouth=None, eyes=None,
            hand_rot=None, feet=None, lift=None, chew=(), swing=1.0, ground=0.0, breathe=1.0, stride=0.62,
            hands_world=None, hw=None):
        """hands_world={'L': [(f, (x,y,z)), ...]} world-space hand targets, blended in with weight track
        hw={'L': [(f, 0..1), ...]} (resolved per frame through root, heading AND torso rotation)."""
        # unwrap headings so consecutive keys differ by < pi (no 360-degree spins across +-pi)
        uh = []
        for k in heading:
            v = k[1]
            if uh:
                while v - uh[-1][1] > math.pi: v -= 2 * math.pi
                while v - uh[-1][1] < -math.pi: v += 2 * math.pi
            uh.append((k[0], v, *k[2:]))
        heading = uh
        s = Seg(f0, f1, root=[(k[0], V((k[1][0], k[1][1], 0)), *k[2:]) for k in root], heading=heading, hands=hands or {},
                hands_world=hands_world or {}, hw=hw or {},
                head=head, torso=torso, brow=brow, mouth=mouth, eyes=eyes, hand_rot=hand_rot or {}, feet=feet or {},
                lift=lift, chew=chew, swing=swing, ground=ground, breathe=breathe, stride=stride)
        # cumulative travelled distance per frame (gait phase) + speed
        pos = [track(s.root, f) for f in range(f0 - 1, f1 + 2)]
        dist = [0.0]
        for a_, b_ in zip(pos, pos[1:]): dist.append(dist[-1] + (b_ - a_).length)
        s.dist = {f: dist[f - f0 + 1] for f in range(f0, f1 + 1)}
        s.speed = {f: (pos[f - f0 + 2] - pos[f - f0]).length / 2 * self.fps for f in range(f0, f1 + 1)}
        self.segs.append(s); return s

    def seg_at(self, f):
        for s in self.segs:
            if s.f0 <= f <= s.f1: return s
        return None

    def root_at(self, f):
        s = self.seg_at(f)
        if not s: return None, 0.0
        return track(s.root, f), track(s.heading, f)

    def world_to_local(self, f, p, s=None):
        s = s or self.seg_at(f)
        r = track(s.root, f); yaw = track(s.heading, f)
        lift = track(s.lift, f, 0.0) if s.lift else 0.0
        d = Vector(p) - Vector((r.x, r.y, s.ground + A.STAND + lift))
        return Matrix.Rotation(-yaw, 3, 'Z') @ d

    def local_to_world(self, f, p, s=None):
        s = s or self.seg_at(f)
        r = track(s.root, f); yaw = track(s.heading, f)
        lift = track(s.lift, f, 0.0) if s.lift else 0.0
        return Vector((r.x, r.y, s.ground + A.STAND + lift)) + Matrix.Rotation(yaw, 3, 'Z') @ Vector(p)

    def pose_at(self, f):
        s = self.seg_at(f); t = f / self.fps
        r = track(s.root, f); yaw = track(s.heading, f)
        sp = s.speed[f]; w = smoothstep(0.1, 0.55, sp) * (1.0 if s.swing is not None else 0)
        g = A._gait(s.dist[f] / s.stride, s.stride, 0.12, 0.16, 0.05, 0.03)
        br = 0.012 * math.sin(t * 2.4 + self.seed) * s.breathe
        hands = {}
        for k in ('L', 'R'):
            h = track(s.hands.get(k), f, REST[k])
            hands[k] = Vector(h) + (g['hands'][k] - REST[k]) * w * s.swing + Vector((0, 0, br))
        feet = {}
        for k in ('L', 'R'):
            base = track(s.feet.get(k), f, FEET[k]) if s.feet.get(k) else FEET[k]
            feet[k] = Vector(base).lerp(g['feet'][k], w) if not s.feet.get(k) else Vector(base)
        hd = track(s.head, f, (0, 0, 0)); to = track(s.torso, f, (0, 0, 0))
        idle_h = (0.025 * math.sin(t * 1.1 + self.seed), 0.015 * math.sin(t * 0.9), 0.04 * math.sin(t * 0.7 + self.seed))
        head = tuple(hd[i] + idle_h[i] + (g['head'][0] * w if i == 0 else 0) for i in range(3))
        torso = tuple(to[i] + (g['torso'][i] * w if i != 1 else 0) for i in range(3))
        off = Vector((0, 0, br + g['off'].z * w + (track(s.lift, f, 0.0) if s.lift else 0.0)))
        if s.hands_world:
            from mathutils import Euler
            rootp = Vector((r.x, r.y, s.ground + A.STAND)) + Matrix.Rotation(yaw, 3, 'Z') @ off
            inv = Euler(torso).to_matrix().inverted() @ Matrix.Rotation(-yaw, 3, 'Z')
            for k in ('L', 'R'):
                if not s.hands_world.get(k): continue
                wgt = track(s.hw.get(k), f, 1.0) if s.hw.get(k) else 1.0
                if wgt <= 0: continue
                loc = inv @ (Vector(track(s.hands_world[k], f)) - rootp)
                hands[k] = hands[k].lerp(loc, min(1.0, wgt))
        mouth = track(s.mouth, f, 'smile') if s.mouth else 'smile'
        for (c0, c1) in s.chew:
            if c0 <= f < c1: mouth = 'o' if ((f - c0) // 5) % 2 == 0 else 'flat'
        eyes = track(s.eyes, f, 0.0) if s.eyes else 0.0
        ph = (f + self.seed * 7) % 97  # blink every ~3.2 s
        if ph < 4 and eyes > -0.5: eyes = max(eyes, [0.6, 1.0, 1.0, 0.5][ph])
        hr = {k: track(s.hand_rot.get(k), f, (0, 0, 0)) for k in ('L', 'R')}
        return dict(root=r, yaw=yaw, off=off, hands=hands, feet=feet, head=head, torso=torso,
                    brow=track(s.brow, f, (0.0, 0.0)) if s.brow else (0.0, 0.0), mouth=mouth, eyes=eyes, hand_rot=hr,
                    ground=s.ground)

    def bake(self, frames):
        b = self.b; mouth_now = None
        for f in frames:
            bf = f + 1
            s = self.seg_at(f)
            if s is None:
                b.root.location = self.offstage; b.root.keyframe_insert('location', frame=bf); continue
            p = self.pose_at(f)
            off = Matrix.Rotation(p['yaw'], 3, 'Z') @ p['off']
            b.root.location = (p['root'].x + off.x, p['root'].y + off.y, p['ground'] + A.STAND + off.z)
            b.root.rotation_euler = (0, 0, p['yaw'])
            b.root.keyframe_insert('location', frame=bf); b.root.keyframe_insert('rotation_euler', frame=bf)
            b.pose(bf, hands=p['hands'], feet=p['feet'], head=p['head'], torso=p['torso'], brow=p['brow'],
                   hand_rot=p['hand_rot'], elbow_pole={'L': b.shoulder['L'] + Vector((0.6, 0.4, -0.5)),
                                                       'R': b.shoulder['R'] + Vector((-0.6, 0.4, -0.5))})
            if hasattr(b, '_mouths') and p['mouth'] in b._mouths and p['mouth'] != mouth_now:
                b.show_mouth(p['mouth'], bf); mouth_now = p['mouth']
            e = p['eyes']
            for o in b.head.children:
                if o.name.startswith(b.name + '.eye'):
                    o.scale = (0.95 * (1 + 0.3 * max(0, -e)), 0.5, max(0.12, 1.15 * (1 - e) if e > 0 else 1.15 * (1 + 0.5 * -e)))
                    o.keyframe_insert('scale', frame=bf)


def visibility(objs, shown, frames):
    """Key hide_render/hide_viewport on objs (and all their descendants) so they render only in film frames f
    where shown(f) is True. Keys only at changes (CONSTANT)."""
    allo = []
    def walk(o):
        allo.append(o)
        for c in o.children: walk(c)
    for o in objs: walk(o)
    prev = None
    for f in frames:
        v = bool(shown(f))
        if v != prev:
            for o in allo:
                o.hide_render = not v; o.keyframe_insert('hide_render', frame=f + 1)
            prev = v
    for o in allo:
        ad = o.animation_data
        if ad and ad.action:
            from .core import _fcurves
            for fc in _fcurves(ad.action):
                if fc.data_path == 'hide_render':
                    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
