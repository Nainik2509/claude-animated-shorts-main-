"""molasses-flood mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/molasses-flood/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 30.9; N = int(END * SR)
W = json.loads((A / 'words-tight.json').read_text()); T = lambda i: W[i]['start']

def clip(i, start=0., dur=None, speed=1., fade=.015, peak=.9):
    f = []
    if speed != 1: f.append(f'asetrate={int(SR*speed)},aresample={SR}')
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(LIB / f'{i}.mp3' if not i.startswith('fs-') else EXTRA / f'{i}.wav')] + (['-t', str(dur * speed)] if dur else []) + ['-ac', '1', '-ar', str(SR)] + (['-af', ','.join(f)] if f else []) + ['-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, 'float32').copy()
    if not len(x): raise ValueError(f'empty clip {i} at {start}')
    n = min(len(x) // 2, int(fade * SR))
    if n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x / (np.abs(x).max() or 1) * peak

def loop(i, s0, dur, xf=.5):
    seg = clip(i, s0, None, fade=.02, peak=.8); n = int(dur * SR); k = min(int(xf * SR), len(seg) // 3); out = np.zeros(n + len(seg)); p = 0; ramp = np.linspace(0, 1, k)
    while p < n:
        s = seg.copy(); s[:k] *= ramp; s[-k:] *= ramp[::-1]; out[p:p + len(s)] += s; p += len(s) - k
    out = out[:n]; m = int(.5 * SR); out[:m] *= np.linspace(0, 1, m); out[-m:] *= np.linspace(1, 0, m); return out

def lufs(x):
    p = subprocess.run(['ffmpeg', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype('float32').tobytes(), capture_output=True)
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', p.stderr.decode()); return float(m[-1]) if m else -70.

sr, v = wavfile.read(A / 'voice.wav'); v = v.astype('float32') / (32768. if v.dtype == np.int16 else 2147483648. if v.dtype == np.int32 else 1.)
if v.ndim == 1: v = np.stack([v, v], 1)
v = np.pad(v[:N], ((0, max(0, N - len(v))), (0, 0)))
ev = np.zeros((N, 2), 'float32'); bd = np.zeros((N, 2), 'float32'); cues = []; used = {}
def put(buf, x, t, db, pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)]; g = 10 ** (db / 20); buf[i:i + len(x), 0] += x * g * np.sqrt(.5 * (1 - pan)) * 1.414; buf[i:i + len(x), 1] += x * g * np.sqrt(.5 * (1 + pan)) * 1.414
def fx(t, i, s, d, db, why, pan=0., **k):
    put(ev, clip(i, s, d, **k), t, db, pan); cues.append(dict(t=round(t, 2), id=i, db=db, why=why)); used.setdefault(i, []).append(why)
def bed(i, s0, t0, t1, db, why):
    put(bd, loop(i, s0, t1 - t0), t0, db); cues.append(dict(t=round(t0, 2), id=i, db=db, why=why, bed=True)); used.setdefault(i, []).append(why + ' (bed)')



L2,L3,L4,L5,L6,L7,L8,L9,L10,L11,L12 = [T(i) for i in (7,16,26,33,40,44,56,65,68,75,85)]
fx(0.0,'3113',0,2.2,-9,'wave rumble',speed=.8,fade=.2)
fx(L2,'1798',0,.5,-9,'cut to the spoon')
fx(T(8),'0648',0,.5,-8,'SLOW pops')
fx(T(12),'0648',0,.5,-7,'COULD IT KILL pops')
fx(L3,'1798',0,.5,-9,'cut to the tank')
fx(T(22),'0648',0,.5,-8,'gallon counter pops')
for k in range(3): fx(T(22)+.3+k*.35,'1417',0,.2,-10,'counter ticks',fade=.005)
fx(L4,'1798',0,.5,-10,'close on the wall')
fx(T(31),'0648',0,.5,-7,'WALLS TOO THIN pops')
fx(L5,'1798',0,.5,-9,'pressure shot')
fx(L5+.3,'0303',0,1.2,-8,'metal strains',speed=.7)
fx(T(43),'1588',0,.32,-3,'tank cracks')
fx(T(43)+.05,'3113',0,2.2,-7,'tank bursts',speed=.9,fade=.15)
fx(L7,'1796',0,.9,-8,'wave rushes')
fx(T(50),'0648',0,.5,-8,'speed counter pops')
fx(L8,'1798',0,.5,-11,'cold arrives')
fx(T(61),'0648',0,.5,-9,'IT THICKENS pops')
fx(L10,'1798',0,.5,-11,'cut to court')
fx(T(71),'1588',0,.32,-8,'gavel')
fx(T(72),'0648',0,.5,-9,'OWNERS LIABLE pops')
fx(L11,'1798',0,.5,-9,'back to the spoon')
fx(L12,'0648',0,.5,-7,'COMMENT pops')
bed('0904',40,0,L9,-8,'winter air')
bed('0904',60,L10,30.9,-10,'quiet room air')
# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt):\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30]:', dens, 'voice LUFS pre', round(lv, 1))
