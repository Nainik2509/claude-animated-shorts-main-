"""Japan: Rent a Family - shared film code (Blender kit based).

Every location script (home.py, wedding.py, office.py, school.py) imports this. Times are GLOBAL film seconds
(t = film_frame / 30 = (blender_frame - 1) / 30), so every value is a pure function of the frame and any frame
range can be rendered in any order (renderq contract: -- --preset P --anim --start A --end B --out DIR).
"""
import sys, os, math, json, argparse, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(FILM, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender'))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from lib import core, materials as M, library as LIB, camera as C, props as P, cast as CA, actions as A, bean as B, ink as INK

LIB.EXTRA_DIRS.append(os.path.join(REPO, 'films', '_blender-pilot', 'downloads'))
FPS = 30
TOTAL = 1322
TIM = json.load(open(os.path.join(FILM, 'timing.json')))
WORDS = [w for s in TIM['shots'] for w in s['words']]
ARIAL_BLACK = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
FUTURA = '/System/Library/Fonts/Supplemental/Futura.ttc'
HIRAGINO = '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'
T0 = time.time()


def W(text, n=0, end=False):
    """Global seconds of the n-th occurrence of a word (punctuation-insensitive)."""
    k = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum() or ch == "'")
    c = 0
    for w in WORDS:
        if k(w['text']) == k(text):
            if c == n: return w['end'] if end else w['start']
            c += 1
    raise KeyError(text)


def F(frame):  # film frame -> seconds
    return frame / FPS


# ------------------------------------------------------------------ args / render
def args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--preset', default='preview'); ap.add_argument('--anim', action='store_true')
    ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=1)
    ap.add_argument('--out', default=os.path.join(FILM, 'review', 'stills'))
    ap.add_argument('--stills', default='', help='FILM frames (0-based), comma separated')
    ap.add_argument('--tag', default='v1'); ap.add_argument('--save', default='')
    ap.add_argument('--width', type=int, default=0); ap.add_argument('--brand', default='')
    ap.add_argument('--overlap', default='', help='write the penetration report to this path (no render)')
    a = ap.parse_args(argv)
    if a.stills:
        a.frames = [int(x) + 1 for x in a.stills.split(',') if x.strip()]
    else:
        a.frames = list(range(a.start, a.end + 1))
    return a


def setup(a, saturation=1.08, fog=None, bloom=0.3, vignette=0.22):
    core.reset_scene()
    if a.preset == 'cel':   # FAST CEL FINAL: 1080x1920, few samples, no raytracing/motion blur, cheap shadows
        p = core.preset('final', FPS, TOTAL + 1, width=a.width or None)
        sc = bpy.context.scene; e = sc.eevee
        e.taa_render_samples = 6; e.use_raytracing = False; sc.render.use_motion_blur = False
        e.shadow_resolution_scale = 0.5; e.shadow_ray_count = 1; e.shadow_step_count = 2
        sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 15
    else:
        p = core.preset(a.preset, FPS, TOTAL + 1, width=a.width or None)
    core.compositor(bloom=bloom, bloom_size=0.6, threshold=1.1, vignette=vignette, saturation=saturation, mist_fog=fog)
    return p


def render(a, cam):
    s = bpy.context.scene; s.camera = cam
    print(f'[build] {time.time() - T0:.1f}s')
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save); return
    if a.brand == 'only': return
    if a.overlap:
        from lib import qa_overlap as QO
        rep = QO.check({ac.b.name: ac.b for ac in ACTORS}, frames=a.frames, contacts=CONTACTS, tol=0.01,
                       skip=lambda o: o.name.startswith(('SC.petal', 'WD.flute')))
        QO.write(rep, a.overlap, os.path.basename(sys.argv[sys.argv.index('-P') + 1]) if '-P' in sys.argv else ''); return
    os.makedirs(a.out, exist_ok=True)
    for f in a.frames:
        s.frame_set(f)
        if a.anim: s.render.filepath = os.path.join(a.out, f'f_{f:04d}.png')
        else: s.render.filepath = os.path.join(a.out, f'{a.tag}_{f - 1:04d}.png')
        bpy.ops.render.render(write_still=True)
    print(f'[done] {time.time() - T0:.1f}s for {len(a.frames)} frames')


