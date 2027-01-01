"""Kapil 175 mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/kapil-175/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; END = 31.5; N = int(END * SR)
W = json.loads((A / 'words.json').read_text()); T = lambda i: W[i]['start']

def clip(i, start=0., dur=None, speed=1., fade=.015, peak=.9):
    f = []
    if speed != 1: f.append(f'asetrate={int(SR*speed)},aresample={SR}')
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(LIB / f'{i}.mp3')] + (['-t', str(dur * speed)] if dur else []) + ['-ac', '1', '-ar', str(SR)] + (['-af', ','.join(f)] if f else []) + ['-f', 'f32le', '-']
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

# ---- beds
bed('0935', 4, 0, 5.3, -4, 'ground birds')
bed('0137', 5, 5.25, 7.8, -8, 'footsteps on grass (Kapil walks in)')
bed('2728', 60, 10.5, 21.5, -3, 'ground crowd')
bed('2857', 10, 21.6, 23.3, -8, 'TV static crackle')
bed('0097', 20, 25.0, 31.5, -4, 'ground countryside (finale)')
# ---- hook: wicket falls
fx(0.08, '1796', 0, .9, -6, 'whoosh: ball at the stumps')
fx(.28, '2358', .2, .5, -3, 'stumps clatter')
fx(.3, '2338', 0, .5, -4, 'stumps thud')
fx(T(4), '1405', 0, 1.0, -8, 'groan: five down', fade=.1)
fx(2.0, '1482', 0, 1.6, -6, 'World Cup 1983 gong', fade=.3)
# ---- Zimbabwe celebrate
fx(3.95, '0236', 0, 1.4, -6, 'Zimbabwe fielders cheer', fade=.1)
# ---- Kapil walks in, lunch
fx(T(11), '1798', 0, .5, -9, 'cut to Kapil walking in')
fx(7.9, '1405', 0, 1.0, -6, 'worried sigh in the pavilion', fade=.1)
fx(8.6, '2359', .1, .4, -9, 'teammates shuffle away')
# ---- the attack
HITT = T(32) - .55
fx(HITT, '1489', .02, .25, -2, 'bat hits ball', fade=.01)
fx(HITT, '2338', 0, .4, -4, 'bat crack thump')
fx(HITT + .1, '1797', 0, 1.2, -6, 'ball flies')
fx(HITT + 1.5, '0236', 0, 1.6, -4, 'crowd cheers the six', fade=.1)
fx(HITT + 1.55, '2363', 0, 1.8, -6, 'applause', fade=.1)
# ---- partnership
fx(T(38), '2358', .2, .3, -9, 'gloves tap')
for k, t in enumerate([T(43) + .1, T(43) + .5, T(43) + .9]): fx(t, '1417', 0, .2, -8, 'counter ticks', fade=.005)
# ---- 175 not out
fx(T(53), '2531', .1, 1.0, -4, '175: counter bell', fade=.05)
fx(T(53) + .2, '2363', 0, 2.0, -6, 'applause for 175', fade=.1)
# ---- no camera filmed it
fx(T(64), '2338', 0, .5, -3, 'drum hit: no camera')
fx(T(69) - .25, '0573', 0, 1.0, -8, 'cut to the other ground')
# ---- win
fx(T(75), '0236', 0, 1.6, -4, 'India cheers', fade=.1)
fx(T(75) + .1, '1482', 0, 2.2, -6, 'win gong', fade=.3)
fx(T(80), '0648', 0, .5, -6, 'confetti pop')
fx(T(83) + .2, '0648', .1, .5, -7, 'confetti pop 2')
fx(T(85), '1808', 0, .3, -10, 'trophy shine')
fx(30.9, '1482', 0, 2.0, -7, 'ending gong', fade=.3)

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank (CC0 / WTFPL / public domain, see films/kapil-175/sfx/LICENSE.txt). Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 27)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,27]:', dens, 'voice LUFS pre', round(lv, 1))
