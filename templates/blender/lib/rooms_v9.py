"""rooms_v9: ORIGINAL Sticky Tales locations built to look standard v9 section B (2026-11-20).

Each builder makes its set inside a collection and returns
    dict(coll=<Collection>, hero=(x, y, rot_z_deg), cams={name: dict(loc, target, lens)},
         key_dir=(x, y, z), mood='day'|'night', light=dict(...light_rig kwargs))
Usage (see films/_world-v9/build.py):
    from lib import core, look_match as LM, rooms_v9 as R
    core.reset_scene(); LM.render_setup(1080, 16)
    spot = R.bedroom()          # or night_street(), cafe()
    R.finish(spot)              # light rig + ink + grade with the location's own settings
Locations (each with its OWN palette):
    bedroom()       mint walls + coral accents + light oak planks, big sunny window, desk/computer/lamp, bed
    night_street()  deep-blue night street, warm shop windows, big NOODLES sign, STICKY TALES sign, lamppost pool
    cafe()          peach walls + teal counter, terracotta/cream 45-degree checker, menu board, pendant lamps
All props are boxes/cylinders/spheres painted with look_match.paint and outlined by look_match.ink.
"""
import bpy, math
from mathutils import Vector
from . import core, look_match as LM

FONT = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
_C = {'coll': None}
SHELL = 'shell'          # objects tagged o['shell']=1 never cast shadows (painted daylight)


def _move(o, coll=None):
    coll = coll or _C['coll']
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o)


def box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.0, ink=True, seg=2, shell=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'NONE'
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    _move(o)
    if not ink: o['no_ink'] = True
    if shell: o[SHELL] = 1
    return o


def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), r2=None, verts=40, ink=True):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    _move(o)
    if not ink: o['no_ink'] = True
    return o


def sph(name, r, loc, mat, scale=(1, 1, 1), ink=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.active_object; o.name = name; o.scale = scale; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); _move(o)
    if not ink: o['no_ink'] = True
    return o


def text(name, s, size, loc, mat, rot=(math.pi / 2, 0, 0), extrude=0.004):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.body = s; o.data.size = size
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = extrude
    try: o.data.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception: pass
    o.data.materials.append(mat); _move(o, _text_coll()); o['no_ink'] = True; return o


def _text_coll():
    """r2: all sign/menu letters live in '<loc>.Text' (child of the location) which Freestyle excludes -> crisp letters."""
    nm = _C['coll'].name + '.Text'
    c = bpy.data.collections.get(nm)
    if c is None:
        c = bpy.data.collections.new(nm); _C['coll'].children.link(c)
    return c


def frame_pic(pfx, loc, size, frame_col, pic_col, normal=(0, -1, 0), accent=None):
    """Framed picture on a wall: frame box + inset + a simple shape (sun/hill) so it reads as a picture."""
    n = Vector(normal); ys = abs(n.y) > 0.5
    sz = lambda w, h, d: (w, d, h) if ys else (d, w, h)
    box(pfx, sz(size[0], size[1], 0.03), loc, LM.paint(pfx + '.f', frame_col))
    box(pfx + '.in', sz(size[0] * 0.8, size[1] * 0.8, 0.02), Vector(loc) + n * 0.012, LM.paint(pfx + '.i', pic_col), ink=False)
    if accent:
        sph(pfx + '.dot', min(size) * 0.16, Vector(loc) + n * 0.025 + Vector((0, 0, size[1] * 0.12)), LM.paint(pfx + '.a', accent), scale=(1, 0.3, 1) if ys else (0.3, 1, 1), ink=False)


def calendar(pfx, loc, top_col='#e5483a', word='MON'):
    box(pfx, (0.34, 0.012, 0.44), loc, LM.paint(pfx + '.pg', '#fffdf6'))
    box(pfx + '.top', (0.34, 0.016, 0.1), (loc[0], loc[1] - 0.004, loc[2] + 0.17), LM.paint(pfx + '.tp', top_col), ink=False)
    text(pfx + '.w', word, 0.07, (loc[0], loc[1] - 0.014, loc[2] + 0.17), LM.paint('R9.white', '#ffffff'))
    g = LM.paint('R9.grid', '#c9c6d8')
    for r in range(4):
        for c in range(5):
            box(f'{pfx}.d{r}{c}', (0.045, 0.006, 0.045), (loc[0] - 0.12 + c * 0.06, loc[1] - 0.01, loc[2] + 0.07 - r * 0.065),
                LM.paint('R9.circ', '#e5483a') if (r, c) == (2, 3) else g, ink=False)


def stack(pfx, x, y, z, n, cols, w=0.24, d=0.17, h=0.045, rz=0.0):
    for k in range(n):
        box(f'{pfx}.{k}', (w - 0.02 * (k % 2), d, h), (x + 0.01 * ((k * 3) % 2), y, z + h / 2 + k * h), LM.paint(f'{pfx}.m{k % len(cols)}', cols[k % len(cols)]),
            rot=(0, 0, rz + 0.12 * ((k * 5) % 3 - 1)), bevel=0.006)


def mugp(pfx, loc, col, r=0.045, h=0.09):
    cyl(pfx, r, h, (loc[0], loc[1], loc[2] + h / 2), LM.paint(pfx + '.m', col))
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.55, minor_radius=r * 0.15, location=(loc[0] + r * 1.1, loc[1], loc[2] + h / 2), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object; o.name = pfx + '.h'; o.data.materials.append(LM.paint(pfx + '.m', col)); _move(o)


def tube(name, pts, r, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); _C['coll'].objects.link(o); cu.materials.append(mat); return o


def holed(name, size, loc, mat, holes, shell=True):
    """One boolean-cut wall mesh (no fake seams for Freestyle). holes: [(size, loc)]."""
    o = box(name, size, loc, mat, ink=False, shell=shell)
    for k, (sz, lc) in enumerate(holes):
        c = box(f'{name}.cut{k}', sz, lc, mat, ink=False)
        m = o.modifiers.new(f'cut{k}', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c)
    return o


def disc(name, r, loc, mat, sx=1.0, sy=1.0, ink=False):
    o = cyl(name, r, 0.004, loc, mat, verts=48, ink=ink); o.scale = (sx, sy, 1); return o


def frame_window(pfx, x0, x1, z0, z1, y, trim, fw=0.07, cross=True, depth=0.14):
    for x in (x0, x1): box(f'{pfx}.wf{x:.2f}', (fw, depth, z1 - z0 + fw), (x, y, (z0 + z1) / 2), trim)
    for z in (z0, z1): box(f'{pfx}.wfz{z:.2f}', (x1 - x0 + fw, depth, fw), ((x0 + x1) / 2, y, z), trim)
    if cross:
        box(f'{pfx}.wmul', (0.035, depth * 0.6, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), trim)
        box(f'{pfx}.wtr', (x1 - x0, depth * 0.6, 0.035), ((x0 + x1) / 2, y, z0 + (z1 - z0) * 0.62), trim)


def books(pfx, x0, y, z, n, cols, depth=0.18):
    x = x0
    for k in range(n):
        w = 0.035 + 0.015 * ((k * 7) % 3); h = 0.2 + 0.04 * ((k * 5) % 3)
        tilt = math.radians(12) if k == n - 1 else 0
        box(f'{pfx}.bk{k}', (w, depth, h), (x + w / 2, y, z + h / 2), LM.paint(f'{pfx}.bk{k % len(cols)}', cols[k % len(cols)]), rot=(0, tilt, 0))
        x += w + 0.006
    return x


def plant(pfx, x, y, z, pot_col, leaf='#56b870', s=1.0, pot_h=0.3):
    cyl(f'{pfx}.pot', 0.16 * s, pot_h * s, (x, y, z + pot_h * s / 2), LM.paint(f'{pfx}.potm', pot_col), r2=0.2 * s)
    cyl(f'{pfx}.potrim', 0.21 * s, 0.05 * s, (x, y, z + pot_h * s), LM.paint(f'{pfx}.potm', pot_col))
    g = LM.paint(f'{pfx}.leaf', leaf)
    for k, (dx, dz, sc, rz) in enumerate([(-0.18, 0.35, 0.16, 20), (0.16, 0.45, 0.17, -25), (-0.04, 0.62, 0.15, 5), (0.22, 0.25, 0.13, -50), (-0.24, 0.55, 0.13, 40)]):
        o = sph(f'{pfx}.lf{k}', sc * s, (x + dx * s, y, z + (pot_h + dz) * s), g, scale=(1, 0.3, 1.0))
        o.rotation_euler = (0, math.radians(rz), math.radians(k * 37))
        tube(f'{pfx}.st{k}', [(x, y, z + pot_h * s), (x + dx * s * 0.8, y, z + (pot_h + dz * 0.8) * s)], 0.008 * s, LM.paint(f'{pfx}.stem', '#2f8a4a'))