# ------------------------------------------------------------------ materials (cached by name)
def mat(name, color, rough=0.5, **kw):
    m = bpy.data.materials.get(name)
    return m if m else M.principled(name, color, rough=rough, **kw)


def cloth(name, color, rough=0.85, **kw):
    m = bpy.data.materials.get(name)
    return m if m else M.cloth(name, color, rough=rough, **kw)


def emis(name, color, strength, base=None):
    m = bpy.data.materials.get(name)
    return m if m else M.emissive(name, color, strength, base=base or color)


def label(name, body, size, color, loc, rot=(math.radians(90), 0, 0), parent=None, coll=None, font=ARIAL_BLACK,
          extrude=0.003, emit=0.0):
    m = emis(name + '.m', color, emit) if emit else mat('Lbl' + color, color, rough=0.5)
    return P.text(name, body, size, m, loc, rot, parent, coll, extrude=extrude, font=font)


# ------------------------------------------------------------------ cast
SKIN_SHADE = '#b4bde2'


def hero(coll=None, tag='DAD', side=1):
    """Dad actor: teal STICKY TALES tee, open oatmeal cardigan, dark side-part crop, DAD role tag."""
    b = CA.cast('Dad', 'casual', hair='crop', hair_color='#2a1c14', coll=coll,
                overrides=dict(tee='#1f9e94', outer='#e6d6b8', outer_print=None, brand_text='STICKY\nTALES',
                               brand_color='#fff4dc', pants='#3a3f55', shoe='#3a2a20'))
    b.tag = role_tag(b, tag, '#e8503a', side=side) if tag else None
    return b


def role_tag(b, text, color, coll=None, back=None, side=1):
    """Clip-on role badge on the lower left of the outer layer, faces the bean's front (-Y)."""
    coll = coll or b.coll
    g = bpy.data.objects.new(b.name + '.tag', None); core.link(g, coll); g.parent = b.torso
    g.location = (0.165 * side, -0.192, 0.27); g.rotation_euler = (0.12, 0, 0.6 * side)
    w = 0.2 if len(text) <= 4 else 0.27
    P.box(b.name + '.tagcard', (w, 0.012, 0.125), (0, 0, 0), mat('TagCard', '#fbf7ee', rough=0.4), g, coll, bevel=0.01)
    P.box(b.name + '.tagband', (w, 0.014, 0.03), (0, -0.001, 0.05), mat('TagBand' + color, color, rough=0.45), g, coll)
    t = label(b.name + '.tagtxt', text, 0.075 if len(text) <= 4 else 0.058, '#1d1a22', (0, -0.008, -0.012), parent=g, coll=coll)
    if back:
        label(b.name + '.tagback', back, 0.05, '#1d1a22', (0, 0.008, -0.01), rot=(math.radians(90), 0, math.pi), parent=g, coll=coll)
    g['text'] = t.name
    return g


def loose_tag(name, front, back, color, coll):
    """A tag object that can lie on a table (front faces +Z when rot=(0,0,0) -> we lay it with text up)."""
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.card', (0.2, 0.125, 0.012), (0, 0, 0), mat('TagCard', '#fbf7ee', rough=0.4), g, coll, bevel=0.01)
    P.box(name + '.band', (0.2, 0.03, 0.014), (0, 0.05, 0.001), mat('TagBand' + color, color, rough=0.45), g, coll)
    label(name + '.txt', front, 0.058, '#1d1a22', (0, -0.012, 0.008), rot=(0, 0, 0), parent=g, coll=coll)
    return g


