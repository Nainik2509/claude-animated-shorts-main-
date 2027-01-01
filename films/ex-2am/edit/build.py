"""ex-2am encode: rendered frames (frames/s*/f_*.png, film order) + small low captions (Montserrat 700, ~60% of the
v3 size, centred at 82% height, white with a soft shadow, max 3 words; chunking as films/gta6-cops/edit/build.py)
+ audio/mix.wav (falls back to audio/voice.wav). Also writes review/grid-1s.jpg.

  python3 films/ex-2am/edit/build.py [--out films/ex-2am/Ex-2AM-preview.mp4] [--copy ~/Downloads/Batch7-previews/ex-2am.mp4]
"""
import argparse, glob, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); REPO = os.path.abspath(os.path.join(FILM, '..', '..'))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
FPS = 30
ap = argparse.ArgumentParser()
ap.add_argument('--out', default=os.path.join(FILM, 'Ex-2AM-preview.mp4'))
ap.add_argument('--copy', default=os.path.expanduser('~/Downloads/Batch7-previews/ex-2am.mp4'))
ap.add_argument('--crf', type=int, default=18)
a = ap.parse_args()

frames = sorted(glob.glob(os.path.join(FILM, 'frames', 's*', 'f_*.png')))
TIM = json.load(open(os.path.join(FILM, 'timing.json')))
assert len(frames) == TIM['totalFrames'], f'{len(frames)} frames, expected {TIM["totalFrames"]}'
W, H = Image.open(frames[0]).size


def font(size):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f


def fr(t): return int(round(t * FPS))


def chunks():
    out = []
    for s in TIM['shots']:
        ws = s['words']; cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            if len(cur) == 3 or w['text'][-1] in ',.:!?' or (nxt and nxt['start'] - w['end'] > .25) or nxt is None:
                out.append(cur); cur = []
    res = []
    for i, c in enumerate(out):
        a_ = fr(c[0]['start']); b_ = fr(c[-1]['end']) + 6
        if i + 1 < len(out): b_ = min(b_, fr(out[i + 1][0]['start']))
        res.append((a_, b_, ' '.join(w['text'] for w in c)))
    return res


CAPS = chunks()
SIZE = max(12, int(round(64 * 0.6 * W / 1440)))
CF = font(SIZE)


def caption_layer(text, alpha):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    xy = (W // 2, int(H * 0.82))
    sw = max(2, SIZE // 10)
    d.text((xy[0], xy[1] + max(1, SIZE // 16)), text, font=CF, fill=(0, 0, 0, 160), anchor='mm', stroke_width=sw, stroke_fill=(0, 0, 0, 160))
    sh = sh.filter(ImageFilter.GaussianBlur(max(2, SIZE // 7)))
    lay.alpha_composite(sh)
    ImageDraw.Draw(lay).text(xy, text, font=CF, fill=(255, 255, 255, 255), anchor='mm', stroke_width=1, stroke_fill=(10, 12, 18, 150))
    if alpha < 1:
        arr = np.array(lay); arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8); lay = Image.fromarray(arr)
    return lay


audio = os.path.join(FILM, 'audio', 'mix.wav')
if not os.path.exists(audio): audio = os.path.join(FILM, 'audio', 'voice.wav')
cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', str(a.crf), '-preset', 'medium', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', a.out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
grid = []
for i, path in enumerate(frames):
    im = Image.open(path).convert('RGBA')
    for c0, c1, text in CAPS:
        if c0 <= i < c1:
            al = min(1.0, (i - c0 + 1) / 3, (c1 - i) / 3)
            im.alpha_composite(caption_layer(text, al)); break
    rgb = im.convert('RGB')
    p.stdin.write(rgb.tobytes())
    if i % FPS == 0: grid.append(rgb.resize((W // 3, H // 3)))
p.stdin.close(); assert p.wait() == 0
n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                    '-of', 'csv=p=0', a.out], capture_output=True, text=True).stdout.strip()
print(f'encoded {n} frames ({len(frames)} expected), audio {os.path.basename(audio)} -> {a.out}')
# 1-s grid
cols = 9; rows = (len(grid) + cols - 1) // cols; gw, gh = grid[0].size
G = Image.new('RGB', (cols * gw, rows * gh), (12, 12, 14)); d = ImageDraw.Draw(G); lf = font(max(10, gw // 12))
for k, g in enumerate(grid):
    x, y = (k % cols) * gw, (k // cols) * gh; G.paste(g, (x, y)); d.text((x + 6, y + 4), f'{k}s', font=lf, fill=(255, 230, 80))
G.save(os.path.join(FILM, 'review', 'grid-1s.jpg'), quality=85)
if a.copy:
    os.makedirs(os.path.dirname(a.copy), exist_ok=True); shutil.copy2(a.out, a.copy); print('copied ->', a.copy)
