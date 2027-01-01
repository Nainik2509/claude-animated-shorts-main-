"""Add `parts` (root node names) to catalogue entries whose GLB holds several separate pieces (kits). usage: python3 -I tools/parts.py"""
import json, struct, os
lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p = os.path.join(lib, 'CATALOGUE.json'); c = json.load(open(p))
n = 0
for a in c['assets']:
    if a.get('kind') != 'model': continue
    b = open(os.path.join(lib, a['file']), 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + L])
    roots = g['scenes'][g.get('scene', 0)]['nodes']
    if len(roots) > 1: a['parts'] = [g['nodes'][i].get('name', str(i)) for i in roots]; n += 1
json.dump(c, open(p, 'w'), indent=1); print(n, 'kits with parts')
