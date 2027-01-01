"""look_match: the competitor "painted 3D" interior look, measured in films/_match-study/world (2026-11-20).

Recipe (see films/_match-study/world/gaps.md for the numbers behind each step):
    from lib import look_match as LM
    LM.render_setup(width=540)                     # EEVEE, Standard view, no AgX contrast, soft shadows, no DOF
    wall = LM.paint('K.wall', '#fbe06b')           # cel-gradient paint: authored colour in light, hue-shifted shade
    floor = LM.paint_checker('K.floor', '#118a9b', '#eceaf2', tile=0.45)
    LM.light_rig(key_dir=(-0.5, -0.7, 0.75))       # one soft sun + bright cool ambient (shadows lift to blue, never grey)
    LM.ink(objs_or_colls, width_px=4.0, crease_px=1.6)   # hull silhouettes + Freestyle creases/borders
    LM.grade(bloom=0.25)                           # tiny bloom on practicals only, no vignette

Why it works:
- paint(): Diffuse BSDF -> Shader to RGB gives the received light L (sun + shadows + ambient). L is remapped through a
  3-stop ramp shade -> mid -> lit and output as Emission, so lit faces show EXACTLY the authored hex (no tonemapping
  drift) and shadowed faces show a designed shade colour (darker x0.74, hue pushed toward blue for cool colours,
  toward orange for warm ones) instead of grey/black. This is the single biggest gap vs our PBR + stylise worlds.
- High key: competitor median luma ~200 (0-255); only ink lines are dark. Ambient is high so shade never drops
  below ~0.7 x the lit value.
"""
import bpy, math, colorsys
from mathutils import Vector

# ------------------------------------------------------------------ colour helpers


def lin(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], a)


def to_hex(rgb):
    return '#' + ''.join(f'{max(0, min(255, int(round(x * 255)))):02x}' for x in rgb)


def shade_of(hexcol, value=0.74, cool_hue=0.58, warm_hue=0.04, shift=0.32, sat=1.25):
    """Painter's shadow colour (measured: mint cabinet #9af4d8 -> #449cb9 side; fridge #9ed4e8 -> #779eb1)."""
    h = hexcol.lstrip('#'); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    H, S, V = colorsys.rgb_to_hsv(r, g, b)
    warm = (H < 0.17 or H > 0.88) and S > 0.15
    tgt = warm_hue if warm else cool_hue
    d = ((tgt - H + 0.5) % 1.0) - 0.5
    H = (H + d * (shift * (0.35 if warm else 1.0))) % 1.0
    S = min(1.0, S * sat + (0.04 if S < 0.08 else 0.0)); V = V * value
    if S < 0.08:   # whites/greys shade toward lavender-blue (competitor whites: #fdfdfd -> #c6c5d5)
        H, S = 0.68, 0.10
    return to_hex(colorsys.hsv_to_rgb(H, S, V))


# ------------------------------------------------------------------ materials

BOOST = dict(gain=0.3)   # light above the 'hi' level brightens past the authored colour (window patches, lamp pools)


def _key_ramp(N, L, lit_socket_or_col, shade_col, lo=0.12, hi=0.85, mid_pos=0.45):
    """Return the output socket of a light-driven ramp between shade and lit colours (plus an overshoot boost)."""
    dif = N.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (0.8, 0.8, 0.8, 1)
    s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs['Color'], bw.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
    L.new(bw.outputs[0], mr.inputs['Value'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.clamp_factor = True
    L.new(mr.outputs['Result'], mix.inputs['Factor'])
    if isinstance(shade_col, tuple): mix.inputs[6].default_value = shade_col
    else: L.new(shade_col, mix.inputs[6])
    if isinstance(lit_socket_or_col, tuple): mix.inputs[7].default_value = lit_socket_or_col
    else: L.new(lit_socket_or_col, mix.inputs[7])
    if BOOST['gain'] <= 0: return mix.outputs[2]
    ov = N.new('ShaderNodeMath'); ov.operation = 'SUBTRACT'; ov.inputs[1].default_value = hi; ov.use_clamp = True
    L.new(bw.outputs[0], ov.inputs[0])
    mg = N.new('ShaderNodeMath'); mg.operation = 'MULTIPLY_ADD'; mg.inputs[1].default_value = BOOST['gain']; mg.inputs[2].default_value = 1.0
    L.new(ov.outputs[0], mg.inputs[0])
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(mix.outputs[2], sc.inputs[0]); L.new(mg.outputs[0], sc.inputs['Scale'])
    return sc.outputs[0]


def _finish(m, N, L, col_socket, strength=1.0, gloss=0.0):
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength; L.new(col_socket, em.inputs['Color'])
    if gloss > 0:   # small soft specular sheen (fridge enamel, couch leather): glossy added on top
        gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.35
        gl.inputs['Color'].default_value = (gloss, gloss, gloss, 1)
        add = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], add.inputs[0]); L.new(gl.outputs[0], add.inputs[1])
        L.new(add.outputs[0], out.inputs[0])
    else:
        L.new(em.outputs[0], out.inputs[0])
    return m


