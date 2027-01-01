"""Procedural set pieces that the CC0 kits lack: art-deco facades, palms, neon signs, roads/sidewalks.
All deterministic (seeded random)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from . import materials as M
from .core import link

# ---------------------------------------------------------------- primitives

def box(name, size, loc, mat=None, parent=None, coll=None, bevel=0.0, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o, coll)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    if mat: me.materials.append(mat)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 3
        b.limit_method = 'ANGLE'; o.modifiers.new('WN', 'WEIGHTED_NORMAL').keep_sharp = True
    return o


def cylinder(name, r, h, loc, mat=None, parent=None, coll=None, seg=32, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new(name, me); link(o, coll); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    if mat: me.materials.append(mat)
    return o


def tube(name, pts, radius, mat, parent=None, coll=None, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); link(o, coll)
    if parent: o.parent = parent
    return o


def text(name, body, size, mat, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), parent=None, coll=None,
         extrude=0.02, font='/System/Library/Fonts/Supplemental/Futura.ttc', align='CENTER', spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude; cu.space_character = spacing
    cu.space_line = 0.9
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); link(o, coll); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o


def neon_sign(name, body, size, color, loc, rot, parent=None, coll=None, board='#14101c', border=None,
              strength=30, pad=(0.35, 0.25), vertical=False, font='/System/Library/Fonts/Supplemental/Futura.ttc'):
    """Neon letters on a dark board with an optional neon border tube. Local front = -Y."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc; g.rotation_euler = rot
    if parent: g.parent = parent
    nm = M.neon(name + '.neon', color, strength)
    if vertical: body = '\n'.join(body)
    t = text(name + '.txt', body, size, nm, (0, -0.06, 0), parent=g, coll=coll, extrude=0.015, font=font)
    bpy.context.view_layer.update()
    d = t.dimensions
    w, h = d.x + pad[0] * 2 * size, d.y + pad[1] * 2 * size
    if board:
        box(name + '.board', (w, 0.1, h), (0, 0.02, 0), M.principled(name + '.bm', board, rough=0.4), g, coll, bevel=0.02)
    if border:
        bm = M.neon(name + '.border', border, strength * 0.8)
        hw, hh = w / 2 - 0.05, h / 2 - 0.05
        tube(name + '.tube', [(-hw, -0.07, -hh), (hw, -0.07, -hh), (hw, -0.07, hh), (-hw, -0.07, hh)], 0.025, bm, g, coll, cyclic=True)
    g['size'] = (w, h)
    return g

# ---------------------------------------------------------------- art-deco facade

