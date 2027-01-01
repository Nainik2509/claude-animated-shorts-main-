"""Sticky Tales production character kit "bean3" (2026-11-20), look standard v9 section A.
Built from bean2 r6d + the private match-study fixes (MATCH, now ON by default): solid black dot hands, no shoes (ink foot
hook), dark-grey lid-bar eyes, thin high arc brows, low dark mouth, pressure-weighted head outline (thin top/lit side,
heavy chin/shadow side), heavy body outline + head/body seam, near-flat cool shading with an airbrushed edge,
legs ~1.3 head heights, body ~1 head tall and slightly pear-shaped, width per character (colors={'W': ...} or W=).
ORIGINAL cast design (not the competitor's officer/kid/blue guy): our own hair (quiff, pony, spiky), our own chef
toque with a red band and a big round emblem, our own palette (OUTFITS5 'hero','maya','uncle','pip','chef3').
Face variants that all keep the lid-bar rule: face_style='lid' (default deadpan), 'halflid' (sleepy/smug),
'worried' (wide open, sad tilted brows), 'narrow' (suspicious slits, low angled brows), 'roundglasses'.
API identical to bean2 (make_character, EXPRESSIONS, ch.face, parts/bone names) so anim2 and qa_body work unchanged.

    from lib import bean3 as B3
    hero = B3.make_character('Hero', 'hero')                 # STICKY TALES tee (tee_brand)
    maya = B3.make_character('Maya', 'maya', face_style='worried', W=0.27)
"""
"""API NOTES (r6 = new default, 2026-11-20) - signatures unchanged; read if you coded against r5:
1. make_character(..., look='r6') is the default; look='r5' = previous round (rigid ink limbs, mascot eyes), 'v4' = jacket-sheet look. colors may add 'skin'.
2. r6 dims: leg 0.56 (was 0.78), pill torso H 0.55 (was 0.46): hip_z 0.602, torso bottom z0 0.552, top 1.102, head top ~1.44 m (was 1.57).
   Standing hip/root offsets come from ch.dims automatically; for anim2.sit pick seat tops ~0.28-0.32 m (lower leg 0.28 + ankle) so feet reach the floor.
3. r6 limbs are smooth skinned tapered strokes again: parts['arm.L'/'leg.L'] (+ aliases 'arm.L.up'/'.lo', 'leg.L.up'/'.lo' -> same object).
4. r6 face: sclera + ink ring + dot pupil + heavy lid (default half-lid, deadpan, NO smile by default); ch.face() keys unchanged; ch.sweat (hidden drop).
6. r6c (additive only): EXPRESSIONS presets; make_character(expression='smug') sets the resting face; ch.face(frame, expression='shocked', **overrides);
   new face keys 'solid' (solid half-moon eyes) and 'sweat' (0/1 shows ch.sweat); 'grin' now shows teeth; limbs 2.1/2.3 cm smooth arcs; neck ink ring (parts['neckline']).
7. r6d (additive): make_character(face_style=None|'dot'|'ring'|'halfmoon'|'glasses'|'bean'|'brow'|'plain'); None = 'ring' ('glasses' if glasses),
   so existing film calls are unchanged. All EXPRESSIONS presets work on every style. Neck border now follows the true head/pill intersection.
5. anim2 r6 default idle = arms hanging at the sides (soft bend); anim2.idle(pose='hip'|'chest'|'hip_chest') optional; props cup/phone/clipboard
   -> held at the chest by default; anim2.hug(..., face=world_pt) as in r5.
"""
"""Sticky Tales character v2 ("bean2"): competitor-style proportions on a real Blender armature.

Design (2026-11-20 owner feedback: big egg torsos, thick limbs, mittens in the torso, slow motion rejected):
- the HEAD is the biggest shape: clean white sphere, cel-shaded (lit white + soft cool shadow), crisp ink outline,
  simple face (dot or ring eyes with shape-key lids, small ribbon mouth, brows) -> all shape keys;
- a SMALL rounded-trapezoid torso (~0.62 head width, ~0.95 head height) wearing MODELLED garments: shirt (body),
  open outer layer (jacket / blazer / lab coat / vest / cardigan) with collar, lapels, buttons, pockets; belt, tie,
  bow tie, badge, name tag, skirt, apron; optional STICKY TALES print on the tee (tee_brand=True);
- very thin ink stick arms + long thin stick legs (~1.85 head heights), small white mitten hands with a thumb,
  small rounded shoes;
- sculpted, varied hair (sidepart, curls, bun, bob, long, spiky, buzz, bald, bald_sides) and hats (police,
  captain, cowboy, hardhat, chef, beanie, cap, cap_back), glasses;
- toon shading: Diffuse -> Shader to RGB -> ColorRamp (shadow / soft edge / lit) as emission + a little real
  diffuse so scene light colour still tints it. Inverted-hull ink outlines of consistent width.

Rig: ARMATURE object '<name>' (the character root; place/rotate the object for travel/heading; faces -Y, left = +X).
Bones: root, hips, spine, head, upperarm/forearm/hand.L/R, thigh/shin/foot.L/R, IK targets IK_hand.L/R, IK_foot.L/R
(children of root, i.e. character space) and poles pole_arm.L/R (children of spine), pole_leg.L/R (root).
IK constraints (chain 2) on forearm/shin. Rigid parts are bone-parented; limb tubes are skinned (smooth elbow/knee).
Face controls are shape keys keyed through Character.face(frame, blink=, half=, wide=, smile=, open=, o=, frown=,
grin=, brow_up=, brow_angry=, brow_sad=).

    from lib import bean2 as B2
    hero = B2.make_character('Hero', outfit='hero', tee_brand=True)
    mom  = B2.make_character('Mom', outfit='parent', hair='bun')
    cop  = B2.make_character('Cop', outfit='police')          # preset hat/hair/colours, all overridable
    hero.arm.location = (x, y, ground_z); hero.arm.rotation_euler.z = yaw
Animate with lib/anim2.py. QA with lib/qa_body.py.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

# competitor-match switches (films/_match-study/character/measurements.md); on=False == r6d
MATCH = dict(on=True,
             toon=dict(soft=0.9, edge=0.0, grain=0.0),     # soft airbrush gradient instead of a cel band + paper grain
             skin='#f7f6f3', skin_shade='#c9ccd8',          # cool grey-lilac shadow on the white head
             leg=0.58, H=0.48, W=0.315, edge_dark=0.62, bob_side=-0.1, tuft=True, taper=0.90, hip_x=0.072,     # shorter legs, body ~1.0 head tall, slightly pear, legs wider apart
             head_ink=2.5, head_ink_low=0.5,                # head outline ~4% head width, thinner on top/lit side
             body_ink=2.2, neck_ink=3.6,                    # body outline, head/body seam ~6-7% head width
             limb_r=0.0105, leg_r=0.0118,
             hand_r=0.0175, foot=(0.032, 0.012),            # solid ink ball hands; tiny ink foot hook, no shoes
             eye_rgb='#2e282c', eye=(0.0215, 0.028), eye_yaw=0.25, eye_p=0.02, lid_t=0.0105, lid_w=1.38,
             brow=(0.044, 0.0100, 0.010), brow_dp=0.25, smile_c=0.011,
             mouth_w=0.03, mouth_t=0.0095, mouth_p=-0.40, mouth_rgb='#2a2024',
             ink_rgb=(0.022, 0.018, 0.03, 1.0))

LID_STYLES = ('comp', 'lid', 'halflid', 'worried', 'narrow', 'roundglasses')
# cut = lid height as a fraction of the eye half-height (1 = fully open), eye = size scale (w, h), lid = bar thickness
# scale, lid_tilt = outer end lower (+) / higher (-), brow_tilt = inner end up (+, worried) / down (-, cross), brow_h = lift
LID_VARIANTS = {
    'lid':          dict(cut=0.42, eye=(1.0, 1.0), lid=1.0, lid_tilt=0.0, brow_tilt=0.0, brow_h=0.0),
    'comp':         dict(cut=0.42, eye=(1.0, 1.0), lid=1.0, lid_tilt=0.0, brow_tilt=0.0, brow_h=0.0),
    'halflid':      dict(cut=0.05, eye=(1.08, 1.0), lid=1.15, lid_tilt=0.10, brow_tilt=-0.002, brow_h=-0.02),
    'worried':      dict(cut=0.92, eye=(1.0, 1.12), lid=0.8, lid_tilt=0.22, brow_tilt=0.018, brow_h=0.03),
    'narrow':       dict(cut=-0.02, eye=(1.05, 0.72), lid=1.25, lid_tilt=-0.18, brow_tilt=-0.016, brow_h=-0.05),
    'roundglasses': dict(cut=0.5, eye=(0.92, 0.92), lid=0.9, lid_tilt=0.0, brow_tilt=0.0, brow_h=0.05),
}

# ---------------------------------------------------------------------------------------------- colours / materials

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


def _mul(c, k):
    return tuple(min(1.0, x * y) for x, y in zip(c[:3], k)) + (1.0,)


TOON = dict(edge=0.06, soft=0.05, ambient=0.10, lit=1.12, shade_tint=(0.62, 0.68, 0.88))
INK_RGB = (0.018, 0.015, 0.022, 1.0)


def key_group():
    """Shared node group holding the cel KEY LIGHT direction (world, pointing TO the light). set_key_light() updates it
    for every bean2 material at once, so cel bands are deterministic whatever the scene's light energy."""
    g = bpy.data.node_groups.get('B2.KeyLight')
    if g: return g
    g = bpy.data.node_groups.new('B2.KeyLight', 'ShaderNodeTree')
    g.interface.new_socket('Key', in_out='OUTPUT', socket_type='NodeSocketVector')
    out = g.nodes.new('NodeGroupOutput'); c = g.nodes.new('ShaderNodeCombineXYZ'); c.name = 'key'
    v = Vector((-0.55, -0.6, 0.6)).normalized()
    c.inputs[0].default_value, c.inputs[1].default_value, c.inputs[2].default_value = v
    g.links.new(c.outputs[0], out.inputs[0])
    return g


def set_key_light(direction=None, sun=None):
    """direction: world vector toward the key light, or sun: a SUN light object (uses its -Z axis reversed)."""
    if sun is not None: direction = sun.matrix_world.to_3x3() @ Vector((0, 0, 1))
    v = Vector(direction).normalized(); v = Vector((v.x, v.y, v.z * 0.4)).normalized()  # low key -> bands on the pill too
    c = key_group().nodes['key']
    c.inputs[0].default_value, c.inputs[1].default_value, c.inputs[2].default_value = v


def toon(name, color, shade=None, lit=None, emit_only=False):
    """Cel material: band = ramp(dot(N, key light)) -> shadow colour (cool) / lit colour, as emission, plus a little
    real diffuse (TOON['ambient']) so scene light colour still tints the character. Cached by name."""
    m = bpy.data.materials.get(name)
    if m: return m
    col = hexc(color) if isinstance(color, str) else color
    sh = (hexc(shade) if isinstance(shade, str) else shade) if shade else _mul(col, TOON['shade_tint'])
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = lit if lit is not None else TOON['lit']
    if emit_only:
        em.inputs['Color'].default_value = col; L.new(em.outputs[0], out.inputs[0]); return m
    geo = N.new('ShaderNodeNewGeometry'); kg = N.new('ShaderNodeGroup'); kg.node_tree = key_group()
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L.new(geo.outputs['Normal'], dot.inputs[0]); L.new(kg.outputs[0], dot.inputs[1])
    cr = N.new('ShaderNodeValToRGB'); r = cr.color_ramp; r.interpolation = 'LINEAR'
    e0, s0 = TOON['edge'], TOON['soft']
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    mid = 0.5 - e0 / 2
    r.elements[0].position = 0.0; r.elements[0].color = sh
    r.elements[1].position = 1.0; r.elements[1].color = col
    e = r.elements.new(mid - s0 / 2); e.color = sh
    e = r.elements.new(mid + s0 / 2); e.color = col
    L.new(mr.outputs['Result'], cr.inputs[0])
    if TOON.get('grain', 0) > 0:   # subtle paper/brush grain (r6 illustrated look)
        tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140.0
        nz.inputs['Detail'].default_value = 3.0; L.new(tc.outputs['Object'], nz.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = TOON['grain']
        rm = N.new('ShaderNodeMapRange'); rm.inputs['From Min'].default_value = 0.3; rm.inputs['From Max'].default_value = 0.7
        rm.inputs['To Min'].default_value = 0.82; rm.inputs['To Max'].default_value = 1.12; L.new(nz.outputs['Fac'], rm.inputs['Value'])
        L.new(cr.outputs['Color'], mx.inputs[6]); L.new(rm.outputs['Result'], mx.inputs[7]); L.new(mx.outputs[2], em.inputs['Color'])
    elif MATCH['on'] and MATCH.get('edge_dark', 1.0) < 1.0:   # airbrushed darker silhouette edge (competitor body/head shading)
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
        rm = N.new('ShaderNodeMapRange'); rm.inputs['From Min'].default_value = 0.35; rm.inputs['From Max'].default_value = 1.0
        rm.inputs['To Min'].default_value = 1.0; rm.inputs['To Max'].default_value = MATCH['edge_dark']; L.new(lw.outputs['Facing'], rm.inputs['Value'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        cv = N.new('ShaderNodeCombineColor'); [L.new(rm.outputs['Result'], cv.inputs[i]) for i in range(3)]
        L.new(cr.outputs['Color'], mx.inputs[6]); L.new(cv.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], em.inputs['Color'])
    else:
        L.new(cr.outputs['Color'], em.inputs['Color'])
    amb = N.new('ShaderNodeBsdfDiffuse'); amb.inputs['Color'].default_value = _mul(col, (TOON['ambient'],) * 3)
    add = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], add.inputs[0]); L.new(amb.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs[0])
    return m


def ink_mat():
    m = bpy.data.materials.get('B2.ink')
    if m: return m
    m = bpy.data.materials.new('B2.ink'); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = INK_RGB
    o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs[0])
    m.use_backface_culling = True
    try: m.use_backface_culling_shadow = True
    except Exception: pass
    return m


def flat(name, color, strength=1.0):
    return toon(name, color, lit=strength, emit_only=True)

# ---------------------------------------------------------------------------------------------- mesh helpers

