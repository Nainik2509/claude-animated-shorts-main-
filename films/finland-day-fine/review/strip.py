import sys, glob
from PIL import Image
paths = sys.argv[2:]; out = sys.argv[1]
ims = [Image.open(p).convert('RGB') for p in paths]
h = 640; ims = [im.resize((int(im.width * h / im.height), h)) for im in ims]
W = sum(i.width for i in ims) + 6 * (len(ims) - 1)
o = Image.new('RGB', (W, h), 'black'); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width + 6
o.save(out, quality=88)
