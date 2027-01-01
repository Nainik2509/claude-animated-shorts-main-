"""Render the pig portrait photos used on cards/frames: assets/photo_<variant>.png (run once)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender'))
import bpy, math
from mathutils import Vector
from lib import core, materials as M, camera as C, library as LIB, guinea_pig as GP, props as P
BG = {'cream_cocoa': '#bfe3ff', 'cocoa_white': '#ffd6a5', 'ginger_white': '#ffc8dd', 'golden': '#caffbf', 'tricolor': '#fdffb6', 'grey_white': '#e0d7ff'}
for v, bg in BG.items():
    core.reset_scene(); core.preset('preview', frames=1, width=400); s = bpy.context.scene
    s.render.resolution_x = s.render.resolution_y = 400
    core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.8, background_strength=0.0)
    core.sun('Sun', rot_deg=(45, 0, -30), energy=3.0)
    c = core.collection('P')
    P.box('bg', (4, 0.1, 4), (0, 1.0, 0.5), M.principled('bg', bg, rough=0.9), None, c)
    P.box('fl', (4, 4, 0.1), (0, 0, -0.05), M.principled('fl', bg, rough=0.9), None, c)
    p = GP.GuineaPig('Ph', v, c); p.pose(1, 0.4, dict(pos=(0, 0, 0), heading=-0.55, sniff=0.3, blink=0.0))
    cam = C.make_camera('Cam', lens=60, fstop=8)
    eye = Vector((-0.2, -1.25, 0.42)); cam.location = eye; cam.rotation_euler = C.look_rotation(eye, Vector((-0.05, -0.05, 0.17)))
    cam.data.dof.use_dof = False
    core.render_still(os.path.join(REPO, 'films/swiss-guinea-pig/assets', f'photo_{v}.png'), 1)