def paint(name, color, shade=None, lo=0.12, hi=0.85, gloss=0.0):
    """Flat painted cel-gradient material. color/shade: hex. Lit areas = exactly `color`."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    sock = _key_ramp(N, L, lin(color), lin(shade or shade_of(color)), lo, hi)
    return _finish(m, N, L, sock, gloss=gloss)


def paint_checker(name, c1, c2, tile=0.45, rot_deg=0.0, lo=0.12, hi=0.85):
    """Checker floor (tile = metres per square), each colour with its own shade, world-space XY."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg)); mp.inputs['Scale'].default_value = (1 / tile,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.0; L.new(mp.outputs[0], ck.inputs['Vector'])
    ck.inputs['Color1'].default_value = lin(c1); ck.inputs['Color2'].default_value = lin(c2)
    ck2 = N.new('ShaderNodeTexChecker'); ck2.inputs['Scale'].default_value = 1.0; L.new(mp.outputs[0], ck2.inputs['Vector'])
    ck2.inputs['Color1'].default_value = lin(shade_of(c1)); ck2.inputs['Color2'].default_value = lin(shade_of(c2))
    sock = _key_ramp(N, L, ck.outputs['Color'], ck2.outputs['Color'], lo, hi)
    return _finish(m, N, L, sock)


def paint_pattern(name, kind, c1, c2, scale=0.1, lo=0.12, hi=0.85, axis='X'):
    """'stripes' (vertical wallpaper / curtain folds), 'gingham' (curtain), 'tiles' (subway tile with grout),
    'planks' (wood floor). scale in metres. Object-space coordinates."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    tc = N.new('ShaderNodeTexCoord')
    def ramp(fac, a, b, pos=0.5):
        r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'
        cr.elements[0].color = lin(a); cr.elements[1].position = pos; cr.elements[1].color = lin(b)
        L.new(fac, r.inputs[0]); return r.outputs[0]
    if kind in ('stripes', 'planks'):
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        mth = N.new('ShaderNodeMath'); mth.operation = 'FRACT'
        dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = scale
        L.new(sep.outputs[axis], dv.inputs[0]); L.new(dv.outputs[0], mth.inputs[0])
        pos = 0.5 if kind == 'stripes' else 0.94
        lit = ramp(mth.outputs[0], c1, c2, pos); sh = ramp(mth.outputs[0], shade_of(c1), shade_of(c2), pos)
    elif kind == 'gingham':
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        fs = []
        for ax in ('X', 'Z'):
            dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = scale
            fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
            gt.inputs[1].default_value = 0.5
            L.new(sep.outputs[ax], dv.inputs[0]); L.new(dv.outputs[0], fr.inputs[0]); L.new(fr.outputs[0], gt.inputs[0]); fs.append(gt)
        ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(fs[0].outputs[0], ad.inputs[0]); L.new(fs[1].outputs[0], ad.inputs[1])
        dv2 = N.new('ShaderNodeMath'); dv2.operation = 'DIVIDE'; dv2.inputs[1].default_value = 2.0; L.new(ad.outputs[0], dv2.inputs[0])
        def r3(a, b):
            r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'
            cr.elements[0].color = lin('#ffffff' if a != shade_of(c1) else shade_of('#ffffff'))
            e = cr.elements.new(0.4); e.color = lin(b if False else _blend(a, '#ffffff'))
            cr.elements[-1].position = 0.9; cr.elements[-1].color = lin(a)
            L.new(dv2.outputs[0], r.inputs[0]); return r.outputs[0]
        lit = r3(c1, None); sh = r3(shade_of(c1), None)
    elif kind == 'fuzz':   # carpet / rug pile: fine noise between c1 and c2 (competitor rugs are the ONE textured surface)
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0 / scale; nz.inputs['Detail'].default_value = 6.0
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        def nr(a, b):
            r = N.new('ShaderNodeValToRGB'); cr = r.color_ramp
            cr.elements[0].position = 0.35; cr.elements[0].color = lin(a); cr.elements[1].position = 0.65; cr.elements[1].color = lin(b)
            L.new(nz.outputs['Fac'], r.inputs[0]); return r.outputs[0]
        lit = nr(c1, c2); sh = nr(shade_of(c1), shade_of(c2))
    else:  # tiles
        br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0 / scale
        br.inputs['Mortar Size'].default_value = 0.012; br.inputs['Color1'].default_value = lin(c1)
        br.inputs['Color2'].default_value = lin(c1); br.inputs['Mortar'].default_value = lin(c2)
        br.inputs['Brick Width'].default_value = 0.5; br.inputs['Row Height'].default_value = 0.25
        L.new(tc.outputs['Object'], br.inputs['Vector'])
        lit = br.outputs['Color']
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        L.new(br.outputs['Color'], mul.inputs[6]); mul.inputs[7].default_value = lin(shade_of('#ffffff'))
        sh = mul.outputs[2]
    sock = _key_ramp(N, L, lit, sh, lo, hi)
    return _finish(m, N, L, sock)


def _blend(a, b, t=0.5):
    A = lin(a); B = lin(b)
    return to_hex([((x * (1 - t) + y * t) ** (1 / 2.2)) for x, y in zip(A[:3], B[:3])])


def glow(name, color, strength=1.0):
    """Unlit emissive (window sky, bulb). Strength > 1.2 triggers the bloom threshold."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin(color); em.inputs['Strength'].default_value = strength
    o = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], o.inputs[0])
    return m


