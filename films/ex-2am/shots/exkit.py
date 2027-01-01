"""ex-2am helpers: original phone UI (no real app), in-world signs, pose keying, walking, visibility keys.
Everything is keyed per frame from Python (deterministic). Film frames are 0-based (timing.json);
Blender frame = film frame + 1, t = film_frame / 30."""
import bpy, math
from mathutils import Vector, Matrix, Euler
from lib import core, materials as M, props as P, bean as B, actions as A

FPS = 30
FONT = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
FONT2 = '/System/Library/Fonts/Supplemental/Futura.ttc'
DIN = '/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'


def K(t, track, ease=None):
    """eased keys [(t, v), ...] (scalars or tuples)."""
    if ease:
        track = [(a, b, ease) for a, b, *_ in track]
    v = core.keys(track, t)
    return tuple(v) if isinstance(v, Vector) else v


def sm(a, b, t):
    return core.smoothstep(a, b, t)


def W(frame):
    """film frame -> seconds"""
    return frame / FPS


# ------------------------------------------------------------------ visibility

def all_children(o):
    out = [o]
    for c in o.children: out += all_children(c)
    return out


class Vis:
    """keys hide_render/hide_viewport only when the state changes (call set(obj, frame, visible) in frame order)."""
    def __init__(self):
        self.state = {}

    def set(self, o, f, vis):
        for ob in all_children(o):
            if self.state.get(ob.name) == vis: continue
            ob.hide_render = not vis; ob.hide_viewport = not vis
            ob.keyframe_insert('hide_render', frame=f); ob.keyframe_insert('hide_viewport', frame=f)
            self.state[ob.name] = vis


VIS = Vis()

# ------------------------------------------------------------------ text / signs

def text(name, body, size, color, loc, rot=(math.radians(90), 0, 0), parent=None, coll=None, strength=0.0,
         font=FONT, align='CENTER', extrude=0.002, rough=0.5):
    mat = M.emissive(name + '.m', color, strength, base=color) if strength else M.principled(name + '.m', color, rough=rough)
    return P.text(name, body, size, mat, loc, rot, parent, coll, extrude=extrude, font=font, align=align)


