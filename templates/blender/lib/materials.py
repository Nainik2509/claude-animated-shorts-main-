"""PBR material library + upgrader for Kenney-style atlas models.

car_paint (clearcoat + metallic flake), glass, chrome, rubber, emissive/neon, wet asphalt with puddles,
tinted stucco from a Poly Haven / ambientCG texture set, ink (outline) and a soft-shaded bean skin.
"""
import bpy, os, glob, math, colorsys, array


def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']


def hexc(h, a=1.0):
    """'#rrggbb' -> linear RGBA (sRGB decode)."""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, coat_rough=0.03, spec=0.5, emission=None, estr=0.0):
    m, N, L, p = _new(name)
    p.inputs['Base Color'].default_value = hexc(color) if isinstance(color, str) else color
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = coat_rough
    p.inputs['Specular IOR Level'].default_value = spec
    if emission:
        p.inputs['Emission Color'].default_value = hexc(emission) if isinstance(emission, str) else emission
        p.inputs['Emission Strength'].default_value = estr
    return m


def car_paint(color, name='CarPaint', flake=0.25):
    """Glossy clearcoat car paint with subtle metallic flake (noise-modulated roughness)."""
    m, N, L, p = _new(name)
    p.inputs['Base Color'].default_value = hexc(color) if isinstance(color, str) else color
    p.inputs['Metallic'].default_value = flake
    p.inputs['Roughness'].default_value = 0.32
    p.inputs['Coat Weight'].default_value = 1.0
    p.inputs['Coat Roughness'].default_value = 0.02
    p.inputs['Coat IOR'].default_value = 1.5
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 900; n.inputs['Detail'].default_value = 1
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.22; mr.inputs['To Max'].default_value = 0.42
    L.new(n.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


def glass(name='Glass', tint='#1c2430', rough=0.03):
    """Dark reflective auto glass (opaque-reflective reads best at shot distance and is cheap)."""
    return principled(name, tint, rough=rough, coat=1.0, spec=1.0)


def clear_glass(name='ClearGlass', rough=0.02):
    m, N, L, p = _new(name)
    p.inputs['Transmission Weight'].default_value = 1.0
    p.inputs['Roughness'].default_value = rough
    m.surface_render_method = 'DITHERED'
    try: m.use_raytrace_refraction = True
    except Exception: pass
    return m


def chrome(name='Chrome', rough=0.08):
    return principled(name, (0.9, 0.9, 0.92, 1), rough=rough, metal=1.0)


def rubber(name='Rubber'):
    return principled(name, '#141416', rough=0.75, spec=0.3)


def emissive(name, color, strength=8.0, base='#111111'):
    m, N, L, p = _new(name)
    c = hexc(color) if isinstance(color, str) else color
    p.inputs['Base Color'].default_value = hexc(base)
    p.inputs['Emission Color'].default_value = c
    p.inputs['Emission Strength'].default_value = strength
    p.inputs['Roughness'].default_value = 0.3
    return m


def neon(name, color, strength=25.0):
    """Neon tube: hot core (emission) - bloom in the compositor does the glow."""
    return emissive(name, color, strength, base=color)


def ink(name='Ink', color=(0.012, 0.01, 0.018, 1)):
    """Outline / ink line material: flat, unlit-looking near-black, back-face culled (for inverted hulls)."""
    m, N, L, p = _new(name)
    N.remove(p)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = color; e.inputs['Strength'].default_value = 1.0
    L.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    m.use_backface_culling = True
    try: m.use_backface_culling_shadow = True
    except Exception: pass
    return m


def bean_skin(name='BeanSkin', color='#f4f2ee', shade='#b9c0dc'):
    """White shaded bean head: lit diffuse (so world light colours it), lifted shadows tinted cool,
    plus a soft rim. Reads like the competitor's softly-shaded white heads under real lighting."""
    m, N, L, p = _new(name)
    p.inputs['Base Color'].default_value = hexc(color)
    p.inputs['Roughness'].default_value = 0.55
    p.inputs['Specular IOR Level'].default_value = 0.25
    p.inputs['Subsurface Weight'].default_value = 0.08
    p.inputs['Subsurface Radius'].default_value = (0.6, 0.5, 0.5)
    # emission lift so shadow side never goes dark grey (keeps the cartoon read)
    p.inputs['Emission Color'].default_value = hexc(shade)
    p.inputs['Emission Strength'].default_value = 0.06
    return m


def cloth(name, color, rough=0.85, pattern=None, pattern2=None, scale=6.0):
    """Fabric; optional procedural tropical/print pattern mixing two colours (voronoi blobs)."""
    m, N, L, p = _new(name)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = 0.3
    base = hexc(color)
    if pattern:
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale
        v.feature = 'F1'
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale * 0.6
        cr = N.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = hexc(pattern)
        cr.color_ramp.elements[1].position = 0.27; cr.color_ramp.elements[1].color = base
        if pattern2:
            e = cr.color_ramp.elements.new(0.12); e.color = hexc(pattern2)
            e2 = cr.color_ramp.elements.new(0.14); e2.color = hexc(pattern)
        L.new(v.outputs['Distance'], cr.inputs['Fac'])
        L.new(cr.outputs['Color'], p.inputs['Base Color'])
    else:
        p.inputs['Base Color'].default_value = base
    return m


def _tex(N, path, non_color=False, mapping=None, L=None):
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    if mapping is not None: L.new(mapping, t.inputs['Vector'])
    return t


def find_maps(folder):
    """Locate diffuse / normal(GL) / roughness maps in a Poly Haven or ambientCG folder."""
    fs = glob.glob(os.path.join(folder, '*'))
    def pick(*keys):
        for k in keys:
            for f in fs:
                b = os.path.basename(f).lower()
                if k in b: return f
        return None
    return {'diff': pick('_diff', '_color', 'albedo', 'basecolor'),
            'nor': pick('nor_gl', 'normalgl', '_nor', 'normal'),
            'rough': pick('rough')}


def textured(name, folder, scale=1.0, tint=None, tint_amount=0.75, normal_strength=1.0, rough_mul=1.0,
             world_space=True):
    """PBR material from a texture set. world_space=True projects by object coordinates (box) so
    procedurally built meshes need no UVs; tint multiplies the albedo (pastel stucco etc.)."""
    mp = find_maps(folder)
    m, N, L, p = _new(name)
    tc = N.new('ShaderNodeTexCoord'); mpn = N.new('ShaderNodeMapping')
    mpn.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['Object' if world_space else 'UV'], mpn.inputs['Vector'])
    vec = mpn.outputs['Vector']
    def tex(path, nc):
        t = _tex(N, path, nc, vec, L)
        if world_space: t.projection = 'BOX'; t.projection_blend = 0.25
        return t
    if mp['diff']:
        d = tex(mp['diff'], False)
        col = d.outputs['Color']
        if tint:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0
            # brighten the albedo first so a pastel tint stays pastel
            g = N.new('ShaderNodeGamma'); g.inputs['Gamma'].default_value = 0.6
            L.new(col, g.inputs['Color'])
            mx2 = N.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
            mx2.inputs['Factor'].default_value = tint_amount
            L.new(g.outputs[0], mx2.inputs[6]); mx2.inputs[7].default_value = hexc(tint)
            L.new(mx2.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = hexc(tint)
            col = mx.outputs[2]
        L.new(col, p.inputs['Base Color'])
    if mp['rough']:
        r = tex(mp['rough'], True)
        if rough_mul != 1.0:
            mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
            L.new(r.outputs['Color'], mm.inputs[0]); L.new(mm.outputs[0], p.inputs['Roughness'])
        else:
            L.new(r.outputs['Color'], p.inputs['Roughness'])
    if mp['nor']:
        n = tex(mp['nor'], True)
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = normal_strength
        L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], p.inputs['Normal'])
    return m


