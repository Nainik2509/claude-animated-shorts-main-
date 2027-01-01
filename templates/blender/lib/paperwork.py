"""Paper + money props (new, 2026-11-20, finland-day-fine): printed slips/tickets with big readable text,
a long receipt ribbon that unrolls/hangs/drags along the ground (segment chain keyed per frame), banknote
stacks with animatable height, a hinged folder, and a prop-attachment helper that moves props between hands
and world spots with blends.

    s = slip('T50', 0.32, 0.42, [('$50', 0.13, '#c0392b', 0.05), ('SPEEDING', 0.045, '#20242a', 0.16)])
    r = Ribbon('Rcpt', width=0.3, length_max=8, header=[('$100,000+', 0.075, '#c0392b', 0.0)])
    r.key(frame, anchor=Vector, front=Vector, length=L, ground_dir=Vector, ground_z=0.0, sway=0.0)
Slip/folder fronts face local -Y with the text; origin at the slip centre."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion
from . import materials as M
from .core import link
from .props import box, text, MeshBuilder

FONT_B = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
FONT_D = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'


def paper_mat(name='Paper', color='#fbfaf4'):
    return bpy.data.materials.get(name) or M.principled(name, color, rough=0.85)


def receipt_mat():
    m = bpy.data.materials.get('ReceiptPaper')
    if m: return m
    m, N, L, p = M._new('ReceiptPaper')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 3.0
    w.inputs['Distortion'].default_value = 0.0
    L.new(tc.outputs['Object'], w.inputs['Vector'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.88
    L.new(w.outputs['Fac'], gt.inputs[0])
    # only print "text lines" in the middle 70% of the width
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ab.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.4; L.new(ab.outputs[0], lt.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(gt.outputs[0], mu.inputs[0]); L.new(lt.outputs[0], mu.inputs[1])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mu.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = M.hexc('#fbfaf2'); mx.inputs[7].default_value = M.hexc('#8a8a90')
    L.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.8
    return m


def _label(name, lines, w, parent, coll, y=-0.003):
    """lines: [(text, size, colour, z_from_top), ...] -> text objects on the slip front."""
    out = []
    for i, (body, size, col, z) in enumerate(lines):
        t = text(f'{name}.t{i}', body, size, bpy.data.materials.get('Ink.' + col) or M.principled('Ink.' + col, col, rough=0.5),
                 (0, y, z), parent=parent, coll=coll, extrude=0.0008, font=FONT_B)
        out.append(t)
    return out


def slip(name, w, h, lines, coll=None, color='#fbfaf4', border=None, thickness=0.004):
    """Paper slip centred on its origin, front -Y. lines z are local heights (centre = 0)."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    box(name + '.paper', (w, thickness, h), (0, 0, 0), paper_mat('Paper.' + color, color), g, coll)
    if border:
        bm = M.principled(name + '.band', border, rough=0.6)
        box(name + '.band', (w, thickness * 1.2, h * 0.12), (0, -0.0005, h / 2 - h * 0.06), bm, g, coll)
    _label(name, lines, w, g, coll, y=-thickness / 2 - 0.001)
    return g


