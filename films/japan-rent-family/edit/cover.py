"""Cover: a strong final frame at 1440x2560 with 2-3 words inside the centred 3:4 crop (y 320..2240).
  python3 films/japan-rent-family/edit/cover.py <frame.png> <out.jpg> ["RENT A DAD"]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FONT = os.path.join(REPO, 'films', 'v5-starter', 'assets', 'Montserrat.ttf')
src, out = sys.argv[1], sys.argv[2]; words = sys.argv[3] if len(sys.argv) > 3 else 'RENT A DAD'
W, H = 1440, 2560
im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
font = ImageFont.truetype(FONT, 150)
try: font.set_variation_by_axes([900])
except Exception: pass
y = 520                                   # upper part of the 3:4 safe crop (320..2240), clear of the faces
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
d.text((W // 2, y + 10), words, font=font, fill=(0, 0, 0, 200), anchor='mm', stroke_width=18, stroke_fill=(0, 0, 0, 200))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(im).text((W // 2, y), words, font=font, fill=(255, 214, 64, 255), anchor='mm', stroke_width=12, stroke_fill=(20, 16, 30, 255))
im.convert('RGB').save(out, quality=92)
print('cover', out)
