"""Real-water kit (new 2026-11-20, car-in-water): ocean surface, underwater murk volume, caustics injected
into any Principled material, fake god-ray shafts, rising bubbles, drifting particles and splash spray.
Every animated value is keyed per frame from time (deterministic, renders in any order).

    from lib import water as WT
    surf = WT.ocean_surface('Water', size=80, z=0.0, coll=c)            # animated Ocean modifier + water shader
    WT.animate_ocean(surf, frames, fps)
    vol = WT.murk_volume((0, 0, -6), (80, 80, 12), coll=c)               # green-blue falloff (needs volumetrics)
    cg = WT.caustics_group(); WT.add_caustics(materials, cg, strength=2.0); WT.animate_caustics(cg, frames, fps)
    WT.god_rays(center, n=7, coll=c); WT.bubbles(...); WT.particles(...)
Water surface is z = 0 by default; caustics only appear below `surface_z`.
"""
import bpy, bmesh, math, random
from mathutils import Vector
from . import materials as M
from .core import link


# ------------------------------------------------------------------ surface

def water_material(name='WaterSurface', deep='#0a3a3a', shallow='#2a7f78', under='#9fe8e6', alpha=0.93):
    """Top side: glossy dark-teal water (IOR 1.33, fresnel reflections, partly see-through into the murk).
    Underside (seen from below the surface): bright rippling silver-cyan with total-internal-reflection feel."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    out = N['Material Output']; p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = M.hexc(deep)
    p.inputs['Roughness'].default_value = 0.03
    p.inputs['IOR'].default_value = 1.33
    p.inputs['Specular IOR Level'].default_value = 0.9
    p.inputs['Coat Weight'].default_value = 0.0
    # foam-ish lighter streaks from noise
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 6
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = M.hexc(deep)
    cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = M.hexc(shallow)
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], p.inputs['Base Color'])
    # fine ripple bump
    bn = N.new('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 9.0; bn.inputs['Detail'].default_value = 4
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.05
    L.new(bn.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], p.inputs['Normal'])
    tr = N.new('ShaderNodeBsdfTransparent')
    top = N.new('ShaderNodeMixShader'); top.inputs['Fac'].default_value = alpha
    L.new(tr.outputs[0], top.inputs[1]); L.new(p.outputs[0], top.inputs[2])
    # underside: bright emission ripples + transparency
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6
    vz = N.new('ShaderNodeTexVoronoi'); vz.feature = 'SMOOTH_F1'; vz.inputs['Scale'].default_value = 1.4
    ur = N.new('ShaderNodeValToRGB'); ur.color_ramp.elements[0].color = M.hexc('#1d6d78'); ur.color_ramp.elements[1].color = M.hexc(under)
    L.new(vz.outputs['Distance'], ur.inputs['Fac']); L.new(ur.outputs['Color'], em.inputs['Color'])
    und = N.new('ShaderNodeMixShader'); und.inputs['Fac'].default_value = 0.7
    L.new(tr.outputs[0], und.inputs[1]); L.new(em.outputs[0], und.inputs[2])
    geo = N.new('ShaderNodeNewGeometry')
    fin = N.new('ShaderNodeMixShader')
    L.new(geo.outputs['Backfacing'], fin.inputs['Fac']); L.new(top.outputs[0], fin.inputs[1]); L.new(und.outputs[0], fin.inputs[2])
    L.new(fin.outputs[0], out.inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False
    try: m.use_transparency_overlap = True
    except Exception: pass
    nz.noise_dimensions = '4D'; bn.noise_dimensions = '4D'; vz.voronoi_dimensions = '4D'
    m['ripple_nodes'] = [nz.name, bn.name, vz.name]
    return m


def ocean_surface(name='Water', size=80.0, z=0.0, coll=None, wave_scale=0.18, choppiness=0.7, resolution=10,
                  spatial=24.0, wind=6.0, mat=None):
    """Ocean-modifier water plane (real moving wave geometry). Animate with animate_ocean()."""
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); link(o, coll); o.location = (0, 0, z)
    oc = o.modifiers.new('Ocean', 'OCEAN')
    oc.geometry_mode = 'GENERATE'; oc.size = size / spatial; oc.spatial_size = int(spatial)
    oc.repeat_x = oc.repeat_y = 1; oc.resolution = resolution
    oc.wave_scale = wave_scale; oc.choppiness = choppiness; oc.wind_velocity = wind
    oc.use_normals = True
    o.data.materials.append(mat or water_material(name + '.mat'))
    sm = o.modifiers.new('Smooth', 'SMOOTH'); sm.iterations = 1
    o.visible_shadow = False
    return o


def animate_ocean(o, frames, fps, speed=1.0):
    oc = o.modifiers['Ocean']
    for f in frames:
        oc.time = (f - 1) / fps * speed; o.keyframe_insert('modifiers["Ocean"].time', frame=f)
    m = o.data.materials[0]
    for f in frames:  # drift the ripple textures
        t = (f - 1) / fps
        for nm in m.get('ripple_nodes', []):
            n = m.node_tree.nodes[nm]
            if 'W' in n.inputs:
                n.inputs['W'].default_value = t * 0.35; n.inputs['W'].keyframe_insert('default_value', frame=f)


# ------------------------------------------------------------------ volume

def murk_volume(center, size, coll=None, density=0.09, absorb='#2b6b5c', scatter='#3f9a9a', anisotropy=0.55, name='Murk'):
    """Box of underwater murk (Principled Volume): scattering gives light shafts from spot/sun lights, absorption
    gives the green-blue depth falloff. Requires a preset with volumetrics on."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o, coll); o.location = center; o.scale = size
    m = bpy.data.materials.new(name + '.mat'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])
    v = N.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = M.hexc(scatter); v.inputs['Density'].default_value = density
    v.inputs['Anisotropy'].default_value = anisotropy
    v.inputs['Absorption Color'].default_value = M.hexc(absorb)
    L.new(v.outputs[0], N['Material Output'].inputs['Volume'])
    me.materials.append(m); o.visible_shadow = False
    return o


