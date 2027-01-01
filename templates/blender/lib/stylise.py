"""API NOTES (new module, 2026-11-20):
1. apply(colls, mood='night'|'dusk'|'day', saturation=1.4, glow=3.0, flatten=True, ink=True, ink_thickness=0.02, practicals=(), view='Standard') -> report dict.
2. pattern(mat, 'checker'|'stripes', colors, scale) -> bold graphic floor/wall; call BEFORE apply() so its colours get graded.
3. apply() switches the scene to the Standard view transform + its own compositor (replaces an earlier core.compositor call).
4. Characters (objects parented to an armature) and B2.* materials are never touched; call bean2.set_key_light() yourself.
5. Night mood darkens non-emissive surfaces (value x0.55) and pulls them to deep blue; emissive windows/lamps x glow + bloom.
"""
"""Stylise an existing (realistic) set into the competitor's fictional, film-like palette (owner 2026-11-20:
"their colour contrast and 3D world are fictional and film-like ... our street is realistic-coloured and boring").

    from lib import stylise as ST
    rep = ST.apply([S['coll'], props], mood='night', practicals=[((x, y, z), 120), ...])
    ST.pattern(bpy.data.materials['ST.side'], 'checker', ('#2a8f9a', '#f2e6c8'), scale=1.4)
    print(rep)       # what was changed

What apply() changes (set collections only; characters are untouched):
1. FLATTEN: photo textures feeding Base Color are replaced by their average colour (cached per image), normal/bump
   maps are unplugged, roughness >= 0.6, specular 0.25, metallic x0.5 -> flat painted surfaces, no realistic grain.
2. SATURATE + PALETTE: every base colour gets saturation x`saturation`, then is pulled toward the mood's shadow hue
   (deep blue/teal) or kept warm when it is already warm, so complementary blue vs orange dominates.
3. GLOW: emissive materials (windows, neon, lamps) get emission x`glow`; `practicals` adds warm point lights.
4. SKY: a painterly gradient world (horizon warm -> magenta -> deep indigo zenith), dim cool ambient light.
5. LIGHT: suns recoloured/dimmed for the mood (night = moon blue).
6. INK: inverted-hull outlines on every eligible mesh in the collections (lib.ink, skips already-inked ones).
7. GRADE: Standard view transform (flat colours stay as authored, whites stay white), exposure, compositor with
   strong bloom on practicals, vignette and a saturation lift.
"""
import bpy, math, colorsys, array
from mathutils import Vector
from . import core, ink as INK

MOODS = {
    'night': dict(sky=('#ff9a6a', '#7a3f9a', '#1a2a6e', '#0b1236'), ambient=(0.35, 0.45, 1.0), amb_strength=0.35, sun=(0.5, 0.6, 1.0),
                  sun_mul=0.35, cool='#1e3a8a', pull=0.42, value=0.55, warm_pull=0.18, exposure=-0.05, bloom=0.6, threshold=1.35),
    'dusk':  dict(sky=('#ffc27a', '#ff7a6a', '#6a4aa8', '#203070'), ambient=(0.6, 0.55, 1.0), amb_strength=0.5, sun=(1.0, 0.6, 0.4),
                  sun_mul=0.7, cool='#2a3f8f', pull=0.25, value=0.8, warm_pull=0.08, exposure=-0.2, bloom=0.6, threshold=0.95),
    'day':   dict(sky=('#fff1c8', '#9fd8ff', '#3f8fe8', '#2a5fc8'), ambient=(0.85, 0.9, 1.0), amb_strength=0.9, sun=(1.0, 0.93, 0.8),
                  sun_mul=1.0, cool='#3060c0', pull=0.06, value=1.0, warm_pull=0.0, exposure=-0.3, bloom=0.35, threshold=1.1),
}
_MEAN = {}


def _srgb(c):
    return tuple((x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055) for x in c[:3])


def _lin(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c[:3])


def hexc(h):
    h = h.lstrip('#'); return _lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]) + (1.0,)


