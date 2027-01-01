"""Scene, render, lighting rig and animation helpers (Blender 5.x, headless, deterministic).

Everything is built from Python. Animation is *baked per frame* from plain Python functions of time
(t in seconds), so any frame can be rendered in any order with identical results.
"""
import bpy, math, os
from mathutils import Vector, Euler

# --------------------------------------------------------------------------- scene / render

def reset_scene():
    """Empty scene + clear every lib module cache that holds datablocks (safe to build several scenes per process)."""
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for mod, attrs in (('ink', {'_INK': None}), ('bean', {'INK': None}), ('library', {'_cache': {}}),
                       ('vehicles', {'_TEMPLATE': {}, 'SHARED': {}})):
        m = sys.modules.get(__package__ + '.' + mod) if __package__ else None
        if m:
            for k, v in attrs.items():
                cur = getattr(m, k, None)
                if isinstance(cur, dict): cur.clear()
                else: setattr(m, k, v)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    return s


def setup_render(width=1440, height=2560, fps=30, frames=150, samples=32, motion_blur=True,
                 shutter=0.5, raytrace=True, volumes=True, film_filter=1.5):
    """EEVEE (Blender 5) with ray-traced reflections, soft shadows, fast GI, volumetrics, AgX."""
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y = width, height
    s.render.resolution_percentage = 100
    s.render.fps = fps
    s.frame_start, s.frame_end = 1, frames
    s.render.film_transparent = False
    s.render.filter_size = film_filter
    e = s.eevee
    e.taa_render_samples = samples
    e.use_shadows = True
    e.shadow_ray_count = 2
    e.shadow_pool_size = '1024'
    e.shadow_resolution_scale = 0.5
    e.shadow_step_count = 8
    e.use_raytracing = raytrace
    e.ray_tracing_method = 'SCREEN'
    o = e.ray_tracing_options
    o.resolution_scale = '1' if width >= 1000 else '1'
    o.trace_max_roughness = 0.45
    o.screen_trace_quality = 0.5
    o.use_denoise = True
    e.use_fast_gi = True
    e.fast_gi_method = 'GLOBAL_ILLUMINATION'
    e.fast_gi_distance = 6.0
    e.fast_gi_ray_count = 2
    if volumes:
        e.volumetric_tile_size = '8'
        e.volumetric_samples = 64
        e.use_volumetric_shadows = True
        e.volumetric_start = 0.5
        e.volumetric_end = 260.0
        e.volumetric_light_clamp = 40.0
    s.render.use_motion_blur = motion_blur
    s.render.motion_blur_shutter = shutter
    e.motion_blur_steps = 1
    # colour management: AgX, slightly punchy
    v = s.view_settings
    v.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast'):
        try:
            v.look = look; break
        except TypeError:
            pass
    v.exposure = 0.0
    s.render.image_settings.file_format = 'PNG'
    return s


PRESETS = {
    # name: resolution, TAA samples, raytrace res scale, fast GI, volumetrics, shadows (res scale, rays, steps), bloom quality
    'preview': dict(width=540, samples=6, rt=True, rt_scale='2', fast_gi=False, volumes=False, shadow=(0.25, 1, 4), motion_blur=False, glare='Low'),
    'final': dict(width=1080, samples=10, rt=True, rt_scale='2', fast_gi=False, volumes=False, shadow=(0.5, 1, 4), motion_blur=True, glare='Medium'),
    'hero': dict(width=1080, samples=24, rt=True, rt_scale='1', fast_gi=True, volumes=True, shadow=(0.5, 2, 6), motion_blur=True, glare='High'),
    'max': dict(width=1440, samples=24, rt=True, rt_scale='1', fast_gi=True, volumes=True, shadow=(0.5, 2, 8), motion_blur=True, glare='High'),
}


def preset(name='final', fps=30, frames=150, width=None, volumetric=None, samples=None):
    """Apply a speed/quality preset (see PRESETS). volumetric=True forces real volumes (hero shots);
    otherwise haze should come from compositor(mist_fog=...) which is ~free.
    Returns the preset dict (with 'volumes' resolved) so scripts can decide e.g. whether to add fog_box()."""
    p = dict(PRESETS[name])
    if width: p['width'] = width
    if volumetric is not None: p['volumes'] = volumetric
    if samples: p['samples'] = samples
    w = p['width']; h = int(round(w * 16 / 9 / 2) * 2)
    s = setup_render(w, h, fps, frames, samples=p['samples'], motion_blur=p['motion_blur'], shutter=0.3,
                     raytrace=p['rt'], volumes=p['volumes'])
    e = s.eevee
    e.ray_tracing_options.resolution_scale = p['rt_scale']
    e.use_fast_gi = p['fast_gi']
    e.shadow_resolution_scale, e.shadow_ray_count, e.shadow_step_count = p['shadow']
    if p['volumes']:
        e.volumetric_tile_size = '8' if name != 'max' else '8'
        e.volumetric_samples = 32 if name in ('final', 'hero') else 64
    p['name'] = name
    PRESET.clear(); PRESET.update(p)
    return p