def clock(pfx, loc, r, rim_col, face='#fffaf0', rot=(math.pi / 2, 0, 0), normal=(0, -1, 0)):
    cyl(f'{pfx}.rim', r, 0.05, loc, LM.paint(f'{pfx}.rimm', rim_col), rot=rot)
    n = Vector(normal)
    cyl(f'{pfx}.face', r * 0.85, 0.02, Vector(loc) + n * 0.02, LM.paint(f'{pfx}.facem', face), rot=rot, ink=False)
    inkm = LM.paint('R9.inkfill', '#2a2230')
    for k in range(12):
        a = k / 12 * 2 * math.pi
        side = Vector((n.y, -n.x, 0)) if abs(n.z) < 0.5 else Vector((1, 0, 0))
        p = Vector(loc) + n * 0.035 + side * math.cos(a) * r * 0.72 + Vector((0, 0, 1)) * math.sin(a) * r * 0.72
        box(f'{pfx}.tick{k}', (0.012, 0.012, 0.012), p, inkm, ink=False)
    # hands (10:10)
    side = Vector((n.y, -n.x, 0))
    c = Vector(loc) + n * 0.04
    for k, (ang, ln) in enumerate([(60, 0.6), (-60, 0.42)]):
        d = side * math.sin(math.radians(ang)) + Vector((0, 0, 1)) * math.cos(math.radians(ang))
        tube(f'{pfx}.hand{k}', [tuple(c), tuple(c + d * r * ln)], 0.012 * r / 0.2, inkm)


def poster(pfx, loc, size, bg, word, fg, rot=(math.pi / 2, 0, 0), normal=(0, -1, 0), tsize=None, border='#ffffff'):
    n = Vector(normal)
    o = box(f'{pfx}', (size[0], 0.012, size[1]) if abs(n.y) > 0.5 else (0.012, size[0], size[1]), loc, LM.paint(f'{pfx}.bg', bg))
    t = text(f'{pfx}.t', word, tsize or size[0] * 0.26, Vector(loc) + n * 0.012, LM.paint(f'{pfx}.fg', fg), rot=rot)
    return o


def _setup(name):
    c = core.collection(name); _C['coll'] = c; return c


