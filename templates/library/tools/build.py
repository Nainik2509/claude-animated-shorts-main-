"""Build templates/library from extracted CC0 sources (scratch dirs given as args).
usage: python3 -I build.py EXTRACT_DIR POLYHAVEN_DIR AMBIENTCG_DIR
Writes models/<category>/<name>.glb, textures/, hdri/, licences/ and CATALOGUE.json (sizes/tris added later by previews)."""
import json, os, re, sys, subprocess, shutil, glob, zipfile
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX, PH, ACG = sys.argv[1:4]
PACK = os.path.join(LIB, 'tools', 'pack.py')
TODAY = '2026-11-18'
cat = []
KEN = {  # pack -> (prefix, default category, page)
 'city-kit-commercial': ('citycom', 'buildings'), 'city-kit-suburban': ('citysub', 'buildings'),
 'city-kit-industrial': ('cityind', 'industrial'), 'city-kit-roads': ('road', 'streets'),
 'car-kit': ('car', 'vehicles'), 'train-kit': ('train', 'rail'), 'watercraft-kit': ('boat', 'watercraft'),
 'nature-kit': ('nature', 'nature'), 'furniture-kit': ('furn', 'interiors'), 'factory-kit': ('factory', 'industrial'),
 'space-kit': ('space', 'space'), 'survival-kit': ('survival', 'props'), 'building-kit': ('bkit', 'building-parts'),
 'modular-buildings': ('modbld', 'building-parts')}
def kcat(pack, n, default):
    if pack == 'city-kit-industrial' and n.startswith('building'): return 'buildings'
    if pack == 'city-kit-industrial' and 'container' in n: return 'industrial'
    if pack == 'city-kit-roads' and n.startswith('construction'): return 'construction'
    if pack == 'city-kit-suburban' and n.startswith('building'): return 'buildings'
    if pack == 'city-kit-suburban' and n.startswith('tree'): return 'nature'
    if pack == 'city-kit-suburban': return 'streets'
    if pack == 'city-kit-commercial' and n.startswith('detail'): return 'streets'
    if pack == 'car-kit':
        if n in ('tractor-shovel', 'truck-flat', 'cone', 'cone-flat', 'box'): return 'construction'
        if n.startswith(('debris', 'wheel')): return 'vehicle-parts'
    if pack == 'factory-kit' and n.startswith('crane'): return 'construction'
    if pack == 'modular-buildings' and n.startswith('building-sample'): return 'buildings'
    if pack == 'watercraft-kit' and n.startswith(('cargo', 'arrow', 'gate', 'ramp', 'buoy')): return 'harbour'
    if pack == 'survival-kit' and (n.startswith(('tree', 'rock', 'grass', 'patch'))): return 'nature'
    if pack == 'survival-kit' and n.startswith('tool'): return 'construction'
    if pack == 'nature-kit' and n.startswith(('bed', 'tent', 'campfire', 'canoe', 'sign', 'fence', 'bridge', 'pot', 'crop')): return 'nature-props'
    return default
def size_guess(pack, n):  # rough real-world height in metres used by loadModel({real:true})
    if 'skyscraper' in n: return 60
    if pack in ('city-kit-commercial', 'city-kit-industrial') and n.startswith(('building', 'low-detail')): return 18
    if pack == 'city-kit-suburban' and n.startswith('building'): return 8
    if pack == 'modular-buildings' and 'tower' in n: return 20
    if pack == 'modular-buildings' and 'house' in n: return 10
    if pack == 'car-kit' and not n.startswith(('debris', 'wheel', 'cone', 'box', 'kart')): return {'firetruck': 3.4, 'garbage-truck': 3.4, 'truck': 3.2, 'truck-flat': 3.0, 'delivery': 3.0, 'delivery-flat': 2.8, 'van': 2.3, 'ambulance': 2.8, 'tractor': 2.8, 'tractor-shovel': 3.2, 'tractor-police': 2.8, 'suv': 1.8, 'suv-luxury': 1.8}.get(n, 1.45)
    if pack == 'train-kit' and n.startswith('train'): return 4.2
    if pack == 'watercraft-kit': return {'ship-cargo-a': 30, 'ship-cargo-b': 30, 'ship-cargo-c': 30, 'ship-large': 25, 'ship-ocean-liner': 40, 'ship-ocean-liner-small': 25, 'ship-small': 10}.get(n)
    if n.startswith('tree'): return 8
    if n == 'crane': return 6
    return None