PRESET = {}


def compositor(bloom=0.45, bloom_size=0.6, threshold=1.2, vignette=0.28, saturation=1.0, mist_fog=None):
    """Bloom (Glare node), soft vignette, optional mist-pass fog and a light grade (Blender 5 compositor).
    mist_fog = dict(color=(r,g,b), strength=0.45, start=8, depth=180, falloff='QUADRATIC') blends a fog colour
    by the Mist pass: the cheap replacement for volumetric haze (no light shafts, but the same depth fade)."""
    s = bpy.context.scene
    ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    s.compositing_node_group = ng
    N, Lk = ng.nodes, ng.links
    rl = N.new('CompositorNodeRLayers')
    out = N.new('NodeGroupOutput')
    g = N.new('CompositorNodeGlare')
    g.inputs['Type'].default_value = 'Bloom'
    g.inputs['Quality'].default_value = PRESET.get('glare', 'High')
    g.inputs['Threshold'].default_value = threshold
    g.inputs['Strength'].default_value = bloom
    g.inputs['Size'].default_value = bloom_size
    src = rl.outputs['Image']
    if mist_fog:
        vl = s.view_layers[0]; vl.use_pass_mist = True
        ms = s.world.mist_settings
        ms.start = mist_fog.get('start', 8); ms.depth = mist_fog.get('depth', 180); ms.falloff = mist_fog.get('falloff', 'QUADRATIC')
        rl2 = rl  # sockets appear after enabling the pass
        mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = mist_fog.get('strength', 0.45)
        Lk.new(rl2.outputs['Mist'], mul.inputs[0])
        fm = N.new('ShaderNodeMix'); fm.data_type = 'RGBA'; fm.blend_type = mist_fog.get('blend', 'MIX')
        Lk.new(mul.outputs[0], fm.inputs['Factor']); Lk.new(src, fm.inputs[6])
        fm.inputs[7].default_value = (*mist_fog.get('color', (1.0, 0.72, 0.62)), 1)
        src = fm.outputs[2]
    Lk.new(src, g.inputs['Image'])
    last = g.outputs['Image']
    if vignette > 0:
        m = N.new('CompositorNodeEllipseMask')
        m.inputs['Size'].default_value = (0.95, 0.85)
        bl = N.new('CompositorNodeBlur')
        try:
            bl.inputs['Size'].default_value = (300, 300)
        except Exception:
            pass
        Lk.new(m.outputs['Mask'], bl.inputs['Image'])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = vignette
        # multiply image by (mask) where mask=1 centre, 0 edge -> lerp(img, img*mask, vignette)
        Lk.new(last, mix.inputs[6]); Lk.new(bl.outputs['Image'], mix.inputs[7])
        last = mix.outputs[2]
    if saturation != 1.0:
        hs = N.new('CompositorNodeHueSat')
        hs.inputs['Saturation'].default_value = saturation
        Lk.new(last, hs.inputs['Image']); last = hs.outputs['Image']
    Lk.new(last, out.inputs[0])
    return ng

# --------------------------------------------------------------------------- collections / objects

def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    link(o, coll)
    if parent: o.parent = parent
    return o

# --------------------------------------------------------------------------- lighting rig

def hdri_world(path, strength=1.0, rotation_deg=0.0, sky_tint=(1, 1, 1), fog_density=0.0,
               fog_color=(1.0, 0.75, 0.6), fog_anisotropy=0.35, background_strength=None):
    """HDRI world. background_strength lets the visible sky differ from the lighting contribution.
    fog_density > 0 adds a global Principled Volume haze (EEVEE volumetrics)."""
    s = bpy.context.scene
    w = bpy.data.worlds.new('World'); s.world = w
    w.use_nodes = True
    nt = w.node_tree; N, L = nt.nodes, nt.links
    N.clear()
    out = N.new('ShaderNodeOutputWorld')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rotation_deg))
    env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(path, check_existing=True)
    tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs['Factor'].default_value = 1.0; tint.inputs[7].default_value = (*sky_tint, 1)
    L.new(tc.outputs['Generated'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], env.inputs['Vector'])
    L.new(env.outputs['Color'], tint.inputs[6])
    bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    L.new(tint.outputs[2], bg.inputs['Color'])
    if background_strength is not None:
        bg2 = N.new('ShaderNodeBackground'); bg2.inputs['Strength'].default_value = background_strength
        L.new(tint.outputs[2], bg2.inputs['Color'])
        lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
        L.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
        L.new(bg.outputs[0], mx.inputs[1]); L.new(bg2.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs['Surface'])
    else:
        L.new(bg.outputs[0], out.inputs['Surface'])
    if fog_density > 0:
        v = N.new('ShaderNodeVolumePrincipled')
        v.inputs['Density'].default_value = fog_density
        v.inputs['Color'].default_value = (*fog_color, 1)
        v.inputs['Anisotropy'].default_value = fog_anisotropy
        L.new(v.outputs[0], out.inputs['Volume'])
    return w


