"""Shared set recipes for Sticky Tales Blender films. Each recipe builds a complete, lit, inked set and returns
a Set (dict) with 'coll', 'marks' (named world positions: where characters stand/sit, props, camera
suggestions) and 'lights'. Rooms are open toward -Y (the camera side) so the default camera looks +Y.

    import sys; sys.path.insert(0, '<repo>/templates/blender')
    from sets import bedroom_night
    S = bedroom_night(era='modern', palette='blue')
    hero_root = S['marks']['bed']              # e.g. lie the hero there

Recipes: bedroom_night, home_living_room, street_road, shop_interior (pharmacy_counter=True), train_carriage,
office (boardroom=True), wedding_hall, school_gate, lab_scan, underwater_car.
All take time ('day'|'night'), era ('modern'|'1960s') and palette overrides where it makes sense.
"""
import bpy, math, random, os
from mathutils import Vector
from lib import core, materials as M, library as LIB, props as P, vehicles as V, ink as INK
from lib.props import MeshBuilder, _kitmats, stripes, tiles

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
LIB.EXTRA_DIRS.append(os.path.join(REPO, 'films', '_blender-pilot', 'downloads'))


def _tex(name):
    return LIB.texture_dir(name)


def _world(kind):
    """kind: interior_day, interior_night, exterior_day, exterior_dusk, exterior_night, underwater"""
    if kind == 'interior_day':
        core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.5, background_strength=1.0)
        core.sun('Sun', rot_deg=(55, 0, 30), energy=3.5, color=(1, 0.93, 0.82))
    elif kind == 'interior_night':
        core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.12, background_strength=0.05, sky_tint=(0.35, 0.45, 1.0))
        core.area('NightFill', (0, -4, 2.6), (75, 0, 0), energy=90, color=(0.45, 0.55, 1.0), size=5)
    elif kind == 'exterior_day':
        core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.9, rotation_deg=40, background_strength=1.15)
        core.sun('Sun', rot_deg=(52, 0, -38), energy=4.2, color=(1.0, 0.93, 0.82), angle_deg=1.5)
    elif kind == 'exterior_dusk':
        core.hdri_world(LIB.hdri('the_sky_is_on_fire'), strength=0.45, background_strength=1.0, sky_tint=(1.0, 0.82, 0.75))
        core.sun('Sun', rot_deg=(86, 0, 186), energy=2.2, color=(1.0, 0.55, 0.32), angle_deg=3)
    elif kind == 'exterior_night':
        core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.06, background_strength=0.08, sky_tint=(0.25, 0.35, 0.9))
        core.sun('Moon', rot_deg=(50, 0, 140), energy=0.25, color=(0.6, 0.7, 1.0))
    elif kind == 'underwater':
        core.hdri_world(LIB.hdri('kloofendal_43d_clear_puresky'), strength=0.12, background_strength=0.0, sky_tint=(0.2, 0.6, 0.7),
                        fog_density=0.0)
        core.sun('Caustic', rot_deg=(20, 0, 0), energy=1.6, color=(0.5, 0.9, 1.0))


def _room(name, w, d, h, wall, floor, coll, window=None, ceiling=True, wall_tex='painted_plaster_wall', trim='#fbf6ee',
          back_door=False):
    """Three-wall room (open front at y=0) with baseboards, crown moulding and optional window(s) in the back
    wall: window=(x_centre, z_bottom, width, height, 'day'|'night'). Returns the room root Empty."""
    g = bpy.data.objects.new(name, None); core.link(g, coll); K = _kitmats()
    wm = M.textured(name + '.wall', _tex(wall_tex), 0.4, tint=wall, tint_amount=0.7, normal_strength=0.3)
    tm = M.principled(name + '.trim', trim, rough=0.4)
    mb = MeshBuilder(name + '.geo')
    FR = 5.0  # floor/walls/ceiling extend 5 m toward the camera so wide shots from y=-3 stay inside the room
    mb.box((w, d + FR, 0.1), (0, (d - FR) / 2, -0.05), floor)
    if window:
        x, zb, ww, wh, tod = window
        # back wall pieces around the opening
        mb.box((x - ww / 2 + w / 2, 0.2, h), ((-w / 2 + x - ww / 2) / 2, d, h / 2), wm)
        mb.box((w / 2 - x - ww / 2, 0.2, h), ((x + ww / 2 + w / 2) / 2, d, h / 2), wm)
        mb.box((ww, 0.2, zb), (x, d, zb / 2), wm); mb.box((ww, 0.2, h - zb - wh), (x, d, (h + zb + wh) / 2), wm)
        for sx in (-1, 1): mb.box((0.08, 0.3, wh), (x + sx * ww / 2, d - 0.02, zb + wh / 2), tm)
        mb.box((ww + 0.2, 0.35, 0.08), (x, d - 0.1, zb), tm); mb.box((ww + 0.16, 0.3, 0.08), (x, d - 0.02, zb + wh), tm)
        mb.box((0.05, 0.12, wh), (x, d, zb + wh / 2), tm); mb.box((ww, 0.12, 0.05), (x, d, zb + wh * 0.55), tm)
        sky = M.emissive(name + '.sky', '#bfe3ff' if tod == 'day' else '#1a2a5a', 2.5 if tod == 'day' else 0.6,
                         base='#bfe3ff' if tod == 'day' else '#101a3a')
        mb.box((ww + 2, 0.05, wh + 2), (x, d + 1.5, zb + wh / 2), sky)
        if tod == 'night':  # distant city lights through the window
            rnd = random.Random(7); lm = M.emissive(name + '.city', '#ffcf7a', 4.0)
            for i in range(26):
                mb.box((0.12, 0.02, 0.18), (x - ww / 2 - 0.8 + rnd.random() * (ww + 1.6), d + 1.45, zb - 0.6 + rnd.random() * (wh + 0.8)), lm)
    else:
        mb.box((w, 0.2, h), (0, d, h / 2), wm)
    for sx in (-1, 1): mb.box((0.2, d + FR, h), (sx * w / 2, (d - FR) / 2, h / 2), wm)
    if ceiling: mb.box((w, d + FR, 0.1), (0, (d - FR) / 2, h + 0.05), M.principled(name + '.ceil', '#f8f4ec', rough=0.9))
    for sx in (-1, 1): mb.box((0.04, d + FR, 0.14), (sx * (w / 2 - 0.12), (d - FR) / 2, 0.07), tm)
    mb.box((w, 0.04, 0.14), (0, d - 0.12, 0.07), tm); mb.box((w, 0.08, 0.1), (0, d - 0.12, h - 0.05), tm)
    if back_door:
        mb.box((1.0, 0.08, 2.1), (w / 2 - 1.2, d - 0.1, 1.05), M.principled(name + '.door', '#d8c0a0', rough=0.5))
        mb.box((1.15, 0.06, 2.2), (w / 2 - 1.2, d - 0.08, 1.1), tm)
    mb.build(g, coll, bevel=0.015)
    return g