for pack, (pre, dflt) in KEN.items():
    root = os.path.join(EX, pack)
    lic = open(os.path.join(root, 'License.txt'), encoding='utf8', errors='replace').read()
    assert 'CC0' in lic or 'Creative Commons Zero' in lic, pack
    os.makedirs(os.path.join(LIB, 'licences'), exist_ok=True)
    shutil.copy(os.path.join(root, 'License.txt'), os.path.join(LIB, 'licences', f'kenney-{pack}.txt'))
    files = sorted(glob.glob(os.path.join(root, 'Models', 'GLB format', '*.glb')) + glob.glob(os.path.join(root, 'Models', 'GLTF format', '*.glb')))
    for f in files:
        n = os.path.basename(f)[:-4]
        if n.startswith('kart'): continue
        c = kcat(pack, n, dflt); name = f'{pre}.{n}'
        out = os.path.join(LIB, 'models', c, name + '.glb')
        subprocess.run([sys.executable, '-I', PACK, f, out], check=True)
        tags = sorted(set(re.split(r'[-_]|(?<=[a-z])(?=[A-Z])', n.lower()) + [pre, c]) - {''})
        cat.append({'name': name, 'category': c, 'tags': tags, 'file': f'models/{c}/{name}.glb', 'source': f'https://kenney.nl/assets/{pack}',
                    'licence': 'CC0 1.0', 'author': 'Kenney (www.kenney.nl)', 'style': 'lowpoly-flat', 'real_height_m': size_guess(pack, n),
                    'licence_evidence': f'kenney.nl/assets/{pack} page "License: Creative Commons CC0"; licences/kenney-{pack}.txt', 'checked': TODAY})
# Quaternius Downtown City MegaKit (standard, CC0): complete buildings, streets and props only
qd = os.path.join(EX, 'downtown'); qlic = open(os.path.join(qd, 'License_Standard.txt')).read(); assert 'CC0' in qlic
shutil.copy(os.path.join(qd, 'License_Standard.txt'), os.path.join(LIB, 'licences', 'quaternius-downtown-city-megakit.txt'))
QCAT = {'Building': ('buildings', 18), 'Prop': ('streets', None), 'Street': ('streets', None), 'Sidewalk': ('streets', None), 'Stairs': ('building-parts', None), 'Door': ('building-parts', 2.2)}
for f in sorted(glob.glob(os.path.join(qd, 'Exports', '*', '*.gltf'))):
    n = os.path.basename(f)[:-5]; c, h = QCAT[n.split('_')[0]]
    if n == 'Building_Small_1': h = 12
    name = 'qdt.' + n; out = os.path.join(LIB, 'models', c, name + '.glb')
    subprocess.run([sys.executable, '-I', PACK, f, out, '--max', '1024', '--imgdir', os.path.join(qd, 'Textures')], check=True)
    cat.append({'name': name, 'category': c, 'tags': sorted(set(n.lower().split('_')) | {'quaternius', 'downtown', 'textured', c}), 'file': f'models/{c}/{name}.glb',
                'source': 'https://quaternius.com/packs/downtowncitymegakit.html', 'licence': 'CC0 1.0', 'author': 'Quaternius', 'style': 'stylised-pbr', 'real_height_m': h,
                'licence_evidence': 'quaternius.com pack page "License CC0"; itch.io page "(CC0 License)"; licences/quaternius-downtown-city-megakit.txt', 'checked': TODAY})
