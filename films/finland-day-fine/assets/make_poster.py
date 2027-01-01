"""STICKY TALES shelter poster texture, same artwork as engine/brand.ts brandSign():
yellow #ffd23f field, #20142a frame, two-line Montserrat 900 wordmark, white fill with dark stroke."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', 'v5-starter', 'assets', 'Montserrat.ttf')
W, H = 800, 1184
im = Image.new('RGB', (W, H), '#ffd23f'); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W - 1, H - 1], outline='#20142a', width=int(W * 0.05))
def font(sz):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    return f
lines = ['STICKY', 'TALES']; size = int(W * 0.36)
while max(font(size).getlength(l) for l in lines) > W * 0.8: size -= 4
f = font(size); lh = size * 1.02; y0 = H / 2 - lh / 2
for i, l in enumerate(lines):
    d.text((W / 2, y0 + i * lh), l, font=f, anchor='mm', fill='#ffffff', stroke_width=int(size * 0.11), stroke_fill='#20142a')
im.save(os.path.join(HERE, 'sticky-tales-poster.png'))
print('ok', size)
