# Sticky Tales Blender pipeline (templates/blender)

Fully scripted Blender 5.3 (bpy) production: no GUI, deterministic, so agents can generate shots/films headless.
## Run

A film builds itself from `films/<name>/shots/film.py`:

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b -P films/swiss-guinea-pig/shots/film.py -- --preset preview --check
```

The kit needs the CC0 models in `templates/library/`, which are not committed.

## Speed presets (2026-11-20 benchmark, pilot boulevard shot, frames 91-100, Apple M3)

`core.preset(name, fps, frames, width=None, volumetric=None, samples=None)` sets resolution, EEVEE samples,
screen-traced reflections (half-res for final), shadows, fast GI, motion blur and volumes. Haze for non-hero
shots: `core.compositor(..., mist_fog=dict(color, strength, start, depth))` (Mist-pass fog, about free).

| Config | Resolution | s/frame (steady) | Notes |
|---|---|---|---|
| pilot settings (before) | 1440x2560, 24 smp, full-res RT, volumetrics | 10.7 | 12.8 incl. scene sync in the full 150-frame run |
| final @16 smp + volumetric | 1080x1920 | 7.0 | `preset('final', volumetric=True, samples=16)` |
| final @16 smp | 1080x1920 | 5.0 | mist fog |
| **final @10 smp (current `final`)** | 1080x1920 | **~3.2** (4.2 incl. Blender start + build in renderq) | slight dither noise in rough reflections only |
| final @8 smp | 1080x1920 | 2.8 | 2.7 without motion blur; 2.9 without RT |
| preview | 540x960, 6 smp, no MB | 1.7 | scene sync dominates at this size |

Samples are the main cost; motion blur (1 step) and screen-space RT are cheap. 286 s of film = 8,580 frames ~= 7.6 h at `final`
(one queue overnight); `preview` for animatics ~= 4 h for all 7 films, so preview only the shots you are changing.
Other presets: `hero` (1080, 24 smp, full-res RT, fast GI, volumetrics), `max` (1440, pilot quality).

## Render queue (tools/renderq.py)

One Blender render at a time (lock), resumable (only missing / zero-byte frames are rendered), progress + ETA in
`queue/status.json`, per-job logs in `queue/logs/`, a >= 10 GB free-disk check before every chunk, frame-count
verification, H.264 encode and audio mux (AAC 48 kHz stereo). Tested: 10-frame job rendered, encoded with the
exact frame count, and re-run resumed without re-rendering.

```sh
Q=templates/blender/tools/renderq.py
python3 $Q submit --film ex-2am --script films/ex-2am/shots/s03.py --out films/ex-2am/frames/s03 --start 1 --end 180 --preset final
python3 $Q submit --film ex-2am --encode-only --after ex-2am --frames-glob "films/ex-2am/frames/s*/f_*.png" \
       --mp4 films/ex-2am/Ex-2AM.mp4 --audio films/ex-2am/audio/voice.wav
python3 $Q run        # drains the queue; safe to re-run after a crash/kill
python3 $Q status     # or read templates/blender/queue/status.json
python3 $Q retry failed
```
Shot-script contract: `Blender -b -P <script> -- --preset <p> --anim --start A --end B --out <dir>` writing `<dir>/f_####.png`
(name shots so the glob sorts in film order, e.g. s01, s02...).

## Cast + acting (lib/cast.py, lib/actions.py)

- `cast(name, outfit, hair=None|'crop'|'bun'|'long'|'curly'|'bald', hat=None|'cap'|'peaked'|'beanie'|'hardhat'|'veil', props=('phone','cup','briefcase','clipboard','gum','flowers'))`.
  Outfits: hero (STICKY TALES tee + coral shirt + backwards cap), casual, hoodie, office, exec, doctor, scientist, cop, student,
  pharmacist, bride, groom, grandpa, pajamas, guard. Only `hero` carries the brand text. `crowd(prefix, n, seed)` = extras with variants.
- `Timeline(bean).add(t0, t1, action)...bake(frames, ground_z, start=(x, y))` blends 0.25 s between actions and keys root, limbs (2-bone IK),
  head/torso, brows, mouth shape (smile/o/worried/flat/smirk) and eyes (open/closed/wide).
- Actions: `idle, walk_along(path, speed), run_along(path, speed), talk(words, t0)` (mouth flaps + nods from timing.json words),
  `point(target), shrug(), sit(seat_h), sleep(), yawn(), phone(glance_up=None), hug(), surprised(), look_at(yaw, pitch, then)`.
  Walk/run feet are phase-locked to distance, so they don't slide. Still to do: an armature version. Acting has only had a quick
  check in one test still sheet, so check each film's preview.

## Overlap / clipping QA (lib/qa_overlap.py) - run on every film before its preview

