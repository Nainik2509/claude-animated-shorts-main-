"""Gimli Glider mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/gimli-glider/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 43.4; N = int(END * SR)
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



S = dict(FLIGHT=T(5), NEW=T(8), BOARD=T(11), GAUGE=T(14), DIP=T(20), METRIC=T(26), SWAP=T(31), TANK=T(39), SIL=T(50), CLIP=T(52), CAPT=T(56), GL1=T(65), GL2=T(72), RUN=T(79), CAR=T(86), HI=T(90), SLIP=T(96), TOUCH=T(104), SAFE=T(108), UNIT=T(110), ASK=T(117), CTA=T(122))
# 0648 board pop, 1798 cut click, 1796 whoosh, 2086 chime, 1417 tick, 3113 boom, 2531 alarm bell, 2478 propeller-plane passage (no jet recording in the library), 2338 thud, 0952 welds (sparks), 1588 snap, 2363 applause, fs-339700 / fs-152660 car passes
fx(0.0, '2478', 3.0, 2.6, -8, 'jet drifts, engines dead', speed=.85)
fx(.12, '2531', 0, .6, -10, 'FUEL EMPTY board blinks')
fx(T(2), '3113', 0, 1.0, -9, 'both engines die')
fx(S['FLIGHT'] + .05, '0648', 0, .5, -8, 'FLIGHT 143 board pops')
fx(S['NEW'], '1796', 0, .8, -11, 'cut: low up at the nose')
fx(S['NEW'] + .08, '0648', 0, .5, -8, 'BRAND-NEW 767 board pops')
fx(S['BOARD'], '1798', 0, .5, -9, 'cut to the seat board')
for k in range(3): fx(S['BOARD'] + .15 + k * .22, '1417', 0, .2, -11, 'passenger counter ticks', fade=.005)
fx(S['GAUGE'] + .45, '2531', 0, .6, -11, 'gauges FAILED alarm')
fx(T(21), '1796', 0, .8, -13, 'dipstick pulled up')
fx(T(23), '0648', 0, .5, -9, 'BY HAND board pops')
fx(S['METRIC'] + .05, '0648', 0, .5, -8, 'METRIC board pops')
fx(S['SWAP'] + .05, '0648', 0, .5, -8, '1.77 plate pops')
fx(T(34), '1796', 0, .6, -10, 'plate flips from LB to KG')
fx(T(38), '3113', 0, 1.0, -9, 'red KG? stamp slams down')
fx(S['TANK'] + .4, '0303', 0, 1.2, -12, 'fuel level rises', speed=.8)
fx(T(45), '0648', 0, .5, -7, '45% board pops')
fx(T(45) + .05, '2086', 0, 1.0, -12, '45% chime')
fx(T(47), '0648', 0, .5, -8, 'LESS THAN HALF pops')
# silence: nothing at all from the cut to 17.83 until the clipboard
fx(S['CLIP'] + .12, '1417', 0, .2, -10, 'ticks appear', fade=.005)
fx(T(53), '3113', 0, 1.0, -11, 'red BOTH ENGINES OUT band slams')
fx(T(55), '2086', 0, 1.0, -12, 'big question mark', speed=.8)
fx(T(63), '0648', 0, .5, -8, 'GLIDER PILOT board pops')
fx(S['GL1'], '1796', 0, .9, -9, 'cut: the long glide')
fx(S['GL1'] + .1, '2478', 6.0, 3.2, -11, 'jet glides over the fields')
for k in range(3): fx(T(70) + .3 + k * .45, '1417', 0, .2, -12, '17 MIN counter ticks', fade=.005)
fx(S['RUN'], '1798', 0, .5, -9, 'cut to the racetrack')
fx(S['RUN'] + .6, 'fs-339700', 0, 1.7, -9, 'first car passes')
fx(T(85), '0648', 0, .5, -8, 'RACE TODAY gantry pops')
fx(T(85) + .1, '2363', 0, 2.2, -15, 'crowd cheers')
fx(S['CAR'], '1796', 0, .8, -10, 'cut: cars rush the lens')
fx(S['CAR'] + .3, 'fs-152660', 1.0, 1.6, -9, 'cars roar past')
fx(S['HI'], '2478', 8.0, 2.2, -8, 'jet passes high and fast')
fx(T(93), '0648', 0, .5, -8, 'TOO HIGH board pops')
fx(T(95), '0648', 0, .5, -8, 'TOO FAST board pops')
fx(T(97), '0648', 0, .5, -8, 'THE SLIP board pops')
fx(T(101), '1796', 0, .9, -10, 'slid it down')
fx(S['TOUCH'], '2338', 0, 1.2, -5, 'touchdown thud')
fx(S['TOUCH'] + .06, '3113', 0, 1.2, -9, 'nose gear collapses')
fx(S['TOUCH'] + .1, '0952', 0, 1.2, -9, 'nose scrapes, sparks', speed=.9)
fx(T(105), '0648', 0, .5, -9, 'NOSE GEAR board pops')
fx(T(107), '1588', 0, .32, -7, 'gear snaps')
fx(S['SAFE'], '2363', 0, 3.2, -9, 'everyone cheers')
fx(S['SAFE'] + .05, '0648', 0, .5, -7, 'ALL 69 SAFE board pops')
fx(S['UNIT'] + .05, '0648', 0, .5, -7, '1 WRONG UNIT board pops')
fx(T(115) + .02, '0648', 0, .5, -7, '69 LIVES board pops')
fx(T(119), '0648', 0, .5, -8, 'KILOS? pops')
fx(T(121), '0648', 0, .5, -8, 'POUNDS? pops')
fx(S['CTA'] + .05, '0648', 0, .5, -8, '1 KG = 2.2 LB board pops')
fx(S['CTA'] + .55, '0648', 0, .5, -7, 'SAVE board pops')
fx(S['CTA'] + .6, '2086', 0, 1.2, -10, 'save chime')
bed('0904', 40, 0, S['SIL'] - .05, -6, 'air at 41,000 ft')
bed('0904', 90, S['GL1'], S['RUN'], -8, 'air over the fields')
bed('0935', 10, S['CAPT'], S['GL1'] - .05, -8, 'birds at the glider field')
bed('3115', 3, S['CLIP'], S['CAPT'], -12, 'ominous low rumble under the checklist')
bed('0935', 30, S['SAFE'] + .6, END, -9, 'birds after the landing')
# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt) and Freesound CC0 recordings copied to audio/sfx-extra (licence pages checked 2026-11-19 in films/gta6-cops/audio/sfx-pro/LICENSES.md): fs-339700 Car About to Pass by Aggressive (FFKoenigsegg20012017, CC0 1.0), fs-152660 Car Acceleration Drive By (alexftw123, CC0 1.0). 2478 is BigSoundBank Passage of Small Propeller Plane, used for the jet because no jet recording is in the local library. Nobody has listened to the final mix yet:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30, 40)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30,40]:', dens, 'voice LUFS pre', round(lv, 1))
