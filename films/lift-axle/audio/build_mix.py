"""Lift axle mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/lift-axle/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 41.6; N = int(END * SR)
W = json.loads((A / 'words.json').read_text()); T = lambda i: W[i]['start']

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


# ---- hook and label
fx(0.0, 'fs-339700', 0, 1.75, -10, 'truck passes (engine drive-by)', speed=.8)
fx(0.05, '1796', 0, .9, -5, 'whoosh: camera pushes at the lifted wheels')
fx(2.2, 'fs-705390', 0, 1.2, -8, 'air brake: the truck stops')
fx(2.3, '1798', 0, .5, -9, 'cut to the LIFT AXLE board')
fx(T(10), '0648', 0, .5, -7, 'LIFT AXLE board pops')
fx(4.7, '1798', 0, .5, -9, 'cut to the empty flatbed')
fx(T(21), '0648', 0, .5, -7, 'EMPTY tag pops')
# ---- cab: the switch
fx(5.8, '1798', 0, .5, -9, 'cut to the dashboard')
fx(6.62, '0448', 0, .22, -3, 'switch click', fade=.004)
fx(6.72, '2086', 0, .8, -11, 'AXLE UP lamp ping')
# ---- x-ray: air bags raise the axle
fx(7.25, '1798', 0, .5, -9, 'cut to the x-ray under the trailer')
fx(T(28), 'fs-705390', 0, 1.3, -7, 'air rushes into the bags')
fx(T(29) + .1, '0303', 0, 1.0, -9, 'bags stretch', speed=.8)
fx(T(30) + .05, '2358', 0, .5, -8, 'axle starts to lift')
fx(8.9, '2338', 0, .5, -12, 'axle comes to rest')
# ---- fewer tyres: A/B demo
fx(9.45, '1796', 0, .8, -7, 'cut to two trucks rolling')
fx(T(37), '0648', 0, .4, -8, '6 TYRES tag pops')
fx(T(37) + .12, '0648', 0, .4, -8, '4 TYRES tag pops')
fx(T(40), '0648', 0, .5, -7, 'LESS DRAG pops')
fx(T(42), '0648', 0, .5, -7, 'LESS WEAR pops')
for t in (11.95, 12.15, 12.35): fx(t, '1417', 0, .2, -10, 'tread bars shrink', fade=.005)
fx(T(45), '0648', 0, .5, -7, 'LESS FUEL pops')
for t in (12.75, 13.0, 13.25): fx(t, '1417', 0, .2, -10, 'fuel needle climbs', fade=.005)
# ---- why not forever
fx(T(49), '0648', 0, .5, -6, 'question mark pops')
for t in (14.25,): fx(t, '1489', 0, .3, -13, 'host wags a finger', fade=.01)
# ---- the load
fx(15.2, '1796', 0, .9, -7, 'cut to the gantry: crates lowered')
for t in (15.95, 16.1, 16.25): fx(t, '2338', 0, .5, -6, 'crate lands on the deck')
fx(17.12, '0648', 0, .5, -8, 'AXLE LIMIT sign pops')
fx(18.5, '1798', 0, .5, -9, 'cut to the counter')
for t in (19.7,): fx(t, '1417', 0, .2, -10, 'weight counter ticks', fade=.005)
fx(20.72, '2531', .1, 1.0, -7, '20,000 LB bell', fade=.05)
fx(21.95, '1796', 0, .9, -7, 'crane lowers the second layer')
fx(22.6, '2338', 0, .5, -6, 'second layer lands')
fx(22.85, '1798', 0, .5, -9, 'cut to the road slab')
# ---- twist
fx(23.45, '0302', 0, 1.3, -8, 'slab groans under the wheel', speed=.6)
fx(24.05, '1588', 0, .32, -5, 'asphalt cracks')
fx(24.5, '1588', 0, .32, -5, 'asphalt cracks wider')
for t in (24.4, 24.95): fx(t, '1417', 0, .2, -9, 'x counter climbs', fade=.005)
fx(25.1, '2338', 0, .8, -2, 'slab breaks apart')
fx(25.1, '3113', 0, 3.0, -9, 'deep boom', speed=.8, fade=.2)
# ---- share the weight
fx(26.0, '1798', 0, .5, -9, 'cut: sky clears')
fx(27.45, 'fs-705390', 0, 1.3, -7, 'air hisses out of the bags')
fx(T(96), '2359', 0, .5, -8, 'axle clunks down')
fx(28.35, '2338', 0, .5, -8, 'tyres touch the road')
fx(28.5, '2086', 0, 1.0, -9, 'bar turns green')
fx(28.8, '2086', 0, 1.0, -8, 'bars turn green', speed=1.2)
# ---- the cheater
fx(29.1, '1798', 0, .5, -9, 'cut to the sly driver')
fx(30.6, '0448', 0, .22, -3, 'cheater flips the switch', fade=.004)
fx(30.7, '1796', 0, .8, -8, 'cut to the loaded truck')
fx(30.95, 'fs-705390', 0, 1.3, -8, 'bags inflate again')
fx(31.25, '2358', 0, .5, -8, 'loaded axle lifts')
for t in (31.65, 32.05): fx(t, '2531', 0, .6, -5, 'overweight alarm', fade=.02)
fx(33.0, '0302', 0, 1.3, -6, 'axle groans', speed=.6)
fx(33.45, '0302', 0, 1.3, -6, 'axle bends', speed=.5)
fx(33.75, '1588', 0, .32, -4, 'axle bends, snap')
fx(T(116), '2338', 0, .8, -2, 'FINED stamp slams')
fx(T(116), '3113', 0, 2.5, -10, 'stamp boom', speed=1.0, fade=.2)
# ---- up = empty, down = loaded
fx(34.85, '1798', 0, .5, -9, 'cut to the two trucks')
fx(T(119), '0648', 0, .5, -7, 'UP = EMPTY pops')
fx(T(123), '0648', 0, .5, -7, 'DOWN = LOADED pops')
fx(T(123) + .05, '2358', 0, .5, -9, 'wheel down clank')
# ---- ending
fx(37.6, '1796', 0, 1.0, -8, 'pull back to the signs')
fx(T(127), '2086', 0, 1.0, -7, 'sign 1 chime')
fx(T(129), '2086', 0, 1.0, -7, 'sign 2 chime', speed=1.19)
fx(T(141) + .05, '2363', 0, 1.4, -11, 'applause', fade=.1)
# ---- beds
bed('0904', 30, 0, 41.6, -4, 'highway wind')
bed('0935', 10, 2.0, 22.8, -9, 'birds by the road')
bed('fs-113205', 5, 9.45, 13.5, -3, 'truck engines idle under the A/B demo')
bed('3115', 5, 23.0, 26.0, -8, 'ominous low rumble at the twist')
bed('0935', 40, 26.2, 41.6, -8, 'birds after the twist')

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt) and Freesound CC0 recordings (fs-*, copied to audio/sfx-extra/; licence pages checked 2026-11-19/20 in films/gta6-cops/audio/sfx-pro/LICENSES.md and films/singapore-gum/audio/LICENSES.md: fs-339700 Car About to Pass by Aggressive (FFKoenigsegg20012017), fs-152660 Car Acceleration Drive By (alexftw123), fs-113205 Lotus Elise start rev idle (victormalloy), fs-705390 Air Brake Applied (chungus43A), all CC0 1.0). Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30, 40)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30,40]:', dens, 'voice LUFS pre', round(lv, 1))
