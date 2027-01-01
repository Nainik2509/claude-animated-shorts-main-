"""Per-frame drivers for Swiss Guinea Pig: beans (tracks + world-space hand targets), pigs, props, camera.
Every value is a pure function of t (seconds), so frames bake in any order."""
import math
from mathutils import Vector, Matrix, Euler
from lib import core, actions as A

K = core.keys


def V(*a): return Vector(a if len(a) > 1 else a[0])


def track(keys_, t, default=0.0):
    return K(keys_, t) if keys_ else default


def window(t, t0, t1, ramp=0.3):
    """0..1 weight that ramps in at t0 and out at t1 (eased)."""
    if t <= t0 - ramp or t >= t1 + ramp: return 0.0
    if t < t0: return core.ease_in_out((t - (t0 - ramp)) / ramp)
    if t > t1: return core.ease_in_out(((t1 + ramp) - t) / ramp)
    return 1.0


class Human:
    """tracks: pos [(t,(x,y))], heading [(t,rad)], lean, crouch, sit (0..1), head [(t,(pitch,tilt,turn))],
    mood [(t,'smile')], brow [(t,(l,r))], hands {'L'/'R': [(t0, t1, fn(t)->world Vector)]}, seat_h."""
    def __init__(self, bean, **tr):
        self.b = bean; self.tr = tr
        self.dist = []  # cumulative walked distance table (1/60 s)
        p0 = None; d = 0.0
        for i in range(int(40 * 60) + 2):
            p = Vector(K(tr['pos'], i / 60.0)); d += (p - p0).length if p0 is not None else 0.0; p0 = p; self.dist.append(d)

    def walked(self, t):
        i = max(0.0, t * 60); a = int(i); f = i - a
        a = min(a, len(self.dist) - 2); return self.dist[a] * (1 - f) + self.dist[a + 1] * f

    def pose_at(self, t):
        tr = self.tr
        pos = Vector(K(tr['pos'], t)); hd = track(tr.get('heading'), t)
        speed = (self.walked(t + 0.05) - self.walked(t - 0.05)) / 0.1
        w = min(1.0, speed / 0.5)
        p = A.idle(track(tr.get('mood'), t, 'smile') if False else 'smile')(t, 0)
        if w > 0.01:
            g = A._gait(self.walked(t) / 0.66, 0.66, 0.12, 0.16, 0.04, 0.03)
            p = A.mix(p, g, w)
        sit = track(tr.get('sit'), t)
        if sit > 0.001:
            p = A.mix(p, A.sit(tr.get('seat_h', 0.5))(t, 0), sit)
            p['feet'] = {k: v + Vector((0, 0, 0.04 * sit)) for k, v in p['feet'].items()}  # shoes rest on the floor, not in it
        lean = track(tr.get('lean'), t); crouch = track(tr.get('crouch'), t)
        p['off'] = p['off'] + Vector((0, 0, -crouch))
        if crouch > 0:  # bend the knees: feet stay on the ground
            p['feet'] = {s: p['feet'][s] + Vector((0, -0.08 * crouch / 0.2, crouch)) for s in 'LR'}
        p['torso'] = (p['torso'][0] + lean, p['torso'][1], p['torso'][2])
        hh = track(tr.get('head'), t, (0, 0, 0))
        p['head'] = (p['head'][0] + hh[0], p['head'][1] + hh[1], p['head'][2] + hh[2])
        mood = 'smile'
        for kt, mv in tr.get('mood', []):
            if t >= kt: mood = mv
        p['mouth'] = mood
        br = track(tr.get('brow'), t, (0, 0)); p['brow'] = tuple(br)
        bl = max(0.0, 1 - abs(((t + len(self.b.name) * 0.37) % 3.7) - 0.1) / 0.07)
        p['eyes'] = max(bl, track(tr.get('eyes'), t))
        # root + world-space hands
        yaw = hd + p['yaw']
        off = Matrix.Rotation(yaw, 3, 'Z') @ p['off']
        root = Vector((pos.x + off.x, pos.y + off.y, A.STAND + off.z + 0.006))  # +6 mm: shoes never sink into the floor
        Rt = Euler(p['torso']).to_matrix(); Ry = Matrix.Rotation(yaw, 3, 'Z')
        inv = (Ry @ Rt).inverted()
        hands = dict(p['hands'])
        for s, segs in tr.get('hands', {}).items():
            for (t0, t1, fn) in segs:
                ww = window(t, t0, t1, 0.3)
                if ww > 0:
                    loc = inv @ (Vector(fn(t)) - root)
                    hands[s] = hands[s].lerp(loc, ww)
        p['hands'] = hands
        return p, root, yaw

    def key(self, f, t):
        b = self.b; p, root, yaw = self.pose_at(t)
        b.root.location = root; b.root.rotation_euler = (0, 0, yaw)
        b.root.keyframe_insert('location', frame=f); b.root.keyframe_insert('rotation_euler', frame=f)
        b.pose(f, hands=p['hands'], feet=p['feet'], head=p['head'], torso=p['torso'], brow=p['brow'], hand_rot=p['hand_rot'],
               elbow_pole={'L': b.shoulder['L'] + Vector((0.75, 0.2, -0.2)), 'R': b.shoulder['R'] + Vector((-0.75, 0.2, -0.2))})
        if p['mouth'] in getattr(b, '_mouths', {}):
            b.show_mouth(p['mouth'], f)
        e = p['eyes']
        for o in b.head.children:
            if o.name.startswith(b.name + '.eye'):
                o.scale = (0.95, 0.5, max(0.12, 1.15 * (1 - e))); o.keyframe_insert('scale', frame=f)

    def world_hand(self, t, side):
        """Current world position of a hand (for props held in it)."""
        p, root, yaw = self.pose_at(t)
        return root + Matrix.Rotation(yaw, 3, 'Z') @ (Euler(p['torso']).to_matrix() @ p['hands'][side])


def pig_state(t, pos_keys, heading_keys=None, flags=None, z=0.792):
    """pos_keys [(t,(x,y))]; heading keys optional (else faces travel); flags {name: [(t, v)]}."""
    p = Vector(K(pos_keys, t)); p2 = Vector(K(pos_keys, t + 0.12))
    sp = (p2 - p).length / 0.12
    if heading_keys:
        hd = K(heading_keys, t)
    else:
        d = p2 - p
        hd = math.atan2(d.x, -d.y) if d.length > 1e-4 else 0.0
    st = dict(pos=(p.x, p.y, z), heading=hd, walk=min(1.0, sp / 0.25))
    for k, kk in (flags or {}).items(): st[k] = K(kk, t)
    return st


def vis(obj, f, on):
    for o in [obj] + list(obj.children_recursive):
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
        o.hide_viewport = not on; o.keyframe_insert('hide_viewport', frame=f)
