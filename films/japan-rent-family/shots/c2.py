"""Japan: Rent a Family - bean2/anim2 cast helpers (2026-11-20 migration; replaces the old cast kit in every location).
Location scripts: `from common import *` (sets/props/helpers) then `from c2 import *`.
Characters are separate INSTANCES per continuous segment (no teleports inside anim2 timelines); each instance is
visible only inside its segment, and each segment group is baked separately (guard only among co-present beans)."""
import math, os, inspect
from mathutils import Vector, Matrix
import bpy
from common import *
from lib import bean2 as B2, anim2 as A2, qa_body as QB, stylise as STY

CAST2 = []          # all characters (for QA)
GROUPS = []         # [(timelines, f0, f1)] baked separately
VIS_OBJS = []
VIS_PLAN = []
HIDDEN = (0, 0, -80)
# r6d per-character face styles (most plain dot/oval eyes); others cycle through FACE_CYCLE by name
FACE_STYLE = {'Gramps': 'glasses', 'Agent': 'glasses', 'Groom': 'brow', 'Groom5': 'brow', 'GroomS': 'brow', 'MomActor': 'halfmoon',
              'Bride': 'plain', 'Son': 'bean', 'Wife': 'plain', 'Husband': 'dot', 'Friend': 'bean', 'Loner': 'plain'}
FACE_CYCLE = ['dot', 'bean', 'plain', 'dot', 'bean', 'dot', 'plain', 'halfmoon']

HERO_COL = {'body': '#1f9e94', 'shoes': '#3a2a20', 'hair': '#2a1c14'}      # teal STICKY TALES tee (board: hero = teal tee)
CLIENT_COL = {'body': '#e0603a', 'skirt': '#2c3550', 'shoes': '#2a2228', 'hair': '#2a1c14'}
KID_COL = {'body': '#7fd1b9', 'shoes': '#e8343a', 'hair': '#3a2418', 'hat': '#f2c14e'}


def hero2(name, coll, props=()):
    return char(name, 'hero', colors=dict(HERO_COL), hair='sidepart', tee_brand=True, coll=coll, props=props, face_style='dot')


def client2(name, coll):
    return char(name, 'mom', colors=dict(CLIENT_COL), hair='bob', coll=coll, face_style='dot')


def kid2(name, coll):
    return char(name, 'kid', colors=dict(KID_COL), hat=None, hair='crop', coll=coll, face_style='bean')


def char(name, outfit, colors=None, hair='preset', hat='preset', glasses=None, tee_brand=False, coll=None, props=(), **kw):
    if os.environ.get('JRF_LOOK'): kw.setdefault('look', os.environ['JRF_LOOK'])
    fs = kw.pop('face_style', None) or FACE_STYLE.get(name) or FACE_CYCLE[sum(map(ord, name)) % len(FACE_CYCLE)]
    if 'face_style' in inspect.signature(B2.make_character).parameters: kw['face_style'] = fs
    ch = B2.make_character(name, outfit, hair=hair, hat=hat, glasses=glasses, colors=colors, props=props, tee_brand=tee_brand,
                           coll=coll, **kw)
    CAST2.append(ch)
    return ch


def bind(obj, ch, hand='R', bone=None):
    """obj built in the character's REST space (armature still at the origin) -> rigidly follows the hand bone."""
    B2._bind(obj, ch.arm, bone or ('hand.' + hand))
    for o in [obj] + list(obj.children_recursive):
        o['qa_ignore'] = True
    return obj


def hand_c(ch, hand='R'):
    return ch.rest['W' + hand] + Vector((0, 0, -ch.dims['hand_r'] * 0.95))


def chest_front(ch, x, z):
    """y of the body surface front at (x, z) in rest space (min y of body verts nearby)."""
    me = ch.parts['body'].data; best = 0.0
    for v in me.vertices:
        if abs(v.co.x - x) < 0.04 and abs(v.co.z - z) < 0.04: best = min(best, v.co.y)
    return best


def badge(ch, text, color, coll, x=0.085, dz=-0.05, w=None):
    """Clip-on role badge on the pill body (bound to the spine bone), text facing -Y."""
    d = ch.dims; z = d['z0'] + d['H'] * 0.38 + dz; y = chest_front(ch, x, z) - 0.012
    g = bpy.data.objects.new(ch.name + 'Badge', None); core.link(g, coll); g.location = (x, y, z); g.rotation_euler = (0.1, 0, 0)
    w = w or (0.13 if len(text) <= 4 else 0.17)
    P.box(ch.name + 'Badge.card', (w, 0.008, 0.075), (0, 0, 0), mat('TagCard', '#fbf7ee', rough=0.4), g, coll, bevel=0.006)
    P.box(ch.name + 'Badge.band', (w, 0.01, 0.018), (0, -0.001, 0.03), mat('TagBand' + color, color, rough=0.45), g, coll)
    label(ch.name + 'Badge.txt', text, 0.045 if len(text) <= 4 else 0.034, '#1d1a22', (0, -0.006, -0.008), parent=g, coll=coll)
    bpy.context.view_layer.update()
    mw = g.matrix_world.copy()
    B2._bind(g, ch.arm, 'spine'); g.matrix_world = mw
    for o in [g] + list(g.children_recursive): o['qa_ignore'] = True
    return g