def person(name, tee, outer, hair, hair_color, coll=None, glasses=False, tie=None, pants='#3a4256', shoe='#2a2228',
           hat=None, brand=None):
    b = CA.cast(name, 'casual', hair=hair, hair_color=hair_color, coll=coll, hat=hat,
                overrides=dict(tee=tee, outer=outer, outer_print=None, brand_text=brand, pants=pants, shoe=shoe))
    if glasses: CA.add_glasses(b)
    if tie: CA.add_tie(b, tie)
    return b


# ------------------------------------------------------------------ hand props
def satchel(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    lea = mat('Satchel', '#7a4a2a', rough=0.45, coat=0.25); dk = mat('SatchelDk', '#4a2c18', rough=0.5)
    o = P.box(name + '.body', (0.36, 0.11, 0.26), (0, 0, -0.2), lea, g, coll, bevel=0.03); B.outline(o, 0.008)
    P.box(name + '.flap', (0.37, 0.118, 0.12), (0, -0.003, -0.11), dk, g, coll, bevel=0.02)
    P.box(name + '.buckle', (0.05, 0.13, 0.04), (0, -0.004, -0.15), mat('Brass', '#d8a84a', rough=0.25, metal=1.0), g, coll)
    P.tube(name + '.handle', [(-0.08, 0, -0.07), (-0.05, 0, 0.0), (0.05, 0, 0.0), (0.08, 0, -0.07)], 0.012, dk, g, coll)
    return g


def envelope(name, text, coll, color='#fbf3e2', size=(0.26, 0.17)):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.e', (size[0], 0.008, size[1]), (0, 0, 0), mat('Env' + color, color, rough=0.6), g, coll, bevel=0.004)
    P.box(name + '.seal', (0.04, 0.012, 0.04), (0, -0.002, 0.03), mat('Seal', '#d23c3c', rough=0.4), g, coll)
    if text:
        label(name + '.t', text, 0.026 if size[0] < 0.3 else 0.055, '#7a2a2a', (0, -0.007, -0.03), parent=g, coll=coll)
    return g


def cup(name, coll, color='#f2ece0', saucer=True):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    c = CA._sph(name + '.c', 0.05, g, coll, loc=(0, 0, 0.05), scale=(1, 1, 1.15), mat=mat('Cup' + color, color, rough=0.3, coat=0.5),
                cut_z=-0.03)
    B.outline(c, 0.005)
    P.cylinder(name + '.tea', 0.045, 0.004, (0, 0, 0.088), mat('Tea', '#7a8a2a', rough=0.1), g, coll)
    if saucer:
        P.cylinder(name + '.s', 0.085, 0.012, (0, 0, 0.006), mat('Saucer', '#e8e2d6', rough=0.3, coat=0.4), g, coll)
    return g


def phone(name, coll, screens):
    """Phone with several screen layers (list of (key, builder)) toggled by hide_render."""
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    P.box(name + '.b', (0.1, 0.014, 0.19), (0, 0, 0.06), mat('PhoneBody', '#1c1c22', rough=0.25, coat=1.0), g, coll, bevel=0.012)
    return g


def lunchbox(name, coll):
    g = bpy.data.objects.new(name, None); core.link(g, coll)
    o = P.box(name + '.b', (0.3, 0.2, 0.1), (0, 0, 0.05), mat('Bento', '#d84a3a', rough=0.3, coat=0.6), g, coll, bevel=0.02)
    B.outline(o, 0.006)
    P.box(name + '.lid', (0.31, 0.21, 0.03), (0, 0, 0.11), mat('BentoLid', '#2a2228', rough=0.3, coat=0.6), g, coll, bevel=0.01)
    P.box(name + '.band', (0.05, 0.215, 0.135), (0, 0, 0.07), cloth('Furoshiki', '#f2c14e'), g, coll)
    return g


def randoseru(b, color='#c8343a'):
    """Japanese school backpack on the back of a (child) bean."""
    g = bpy.data.objects.new(b.name + '.rand', None); core.link(g, b.coll); g.parent = b.torso
    g.location = (0, 0.24, 0.42)
    o = P.box(b.name + '.rb', (0.36, 0.18, 0.42), (0, 0.06, 0), mat('Rand' + color, color, rough=0.25, coat=0.8), g, b.coll, bevel=0.06)
    B.outline(o, 0.01)
    P.box(b.name + '.rf', (0.37, 0.05, 0.3), (0, 0.15, 0.04), mat('RandF' + color, color, rough=0.25, coat=0.8), g, b.coll, bevel=0.03)
    P.box(b.name + '.rc', (0.06, 0.06, 0.05), (0, 0.17, -0.1), mat('Brass', '#d8a84a', rough=0.25, metal=1.0), g, b.coll)
    return g


def hold(b, obj, hand='R', loc=(0, 0, 0), rot=(0, 0, 0)):
    obj.parent = b.hands[hand]; obj.location = loc; obj.rotation_euler = rot
    return obj


def key_vis(obj, frames, fn):
    """hide_render/hide_viewport keyed per frame for obj + descendants. fn(t) -> visible?"""
    objs = [obj] + list(obj.children_recursive)
    last = None
    for f in frames:
        v = bool(fn((f - 1) / FPS))
        if v != last or f == frames[0]:
            for o in objs:
                o.hide_render = not v; o.hide_viewport = not v
                o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
            last = v


def key_tf(obj, frames, fn):
    """fn(t) -> (loc, rot) or (loc, rot, scale); keyed per frame."""
    for f in frames:
        r = fn((f - 1) / FPS)
        obj.location = r[0]; obj.keyframe_insert('location', frame=f)
        if len(r) > 1 and r[1] is not None: obj.rotation_euler = r[1]; obj.keyframe_insert('rotation_euler', frame=f)
        if len(r) > 2 and r[2] is not None: obj.scale = r[2]; obj.keyframe_insert('scale', frame=f)


# ------------------------------------------------------------------ acting
V = lambda *x: Vector(x)
FULL = ('hands', 'feet', 'head', 'torso', 'off', 'brow', 'eyes', 'hand_rot')


def _sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def keyed(keys, mood='smile', breathe=0.012, sway=1.0):
    """Keyframed acting inside one clip. keys = [(t_local, {hands:{L,R}, feet:{L,R}, head:(p,y,r), torso, off, brow,
    eyes, mouth, hand_rot}), ...]; missing values carry forward from the previous key (first key: idle defaults).
    Smoothstep between keys + breathing + slight head drift so nothing freezes."""
    full = []; cur = A.base(mouth=mood)
    for t, d in keys:
        nxt = A.Pose(cur)
        for k, v in d.items():
            if k in ('hands', 'feet', 'hand_rot'):
                nxt[k] = dict(cur[k]); nxt[k].update({s: (Vector(x) if k != 'hand_rot' else tuple(x)) for s, x in v.items()})
            elif k == 'off': nxt[k] = Vector(v)
            else: nxt[k] = v
        full.append((t, nxt)); cur = nxt

    def f(t, d):
        if t <= full[0][0]: p = A.Pose(full[0][1])
        elif t >= full[-1][0]: p = A.Pose(full[-1][1])
        else:
            for (ta, pa), (tb, pb) in zip(full, full[1:]):
                if ta <= t <= tb:
                    p = A.mix(pa, pb, _sm((t - ta) / max(1e-6, tb - ta)))
                    p['mouth'] = pb['mouth'] if (t - ta) / max(1e-6, tb - ta) > 0.3 else pa['mouth']
                    break
        p = A.Pose(p)
        br = breathe * math.sin(t * 2.4)
        p['off'] = p['off'] + Vector((0, 0, br))
        h = p['head']
        p['head'] = (h[0] + 0.025 * sway * math.sin(t * 1.1), h[1] + 0.04 * sway * math.sin(t * 0.7), h[2] + 0.02 * sway * math.sin(t * 0.9))
        p['hands'] = {s: v + Vector((0, 0, br * 0.8)) for s, v in p['hands'].items()}
        return p
    return f


def talking(fn, words_from, words_to, rate=6.5):
    """Wrap an action: mouth flaps on narration words between two global times (for a speaking character)."""
    ws = [w for w in WORDS if words_from <= w['start'] < words_to]
    def f(t, d, _t0=[0]):
        return fn(t, d)
    return f


GROUND = None  # optional fn(x, y) -> floor height under a character (set by each location script)


def sit_pose(seat_h, hands=None, mood='smile', **kw):
    """seat_h = height of the seat TOP surface. Pelvis rests 3 cm above it, thighs run forward over the seat edge
    (knee clear of the seat front), shins drop to the floor."""
    d = dict(off=(0, 0, seat_h + 0.03 - A.STAND), feet={'L': (0.15, -0.4, -seat_h + 0.03), 'R': (-0.15, -0.4, -seat_h + 0.03)},
             hands=hands or {'L': (0.3, -0.3, 0.08), 'R': (-0.3, -0.3, 0.08)}, mouth=mood)
    d.update(kw); return d


def kneel_pose(**kw):
    """One knee down: pelvis lowered 0.36, left foot forward flat, right knee on the floor."""
    d = dict(off=(0, 0, -0.36), feet={'L': (0.14, -0.3, -0.31), 'R': (-0.14, 0.32, -0.30)}, torso=(0.03, 0, 0))
    d.update(kw); return d


def unwrap(h, ref):
    while h - ref > math.pi: h -= 2 * math.pi
    while h - ref < -math.pi: h += 2 * math.pi
    return h


ACTORS = []
# intended contacts: mitten hands on what they touch (handshake, hug, chair rail, collar), seat surfaces
ALLOW = CONTACTS = [(r'\.(hand|thumb)[LR]$', r'.', 0.04), (r'\.arm[LR]$', r'\.(hand|thumb)[LR]$', 0.06), (r'\.(body|outer|leg[LR])$', r'(?i)chair|WD\.fit', 0.03)]


class Actor:
    """A bean + timeline whose clips all carry explicit travel/heading (stateless -> any frame range bakes the
    same). add(t0, t1, action, pos, hd) places stationary actions; walk(t0, t1, path, speed) moves along a path."""

    def __init__(self, bean, pos, hd=0.0, scale=1.0, ground=0.0, blend=0.3, visible=None):
        self.b = bean; self.tl = A.Timeline(bean, FPS, blend); self.pos = Vector((pos[0], pos[1], 0)); self.hd = hd
        self.scale = scale; self.ground = ground; self.visible = visible; self.blink_seed = (hash(bean.name) % 97) / 97.0
        bean.root.scale = (scale,) * 3
        self.cuts = set()
        ACTORS.append(self)

    def add(self, t0, t1, action, pos=None, hd=None, cut=False):
        mover = pos if callable(pos) else None
        if mover: pos = mover(1e3)
        pos = Vector((pos[0], pos[1], 0)) if pos is not None else self.pos
        hd = unwrap(hd, self.hd) if hd is not None else self.hd
        self.pos, self.hd = pos, hd
        def f(t, d, action=action, pos=pos, hd=hd, mover=mover):
            p = action(t, d); p['travel'] = Vector((*mover(t), 0)) if mover else pos; p['heading'] = hd; return p
        self.tl.add(t0, t1, f)
        if cut: self.cuts.add(len(self.tl.clips) - 1)
        return self

    def walk(self, t0, t1, path, speed=1.2, mood='smile', run=False, hands=None, head=None):
        path = [tuple(self.pos[:2])] + [tuple(p) for p in path]
        base_fn = A.walk_along(path, speed, run=run, mood=mood)
        ref = self.hd; first = None
        def f(t, d):
            p = base_fn(t, d)
            p['heading'] = unwrap(p['heading'], f.ref)
            if hands: p['hands'] = dict(p['hands']); p['hands'].update({k: Vector(v) for k, v in hands.items()})
            if head: p['head'] = head
            return p
        p0 = base_fn(0.0, 1.0); f.ref = unwrap(p0['heading'], ref)
        need = base_fn.total / speed + 0.2
        if need > t1 - t0 + 1e-3: print(f'[walk-short] {self.b.name} {t0:.2f}-{t1:.2f}: needs {need:.2f}s')
        pe = base_fn(1e3, 1e3)
        self.pos = Vector((path[-1][0], path[-1][1], 0)); self.hd = unwrap(pe['heading'], f.ref)
        self.tl.add(t0, t1, f); return self

    def pose_at(self, t):
        cl = self.tl.clips; i = 0
        for k, (a_, b_, fn) in enumerate(cl):
            if a_ <= t: i = k
        a_, b_, fn = cl[i]
        p = fn(max(0.0, t - a_), b_ - a_)
        if i and i not in self.cuts and t - a_ < self.tl.blend:
            pa, pb, pfn = cl[i - 1]
            p = A.mix(pfn(pb - pa, pb - pa), p, _sm((t - a_) / self.tl.blend))
        return p

    def blink(self, t):
        ph = (t + self.blink_seed * 3.1) % 3.3
        return 1.0 if ph < 0.09 else 0.0

    def bake(self, frames):
        b = self.b; sc = self.scale; mouth_now = None
        hidden_pos = (ACTORS.index(self) * 6.0, 0, -60)
        for f in frames:
            t = (f - 1) / FPS
            p = self.pose_at(t)
            pos = p.get('travel', self.pos); hd = p.get('heading', self.hd)
            yaw = hd + p['yaw']
            off = Matrix.Rotation(yaw, 3, 'Z') @ (p['off'] * sc)
            vis = self.visible(t) if self.visible else True
            gz = self.ground if not callable(self.ground) else self.ground(pos.x, pos.y)
            if GROUND and not callable(self.ground): gz += GROUND(pos.x, pos.y)
            b.root.location = (pos.x + off.x, pos.y + off.y, gz + (A.STAND + 0.025) * sc + off.z) if vis else hidden_pos
            b.root.rotation_euler = (0, 0, yaw)
            b.root.keyframe_insert('location', frame=f); b.root.keyframe_insert('rotation_euler', frame=f)
            hands = {}
            for k in ('L', 'R'):   # never ruler-straight: keep the hand within 90% of the arm's reach (elbow stays bent)
                hv = Vector(p['hands'][k]); sh = b.shoulder[k]; dv = hv - sh; lim = 0.9 * b.s['arm']
                hands[k] = sh + dv.normalized() * lim if dv.length > lim else hv
            p['hands'] = hands
            b.pose(f, hands=p['hands'], feet=p['feet'], head=p['head'], torso=p['torso'], brow=p['brow'],
                   hand_rot=p['hand_rot'], elbow_pole={'L': b.shoulder['L'] + Vector((0.6, 0.4, -0.5)),
                                                       'R': b.shoulder['R'] + Vector((-0.6, 0.4, -0.5))})
            if p['mouth'] in b._mouths and (p['mouth'] != mouth_now or f == frames[0]):
                b.show_mouth(p['mouth'], f); mouth_now = p['mouth']
            e = p['eyes']
            if e >= 0: e = max(e, self.blink(t))
            for o in b.head.children:
                if o.name.startswith(b.name + '.eye'):
                    o.scale = (0.95 * (1 + 0.3 * max(0, -e)), 0.5, max(0.12, 1.15 * (1 - e) if e > 0 else 1.15 * (1 + 0.5 * -e)))
                    o.keyframe_insert('scale', frame=f)
                if o.name.startswith(b.name + '.lid'):
                    o.hide_render = e < -0.3 or e > 0.5; o.keyframe_insert('hide_render', frame=f)


def head_of(actor_or_pos, z=1.75):
    return Vector((actor_or_pos[0], actor_or_pos[1], z))


# ------------------------------------------------------------------ camera
def camera(lens=30, fstop=2.8):
    return C.make_camera('Cam', lens=lens, sensor=36, fstop=fstop)


def bake_cam(cam, frames, eye_keys, look_keys, focus_keys=None, lens_keys=None, shake=0.006):
    """eye/look/focus keys: [(t, value), ...] eased (core.keys). focus = point (Vector) to focus on."""
    for f in frames:
        t = (f - 1) / FPS
        eye = Vector(core.keys(eye_keys, t)) + C.handheld(t, amp=shake, freq=0.5)
        tgt = Vector(core.keys(look_keys, t))
        cam.location = eye; cam.rotation_euler = C.look_rotation(eye, tgt)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        if lens_keys:
            cam.data.lens = core.keys(lens_keys, t); cam.data.keyframe_insert('lens', frame=f)
        fp = Vector(core.keys(focus_keys, t)) if focus_keys else tgt
        cam.data.dof.focus_distance = max(0.2, (fp - eye).length); cam.data.dof.keyframe_insert('focus_distance', frame=f)


def brand_check(objs, cam, a, need=1.5):
    """Run camera.assert_brand over the requested frames (all baked)."""
    secs, ok = C.brand_visibility(objs, cam, a.frames, FPS)
    miss = [f - 1 for f in a.frames if f not in ok]
    print(f'[brand] STICKY TALES readable {secs:.2f}s longest run; missing film frames: {miss}')
    return secs


def ink(colls, thickness=0.018):
    INK.ink_world(colls, thickness=thickness, rel=0.003, max_thickness=0.045)


# ------------------------------------------------------------------ Japanese set dressing (reusable)
def sakura_tree(name, loc, coll, height=4.2, seed=1, scale=1.0):
    """Cherry tree: curved bark trunk + 3 boughs + clustered pink blossom puffs (merged)."""
    rnd = random.Random(seed)
    bark = mat('Bark', '#4a3530', rough=0.8)
    pinks = [mat('Blossom1', '#f7b8cc', rough=0.7), mat('Blossom2', '#f4a0bb', rough=0.7), mat('Blossom3', '#fde0ea', rough=0.7)]
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = loc; g.scale = (scale,) * 3
    pts = [(0, 0, 0), (0.1, 0.05, height * 0.35), (-0.1, 0, height * 0.6)]
    P.tube(name + '.trunk', pts, 0.18, bark, g, coll)
    mb = P.MeshBuilder(name + '.bloom')
    tops = []
    for k in range(4):
        a = k * 1.7 + rnd.uniform(-0.3, 0.3); r = rnd.uniform(0.9, 1.6)
        end = (math.cos(a) * r, math.sin(a) * r, height * rnd.uniform(0.75, 0.95))
        P.tube(name + f'.bough{k}', [pts[2], ((pts[2][0] + end[0]) / 2, (pts[2][1] + end[1]) / 2, end[2] - 0.2), end], 0.08, bark, g, coll)
        tops.append(end)
    me = bpy.data.meshes.new(name + '.bl'); bm = bmesh.new()
    for c in tops + [(0, 0, height)]:
        for i in range(9):
            o = Vector(c) + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(-0.3, 0.6)))
            r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rnd.uniform(0.35, 0.6))
            bmesh.ops.translate(bm, vec=o, verts=r['verts'])
            mi = rnd.randrange(3)
            for fc in {fc for v in r['verts'] for fc in v.link_faces}: fc.material_index = mi
    bm.to_mesh(me); bm.free()
    for pm in pinks: me.materials.append(pm)
    for pl in me.polygons: pl.use_smooth = True
    o = bpy.data.objects.new(name + '.bloom', me); core.link(o, coll); o.parent = g
    return g


