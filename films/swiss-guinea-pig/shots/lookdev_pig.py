import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender'))
import bpy, math
from mathutils import Vector
from lib import core, materials as M, camera as C, library as LIB, guinea_pig as GP
t0 = time.time()
core.reset_scene(); core.preset('preview', frames=1, width=720)
core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.6, background_strength=0.8)
core.sun('Sun', rot_deg=(50, 0, 40), energy=3.0)
core.compositor(bloom=0.2, vignette=0.2)
c = core.collection('Pigs')
fl = bpy.data.meshes.new('fl'); import bmesh; bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3); bm.to_mesh(fl); bm.free()
o = bpy.data.objects.new('floor', fl); core.link(o, c); fl.materials.append(M.principled('hay', '#d9b870', rough=0.9))
for i, v in enumerate(['cream_cocoa', 'cocoa_white', 'tricolor']):
    p = GP.GuineaPig('P%d' % i, v, c)
    p.pose(1, 0.3 * i, dict(pos=(-0.6 + 0.6 * i, 0, 0), heading=0.35 - 0.35 * i, eat=0.5 if i == 1 else 0, sniff=1 if i == 2 else 0))
cam = C.make_camera('Cam', lens=40, fstop=5.6)
eye = Vector((1.6, -1.6, 0.8)); cam.location = eye; cam.rotation_euler = C.look_rotation(eye, Vector((0.1, 0, 0.12)))
cam.data.dof.focus_distance = 2.7
print('build', time.time() - t0)
core.render_still(os.path.join(REPO, 'films/swiss-guinea-pig/stills/pig_look.png'), 1)
print('total', time.time() - t0)
