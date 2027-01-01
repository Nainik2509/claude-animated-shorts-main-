import sys, os, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender')); sys.path.insert(0, HERE)
import bpy, math
from mathutils import Vector
from lib import core, camera as C, cast as CA, actions as A, guinea_pig as GP
import world as WD
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument('--loc', default='home'); ap.add_argument('--cams', default='0,-1.0,1.5,0,3,1.1'); ap.add_argument('--tag', default='a')
a = ap.parse_args(argv)
t0 = time.time(); core.reset_scene(); core.preset('preview', frames=1)
W = WD.build_home() if a.loc == 'home' else WD.build_shop()
core.compositor(bloom=0.25, threshold=1.2, vignette=0.2, saturation=1.08, mist_fog=dict(color=(0.8, 0.88, 1.0), strength=0.25, start=12, depth=150))
hero = CA.cast('Hero', 'hero', hair='curly', hat='', overrides={'tee': '#f4ead6', 'outer': '#8fb08a', 'outer_print': None, 'brand_color': '#24342a', 'chain': False})
tl = A.Timeline(hero); tl.add(0, 5, A.idle()); tl.bake([1], start=(0.0, 3.85) if a.loc == 'home' else (2.2, 1.3))
if a.loc == 'home':
    for i, (v, x) in enumerate((('cream_cocoa', -0.2), ('cocoa_white', 0.8))):
        p = GP.GuineaPig('G%d' % i, v, W['coll']); p.pose(1, 0, dict(pos=(x, 3.0, 0.792), heading=0.4))
print('build', time.time() - t0)
cam = C.make_camera('Cam', lens=28, fstop=5.0)
cs = [float(x) for x in a.cams.split(',')]
for i in range(0, len(cs), 6):
    eye = Vector(cs[i:i + 3]); tgt = Vector(cs[i + 3:i + 6])
    cam.location = eye; cam.rotation_euler = C.look_rotation(eye, tgt); cam.data.dof.focus_distance = (tgt - eye).length
    core.render_still(os.path.join(REPO, 'films/swiss-guinea-pig/stills', f'layout_{a.loc}_{a.tag}{i // 6}.png'), 1)
print('total', time.time() - t0)