def E(name, **kw):
    """bean2 expression preset as an anim2 mood dict (no sweat drop: it would linger outside the visible window)."""
    d = dict(B2.EXPRESSIONS[name]); d.pop('sweat', None); d.update(kw); return d


def own_vis(obj):
    for o in [obj] + list(obj.children_recursive): o['own_vis'] = True
    return obj


def tl(ch, x, y, hd, ground=0.0):
    return A2.Timeline(ch, ground_z=ground, start=(x, y), heading=hd)


def visible_in(ch, f0, f1, extra=()):
    """Character (and its bound props/badges) renders only for blender frames f0..f1; outside it is parked far away."""
    objs = [o for o in [ch.arm] + list(ch.arm.children_recursive) + list(extra)
            if not o.get('own_vis') and not (o is not ch.arm and o.hide_render)]   # keep hidden extras (sweat drop) hidden
    VIS_OBJS.extend(objs)
    keys = {1: f0 <= 1 <= f1, max(1, f0): True, f1 + 1: False}
    for o in objs:
        for f in sorted(keys):
            o.hide_render = not keys[f]; o.hide_viewport = not keys[f]
            o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    for fc in _fcurves(objs):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def _fcurves(objs):
    out = []
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        a = ad.action
        try: out += [fc for fc in a.fcurves if fc.data_path in ('hide_render', 'hide_viewport')]
        except Exception: pass
        try:
            for ly in a.layers:
                for st in ly.strips:
                    for cb in st.channelbags: out += [fc for fc in cb.fcurves if fc.data_path in ('hide_render', 'hide_viewport')]
        except Exception: pass
    return out


def group(tls, f0, f1, vis=None):
    """bake tls together over blender frames f0..f1; vis = {char name: (v0, v1)} overrides the visible window."""
    GROUPS.append((tls, f0, f1))
    for t in tls: VIS_PLAN.append((t.ch, (vis or {}).get(t.ch.name, (f0, f1))))


def bake_all():
    for ch, v in VIS_PLAN: visible_in(ch, *v)
    st = {}
    for tls, f0, f1 in GROUPS:
        st.update(A2.bake(tls, range(f0, f1 + 1), fps=FPS))
    # anim2.bake sets EVERY fcurve to LINEAR -> boolean visibility keys would flip half-way between keys: make them CONSTANT
    n = 0
    for act in bpy.data.actions:
        fcs = []
        try: fcs += list(act.fcurves)
        except Exception: pass
        try:
            for ly in act.layers:
                for st_ in ly.strips:
                    for cb in st_.channelbags: fcs += list(cb.fcurves)
        except Exception: pass
        for fc in fcs:
            if fc.data_path.endswith(('hide_render', 'hide_viewport')):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'; n += 1
    print('[c2] constant visibility keys', n)
    print('[c2] guard pushes', {k: round(v, 3) for k, v in st.items()})
    return st


def wd(text):
    """timing.json words between (word dicts with 'start','end','word') for talk()."""
    return [dict(word=w['text'], start=w['start'], end=w['end']) for w in WORDS]


TALK_WORDS = [dict(word=w['text'], start=w['start'], end=w['end']) for w in WORDS]


def words_between(t0, t1):
    return [w for w in TALK_WORDS if t0 <= w['start'] < t1]


def stylise(colls, mood='dusk', practicals=(), saturation=1.4, glow=2.6, key_dir=(1.0, -0.6, 0.6), ink=0.018):
    rep = STY.apply(colls, mood=mood, saturation=saturation, glow=glow, ink_thickness=ink, practicals=practicals)
    B2.set_key_light(direction=key_dir)
    print('[c2] stylise', rep)
    return rep