class Ribbon:
    """Long receipt: header piece (with text) + a chain of segments. key() places them along a path that
    hangs from `anchor` down to the ground then runs along `ground_dir`; segments past `length` collapse."""

    def __init__(self, name, width=0.3, seg=0.12, length_max=10.0, header_h=0.5, header=(), coll=None):
        self.name, self.w, self.seg, self.hh = name, width, seg, header_h
        self.n = int(math.ceil(max(0.0, length_max - header_h) / seg)) + 1
        rm = receipt_mat()
        self.head = bpy.data.objects.new(name + '.head', None); link(self.head, coll); self.head.rotation_mode = 'QUATERNION'
        # header hangs DOWN from its origin (top edge) along local -Z
        box(name + '.hpaper', (width, 0.004, header_h), (0, 0, -header_h / 2), paper_mat(), self.head, coll)
        _label(name + '.h', [(b, s, c, -z) for b, s, c, z in header], width, self.head, coll, y=-0.004)
        me = bpy.data.meshes.new(name + '.segm'); bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(width, 0.003, seg * 1.04), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(0, 0, -seg / 2), verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(rm)
        self.segs = []
        for i in range(self.n):
            o = bpy.data.objects.new(f'{name}.s{i:03d}', me); link(o, coll); o.rotation_mode = 'QUATERNION'
            self.segs.append(o)
        self._prevq = {}

    @staticmethod
    def path(anchor, front, ground_dir, ground_z, sway=0.0, drop_fwd=0.15):
        """Returns pos(s), frame(s) for arc length s along the hanging + ground path."""
        A = Vector(anchor); F = Vector(front).normalized(); G = Vector(ground_dir); G.z = 0; G.normalize()
        hang = max(0.0, A.z - ground_z - 0.03)
        bend = 0.35
        def at(s):
            if s <= hang:
                u = s / hang if hang else 1
                off = F * (drop_fwd * u * u) + F.cross(Vector((0, 0, 1))) * sway * math.sin(u * math.pi)
                pos = A + Vector((0, 0, -s)) + off
                tan = Vector((0, 0, -1)); fr = F
                if s > hang - bend:
                    k = (s - (hang - bend)) / bend
                    tan = tan.lerp(G, k * 0.5).normalized(); fr = F.lerp(Vector((0, 0, 1)), k * 0.5).normalized()
                return pos, tan, fr
            base = Vector((A.x, A.y, ground_z + 0.006)) + F * drop_fwd
            pos = base + G * (s - hang)
            tan = G; fr = Vector((0, 0, 1))
            if s < hang + bend:
                k = (s - hang) / bend
                tan = Vector((0, 0, -1)).lerp(G, 0.5 + 0.5 * k).normalized(); fr = F.lerp(Vector((0, 0, 1)), 0.5 + 0.5 * k).normalized()
                pos.z += 0.04 * (1 - k)
            return pos, tan, fr
        return at

    def _q(self, o, tan, fr):
        z = -tan.normalized(); y = -(fr - z * fr.dot(z)); y.normalize(); x = y.cross(z)
        q = Matrix((x, y, z)).transposed().to_quaternion()
        p = self._prevq.get(o.name)
        if p is not None and p.dot(q) < 0: q.negate()
        self._prevq[o.name] = q
        return q

    def key(self, f, anchor, front, length, ground_dir=(0, 1, 0), ground_z=0.0, sway=0.0, hide=False):
        at = self.path(anchor, front, ground_dir, ground_z, sway)
        pos, tan, fr = at(0.0)
        self.head.location = pos; self.head.rotation_quaternion = self._q(self.head, tan, fr)
        sc = 0.0 if hide else 1.0
        self.head.scale = (sc, sc, sc)
        self.head.keyframe_insert('location', frame=f); self.head.keyframe_insert('rotation_quaternion', frame=f)
        self.head.keyframe_insert('scale', frame=f)
        L = max(0.0, length - self.hh)
        for i, o in enumerate(self.segs):
            s0 = self.hh + i * self.seg
            vis = (i * self.seg) < L and not hide
            ss = min(self.seg, s0 + self.seg - self.hh - 0)  # unused
            pos, tan, fr = at(s0)
            o.location = pos; o.rotation_quaternion = self._q(o, tan, fr)
            frac = 1.0 if vis and (i + 1) * self.seg <= L else (max(0.0, (L - i * self.seg) / self.seg) if vis else 0.0)
            o.scale = (1.0, 1.0, max(0.0, frac)) if frac > 0 else (0, 0, 0)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); o.keyframe_insert('scale', frame=f)