def deco_building(name, origin, facing_deg, width, depth, floors, wall_tex, wall='#f6c6d0', trim='#fbf3e6',
                  accent='#3fc7c0', neon_color='#ff4fa3', neon2='#3ef0ff', sign=None, sign_color=None,
                  seed=1, coll=None, floor_h=3.1, fin=True, lit=0.45, ground='shop', awning='#2fb3a8'):
    """Pastel Miami-deco hotel: stucco mass, protruding piers + 'eyebrow' sunshades per floor, window
    bands (randomly lit), stepped parapet, central fin with vertical neon sign, neon roof/eyebrow bands,
    lit shopfront with canopy. Front face is local -Y; origin = front-centre at ground."""
    rnd = random.Random(seed)
    g = bpy.data.objects.new(name, None); link(g, coll)
    g.location = origin; g.rotation_euler = (0, 0, math.radians(facing_deg))
    H = floors * floor_h + 1.2
    wallm = M.textured(name + '.wall', wall_tex, scale=0.35, tint=wall, tint_amount=0.65, normal_strength=0.6)
    trimm = M.textured(name + '.trim', wall_tex, scale=0.35, tint=trim, tint_amount=0.75, normal_strength=0.4)
    accm = M.principled(name + '.acc', accent, rough=0.45)
    glass_dark = M.principled(name + '.gd', '#16202c', rough=0.06, coat=1.0, spec=0.9)
    glass_lit = M.emissive(name + '.gl', '#ffb86b', 2.2, base='#3a2a1c')
    glass_lit2 = M.emissive(name + '.gl2', '#ffd9a8', 1.4, base='#3a2a1c')
    nm = M.neon(name + '.n1', neon_color, 22); nm2 = M.neon(name + '.n2', neon2, 18)
    # main mass
    box(name + '.mass', (width, depth, H), (0, depth / 2, H / 2), wallm, g, coll, bevel=0.06)
    # ground floor shopfront
    gh = 3.4
    box(name + '.base', (width + 0.1, 0.25, 0.5), (0, -0.05, 0.25), trimm, g, coll, bevel=0.03)
    if ground == 'shop':
        box(name + '.shopglass', (width * 0.8, 0.1, gh - 0.9), (0, 0.02, 0.5 + (gh - 0.9) / 2), M.emissive(name + '.shop', '#ffcf8a', 3.0, base='#2a1a10'), g, coll)
        for i in range(6):  # mullions
            x = -width * 0.4 + i * width * 0.8 / 5
            box(name + '.mul', (0.08, 0.14, gh - 0.9), (x, -0.02, 0.5 + (gh - 0.9) / 2), trimm, g, coll)
        # canopy (eyebrow) over the shop with neon strip underneath
        box(name + '.canopy', (width * 0.92, 1.6, 0.18), (0, -0.8, gh), M.principled(name + '.aw', awning, rough=0.35, coat=0.5), g, coll, bevel=0.04)
        tube(name + '.cneon', [(-width * 0.45, -1.62, gh - 0.02), (width * 0.45, -1.62, gh - 0.02)], 0.03, nm2, g, coll)
    # upper floors: piers, eyebrows, windows
    bays = max(3, int(width / 2.6))
    bw = width / bays
    for fl in range(1, floors):
        z0 = fl * floor_h + 0.6
        for b in range(bays):
            x = -width / 2 + bw * (b + 0.5)
            if fin and abs(x) < bw * 0.6: continue
            m = glass_lit if rnd.random() < lit else (glass_lit2 if rnd.random() < 0.15 else glass_dark)
            box(name + '.win', (bw * 0.62, 0.06, floor_h * 0.52), (x, -0.02, z0 + floor_h * 0.45), m, g, coll)
            # window frame / mullion cross
            box(name + '.wm', (0.05, 0.1, floor_h * 0.52), (x, -0.05, z0 + floor_h * 0.45), trimm, g, coll)
        # eyebrow sunshade with a thin shadow line
        box(name + '.brow', (width + 0.2, 0.55, 0.12), (0, -0.27, z0 + floor_h * 0.78), trimm, g, coll, bevel=0.03)
        if fl % 2 == 0 and neon_color:
            tube(name + '.bneon', [(-width / 2, -0.56, z0 + floor_h * 0.74), (width / 2, -0.56, z0 + floor_h * 0.74)], 0.022, nm, g, coll)
    for b in range(bays + 1):  # piers
        x = -width / 2 + bw * b
        if fin and abs(x) < bw * 0.6: continue
        box(name + '.pier', (0.32, 0.3, H - gh - 0.2), (x if b not in (0, bays) else x * 0.995, -0.12, gh + (H - gh - 0.2) / 2), wallm, g, coll, bevel=0.04)
    # stepped parapet + accent band
    box(name + '.parapet', (width + 0.3, depth + 0.3, 0.6), (0, depth / 2, H + 0.3), trimm, g, coll, bevel=0.05)
    box(name + '.band', (width + 0.32, 0.05, 0.22), (0, -0.16, H + 0.12), accm, g, coll)
    if neon_color:
        tube(name + '.rneon', [(-width / 2 - 0.15, -0.2, H + 0.62), (width / 2 + 0.15, -0.2, H + 0.62)], 0.03, nm, g, coll)
    if fin:
        fw = min(2.2, bw * 0.9)
        # ziggurat: stepped central tower rising above the roof
        for i, (wf, hf) in enumerate(((1.0, 2.2), (0.7, 3.4), (0.42, 4.6))):
            box(name + '.zig', (fw * wf * 1.6, 1.4 - i * 0.2, hf), (0, -0.25, H + hf / 2), trimm if i % 2 == 0 else wallm, g, coll, bevel=0.05)
        box(name + '.fin', (fw * 0.55, 1.2, H - gh + 2.5), (0, -0.7, gh + (H - gh + 2.5) / 2 + 0.3), trimm, g, coll, bevel=0.05)
        box(name + '.finacc', (fw * 0.6, 0.1, H - gh + 2.3), (0, -1.28, gh + (H - gh + 2.5) / 2 + 0.3), accm, g, coll)
        if sign:
            n = len(sign); size = min(1.05, (H - gh) / (n * 1.1))
            neon_sign(name + '.vsign', sign, size, sign_color or neon_color, (0, -1.36, gh + (H - gh + 2.5) / 2 + 0.3),
                      (0, 0, 0), g, coll, board=None, vertical=True, strength=40)
            tube(name + '.fineon', [(-fw * 0.3, -1.36, gh + 0.4), (-fw * 0.3, -1.36, H + 2.6), (fw * 0.3, -1.36, H + 2.6), (fw * 0.3, -1.36, gh + 0.4)], 0.03, nm2, g, coll)
    return g

# ---------------------------------------------------------------- palm