def _mean(img):
    if img.name in _MEAN: return _MEAN[img.name]
    try:
        n = img.size[0] * img.size[1] * 4
        px = array.array('f', [0.0]) * n; img.pixels.foreach_get(px)
        st = max(4, (n // 4) // 4000) * 4
        r = g = b = 0.0; k = 0
        for i in range(0, n, st): r += px[i]; g += px[i + 1]; b += px[i + 2]; k += 1
        m = (r / k, g / k, b / k)
    except Exception:
        m = (0.5, 0.5, 0.5)
    _MEAN[img.name] = m
    return m


def _grade_color(c, sat, cool, pull, value=1.0, warm_pull=0.0):
    r, g, b = _srgb(c); h, s_, v = colorsys.rgb_to_hsv(max(0, r), max(0, g), max(0, b))
    s_ = min(1.0, s_ * sat + 0.05); v = v * value
    warm = (h < 0.14 or h > 0.9) and s_ > 0.2
    r, g, b = colorsys.hsv_to_rgb(h, s_, v)
    k = warm_pull if warm else pull  # pull toward the mood's cool shadow hue (warm colours only a little)
    cr, cg, cb = _srgb(hexc(cool)); cr, cg, cb = cr * value, cg * value, cb * value
    r, g, b = r + (cr - r) * k, g + (cg - g) * k, b + (cb - b) * k
    h, s2, v2 = colorsys.rgb_to_hsv(max(0, r), max(0, g), max(0, b)); r, g, b = colorsys.hsv_to_rgb(h, min(1.0, s2 * 1.35), v2)
    return _lin((r, g, b)) + (1.0,)


def _materials(colls):
    seen = {}
    for c in colls:
        for o in c.all_objects:
            if o.type not in ('MESH', 'CURVE', 'FONT') or not getattr(o.data, 'materials', None): continue
            if o.parent and o.parent.type == 'ARMATURE': continue
            for m in o.data.materials:
                if m and m.node_tree and not m.name.startswith(('B2.', 'WorldInk')): seen[m.name] = m
    return list(seen.values())


def apply(colls, mood='night', saturation=1.4, glow=3.0, flatten=True, ink=True, ink_thickness=0.02, practicals=(),
          view='Standard'):
    """Stylise the set collections in place. practicals: [((x, y, z), watts[, (r, g, b)]), ...] warm point lights.
    Characters' cel key light: call bean2.set_key_light(direction=...) toward your main practical. Returns a report."""
    P = MOODS[mood]; rep = dict(flattened=0, normals_cut=0, graded=0, glow=0, inked=0, lights=0, practicals=len(practicals))
    for m in _materials(colls):
        N, L = m.node_tree.nodes, m.node_tree.links
        for p in [n for n in N if n.type == 'BSDF_PRINCIPLED']:
            bc = p.inputs['Base Color']
            if flatten and bc.is_linked:
                src = bc.links[0].from_node; img = None; noise = False; graphic = False
                stack = [src]; seen = 0
                while stack and seen < 12:
                    n = stack.pop(); seen += 1
                    if n.type == 'TEX_IMAGE' and n.image: img = n.image; break
                    if n.type in ('TEX_NOISE', 'TEX_WHITE_NOISE', 'TEX_VORONOI'): noise = True
                    if n.type in ('TEX_CHECKER', 'TEX_WAVE', 'TEX_BRICK', 'TEX_GRADIENT', 'TEX_MAGIC'): graphic = True
                    for i in n.inputs:
                        for l in i.links: stack.append(l.from_node)
                if img is not None:
                    mc = _mean(img)
                    # keep a tint node's colour if one sits in between (MIX multiply in materials.textured)
                    for n in N:
                        if n.type == 'MIX' and getattr(n, 'data_type', '') == 'RGBA' and n.blend_type in ('MULTIPLY', 'MIX'):
                            try:
                                t = n.inputs[7].default_value; f = n.inputs['Factor'].default_value
                                mc = tuple(a * (1 - f) + a * b * f * 1.6 for a, b in zip(mc, t[:3]))
                            except Exception: pass
                    L.remove(bc.links[0]); bc.default_value = (*mc, 1.0); rep['flattened'] += 1
                elif noise and not graphic:  # procedural grain: flat mid colour (graphic stripes/checkers are kept)
                    L.remove(bc.links[0]); bc.default_value = (0.28, 0.3, 0.36, 1.0); rep['flattened'] += 1
            for nm in ('Normal', 'Coat Normal'):
                if flatten and nm in p.inputs and p.inputs[nm].is_linked:
                    L.remove(p.inputs[nm].links[0]); rep['normals_cut'] += 1
            if flatten and p.inputs['Roughness'].is_linked: L.remove(p.inputs['Roughness'].links[0])
            if not bc.is_linked:
                emissive = p.inputs['Emission Strength'].default_value > 0.05 and sum(p.inputs['Emission Color'].default_value[:3]) > 0.1
                bc.default_value = _grade_color(bc.default_value, saturation, P['cool'], P['pull'], 1.0 if emissive else P['value'],
                                                P['warm_pull']); rep['graded'] += 1
            p.inputs['Roughness'].default_value = max(0.6, p.inputs['Roughness'].default_value)
            p.inputs['Specular IOR Level'].default_value = 0.25
            p.inputs['Metallic'].default_value *= 0.5
            es = p.inputs['Emission Strength']
            if es.default_value > 0.0 and not es.is_linked: es.default_value *= glow; rep['glow'] += 1
        for n in N:
            if n.type == 'TEX_CHECKER':
                for nm in ('Color1', 'Color2'):
                    n.inputs[nm].default_value = _grade_color(n.inputs[nm].default_value, saturation, P['cool'], P['pull'] * 0.5, P['value'] * 1.15, P['warm_pull'])
        for e in [n for n in N if n.type == 'EMISSION']:
            if not e.inputs['Strength'].is_linked and e.inputs['Strength'].default_value > 0.2:
                e.inputs['Strength'].default_value *= glow; rep['glow'] += 1
    # world: painterly gradient sky + dim cool ambient
    s = bpy.context.scene
    w = bpy.data.worlds.new('StyliseSky'); s.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputWorld'); tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'EASE'
    cols = [hexc(c) for c in P['sky']]
    cr.elements[0].position = 0.0; cr.elements[0].color = cols[0]; cr.elements[1].position = 1.0; cr.elements[1].color = cols[3]
    e = cr.elements.new(0.12); e.color = cols[1]; e = cr.elements.new(0.4); e.color = cols[2]
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.7
    L.new(sep.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs['Result'], ramp.inputs[0])
    bg_cam = N.new('ShaderNodeBackground'); L.new(ramp.outputs[0], bg_cam.inputs['Color']); bg_cam.inputs['Strength'].default_value = 1.0
    bg_amb = N.new('ShaderNodeBackground'); bg_amb.inputs['Color'].default_value = (*P['ambient'], 1); bg_amb.inputs['Strength'].default_value = P['amb_strength']
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); L.new(bg_amb.outputs[0], mx.inputs[1]); L.new(bg_cam.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    for o in s.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            o.data.color = P['sun']; o.data.energy *= P['sun_mul']; rep['lights'] += 1
    for i, pr in enumerate(practicals):
        loc, watts = pr[0], pr[1]; col = pr[2] if len(pr) > 2 else (1.0, 0.62, 0.3)
        core.point(f'Practical{i}', loc, energy=watts, color=col, radius=0.25)
    if ink:
        rep['inked'] = INK.ink_world(list(colls), thickness=ink_thickness, rel=0.003, max_thickness=0.05)
    v = s.view_settings
    v.view_transform = view
    try: v.look = 'None'
    except TypeError: pass
    v.exposure = P['exposure']
    core.compositor(bloom=P['bloom'], bloom_size=0.75, threshold=P['threshold'], vignette=0.32, saturation=1.12)
    return rep


def pattern(mat, kind='checker', colors=('#2a8f9a', '#f2e6c8'), scale=1.0):
    """Replace a material's base colour with a bold graphic pattern (checker | stripes) in world space."""
    N, L = mat.node_tree.nodes, mat.node_tree.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    if p.inputs['Base Color'].is_linked: L.remove(p.inputs['Base Color'].links[0])
    tc = N.new('ShaderNodeTexCoord')
    if kind == 'checker':
        t = N.new('ShaderNodeTexChecker'); t.inputs['Scale'].default_value = 1.0 / scale
        t.inputs['Color1'].default_value = hexc(colors[0]); t.inputs['Color2'].default_value = hexc(colors[1])
        L.new(tc.outputs['Object'], t.inputs['Vector']); L.new(t.outputs['Color'], p.inputs['Base Color'])
    else:
        w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 1.0 / scale; w.wave_profile = 'SAW'
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'
        r.color_ramp.elements[0].color = hexc(colors[0]); r.color_ramp.elements[1].position = 0.5; r.color_ramp.elements[1].color = hexc(colors[1])
        L.new(tc.outputs['Object'], w.inputs['Vector']); L.new(w.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color'])
    return mat
