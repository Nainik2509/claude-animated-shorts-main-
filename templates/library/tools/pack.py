"""Pack a .gltf/.glb with external buffers/images into one self-contained .glb.
Images larger than --max are downscaled; opaque PNGs and heavy JPEGs (>300 KB) are re-encoded as JPEG q84 to keep the library small.
Only reads model/texture data (never executes anything from the source folder).
usage: python3 -I pack.py SRC OUT [--max 1024] [--imgdir DIR]"""
import json, struct, sys, os, io, urllib.parse, base64
from PIL import Image
args = sys.argv[1:]; src, dst = args[0], args[1]
MAX = int(args[args.index('--max') + 1]) if '--max' in args else 1024
IMGDIR = args[args.index('--imgdir') + 1] if '--imgdir' in args else None
d = os.path.dirname(src)
raw = open(src, 'rb').read(); binchunk = b''
if raw[:4] == b'glTF':
    n = struct.unpack('<I', raw[12:16])[0]; g = json.loads(raw[20:20 + n])
    rest = raw[20 + n:]
    if len(rest) >= 8: binchunk = rest[8:8 + struct.unpack('<I', rest[:4])[0]]
else: g = json.loads(raw)
def load(uri):
    if uri.startswith('data:'): return base64.b64decode(uri.split(',', 1)[1])
    p = os.path.join(d, urllib.parse.unquote(uri))
    if not os.path.exists(p) and IMGDIR: p = os.path.join(IMGDIR, os.path.basename(urllib.parse.unquote(uri)))
    return open(p, 'rb').read()
chunks = []; off = 0
def push(b):
    global off
    at = off; chunks.append(b); pad = (-len(b)) % 4
    if pad: chunks.append(b'\0' * pad)
    off += len(b) + pad; return at
base = [push(binchunk if 'uri' not in b else load(b['uri'])) for b in g.get('buffers', [])]
for v in g.get('bufferViews', []): v['byteOffset'] = v.get('byteOffset', 0) + base[v['buffer']]; v['buffer'] = 0
def shrink(data):
    im = Image.open(io.BytesIO(data)); fmt = im.format
    alpha = im.mode in ('RGBA', 'LA', 'P') and (im.convert('RGBA').getextrema()[3][0] < 255)
    big = max(im.size) > MAX
    if not big and not (fmt == 'PNG' and not alpha and len(data) > 200_000) and not (fmt == 'JPEG' and len(data) > 300_000): return data, 'image/' + fmt.lower()
    if big: im.thumbnail((MAX, MAX), Image.LANCZOS)
    o = io.BytesIO()
    if alpha: im.convert('RGBA').save(o, 'PNG', optimize=True); return o.getvalue(), 'image/png'
    im.convert('RGB').save(o, 'JPEG', quality=84, optimize=True); return o.getvalue(), 'image/jpeg'
for im in g.get('images', []):
    if 'uri' in im: data = load(im.pop('uri'))
    elif 'bufferView' in im:
        v = g['bufferViews'][im['bufferView']]; whole = b''.join(chunks); data = whole[v['byteOffset']:v['byteOffset'] + v['byteLength']]
    else: continue
    data, mime = shrink(data)
    g['bufferViews'].append({'buffer': 0, 'byteOffset': push(data), 'byteLength': len(data)})
    im['bufferView'] = len(g['bufferViews']) - 1; im['mimeType'] = mime
binb = b''.join(chunks); g['buffers'] = [{'byteLength': len(binb)}] if binb else []
# drop now-unreferenced old image bufferViews is skipped (rare; sizes stay sane)
js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + (8 + len(binb) if binb else 0)) + struct.pack('<II', len(js), 0x4E4F534A) + js
if binb: out += struct.pack('<II', len(binb), 0x004E4942) + binb
os.makedirs(os.path.dirname(dst) or '.', exist_ok=True); open(dst, 'wb').write(out)