# ======================================================================== 1. BEDROOM-STUDY (day)
def bedroom():
    """Teen bedroom-study. Mint walls, coral accents, light oak planks, sunny window wall at the back."""
    C = _setup('Bedroom')
    XL, XR, YB, YF, H = -2.7, 2.7, 2.4, -3.6, 2.7
    wall = LM.paint_pattern('B.wall', 'stripes', '#bff0dc', '#ade8d1', scale=0.14)
    trim = LM.paint('B.trim', '#fbfaf6', '#c8c6dc')
    coral = LM.paint('B.coral', '#ff8a73', '#d9545e')
    oak = LM.paint('B.oak', '#f1c48c', '#c98c62')
    WHITE = LM.paint('B.white', '#f8f7f4')
    box('B.floor', (XR - XL, YB - YF, 0.1), (0, (YB + YF) / 2, -0.05),
        LM.paint_pattern('B.planks', 'planks', '#f0c08a', '#c88b5e', scale=0.22, axis='X'), ink=False, shell=True)
    box('B.ceil', (XR - XL, YB - YF, 0.1), (0, (YB + YF) / 2, H + 0.05), LM.paint('B.ceilm', '#fff6e8', '#f4e2d4'), ink=False, shell=True)
    WX, WZ = (-1.9, -0.2), (0.95, 2.25)          # big window on the back wall
    holed('B.wback', (XR - XL, 0.2, H), (0, YB + 0.1, H / 2), wall,
          [((WX[1] - WX[0], 1, WZ[1] - WZ[0]), ((WX[0] + WX[1]) / 2, YB, (WZ[0] + WZ[1]) / 2))])
    box('B.wl', (0.2, YB - YF, H), (XL - 0.1, (YB + YF) / 2, H / 2), wall, ink=False, shell=True)
    box('B.wr', (0.2, YB - YF, H), (XR + 0.1, (YB + YF) / 2, H / 2), wall, ink=False, shell=True)
    for nm, sz, lc in (('B.crB', (XR - XL, 0.07, 0.09), (0, YB - 0.035, H - 0.045)), ('B.crL', (0.07, YB - YF, 0.09), (XL + 0.035, (YB + YF) / 2, H - 0.045)),
                       ('B.crR', (0.07, YB - YF, 0.09), (XR - 0.035, (YB + YF) / 2, H - 0.045)), ('B.bsB', (XR - XL, 0.03, 0.1), (0, YB - 0.015, 0.05)),
                       ('B.bsL', (0.03, YB - YF, 0.1), (XL + 0.015, (YB + YF) / 2, 0.05)), ('B.bsR', (0.03, YB - YF, 0.1), (XR - 0.015, (YB + YF) / 2, 0.05))):
        box(nm, sz, lc, trim, shell=True)
    # window: sky + hills + sun + tree outside, frame, coral curtains, sill with cactus
    box('B.sky', (3.0, 0.02, 2.2), ((WX[0] + WX[1]) / 2, YB + 0.9, 1.6), LM.sky_gradient('B.skym', '#6fb2f4', '#d2ecff'), ink=False)
    sph('B.hill1', 1.0, (-1.4, YB + 0.8, 0.55), LM.glow('B.hillm', '#8fd16a'), scale=(1.4, 0.05, 0.5), ink=False)
    sph('B.hill2', 1.0, (-0.4, YB + 0.75, 0.5), LM.glow('B.hillm2', '#6fbf5a'), scale=(1.1, 0.05, 0.45), ink=False)
    sph('B.sun', 0.18, (-0.6, YB + 0.7, 1.95), LM.glow('B.sunm', '#fff3b0', 1.6))
    for k, (x, z, s) in enumerate([(-1.6, 1.85, 0.16), (-1.42, 1.9, 0.2), (-1.25, 1.84, 0.14)]):
        sph(f'B.cloud{k}', s, (x, YB + 0.6, z), LM.glow('B.cloudm', '#ffffff', 1.0), scale=(1.2, 0.2, 0.7))
    frame_window('B', WX[0], WX[1], WZ[0], WZ[1], YB, trim)
    box('B.sill', (WX[1] - WX[0] + 0.24, 0.2, 0.05), ((WX[0] + WX[1]) / 2, YB - 0.08, WZ[0] - 0.03), trim)
    curt = LM.paint_pattern('B.curt', 'stripes', '#ff9d86', '#f07f6e', scale=0.1)
    for s, x in ((-1, WX[0] - 0.12), (1, WX[1] + 0.12)):
        box(f'B.curt{s}', (0.36, 0.05, 1.65), (x, YB - 0.14, 1.52), curt)
    box('B.rod', (WX[1] - WX[0] + 0.9, 0.035, 0.035), ((WX[0] + WX[1]) / 2, YB - 0.14, 2.38), LM.paint('B.rodm', '#f2b640'))
    cyl('B.cpot', 0.06, 0.1, (-0.5, YB - 0.1, WZ[0] + 0.05), coral)
    cyl('B.cact', 0.04, 0.18, (-0.5, YB - 0.1, WZ[0] + 0.19), LM.paint('B.cactm', '#4cb86a'))
    # desk on the right of the back wall: computer, keyboard, mouse, lamp, mug, chair
    DX0, DX1, DD, DZ = 0.2, 1.75, 0.65, 0.74
    box('B.desktop', (DX1 - DX0, DD, 0.05), ((DX0 + DX1) / 2, YB - DD / 2 - 0.02, DZ), oak)
    box('B.drawers', (0.45, DD - 0.06, DZ - 0.03), (DX1 - 0.25, YB - DD / 2, (DZ - 0.03) / 2), coral)
    for k in range(3):
        box(f'B.drw{k}', (0.38, 0.02, 0.19), (DX1 - 0.25, YB - DD - 0.01, 0.12 + k * 0.22), coral, bevel=0.005)
        sph(f'B.drk{k}', 0.02, (DX1 - 0.25, YB - DD - 0.03, 0.12 + k * 0.22), WHITE)
    box('B.dleg', (0.05, DD - 0.06, DZ - 0.03), (DX0 + 0.03, YB - DD / 2, (DZ - 0.03) / 2), oak)
    mon = LM.paint('B.mon', '#e9edf6', '#a3abc8')
    box('B.monitor', (0.7, 0.05, 0.44), (0.85, YB - 0.2, DZ + 0.42), mon, bevel=0.02, seg=3)
    box('B.screen', (0.62, 0.01, 0.36), (0.85, YB - 0.23, DZ + 0.43), LM.glow('B.scr', '#7fd3ff', 1.05), ink=False)
    box('B.scrwin', (0.3, 0.008, 0.16), (0.78, YB - 0.24, DZ + 0.47), LM.glow('B.scrw', '#ffffff', 1.0))
    box('B.scrbar', (0.62, 0.008, 0.04), (0.85, YB - 0.24, DZ + 0.59), LM.glow('B.scrb', '#ff8a73', 1.0), ink=False)
    box('B.mneck', (0.06, 0.04, 0.18), (0.85, YB - 0.17, DZ + 0.11), mon)
    box('B.mfoot', (0.26, 0.16, 0.025), (0.85, YB - 0.2, DZ + 0.035), mon)
    box('B.kbd', (0.46, 0.15, 0.025), (0.8, YB - 0.47, DZ + 0.04), WHITE, bevel=0.006)
    for r in range(3):
        box(f'B.keys{r}', (0.4, 0.025, 0.008), (0.8, YB - 0.42 - r * 0.04, DZ + 0.055), LM.paint('B.keym', '#d7dceb'))
    box('B.mouse', (0.06, 0.09, 0.03), (1.15, YB - 0.47, DZ + 0.04), WHITE, bevel=0.015)
    # desk lamp (coral, angled arm, glowing bulb)
    cyl('B.lbase', 0.09, 0.03, (0.38, YB - 0.25, DZ + 0.04), coral)
    tube('B.larm', [(0.38, YB - 0.25, DZ + 0.05), (0.33, YB - 0.2, DZ + 0.42), (0.45, YB - 0.3, DZ + 0.6)], 0.014, coral)
    sh = cyl('B.lshade', 0.11, 0.14, (0.5, YB - 0.33, DZ + 0.56), coral, r2=0.04, rot=(math.radians(-30), math.radians(25), 0))
    sph('B.lbulb', 0.045, (0.53, YB - 0.36, DZ + 0.5), LM.glow('B.bulb', '#fff4d6', 2.4))
    cyl('B.mug', 0.04, 0.1, (1.32, YB - 0.3, DZ + 0.08), LM.paint('B.mugm', '#ffd34d'))
    # chair (teal seat + back on a coral post)
    box('B.chseat', (0.46, 0.44, 0.07), (0.9, YB - 1.05, 0.48), LM.paint('B.chm', '#3fb6b0', '#2a7f9c'), bevel=0.03, seg=3)
    box('B.chback', (0.44, 0.07, 0.42), (0.9, YB - 0.85, 0.82), LM.paint('B.chm', '#3fb6b0'), bevel=0.03, seg=3)
    cyl('B.chpost', 0.025, 0.42, (0.9, YB - 1.05, 0.23), LM.paint('B.grey', '#c7cbe0'))
    for k in range(5):
        a = k * 2 * math.pi / 5
        box(f'B.chleg{k}', (0.26, 0.04, 0.03), (0.9 + 0.13 * math.cos(a), YB - 1.05 + 0.13 * math.sin(a), 0.04), LM.paint('B.grey', '#c7cbe0'), rot=(0, 0, a))
    # wall shelf with books + trophy above the desk on the right, wall clock between window and shelf
    box('B.shelf', (0.9, 0.22, 0.04), (1.95, YB - 0.11, 1.55), oak)
    books('B.s1', 1.55, YB - 0.12, 1.57, 9, ['#ff8a73', '#4f7fe0', '#ffd34d', '#3fb6b0', '#b48ce8'])
    box('B.shelf2', (0.9, 0.22, 0.04), (1.95, YB - 0.11, 2.05), oak)
    books('B.s2', 1.6, YB - 0.12, 2.07, 5, ['#4f7fe0', '#ff8a73', '#3fb6b0'])
    cyl('B.trophy', 0.06, 0.16, (2.25, YB - 0.12, 2.15), LM.paint('B.gold', '#f6c445'), r2=0.03)
    clock('B.clock', (0.85, YB - 0.03, 1.95), 0.19, '#ff8a73')
    # posters with words on the right wall (normal -X) and back wall
    poster('B.p1', (XR - 0.01, 0.6, 1.65), (0.6, 0.8), '#4f7fe0', 'GO\nHARD', '#ffe066', rot=(math.pi / 2, 0, -math.pi / 2), normal=(-1, 0, 0), tsize=0.15)
    poster('B.p2', (XR - 0.01, -0.35, 1.75), (0.5, 0.5), '#ffd34d', 'WIN', '#ff5a5a', rot=(math.pi / 2, 0, -math.pi / 2), normal=(-1, 0, 0), tsize=0.16)
    poster('B.p3', (-2.3, YB - 0.01, 1.75), (0.5, 0.66), '#ff8a73', 'SLEEP?', '#ffffff', tsize=0.1)
    # bed along the left wall: oak frame, coral headboard, white pillow, patterned blanket
    BX, BY0, BY1 = -2.0, -1.2, 1.4
    box('B.bedframe', (1.2, BY1 - BY0, 0.3), (BX, (BY0 + BY1) / 2, 0.2), oak, bevel=0.03)
    box('B.mattress', (1.14, BY1 - BY0 - 0.06, 0.18), (BX, (BY0 + BY1) / 2, 0.44), WHITE, bevel=0.05, seg=3)
    box('B.headb', (1.25, 0.1, 0.9), (BX, BY1 + 0.02, 0.5), coral, bevel=0.05, seg=3)
    box('B.pillow', (0.75, 0.38, 0.14), (BX, BY1 - 0.3, 0.6), LM.paint('B.pil', '#fffdf8'), bevel=0.06, seg=4)
    box('B.blanket', (1.24, 1.7, 0.08), (BX, BY0 + 0.88, 0.56), LM.paint_pattern('B.blk', 'gingham', '#3f8fe0', '#ffffff', scale=0.16), bevel=0.03, seg=3)
    box('B.blfold', (1.26, 0.2, 0.1), (BX, BY0 + 1.65, 0.58), LM.paint('B.blf', '#ffd34d'), bevel=0.03, seg=3)
    # bedside table + alarm clock + phone
    box('B.night', (0.45, 0.4, 0.5), (-2.25, 1.95, 0.25), oak)
    box('B.nightd', (0.38, 0.02, 0.16), (-2.25, 1.74, 0.35), coral)
    clock('B.alarm', (-2.3, 1.95, 0.61), 0.08, '#4f7fe0', rot=(math.pi / 2, 0, math.radians(20)), normal=(0.34, -0.94, 0))
    # rug (fuzzy, round, yellow + coral ring), basketball, backpack, plant
    disc('B.rug', 0.62, (-0.85, -0.2, 0.006), LM.paint_pattern('B.rugm', 'fuzz', '#ffe48a', '#f6cf6a', scale=0.014), sx=1.0, sy=0.8, ink=True)
    disc('B.rug2', 0.44, (-0.85, -0.2, 0.011), LM.paint('B.rugr', '#ff9d86'), sx=1.0, sy=0.8)
    disc('B.rug3', 0.28, (-0.85, -0.2, 0.016), LM.paint('B.rugc', '#fff3c4'), sx=1.0, sy=0.8)
    sph('B.ball', 0.12, (1.75, 0.15, 0.12), LM.paint('B.ballm', '#ff8a3d', '#d9543a'))
    tube('B.ballseam', [(1.75 + 0.121 * math.cos(t / 10 * math.pi), 0.15 - 0.0, 0.12 + 0.121 * math.sin(t / 10 * math.pi)) for t in range(0, 21)], 0.004, LM.paint('R9.inkfill', '#2a2230'))
    box('B.bag', (0.36, 0.2, 0.42), (2.2, 1.2, 0.21), LM.paint('B.bagm', '#7a6ee6', '#4a46b8'), bevel=0.07, seg=3)
    box('B.bagp', (0.26, 0.04, 0.16), (2.2, 1.08, 0.15), LM.paint('B.bagp', '#ffd34d'), bevel=0.03, seg=2)
    plant('B.pl', 2.35, 2.05, 0.0, '#ffffff', s=1.3)
    # sun patch through the window
    sp = core.spot('B.winpatch', (-1.2, YB + 1.2, 3.0), (0, 0, 0), energy=700, color=(1, 0.97, 0.9), size_deg=34, coll=C)
    sp.data.spot_blend = 0.6; sp.data.shadow_soft_size = 0.4
    sp.rotation_euler = (Vector((-0.5, -0.4, 0)) - sp.location).to_track_quat('-Z', 'Y').to_euler()
    core.point('B.lampL', (0.53, YB - 0.4, DZ + 0.45), energy=25, color=(1, 0.9, 0.75), radius=0.1, coll=C)
    # ---- r2 dressing: every wall the cameras see carries 2-5 items, every surface small props, floor objects
    calendar('B.cal', (0.42, YB - 0.01, 1.62))
    box('B.cork', (0.5, 0.025, 0.36), (1.32, YB - 0.012, 1.72), LM.paint('B.corkm', '#d9a066', '#b07850'))
    for k, (dx, dz, c) in enumerate([(-0.15, 0.08, '#ffe066'), (0.0, 0.1, '#8fd3ff'), (0.14, 0.06, '#ff9d86'), (-0.08, -0.08, '#b6f0a0'), (0.12, -0.09, '#ffffff')]):
        box(f'B.note{k}', (0.11, 0.01, 0.1), (1.32 + dx, YB - 0.03, 1.72 + dz), LM.paint(f'B.notem{k}', c), rot=(0, 0.15 * (k % 3 - 1), 0), ink=False)
    frame_pic('B.ph1', (-0.02, YB - 0.015, 1.05), (0.22, 0.28), '#3fb6b0', '#fff3c4', accent='#ff8a73')
    frame_pic('B.ph2', (-0.02, YB - 0.015, 0.68), (0.2, 0.2), '#ffd34d', '#bfe3ff', accent='#56b870')
    poster('B.pbrand', (-2.3, YB - 0.01, 1.12), (0.52, 0.5), '#3b2a4a', 'STICKY\nTALES', '#ffd34d', tsize=0.1)
    # desk top clutter
    stack('B.dbk', 1.52, YB - 0.3, DZ + 0.025, 4, ['#4f7fe0', '#ff8a73', '#ffd34d', '#3fb6b0'], w=0.22, d=0.16)
    cyl('B.pcup', 0.04, 0.11, (0.3, YB - 0.5, DZ + 0.08), LM.paint('B.pcupm', '#4f7fe0'))
    for k, (dx, c) in enumerate([(-0.015, '#ffd34d'), (0.012, '#ff5a5a'), (0.0, '#3fb6b0')]):
        cyl(f'B.pen{k}', 0.007, 0.17, (0.3 + dx, YB - 0.5 + dx, DZ + 0.16), LM.paint(f'B.penm{k}', c), rot=(0.15 * (k - 1), 0.2 * (k - 1), 0))
    box('B.paper', (0.22, 0.3, 0.006), (0.55, YB - 0.52, DZ + 0.03), LM.paint('B.paperm', '#ffffff'), rot=(0, 0, 0.3))
    box('B.can', (0.01, 0.01, 0.01), (0, 0, -1), WHITE, ink=False).hide_render = True
    cyl('B.soda', 0.032, 0.12, (1.45, YB - 0.55, DZ + 0.085), LM.paint('B.sodam', '#e5483a'))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.018, location=(1.05, YB - 0.15, DZ + 0.12), rotation=(math.pi / 2, 0, 0.3))
    o = bpy.context.active_object; o.name = 'B.headph'; o.data.materials.append(LM.paint('B.hpm', '#2a2238')); _move(o)
    for k, c in enumerate(['#ffe066', '#ff9d86']):
        box(f'B.stick{k}', (0.07, 0.006, 0.07), (0.62 + k * 0.48, YB - 0.235, DZ + 0.62 - k * 0.04), LM.paint(f'B.stk{k}', c), ink=False)
    # floor: slippers, books, paper balls, laundry basket, sneaker, guitar-ish case
    for k, sx in enumerate((-1, 1)):
        box(f'B.slip{k}', (0.11, 0.24, 0.05), (0.95 + sx * 0.09, 0.05, 0.025), LM.paint('B.slipm', '#ff8a73', '#d9545e'), rot=(0, 0, 0.25 + 0.3 * k), bevel=0.04, seg=3)
    stack('B.fbk', 0.05, 0.35, 0.0, 3, ['#ffd34d', '#4f7fe0', '#b48ce8'], w=0.3, d=0.22, h=0.05, rz=0.4)
    for k, (x, y) in enumerate([(1.2, -0.1), (1.42, 0.35), (0.05, 0.05), (-0.5, 0.95)]):
        sph(f'B.pball{k}', 0.05, (x, y, 0.05), LM.paint('B.pballm', '#ffffff', '#c8c6dc'), scale=(1, 0.9, 0.85))
    cyl('B.basket', 0.24, 0.42, (-1.15, 1.75, 0.21), LM.paint_pattern('B.bsk', 'stripes', '#7fd3ff', '#5fb0e0', scale=0.06), r2=0.27)
    box('B.shirt', (0.4, 0.3, 0.06), (-1.13, 1.72, 0.43), LM.paint('B.shm', '#ffd34d'), rot=(0.3, 0.2, 0.5), bevel=0.04, seg=2)
    box('B.sneak', (0.13, 0.28, 0.1), (1.95, 0.75, 0.05), LM.paint('B.snm', '#ffffff', '#b8bcd8'), rot=(0, 0, 0.8), bevel=0.04, seg=3)
    plant('B.fgpl', 0.02, -0.98, 0.0, '#ff8a73', s=1.0)          # foreground edge object for the medium
    tube('B.lcord', [(0.6, 0.4, H), (0.6, 0.4, 2.42)], 0.008, LM.paint('R9.inkfill', '#2a2230'))
    cyl('B.lshade2', 0.26, 0.2, (0.6, 0.4, 2.32), LM.paint('B.lsh2', '#3fb6b0', '#2a7f9c'), r2=0.08)
    sph('B.lbulb2', 0.06, (0.6, 0.4, 2.2), LM.glow('B.bulb', '#fff4d6', 2.4))
    for k in range(9):   # pennant bunting along the top of the back wall
        x = -0.3 + k * 0.24
        cyl(f'B.flag{k}', 0.085, 0.01, (x, YB - 0.04, 2.47 - 0.04 * math.sin(k / 8 * math.pi)), LM.paint(f'B.flg{k % 3}', ['#ff8a73', '#ffd34d', '#4f7fe0'][k % 3]),
            rot=(math.pi / 2, 0, 0), verts=3).rotation_euler = (math.pi / 2, math.radians(90), 0)
    tube('B.bunt', [(-0.42 + q * 0.24, YB - 0.035, 2.55 - 0.04 * math.sin((q - 0.5) / 8 * math.pi)) for q in range(11)], 0.005, LM.paint('R9.inkfill', '#2a2230'))
    return dict(coll=C, mood='day', hero=(0.55, 0.72, 0), key_dir=(0.45, -0.75, 0.7),
                light=dict(key_energy=3.0, ambient=0.6),
                cams=dict(medium=dict(loc=(0.45, -1.35, 0.8), target=(0.6, 2.4, 1.08), lens=25),
                          close=dict(loc=(0.36, -0.42, 1.24), target=(0.6, 0.72, 1.12), lens=30),
                          high=dict(loc=(2.25, -1.75, 2.55), target=(-0.2, 1.1, 0.25), lens=19)))


