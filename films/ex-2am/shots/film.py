"""ex-2am: "It's 2 AM. You're typing a message to your ex" (42.6 s, 1278 frames).

One script, seven shots; the shot is chosen from the frame range (renderq contract):
  Blender -b -P films/ex-2am/shots/film.py -- --preset preview --anim --start 1 --end 126 --out films/ex-2am/frames/s1
  Blender -b -P films/ex-2am/shots/film.py -- --preset preview --stills 1,60,100 --out /tmp/x        (Blender frames)
Blender frame f = film frame (timing.json, 0-based) + 1.  t = film frame / 30.

S1 [0,126)    L1-2   bedroom: 2:00 clock, tired hero, thumb near SEND, over-shoulder on the draft "hey u up?"
S2 [126,231)  L3     bedroom push-in: WEAK? note slapped on his forehead, peeled off, BRAIN note
S3 [231,501)  L4-5   brain-scan lab: participant sees EX photo, REWARD/CRAVING light, ADDICTION-LIKE meter fills
S4 [501,641)  L6-7   bedroom: phone face-down, reach again, glance at 2:00, sleepy nod
S5 [641,865)  L8-9   BRAIN HQ: sleepy DON'T DO IT guard vs loud CRAVE guy, tug-of-war over the SEND phone
S6 [865,1023) L10-11 bedroom -> doorway -> living room: phone on the charger, MUTE story, DELETE number, walks back
S7 [1023,1278) L12-13 roommate's room: phone in reach with the EX story; hero takes it after MUTE
"""
import sys, os, math, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(FILM, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'templates', 'blender')); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
from lib import core, materials as M, library as LIB, camera as C, props as P, cast as CA, ink as INK, bean as B
import sets as SETS
import exkit as X
from exkit import K, sm, Actor, Phone, VIS

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--preset', default='preview'); ap.add_argument('--anim', action='store_true')
ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=1)
ap.add_argument('--out', default=os.path.join(FILM, 'review', 'stills')); ap.add_argument('--stills', default='')
ap.add_argument('--tag', default='v1'); ap.add_argument('--save', default=''); ap.add_argument('--shot', type=int, default=0)
ap.add_argument('--width', type=int, default=0); ap.add_argument('--brand', action='store_true')
ap.add_argument('--overlap', default='')
a = ap.parse_args(argv)

FPS, TOTAL = 30, 1278
SHOTS = [(1, 0, 126), (2, 126, 231), (3, 231, 501), (4, 501, 641), (5, 641, 865), (6, 865, 1023), (7, 1023, 1278)]
T0 = time.time()


def shot_for(bf):
    ff = bf - 1
    for sid, s0, s1 in SHOTS:
        if s0 <= ff < s1: return sid
    return SHOTS[-1][0]


req = [int(x) for x in a.stills.split(',') if x] if a.stills else list(range(a.start, a.end + 1))
SID = a.shot or shot_for(req[0])
_, SA, SB = SHOTS[SID - 1]
assert all(SA <= f - 1 < SB for f in req), f'frames {req[0]}..{req[-1]} span more than shot {SID}'
FR = range(SA, SB)                         # film frames of this shot

s = core.reset_scene()
PR = core.preset(a.preset, FPS, TOTAL, width=a.width or None)
PROPS = core.collection('ExProps')
BEANS = {}
_cast0 = CA.cast
def _cast_reg(name, *aa, **kk):
    b_ = _cast0(name, *aa, **kk); BEANS[name] = b_; return b_
CA.cast = _cast_reg


def bf(ff): return ff + 1


def T(ff): return ff / FPS


def face_yaw(src, dst):
    """rot_z so an object whose front is -Y faces from src toward dst (xy)."""
    d = Vector(dst) - Vector(src)
    return math.atan2(d.x, -d.y)


def q_face(direction, up=(0, 0, 1)):
    """quaternion turning local -Y toward direction (local +Z kept up)."""
    return Vector(direction).normalized().to_track_quat('-Y', 'Z')


def key_world(o, f, loc, quat):
    o.rotation_mode = 'QUATERNION'
    o.location = loc; o.rotation_quaternion = quat
    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)


def cone(name, r1, r2, h, mat, parent=None, coll=None, seg=32):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); core.link(o, coll); me.materials.append(mat)
    if parent: o.parent = parent
    return o


