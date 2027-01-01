"""Importer for the Sticky Tales CC0 library (templates/library) and downloaded Poly Haven assets.

    from lib import library as lib
    car = lib.import_model('car.police', location=(0, 5, 0), scale=1.4)      # catalogue id or file stem
    lamp = lib.import_model('/abs/path/street_lamp_02_1k.gltf')               # any glTF path
    lib.hdri('the_sky_is_on_fire')  -> path (searches templates/library/hdri + extra dirs)

Imports are cached: the first import of a file is kept in a hidden 'LibCache' collection and further
copies are linked duplicates (shared mesh data) -> fast and memory-light for rows of palms/lamps/cars.
"""
import bpy, os, json, glob
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
LIB = os.path.join(REPO, 'templates', 'library')
EXTRA_DIRS = []  # film scripts append their downloads dir here
_cache = {}
_catalogue = None


def catalogue():
    global _catalogue
    if _catalogue is None:
        p = os.path.join(LIB, 'CATALOGUE.json')
        _catalogue = json.load(open(p)) if os.path.exists(p) else {'assets': []}
    return _catalogue


def find(name):
    """Resolve an asset id / file stem / path to an absolute .glb/.gltf path."""
    if os.path.isabs(name) and os.path.exists(name): return name
    roots = [os.path.join(LIB, 'models')] + [os.path.join(d, 'models') for d in EXTRA_DIRS] + EXTRA_DIRS
    for r in roots:
        for ext in ('.glb', '.gltf'):
            hits = glob.glob(os.path.join(r, '**', name + ext), recursive=True)
            if hits: return hits[0]
        hits = glob.glob(os.path.join(r, '**', name + '*.gltf'), recursive=True) + \
               glob.glob(os.path.join(r, '**', name + '*.glb'), recursive=True)
        if hits: return sorted(hits)[0]
    raise FileNotFoundError(name)


def hdri(name):
    roots = [os.path.join(LIB, 'hdri')] + [os.path.join(d, 'hdri') for d in EXTRA_DIRS]
    for r in roots:
        hits = sorted(glob.glob(os.path.join(r, name + '*.hdr')) + glob.glob(os.path.join(r, name + '*.exr')))
        if hits: return hits[-1]
    raise FileNotFoundError(name)


def texture_dir(name):
    roots = [os.path.join(LIB, 'textures')] + [os.path.join(d, 'textures') for d in EXTRA_DIRS]
    for r in roots:
        p = os.path.join(r, name)
        if os.path.isdir(p): return p
    raise FileNotFoundError(name)


def _cache_coll():
    c = bpy.data.collections.get('LibCache')
    if not c:
        c = bpy.data.collections.new('LibCache'); bpy.context.scene.collection.children.link(c)
        c.hide_render = True; c.hide_viewport = True
    return c


def _load(path):
    if path in _cache: return _cache[path]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    cc = _cache_coll()
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        cc.objects.link(o)
    _cache[path] = new
    return new


def import_model(name, location=(0, 0, 0), rotation=(0, 0, 0), scale=1.0, coll=None, single_user=False,
                 parent_name=None):
    """Instance a library model. Returns an Empty root whose children are the model's objects.
    single_user=True copies mesh data too (needed when you will edit geometry/materials per copy)."""
    path = find(name)
    src = _load(path)
    coll = coll or bpy.context.scene.collection
    root = bpy.data.objects.new(parent_name or os.path.splitext(os.path.basename(path))[0], None)
    coll.objects.link(root)
    mp = {}
    for o in src:
        n = o.copy()
        if single_user and o.data is not None: n.data = o.data.copy()
        coll.objects.link(n); mp[o] = n
    for o, n in mp.items():
        n.parent = mp.get(o.parent, root)
        if o.parent is None: n.matrix_parent_inverse.identity()
    root.location = location; root.rotation_euler = rotation
    root.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return root


def children(root, recursive=True):
    return [o for o in (root.children_recursive if recursive else root.children)]


def meshes(root):
    return [o for o in children(root) if o.type == 'MESH']


def bounds(root):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes(root) for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def add_modifier_all(root, kind, **kw):
    for o in meshes(root):
        m = o.modifiers.new(kind, kind)
        for k, v in kw.items(): setattr(m, k, v)


def smooth_bevel(root, width=0.015, segments=2, angle_deg=40):
    """Soften faceted kit geometry: bevel by angle + weighted normals (keeps toy kits from looking flat)."""
    import math
    for o in meshes(root):
        if o.data.users > 1: continue
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = width; b.segments = segments
        b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle_deg); b.harden_normals = True
        w = o.modifiers.new('WN', 'WEIGHTED_NORMAL'); w.keep_sharp = True