def _imp(name, loc, rot=0.0, scale=1.0, coll=None):
    return LIB.import_model(name, location=loc, rotation=(0, 0, rot), scale=scale, coll=coll)


def _frame_pic(name, loc, size, coll, color='#ff6f91', rot=0.0):
    g = bpy.data.objects.new(name, None); core.link(g, coll); g.location = loc; g.rotation_euler = (0, 0, rot)
    P.box(name + '.f', (size[0], 0.04, size[1]), (0, 0, 0), M.principled(name + '.fm', '#2a2228', rough=0.4), g, coll, bevel=0.01)
    P.box(name + '.a', (size[0] * 0.82, 0.05, size[1] * 0.82), (0, -0.01, 0), M.principled(name + '.am', color, rough=0.6), g, coll)
    return g


def finish(S, ink=True, thickness=0.02):
    if ink: INK.ink_world([S['coll']], thickness=thickness, rel=0.003, max_thickness=0.05)
    return S

# ============================================================== recipes

def bedroom_night(era='modern', wall='#3b4a7a', bed='#ff6f91', ink=True, coll_name='Bedroom'):
    """Night bedroom: bed with duvet + pillows, nightstand + lamp, window with city lights, posters, rug,
    desk; phone glow practical (mark 'phone_light' is a point light you can move/animate).
    era='1960s': vintage TV, round lamp, wood desk, no laptop."""
    c = core.collection(coll_name); _world('interior_night'); K = _kitmats()
    floor = M.textured('BR.floor', _tex('Planks037B'), 0.5, tint='#b88a5a', tint_amount=0.4)
    _room('BR', 6.0, 5.0, 2.8, wall, floor, c, window=(-1.2, 1.0, 1.6, 1.3, 'night'))
    mb = MeshBuilder('BR.bed')
    wood = M.principled('BR.wood', '#7a5236', rough=0.5); duv = M.cloth('BR.duvet', bed, pattern='#fff2d8', scale=4)
    sheet = M.cloth('BR.sheet', '#f6f2ea'); pil = M.cloth('BR.pillow', '#f6f2ea')
    mb.box((1.8, 2.2, 0.35), (1.3, 3.6, 0.25), wood); mb.box((1.8, 0.12, 1.1), (1.3, 4.72, 0.55), wood)
    mb.box((1.7, 2.05, 0.22), (1.3, 3.6, 0.52), sheet); mb.box((1.78, 1.5, 0.18), (1.3, 3.25, 0.66), duv)
    for sx in (-1, 1): mb.box((0.62, 0.38, 0.16), (1.3 + sx * 0.42, 4.4, 0.72), pil)
    mb.box((0.55, 0.5, 0.6), (2.65, 4.4, 0.3), wood)
    mb.build(None, c, bevel=0.06)
    lamp = _imp('furn.lampRoundTable' if era == '1960s' else 'furn.lampSquareTable', (2.65, 4.4, 0.6), scale=1.6, coll=c)
    core.point('BR.lamp', (2.65, 4.3, 1.15), energy=160, color=(1.0, 0.7, 0.4), radius=0.15)
    core.area('BR.moon', (-1.2, 6.0, 2.0), (90 + 20, 0, 0), energy=120, color=(0.45, 0.55, 1.0), size=2.0)
    _imp('furn.rugRounded', (0.2, 2.6, 0.01), scale=2.2, coll=c)
    _imp('furn.desk', (-2.2, 4.3, 0), math.pi, 1.6, c); _imp('furn.chairDesk', (-2.2, 3.5, 0), 0.3, 1.6, c)
    _imp('furn.televisionVintage' if era == '1960s' else 'furn.laptop', (-2.2, 4.4, 1.2 if era != '1960s' else 1.15), math.pi, 1.6, c)
    for i, (x, col) in enumerate(((-0.1, '#ffd23f'), (0.6, '#3fc7c0'))):
        _frame_pic(f'BR.poster{i}', (x + 1.2, 4.88, 1.9), (0.5, 0.7), c, col)
    P.text('BR.clock', '2:00', 0.16, M.emissive('BR.clockm', '#ff3b3b', 6), (2.65, 4.2, 0.78), parent=None, coll=c, extrude=0.01,
           font='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
    ph = core.point('BR.phone', (0.9, 3.0, 1.0), energy=8, color=(0.6, 0.8, 1.0), radius=0.05)
    S = dict(coll=c, marks={'bed': Vector((1.3, 3.4, 0.75)), 'pillow': Vector((1.3, 4.3, 0.8)), 'desk_chair': Vector((-2.2, 3.5, 0)),
                            'window': Vector((-1.2, 4.9, 1.6)), 'cam_wide': Vector((0, -3.0, 1.6)), 'phone_light': ph},
             lights=['BR.lamp', 'BR.moon', 'BR.phone'])
    return finish(S, ink)


def home_living_room(era='modern', wall='#f3d9c0', sofa='#3fa7d6', time='day', ink=True, coll_name='Living'):
    """Daylight living room: sofa + cushions, coffee table, TV unit, plant, lamp, framed pictures, rug,
    big window with sky; era='1960s' swaps in a vintage TV and round lamp."""
    c = core.collection(coll_name); _world('interior_day' if time == 'day' else 'interior_night')
    floor = M.textured('LR.floor', _tex('Planks037B'), 0.5, tint='#c99a6a', tint_amount=0.35)
    _room('LR', 7.0, 5.5, 2.9, wall, floor, c, window=(1.6, 0.9, 2.2, 1.5, time), back_door=True)
    _imp('furn.loungeSofaLong', (-1.2, 4.6, 0), math.pi, 1.7, c)
    _imp('furn.tableCoffee', (-1.2, 3.1, 0), 0, 1.7, c); _imp('furn.rugRectangle', (-1.0, 3.2, 0.01), 0, 2.5, c)
    _imp('furn.televisionVintage' if era == '1960s' else 'furn.televisionModern', (-1.2, 1.0, 0.0), 0, 1.6, c)
    _imp('furn.lampRoundFloor', (-3.0, 4.6, 0), 0, 1.6, c); _imp('furn.pottedPlant', (3.0, 4.6, 0), 0, 1.8, c)
    _imp('furn.sideTable', (0.6, 4.6, 0), 0, 1.6, c); _imp('furn.books', (0.6, 4.6, 0.85), 0, 1.6, c)
    for i, x in enumerate((-2.0, -0.6)):
        _frame_pic(f'LR.pic{i}', (x, 5.38, 1.8), (0.6, 0.45), c, ['#ffd23f', '#ff6f91'][i])
    core.area('LR.window', (1.6, 6.0, 1.8), (90 + 15, 0, 0), energy=300 if time == 'day' else 30,
              color=(1, 0.95, 0.88) if time == 'day' else (0.5, 0.6, 1), size=2.5)
    core.point('LR.lamp', (-3.0, 4.5, 1.9), energy=80, color=(1, 0.75, 0.45), radius=0.2)
    S = dict(coll=c, marks={'sofa': Vector((-1.2, 4.3, 0.5)), 'door': Vector((2.3, 5.3, 0)), 'tv': Vector((-1.2, 1.0, 0.8)),
                            'centre': Vector((0.5, 2.6, 0)), 'cam_wide': Vector((0, -3.2, 1.7))}, lights=['LR.window', 'LR.lamp'])
    return finish(S, ink)


def street_road(time='day', police=True, speed_camera=True, ink=True, coll_name='Street', length=160, seed=2):
    """Two-lane road with sidewalks, detailed deco shopfronts on one side, palms/lamps, parked cars, a police
    cruiser (marks['police'] rig, light bar materials in marks['police_lights']) and a speed-camera pole with a
    readable sign + flash light (marks['flash'], animate its energy)."""
    c = core.collection(coll_name); _world({'day': 'exterior_day', 'dusk': 'exterior_dusk', 'night': 'exterior_night'}[time])
    road_m = M.wet_asphalt(_tex('asphalt_02'), wetness=0.2 if time == 'day' else 0.7, puddle_cover=0.2 if time == 'day' else 0.4)
    side_m = M.textured('ST.side', _tex('PavingStones092'), 0.5, tint='#ecdccc', tint_amount=0.35)
    P.box('ST.road', (12, length, 0.1), (0, length / 2 - 20, -0.05), road_m, coll=c)
    for sx in (-1, 1):
        P.box('ST.side', (5, length, 0.18), (sx * 8.5, length / 2 - 20, 0.09), side_m, coll=c)
        P.box('ST.curb', (0.3, length, 0.2), (sx * 6.1, length / 2 - 20, 0.1), M.principled('ST.curbm', '#f2ece4', rough=0.6), coll=c, bevel=0.03)
    yel = M.principled('ST.y', '#f2b631', rough=0.4); wh = M.principled('ST.w', '#f2f0ea', rough=0.4)
    for i in range(int(length / 5)):
        P.box('ST.dash', (0.14, 2.4, 0.012), (0, -18 + i * 5, 0.006), yel, coll=c)
    for sx in (-1, 1): P.box('ST.edge', (0.12, length, 0.012), (sx * 5.6, length / 2 - 20, 0.006), wh, coll=c)
    pal = [('#f7b8c8', '#2fb3a8', ('#2fb3a8', '#fff4ea')), ('#ffe2a8', '#ff6f91', ('#ff6f91', '#fff4ea')),
           ('#c9ecf5', '#ff8a3d', ('#ff8a3d', '#fff4ea')), ('#d9c6f2', '#3fc7c0', ('#5b7cff', '#fff4ea'))]
    y = -18; i = 0
    while y < length - 30:
        wd = [14, 17, 12][i % 3]; w_, acc, aw = pal[i % 4]
        P.deco_hotel(f'ST.b{i}', (-11.0, y + wd / 2, 0), 90, wd, 12, 3 + i % 3, _tex('painted_plaster_wall'), wall=w_, accent=acc,
                     awning=aw, seed=seed * 10 + i, coll=c, fin=i % 2 == 0, sign=['HOTEL', 'CORAL', 'TIDES'][i % 3],
                     neon=time != 'day', number=100 + 4 * i)
        y += wd + 0.4; i += 1
    rnd = random.Random(seed)
    for k in range(int(length / 14)):
        p = P.palm(f'ST.palm{k}', (8.0 + (k % 2) * 1.5, -14 + k * 14 + rnd.uniform(-2, 2), 0.18), height=rnd.uniform(7, 10),
                   lean=(rnd.uniform(-0.6, 1.0), rnd.uniform(-0.4, 0.4)), seed=seed * 50 + k, coll=c, fronds=13)
        _imp('street_lamp_02', (-6.6, -10 + k * 14, 0.18), math.radians(90), 1.15, c)
    marks = {'cam_low': Vector((1.5, -12, 1.0)), 'lane_in': Vector((-2.0, 0, 0)), 'lane_out': Vector((2.0, 0, 0)),
             'sidewalk': Vector((-8.0, 4.0, 0.18))}
    for k in range(4):
        rig, _ = V.build_car(f'ST.park{k}', paint=['#ff6f91', '#7fc8f8', '#f5c518', '#f2f0ea'][k], convertible=k % 2 == 0, coll=c, lamp_strength=0)
        rig.location = (4.8, 6 + k * 13, 0); rig.rotation_euler = (0, 0, math.pi)
    if police:
        cop, cp = V.build_car('ST.police', paint=M.car_paint('#1d2230', 'ST.copPaint', 0.25), convertible=False, police=True, coll=c, lamp_strength=2.5)
        for sx in (-1, 1):
            P.box('ST.copDoor', (0.02, 1.1, 0.3), (sx * 0.965, 0.0, 0.62), M.principled('ST.copWhite', '#ecebe6', rough=0.3, coat=1.0), cop, c, bevel=0.01)
        cop.location = (-2.0, 30, 0)
        marks['police'] = cop; marks['police_lights'] = cp['lightbar']; marks['police_wheels'] = cp['wheels']
    if speed_camera:
        g = bpy.data.objects.new('ST.speedcam', None); core.link(g, c); g.location = (6.6, 14, 0.18)
        grey = M.principled('ST.pole', '#8a9098', rough=0.35, metal=0.6); yb = M.principled('ST.camyel', '#ffc21a', rough=0.35, coat=0.5)
        P.cylinder('ST.pole', 0.08, 4.2, (0, 0, 2.1), grey, g, c)
        P.box('ST.camhouse', (0.6, 0.9, 0.7), (0, -0.2, 4.1), yb, g, c, bevel=0.05)
        P.cylinder('ST.lens', 0.12, 0.1, (0, -0.68, 4.1), M.principled('ST.lensm', '#0a0a10', rough=0.05, coat=1), g, c, rot=(math.pi / 2, 0, 0))
        sg = P.neon_sign('ST.camsign', 'SPEED\nCAMERA', 0.28, '#1a1a1e', (0, -0.05, 2.7), (0, 0, 0), g, c, board='#ffffff', strength=0.0)
        fl = core.point('ST.flash', (6.6, 13.2, 4.1), energy=0, color=(1, 1, 1), radius=0.1); marks['flash'] = fl
        marks['speed_camera'] = g
    S = dict(coll=c, marks=marks, lights=[])
    return finish(S, ink, 0.03)


def shop_interior(pharmacy_counter=False, shop_name='MINI MART', wall='#e8f4ea', time='day', ink=True, coll_name='Shop'):
    """Shop / pharmacy interior: stocked shelving aisles, counter with till, ceiling light strips, readable
    signage (shop name, aisle labels, 'PHARMACY' + prescription counter with a cross if pharmacy_counter)."""
    c = core.collection(coll_name); _world('interior_day'); K = _kitmats()
    floor = tiles('SH.floor', '#f4f0e6', '#d9d2c4', 0.5)
    _room('SH', 9.0, 8.0, 3.2, wall, floor, c, window=None)
    prods = P._products(); rnd = random.Random(4)
    mb = MeshBuilder('SH.fit'); shelf = M.principled('SH.shelf', '#f6f2ea', rough=0.5)
    for ax in (-2.6, 0.0):  # two aisles
        mb.box((0.9, 5.0, 1.8), (ax, 3.6, 0.9), shelf)
        for side in (-1, 1):
            for r_ in range(4):
                z = 0.3 + r_ * 0.42
                mb.box((0.06, 4.8, 0.03), (ax + side * 0.47, 3.6, z), K['steel'])
                for j in range(22):
                    if rnd.random() < 0.12: continue
                    h = rnd.uniform(0.14, 0.32)
                    mb.box((0.18, 0.17, h), (ax + side * 0.36, 1.25 + j * 0.215, z + 0.02 + h / 2), rnd.choice(prods))
    # back wall shelving
    for r_ in range(5):
        z = 0.4 + r_ * 0.45
        mb.box((7.5, 0.4, 0.04), (0, 7.75, z), shelf)
        for j in range(34):
            if rnd.random() < 0.15: continue
            h = rnd.uniform(0.15, 0.36); mb.box((0.17, 0.25, h), (-3.6 + j * 0.218, 7.75, z + 0.02 + h / 2), rnd.choice(prods))
    # counter
    cm = M.principled('SH.counter', '#2fb3a8' if not pharmacy_counter else '#ffffff', rough=0.35, coat=0.4)
    mb.box((2.8, 0.8, 1.05), (2.9, 2.2, 0.525), cm); mb.box((2.9, 0.9, 0.06), (2.9, 2.2, 1.08), K['dark'])
    mb.box((0.45, 0.35, 0.3), (2.3, 2.2, 1.26), K['dark'])
    for i in range(2): mb.box((8.4, 0.25, 0.05), (0, 2.5 + i * 3, 3.12), K['ceil'])
    mb.build(None, c, bevel=0.01)
    P.text('SH.till', '3.50', 0.09, M.emissive('SH.tillm', '#7fffa0', 5), (2.3, 2.0, 1.32), coll=c, extrude=0.005,
           font='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
    name = 'PHARMACY' if pharmacy_counter else shop_name
    P.neon_sign('SH.name', name, 0.45, '#ffffff', (0, 7.5, 2.75), (0, 0, 0), None, c, board='#2fb3a8' if not pharmacy_counter else '#2a9d55', strength=2.5,
                font='/System/Library/Fonts/Supplemental/Arial Black.ttf')
    for i, (ax, lab) in enumerate(((-2.6, 'SNACKS'), (0.0, 'DRINKS'))):
        P.neon_sign(f'SH.aisle{i}', lab, 0.2, '#1a1a1e', (ax, 1.0, 2.55), (0, 0, 0), None, c, board='#ffd23f', strength=0.0)
    if pharmacy_counter:
        g = bpy.data.objects.new('SH.cross', None); core.link(g, c); g.location = (2.9, 7.4, 2.4)
        gm = M.emissive('SH.crossm', '#2bd96b', 5)
        P.box('SH.c1', (0.6, 0.1, 0.2), (0, 0, 0), gm, g, c); P.box('SH.c2', (0.2, 0.1, 0.6), (0, 0, 0), gm, g, c)
        P.neon_sign('SH.rx', 'PRESCRIPTIONS', 0.16, '#1a1a1e', (2.9, 1.78, 1.25), (0, 0, 0), None, c, board='#ffffff', strength=0)
    S = dict(coll=c, marks={'counter_back': Vector((2.9, 2.9, 0)), 'counter_front': Vector((2.9, 1.3, 0)),
                            'aisle': Vector((-1.3, 3.0, 0)), 'cam_wide': Vector((0, -3.5, 1.8))}, lights=[])
    return finish(S, ink)


def pharmacy_counter(**kw):
    return shop_interior(pharmacy_counter=True, **kw)


def train_carriage(time='day', ink=True, coll_name='Train', doors_open=0.0, line='SG'):
    """Metro carriage interior: long bench seats both sides, grab poles + hanging handles, sliding doors
    (marks['doors'] = (L, R) objects; slide them along X to open), route map strip with station dots,
    window panels with a passing tunnel/city light (emissive), LED destination sign."""
    c = core.collection(coll_name); _world('interior_day'); K = _kitmats()
    W, L, H = 2.9, 14.0, 2.4
    mb = MeshBuilder('TR.shell')
    body = M.principled('TR.body', '#e8ecef', rough=0.35); seat = M.cloth('TR.seat', '#2f6fd6', pattern='#ffd23f', scale=12)
    floor = M.principled('TR.floor', '#7a8088', rough=0.6); win = M.emissive('TR.win', '#bfe3ff' if time == 'day' else '#2a3a6a', 1.8, base='#bfe3ff')
    mb.box((W, L, 0.1), (0, L / 2 - 2, -0.05), floor)
    mb.box((W, L, 0.1), (0, L / 2 - 2, H), body)
    for sx in (-1, 1):
        mb.box((0.1, L, H), (sx * W / 2, L / 2 - 2, H / 2), body)
        mb.box((0.06, L, 0.8), (sx * (W / 2 - 0.06), L / 2 - 2, 1.45), win)
        for k in range(int(L / 1.6)): mb.box((0.08, 0.12, 0.85), (sx * (W / 2 - 0.08), -2 + k * 1.6, 1.45), body)
        mb.box((0.5, L - 3, 0.12), (sx * (W / 2 - 0.3), L / 2 - 2, 0.45), seat)
        mb.box((0.12, L - 3, 0.5), (sx * (W / 2 - 0.1), L / 2 - 2, 0.75), seat)
        mb.box((0.04, L, 0.04), (sx * 0.7, L / 2 - 2, 2.0), K['steel'])   # handle rail
        for k in range(16):
            y = -1.5 + k * 0.85
            mb.cyl(0.012, 0.25, (sx * 0.7, y, 1.86), K['steel'], 8)
            mb.box((0.12, 0.03, 0.14), (sx * 0.7, y, 1.7), M.principled('TR.handle', '#ffd23f', rough=0.4))
    for k in range(4): mb.cyl(0.025, H, (0, 1.5 + k * 3, H / 2), K['steel'], 12)
    for k in range(3): mb.box((0.4, L, 0.03), (0, L / 2 - 2, H - 0.03), K['ceil'])
    mb.build(None, c, bevel=0.012)
    doors = []
    dm = M.principled('TR.door', '#c8ced6', rough=0.3, metal=0.3)
    for sx in (-1, 1):
        d = P.box(f'TR.door{sx}', (0.6, 0.06, 2.0), (sx * 0.3 + sx * doors_open, L - 2.05, 1.0), dm, coll=c, bevel=0.02)
        P.box(f'TR.dwin{sx}', (0.4, 0.07, 0.9), (0, 0, 0.3), win, d, c); doors.append(d)
    P.neon_sign('TR.dest', 'NEXT: ORCHARD', 0.13, '#ff9a2a', (0, L - 2.1, 2.2), (0, 0, 0), None, c, board='#101014', strength=6,
                font='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
    mapg = bpy.data.objects.new('TR.map', None); core.link(mapg, c); mapg.location = (-W / 2 + 0.07, 4, 2.0); mapg.rotation_euler = (0, 0, math.radians(-90))
    P.box('TR.mapb', (4.0, 0.02, 0.22), (0, 0, 0), M.principled('TR.mapm', '#ffffff', rough=0.6), mapg, c)
    P.box('TR.line', (3.8, 0.03, 0.03), (0, -0.01, 0), M.principled('TR.linem', '#d0312d', rough=0.5), mapg, c)
    for i in range(8): P.cylinder('TR.stop', 0.04, 0.03, (-1.8 + i * 0.52, -0.02, 0), M.principled('TR.dot', '#ffffff', rough=0.4), mapg, c, rot=(math.pi / 2, 0, 0))
    S = dict(coll=c, marks={'seat_L': Vector((-1.15, 4.0, 0.45)), 'seat_R': Vector((1.15, 4.0, 0.45)), 'aisle': Vector((0, 3.0, 0)),
                            'doors': doors, 'cam_wide': Vector((0.5, -1.9, 1.6))}, lights=[])
    return finish(S, ink, 0.015)


def office(boardroom=False, wall='#eef1f4', era='modern', ink=True, coll_name='Office'):
    """Office (desks, monitors, chairs, plants, wall clock, whiteboard with a chart) or boardroom (long table,
    chairs, wall screen with a falling/rising chart, city window). era='2000s' gives chunky monitors."""
    c = core.collection(coll_name); _world('interior_day'); K = _kitmats()
    floor = M.principled('OF.carpet', '#5a6478', rough=0.95)
    _room('OF', 10.0, 7.0, 3.0, wall, floor, c, window=(2.5, 0.9, 3.5, 1.7, 'day'))
    if boardroom:
        mb = MeshBuilder('OF.table'); mb.box((1.8, 4.8, 0.08), (-1.0, 3.5, 0.78), M.principled('OF.top', '#3a2a22', rough=0.25, coat=0.6))
        mb.box((1.2, 4.2, 0.7), (-1.0, 3.5, 0.37), K['dark']); mb.build(None, c, bevel=0.03)
        for k in range(5):
            for sx in (-1, 1): _imp('furn.chairModernCushion', (-1.0 + sx * 1.25, 1.6 + k * 0.95, 0), math.radians(90 * -sx), 1.5, c)
        scr = P.box('OF.screen', (2.6, 0.06, 1.5), (-1.0, 6.85, 1.7), M.emissive('OF.scr', '#f4f6fa', 1.8, base='#ffffff'), coll=c, bevel=0.02)
        bars = M.principled('OF.bar', '#e8343a', rough=0.5)
        for i, h in enumerate((1.0, 0.8, 0.55, 0.35, 0.15)):
            P.box('OF.chartbar', (0.3, 0.02, h), (-2.0 + i * 0.5, 6.8, 1.05 + h / 2), bars, coll=c)
        P.text('OF.chartt', 'MARKET SHARE', 0.14, M.principled('OF.ct', '#1a1a1e', rough=0.5), (-1.0, 6.8, 2.3), coll=c, extrude=0.005)
        marks = {'head_of_table': Vector((-1.0, 6.2, 0)), 'chair0': Vector((-2.25, 1.6, 0)), 'screen': Vector((-1.0, 6.85, 1.7)),
                 'cam_wide': Vector((-1.0, -2.5, 2.0))}
    else:
        for k in range(3):
            for r_ in range(2):
                x, y = -3.2 + k * 2.6, 2.2 + r_ * 2.4
                _imp('furn.desk', (x, y, 0), 0, 1.6, c); _imp('furn.chairDesk', (x, y - 0.8, 0), math.pi, 1.6, c)
                _imp('furn.computerScreen', (x, y + 0.1, 0.75), 0, 1.6, c)
        _imp('furn.pottedPlant', (4.4, 6.4, 0), 0, 2.0, c); _imp('ph.wall_clock', (-3.0, 6.85, 2.3), 0, 1.2, c)
        wb = P.box('OF.wb', (2.2, 0.04, 1.2), (-1.0, 6.85, 1.6), M.principled('OF.wbm', '#fbfbf8', rough=0.3), coll=c, bevel=0.02)
        P.text('OF.wbt', 'Q3 GOALS', 0.18, M.principled('OF.ink', '#2f6fd6', rough=0.5), (-1.0, 6.8, 1.95), coll=c, extrude=0.003)
        marks = {'desk0': Vector((-3.2, 1.4, 0)), 'aisle': Vector((-1.9, 3.4, 0)), 'cam_wide': Vector((0, -3.0, 1.8))}
    for i in range(3): P.box('OF.light', (0.3, 6.0, 0.04), (-3 + i * 3, 3.5, 2.97), K['ceil'], coll=c)
    S = dict(coll=c, marks=marks, lights=[])
    return finish(S, ink)


def wedding_hall(palette=('#ffffff', '#ff9ab5', '#ffd23f'), ink=True, coll_name='Wedding'):
    """Wedding hall: flower arch over a stage, aisle carpet with rows of white chairs, round guest tables with
    cloths + centrepieces, string lights, a 'JUST MARRIED' banner and a cake table."""
    c = core.collection(coll_name); _world('interior_day'); K = _kitmats()
    floor = M.textured('WD.floor', _tex('Planks037B'), 0.5, tint='#e8d6be', tint_amount=0.5)
    _room('WD', 14.0, 12.0, 4.2, '#fbf3ea', floor, c, window=(0, 1.2, 4.0, 2.4, 'day'))
    mb = MeshBuilder('WD.fit')
    carpet = M.cloth('WD.carpet', palette[1]); white = M.principled('WD.white', '#fbfaf6', rough=0.4)
    mb.box((1.6, 10, 0.02), (0, 5.5, 0.01), carpet)
    mb.box((5.0, 2.5, 0.35), (0, 10.4, 0.175), white)
    for row in range(6):
        for sx in (-1, 1):
            for k in range(3):
                x = sx * (1.3 + k * 0.7); y = 2.2 + row * 1.1
                mb.box((0.5, 0.5, 0.06), (x, y, 0.48), white); mb.box((0.5, 0.06, 0.5), (x, y + 0.22, 0.78), white)
                for lx in (-0.2, 0.2):
                    for ly in (-0.2, 0.2): mb.box((0.04, 0.04, 0.46), (x + lx, y + ly, 0.23), white)
    mb.build(None, c, bevel=0.01)
    # flower arch
    fl = [M.principled(f'WD.fl{i}', col, rough=0.5) for i, col in enumerate(palette)] + [M.principled('WD.leaf', '#3a8a4a', rough=0.6)]
    rnd = random.Random(5); mbf = MeshBuilder('WD.arch')
    for i in range(70):
        a = math.pi * i / 69
        mbf.cyl(rnd.uniform(0.09, 0.16), 0.12, (math.cos(a) * 2.0 + rnd.uniform(-0.1, 0.1), 10.6, 0.35 + math.sin(a) * 2.8 + rnd.uniform(-0.1, 0.1)),
                rnd.choice(fl), 10, rot=(math.pi / 2, 0, 0))
    mbf.build(None, c, bevel=0.0)
    lights = M.emissive('WD.bulb', '#ffe2a8', 8)
    for sx in (-1, 1):
        for k in range(24):
            y = 0.5 + k * 0.45
            P.cylinder('WD.bulb', 0.03, 0.03, (sx * 3.5, y, 3.6 - 0.25 * math.sin(k / 23 * math.pi * 3) ** 2), lights, coll=c)
    P.neon_sign('WD.banner', 'JUST MARRIED', 0.4, '#ffffff', (0, 11.6, 3.5), (0, 0, 0), None, c, board=palette[1], strength=1.5,
                font='/System/Library/Fonts/Supplemental/Bodoni 72.ttc')
    for k, (x, y) in enumerate(((-5.2, 4), (5.2, 4), (-5.2, 8), (5.2, 8))):
        P.cylinder('WD.table', 0.8, 0.75, (x, y, 0.375), M.cloth('WD.cloth', '#fbfaf6'), coll=c)
        P.cylinder('WD.centre', 0.15, 0.3, (x, y, 0.9), fl[1], coll=c)
    P.cylinder('WD.cake1', 0.35, 0.3, (4.5, 10.4, 1.0), white, coll=c); P.cylinder('WD.cake2', 0.25, 0.25, (4.5, 10.4, 1.27), white, coll=c)
    P.box('WD.caketable', (1.2, 0.8, 0.85), (4.5, 10.4, 0.425), M.cloth('WD.ct', palette[1]), coll=c)
    core.area('WD.key', (0, 4, 4.1), (0, 0, 0), energy=500, color=(1, 0.92, 0.85), size=8)
    S = dict(coll=c, marks={'altar': Vector((0, 10.2, 0.35)), 'aisle_start': Vector((0, 1.0, 0)), 'guest_table': Vector((-5.2, 4, 0)),
                            'cam_wide': Vector((0, -2.5, 2.2))}, lights=['WD.key'])
    return finish(S, ink)


def school_gate(time='day', school_name='MAPLE HIGH', ink=True, coll_name='School'):
    """School front: brick building with big windows and clock, gate + fence, name sign, flagpole without a
    flag (rule: no flags), crossing with a lollipop sign, bike rack, trees, bench."""
    c = core.collection(coll_name); _world('exterior_day' if time == 'day' else 'exterior_dusk'); K = _kitmats()
    P.box('SC.ground', (80, 60, 0.1), (0, 10, -0.05), M.textured('SC.grass', _tex('Ground054'), 0.3, tint='#7fbf5a', tint_amount=0.5), coll=c)
    P.box('SC.path', (4, 14, 0.12), (0, 3, 0.06), M.textured('SC.pathm', _tex('PavingStones092'), 0.5, tint='#e8d8c8', tint_amount=0.3), coll=c)
    P.box('SC.road', (80, 8, 0.1), (0, -7, -0.04), M.textured('SC.roadm', _tex('asphalt_02'), 0.25, tint='#5a5a66', tint_amount=0.4), coll=c)
    brick = M.textured('SC.brick', _tex('painted_plaster_wall'), 0.4, tint='#c8644a', tint_amount=0.75)
    mb = MeshBuilder('SC.bld'); trim = M.principled('SC.trim', '#f6f2ea', rough=0.5)
    mb.box((26, 10, 9), (0, 16, 4.5), brick); mb.box((8, 10.5, 11), (0, 15.8, 5.5), brick)
    mb.box((26.4, 10.4, 0.4), (0, 16, 9.2), trim)
    for fl in range(2):
        for k in range(10):
            x = -12 + k * 2.6
            if abs(x) < 4: continue
            mb.box((1.6, 0.06, 1.8), (x, 10.97, 2.4 + fl * 3.6), K['glass'])
            mb.box((1.8, 0.2, 0.12), (x, 10.9, 1.45 + fl * 3.6), trim); mb.box((0.06, 0.1, 1.8), (x, 10.93, 2.4 + fl * 3.6), trim)
    mb.box((3.0, 0.3, 3.2), (0, 10.6, 1.6), M.principled('SC.door', '#2f6fd6', rough=0.4)); mb.box((3.4, 0.4, 0.3), (0, 10.5, 3.35), trim)
    mb.cyl(0.9, 0.12, (0, 10.4, 9.0), M.principled('SC.clock', '#fbfaf4', rough=0.4), 32, rot=(math.pi / 2, 0, 0))
    for k in range(30):  # fence
        x = -15 + k * 1.0
        if abs(x) < 2.0: continue
        mb.box((0.06, 0.06, 1.4), (x, 0.0, 0.7), K['dark'])
    mb.box((13, 0.06, 0.06), (-8.5, 0, 1.3), K['dark']); mb.box((13, 0.06, 0.06), (8.5, 0, 1.3), K['dark'])
    mb.build(None, c, bevel=0.02)
    for sx in (-1, 1):
        P.box('SC.post', (0.5, 0.5, 2.2), (sx * 2.2, 0, 1.1), brick, coll=c, bevel=0.03)
        P.box('SC.gate', (1.9, 0.05, 1.5), (sx * 1.05, -0.05, 0.85), M.principled('SC.gatem', '#1d2c4c', rough=0.4, metal=0.5), coll=c)
    P.neon_sign('SC.name', school_name, 0.6, '#ffffff', (0, 10.3, 7.2), (0, 0, 0), None, c, board='#1d2c4c', strength=0,
                font='/System/Library/Fonts/Supplemental/Copperplate.ttc')
    P.text('SC.hands', '8:00', 0.3, M.principled('SC.ink', '#1a1a1e', rough=0.5), (0, 10.3, 9.0), coll=c, extrude=0.01)
    P.cylinder('SC.flagpole', 0.06, 10, (9, 9, 5), M.chrome('SC.pole'), coll=c)
    rnd = random.Random(3)
    for k in range(6):
        _imp('citysub.tree-large', (-18 + k * 7 + rnd.uniform(-1, 1), 6 + rnd.uniform(-1, 1), 0), rnd.uniform(0, 6), 2.6, c)
    _imp('furn.bench', (5, 2.5, 0), 0, 1.8, c)
    S = dict(coll=c, marks={'gate': Vector((0, -0.5, 0)), 'door': Vector((0, 10.2, 0)), 'pavement': Vector((-4, -2, 0)),
                            'cam_wide': Vector((0, -10, 1.8))}, lights=[])
    return finish(S, ink, 0.03)


def lab_scan(ink=True, coll_name='Lab'):
    """Brain-scan lab: MRI-style ring scanner with sliding bed (marks['bed'] object, slide along +Y), control
    desk with monitors showing a brain scan graphic whose 'reward' region glows (marks['glow_mat'] material:
    animate Emission Strength), lab benches, posters, cool clinical lighting."""
    c = core.collection(coll_name); _world('interior_day'); K = _kitmats()
    floor = tiles('LB.floor', '#e8eef2', '#cfd8e0', 0.6)
    _room('LB', 10.0, 8.0, 3.2, '#dfe9ef', floor, c, window=None)
    mb = MeshBuilder('LB.scan'); white = M.principled('LB.white', '#f6f8fa', rough=0.25, coat=0.6)
    teal = M.principled('LB.teal', '#2fb3a8', rough=0.35)
    mb.box((3.0, 1.6, 3.0), (-1.5, 5.6, 1.5), white)
    mb.cyl(0.75, 1.7, (-1.5, 5.6, 1.45), K['dark'], 40, rot=(math.pi / 2, 0, 0))
    mb.box((3.02, 0.1, 0.2), (-1.5, 4.78, 2.6), teal)
    mb.box((0.8, 2.6, 0.6), (-1.5, 3.3, 0.5), white)
    mb.build(None, c, bevel=0.06)
    bed = P.box('LB.bed', (0.7, 2.2, 0.12), (-1.5, 3.3, 0.86), M.cloth('LB.bedm', '#7fc8c0'), coll=c, bevel=0.04)
    # control desk + monitors with brain graphic
    P.box('LB.desk', (2.6, 0.9, 0.8), (2.8, 2.2, 0.4), white, coll=c, bevel=0.04)
    glow = M.emissive('LB.reward', '#ff4f2a', 1.0, base='#ff7a3a')
    for i in range(2):
        g = bpy.data.objects.new(f'LB.mon{i}', None); core.link(g, c); g.location = (2.3 + i * 1.0, 2.4, 1.25)
        P.box('LB.monb', (0.85, 0.06, 0.55), (0, 0, 0), K['dark'], g, c, bevel=0.02)
        P.box('LB.monscr', (0.78, 0.065, 0.48), (0, -0.005, 0), M.emissive('LB.scr', '#0e1a2a', 1.0, base='#0e1a2a'), g, c)
        br = P.box('LB.brain', (0.36, 0.07, 0.28), (0, -0.01, 0), M.emissive('LB.brainm', '#8fb8e8', 1.5, base='#8fb8e8'), g, c, bevel=0.1)
        P.box('LB.rew', (0.1, 0.075, 0.08), (0.03, -0.015, -0.03), glow, g, c, bevel=0.03)
    P.text('LB.label', 'REWARD', 0.07, M.emissive('LB.lt', '#ffffff', 3), (2.3, 2.36, 0.95), coll=c, extrude=0.002)
    _imp('ph.steel_frame_shelves_01', (4.2, 6.6, 0), 0, 1.2, c); _imp('furn.chairDesk', (2.8, 1.4, 0), math.pi, 1.6, c)
    P.neon_sign('LB.sign', 'BRAIN IMAGING', 0.25, '#ffffff', (2.8, 7.85, 2.5), (0, 0, 0), None, c, board='#2fb3a8', strength=0)
    core.area('LB.key', (0, 3, 3.1), (0, 0, 0), energy=600, color=(0.9, 0.97, 1.0), size=6)
    S = dict(coll=c, marks={'bed': bed, 'glow_mat': glow, 'operator': Vector((2.8, 1.4, 0)), 'scanner': Vector((-1.5, 5.6, 1.45)),
                            'cam_wide': Vector((0.5, -3.0, 1.9))}, lights=['LB.key'])
    return finish(S, ink)


def underwater_car(paint='#c0392b', water_level=1.0, ink=True, coll_name='Underwater'):
    """Car-sinking rig: a smooth hardtop car on a murky riverbed, interior water surface plane at
    marks['water'] (animate its z from 0.4 to the roof), bubbles, god-ray light from above, side window
    object marks['window_L'] (hide/scale it to 'open' the window). Volumetric-free: blue mist via fog_box
    is optional; the water look comes from a tinted fresnel surface + caustic-ish light."""
    c = core.collection(coll_name); _world('underwater')
    P.box('UW.bed', (40, 40, 0.2), (0, 0, -0.1), M.textured('UW.mud', _tex('Ground054'), 0.3, tint='#3a5a4a', tint_amount=0.6), coll=c)
    rnd = random.Random(2)
    for k in range(12):
        _imp('nature.cliff_block_rock', (rnd.uniform(-12, 12), rnd.uniform(4, 14), -0.3), rnd.uniform(0, 6), rnd.uniform(0.6, 1.4), c)
    car, parts = V.build_car('UW.car', paint=paint, convertible=False, coll=c, lamp_strength=1.5)
    car.rotation_euler = (math.radians(4), math.radians(-6), 0)
    wm = M.principled('UW.watersurf', '#2a8aa0', rough=0.05, spec=1.0); wm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.55
    wm.surface_render_method = 'BLENDED'
    water = P.box('UW.water', (1.6, 2.0, 0.02), (0, 0.3, water_level), wm, car, c)
    sky = P.box('UW.surface', (60, 60, 0.05), (0, 0, 9), M.emissive('UW.surf', '#7fd8e8', 1.2, base='#2a8aa0'), coll=c)
    core.spot('UW.rays', (1, -2, 8.5), (10, 0, 0), energy=4000, color=(0.6, 0.95, 1.0), size_deg=40, blend=0.8, radius=0.5)
    bub = M.emissive('UW.bub', '#dff6ff', 1.2, base='#dff6ff')
    bubs = []
    for k in range(30):
        b = P.box('UW.bubble', (1, 1, 1), (rnd.uniform(-1, 1), rnd.uniform(-1, 1.5), rnd.uniform(1.2, 3)), bub, coll=c)
        b.scale = (rnd.uniform(0.03, 0.08),) * 3
        sub = b.modifiers.new('S', 'SUBSURF'); sub.levels = sub.render_levels = 3
        bubs.append(b)
    win = [o for o in car.children if o.name.startswith('UW.car.cabin')]
    S = dict(coll=c, marks={'car': car, 'water': water, 'bubbles': bubs, 'cabin': win[0] if win else None,
                            'driver_seat': Vector((0.38, 0.1, 0.62)), 'cam_inside': Vector((-0.2, -0.9, 1.15)),
                            'cam_outside': Vector((3.5, -3.5, 1.6))}, lights=['UW.rays'])
    fog = core.fog_box((0, 3, 4), (40, 40, 10), density=0.0, color=(0.3, 0.7, 0.8))  # placeholder volume (density 0 = off)
    fog.hide_render = True
    return finish(S, ink, 0.02)


RECIPES = {'bedroom_night': bedroom_night, 'home_living_room': home_living_room, 'street_road': street_road,
           'shop_interior': shop_interior, 'pharmacy_counter': pharmacy_counter, 'train_carriage': train_carriage,
           'office': office, 'boardroom': lambda **k: office(boardroom=True, **k), 'wedding_hall': wedding_hall,
           'school_gate': school_gate, 'lab_scan': lab_scan, 'underwater_car': underwater_car}
