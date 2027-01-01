"""GTA6 Cops cover: clean 1440x2560 film frame + 3 bold words (Montserrat 900, black outline), all text inside the
centred Instagram 3:4 crop (1440x1920 -> y 320..2240). usage (film folder): python thumbnail/make_cover.py <frame.png> <out.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1440, 2560; CROP = (320, 2240)
im = Image.open(sys.argv[1]).convert('RGB').resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
F = 'assets/Montserrat.ttf'
def font(size):
    f = ImageFont.truetype(F, size)
    try: f.set_variation_by_axes([900])
    except Exception: pass
    return f
def line(t, y, col, maxw, size):
    f = font(size)
    while d.textlength(t, font=f) > maxw: size -= 4; f = font(size)
    w = d.textlength(t, font=f); x = (W - w) / 2
    d.text((x + 8, y + 12), t, font=f, fill=(10, 6, 24), stroke_width=22, stroke_fill=(10, 6, 24))
    d.text((x, y), t, font=f, fill=col, stroke_width=22, stroke_fill=(0, 0, 0))
    bb = d.textbbox((x, y), t, font=f, stroke_width=22); return bb
b1 = line('COPS NEVER', 1740, (255, 255, 255), 1300, 220)
b2 = line('FORGET?!', 1960, (255, 205, 30), 1300, 300)
assert b1[1] >= CROP[0] and b2[3] <= CROP[1], (b1, b2)
im.save(sys.argv[2], quality=94); print('text box y', b1[1], '..', b2[3], 'inside 3:4 crop', CROP)
