"""GTA 6 Cops Don't Forget You: editorial real-clip cut.

Python + PIL + numpy compositor; ffmpeg decodes clips and encodes. Every shot is
real official Rockstar footage; overlays are minimal (captions, thin highlight
rings, 1-3 word labels, one meter card).

usage: python build.py --frames 0:308 --out sample.mp4 [--stills 120,560 --still-dir dir]
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
SRC = os.path.join(FILM, 'clips', 'src')
REPO = os.path.dirname(os.path.dirname(FILM))
FONT = os.path.join(REPO, 'engine', 'fonts', 'Montserrat.ttf')
W, H, FPS = 1440, 2560, 30
TOTAL = 1369
XF = 10  # blur-dissolve length in frames

T1 = 'QdBZY2fkU-0'   # Trailer 1, 2560x1440
T2 = 'VQRLujxTm3c'   # Trailer 2, 1920x1080 letterboxed (active y 126..954)
CHASE = '53C6gUqRpK4'
HELI = 'GVTE_MuInQg'
CREW = 'L-9NI3mHZVo'
SKY = 'MJOrsRRa9GM'


def font(size, weight=700):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def vcrop(sw, sh, cx=0.5):
    """9:16 crop rect of a source frame, centred at cx (fraction of width)."""
    w = round(sh * 9 / 16)
    x = int(round(min(max(cx * sw - w / 2, 0), sw - w)))
    return (x, 0, w, sh)


# ---------------------------------------------------------------- EDL
# a/b: timeline frames [a, b). t: source in (s). speed 0 = still frame (Ken Burns).
# mode fill: crop (x,y,w,h) of the source scaled to the full frame.
# mode inset: crop shown inside box (x,y,w,h) over a blurred, darkened copy.
# kb: (zoom0, zoom1, cx0, cy0, cx1, cy1) applied to the shot image.
# hl: highlight rings, keys in shot-image normalised coords [(frame, nx, ny)].
# grade: ffmpeg eq params. look: 'mono' for the GTA-5 flashback line.
EDL = [
    dict(id='1a', line=1, a=0, b=98, src=CHASE, t=11.85, mode='fill', crop=None,
         kb=(1.02, 1.10, .5, .55, .5, .52), grade='contrast=1.06:saturation=1.08:brightness=.03',
         note='night chase: police SUV skids, flips, explodes'),
    dict(id='1b', line=1, a=98, b=155, src=HELI, t=4.5, speed=.7, mode='fill', crop=None,
         kb=(1.00, 1.07, .62, .42, .66, .40), grade='contrast=1.04:saturation=1.05',
         mk=[dict(f0=104, f1=153, keys=[(98, .792, .461), (113, .796, .458), (128, .797, .45), (143, .798, .44), (160, .81, .42)],
                  size=(250, 190), label='POLICE HELI', tc=(21, 47, 3))],
         note='police helicopter hunting over the towers'),
    dict(id='2', line=2, a=155, b=240, src=T1, t=63.75, speed=0, mode='inset',
         crop=(0, 0, 2560, 1440), box=(0, 500, 1440, 810),
         kb=(1.00, 1.10, .5, .45, .5, .45), grade='contrast=1.03',
         note='Weazel News LIVE: the crime is on the news (still, slow push)'),
    dict(id='3', line=3, a=240, b=308, src=T1, t=57.45, speed=.78, mode='fill', crop=vcrop(2560, 1440, .5),
         kb=(1.27, 1.33, .5, .41, .5, .39), grade='contrast=1.03:saturation=1.04',
         mk=[dict(f0=248, f1=306, keys=[(240, .505, .222), (308, .505, .222)], size=(250, 290), label='WITNESS', tc=(14, 12, 40))],
         note='neighbourhood-watch phone video of the player: a witness remembers'),
    dict(id='card1', line='4-7', a=308, b=737, mode='card', note='meter card: stars + 4 clue icons'),
    dict(id='8b', line=8, a=737, b=795, src=T1, t=67.0, speed=0, mode='inset',
         crop=(0, 0, 2560, 1440), box=(0, 500, 1440, 810),
         kb=(1.00, 1.10, .5, .5, .5, .5),
         note='Weazel News: DIRT-BIKE DIRT-BAGS, cops fail to stop thugs (they know the crime, not who)'),
    dict(id='card2', line=9, a=795, b=879, mode='card', note='meter card: stars turn red'),
    dict(id='9b', line=9, a=879, b=919, src=T1, t=60.55, speed=.5, mode='fill', crop=vcrop(2560, 1440, .45),
         kb=(1.0, 1.06, .5, .45, .5, .42),
         mk=[dict(f0=881, f1=907, keys=[(879, .48, .455), (885, .46, .457), (900, .385, .50), (907, .37, .515)], size=(380, 210), size1=(760, 380), label='PATROL CAR', tc=(16, 20, 55), lab='tr')],
         note='driver POV: a police cruiser waiting up the road (the search)'),
    dict(id='10', line=10, a=919, b=980, src=T2, t=153.9, mode='fill', crop=(727, 126, 466, 828),
         kb=(1.0, 1.06, .5, .5, .5, .5), look='hot', note='neighbourhood aerial at sunset, warm hot grade'),
    dict(id='11a', line=11, a=980, b=1009, src=CREW, t=9.2, mode='fill', crop=None,
         kb=(1.0, 1.05, .5, .5, .5, .5), note='crew dives into the van: switch cars'),
    dict(id='11b', line=11, a=1009, b=1059, src=CREW, t=4.1, mode='fill', crop=None,
         kb=(1.04, 1.10, .5, .40, .5, .38), note='bandana over the face, new hoodie: change clothes, hide your face'),
    dict(id='12a', line=12, a=1059, b=1116, src=T2, t=108.35, speed=.45, mode='fill', crop=(612, 126, 466, 828),
         kb=(1.0, 1.06, .5, .45, .5, .42),
         mk=[dict(f0=1068, f1=1106, keys=[(1059, .38, .32), (1090, .40, .33), (1100, .55, .35), (1110, .80, .38)], size=(360, 440), label='ONE OFFICER', tc=(22, 3, 18))],
         note='cop in POLICE vest looks up: one officer recognizing you'),
    dict(id='12b', line=12, a=1116, b=1175, src=HELI, t=7.6, mode='fill', crop=None,
         kb=(1.0, 1.06, .5, .5, .5, .5), note='police SUVs charge, shootout: the whole chase is back'),
    dict(id='13', line=13, a=1175, b=1253, src=CHASE, t=8.0, mode='fill', crop=None,
         kb=(1.0, 1.06, .5, .55, .5, .55), look='blur', ab=('GTA 5', 'LOSE THE COPS', 1179),
         note='A/B card over the blurred night escape: GTA 5 / LOSE THE COPS'),
    dict(id='14', line=14, a=1253, b=1369, src=T1, t=76.5, speed=.46, mode='fill', crop=vcrop(2560, 1440, .52),
         kb=(1.0, 1.08, .5, .50, .5, .48), ab=('GTA 6', 'LOSE YOUR IDENTITY', 1255), end=True,
         note='matching A/B card over the masked robbers bursting out (0.5x): GTA 6 / LOSE YOUR IDENTITY'),
]

CARD_BG = dict(src=SKY, t0=2.0, rate=.38, a=308)  # blurred skydive over the city

# ---------------------------------------------------------------- timing
TIM = json.load(open(os.path.join(FILM, 'timing.json')))
WORDS = [w for s in TIM['shots'] for w in s['words']]


def fr(t):
    return int(round(t * FPS))


def word_frame(text, after=0.0):
    for w in WORDS:
        if w['start'] >= after - 1e-6 and w['text'].strip('.,:!?').lower() == text.lower():
            return fr(w['start'])
    raise KeyError(text)


def caption_chunks():
    chunks = []
    for s in TIM['shots']:
        ws = s['words']
        cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            punct = w['text'][-1] in ',.:!?'
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            gap = nxt and nxt['start'] - w['end'] > .25
            if len(cur) == 3 or punct or gap or nxt is None or (len(cur) == 2 and len(ws) - i - 1 == 1 and False):
                chunks.append(cur); cur = []
        if cur:
            chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        a = fr(c[0]['start'])
        b = fr(c[-1]['end']) + 6
        if i + 1 < len(chunks):
            b = min(b, fr(chunks[i + 1][0]['start']))
        text = ' '.join(w['text'] for w in c)
        out.append((a, b, text))
    return out


CAPS = caption_chunks()

# ---------------------------------------------------------------- decoding
def probe(src):
    p = os.path.join(SRC, src + '.mp4')
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                 'stream=width,height', '-of', 'csv=p=0', p]).decode().strip().split(',')
    return int(o[0]), int(o[1])


class Reader:
    """Sequential raw-frame reader for one shot (crop -> scaled -> graded)."""

    def __init__(self, src, t, nframes, crop, size, grade=None, speed=1.0, blur=False):
        self.size = size
        sw, sh = probe(src)
        if crop is None:
            crop = (0, 0, sw, sh)
        x, y, w, h = crop
        vf = [f'crop={w}:{h}:{x}:{y}']
        if speed not in (0, 1.0):
            vf.insert(0, f'setpts=(PTS-STARTPTS)/{speed}')
        vf.append(f'scale={size[0]}:{size[1]}:flags=lanczos')
        if grade:
            vf.append('eq=' + grade)
        if blur:
            vf.append('gblur=sigma=6')
        args = ['ffmpeg', '-v', 'error', '-ss', f'{max(t, 0):.3f}', '-i', os.path.join(SRC, src + '.mp4'),
                '-vf', ','.join(vf), '-frames:v', str(1 if speed == 0 else nframes), '-r', str(FPS),
                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(args, stdout=subprocess.PIPE)
        self.still = speed == 0
        self.last = None
        self.idx = -1

    def get(self, i):
        while self.idx < i:
            if self.still and self.last is not None:
                self.idx = i; break
            buf = self.p.stdout.read(self.size[0] * self.size[1] * 3)
            if len(buf) < self.size[0] * self.size[1] * 3:
                self.idx = i; break  # hold last frame at clip end
            self.last = Image.frombuffer('RGB', self.size, buf, 'raw', 'RGB', 0, 1)
            self.idx += 1
        return self.last

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def kb_box(kb, u, w, h):
    z0, z1, cx0, cy0, cx1, cy1 = kb
    u = min(max(u, 0.0), 1.0)
    e = ease(u) * .6 + u * .4
    z = z0 + (z1 - z0) * e
    cx = cx0 + (cx1 - cx0) * e
    cy = cy0 + (cy1 - cy0) * e
    bw, bh = w / z, h / z
    x0 = min(max(cx * w - bw / 2, 0), w - bw)
    y0 = min(max(cy * h - bh / 2, 0), h - bh)
    return x0, y0, bw, bh


def apply_kb(img, kb, u):
    w, h = img.size
    x0, y0, bw, bh = kb_box(kb, u, w, h)
    return img.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh)), (x0, y0, bw, bh)


def map_pt(nx, ny, box, w, h):
    x0, y0, bw, bh = box
    return ((nx * w - x0) / bw * w, (ny * h - y0) / bh * h, w / bw)


# ---------------------------------------------------------------- overlay drawing
SS = 2  # supersample for vector overlays


def soft_text(layer, xy, text, f, fill=(255, 255, 255, 255), anchor='mm', shadow=150, spacing=0):
    """White text with a soft dark shadow, drawn into an RGBA layer."""
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.text((xy[0], xy[1] + 4), text, font=f, fill=(0, 0, 0, shadow), anchor=anchor,
           stroke_width=6, stroke_fill=(0, 0, 0, shadow))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    layer.alpha_composite(sh)
    d = ImageDraw.Draw(layer)
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(10, 12, 18, 170))


CAP_FONT = font(64, 700)
LABEL_FONT = font(40, 700)
SMALL_FONT = font(30, 700)


def tracked(text, f, spacing):
    return text if spacing == 0 else text  # PIL has no tracking; keep plain


CAPTION_OFF = (1175, TOTAL)  # A/B cards carry lines 13-14


def draw_caption(layer, f, host=False):
    if CAPTION_OFF[0] <= f < CAPTION_OFF[1]:
        return
    x1 = host_x1(f) if host else 0.0
    zone0 = (x1 + .03) * W if x1 else 60  # captions live right of the presenter
    cx = int((zone0 + W - 50) / 2) if x1 else W // 2
    maxw = (W - 50 - zone0) if x1 else W - 120
    for a, b, text in CAPS:
        if a <= f < b:
            u = min((f - a) / 4, 1.0)
            u2 = min((b - f) / 3, 1.0)
            al = int(255 * min(u, u2))
            tmp = Image.new('RGBA', layer.size, (0, 0, 0, 0))
            y = int(H * .825) + int((1 - ease(u)) * 10)
            fnt = CAP_FONT
            if fnt.getlength(text) > maxw:
                fnt = font(max(46, int(64 * maxw / fnt.getlength(text))), 700)
            soft_text(tmp, (cx, y), text, fnt)
            if al < 255:
                a_ = np.array(tmp); a_[..., 3] = (a_[..., 3].astype(np.uint16) * al // 255).astype(np.uint8)
                tmp = Image.fromarray(a_)
            layer.alpha_composite(tmp)


def draw_ring(layer, cx, cy, r, prog, alpha=1.0):
    """Thin white ring drawn on as an arc, with a soft shadow."""
    if prog <= 0:
        return
    pad = 30
    size = int(2 * r + 2 * pad)
    big = Image.new('RGBA', (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    bb = [pad * SS, pad * SS, (pad + 2 * r) * SS, (pad + 2 * r) * SS]
    end = -90 + 360 * ease(prog)
    d.arc(bb, -90, end, fill=(0, 0, 0, int(120 * alpha)), width=12 * SS)
    big = big.filter(ImageFilter.GaussianBlur(6 * SS))
    d = ImageDraw.Draw(big)
    d.arc(bb, -90, end, fill=(255, 255, 255, int(255 * alpha)), width=5 * SS)
    ring = big.resize((size, size), Image.LANCZOS)
    layer.alpha_composite(ring, (int(cx - r - pad), int(cy - r - pad)))


def draw_label(layer, x, y, text, alpha=1.0, anchor='mm', f=None):
    tmp = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    soft_text(tmp, (x, y), text, f or LABEL_FONT, anchor=anchor)
    if alpha < 1:
        a_ = np.array(tmp); a_[..., 3] = (a_[..., 3] * alpha).astype(np.uint8); tmp = Image.fromarray(a_)
    layer.alpha_composite(tmp)


MONO = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 22)


def brackets(d, x0, y0, x1, y1, L, col, width):
    for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(cx, cy + sy * L), (cx, cy), (cx + sx * L, cy)], fill=col, width=width, joint='curve')


def draw_brackets(layer, cx, cy, bw, bh, age, left, label, tc, lab='bl'):
    """CCTV / face-ID viewfinder: thin corner brackets snapping in, REC dot + timecode, small label."""
    a = ease(age / 5) * min(1.0, left / 5)
    if a <= 0:
        return
    snap = 1 + .22 * (1 - ease(age / 7))
    w, h = bw * snap, bh * snap
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    L = min(w, h) * .2
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    brackets(ImageDraw.Draw(sh), x0, y0, x1, y1, L, (0, 0, 0, int(120 * a)), 8)
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(layer)
    brackets(d, x0, y0, x1, y1, L, (255, 255, 255, int(235 * a)), 3)
    # subtle scan line, one pass
    if 0 <= age < 20:
        sy = y0 + (y1 - y0) * age / 20
        d.line([(x0 + 6, sy), (x1 - 6, sy)], fill=(255, 255, 255, int(55 * a)), width=2)
    # REC dot + timecode above the top-left corner
    secs = tc[2] + age // FPS
    t = f'{tc[0]:02d}:{tc[1]:02d}:{secs:02d}'
    blink = 1.0 if (age // 15) % 2 == 0 else .35
    d.ellipse([x0, y0 - 34, x0 + 14, y0 - 20], fill=(255, 45, 60, int(240 * a * blink)))
    tx = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tx)
    td.text((x0 + 24, y0 - 27), 'REC ' + t, font=MONO, fill=(0, 0, 0, int(150 * a)), anchor='lm')
    layer.alpha_composite(tx.filter(ImageFilter.GaussianBlur(3)))
    d.text((x0 + 24, y0 - 27), 'REC ' + t, font=MONO, fill=(255, 255, 255, int(220 * a)), anchor='lm')
    if lab == 'tr':  # label above the top-right corner (keeps the lower edge clear)
        draw_label(layer, x1, y0 - 27, label, a, anchor='rm', f=SMALL_FONT)
    else:
        draw_label(layer, x0, y1 + 34, label, a, anchor='lm', f=SMALL_FONT)


def draw_pointer(layer, p, alpha, grow):
    """Person marker: small label beside them + a short thin line ending near the shoulder (never on a face)."""
    if alpha <= 0:
        return
    lx, ly, ax, ay = p['lx'] * W, p['ly'] * H, p['ax'] * W, p['ay'] * H
    left = p.get('side') == 'l'
    tw = LABEL_FONT.getlength(p['label'])
    sx = lx + tw / 2 if left else lx + tw / 2
    sy = ly + 30
    ex, ey = sx + (ax - sx) * grow, sy + (ay - sy) * grow
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.line([(sx, sy), (ex, ey)], fill=(0, 0, 0, int(110 * alpha)), width=7)
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    layer.alpha_composite(sh)
    d = ImageDraw.Draw(layer)
    d.line([(sx, sy), (ex, ey)], fill=(255, 255, 255, int(230 * alpha)), width=3)
    if grow > .95:
        d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=(255, 255, 255, int(240 * alpha)))
    draw_label(layer, lx, ly, p['label'], alpha, anchor='lm')


def draw_ab(layer, small, big, a):
    """Matching minimal A/B text card (GTA 5 vs GTA 6), same glass style as the meter card."""
    if a <= 0:
        return
    cw, ch = 1100, 300
    S = SS
    im = Image.new('RGBA', (cw * S, ch * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, cw * S - 1, ch * S - 1], radius=44 * S, fill=(12, 15, 24, 150),
                        outline=(255, 255, 255, 46), width=2 * S)
    d.text((cw * S // 2, 92 * S), small, font=font(34 * S, 700), fill=(255, 255, 255, 175), anchor='mm')
    d.line([(cw * S // 2 - 60 * S, 140 * S), (cw * S // 2 + 60 * S, 140 * S)], fill=(255, 255, 255, 70), width=2 * S)
    d.text((cw * S // 2, 205 * S), big, font=font(68 * S, 800), fill=(255, 255, 255, 255), anchor='mm')
    card = im.resize((cw, ch), Image.LANCZOS)
    sc = .96 + .04 * a
    card = card.resize((int(cw * sc), int(ch * sc)), Image.LANCZOS)
    arr = np.array(card); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); card = Image.fromarray(arr)
    sh = Image.new('RGBA', (cw + 160, ch + 160), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([80, 100, cw + 80, ch + 90], radius=50, fill=(0, 0, 0, int(110 * a)))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    cy = int(H * .14)
    d0 = ImageDraw.Draw(layer)
    g = 16 + 10 * (1 - a)
    brackets(d0, W // 2 - cw // 2 - g, cy - ch // 2 - g, W // 2 + cw // 2 + g, cy + ch // 2 + g, 40, (255, 255, 255, int(150 * a)), 3)
    layer.alpha_composite(sh, (W // 2 - (cw + 160) // 2, cy - ch // 2 - 80))
    layer.alpha_composite(card, (W // 2 - card.size[0] // 2, cy - card.size[1] // 2))


def interp_keys(keys, f):
    if f <= keys[0][0]:
        return keys[0][1:]
    for (fa, xa, ya), (fb, xb, yb) in zip(keys, keys[1:]):
        if fa <= f <= fb:
            u = (f - fa) / max(fb - fa, 1)
            return xa + (xb - xa) * u, ya + (yb - ya) * u
    return keys[-1][1:]


# ---------------------------------------------------------------- meter card
def star_pts(cx, cy, r, inner=.47):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return pts


def bez(p0, p1, p2, p3, n=10):
    out = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        out.append((mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
                    mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def icon(d, clue, cx, cy, s, col):
    """Pictograms ported from hud.ts (face, outfit, car, cctv), white flat fill."""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    if clue == 'FACE':
        body = [(-22, 24)] + bez((-22, 24), (-23, 10), (-13, 6), (-6, 5)) + [(-6, 0), (6, 0), (6, 5)] + \
            bez((6, 5), (13, 6), (23, 10), (22, 24))
        d.polygon(P(body), fill=col)
        d.ellipse([cx - 12 * s, cy - 25 * s, cx + 12 * s, cy + 5 * s], fill=col)
    elif clue == 'OUTFIT':
        pts = [(-10, -23), (-26, -14), (-18, 1), (-11, -3), (-11, 23), (11, 23), (11, -3), (18, 1), (26, -14), (10, -23)] + \
            bez((10, -23), (9, -11), (-9, -11), (-10, -23))
        d.polygon(P(pts), fill=col)
    elif clue == 'CAR':
        pts = [(-28, 4), (-21, -1), (-13, -3), (-5, -17), (12, -17), (22, -3), (29, 3), (29, 14), (-28, 14)]
        d.polygon(P(pts), fill=col)
        for x in (-17, 18):
            d.ellipse([cx + (x - 8) * s, cy + 6 * s, cx + (x + 8) * s, cy + 22 * s], fill=(20, 24, 34, 255))
            d.ellipse([cx + (x - 4) * s, cy + 10 * s, cx + (x + 4) * s, cy + 18 * s], fill=col)
        d.polygon(P([(-8, -4), (-3, -12), (2, -12), (2, -4)]), fill=(20, 24, 34, 255))
        d.polygon(P([(6, -12), (10, -12), (16, -4), (6, -4)]), fill=(20, 24, 34, 255))
    else:  # CCTV
        d.line(P([(-24, 8), (-24, 26)]), fill=col, width=int(6 * s))
        d.line(P([(-24, 19), (-10, 19), (-3, 4)]), fill=col, width=int(6 * s))
        ang = .30
        def rot(pts, ox=0, oy=-7):
            return [(cx + (x * math.cos(ang) - y * math.sin(ang) + ox) * s,
                     cy + (x * math.sin(ang) + y * math.cos(ang) + oy) * s) for x, y in pts]
        d.polygon(rot([(-25, -14), (17, -14), (17, 11), (-25, 11)]), fill=col)
        d.polygon(rot([(14, -8), (26, -5), (26, 7), (14, 10)]), fill=col)


CLUES = ['FACE', 'OUTFIT', 'CAR', 'CCTV']


def card_state(f):
    """Card animation keyed to narration words (absolute frame -> state)."""
    st = dict(appear=ease((f - 308) / 10), stars=[], clues=[], clue_dim=1.0)
    six = word_frame('six-star')
    hollow = word_frame('Hollow')
    red = word_frame('Red')
    exposed = word_frame('exposed')
    for k in range(6):
        on = six + 2 * k
        kind = 'solid' if f >= on else 'off'
        born = on
        if f >= hollow + 2 * k:
            kind, born = 'hollow', hollow + 2 * k
        if f >= red + 2 * k:
            kind, born = 'red', red + 2 * k
        pulse = 0.0
        if exposed <= f < exposed + 24 and kind == 'solid':
            pulse = math.sin((f - exposed - 2 * k) / 24 * math.pi) if f - exposed - 2 * k > 0 else 0
        st['stars'].append((kind, (f - born), pulse))
    slots = word_frame('icons')
    ftimes = [word_frame('face'), word_frame('outfit'), word_frame('getaway'), word_frame('CCTV')]
    for i, c in enumerate(CLUES):
        st['clues'].append((f - (slots + 3 * i), f - ftimes[i]))
    if f >= word_frame('stars', after=20.0):
        st['clue_dim'] = 1 - .55 * ease((f - word_frame('stars', after=20.0)) / 10)
    return st


CARD_Y = 890  # card centre: clear of the host zone (bottom-left)


def draw_card(layer, f):
    st = card_state(f)
    cw, ch = 1160, 760
    big = Image.new('RGBA', (cw * SS, ch * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    S = SS
    d.rounded_rectangle([0, 0, cw * S - 1, ch * S - 1], radius=44 * S, fill=(12, 15, 24, 150),
                        outline=(255, 255, 255, 46), width=2 * S)
    hf = font(30 * S, 700)
    d.text((cw * S // 2, 74 * S), 'W A N T E D   L E V E L', font=hf, fill=(255, 255, 255, 165), anchor='mm')
    # stars
    sr = 66
    gap = 168
    x0 = cw / 2 - gap * 2.5
    for k, (kind, age, pulse) in enumerate(st['stars']):
        pop = 1 + .18 * math.sin(min(max(age, 0) / 8, 1) * math.pi) if 0 <= age < 8 else 1
        r = sr * (pop + .08 * pulse)
        cx, cy = (x0 + gap * k) * S, 230 * S
        pts = star_pts(cx, cy, r * S)
        if kind == 'off':
            d.polygon(pts, outline=(255, 255, 255, 70), width=3 * S)
        elif kind == 'solid':
            d.polygon(pts, fill=(255, 255, 255, 255))
        elif kind == 'hollow':
            d.polygon(pts, outline=(255, 255, 255, 255), width=7 * S)
        else:
            glow = Image.new('RGBA', big.size, (0, 0, 0, 0))
            ImageDraw.Draw(glow).polygon(pts, fill=(255, 40, 70, 150))
            big.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14 * S)))
            d = ImageDraw.Draw(big)
            d.polygon(pts, fill=(255, 62, 86, 255))
    # divider
    d.line([(120 * S, 360 * S), ((cw - 120) * S, 360 * S)], fill=(255, 255, 255, 40), width=2 * S)
    # clue slots
    lf = font(32 * S, 700)
    igap = 250
    ix0 = cw / 2 - igap * 1.5
    for i, (slot_age, clue_age) in enumerate(st['clues']):
        if slot_age < 0:
            continue
        sa = ease(slot_age / 8)
        cx, cy = (ix0 + igap * i) * S, 500 * S
        rr = 82 * S
        dim = st['clue_dim']
        if clue_age < 0:
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, int(60 * sa)), width=3 * S)
            continue
        ca = ease(clue_age / 7)
        pop = 1 + .12 * math.sin(min(clue_age / 9, 1) * math.pi)
        rr2 = rr * pop
        d.ellipse([cx - rr2, cy - rr2, cx + rr2, cy + rr2], fill=(255, 255, 255, int(38 * ca * dim)),
                  outline=(255, 255, 255, int(235 * ca * dim)), width=4 * S)
        icon(d, CLUES[i], cx, cy - 4 * S, 1.75 * S * pop, (255, 255, 255, int(255 * ca * dim)))
        d.text((cx, cy + 130 * S), CLUES[i], font=lf, fill=(255, 255, 255, int(235 * ca * dim)), anchor='mm')
    # brand corner
    d.text(((cw - 44) * S, (ch - 36) * S), 'STICKY TALES', font=font(22 * S, 700),
           fill=(255, 255, 255, 120), anchor='rm')
    card = big.resize((cw, ch), Image.LANCZOS)
    a = st['appear']
    if a < 1:
        sc = .96 + .04 * a
        card = card.resize((int(cw * sc), int(ch * sc)), Image.LANCZOS)
        arr = np.array(card); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); card = Image.fromarray(arr)
    # soft shadow under card
    shadow = Image.new('RGBA', (cw + 160, ch + 160), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([80, 100, cw + 80, ch + 90], radius=50, fill=(0, 0, 0, int(110 * a)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    cy0 = CARD_Y - ch // 2
    layer.alpha_composite(shadow, (W // 2 - (cw + 160) // 2, cy0 - 80))
    layer.alpha_composite(card, (W // 2 - card.size[0] // 2, CARD_Y - card.size[1] // 2))
    if a > 0:
        g = 18 + 10 * (1 - a)
        d = ImageDraw.Draw(layer)
        brackets(d, W // 2 - cw // 2 - g, cy0 - g, W // 2 + cw // 2 + g, cy0 + ch + g, 46, (255, 255, 255, int(150 * a)), 3)


# ---------------------------------------------------------------- shot rendering
class ShotRender:
    def __init__(self, shot):
        self.s = shot
        self.a0 = max(shot['a'] - XF // 2, 0)
        self.b0 = min(shot['b'] + XF // 2, TOTAL)
        n = self.b0 - self.a0
        s = shot
        self.readers = []
        if s['mode'] == 'card':
            t = CARD_BG['t0'] + CARD_BG['rate'] * (self.a0 - CARD_BG['a']) / FPS
            self.bg = Reader(SKY, t, n + 4, None, (360, 640),
                             grade='brightness=-.06:saturation=1.1', speed=CARD_BG['rate'])
            self.readers.append(self.bg)
            return
        speed = s.get('speed', 1.0)
        t = s['t'] - (s['a'] - self.a0) / FPS * (speed or 1.0)
        if s['mode'] == 'fill':
            self.fg = Reader(s['src'], t, n + 2, s.get('crop'), (W, H), s.get('grade'), speed)
            self.readers.append(self.fg)
        else:
            bx = s['box']
            self.fg = Reader(s['src'], t, n + 2, s['crop'], (bx[2], bx[3]), s.get('grade'), speed)
            sw, sh = probe(s['src'])
            self.bg = Reader(s['src'], t, n + 2, vcrop(sw, sh), (180, 320), 'brightness=-.05', speed)
            self.readers += [self.fg, self.bg]

    def frame(self, f):
        s = self.s
        i = f - self.a0
        u = (f - s['a']) / max(s['b'] - s['a'], 1)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if s['mode'] == 'card':
            bg = self.bg.get(i)
            img = vignette(grade(blur_bg(bg, dark=.52)))
            img = img.convert('RGBA')
            draw_card(img, f)
            return img.convert('RGB')
        if s['mode'] == 'fill':
            img, box = apply_kb(self.fg.get(i), s['kb'], u)
            if s.get('look') == 'blur':
                small = img.resize((W // 8, H // 8), Image.BILINEAR)
                img = blur_bg(small, dark=.42)
                img = Image.blend(img, img.convert('L').convert('RGB'), .35)
            elif s.get('look') == 'mono':
                g = img.convert('L').convert('RGB')
                img = Image.blend(img, g, .85)
                img = Image.eval(img, lambda v: int(v * .88))
            elif s.get('look') == 'hot':
                warm = Image.new('RGB', img.size, (255, 70, 40))
                img = Image.blend(img, Image.composite(warm, img, radial_mask()), .16)
        else:
            bx = s['box']
            bg, _ = apply_kb(self.bg.get(i), (1.0, 1.04, .5, .5, .5, .47), u)  # slower layer: parallax
            bg = blur_bg(bg, dark=.45)
            fg, box = apply_kb(self.fg.get(i), s['kb'], u)
            img = bg.convert('RGBA')
            m = Image.new('L', fg.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, fg.size[0] - 1, fg.size[1] - 1], radius=0, fill=255)
            img.paste(fg, (bx[0], bx[1]), m)
            img = img.convert('RGB')
        img = vignette(grade(img))
        img = img.convert('RGBA')
        for m in s.get('mk', []):
            if m['f0'] <= f < m['f1']:
                nx, ny = interp_keys(m['keys'], f)
                x, y, sc = map_pt(nx, ny, box, W, H)
                mu = (f - m['f0']) / max(m['f1'] - m['f0'], 1)
                s0, s1 = m['size'], m.get('size1', m['size'])
                bw_, bh_ = s0[0] + (s1[0] - s0[0]) * mu, s0[1] + (s1[1] - s0[1]) * mu
                draw_brackets(img, x, y, bw_ * sc, bh_ * sc, f - m['f0'], m['f1'] - f, m['label'], m['tc'], m.get('lab', 'bl'))
        if s.get('ab'):
            small, big, a0 = s['ab']
            draw_ab(img, small, big, ease((f - a0) / 10))
        if s.get('label'):
            text, l0, l1 = s['label']
            if l0 <= f < l1:
                la = ease((f - l0) / 6) * min(1, (l1 - f) / 5)
                draw_label(img, 96, 300, text, la, anchor='lm', f=font(56, 800))
                d = ImageDraw.Draw(img)
                d.line([(98, 340), (98 + int(150 * ease((f - l0) / 10)), 340)], fill=(255, 255, 255, int(230 * la)), width=5)
        return img.convert('RGB')

    def close(self):
        for r in self.readers:
            r.close()


_LUT = None


def grade(img):
    """One consistent grade for every clip: gentle S-curve, lifted blacks, soft highlight roll-off."""
    global _LUT
    if _LUT is None:
        x = np.arange(256) / 255.0
        y = x + .10 * np.sin(2 * np.pi * x) * (-.5)  # mild S
        y = 0.03 + 0.95 * np.clip(y, 0, 1)
        y = np.clip(y, 0, 1) ** 1.02
        _LUT = [int(v * 255 + .5) for v in y] * 3
    return img.point(_LUT)


_RAD = None


def radial_mask():
    global _RAD
    if _RAD is None:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W * .7)) ** 2 + ((yy - H * .55) / (H * .5)) ** 2)
        _RAD = Image.fromarray((np.clip(1 - d, 0, 1) * 255).astype(np.uint8))
    return _RAD


_VIG = None


def vignette(img):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H:4, 0:W:4]
        d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
        v = np.clip(1 - .22 * np.clip(d - .55, 0, 1) / .45, 0, 1)
        # protect caption band so captions stay legible: slightly darker low band
        band = np.exp(-(((yy - H * .825) / (H * .07)) ** 2)) * .10
        v = np.clip(v - band, 0, 1)
        _VIG = Image.fromarray((v * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    black = Image.new('RGB', img.size, (0, 0, 0))
    return Image.composite(img, black, _VIG)


def blur_bg(small, dark=.5):
    b = small.filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)
    return Image.eval(b, lambda v: int(v * (1 - dark)))


def end_tag(img, f, host=False):
    """Final 1.6 s: small STICKY TALES tag, bottom centre above the caption band."""
    a0 = 1321
    if f < a0:
        return img
    a = ease((f - a0) / 10)
    img = img.convert('RGBA')
    draw_label(img, int(((host_x1(f) + .03) * W + W - 50) / 2) if host else W // 2, int(H * .90), 'STICKY TALES', a * .9, f=font(34, 800))
    return img.convert('RGB')


# ---------------------------------------------------------------- host presenter
HOST = os.path.join(FILM, 'host', 'host.mp4')
_LAYOUT = None


def host_x1(f):
    """Right edge (fraction) of the presenter for the line playing at frame f, from host/layout.json."""
    global _LAYOUT
    if _LAYOUT is None:
        try:
            _LAYOUT = json.load(open(os.path.join(FILM, 'host', 'layout.json')))['lines']
        except Exception:
            _LAYOUT = []
    for L in _LAYOUT:
        if L['frames'][0] <= f < L['frames'][1]:
            return L['bbox'][2] if L.get('visible', True) else 0.0
    return .53


class Host:
    """Green-screen (#00FF00) bean presenter, keyed in numpy with despill + soft shadow.
    Visibility and bounding box come from the key itself, so hidden lines need no metadata."""

    def __init__(self, f0):
        self.ok = os.path.exists(HOST) and not os.environ.get('NO_HOST')
        self.idx = f0 - 1
        if self.ok:
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.4f}', '-i', HOST, '-vf', f'scale={W}:{H}',
                                       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)

    def get(self, f):
        """-> (rgba Image or None, visible bool, bbox in px or None)"""
        if not self.ok:
            return None, False, None
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            return None, False, None
        a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.int16)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        mx = np.maximum(r, b)
        spill = g - mx
        alpha = 1 - np.clip((spill - 40) / 90.0, 0, 1)
        g2 = np.where(spill > 0, mx + np.clip(spill, 0, None) * .15, g)  # despill green fringe
        out = np.dstack([r, g2, b]).clip(0, 255).astype(np.uint8)
        al8 = (alpha * 255).astype(np.uint8)
        A = Image.fromarray(al8).filter(ImageFilter.GaussianBlur(1.2))
        al8 = np.array(A)
        cov = al8[::8, ::8] > 128
        if cov.mean() < .002:
            return None, False, None
        ys, xs = np.nonzero(cov)
        bbox = (xs.min() * 8, ys.min() * 8, xs.max() * 8 + 8, ys.max() * 8 + 8)
        return Image.fromarray(np.dstack([out, al8])), True, bbox

    def close(self):
        if self.ok:
            self.p.kill()


def composite_host(img, rgba):
    small = rgba.getchannel('A').resize((W // 4, H // 4), Image.BILINEAR)
    sh = Image.new('L', small.size, 0)
    sh.paste(small, (5, 6))
    sh = sh.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    sh = sh.point(lambda v: int(v * .38))
    black = Image.new('RGB', (W, H), (0, 0, 0))
    img = Image.composite(black, img, sh)
    img = img.convert('RGBA')
    img.alpha_composite(rgba)
    return img


# ---------------------------------------------------------------- main
def shot_at(f):
    return [s for s in EDL if max(s['a'] - XF // 2, 0) <= f < min(s['b'] + XF // 2, TOTAL)]


def render(f0, f1, sink, stills=None):
    live = {}
    host = Host(f0)
    for f in range(f0, f1):
        act = shot_at(f)
        ids = {s['id'] for s in act}
        for k in list(live):
            if k not in ids:
                live.pop(k).close()
        for s in act:
            if s['id'] not in live:
                live[s['id']] = ShotRender(s)
        frames = []
        for s in act:
            frames.append((s, live[s['id']].frame(f)))
        if len(frames) == 1:
            img = frames[0][1]
        else:
            (sa, ia), (sb, ib) = sorted(frames, key=lambda p: p[0]['a'])[:2]
            B = sb['a']
            al = ease((f - (B - XF // 2) + .5) / XF)
            r = 9 * math.sin(math.pi * al)  # blur-dissolve: soften both sides through the mix
            if r > .4:
                ia = ia.filter(ImageFilter.GaussianBlur(r)); ib = ib.filter(ImageFilter.GaussianBlur(r))
            img = Image.blend(ia, ib, al)
        hr, hvis, _ = host.get(f)
        if hr is not None:
            img = composite_host(img, hr)
        img = img.convert('RGBA')
        draw_caption(img, f, hvis)
        img = end_tag(img.convert('RGB'), f, hvis)
        if sink:
            sink.write(img.tobytes())
        if stills is not None and f in stills:
            stills[f] = img.copy()
        if f % 30 == 0:
            print('frame', f, file=sys.stderr, flush=True)
    for r in live.values():
        r.close()
    host.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', default=f'0:{TOTAL}')
    ap.add_argument('--out')
    ap.add_argument('--audio')
    ap.add_argument('--stills', default='')
    ap.add_argument('--still-dir', default=os.path.join(HERE, 'stills'))
    a = ap.parse_args()
    f0, f1 = map(int, a.frames.split(':'))
    stills = {int(x): None for x in a.stills.split(',') if x}
    if a.out:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
               '-i', '-']
        if a.audio:
            cmd += ['-ss', f'{f0 / FPS:.4f}', '-t', f'{(f1 - f0) / FPS:.4f}', '-i', a.audio, '-map', '0:v', '-map', '1:a',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2']
        cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                a.out]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        render(f0, f1, enc.stdin, stills)
        enc.stdin.close(); enc.wait()
    else:
        f_need = sorted(stills)
        for f in f_need:
            render(f, f + 1, None, stills)
    os.makedirs(a.still_dir, exist_ok=True)
    for f, im in stills.items():
        if im is not None:
            im.save(os.path.join(a.still_dir, f'f{f:04d}.jpg'), quality=92)


if __name__ == '__main__':
    main()
