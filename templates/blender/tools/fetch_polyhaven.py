"""Download CC0 Poly Haven assets (data only, never executed) into a downloads dir.
usage: python3 -I fetch_polyhaven.py <out_dir> hdri:<id>:<res> model:<id>:<res> tex:<id>:<res>
Writes <out_dir>/polyhaven-manifest.json (id, type, url, licence CC0)."""
import json, os, sys, urllib.request
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
man_p = os.path.join(out, 'polyhaven-manifest.json')
man = json.load(open(man_p)) if os.path.exists(man_p) else []
def get(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst): return
    req = urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(dst, 'wb') as f: f.write(r.read())
def files(aid):
    req = urllib.request.Request('https://api.polyhaven.com/files/' + aid, headers={'User-Agent': 'asset-fetch/1.0'})
    return json.load(urllib.request.urlopen(req, timeout=60))
for spec in sys.argv[2:]:
    kind, aid, res = spec.split(':')
    f = files(aid)
    if kind == 'hdri':
        e = f['hdri'][res]['hdr']; dst = os.path.join(out, 'hdri', f'{aid}_{res}.hdr'); get(e['url'], dst)
    elif kind == 'model':
        e = f['gltf'][res]['gltf']; base = os.path.join(out, 'models', aid)
        dst = os.path.join(base, os.path.basename(e['url'])); get(e['url'], dst)
        for rel, inc in e['include'].items(): get(inc['url'], os.path.join(base, rel))
    elif kind == 'tex':
        base = os.path.join(out, 'textures', aid)
        for m in ('Diffuse', 'nor_gl', 'Rough'):
            if m in f and res in f[m]:
                e = f[m][res].get('jpg') or f[m][res].get('png'); get(e['url'], os.path.join(base, os.path.basename(e['url'])))
    man = [m for m in man if m['id'] != aid] + [{'id': aid, 'type': kind, 'res': res, 'source': f'https://polyhaven.com/a/{aid}', 'licence': 'CC0 1.0'}]
    print('ok', spec)
json.dump(man, open(man_p, 'w'), indent=1)
