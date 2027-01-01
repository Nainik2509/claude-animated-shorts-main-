"""Sticky Tales Blender pipeline library. Import from a script run as:
    Blender -b -P films/<film>/shot.py -- [args]
with sys.path including templates/blender. Modules: core, materials, library, bean, camera, props."""
from . import core, materials, library, bean, camera, props