def _frond_mesh(name, length, width, droop, fold=0.35, seg=18):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    uv_l = bm.loops.layers.uv.new()
    rows = []
    for i in range(seg + 1):
        s = i / seg
        w = width * (math.sin(math.pi * min(1.0, s * 1.05)) ** 0.6) * (1 - 0.3 * s)
        y = length * s
        z = droop[0] * s - droop[1] * s * s
        row = []
        for j, a in enumerate((-1, 0, 1)):
            row.append(bm.verts.new((a * w, y, z - abs(a) * w * fold)))
        rows.append(row)
    bm.verts.ensure_lookup_table()
    for i in range(seg):
        for j in range(2):
            f = bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
            for l in f.loops:
                ii = next(k for k in range(seg + 1) if l.vert in rows[k]); jj = rows[ii].index(l.vert)
                l[uv_l].uv = (ii / seg, jj / 2)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def palm_materials():
    if 'PalmLeaf' in bpy.data.materials: return bpy.data.materials['PalmLeaf'], bpy.data.materials['PalmTrunk'], bpy.data.materials['PalmDead']
    def leaf(name, c1, c2):
        m, N, L, p = M._new(name)
        uv = N.new('ShaderNodeUVMap')
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'], sep.inputs[0])
        # herringbone leaflet cut: fract(u*N - |v-0.5|*k) < 0.7, plus solid midrib
        av = N.new('ShaderNodeMath'); av.operation = 'SUBTRACT'; av.inputs[1].default_value = 0.5
        L.new(sep.outputs['Y'], av.inputs[0])
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(av.outputs[0], ab.inputs[0])
        k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 9.0; L.new(ab.outputs[0], k.inputs[0])
        u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = 46.0; L.new(sep.outputs['X'], u.inputs[0])
        d = N.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; L.new(u.outputs[0], d.inputs[0]); L.new(k.outputs[0], d.inputs[1])
        fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(d.outputs[0], fr.inputs[0])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.62; L.new(fr.outputs[0], lt.inputs[0])
        mid = N.new('ShaderNodeMath'); mid.operation = 'LESS_THAN'; mid.inputs[1].default_value = 0.035; L.new(ab.outputs[0], mid.inputs[0])
        mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(lt.outputs[0], mx.inputs[0]); L.new(mid.outputs[0], mx.inputs[1])
        L.new(mx.outputs[0], p.inputs['Alpha'])
        cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = M.hexc(c1); cr.color_ramp.elements[1].color = M.hexc(c2)
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3
        L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.45
        p.inputs['Subsurface Weight'].default_value = 0.0
        p.inputs['Transmission Weight'].default_value = 0.0
        p.inputs['Specular IOR Level'].default_value = 0.6
        m.surface_render_method = 'DITHERED'
        m.use_backface_culling = False
        return m
    lm = leaf('PalmLeaf', '#1f5a26', '#5f9a32')
    dm = leaf('PalmDead', '#6b5428', '#a8874a')
    tm, N, L, p = M._new('PalmTrunk')
    w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 8
    w.inputs['Distortion'].default_value = 2; w.inputs['Detail'].default_value = 3
    tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], w.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = M.hexc('#4a3c2e'); cr.color_ramp.elements[1].color = M.hexc('#9a8a72')
    L.new(w.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(w.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], p.inputs['Normal']); p.inputs['Roughness'].default_value = 0.85
    return lm, tm, dm