def _obj(name, verts, faces, mats, coll, smooth=True, mat_idx=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if mat_idx:
        for p, i in zip(me.polygons, mat_idx): p.material_index = i
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o


_STYLE = dict(vary=False)


def outline(o, t):
    """Inverted hull ink outline (world width t; r6: subtle hand-drawn width variation via a noise vertex group)."""
    if t <= 0: return None
    mat = ink_mat()
    if mat.name not in [m.name for m in o.data.materials if m]: o.data.materials.append(mat)
    idx = [m.name if m else '' for m in o.data.materials].index(mat.name)
    s = o.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = t; s.offset = 1.0
    s.use_flip_normals = True; s.use_rim = False; s.material_offset = idx; s.use_even_offset = False
    if _STYLE['vary'] and o.type == 'MESH' and len(o.data.vertices) > 30:
        from mathutils import noise
        vg = o.vertex_groups.new(name='inkw'); mw = o.matrix_world
        for v in o.data.vertices:
            p_ = mw @ v.co
            vg.add([v.index], 0.55 + 0.45 * max(-1.0, min(1.0, noise.noise(p_ * 9.0) * 1.6)), 'REPLACE')
        s.thickness = t * 1.25; s.vertex_group = 'inkw'; s.thickness_vertex_group = 0.45
    return s


def thicken(o, t, offset=-1.0):
    s = o.modifiers.new('Thick', 'SOLIDIFY'); s.thickness = t; s.offset = offset; s.use_rim = True
    s.use_even_offset = True
    return s


def sphere_vf(seg=32, ring=16):
    vs = [(0, 0, 1)]
    for j in range(1, ring):
        ph = math.pi * j / ring
        for i in range(seg):
            th = 2 * math.pi * i / seg
            vs.append((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
    vs.append((0, 0, -1)); n = len(vs) - 1; fs = []
    for i in range(seg): fs.append((0, 1 + i, 1 + (i + 1) % seg))
    for j in range(ring - 2):
        a = 1 + j * seg; b = a + seg
        for i in range(seg):
            fs.append((a + i, b + i, b + (i + 1) % seg, a + (i + 1) % seg))
    a = 1 + (ring - 2) * seg
    for i in range(seg): fs.append((a + i, n, a + (i + 1) % seg))
    return [Vector(v) for v in vs], fs


def ellipsoid(name, c, r, mats, coll, seg=24, ring=12, fn=None):
    vs, fs = sphere_vf(seg, ring)
    out = []
    for v in vs:
        p = Vector((v.x * r[0], v.y * r[1], v.z * r[2]))
        if fn: p = fn(p, v)
        out.append(Vector(c) + p)
    return _obj(name, out, fs, mats, coll)


def _se(theta, a, b, n):
    """superellipse point (front = -Y at theta = -pi/2)."""
    c, s = math.cos(theta), math.sin(theta)
    return (a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s))


def rbody_vf(w, d, h, z0, rb=0.3, rt=0.4, n=2.6, taper=1.0, seg=40, rings=22, cap_top=True, cap_bot=True,
             theta=None, widen=None, crb=None, crt=None, snap=()):
    """Rounded superellipse 'trapezoid' solid. w/d = full width/depth at the middle, h = height from z0.
    rb/rt = corner radius as a fraction of the half-width at bottom/top, taper = top width scale.
    theta = (fn_start(z), fn_end(z)) makes an OPEN sheet between those angles (garments with an opening).
    widen(z) -> extra scale (coat flare). Returns verts, faces, ring_z list."""
    vs, fs, zs = [], [], []
    cr_b, cr_t = rb * min(w, d) / 2, rt * min(w, d) / 2
    if crb is not None: cr_b = crb
    if crt is not None: cr_t = crt
    sl = list(range(rings + 1))
    for j in sl:
        v = j / rings; z = z0 + v * h
        for sz in snap:  # put a ring exactly on a material boundary (clean hems / belt lines)
            if abs(z - sz) < 0.5 * h / rings: z = sz; v = (z - z0) / h
        # rounded ends: cross-section shrinks over the corner radius
        k = 1.0
        if z < z0 + cr_b and cap_bot:
            q = (z0 + cr_b - z) / cr_b; k = 1 - rb + rb * math.sqrt(max(0.0, 1 - q * q))
        if z > z0 + h - cr_t and cap_top:
            q = (z - (z0 + h - cr_t)) / cr_t; k = 1 - rt + rt * math.sqrt(max(0.0, 1 - q * q))
        sc = k * (1 + (taper - 1) * v) * (widen(z) if widen else 1.0)
        a, b = w / 2 * sc, d / 2 * sc
        zs.append(z)
        if theta:
            t0, t1 = theta[0](z), theta[1](z)
            for i in range(seg + 1):
                th = t0 + (t1 - t0) * i / seg; x, y = _se(th, a, b, n); vs.append(Vector((x, y, z)))
        else:
            for i in range(seg):
                th = -math.pi / 2 + 2 * math.pi * i / seg; x, y = _se(th, a, b, n); vs.append(Vector((x, y, z)))
    cols = seg + 1 if theta else seg
    for j in range(rings):
        a0 = j * cols; b0 = a0 + cols
        for i in range(seg if theta else seg):
            i1 = i + 1 if theta else (i + 1) % seg
            fs.append((a0 + i, a0 + i1, b0 + i1, b0 + i))
    if not theta:
        if cap_bot:
            c = len(vs); vs.append(Vector((0, 0, z0)))
            for i in range(seg): fs.append((c, (i + 1) % seg, i))
        if cap_top:
            c = len(vs); vs.append(Vector((0, 0, z0 + h))); t = rings * cols
            for i in range(seg): fs.append((c, t + i, t + (i + 1) % seg))
    return vs, fs, zs


def tube_vf(pts, r, sides=8, per=12, r_end=None):
    """Tube along a polyline (pts), returns verts, faces, s (0..1 param per vert), seg boundary params."""
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    tot = L[-1]; vs, ss, fs = [], [], []
    n = per * (len(pts) - 1)
    for k in range(n + 1):
        s = k / n; dist = s * tot
        for i in range(len(pts) - 1):
            if dist <= L[i + 1] + 1e-9 or i == len(pts) - 2: break
        a, b = pts[i], pts[i + 1]; u = (dist - L[i]) / max(1e-9, L[i + 1] - L[i])
        p = a.lerp(b, u); t = (b - a).normalized()
        ref = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        n1 = t.cross(ref).normalized(); n2 = t.cross(n1)
        rr = r if r_end is None else r + (r_end - r) * s
        for j in range(sides):
            ang = 2 * math.pi * j / sides
            vs.append(p + (n1 * math.cos(ang) + n2 * math.sin(ang)) * rr); ss.append(s)
    for k in range(n):
        for j in range(sides):
            a0 = k * sides + j; a1 = k * sides + (j + 1) % sides
            fs.append((a0, a1, a1 + sides, a0 + sides))
    for end, sv in ((0, 0.0), (n, 1.0)):
        c = len(vs); p0 = vs[end * sides]
        ctr = sum((vs[end * sides + j] for j in range(sides)), Vector()) / sides
        vs.append(ctr); ss.append(sv)
        for j in range(sides):
            a0 = end * sides + j; a1 = end * sides + (j + 1) % sides
            fs.append((c, a1, a0) if end == 0 else (c, a0, a1))
    return vs, fs, ss, [L[i] / tot for i in range(len(L))]


def flat_poly(name, pts2, surf, mats, coll, lift=0.004, thick=0.006, subdiv=6):
    """A flat garment patch: 2D polygon (x, z) laid on a surface y = surf(x, z) (front), lifted by `lift`."""
    # fan-triangulate via a centre, subdivide rings toward the centre for curvature
    c = sum((Vector((p[0], p[1])) for p in pts2), Vector((0, 0))) / len(pts2)
    vs = []; fs = []; n = len(pts2)
    for k in range(subdiv + 1):
        f = 1 - k / subdiv
        for p in pts2:
            x = c.x + (p[0] - c.x) * f; z = c.y + (p[1] - c.y) * f
            vs.append(Vector((x, surf(x, z) - lift, z)))
    for k in range(subdiv):
        for i in range(n):
            a0 = k * n + i; a1 = k * n + (i + 1) % n
            fs.append((a0, a1, a1 + n, a0 + n))
    o = _obj(name, vs, fs, mats, coll)
    if thick: thicken(o, thick, offset=1.0)
    return o

# ---------------------------------------------------------------------------------------------- presets

OUTFITS = {
    # shirt/body colour, pants band, outer layer (kind, colour), extras, default hair/hat/glasses, shoes
    'hero':       dict(shirt='#22253a', pants='#3a3f5c', outer=('jacket', '#d9682b'), hair='sidepart', hair_color='#3b2416',
                       shoes='#f2ede4', extras=('belt',), tee_brand=True, eyes='dot'),
    'office':     dict(shirt='#cfe3f4', pants='#3b4252', outer=('blazer', '#7a8494'), extras=('tie', 'collar', 'lanyard', 'belt'),
                       tie='#2f6fd6', hair='buzz', hair_color='#2a1a12', shoes='#2a2220'),
    'police':     dict(shirt='#9cc3e6', pants='#1d2a44', outer=('jacket', '#22355e'), extras=('tie', 'collar', 'badge', 'belt', 'buttons'),
                       tie='#141a28', hat='police', hair='buzz', hair_color='#1a1410', shoes='#141418'),
    'doctor':     dict(shirt='#7cc6be', pants='#7cc6be', outer=('labcoat', '#f7f7f4'), extras=('pen', 'nametag'), hair='sidepart',
                       hair_color='#2a1a12', glasses=False, shoes='#e9e4dc', props=('clipboard',)),
    'scientist':  dict(shirt='#3e5c8a', pants='#2c3550', outer=('labcoat', '#f7f7f4'), extras=('pen', 'tie', 'collar'), tie='#c0392b',
                       hair='curls', hair_color='#8a8a8a', glasses=True, shoes='#2a2220'),
    'parent':     dict(shirt='#f2c14e', pants='#4f6d8f', outer=('cardigan', '#d65a5a'), extras=('skirt',), skirt='#4f6d8f',
                       hair='bun', hair_color='#5a3a26', shoes='#b04040'),
    'mom':        dict(shirt='#f2c14e', pants='#4f6d8f', outer=('cardigan', '#d65a5a'), extras=('skirt',), skirt='#4f6d8f',
                       hair='bun', hair_color='#5a3a26', shoes='#b04040'),
    'dad':        dict(shirt='#e8e2d4', pants='#5a4a3a', outer=('cardigan', '#5d7a52'), extras=('buttons', 'belt'), hair='sidepart',
                       hair_color='#4a3020', glasses=True, shoes='#4a3426'),
    'kid':        dict(shirt='#ff8a3d', pants='#3a5a9a', outer=None, extras=('stripes', 'backpack'), hair='spiky', hair_color='#c8692a',
                       shoes='#e8343a', kid=True),
    'elderly':    dict(shirt='#e8e2d4', pants='#6a6458', outer=('vest', '#8a6a4a'), extras=('buttons', 'collar', 'belt'), hair='bald_sides',
                       hair_color='#d8d8d8', glasses=True, shoes='#3a2a20', stoop=0.12, props=('cane',)),
    'pharmacist': dict(shirt='#bfe8c8', pants='#3a4a5a', outer=('labcoat_short', '#f7f7f4'), extras=('nametag', 'collar'), hair='bob',
                       hair_color='#2a1a12', glasses=True, shoes='#2a2a2e'),
    'groom':      dict(shirt='#f6f4ee', pants='#1d1f26', outer=('blazer', '#1d1f26'), extras=('bowtie', 'collar', 'flower'), hair='sidepart',
                       hair_color='#1a1410', shoes='#101014'),
    'bride':      dict(shirt='#fbf8f2', pants='#fbf8f2', outer=None, extras=('skirt', 'veil', 'necklace'), skirt='#fbf8f2', hair='bun',
                       hair_color='#6a4026', shoes='#f4efe6', props=('flowers',)),
    'student':    dict(shirt='#ffd23f', pants='#2c3e66', outer=('jacket', '#2f6fd6'), extras=('backpack',), hair='curls', hair_color='#2a1a12',
                       hat=None, shoes='#f4f1ea'),
    'ceo':        dict(shirt='#f6f4ee', pants='#22242c', outer=('blazer', '#2a2d38'), extras=('tie', 'collar', 'pocketsq', 'belt'), tie='#c0392b',
                       hair='sidepart', hair_color='#9a9a9a', shoes='#101014', props=('briefcase',)),
    'waiter':     dict(shirt='#f6f4ee', pants='#1d1f26', outer=('vest', '#1d1f26'), extras=('bowtie', 'collar', 'buttons', 'apron'), hair='sidepart',
                       hair_color='#1a1410', shoes='#101014', props=('tray',)),
    'chef':       dict(shirt='#f7f7f4', pants='#2a2a2e', outer=None, extras=('buttons2', 'apron', 'collar'), hat='chef', hair='buzz',
                       hair_color='#2a1a12', shoes='#2a2a2e'),
    'worker':     dict(shirt='#3a6ea5', pants='#3a4a5a', outer=('vest', '#ff8a1d'), extras=('reflect', 'belt'), hat='hardhat', hair='buzz',
                       hair_color='#2a1a12', shoes='#5a3a20'),
    'cowboy':     dict(shirt='#5bbfb0', pants='#4a5a7a', outer=('jacket', '#8a5a2a'), extras=('belt',), hat='cowboy', hair='buzz',
                       hair_color='#3a2416', shoes='#5a3a20'),
    'captain':    dict(shirt='#f6f4ee', pants='#1d2a44', outer=('blazer', '#1d2a44'), extras=('buttons', 'badge', 'collar', 'tie'), tie='#141a28',
                       hat='captain', hair='buzz', hair_color='#9a9a9a', shoes='#101014'),
}
# r5 look (owner 2026-11-20): the PILL IS THE GARMENT, one bold flat colour + at most 1-2 graphic details.
# bands: [(z_from, z_to) as a fraction of the pill height, colour]; details: collar_tie, bowtie, badge, vneck, apron,
# skirt, backpack, veil, stethoscope
OUTFITS5 = {
    # bean3 ORIGINAL cast (our palette: tangerine / raspberry / olive / sunflower / cream + tomato)
    'hero':       dict(body='#f27a32', bands=[((0.17, 0.23), '#3b2a4a')], hair='quiff', hair_color='#5a321e', shoes='#111111', tee_brand=True, W=0.30),
    'maya':       dict(body='#d64b7f', details=('vneck',), vneck='#ffd85c', bands=[((0.18, 0.24), '#ffd85c')], hair='pony', hair_color='#2e1c16',
                       shoes='#111111', W=0.27, face_style='worried'),
    'uncle':      dict(body='#8c9a46', details=('vneck', 'placket'), vneck='#f3ead8', hair='crop', hair_color='#a8a29a', moustache=True,
                       shoes='#111111', W=0.33, face_style='roundglasses'),
    'pip':        dict(body='#ffbe2e', bands=[((0.42, 0.56), '#e5483a')], hair='spiky', hair_color='#231a18', shoes='#111111', kid=True, W=0.30,
                       face_style='worried'),
    'chef3':      dict(body='#fbf7ee', details=('buttons2', 'kerchief'), hat='toque3', hat_color='#fbfbf6', hair=None,
                       shoes='#111111', W=0.31, face_style='narrow'),
    'hero_r6d':   dict(body='#e8662b', bands=[((0.17, 0.23), '#2a2238')], hair='sidepart', hair_color='#7a4424', shoes='#2a2238', tee_brand=True),
    'office':     dict(body='#7fb2e0', details=('collar_tie',), tie='#c0392b', hair='crop', hair_color='#2a1a12', shoes='#2a2220', glasses=True),
    'police':     dict(body='#22355e', bands=[((0.17, 0.23), '#121826')], details=('badge',), hat='police', hair='crop', hair_color='#1a1410', shoes='#141418'),
    'doctor':     dict(body='#f6f2ea', details=('vneck', 'stethoscope'), vneck='#3fb3a8', hair='bob', hair_color='#2a1a12', shoes='#e9e4dc'),
    'scientist':  dict(body='#f6f2ea', details=('vneck',), vneck='#3e5c8a', hair='crop', hair_color='#8a8a8a', glasses=True, shoes='#2a2220'),
    'mom':        dict(body='#e8606e', details=('skirt',), skirt='#3f6fb0', hair='bun', hair_color='#5a3a26', shoes='#b04040'),
    'parent':     dict(body='#e8606e', details=('skirt',), skirt='#3f6fb0', hair='bun', hair_color='#5a3a26', shoes='#b04040'),
    'dad':        dict(body='#4f8f5a', bands=[((0.17, 0.23), '#3a2618')], hair='sidepart', hair_color='#4a3020', glasses=True, moustache=True, shoes='#4a3426'),
    'kid':        dict(body='#ffc23a', bands=[((0.45, 0.58), '#ffffff')], hat='cap', hat_color='#2f6fd6', hair='crop', hair_color='#c8692a', shoes='#e8343a', kid=True),
    'elderly':    dict(body='#9a6a44', details=('vneck',), vneck='#efe6d6', hair='bald_sides', hair_color='#d8d8d8', glasses=True, moustache=True,
                       shoes='#3a2a20', stoop=0.12, props=('cane',)),
    'pharmacist': dict(body='#f6f2ea', details=('vneck',), vneck='#4caf6a', hair='bob', hair_color='#2a1a12', glasses=True, shoes='#2a2a2e'),
    'groom':      dict(body='#1d1f26', details=('vneck', 'bowtie'), vneck='#ffffff', tie='#141418', hair='sidepart', hair_color='#1a1410', shoes='#101014'),
    'bride':      dict(body='#fbf8f2', details=('skirt', 'veil'), skirt='#fbf8f2', hair='bun', hair_color='#6a4026', shoes='#f4efe6', props=('flowers',)),
    'student':    dict(body='#3a7bd5', bands=[((0.45, 0.55), '#ffd23f')], details=('backpack',), hair='pigtails', hair_color='#2a1a12', shoes='#f4f1ea'),
    'ceo':        dict(body='#262a36', details=('collar_tie',), tie='#d63a2f', hair='sidepart', hair_color='#9a9a9a', shoes='#101014', props=('briefcase',)),
    'waiter':     dict(body='#1d1f26', details=('vneck', 'bowtie', 'apron'), vneck='#ffffff', tie='#141418', hair='sidepart', hair_color='#1a1410', shoes='#101014', props=('tray',)),
    'chef':       dict(body='#f7f7f4', details=('apron',), hat='chef', hair='crop', hair_color='#2a1a12', shoes='#2a2a2e', moustache=True),
    'worker':     dict(body='#ff8a1d', bands=[((0.35, 0.42), '#f6f2c8')], hat='hardhat', hair='crop', hair_color='#2a1a12', shoes='#5a3a20'),
    'cowboy':     dict(body='#3fb3a8', bands=[((0.17, 0.23), '#5a3a20')], hat='cowboy', hair='crop', hair_color='#3a2416', moustache=True, shoes='#5a3a20'),
    'captain':    dict(body='#1d2a44', details=('badge',), hat='captain', hair='crop', hair_color='#9a9a9a', moustache=True, shoes='#101014'),
}
# Expression presets (r6c, from the competitor face catalogue films/_char-v2/review/face-catalogue.jpg).
# Use: make_character(..., expression='smug') (resting face) or ch.face(frame, expression='shocked', open=0.3).
EXPRESSIONS = {
    'deadpan':    {},                                                            # half-lid sclera eyes, flat mouth (default)
    'smug':       {'solid': 1.0, 'half': 0.55, 'smile': 1.0, 'brow_angry': 0.25},   # solid half-moon eyes + smirk
    'smirk':      {'half': 0.6, 'smile': 1.0},
    'bored':      {'half': 1.0, 'brow_sad': 0.2},
    'tired':      {'half': 1.0, 'blink': 0.25, 'brow_sad': 0.8, 'frown': 0.3},
    'suspicious': {'solid': 1.0, 'half': 0.9, 'brow_angry': 0.6, 'frown': 0.2},
    'content':    {'solid': 1.0, 'wide': 0.35, 'smile': 1.0},                    # dot eyes + small smile
    'curious':    {'wide': 1.0, 'o': 0.5},                                       # ring eyes, no lid, small o
    'worried':    {'wide': 0.5, 'brow_sad': 1.0, 'o': 0.5, 'sweat': 1},
    'nervous':    {'wide': 0.6, 'brow_sad': 0.8, 'smile': 0.4, 'sweat': 1},
    'surprised':  {'wide': 1.0, 'o': 1.0, 'brow_up': 1.0},
    'shocked':    {'wide': 1.0, 'grin': 1.0, 'brow_up': 1.0, 'sweat': 1},          # ring eyes + gritted teeth
    'angry':      {'half': 0.3, 'brow_angry': 1.0, 'frown': 0.8},
    'furious':    {'half': 0.45, 'brow_angry': 1.0, 'grin': 1.0},
    'shouting':   {'wide': 0.6, 'brow_angry': 0.9, 'open': 1.0},
    'happy':      {'happy': 1.0, 'smile': 1.0, 'brow_up': 0.4},                  # curved closed lids
    'laughing':   {'happy': 1.0, 'open': 1.0, 'brow_up': 0.6},
    'grinning':   {'happy': 1.0, 'grin': 1.0, 'brow_up': 0.4},                   # squint arcs + teeth grin
    'sad':        {'half': 0.5, 'brow_sad': 1.0, 'frown': 1.0},
}
HAIR_COLORS = ['#2a1a12', '#4a2c1c', '#6a4a2a', '#1a1a1e', '#c8692a', '#d8b878', '#9a9a9a']

# ---------------------------------------------------------------------------------------------- character

class Character:
    """Built by make_character(). Attributes: name, arm (ARMATURE object = root), coll, dims, rest (bone rest points),
    parts {key: obj}, face_objs {key: obj with shape keys}, props {name: obj}, brand (text obj or None)."""

    def face(self, frame=None, expression=None, **vals):
        """Set/key face shape keys. keys: blink, half, wide, happy, solid (eyes); smile, open, o, frown, grin (mouth, grin =
        teeth); brow_up, brow_angry, brow_sad; sweat (0/1). expression='smug' etc. (EXPRESSIONS) = a preset, vals override.
        Unspecified keys go to 0."""
        if expression: vals = dict(EXPRESSIONS[expression], **vals)
        sw = vals.pop('sweat', 0)
        if getattr(self, 'sweat', None) is not None:
            self.sweat.hide_render = sw < 0.5; self.sweat.hide_viewport = sw < 0.5
            if frame is not None: self.sweat.keyframe_insert('hide_render', frame=frame)
        groups = {'eye': ('blink', 'half', 'wide', 'happy', 'solid'), 'mouth': ('smile', 'open', 'o', 'frown', 'grin'),
                  'brow': ('up', 'angry', 'sad')}
        for key, o in self.face_objs.items():
            kind = key.split('.')[0]
            if kind not in groups: continue
            sk = o.data.shape_keys
            if not sk: continue
            for nm in groups[kind]:
                kb = sk.key_blocks.get(nm)
                if kb is None: continue
                v = vals.get('brow_' + nm if kind == 'brow' else nm, 0.0)
                kb.value = max(-1.0, min(1.5, v))
                if frame is not None: kb.keyframe_insert('value', frame=frame)

    def bone_world(self, bone, tail=False):
        pb = self.arm.pose.bones[bone]
        return self.arm.matrix_world @ (pb.tail if tail else pb.head)


def _bind(o, arm, bone):
    """Rigidly parent o (built in armature rest space, armature at identity) to bone, keeping its rest placement."""
    b = arm.data.bones[bone]
    o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone
    o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()


def _skin(o, arm, groups):
    """groups: {bone: [weights per vertex]}"""
    for bn, ws in groups.items():
        vg = o.vertex_groups.new(name=bn)
        for i, w in enumerate(ws):
            if w > 1e-4: vg.add([i], w, 'REPLACE')
    o.parent = arm
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = arm
    if 'Outline' in o.modifiers:  # armature must evaluate first
        o.modifiers.move(len(o.modifiers) - 1, 0)


_POLE_CACHE = {}


def make_character(name, outfit='hero', hair='preset', hat='preset', glasses=None, colors=None, props=None,
                   tee_brand=None, eyes=None, coll=None, ink=1.0, scale=1.0, hair_color=None, hat_color=None,
                   backwards_cap=False, expression=None, look='r6', moustache=None, face_style=None, W=None):
    """Build a rigged v2 character at the origin facing -Y. outfit: key of OUTFITS. hair/hat/glasses default to the
    outfit preset ('preset'); hair=None for none. colors: overrides {'shirt','pants','outer','tie','skirt','shoes',
    'hair','hat'}. props: ('phone','cup','clipboard','briefcase','tray','flowers','cane','sign') -> right hand
    (cane: right hand, flowers: both). tee_brand: STICKY TALES print on the shirt front (hero default True).
    eyes: 'dot' | 'ring'. ink: outline width multiplier. scale: overall size multiplier (kid preset uses its own)."""
    r6 = look in ('r6', None, 'default'); r5 = look == 'r5' or r6; colors = dict(colors or {})
    _saved = (dict(TOON), dict(_STYLE))
    if r6: TOON.update(soft=0.32, edge=0.02, grain=0.5); _STYLE['vary'] = True
    if MATCH['on']: TOON.update(MATCH['toon']); _STYLE['vary'] = False
    else: TOON['grain'] = 0.0
    if r5:
        Q = dict(OUTFITS5[outfit]); body_c = colors.get('body', colors.get('shirt', Q['body']))
        P = dict(Q, shirt=body_c, pants=body_c, outer=None, extras=tuple(Q.get('details', ())))
    else:
        P = dict(OUTFITS[outfit])
    colors = dict(colors or {})
    if moustache is None: moustache = P.get('moustache', False)
    if hair == 'preset': hair = P.get('hair')
    if hat == 'preset': hat = P.get('hat')
    if hat and not hat_color: hat_color = P.get('hat_color')
    if glasses is None: glasses = P.get('glasses', False)
    if tee_brand is None: tee_brand = P.get('tee_brand', False)
    eyes = eyes or P.get('eyes') or ('ring' if glasses else 'dot')
    props = P.get('props', ()) if props is None else props
    col = lambda k, d=None: colors.get(k, P.get(k, d))
    coll = coll or bpy.context.scene.collection
    kid = P.get('kid', False)
    bs = (0.66 if kid else 1.0) * scale          # body scale
    hs = (0.86 if kid else 1.0) * scale          # head scale
    ch = Character(); ch.name = name; ch.coll = coll; ch.parts = {}; ch.face_objs = {}; ch.props = {}; ch.brand = None
    ch.outfit = outfit; ch.r5 = r5; ch.r6 = r6; ch.moustache = moustache
    ch.face_style = face_style or P.get('face_style') or ('roundglasses' if glasses else 'lid')
    if ch.face_style in ('glasses', 'roundglasses'): glasses = True
    ch.face_default = ({'smile': 0.8} if ch.face_style in ('bean', 'plain') else {}) if r6 else {'smile': 0.25}
    if isinstance(expression, str):
        ch.face_default = dict(EXPRESSIONS[expression]); expression = dict(ch.face_default)
    # ------------------------------------------------------------------ dimensions
    R = 0.21 * hs
    leg = (MATCH['leg'] if MATCH['on'] else 0.56 if r6 else 0.78) * bs; ankle = 0.045 * bs; hip_z = ankle + leg * 0.995
    # PILL torso (round 4): ~0.75 head width, ~1.1 head height, domed top and bottom, no flat shoulders
    W, D, H = (W or P.get('W') or (MATCH['W'] if MATCH['on'] else 0.315)) * bs, 0.235 * bs, (MATCH['H'] if MATCH['on'] else 0.55 if r6 else 0.46) * bs
    z0 = hip_z - 0.05 * bs; ztop = z0 + H
    CRB, CRT, RBF, RTF, TAPER, n_se = 0.11 * bs, 0.15 * bs, 0.82, 0.9, (MATCH['taper'] if MATCH['on'] else 0.95), 2.3
    def prof(z):
        """shirt half-width/half-depth of the pill at height z (0, 0 outside)."""
        if z < z0 or z > ztop: return 0.0, 0.0
        v = (z - z0) / H; k = 1.0
        if z < z0 + CRB: q = (z0 + CRB - z) / CRB; k = 1 - RBF + RBF * math.sqrt(max(0.0, 1 - q * q))
        if z > ztop - CRT: q = (z - (ztop - CRT)) / CRT; k = 1 - RTF + RTF * math.sqrt(max(0.0, 1 - min(1.0, q * q)))
        sc = k * (1 + (TAPER - 1) * v)
        return W / 2 * sc, D / 2 * sc
    hc = Vector((0, 0, ztop + R - 0.085 * hs))
    sh_z = ztop - 0.125 * bs; sh_x = prof(sh_z)[0] - 0.014 * bs
    hip_x = (MATCH['hip_x'] if MATCH['on'] else 0.058) * bs
    ua = fa = 0.222 * bs
    INKW = 0.0075 * ink * max(0.8, bs)
    ch.R = R; ch.head_c = hc
    ch.dims = dict(R=R, W=W, D=D, H=H, z0=z0, ztop=ztop, hip_z=hip_z, ankle=ankle, leg=leg, ua=ua, fa=fa, sh=(sh_x, sh_z),
                   hip_x=hip_x, bs=bs, hs=hs, hand_r=0.045 * hs, limb_r=(MATCH['limb_r'] if MATCH['on'] else 0.0105) * max(0.85, bs),
                   leg_r=(MATCH['leg_r'] if MATCH['on'] else 0.0115 if r6 else 0.0125) * max(0.85, bs))
    # ------------------------------------------------------------------ armature
    ad = bpy.data.armatures.new(name + '.rig'); arm = bpy.data.objects.new(name, ad); coll.objects.link(arm)
    ad.display_type = 'STICK'; arm.show_in_front = True
    ch.arm = arm
    vl = bpy.context.view_layer
    prev_active = vl.objects.active
    for o in vl.objects: o.select_set(False)
    vl.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    def bone(n, h, t, parent=None, connect=False, deform=True, roll=0.0):
        b = eb.new(n); b.head = Vector(h); b.tail = Vector(t); b.roll = roll
        if parent: b.parent = eb[parent]; b.use_connect = connect
        b.use_deform = deform
        return b
    bone('root', (0, 0, 0), (0, 0.25 * bs, 0), deform=False)
    bone('hips', (0, 0, hip_z), (0, 0, hip_z + 0.1 * bs), 'root')
    bone('spine', (0, 0, hip_z + 0.1 * bs), (0, 0, ztop - 0.03 * bs), 'hips', True)
    bone('head', (0, 0, ztop - 0.03 * bs), hc + Vector((0, 0, R)), 'spine', True)
    rest = {}
    for k, sx in (('L', 1), ('R', -1)):
        S = Vector((sx * sh_x, 0, sh_z))
        # rest arm skims just outside the garment over the pill's side, slight elbow bend, hand tucked back in
        Ez = sh_z - 0.93 * ua; ex = prof(Ez)[0] + 0.017 * bs + 0.011 + 0.006; ey = 0.05 * bs
        E = Vector((sx * ex, ey, sh_z - math.sqrt(max(1e-6, ua * ua - (ex - sh_x) ** 2 - ey ** 2))))
        Wr = E + Vector((-sx * 0.12, -0.32, -1)).normalized() * fa
        bone('upperarm.' + k, S, E, 'spine')
        bone('forearm.' + k, E, Wr, 'upperarm.' + k, True)
        bone('hand.' + k, Wr, Wr + Vector((0, 0, -0.08 * hs)), 'forearm.' + k, True)
        bone('IK_hand.' + k, Wr, Wr + Vector((0, 0, -0.08 * hs)), 'root', deform=False)
        bone('pole_arm.' + k, S + Vector((sx * 0.5, 0.55, -0.35)) * bs, S + Vector((sx * 0.5, 0.55, -0.25)) * bs, 'spine', deform=False)
        Hp = Vector((sx * hip_x, 0, hip_z)); A = Vector((sx * hip_x, 0, ankle))
        Kn = (Hp + A) / 2 + Vector((0, -0.03 * bs, 0))
        bone('thigh.' + k, Hp, Kn, 'hips')
        bone('shin.' + k, Kn, A, 'thigh.' + k, True)
        bone('foot.' + k, A, A + Vector((0, -0.09 * bs, -0.02 * bs)), 'shin.' + k, True)
        bone('IK_foot.' + k, A, A + Vector((0, -0.09 * bs, -0.02 * bs)), 'root', deform=False)
        bone('pole_leg.' + k, Kn + Vector((0, -0.8, 0.1)) * bs, Kn + Vector((0, -0.8, 0.2)) * bs, 'root', deform=False)
        rest.update({'S' + k: S, 'E' + k: E, 'W' + k: Wr, 'H' + k: Hp, 'K' + k: Kn, 'A' + k: A})
    bpy.ops.object.mode_set(mode='OBJECT')
    ch.rest = rest
    for k in ('L', 'R'):
        for chain, tgt, pole, key in (('forearm.', 'IK_hand.', 'pole_arm.', 'E'), ('shin.', 'IK_foot.', 'pole_leg.', 'K')):
            c = arm.pose.bones[chain + k].constraints.new('IK')
            c.target = arm; c.subtarget = tgt + k; c.pole_target = arm; c.pole_subtarget = pole + k
            c.chain_count = 2; c.use_stretch = False
            sig = (chain, k, round(bs, 3), round(hs, 3))
            if sig not in _POLE_CACHE:
                best = None
                for coarse in [(-180 + 15 * i) for i in range(24)]:
                    c.pole_angle = math.radians(coarse); vl.update()
                    d = (arm.pose.bones[chain + k].head - rest[key + k]).length
                    if best is None or d < best[0]: best = (d, coarse)
                b0 = best[1]
                for fine in [b0 + 1.5 * i for i in range(-10, 11)]:
                    c.pole_angle = math.radians(fine); vl.update()
                    d = (arm.pose.bones[chain + k].head - rest[key + k]).length
                    if d < best[0]: best = (d, fine)
                _POLE_CACHE[sig] = best[1]
            c.pole_angle = math.radians(_POLE_CACHE[sig])
    for k in ('L', 'R'):  # feet keep the IK target's orientation (flat on the ground unless rolled)
        c = arm.pose.bones['foot.' + k].constraints.new('COPY_ROTATION'); c.target = arm; c.subtarget = 'IK_foot.' + k
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    arm.select_set(False); vl.objects.active = prev_active
    # ------------------------------------------------------------------ materials
    pre = name + '.'
    skin = toon(pre + 'skin', colors.get('skin', MATCH['skin']), shade=MATCH['skin_shade'], lit=1.0) if MATCH['on'] else toon(pre + 'skin', colors.get('skin', '#f7f0e4'), shade='#d8c8b6', lit=1.0) if r6 else toon(pre + 'skin', '#f3e6d0', shade='#cdb79f', lit=1.0) if r5 else toon(pre + 'skin', '#ffffff', shade='#bcc6e4', lit=1.4)
    inkm = ink_mat()
    limb_m = flat('B2.limb', '#0d0b10', 1.0)   # SOLID flat ink: pure emission, no lighting, no transparency, too dark to bloom
    mshirt = toon(pre + 'shirt', col('shirt'))
    mpants = toon(pre + 'pants', col('pants'))
    shoes_m = toon(pre + 'shoes', col('shoes', '#222'))
    face_m = flat('B2.face', '#120e14')
    mouth_m = flat('B2.mouth', '#3a1218')
    if MATCH['on']: face_m = flat('M.eye', MATCH['eye_rgb']); mouth_m = flat('M.mouth', MATCH['mouth_rgb'])
    # ------------------------------------------------------------------ torso (shirt + pants band)
    belt_z = z0 + 0.075 * bs
    bands = [((z0 + a_ * H, z0 + b_ * H), c_) for (a_, b_), c_ in P.get('bands', [])] if r5 else []
    snaps = [belt_z] + [z for (za, zb_b), _ in bands for z in (za, zb_b)]
    vs, fs, zs = rbody_vf(W, D, H, z0, rb=RBF, rt=RTF, n=n_se, taper=TAPER, seg=44, rings=40, crb=CRB, crt=CRT, snap=snaps)
    fz = lambda f: sum((vs[i].z for i in f), 0) / len(f)
    midx = [1 if fz(f) < belt_z else 0 for f in fs] if not r5 else [0] * len(fs)
    band_m = []
    for bi, ((za, zb_b), c_) in enumerate(bands):
        band_m.append(toon(pre + 'band%d' % bi, c_))
        midx = [2 + bi if za <= fz(f) <= zb_b else m_ for f, m_ in zip(fs, midx)]
    stripes = 'stripes' in P.get('extras', ())
    if stripes:
        mstripe = toon(pre + 'stripe', '#fff4e0')
        midx = [m_ if m_ else (2 if int(((sum((vs[i].z for i in f), 0) / len(f)) - z0) / (0.045 * bs)) % 2 else 0) for f, m_ in zip(fs, midx)]
    body = _obj(pre + 'body', vs, fs, [mshirt, mpants] + band_m + ([mstripe] if stripes else []), coll, mat_idx=midx)
    outline(body, INKW * (MATCH['body_ink'] if MATCH['on'] else 1.35 if r5 else 1.0)); _bind(body, arm, 'spine'); ch.parts['body'] = body; ch.body = body

    def surf_y(x, z, grow=0.0):
        """front surface y of the torso at (x, z) (negative), grow = outward offset."""
        a, b = prof(min(max(z, z0 + 1e-4), ztop - 1e-4)); a += grow; b += grow
        u = min(0.999, abs(x) / max(1e-4, a))
        return -b * (1 - u ** n_se) ** (1 / n_se)
    ch.surf_y = surf_y; ch.prof = prof; ch.n_se = n_se
    vols = [lambda z: prof(z) if z0 <= z <= ztop else None]
    # ------------------------------------------------------------------ outer layer
    outer = P.get('outer')
    if outer and colors.get('outer'): outer = (outer[0], colors['outer'])
    gap_fn = None
    if outer:
        kind, oc = outer
        mo = toon(pre + 'outer', oc)
        g = 0.010 * bs
        long_ = kind in ('labcoat',); short_lab = kind == 'labcoat_short'
        zb = z0 - (0.22 * bs if long_ else 0.06 * bs if short_lab else -0.035 * bs)
        if 'skirt' in P.get('extras', ()): zb = z0 + 0.07 * bs      # hem overlaps the skirt waistband: clean edge
        zt = ztop - 0.055 * bs
        if kind in ('jacket', 'blazer', 'labcoat', 'labcoat_short'):
            g_top, g_bot = (0.10, 0.045) if tee_brand else (0.072, 0.03)
        elif kind == 'vest':
            g_top, g_bot = 0.07, 0.012
        else:  # cardigan
            g_top, g_bot = 0.06, 0.008
        g_top *= bs; g_bot *= bs
        zv = ztop - (0.24 if kind in ('vest', 'cardigan') else 0.20) * bs   # bottom of the V / lapel end
        def gap(z):
            if z >= zv: return g_bot + (g_top - g_bot) * min(1.0, (z - zv) / (zt - zv))
            return g_bot + (0.02 * bs if long_ else 0.0) * max(0.0, (z0 - z) / (0.22 * bs))
        gap_fn = gap
        def flare(z):
            return 1.0 + (0.22 * max(0.0, (z0 + 0.04 * bs - z) / (0.26 * bs)) if (long_ or short_lab) else 0.0)
        zhang = z0 + CRB                                   # below this the garment hangs straight
        def jab(z):
            a, b = prof(max(z, zhang)); f_ = flare(z); return (a + g) * f_, (b + g) * f_
        def th0(z):
            c = min(0.999, gap(z) / jab(z)[0]) ** (n_se / 2); return -math.pi / 2 + math.asin(c)
        def th1(z):
            c = min(0.999, gap(z) / jab(z)[0]) ** (n_se / 2); return 3 * math.pi / 2 - math.asin(c)
        ov, of = [], []; NR, NC = 30, 44
        for j in range(NR + 1):
            z = zb + (zt - zb) * j / NR; a, b = jab(z); t0_, t1_ = th0(z), th1(z)
            for i in range(NC + 1):
                x, y = _se(t0_ + (t1_ - t0_) * i / NC, a, b, n_se); ov.append(Vector((x, y, z)))
        for j in range(NR):
            for i in range(NC):
                a0 = j * (NC + 1) + i; b0 = a0 + NC + 1; of.append((a0, a0 + 1, b0 + 1, b0))
        vols.append(lambda z, zb=zb, zt=zt: jab(z) if zb <= z <= zt else None)
        Wo, Do = 2 * jab(zt)[0] / 0.8, 2 * jab(zt)[1] / 0.8
        o = _obj(pre + 'outer', ov, of, mo, coll)
        thicken(o, 0.007 * bs, offset=1.0); outline(o, INKW)
        _bind(o, arm, 'spine'); ch.parts['outer'] = o
        osurf = lambda x, z: -jab(z)[1] * (1 - min(0.999, abs(x) / jab(z)[0]) ** n_se) ** (1 / n_se) - 0.007 * bs
        # collar: a tube around the back of the neck, standing up
        if kind in ('jacket', 'blazer', 'labcoat', 'labcoat_short', 'police'):
            zc = zt - 0.004 * bs
            pts = []
            t0, t1 = th0(zc) + 0.15, th1(zc) - 0.15
            for i in range(17):
                th = t0 + (t1 - t0) * i / 16
                x, y = _se(th, Wo / 2 * 0.80, Do / 2 * 0.80, n_se)
                pts.append(Vector((x, y, zc + 0.012 * bs)))
            cv, cf, _, _ = tube_vf(pts, 0.016 * bs, sides=10, per=3)
            co = _obj(pre + 'collar', cv, cf, mo, coll); outline(co, INKW * 0.8); _bind(co, arm, 'spine')
            # lapels (folded flaps) for jacket/blazer/coats
            lap_m = toon(pre + 'lapel', '#%02x%02x%02x' % tuple(int(min(255, 255 * (c ** (1 / 2.2)) * 0.82)) for c in hexc(oc)[:3]))
            for sx in (1, -1):
                gt = gap(zt - 0.02 * bs)
                pts2 = [(sx * (gt - 0.004), zt - 0.02 * bs), (sx * (gt + 0.045 * bs), zt - 0.035 * bs),
                        (sx * (gt + 0.035 * bs), zt - 0.075 * bs), (sx * (gap(zv) + 0.004), zv + 0.004)]
                if sx < 0: pts2 = pts2[::-1]
                lp = flat_poly(pre + 'lapel', pts2, osurf, lap_m, coll, lift=0.002, thick=0.004 * bs)
                outline(lp, INKW * 0.7); _bind(lp, arm, 'spine')
        if kind in ('jacket', 'blazer', 'labcoat', 'labcoat_short', 'cardigan', 'vest'):
            # pockets
            pk_m = toon(pre + 'pocket', '#%02x%02x%02x' % tuple(int(min(255, 255 * (c ** (1 / 2.2)) * 0.88)) for c in hexc(oc)[:3]))
            pz = z0 + (0.0 if long_ else 0.08) * bs
            for sx in (1, -1):
                px = sx * (gap(pz) + 0.045 * bs)
                pw, ph_ = 0.055 * bs, 0.045 * bs
                pp = [(px - pw / 2, pz - ph_ / 2), (px + pw / 2, pz - ph_ / 2), (px + pw / 2, pz + ph_ / 2), (px - pw / 2, pz + ph_ / 2)]
                if sx < 0: pass
                po = flat_poly(pre + 'pocket', pp, osurf, pk_m, coll, lift=0.001, thick=0.003 * bs, subdiv=3)
                outline(po, INKW * 0.6); _bind(po, arm, 'spine')
            if kind in ('labcoat', 'labcoat_short') or 'pen' in P.get('extras', ()):
                px = gap(ztop - 0.12 * bs) + 0.05 * bs; pz = ztop - 0.12 * bs
                pp = [(px - 0.025 * bs, pz - 0.02 * bs), (px + 0.025 * bs, pz - 0.02 * bs), (px + 0.025 * bs, pz + 0.02 * bs), (px - 0.025 * bs, pz + 0.02 * bs)]
                po = flat_poly(pre + 'pocket2', pp, osurf, pk_m, coll, lift=0.001, thick=0.003 * bs, subdiv=3)
                outline(po, INKW * 0.6); _bind(po, arm, 'spine')
        if kind in ('cardigan', 'vest') or 'buttons' in P.get('extras', ()):
            bm_ = toon(pre + 'button', '#f0e6d2' if kind != 'vest' else '#d8c08a')
            for i in range(3 if kind != 'cardigan' else 4):
                z = zv - 0.04 * bs - i * 0.05 * bs
                if z < z0 + 0.02: break
                x = -(gap(z) + 0.012 * bs); y = osurf(x, z) - 0.003
                b = ellipsoid(pre + 'button', (x, y, z), (0.008 * bs, 0.004 * bs, 0.008 * bs), bm_, coll, 12, 6)
                outline(b, INKW * 0.5); _bind(b, arm, 'spine')
    zcl = ztop - 0.05 * bs   # collar line on the pill (details anchor here)
    def vol_ab(z):
        r_ = [v(z) for v in vols]; r_ = [x for x in r_ if x]
        return (max(x[0] for x in r_), max(x[1] for x in r_)) if r_ else None
    ch.vol_ab = vol_ab
    ch.gap = gap_fn
    # ------------------------------------------------------------------ shirt details
    ex = set(P.get('extras', ()))
    if r5:
        if 'collar_tie' in ex: ex |= {'vneck', 'tie'}
        if 'vneck' in ex:   # one graphic V of shirt/undershirt colour on the pill
            vz = zcl - (0.13 if 'tie' in ex else 0.11) * bs
            pts2 = [(-0.055 * bs, zcl + 0.02 * bs), (0, vz), (0.055 * bs, zcl + 0.02 * bs)]
            vo = flat_poly(pre + 'vneck', pts2, surf_y, toon(pre + 'vneckm', P.get('vneck', '#ffffff')), coll, lift=0.002, thick=0.0, subdiv=4)
            _bind(vo, arm, 'spine')
        if 'badge' in ex:
            x, z = 0.065 * bs, zcl - 0.07 * bs
            pts2 = [(x + (0.024 if i % 2 == 0 else 0.011) * bs * math.sin(2 * math.pi * i / 10), z + (0.024 if i % 2 == 0 else 0.011) * bs * math.cos(2 * math.pi * i / 10)) for i in range(10)][::-1]
            bo = flat_poly(pre + 'badge', pts2, surf_y, toon(pre + 'gold', '#f2c043'), coll, lift=0.003, thick=0.003, subdiv=3)
            outline(bo, INKW * 0.6); _bind(bo, arm, 'spine')
        if MATCH['on'] and outfit in ('police', 'm_police'):   # competitor uniform: 2 chest pocket flaps, yellow belt buckle, collar seams
            pm = flat(pre + 'pocket', '#%02x%02x%02x' % tuple(int(255 * (c_ ** (1 / 2.2)) * 0.86) for c_ in hexc(col('shirt'))[:3]))
            for sx in (1, -1):
                x0, z0p = sx * 0.062 * bs, zcl - 0.085 * bs
                pp = [(x0 - 0.034 * bs, z0p), (x0 + 0.034 * bs, z0p), (x0 + 0.034 * bs, z0p - 0.075 * bs), (x0 - 0.034 * bs, z0p - 0.075 * bs)][::-1]
                # pockets drawn as darker LINES (competitor), not modelled patches: outline + flap line
                for path in ([(x0 - 0.034 * bs, z0p), (x0 - 0.034 * bs, z0p - 0.07 * bs), (x0 + 0.034 * bs, z0p - 0.07 * bs), (x0 + 0.034 * bs, z0p), (x0 - 0.034 * bs, z0p)],
                             [(x0 - 0.034 * bs, z0p - 0.022 * bs), (x0 + 0.034 * bs, z0p - 0.022 * bs)]):
                    pts = []
                    for (xa, za), (xb, zb_) in zip(path, path[1:]):
                        for i in range(6): x_ = xa + (xb - xa) * i / 6; z_ = za + (zb_ - za) * i / 6; pts.append(Vector((x_, surf_y(x_, z_) - 0.0015, z_)))
                    pts.append(Vector((path[-1][0], surf_y(*path[-1]) - 0.0015, path[-1][1])))
                    tv, tf, _, _ = tube_vf(pts, 0.0022, 6, 1); _bind(_obj(pre + 'pocketline', tv, tf, flat(pre + 'pocketln', '#16245a'), coll), arm, 'spine')
            zb = z0 + 0.2 * H
            bk = flat_poly(pre + 'buckle', [(-0.02 * bs, zb + 0.016 * bs), (0.02 * bs, zb + 0.016 * bs), (0.02 * bs, zb - 0.016 * bs), (-0.02 * bs, zb - 0.016 * bs)][::-1],
                           surf_y, toon(pre + 'buckle', '#f2c94c'), coll, lift=0.003, thick=0.002, subdiv=2); outline(bk, INKW * 0.4); _bind(bk, arm, 'spine')
            for sx in (1, -1):   # shoulder seam lines from the neck outward
                pts = [Vector((sx * x_, surf_y(sx * x_, zcl + 0.03 * bs - x_ * 0.25) - 0.002, zcl + 0.03 * bs - x_ * 0.25)) for x_ in [0.05 * bs + 0.012 * i for i in range(7)]]
                tv, tf, _, _ = tube_vf(pts, 0.0028, 6, 2); _bind(_obj(pre + 'seam', tv, tf, flat('B2.strand', '#120e14'), coll), arm, 'spine')
        if MATCH['on'] and 'button' in ex:
            b = ellipsoid(pre + 'cbutton', (0, surf_y(0, zcl - 0.03 * bs) - 0.002, zcl - 0.03 * bs), (0.006, 0.003, 0.006), toon(pre + 'btnw', '#e8f4f0'), coll, 10, 5)
            _bind(b, arm, 'spine')
        if 'stethoscope' in ex:
            pts = []
            for i in range(15):
                a_ = -1.25 + 2.5 * i / 14; x = 0.075 * bs * math.sin(a_); z = zcl - 0.11 * bs * math.cos(a_) ** 2
                pts.append(Vector((x, surf_y(x, z) - 0.005, z)))
            tv, tf, _, _ = tube_vf(pts, 0.004, 6, 2); so_ = _obj(pre + 'steth', tv, tf, flat('B2.steth', '#2a2a30'), coll); _bind(so_, arm, 'spine')
            d_ = ellipsoid(pre + 'stethd', pts[7] + Vector((0, -0.006, -0.015)), (0.014, 0.006, 0.014), toon(pre + 'silver', '#c8ccd4'), coll, 12, 6)
            outline(d_, INKW * 0.5); _bind(d_, arm, 'spine')
    if 'collar' in ex:
        cm = toon(pre + 'shirtcollar', col('shirt'))
        for sx in (1, -1):
            pts2 = [(sx * 0.004, zcl - 0.012 * bs), (sx * 0.05 * bs, zcl - 0.005 * bs), (sx * 0.028 * bs, zcl - 0.05 * bs)]
            if sx < 0: pts2 = pts2[::-1]
            co = flat_poly(pre + 'scollar', pts2, lambda x, z: surf_y(x, min(z, zcl - 0.02 * bs)), cm, coll, lift=0.004, thick=0.003, subdiv=3)
            outline(co, INKW * 0.6); _bind(co, arm, 'spine')
    if 'tie' in ex:
        tm = toon(pre + 'tie', col('tie', '#c0392b'))
        kz = zcl - 0.045 * bs
        pts2 = [(0, kz + 0.012 * bs), (0.013 * bs, kz), (0.022 * bs, kz - 0.14 * bs), (0, kz - 0.175 * bs), (-0.022 * bs, kz - 0.14 * bs), (-0.013 * bs, kz)]
        to = flat_poly(pre + 'tie', pts2, surf_y, tm, coll, lift=0.004, thick=0.004, subdiv=4)
        outline(to, INKW * 0.6); _bind(to, arm, 'spine')
    if 'bowtie' in ex:
        tm = toon(pre + 'bowtie', col('tie', '#141418'))
        kz = zcl - 0.045 * bs
        for sx in (1, -1):
            pts2 = [(0, kz), (sx * 0.035 * bs, kz + 0.018 * bs), (sx * 0.035 * bs, kz - 0.018 * bs)]
            if sx < 0: pts2 = pts2[::-1]
            to = flat_poly(pre + 'bow', pts2, surf_y, tm, coll, lift=0.006, thick=0.006, subdiv=3)
            outline(to, INKW * 0.6); _bind(to, arm, 'spine')
    if 'belt' in ex:
        bmat = toon(pre + 'belt', '#3a2618')
        bv, bf = [], []
        for j, z in enumerate((belt_z - 0.011 * bs, belt_z + 0.011 * bs)):
            a_, b_ = prof(z)
            for i in range(44):
                x, y = _se(-math.pi / 2 + 2 * math.pi * i / 44, a_ + 0.003, b_ + 0.003, n_se); bv.append(Vector((x, y, z)))
        bf = [(i, (i + 1) % 44, 44 + (i + 1) % 44, 44 + i) for i in range(44)]
        be = _obj(pre + 'belt', bv, bf, bmat, coll); thicken(be, 0.004, 1.0); outline(be, INKW * 0.6); _bind(be, arm, 'spine')
        bk = ellipsoid(pre + 'buckle', (0, surf_y(0, belt_z) - 0.008, belt_z), (0.016 * bs, 0.005, 0.013 * bs), toon(pre + 'gold', '#e8b84a'), coll, 12, 6)
        outline(bk, INKW * 0.5); _bind(bk, arm, 'spine')
    if 'badge' in ex and outer:
        x = (gap_fn(zcl - 0.1 * bs) + 0.05 * bs); z = zcl - 0.10 * bs
        pts2 = [(x + 0.02 * bs * math.sin(a), z + 0.022 * bs * math.cos(a) * (1 if i % 2 == 0 else 0.5) / (1 if i % 2 == 0 else 1)) for i, a in
                enumerate([2 * math.pi * j / 10 for j in range(10)])]
        pts2 = [(x + (0.022 if i % 2 == 0 else 0.010) * bs * math.sin(2 * math.pi * i / 10), z + (0.022 if i % 2 == 0 else 0.010) * bs * math.cos(2 * math.pi * i / 10))
                for i in range(10)][::-1]
        bo = flat_poly(pre + 'badge', pts2, lambda x_, z_: surf_y(x_, z_, 0.012 * bs + 0.007 * bs), toon(pre + 'gold', '#e8b84a'), coll, lift=0.003, thick=0.003, subdiv=3)
        outline(bo, INKW * 0.5); _bind(bo, arm, 'spine')
    if 'nametag' in ex:
        x = -(gap_fn(zcl - 0.11 * bs) + 0.045 * bs) if gap_fn else -0.05 * bs; z = zcl - 0.11 * bs
        g_ = (0.012 + 0.007) * bs if outer else 0.0
        pp = [(x - 0.026 * bs, z - 0.012 * bs), (x + 0.026 * bs, z - 0.012 * bs), (x + 0.026 * bs, z + 0.012 * bs), (x - 0.026 * bs, z + 0.012 * bs)][::-1]
        no = flat_poly(pre + 'nametag', pp, lambda x_, z_: surf_y(x_, z_, g_), toon(pre + 'tag', '#ffffff'), coll, lift=0.002, thick=0.002, subdiv=2)
        outline(no, INKW * 0.5); _bind(no, arm, 'spine')
        st = flat_poly(pre + 'tagstripe', [(p[0], p[1] * 0 + z + 0.006 * bs + (0.006 * bs if p[1] > z else 0)) for p in pp],
                       lambda x_, z_: surf_y(x_, z_, g_), toon(pre + 'tagb', '#2f6fd6'), coll, lift=0.0035, thick=0.0, subdiv=1)
        _bind(st, arm, 'spine')
    if 'pocketsq' in ex and gap_fn:
        x = gap_fn(zcl - 0.1 * bs) + 0.05 * bs; z = zcl - 0.105 * bs
        pp = [(x - 0.02 * bs, z), (x + 0.02 * bs, z), (x + 0.01 * bs, z + 0.02 * bs), (x - 0.012 * bs, z + 0.015 * bs)][::-1]
        po = flat_poly(pre + 'pocketsq', pp, lambda x_, z_: surf_y(x_, z_, 0.02 * bs), toon(pre + 'sq', col('tie', '#c0392b')), coll, lift=0.003, thick=0.002, subdiv=2)
        outline(po, INKW * 0.5); _bind(po, arm, 'spine')
    if 'flower' in ex and gap_fn:
        x = gap_fn(zcl - 0.08 * bs) + 0.04 * bs; z = zcl - 0.08 * bs
        fo = ellipsoid(pre + 'flower', (x, surf_y(x, z, 0.02 * bs) - 0.01, z), (0.016 * bs, 0.01, 0.016 * bs), toon(pre + 'fl', '#e8343a'), coll, 12, 6)
        outline(fo, INKW * 0.5); _bind(fo, arm, 'spine')
    if 'lanyard' in ex:
        pts = [Vector((0.045 * bs, surf_y(0.045 * bs, zcl - 0.01) - 0.004, zcl - 0.01)), Vector((0.02 * bs, surf_y(0.02 * bs, zcl - 0.12 * bs) - 0.005, zcl - 0.12 * bs))]
        tv, tf, _, _ = tube_vf(pts, 0.003, 6, 4); lo_ = _obj(pre + 'lanyard', tv, tf, toon(pre + 'lany', '#2f6fd6'), coll); _bind(lo_, arm, 'spine')
        z = zcl - 0.15 * bs; x = 0.02 * bs
        pp = [(x - 0.018 * bs, z - 0.024 * bs), (x + 0.018 * bs, z - 0.024 * bs), (x + 0.018 * bs, z + 0.024 * bs), (x - 0.018 * bs, z + 0.024 * bs)][::-1]
        idc = flat_poly(pre + 'idcard', pp, surf_y, toon(pre + 'idc', '#ffffff'), coll, lift=0.004, thick=0.002, subdiv=2)
        outline(idc, INKW * 0.5); _bind(idc, arm, 'spine')
    if 'skirt' in ex:
        sm = toon(pre + 'skirt', col('skirt', '#4f6d8f'))
        zt_ = z0 + 0.10 * bs; zb_ = z0 - 0.19 * bs
        sa, sb = prof(z0 + CRB)
        skw = lambda z: 1.0 + 0.5 * ((zt_ - z) / (zt_ - zb_)) ** 1.2
        sv, sf, _ = rbody_vf(2 * sa + 0.008, 2 * sb + 0.008, zt_ - zb_, zb_, rb=0, rt=0, n=n_se, taper=1.0, seg=44, rings=8,
                             cap_top=False, cap_bot=False, widen=skw)
        vols.append(lambda z: ((sa + 0.004 + 0.006) * skw(z), (sb + 0.004 + 0.006) * skw(z)) if zb_ <= z <= zt_ else None)
        so = _obj(pre + 'skirt', sv, sf, sm, coll); thicken(so, 0.006, 1.0); outline(so, INKW); _bind(so, arm, 'hips'); ch.parts['skirt'] = so
    if 'apron' in ex:
        am = toon(pre + 'apron', '#fbfbf8' if outfit != 'waiter' else '#f4f1ea')
        za, zb2 = belt_z, z0 - 0.17 * bs
        pp = [(-0.085 * bs, za), (0.085 * bs, za), (0.1 * bs, zb2), (-0.1 * bs, zb2)][::-1]
        ao = flat_poly(pre + 'apron', pp, lambda x, z: surf_y(x, max(z, z0 + 0.02), 0.012), am, coll, lift=0.004, thick=0.004, subdiv=4)
        outline(ao, INKW * 0.8); _bind(ao, arm, 'spine')
    if 'reflect' in ex and gap_fn:
        rm = flat(pre + 'refl', '#f6f2c8', 1.1)
        for z in (z0 + 0.1 * bs, z0 + 0.2 * bs):
            for sx in (1, -1):
                g1 = gap_fn(z) + 0.004; pp = [(sx * g1, z - 0.012 * bs), (sx * (g1 + 0.09 * bs), z - 0.012 * bs), (sx * (g1 + 0.09 * bs), z + 0.012 * bs), (sx * g1, z + 0.012 * bs)]
                if sx > 0: pp = pp[::-1]
                ro = flat_poly(pre + 'refl', pp, lambda x, z_: surf_y(x, z_, 0.019 * bs), rm, coll, lift=0.0025, thick=0.0, subdiv=2)
                _bind(ro, arm, 'spine')
    if 'necklace' in ex:
        pts = []
        for i in range(13):
            a = -1.2 + 2.4 * i / 12; x = 0.07 * bs * math.sin(a); z = zcl - 0.03 * bs - 0.04 * bs * math.cos(a) ** 2
            pts.append(Vector((x, surf_y(x, z) - 0.004, z)))
        nv, nf, _, _ = tube_vf(pts, 0.004, 6, 2); no_ = _obj(pre + 'necklace', nv, nf, toon(pre + 'pearl', '#fff8e8'), coll); _bind(no_, arm, 'spine')
    if 'backpack' in ex:
        bpm = toon(pre + 'backpack', col('backpack', '#e8343a'))
        bv, bf, _ = rbody_vf(W * 0.82, 0.10 * bs, H * 0.72, z0 + 0.06 * bs, rb=0.5, rt=0.7, n=3.0, seg=24, rings=10)
        bv = [v + Vector((0, D / 2 + 0.045 * bs, 0)) for v in bv]
        bo = _obj(pre + 'backpack', bv, bf, bpm, coll); outline(bo, INKW); _bind(bo, arm, 'spine'); ch.parts['backpack'] = bo
        for sx in (1, -1):
            x = sx * 0.06 * bs
            pts = [Vector((x, 0.02, zcl - 0.005)), Vector((x, surf_y(x, zcl - 0.04 * bs) - 0.004, zcl - 0.04 * bs)),
                   Vector((x * 1.25, surf_y(x * 1.25, z0 + 0.12 * bs) - 0.004, z0 + 0.12 * bs))]
            sv_, sf_, _, _ = tube_vf(pts, 0.006 * bs, 6, 4)
            so_ = _obj(pre + 'strap', sv_, sf_, bpm, coll); outline(so_, INKW * 0.5); _bind(so_, arm, 'spine')
    if 'placket' in ex:   # cardigan front: ink line down the centre + 3 buttons
        vz = zcl - 0.11 * bs
        pts = [Vector((0.0, surf_y(0.0, z_) - 0.0018, z_)) for z_ in [vz + (z0 + 0.02 * bs - vz) * i / 10 for i in range(11)]]
        tv, tf, _, _ = tube_vf(pts, 0.0026, 6, 2); _bind(_obj(pre + 'placket', tv, tf, flat('B2.strand', '#120e14'), coll), arm, 'spine')
        for i in range(3):
            z_ = vz - 0.035 * bs - i * 0.07 * bs; x_ = 0.016 * bs
            b = ellipsoid(pre + 'pbutton', (x_, surf_y(x_, z_) - 0.003, z_), (0.0075, 0.004, 0.0075), toon(pre + 'pbtn', '#f3ead8'), coll, 10, 5)
            outline(b, INKW * 0.4); _bind(b, arm, 'spine')
    if 'kerchief' in ex:  # chef neckerchief: tomato triangle under the chin with a knot
        km = toon(pre + 'kerchief', '#e5483a')
        pts2 = [(-0.07 * bs, zcl + 0.01 * bs), (0.07 * bs, zcl + 0.01 * bs), (0.0, zcl - 0.09 * bs)][::-1]
        ko = flat_poly(pre + 'kerchief', pts2, surf_y, km, coll, lift=0.004, thick=0.004, subdiv=4); outline(ko, INKW * 0.7); _bind(ko, arm, 'spine')
    if 'buttons2' in ex:  # chef double breasted
        bm_ = toon(pre + 'btn2', '#2a2a2e')
        for i in range(3):
            for sx in (1, -1):
                z = zcl - 0.09 * bs - i * 0.06 * bs; x = sx * 0.04 * bs
                b = ellipsoid(pre + 'button', (x, surf_y(x, z) - 0.003, z), (0.007 * bs, 0.004, 0.007 * bs), bm_, coll, 10, 5); _bind(b, arm, 'spine')
    # STICKY TALES print on the tee front
    if tee_brand:
        ch.brand = brand_print(pre + 'brand', surf_y, (0, zcl - 0.12 * bs), (0.05 if r5 else 0.034) * bs, coll, color='#fff1d0')
        _bind(ch.brand, arm, 'spine')
    # ------------------------------------------------------------------ head
    sv, sf = sphere_vf(56, 28)
    head = _obj(pre + 'skull', [hc + v * R for v in sv], sf, skin, coll)
    if MATCH['on']:
        so_ = outline(head, INKW * MATCH['head_ink'] * 1.35); vg = head.vertex_groups.new(name='inkw')
        for v in head.data.vertices:
            d_ = (v.co - hc) / R; w_ = 0.5 - 0.5 * d_.z + 0.25 * max(0.0, -d_.x)   # bottom + screen-right heavier
            vg.add([v.index], max(0.0, min(1.0, w_)), 'REPLACE')
        so_.vertex_group = 'inkw'; so_.thickness_vertex_group = MATCH['head_ink_low']
    else: outline(head, INKW * (2.7 if r5 else 1.25))
    _bind(head, arm, 'head'); ch.parts['skull'] = head; ch.skull = head
    if r6:   # bold ink NECK BORDER where the head meets the pill (visible from every angle), follows the body
        # per direction: walk down from the pill top to where the pill surface reaches the head sphere; the line follows
        # that true intersection (it dips lower at the front because the pill is shallower than it is wide), pushed
        # slightly outward so neither the head nor the pill buries it; width = the head outline width
        ring = []
        for i in range(73):
            th_ = -math.pi / 2 + 2 * math.pi * i / 72; ux, uy = math.cos(th_), math.sin(th_)
            zn = ztop; pt = None
            while zn > ztop - 0.3 * bs:
                a_, b_ = prof(zn); rh2 = R * R - (zn - hc.z) ** 2
                if a_ > 0 and rh2 > 0:
                    rp = 1.0 / (((abs(ux) / a_) ** n_se + (abs(uy) / b_) ** n_se) ** (1 / n_se))
                    if rp >= math.sqrt(rh2): pt = Vector((ux * rp, uy * rp, zn)); break
                zn -= 0.0015
            if pt is None: a_, b_ = prof(ztop - 0.1 * bs); pt = Vector((ux * a_, uy * b_, ztop - 0.1 * bs))
            ring.append(pt + Vector((ux, uy, 0)) * 0.006 + Vector((0, 0, -0.002)))
        ring = ring[:-1]
        for _ in range(14):   # smooth the stair-steps of the search (closed loop)
            ring = [(ring[i - 1] + ring[i] * 2 + ring[(i + 1) % len(ring)]) / 4 for i in range(len(ring))]
        ring = ring + ring[:3]   # overlap the seam (no cap tick at the front)
        ring = ring[36:] + ring[:36]   # seam at the back
        nv, nf, _, _ = tube_vf(ring, INKW * (MATCH['neck_ink'] if MATCH['on'] else 2.7) * 0.5, 10, 2)
        nk = _obj(pre + 'neckline', nv, nf, flat('B2.limb', '#0d0b10', 1.0), coll); _bind(nk, arm, 'spine'); ch.parts['neckline'] = nk
    (_build_face6 if r6 else _build_face)(ch, eyes, glasses, face_m, mouth_m, skin, INKW, expression)
    for o in list(ch.face_objs.values()): _bind(o, arm, 'head')
    if hair:
        hcol = colors.get('hair') or hair_color or P.get('hair_color', '#2a1a12')
        for o in (_build_hair5 if r5 else _build_hair)(ch, hair, hcol, INKW, under_hat=bool(hat)): _bind(o, arm, 'head')
    if hat:
        hatc = colors.get('hat') or hat_color
        for o in _build_hat(ch, hat, hatc, INKW, backwards_cap): _bind(o, arm, 'head')
    if 'veil' in ex:
        vm = toon(pre + 'veil', '#fbfbf8')
        vv, vf_ = sphere_vf(32, 16)
        pts = [hc + Vector((v.x * R * 1.12, v.y * R * 1.1 + 0.03, v.z * R * 1.15)) for v in vv]
        keep = [all((vv[i].y > 0.1 and vv[i].z > -0.95) for i in f) for f in vf_]
        vf_ = [f for f, k in zip(vf_, keep) if k]
        pts = [Vector((p.x, p.y, p.z - (0.25 * R * max(0, -((p.z - hc.z) / R)) ))) for p in pts]
        vo = _obj(pre + 'veil', pts, vf_, vm, coll); thicken(vo, 0.004, 1.0); outline(vo, INKW); _bind(vo, arm, 'head')
    # ------------------------------------------------------------------ limbs (skinned tubes) + hands + shoes
    dm = ch.dims
    for k, sx in (('L', 1), ('R', -1)):
        S, E, Wr = rest['S' + k], rest['E' + k], rest['W' + k]
        def _inside(v, m=0.0):
            ab = vol_ab(v.z)
            if not ab: return False
            return ((abs(v.x) / (ab[0] + 0.007 + m)) ** n_se + (abs(v.y) / (ab[1] + 0.007 + m)) ** n_se) < 1.0
        if r5 and not r6:
            # INK-LINE limbs: two straight rigid segments per limb (flat unlit black, uniform width) + a joint dot,
            # so elbows/knees bend as crisp angles instead of soft rubber curves
            lw = 0.0068 * max(0.85, bs); legw = 0.0074 * max(0.85, bs)
            A = rest['A' + k]
            S_in = S + Vector((-sx * 0.03 * bs, 0, 0))
            for seg_name, (pa, pb_), bn, rr_ in (('arm.%s.up' % k, (S_in, E), 'upperarm.' + k, lw), ('arm.%s.lo' % k, (E, Wr + Vector((0, 0, 0.01 * hs))), 'forearm.' + k, lw),
                                                 ('leg.%s.up' % k, (rest['H' + k] + Vector((0, 0, 0.05 * bs)), rest['K' + k]), 'thigh.' + k, legw),
                                                 ('leg.%s.lo' % k, (rest['K' + k], rest['A' + k]), 'shin.' + k, legw)):
                vs, fs, ss, br = tube_vf([pa, pb_], rr_, sides=8, per=6)
                o = _obj(pre + seg_name, vs, fs, limb_m, coll); _bind(o, arm, bn)
                if seg_name.endswith('up'):
                    qa = o.vertex_groups.new(name='qa')
                    qa.add([i for i, v in enumerate(vs) if not _inside(v, rr_ + 0.004) and (v - pa).length > 0.03], 1.0, 'REPLACE')
                ch.parts[seg_name] = o
            for jn, J, bn, rr_ in (('elbow', E, 'forearm.' + k, lw), ('knee', rest['K' + k], 'shin.' + k, legw)):
                jo = ellipsoid(pre + 'arm.%s.%s' % (k, jn) if jn == 'elbow' else pre + 'leg.%s.%s' % (k, jn), J, (rr_, rr_, rr_), limb_m, coll, 10, 6)
                _bind(jo, arm, bn)
        else:
            S_in = S + Vector((-sx * 0.03 * bs, 0, 0))
            vs, fs, ss, br = tube_vf([S_in, E, Wr + Vector((0, 0, 0.012 * hs))], dm['limb_r'], sides=10, per=(30 if r6 else 14), r_end=dm['limb_r'] * (0.82 if r6 else 1.0))
            o = _obj(pre + 'arm.' + k, vs, fs, limb_m, coll)
            e_s = br[1]
            bw_ = 0.17 if r6 else 0.07   # r6: long smooth arc through the elbow (no kink)
            wu = [1 - _sstep(e_s - bw_, e_s + bw_, s) for s in ss]
            _skin(o, arm, {'upperarm.' + k: wu, 'forearm.' + k: [1 - w for w in wu]})
            # QA weights: ignore the part buried in the torso
            # QA weights: skip the stretch that starts inside the torso at the shoulder pivot (inside at rest + 1.5 cm)
            s_in = max([s for v, s in zip(vs, ss) if _inside(v, dm['limb_r'] + 0.004)] + [0.0])
            qa = o.vertex_groups.new(name='qa'); qa.add([i for i, s in enumerate(ss) if s > s_in + 0.015 / (ua + fa)], 1.0, 'REPLACE')
            ch.parts['arm.' + k] = o
            Hp, Kn, A = rest['H' + k], rest['K' + k], rest['A' + k]
            vs, fs, ss, br = tube_vf([Hp + Vector((0, 0, 0.04 * bs)), Kn, A], dm['leg_r'], sides=10, per=(30 if r6 else 14), r_end=dm['leg_r'] * (0.82 if r6 else 1.0))
            o = _obj(pre + 'leg.' + k, vs, fs, limb_m, coll)
            e_s = br[1]
            bw_ = 0.16 if r6 else 0.06
            wu = [1 - _sstep(e_s - bw_, e_s + bw_, s) for s in ss]
            _skin(o, arm, {'thigh.' + k: wu, 'shin.' + k: [1 - w for w in wu]})
            qa = o.vertex_groups.new(name='qa'); qa.add([i for i, s in enumerate(ss) if s > 0.2], 1.0, 'REPLACE')
            ch.parts['leg.' + k] = o
        # mitten hand (palm faces the body, thumb forward)
        hr = dm['hand_r']
        hcen = Wr + Vector((0, 0, -hr * 0.95))
        if MATCH['on']:
            hr = MATCH['hand_r']; hcen = Wr + Vector((0, 0, -hr * 0.55))
            hand = ellipsoid(pre + 'hand.' + k, hcen, (hr * 0.95, hr * 1.0, hr * 1.05), limb_m, coll, 16, 10)
            _bind(hand, arm, 'hand.' + k); ch.parts['hand.' + k] = hand
            fl, fz = MATCH['foot']
            fv, ff, _, _ = tube_vf([A + Vector((0, 0.004, 0.012 * bs)), A + Vector((0, -0.006, -0.012 * bs)), A + Vector((0, -fl * bs, -0.016 * bs))], dm['leg_r'], 8, 6)
            so = _obj(pre + 'shoe.' + k, fv, ff, limb_m, coll); _bind(so, arm, 'foot.' + k); ch.parts['shoe.' + k] = so
            continue
        hand = ellipsoid(pre + 'hand.' + k, hcen, (hr * 0.52, hr * 0.78, hr * 1.0), skin, coll, 20, 12,
                         fn=lambda p, v: Vector((p.x, p.y * (1 + 0.15 * max(0, -v.z)), p.z)))
        outline(hand, INKW * (1.05 if r5 else 0.8))
        th = ellipsoid(pre + 'thumb.' + k, hcen + Vector((0, -hr * 0.72, hr * 0.25)), (hr * 0.3, hr * 0.32, hr * 0.5), skin, coll, 14, 8)
        th.data.transform(Matrix.Translation(hcen + Vector((0, -hr * 0.72, hr * 0.25))) @ Matrix.Rotation(-0.6, 4, 'X') @ Matrix.Translation(-(hcen + Vector((0, -hr * 0.72, hr * 0.25)))))
        outline(th, INKW * (0.9 if r5 else 0.7))
        _bind(hand, arm, 'hand.' + k); _bind(th, arm, 'hand.' + k)
        ch.parts['hand.' + k] = hand; ch.parts['thumb.' + k] = th
        # shoe
        sc_ = A + Vector((0, -0.028 * bs, -ankle + 0.034 * bs))
        def shoe_fn(p, v, bs=bs):
            return Vector((p.x, p.y, max(p.z, -0.032 * bs) + (0.006 * bs if v.y < -0.3 else 0)))
        so = ellipsoid(pre + 'shoe.' + k, sc_, (0.036 * bs, 0.072 * bs, 0.038 * bs), shoes_m, coll, 20, 12, fn=shoe_fn)
        outline(so, INKW * (1.1 if r5 else 0.9)); _bind(so, arm, 'foot.' + k); ch.parts['shoe.' + k] = so
    # ------------------------------------------------------------------ props
    for p in props:
        o = make_prop(ch, p)
        if o: ch.props[p] = o
    ch.stoop = P.get('stoop', 0.0)
    if r6:   # part-name aliases so code written against r5 limb names keeps working
        for k in ('L', 'R'):
            for lb in ('arm', 'leg'):
                if lb + '.' + k in ch.parts:
                    ch.parts.setdefault(lb + '.' + k + '.up', ch.parts[lb + '.' + k]); ch.parts.setdefault(lb + '.' + k + '.lo', ch.parts[lb + '.' + k])
    ch.face(None, **(expression or ch.face_default))
    TOON.clear(); TOON.update(_saved[0]); _STYLE.clear(); _STYLE.update(_saved[1])
    return ch


def _sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------------------------------------- brand print

def brand_print(name, surf, centre, size, coll, text='STICKY\nTALES', color='#fff1d0', font='/System/Library/Fonts/Supplemental/Arial Black.ttf'):
    """STICKY TALES text converted to a mesh and wrapped onto the shirt front (y = surf(x, z))."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.size = size; cu.space_line = 0.82
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    tmp = bpy.data.objects.new(name + '.tmp', cu); coll.objects.link(tmp)
    tmp.rotation_euler = (math.pi / 2, 0, 0); tmp.location = (centre[0], 0, centre[1])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); me.transform(tmp.matrix_world)
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    for v in me.vertices:
        v.co.y = surf(v.co.x, v.co.z) - 0.0035
    me.materials.clear(); me.materials.append(flat(name + '.m', color, 1.0))
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o

# ---------------------------------------------------------------------------------------------- face

def _on_head(ch, yaw, pitch, lift=0.0015):
    R = ch.R
    d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    return ch.head_c + d * (R + lift)


def _face_mesh(ch, name, centre, uv_sets, faces, mats, lift=0.0015, mat_idx=None):
    """uv_sets: {'Basis': [(u, v)...], key: [(u, v)...]} in metres on the face around centre (yaw, pitch)."""
    R = ch.R; y0, p0 = centre
    to3 = lambda u, v: _on_head(ch, y0 + u / R, p0 + v / R, lift)
    base = uv_sets['Basis']
    o = _obj(name, [to3(u, v) for u, v in base], faces, mats, ch.coll, smooth=False, mat_idx=mat_idx)
    o.shape_key_add(name='Basis')
    for k, uv in uv_sets.items():
        if k == 'Basis': continue
        kb = o.shape_key_add(name=k, from_mix=False)
        for i, (u, v) in enumerate(uv): kb.data[i].co = to3(u, v)
    return o


def _build_face6(ch, eyes, glasses, face_m, mouth_m, skin, INKW, expression):
    """r6 face (competitor study): white sclera circles with an ink ring and SMALL dot pupils; HEAVY upper eyelids that
    cut across the eye (default half-lid ~0.4 = deadpan); short thick angled brows; a SMALL mouth (flat by default);
    optional moustache, thin ring glasses, a sweat drop (ch.sweat, hidden; show for worried).
    Eye shape keys (via ch.face): blink (closed), half (sleepy/smug), wide (open, surprised), happy (curved closed lids)."""
    R = ch.R; s = R / 0.21; pre = ch.name + '.'
    ex_yaw, ex_p = 0.265, 0.07
    re = 0.0425 * s; N = 28
    white = flat('B2.sclera', '#ffffff', 1.0)
    lidfill = ch.parts.get('skull').data.materials[0] if ch.parts.get('skull') else skin
    circ = lambda r_: [(r_ * math.cos(2 * math.pi * i / N), r_ * math.sin(2 * math.pi * i / N)) for i in range(N)]
    style = getattr(ch, 'face_style', 'ring')
    dotstyle = style in ('dot', 'halfmoon', 'bean', 'brow', 'plain') + LID_STYLES
    V = LID_VARIANTS.get(style, LID_VARIANTS['lid'])
    for k, sx in (('L', 1), ('R', -1)) if dotstyle else ():
        # plain SOLID black eyes (no ring, no white): vertical ovals; halfmoon = flat-topped; bean = small ovals
        ru, rv = {'bean': (0.012, 0.016), 'plain': (0.012, 0.015), 'halfmoon': (0.02, 0.026)}.get(style, (0.0145, 0.022))
        if style in LID_STYLES: ru, rv = MATCH['eye'][0] * V['eye'][0], MATCH['eye'][1] * V['eye'][1]
        ru *= s; rv *= s; NN = 20
        def dk(fn): return [fn(math.cos(2 * math.pi * i / NN), math.sin(2 * math.pi * i / NN)) for i in range(NN)] + [fn(0, 0)]
        base_ = (lambda c_, sn: (ru * c_, min(rv * sn, 0.1 * rv) - 0.05 * rv)) if style == 'halfmoon' else (lambda c_, sn: (ru * c_, rv * sn))
        if style in LID_STYLES:
            # competitor eye: dark grey oval, top cut flat by a heavy lid bar that overhangs the eye on both sides
            CUT = dict(Basis=V['cut'], half=min(V['cut'] - 0.3, -0.05), blink=-0.62, wide=1.3, happy=-0.62, solid=V['cut'])
            cut_ = lambda c: (lambda c_, sn: (ru * c_, min(rv * sn, c * rv)))
            sets = {k_: dk(cut_(c)) for k_, c in CUT.items()}
            sets['happy'] = dk(lambda c_, sn: (ru * 1.5 * c_, 0.55 * rv * (1 - c_ * c_) - 0.25 * rv + 0.22 * rv * sn))
            cen = (sx * MATCH['eye_yaw'], MATCH['eye_p'])
            ch.face_objs['eye.dot.' + k] = _face_mesh(ch, pre + 'doteye.' + k, cen, sets, [(NN, i, (i + 1) % NN) for i in range(NN)], face_m, lift=0.0016)
            LT = MATCH['lid_t'] * s * V['lid']; LW = MATCH['lid_w'] * ru; MM = 10
            def bar(c, wf=1.0, arc=0.0):
                xs = [-1 + 2 * i / (MM - 1) for i in range(MM)]
                tl_ = V['lid_tilt'] * rv * sx
                return [(LW * wf * x, c * rv + LT * 0.35 + arc * rv * (1 - x * x) - 0.12 * rv * x * x - tl_ * x) for x in xs] + \
                       [(LW * wf * x, c * rv - LT * 0.65 + arc * rv * (1 - x * x) - 0.12 * rv * x * x - tl_ * x) for x in xs]
            bsets = {k_: bar(c) for k_, c in CUT.items()}
            bsets['wide'] = bar(1.25, 0.02); bsets['happy'] = bar(-0.2, 0.02)
            ch.face_objs['eye.lidline.' + k] = _face_mesh(ch, pre + 'lidbar.' + k, cen, bsets,
                                                          [(i, i + 1, MM + i + 1, MM + i) for i in range(MM - 1)], flat('M.lid', '#151116'), lift=0.0022)
            continue
        sets = {'Basis': dk(base_),
                'half': dk(lambda c_, sn: (ru * 1.05 * c_, min(rv * sn, -0.25 * rv if style == 'halfmoon' else 0.1 * rv) - 0.05 * rv)),
                'blink': dk(lambda c_, sn: (ru * 1.25 * c_, -0.3 * rv + 0.1 * rv * sn)),
                'wide': dk(lambda c_, sn: (ru * 1.3 * c_, rv * 1.3 * sn)),
                'happy': dk(lambda c_, sn: (ru * 1.6 * c_, 0.55 * rv * (1 - c_ * c_) - 0.25 * rv + 0.24 * rv * sn)),
                'solid': dk(base_)}
        ch.face_objs['eye.dot.' + k] = _face_mesh(ch, pre + 'doteye.' + k, (sx * (ex_yaw - 0.02), ex_p - 0.02), sets,
                                                  [(NN, i, (i + 1) % NN) for i in range(NN)], face_m, lift=0.0016)
    for k, sx in (('L', 1), ('R', -1)) if not dotstyle else ():
        c = (sx * ex_yaw, ex_p)
        disk = circ(re) + [(0.0, 0.0)]
        ch.face_objs['eye.sclera.' + k] = _face_mesh(ch, pre + 'sclera.' + k, c, {'Basis': disk, 'happy': [(u * 0.01, v * 0.01) for u, v in disk]}, [(N, i, (i + 1) % N) for i in range(N)], white, lift=0.0010)
        rf = [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]
        ch.face_objs['eye.ring.' + k] = _face_mesh(ch, pre + 'eyering.' + k, c, {'Basis': circ(re * 1.26) + circ(re), 'happy': [(u * 0.01, v * 0.01) for u, v in circ(re * 1.26) + circ(re)]}, rf, face_m, lift=0.0014)
        pr = 0.0135 * s
        pd = [(pr * math.cos(2 * math.pi * i / 12), -0.1 * re + pr * math.sin(2 * math.pi * i / 12)) for i in range(12)] + [(0.0, -0.1 * re)]
        sol = [(re * 0.98 * math.cos(2 * math.pi * i / 12), re * 1.02 * math.sin(2 * math.pi * i / 12)) for i in range(12)] + [(0.0, 0.0)]
        ch.face_objs['eye.pupil.' + k] = _face_mesh(ch, pre + 'pupil.' + k, c, {'Basis': pd, 'solid': sol, 'happy': [(u * 0.01, v * 0.01) for u, v in pd]}, [(12, i, (i + 1) % 12) for i in range(12)], face_m, lift=0.0016)
        M_ = 14; LT = 0.0136 * s
        def lid(y_c, arc=0.0, edge=False, tilt=0.0):
            yc = max(-re * 0.999, min(re * 0.999, y_c)); w = math.sqrt(max(1e-8, re * re - yc * yc)) + (0.004 * s if edge else 0.0005)
            top, bot = [], []
            for i in range(M_):
                x = -w + 2 * w * i / (M_ - 1); u = x / w
                ye = yc + arc * re * (1 - u * u) + tilt * re * u * sx
                if edge: top.append((x, ye + LT / 2)); bot.append((x, ye - LT / 2))
                else:
                    top.append((x, math.sqrt(max(0.0, re * re * 1.08 - x * x)) + 0.002 * s)); bot.append((x, ye))
            return top + bot
        cov = lambda c_: re * (1 - 2 * c_)
        for nm, edge, lift in (('lid', False, 0.0030), ('lidline', True, 0.0038)):
            sets = {'Basis': lid(cov(0.42), 0.0, edge, -0.06), 'half': lid(cov(0.62), 0.0, edge, -0.04),
                    'blink': lid(cov(0.98), 0.0, edge), 'wide': lid(cov(-0.15), 0.0, edge),
                    'happy': (lid(cov(0.62), 0.75, edge) if edge else [(u, v * 0.0 + cov(0.62) + 0.75 * re * (1 - (u / max(1e-6, re)) ** 2) if False else v) for u, v in lid(cov(1.2), 0.0, edge)])}
            fc = [(i, i + 1, M_ + i + 1, M_ + i) for i in range(M_ - 1)]
            ch.face_objs['eye.%s.%s' % (nm, k)] = _face_mesh(ch, pre + nm + '.' + k, c, sets, fc, face_m if edge else lidfill, lift=lift)
    # brows: short, thick, angled (inner end lower = deadpan)
    M_ = 8; bw, bt = 0.027 * s, 0.0184 * s
    bfac = {'brow': 1.75, 'bean': 0.7, 'dot': 0.9}.get(style, 1.0); bt *= bfac; bw *= (1.15 if style == 'brow' else 1.0)
    barc = 0.0
    if style in LID_STYLES: bw, bt, barc = MATCH['brow'][0] * s, MATCH['brow'][1] * s, MATCH['brow'][2] * s
    for k, sx in (('L', 1), ('R', -1)) if style != 'plain' else ():
        inner = lambda x: (-x * sx + 1) / 2
        def rib(fn):
            top, bot = [], []
            for i in range(M_):
                x = -1 + 2 * i / (M_ - 1); c_ = fn(x); t = bt * (1 - 0.35 * x * x)
                c_ += barc * (1 - x * x)
                top.append((bw * x, c_ + t / 2)); bot.append((bw * x, c_ - t / 2))
            return top + bot
        bt_ = V['brow_tilt'] * s if style in LID_STYLES else 0.0; bh_ = V['brow_h'] if style in LID_STYLES else 0.0
        sets = {'Basis': rib(lambda x: -0.006 * s * inner(x) + bt_ * inner(x)), 'up': rib(lambda x: 0.016 * s - 0.002 * s * inner(x)),
                'angry': rib(lambda x: -0.02 * s * inner(x) + 0.004 * s), 'sad': rib(lambda x: 0.016 * s * inner(x) - 0.002 * s)}
        bcen = (sx * MATCH['eye_yaw'], MATCH['eye_p'] + MATCH['brow_dp'] + bh_) if style in LID_STYLES else (sx * (ex_yaw + 0.02), ex_p + (0.2 if dotstyle else 0.29))
        ch.face_objs['brow.' + k] = _face_mesh(ch, pre + 'brow.' + k, bcen, sets,
                                               [(i, i + 1, M_ + i + 1, M_ + i) for i in range(M_ - 1)], face_m)
    # mouth: SMALL (flat line default); smile = small smirk, open/o = small o, frown, grin
    M_ = 14; mw = 0.024 * s; th = 0.0062 * s
    if style in LID_STYLES: mw, th = MATCH['mouth_w'] * s, MATCH['mouth_t'] * s
    MP = MATCH['mouth_p'] if style in LID_STYLES else -0.33
    def mouth(width, curve, top_fn, bot_fn, skew=0.0):
        top, bot = [], []
        for i in range(M_):
            x = -1 + 2 * i / (M_ - 1); c_ = curve * x * x + skew * x
            top.append((width * x, c_ + top_fn(x))); bot.append((width * x, c_ + bot_fn(x)))
        return top + bot
    ln = lambda x: th / 2 * (1 - 0.4 * x ** 4)
    sets = {'Basis': mouth(mw, 0.0, ln, lambda x: -ln(x)),
            'smile': mouth(mw * 1.15, (MATCH['smile_c'] if style in LID_STYLES else 0.004) * s, ln, lambda x: -ln(x), skew=0.004 * s),
            'open': mouth(mw * 1.15, 0.0, lambda x: 0.012 * s * math.sqrt(max(0, 1 - x * x)) + th / 2, lambda x: -0.026 * s * math.sqrt(max(0, 1 - x * x)) - th / 2),
            'o': mouth(mw * 0.45, 0.0, lambda x: 0.009 * s * math.sqrt(max(0, 1 - x * x)) + 0.001, lambda x: -0.009 * s * math.sqrt(max(0, 1 - x * x)) - 0.001),
            'frown': mouth(mw, -0.007 * s, ln, lambda x: -ln(x)),
            'grin': mouth(mw * 2.1, 0.003 * s, lambda x: th / 2 + 0.004 * s * (1 - x ** 8), lambda x: -0.026 * s * (1 - x ** 8) ** 0.5 - th / 2)}
    ch.face_objs['mouth'] = _face_mesh(ch, pre + 'mouth', (0.0, MP), sets, [(i, i + 1, M_ + i + 1, M_ + i) for i in range(M_ - 1)], mouth_m)
    # teeth (shown by the 'grin' key): white block inside the grin + an ink tooth grid (competitor teeth grit / grin)
    gw, gc = mw * 2.1, 0.003 * s
    top_y = lambda x: gc * x * x + 0.0035 * s * (1 - x ** 8)
    bot_y = lambda x: gc * x * x - 0.024 * s * (1 - x ** 8) ** 0.5
    tb = mouth(1e-4, 0.0, lambda x: 0.0, lambda x: -1e-5)
    tg = [(gw * 0.86 * x, top_y(x * 0.86)) for x in [-1 + 2 * i / (M_ - 1) for i in range(M_)]] + \
         [(gw * 0.86 * x, bot_y(x * 0.86)) for x in [-1 + 2 * i / (M_ - 1) for i in range(M_)]]
    ch.face_objs['mouth.teeth'] = _face_mesh(ch, pre + 'teeth', (0.0, MP), {'Basis': tb, 'grin': tg},
                                             [(i, i + 1, M_ + i + 1, M_ + i) for i in range(M_ - 1)], flat('B2.teeth', '#ffffff', 1.0), lift=0.0019)
    gl = []   # horizontal gap + 3 vertical gaps as one ribbon strip set (4 quads)
    lw_ = 0.0016 * s; midy = lambda x: (top_y(x) + bot_y(x)) / 2
    quads = [(-gw * 0.8, gw * 0.8, None)] + [(gw * u - lw_, gw * u + lw_, u) for u in (-0.42, 0.0, 0.42)]
    vb, vg, fq = [], [], []
    for x0, x1, u in quads:
        if u is None: pts = [(x0, midy(0) + lw_), (x1, midy(0) + lw_), (x1, midy(0) - lw_), (x0, midy(0) - lw_)]
        else: pts = [(x0, top_y(u)), (x1, top_y(u)), (x1, bot_y(u)), (x0, bot_y(u))]
        n0 = len(vg); vg += pts; vb += [(0.0, 0.0)] * 4; fq.append((n0, n0 + 1, n0 + 2, n0 + 3))
    ch.face_objs['mouth.teethline'] = _face_mesh(ch, pre + 'teethline', (0.0, MP), {'Basis': vb, 'grin': vg}, fq, face_m, lift=0.0022)
    if getattr(ch, 'moustache', False):
        top, bot = [], []
        for i in range(20):   # bold handlebar: thick middle, ends curling up
            x = -1 + 2 * i / 19; t = 0.019 * s * (1 - x * x) ** 0.45 + 0.004 * s; c_ = -0.006 * s * x * x + 0.016 * s * abs(x) ** 5
            top.append((0.055 * s * x, c_ + t * 0.45)); bot.append((0.055 * s * x, c_ - t * 0.55))
        ch.face_objs['x.moustache'] = _face_mesh(ch, pre + 'moustache', (0.0, -0.205), {'Basis': top + bot}, [(i, i + 1, 20 + i + 1, 20 + i) for i in range(19)], face_m, lift=0.0022)
    if glasses:   # thin black rings around the eyes + bridge
        gm = flat('B2.glassframe', '#141016'); rr = re * 1.3
        if style in LID_STYLES: rr = 0.05 * s; ex_yaw = MATCH['eye_yaw']; ex_p = MATCH['eye_p'] - 0.01
        for k, sx in (('L', 1), ('R', -1)):
            rf = [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]
            ch.face_objs['x.glasses.' + k] = _face_mesh(ch, pre + 'glasses.' + k, (sx * ex_yaw, ex_p), {'Basis': circ(rr * 1.09) + circ(rr)}, rf, gm, lift=0.007)
        br = [_on_head(ch, -(ex_yaw - rr / R), ex_p + 0.01, 0.008), _on_head(ch, 0, ex_p + 0.03, 0.011), _on_head(ch, ex_yaw - rr / R, ex_p + 0.01, 0.008)]
        tv, tf, _, _ = tube_vf(br, 0.0024 * s, 6, 4); ch.face_objs['x.glasses.bridge'] = _obj(pre + 'glasses.bridge', tv, tf, gm, ch.coll)
    # sweat drop at the temple (hidden; ch.sweat.hide_render = False for worried beats)
    c = ch.head_c + Vector((math.sin(-0.85) * math.cos(0.45), -math.cos(-0.85) * math.cos(0.45), math.sin(0.45))) * (R + 0.012 * s)
    sd = ellipsoid(pre + 'sweat', c, (0.012 * s, 0.008 * s, 0.017 * s), toon(pre + 'sweatm', '#8fd3ff'), ch.coll, 14, 8,
                   fn=lambda p_, v: Vector((p_.x * (1 - 0.6 * max(0, v.z)), p_.y * (1 - 0.6 * max(0, v.z)), p_.z)))
    outline(sd, INKW * 0.6); sd.hide_render = True; ch.sweat = sd; ch.face_objs['x.sweat'] = sd


def _build_face(ch, eyes, glasses, face_m, mouth_m, skin, INKW, expression):
    R = ch.R; s = R / 0.21; pre = ch.name + '.'
    # ---- eyes: disk (rim N + centre), shape keys blink / half / wide / happy
    N = 20
    ex_yaw, ex_p = 0.30, 0.10
    B = 1.0 if not getattr(ch, 'r5', False) else 1.0
    ru, rv = (0.018 * s, 0.026 * s) if eyes == 'dot' else (0.012 * s, 0.014 * s)
    if getattr(ch, 'r5', False):
        ru, rv = ((0.035 * s, 0.051 * s) if eyes == 'dot' else (0.022 * s, 0.025 * s)); ex_yaw = 0.34
    if eyes == 'ring':
        ex_yaw = 0.33
    def disk(fn):
        pts = [fn(math.cos(2 * math.pi * i / N), math.sin(2 * math.pi * i / N)) for i in range(N)]
        return pts + [fn(0, 0)]
    faces = [(N, i, (i + 1) % N) for i in range(N)]
    for k, sx in (('L', 1), ('R', -1)):
        sets = {
            'Basis': disk(lambda c, sn: (ru * c, rv * sn)),
            'blink': disk(lambda c, sn: (ru * 1.15 * c, -0.35 * rv + 0.07 * rv * sn)),
            'half': disk(lambda c, sn: (ru * c, min(rv * sn, 0.12 * rv) - 0.1 * rv)),
            'wide': disk(lambda c, sn: (1.3 * ru * c, 1.3 * rv * sn)),
            'happy': disk(lambda c, sn: (ru * 1.2 * c, 0.42 * rv * (1 - c * c) - 0.2 * rv + 0.1 * rv * sn)),
        }
        o = _face_mesh(ch, pre + 'eye.' + k, (sx * ex_yaw, ex_p), sets, faces, face_m)
        ch.face_objs['eye.' + k] = o
        if eyes == 'ring':
            # white sclera disc with an ink ring (competitor's round-eye look; pupil = the dot mesh above)
            rr = 0.036 * s * (1.12 if getattr(ch, 'r5', False) else 1.0)
            sc = _face_mesh(ch, pre + 'sclera.' + k, (sx * ex_yaw, ex_p),
                            {'Basis': disk(lambda c, sn: (rr * c, rr * sn))}, faces, skin, lift=0.0008)
            rw = 1.30 if getattr(ch, 'r5', False) else 1.18
            ring_out = [(rr * rw * math.cos(2 * math.pi * i / 28), rr * rw * math.sin(2 * math.pi * i / 28)) for i in range(28)]
            ring_in = [(rr * math.cos(2 * math.pi * i / 28), rr * math.sin(2 * math.pi * i / 28)) for i in range(28)]
            rf = [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)]
            rg = _face_mesh(ch, pre + 'eyering.' + k, (sx * ex_yaw, ex_p), {'Basis': ring_out + ring_in}, rf, face_m, lift=0.0012)
            ch.face_objs['ring.' + k] = rg; ch.face_objs['sclera.' + k] = sc
    # ---- brows: ribbon 2 x M; keys up / angry / sad
    M_ = 10; bw = 0.032 * s; bt = 0.0075 * s
    if getattr(ch, 'r5', False): bw, bt = 0.034 * s, 0.021 * s     # thick short brows
    for k, sx in (('L', 1), ('R', -1)):
        def ribbon(fn):
            top, bot = [], []
            for i in range(M_):
                x = -1 + 2 * i / (M_ - 1); u = bw * x
                c = fn(x); t = bt * (1 - 0.45 * x * x)
                top.append((u, c + t / 2)); bot.append((u, c - t / 2))
            return top + bot
        inner = lambda x: (-x * sx + 1) / 2   # 1 at the inner (nose) end
        sets = {'Basis': ribbon(lambda x: 0.006 * s * (1 - x * x)),
                'up': ribbon(lambda x: 0.006 * s * (1 - x * x) + 0.016 * s),
                'angry': ribbon(lambda x: 0.004 * s * (1 - x * x) - 0.016 * s * inner(x) + 0.004 * s),
                'sad': ribbon(lambda x: 0.004 * s * (1 - x * x) + 0.014 * s * inner(x) - 0.002 * s)}
        fcs = [(i, i + 1, M_ + i + 1, M_ + i) for i in range(M_ - 1)]
        o = _face_mesh(ch, pre + 'brow.' + k, (sx * (0.33 if getattr(ch, 'r5', False) else 0.30), ex_p + (0.47 if getattr(ch, 'r5', False) else (0.30 if eyes == 'dot' else 0.33))), sets, fcs, face_m)
        ch.face_objs['brow.' + k] = o
    # ---- mouth: ribbon 2 x M; keys smile / open / o / frown / grin
    M_ = 16; mw = 0.036 * s * (1.25 if getattr(ch, 'r5', False) else 1.0)
    def mouth(width, curve, top_fn, bot_fn):
        top, bot = [], []
        for i in range(M_):
            x = -1 + 2 * i / (M_ - 1); u = width * x; c = curve * x * x
            top.append((u, c + top_fn(x))); bot.append((u, c + bot_fn(x)))
        return top + bot
    th = 0.0032 * s * (3.4 if getattr(ch, 'r5', False) else 1.0)
    line = lambda x: th * (1 - 0.5 * x ** 4)
    sets = {'Basis': mouth(mw, 0.008 * s, lambda x: line(x), lambda x: -line(x)),
            'smile': mouth(mw * 1.25, 0.02 * s, lambda x: line(x), lambda x: -line(x) - 0.004 * s * (1 - x * x)),
            'open': mouth(mw * 0.95, 0.008 * s, lambda x: line(x) + 0.004 * s * (1 - x * x), lambda x: -line(x) - 0.034 * s * (1 - x * x) ** 0.8),
            'o': mouth(mw * 0.42, 0.0, lambda x: 0.02 * s * math.sqrt(max(0, 1 - x * x)) + 0.001, lambda x: -0.02 * s * math.sqrt(max(0, 1 - x * x)) - 0.001),
            'frown': mouth(mw * 0.9, -0.016 * s, lambda x: line(x), lambda x: -line(x)),
            'grin': mouth(mw * 1.35, 0.02 * s, lambda x: line(x) + 0.004 * s, lambda x: -line(x) - 0.04 * s * (1 - x * x) ** 0.7)}
    fcs = [(i, i + 1, M_ + i + 1, M_ + i) for i in range(M_ - 1)]
    o = _face_mesh(ch, pre + 'mouth', (0.0, -0.36), sets, fcs, mouth_m)
    ch.face_objs['mouth'] = o
    if getattr(ch, 'r5', False):
        # thick upper-lid line over each eye (smug half-lid / blink / wide / happy follow the eye shape keys)
        rvl = rv if eyes == 'dot' else 0.036 * s * 1.12 * 1.15
        rul = ru * 1.35 if eyes == 'dot' else rvl
        LT = 0.011 * s
        def lid(fn):
            top, bot = [], []
            for i in range(12):
                x = -1 + 2 * i / 11; c = fn(x)
                top.append((rul * x, c + LT / 2)); bot.append((rul * x, c - LT / 2))
            return top + bot
        lf = [(i, i + 1, 12 + i + 1, 12 + i) for i in range(11)]
        for k, sx in (('L', 1), ('R', -1)):
            ex_c = (sx * (0.33 if eyes == 'ring' else ex_yaw), ex_p)
            sets = {'Basis': lid(lambda x: rvl * 0.92 * math.sqrt(max(0.0, 1 - x * x)) * 0.25 + rvl * 0.78 + 0.0 * x),
                    'half': lid(lambda x: (0.05 if eyes == 'dot' else 0.25) * rvl + 0.002 * s * x * sx),
                    'blink': lid(lambda x: -0.33 * rvl if eyes == 'dot' else -0.05 * rvl),
                    'wide': lid(lambda x: rvl * 1.25 + 0.006 * s),
                    'happy': lid(lambda x: 0.1 * rvl + 0.3 * rvl * (1 - x * x))}
            if eyes == 'dot':  # dot eyes: the lid only shows when it closes in (hidden above the eye at rest)
                sets['Basis'] = lid(lambda x: rvl * 0.93 + 0.004 * s * (1 - x * x))   # bold upper-lid line always on the eye top
            ch.face_objs['eye.lid.' + k] = _face_mesh(ch, pre + 'lid.' + k, ex_c, sets, lf, face_m, lift=0.0019)
        if getattr(ch, 'moustache', False):
            def tache():
                top, bot = [], []
                for i in range(16):
                    x = -1 + 2 * i / 15; th_ = 0.016 * s * (1 - x * x) ** 0.6 + 0.003 * s
                    c = -0.004 * s * x * x
                    top.append((0.05 * s * x, c + th_ * 0.4)); bot.append((0.05 * s * x, c - th_ * 0.6 - 0.006 * s * x ** 4))
                return top + bot
            mf = [(i, i + 1, 16 + i + 1, 16 + i) for i in range(15)]
            ch.face_objs['x.moustache'] = _face_mesh(ch, pre + 'moustache', (0.0, -0.22), {'Basis': tache()}, mf, face_m, lift=0.0022)
    # glasses: two ink rings + bridge, slightly off the face
    if glasses:
        gm = flat('B2.glassframe', '#141016')
        rr = 0.044 * s
        gw = 1.22 if getattr(ch, 'r5', False) else 1.14
        for k, sx in (('L', 1), ('R', -1)):
            ring_out = [(rr * gw * math.cos(2 * math.pi * i / 28), rr * gw * math.sin(2 * math.pi * i / 28)) for i in range(28)]
            ring_in = [(rr * math.cos(2 * math.pi * i / 28), rr * math.sin(2 * math.pi * i / 28)) for i in range(28)]
            rf = [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)]
            g = _face_mesh(ch, pre + 'glasses.' + k, (sx * 0.33, ex_p), {'Basis': ring_out + ring_in}, rf, gm, lift=0.006)
            ch.face_objs['glasses.' + k] = g
        br = [Vector(_on_head(ch, sx * (0.33 - rr * 1.1 / R), ex_p + 0.01, 0.007)) for sx in (-1, 0, 1)]
        br[1] = _on_head(ch, 0, ex_p + 0.03, 0.01)
        tv, tf, _, _ = tube_vf(br, 0.0028 * s, 6, 4)
        ch.face_objs['glasses.bridge'] = _obj(ch.name + '.glasses.bridge', tv, tf, gm, ch.coll)
    for key in list(ch.face_objs):
        if key.startswith(('glasses', 'ring', 'sclera')):
            ch.face_objs['x.' + key] = ch.face_objs.pop(key)

# ---------------------------------------------------------------------------------------------- hair / hats

def _shell(ch, name, thick_fn, mat, INKW, scale=(1, 1, 1), seg=128, ring=64, base=0.965):
    """Closed sculpted shell around the head: radius = R*base + thick_fn(d) (d = unit direction). Where thick_fn
    is ~0 the shell sinks under the skin, so one mesh gives a smooth hairline with an inked silhouette."""
    vs, fs = sphere_vf(seg, ring); R = ch.R; hc = ch.head_c
    out = []
    for d in vs:
        t = thick_fn(d)
        out.append(hc + Vector((d.x * scale[0], d.y * scale[1], d.z * scale[2])) * (R * base + t))
    o = _obj(ch.name + '.' + name, out, fs, mat, ch.coll)
    outline(o, INKW)
    return o


def _build_hair(ch, style, color, INKW, under_hat=False):
    R = ch.R; m = toon(ch.name + '.hairm', color); out = []
    front = lambda d: _sstep(0.1, -0.85, d.y)        # 1 at the face side
    T = 0.07 * R / 0.21 * (0.5 if under_hat else 1.0)
    if style == 'sidepart':
        sw = Vector((0.28, -0.52, 0.8)).normalized()
        def f(d):
            cut = 0.28 + 0.26 * front(d) - 0.55 * (1 - front(d)) * _sstep(-0.1, 0.9, d.y)
            m_ = _sstep(cut - 0.03, cut + 0.03, d.z)
            swoop = math.exp(-((d - sw).length ** 2) / 0.09)
            part = 1 - 0.35 * math.exp(-((d.x + 0.32) ** 2) / 0.004) * _sstep(0.2, 0.6, d.z)
            return m_ * (T * 0.45 + T * 1.7 * swoop) * part
        out.append(_shell(ch, 'hair', f, m, INKW))
    elif style == 'buzz':
        def f(d):
            cut = 0.2 + 0.28 * front(d) - 0.45 * (1 - front(d)) * _sstep(-0.1, 0.9, d.y)
            return _sstep(cut - 0.03, cut + 0.03, d.z) * T * 0.38
        out.append(_shell(ch, 'hair', f, m, INKW))
    elif style in ('curls', 'spiky'):
        def f(d):
            cut = 0.12 + 0.32 * front(d) - 0.45 * (1 - front(d)) * _sstep(-0.1, 0.9, d.y)
            m_ = _sstep(cut - 0.05, cut + 0.05, d.z)
            th = math.atan2(d.y, d.x); ph = math.acos(max(-1, min(1, d.z)))
            if style == 'curls':
                bump = 0.5 + 0.5 * math.sin(11 * th) * math.sin(9 * ph)
                return m_ * (T * 0.6 + T * 0.75 * bump ** 2)
            spike = max(0.0, math.sin(6 * th + 1.0) * math.sin(7 * ph)) ** 3
            return m_ * (T * 0.5 + T * 0.9 * spike * _sstep(0.0, 0.6, d.z + 0.3 * front(d)))
        out.append(_shell(ch, "hair", f, m, INKW, seg=144, ring=72))
    elif style in ('bob', 'long'):
        low = -0.45 if style == 'bob' else -0.95
        def f(d):
            cut = 0.36 * front(d) + (1 - front(d)) * low
            if front(d) > 0.5 and d.z < 0.36: cut = 0.36  # fringe edge
            m_ = _sstep(cut - 0.04, cut + 0.04, d.z)
            face = _sstep(-0.35, -0.75, d.y) * _sstep(0.45, 0.2, abs(d.x)) * _sstep(0.42, 0.3, d.z)
            m_ *= (1 - face)
            return m_ * (T * 0.7 + T * 0.6 * max(0.0, -d.z + 0.3))
        out.append(_shell(ch, "hair", f, m, INKW))
    elif style == 'bun':
        def f(d):
            cut = 0.2 + 0.26 * front(d) - 0.45 * (1 - front(d)) * _sstep(-0.1, 0.9, d.y)
            return _sstep(cut - 0.04, cut + 0.04, d.z) * T * 0.5
        out.append(_shell(ch, 'hair', f, m, INKW))
        c = ch.head_c + Vector((0, 0.45, 0.8)).normalized() * R * 1.08
        b = ellipsoid(ch.name + '.bun', c, (0.36 * R, 0.33 * R, 0.33 * R), m, ch.coll, 24, 12)
        outline(b, INKW); out.append(b)
    elif style == 'bald_sides':
        def f(d):
            band = _sstep(-0.42, -0.34, d.z) * _sstep(0.30, 0.22, d.z) * _sstep(-0.42, -0.30, d.y)   # neat horseshoe, ear level round the back
            return band * T * 0.62
        out.append(_shell(ch, 'hair', f, m, INKW))
    return out


def _strand(ch, name, dirs, f, mat, r=0.0036):
    """an ink line drawn ON the hair cap through unit directions (smooth NURBS-ish polyline)."""
    R = ch.R; pts = []
    for a, b in zip(dirs, dirs[1:]):
        for i in range(8):
            d = Vector(a).normalized().lerp(Vector(b).normalized(), i / 8).normalized()
            pts.append(ch.head_c + d * (R * 0.965 + f(d) + 0.0018))
    d = Vector(dirs[-1]).normalized(); pts.append(ch.head_c + d * (R * 0.965 + f(d) + 0.0018))
    tv, tf, _, _ = tube_vf(pts, r * R / 0.21, 6, 2, r_end=r * 0.4 * R / 0.21)
    return _obj(ch.name + '.' + name, tv, tf, mat, ch.coll)


def _build_hair5(ch, style, color, INKW, under_hat=False):
    """r5 hair: a SMOOTH cap hugging the top of the head in one flat colour + 2-3 ink strand lines (no lumps)."""
    R = ch.R; m = toon(ch.name + '.hairm', color); ink = flat('B2.strand', '#120e14'); out = []
    front = lambda d: _sstep(0.1, -0.85, d.y)
    T = 0.042 * R / 0.21
    def cap(cut_front, cut_side, cut_back, edge=0.035):
        def f(d):
            fr = front(d); bk = _sstep(-0.1, 0.9, d.y)
            cut = cut_side + (cut_front - cut_side) * fr + (cut_back - cut_side) * bk
            return _sstep(cut - edge, cut + edge, d.z) * T * (0.85 + 0.15 * max(0.0, d.z))
        return f
    if style == 'bald_sides':
        def f(d): return _sstep(-0.42, -0.34, d.z) * _sstep(0.30, 0.22, d.z) * _sstep(-0.42, -0.30, d.y) * T * 0.9
        out.append(_shell(ch, 'hair', f, m, INKW))
        for sx in (1, -1):
            out.append(_strand(ch, 'strand', [(sx * 0.9, 0.0, 0.08), (sx * 0.75, 0.55, 0.1)], f, ink))
        return out
    if style == 'bob':
        f0 = cap(0.58 if getattr(ch, 'r6', False) else 0.42, MATCH['bob_side'] if MATCH['on'] else -0.42, -0.5)
        def f(d):
            face = _sstep(-0.35, -0.75, d.y) * _sstep(0.45, 0.2, abs(d.x)) * _sstep(0.42, 0.3, d.z)
            return f0(d) * (1 - face) * (1 + 0.35 * max(0.0, -d.z + 0.1))
    elif style in ('crop', 'pigtails', 'spiky'):
        f = cap(0.62 if getattr(ch, 'r6', False) else 0.52, 0.22, -0.2)
    elif style == 'quiff':
        f = cap(0.55, 0.15, -0.35)
    elif style == 'pony':
        f0p = cap(0.5, 0.05, -0.4)
        def f(d): return f0p(d) * (1 + 0.25 * max(0.0, d.y))
    else:  # sidepart, bun
        f = cap(0.6 if getattr(ch, 'r6', False) else 0.46, 0.2, -0.3)
    out.append(_shell(ch, 'hair', f, m, INKW))
    if under_hat: return out
    if MATCH['on'] and MATCH.get('tuft') and style == 'sidepart':   # competitor: one curled tuft sticking up off the crown
        pts = [ch.head_c + Vector((0.0, -0.05 * R, 0.0)) + Vector((0.2 * t * t * R, -0.05 * t * R, (0.98 + 0.45 * t) * R)) for t in [i / 8 for i in range(9)]]
        tv, tf, _, _ = tube_vf(pts, 0.075 * R, 10, 3, r_end=0.008 * R); o = _obj(ch.name + '.tuft', tv, tf, m, ch.coll); outline(o, INKW * 1.2); out.append(o)
    hm = toon(ch.name + '.hairm', color)
    if style == 'quiff':   # OUR hero: a big forward wave swept off the brow to screen-left, plus one back flick
        pts = [ch.head_c + Vector(((0.25 - 0.75 * t + 0.2 * t * t) * R, (0.1 - 0.75 * t) * R, (0.9 + 0.42 * math.sin(math.pi * t * 0.85)) * R)) for t in [i / 12 for i in range(13)]]
        tv, tf, _, _ = tube_vf(pts, 0.26 * R, 14, 3, r_end=0.05 * R); o = _obj(ch.name + '.quiff', tv, tf, hm, ch.coll); outline(o, INKW * 1.2); out.append(o)
        pts = [ch.head_c + Vector((0.3 * R + 0.25 * t * R, 0.55 * R + 0.25 * t * R, (0.8 + 0.18 * t - 0.25 * t * t) * R)) for t in [i / 8 for i in range(9)]]
        tv, tf, _, _ = tube_vf(pts, 0.07 * R, 10, 3, r_end=0.01 * R); o = _obj(ch.name + '.flick', tv, tf, hm, ch.coll); outline(o, INKW); out.append(o)
        out.append(_strand(ch, 'strand', [(0.1, -0.5, 0.86), (0.5, -0.4, 0.76)], f, ink))
        out.append(_strand(ch, 'strand', [(0.15, 0.0, 0.99), (0.6, 0.15, 0.78)], f, ink))
        return out
    if style == 'pony':    # high ponytail with a lemon scrunchie + a side-swept fringe line
        top = ch.head_c + Vector((0.55, 0.45, 0.72)).normalized() * R * 1.02
        sc = ellipsoid(ch.name + '.scrunchie', top, (0.16 * R, 0.12 * R, 0.16 * R), toon(ch.name + '.scrm', '#ffd85c'), ch.coll, 16, 8); outline(sc, INKW * 0.8); out.append(sc)
        pts = [top + Vector(((0.12 + 0.5 * t) * R, (0.1 + 0.25 * t) * R, (0.08 + 0.25 * math.sin(math.pi * t) - 0.85 * t * t) * R)) for t in [i / 10 for i in range(11)]]
        tv, tf, _, _ = tube_vf(pts, 0.2 * R, 12, 3, r_end=0.04 * R); o = _obj(ch.name + '.pony', tv, tf, hm, ch.coll); outline(o, INKW * 1.1); out.append(o)
        out.append(_strand(ch, 'strand', [(-0.55, -0.55, 0.62), (0.0, -0.45, 0.9), (0.35, 0.3, 0.9)], f, ink))
        out.append(_strand(ch, 'strand', [(0.5, -0.4, 0.76), (0.62, 0.3, 0.73)], f, ink))
        return out
    if style == 'spiky':   # OUR kid: three short rounded spikes on the crown
        for i, (ax, ay, lean) in enumerate(((-0.35, -0.15, -0.35), (0.0, -0.05, 0.0), (0.35, -0.15, 0.35))):
            b = ch.head_c + Vector((ax, ay, 0.92)).normalized() * R * 0.98
            pts = [b + Vector((lean * t * 0.6 * R, -0.08 * t * R, (0.42 - 0.08 * abs(lean) * 3) * t * R)) for t in [j / 6 for j in range(7)]]
            tv, tf, _, _ = tube_vf(pts, 0.16 * R, 10, 3, r_end=0.015 * R); o = _obj(ch.name + '.spike', tv, tf, hm, ch.coll); outline(o, INKW); out.append(o)
        out.append(_strand(ch, 'strand', [(-0.2, -0.6, 0.78), (0.15, -0.68, 0.7)], f, ink))
        return out
    if style == 'sidepart':
        out.append(_strand(ch, 'strand', [(-0.32, -0.25, 0.92), (0.15, -0.55, 0.82), (0.55, -0.5, 0.67)], f, ink))
        out.append(_strand(ch, 'strand', [(-0.3, 0.05, 0.95), (0.25, -0.2, 0.92), (0.72, -0.25, 0.62)], f, ink))
        out.append(_strand(ch, 'strand', [(-0.36, -0.3, 0.88), (-0.62, -0.42, 0.64)], f, ink))
    elif style == 'crop':
        out.append(_strand(ch, 'strand', [(-0.15, -0.55, 0.82), (0.1, -0.68, 0.72)], f, ink))
        out.append(_strand(ch, 'strand', [(0.2, -0.45, 0.87), (0.38, -0.6, 0.7)], f, ink))
    elif style == 'bob':
        out.append(_strand(ch, 'strand', [(0.0, -0.2, 1.0), (-0.35, -0.75, 0.55)], f, ink))
        out.append(_strand(ch, 'strand', [(0.0, -0.2, 1.0), (0.42, -0.72, 0.52)], f, ink))
    elif style in ('bun', 'pigtails'):
        out.append(_strand(ch, 'strand', [(0.0, -0.6, 0.8), (0.0, 0.2, 0.98), (0.0, 0.6, 0.78)], f, ink))
        out.append(_strand(ch, 'strand', [(-0.4, -0.55, 0.72), (-0.2, 0.3, 0.93)], f, ink))
        if style == 'bun':
            c = ch.head_c + Vector((0, 0.42, 0.82)).normalized() * R * 1.08
            b = ellipsoid(ch.name + '.bun', c, (0.3 * R, 0.28 * R, 0.28 * R), m, ch.coll, 24, 12); outline(b, INKW); out.append(b)
        else:
            for sx in (1, -1):
                c = ch.head_c + Vector((sx * 0.95, 0.25, -0.05)).normalized() * R * 1.12
                b = ellipsoid(ch.name + '.bun', c, (0.2 * R, 0.2 * R, 0.3 * R), m, ch.coll, 20, 10); outline(b, INKW); out.append(b)
                t = ellipsoid(ch.name + '.tie', ch.head_c + Vector((sx * 0.98, 0.18, 0.1)).normalized() * R * 1.02, (0.07 * R, 0.07 * R, 0.07 * R),
                              toon(ch.name + '.tiem', '#e8343a'), ch.coll, 12, 6); out.append(t)
    return out


def _build_hat(ch, kind, color, INKW, backwards=False):
    R = ch.R; hc = ch.head_c; pre = ch.name + '.'; out = []
    defaults = {'police': '#1d2a44', 'captain': '#f7f7f4', 'cowboy': '#d8b878', 'hardhat': '#ffc21a', 'chef': '#fbfbf8',
                'beanie': '#e8a33a', 'cap': '#e8343a', 'cap_back': '#e8343a'}
    c = color or defaults.get(kind, '#e8343a')
    m = toon(pre + 'hatm', c)
    def place(o):
        out.append(o); return o
    if kind in ('police', 'captain'):
        band_m = toon(pre + 'hatband', '#141a28' if kind == 'police' else '#1d2a44')
        z_b = hc.z + 0.42 * R
        if MATCH['on'] and kind == 'police':
            z_b = hc.z + 0.50 * R
            bv, bf, _ = rbody_vf(1.9 * R, 1.9 * R, 0.13 * R, z_b, rb=0.0, rt=0.0, n=2.0, taper=1.02, seg=40, rings=3, cap_top=False, cap_bot=False)
            place(_obj(pre + 'hatband', bv, bf, band_m, ch.coll)); outline(out[-1], INKW)
            cv, cf, _ = rbody_vf(1.92 * R, 1.92 * R, 0.36 * R, z_b + 0.12 * R, rb=0.0, rt=0.25, n=2.0, taper=1.22, seg=40, rings=10)
            cv = [Vector((v.x, v.y + 0.06 * R, v.z + 0.12 * (-(v.y) / R) * R * 0.3)) for v in cv]
            place(_obj(pre + 'hattop', cv, cf, m, ch.coll)); outline(out[-1], INKW * 1.6)
            vv, vf_ = sphere_vf(24, 12)
            vis = [hc + Vector((v.x * 0.9 * R, -0.86 * R + v.y * 0.3 * R, 0.47 * R + max(v.z, -0.2) * 0.04 * R)) for v in vv]
            vis = [Vector((p.x, p.y, p.z - 0.3 * max(0.0, (-(p.y - hc.y) - 0.85 * R)))) for p in vis]
            place(_obj(pre + 'visor', vis, vf_, flat('B2.visor', '#0e0e18'), ch.coll)); outline(out[-1], INKW * 0.8)
            st = []; cz = z_b + 0.30 * R; cy = hc.y - 1.0 * R - 0.02 * R
            for i in range(10):
                r_ = (0.17 if i % 2 == 0 else 0.075) * R; a_ = 2 * math.pi * i / 10
                st.append(Vector((r_ * math.sin(a_), cy, cz + r_ * math.cos(a_))))
            so = _obj(pre + 'hatstar', st + [Vector((0, cy, cz))], [(10, i, (i + 1) % 10) for i in range(10)], toon(pre + 'gold', '#f5c542'), ch.coll, smooth=False)
            thicken(so, 0.003, 1.0); outline(so, INKW * 0.5); place(so)
            return out
        bv, bf, _ = rbody_vf(1.84 * R, 1.84 * R, 0.30 * R, z_b, rb=0.0, rt=0.0, n=2.0, taper=1.08, seg=40, rings=4, cap_top=False, cap_bot=False)
        place(_obj(pre + 'hatband', bv, bf, band_m, ch.coll)); outline(out[-1], INKW)
        tv, tf, _ = rbody_vf(2.3 * R, 2.2 * R, 0.24 * R, z_b + 0.26 * R, rb=0.5, rt=0.7, n=2.0, taper=1.0, seg=40, rings=8)
        tv = [Vector((v.x, v.y - 0.04 * R + 0.12 * (v.z - z_b - 0.26 * R) * 0, v.z + 0.1 * (-(v.y) / R) * R * 0.25)) for v in tv]
        place(_obj(pre + 'hattop', tv, tf, m, ch.coll)); outline(out[-1], INKW)
        vv, vf_ = sphere_vf(24, 12)
        vis = [hc + Vector((v.x * 0.78 * R, -0.95 * R + v.y * 0.42 * R, 0.40 * R + max(v.z, -0.2) * 0.07 * R)) for v in vv]
        vis = [Vector((p.x, p.y, p.z - 0.25 * max(0.0, (-(p.y - hc.y) - 0.8 * R)))) for p in vis]
        place(_obj(pre + 'visor', vis, vf_, flat('B2.visor', '#0e0e14'), ch.coll)); outline(out[-1], INKW * 0.8)
        b = ellipsoid(pre + 'hatbadge', hc + Vector((0, -0.97 * R, 0.62 * R)), (0.11 * R, 0.03 * R, 0.12 * R), toon(pre + 'gold', '#e8b84a'), ch.coll, 12, 6)
        place(b); outline(b, INKW * 0.6)
    elif kind == 'toque3':   # OUR chef hat: short puffy 3-lobe cloud crown sitting high, tomato band, big round gold emblem
        z_b = hc.z + 0.52 * R
        bv, bf, _ = rbody_vf(1.9 * R, 1.9 * R, 0.16 * R, z_b, rb=0, rt=0, n=2.0, taper=1.03, seg=40, rings=3, cap_top=False, cap_bot=False)
        place(_obj(pre + 'hatband', bv, bf, toon(pre + 'tband', '#e5483a'), ch.coll)); outline(out[-1], INKW)
        for lx, lz, lr in ((-0.55, 0.42, 0.62), (0.55, 0.42, 0.62), (0.0, 0.62, 0.72)):
            lo = ellipsoid(pre + 'toquelobe', hc + Vector((lx * R, 0.05 * R, z_b - hc.z + lz * R)), (lr * R, lr * 0.9 * R, lr * 0.8 * R), m, ch.coll, 24, 12)
            place(lo); outline(lo, INKW * 1.3)
        cz = z_b + 0.08 * R; cy = hc.y - 0.99 * R
        em = []
        for i in range(20):
            a_ = 2 * math.pi * i / 20; em.append(Vector((0.17 * R * math.sin(a_), cy, cz + 0.17 * R * math.cos(a_))))
        eo = _obj(pre + 'hatemblem', em + [Vector((0, cy, cz))], [(20, i, (i + 1) % 20) for i in range(20)], toon(pre + 'gold', '#f5c542'), ch.coll, smooth=False)
        thicken(eo, 0.003, 1.0); outline(eo, INKW * 0.6); place(eo)
        sp = tube_vf([Vector((0, cy - 0.004, cz - 0.11 * R)), Vector((0, cy - 0.004, cz + 0.05 * R))], 0.022 * R, 6, 2)
        place(_obj(pre + 'hatspoon', sp[0], sp[1], flat('B2.strand', '#120e14'), ch.coll))
        place(ellipsoid(pre + 'hatspoonb', Vector((0, cy - 0.005, cz + 0.07 * R)), (0.05 * R, 0.01 * R, 0.065 * R), flat('B2.strand', '#120e14'), ch.coll, 12, 6))
    elif kind == 'cowboy':
        z_b = hc.z + 0.5 * R
        vv, vf_ = sphere_vf(48, 12)
        brim = [Vector((v.x * 1.85 * R, v.y * 1.7 * R, z_b + v.z * 0.03 * R + 0.35 * R * abs(v.x) ** 4 - 0.08 * R * max(0.0, -v.y) ** 2)) + Vector((hc.x, hc.y, 0)) for v in vv]
        place(_obj(pre + 'brim', brim, vf_, m, ch.coll)); outline(out[-1], INKW)
        cv, cf, _ = rbody_vf(1.45 * R, 1.25 * R, 0.62 * R, z_b - 0.05 * R, rb=0.2, rt=0.6, n=2.4, taper=0.85, seg=36, rings=12)
        cv = [Vector((v.x, v.y, v.z - 0.12 * R * math.exp(-(v.x / (0.3 * R)) ** 2) * _sstep(z_b + 0.35 * R, z_b + 0.57 * R, v.z))) for v in cv]
        place(_obj(pre + 'crown', cv, cf, m, ch.coll)); outline(out[-1], INKW)
        bv, bf, _ = rbody_vf(1.47 * R, 1.27 * R, 0.1 * R, z_b + 0.02 * R, rb=0, rt=0, n=2.4, taper=0.98, seg=36, rings=2, cap_top=False, cap_bot=False)
        place(_obj(pre + 'hatband', bv, bf, toon(pre + 'cband', '#5a3a20'), ch.coll))
    elif kind == 'hardhat':
        def f(d): return _sstep(0.2, 0.3, d.z) * 0.1 * R / 0.21
        place(_shell(ch, 'hardhat', f, m, INKW, base=0.96))
        vv, vf_ = sphere_vf(40, 10)
        z_b = hc.z + 0.3 * R
        brim = [Vector((hc.x + v.x * 1.22 * R, hc.y + v.y * 1.25 * R - 0.12 * R * max(0, -v.y), z_b + v.z * 0.025 * R)) for v in vv]
        place(_obj(pre + 'brim', brim, vf_, m, ch.coll)); outline(out[-1], INKW)
        rv, rf, _, _ = tube_vf([hc + Vector((0, y * R, 0)) + Vector((0, 0, math.sqrt(max(0, 1.08 ** 2 - y * y)) * R * 1.0)) for y in (-0.9, -0.5, 0, 0.5, 0.9)], 0.05 * R, 8, 4)
        place(_obj(pre + 'ridge', rv, rf, m, ch.coll)); outline(out[-1], INKW * 0.7)
    elif kind == 'chef':
        z_b = hc.z + 0.45 * R
        bv, bf, _ = rbody_vf(1.86 * R, 1.86 * R, 0.32 * R, z_b, rb=0, rt=0, n=2.0, taper=1.04, seg=40, rings=3, cap_top=False, cap_bot=False)
        place(_obj(pre + 'hatband', bv, bf, m, ch.coll)); outline(out[-1], INKW)
        tv, tf, _ = rbody_vf(2.2 * R, 2.1 * R, 1.0 * R, z_b + 0.25 * R, rb=0.3, rt=0.9, n=2.0, taper=1.15, seg=40, rings=14)
        ctr = Vector((0, 0, 0))
        tv = [Vector((v.x * (1 + 0.06 * math.sin(6 * math.atan2(v.y, v.x))), v.y * (1 + 0.06 * math.sin(6 * math.atan2(v.y, v.x))), v.z)) for v in tv]
        place(_obj(pre + 'toque', [v + Vector((hc.x, hc.y, 0)) for v in tv], tf, m, ch.coll)); outline(out[-1], INKW)
    elif kind == 'beanie':
        def f(d): return _sstep(0.08, 0.16, d.z) * 0.06 * R / 0.21 * (1 + 0.2 * d.z)
        place(_shell(ch, 'beanie', f, m, INKW, base=0.99, scale=(1, 1, 1.08)))
        bv, bf, _, _ = tube_vf([hc + Vector((math.cos(a) * 1.06 * R, math.sin(a) * 1.06 * R, 0.14 * R)) for a in [2 * math.pi * i / 32 for i in range(33)]], 0.09 * R, 10, 1)
        place(_obj(pre + 'beanieroll', bv, bf, m, ch.coll)); outline(out[-1], INKW)
    elif kind in ('cap', 'cap_back'):
        backwards = backwards or kind == 'cap_back'
        def f(d): return _sstep(0.22, 0.3, d.z) * 0.09 * R / 0.21
        place(_shell(ch, 'cap', f, m, INKW, base=0.96))
        vv, vf_ = sphere_vf(24, 12); sgn = 1 if backwards else -1
        bill = [hc + Vector((v.x * 0.75 * R, sgn * (0.95 * R + v.y * 0.5 * R + 0.2 * R), 0.36 * R + max(v.z, -0.3) * 0.05 * R - 0.12 * R * max(0, sgn * v.y))) for v in vv]
        bm_ = toon(pre + 'billm', '#%02x%02x%02x' % tuple(int(255 * (c ** (1 / 2.2)) * 0.62) for c in hexc(c)[:3])) if getattr(ch, 'r6', False) else m
        bill = [Vector((p_.x * 1.25, p_.y + sgn * 0.08 * R, p_.z)) if getattr(ch, 'r6', False) else p_ for p_ in bill]
        place(_obj(pre + 'bill', bill, vf_, bm_, ch.coll)); outline(out[-1], INKW * (1.1 if getattr(ch, 'r6', False) else 0.8))
        if getattr(ch, 'r6', False):   # crown seams so the cap reads as a cap, not a blob
            ink = flat('B2.strand', '#120e14')
            for path in ([(0, -0.55, 0.83), (0, 0, 1), (0, 0.6, 0.8)], [(-0.62, -0.25, 0.74), (0, 0, 1)], [(0.62, -0.25, 0.74), (0, 0, 1)]):
                place(_strand(ch, 'capseam', path, f, ink, r=0.0032))
        b = ellipsoid(pre + 'capbutton', hc + Vector((0, 0, 1.06 * R + 0.055 * R)), (0.08 * R, 0.08 * R, 0.04 * R), m, ch.coll, 12, 6)
        place(b); outline(b, INKW * 0.5)
    return out

# ---------------------------------------------------------------------------------------------- props

def make_prop(ch, kind):
    """Hand props, parented to the right hand bone (cane/flowers too). Returns the prop root object."""
    d = ch.dims; hr = d['hand_r']; Wr = ch.rest['WR']; pre = ch.name + '.prop.'
    hcen = Wr + Vector((0, 0, -hr * 0.95)); objs = []
    INKW = 0.006
    if kind == 'phone':
        v, f, _ = rbody_vf(0.075, 0.012, 0.14, 0, rb=0.25, rt=0.25, n=4.0, seg=24, rings=6)
        o = _obj(pre + 'phone', [Vector((x.x, x.y, x.z - 0.07)) for x in v], f, toon(pre + 'phm', '#22252e'), ch.coll); outline(o, INKW)
        o.data.transform(Matrix.Translation(hcen + Vector((-0.035, -0.03, -0.01))) @ Matrix.Rotation(math.radians(90), 4, 'Z'))
        objs.append(o)
    elif kind == 'cup':
        v, f, _ = rbody_vf(0.07, 0.07, 0.09, -0.045, rb=0.1, rt=0.0, n=2.0, seg=24, rings=6, cap_top=False)
        o = _obj(pre + 'cup', [x + hcen + Vector((-0.045, -0.02, 0)) for x in v], f, toon(pre + 'cupm', '#f4f1ea'), ch.coll); thicken(o, 0.004); outline(o, INKW)
        objs.append(o)
    elif kind == 'clipboard':
        v, f, _ = rbody_vf(0.17, 0.012, 0.23, -0.12, rb=0.1, rt=0.1, n=4.0, seg=20, rings=4)
        o = _obj(pre + 'clipboard', [x + hcen + Vector((-0.05, -0.06, 0.0)) for x in v], f, toon(pre + 'cbm', '#b8854a'), ch.coll); outline(o, INKW)
        o.data.transform(Matrix.Translation(hcen) @ Matrix.Rotation(0.5, 4, 'Z') @ Matrix.Translation(-hcen))
        objs.append(o)
    elif kind == 'briefcase':
        v, f, _ = rbody_vf(0.24, 0.07, 0.17, -0.21, rb=0.15, rt=0.15, n=4.0, seg=24, rings=6)
        o = _obj(pre + 'briefcase', [x + hcen + Vector((0, 0, -0.01)) for x in v], f, toon(pre + 'bcm', '#5a3a22'), ch.coll); outline(o, INKW)
        objs.append(o)
    elif kind == 'tray':
        v, f, _ = rbody_vf(0.34, 0.34, 0.015, 0, rb=0.0, rt=0.3, n=2.0, seg=32, rings=3)
        o = _obj(pre + 'tray', [x + hcen + Vector((0, 0, 0.03)) for x in v], f, toon(pre + 'trm', '#c8ccd2'), ch.coll); outline(o, INKW)
        objs.append(o)
    elif kind == 'flowers':
        o = ellipsoid(pre + 'flowers', hcen + Vector((0, -0.02, 0.1)), (0.07, 0.07, 0.06), toon(pre + 'flm', '#ff6f91'), ch.coll, 16, 8,
                      fn=lambda p, v: p * (1 + 0.15 * math.sin(7 * math.atan2(v.y, v.x))))
        outline(o, INKW); objs.append(o)
        tv, tf, _, _ = tube_vf([hcen + Vector((0, -0.02, 0.06)), hcen + Vector((0, -0.01, -0.12))], 0.012, 6, 3)
        objs.append(_obj(pre + 'stems', tv, tf, toon(pre + 'stm', '#3a8a3a'), ch.coll))
    elif kind == 'cane':
        top = hcen + Vector((0, 0, 0.02)); bot = Vector((top.x, top.y - 0.06, 0.0))
        tv, tf, _, _ = tube_vf([top + Vector((0, 0.06, 0.03)), top + Vector((0, 0.03, 0.05)), top, bot], 0.011, 8, 6)
        o = _obj(pre + 'cane', tv, tf, toon(pre + 'cnm', '#6a4024'), ch.coll); outline(o, INKW * 0.7); objs.append(o)
    else:
        return None
    for o in objs: _bind(o, ch.arm, 'hand.R'); o['qa_ignore'] = True
    return objs[0]
