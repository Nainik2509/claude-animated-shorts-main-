"""Cute guinea pig (cavy) character for Sticky Tales Blender films (added 2026-11-20, films/swiss-guinea-pig).

    from lib import guinea_pig as GP
    p = GP.GuineaPig('Pip', variant='cream_cocoa', coll=c, scale=1.0)   # faces -Y, origin on the ground
    GP.bake(p, frames, fps, lambda t: dict(pos=(x, y, z), heading=0.0, eat=0.0, wiggle=0.0, walk=0.0, ...))

Build: smooth metaball body + separate head (both converted to meshes), soft particle fur that lies back
along the body, object-space colour patches (variants below), petal ears with pink insides, big glossy eyes with
highlights, pink nose + 'w' mouth, whiskers, four pink paws, inverted-hull ink outline. ~0.5 m long at scale 1
(cartoon-big next to the ~2 m bean cast).

Rig (empties, keyed per frame): root (ground position/heading/hop) -> body (breath, squash, wiggle roll)
-> head pivot (pitch/yaw/roll: eat/sniff/look) -> ears (flick), nose (twitch), mouth (chew). Paws patter
when walk > 0.

State keys for bake(): pos (x, y, z ground), heading (rad, 0 = facing -Y), eat 0..1 (head down + chewing),
wiggle 0..1 (happy side shimmy), sniff 0..1 (nose twitch + head lift), look (yaw rad), walk 0..1 (scurry gait),
hop 0..1 (popcorn jump height fraction), squash (-1..1), blink 0..1.
Variants: cream_cocoa, cocoa_white, ginger_white, tricolor, grey_white, golden.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from . import materials as M
from .core import link

VARIANTS = {
    # base coat, list of patches (centre xyz in pig-local metres, radius, colour), ear colour
    'cream_cocoa': dict(base='#f3e3c6', patches=[((0.0, -0.27, 0.19), 0.1, '#7a4e35'), ((0.0, 0.1, 0.3), 0.13, '#8a5a3a')], ear='#6b4430'),
    'cocoa_white': dict(base='#7a4e35', patches=[((0.0, -0.25, 0.14), 0.07, '#f6efe4'), ((0.0, 0.02, 0.27), 0.08, '#f6efe4')], ear='#5a3626'),
    'ginger_white': dict(base='#f7f1e6', patches=[((0.07, -0.13, 0.24), 0.1, '#d9822f'), ((-0.08, 0.12, 0.2), 0.13, '#d9822f')], ear='#c9762a'),
    'tricolor': dict(base='#f7f1e6', patches=[((0.06, -0.27, 0.2), 0.09, '#2a221e'), ((-0.08, 0.05, 0.22), 0.12, '#d9822f'), ((0.06, 0.2, 0.18), 0.1, '#2a221e')], ear='#2a221e'),
    'grey_white': dict(base='#9a9590', patches=[((0.0, -0.22, 0.14), 0.08, '#f6f2ea'), ((0.0, -0.02, 0.06), 0.14, '#f6f2ea')], ear='#6e6a66'),
    'golden': dict(base='#e3aa5a', patches=[((0.0, -0.24, 0.12), 0.06, '#f6efe4')], ear='#b97c34'),
}


def _blob(name, elems, coll, res=0.012):
    """Metaball union of ellipsoids [(co, radius, (sx,sy,sz))] -> smooth mesh object."""
    mb = bpy.data.metaballs.new(name + '.mb'); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    for co, r, sc in elems:
        e = mb.elements.new(); e.type = 'ELLIPSOID'; e.co = co; e.radius = r
        e.size_x, e.size_y, e.size_z = [1.6 * s for s in sc]  # half-extent ~= r * s at threshold .6
    tmp = bpy.data.objects.new(name + '.tmp', mb); link(tmp, coll)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.metaballs.remove(mb)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o, coll)
    return o


def _sph(name, r, loc, scale, mat, parent, coll, seg=24):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o, coll); o.parent = parent; o.location = loc; o.scale = scale
    me.materials.append(mat); return o


def _curve(name, pts, bevel, mat, parent, coll):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = bevel; cu.bevel_resolution = 2
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    sp.order_u = min(3, len(pts)); sp.use_endpoint_u = True; sp.resolution_u = 8
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); link(o, coll); o.parent = parent; return o


def fur_material(name, variant, offset=(0, 0, 0)):
    """Coat colour as object-space patches with noise-warped edges (shared by skin mesh and fur strands).
    offset shifts patch centres into the object's local space (head mesh is parented at the neck)."""
    v = VARIANTS[variant] if isinstance(variant, str) else variant
    m, N, L, p = M._new(name)
    p.inputs['Roughness'].default_value = 0.85
    p.inputs['Sheen Weight'].default_value = 0.8; p.inputs['Sheen Roughness'].default_value = 0.4
    p.inputs['Specular IOR Level'].default_value = 0.2
    p.inputs['Subsurface Weight'].default_value = 0.05
    tc = N.new('ShaderNodeTexCoord')
    noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 9.0; noise.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], noise.inputs['Vector'])
    fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 140.0; fine.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], fine.inputs['Vector'])
    col = M.hexc(v['base'])
    last = None
    for i, (c, r, pc) in enumerate(v['patches']):
        cc = Vector(c) - Vector(offset)
        d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = cc
        L.new(tc.outputs['Object'], d.inputs[0])
        w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY_ADD'; w.inputs[1].default_value = r * 0.55; w.inputs[2].default_value = -r * 0.27
        L.new(noise.outputs['Fac'], w.inputs[0])
        s = N.new('ShaderNodeMath'); s.operation = 'ADD'; L.new(d.outputs['Value'], s.inputs[0]); L.new(w.outputs[0], s.inputs[1])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = r; mr.inputs['From Max'].default_value = r * 0.82
        mr.clamp = True; L.new(s.outputs[0], mr.inputs['Value'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        L.new(mr.outputs['Result'], mx.inputs['Factor'])
        if last is None: mx.inputs[6].default_value = col
        else: L.new(last, mx.inputs[6])
        mx.inputs[7].default_value = M.hexc(pc)
        last = mx.outputs[2]
    # fine strand-level value variation so the coat reads as fur, not paint
    vm = N.new('ShaderNodeMapRange'); vm.inputs['To Min'].default_value = 0.82; vm.inputs['To Max'].default_value = 1.1
    L.new(fine.outputs['Fac'], vm.inputs['Value'])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    if last is None: mul.inputs[6].default_value = col
    else: L.new(last, mul.inputs[6])
    L.new(vm.outputs['Result'], mul.inputs[7])
    L.new(mul.outputs[2], p.inputs['Base Color'])
    return m


def _fur(obj, mat_index, count, length, density_fn=None, back=0.6, seed=1, children=7, clump=0.25, rough=0.006):
    """Soft particle fur lying back along +Y (toward the rump)."""
    if density_fn:
        vg = obj.vertex_groups.new(name='fur')
        for v in obj.data.vertices:
            vg.add([v.index], max(0.0, min(1.0, density_fn(v.co, v.normal))), 'REPLACE')
    md = obj.modifiers.new('Fur', 'PARTICLE_SYSTEM'); ps = md.particle_system; s = ps.settings
    ps.seed = seed
    s.type = 'HAIR'; s.count = count; s.hair_length = length; s.use_advanced_hair = True
    s.emit_from = 'FACE'; s.use_emit_random = True; s.use_even_distribution = True
    # advanced hair: strand length = emission velocity, so velocities are given in metres
    s.normal_factor = length * 0.55; s.object_align_factor = (0.0, back * length, -0.3 * length)
    s.material_slot = obj.data.materials[mat_index].name
    s.child_type = 'INTERPOLATED'; s.rendered_child_count = children; s.child_percent = children
    s.child_length = 1.0; s.child_length_threshold = 0.25
    s.clump_factor = clump; s.roughness_endpoint = rough; s.roughness_1 = rough * 0.6; s.roughness_2 = rough * 0.5
    s.child_parting_factor = 0.0
    s.root_radius = 1.0; s.tip_radius = 0.0; s.radius_scale = 0.0022; s.use_close_tip = True
    s.display_step = 3; s.render_step = 3
    if density_fn: ps.vertex_group_density = 'fur'
    return ps


class GuineaPig:
    def __init__(self, name, variant='cream_cocoa', coll=None, scale=1.0, fur=True, fur_density=1.0, ink_w=0.006):
        self.name = name; self.coll = coll; self.variant = variant
        v = VARIANTS[variant]
        self.root = bpy.data.objects.new(name, None); link(self.root, coll); self.root.scale = (scale,) * 3
        self.body_piv = bpy.data.objects.new(name + '.bodyp', None); link(self.body_piv, coll); self.body_piv.parent = self.root
        self.body_piv.location = (0, 0.02, 0.02)
        ink = M.ink(name + '.ink'); self.ink = ink
        # ---- body: loaf with a round rump and full chest
        body = _blob(name + '.body', [((0, 0.0, 0.14), 0.16, (1.0, 1.55, 0.85)), ((0, 0.15, 0.13), 0.14, (1.05, 1.0, 0.95)),
                                      ((0, -0.12, 0.13), 0.12, (0.95, 1.0, 0.95)), ((0, 0.02, 0.1), 0.12, (1.05, 1.5, 0.62))], coll)
        body.parent = self.body_piv; body.location = (0, -0.02, -0.02)
        fm = fur_material(name + '.coat', variant, offset=(0, 0, 0)); body.data.materials.append(fm)
        self.body = body
        # ---- head on a neck pivot
        self.head = bpy.data.objects.new(name + '.head', None); link(self.head, coll); self.head.parent = self.body_piv
        HP = Vector((0, -0.13, 0.17)); self.head.location = HP
        hm = fur_material(name + '.coath', variant, offset=HP + Vector((0, 0.02, 0.02)))
        hd = _blob(name + '.headm', [((0, -0.06, 0.0), 0.11, (1.0, 1.15, 0.95)), ((0.055, -0.12, -0.035), 0.06, (1, 1, 1)),
                                    ((-0.055, -0.12, -0.035), 0.06, (1, 1, 1)), ((0, -0.15, -0.01), 0.065, (1.0, 1.0, 0.95))], coll)
        hd.parent = self.head; hd.data.materials.append(hm); self.headm = hd
        skin = M.principled(name + '.pink', '#f2a7a3', rough=0.5); skin_in = M.principled(name + '.earin', '#f0b2ad', rough=0.6)
        earm = M.cloth(name + '.ear', v['ear'], rough=0.7)
        # eyes: glossy black with two catch-lights
        eyem = M.principled(name + '.eye', '#0a0809', rough=0.05, coat=1.0, spec=1.0)
        hl = M.emissive(name + '.hl', '#ffffff', 3.0, base='#ffffff')
        self.eyes = []
        for sx in (-1, 1):
            e = _sph(name + '.eye', 0.03, (sx * 0.078, -0.145, 0.035), (0.9, 0.8, 1.05), eyem, self.head, coll, seg=20)
            e.rotation_euler = (0, 0, -sx * 0.6)
            _sph(name + '.hl', 0.009, (sx * 0.0, -0.022, 0.012), (1, 0.5, 1), hl, e, coll, seg=10)
            _sph(name + '.hl2', 0.004, (-sx * 0.01, -0.024, -0.01), (1, 0.5, 1), hl, e, coll, seg=8)
            self.eyes.append(e)
        # lids (blink): skin-coloured caps scaled down to nothing when open
        self.lids = []
        for e in self.eyes:
            ld = _sph(name + '.lid', 0.033, (0, 0, 0.0), (1, 1, 0.01), hm, e, coll, seg=16); ld.hide_render = True
            self.lids.append(ld)
        # ears: drooping petals, coloured outside, pink inside
        self.ears = []
        for sx in (-1, 1):
            g = bpy.data.objects.new(name + '.earp', None); link(g, coll); g.parent = self.head
            g.location = (sx * 0.075, -0.02, 0.07); g.rotation_euler = (0.5, -sx * 1.0, sx * 0.35)
            out = _sph(name + '.earo', 0.04, (sx * 0.028, 0, 0.0), (1.0, 0.3, 0.72), earm, g, coll)
            inn = _sph(name + '.eari', 0.03, (sx * 0.028, -0.01, 0.0), (1.0, 0.18, 0.6), skin_in, g, coll)
            self._outline(out, 0.004)
            self.ears.append(g)
        # nose, mouth, whiskers
        self.nose = _sph(name + '.nose', 0.016, (0, -0.215, -0.003), (1.25, 0.7, 0.8), skin, self.head, coll, seg=16)
        self.mouth = _curve(name + '.mouth', [(-0.022, -0.212, -0.045), (-0.011, -0.217, -0.052), (0, -0.215, -0.04),
                                              (0.011, -0.217, -0.052), (0.022, -0.212, -0.045)], 0.0035, ink, self.head, coll)
        _curve(name + '.philtrum', [(0, -0.218, -0.016), (0, -0.218, -0.04)], 0.003, ink, self.head, coll)
        wm = M.principled(name + '.wh', '#3a3230', rough=0.5)
        for sx in (-1, 1):
            for k in range(3):
                a = (k - 1) * 0.22
                _curve(name + '.whisk', [(sx * 0.04, -0.2, -0.02 + 0.006 * k),
                                         (sx * 0.1, -0.215 - 0.01 * k, -0.01 + a * 0.08),
                                         (sx * 0.16, -0.2 - 0.015 * k, -0.025 + a * 0.2)], 0.0012, wm, self.head, coll)
        # tuft (rosette cowlick) for the fluffy read
        tuft = _blob(name + '.tuft', [((0, 0.0, 0.0), 0.04, (1.2, 1.0, 0.6))], coll, res=0.01)
        tuft.parent = self.head; tuft.location = (0, -0.04, 0.1); tuft.data.materials.append(hm); self.tuft = tuft
        # paws
        self.paws = {}
        for k, (x, y) in {'FL': (0.07, -0.12), 'FR': (-0.07, -0.12), 'BL': (0.085, 0.13), 'BR': (-0.085, 0.13)}.items():
            pw = _sph(name + '.paw' + k, 0.026, (x, y, 0.014), (1.0, 1.3, 0.55), skin, self.root, coll, seg=14)
            self.paws[k] = pw
        self._outline(body, ink_w); self._outline(hd, ink_w)
        if fur:
            # no fur on the face front (eyes, nose, mouth stay clean) and on the very belly
            def body_d(co, n):
                return 1.0 if co.z > 0.04 else 0.3
            def head_d(co, n):
                face = Vector((co.x * 1.6, co.y + 0.17, co.z - 0.0)).length
                return 0.0 if (face < 0.075 and n.y < -0.2) else (0.45 if n.y < -0.5 else 1.0)
            _fur(body, 0, int(3200 * fur_density), 0.05, body_d, back=1.0, seed=len(name), children=10)
            _fur(hd, 0, int(1100 * fur_density), 0.024, head_d, back=1.0, seed=len(name) + 3, children=8)
            _fur(tuft, 0, int(160 * fur_density), 0.022, None, back=0.2, seed=5, children=8, clump=0.6, rough=0.008)

    def _outline(self, obj, t):
        obj.data.materials.append(self.ink)
        s = obj.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = t; s.offset = 1.0; s.use_flip_normals = True
        s.use_rim = False; s.material_offset = len(obj.data.materials) - 1

    def pose(self, f, t, st):
        """Key one frame from a state dict (see module doc). t = absolute seconds (drives cycles)."""
        ph = (sum(map(ord, self.name)) % 97) / 13.0
        pos = Vector(st.get('pos', (0, 0, 0))); hd = st.get('heading', 0.0)
        eat = st.get('eat', 0.0); wig = st.get('wiggle', 0.0); sniff = st.get('sniff', 0.0)
        walk = st.get('walk', 0.0); hop = st.get('hop', 0.0); look = st.get('look', 0.0); sq = st.get('squash', 0.0)
        blink = st.get('blink', None)
        tt = t + ph
        # popcorn hop: a quick parabola every 0.55 s while hop > 0
        hz = 0.0
        if hop > 0:
            u = (tt / 0.55) % 1.0; hz = hop * 0.16 * 4 * u * (1 - u)
        bob = walk * 0.012 * abs(math.sin(tt * 18))
        self.root.location = (pos.x, pos.y, pos.z + hz + bob)
        self.root.rotation_euler = (0, 0, hd + wig * 0.18 * math.sin(tt * 14))
        br = 0.018 * math.sin(tt * 5.5)  # quick small-animal breathing
        sqz = sq * 0.12 + (0.08 * hop * math.sin(tt / 0.55 * 2 * math.pi) if hop > 0 else 0)
        self.body_piv.scale = (1 + br * 0.6 - sqz * 0.5, 1 + br * 0.3 - sqz * 0.3, 1 + br + sqz)
        self.body_piv.rotation_euler = (0.02 * walk * math.sin(tt * 18), wig * 0.16 * math.sin(tt * 14 + 1.0), 0)
        chew = eat * (0.5 + 0.5 * math.sin(tt * 22))
        hp = -0.42 * eat + 0.12 * sniff * (0.6 + 0.4 * math.sin(tt * 3)) + 0.04 * math.sin(tt * 1.3)
        hy = look + 0.12 * sniff * math.sin(tt * 2.2) + 0.06 * math.sin(tt * 0.9 + 1)
        self.head.rotation_euler = (hp + 0.03 * chew, 0, hy)
        self.head.location = (0, -0.13, 0.17 - 0.02 * eat)
        tw = sniff * 0.5 + 0.15
        n = 1 + 0.18 * tw * max(0.0, math.sin(tt * 30))
        self.nose.scale = (1.25 * n, 0.7, 0.8 * n)
        self.mouth.location = (0, 0, -0.008 * chew)
        for i, e in enumerate(self.ears):
            sx = -1 if i == 0 else 1
            flick = max(0.0, math.sin(tt * 0.8 + i * 2.1)) ** 30
            e.rotation_euler = (0.5 + 0.2 * flick + 0.15 * wig * math.sin(tt * 14), -sx * 1.0, sx * (0.35 + 0.25 * flick))
        # blink (auto every ~3 s unless given)
        bl = blink if blink is not None else max(0.0, 1 - abs(((tt * 0.33) % 1.0) - 0.5) / 0.03)
        for e, ld in zip(self.eyes, self.lids):
            e.scale = (0.9, 0.8, 1.05 * (1 - 0.85 * bl)); ld.hide_render = True
        # paws patter
        for k, pw in self.paws.items():
            o = 0 if k in ('FL', 'BR') else math.pi
            pw.location.z = 0.014 + walk * 0.015 * max(0.0, math.sin(tt * 18 + o))
            pw.keyframe_insert('location', frame=f)
        for o in (self.root,):
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        self.body_piv.keyframe_insert('scale', frame=f); self.body_piv.keyframe_insert('rotation_euler', frame=f)
        self.head.keyframe_insert('rotation_euler', frame=f); self.head.keyframe_insert('location', frame=f)
        self.nose.keyframe_insert('scale', frame=f); self.mouth.keyframe_insert('location', frame=f)
        for e in self.ears: e.keyframe_insert('rotation_euler', frame=f)
        for e in self.eyes: e.keyframe_insert('scale', frame=f)

    def set_visible(self, f, vis):
        for o in [self.root] + list(self.root.children_recursive):
            o.hide_render = not vis; o.keyframe_insert('hide_render', frame=f)


def bake(pig, frames, fps, state_fn):
    """state_fn(t) -> state dict; keys every frame."""
    for f in frames:
        t = (f - 1) / fps
        pig.pose(f, t, state_fn(t))


def path_state(keys_xy, t, speed_ease=True):
    """Helper: [(t, (x, y, z), heading)] eased keys -> (pos, heading, walk amount)."""
    from .core import ease_in_out
    if t <= keys_xy[0][0]: return Vector(keys_xy[0][1]), keys_xy[0][2], 0.0
    for (t0, p0, h0), (t1, p1, h1) in zip(keys_xy, keys_xy[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0); e = ease_in_out(u)
            moving = (Vector(p1) - Vector(p0)).length > 0.01
            return Vector(p0).lerp(Vector(p1), e), h0 + (h1 - h0) * e, (math.sin(math.pi * u) ** 0.5 if moving else 0.0)
    return Vector(keys_xy[-1][1]), keys_xy[-1][2], 0.0
