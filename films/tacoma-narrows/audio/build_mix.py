"""Tacoma Narrows mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/tacoma-narrows/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; END = 67.367; N = int(END * SR)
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

HIT = T(182) - .02 + (2 * 12.8 / 5.8) ** .5 + .1
TB = T(182) - .02
# ---- beds
bed('0265', 20, 0, 13, -4, 'small waves at the bridge')
bed('0904', 30, 0, 31.8, -6, 'sea wind')
bed('0935', 10, 2.0, 31.8, -9, 'gulls and birds on the bluff')
bed('0904', 90, 31.8, 59.7, -2, 'storm wind swells')
bed('0265', 30, 57.0, 67.36, -5, 'waves after the plunge')
bed('0935', 40, 59.7, 67.36, -7, 'birds, sunny again')
bed('0137', 5, 45.0, 47.0, -8, 'professor runs')
# ---- hook and setup
fx(0.05, '1796', 0, .9, -5, 'whoosh: camera pushes toward the twisting deck')
fx(.45, '0302', 0, 1.2, -9, 'deck creaks', speed=.7)
fx(T(7) - .1, '0572', 0, .9, -8, 'glide over the bluff to the Tacoma board')
fx(3.72, '0648', 0, .5, -7, '1940 board pops')
for k, t in enumerate([3.8, 4.05, 4.3]): fx(t, '1417', 0, .2, -11, '1940 digits roll', fade=.005)
fx(4.6, '1798', 0, .5, -8, 'cut to the $6.4M board')
for k in range(4): fx(T(10) + .08 + k * .2, '1417', 0, .2, -10, 'cost counter ticks', fade=.005)
fx(T(10) + 1.0, '2531', .1, 1.0, -7, 'cost bell', fade=.05)
fx(4.9, '0236', 0, 1.5, -12, 'workers cheer', fade=.1)
for k, i in enumerate([11, 13]): fx(T(i), '0194', 0, .3, -10, 'coins fly into the briefcase')
fx(T(15), '0648', 0, .4, -8, 'New York expert strides in')
fx(T(18), '0572', 0, .8, -8, 'truss slides out')
fx(T(20) + .1, '2358', 0, .6, -8, 'truss clank')
fx(T(24) - .1, '0573', 0, .8, -8, 'girder slides in')
fx(T(27) + .02, '2338', 0, .5, -8, '8 FT board thud')
fx(T(28) + .1, '2086', 0, .8, -9, '8 FT ping')
# ---- bounce, workers, Gertie, lemon
fx(T(30) - .05, '1798', 0, .5, -8, 'cut to the bouncing deck')
for t in (11.7, 14.2, 16.0): fx(t, '0302', 0, 1.2, -8, 'deck bounce creak', speed=.75)
for k in range(4): fx(12.82 + k * .34, '1489', 0, .3, -11, 'workers hammer', fade=.01)
fx(T(41) - .05, '1798', 0, .5, -9, 'cut to the Gertie board')
fx(T(44), '0648', 0, .5, -7, 'GALLOPING GERTIE board pops')
for k in range(5): fx(T(42) + k * .3, '1489', 0, .15, -15, 'hooves', speed=.8, fade=.01)
fx(T(47) + .1, '1430', 0, .6, -8, 'lemon bite')
fx(T(52), '1405', 0, 1.6, -9, 'queasy groan')
# ---- remedies
fx(T(53) - .05, '1798', 0, .5, -8, 'cut under the deck')
fx(T(55) + .2, '2358', 0, .5, -9, 'jack clank')
fx(T(56) + .3, '2359', 0, .5, -9, 'jack clank')
fx(T(58), '2338', 0, .6, -3, 'NO EFFECT stamp')
fx(T(60) - .05, '0573', 0, .7, -9, 'cut to the tie-down cables')
for k, i in enumerate([61, 62, 63]): fx(T(i), '2359', 0, .4, -10, 'cable clank')
fx(T(65) - .03, '0128', 0, .5, -6, 'cable whips')
fx(T(65), '1588', 0, .4, -4, 'cable snaps')
# ---- professor and tunnel
fx(T(66) - .05, '1798', 0, .5, -8, 'cut to the lab')
bed('0137', 30, T(66), T(68) + 1.4, -8, 'steps to the lab')
fx(T(70), '0648', 0, .4, -8, 'professor hired pop')
fx(T(72) - .05, '0573', 0, 1.0, -10, 'cut inside the tunnel')
fx(T(77), '0572', 0, .8, -10, 'wind hits the solid deck')
for t in (T(82), T(84), T(86)): fx(t, '0302', 0, 1.3, -8, 'model creaks and twists', speed=.65)
fx(T(83) + .05, '1405', 0, 1.0, -8, 'professor gasps')
fx(T(89) - .05, '1798', 0, .5, -9, 'cut to the contract desk')
for t in (29.9, 30.8, 31.6): fx(t, '1489', 0, .2, -17, 'pen taps', fade=.01)
# ---- the day
fx(T(98) - .05, '2797', 0, 1.6, -7, 'calendar page')
fx(T(98) + .3, '3115', 0, 3.0, -14, 'distant thunder', fade=.4)
for k in range(7): fx(T(101) + .2 + k * .14, '1417', 0, .2, -10, 'wind gauge ticks', fade=.005)
fx(T(102) + .9, '2531', .1, 1.0, -8, '42 mph bell', fade=.05)
fx(T(106), '1417', 0, .2, -8, 'clock 10:03', fade=.005)
fx(T(108), '0302', 0, 1.3, -7, 'deck starts to creak', speed=.8)
fx(T(113), '1417', 0, .2, -8, 'clock 10:07', fade=.005)
for t in (T(115) + .1, T(117) + .1, T(119) + .1): fx(t, '0302', 0, 1.3, -7, 'deck groans', speed=.6)
fx(T(120), '2531', .1, 1.0, -7, '45 degrees ping', fade=.05)
fx(T(121) + .05, '0236', 0, 1.2, -13, 'people safe cheer', fade=.1)
fx(T(124) - .1, '1798', 0, .5, -9, 'cut to Tubby')
fx(T(141) + .35, '0655', 0, .8, -9, 'car door')
fx(T(145), '1588', 0, .3, -5, 'Tubby snaps')
fx(T(145) + .05, '1430', 0, .4, -9, 'chomp')
fx(T(145) + .2, '1405', 0, 1.0, -8, 'professor yelps', speed=1.25)
for t in (42.9, 43.7, 44.5): fx(t, '0302', 0, 1.3, -9, 'deck sways under the car', speed=.7)
fx(T(126), '0648', 0, .4, -9, 'TUBBY tag pops')
fx(T(138), '0137', 0, .6, -12, 'professor runs on', speed=1.0)
# ---- explanation
fx(T(147) - .05, '1796', 0, .6, -8, 'cut to the diagram: wing')
fx(T(154), '1417', 0, .2, -9, 'twist tick', fade=.005)
fx(T(162), '0573', 0, 1.0, -9, 'wind pushes harder: whoosh')
fx(T(171), '0572', 0, 1.0, -9, 'loop spins: whoosh')
fx(T(174), '2338', 0, .5, -6, 'no brakes thud')
# ---- collapse
fx(T(176), '1417', 0, .2, -8, 'clock 11:02', fade=.005)
fx(T(179), '2086', 0, .8, -9, '600 FT ping')
fx(TB, '2338', 0, .8, -2, 'deck breaks free')
fx(TB, '3115', 0, 4.0, -9, 'rumble as the section falls', fade=.4)
for k in range(8): fx(T(185) + k * .13, '1417', 0, .2, -11, '195 FT counter ticks', fade=.005)
fx(HIT, '1519', 0, 3.0, -2, 'splash', speed=.8)
fx(HIT + .12, '1529', 0, 2.6, -5, 'splash 2', speed=.85)
fx(HIT, '3113', 0, 3.0, -9, 'deep boom', speed=.75, fade=.2)
# ---- today
fx(T(190) - .05, '1798', 0, .5, -8, 'cut to sunshine')
for k in range(3): fx(T(191) + k * .22, '0194', 0, .3, -10, 'money bags')
fx(T(195), '0572', 0, .8, -10, 'cut to the tunnel')
fx(T(199), '0573', 0, 1.0, -10, 'fan spins up')
fx(T(203), '0648', 0, .5, -6, 'pretzel pops')
fx(T(203) + .35, '2086', 0, 1.0, -8, 'pretzel chime')
fx(T(207) - .05, '1798', 0, .5, -9, 'pull back to the signs')
fx(T(208), '2086', 0, 1.0, -7, 'sign 1 chime')
fx(T(210), '2086', 0, 1.0, -7, 'sign 2 chime')
fx(T(211) - .1, '2363', 0, 2.2, -10, 'applause', fade=.1)
fx(66.1, '1482', 0, 1.2, -9, 'ending gong', fade=.3)

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt). Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30, 40, 50, 60)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30,40,50,60]:', dens, 'voice LUFS pre', round(lv, 1))
