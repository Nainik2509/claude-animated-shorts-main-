"""Key-pose acting driver for lib.bean.Bean (new, 2026-11-20, finland-day-fine). Complements actions.Timeline when
a shot needs exact prop handling: you list timed pose targets (partial dicts, eased transitions with
optional overshoot), root keys (position + yaw; walking feet are phase-locked to the distance travelled),
mouth and eye keys. Idle breathing, head drift and blinks are layered on automatically. Pure function of t.

    a = Actor(bean, fps=30)
    a.root(0.0, (x, y), yaw)                      # yaw 0 faces -Y
    a.root(2.0, (x2, y2), yaw2)                   # walks between keys (eased)
    a.at(1.0, 0.4, hands={'R': (-0.2, -0.35, 0.5)}, head=(0.1, 0.3, 0))   # reach the pose over 0.4 s from t=1.0
    a.mouth(3.2, 'worried'); a.eyes(3.2, -1.0)    # eyes: 0 open, 1 closed, -1 wide
    a.bake(frames)                                # keys the bean
    a.hand_matrix(t, 'R')                         # world matrix for prop attachment (lib.paperwork.Attach)
Hands are torso-local, feet root-local (see lib.bean). Seated: a.at(t, d, off=(0,0,seat_h+0.1-STAND), feet=...)."""
import math
from mathutils import Vector, Matrix, Euler
from .actions import base, _gait, STAND

KEYS = ('hands', 'feet', 'head', 'torso', 'brow', 'off', 'hand_rot', 'swing')


def _ease(u, over=0.0):
    u = max(0.0, min(1.0, u)); s = u * u * u * (u * (6 * u - 15) + 10)
    if over: s += over * math.sin(math.pi * u) * u  # small overshoot then settle
    return s


def _lerp(a, b, w):
    if isinstance(a, dict): return {k: _lerp(a[k], b[k], w) for k in a}
    if isinstance(a, Vector): return a.lerp(b, w)
    if isinstance(a, (tuple, list)): return tuple(x + (y - x) * w for x, y in zip(a, b))
    return a + (b - a) * w


def _norm(k, v):
    if k in ('hands', 'feet'): return {s: Vector(x) for s, x in v.items()}
    if k == 'off': return Vector(v)
    if k == 'hand_rot': return {s: tuple(x) for s, x in v.items()}
    return v


