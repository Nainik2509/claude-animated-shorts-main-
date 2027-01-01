"""Sticky Tales bean character builder (house cast design, see PLAYBOOK non-negotiables):
white softly shaded round head with a thick ink outline, simple ink face, bean torso garment + one
open outer layer, sculpted cap/hair, thick ink stick limbs, white mitten hands.

Rig: an Empty hierarchy (root -> torso -> head pivot) plus limbs as NURBS ink curves whose control
points are solved per frame with analytic two-bone IK (shoulder/hip -> elbow/knee -> hand/foot).
Everything is keyed per frame from Python -> deterministic, no GUI, no armature weighting step.

    b = Bean('hero', HERO_SPEC)            # build at origin, faces -Y
    b.root.location = (x, y, z)            # root = pelvis
    b.pose(frame, hands={'L': p, 'R': p}, feet={...}, head=(pitch, yaw, roll), brow=0..1)
Hand/foot targets are in the bean root's local space.
"""
import bpy, math
from mathutils import Vector, Matrix, Euler
from . import materials as M
from .core import link

INK = None


def _ink():
    global INK
    if INK is None or INK.name not in bpy.data.materials: INK = M.ink('BeanInk')
    return INK


def outline(obj, thickness=0.018):
    """Inverted-hull outline: solidify outward with flipped normals + back-face-culled ink material."""
    obj.data.materials.append(_ink())
    s = obj.modifiers.new('Outline', 'SOLIDIFY')
    s.thickness = thickness; s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(obj.data.materials) - 1
    return s


def _sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), seg=48, ring=24, mat=None, parent=None, coll=None):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o, coll)
    o.location = loc; o.scale = scale
    if mat: me.materials.append(mat)
    if parent: o.parent = parent
    return o