def petals(name, coll, centre, size, n, frames, seed=3, fall=0.35):
    """Falling sakura petals: small pink discs drifting down + spinning, a pure function of time."""
    rnd = random.Random(seed); m = mat('Petal', '#f9c4d4', rough=0.6)
    ps = []
    for i in range(n):
        o = P.box(f'{name}{i}', (0.05, 0.04, 0.004), (0, 0, 0), m, None, coll)
        x0 = centre[0] + rnd.uniform(-size[0] / 2, size[0] / 2); y0 = centre[1] + rnd.uniform(-size[1] / 2, size[1] / 2)
        h = size[2]; ph = rnd.random(); sp = rnd.uniform(0.7, 1.3)
        def fn(t, x0=x0, y0=y0, h=h, ph=ph, sp=sp):
            u = (t * fall * sp / h + ph) % 1.0
            z = centre[2] + h * (1 - u)
            return ((x0 + 0.3 * math.sin(t * 1.3 * sp + ph * 6), y0 + 0.2 * math.cos(t * 1.1 + ph * 5), z),
                    (t * 2.1 * sp + ph, t * 1.7 + ph * 3, t * sp))
        key_tf(o, frames, fn); ps.append(o)
    return ps


def shoji(name, loc, size, coll, rot=0.0, lit=0.6):
    """Shoji sliding panel: wood lattice over backlit washi paper."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot)
    w, h = size
    paper = emis('Washi', '#fff6e4', lit, base='#f6efe0') if lit else mat('WashiD', '#f3ecdc', rough=0.8)
    wood = mat('ShojiWood', '#b07a48', rough=0.5)
    mb = P.MeshBuilder(name + '.m')
    mb.box((w, 0.02, h), (0, 0.01, h / 2), paper)
    mb.box((w, 0.05, 0.06), (0, -0.01, 0.03), wood); mb.box((w, 0.05, 0.06), (0, -0.01, h - 0.03), wood)
    for sx in (-1, 1): mb.box((0.06, 0.05, h), (sx * (w / 2 - 0.03), -0.01, h / 2), wood)
    nx = max(2, int(w / 0.3)); nz = max(3, int(h / 0.35))
    for i in range(1, nx): mb.box((0.018, 0.035, h), (-w / 2 + i * w / nx, -0.012, h / 2), wood)
    for k in range(1, nz): mb.box((w, 0.035, 0.018), (0, -0.012, k * h / nz), wood)
    mb.build(g, coll, bevel=0.004)
    return g


def lantern(name, loc, coll, r=0.32, strength=6.0, light=60):
    """Paper lantern pendant (chochin): emissive washi with rib rings + dark caps + cord, warm point light."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = loc
    o = CA._sph(name + '.paper', r, g, coll, scale=(1, 1, 1.15), mat=emis('LanternPaper', '#ffd9a0', strength, base='#fff0d8'))
    rib = mat('LanternRib', '#c89a68', rough=0.6)
    for k in range(-3, 4):
        z = k * r * 1.15 / 4; rr = r * math.sqrt(max(0.0, 1 - (z / (r * 1.15)) ** 2)) + 0.004
        P.cylinder(name + f'.rib{k}', rr, 0.012, (0, 0, z), rib, g, coll, seg=32)
    cap = mat('LanternCap', '#2a2228', rough=0.4)
    P.cylinder(name + '.top', r * 0.45, 0.06, (0, 0, r * 1.12), cap, g, coll)
    P.cylinder(name + '.bot', r * 0.45, 0.06, (0, 0, -r * 1.12), cap, g, coll)
    P.cylinder(name + '.cord', 0.008, 2.0, (0, 0, r * 1.12 + 1.0), cap, g, coll, seg=8)
    l = core.point(name + '.light', loc, energy=light, color=(1.0, 0.72, 0.42), radius=r * 0.8)
    return g, l