# ======================================================================== 2. NIGHT STREET (night)
def night_street():
    """Deep-blue night street: shop row with warm windows, NOODLES sign, STICKY TALES sign, lamppost pool."""
    C = _setup('Street')
    YB = 2.2   # shop facades at y=YB, sidewalk y in [-0.6, YB], road y < -0.6
    walk = LM.paint_pattern('S.walk', 'tiles', '#6f78c8', '#4e5499', scale=0.5)
    box('S.walk', (16, YB + 0.6, 0.15), (0, (YB - 0.6) / 2, -0.075), walk, ink=False, shell=True)
    box('S.kerb', (16, 0.15, 0.17), (0, -0.67, -0.085), LM.paint('S.kerbm', '#8a90d8', '#5a5aa8'))
    box('S.road', (16, 6, 0.1), (0, -3.7, -0.2), LM.paint('S.roadm', '#3c3f86', '#2c2a6a'), ink=False, shell=True)
    for k in range(-6, 7):
        box(f'S.dash{k}', (0.7, 0.12, 0.01), (k * 1.3, -2.4, -0.145), LM.paint('S.dashm', '#e8e0a8', '#b0a878'), ink=False)
    sky = box('S.sky', (30, 0.1, 18), (0, 9.0, 6.0), LM.sky_gradient('S.skym', '#1e2a78', '#5a4fae', strength=1.0), ink=False, shell=True)
    sky.visible_shadow = False
    for k, (x, z) in enumerate([(-3.5, 6.0), (-1.2, 7.2), (1.4, 6.6), (3.6, 7.8), (-4.8, 8.4), (0.4, 8.8), (2.6, 9.5), (-2.4, 9.8), (5.2, 6.6)]):
        sph(f'S.star{k}', 0.06, (x, 8.9, z), LM.glow('S.starm', '#fff6c8', 2.0), ink=False)
    sph('S.moon', 0.55, (3.4, 8.8, 8.6), LM.glow('S.moonm', '#fff1b8', 1.5))
    # back skyline (flat painted silhouettes with lit windows)
    for k, (x, w, h, c) in enumerate([(-6.0, 2.2, 7.5, '#2e3a8e'), (-3.2, 1.8, 9.0, '#3a3296'), (3.6, 2.4, 8.2, '#2f3d92'), (6.2, 2.0, 9.6, '#3a3296')]):
        box(f'S.bg{k}', (w, 0.3, h), (x, 6.5, h / 2), LM.paint(f'S.bgm{k}', c, '#22226a'))
        for r in range(4):
            for q in range(2):
                box(f'S.bgw{k}{r}{q}', (0.3, 0.05, 0.4), (x - w / 4 + q * w / 2, 6.33, h - 1.2 - r * 1.3), LM.glow('S.bgwin', '#ffcf73', 1.0) if (r + q + k) % 3 else LM.paint('S.bgwoff', '#4a4aa8'))
    # shop row: 3 facades (teal noodle bar, purple bakery, plum books) each with door, big warm window, awning, sign
    shops = [(-3.3, 2.6, '#3a7fa8', '#ff6a6a', 'NOODLES'), (-0.6, 2.8, '#6a55b8', '#ffd34d', 'BAKERY'), (2.3, 3.0, '#a05a9e', '#5ad1c8', 'BOOKS')]
    warm = LM.glow('S.warm', '#ffc46b', 1.35); warm2 = LM.glow('S.warm2', '#ffe2a0', 1.2)
    trim = LM.paint('S.trim', '#b9bff0', '#7d80c8')
    for k, (cx, w, col, acc, word) in enumerate(shops):
        h = 4.5 + 0.5 * (k % 2)
        x0, x1 = cx - w / 2, cx + w / 2
        fac = LM.paint(f'S.fac{k}', col)
        holed(f'S.fac{k}', (w, 0.3, h), (cx, YB + 0.15, h / 2), fac,
              [((1.4, 1, 1.3), (cx - 0.35, YB, 1.25)), ((0.7, 1, 2.0), (cx + 0.85, YB, 1.0)),
               ((0.6, 1, 0.7), (cx - 0.6, YB, 3.6)), ((0.6, 1, 0.7), (cx + 0.6, YB, 3.6))], shell=False)
        box(f'S.int{k}', (w - 0.1, 0.05, h - 0.2), (cx, YB + 0.32, h / 2), warm, ink=False)
        frame_window(f'S.sw{k}', cx - 1.05, cx + 0.35, 0.6, 1.9, YB, trim, fw=0.08, cross=False)
        box(f'S.mul{k}', (0.05, 0.08, 1.3), (cx - 0.35, YB, 1.25), trim)
        for q, qx in enumerate((-0.6, 0.6)):
            frame_window(f'S.uw{k}{q}', cx + qx - 0.3, cx + qx + 0.3, 3.25, 3.95, YB, trim, fw=0.06)
        # door: frame + leaf with glass
        frame_window(f'S.dr{k}', cx + 0.5, cx + 1.2, 0.0, 2.0, YB, trim, fw=0.08, cross=False)
        box(f'S.door{k}', (0.62, 0.04, 1.94), (cx + 0.85, YB + 0.12, 0.97), LM.paint(f'S.doorm{k}', acc), ink=True)
        box(f'S.dglass{k}', (0.4, 0.03, 0.8), (cx + 0.85, YB + 0.09, 1.35), warm2)
        # striped awning
        aw = LM.paint_pattern(f'S.awn{k}', 'stripes', acc, '#fbf3ea', scale=0.18)
        box(f'S.awn{k}', (w * 0.92, 0.75, 0.08), (cx, YB - 0.35, 2.32), aw, rot=(math.radians(-22), 0, 0))
        box(f'S.awnv{k}', (w * 0.92, 0.04, 0.18), (cx, YB - 0.7, 2.12), aw)
        # sign board above awning
        box(f'S.sign{k}', (w * 0.9, 0.08, 0.6), (cx, YB - 0.05, 2.92), LM.paint(f'S.signm{k}', '#1c1c4e', '#14143a'))
        text(f'S.signt{k}', word, 0.36, (cx, YB - 0.1, 2.92), LM.glow(f'S.signg{k}', acc, 1.15), extrude=0.0)
        box(f'S.roof{k}', (w + 0.1, 0.45, 0.12), (cx, YB + 0.1, h + 0.06), trim)
        # window goods silhouettes
        for q in range(3):
            cyl(f'S.goods{k}{q}', 0.1, 0.22, (cx - 0.85 + q * 0.3, YB + 0.05, 0.75), LM.paint(f'S.gd{k}', '#d4553e' if k == 0 else '#f0a050'))
    # rooftop billboard: STICKY TALES (brand) on the bakery roof, readable from low and high cameras
    iron0 = LM.paint('S.iron', '#3a3a7a', '#24245a')
    for s_ in (-1, 1): box(f'S.bbleg{s_}', (0.06, 0.06, 0.7), (-0.6 + s_ * 0.9, YB + 0.3, 5.15), iron0)
    box('S.brand', (2.5, 0.1, 0.95), (-0.6, YB + 0.3, 5.9), LM.paint('S.brandm', '#ffd34d', '#e0a040'), bevel=0.02)
    box('S.brandf', (2.62, 0.08, 1.07), (-0.6, YB + 0.36, 5.9), LM.paint('S.brandfr', '#e2433f', '#a8203a'))
    text('S.brandt', 'STICKY TALES', 0.3, (-0.6, YB + 0.24, 5.9), LM.paint('S.brandtx', '#e2433f', '#a8203a'), extrude=0.01)
    for q in range(5): sph(f'S.bbulb{q}', 0.04, (-1.6 + q * 0.5, YB + 0.2, 6.42), LM.glow('S.bbul', '#fff1b8', 2.2))
    # lamppost with a warm glowing lantern + painted light pool (concentric discs)
    LX, LY = -1.95, -0.3
    iron = LM.paint('S.lamp', '#2f3c86', '#1f2660')
    cyl('S.lpbase', 0.12, 0.3, (LX, LY, 0.15), iron)
    cyl('S.lppost', 0.05, 3.2, (LX, LY, 1.7), iron)
    cyl('S.lphead', 0.18, 0.12, (LX, LY, 3.3), iron)
    cyl('S.lpglass', 0.15, 0.4, (LX, LY, 3.06), LM.glow('S.lglow', '#ffd98a', 2.6), r2=0.11)
    cyl('S.lpcap', 0.22, 0.14, (LX, LY, 3.38), iron, r2=0.05)
    for k, (r, c) in enumerate([(2.2, '#8b80c8'), (1.5, '#b39ac4'), (0.85, '#e0b8a8')]):
        disc(f'S.pool{k}', r, (LX + 0.2, LY + 0.5, 0.004 + 0.002 * k), LM.paint(f'S.poolm{k}', c, '#6a5aa8'), sx=1.0, sy=0.55)
    core.point('S.lampL', (LX, LY, 2.9), energy=220, color=(1, 0.82, 0.55), radius=0.15, coll=C)
    # bench, bin, bus stop, hydrant, plant boxes, bicycle hint
    wood = LM.paint('S.bench', '#d98a5a', '#9a4e5a')
    box('S.bseat', (1.4, 0.42, 0.06), (1.45, 0.9, 0.46), wood)
    box('S.bback', (1.4, 0.06, 0.35), (1.45, 1.12, 0.78), wood)
    for s in (-1, 1):
        box(f'S.bleg{s}', (0.06, 0.4, 0.44), (1.45 + s * 0.62, 0.92, 0.22), iron)
    cyl('S.bin', 0.2, 0.62, (-2.9, 0.5, 0.31), LM.paint('S.binm', '#3fae8c', '#2a6a8a'))
    cyl('S.binlid', 0.23, 0.07, (-2.9, 0.5, 0.65), LM.paint('S.binl', '#2f8a7a', '#1f5470'))
    # bus stop: pole + round sign + shelter roof at the right
    cyl('S.bspole', 0.035, 2.5, (2.75, -0.35, 1.25), LM.paint('S.bsp', '#c8cdf0', '#8a8ad0'))
    cyl('S.bssign', 0.28, 0.05, (2.75, -0.38, 2.45), LM.paint('S.bss', '#ff6a6a', '#c24a6a'), rot=(math.pi / 2, 0, 0))
    text('S.bst', 'BUS', 0.17, (2.75, -0.42, 2.45), LM.paint('S.white', '#ffffff'), extrude=0.0)
    box('S.shroof', (2.3, 1.15, 0.08), (1.45, 0.75, 2.4), LM.paint('S.shr', '#5ad1c8', '#3a8aa8'))
    for s in (-1, 1): cyl(f'S.shp{s}', 0.04, 2.4, (1.45 + s * 1.08, 0.3, 1.2), LM.paint('S.bsp', '#c8cdf0'))
    box('S.shadfr', (1.36, 0.05, 1.06), (1.45, 1.32, 1.5), LM.paint('S.bsp', '#c8cdf0'))
    box('S.shad', (1.26, 0.04, 0.96), (1.45, 1.29, 1.5), LM.glow('S.adm', '#ffd34d', 1.0), ink=False)
    text('S.adt', 'STICKY\nTALES', 0.2, (1.45, 1.26, 1.5), LM.paint('S.adtx', '#e2433f', '#a8203a'), extrude=0.0)
    box('S.timet', (0.36, 0.03, 0.5), (2.75, -0.39, 1.55), LM.paint('S.white', '#ffffff'))
    for q in range(5): box(f'S.timel{q}', (0.26, 0.01, 0.025), (2.75, -0.41, 1.72 - q * 0.08), LM.paint('S.tl', '#4e5499'), ink=False)
    # r2 street dressing: newspaper box, crates, flyers, cones, scooter-ish, cat, puddle, outside table
    box('S.news', (0.38, 0.32, 0.75), (-0.05, 1.55, 0.375), LM.paint('S.newsm', '#e2433f', '#a8203a'), bevel=0.02)
    box('S.newsw', (0.28, 0.02, 0.22), (-0.05, 1.38, 0.55), LM.glow('S.newsg', '#fff1d0', 0.9), ink=False)
    for k, (x, y, c) in enumerate([(3.15, 1.65, '#d98a5a'), (3.15, 1.65, '#c97a4a'), (3.55, 1.7, '#d98a5a')]):
        box(f'S.crate{k}', (0.4, 0.35, 0.3), (x, y, 0.15 + (0.3 if k == 1 else 0)), LM.paint(f'S.cr{k}', c, '#8a4e4a'), rot=(0, 0, 0.1 * k))
    for k in range(3): sph(f'S.apple{k}', 0.06, (3.05 + k * 0.1, 1.62, 0.66), LM.paint('S.appm', '#ff5a5a', '#b23a6a'))
    for k, (x, z, c) in enumerate([(-1.45, 1.55, '#ffd34d'), (-1.15, 1.35, '#5ad1c8'), (0.55, 1.55, '#ff9ac8'), (3.3, 1.2, '#ffe066')]):
        box(f'S.flyer{k}', (0.24, 0.015, 0.32), (x, YB - 0.01, z), LM.paint(f'S.fl{k}', c), rot=(0, 0.08 * (k - 1.5), 0))
    for k, (x, y) in enumerate([(-0.75, -0.45), (3.45, -0.45)]):
        cyl(f'S.cone{k}', 0.12, 0.38, (x, y, 0.19), LM.paint('S.conem', '#ff8a3d', '#c8543a'), r2=0.025)
        box(f'S.coneb{k}', (0.28, 0.28, 0.03), (x, y, 0.015), LM.paint('S.conem', '#ff8a3d'))
    sph('S.cat', 0.13, (0.95, 0.9, 0.6), LM.paint('S.catm', '#5a4a7a', '#3a2e58'), scale=(1.3, 0.8, 0.8))
    sph('S.cath', 0.09, (0.8, 0.88, 0.7), LM.paint('S.catm', '#5a4a7a'))
    for k, dx in enumerate((-0.04, 0.04)): cyl(f'S.ear{k}', 0.03, 0.06, (0.8 + dx, 0.88, 0.79), LM.paint('S.catm', '#5a4a7a'), r2=0.0)
    disc('S.puddle', 0.35, (0.0, -0.95, 0.003), LM.paint('S.pudm', '#8f9be8', '#6a74c8'), sx=1.4, sy=0.6)
    cyl('S.ttop', 0.3, 0.04, (-2.45, 1.55, 0.74), LM.paint('S.white', '#ffffff')); cyl('S.tpost', 0.03, 0.72, (-2.45, 1.55, 0.37), iron)
    mugp('S.tmug', (-2.4, 1.5, 0.76), '#ffd34d')
    cyl('S.hyd', 0.1, 0.45, (-3.3, -0.35, 0.22), LM.paint('S.hydm', '#ff6a6a', '#b23a6a'))
    sph('S.hydt', 0.11, (-3.3, -0.35, 0.46), LM.paint('S.hydm', '#ff6a6a'))
    for k, x in enumerate((-4.4, -2.6)):
        box(f'S.pbox{k}', (0.7, 0.28, 0.3), (x, YB - 0.25, 0.15), LM.paint('S.pboxm', '#d98a5a'))
        for q in range(3): sph(f'S.pbush{k}{q}', 0.17, (x - 0.22 + q * 0.22, YB - 0.25, 0.4), LM.paint('S.bush', '#4cb86a', '#2a6a7a'))
    # cat on the bench + cups: small storytelling props
    box('S.cup', (0.08, 0.08, 0.11), (1.85, 0.85, 0.545), LM.paint('S.cupm', '#fff3e0'))
    box('S.bag', (0.3, 0.16, 0.26), (2.05, 0.88, 0.62), LM.paint('S.bagm', '#5ad1c8', '#2a8a9a'), bevel=0.04, seg=2)
    cyl('S.fgbin', 0.22, 0.7, (1.25, -1.15, 0.35), LM.paint('S.binm', '#3fae8c', '#2a6a8a'))      # foreground edge object
    cyl('S.fgbinl', 0.25, 0.07, (1.25, -1.15, 0.72), LM.paint('S.binl', '#2f8a7a', '#1f5470'))
    core.point('S.adL', (1.45, 0.9, 1.6), energy=40, color=(1, 0.85, 0.5), radius=0.2, coll=C)
    return dict(coll=C, mood='night', hero=(0.2, 0.1, 0), key_dir=(0.35, -0.8, 0.5),
                light=dict(key_energy=1.6, ambient=0.3, ambient_col='#6f74d8'),
                cams=dict(medium=dict(loc=(0.5, -2.45, 0.8), target=(0.7, 2.2, 1.45), lens=24),
                          close=dict(loc=(0.12, -1.0, 1.28), target=(0.25, 0.1, 1.2), lens=30),
                          high=dict(loc=(0.4, -4.6, 5.2), target=(0.2, 1.4, 1.6), lens=20)))