def palm(name, loc, height=9.0, lean=(0.6, 0.2), seed=1, coll=None, fronds=15):
    """Royal/coconut palm: tapered, curved, ring-banded trunk + drooping cut-leaflet fronds + coconuts."""
    rnd = random.Random(seed)
    lm, tm, dm = palm_materials()
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc
    cu = bpy.data.curves.new(name + '.trunk', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 4
    sp = cu.splines.new('NURBS'); n = 7; sp.points.add(n - 1); sp.order_u = 4; sp.use_endpoint_u = True
    top = None
    for i, p in enumerate(sp.points):
        s = i / (n - 1)
        x = lean[0] * s * s; y = lean[1] * s * s
        p.co = (x, y, height * s, 1); p.radius = 0.24 - 0.1 * s + (0.08 if i == 0 else 0)
        top = Vector((x, y, height * s))
    cu.materials.append(tm)
    tr = bpy.data.objects.new(name + '.trunk', cu); link(tr, coll); tr.parent = g
    crown = bpy.data.objects.new(name + '.crown', None); link(crown, coll); crown.parent = g; crown.location = top
    for i in range(fronds):
        a = 2 * math.pi * i / fronds + rnd.uniform(-0.15, 0.15)
        tilt = rnd.uniform(-0.35, 0.55)  # upward early fronds, drooping late ones
        L = rnd.uniform(3.2, 4.2)
        me = _frond_mesh(f'{name}.frond{i}', L, rnd.uniform(0.55, 0.75), (L * (0.35 + tilt * 0.6), L * (0.9 + 0.3 * rnd.random())))
        me.materials.append(lm)
        fo = bpy.data.objects.new(f'{name}.frond{i}', me); link(fo, coll); fo.parent = crown
        fo.rotation_euler = (0, rnd.uniform(-0.15, 0.15), a)
    for i in range(4):  # dead hanging fronds
        a = rnd.uniform(0, 2 * math.pi)
        me = _frond_mesh(f'{name}.dead{i}', 2.4, 0.4, (-0.4, 1.6))
        me.materials.append(dm)
        fo = bpy.data.objects.new(f'{name}.dead{i}', me); link(fo, coll); fo.parent = crown
        fo.location = (0, 0, -0.25); fo.rotation_euler = (0, 0, a)
    nut = M.principled('Coconut', '#5a3a1e', rough=0.6)
    for i in range(5):
        a = 2 * math.pi * i / 5
        me = bpy.data.meshes.new('nut'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.13); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(nut)
        o = bpy.data.objects.new('nut', me); link(o, coll); o.parent = crown; o.location = (math.cos(a) * 0.22, math.sin(a) * 0.22, -0.3)
    g['crown'] = crown.name
    return g


def sway(palm_root, frames, fps, amp=0.04, freq=0.35, phase=0.0):
    """Wind: rotate the crown with a slow deterministic sway."""
    crown = bpy.data.objects[palm_root['crown']]
    for f in frames:
        t = (f - 1) / fps
        crown.rotation_euler = (amp * math.sin(t * freq * 6.28 + phase), amp * 0.7 * math.sin(t * freq * 4.1 + phase * 1.7), 0)
        crown.keyframe_insert('rotation_euler', frame=f)


# ================================================================ detailed facade kit (v2)
# Everything for one building is merged into ONE mesh with material slots (MeshBuilder) -> few objects,
# fast scene sync, and one bevel modifier softens every edge.

SHOP_NAMES = ['CAFE', 'GELATO', 'SURF SHOP', 'DINER', 'BOOKS', 'PHARMACY', 'PIZZA', 'JUICE BAR', 'BARBER',
              'LAUNDRY', 'TACOS', 'RECORDS', 'BAKERY', 'FLOWERS', 'ARCADE', 'NOODLES']


class MeshBuilder:
    def __init__(self, name):
        self.name = name; self.bm = bmesh.new(); self.mats = []; self._mi = {}

    def mat(self, m):
        if m.name not in self._mi:
            self._mi[m.name] = len(self.mats); self.mats.append(m)
        return self._mi[m.name]

    def box(self, size, loc, m, rot=(0, 0, 0)):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = r['verts']
        bmesh.ops.scale(self.bm, vec=size, verts=vs)
        if any(rot):
            from mathutils import Euler
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Euler(rot).to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=loc, verts=vs)
        mi = self.mat(m)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = mi

    def cyl(self, r, h, loc, m, seg=16, rot=(0, 0, 0)):
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
        vs = res['verts']
        if any(rot):
            from mathutils import Euler
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=Euler(rot).to_matrix(), verts=vs)
        bmesh.ops.translate(self.bm, vec=loc, verts=vs)
        mi = self.mat(m)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = mi; f.smooth = len(f.verts) == 4

    def build(self, parent=None, coll=None, bevel=0.025):
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        o = bpy.data.objects.new(self.name, me); link(o, coll)
        if parent: o.parent = parent
        if bevel:
            b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
            b.angle_limit = math.radians(40); b.harden_normals = True
            o.modifiers.new('WN', 'WEIGHTED_NORMAL').keep_sharp = True
        return o