def sign(name, body, size, loc, rot_z=0.0, board='#1b2440', ink='#ffffff', glow=2.5, coll=None, pad=(0.22, 0.16),
         font=FONT, border=None, parent=None, depth=0.05):
    """Polished board sign: bevelled board, contrasting rim, glowing letters (front faces -Y before rot_z)."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot_z)
    if parent: g.parent = parent
    t = text(name + '.t', body, size, ink, (0, -depth / 2 - 0.004, 0), parent=g, coll=coll, strength=glow, font=font, extrude=0.004)
    bpy.context.view_layer.update()
    d = t.dimensions; w, h = d.x + pad[0] * 2 * size * 2, d.y + pad[1] * 2 * size * 2
    P.box(name + '.b', (w, depth, h), (0, 0, 0), M.principled(name + '.bm', board, rough=0.35, coat=0.4), g, coll, bevel=min(0.03, h * 0.12))
    if border:
        P.box(name + '.r', (w + 0.04, depth * 0.6, h + 0.04), (0, 0.01, 0), M.principled(name + '.rm', border, rough=0.3, metal=0.3), g, coll, bevel=0.02)
    g['size'] = (w, h)
    return g


def ring(name, r, thick, color, loc, parent, coll, strength=3.0, rot=(math.radians(90), 0, 0), seg=40, mat=None):
    pts = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), 0) for i in range(seg)]
    o = P.tube(name, pts, thick, mat or M.emissive(name + '.m', color, strength, base=color), parent, coll, cyclic=True)
    o.location = loc; o.rotation_euler = rot
    return o


def disc(name, r, color, loc, parent, coll, strength=2.0, depth=0.002, seg=32):
    o = P.cylinder(name, r, depth, loc, M.emissive(name + '.m', color, strength, base=color), parent, coll, seg=seg,
                   rot=(math.radians(90), 0, 0))
    return o

# ------------------------------------------------------------------ phone (original UI, no real app/logo)

PW, PH, PT = 0.13, 0.26, 0.018


class Phone:
    """Phone centred at its group origin, screen facing local -Y. screens: dict name -> group Empty.
    show(name, f) switches screens (keyed). Original UI only: chat (EX (DON'T) + draft + SEND), stories
    (rings + MUTE), muted, contact (DELETE), deleted, story (friend watching EX story), share, off, charging."""

    def __init__(self, name, coll, case='#22252e', scale=1.0, drafts=('hey', 'hey u', 'hey u up?'), light=True):
        self.name = name; self.coll = coll
        g = bpy.data.objects.new(name, None); core.link(g, coll); g.scale = (scale, scale, scale); self.g = g
        P.box(name + '.body', (PW, PT, PH), (0, 0, 0), M.principled(name + '.case', case, rough=0.3, coat=0.8), g, coll, bevel=0.012)
        P.box(name + '.bezel', (PW - 0.008, 0.002, PH - 0.008), (0, -PT / 2, 0), M.principled(name + '.bz', '#08090c', rough=0.1, coat=1), g, coll, bevel=0.006)
        self.base = M.emissive(name + '.scr', '#141c34', 1.2, base='#141c34')
        P.box(name + '.screen', (PW - 0.016, 0.002, PH - 0.02), (0, -PT / 2 - 0.0012, 0), self.base, g, coll, bevel=0.004)
        P.box(name + '.cam', (0.02, 0.006, 0.02), (0.035, PT / 2 + 0.002, 0.1), M.principled(name + '.cm', '#111111', rough=0.2), g, coll, bevel=0.004)
        self.y = -PT / 2 - 0.0035
        self.screens = {}
        self.drafts = []
        self._build(drafts)
        self.cur = None
        if light:
            l = bpy.data.lights.new(name + '.glow', 'AREA'); l.size = 0.2; l.energy = 6.0; l.color = (0.55, 0.72, 1.0); l.use_shadow = False
            lo = bpy.data.objects.new(name + '.glow', l); core.link(lo, coll); lo.parent = g
            lo.location = (0, -0.03, 0); lo.rotation_euler = (math.radians(-90), 0, 0)
            self.light = lo
        else:
            self.light = None

    def grp(self, key):
        o = bpy.data.objects.new(f'{self.name}.{key}', None); core.link(o, self.coll); o.parent = self.g
        self.screens[key] = o; return o

    def T(self, key, body, size, x, z, color='#ffffff', strength=2.5, align='CENTER', parent=None):
        return text(f'{self.name}.{key}', body, size, color, (x, self.y - 0.001, z), parent=parent, coll=self.coll,
                    strength=strength, align=align, extrude=0.0006)

    def Bx(self, key, w, h, x, z, color, strength=1.6, parent=None, bevel=0.004):
        return P.box(f'{self.name}.{key}', (w, 0.0012, h), (x, self.y, z), M.emissive(f'{self.name}.{key}.m', color, strength, base=color),
                     parent, self.coll, bevel=bevel)

    def D(self, key, r, x, z, color, strength=2.0, parent=None):
        return disc(f'{self.name}.{key}', r, color, (x, self.y, z), parent, self.coll, strength)

    def _avatar(self, key, x, z, r, parent, bg='#ff7aa2'):
        self.D(key + 'bg', r, x, z, bg, 1.6, parent)
        o = disc(f'{self.name}.{key}hd', r * 0.55, '#f4f2ee', (x, self.y - 0.0008, z + r * 0.15), parent, self.coll, 2.2)
        disc(f'{self.name}.{key}bd', r * 0.7, '#3b3f8f', (x, self.y - 0.0006, z - r * 0.75), parent, self.coll, 1.6).scale = (1, 0.5, 1)

    def _keyboard(self, g):
        for row, n in enumerate((10, 9, 7)):
            for i in range(n):
                x = (i - (n - 1) / 2) * 0.0105; z = -0.072 - row * 0.014
                self.Bx(f'k{row}_{i}', 0.0085, 0.011, x, z, '#2e3656', 1.3, g, bevel=0.0015)
        self.Bx('kspace', 0.05, 0.01, 0, -0.114, '#2e3656', 1.3, g, bevel=0.0015)

    def _build(self, drafts):
        # chat
        g = self.grp('chat')
        self.Bx('hdr', PW - 0.018, 0.034, 0, 0.1, '#232c4e', 1.4, g)
        self._avatar('av', -0.04, 0.1, 0.012, g)
        self.T('name', "EX (DON'T)", 0.0135, 0.012, 0.1, parent=g)
        self.Bx('old', 0.07, 0.022, -0.017, 0.055, '#3a4262', 1.4, g)
        self.T('oldt', 'ok. bye.', 0.011, -0.017, 0.055, '#dfe6ff', 2.2, parent=g)
        self.T('ago', '3 MONTHS AGO', 0.006, 0, 0.078, '#8f9bc4', 2.0, parent=g)
        self.T('dl', 'DRAFT', 0.0075, -0.034, -0.012, '#ffb02e', 3.0, parent=g)
        self.Bx('inp', 0.078, 0.026, -0.014, -0.035, '#f4f2ee', 2.0, g, bevel=0.006)
        for i, d in enumerate(drafts):
            o = self.T(f'dr{i}', d, 0.0125, -0.05, -0.035, '#151a2c', 0.6, align='LEFT', parent=g)
            self.drafts.append(o)
        self.send = self.Bx('send', 0.03, 0.022, 0.044, -0.035, '#ffb02e', 3.0, g, bevel=0.007)
        self.T('sendt', 'SEND', 0.0072, 0.044, -0.035, '#1a1206', 0.3, parent=g)
        self._keyboard(g)
        # stories
        g = self.grp('stories')
        self.T('st', 'STORIES', 0.012, 0, 0.1, parent=g)
        for i, x in enumerate((-0.04, 0.0, 0.04)):
            ring(f'{self.name}.sr{i}', 0.012, 0.0015, '#7a86b8', (x, self.y, 0.072), g, self.coll, 2.0)
            self.D(f'sd{i}', 0.009, x, 0.072, ['#7bd389', '#ffd23f', '#3fa7d6'][i], 1.6, g)
        self.exring = ring(f'{self.name}.exr', 0.034, 0.004, '#ff4f8b', (0, self.y, 0.012), g, self.coll, 5.0)
        self._avatar('sav', 0, 0.012, 0.028, g)
        self.T('sex', 'EX', 0.014, 0, -0.035, '#ffffff', 3.0, parent=g)
        self.T('snew', 'NEW STORY', 0.0065, 0, -0.05, '#ff9cc0', 3.0, parent=g)
        self.Bx('mute', 0.08, 0.024, 0, -0.085, '#e8343a', 2.6, g, bevel=0.008)
        self.T('mutet', 'MUTE STORY', 0.0085, 0, -0.085, '#ffffff', 3.0, parent=g)
        # muted
        g = self.grp('muted')
        ring(f'{self.name}.mr', 0.034, 0.004, '#5a607a', (0, self.y, 0.03), g, self.coll, 1.4)
        self._avatar('mav', 0, 0.03, 0.028, g, bg='#5a607a')
        self.Bx('mb', 0.1, 0.034, 0, -0.045, '#2fb36b', 2.4, g, bevel=0.01)
        self.T('mt', 'MUTED', 0.016, 0, -0.045, '#ffffff', 3.2, parent=g)
        self.T('mt2', 'EX STORY', 0.0085, 0, -0.075, '#cfe8da', 2.4, parent=g)
        # contact -> delete
        g = self.grp('contact')
        self._avatar('cav', 0, 0.06, 0.03, g)
        self.T('cn', "EX (DON'T)", 0.0135, 0, 0.012, parent=g)
        self.T('cnum', '+  ••• ••• ••••', 0.008, 0, -0.008, '#8f9bc4', 2.0, parent=g)
        self.Bx('del', 0.09, 0.03, 0, -0.065, '#e8343a', 2.8, g, bevel=0.01)
        self.T('delt', 'DELETE', 0.013, 0, -0.065, '#ffffff', 3.2, parent=g)
        g = self.grp('deleted')
        self.Bx('dbg', 0.1, 0.11, 0, 0.0, '#3a1822', 1.4, g, bevel=0.012)
        self.T('dx', 'X', 0.05, 0, 0.022, '#ff4f5a', 4.0, parent=g)
        self.T('dt', 'DELETED', 0.0155, 0, -0.03, '#ffffff', 3.2, parent=g)
        # story (someone watching the EX story)
        g = self.grp('story')
        self.Bx('sbg', PW - 0.02, PH - 0.03, 0, 0, '#c2508a', 1.6, g, bevel=0.006)
        for i in range(3):
            self.Bx(f'pb{i}', 0.03, 0.0025, -0.036 + i * 0.036, 0.112, '#ffffff' if i == 0 else '#e8a0c4', 2.6, g, bevel=0.0)
        self._avatar('stav', -0.035, 0.093, 0.009, g)
        self.T('stn', 'EX', 0.009, -0.016, 0.093, parent=g)
        disc(f'{self.name}.sun', 0.03, '#ffd23f', (0.0, self.y, 0.035), g, self.coll, 2.4)
        o = disc(f'{self.name}.sbean', 0.022, '#f4f2ee', (0.0, self.y - 0.0008, 0.0), g, self.coll, 2.4)
        disc(f'{self.name}.sbody', 0.03, '#3fa7d6', (0.0, self.y - 0.0006, -0.05), g, self.coll, 2.0).scale = (1, 0.7, 1)
        self.T('stc', 'new me :)', 0.011, 0, -0.088, '#ffffff', 3.0, parent=g)
        # share
        g = self.grp('share')
        self.T('sh1', 'SEND THIS TO', 0.009, 0, 0.07, '#cfd6f2', 2.4, parent=g)
        self._avatar('shav', 0, 0.025, 0.024, g, bg='#7bd389')
        self.T('sh2', 'ROOMMATE', 0.011, 0, -0.012, parent=g)
        self.Bx('shb', 0.09, 0.03, 0, -0.06, '#2f8fff', 2.8, g, bevel=0.01)
        self.T('sht', 'SHARE', 0.013, 0, -0.06, '#ffffff', 3.2, parent=g)
        # charging
        g = self.grp('charging')
        self.T('chg', 'CHARGING', 0.012, 0, -0.02, '#7bd389', 3.0, parent=g)
        self.T('chg2', '2:00', 0.03, 0, 0.04, '#ffffff', 2.6, parent=g)
        g = self.grp('off')

    def show(self, key, f, draft=None):
        """key screen visible from Blender frame f (call in frame order). draft = index of the draft text."""
        for k, o in self.screens.items():
            VIS.set(o, f, k == key)
        if key == 'chat':
            for i, d in enumerate(self.drafts):
                VIS.set(d, f, i == (draft if draft is not None else len(self.drafts) - 1))
        on = key != 'off'
        e = self.base.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        if self.cur is None or (self.cur == 'off') != (not on):
            e.default_value = 1.2 if on else 0.0; e.keyframe_insert('default_value', frame=f)
            if self.light:
                self.light.data.energy = 6.0 if on else 0.0; self.light.data.keyframe_insert('energy', frame=f)
        self.cur = key

# ------------------------------------------------------------------ pose keying

class Actor:
    """Direct per-frame keying of a cast() bean: root (loc, yaw, tilt), limbs (IK), head/torso, brows, mouth, eyes."""
    def __init__(self, b):
        self.b = b; self.mouth = None

    def key(self, f, loc, yaw=0.0, hands=None, feet=None, head=(0, 0, 0), torso=(0, 0, 0), brow=(0, 0), mouth='smile',
            eyes=0.0, hand_rot=None, tilt=0.0, poles=None):
        b = self.b
        b.root.location = loc; b.root.rotation_euler = (tilt, 0, yaw)
        b.root.keyframe_insert('location', frame=f); b.root.keyframe_insert('rotation_euler', frame=f)
        hands = hands or {'L': Vector((0.33, -0.08, 0.26)), 'R': Vector((-0.33, -0.08, 0.26))}
        feet = feet or {'L': Vector((0.13, 0.0, -0.66)), 'R': Vector((-0.13, 0.0, -0.66))}
        hands = {k: Vector(v) for k, v in hands.items()}; feet = {k: Vector(v) for k, v in feet.items()}
        b.pose(f, hands=hands, feet=feet, head=head, torso=torso, brow=brow,
               hand_rot=hand_rot or {'L': (0, 0, 0), 'R': (0, 0, 0)},
               elbow_pole=poles or {'L': b.shoulder['L'] + Vector((0.6, 0.4, -0.5)), 'R': b.shoulder['R'] + Vector((-0.6, 0.4, -0.5))})
        if mouth != self.mouth and mouth in b._mouths:
            b.show_mouth(mouth, f); self.mouth = mouth
        e = eyes
        for o in b.head.children:
            if o.name.startswith(b.name + '.eye'):
                o.scale = (0.95 * (1 + 0.3 * max(0, -e)), 0.5, max(0.12, 1.15 * (1 - e) if e > 0 else 1.15 * (1 + 0.5 * -e)))
                o.keyframe_insert('scale', frame=f)
            if o.name.startswith(b.name + '.lid'):
                o.hide_render = e < -0.3; o.keyframe_insert('hide_render', frame=f)

    def hand_world(self, loc, yaw, torso, hand, tilt=0.0):
        R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X') @ Euler(torso).to_matrix()
        return Vector(loc) + R @ Vector(hand)


def blink(t, period=3.7, phase=0.0):
    u = (t + phase) % period
    return max(0.0, 1 - abs(u - 0.08) / 0.08)


def gait(dist, stride=0.66, run=False):
    """A._gait wrapper: dist (m) along the path -> pose with feet/hands/bob."""
    p = A._gait(dist / stride, stride, 0.2 if run else 0.12, 0.16, 0.18 if run else 0.05, 0.07 if run else 0.03, run)
    # relaxed arms: elbows slightly bent, hands a touch forward/inward instead of ruler-straight
    p['hands'] = {k: Vector((v.x * 0.88, v.y - 0.08, v.z + 0.07)) for k, v in p['hands'].items()}
    return p


def path_at(pts, dist):
    pts = [Vector((p[0], p[1], 0)) for p in pts]
    for a, b in zip(pts, pts[1:]):
        l = (b - a).length
        if dist <= l: return a.lerp(b, dist / l if l else 0), math.atan2((b - a).x, -(b - a).y)
        dist -= l
    a, b = pts[-2], pts[-1]
    return b, math.atan2((b - a).x, -(b - a).y)


def path_len(pts):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))


def ease_dist(t, t0, t1, total):
    u = max(0.0, min(1.0, (t - t0) / (t1 - t0)))
    # accelerate, cruise, decelerate
    return total * (u * u * (3 - 2 * u) * 0.5 + u * 0.5) if u < 1 else total


def lerpv(a, b, w):
    return Vector(a).lerp(Vector(b), max(0.0, min(1.0, w)))


def angle_lerp(a, b, w):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * max(0.0, min(1.0, w))