`QO.check({'Hero': hero, 'Friend': friend}, frames=range(1, N, 3), contacts=[(part_re, object_re, tol_m), ...], camera=scene.camera)`
then `QO.write(rep, 'films/<film>/review/overlap.txt', title='shot', mode='a')`. Promoted from the car-in-water /
singapore-gum / ex-2am checks. Every visible set mesh is split into its loose shells (one BVH each, so merged
MeshBuilder boxes don't confuse it); bean probe points (body, outer, head, hair/cap, hands, shoes, evaluated arm/leg
tubes; ink hulls ignored) count as INSIDE a shell by two-direction ray parity, depth = distance to that shell's surface.
Also bean vs bean (body + head), the camera clipping guard (camera inside a set shell or within 12 cm of a bean), and
STRAIGHT-arm warnings (hand >= 96% of arm length). FAIL > 1 cm, except intended contacts: hands/thumbs/shoes resting
on any surface (2.5 cm) plus your `contacts` list (seat surface, mattress top, forearms on a desk...). Mark props that
may touch freely with `obj['qa_ignore'] = True`. Report lines are in film frames. Cost: ~0.3 s per sampled frame
(3 beans in a furnished room). (The original reference use in films/awake-11-days was removed with that film in the 2026-11-20 cleanup.)

## Staging + brand (lib/camera.py)

- `frame_subject(cam, feet, head_top, preset='wide'|'full'|'medium'|'medium_close'|'close', yaw_deg, pitch_deg, forward, thirds=None|'upper'|'left'|'right')`
  -> (eye, target) sized from the lens FOV so the character fills the preset fraction of the frame height.
- `assert_brand(text_objects, cam, frames, fps, need=1.5)` checks the longest run in which a STICKY TALES text is in frame, >= 1.8% of the frame
  tall, facing the camera and not occluded, and prints FAIL if it is under 1.5 s. Run it on every shot that should carry the mark.

## World ink + facade detail

- `lib/ink.py`: `ink_world(collections, thickness, rel, max_thickness)` (inverted hull on every eligible mesh, skips neon/leaves; GPU-cheap,
  no measurable render cost) or `freestyle(thickness)` (screen-space lines, slower CPU pass).
- `props.deco_hotel(...)` (v2): merged-mesh building with 1-3 lit stocked shop units (shelves, products, counter, light strips), striped awnings,
  shop-name signs, address number, tiled pier bases, framed windows (lit warm/cool/TV, blinds), balconies with railings, AC units,
  eyebrows, cornice bands, ziggurat fin + vertical neon. `props.tower(...)` (numbered floor plaques, rooftop letter sign),
  `props.menu_board(...)`, `props.stripes()/tiles()` materials, `props.MeshBuilder` (merge many boxes into one object: fast sync).

## Set recipes (templates/blender/sets)

`from sets import <recipe>`; each returns `{'coll', 'marks', 'lights'}`. Rooms are open toward -Y; `marks['cam_wide']` is a safe wide camera.
`tools/set_preview.py -- --out DIR [--only a,b]` renders a check still of every recipe with the hero standing in it (about 1-4 s each at preview).

| Recipe | Parameters | Marks |
|---|---|---|
| `bedroom_night` | era (modern/1960s), wall, bed | bed, pillow, desk_chair, window, phone_light (point light) |
| `home_living_room` | era, wall, sofa, time | sofa, door, tv, centre |
| `street_road` | time (day/dusk/night), police, speed_camera, length | police (+lights, wheels), speed_camera, flash (light), lane_in/out, sidewalk, cam_low |
| `shop_interior` / `pharmacy_counter` | shop_name, wall | counter_back, counter_front, aisle |
| `train_carriage` | time, doors_open | seat_L, seat_R, aisle, doors (slide along X) |
| `office` / `boardroom` | wall, era | desk0/aisle or head_of_table, chair0, screen (falling chart) |
| `wedding_hall` | palette | altar, aisle_start, guest_table |
| `school_gate` | time, school_name | gate, door, pavement |
| `lab_scan` | - | bed (slides into scanner), glow_mat (reward region: animate emission), operator, scanner |
| `underwater_car` | paint, water_level | car, water (animate z), bubbles, cabin, driver_seat, cam_inside/outside |

## Library API (`templates/blender/lib`)

Scripts add `templates/blender` to `sys.path` and `from lib import core, materials as M, library as LIB, bean as B, camera as C, props as P`.