# Poly Haven
mp = os.path.join(PH, 'polyhaven-meta.json'); meta = json.load(open(mp)) if os.path.exists(mp) else {}
PHCAT = {'industrial': 'industrial', 'lighting': 'props', 'furniture': 'interiors', 'nature': 'nature', 'rocks': 'nature', 'structures': 'streets', 'props': 'props', 'electronics': 'interiors', 'containers': 'props', 'appliances': 'interiors', 'decorative': 'interiors'}
PHH = {'street_lamp_01': 6, 'street_lamp_02': 5, 'overhead_crane': None, 'fire_hydrant': .8, 'covered_car': 1.5, 'modular_factory_facade': None, 'modular_urban_apartments_facade': None, 'boulder_01': 2.5}
for k, m in sorted(meta.items()):
    if m['type'] == 'hdri':
        os.makedirs(os.path.join(LIB, 'hdri'), exist_ok=True)
        src = glob.glob(os.path.join(PH, 'hdri', k + '_*.hdr'))[0]; dst = os.path.join(LIB, 'hdri', os.path.basename(src)); shutil.copy(src, dst)
        cat.append({'name': k, 'category': 'hdri', 'kind': 'hdri', 'tags': m['tags'], 'file': 'hdri/' + os.path.basename(src), 'source': m['source'], 'licence': 'CC0 1.0', 'author': ', '.join(m['authors']),
                    'licence_evidence': 'polyhaven.com/license: "Our assets are all licensed as CC0"', 'checked': TODAY})
        continue
    cats = m['categories'] or []; c = 'props'
    for x in cats:
        if x in PHCAT: c = PHCAT[x]; break
    if any(x.startswith('collection: hidden_alley') for x in cats): c = 'buildings'
    if k in ('modular_industrial_pipes_01', 'modular_pipes', 'portable_generator', 'old_military_compressor', 'propane_tank', 'small_lpg_tank', 'overhead_crane', 'mounted_fluorescent_lights', 'caged_hanging_light', 'hand_truck', 'industrial_storage_cart', 'portable_welding_cart', 'tool_cart', 'metal_jerrycan', 'modular_airduct_circular_01', 'Barrel_01', 'Barrel_02', 'barrel_03', 'hanging_industrial_lamp', 'flood_lights', 'portable_searchlight'): c = 'industrial'
    if k in ('concrete_road_barrier_02', 'cement_bag', 'sledgehammer_01', 'ladder_sectioned_01', 'wooden_ladder', 'rusted_spade_01', 'picke_dirty_01', 'WetFloorSign_01', 'modular_chainlink_fence'): c = 'construction'
    if k in ('lateral_sea_marker', 'ocean_buoy', 'modular_wooden_pier'): c = 'harbour'
    if k in ('metal_office_desk', 'SchoolDesk_01', 'SchoolChair_01', 'classic_laptop', 'desk_lamp_arm_01', 'wall_clock', 'potted_plant_04', 'office_notepads', 'clipboard', 'metal_stool_01', 'drawer_cabinet', 'modern_ceiling_lamp_01', 'steel_frame_shelves_01'): c = 'interiors'
    if k in ('street_lamp_01', 'street_lamp_02', 'fire_hydrant', 'metal_trash_can', 'trashbag', 'water_manhole_cover', 'power_box_01', 'utility_box_01', 'utility_box_02', 'security_camera_01', 'exterior_aircon_unit', 'modular_fire_escape'): c = 'streets'
    if k == 'covered_car': c = 'vehicles'
    gl = os.path.join(PH, 'models', k, k + '_1k.gltf'); name = 'ph.' + k; out = os.path.join(LIB, 'models', c, name + '.glb')
    subprocess.run([sys.executable, '-I', PACK, gl, out, '--max', '1024'], check=True)
    cat.append({'name': name, 'category': c, 'tags': sorted(set(m['tags']) | {c, 'polyhaven', 'photoreal'}), 'file': f'models/{c}/{name}.glb', 'source': m['source'], 'licence': 'CC0 1.0',
                'author': ', '.join(m['authors']), 'style': 'photoreal-pbr', 'real_height_m': PHH.get(k, 'native'), 'native_scale_m': True,
                'licence_evidence': 'polyhaven.com/license: "Our assets are all licensed as CC0"', 'checked': TODAY, 'title': m['name']})
# ambientCG texture sets (1K JPG): colour, GL normal, roughness, AO
for z in sorted(glob.glob(os.path.join(ACG, '*', '*.zip'))):
    aid = os.path.basename(z)[:-4]
    try: zf = zipfile.ZipFile(z)
    except zipfile.BadZipFile: continue
    od = os.path.join(LIB, 'textures', aid); os.makedirs(od, exist_ok=True); files = {}
    for slot, suf in [('diff', '_Color.jpg'), ('nor', '_NormalGL.jpg'), ('rough', '_Roughness.jpg'), ('ao', '_AmbientOcclusion.jpg')]:
        hit = [n for n in zf.namelist() if n.endswith(suf) and '/' not in n]
        if hit:
            from PIL import Image; import io
            Image.open(io.BytesIO(zf.read(hit[0]))).convert('RGB').save(os.path.join(od, f'{aid}_{slot}_1k.jpg'), 'JPEG', quality=86, optimize=True); files[slot] = f'textures/{aid}/{aid}_{slot}_1k.jpg'
    cat.append({'name': aid, 'category': 'texture', 'kind': 'texture', 'files': files, 'tags': re.findall(r'[A-Za-z]+', aid)[:1], 'source': f'https://ambientcg.com/a/{aid}', 'licence': 'CC0 1.0', 'author': 'ambientCG (Lennart Demes)',
                'licence_evidence': 'ambientcg.com/license: "All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License"', 'checked': TODAY})
for e in cat: e.setdefault('kind', 'model')
json.dump({'library': 'Sticky Tales CC0 model library', 'rule': 'CC0 1.0 only. Every entry lists source page, author and licence evidence checked on the date shown.', 'built': TODAY,
           'assets': cat}, open(os.path.join(LIB, 'CATALOGUE.json'), 'w'), indent=1)
print(len(cat), 'entries')