class Actor:
    def __init__(self, bean, fps=30, ground_z=0.0, breathe=1.0, seed=0.0, knee=0.035, reach=0.88):
        self.b, self.fps, self.gz, self.breathe, self.seed = bean, fps, ground_z, breathe, seed
        self.knee, self.reach = knee, reach
        p = base()
        self.rest = dict(hands=p['hands'], feet=p['feet'], head=(0.0, 0.0, 0.0), torso=(0.0, 0.0, 0.0), brow=(0.0, 0.0),
                         off=Vector((0, 0, 0)), hand_rot={'L': (0, 0, 0), 'R': (0, 0, 0)}, swing=1.0)
        self.keys = []; self.roots = []; self.mouths = [(0.0, 'smile')]; self.eyek = [(0.0, 0.0)]; self.blinks = True
        self._full = None

    # ------------------------------------------------------------ authoring
    def at(self, t, dur=0.35, over=0.0, **kw):
        self.keys.append((t, max(1e-3, dur), over, {k: _norm(k, v) for k, v in kw.items()})); self._full = None; return self

    def root(self, t, xy, yaw, z=None):
        self.roots.append((t, Vector((xy[0], xy[1], self.gz if z is None else z)), yaw)); return self

    def mouth(self, t, kind): self.mouths.append((t, kind)); return self

    def eyes(self, t, v, dur=0.15): self.eyek.append((t, v, dur)); return self

    # ------------------------------------------------------------ evaluation
    def _fulls(self):
        if self._full is None:
            ks = sorted(self.keys, key=lambda k: k[0]); cur = dict(self.rest); out = []
            for t, d, ov, kw in ks:
                prev = dict(cur)
                for k, v in kw.items():
                    if k in ('hands', 'feet', 'hand_rot'):
                        nv = dict(cur[k]); nv.update(v); cur[k] = nv
                    else: cur[k] = v
                out.append((t, d, ov, prev, dict(cur)))
            self._full = out
        return self._full

    def _pose(self, t):
        fl = self._fulls(); p = dict(self.rest)
        for t0, d, ov, prev, cur in fl:
            if t < t0: break
            w = _ease((t - t0) / d, ov)
            p = {k: _lerp(prev[k], cur[k], w) if w < 1 else cur[k] for k in KEYS}
        return p

    def _root(self, t):
        R = sorted(self.roots, key=lambda r: r[0])
        if not R: return Vector((0, 0, self.gz)), 0.0, 0.0, 0.0
        dist = 0.0; speed = 0.0
        if t <= R[0][0]: return R[0][1].copy(), R[0][2], 0.0, 0.0
        for (t0, p0, y0), (t1, p1, y1) in zip(R, R[1:]):
            seg = (p1 - p0).length
            if t <= t1:
                u = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
                e = _ease(u); de = (_ease(min(1, u + 0.01)) - _ease(max(0, u - 0.01))) / 0.02 / max(1e-3, t1 - t0)
                dy = (y1 - y0 + math.pi) % (2 * math.pi) - math.pi
                return p0.lerp(p1, e), y0 + dy * e, dist + seg * e, seg * de
            dist += seg
        return R[-1][1].copy(), R[-1][2], dist, 0.0

    def state(self, t):
        p = self._pose(t); pos, yaw, dist, speed = self._root(t)
        oz = p['off'].z
        w = max(0.0, min(1.0, speed / 0.5))
        if w > 0:
            g = _gait(dist / 0.66, 0.66, 0.12, 0.16, 0.04, 0.03)
            p['feet'] = {s: p['feet'][s].lerp(g['feet'][s], w) for s in 'LR'}
            sw = w * p.get('swing', 1.0)
            p['hands'] = {s: p['hands'][s].lerp(g['hands'][s], sw) for s in 'LR'}
            p['off'] = p['off'] + g['off'] * w
            p['torso'] = tuple(a + b * w for a, b in zip(p['torso'], g['torso']))
        # standing feet (z near the stance) stay on the ground whatever the pose's root offset (sag, flinch)
        if oz:
            p['feet'] = {k: (v - Vector((0, 0, oz)) if v.z < -0.45 else v) for k, v in p['feet'].items()}
        # natural pose: soft knees (pelvis 3.5 cm lower than the straight-leg stance) and hands kept within
        # 88% of the arm's reach so elbows always bend (no ruler-straight arms)
        p['off'] = p['off'] + Vector((0, 0, -self.knee))
        reach = self.b.s['arm'] * self.reach
        hs = {}
        for k, v in p['hands'].items():
            sh = self.b.shoulder[k]; d = v - sh
            hs[k] = sh + d.normalized() * reach if d.length > reach else v
        p['hands'] = hs
        # idle layers: breathing, head drift
        s = self.seed
        br = 0.01 * self.breathe * math.sin(t * 2.3 + s)
        p['off'] = p['off'] + Vector((0, 0, br))
        p['hands'] = {k: v + Vector((0, 0, br * 0.8)) for k, v in p['hands'].items()}
        # keep the feet planted: undo the knee drop + breathing on the root-relative foot targets
        p['feet'] = {k: v + Vector((0, 0, self.knee - br)) for k, v in p['feet'].items()}
        h = p['head']
        p['head'] = (h[0] + 0.025 * math.sin(t * 1.1 + s), h[1] + 0.03 * math.sin(t * 0.7 + 2 * s), h[2] + 0.02 * math.sin(t * 0.9 + s))
        return p, pos, yaw

    def _mouth(self, t):
        m = 'smile'
        for t0, k in sorted(self.mouths, key=lambda x: x[0]):
            if t >= t0: m = k
        return m

    def _eye(self, t):
        ek = sorted(self.eyek, key=lambda x: x[0]); v = ek[0][1]
        for i, e in enumerate(ek[1:], 1):
            t0, v1 = e[0], e[1]; d = e[2] if len(e) > 2 else 0.15
            if t >= t0: v = ek[i - 1][1] + (v1 - ek[i - 1][1]) * _ease((t - t0) / d)
        if self.blinks and v < 0.5:
            ph = (t + self.seed * 1.3) % 3.4
            if ph < 0.12: v = max(v, math.sin(ph / 0.12 * math.pi))
        return v

    def root_matrix(self, t):
        p, pos, yaw = self.state(t)
        off = Matrix.Rotation(yaw, 3, 'Z') @ p['off']
        loc = Vector((pos.x + off.x, pos.y + off.y, pos.z + STAND + off.z))
        return Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z'), p

    def hand_matrix(self, t, side):
        R, p = self.root_matrix(t)
        T = Euler(p['torso']).to_matrix().to_4x4()
        return R @ T @ Matrix.Translation(p['hands'][side]) @ Euler(p['hand_rot'][side]).to_matrix().to_4x4()

    def bake(self, frames, t_of=None):
        b = self.b; mouth_now = None
        for f in frames:
            t = (f - 1) / self.fps if t_of is None else t_of(f)
            R, p = self.root_matrix(t)
            b.root.location = R.translation; b.root.rotation_euler = R.to_euler()
            b.root.keyframe_insert('location', frame=f); b.root.keyframe_insert('rotation_euler', frame=f)
            b.pose(f, hands=p['hands'], feet=p['feet'], head=p['head'], torso=p['torso'], brow=p['brow'],
                   hand_rot=p['hand_rot'], elbow_pole={'L': b.shoulder['L'] + Vector((0.6, 0.4, -0.5)),
                                                       'R': b.shoulder['R'] + Vector((-0.6, 0.4, -0.5))})
            m = self._mouth(t)
            if hasattr(b, '_mouths') and m in b._mouths and m != mouth_now:
                b.show_mouth(m, f); mouth_now = m
            e = self._eye(t)
            for o in b.head.children:
                if o.name.startswith(b.name + '.eye'):
                    o.scale = (0.95 * (1 + 0.3 * max(0, -e)), 0.5, max(0.12, 1.15 * (1 - e) if e > 0 else 1.15 * (1 + 0.5 * -e)))
                    o.keyframe_insert('scale', frame=f)
                if o.name.startswith(b.name + '.lid'):
                    o.hide_render = e < -0.3; o.keyframe_insert('hide_render', frame=f)