def wet_asphalt(folder, scale=0.25, wetness=0.75, puddle_scale=0.18, puddle_cover=0.45, name='WetAsphalt'):
    """Wet road: darkened albedo, roughness pulled toward mirror in a noise-driven puddle mask,
    normal detail flattened inside puddles (standing water), slight sheen everywhere else."""
    mp = find_maps(folder)
    m, N, L, p = _new(name)
    tc = N.new('ShaderNodeTexCoord'); mpn = N.new('ShaderNodeMapping')
    mpn.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['Object'], mpn.inputs['Vector'])
    vec = mpn.outputs['Vector']
    d = _tex(N, mp['diff'], False, vec, L)
    r = _tex(N, mp['rough'], True, vec, L) if mp['rough'] else None
    nt = _tex(N, mp['nor'], True, vec, L) if mp['nor'] else None
    # puddle mask from large-scale noise in object space
    pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = puddle_scale
    pn.inputs['Detail'].default_value = 6; pn.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], pn.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 1 - puddle_cover - 0.05
    ramp.color_ramp.elements[1].position = 1 - puddle_cover + 0.04
    L.new(pn.outputs['Fac'], ramp.inputs['Fac'])
    puddle = ramp.outputs['Color']
    # albedo: darken (wet) more in puddles
    dark = N.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'
    dark.inputs['Factor'].default_value = 1.0
    L.new(d.outputs['Color'], dark.inputs[6]); dark.inputs[7].default_value = (0.42, 0.42, 0.44, 1)
    dark2 = N.new('ShaderNodeMix'); dark2.data_type = 'RGBA'
    L.new(puddle, dark2.inputs['Factor']); L.new(dark.outputs[2], dark2.inputs[6])
    dark2.inputs[7].default_value = (0.012, 0.012, 0.014, 1)
    L.new(dark2.outputs[2], p.inputs['Base Color'])
    # roughness: wet film -> lower; puddles -> ~0.02
    base_r = N.new('ShaderNodeMath'); base_r.operation = 'MULTIPLY'
    base_r.inputs[1].default_value = 1 - wetness
    if r: L.new(r.outputs['Color'], base_r.inputs[0])
    else: base_r.inputs[0].default_value = 0.8
    rmix = N.new('ShaderNodeMix'); rmix.data_type = 'FLOAT'
    L.new(puddle, rmix.inputs['Factor']); L.new(base_r.outputs[0], rmix.inputs[2]); rmix.inputs[3].default_value = 0.015
    L.new(rmix.outputs[0], p.inputs['Roughness'])
    if nt:
        nm = N.new('ShaderNodeNormalMap'); L.new(nt.outputs['Color'], nm.inputs['Color'])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        L.new(puddle, inv.inputs[1]); L.new(inv.outputs[0], nm.inputs['Strength'])
        L.new(nm.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Specular IOR Level'].default_value = 0.7
    p.inputs['Coat Weight'].default_value = wetness * 0.6
    p.inputs['Coat Roughness'].default_value = 0.08
    return m


def anim_emission(mat, fn, frames, fps):
    """Keyframe a Principled emission strength from fn(t) for each frame (flashing lights etc.)."""
    p = mat.node_tree.nodes['Principled BSDF']; s = p.inputs['Emission Strength']
    for f in frames:
        s.default_value = fn((f - 1) / fps)
        s.keyframe_insert('default_value', frame=f)

# --------------------------------------------------------------------------- atlas upgrader

def _atlas_pixels(img):
    W, H = img.size
    px = array.array('f', [0.0]) * (W * H * 4)
    img.pixels.foreach_get(px)
    return W, H, px


def classify_atlas_faces(obj, classify):
    """For a mesh textured from a palette atlas (Kenney kits), sample the atlas colour under each face
    and assign it a material slot chosen by classify(rgb, face) -> bpy material or None (keep).
    Returns {material_name: face_count}."""
    me = obj.data
    src = me.materials[0]
    img = next((n.image for n in src.node_tree.nodes if n.type == 'TEX_IMAGE'), None)
    if img is None: return {}
    W, H, px = _atlas_pixels(img)
    uv = me.uv_layers.active.data
    slots = {}
    stats = {}
    for poly in me.polygons:
        u = sum(uv[i].uv[0] for i in poly.loop_indices) / poly.loop_total
        v = sum(uv[i].uv[1] for i in poly.loop_indices) / poly.loop_total
        x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H)))
        k = (y * W + x) * 4
        rgb = (px[k], px[k + 1], px[k + 2])
        mat = classify(rgb, poly)
        if mat is None: continue
        if mat.name not in slots:
            me.materials.append(mat); slots[mat.name] = len(me.materials) - 1
        poly.material_index = slots[mat.name]
        stats[mat.name] = stats.get(mat.name, 0) + 1
    return stats


