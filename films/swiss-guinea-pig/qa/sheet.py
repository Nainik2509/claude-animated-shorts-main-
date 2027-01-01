"""python3 qa/sheet.py OUT.jpg img1 img2 ... : labelled contact sheet (3 per row, 360 px wide tiles)."""
import sys
from PIL import Image, ImageDraw
out, fs = sys.argv[1], sys.argv[2:]
tw = 360; ims = [Image.open(f).convert('RGB') for f in fs]; th = int(ims[0].height * tw / ims[0].width)
cols = 3; rows = (len(ims) + cols - 1) // cols
W = Image.new('RGB', (tw * cols, th * rows), 'black')
for i, (f, im) in enumerate(zip(fs, ims)):
    im = im.resize((tw, th)); d = ImageDraw.Draw(im); d.text((6, 6), f.split('/')[-1], fill=(255, 255, 0))
    W.paste(im, ((i % cols) * tw, (i // cols) * th))
W.save(out, quality=88)