def hdri_sun_azimuth(path):
    """Azimuth (deg, Blender world Z rotation convention) of the brightest pixel in an equirect HDRI."""
    img = bpy.data.images.load(path, check_existing=True)
    W, H = img.size
    import array
    px = array.array('f', [0.0]) * (W * H * 4)
    img.pixels.foreach_get(px)
    best, bi = -1, 0
    for i in range(0, W * H * 4, 4 * 7):
        l = px[i] + px[i + 1] + px[i + 2]
        if l > best: best, bi = l, i // 4
    x, y = bi % W, bi // W
    u, v = x / W, y / H
    az = (u - 0.5) * 360.0  # Blender equirect: u=0.5 looks down -X... returned for relative use
    el = (v - 0.5) * 180.0
    return az, el


def sun(name='Sun', rot_deg=(60, 0, 30), energy=3.0, color=(1, 0.9, 0.8), angle_deg=2.0, coll=None):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = color
    l.angle = math.radians(angle_deg)
    o = bpy.data.objects.new(name, l); o.rotation_euler = [math.radians(a) for a in rot_deg]
    return link(o, coll)


def point(name, loc, energy=100, color=(1, 1, 1), radius=0.1, coll=None, volume=1.0, shadow=True):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = color; l.use_shadow = shadow
    l.shadow_soft_size = radius
    l.volume_factor = volume
    o = bpy.data.objects.new(name, l); o.location = loc
    return link(o, coll)


def spot(name, loc, rot_deg, energy=500, color=(1, 1, 1), size_deg=60, blend=0.4, radius=0.05, coll=None, volume=1.0):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = energy; l.color = color
    l.spot_size = math.radians(size_deg); l.spot_blend = blend; l.shadow_soft_size = radius
    l.volume_factor = volume
    o = bpy.data.objects.new(name, l); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    return link(o, coll)


def area(name, loc, rot_deg, energy=200, color=(1, 1, 1), size=4.0, coll=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size; l.use_shadow = False
    o = bpy.data.objects.new(name, l); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    return link(o, coll)


def fog_box(center, size, density=0.02, color=(1, 0.8, 0.7), anisotropy=0.4, noise=0.0, coll=None):
    """Local volumetric haze (cube with Principled Volume); noise>0 breaks it into soft wisps."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.active_object; o.scale = size; o.name = 'FogBox'
    if coll:
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
    m = bpy.data.materials.new('Fog'); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    N.remove(N['Principled BSDF'])
    v = N.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = anisotropy
    if noise > 0:
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.15
        n.inputs['Detail'].default_value = 3
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = density * (1 - noise)
        mr.inputs['To Max'].default_value = density * (1 + noise)
        L.new(n.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], v.inputs['Density'])
    else:
        v.inputs['Density'].default_value = density
    L.new(v.outputs[0], N['Material Output'].inputs['Volume'])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o

# --------------------------------------------------------------------------- easing + baking

def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if b != a else float(x >= b)
    return t * t * (3 - 2 * t)


def ease_in_out(t):
    t = max(0.0, min(1.0, t)); return t * t * t * (t * (6 * t - 15) + 10)  # smootherstep


def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def ease_in(t):
    t = max(0.0, min(1.0, t)); return t ** 3


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return Vector([x + (y - x) * t for x, y in zip(a, b)])
    return a + (b - a) * t


def keys(track, t):
    """Piecewise eased interpolation over [(time, value, ease_fn?), ...]."""
    if t <= track[0][0]: return track[0][1]
    for (t0, v0, *_), (t1, v1, *e) in zip(track, track[1:]):
        if t <= t1:
            f = (e[0] if e else ease_in_out)((t - t0) / (t1 - t0))
            return lerp(v0, v1, f)
    return track[-1][1]


def bake(frames, fps, fn):
    """Call fn(frame, t) for every frame; fn sets values and inserts keyframes. Linear interpolation
    is forced afterwards so the baked per-frame values are reproduced exactly."""
    for f in frames:
        fn(f, (f - 1) / fps)
    for a in bpy.data.actions:
        for fc in _fcurves(a):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'


def _fcurves(action):
    # Blender 5 layered actions: action.layers[].strips[].channelbags[].fcurves
    if hasattr(action, 'fcurves') and not hasattr(action, 'layers'):
        return list(action.fcurves)
    out = []
    try:
        for ly in action.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    out.extend(cb.fcurves)
    except Exception:
        pass
    try:
        out.extend(action.fcurves)
    except Exception:
        pass
    return out


def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=f)


def render_still(path, frame):
    s = bpy.context.scene
    s.frame_set(frame)
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