def sky_gradient(name, top='#7fb6f2', bottom='#cfe8ff', z0=0.0, z1=1.0, strength=1.0):
    """Window view: vertical gradient in object Z (generated coords)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = lin(bottom); r.color_ramp.elements[1].color = lin(top)
    L.new(sep.outputs['Z'], r.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; L.new(r.outputs[0], em.inputs['Color'])
    o = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], o.inputs[0])
    return m


# ------------------------------------------------------------------ lights / render / grade

def render_setup(width=540, samples=12):
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x = width; s.render.resolution_y = int(round(width * 16 / 9 / 2) * 2)
    s.render.resolution_percentage = 100; s.render.film_transparent = False; s.render.filter_size = 1.2
    e = s.eevee; e.taa_render_samples = samples; e.use_shadows = True
    e.shadow_ray_count = 2; e.shadow_step_count = 6; e.shadow_resolution_scale = 1.0
    e.use_raytracing = False; e.use_fast_gi = False
    s.render.use_motion_blur = False
    v = s.view_settings; v.view_transform = 'Standard'
    try: v.look = 'None'
    except TypeError: pass
    v.exposure = 0.0; v.gamma = 1.0
    s.render.image_settings.file_format = 'PNG'
    return s


def light_rig(key_dir=(-0.5, -0.7, 0.75), key_energy=3.2, key_angle_deg=8.0, ambient=0.55, ambient_col='#e8ecff'):
    """One soft SUN (key; its soft shadows become the shade colour) + bright cool ambient world. key_dir points TO the light.
    Shader-to-RGB brightness ~ key*cos + ambient: the paint ramp (lo 0.12 .. hi 0.85) maps that into shade->lit."""
    s = bpy.context.scene
    w = bpy.data.worlds.new('LM.world'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = lin(ambient_col); bg.inputs['Strength'].default_value = ambient
    d = Vector(key_dir).normalized()
    sd = bpy.data.lights.new('LM.key', 'SUN'); sd.energy = key_energy; sd.angle = math.radians(key_angle_deg)
    sd.color = (1, 1, 1)
    o = bpy.data.objects.new('LM.key', sd); s.collection.objects.link(o)
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return o


def ink(colls=None, objs=None, width=0.012, crease_px=1.5, crease_deg=140, freestyle=True, skip=None, color=(0.02, 0.018, 0.03)):
    """Inverted-hull silhouettes on every mesh (world width `width` m, ~4 px at 540 w from 2-3 m) + Freestyle
    crease/border/silhouette lines (constant `crease_px`) so concave corners (wall-floor, wall-ceiling, panel insets)
    also get a drawn line, which hulls cannot do."""
    from . import ink as INK
    obs = list(objs or [])
    for c in (colls or []): obs += list(c.all_objects)
    n = 0; mat = INK.ink_mat((*color, 1))
    for o in obs:
        if o.type != 'MESH' or not o.data.materials or o.get('no_ink') or 'Outline' in o.modifiers: continue
        if skip and skip(o): continue
        sc = max(o.scale); INK.hull(o, width * o.get('ink_mul', 1.0) / max(1e-4, sc), mat); n += 1
    if freestyle:
        s = bpy.context.scene; s.render.use_freestyle = True
        s.render.line_thickness_mode = 'ABSOLUTE'; s.render.line_thickness = crease_px
        vl = s.view_layers[0]; vl.use_freestyle = True
        fs = vl.freestyle_settings; fs.crease_angle = math.radians(crease_deg)
        ls = fs.linesets[0] if fs.linesets else fs.linesets.new('Ink')
        ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
        ls.select_external_contour = False
        if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new("LM.ink")
        ls.linestyle.color = color; ls.linestyle.thickness = crease_px
    return n


def grade(bloom=0.25, threshold=1.15, size=0.6, saturation=1.0, softness=0.0):
    """Minimal compositor: bloom on practicals only (threshold above the 1.0 paint ceiling), no vignette.
    softness>0 adds a light blur mix (the competitor's slightly soft, video-compressed edges)."""
    s = bpy.context.scene
    ng = bpy.data.node_groups.new('LM.comp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    s.compositing_node_group = ng
    N, Lk = ng.nodes, ng.links
    rl = N.new('CompositorNodeRLayers'); out = N.new('NodeGroupOutput')
    g = N.new('CompositorNodeGlare'); g.inputs['Type'].default_value = 'Bloom'
    g.inputs['Quality'].default_value = 'High'; g.inputs['Threshold'].default_value = threshold
    g.inputs['Strength'].default_value = bloom; g.inputs['Size'].default_value = size
    Lk.new(rl.outputs['Image'], g.inputs['Image'])
    Lk.new(g.outputs['Image'], out.inputs[0])
    return ng