def kenney_vehicle_classifier(paint, glass_m=None, trim=None, lights_front=None, lights_rear=None,
                              second_paint=None, lightbar=None):
    """Classifier for Kenney car-kit atlases (front = -Y). Saturated -> paint; very light -> glass;
    yellow front -> headlight; red rear -> tail light; dark -> trim; light grey -> second paint."""
    glass_m = glass_m or glass(); trim = trim or principled('Trim', '#18181c', rough=0.45)
    def f(rgb, poly):
        h, l, s = colorsys.rgb_to_hls(*rgb)
        c = poly.center; nrm = poly.normal
        if lightbar and c.z > 0.9 and s > 0.35:
            return lightbar['red'] if (h < 0.08 or h > 0.9) else lightbar['blue'] if 0.5 < h < 0.75 else None
        if s > 0.45 and 0.1 < h < 0.18 and l > 0.5 and lights_front and c.y < 0 and nrm.y < -0.5 and nrm.z < 0.3:
            return lights_front
        if lights_rear and c.y > 0 and s > 0.5 and (h < 0.04 or h > 0.95) and l < 0.6 and abs(nrm.y) > 0.5:
            return lights_rear
        if l > 0.84 and s < 0.6:
            return glass_m
        if s > 0.25:
            return paint
        if l < 0.3:
            return trim
        if second_paint and l > 0.6:
            return second_paint
        return paint if second_paint is None else None
    return f
