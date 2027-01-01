"""QA: frame count, every-frame black/flat scan, loudness, contact sheet. usage: python qa.py video.mp4"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image

v = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qa')
os.makedirs(out, exist_ok=True)
w, h = 90, 160
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     stdout=subprocess.PIPE)
n, black, flat, frames = 0, [], [], []
while True:
    b = p.stdout.read(w * h * 3)
    if len(b) < w * h * 3:
        break
    a = np.frombuffer(b, np.uint8).reshape(h, w, 3)
    m, sd = a.mean(), a.std()
    if m < 8:
        black.append(n)
    if sd < 4:
        flat.append(n)
    if n % 30 == 0:
        frames.append(Image.fromarray(a.copy()))
    n += 1
cols = 12
sheet = Image.new('RGB', (cols * w, ((len(frames) + cols - 1) // cols) * h))
for i, im in enumerate(frames):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(os.path.join(out, os.path.basename(v).replace('.mp4', '-contact.jpg')))
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
tail = o[o.rindex('Summary:'):]
I = float(tail.split('I:')[1].split('LUFS')[0])
TP = float(tail.split('Peak:')[1].split('dBFS')[0])
pr = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration',
                                         '-of', 'json', v]))
rep = dict(file=v, frames=n, expected=1369, black_frames=black, flat_frames=flat, lufs=I, true_peak_dbfs=TP, probe=pr,
           pass_=n == 1369 and not black and abs(I + 14) <= .5)
json.dump(rep, open(os.path.join(out, os.path.basename(v).replace('.mp4', '-qa.json')), 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ('frames', 'black_frames', 'flat_frames', 'lufs', 'true_peak_dbfs', 'pass_')}))
