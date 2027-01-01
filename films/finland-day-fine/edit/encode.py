"""Burn small low captions (Montserrat 700, max 3 words, centred at 82.5% height, white + soft shadow; same
chunking as films/gta6-cops/edit/build.py) onto the rendered PNG frames and mux audio/mix.wav (voice.wav fallback).
usage: python3 encode.py --frames films/finland-day-fine/frames/preview --out ~/Downloads/Batch7-previews/finland-day-fine.mp4
       [--grid review/grid-1s.jpg]"""
import argparse, glob, json, os, subprocess, shutil, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(FILM))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
TIM = json.load(open(os.path.join(FILM, 'timing.json'))); FPS = 30; TOTAL = TIM['totalFrames']
fr = lambda s: int(round(s * FPS))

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
        a = fr(c[0]['start']); b = fr(c[-1]['end']) + 6
        if i + 1 < len(out): b = min(b, fr(out[i + 1][0]['start']))
        res.append((a, b, ' '.join(w['text'] for w in c)))
    return res

def font(sz):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f

def caption_layer(W, H, text, alpha, rise):
    sz = int(64 * W / 1440); f = font(sz)
    while f.getlength(text) > W - 120 * W / 1440: sz -= 2; f = font(sz)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = int(H * .825) + int(rise)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((W // 2, y + max(1, sz // 16)), text, font=f, anchor='mm', fill=(0, 0, 0, 170), stroke_width=max(1, sz // 14), stroke_fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1.5, sz / 10)))
    lay.alpha_composite(sh); ImageDraw.Draw(lay).text((W // 2, y), text, font=f, anchor='mm', fill=(255, 255, 255, 255))
    if alpha < 1:
        a = np.array(lay); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); lay = Image.fromarray(a)
    return lay

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--frames', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--grid', default=''); ap.add_argument('--width', type=int, default=0); a = ap.parse_args()
    frames = sorted(glob.glob(os.path.join(a.frames, 'f_*.png')))
    assert len(frames) == TOTAL, f'{len(frames)} frames, expected {TOTAL}'
    caps = chunks(); tmp = tempfile.mkdtemp(prefix='fdf-enc-')
    import sys; sys.path.insert(0, HERE); from fine_card import card_layer
    INS = (670, 727)   # 0-based frames: full-frame fine card over "a hundred thousand euros" (22.33-24.23 s)
    cache = {}
    for i, p in enumerate(frames):
        im = Image.open(p).convert('RGBA')
        if a.width and im.size[0] != a.width: im = im.resize((a.width, int(round(a.width * im.size[1] / im.size[0] / 2)) * 2), Image.LANCZOS)
        W, H = im.size
        if INS[0] <= i < INS[1]: im.alpha_composite(card_layer(W, H, (i - INS[0]) / (INS[1] - INS[0])))
        for ca, cb, text in caps:
            if ca <= i < cb:
                u = min((i - ca) / 4, 1.0); u2 = min((cb - i) / 3, 1.0); al = min(u, u2)
                key = (text, round(al, 2), int((1 - u) * 10 * W / 1440))
                if key not in cache: cache[key] = caption_layer(W, H, text, al, (1 - u) * 10 * W / 1440)
                im.alpha_composite(cache[key])
        im.convert('RGB').save(os.path.join(tmp, f'{i:05d}.png'), compress_level=1)
    audio = os.path.join(FILM, 'audio', 'mix.wav')
    if not os.path.exists(audio): audio = os.path.join(FILM, 'audio', 'voice.wav')
    out = os.path.expanduser(a.out); os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'), '-i', audio,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-movflags', '+faststart', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', out], check=True)
    if a.grid:
        sel = [Image.open(os.path.join(tmp, f'{i:05d}.png')).convert('RGB') for i in range(0, TOTAL, FPS)]
        w = 180; h = int(w * 16 / 9); cols = 9; rows = (len(sel) + cols - 1) // cols
        g = Image.new('RGB', (cols * w, rows * (h + 18)), 'black'); d = ImageDraw.Draw(g)
        for k, im in enumerate(sel):
            x, y = (k % cols) * w, (k // cols) * (h + 18); g.paste(im.resize((w, h)), (x, y + 18)); d.text((x + 4, y + 2), f'{k}s', fill='white')
        g.save(os.path.join(FILM, a.grid) if not os.path.isabs(a.grid) else a.grid, quality=85)
    shutil.rmtree(tmp, ignore_errors=True)
    n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                        '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip()
    print('encoded', out, n, 'frames, audio', os.path.basename(audio))

main()