# ------------------------------------------------------------------ caustics

def caustics_group(scale=1.6, sharp=0.07, surface_z=0.0, depth_fade=9.0, name='Caustics'):
    """Node group: Position -> animated 4D voronoi network lines, masked to upward faces below the surface.
    Output 'Fac' 0..1. Animate W with animate_caustics()."""
    ng = bpy.data.node_groups.get(name)
    if ng: return ng
    ng = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    ng.interface.new_socket('Fac', in_out='OUTPUT', socket_type='NodeSocketFloat')
    N, L = ng.nodes, ng.links
    out = N.new('NodeGroupOutput'); geo = N.new('ShaderNodeNewGeometry')
    t = N.new('ShaderNodeValue'); t.name = 'Time'; t.outputs[0].default_value = 0.0
    acc = None
    for k, (sc, off) in enumerate(((scale, 0.0), (scale * 1.7, 3.1))):
        mp = N.new('ShaderNodeVectorMath'); mp.operation = 'SCALE'; mp.inputs['Scale'].default_value = 1.0
        L.new(geo.outputs['Position'], mp.inputs[0])
        vz = N.new('ShaderNodeTexVoronoi'); vz.voronoi_dimensions = '4D'; vz.feature = 'DISTANCE_TO_EDGE'
        vz.inputs['Scale'].default_value = sc
        ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = off
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.55 + 0.2 * k
        L.new(t.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], ad.inputs[0]); L.new(ad.outputs[0], vz.inputs['W'])
        L.new(mp.outputs[0], vz.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = sharp
        mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
        L.new(vz.outputs['Distance'], mr.inputs['Value'])
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
        L.new(mr.outputs[0], pw.inputs[0])
        if acc is None: acc = pw
        else:
            mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(acc.outputs[0], mx.inputs[0]); L.new(pw.outputs[0], mx.inputs[1]); acc = mx
    # mask: faces pointing up, below the surface, fading with depth
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    up = N.new('ShaderNodeMapRange'); up.inputs['From Min'].default_value = -0.1; up.inputs['From Max'].default_value = 0.8
    L.new(sep.outputs['Z'], up.inputs['Value'])
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0])
    dz = N.new('ShaderNodeMapRange'); dz.inputs['From Min'].default_value = surface_z - depth_fade
    dz.inputs['From Max'].default_value = surface_z - 0.02; dz.inputs['To Min'].default_value = 0.25; dz.inputs['To Max'].default_value = 1.0
    L.new(sp.outputs['Z'], dz.inputs['Value'])
    below = N.new('ShaderNodeMath'); below.operation = 'LESS_THAN'; below.inputs[1].default_value = surface_z
    L.new(sp.outputs['Z'], below.inputs[0])
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(acc.outputs[0], m1.inputs[0]); L.new(up.outputs[0], m1.inputs[1])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(m1.outputs[0], m2.inputs[0]); L.new(dz.outputs[0], m2.inputs[1])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; L.new(m2.outputs[0], m3.inputs[0]); L.new(below.outputs[0], m3.inputs[1])
    L.new(m3.outputs[0], out.inputs['Fac'])
    return ng


