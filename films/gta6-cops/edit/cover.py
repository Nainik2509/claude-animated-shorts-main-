"""Cover: real masked-face frame (Trailer 1), CCTV brackets, three small clean words."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
t = float(sys.argv[1]) if len(sys.argv) > 1 else 69.2
r = B.Reader(B.T1, t, 1, B.vcrop(2560, 1440, .36), (B.W, B.H), 'contrast=1.04:saturation=1.06', 0)
img = r.get(0); r.close()
img, box = B.apply_kb(img, (1.10, 1.10, .5, .40, .5, .40), 0)
img = B.vignette(B.grade(img)).convert('RGBA')
B.draw_brackets(img, B.W * .53, B.H * .40, 700, 760, 30, 99, 'IDENTIFIED', (22, 3, 18))
d = ImageDraw.Draw(img)
B.draw_label(img, B.W // 2, int(B.H * .76), 'COPS REMEMBER', 1, f=B.font(104, 800))
B.draw_label(img, B.W // 2, int(B.H * .815), 'YOU', 1, f=B.font(104, 800))
B.draw_label(img, B.W // 2, int(B.H * .90), 'STICKY TALES', .85, f=B.font(34, 800))
img.convert('RGB').save(os.path.join(B.HERE, 'cover.jpg'), quality=93)