def _curve(name, pts, bevel, mat, parent=None, coll=None, order=3, cyclic=False, nurbs=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS' if nurbs else 'POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    if nurbs: sp.order_u = min(order, len(pts)); sp.use_endpoint_u = True
    sp.use_cyclic_u = cyclic
    sp.resolution_u = 10
    o = bpy.data.objects.new(name, cu); link(o, coll)
    cu.materials.append(mat)
    if parent: o.parent = parent
    return o


def two_bone_ik(a, target, l1, l2, pole):
    """Elbow/knee position for a chain a->(joint)->target with lengths l1,l2, bending toward pole."""
    a, target, pole = Vector(a), Vector(target), Vector(pole)
    d = target - a; dist = max(1e-4, min(d.length, l1 + l2 - 1e-4))
    dn = d.normalized()
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    pv = pole - a; pv = pv - dn * pv.dot(dn)
    pv = pv.normalized() if pv.length > 1e-6 else Vector((0, 0, 1))
    return a + dn * x + pv * h


DEFAULT = dict(
    head_r=0.27, torso_w=0.25, torso_d=0.2, torso_h=0.34, neck=0.05, leg=0.78, arm=0.62,
    limb=0.024, ink_w=0.016, tee='#26232e', outer='#ff6a3d', outer_print='#ffd23f', outer_print2='#fff2d8',
    pants='#3a4a78', shoe='#1d1a22', cap='#e8343a', cap_back='#c42a30', cap_brim='#20142a', cap_backwards=True,
    shades=True, chain=True, brand_text='STICKY\nTALES', brand_color='#ffe9c2', skin='#f6f4f0',
    shade='#b4bde2', hair=None, expression='smirk')


class Bean:
    def __init__(self, name, spec=None, coll=None):
        self.s = dict(DEFAULT, **(spec or {}))
        self.name = name; self.coll = coll
        s = self.s
        self.root = bpy.data.objects.new(name, None); link(self.root, coll)
        self.torso = bpy.data.objects.new(name + '.torso', None); link(self.torso, coll); self.torso.parent = self.root
        self._build_torso()
        self.head = bpy.data.objects.new(name + '.head', None); link(self.head, coll)
        self.head.parent = self.torso; self.head.location = (0, 0, 2 * s['torso_h'] + s['neck'])
        self._build_head()
        self._build_limbs()

    # ------------------------------------------------------------------ body
    def _build_torso(self):
        s = self.s; c = self.coll
        h = s['torso_h']
        tee = M.cloth(self.name + '.tee', s['tee'], rough=0.9)
        body = _sphere(self.name + '.body', 1.0, loc=(0, 0, h), scale=(s['torso_w'], s['torso_d'], h), mat=tee,
                       parent=self.torso, coll=c)
        outline(body, s['ink_w'] / h * 0.6)
        body.modifiers['Outline'].thickness = s['ink_w'] / max(s['torso_w'], s['torso_d'])
        self.body = body
        # open outer layer: same bean shell, 6% bigger, front strip removed (wider toward the top)
        if s['outer']:
            om = M.cloth(self.name + '.outer', s['outer'], rough=0.8, pattern=s['outer_print'], pattern2=s['outer_print2'], scale=9)
            me = body.data.copy(); me.materials.clear(); me.materials.append(om)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            kill = []
            for f in bm.faces:
                cx = f.calc_center_median()
                gap = 0.30 + 0.28 * max(0.0, cx.z)  # local unit sphere coords: z in [-1,1]
                if (cx.y < -0.2 and abs(cx.x) < gap) or cx.z < -0.82: kill.append(f)
            bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(self.name + '.outer', me); link(o, c); o.parent = self.torso
            o.location = (0, 0, h * 1.0); o.scale = (s['torso_w'] * 1.07, s['torso_d'] * 1.1, h * 1.04)
            so = o.modifiers.new('Thick', 'SOLIDIFY'); so.thickness = 0.04; so.offset = 1
            outline(o, 0.12)
            o.modifiers['Outline'].thickness = s['ink_w'] / s['torso_w'] * 0.9
            self.outer = o
        # brand text on the tee (chest, facing -Y)
        if s['brand_text']:
            cu = bpy.data.curves.new(self.name + '.brand', 'FONT'); cu.body = s['brand_text']
            cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 0.062; cu.space_line = 0.85
            cu.extrude = 0.002
            try:
                cu.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Black.ttf', check_existing=True)
            except Exception:
                pass
            t = bpy.data.objects.new(self.name + '.brand', cu); link(t, c); t.parent = self.torso
            t.location = (0, -s['torso_d'] * 1.0 - 0.006, h * 1.3); t.rotation_euler = (math.radians(90), 0, 0)
            cu.materials.append(M.principled(self.name + '.brandmat', s['brand_color'], rough=0.7))
            bd = t.modifiers.new('Bend', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.deform_axis = 'Y'
            bd.angle = math.radians(-25)
            self.brand = t
        if s['chain']:
            gold = M.principled('Gold', '#e8b84a', rough=0.18, metal=1.0)
            cu = bpy.data.curves.new(self.name + '.chain', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.008
            sp = cu.splines.new('NURBS'); n = 14; sp.points.add(n - 1); sp.use_cyclic_u = True; sp.order_u = 4
            for i, p in enumerate(sp.points):
                a = 2 * math.pi * i / n
                p.co = (math.sin(a) * s['torso_w'] * 0.62, -math.cos(a) * s['torso_d'] * 0.75,
                        2 * h * 0.94 - 0.11 * max(0, math.cos(a)) ** 2, 1)
            cu.materials.append(gold)
            o = bpy.data.objects.new(self.name + '.chain', cu); link(o, c); o.parent = self.torso

    # ------------------------------------------------------------------ head + face
    def _build_head(self):
        s = self.s; c = self.coll; r = s['head_r']; H = self.head
        skin = M.bean_skin(self.name + '.skin', s['skin'], s['shade'])
        hd = _sphere(self.name + '.skull', r, loc=(0, 0, r * 0.92), scale=(1.0, 0.96, 1.02), mat=skin, parent=H, coll=c, seg=64, ring=32)
        outline(hd, s['ink_w'] * 1.25)
        self.skull = hd
        self.hc = Vector((0, 0, r * 0.92))
        ink = M.ink(self.name + '.face'); ink.use_backface_culling = False
        self.face_ink = ink
        # eyes (hidden by shades if worn), brows, mouth: ink curves on the head surface
        def on(yaw, pitch, lift=0.004):
            d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
            d.x *= 1.0; d.y *= 0.96; d.z *= 1.02
            return self.hc + d * (r + lift)
        self._on = on
        if not s['shades']:
            for sx in (-1, 1):
                e = _sphere(self.name + '.eye', 0.036, loc=on(sx * 0.26, 0.02, 0.0), scale=(0.95, 0.5, 1.15), mat=ink, parent=H, coll=c, seg=16, ring=8)
                e.rotation_euler = (0.1, 0, sx * 0.27)
                # half-lid (smug): a lid line across the top of the eye
                _curve(self.name + '.lid', [on(sx * 0.15, 0.09), on(sx * 0.26, 0.105), on(sx * 0.37, 0.085)], 0.011, ink, H, c)
        else:
            lens = M.principled('Lens', '#0d1220', rough=0.04, coat=1.0, spec=1.0)
            frame = M.principled('ShadeFrame', '#e8b84a', rough=0.2, metal=1.0)
            for sx in (-1, 1):
                L_ = _sphere(self.name + '.lens', 0.1, loc=on(sx * 0.3, 0.08, 0.01), scale=(1.0, 0.35, 0.78), mat=lens, parent=H, coll=c, seg=24, ring=12)
                L_.rotation_euler = (0, sx * -0.08, sx * 0.3 * 0.9)
                L_.rotation_euler = Euler((0.12, 0, sx * 0.32))
                outline(L_, 0.008)
            _curve(self.name + '.bridge', [on(-0.12, 0.13, 0.012), on(0, 0.15, 0.016), on(0.12, 0.13, 0.012)], 0.006, frame, H, c)
            for sx in (-1, 1):
                _curve(self.name + '.arm', [on(sx * 0.48, 0.1, 0.012), on(sx * 0.9, 0.1, 0.006), on(sx * 1.25, 0.08, 0.004)], 0.006, frame, H, c)
        # brows (animated: self.brow_L / brow_R objects get keyed z offsets)
        self.brows = {}
        for sx, key in ((-1, 'R'), (1, 'L')):
            pts = [on(sx * 0.14, 0.24), on(sx * 0.27, 0.28), on(sx * 0.4, 0.25)]
            b = _curve(self.name + '.brow' + key, [p - self.hc for p in pts], 0.011, ink, H, c)
            b.location = self.hc
            self.brows[key] = b
        self.set_mouth(s['expression'])

    def set_mouth(self, kind, keep=False):
        """Mouth as an ink curve on the face. kinds: smirk, smile, flat, worried, o (surprised).
        keep=True keeps earlier mouths (use mouths() + show_mouth() to switch expressions over time)."""
        H = self.head; on = self._on
        if getattr(self, 'mouth', None) and not keep: bpy.data.objects.remove(self.mouth)
        if kind == 'o':
            pts = [on(0.07 * math.cos(a), -0.3 + 0.075 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(10)]]
            cu = _curve(self.name + '.mouth_o', pts, 0.011, self.face_ink, H, self.coll, order=4)
            cu.data.splines[0].use_cyclic_u = True; cu.data.splines[0].use_endpoint_u = False
            self.mouth = cu
            if not hasattr(self, '_mouths'): self._mouths = {}
            self._mouths[kind] = cu
            return cu
        if kind == 'smirk':
            pts = [on(-0.22, -0.30), on(-0.05, -0.33), on(0.14, -0.31), on(0.27, -0.2)]
        elif kind == 'smile':
            pts = [on(-0.25, -0.24), on(0, -0.36), on(0.25, -0.24)]
        elif kind == 'worried':
            pts = [on(-0.2, -0.33), on(-0.07, -0.29), on(0.07, -0.33), on(0.2, -0.29)]
        else:
            pts = [on(-0.18, -0.3), on(0.18, -0.3)]
        self.mouth = _curve(self.name + '.mouth_' + kind, pts, 0.012, self.face_ink, H, self.coll)
        if not hasattr(self, '_mouths'): self._mouths = {}
        self._mouths[kind] = self.mouth
        if kind == 'smirk':  # dimple tick at the raised corner
            d = _curve(self.name + '.dimple', [on(0.25, -0.15), on(0.30, -0.24)], 0.008, self.face_ink, H, self.coll)
            d.parent = self.mouth; d.matrix_parent_inverse = self.mouth.matrix_world.inverted()
        return self.mouth

    def show_mouth(self, kind, f):
        """Key mouth visibility so only `kind` renders from frame f (call for each change)."""
        for k, o in self._mouths.items():
            for ob in [o] + list(o.children):
                ob.hide_render = (k != kind); ob.hide_viewport = (k != kind)
                ob.keyframe_insert('hide_render', frame=f); ob.keyframe_insert('hide_viewport', frame=f)

    def set_eyes_wide(self, f, wide):
        """Surprised eyes: scale eye dots up and hide the smug lids (keyed at frame f)."""
        for o in self.head.children:
            if o.name.startswith(self.name + '.eye'):
                o.scale = (1.0 + 0.35 * wide, 0.5, 1.15 + 0.6 * wide); o.keyframe_insert('scale', frame=f)
            if o.name.startswith(self.name + '.lid'):
                o.hide_render = wide > 0.5; o.keyframe_insert('hide_render', frame=f)

    # ------------------------------------------------------------------ cap
    def add_cap(self):
        s = self.s; r = s['head_r']; c = self.coll
        g = bpy.data.objects.new(self.name + '.cap', None); link(g, c); g.parent = self.head
        g.location = self.hc; g.rotation_euler = (math.radians(-12 if s['cap_backwards'] else 10), 0, math.pi if s['cap_backwards'] else 0)
        crown_m = M.cloth(self.name + '.capm', s['cap'], rough=0.7)
        import bmesh
        me = bpy.data.meshes.new('crown'); bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r * 1.06)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < r * 0.42], context='FACES')
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        cr = bpy.data.objects.new(self.name + '.crown', me); link(cr, c); cr.parent = g
        me.materials.append(crown_m); cr.scale = (1.0, 0.98, 1.0); cr.location = (0, 0, -r * 0.06)
        so = cr.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.025; so.offset = 1
        outline(cr, s['ink_w'])
        # brim (cap's front, which faces +Y when worn backwards)
        bm2 = bmesh.new(); me2 = bpy.data.meshes.new('brim')
        bmesh.ops.create_circle(bm2, cap_ends=True, radius=r * 0.62, segments=40)
        bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if v.co.y > -r * 0.05], context='VERTS')
        bm2.to_mesh(me2); bm2.free()
        br = bpy.data.objects.new(self.name + '.brim', me2); link(br, c); br.parent = g
        br.location = (0, -r * 0.78, r * 0.3); br.scale = (1.15, 1.25, 1); br.rotation_euler = (math.radians(-8), 0, 0)
        me2.materials.append(M.cloth(self.name + '.brimm', s['cap_brim'], rough=0.6))
        so = br.modifiers.new('T', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 0
        outline(br, s['ink_w'] * 0.8)
        btn = _sphere(self.name + '.btn', 0.03, loc=(0, 0, r * 1.1), scale=(1, 1, 0.5), mat=crown_m, parent=g, coll=c, seg=16, ring=8)
        # snapback strap gap seen from the front when backwards: a darker band arc
        band = M.cloth(self.name + '.band', s['cap_back'], rough=0.7)
        _curve(self.name + '.strap', [(-0.11, r * 0.93, r * 0.5), (0, r * 0.98, r * 0.56), (0.11, r * 0.93, r * 0.5)], 0.012, band, g, c)
        self.cap = g
        return g

    # ------------------------------------------------------------------ limbs
    def _build_limbs(self):
        s = self.s; c = self.coll; h = s['torso_h']
        limb = M.ink(self.name + '.limb'); limb.use_backface_culling = False
        self.limb_mat = limb
        hand = M.bean_skin(self.name + '.hand', '#f8f6f2', s['shade'])
        self.shoulder = {'L': Vector((s['torso_w'] * 0.92, 0, 2 * h * 0.78)), 'R': Vector((-s['torso_w'] * 0.92, 0, 2 * h * 0.78))}
        self.hip = {'L': Vector((s['torso_w'] * 0.4, 0, 0.12)), 'R': Vector((-s['torso_w'] * 0.4, 0, 0.12))}
        self.arms, self.hands, self.legs, self.feet = {}, {}, {}, {}
        for k, sx in (('L', 1), ('R', -1)):
            sh = self.shoulder[k]
            pts = [sh, sh + Vector((sx * 0.1, 0, -0.25)), sh + Vector((sx * 0.12, 0, -0.55))]
            self.arms[k] = _curve(self.name + '.arm' + k, pts, s['limb'], limb, self.torso, c)
            hd = _sphere(self.name + '.hand' + k, 0.065, scale=(0.95, 0.8, 1.15), mat=hand, parent=self.torso, coll=c, seg=24, ring=12)
            th = _sphere(self.name + '.thumb' + k, 0.03, loc=(-sx * 0.045, -0.035, 0.03), scale=(1, 1, 1.3), mat=hand, parent=hd, coll=c, seg=16, ring=8)
            outline(hd, 0.012); outline(th, 0.01)
            self.hands[k] = hd
            hp = self.hip[k]
            lp = [hp, hp + Vector((0, 0, -s['leg'] / 2)), hp + Vector((0, 0, -s['leg']))]
            self.legs[k] = _curve(self.name + '.leg' + k, lp, s['limb'] * 1.25, limb, self.root, c)
            ft = _sphere(self.name + '.shoe' + k, 0.08, scale=(0.9, 1.5, 0.6), mat=M.principled('Shoe', s['shoe'], rough=0.5), parent=self.root, coll=c, seg=20, ring=10)
            outline(ft, 0.01)
            self.feet[k] = ft

    def _set_curve(self, obj, pts, f):
        sp = obj.data.splines[0]
        for p, c in zip(sp.points, pts):
            p.co = (*c, 1)
            if f is not None: p.keyframe_insert('co', frame=f)

    def pose(self, f=None, hands=None, feet=None, head=(0, 0, 0), torso=(0, 0, 0), brow=(0.0, 0.0),
             hand_rot=None, elbow_pole=None):
        """Key one frame. hands/feet: {'L': Vector, 'R': Vector} targets in TORSO-local (hands) / ROOT-local
        (feet) space. head/torso: (pitch, yaw, roll) radians. brow: (left, right) raise 0..1."""
        s = self.s
        self.torso.rotation_euler = torso
        if f is not None: self.torso.keyframe_insert('rotation_euler', frame=f)
        self.head.rotation_euler = head
        if f is not None: self.head.keyframe_insert('rotation_euler', frame=f)
        for k, amt in zip(('L', 'R'), brow):
            b = self.brows[k]; b.location = self.hc + Vector((0, 0, 0.02 * amt)); b.rotation_euler = (0, (1 if k == 'L' else -1) * -0.25 * amt, 0)
            if f is not None: b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
        for k, sx in (('L', 1), ('R', -1)):
            if hands and k in hands:
                t = Vector(hands[k]); sh = self.shoulder[k]
                l = s['arm'] / 2
                pole = sh + Vector((sx * 0.6, 0.35, -0.5)) if elbow_pole is None else Vector(elbow_pole[k])
                el = two_bone_ik(sh, t, l, l, pole)
                self._set_curve(self.arms[k], [sh, el, t], f)
                self.hands[k].location = t
                if hand_rot: self.hands[k].rotation_euler = hand_rot[k]
                if f is not None:
                    self.hands[k].keyframe_insert('location', frame=f); self.hands[k].keyframe_insert('rotation_euler', frame=f)
            if feet and k in feet:
                t = Vector(feet[k]); hp = self.hip[k]; l = s['leg'] / 2
                kn = two_bone_ik(hp, t, l, l, hp + Vector((0, -1.0, -0.3)))
                self._set_curve(self.legs[k], [hp, kn, t], f)
                self.feet[k].location = t + Vector((0, -0.04, -0.01))
                if f is not None: self.feet[k].keyframe_insert('location', frame=f)