def brand_check2(objs, cam, frames, min_height=0.018, min_facing=0.35):
    """Shirt-print aware brand check: the print mesh's facing = its character's chest forward (heading), not text +Z."""
    from lib.camera import screen_box
    scene = bpy.context.scene; ok = []
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cpos = cam.matrix_world.translation
        for o in objs:
            arm = o.parent
            while arm is not None and arm.type != 'ARMATURE': arm = arm.parent
            if (arm is not None and arm.hide_render) or o.hide_render: continue
            x0, y0, x1, y1, z = screen_box(o, cam)
            if z <= 0 or x0 < 0 or x1 > 1 or y0 < 0 or y1 > 1 or (y1 - y0) < min_height: continue
            c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            if arm is not None:
                sp = arm.matrix_world @ arm.pose.bones['spine'].matrix
                n = (sp.to_3x3() @ Vector((0, -1, 0)))
                n = Vector((n.x, n.y, 0)).normalized() if n.length > 1e-6 else Vector((0, -1, 0))
                n2 = (arm.matrix_world.to_3x3() @ Vector((0, -1, 0))); n2.z = 0; n2.normalize()
                n = n2
            else:
                n = (o.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
            if n.dot((cpos - c).normalized()) < min_facing: continue
            hit, loc, nor, idx, ho, mx = scene.ray_cast(dg, cpos, (c - cpos).normalized(), distance=(c - cpos).length + 0.05)
            if hit and (loc - c).length > 0.12 and ho is not None and ho != o and ho.parent != o.parent and ho.parent != arm: continue
            ok.append(f); break
    runs = []; prev = None
    for f in ok:
        if prev is not None and f == prev + 1: runs[-1][1] = f
        else: runs.append([f, f])
        prev = f
    best = max([(b - a + 1) for a, b in runs], default=0) / FPS
    print('[brand2]', best, [(a - 1, b - 1) for a, b in runs if b - a >= 15])
    return best, runs


def qa_and_render(a, cam, contacts=(), brand_objs=(), qa_path=None, skip=None):
    """--overlap PATH: qa_body over the requested frames (every 3rd), + brand seconds; else render a.frames."""
    s = bpy.context.scene; s.camera = cam
    print(f'[build] {time.time() - T0:.1f}s')
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save); return
    if a.overlap:
        # per baked group: QA only the beans of that group over its frames (other groups' beans are parked/hidden and
        # excluded from the set pool too)
        name = os.path.basename(sys.argv[sys.argv.index('-P') + 1]); mode = 'w'
        for tls, f0, f1 in GROUPS:
            chars = [t.ch for t in tls]; mine = {c.name for c in chars}
            others = tuple(c.name + '.' for c in CAST2 if c.name not in mine) + tuple(c.name + 'Badge' for c in CAST2 if c.name not in mine)
            fr = [f for f in a.frames if f0 <= f <= f1][::3]
            if not fr: continue
            sk = (lambda o, others=others: o.name.startswith(others) or bool(skip and skip(o)))
            rep = QB.check(chars, fr, contacts=list(contacts), skip=sk)
            QB.write(rep, a.overlap, title=f'{name} group {f0}-{f1} ({len(chars)} beans) every 3rd', mode=mode); mode = 'a'
        if brand_objs:
            secs, runs = brand_check2(list(brand_objs), cam, a.frames)
            with open(a.overlap, 'a') as fh: fh.write(f'brand: STICKY TALES readable {secs:.2f}s longest run; film-frame runs >= 0.5 s: {[(x - 1, y - 1) for x, y in runs if y - x >= 15]}\n')
        print(f'[qa] {time.time() - T0:.1f}s'); return
    if os.environ.get('JRF_SAMPLES'): s.eevee.taa_render_samples = int(os.environ['JRF_SAMPLES'])
    if os.environ.get('JRF_NOSHADOW'):
        for o in s.objects:
            if o.type == 'LIGHT' and o.data.type != 'SUN': o.data.use_shadow = False
    print('[cfg]', s.eevee.taa_render_samples, s.eevee.use_raytracing, s.render.use_motion_blur, s.render.resolution_x, s.render.resolution_y,
          s.eevee.shadow_resolution_scale, len([o for o in s.objects if o.type == 'LIGHT']))
    if os.environ.get('JRF_NOCOMP'): s.render.use_compositing = False
    if os.environ.get('JRF_GLARE'):
        for n in s.compositing_node_group.nodes:
            if n.bl_idname == 'CompositorNodeGlare': n.inputs['Quality'].default_value = os.environ['JRF_GLARE']
    if os.environ.get('JRF_NOBLUR'):
        for n in s.compositing_node_group.nodes:
            if n.bl_idname == 'CompositorNodeBlur': n.mute = True
    os.makedirs(a.out, exist_ok=True)
    for f in a.frames:
        p = os.path.join(a.out, f'f_{f:04d}.png') if a.anim else os.path.join(a.out, f'{a.tag}_{f - 1:04d}.png')
        if a.anim and os.path.exists(p) and os.path.getsize(p) > 0: continue
        t1 = time.time(); core.render_still(p, f); print(f'[frame] {f} {time.time() - t1:.2f}s', flush=True)
    print(f'[done] {time.time() - T0:.1f}s for {len(a.frames)} frames')


def orbit_keys(keys, cut=0.0005):
    """keys: [(t, focus(x,y,z), azimuth deg from +X, distance, eye height above focus) | ('cut', t)] ->
    (eye_keys, look_keys) for common.bake_cam. A 'cut' holds the previous framing until t-cut, then jumps."""
    ek, lk = [], []; prev = None
    for k in keys:
        if k[0] == 'cut':
            if prev: ek.append((k[1] - cut, prev[0])); lk.append((k[1] - cut, prev[1]))
            continue
        t, fc, az, d, dz = k
        d *= 0.9; fc = Vector(fc) - Vector((0, 0, 0.08)); a = math.radians(az)   # r6 beans are 1.44 m: tighter framing
        eye = fc + Vector((math.cos(a) * d, math.sin(a) * d, dz))
        ek.append((t, eye)); lk.append((t, fc)); prev = (eye, fc)
    return ek, lk
