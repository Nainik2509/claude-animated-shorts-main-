"""Burn small low captions onto the rendered frames and encode with the film's mix.

usage: python3 films/swiss-guinea-pig/edit/build.py --out PATH.mp4 [--grid review/grid-1s.jpg]
Frames: films/swiss-guinea-pig/frames/s*/f_####.png (1122). Audio: audio/mix.wav (falls back to audio/voice.wav).
Captions follow films/gta6-cops/edit/build.py: Montserrat 700 at 64 px per 1440 px width (the small size), centred at
82.5% of the height, white with a soft shadow, at most 3 words, a short fade in/out."""
import argparse, glob, json, os, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(FILM))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
TIM = json.load(open(os.path.join(FILM, 'timing.json')))
FPS = 30; TOTAL = TIM['totalFrames']
fr = lambda s: int(round(s * FPS))


def chunks():
    out = []
    for s in TIM['shots']:
        ws = s['words']; cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            if len(cur) == 3 or w['text'][-1] in ',.:!?' or nxt is None or (nxt['start'] - w['end'] > .25):
                out.append(cur); cur = []
    res = []
    for i, c in enumerate(out):
        a = fr(c[0]['start']); b = fr(c[-1]['end']) + 6
        if i + 1 < len(out): b = min(b, fr(out[i + 1][0]['start']))
        res.append((a, b, ' '.join(w['text'] for w in c)))
    return res


def font(size):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f


def caption(img, f, caps, fnt, W, H):
    for a, b, text in caps:
        if a <= f < b:
            al = min((f - a) / 4, (b - f) / 3, 1.0)
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            y = int(H * 0.825) + int((1 - min(1.0, (f - a) / 4)) * H * 0.004)
            sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
            ds.text((W // 2, y + max(1, W // 480)), text, font=fnt, fill=(0, 0, 0, 170), anchor='mm', stroke_width=max(1, W // 360), stroke_fill=(0, 0, 0, 170))
            sh = sh.filter(ImageFilter.GaussianBlur(max(1.5, W / 240)))
            d.text((W // 2, y), text, font=fnt, fill=(255, 255, 255, 255), anchor='mm')
            lay = Image.alpha_composite(sh, lay)
            if al < 1:
                arr = np.array(lay); arr[..., 3] = (arr[..., 3] * al).astype(np.uint8); lay = Image.fromarray(arr)
            img = Image.alpha_composite(img, lay)
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--grid', default='')
    ap.add_argument('--frames', default=os.path.join(FILM, 'frames', 's*', 'f_*.png'))
    a = ap.parse_args()
    files = sorted(glob.glob(a.frames))
    assert len(files) == TOTAL, f'{len(files)} frames, expected {TOTAL}'
    W, H = Image.open(files[0]).size
    caps = chunks(); fnt = font(max(16, int(64 * W / 1440)))
    tmp = a.out + '.cap'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, p in enumerate(files):
        img = caption(Image.open(p).convert('RGBA'), i, caps, fnt, W, H)
        img.convert('RGB').save(os.path.join(tmp, f'{i:06d}.png'), compress_level=1)
    audio = os.path.join(FILM, 'audio', 'mix.wav')
    if not os.path.exists(audio): audio = os.path.join(FILM, 'audio', 'voice.wav')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, '%06d.png'), '-i', audio,
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', a.out]
    subprocess.run(cmd, check=True)
    if a.grid:  # 1-s frame grid (frames 0, 30, 60, ...), 8 per row
        idx = list(range(0, TOTAL, 30)); tw = 180; th = int(H * tw / W); cols = 8
        G = Image.new('RGB', (tw * cols, th * ((len(idx) + cols - 1) // cols)), 'black'); dr = ImageDraw.Draw(G)
        for k, i in enumerate(idx):
            im = Image.open(os.path.join(tmp, f'{i:06d}.png')).resize((tw, th)); G.paste(im, ((k % cols) * tw, (k // cols) * th))
            dr.text(((k % cols) * tw + 4, (k // cols) * th + 4), f'{i / 30:.0f}s', fill=(255, 255, 0))
        G.save(a.grid, quality=85)
    shutil.rmtree(tmp, ignore_errors=True)
    n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                        '-of', 'csv=p=0', a.out], capture_output=True, text=True).stdout.strip()
    print('encoded', a.out, 'frames', n, 'audio', os.path.basename(audio))


if __name__ == '__main__':
    main()
