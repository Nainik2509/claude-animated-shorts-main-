"""World ink lines (illustrated look like the competitor): two methods.

hull: inverted-hull outlines (solidify, flipped normals, back-face-culled ink). GPU-cheap, clean, constant
      world-space width (thinner with distance, which reads like a depth cue). Default.
freestyle: true screen-space lines (silhouette/crease/border) with constant pixel width; CPU, slower.
"""
import bpy, math
from . import materials as M

_INK = None


def ink_mat(color=(0.03, 0.025, 0.04, 1)):
    global _INK
    if _INK is None or _INK.name not in bpy.data.materials:
        _INK = M.ink('WorldInk', color)
    return _INK


def _skip(o):
    if o.type != 'MESH' or not o.data.materials: return True
    if 'Outline' in o.modifiers: return True
    for m in o.data.materials:
        if m is None: continue
        if m.surface_render_method == 'DITHERED' and m.name.startswith(('PalmLeaf', 'PalmDead')): return True
        p = m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
        if p and p.inputs['Emission Strength'].default_value > 5 and len(o.data.materials) == 1: return True  # neon
    return False


def hull(o, thickness=0.03, mat=None):
    mat = mat or ink_mat()
    if mat.name not in [m.name for m in o.data.materials if m]:
        o.data.materials.append(mat)
    idx = [m.name if m else '' for m in o.data.materials].index(mat.name)
    s = o.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = thickness; s.offset = 1.0
    s.use_flip_normals = True; s.use_rim = False; s.material_offset = idx
    s.use_even_offset = False
    return s


def ink_world(colls=None, thickness=0.035, rel=0.0, max_thickness=0.08, skip=None):
    """Add hull outlines to every eligible mesh in the given collections (default: whole scene).
    rel>0 scales thickness with object size (rel * bounding-box diagonal), clamped to max_thickness.
    Shared mesh data gets the modifier per object (fine). Returns the number of objects inked."""
    objs = [o for c in colls for o in c.all_objects] if colls else list(bpy.context.scene.objects)
    n = 0; mat = ink_mat()
    for o in objs:
        if _skip(o) or (skip and skip(o)): continue
        sc = max(o.scale) if o.scale else 1.0
        t = thickness
        if rel:
            d = math.sqrt(sum(x * x for x in o.dimensions)); t = min(max_thickness, max(thickness, rel * d))
        hull(o, t / max(1e-4, sc), mat); n += 1
    return n


def freestyle(thickness=1.6, crease_deg=135, color=(0.03, 0.025, 0.04), exclude_colls=()):
    """Screen-space Freestyle lines: silhouettes, borders, creases, with constant pixel thickness."""
    s = bpy.context.scene; s.render.use_freestyle = True
    s.render.line_thickness_mode = 'ABSOLUTE'; s.render.line_thickness = thickness
    vl = s.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings; fs.crease_angle = math.radians(crease_deg)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('Ink')
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_external_contour = True
    ls.linestyle.color = color; ls.linestyle.thickness = thickness
    if exclude_colls:
        ls.select_by_collection = True; ls.collection_negation = 'EXCLUSIVE'
        ls.collection = exclude_colls[0]
    return ls
