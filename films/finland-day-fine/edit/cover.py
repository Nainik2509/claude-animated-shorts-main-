"""Cover: a final frame (hero shocked with the $100,000+ receipt) at 1440x2560 + 2-3 words inside the centred 3:4 crop.
usage: python3 cover.py FRAME.png OUT.jpg"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB').resize((1440, 2560), Image.LANCZOS)
W, H = im.size; top = (H - W * 4 // 3) // 2           # 3:4 crop = y top..top+1920
d = ImageDraw.Draw(im)
def font(sz):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    return f
lines = [('RICH?', '#ffd23f', 210), ('PAY MORE.', '#ffffff', 170)]
y = top + 170
for txt, col, sz in lines:
    f = font(sz)
    while f.getlength(txt) > W - 160: sz -= 6; f = font(sz)
    d.text((W // 2, y), txt, font=f, fill=col, anchor='mt', stroke_width=max(8, sz // 14), stroke_fill='#120e1c')
    y += int(sz * 1.08)
im.save(out, quality=92)
print('cover', out, im.size, 'text band', top + 170, '..', y, '(3:4 crop', top, '..', top + 1920, ')')