def add_caustics(materials, group, strength=1.5, color='#bff6ff'):
    """Inject the caustic pattern into each Principled material's emission (skips emissive/linked ones)."""
    n = 0
    for m in materials:
        if not m or not m.use_nodes or m.get('caustics'): continue
        N, L = m.node_tree.nodes, m.node_tree.links
        p = N.get('Principled BSDF')
        if not p or p.inputs['Emission Color'].is_linked or p.inputs['Emission Strength'].default_value > 1.0: continue
        g = N.new('ShaderNodeGroup'); g.node_tree = group
        base_e = tuple(p.inputs['Emission Color'].default_value); base_s = p.inputs['Emission Strength'].default_value
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'
        mix.inputs['Factor'].default_value = 1.0
        mix.inputs[6].default_value = tuple(c * base_s / max(1e-4, strength) for c in base_e[:3]) + (1,)
        cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.inputs[6].default_value = (0, 0, 0, 1)
        cm.inputs[7].default_value = M.hexc(color)
        L.new(g.outputs['Fac'], cm.inputs['Factor']); L.new(cm.outputs[2], mix.inputs[7])
        L.new(mix.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = strength
        m['caustics'] = 1; n += 1
    return n


def animate_caustics(group, frames, fps, speed=1.0):
    t = group.nodes['Time']
    for f in frames:
        t.outputs[0].default_value = (f - 1) / fps * speed
        t.outputs[0].keyframe_insert('default_value', frame=f)


# ------------------------------------------------------------------ light shafts, bubbles, particles

def god_rays(center, n=7, spread=6.0, length=14.0, coll=None, color='#bdf3ff', strength=0.35, seed=3, tilt_deg=12):
    """Fake light shafts from the surface: long tapered additive-looking cones (emission fading to the bottom).
    Cheap (no volumetrics). Returns the shaft objects (sway them with sway_rays)."""
    m = bpy.data.materials.new('RayShaft'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = M.hexc(color); em.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader')
    L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1])
    # fade along local z (generated coords) and toward the silhouette (facing ratio)
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0; L.new(inv.outputs[0], pw.inputs[0])
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; L.new(sx.outputs['Z'], mz.inputs[0]); L.new(pw.outputs[0], mz.inputs[1])
    mx = N.new('ShaderNodeMixShader'); L.new(mz.outputs[0], mx.inputs['Fac'])
    tr2 = N.new('ShaderNodeBsdfTransparent'); L.new(tr2.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = True
    rnd = random.Random(seed); out = []
    for k in range(n):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=rnd.uniform(0.25, 0.6), radius2=rnd.uniform(0.8, 1.6), depth=length)
        bmesh.ops.translate(bm, vec=(0, 0, -length / 2), verts=bm.verts)
        me = bpy.data.meshes.new('Ray'); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new('Ray', me); link(o, coll)
        o.location = Vector(center) + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), 0))
        o.rotation_euler = (math.radians(rnd.uniform(-tilt_deg, tilt_deg)), math.radians(rnd.uniform(-tilt_deg, tilt_deg)), 0)
        o.data.materials.append(m); o.visible_shadow = False
        o['phase'] = rnd.uniform(0, 6.28); out.append(o)
    return out


