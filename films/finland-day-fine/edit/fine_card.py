"""Full-frame designed insert for the payoff line ("more than a hundred thousand euros"): a stylised official fine card
(bold colour band, illustrated badge icon, big red amount, stamped seal). No real logos/insignia. Returns an RGBA layer.
    from fine_card import card_layer; lay = card_layer(W, H, u)   # u = 0..1 progress (push-in + stamp)"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
_CACHE = {}


def _f(sz, w=900):
    f = ImageFont.truetype(FONT, int(sz))
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f


def _card(W):
    if W in _CACHE: return _CACHE[W]
    cw, ch = int(W * 0.84), int(W * 0.84 * 1.3); s = cw / 1000
    im = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, cw + 40, ch + 50), 60 * s, fill=(10, 8, 30, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle((20, 20, cw + 20, ch + 20), 60 * s, fill='#fff6e2', outline='#141022', width=int(14 * s))
    # colour band + guilloche-ish stripes
    d.rounded_rectangle((20, 20, cw + 20, 20 + int(300 * s)), 60 * s, fill='#1f4fa8', outline='#141022', width=int(14 * s))
    d.rectangle((27, 20 + int(240 * s), cw + 13, 20 + int(300 * s) - 7), fill='#1f4fa8')
    for k in range(8): d.line((20 + int((80 + k * 110) * s), 20 + int(260 * s), 20 + int((140 + k * 110) * s), 20 + int(200 * s)), fill='#2f6fd6', width=int(10 * s))
    # badge icon: star in a shield circle (generic)
    cx, cy, r = 20 + int(150 * s), 20 + int(150 * s), int(95 * s)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill='#ffd23f', outline='#141022', width=int(10 * s))
    pts = [(cx + r * 0.7 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
            cy - r * 0.7 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    d.polygon(pts, fill='#1f4fa8', outline='#141022')
    d.text((20 + int(280 * s), 20 + int(95 * s)), 'SPEEDING', font=_f(92 * s), fill='#ffffff', anchor='lm', stroke_width=int(6 * s), stroke_fill='#141022')
    d.text((20 + int(282 * s), 20 + int(195 * s)), 'FINE  ·  2002', font=_f(70 * s), fill='#ffd23f', anchor='lm', stroke_width=int(5 * s), stroke_fill='#141022')
    # body
    d.text((20 + cw // 2, 20 + int(420 * s)), 'PHONE EXECUTIVE', font=_f(64 * s, 800), fill='#141022', anchor='mm')
    d.rounded_rectangle((20 + int(90 * s), 20 + int(500 * s), 20 + cw - int(90 * s), 20 + int(560 * s)), 20 * s, fill='#ffd23f', outline='#141022', width=int(6 * s))
    d.text((20 + cw // 2, 20 + int(530 * s)), '75 km/h  IN A  50', font=_f(46 * s, 800), fill='#141022', anchor='mm')
    d.text((20 + cw // 2, 20 + int(650 * s)), 'TO PAY', font=_f(56 * s, 800), fill='#5a5068', anchor='mm')
    d.text((20 + cw // 2, 20 + int(800 * s)), '€100,000+', font=_f(150 * s), fill='#e8302a', anchor='mm', stroke_width=int(10 * s), stroke_fill='#141022')
    # bottom: days-of-pay strip (14 little day boxes)
    for k in range(14):
        x0 = 20 + int((95 + k * 58) * s); y0 = 20 + int(960 * s)
        d.rounded_rectangle((x0, y0, x0 + int(48 * s), y0 + int(70 * s)), 8 * s, fill='#e8302a' if k < 14 else '#ffffff', outline='#141022', width=int(4 * s))
    d.text((20 + cw // 2, 20 + int(1110 * s)), 'DAYS OF INCOME', font=_f(58 * s), fill='#1f4fa8', anchor='mm')
    _CACHE[W] = im
    return im


def _stamp(W):
    key = ('stamp', W)
    if key in _CACHE: return _CACHE[key]
    s = W / 1440; r = int(170 * s)
    im = Image.new('RGBA', (2 * r + 40, 2 * r + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 20
    d.ellipse((c - r, c - r, c + r, c + r), outline=(226, 40, 40, 235), width=int(16 * s))
    d.ellipse((c - r + 28 * s, c - r + 28 * s, c + r - 28 * s, c + r - 28 * s), outline=(226, 40, 40, 235), width=int(7 * s))
    d.text((c, c - 28 * s), 'DAY', font=_f(84 * s), fill=(226, 40, 40, 235), anchor='mm')
    d.text((c, c + 52 * s), 'FINE', font=_f(84 * s), fill=(226, 40, 40, 235), anchor='mm')
    im = im.rotate(-18, resample=Image.BICUBIC, expand=True)
    _CACHE[key] = im
    return im


def card_layer(W, H, u):
    """u: 0..1 over the insert. Dim backdrop, card pops in (scale .86 -> 1.0 push), stamp slams at u .35."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a_in = min(1.0, u / 0.08); a_out = min(1.0, (1 - u) / 0.08); a = max(0.0, min(a_in, a_out))
    bg = Image.new('RGBA', (W, H), (14, 12, 40, int(170 * a))); lay.alpha_composite(bg)
    c = _card(W); sc = 0.86 + 0.14 * (1 - (1 - min(1, u / 0.25)) ** 3) + 0.04 * u
    cw = int(c.size[0] * sc); chh = int(c.size[1] * sc); ci = c.resize((cw, chh), Image.LANCZOS)
    if a < 1:
        al = ci.getchannel('A').point(lambda v: int(v * a)); ci.putalpha(al)
    x, y = (W - cw) // 2, int(H * 0.44) - chh // 2
    lay.alpha_composite(ci, (x, y))
    if u > 0.35:
        st = _stamp(W); k = min(1.0, (u - 0.35) / 0.06); ss = (1.6 - 0.6 * k) * 0.8
        si = st.resize((int(st.size[0] * ss * sc), int(st.size[1] * ss * sc)), Image.LANCZOS)
        if a < 1 or k < 1:
            al = si.getchannel('A').point(lambda v: int(v * a * k)); si.putalpha(al)
        lay.alpha_composite(si, (x + int(cw * 0.83) - si.size[0] // 2, y + int(chh * 0.99) - si.size[1] // 2))
    return lay


if __name__ == '__main__':
    import sys
    W, H = 1440, 2560
    base = Image.new('RGBA', (W, H), (60, 70, 120, 255))
    for u in (0.1, 0.5):
        im = base.copy(); im.alpha_composite(card_layer(W, H, u)); im.convert('RGB').save(sys.argv[1].replace('.jpg', f'_{int(u * 10)}.jpg'), quality=85)
