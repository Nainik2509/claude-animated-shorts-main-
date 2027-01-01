"""Camera helpers: eased dolly / crane / orbit / track moves, look-at smoothing, DOF focus pulls.
All moves are functions of t (seconds) baked per frame -> deterministic.

    cam = make_camera(lens=32, sensor=36, fstop=2.0)
    move = track(path=[(0, P0), (5, P1)], look=[(0, A0), (5, A1)])  # eased keys
    bake_camera(cam, move, frames, fps, focus=lambda t: dist)       # focus in metres
"""
import bpy, math
from mathutils import Vector
from .core import link, keys, ease_in_out


def make_camera(name='Cam', lens=32, sensor=36, fstop=2.2, blades=7, clip_end=600):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = sensor; c.sensor_fit = 'AUTO'
    c.clip_start = 0.05; c.clip_end = clip_end
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = blades
    o = bpy.data.objects.new(name, c); link(o)
    bpy.context.scene.camera = o
    return o


def look_rotation(eye, target, roll=0.0):
    d = (Vector(target) - Vector(eye)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    e = q.to_euler()
    if roll:
        from mathutils import Matrix
        e = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
    return e


def track(path, look, roll=None, lens=None):
    """Return move(t) -> (eye, target, roll, lens) from eased key lists [(t, value[, ease]), ...]."""
    def move(t):
        return (keys(path, t), keys(look, t), keys(roll, t) if roll else 0.0, keys(lens, t) if lens else None)
    return move


def orbit(center, radius, height, a0_deg, a1_deg, t0, t1, look_height=0.0):
    def move(t):
        f = ease_in_out((t - t0) / (t1 - t0)); a = math.radians(a0_deg + (a1_deg - a0_deg) * f)
        c = Vector(center)
        return (c + Vector((math.sin(a) * radius, -math.cos(a) * radius, height)), c + Vector((0, 0, look_height)), 0.0, None)
    return move


def handheld(t, amp=0.012, freq=0.6, seed=1.0):
    """Subtle deterministic float (sum of sines) so locked-off moves still breathe."""
    return Vector((amp * (math.sin(t * freq * 6.1 + seed) + 0.5 * math.sin(t * freq * 13.7 + 2 * seed)),
                   0.0,
                   amp * (math.sin(t * freq * 5.3 + 3 * seed) + 0.4 * math.sin(t * freq * 11.1 + seed))))


def bake_camera(cam, move, frames, fps, focus=None, shake=0.0):
    for f in frames:
        t = (f - 1) / fps
        eye, tgt, roll, lens = move(t)
        eye = Vector(eye) + (handheld(t) * shake if shake else Vector())
        cam.location = eye; cam.rotation_euler = look_rotation(eye, tgt, roll)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        if lens:
            cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
        if focus is not None:
            d = focus(t, eye) if focus.__code__.co_argcount == 2 else focus(t)
            cam.data.dof.focus_distance = max(0.1, d)
            cam.data.dof.keyframe_insert('focus_distance', frame=f)


# ------------------------------------------------------------------ staging: framing presets + brand check
# fraction of the frame HEIGHT the subject span should fill (vertical 9:16 frames)
FRAMING = {'wide': 0.3, 'full': 0.6, 'medium': 0.85, 'medium_close': 1.25, 'close': 1.9}


def vfov(cam):
    c = cam.data
    sensor = c.sensor_width  # AUTO fit uses the larger dimension = height for vertical frames
    return 2 * math.atan(sensor / 2 / c.lens)


def frame_subject(cam, feet, head_top, preset='medium', yaw_deg=25.0, pitch_deg=4.0, forward=(0, -1, 0),
                  thirds=None, height_bias=0.0):
    """Eye + look target that make a character of span feet..head_top fill FRAMING[preset] of the frame
    height. medium = knees-up-ish for a bean, medium_close = chest-up, hero 3/4 = yaw 30-40, pitch -8 (low).
    thirds: None (centred), 'upper' (head on the upper third line), 'left'/'right' (vertical third lines).
    For 'medium_close'/'close' the span is measured from head_top down (chest-up)."""
    feet, head_top = Vector(feet), Vector(head_top)
    span = (head_top - feet).length
    f = FRAMING[preset]
    vis = span / f
    d = vis / 2 / math.tan(vfov(cam) / 2)
    centre = head_top - (head_top - feet).normalized() * min(span, vis) * 0.5 if f > 1 else (feet + head_top) / 2
    fw = Vector(forward).normalized()
    yaw = math.radians(yaw_deg); pit = math.radians(pitch_deg)
    dirv = Vector((fw.x * math.cos(yaw) - fw.y * math.sin(yaw), fw.x * math.sin(yaw) + fw.y * math.cos(yaw), 0)).normalized()
    eye = centre + dirv * d * math.cos(pit) + Vector((0, 0, d * math.sin(pit) + height_bias))
    tgt = centre.copy()
    if thirds == 'upper':
        tgt.z -= vis / 6
    elif thirds in ('left', 'right'):
        side = dirv.cross(Vector((0, 0, 1))).normalized() * (vis * 9 / 16 / 6) * (1 if thirds == 'left' else -1)
        tgt += side
    return eye, tgt


def screen_box(obj, cam, scene=None):
    """Normalised (x0,y0,x1,y1) camera-view box of an object's bounding box (0..1, y up) and min depth."""
    from bpy_extras.object_utils import world_to_camera_view
    scene = scene or bpy.context.scene
    pts = [world_to_camera_view(scene, cam, obj.matrix_world @ Vector(c)) for c in obj.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return min(xs), min(ys), max(xs), max(ys), min(zs)


def brand_visibility(objs, cam, frames, fps, min_height=0.018, min_facing=0.35, occlusion=True):
    """Frames in which any of objs (STICKY TALES text objects) is fully in frame, at least min_height of
    the frame tall, facing the camera, and not occluded (ray from camera to its centre hits it or a
    sibling). Returns (seconds_longest_run, frames_ok)."""
    scene = bpy.context.scene; ok = []
    for f in frames:
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        cpos = cam.matrix_world.translation
        good = False
        for o in objs:
            x0, y0, x1, y1, z = screen_box(o, cam)
            if z <= 0 or x0 < 0 or x1 > 1 or y0 < 0 or y1 > 1 or (y1 - y0) < min_height: continue
            n = (o.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()   # text faces its local +Z
            c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            if n.dot((cpos - c).normalized()) < min_facing: continue
            if occlusion:
                hit, loc, nor, idx, ho, mx = scene.ray_cast(dg, cpos, (c - cpos).normalized(), distance=(c - cpos).length + 0.05)
                if hit and (loc - c).length > 0.15 and ho is not None and ho != o and ho.parent != o.parent: continue
            good = True; break
        if good: ok.append(f)
    run = best = 0; prev = None
    for f in ok:
        run = run + 1 if prev is not None and f == prev + 1 else 1; best = max(best, run); prev = f
    return best / fps, ok


def assert_brand(objs, cam, frames, fps, need=1.5, **kw):
    secs, ok = brand_visibility(objs, cam, frames, fps, **kw)
    msg = f'[brand] STICKY TALES readable {secs:.2f}s (longest run), {len(ok)} frames total'
    print(msg + ('' if secs >= need else f'  <-- FAIL, need >= {need}s'))
    return secs