def sway_rays(rays, frames, fps, amp_deg=2.5):
    for o in rays:
        r0 = tuple(o.rotation_euler); ph = o['phase']
        for f in frames:
            t = (f - 1) / fps
            o.rotation_euler = (r0[0] + math.radians(amp_deg) * math.sin(t * 0.5 + ph), r0[1] + math.radians(amp_deg) * math.cos(t * 0.37 + ph), 0)
            o.keyframe_insert('rotation_euler', frame=f)


def bubble_material(name='Bubble'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = M.hexc('#e8fbff')
    p.inputs['Roughness'].default_value = 0.0; p.inputs['Specular IOR Level'].default_value = 1.0
    p.inputs['Emission Color'].default_value = M.hexc('#c8f4ff'); p.inputs['Emission Strength'].default_value = 0.0
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    cr = N.new('ShaderNodeMapRange'); cr.inputs['To Min'].default_value = 0.08; cr.inputs['To Max'].default_value = 1.0
    L.new(lw.outputs['Facing'], cr.inputs['Value']); L.new(cr.outputs[0], p.inputs['Alpha'])
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = 2.5
    L.new(lw.outputs['Facing'], em.inputs[0]); L.new(em.outputs[0], p.inputs['Emission Strength'])
    m.surface_render_method = 'BLENDED'
    return m


def make_spheres(name, n, coll=None, mat=None, seg=12):
    """n small unit spheres as separate objects sharing one mesh (move/scale them per frame)."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    if mat: me.materials.append(mat)
    out = []
    for i in range(n):
        o = bpy.data.objects.new(f'{name}{i}', me); link(o, coll); o.visible_shadow = False; out.append(o)
    return out


def bubble_stream(objs, frames, fps, origin_fn, active_fn=None, rise=0.9, spread=0.25, size=(0.015, 0.06), period=2.2,
                  surface_z=0.0, seed=1):
    """Bubbles rising and wobbling from origin_fn(t) -> world Vector, emitted while active_fn(t) > 0 (0..1 = rate).
    Each bubble i respawns every `period` s with its own phase; hidden above the surface or when inactive."""
    rnd = random.Random(seed)
    P = [dict(ph=rnd.random(), dx=rnd.uniform(-spread, spread), dy=rnd.uniform(-spread, spread), r=rnd.uniform(*size),
              w=rnd.uniform(2, 5), gate=rnd.random()) for _ in objs]
    for f in frames:
        t = (f - 1) / fps
        for o, p in zip(objs, P):
            age = ((t / period) + p['ph']) % 1.0 * period
            t_emit = t - age
            on = active_fn(t_emit) if active_fn else 1.0
            pos = Vector(origin_fn(t_emit)) + Vector((p['dx'], p['dy'], 0))
            pos += Vector((0.06 * math.sin(p['w'] * age + p['ph'] * 6), 0.06 * math.cos(p['w'] * age), rise * age + 0.15 * age * age))
            vis = on > p['gate'] and pos.z < surface_z - 0.02
            r = p['r'] * (1 + 0.4 * age) if vis else 0.0001
            o.location = pos; o.scale = (r, r, r * 0.85)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)


def particles(name, n, center, size, coll=None, seed=5, color='#cfe8d8', radius=(0.006, 0.018)):
    """Suspended silt specks as ONE merged mesh (cheap); drift it with drift_particles()."""
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        r = rnd.uniform(*radius)
        g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        bmesh.ops.translate(bm, vec=(rnd.uniform(-size[0] / 2, size[0] / 2), rnd.uniform(-size[1] / 2, size[1] / 2),
                                     rnd.uniform(-size[2] / 2, size[2] / 2)), verts=g['verts'])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = M.principled(name + '.mat', color, rough=0.6, emission=color, estr=0.6)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); link(o, coll); o.location = center; o.visible_shadow = False
    return o


def drift_particles(o, frames, fps, vel=(0.05, 0.02, -0.015), wobble=0.08):
    c0 = Vector(o.location)
    for f in frames:
        t = (f - 1) / fps
        o.location = c0 + Vector(vel) * t + Vector((wobble * math.sin(t * 0.4), wobble * math.cos(t * 0.31), 0.5 * wobble * math.sin(t * 0.23)))
        o.keyframe_insert('location', frame=f)