def stripes(name, c1, c2, width=0.25, axis='X', rough=0.6):
    """Awning / deckchair stripes in object space."""
    m, N, L, p = M._new(name)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = width * 2
    L.new(sep.outputs[axis], d.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(d.outputs[0], fr.inputs[0])
    st = N.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.5; L.new(fr.outputs[0], st.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(st.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = M.hexc(c1); mx.inputs[7].default_value = M.hexc(c2)
    L.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = 0.4
    return m


def tiles(name, c1, c2, size=0.3, grout='#e8e2d8', rough=0.25):
    """Glossy checker/terrazzo tile band (object space) with grout lines."""
    m, N, L, p = M._new(name)
    tc = N.new('ShaderNodeTexCoord')
    ch = N.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value = 1.0 / size
    ch.inputs['Color1'].default_value = M.hexc(c1); ch.inputs['Color2'].default_value = M.hexc(c2)
    L.new(tc.outputs['Object'], ch.inputs['Vector'])
    br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0 / size; br.inputs['Mortar Size'].default_value = 0.012
    br.offset = 0.0; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1)
    br.inputs['Mortar'].default_value = M.hexc(grout); br.inputs['Row Height'].default_value = 1.0; br.inputs['Brick Width'].default_value = 1.0
    L.new(tc.outputs['Object'], br.inputs['Vector'])
    mm = N.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1
    L.new(ch.outputs['Color'], mm.inputs[6]); L.new(br.outputs['Color'], mm.inputs[7])
    L.new(mm.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = 0.4
    return m


def _kitmats():
    if 'Kit.glass' in bpy.data.materials:
        return {k: bpy.data.materials['Kit.' + k] for k in ('glass', 'shopglass', 'dark', 'steel', 'warm', 'cool', 'tv', 'shelf', 'counter', 'floor', 'ceil', 'white')}
    k = {}
    k['glass'] = M.principled('Kit.glass', '#141c26', rough=0.05, coat=1.0, spec=0.9)
    sg = M.principled('Kit.shopglass', '#ffffff', rough=0.02, spec=1.0); sg.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.1
    sg.surface_render_method = 'DITHERED'; k['shopglass'] = sg
    k['dark'] = M.principled('Kit.dark', '#1d1b22', rough=0.5)
    k['steel'] = M.principled('Kit.steel', '#9aa0a8', rough=0.35, metal=0.8)
    k['warm'] = M.emissive('Kit.warm', '#ffb870', 2.0, base='#3a2a1c')
    k['cool'] = M.emissive('Kit.cool', '#ffe2bc', 1.2, base='#3a2a1c')
    k['tv'] = M.emissive('Kit.tv', '#7fb6ff', 1.6, base='#1c2a3a')
    k['shelf'] = M.principled('Kit.shelf', '#c9a27a', rough=0.6)
    k['counter'] = M.principled('Kit.counter', '#f4efe6', rough=0.3, coat=0.5)
    k['floor'] = tiles('Kit.floor', '#f2ece2', '#2a2a30', 0.45)
    k['ceil'] = M.emissive('Kit.ceil', '#fff4e0', 3.5, base='#ffffff')
    k['white'] = M.principled('Kit.white', '#f6f2ea', rough=0.5)
    return k


PRODUCT_COLS = ['#ff4f6d', '#ffd23f', '#3fc7c0', '#5b7cff', '#ff8a3d', '#a8e05f', '#f5f0e6', '#c86bff']


def _products():
    if 'Kit.prod0' in bpy.data.materials: return [bpy.data.materials[f'Kit.prod{i}'] for i in range(len(PRODUCT_COLS))]
    return [M.principled(f'Kit.prod{i}', c, rough=0.4, coat=0.3) for i, c in enumerate(PRODUCT_COLS)]


def shopfront(mb, x0, width, height, depth, rnd, K, trim_m, kind='shop'):
    """Recessed open ground-floor unit into MeshBuilder mb (local front = -Y at y=0): lit interior with
    tiled floor, back wall, ceiling light strips, shelves stocked with coloured products, a counter,
    thin reflective glass, mullions and door. Returns the sign anchor (x, y, z)."""
    prods = _products()
    xc = x0 + width / 2
    mb.box((width, 0.1, height), (xc, depth, height / 2), K['white'])                     # back wall
    mb.box((width, depth, 0.05), (xc, depth / 2, 0.025), K['floor'])                       # floor
    mb.box((width, depth, 0.1), (xc, depth / 2, height + 0.05), K['white'])               # ceiling
    for sx in (-1, 1):
        mb.box((0.15, depth, height), (xc + sx * width / 2, depth / 2, height / 2), trim_m)  # side walls
    for i in range(2):
        mb.box((width * 0.8, 0.12, 0.04), (xc, depth * (0.3 + 0.4 * i), height - 0.03), K['ceil'])  # light strips
    # back shelves with products
    for r_ in range(4):
        z = 0.5 + r_ * 0.55
        mb.box((width * 0.85, 0.35, 0.04), (xc, depth - 0.25, z), K['shelf'])
        n = int(width * 3.2)
        for j in range(n):
            if rnd.random() < 0.15: continue
            w = rnd.uniform(0.12, 0.22); h = rnd.uniform(0.16, 0.42)
            mb.box((w, 0.2, h), (xc - width * 0.42 + (j + 0.5) * width * 0.84 / n, depth - 0.25, z + 0.02 + h / 2), rnd.choice(prods))
    # counter
    mb.box((width * 0.45, 0.6, 1.0), (xc + width * 0.18, depth * 0.45, 0.5), K['counter'])
    mb.box((width * 0.47, 0.66, 0.05), (xc + width * 0.18, depth * 0.45, 1.02), K['dark'])
    # glass + mullions + transom + door frame
    mb.box((width - 0.2, 0.02, height - 0.5), (xc, 0.0, 0.25 + (height - 0.5) / 2), K['shopglass'])
    for i in range(4):
        mb.box((0.07, 0.12, height - 0.4), (x0 + 0.1 + i * (width - 0.2) / 3, -0.02, 0.2 + (height - 0.4) / 2), K['steel'])
    mb.box((width, 0.14, 0.08), (xc, -0.02, height * 0.78), K['steel'])
    mb.box((width + 0.1, 0.25, 0.3), (xc, -0.05, 0.15), trim_m)                              # kick plate
    return (xc, -0.05, height + 0.45)


def deco_hotel(name, origin, facing_deg, width, depth, floors, wall_tex, wall='#f6c6d0', trim='#fbf3e6',
               accent='#3fc7c0', awning=('#ff6f91', '#fff4ea'), neon_color='#ff4fa3', neon2='#3ef0ff',
               sign=None, shops=None, number=None, seed=1, coll=None, floor_h=3.1, lit=0.5, balconies=True,
               fin=True, ac_units=True, planters=True, neon=True):
    """Detailed Miami-deco building (v2). Ground floor: 1-3 open shop units with lit stocked interiors,
    striped awnings and readable shop-name signs, address number, tiled base band. Upper floors: framed
    windows (frame, mullion cross, sill, randomly lit warm/cool/TV), eyebrow sunshades, balconies with
    railings, AC units, piers; stepped parapet, cornice bands, ziggurat fin with vertical neon name.
    Merged into a few meshes. Front = local -Y; origin = front-centre at ground."""
    rnd = random.Random(seed); K = _kitmats()
    g = bpy.data.objects.new(name, None); link(g, coll)
    g.location = origin; g.rotation_euler = (0, 0, math.radians(facing_deg))
    gh = 3.6; H = gh + (floors - 1) * floor_h + 1.0
    wallm = M.textured(name + '.wall', wall_tex, scale=0.35, tint=wall, tint_amount=0.65, normal_strength=0.6)
    trimm = M.textured(name + '.trim', wall_tex, scale=0.35, tint=trim, tint_amount=0.75, normal_strength=0.4)
    accm = M.principled(name + '.acc', accent, rough=0.45, coat=0.3)
    tilem = tiles(name + '.tile', accent, trim, 0.22)
    awm = stripes(name + '.awn', awning[0], awning[1], 0.22)
    mb = MeshBuilder(name + '.geo')
    # masses: upper body + ground floor shell
    mb.box((width, depth, H - gh), (0, depth / 2, gh + (H - gh) / 2), wallm)
    # ground floor: shop units separated by piers
    n_shop = max(1, min(3, int(width / 6.5)))
    sw = (width - 0.6 * (n_shop + 1)) / n_shop
    anchors = []
    for i in range(n_shop):
        x0 = -width / 2 + 0.6 + i * (sw + 0.6)
        anchors.append(shopfront(mb, x0, sw, gh - 0.5, 3.2, rnd, K, trimm))
    for i in range(n_shop + 1):
        x = -width / 2 + 0.3 + i * (sw + 0.6)
        mb.box((0.6, 0.4, gh), (x, 0.0, gh / 2), wallm)
        mb.box((0.62, 0.42, 0.9), (x, 0.0, 0.45), tilem)                       # tiled pier base
    mb.box((width, 3.4, 0.6), (0, 1.5, gh - 0.2), wallm)                       # slab over shops
    mb.box((width + 0.2, 0.2, 0.35), (0, -0.12, gh - 0.1), accm)              # fascia band
    # upper floors
    bays = max(3, int(width / 2.4)); bw = width / bays
    for fl in range(1, floors):
        z0 = gh + (fl - 1) * floor_h
        for b in range(bays):
            x = -width / 2 + bw * (b + 0.5)
            if fin and abs(x) < bw * 0.6: continue
            ww, wh = bw * 0.58, floor_h * 0.55; wz = z0 + floor_h * 0.48
            r = rnd.random()
            gm = K['warm'] if r < lit else (K['tv'] if r < lit + 0.06 else (K['cool'] if r < lit + 0.16 else K['glass']))
            mb.box((ww, 0.05, wh), (x, -0.01, wz), gm)
            mb.box((ww + 0.16, 0.12, 0.08), (x, -0.05, wz + wh / 2 + 0.04), trimm)       # head
            mb.box((ww + 0.24, 0.22, 0.08), (x, -0.1, wz - wh / 2 - 0.04), trimm)        # sill
            for sx in (-1, 1): mb.box((0.08, 0.12, wh), (x + sx * (ww / 2 + 0.04), -0.05, wz), trimm)  # jambs
            mb.box((0.04, 0.08, wh), (x, -0.04, wz), K['white'])                          # mullion
            mb.box((ww, 0.08, 0.04), (x, -0.04, wz + wh * 0.18), K['white'])              # transom bar
            if gm in (K['warm'], K['cool']) and rnd.random() < 0.5:                       # half-drawn blind
                mb.box((ww - 0.04, 0.03, wh * rnd.uniform(0.2, 0.5)), (x, 0.03, wz + wh * 0.3), K['white'])
            if balconies and fl % 2 == 1 and b % 2 == 0 and not (fin and abs(x) < bw * 1.6):
                bz = z0 + 0.15
                mb.box((bw * 0.9, 0.9, 0.12), (x, -0.45, bz), trimm)
                mb.box((bw * 0.9, 0.04, 0.05), (x, -0.88, bz + 0.95), K['steel'])
                for k in range(int(bw * 0.9 / 0.14)):
                    mb.box((0.025, 0.025, 0.9), (x - bw * 0.43 + k * 0.14, -0.88, bz + 0.5), K['steel'])
            elif ac_units and rnd.random() < 0.18:
                mb.box((0.6, 0.45, 0.42), (x, -0.25, wz - wh / 2 - 0.3), K['white'])        # AC unit
                mb.cyl(0.15, 0.02, (x, -0.48, wz - wh / 2 - 0.3), K['dark'], rot=(math.pi / 2, 0, 0))
        mb.box((width + 0.3, 0.6, 0.12), (0, -0.3, z0 + floor_h * 0.85), trimm)   # eyebrow sunshade
    for b in range(bays + 1):  # piers
        x = -width / 2 + bw * b
        if fin and abs(x) < bw * 0.6: continue
        mb.box((0.3, 0.3, H - gh), (x, -0.12, gh + (H - gh) / 2), wallm)
    # parapet + cornice bands
    mb.box((width + 0.3, depth + 0.3, 0.6), (0, depth / 2, H + 0.3), trimm)
    mb.box((width + 0.34, 0.06, 0.22), (0, -0.17, H + 0.1), accm)
    mb.box((width + 0.34, 0.06, 0.08), (0, -0.17, H + 0.42), accm)
    if fin:
        fw = min(2.2, bw * 0.9)
        for i, (wf, hf) in enumerate(((1.0, 2.2), (0.7, 3.4), (0.42, 4.6))):
            mb.box((fw * wf * 1.6, 1.4 - i * 0.2, hf), (0, -0.25, H + hf / 2), trimm if i % 2 == 0 else wallm)
        mb.box((fw * 0.55, 1.2, H - gh + 2.5), (0, -0.7, gh + (H - gh + 2.5) / 2 + 0.3), trimm)
        mb.box((fw * 0.6, 0.1, H - gh + 2.3), (0, -1.28, gh + (H - gh + 2.5) / 2 + 0.3), accm)
    mb.build(g, coll)
    # striped awnings over each shop (separate: they use object-space stripes)
    for (ax, ay, az) in anchors:
        aw = MeshBuilder(name + '.awning')
        aw.box((sw, 1.6, 0.06), (0, -0.8, 0), awm, rot=(math.radians(-18), 0, 0))
        aw.box((sw, 0.04, 0.3), (0, -1.58, -0.38), awm)
        o = aw.build(g, coll, bevel=0.01); o.location = (ax, 0, gh - 0.75)
    # signage: shop names (lit letters on fascia), address number, menus
    names = shops or rnd.sample(SHOP_NAMES, n_shop)
    for (ax, ay, az), nm in zip(anchors, names):
        col = rnd.choice(['#fff2c8', '#3ef0ff', '#ff6fb0', '#ffe35a'])
        neon_sign(name + '.shop', nm, 0.42, col, (ax, -0.28, gh - 0.1), (0, 0, 0), g, coll, board=None, strength=14)
    if number:
        text(name + '.num', str(number), 0.32, M.principled(name + '.numm', '#20242c', rough=0.3, metal=0.6),
             (anchors[0][0] - sw / 2 - 0.05, -0.23, gh * 0.55), parent=g, coll=coll, extrude=0.02,
             font='/System/Library/Fonts/Supplemental/Futura.ttc')
    if fin and sign:
        n = len(sign); size = min(1.05, (H - gh) / (n * 1.1))
        neon_sign(name + '.vsign', sign, size, neon_color, (0, -1.36, gh + (H - gh + 2.5) / 2 + 0.3), (0, 0, 0), g, coll,
                  board=None, vertical=True, strength=35)
    if neon:
        nm1 = M.neon(name + '.n1', neon_color, 18); nm2 = M.neon(name + '.n2', neon2, 16)
        tube(name + '.rneon', [(-width / 2 - 0.15, -0.21, H + 0.62), (width / 2 + 0.15, -0.21, H + 0.62)], 0.03, nm1, g, coll)
        if fin:
            fw = min(2.2, bw * 0.9)
            tube(name + '.fineon', [(-fw * 0.3, -1.36, gh + 0.4), (-fw * 0.3, -1.36, H + 2.6), (fw * 0.3, -1.36, H + 2.6), (fw * 0.3, -1.36, gh + 0.4)], 0.03, nm2, g, coll)
    g['shop_anchors'] = [list(a) for a in anchors]
    return g


def menu_board(name, loc, rot_z, coll=None, title='MENU', lines=('COFFEE  3', 'CUBANO  9', 'MANGO SMOOTHIE  6')):
    """Sidewalk A-frame chalkboard with readable text."""
    g = bpy.data.objects.new(name, None); link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot_z)
    wood = M.principled('Kit.wood', '#8a5a34', rough=0.6); chalk = M.principled('Kit.chalk', '#1e2a24', rough=0.8)
    ink = M.principled('Kit.chalkink', '#f4f0e0', rough=0.9)
    for sx in (-1, 1):
        box(name + '.leg', (0.04, 0.04, 1.0), (sx * 0.3, -0.12, 0.5), wood, g, coll, rot=(math.radians(10), 0, 0))
    box(name + '.board', (0.6, 0.03, 0.8), (0, -0.14, 0.6), chalk, g, coll, rot=(math.radians(10), 0, 0))
    t = text(name + '.t', title + '\n' + '\n'.join(lines), 0.07, ink, (0, -0.17, 0.62), rot=(math.radians(90 + 10), 0, 0),
             parent=g, coll=coll, extrude=0.002)
    t.data.space_line = 1.3
    return g


def tower(name, origin, facing_deg, width, depth, floors, wall_tex, wall='#f4e9d8', band='#2fb3a8', glass='#8fd3e8',
          numbers=True, roof_sign=None, roof_color='#ff4f6d', seed=3, coll=None, floor_h=3.2):
    """Tall mid-century tower: alternating stucco spandrel bands + glazed ribbon windows with mullions,
    corner balconies, big numbered floor plaques on the front edge, stepped crown and a rooftop letter sign."""
    rnd = random.Random(seed); K = _kitmats()
    g = bpy.data.objects.new(name, None); link(g, coll)
    g.location = origin; g.rotation_euler = (0, 0, math.radians(facing_deg))
    H = floors * floor_h
    wallm = M.textured(name + '.wall', wall_tex, scale=0.3, tint=wall, tint_amount=0.7, normal_strength=0.5)
    bandm = M.principled(name + '.band', band, rough=0.4, coat=0.3)
    glm = M.principled(name + '.gl', glass, rough=0.04, coat=1.0, spec=1.0)
    mb = MeshBuilder(name + '.geo')
    mb.box((width, depth, H), (0, depth / 2, H / 2), wallm)
    n_m = int(width / 1.4)
    for fl in range(floors):
        z = fl * floor_h
        mb.box((width + 0.12, 0.2, 0.35), (0, -0.08, z + 0.2), bandm)                   # floor band
        r = rnd.random()
        mb.box((width - 1.2, 0.06, floor_h * 0.55), (-0.3, -0.02, z + floor_h * 0.6),
               glm if r > 0.25 else (K['warm'] if r > 0.1 else K['cool']))                   # ribbon window
        for k in range(n_m + 1):
            mb.box((0.08, 0.14, floor_h * 0.55), (-width / 2 + 0.3 + k * (width - 1.2) / n_m, -0.06, z + floor_h * 0.6), K['white'])
        if fl % 2 == 0:  # corner balcony (right edge)
            mb.box((1.6, 1.2, 0.12), (width / 2 - 0.5, -0.6, z + 0.3), wallm)
            mb.box((1.6, 0.05, 0.9), (width / 2 - 0.5, -1.18, z + 0.8), bandm)
    # crown
    for i, (wf, hf) in enumerate(((0.8, 1.6), (0.55, 1.6), (0.3, 3.0))):
        mb.box((width * wf, depth * wf, hf), (0, depth / 2, H + sum(x[1] for x in ((0.8, 1.6), (0.55, 1.6), (0.3, 3.0))[:i]) + hf / 2), wallm if i != 1 else bandm)
    mb.build(g, coll, bevel=0.03)
    if numbers:
        nm = M.principled(name + '.num', '#ffffff', rough=0.4); pm = M.principled(name + '.plq', band, rough=0.4, coat=0.4)
        for fl in range(1, floors):
            z = fl * floor_h + floor_h * 0.6
            box(name + '.plaque', (1.0, 0.12, 1.0), (-width / 2 + 0.75, -0.12, z), pm, g, coll, bevel=0.06)
            text(name + '.n', str(fl + 1), 0.62, nm, (-width / 2 + 0.75, -0.2, z), parent=g, coll=coll, extrude=0.03,
                 font='/System/Library/Fonts/Supplemental/Arial Black.ttf')
    if roof_sign:
        mat = M.emissive(name + '.rs', roof_color, 3.0, base=roof_color)
        t = text(name + '.roof', roof_sign, 1.6, mat, (0, depth / 2 - depth * 0.15, H + 3.2 + 1.0), parent=g, coll=coll, extrude=0.12,
                 font='/System/Library/Fonts/Supplemental/Arial Black.ttf')
        box(name + '.rsframe', (len(roof_sign) * 1.1, 0.15, 0.15), (0, depth / 2 - depth * 0.15 + 0.15, H + 3.2 + 0.1), K['steel'], g, coll)
    return g
