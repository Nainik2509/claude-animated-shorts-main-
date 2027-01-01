"""Encode Japan: Rent a Family from the rendered PNG frames (frames/s01..s06/f_####.png, film order) with small low
captions (Montserrat 700, max 3 words, centred at 82% height, white + soft shadow; approach from
films/gta6-cops/edit/build.py) and the film's audio (audio/mix.wav, fallback audio/voice.wav).

  <venv python> films/japan-rent-family/edit/encode.py --out ~/Downloads/Batch7-previews/japan-rent-family.mp4 [--grid review/grid-1s.jpg]
"""
import argparse, glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(FILM))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
TIM = json.load(open(os.path.join(FILM, 'timing.json'))); FPS = 30; TOTAL = TIM['totalFrames']
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--grid', default=''); ap.add_argument('--scale', type=int, default=0)
ap.add_argument('--frames', default=os.path.join(FILM, 'frames')); ap.add_argument('--test', default='', help='still.png:out.jpg (caption layout check)')
a = ap.parse_args()

frames = sorted(glob.glob(os.path.join(a.frames, 's*', 'f_*.png')))
if a.test: frames = [a.test.split(':')[0]]
else: assert len(frames) == TOTAL, f'{len(frames)} frames, expected {TOTAL}'
W, H = Image.open(frames[0]).size
fr = lambda s: int(round(s * FPS))


def chunks():
    out = []
    for s in TIM['shots']:
        ws = s['words']; cur = []
        for i, w in enumerate(ws):
            cur.append(w); nxt = ws[i + 1] if i + 1 < len(ws) else None
            if len(cur) == 3 or w['text'][-1] in ',.:!?' or nxt is None or (nxt and nxt['start'] - w['end'] > .25):
                out.append(cur); cur = []
        if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        a0 = fr(c[0]['start']); b0 = fr(c[-1]['end']) + 6
        if i + 1 < len(out): b0 = min(b0, fr(out[i + 1][0]['start']))
        res.append((a0, b0, ' '.join(w['text'] for w in c)))
    return res


CAPS = chunks()
size = int(round(64 * W / 1440))
font = ImageFont.truetype(FONT, size)
try: font.set_variation_by_axes([700])
except Exception: pass
_cache = {}


def cap_layer(text):
    if text in _cache: return _cache[text]
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); xy = (W // 2, int(H * 0.82))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    k = W / 1440
    d.text((xy[0], xy[1] + 4 * k), text, font=font, fill=(0, 0, 0, 150), anchor='mm', stroke_width=max(1, int(6 * k)), stroke_fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(9 * k)); L.alpha_composite(sh)
    ImageDraw.Draw(L).text(xy, text, font=font, fill=(255, 255, 255, 255), anchor='mm', stroke_width=max(1, int(2 * k)), stroke_fill=(10, 12, 18, 170))
    _cache[text] = L; return L


if a.test:
    for c in CAPS: print(c)
    im = Image.open(frames[0]).convert('RGBA'); im.alpha_composite(cap_layer('the best fake')); im.convert('RGB').save(a.test.split(':')[1]); sys.exit()
audio = os.path.join(FILM, 'audio', 'mix.wav')
if not os.path.exists(audio): audio = os.path.join(FILM, 'audio', 'voice.wav')
os.makedirs(os.path.dirname(os.path.expanduser(a.out)), exist_ok=True)
cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', audio,
       '-map', '0:v', '-map', '1:a'] + (['-vf', f'scale={a.scale}:{a.scale * 16 // 9}:flags=lanczos'] if a.scale else []) + [ '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', os.path.expanduser(a.out)]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
grid = []
for f, path in enumerate(frames):
    im = Image.open(path).convert('RGBA')
    for a0, b0, text in CAPS:
        if a0 <= f < b0:
            al = min(1.0, (f - a0) / 3, (b0 - f) / 3)
            lay = cap_layer(text)
            if al < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * al).astype(np.uint8); lay = Image.fromarray(arr)
            im.alpha_composite(lay)
    rgb = im.convert('RGB'); p.stdin.write(rgb.tobytes())
    if f % FPS == 0: grid.append(rgb.resize((W // 3, H // 3)))
p.stdin.close(); p.wait()
print('encoded', a.out, 'audio', os.path.basename(audio))
if a.grid:
    cols = 9; tw, th = grid[0].size; rows = (len(grid) + cols - 1) // cols
    G = Image.new('RGB', (cols * tw, rows * th), (16, 16, 16))
    for i, g in enumerate(grid):
        ImageDraw.Draw(g).text((4, 4), f'{i}s', fill=(255, 255, 0)); G.paste(g, ((i % cols) * tw, (i // cols) * th))
    G.save(a.grid, quality=85); print('grid', a.grid, G.size)
