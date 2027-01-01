"""Render a preview still of each set recipe (+ a test bean) for look checks.
  Blender -b -P templates/blender/tools/set_preview.py -- --out /tmp/sets [--only bedroom_night,office] [--preset preview]"""
import sys, os, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import bpy
from mathutils import Vector
from lib import core, camera as C, cast as CA, actions as A
import sets as SETS
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); ap.add_argument('--preset', default='preview')
ap.add_argument('--bean', default='hero')
a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
names = a.only.split(',') if a.only else list(SETS.RECIPES)
for n in names:
    t0 = time.time(); core.reset_scene(); core.preset(a.preset, frames=1)
    S = SETS.RECIPES[n]()
    core.compositor(bloom=0.3, threshold=1.2, vignette=0.2, saturation=1.08, mist_fog=dict(color=(0.85, 0.9, 1.0), strength=0.15, start=20, depth=200))
    eye = S['marks'].get('cam_wide') or S['marks'].get('cam_outside') or S['marks'].get('cam_low')
    # a hero bean standing in the set for scale, centred medium-wide
    b = CA.cast('Hero', 'hero'); spot = eye + Vector((0, 4.5, 0)); spot.z = 0
    if n == 'underwater_car': spot = Vector((0.38, 0.1, -10))
    tl = A.Timeline(b); tl.add(0, 5, A.talk([{'start': 0, 'end': 5}], t0=0)); tl.bake([1], ground_z=spot.z, start=(spot.x, spot.y))
    cam = C.make_camera('Cam', lens=26, fstop=4.0)
    cam.location = eye; cam.rotation_euler = C.look_rotation(eye, Vector((spot.x, spot.y, 1.3)) if n != 'underwater_car' else Vector((0, 0.3, 1.0)))
    cam.data.dof.focus_distance = (eye - Vector((spot.x, spot.y, 1.2))).length
    tb = time.time() - t0
    core.render_still(os.path.join(a.out, f'{n}.png'), 1)
    print(f'[set] {n} build {tb:.1f}s render {time.time() - t0 - tb:.1f}s')