# ======================================================================== 3. CAFE (day)
def cafe():
    """Small cafe: peach walls, teal counter, terracotta/cream 45-degree checker, menu board, pendants, plants."""
    C = _setup('Cafe')
    XL, XR, YB, YF, H = -2.8, 2.8, 2.3, -3.6, 2.8
    wall = LM.paint('C.wall', '#ffcfb0', '#e89a88')
    teal = LM.paint('C.teal', '#2fb3a8', '#20708e')
    cream = LM.paint('C.cream', '#fff6e6', '#d6c6d6')
    trim = LM.paint('C.trim', '#fffaf2', '#cdc4da')
    box('C.floor', (XR - XL, YB - YF, 0.1), (0, (YB + YF) / 2, -0.05), LM.paint_checker('C.floor', '#e9876a', '#fff2df', tile=0.5, rot_deg=45), ink=False, shell=True)
    box('C.ceil', (XR - XL, YB - YF, 0.1), (0, (YB + YF) / 2, H + 0.05), LM.paint('C.ceilm', '#f9dcc6', '#eec2b2'), ink=False, shell=True)
    # back wall with a serving hatch (kitchen behind) on the right; left wall with a big shop window
    holed('C.wback', (XR - XL, 0.2, H), (0, YB + 0.1, H / 2), wall, [((1.1, 1, 0.75), (1.55, YB, 1.55))])
    box('C.kitchen', (1.3, 0.05, 1.0), (1.55, YB + 0.6, 1.55), LM.paint('C.kit', '#bfe7e2', '#7fb0c8'), ink=False)
    box('C.pot', (0.3, 0.2, 0.22), (1.35, YB + 0.5, 1.3), LM.paint('C.steel', '#dfe5f0', '#9aa4c4'))
    frame_window('C.hatch', 1.0, 2.1, 1.175, 1.925, YB, trim, cross=False)
    holed('C.wl', (0.2, YB - YF, H), (XL - 0.1, (YB + YF) / 2, H / 2), wall, [((1, 2.0, 1.4), (XL, -0.6, 1.45))])
    box('C.wr', (0.2, YB - YF, H), (XR + 0.1, (YB + YF) / 2, H / 2), wall, ink=False, shell=True)
    box('C.skyL', (0.02, 3.0, 2.2), (XL - 0.9, -0.6, 1.6), LM.sky_gradient('C.skym', '#78b8f2', '#d8eeff'), ink=False)
    box('C.across', (0.02, 2.4, 0.9), (XL - 0.8, -0.6, 1.0), LM.glow('C.acr', '#f6b9c4', 1.0))
    for z in (0.75, 2.15):
        box(f'C.lwz{z}', (0.14, 2.06, 0.07), (XL, -0.6, z), trim)
    for y in (-1.6, -0.6, 0.4):
        box(f'C.lwy{y}', (0.14, 0.07, 1.47), (XL, y, 1.45), trim)
    box('C.lsill', (0.25, 2.2, 0.05), (XL + 0.08, -0.6, 0.72), trim)
    text('C.wword', 'OPEN', 0.22, (XL + 0.04, -0.6, 1.9), LM.glow('C.neon', '#ff5f8a', 2.0), rot=(math.pi / 2, 0, -math.pi / 2))
    # wainscot (teal lower wall with panel insets) on the back wall
    box('C.wain', (XR - XL, 0.04, 0.95), (0, YB - 0.02, 0.475), teal, shell=True)
    for k in range(6):
        box(f'C.wpan{k}', (0.7, 0.03, 0.6), (XL + 0.5 + k * 0.92, YB - 0.05, 0.47), teal)
    box('C.wcap', (XR - XL, 0.07, 0.05), (0, YB - 0.035, 0.97), trim)
    for nm, sz, lc in (('C.crB', (XR - XL, 0.07, 0.09), (0, YB - 0.035, H - 0.045)), ('C.crR', (0.07, YB - YF, 0.09), (XR - 0.035, (YB + YF) / 2, H - 0.045)),
                       ('C.crL', (0.07, YB - YF, 0.09), (XL + 0.035, (YB + YF) / 2, H - 0.045)), ('C.bsR', (0.03, YB - YF, 0.1), (XR - 0.015, (YB + YF) / 2, 0.05))):
        box(nm, sz, lc, trim, shell=True)
    # counter: teal front with raised panels, cream top, register, espresso machine, cake dome, cups
    CX0, CX1, CY = -0.6, 2.4, 1.15
    box('C.counter', (CX1 - CX0, 0.6, 0.98), ((CX0 + CX1) / 2, CY, 0.49), teal)
    for k in range(4):
        box(f'C.cpan{k}', (0.6, 0.03, 0.62), (CX0 + 0.38 + k * 0.74, CY - 0.31, 0.5), LM.paint('C.teal2', '#46c4b8', '#24788e'))
    box('C.ctop', (CX1 - CX0 + 0.1, 0.7, 0.06), ((CX0 + CX1) / 2, CY, 1.01), cream)
    box('C.kick', (CX1 - CX0, 0.55, 0.08), ((CX0 + CX1) / 2, CY + 0.04, 0.04), LM.paint('C.kickm', '#1f6f80'))
    red = LM.paint('C.red', '#ef5b57', '#b2385e')
    box('C.esp', (0.55, 0.36, 0.42), (1.75, CY + 0.08, 1.25), red, bevel=0.04, seg=3)
    box('C.espt', (0.45, 0.3, 0.06), (1.75, CY + 0.08, 1.49), LM.paint('C.steel', '#dfe5f0'))
    for s in (-1, 1):
        cyl(f'C.group{s}', 0.05, 0.08, (1.75 + s * 0.13, CY - 0.12, 1.16), LM.paint('C.steel', '#dfe5f0'))
        cyl(f'C.ecup{s}', 0.035, 0.06, (1.75 + s * 0.13, CY - 0.15, 1.07), cream)
    cyl('C.gauge', 0.05, 0.02, (1.75, CY - 0.11, 1.38), cream, rot=(math.pi / 2, 0, 0))
    box('C.reg', (0.36, 0.3, 0.2), (0.3, CY + 0.05, 1.14), LM.paint('C.regm', '#ffd34d', '#e09a40'), bevel=0.03)
    box('C.regs', (0.26, 0.04, 0.14), (0.3, CY + 0.1, 1.33), LM.glow('C.regg', '#9ff0e0', 1.0), rot=(math.radians(-20), 0, 0))
    cyl('C.stand', 0.16, 0.03, (2.24, CY - 0.17, 1.06), cream)
    cyl('C.cake', 0.12, 0.12, (2.24, CY - 0.17, 1.135), LM.paint('C.cakem', '#ffb3c6', '#d8789e'))
    sph('C.cherry', 0.03, (2.24, CY - 0.17, 1.22), red)
    sph('C.dome', 0.2, (2.24, CY - 0.17, 1.1), LM.paint('C.glass', '#e8f6fb', '#b8cce0'), scale=(1, 1, 1.05)).hide_render = True
    for k in range(3):
        cyl(f'C.cupst{k}', 0.05, 0.09, (2.2, CY + 0.15, 1.09 + k * 0.09), cream)
    # menu board above the counter with big words
    box('C.menu', (1.9, 0.06, 0.72), (0.9, YB - 0.04, 2.38), LM.paint('C.menum', '#2f6f73', '#1f4a66'))
    box('C.menuf', (2.0, 0.04, 0.82), (0.9, YB - 0.02, 2.38), LM.paint('C.oak', '#f1c48c', '#c98c62'))
    for k, (w, p) in enumerate([('COFFEE', '3'), ('CAKE', '4')]):
        text(f'C.mw{k}', w, 0.22, (0.62, YB - 0.08, 2.53 - k * 0.3), LM.paint('C.chalk', '#fff6e6'), extrude=0.0)
        text(f'C.mp{k}', p, 0.24, (1.6, YB - 0.08, 2.53 - k * 0.3), LM.paint('C.chalky', '#ffd34d'), extrude=0.0)
    # pendant lamps (mustard cones) x3
    for k, x in enumerate((-0.75, 2.45)):   # r2: kept clear of the menu words
        tube(f'C.pcord{k}', [(x, CY, H), (x, CY, 2.05)], 0.008, LM.paint('R9.inkfill', '#2a2230'))
        cyl(f'C.pshade{k}', 0.24, 0.22, (x, CY - 0.05, 1.95), LM.paint('C.mustard', '#f6c445', '#d98a3a'), r2=0.07)
        sph(f'C.pbulb{k}', 0.06, (x, CY - 0.05, 1.83), LM.glow('C.bulb', '#fff4d6', 2.6))
    core.point('C.pl', (0.9, CY - 0.05, 1.7), energy=60, color=(1, 0.9, 0.75), radius=0.1, coll=C)
    # table + 2 chairs in front left, plants, wall clock, picture, hanging plant, sign
    box('C.ttop', (0.75, 0.75, 0.05), (-1.6, -0.3, 0.74), cream, bevel=0.01)
    cyl('C.tpost', 0.04, 0.72, (-1.6, -0.3, 0.37), teal)
    cyl('C.tfoot', 0.25, 0.03, (-1.6, -0.3, 0.015), teal)
    for s in (-1, 1):
        box(f'C.chs{s}', (0.42, 0.42, 0.05), (-1.6 + s * 0.62, -0.3, 0.46), red, bevel=0.015)
        box(f'C.chb{s}', (0.05, 0.42, 0.45), (-1.6 + s * 0.83, -0.3, 0.72), red, bevel=0.015)
        for d in (-1, 1):
            for e in (-1, 1):
                cyl(f'C.chl{s}{d}{e}', 0.018, 0.44, (-1.6 + s * 0.62 + d * 0.17, -0.3 + e * 0.17, 0.22), LM.paint('C.leg', '#f6c445'))
    cyl('C.tcup', 0.05, 0.08, (-1.5, -0.35, 0.8), cream)
    cyl('C.tsauce', 0.09, 0.012, (-1.5, -0.35, 0.77), cream)
    box('C.donut_plate', (0.01, 0.01, 0.01), (-1.75, -0.2, 0.77), cream, ink=False).hide_render = True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.03, location=(-1.75, -0.2, 0.795))
    d = bpy.context.active_object; d.name = 'C.donut'; d.data.materials.append(LM.paint('C.donutm', '#ff8fb8', '#c8608e')); _move(d)
    plant('C.pl1', -2.3, 1.8, 0.0, '#ef5b57', s=1.4)
    plant('C.pl2', 2.45, 1.8, 1.04, '#ffffff', s=0.55, pot_h=0.25)
    clock('C.clock', (-1.0, YB - 0.03, 2.05), 0.22, '#2fb3a8')
    box('C.pic', (0.5, 0.03, 0.38), (-1.9, YB - 0.02, 1.95), LM.paint('C.picf', '#ef5b57'))
    box('C.picin', (0.4, 0.02, 0.28), (-1.9, YB - 0.04, 1.95), LM.paint('C.picm', '#fff1c8'), ink=False)
    cyl('C.piccup', 0.06, 0.1, (-1.9, YB - 0.06, 1.93), LM.paint('C.teal2', '#46c4b8'), rot=(math.pi / 2, 0, 0))
    # hanging plant in the window corner
    tube('C.hang', [(-2.3, 0.6, H), (-2.3, 0.6, 2.2)], 0.006, LM.paint('R9.inkfill', '#2a2230'))
    sph('C.hpot', 0.14, (-2.3, 0.6, 2.12), LM.paint('C.hpotm', '#fff6e6'), scale=(1, 1, 0.8))
    for k in range(4):
        sph(f'C.vine{k}', 0.07, (-2.3 + 0.1 * math.cos(k * 1.7), 0.6 + 0.1 * math.sin(k * 1.7), 1.98 - k * 0.12), LM.paint('C.leaf', '#56b870', '#2a7a6a'), scale=(1, 0.5, 1.2))
    # brand: STICKY TALES chalk sign on an A-frame by the door
    AX, AY, AR = 0.5, 0.25, math.radians(-4)
    fw_ = Vector((math.sin(AR), -math.cos(AR), 0)) * 0.0
    box('C.aframe', (0.78, 0.05, 0.98), (AX, AY, 0.48), LM.paint('C.oak', '#f1c48c'), rot=(math.radians(10), 0, AR))
    box('C.abd', (0.68, 0.03, 0.8), (AX, AY - 0.03, 0.5), LM.paint('C.menum', '#2f6f73'), rot=(math.radians(10), 0, AR))
    text('C.abt', 'STICKY\nTALES', 0.15, (AX, AY - 0.065, 0.56), LM.paint('C.chalky', '#ffd34d'), rot=(math.radians(100), 0, AR), extrude=0.0)
    for k in range(3): box(f'C.abln{k}', (0.4, 0.01, 0.02), (AX, AY - 0.085 + k * 0.012, 0.26 - k * 0.06), LM.paint('C.chalk', '#fff6e6'), rot=(math.radians(10), 0, AR), ink=False)
    # ---- r2 dressing: back-wall shelves with jars/mugs, pictures, pastry case, napkins, tip jar, floor props
    box('C.shelfL', (0.95, 0.2, 0.04), (-0.15, YB - 0.1, 1.62), LM.paint('C.oak', '#f1c48c'))
    jc = ['#ef5b57', '#ffd34d', '#46c4b8', '#fff6e6', '#ff9ac8']
    for k in range(6):
        if k % 2: mugp(f'C.smug{k}', (-0.55 + k * 0.16, YB - 0.1, 1.64), jc[k % 5], r=0.04, h=0.08)
        else:
            cyl(f'C.jar{k}', 0.05, 0.16, (-0.55 + k * 0.16, YB - 0.1, 1.72), LM.paint('C.glass2', '#e8f6fb', '#b8cce0'))
            cyl(f'C.jarl{k}', 0.052, 0.03, (-0.55 + k * 0.16, YB - 0.1, 1.815), LM.paint(f'C.jl{k}', jc[k % 5]))
            sph(f'C.bean{k}', 0.04, (-0.55 + k * 0.16, YB - 0.1, 1.69), LM.paint('C.beanm', '#8a4e2a'), scale=(1, 1, 0.8), ink=False)
    box('C.shelfL2', (0.95, 0.2, 0.04), (-0.15, YB - 0.1, 1.25), LM.paint('C.oak', '#f1c48c'))
    for k in range(4): cyl(f'C.bot{k}', 0.035, 0.22, (-0.5 + k * 0.22, YB - 0.1, 1.38), LM.paint(f'C.botm{k}', ['#a8203a', '#f6c445', '#46c4b8', '#ef5b57'][k]))
    frame_pic('C.fp1', (2.45, YB - 0.015, 2.1), (0.3, 0.38), '#ef5b57', '#fff1c8', accent='#46c4b8')
    frame_pic('C.fp2', (-1.95, YB - 0.015, 1.35), (0.34, 0.26), '#2fb3a8', '#ffe6d0', accent='#ef5b57')
    # pastry case on the counter (left): glass box with donuts + croissants
    box('C.pcase', (0.6, 0.4, 0.3), (-0.25, CY - 0.05, 1.19), LM.paint('C.glass', '#e8f6fb', '#b8cce0'), ink=True)
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.025, location=(-0.43 + k * 0.17, CY - 0.12, 1.365))
        d = bpy.context.active_object; d.name = f'C.pd{k}'; d.data.materials.append(LM.paint('C.donutm', '#ff8fb8', '#c8608e')); _move(d)
        sph(f'C.cro{k}', 0.05, (-0.36 + k * 0.17, CY + 0.02, 1.375), LM.paint('C.crom', '#f2b05a', '#c87a3a'), scale=(1.5, 0.8, 0.6))
    cyl('C.tip', 0.06, 0.14, (0.55, CY - 0.2, 1.11), LM.paint('C.glass2', '#e8f6fb'))
    box('C.napk', (0.12, 0.08, 0.1), (0.75, CY - 0.2, 1.09), LM.paint('C.white2', '#ffffff'))
    for k in range(3): mugp(f'C.cm{k}', (1.2 + k * 0.13, CY - 0.18, 1.04), ['#ef5b57', '#ffd34d', '#46c4b8'][k], r=0.035, h=0.07)
    # floor: bag, crate of bread, umbrella stand, big plant foreground
    box('C.fbag', (0.32, 0.2, 0.3), (2.15, 0.15, 0.15), LM.paint('C.fbagm', '#ffd34d', '#d9a03a'), bevel=0.06, seg=3)
    cyl('C.umb', 0.12, 0.45, (-0.75, 0.3, 0.225), LM.paint('C.umbm', '#ef5b57'))
    tube('C.umbs', [(-0.73, 0.3, 0.3), (-0.7, 0.32, 0.85)], 0.018, LM.paint('C.umbs', '#4f7fe0'))
    box('C.crate', (0.45, 0.32, 0.25), (-0.95, 1.6, 0.125), LM.paint('C.cratem', '#d98a5a', '#9a4e5a'))
    for k in range(3): sph(f'C.bread{k}', 0.09, (-1.1 + k * 0.15, 1.6, 0.28), LM.paint('C.crom', '#f2b05a'), scale=(1.4, 0.7, 0.6))
    plant('C.fgpl', 2.55, 0.1, 0.0, '#2fb3a8', s=1.1)
    box('C.plat', (2.6, 0.75, 0.22), (0.9, 1.88, 0.11), LM.paint('C.kickm', '#1f6f80'), ink=False)   # duckboard behind the counter
    tube('C.pfcord', [(0.3, -0.25, H), (0.3, -0.25, 2.55)], 0.008, LM.paint('R9.inkfill', '#2a2230'))
    cyl('C.pfshade', 0.26, 0.22, (0.3, -0.25, 2.45), LM.paint('C.mustard', '#f6c445', '#d98a3a'), r2=0.08)
    sph('C.pfbulb', 0.06, (0.3, -0.25, 2.33), LM.glow('C.bulb', '#fff4d6', 2.6))
    sp = core.spot('C.winpatch', (XL - 1.5, -0.8, 2.8), (0, 0, 0), energy=650, color=(1, 0.97, 0.9), size_deg=36, coll=C)
    sp.data.spot_blend = 0.6; sp.data.shadow_soft_size = 0.4
    sp.rotation_euler = (Vector((-0.8, -0.6, 0)) - sp.location).to_track_quat('-Z', 'Y').to_euler()
    return dict(coll=C, mood='day', hero=(1.55, 0.5, -10), chef=(1.0, 1.75, 0, 0.22), key_dir=(-0.5, -0.7, 0.75),
                light=dict(key_energy=3.0, ambient=0.6),
                cams=dict(medium=dict(loc=(0.85, -1.85, 0.85), target=(0.85, 2.3, 1.3), lens=24),
                          close=dict(loc=(1.3, -0.55, 1.25), target=(1.5, 0.5, 1.15), lens=30),
                          top=dict(loc=(0.6, -1.2, 4.3), target=(0.45, 0.5, 0.0), lens=20, hide=('C.ceil', 'C.pcord0', 'C.pcord1', 'C.hang', 'C.pfcord', 'C.pfshade', 'C.pfbulb'))))