def bills_mat():
    m = bpy.data.materials.get('BillStack')
    if m: return m
    m, N, L, p = M._new('BillStack')
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'
    w.inputs['Scale'].default_value = 60; w.inputs['Distortion'].default_value = 0.6
    L.new(tc.outputs['Generated'], w.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = M.hexc('#5f9a5a'); cr.color_ramp.elements[1].color = M.hexc('#e6efd8')
    cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[1].position = 0.75
    L.new(w.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.7
    return m


def note_mat():
    m = bpy.data.materials.get('BillTop')
    if m: return m
    m, N, L, p = M._new('BillTop')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    # green note with a pale oval in the middle
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    L.new(tc.outputs['Generated'], sub.inputs[0])
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = (1.0, 1.9, 0)
    L.new(sub.outputs[0], sc.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sc.outputs[0], ln.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.28; L.new(ln.outputs['Value'], lt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(lt.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = M.hexc('#4f9150'); mx.inputs[7].default_value = M.hexc('#d8ecc4')
    L.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.65
    return m


def cash_stack(name, w=0.32, d=0.16, coll=None, band='#c8a24a'):
    """Banknote stack whose origin is at the bottom centre; animate .scale.z = height (m).
    Returns (stack_root, top_note) - parent extra labels to the root."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    s = bpy.data.objects.new(name + '.body', None); link(s, coll); s.parent = g
    box(name + '.bills', (w, d, 1.0), (0, 0, 0.5), bills_mat(), s, coll, bevel=0.0)
    top = box(name + '.top', (w * 1.01, d * 1.01, 0.006), (0, 0, 0), note_mat(), g, coll)
    g['body'] = s.name; g['top'] = top.name
    return g


def set_stack_height(g, f, h):
    s = bpy.data.objects[g['body']]; t = bpy.data.objects[g['top']]
    s.scale = (1, 1, max(0.001, h)); s.keyframe_insert('scale', frame=f)
    t.location = (0, 0, max(0.001, h) + 0.003); t.keyframe_insert('location', frame=f)


def folder(name, w=0.42, h=0.32, label='DAY FINE', coll=None, color='#2f6fd6', label_color='#ffffff', size=0.06):
    """Hinged folder lying flat (origin at the hinge = left edge, centre); key g['lid'] rotation_euler.y
    from 0 (closed) to -pi (open to the left). Lid front (+Z when closed) carries the label."""
    g = bpy.data.objects.new(name, None); link(g, coll)
    cm = M.principled(name + '.m', color, rough=0.55)
    box(name + '.base', (w, h, 0.006), (w / 2, 0, 0.003), cm, g, coll, bevel=0.003)
    box(name + '.inner', (w * 0.94, h * 0.92, 0.004), (w / 2, 0, 0.008), paper_mat(), g, coll)
    lid = bpy.data.objects.new(name + '.lid', None); link(lid, coll); lid.parent = g; lid.location = (0, 0, 0.012)
    box(name + '.lidb', (w, h, 0.006), (w / 2, 0, 0.003), cm, lid, coll, bevel=0.003)
    t = text(name + '.lab', label, size, M.principled(name + '.lm', label_color, rough=0.5), (w / 2, 0, 0.007), rot=(0, 0, 0),
             parent=lid, coll=coll, extrude=0.0008, font=FONT_B)
    g['lid'] = lid.name
    return g


class Attach:
    """Move a prop between holders over time. holders: [(t, spec)], spec = ('hand', bean_state_fn, side, offset, rot)
    or ('world', loc, rot_euler). Blends over `blend` s after each switch. world(t) supplied by the caller."""

    def __init__(self, obj, holders, blend=0.25):
        self.o, self.h, self.blend = obj, holders, blend
        obj.rotation_mode = 'QUATERNION'

    def _eval(self, spec, t):
        if spec[0] == 'world':
            loc, rot = spec[1], spec[2]
            if callable(loc): loc = loc(t)
            if callable(rot): rot = rot(t)
            from mathutils import Euler
            return Vector(loc), Euler(rot).to_quaternion()
        _, mat_fn, off, rot = spec
        from mathutils import Euler
        Mw = mat_fn(t)  # world matrix of the hand (4x4)
        q = Mw.to_quaternion() @ Euler(rot).to_quaternion()
        return Mw @ Vector(off), q

    def key(self, f, t):
        cur = 0
        for i, (t0, _) in enumerate(self.h):
            if t >= t0: cur = i
        p, q = self._eval(self.h[cur][1], t)
        if cur > 0 and t - self.h[cur][0] < self.blend:
            k = (t - self.h[cur][0]) / self.blend; k = k * k * (3 - 2 * k)
            p0, q0 = self._eval(self.h[cur - 1][1], t)
            p = p0.lerp(p, k); q = q0.slerp(q, k)
        self.o.location = p; self.o.rotation_quaternion = q
        self.o.keyframe_insert('location', frame=f); self.o.keyframe_insert('rotation_quaternion', frame=f)