**core** - scene, render, lights, timing
- `reset_scene()`, `setup_render(w, h, fps, frames, samples, motion_blur, shutter, raytrace, volumes)`: EEVEE, screen-traced reflections, fast GI, soft shadows, volumetrics, AgX (Medium High Contrast).
- `compositor(bloom, bloom_size, threshold, vignette, saturation)`: Blender 5 node-group compositor with Glare/Bloom + vignette.
- `hdri_world(path, strength, rotation_deg, sky_tint, fog_density, background_strength)`: HDRI light; camera-visible sky can be brighter/dimmer than its lighting; optional world fog.
- `hdri_sun_azimuth(path)`: finds the HDRI sun so you can rotate it down the street.
- `sun()`, `point()`, `spot()`, `area()`, `fog_box(center, size, density, color, anisotropy, noise)` (local haze with noise wisps).
- `keys([(t, v, ease?), ...], t)`, `ease_in_out/ease_out/ease_in/smoothstep/lerp`, `bake(frames, fps, fn(frame, t))`, `key_obj()`, `render_still()`.

**materials** - PBR upgrader
- `car_paint(color)` clearcoat + metallic flake; `glass()` dark reflective auto glass; `clear_glass()` raytraced refraction; `chrome()`, `rubber()`.
- `emissive(name, color, strength)`, `neon(name, color, strength)` (bloom does the glow); `anim_emission(mat, fn, frames, fps)` for flashing lights.
- `wet_asphalt(texdir, wetness, puddle_scale, puddle_cover)`: darkened albedo, wet roughness, noise-mask puddles with mirror roughness and flattened normals.
- `textured(name, texdir, scale, tint, ...)`: any Poly Haven / ambientCG set, box-projected in object space (no UVs needed), pastel tint for stucco.
- `ink()`, `bean_skin()`, `cloth(color, pattern=..)` (procedural print, e.g. tropical shirt).
- `classify_atlas_faces(obj, classifier)` + `kenney_vehicle_classifier(paint, ...)`: splits Kenney palette-atlas meshes into real PBR slots (paint / glass / trim / head / tail lights / police light-bar).

**library** - CC0 importer
- `import_model(id_or_path, location, rotation, scale, coll, single_user)` for `templates/library/models/**` and film download dirs (`LIB.EXTRA_DIRS.append(...)`); first import is cached, copies share mesh data.
- `hdri(name)`, `texture_dir(name)`, `meshes(root)`, `bounds(root)`, `smooth_bevel(root)` (bevel + weighted normals to soften kit facets).
- `tools/fetch_polyhaven.py <out> hdri:id:2k model:id:1k tex:id:1k` downloads Poly Haven CC0 assets as data into a film's `downloads/` with a manifest.

**bean** - house cast
- `Bean(name, spec)`: white shaded head with inverted-hull ink outline, ink face (eyes with smug lids or aviators, brows, mouth curves: `set_mouth('smirk'|'smile'|'worried'|'flat')`), bean torso garment with STICKY TALES text, open outer shirt layer with a procedural print, gold chain, thick ink NURBS limbs, white mitten hands + thumbs, shoes. `add_cap()` (backwards snapback).
- `pose(frame, hands={'L','R'}, feet=..., head=(pitch,yaw,roll), torso=..., brow=(l,r), hand_rot=...)`: two-bone analytic IK solves elbows/knees each frame and keys curve points (no armature skinning step needed).

**camera**
- `make_camera(lens, sensor, fstop)`, `track(path_keys, look_keys, roll, lens)`, `orbit(...)`, `handheld()` micro-float, `bake_camera(cam, move, frames, fps, focus=fn(t, eye), shake)` (focus pulls in metres).

**vehicles** - smooth procedural cars (replaces the faceted Kenney cars for anything near camera)
- `build_car(name, paint, convertible=True|False, police=False, coll, L=4.8, lamp_strength)` -> `(rig, parts)`: lofted body sections -> subdivision -> exact-boolean wheel arches, baked once per variant (copies share the mesh); clearcoat paint, wrap-around chrome bumpers, side spear, grille, round headlights (chrome bezel + reflector + glass dome), tail lights, whitewall tyres with chrome rims/hubs/spokes (`parts['wheels']` spin about local X), convertible leather interior + raked windshield in a chrome frame, or a hardtop cabin; police adds a light bar (`parts['lightbar']` = red/blue materials). Car faces -Y.

**props** - procedural set pieces the kits lack
- `deco_building(...)`: Miami deco hotel (stucco mass, piers, eyebrow sunshades, randomly lit windows, ziggurat fin, vertical neon name, neon bands, lit shopfront + canopy).
- `palm(...)` (curved ringed trunk, alpha-cut leaflet fronds, dead fronds, coconuts) + `sway()`.
- `neon_sign(text, ...)`, `text()`, `box()`, `cylinder()`, `tube()`.

## Notes / gaps

- `materials.classify_atlas_faces` still upgrades Kenney kit cars for distant traffic, but the pilot uses `vehicles.build_car` for every car.
- No audio in the pilot (silent AAC track only). No captions.
- EEVEE volumetrics + motion blur leave mild temporal noise on the wet road at 24 samples; 32-48 samples cleans it at ~1.3-2x the time.