# ======================================================================== shared finish
def finish(spot, width_px=1080, bloom=0.3):
    """Light rig + shadowless shell + ink (hull + Freestyle scaled to resolution) + grade for one location."""
    for o in spot['coll'].all_objects:
        if o.get(SHELL): o.visible_shadow = False
    key = LM.light_rig(key_dir=spot['key_dir'], **spot['light'])
    n = LM.ink([spot['coll']], width=0.02, crease_px=1.4 * width_px / 540)
    tc = bpy.data.collections.get(spot['coll'].name + '.Text')
    if tc is not None:   # r2: letters never get Freestyle lines (muddy signs)
        ls = bpy.context.scene.view_layers[0].freestyle_settings.linesets[0]
        ls.select_by_collection = True; ls.collection = tc; ls.collection_negation = 'EXCLUSIVE'
    LM.grade(bloom=bloom, threshold=1.2)
    return key, n


def camera(spec, name='Cam'):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name)); bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = spec.get('lens', 18); cam.data.sensor_width = 36; cam.data.sensor_fit = 'AUTO'; cam.data.clip_start = 0.05
    cam.data.clip_end = 60
    for o in bpy.data.objects:   # cutaway: hide the ceiling etc. for top-down spots, restore for others
        if o.get('_cut'): o.hide_render = False; o['_cut'] = 0
    for n in spec.get('hide', ()):
        o = bpy.data.objects.get(n)
        if o and not o.hide_render: o.hide_render = True; o['_cut'] = 1
    cam.location = spec['loc']
    d = Vector(spec['target']) - Vector(spec['loc'])
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam
