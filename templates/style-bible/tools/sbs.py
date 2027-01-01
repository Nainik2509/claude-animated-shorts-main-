#!/usr/bin/env python3
"""Side-by-side comparison for the style-bible checklist.

  python3 templates/style-bible/tools/sbs.py --ours ours.png --ref ref.jpg --out cmp.jpg \
      [--crop x,y,w,h]... [--refcrop x,y,w,h]... [--label "medium shot"]

Both images are scaled to the same height (960) and placed side by side (ours left, reference right).
Each --crop (in fractions 0-1 of the image, e.g. 0.3,0.2,0.25,0.15) adds a zoomed row below:
our crop | the reference crop (--refcrop with the same index, or the same box if omitted).
"""
import argparse
from PIL import Image, ImageDraw

H = 960


def fit(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def box(im, s):
    x, y, w, h = [float(v) for v in s.split(',')]
    return im.crop((int(x * im.width), int(y * im.height), int((x + w) * im.width), int((y + h) * im.height)))


ap = argparse.ArgumentParser()
ap.add_argument('--ours', required=True)
ap.add_argument('--ref', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--crop', action='append', default=[])
ap.add_argument('--refcrop', action='append', default=[])
ap.add_argument('--label', default='')
a = ap.parse_args()

o, r = Image.open(a.ours).convert('RGB'), Image.open(a.ref).convert('RGB')
top = [fit(o, H), fit(r, H)]
rows = [top]
for i, c in enumerate(a.crop):
    rc = a.refcrop[i] if i < len(a.refcrop) else c
    rows.append([fit(box(o, c), 400), fit(box(r, rc), 400)])
W = max(sum(im.width for im in row) + 30 for row in rows)
Ht = sum(row[0].height for row in rows) + 40 + 10 * len(rows)
canvas = Image.new('RGB', (W, Ht), (30, 30, 34))
d = ImageDraw.Draw(canvas)
d.text((10, 12), f"OURS (left)  |  REFERENCE (right)   {a.label}", fill=(255, 230, 120))
y = 40
for row in rows:
    x = 10
    for im in row:
        canvas.paste(im, (x, y))
        x += im.width + 10
    y += row[0].height + 10
canvas.save(a.out, quality=90)
print(a.out)