def blob(name, size, loc, mat, coll=None, parent=None, seg=32):
    o = B._sphere(name, 1.0, loc=loc, scale=size, mat=mat, coll=coll, parent=parent, seg=seg, ring=seg // 2)
    return o

# ================================================================== cast

def make_hero():
    h = CA.cast('Hero', 'casual', hair='crop', hair_color='#2a1a12', expression='flat', coll=core.collection('Cast'),
                overrides=dict(tee='#f2a33a', outer='#3b3f8f', outer_print=None, brand_text='STICKY\nTALES',
                               brand_color='#1d1a26', pants='#2c3550', shoe='#e8e4dc'))
    # open the hoodie wider so the full STICKY TALES print reads (one garment + open outer layer)
    me = h.outer.data; bm = bmesh.new(); bm.from_mesh(me)
    kill = [f for f in bm.faces if (lambda c: c.y < -0.12 and abs(c.x) < 0.66 and c.z > -0.75)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
    h.brand.location.y -= 0.014; h.brand.scale = (0.92,) * 3
    return h

# ================================================================== sets

DOOR = dict(x=-3.05, y=1.4, w=1.4, h=2.15)


def bedroom(kind='hero'):
    """kind hero: blue bedroom + doorway on the left wall into a lamp-lit living room (charging table).
    kind friend: roommate's room, rust bedding, mauve walls."""
    if kind == 'hero':
        S = SETS.bedroom_night(wall='#2d3a6b', bed='#3fa7d6')
    else:
        S = SETS.bedroom_night(wall='#5a3a5e', bed='#c8562e', coll_name='Bedroom')
    c = S['coll']
    # bean legs are short: lower the bed (and its nightstand items) so sitting on it reads as sitting
    BS = 0.5
    bed = bpy.data.objects['BR.bed']; bed.scale.z = BS
    for o in list(bpy.data.objects):
        if o.parent is None and ('lampSquareTable' in o.name or 'lampRoundTable' in o.name or o.name in ('BR.lamp',)):
            o.location.z -= 0.6 * (1 - BS)
    if 'BR.clock' in bpy.data.objects: bpy.data.objects['BR.clock'].hide_render = True
    # my LED alarm clock on a small bedside cabinet at the foot-left of the bed (readable 2:00)
    cab = LIB.import_model('furn.cabinetBedDrawer', location=(0.0, 2.45, 0), rotation=(0, 0, 0), scale=1.7, coll=PROPS)
    lo, hi = LIB.bounds(cab); top = hi.z
    cg = bpy.data.objects.new('Clock', None); core.link(cg, PROPS); cg.location = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, top)
    cg.rotation_euler = (0, 0, math.radians(-12))
    P.box('Clock.body', (0.36, 0.14, 0.17), (0, 0, 0.085), M.principled('Clock.bm', '#15161c', rough=0.25, coat=0.8), cg, PROPS, bevel=0.03)
    P.box('Clock.face', (0.31, 0.01, 0.12), (0, -0.07, 0.09), M.principled('Clock.fm', '#050507', rough=0.05, coat=1), cg, PROPS, bevel=0.01)
    X.text('Clock.t', '2:00', 0.12, '#ff3b30', (-0.02, -0.077, 0.088), parent=cg, coll=PROPS, strength=9, font=X.DIN)
    X.text('Clock.am', 'AM', 0.035, '#ff3b30', (0.12, -0.077, 0.06), parent=cg, coll=PROPS, strength=7, font=X.FONT)
    core.point('Clock.glow', cg.location + Vector((0, -0.25, 0.12)), energy=6, color=(1, 0.2, 0.15), radius=0.05, coll=PROPS)
    # mug + small plant on the cabinet, books on the desk, a tossed hoodie on the chair
    mug = CA.prop('cup', 'Mug', PROPS); mug.location = cg.location + Vector((0.27, 0.05, 0.0)); mug.scale = (1.3,) * 3
    LIB.import_model('ph.potted_plant_04', location=cg.location + Vector((-0.24, 0.08, 0)), scale=1.6, coll=PROPS)
    LIB.import_model('furn.books', location=(-2.4, 4.45, 1.2), rotation=(0, 0, 0.3), scale=1.5, coll=PROPS)
    LIB.import_model('ph.desk_lamp_arm_01', location=(-1.85, 4.4, 1.2), rotation=(0, 0, math.radians(200)), scale=1.4, coll=PROPS)
    core.point('DeskLamp', (-1.95, 4.15, 1.75), energy=25, color=(1.0, 0.72, 0.45), radius=0.1)
    # string lights along the headboard wall (warm practical dots)
    bulb = M.emissive('Fairy', '#ffcf7a', 6.0)
    for i in range(14):
        x = 0.25 + i * 0.16; z = 2.05 - 0.12 * math.sin(math.pi * i / 13)
        B._sphere(f'Fairy{i}', 0.025, loc=(x, 4.86, z), mat=bulb, coll=PROPS, seg=10, ring=6)
    core.point('FairyGlow', (1.3, 4.6, 1.9), energy=18, color=(1, 0.75, 0.45), radius=0.6, shadow=False)
    # moonlight shaft through the window onto the floor (cool rim)
    core.spot('MoonSpot', (-1.2, 6.5, 2.6), (62, 0, 180), energy=140, color=(0.5, 0.62, 1.0), size_deg=40, blend=0.8)
    if kind == 'hero':
        before = set(bpy.data.objects)
        L = SETS.home_living_room(time='night', wall='#c98f6a', sofa='#e8b04a', coll_name='Living')
        for o in [o for o in bpy.data.objects if o not in before]:
            if o.name.startswith('NightFill'): bpy.data.objects.remove(o); continue
            if o.parent is None: o.location.x -= 6.6
        # doorway: remove both rooms' shared side-wall faces, rebuild that wall with an opening (robust vs boolean)
        bpy.context.view_layer.update()
        for gn in ('BR.geo', 'LR.geo'):
            g = bpy.data.objects[gn]; me = g.data; bm = bmesh.new(); bm.from_mesh(me)
            kill = [f for f in bm.faces if -3.27 < (g.matrix_world @ f.calc_center_median()).x < -2.83]
            bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
        y0, y1, dh = DOOR['y'] - DOOR['w'] / 2, DOOR['y'] + DOOR['w'] / 2, DOOR['h']
        for nm, xc, mat, ylo, yhi, hh in (('BRW', -2.975, bpy.data.materials['BR.wall'], -5.0, 5.0, 2.8),
                                          ('LRW', -3.125, bpy.data.materials['LR.wall'], -5.0, 5.5, 2.9)):
            P.box(nm + 'a', (0.15, y0 - ylo, hh), (xc, (ylo + y0) / 2, hh / 2), mat, coll=PROPS)
            P.box(nm + 'b', (0.15, yhi - y1, hh), (xc, (y1 + yhi) / 2, hh / 2), mat, coll=PROPS)
            P.box(nm + 'c', (0.15, y1 - y0, hh - dh), (xc, DOOR['y'], (hh + dh) / 2), mat, coll=PROPS)
        core.point('LR.doorfill', (-4.3, 0.9, 2.3), energy=140, color=(1.0, 0.78, 0.55), radius=0.5)
        core.point('LR.fill2', (-6.0, 2.0, 2.2), energy=120, color=(1.0, 0.7, 0.45), radius=0.5)
        trim = M.principled('DoorTrim', '#f3ece0', rough=0.4)
        for sy in (-1, 1):
            P.box('Jamb', (0.36, 0.08, DOOR['h']), (DOOR['x'], DOOR['y'] + sy * (DOOR['w'] / 2 + 0.04), DOOR['h'] / 2), trim, coll=PROPS, bevel=0.01)
        P.box('Header', (0.36, DOOR['w'] + 0.16, 0.08), (DOOR['x'], DOOR['y'], DOOR['h'] + 0.04), trim, coll=PROPS, bevel=0.01)
        # charging table in the living room, left of the doorway (camera inside the living room looks back at the door)
        TX, TY = -4.6, 2.4
        tbl = LIB.import_model('furn.sideTable', location=(TX, TY, 0), rotation=(0, 0, 0), scale=1.7, coll=PROPS)
        lo, hi = LIB.bounds(tbl); S['table_top'] = hi.z
        P.box('Charger', (0.2, 0.12, 0.05), (TX, TY, hi.z + 0.025), M.principled('ChgM', '#e8e4dc', rough=0.3, coat=0.5), coll=PROPS, bevel=0.015)
        P.box('ChargerBack', (0.18, 0.03, 0.2), (TX, TY + 0.08, hi.z + 0.12), bpy.data.materials['ChgM'], coll=PROPS, bevel=0.012, rot=(math.radians(-18), 0, 0))
        P.tube('Cable', [(TX + 0.08, TY + 0.05, hi.z + 0.02), (TX + 0.2, TY + 0.15, hi.z), (TX + 0.25, TY + 0.2, 0.4), (TX + 0.3, TY + 0.25, 0.05)], 0.006,
               M.principled('CableM', '#f4f2ee', rough=0.4), None, PROPS)
        X.sign('ChargeSign', 'PHONE PARKING', 0.05, (TX + 0.16, TY - 0.06, hi.z + 0.07), rot_z=face_yaw((TX + 0.16, TY - 0.06), (-5.0, 0.4)),
               board='#2b3a2e', ink='#bff5c8', glow=3.0, coll=PROPS)
        LIB.import_model('furn.lampRoundTable', location=(TX - 0.35, TY + 0.1, hi.z), scale=1.6, coll=PROPS)
        core.point('ChargeLamp', (TX - 0.3, TY + 0.05, hi.z + 0.55), energy=60, color=(1.0, 0.72, 0.42), radius=0.15)
        S['charger'] = Vector((TX, TY - 0.02, hi.z + 0.17))
    INK.ink_world([PROPS], thickness=0.012, rel=0.003, max_thickness=0.03)
    return S


def dim_world(k):
    w = bpy.context.scene.world
    for n in w.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= k
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= k


def lab():
    S = SETS.lab_scan()
    c = S['coll']
    # dim the clinical key a bit, cool fill + warm accents so it is not a white wash
    k = bpy.data.objects.get('LB.key')
    if k: k.data.energy = 70
    dim_world(0.3)
    core.point('LabDesk', (2.8, 2.0, 1.75), energy=90, color=(1.0, 0.72, 0.45), radius=0.2)
    core.point('LabScanGlow', (-1.5, 4.7, 1.5), energy=60, color=(0.35, 0.85, 0.9), radius=0.4)
    core.spot('LabBedSpot', (-1.2, 2.6, 3.0), (25, 0, 160), energy=260, color=(1.0, 0.9, 0.8), size_deg=45, blend=0.7)
    kill = set()   # the catalogue shelf comes in at building scale here: drop it
    for o in bpy.data.objects:
        if 'steel_frame_shelves' in o.name and o.parent is None: kill |= {o, *o.children_recursive}
    for o in kill: bpy.data.objects.remove(o)
    for i, x in enumerate((3.2, 4.2)):
        LIB.import_model('furn.bookcaseOpen', location=(x, 7.55, 0), rotation=(0, 0, 0), scale=1.8, coll=PROPS)
    LIB.import_model('ph.wall_clock', location=(-3.6, 7.85, 2.35), scale=1.4, coll=PROPS)
    LIB.import_model('furn.pottedPlant', location=(-4.3, 7.2, 0), scale=1.9, coll=PROPS)
    core.area('LabFill', (-3.5, 0.5, 2.6), (60, 0, -60), energy=50, color=(0.6, 0.8, 1.0), size=3)
    core.point('LabWarm', (3.4, 1.0, 2.3), energy=60, color=(1.0, 0.75, 0.5), radius=0.3)
    # photo screen on an arm above the participant's face (tilted down to him / the camera)
    ps = bpy.data.objects.new('PhotoScr', None); core.link(ps, PROPS); ps.location = (-1.5, 4.05, 2.1)
    ps.rotation_euler = (math.radians(-35), 0, 0)
    P.box('PS.frame', (0.62, 0.05, 0.46), (0, 0, 0), M.principled('PS.fm', '#20242c', rough=0.3, coat=0.6), ps, PROPS, bevel=0.02)
    P.box('PS.arm', (0.05, 0.05, 1.2), (0, 0.15, 0.62), M.chrome('PSArm', 0.3), ps, PROPS)
    neutral = bpy.data.objects.new('PS.neutral', None); core.link(neutral, PROPS); neutral.parent = ps
    P.box('PS.nbg', (0.56, 0.01, 0.4), (0, -0.03, 0), M.emissive('PS.nbgm', '#9fd4ff', 1.6, base='#9fd4ff'), neutral, PROPS)
    X.disc('PS.ntree', 0.09, '#3fa76a', (0.0, -0.037, 0.04), neutral, PROPS, 2.0)
    P.box('PS.ntrunk', (0.03, 0.01, 0.12), (0, -0.036, -0.09), M.emissive('PS.ntm', '#7a5236', 1.6, base='#7a5236'), neutral, PROPS)
    X.text('PS.nl', 'NEUTRAL', 0.04, '#1b2440', (0, -0.04, -0.16), parent=neutral, coll=PROPS, strength=1.0)
    exg = bpy.data.objects.new('PS.ex', None); core.link(exg, PROPS); exg.parent = ps
    P.box('PS.ebg', (0.56, 0.01, 0.4), (0, -0.03, 0), M.emissive('PS.ebgm', '#ff8fb4', 1.8, base='#ff8fb4'), exg, PROPS)
    X.disc('PS.ehd', 0.085, '#f8f6f2', (0.0, -0.037, 0.04), exg, PROPS, 2.4)
    X.disc('PS.ebd', 0.11, '#7a3fd6', (0.0, -0.036, -0.12), exg, PROPS, 1.8).scale = (1, 0.6, 1)
    for sx in (-1, 1): X.disc(f'PS.eye{sx}', 0.012, '#111111', (sx * 0.03, -0.039, 0.05), exg, PROPS, 0.2)
    X.text('PS.esm', 'u', 0.05, '#111111', (0, -0.04, 0.0), parent=exg, coll=PROPS, strength=0.2, font=X.FONT2)
    X.text('PS.el', 'EX', 0.07, '#ffffff', (0.2, -0.04, 0.12), parent=exg, coll=PROPS, strength=3.0)
    S['photo'] = (neutral, exg)
    # SMALL STUDY placard on the bed base + study folder on the desk
    X.sign('StudySign', 'SMALL STUDY', 0.07, (-1.5, 1.98, 0.52), board='#fbfbf8', ink='#1b2440', glow=0.0, coll=PROPS, border='#2fb3a8')
    # big brain display on a stand between bed and desk
    D = bpy.data.objects.new('BrainDisp', None); core.link(D, PROPS); D.location = (-0.45, 4.75, 1.72); D.scale = (0.85,) * 3
    D.rotation_euler = (0, 0, face_yaw((-0.45, 4.75), (0.6, 1.2)))
    P.box('BD.case', (1.55, 0.08, 1.05), (0, 0, 0), M.principled('BD.cm', '#1b1f28', rough=0.3, coat=0.5), D, PROPS, bevel=0.03)
    P.box('BD.scr', (1.45, 0.01, 0.95), (0, -0.045, 0), M.emissive('BD.sm', '#0d1626', 1.0, base='#0d1626'), D, PROPS)
    P.box('BD.leg', (0.08, 0.08, 1.3), (0, 0.06, -1.1), M.chrome('BDleg', 0.3), D, PROPS)
    P.box('BD.foot', (0.7, 0.5, 0.05), (0, 0.06, -1.73), M.chrome('BDleg', 0.3), D, PROPS, bevel=0.02)
    X.text('BD.title', 'BRAIN SCAN', 0.065, '#9fd4ff', (-0.25, -0.052, 0.4), parent=D, coll=PROPS, strength=3.0)
    X.text('BD.schem', 'SCHEMATIC', 0.03, '#6f86b0', (-0.55, -0.052, -0.42), parent=D, coll=PROPS, strength=2.0)
    brain_m = M.emissive('BD.brain', '#7f9fd8', 0.8, base='#7f9fd8')
    blob('BD.cortex', (0.36, 0.02, 0.24), (-0.25, -0.05, 0.02), brain_m, PROPS, D)
    blob('BD.cereb', (0.13, 0.02, 0.08), (-0.02, -0.052, -0.17), M.emissive('BD.cb', '#6f8fd0', 1.4, base='#6f8fd0'), PROPS, D)
    blob('BD.stem', (0.04, 0.02, 0.12), (-0.15, -0.051, -0.26), M.emissive('BD.st', '#6f8fd0', 1.4, base='#6f8fd0'), PROPS, D)
    groove = M.emissive('BD.groove', '#4e6aa8', 1.5, base='#4e6aa8')
    for i, (gx, gz, r) in enumerate(((-0.42, 0.08, 0.1), (-0.25, 0.15, 0.12), (-0.08, 0.06, 0.1), (-0.32, -0.08, 0.08), (-0.12, -0.06, 0.07))):
        X.ring(f'BD.g{i}', r, 0.0035, '#4e6aa8', (gx, -0.073, gz), D, PROPS, mat=groove, seg=20).scale = (1, 0.55, 1)
    rew = M.emissive('BD.rew', '#ff9a00', 0.3, base='#5a4a50'); cra = M.emissive('BD.cra', '#ff1a3a', 0.3, base='#5a3a50')
    blob('BD.rewR', (0.1, 0.02, 0.07), (-0.2, -0.08, -0.03), rew, PROPS, D)
    blob('BD.craR', (0.085, 0.02, 0.06), (-0.4, -0.082, -0.07), cra, PROPS, D)
    lab_rew = X.text('BD.lr', 'REWARD', 0.055, '#ffb02e', (0.02, -0.08, 0.2), parent=D, coll=PROPS, strength=3.0)
    lab_cra = X.text('BD.lc', 'CRAVING', 0.055, '#ff4f5a', (-0.55, -0.08, -0.3), parent=D, coll=PROPS, strength=3.0)
    P.tube('BD.lead1', [(-0.17, -0.08, 0.01), (-0.02, -0.08, 0.17)], 0.004, M.emissive('BD.l1', '#ffb02e', 3, base='#ffb02e'), D, PROPS)
    P.tube('BD.lead2', [(-0.43, -0.08, -0.11), (-0.52, -0.08, -0.26)], 0.004, M.emissive('BD.l2', '#ff4f5a', 3, base='#ff4f5a'), D, PROPS)
    # meter
    P.box('BD.mframe', (0.22, 0.012, 0.7), (0.47, -0.05, -0.04), M.emissive('BD.mf', '#3a4a70', 1.6, base='#3a4a70'), D, PROPS, bevel=0.01)
    fill = P.box('BD.mfill', (0.17, 0.014, 0.66), (0.47, -0.055, -0.37), M.emissive('BD.mfm', '#ff5a1a', 4.0, base='#ff5a1a'), D, PROPS)
    fill.data.transform(Matrix.Translation((0, 0, 0.33)))  # origin at the bottom so scale-z fills upward
    for i in range(6):
        P.box(f'BD.tick{i}', (0.24, 0.016, 0.006), (0.47, -0.057, -0.37 + i * 0.132), M.emissive('BD.tk', '#6f86b0', 2, base='#6f86b0'), D, PROPS)
    X.text('BD.mt', 'CRAVING\nMETER', 0.045, '#ffffff', (0.47, -0.052, 0.39), parent=D, coll=PROPS, strength=2.5)
    add = X.sign('BD.add', 'SAME AS ADDICTION', 0.06, (-0.12, -0.1, -0.3), board='#e8343a', ink='#ffffff', glow=3.5, coll=PROPS, parent=D,
                 depth=0.03)
    S['disp'] = dict(rew=rew, cra=cra, fill=fill, add=add, D=D)
    LIB.import_model('ph.clipboard', location=(2.3, 2.1, 0.8), rotation=(math.radians(90), 0, 0.3), scale=1.3, coll=PROPS)
    INK.ink_world([PROPS], thickness=0.012, rel=0.003, max_thickness=0.03,
                  skip=lambda o: o.name.startswith(('BD.', 'PS.')))
    return S


def hq():
    S = SETS.office(wall='#e7b7c9')
    sky = bpy.data.materials.get('OF.sky')
    if sky:
        bs = sky.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = (0.02, 0.035, 0.12, 1); bs.inputs['Base Color'].default_value = (0.01, 0.02, 0.06, 1)
        bs.inputs['Emission Strength'].default_value = 0.8
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = 0.3; o.data.color = (0.6, 0.65, 1.0)
    dim_world(0.35)
    ce = bpy.data.materials.get('Kit.ceil')
    if ce: ce.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.9
    w = bpy.context.scene.world
    rnd = __import__('random').Random(5); lm = M.emissive('HQ.city', '#ffcf7a', 4.0)
    for i in range(30):
        P.box('HQ.cityw', (0.1, 0.02, 0.16), (0.6 + rnd.random() * 3.8, 7.6, 0.6 + rnd.random() * 2.0), lm, coll=PROPS)
    core.area('HQ.key', (-2.5, -1.0, 2.9), (50, 0, -40), energy=260, color=(1.0, 0.8, 0.88), size=3)
    core.point('HQ.warm', (1.8, 1.6, 2.4), energy=120, color=(1.0, 0.45, 0.35), radius=0.4)
    core.point('HQ.cool', (-1.8, 1.4, 2.4), energy=90, color=(0.5, 0.65, 1.0), radius=0.4)
    cam_xy = (-0.1, -2.7)
    P.neon_sign('HQ.title', 'BRAIN HQ', 0.42, '#ffffff', (-1.0, 6.85, 2.45), (0, 0, 0), None, PROPS, board='#2b1f3a', strength=20,
                border='#ff7aa2')
    clk = X.sign('HQ.clock', 'NIGHT SHIFT  2:00 AM', 0.16, (2.4, 6.85, 2.45), board='#120e18', ink='#ff3b30', glow=8, coll=PROPS, font=X.DIN)
    X.sign('HQ.dont', "DON'T DO IT", 0.13, (-1.35, 2.3, 2.15), rot_z=face_yaw((-1.35, 2.3), cam_xy), board='#1b3a6b', ink='#ffffff', glow=3.0,
           coll=PROPS, border='#9fd4ff')
    P.box('HQ.dontpole', (0.05, 0.05, 2.1), (-1.35, 2.33, 1.05), M.chrome('Pole', 0.3), coll=PROPS)
    P.neon_sign('HQ.crave', 'CRAVE', 0.34, '#ff3b4a', (1.3, 2.55, 2.2), (0, 0, face_yaw((1.3, 2.55), cam_xy)), None, PROPS,
                board='#2a0e14', strength=28, border='#ffb02e')
    P.box('HQ.cravepole', (0.05, 0.05, 2.0), (1.3, 2.62, 1.0), M.chrome('Pole', 0.3), coll=PROPS)
    brand = P.neon_sign('HQ.brand', 'STICKY TALES', 0.24, '#ffe35a', (0.75, 3.4, 2.62), (0, 0, face_yaw((0.75, 3.4), cam_xy)), None, PROPS,
                        board='#14101c', strength=24, border='#ff4fa3', font=X.FONT)
    for sx in (-1, 1):
        P.tube('HQ.wire', [(0.75 + sx * 0.7, 3.4, 2.85), (0.75 + sx * 0.7, 3.4, 3.0)], 0.006, M.principled('Wire', '#222222', rough=0.5), None, PROPS)
    # willpower gauge on a stand by the guard
    G = bpy.data.objects.new('Gauge', None); core.link(G, PROPS); G.location = (-1.85, 1.55, 1.3)
    G.rotation_euler = (0, 0, face_yaw((-1.85, 1.55), cam_xy))
    P.box('G.board', (0.62, 0.05, 0.62), (0, 0, 0), M.principled('G.bm', '#f6f2ea', rough=0.4, coat=0.3), G, PROPS, bevel=0.03)
    for i, col in enumerate(('#e8343a', '#ff8a3d', '#ffd23f', '#7bd389', '#2fb36b')):
        a0 = math.radians(-70 + i * 28)
        P.box(f'G.seg{i}', (0.09, 0.012, 0.035), (0.2 * math.sin(a0), -0.03, -0.08 + 0.2 * math.cos(a0)),
              M.emissive(f'G.sm{i}', col, 1.8, base=col), G, PROPS, rot=(0, a0, 0))
    needle = bpy.data.objects.new('G.needle', None); core.link(needle, PROPS); needle.parent = G; needle.location = (0, -0.04, -0.08)
    P.box('G.n', (0.014, 0.01, 0.2), (0, 0, 0.1), M.principled('G.nm', '#1a1a1e', rough=0.3), needle, PROPS)
    P.cylinder('G.hub', 0.025, 0.02, (0, -0.045, -0.08), M.principled('G.hm', '#1a1a1e'), G, PROPS, rot=(math.radians(90), 0, 0))
    X.text('G.t', 'WILLPOWER', 0.06, '#1b2440', (0, -0.03, 0.22), parent=G, coll=PROPS, strength=0.0)
    low = X.text('G.low', 'LOW', 0.09, '#e8343a', (0, -0.04, -0.2), parent=G, coll=PROPS, strength=6.0)
    P.box('G.pole', (0.05, 0.05, 1.0), (0, 0.04, -0.75), M.chrome('Pole', 0.3), G, PROPS)
    # floor SEND line (craver side)
    P.box('HQ.line', (0.06, 1.4, 0.006), (0.62, 0.8, 0.004), M.emissive('HQ.lm', '#ff3b4a', 2.0, base='#ff3b4a'), coll=PROPS)
    X.text('HQ.lt', 'SENT', 0.16, '#ff3b4a', (0.9, 0.35, 0.008), rot=(0, 0, face_yaw((0.9, 0.35), cam_xy)), coll=PROPS, strength=2.5)
    X.text('HQ.lt2', 'SAFE', 0.16, '#7bd389', (-0.4, 0.35, 0.008), rot=(0, 0, face_yaw((-0.4, 0.35), cam_xy)), coll=PROPS, strength=2.5)
    S.update(brand=brand, needle=needle, low=low)
    INK.ink_world([PROPS], thickness=0.012, rel=0.003, max_thickness=0.03, skip=lambda o: o.name.startswith(('HQ.city', 'G.seg')))
    return S

# ================================================================== camera util

def camera(lens=35, fstop=2.8):
    return C.make_camera('Cam', lens=lens, sensor=36, fstop=fstop)


def bake_cam(cam, move, focus):
    frames = [bf(f) for f in FR]
    for f in frames:
        t = (f - 1) / FPS
        eye, tgt, lens = move(t)
        eye = Vector(eye) + C.handheld(t, amp=0.006, freq=0.5)
        cam.location = eye; cam.rotation_euler = C.look_rotation(eye, tgt)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.focus_distance = max(0.2, (Vector(focus(t)) - eye).length); cam.data.dof.keyframe_insert('focus_distance', frame=f)

# ================================================================== hero bedroom acting

SEAT = Vector((1.0, 2.6, 0.48))
SIT_FEET = {'L': (0.17, -0.36, -0.42), 'R': (-0.17, -0.36, -0.42)}
HEAD_C = SEAT + Vector((0, 0, 0.98))
SPOT = Vector((1.45, 2.66, 0.39))   # where the phone lies face-down on the duvet


def hold_hands(t, lift=0.0, spread=0.1, typing=0.0, reach=0.0):
    """two hands on the phone in front of the chest (torso-local)."""
    c = Vector((0.02, -0.42, 0.5 + lift))
    tb = typing * 0.012 * math.sin(t * 2 * math.pi * 4.5)
    R = c + Vector((-spread * 0.7, 0.04, -0.12))
    L = c + Vector((spread * 0.7, 0.03 - tb, -0.12 + tb)) + Vector((-0.04, -0.03, 0.05)) * reach
    return {'L': L, 'R': R}, c


def phone_on_hands(ph, f, act, loc, yaw, torso, hands, look=HEAD_C, extra=None):
    hw = {k: act.hand_world(loc, yaw, torso, v) for k, v in hands.items()}
    c = (hw['L'] + hw['R']) / 2 + Vector((0, 0, 0.13))
    d = (Vector(look) - c)
    key_world(ph.g, f, c, q_face(d))
    return c


def bake_hero_bedroom(hero, ph, phone_down, shot):
    act = Actor(hero)
    for ff in FR:
        t = T(ff); f = bf(ff)
        br = 0.006 * math.sin(t * 2.3)
        loc = SEAT + Vector((0, 0, br)); yaw = 0.0
        torso = (0.12, 0, 0); head = (0.25, 0.0, 0.03 * math.sin(t * 0.8)); brow = (0.0, 0.0); mouth = 'flat'
        eyes = 0.35 + 0.65 * X.blink(t, 3.3)
        feet = SIT_FEET; lift = 0.0; typing = 0.0; reach = 0.0
        screen = 'chat'; draft = 0; on_hand = True; extra_hands = None
        if shot == 1:
            # L1: thumb twitches toward SEND at 12 and stalls; L2 typing@80 -> "hey u up?", stops short at ex@114
            reach = sm(8, 13, ff) - sm(22, 32, ff) * 0.6 + sm(108, 116, ff) * 0.8
            typing = sm(78, 82, ff) * (1 - sm(104, 108, ff))
            draft = 0 if ff < 86 else (1 if ff < 96 else 2)
            head = (0.45 - 0.05 * sm(40, 60, ff), 0.0, 0.02 * math.sin(t))
            mouth = 'flat' if ff < 70 else ('smile' if ff < 112 else 'worried')
            brow = (0.3 * sm(60, 75, ff) - 0.3 * sm(112, 120, ff), 0.3 * sm(60, 75, ff))
            eyes = (0.45 if ff < 60 else 0.15) + 0.6 * X.blink(t, 3.1)
        elif shot == 2:
            # WEAK? slapped on the forehead @155, peeled @190, BRAIN note slapped @213
            lift = -0.12 * sm(126, 140, ff)
            slap1 = sm(146, 154, ff) - sm(158, 166, ff)
            peel = sm(184, 190, ff) - sm(196, 204, ff)
            slap2 = sm(204, 211, ff) - sm(215, 222, ff)
            up = max(slap1, peel, slap2)
            hands, c = hold_hands(t, lift)
            hands['L'] = hands['L'].lerp(Vector((0.05, -0.36, 0.92)), up)
            if 196 <= ff < 204:   # flick the peeled note away to the right
                hands['L'] = hands['L'] + Vector((0.25, -0.1, 0.05)) * sm(196, 200, ff)
            extra_hands = hands
            head = (0.12 - 0.08 * slap1 - 0.1 * sm(150, 160, ff) + 0.12 * sm(186, 196, ff) - 0.1 * sm(210, 218, ff), 0.0, 0.05 * sm(186, 196, ff))
            mouth = 'worried' if ff < 186 else ('flat' if ff < 206 else 'smile')
            brow = (0.6 * sm(158, 168, ff) * (1 - sm(186, 196, ff)) + 0.7 * sm(212, 222, ff),) * 2
            eyes = (0.2 if ff < 186 else 0.0) + 0.6 * X.blink(t, 2.9) - 0.6 * sm(212, 218, ff) * (1 - sm(226, 231, ff))
            torso = (0.12 - 0.06 * sm(200, 215, ff), 0, 0)
        elif shot == 4:
            # L6: phone set face-down @520-532, reach again @550-566 (stops), glance at clock @586-600; L7 nod-off @622-636
            put = sm(518, 532, ff); back = sm(540, 548, ff)
            reach2 = sm(550, 562, ff) - sm(572, 584, ff)
            on_hand = ff < 532
            hands, c = hold_hands(t, -0.05)
            if ff >= 518:
                tgt = Vector((0.42, -0.02, 0.1))    # torso-local over the duvet spot beside his left hip
                hands['L'] = hands['L'].lerp(tgt, put * (1 - back)).lerp(Vector((0.16, -0.36, 0.14)), back)
                hands['R'] = hands['R'].lerp(Vector((-0.15, -0.36, 0.14)), sm(520, 540, ff))
                hands['L'] = hands['L'].lerp(Vector((0.42, -0.04, 0.14)), reach2)
            extra_hands = hands
            look_clock = sm(584, 596, ff) * (1 - sm(606, 616, ff))
            nod = sm(620, 630, ff) - sm(632, 637, ff) * 0.8
            head = (0.2 + 0.15 * sm(518, 530, ff) * (1 - sm(540, 548, ff)) + 0.1 * reach2 - 0.15 * look_clock + 0.45 * nod,
                    0.0, 0.45 * reach2 * 0 - 0.75 * look_clock)
            head = (head[0], 0.0, head[2] + 0.35 * reach2)
            torso = (0.12 + 0.05 * reach2 + 0.18 * nod, 0.3 * max(put * (1 - back), reach2), 0.1 * reach2 - 0.15 * look_clock)
            mouth = 'worried' if ff < 588 else ('o' if ff < 606 else 'flat')
            brow = (0.5 * look_clock, 0.5 * look_clock)
            eyes = 0.3 + 0.6 * X.blink(t, 3.0) + 0.7 * nod - 0.5 * look_clock
            eyes = min(1.0, eyes)
            screen = 'chat'; draft = 2
        if extra_hands is None:
            hands, c = hold_hands(t, lift, typing=typing, reach=reach)
        else:
            hands = extra_hands
        act.key(f, loc, yaw, hands=hands, feet=feet, head=head, torso=torso, brow=brow, mouth=mouth, eyes=eyes)
        if on_hand:
            c = phone_on_hands(ph, f, act, loc, yaw, torso, hold_hands(t, lift if shot != 4 else -0.05)[0] if shot in (2, 4) else hands)
            if shot == 4 and ff >= 516:
                w = sm(518, 531, ff)
                qd = Quaternion((0, 0, 1), math.radians(20)) @ Quaternion((1, 0, 0), math.radians(-90))
                q0 = q_face(HEAD_C - c)
                key_world(ph.g, f, c.lerp(SPOT, w) + Vector((0, 0, 0.12 * math.sin(math.pi * w))), q0.slerp(qd, w))
            ph.show(screen, f, draft)
            # SEND button pulses while the thumb hovers
            e = bpy.data.materials[ph.name + '.send.m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            e.default_value = 3.0 + 5.0 * max(0.0, reach) * (0.6 + 0.4 * math.sin(t * 18)); e.keyframe_insert('default_value', frame=f)
            VIS.set(phone_down, f, False)
        else:
            key_world(ph.g, f, Vector((0, 0, -20)), Quaternion())
            VIS.set(phone_down, f, True)
    return act


def notes(hero):
    """WEAK? and BRAIN sticky notes on the forehead (parented to the head)."""
    hd = hero.head; r = hero.s['head_r']; hc = hero.hc
    out = {}
    for key, body, col in (('weak', 'WEAK?', '#ffe14a'), ('brain', 'BRAIN', '#ff8fc8')):
        g = bpy.data.objects.new('Note.' + key, None); core.link(g, PROPS); g.parent = hd
        g.location = hc + Vector((0, -r * math.cos(0.3) - 0.014, r * math.sin(0.3))); g.rotation_euler = (math.radians(-22), 0, math.radians(4 if key == 'weak' else -5))
        P.box(f'Note.{key}.p', (0.2, 0.008, 0.15), (0, 0, 0), M.principled(f'Note.{key}.m', col, rough=0.8), g, PROPS, bevel=0.004)
        X.text(f'Note.{key}.t', body, 0.045, '#1a1422', (0, -0.006, 0.0), parent=g, coll=PROPS, strength=0.0, font=X.FONT)
        out[key] = g
    fly = bpy.data.objects.new('Note.fly', None); core.link(fly, PROPS)
    P.box('Note.fly.p', (0.2, 0.008, 0.15), (0, 0, 0), bpy.data.materials['Note.weak.m'], fly, PROPS, bevel=0.004)
    X.text('Note.fly.t', 'WEAK?', 0.045, '#1a1422', (0, -0.006, 0.0), parent=fly, coll=PROPS, strength=0.0, font=X.FONT)
    out['fly'] = fly
    return out

# ================================================================== shots

def shot_bedroom(sid):
    S = bedroom('hero')
    hero = make_hero()
    ph = Phone('HeroPhone', PROPS, case='#3b3f8f', scale=1.25)
    down = Phone('HeroPhoneDown', PROPS, case='#3b3f8f', scale=1.25, light=False)
    down.g.location = SPOT; down.g.rotation_euler = (math.radians(90), 0, math.radians(20))   # screen into the duvet
    down.show('off', 1)
    bl = S['marks']['phone_light']; bl.data.energy = 0  # replaced by the phone's own screen light
    cam = camera(35, 2.4)
    if sid in (1, 2, 4):
        act = bake_hero_bedroom(hero, ph, down.g, sid)
        if sid == 2:
            N = notes(hero)
            for ff in FR:
                f = bf(ff)
                VIS.set(N['weak'], f, 155 <= ff < 191); VIS.set(N['brain'], f, ff >= 212)
                fly = 191 <= ff < 214
                VIS.set(N['fly'], f, fly)
                u = (ff - 191) / 22.0
                p0 = HEAD_C + Vector((0.06, -0.32, 0.1))
                pos = p0 + Vector((0.9 * u, -0.5 * u, 0.6 * u - 1.6 * u * u)) if fly else Vector((0, 0, -20))
                key_world(N['fly'], f, pos, Quaternion((1, 0, 0), 0) @ Quaternion((0, 0, 1), 5 * u) if fly else Quaternion())
    if sid == 1:
        def move(t):
            ff = t * FPS
            p0 = ((-0.35, 1.25, 0.85), (0.6, 2.5, 1.0), 30)        # low by the clock: clock + phone + tired face
            p1 = ((-0.4, 0.85, 1.2), (0.95, 2.5, 1.12), 34)        # medium 3/4: clock in foreground
            p2 = ((0.0, 2.0, 1.5), (1.0, 2.25, 1.05), 45)        # swinging round his right shoulder
            p3 = ((0.4, 2.7, 1.4), (1.0, 2.18, 1.02), 48)       # beside his right cheek: the draft
            tr = [(0, p0), (40, p1), (68, p2), (84, p3), (126, p3)]
            ks = [(k / FPS, v[0]) for k, v in tr]; kt = [(k / FPS, v[1]) for k, v in tr]; kl = [(k / FPS, v[2]) for k, v in tr]
            return core.keys(ks, t), core.keys(kt, t), core.keys(kl, t)
        bake_cam(cam, move, lambda t: (Vector((1.02, 2.18, 0.98)) if t > 2.4 else HEAD_C + Vector((-0.3, -0.3, -0.3))))
    elif sid == 2:
        def move(t):
            tr = [(126, ((0.4, 0.3, 1.38), (1.0, 2.6, 1.26), 35)), (150, ((0.45, 0.45, 1.4), (1.0, 2.6, 1.3), 35)),
                  (205, ((0.66, 1.0, 1.45), (1.0, 2.6, 1.32), 36)), (231, ((0.68, 1.08, 1.45), (1.0, 2.6, 1.33), 36))]
            return (core.keys([(k / FPS, v[0]) for k, v in tr], t), core.keys([(k / FPS, v[1]) for k, v in tr], t),
                    core.keys([(k / FPS, v[2]) for k, v in tr], t))
        bake_cam(cam, move, lambda t: HEAD_C + Vector((0, -0.25, 0)))
    elif sid == 4:
        def move(t):
            tr = [(501, ((2.05, 0.75, 1.28), (1.05, 2.55, 1.01), 32)), (528, ((1.95, 0.7, 1.25), (1.2, 2.6, 0.95), 32)),
                  (548, ((1.95, 1.65, 1.0), (1.42, 2.66, 0.45), 38)), (566, ((1.95, 1.7, 1.02), (1.38, 2.64, 0.55), 38)),
                  (590, ((0.25, 1.3, 1.22), (0.75, 2.55, 1.1), 36)), (612, ((0.3, 1.35, 1.2), (0.8, 2.55, 1.1), 36)),
                  (641, ((1.95, 0.85, 1.7), (1.0, 2.6, 1.1), 32))]
            return (core.keys([(k / FPS, v[0]) for k, v in tr], t), core.keys([(k / FPS, v[1]) for k, v in tr], t),
                    core.keys([(k / FPS, v[2]) for k, v in tr], t))
        bake_cam(cam, move, lambda t: SPOT if 535 < t * FPS < 575 else HEAD_C)
    elif sid == 6:
        shot_leave(hero, ph, down, S, cam)
    return cam, [hero.brand]


def shot_leave(hero, ph, down, S, cam):
    """L10-11: decisive walk through the doorway, phone onto the charger, MUTE, DELETE, walk back relieved."""
    act = Actor(hero)
    stand = Phone('StandPhone', PROPS, case='#3b3f8f', scale=1.25)
    chg = S['charger']
    key_q = q_face(Vector((0.1, -1, 0.35)))
    path = [(-1.5, 1.25), (-2.4, 1.4), (-3.3, 1.45), (-3.8, 1.95), (-4.12, 2.36)]
    L1 = X.path_len(path)
    HD_T = face_yaw((-4.12, 2.36), (chg.x, chg.y)) + 0.3
    back = [(-4.12, 2.36), (-3.6, 1.6), (-2.6, 1.4), (-1.9, 1.5)]
    L2 = X.path_len(back)
    VIS.set(down.g, bf(FR[0]), False)
    for ff in FR:
        t = T(ff); f = bf(ff)
        mouth = 'flat'; brow = (0, 0); eyes = 0.2 + 0.7 * X.blink(t, 3.2); head = (0.05, 0, 0); torso = (0.05, 0, 0)
        if ff < 872:
            pos, hd = Vector(path[0] + (0,)), math.radians(-70); p = X.gait(0)
            dist = 0
        elif ff < 905:
            dist = X.ease_dist(t, T(872), T(905), L1); pos, hd = X.path_at(path, dist); p = X.gait(dist, 0.7)
        elif ff < 988:
            dist = L1; pos, hd = X.path_at(path, L1); p = X.gait(L1, 0.7)
            hd = X.angle_lerp(hd, HD_T, sm(903, 912, ff))
        else:
            d2 = X.ease_dist(t, T(990), T(1023), L2 + 0.4); d2 = min(d2, L2)
            pos, hd2 = X.path_at(back, max(0.001, d2)); p = X.gait(d2, 0.66)
            hd = X.angle_lerp(HD_T, hd2, sm(986, 996, ff))
        loc = Vector((pos.x, pos.y, 0.72)) + p['off']
        hands = dict(p['hands']); feet = p['feet']
        # phone held up in the right hand while walking, then placed on the charger 900-910
        carry = Vector((-0.1, -0.38, 0.45))
        if ff < 900:
            hands['R'] = carry; hands['L'] = hands['L'].lerp(Vector((0.08, -0.36, 0.42)), 0.5)
        place = sm(896, 906, ff) * (1 - sm(910, 918, ff))
        tap1 = sm(918, 923, ff) - sm(926, 932, ff); tap2 = sm(972, 978, ff) - sm(982, 986, ff); tap0 = sm(910, 914, ff) - sm(915, 918, ff)
        tap0 += sm(950, 954, ff) - sm(955, 958, ff)
        if 896 <= ff < 988:
            # torso-local target that reaches the charger (he faces -X: forward -Y local = world -X)
            tgt = Vector((-0.05, -0.47, 0.3))
            hands['R'] = carry.lerp(tgt, place) if ff < 918 else hands['R']
            hands['L'] = hands['L'].lerp(Vector((0.05, -0.46, 0.36)), max(tap1, tap2, tap0))
            head = (0.25, 0, 0)
        if ff >= 925 and ff < 988:
            mouth = 'flat'
        if ff >= 980:
            mouth = 'smile'; brow = (0.4, 0.4)
        if ff >= 990:
            head = (-0.05, 0, 0); eyes = 0.0 + 0.8 * X.blink(t, 2.5)
        act.key(f, loc, hd, hands=hands, feet=feet, head=head, torso=torso, brow=brow, mouth=mouth, eyes=eyes)
        on_charger = ff >= 906
        if not on_charger:
            hw = act.hand_world(loc, hd, torso, hands['R'])
            key_world(ph.g, f, hw + Vector((0, 0, 0.06)), q_face(Vector((math.sin(hd), -math.cos(hd), 0)) * -1 + Vector((0, 0, 0.6))))
            ph.show('chat', f, 2)
        else:
            key_world(ph.g, f, Vector((0, 0, -20)), Quaternion())
        VIS.set(ph.g, f, not on_charger)
        VIS.set(stand.g, f, on_charger)
        key_world(stand.g, f, chg, key_q)
        scr = 'charging' if ff < 912 else ('stories' if ff < 923 else ('muted' if ff < 952 else ('contact' if ff < 978 else 'deleted')))
        stand.show(scr, f)

    def move(t):
        tr = [(865, ((-5.3, -0.3, 1.65), (-2.6, 1.4, 1.25), 28)), (898, ((-5.15, -0.05, 1.6), (-3.9, 1.6, 1.2), 28)),
              (918, ((-5.0, 0.7, 1.5), (-4.3, 2.3, 1.2), 32)), (984, ((-4.95, 0.85, 1.48), (-4.3, 2.32, 1.2), 34)),
              (1023, ((-5.3, -0.2, 1.6), (-3.4, 1.5, 1.3), 28))]
        return (core.keys([(k / FPS, v[0]) for k, v in tr], t), core.keys([(k / FPS, v[1]) for k, v in tr], t),
                core.keys([(k / FPS, v[2]) for k, v in tr], t))
    bake_cam(cam, move, lambda t: chg if 0 < (t * FPS) - 900 < 85 else (Vector((-2.4, 1.3, 1.4)) if t * FPS < 890 else Vector((-3.4, 1.5, 1.4))))


def shot_lab():
    S = lab()
    pt = CA.cast('Part', 'casual', hair='curly', hair_color='#4a2c1c', expression='flat', coll=core.collection('Cast'),
                 overrides={'tee': '#7bd389', 'outer': '#5b6b8a'})
    rs = CA.cast('Res', 'scientist', hair='bun', hair_color='#2a1a12', expression='smile', coll=core.collection('Cast'), props=('clipboard',))
    ap_, ar = Actor(pt), Actor(rs)
    neutral, exg = S['photo']; D = S['disp']
    bed = S['marks']['bed']
    for ff in FR:
        t = T(ff); f = bf(ff)
        # participant lying face-up, head toward the scanner (+Y)
        slide = 0.25 * (1 - sm(231, 260, ff))
        loc = Vector((-1.5, 3.05 - slide, 1.2)); bed.location.y = 3.3 - slide; bed.keyframe_insert('location', frame=f)
        seen = sm(345, 352, ff)
        reach = sm(425, 440, ff) * (1 - sm(470, 490, ff))
        hands = {'L': Vector((0.3, -0.1, 0.25)).lerp(Vector((0.2, -0.45, 0.62)), reach), 'R': Vector((-0.3, -0.1, 0.25))}
        eyes = (-0.8 * seen * (1 - sm(380, 400, ff))) + 0.6 * X.blink(t, 3.4)
        mouth = 'flat' if ff < 345 else ('o' if ff < 390 else 'worried')
        ap_.key(f, loc, 0.0, tilt=-math.pi / 2, hands=hands, feet={'L': Vector((0.13, 0.0, -0.66)), 'R': Vector((-0.13, 0, -0.66))},
                head=(0.45 + 0.1 * seen, 0, 0), brow=(0.7 * seen, 0.7 * seen), mouth=mouth, eyes=eyes)
        # researcher by the bed: clicks the remote @340, points at the display @425, nods @469
        rloc = Vector((-2.5, 3.2, 0.72)); ryaw = X.angle_lerp(face_yaw((-2.5, 3.2), (-1.0, 2.6)), face_yaw((-2.5, 3.2), (-0.45, 4.75)), sm(410, 425, ff))
        click = sm(334, 340, ff) - sm(346, 352, ff)
        pointing = sm(420, 430, ff) * (1 - sm(492, 500, ff))
        rh = {'R': Vector((-0.2, -0.3, 0.4)), 'L': Vector((0.36, 0.02, 0.2)).lerp(Vector((0.25, -0.45, 0.6)), click).lerp(Vector((0.3, -0.5, 0.7)), pointing)}
        nod = math.sin(max(0, t - T(469)) * 9) * 0.08 * (sm(469, 472, ff) - sm(484, 490, ff))
        ar.key(f, rloc + Vector((0, 0, 0.004 * math.sin(t * 2.2))), ryaw, hands=rh, head=(0.15 - 0.15 * pointing + nod, 0.0, 0.0),
               brow=(0.4 * pointing, 0.4 * pointing), mouth='smile' if ff < 460 else 'o' if ff < 482 else 'smile', eyes=0.6 * X.blink(t, 3.8, 1.0))
        VIS.set(neutral, f, ff < 345); VIS.set(exg, f, ff >= 345)
        lit = sm(425, 431, ff); lit2 = sm(434, 440, ff)
        for m_, v in ((D['rew'], lit), (D['cra'], lit2)):
            e = m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e.default_value = 0.3 + 5.5 * v * (0.85 + 0.15 * math.sin(t * 7))
            e.keyframe_insert('default_value', frame=f)
        D['fill'].scale = (1, 1, max(0.02, 0.1 + 0.85 * sm(434, 480, ff))); D['fill'].keyframe_insert('scale', frame=f)
        VIS.set(D['add'], f, ff >= 469)
    cam = camera(32, 3.2)

    def move(t):
        tr = [(231, ((2.2, -0.6, 2.9), (-1.0, 3.6, 1.0), 26)), (300, ((0.6, 1.4, 2.4), (-1.4, 3.9, 1.3), 28)),
              (350, ((-0.25, 2.45, 2.15), (-1.55, 4.0, 1.45), 32)), (380, ((-0.2, 2.4, 2.1), (-1.45, 4.0, 1.45), 32)),
              (425, ((0.45, 1.2, 1.9), (-0.85, 4.35, 1.4), 28)), (501, ((0.35, 1.55, 1.85), (-0.8, 4.4, 1.45), 30))]
        return (core.keys([(k / FPS, v[0]) for k, v in tr], t), core.keys([(k / FPS, v[1]) for k, v in tr], t),
                core.keys([(k / FPS, v[2]) for k, v in tr], t))
    bake_cam(cam, move, lambda t: Vector((-1.5, 3.9, 1.5)) if t * FPS < 395 else Vector((-0.6, 4.5, 1.6)))
    return cam, []


def shot_hq():
    S = hq()
    cc = core.collection('Cast')
    gd = CA.cast('Guard', 'guard', expression='flat', coll=cc, overrides={'tee': '#1b3a6b', 'outer': '#2c3550'})
    cr = CA.cast('Crave', 'casual', hair='curly', hair_color='#c0392b', expression='smile', coll=cc,
                 overrides={'tee': '#e8343a', 'outer': '#ff8a3d', 'outer_print': '#ffd23f', 'outer_print2': '#fff2d8'})
    ag, ac = Actor(gd), Actor(cr)
    token = Phone('Token', PROPS, case='#e8343a', scale=2.3, light=False)
    rope_m = M.cloth('Rope', '#d9b77a', rough=0.9)
    rope = P.tube('Rope', [(0, 0, 0)] * 8, 0.022, rope_m, None, PROPS)
    string = P.tube('TokenString', [(0, 0, 0)] * 2, 0.008, rope_m, None, PROPS)
    meg = bpy.data.objects.new('Megaphone', None); core.link(meg, PROPS)
    mm = M.principled('MegM', '#f4f2ee', rough=0.35, coat=0.6); mr = M.principled('MegR', '#e8343a', rough=0.35, coat=0.6)
    c1 = cone('Meg.bell', 0.035, 0.13, 0.3, mm, meg, PROPS); c1.rotation_euler = (math.radians(90), 0, 0); c1.location = (0, -0.15, 0)
    c2 = cone('Meg.rim', 0.14, 0.14, 0.03, mr, meg, PROPS); c2.rotation_euler = (math.radians(90), 0, 0); c2.location = (0, -0.3, 0)
    P.box('Meg.grip', (0.04, 0.05, 0.12), (0, -0.05, -0.08), mr, meg, PROPS, bevel=0.01)
    B.outline(c1, 0.01); B.outline(c2, 0.01)
    zs = [X.text(f'Z{i}', 'Z', 0.12 + 0.04 * i, '#9fd4ff', (0, 0, 0), rot=(math.radians(90), 0, 0), coll=PROPS, strength=4.0) for i in range(3)]
    shout = X.text('Shout', 'SEND IT!', 0.16, '#ffe35a', (0, 0, 0), coll=PROPS, strength=6.0)
    cam_xy = Vector((-0.1, -2.7, 0))
    for o in zs + [shout]: o.rotation_euler = (math.radians(90), 0, face_yaw(o.location, cam_xy))

    def mid_x(ff):
        return K(ff / FPS, [(641 / FPS, -0.3), (700 / FPS, -0.28), (745 / FPS, 0.02), (790 / FPS, 0.1), (803 / FPS, 0.3),
                            (826 / FPS, 0.3), (842 / FPS, 0.16), (858 / FPS, 0.44), (865 / FPS, 0.46)])
    for ff in FR:
        t = T(ff); f = bf(ff)
        m = mid_x(ff); ry = 0.8
        # guard: sleepy, yawn @695, dozes @718-800, jolted awake by the shout @800, strains @842, slips @856
        yawn = sm(688, 698, ff) - sm(712, 720, ff)
        doze = sm(716, 726, ff) * (1 - sm(799, 804, ff))
        jolt = sm(799, 803, ff) * (1 - sm(818, 830, ff))
        strain = sm(836, 844, ff) * (1 - sm(856, 862, ff) * 0.6)
        lean = -0.12 - 0.05 * yawn + 0.12 * doze - 0.28 * strain
        gloc = Vector((m - 0.95 - 0.08 * strain, ry, 0.72 + 0.01 * math.sin(t * 2)))
        ghands = {'R': Vector((-0.05, -0.42, 0.32)), 'L': Vector((0.05, -0.26, 0.34))}
        if yawn > 0: ghands['L'] = ghands['L'].lerp(Vector((0.1, -0.3, 0.95)), yawn)
        gfeet = {'L': Vector((0.14, -0.15 - 0.12 * strain, -0.66)), 'R': Vector((-0.14, 0.1 + 0.05 * strain, -0.66))}
        gtorso = (lean, 0, 0)
        geyes = min(1.0, 0.45 + 0.55 * max(yawn, doze) + 0.4 * X.blink(t, 2.6)) - 1.2 * jolt - 0.6 * strain
        gmouth = 'o' if (yawn > 0.3 or jolt > 0.3) else ('worried' if strain > 0.2 or ff > 856 else 'flat')
        ghead = (0.15 + 0.4 * doze - 0.35 * yawn - 0.1 * jolt + 0.04 * math.sin(t * 1.3) * doze, 0, 0.15 * doze)
        ag.key(f, gloc, math.pi / 2 - 0.55, hands=ghands, feet=gfeet, torso=gtorso, head=ghead, brow=(0.8 * jolt + 0.6 * strain,) * 2,
               mouth=gmouth, eyes=geyes)
        # craver: bouncy, grin; megaphone up @780-815 shouting @799
        mega = sm(778, 790, ff) * (1 - sm(818, 830, ff))
        bounce = 0.03 * abs(math.sin(t * 7)) * (1 + 1.5 * mega)
        cloc = Vector((m + 0.95, ry, 0.72 + bounce))
        chands = {'L': Vector((0.05, -0.42, 0.32)), 'R': Vector((-0.05, -0.26, 0.34))}
        chands['L'] = chands['L'].lerp(Vector((0.12, -0.22, 0.9)), mega)
        ctorso = (-0.18 + 0.12 * mega - 0.08 * sm(836, 850, ff), 0, 0.05 * math.sin(t * 3))
        cmouth = 'o' if (mega > 0.5 and 795 <= ff < 820) else 'smirk' if 'smirk' in cr._mouths else 'smile'
        chead = (-0.05 - 0.15 * mega, 0, 0.08 * math.sin(t * 2.4))
        ac.key(f, cloc, -math.pi / 2 + 0.55, hands=chands, feet={'L': Vector((0.14, -0.1, -0.66)), 'R': Vector((-0.14, 0.12, -0.66))},
               torso=ctorso, head=chead, brow=(0.9, 0.9) if mega > 0.5 else (0.4, 0.4), mouth=cmouth, eyes=-0.6 * mega + 0.7 * X.blink(t, 2.2, 0.7))
        # rope through the four hands (world)
        gH = {k: ag.hand_world(gloc, math.pi / 2 - 0.55, gtorso, v) for k, v in ghands.items()}
        cH = {k: ac.hand_world(cloc, -math.pi / 2 + 0.55, ctorso, v) for k, v in chands.items()}
        gfront = gH['R']; gback = gH['L'] if yawn < 0.3 else gH['R'] + Vector((-0.2, 0, 0))
        cfront = cH['R'] if True else None
        cback = cH['L'] if mega < 0.3 else cfront + Vector((0.2, 0, 0))
        mid = (gfront + cfront) / 2 + Vector((0, 0, -0.06 - 0.06 * doze))
        pts = [gback + (gback - gfront).normalized() * 0.35 + Vector((0, 0, -0.3)), gback, gfront, mid, cfront, cback,
               cback + (cback - cfront).normalized() * 0.35 + Vector((0, 0, -0.35)), cback + (cback - cfront).normalized() * 0.5 + Vector((0, 0, -0.7))]
        for p_, c_ in zip(rope.data.splines[0].points, pts):
            p_.co = (*c_, 1); p_.keyframe_insert('co', frame=f)
        tok = mid + Vector((0, 0, -0.42)) + Vector((0, 0, 0.01 * math.sin(t * 3)))
        key_world(token.g, f, tok, q_face(Vector((-0.1, -2.7, 1.3)) - tok) @ Quaternion((0, 1, 0), 0.08 * math.sin(t * 2.5)))
        for p_, c_ in zip(string.data.splines[0].points, [mid, tok + Vector((0, 0, 0.3))]):
            p_.co = (*c_, 1); p_.keyframe_insert('co', frame=f)
        token.show('chat', f, 2)
        # megaphone in the craver's left hand
        hw = cH['L']
        key_world(meg, f, hw, Quaternion((0, 0, 1), -math.pi / 2) @ Quaternion((1, 0, 0), 0.25))
        VIS.set(meg, f, mega > 0.05)
        # Zzz rising from the dozing guard
        hc = gloc + Vector((0, 0, 1.25))
        for i, z in enumerate(zs):
            u = ((t * 0.7 + i / 3) % 1.0)
            vis = doze > 0.5 and ff < 799
            z.location = hc + Vector((0.1 + 0.25 * u, 0.0, 0.25 + 0.6 * u)) if vis else Vector((0, 0, -10))
            z.scale = (0.5 + u,) * 3
            z.keyframe_insert('location', frame=f); z.keyframe_insert('scale', frame=f)
        # SEND IT! shout flying from the megaphone toward the guard
        u = (ff - 799) / 24.0
        if 0 <= u <= 1:
            shout.location = hw + Vector((-0.2 - 0.9 * u, 0, 0.25 + 0.3 * u)); shout.scale = (0.6 + 0.8 * u,) * 3
        else:
            shout.location = (0, 0, -10)
        shout.keyframe_insert('location', frame=f); shout.keyframe_insert('scale', frame=f)
        # willpower needle drops at night, LOW flashes on "isn't willpower"
        ang = K(t, [(641 / FPS, 0.9), (705 / FPS, 0.75), (735 / FPS, -0.5), (800 / FPS, -0.75), (842 / FPS, -0.6), (856 / FPS, -1.1)])
        S['needle'].rotation_euler = (0, ang + 0.03 * math.sin(t * 13), 0); S['needle'].keyframe_insert('rotation_euler', frame=f)
        VIS.set(S['low'], f, (ff >= 842 and (ff // 5) % 2 == 0) or (725 <= ff < 760 and (ff // 8) % 2 == 0))
    cam = camera(30, 3.5)

    def move(t):
        tr = [(641, ((-0.75, -0.45, 1.68), (-1.2, 0.8, 1.55), 35)), (690, ((-0.55, -0.8, 1.6), (-1.0, 1.1, 1.75), 32)),
              (712, ((-1.85, -0.55, 0.95), (-1.35, 1.0, 1.55), 26)), (765, ((-1.75, -0.7, 0.95), (-1.25, 1.0, 1.6), 26)),
              (782, ((0.55, -1.0, 1.6), (0.9, 0.85, 1.85), 28)), (812, ((0.6, -1.05, 1.6), (0.95, 0.85, 1.8), 28)),
              (834, ((0.0, -3.0, 1.65), (0.1, 0.9, 1.3), 24)), (865, ((0.05, -3.15, 1.7), (0.15, 0.9, 1.3), 24))]
        return (core.keys([(k / FPS, v[0]) for k, v in tr], t), core.keys([(k / FPS, v[1]) for k, v in tr], t),
                core.keys([(k / FPS, v[2]) for k, v in tr], t))
    bake_cam(cam, move, lambda t: Vector((mid_x(t * FPS), 0.8, 1.2)))
    return cam, [o for o in bpy.data.objects if o.name.startswith('HQ.brand.txt')]


def shot_friend():
    S = bedroom('friend')
    cc = core.collection('Cast')
    hero = make_hero()
    fr = CA.cast('Friend', 'pajamas', hair='curly', hair_color='#4a2c1c', expression='flat', coll=cc)
    ah, af = Actor(hero), Actor(fr)
    fph = Phone('FriendPhone', PROPS, case='#ff7aa2', scale=1.6)
    for o in fr.feet.values(): o.hide_render = True
    blanket = blob('Blanket', (0.64, 1.0, 0.25), (1.3, 3.0, 0.5), M.cloth('BlanketM', '#c8562e', pattern='#ffd9b0', scale=5), PROPS)
    B.outline(blanket, 0.012)
    bl = S['marks']['phone_light']; bl.data.energy = 0
    FLOC = Vector((1.3, 3.3, 0.66))
    pillow_spot = Vector((1.85, 3.95, 0.62))
    CAMP = Vector((-0.5, 1.0, 2.0))
    for ff in FR:
        t = T(ff); f = bf(ff)
        # friend lies face-up; L12 hand creeps to the phone on the pillow @1097-1119; L13 holds it, MUTE @1214, hands it over @1236
        reach = sm(1095, 1119, ff)
        holding = ff >= 1119
        give = sm(1232, 1246, ff)
        mute_tap = sm(1210, 1216, ff) - sm(1218, 1224, ff)
        look_h = sm(1150, 1166, ff)
        fh_L = Vector((0.3, -0.24, 0.32)).lerp(Vector((0.5, -0.12, 0.72)), reach)
        if holding: fh_L = Vector((0.5, -0.12, 0.72)).lerp(Vector((0.12, -0.4, 0.6)), sm(1119, 1135, ff)).lerp(Vector((0.5, -0.45, 0.45)), give)
        fh_R = Vector((-0.3, -0.24, 0.32)).lerp(Vector((0.02, -0.45, 0.64)), mute_tap)
        feyes = (0.0 if ff < 1240 else 0.8 * sm(1250, 1262, ff)) + 0.7 * X.blink(t, 3.6, 0.4)
        fmouth = 'flat' if ff < 1196 else ('worried' if ff < 1226 else 'smile')
        fhead = (0.3, 0, -0.35 * reach * (1 - sm(1119, 1130, ff)) - 0.45 * look_h * (1 - sm(1250, 1262, ff)))
        af.key(f, FLOC, 0.0, tilt=-math.pi / 2, hands={'L': fh_L, 'R': fh_R}, head=fhead, brow=(0.5 * sm(1196, 1206, ff),) * 2,
               mouth=fmouth, eyes=min(1, feyes), poles={'L': fr.shoulder['L'] + Vector((0.6, -0.5, -0.2)), 'R': fr.shoulder['R'] + Vector((-0.6, -0.5, -0.2))})
        hw = af.hand_world(FLOC, 0.0, (0, 0, 0), fh_L, tilt=-math.pi / 2)
        # hero: walks in on the far side of the bed @1127-1160, holds out a hand @1166, takes the phone @1246, smiles
        path = [(2.35, 0.4), (2.35, 1.8), (2.45, 3.0)]
        Lp = X.path_len(path)
        d = X.ease_dist(t, T(1127), T(1160), Lp)
        pos, hd = X.path_at(path, max(0.001, d)); p = X.gait(d, 0.68)
        hd = X.angle_lerp(hd, -1.25, sm(1156, 1170, ff))
        hloc = Vector((pos.x, pos.y, 0.72)) + p['off']
        hh = dict(p['hands'])
        offer = sm(1164, 1176, ff)
        hh['R'] = hh['R'].lerp(Vector((-0.15, -0.5, 0.42)), offer)
        take = sm(1240, 1250, ff)
        hh['R'] = hh['R'].lerp(Vector((-0.1, -0.4, 0.5)), take)
        hh['L'] = hh['L'].lerp(Vector((0.2, -0.2, 0.35)), offer)
        hmouth = 'flat' if ff < 1170 else ('smirk' if ff < 1226 else 'smile')
        hfeet = {k: v.lerp(Vector((0.13 if k == 'L' else -0.13, 0.04, -0.66)), sm(1150, 1159, ff)) for k, v in p['feet'].items()}
        ah.key(f, hloc, hd, hands=hh, feet=hfeet, head=(0.25 - 0.1 * offer, 0, 0.1 * math.sin(t * 1.4)), brow=(0.6 * offer, 0.2 * offer),
               mouth=hmouth, eyes=0.1 + 0.7 * X.blink(t, 3.0, 1.1))
        # phone: on the pillow (story playing) -> friend's hand -> hero's hand
        if not holding:
            key_world(fph.g, f, pillow_spot, q_face(CAMP - pillow_spot))
        elif take < 0.5:
            pp = hw + Vector((0, 0, 0.1))
            key_world(fph.g, f, pp, q_face(CAMP - pp))
        else:
            hhw = ah.hand_world(hloc, hd, (0, 0, 0), hh['R'])
            key_world(fph.g, f, hhw + Vector((0, 0, 0.08)), q_face(CAMP - hhw))
        fph.show('story' if ff < 1218 else 'muted', f)
    cam = camera(32, 3.0)

    def move(t):
        tr = [(1023, ((-0.8, 0.3, 2.35), (1.3, 3.8, 0.55), 28)), (1060, ((-0.2, 1.4, 1.95), (1.4, 3.85, 0.62), 30)),
              (1085, ((1.0, 2.45, 1.65), (1.6, 3.9, 0.7), 34)), (1122, ((0.95, 2.5, 1.62), (1.55, 3.9, 0.74), 34)),
              (1150, ((-0.55, 0.95, 1.85), (1.75, 3.4, 0.95), 30)), (1182, ((-0.45, 1.05, 1.8), (1.75, 3.4, 1.0), 30)),
              (1200, ((0.85, 2.4, 1.75), (1.5, 3.65, 0.9), 34)), (1228, ((0.9, 2.45, 1.72), (1.5, 3.6, 0.9), 34)),
              (1248, ((1.55, 1.35, 0.95), (2.25, 3.05, 1.55), 28)), (1278, ((1.5, 1.45, 0.98), (2.2, 3.0, 1.55), 30))]
        return (core.keys([(k / FPS, v[0]) for k, v in tr], t), core.keys([(k / FPS, v[1]) for k, v in tr], t),
                core.keys([(k / FPS, v[2]) for k, v in tr], t))
    bake_cam(cam, move, lambda t: Vector((1.75, 3.9, 0.65)) if t * FPS < 1140 else (Vector((2.4, 3.0, 1.5)) if t * FPS > 1236 else Vector((1.6, 3.6, 0.85))))
    return cam, []

# ================================================================== build + render

if SID in (1, 2, 4, 6):
    CAM, BRAND = shot_bedroom(SID)
elif SID == 3:
    CAM, BRAND = shot_lab()
elif SID == 5:
    CAM, BRAND = shot_hq()
else:
    CAM, BRAND = shot_friend()
FOG = {3: dict(color=(0.75, 0.85, 0.95), strength=0.22, start=2.5, depth=14), 5: dict(color=(0.55, 0.4, 0.6), strength=0.22, start=3, depth=16)}
core.compositor(bloom=0.4, bloom_size=0.65, threshold=0.9, vignette=0.34, saturation=1.08,
                mist_fog=FOG.get(SID, dict(color=(0.12, 0.14, 0.28), strength=0.25, start=2.0, depth=10)))
core.bake([], FPS, lambda f, t: None)  # force LINEAR on every baked fcurve
print(f'[build] shot {SID} {time.time() - T0:.1f}s')

if a.brand and BRAND:
    C.assert_brand(BRAND, CAM, [bf(f) for f in FR], FPS)
if a.overlap:
    from lib import qa_overlap as QO
    for o in bpy.data.objects:   # glow cards / floating FX are not bodies
        if o.name.startswith(('Z', 'Shout', 'Fairy')) or '.glow' in o.name or o.name in ('DoorCut',): o['qa_ignore'] = True
    contacts = [(r'\.(hand|thumb)', r'Phone|Token|Clip|clip|Meg|Charger', 0.06),    # gripping held props
                (r'\.arm[LR]', r'HeroPhone|FriendPhone|Meg', 0.03),                       # forearm brushing the prop it holds
                (r'\.(body|outer|leg|shoe|hand|thumb)', r'^Blanket', 1.0),       # friend tucked under the blanket
                (r'\.(body|outer)', r'^BR\.bed|^LB\.bed', 0.03)]               # seated / lying on the mattress
    rep = QO.check(BEANS, [bf(f) for f in FR][::3], contacts=contacts, tol=0.01)
    QO.write(rep, a.overlap, f'ex-2am shot {SID}')
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
os.makedirs(a.out, exist_ok=True)
if a.stills:
    for fr_ in req:
        t1 = time.time(); core.render_still(os.path.join(a.out, f'{a.tag}_f{fr_:04d}.png'), fr_)
        print(f'[still] frame {fr_} {time.time() - t1:.1f}s')
if a.anim:
    s.frame_start, s.frame_end = a.start, a.end
    s.render.filepath = os.path.join(a.out, 'f_')
    t1 = time.time(); bpy.ops.render.render(animation=True)
    print(f'[anim] {a.end - a.start + 1} frames {time.time() - t1:.1f}s')
