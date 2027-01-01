"""Encode the Singapore Gum frames with burned-in captions + audio, and write a 1-s frame grid.
Captions follow films/gta6-cops/edit/build.py (owner-approved v3 style): Montserrat 700, small (64 px at 1440 wide,
scaled to the frame), centred at 82.5% of the height, white with a soft shadow, max 3 words per chunk.

  python3 films/singapore-gum/edit/encode.py --frames films/singapore-gum/frames/preview --out films/singapore-gum/Singapore-Gum-preview.mp4
Audio: audio/mix.wav if present, else audio/voice.wav. Film frame f = PNG f_{f+1:04d}.png.
"""
import argparse, json, os, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(FILM))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
TIM = json.load(open(os.path.join(FILM, 'timing.json'))); N = TIM['totalFrames']; FPS = 30
ap = argparse.ArgumentParser(); ap.add_argument('--frames', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--grid', default=os.path.join(FILM, 'review', 'grid-1s.jpg')); ap.add_argument('--audio', default='')
ap.add_argument('--crf', type=int, default=18)
a = ap.parse_args()


def font(size):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f


fr = lambda t: int(round(t * FPS))


def chunks():
    out = []
    for s in TIM['shots']:
        ws = s['words']; cur = []
        for i, w in enumerate(ws):
            cur.append(w); nxt = ws[i + 1] if i + 1 < len(ws) else None
            if len(cur) == 3 or w['text'][-1] in ',.:!?' or (nxt and nxt['start'] - w['end'] > .25) or nxt is None:
                out.append(cur); cur = []
    res = []
    for i, c in enumerate(out):
        a0 = fr(c[0]['start']); b0 = fr(c[-1]['end']) + 6
        if i + 1 < len(out): b0 = min(b0, fr(out[i + 1][0]['start']))
        res.append((a0, b0, ' '.join(w['text'] for w in c)))
    return res


CAPS = chunks()
first = sorted(glob.glob(os.path.join(a.frames, 'f_*.png')))[0]
W, H = Image.open(first).size
CF = font(max(16, int(64 * W / 1440)))


def caption_layer(f):
    for a0, b0, text in CAPS:
        if a0 <= f < b0:
            u = min((f - a0) / 4, 1.0); u2 = min((b0 - f) / 3, 1.0); al = min(u, u2)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            x, y = W // 2, int(H * .825) + int((1 - u * u * (3 - 2 * u)) * 10 * W / 1440)
            sh = max(2, int(6 * W / 1440))
            d.text((x, y + sh), text, font=CF, fill=(0, 0, 0, 150), anchor='mm', stroke_width=sh, stroke_fill=(0, 0, 0, 150))
            lay = lay.filter(ImageFilter.GaussianBlur(max(2, 9 * W / 1440)))
            d = ImageDraw.Draw(lay)
            d.text((x, y), text, font=CF, fill=(255, 255, 255, 255), anchor='mm', stroke_width=max(1, int(2 * W / 1440)), stroke_fill=(10, 12, 18, 170))
            if al < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * al).astype(np.uint8); lay = Image.fromarray(arr)
            return lay
    return None


audio = a.audio or (os.path.join(FILM, 'audio', 'mix.wav') if os.path.exists(os.path.join(FILM, 'audio', 'mix.wav')) else os.path.join(FILM, 'audio', 'voice.wav'))
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', str(a.crf), '-preset', 'medium', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', a.out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
thumbs = []
for f in range(N):
    path = os.path.join(a.frames, f'f_{f + 1:04d}.png')
    im = Image.open(path).convert('RGBA')
    lay = caption_layer(f)
    if lay: im.alpha_composite(lay)
    im = im.convert('RGB')
    p.stdin.write(im.tobytes())
    if f % FPS == 0: thumbs.append((f, im.resize((W // 3, H // 3))))
p.stdin.close(); p.wait()
# 1-s grid
cols = 8; tw, th = thumbs[0][1].size; rows = (len(thumbs) + cols - 1) // cols
g = Image.new('RGB', (cols * tw, rows * th), 'black'); d = ImageDraw.Draw(g); lf = font(max(12, tw // 12))
for i, (f, t) in enumerate(thumbs):
    x, y = (i % cols) * tw, (i // cols) * th; g.paste(t, (x, y)); d.text((x + 6, y + 4), f'{f / FPS:.0f}s', font=lf, fill=(255, 230, 0))
os.makedirs(os.path.dirname(a.grid), exist_ok=True); g.save(a.grid, quality=85)
print('[encode]', a.out, 'audio', os.path.relpath(audio, FILM), 'grid', a.grid)
