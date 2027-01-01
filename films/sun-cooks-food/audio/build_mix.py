"""Sun Cooks Food mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/sun-cooks-food/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; END = 37.0; N = int(END * SR)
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

# ---- beds (26-30 dB under the voice after stem balancing)
bed('0935', 4, 0, 9.4, -4, 'courtyard birds')
bed('0097', 20, 33.0, 37.0, -4, 'courtyard countryside (finale)')
bed('0904', 30, 9.4, 13.9, -2, 'wind at the sunny table')
bed('0904', 80, 24.2, 29.0, -2, 'hill wind (Mount Abu)')
bed('2728', 60, 28.8, 33.1, -3, 'crowd in the meal queue')
bed('0137', 5, 28.9, 33.0, -8, 'queue footsteps')
bed('0491', 0, 26.2, 28.9, -6, 'big pots bubbling (kitchen)')
bed('2857', 10, 22.4, 24.3, -8, 'trapped heat crackle')
# ---- hook (0-4.1)
fx(0.05, '1796', 0, 1.0, -4, 'sun ray starts: whoosh')
fx(1.25, '0573', 1.0, 1.2, -9, 'camera swoops down the ray')
fx(T(6), '0648', 0, .6, -3, 'ray hits the pot: pop')
fx(T(6) + .05, '2857', 6, 1.7, -5, 'pot sizzles', fade=.1)
fx(3.35, '0236', 0, 1.5, -6, 'hero cheers', fade=.1)
# ---- 1767 workshop (4.15-9.4)
fx(4.15, '1482', 0, 2.2, -4, 'year board 1767 (gong)', fade=.3)
for k, t in enumerate([4.19, 5.24, 6.28]): fx(t, '1489', .02 + .05 * (k % 2), .22, -4, 'mallet taps the box', fade=.01)
fx(7.5, '1797', 0, .5, -8, 'pane lifted over the box')
fx(8.42, '2358', .15, .5, -5, 'glass pane lands on the box (clank)')
# ---- box in the sun, thermometer (9.4-13.9)
fx(9.4, '1798', 0, .5, -8, 'cut to the sunny table')
bed('0007', 0, 11.0, 13.2, -4, 'thermometer ticks')
fx(11.0, '0337', 0, 2.4, -10, 'mercury rises', fade=.4)
fx(12.75, '1796', 0, .5, -8, 'hero recoils')
fx(13.15, '2531', .1, 1.0, -4, '88: counter bell', fade=.05)
# ---- cooking, oldest (13.9-19.2)
fx(13.75, '1797', 0, .5, -8, 'pane lifts off')
bed('0491', 0, 13.9, 17.2, -4, 'soup bubbling in the box')
fx(14.05, '2359', .1, .4, -7, 'pane set aside (clank)')
fx(14.7, '1430', 3, .6, -6, 'scholar tastes', fade=.02)
fx(15.05, '1405', 0, 1.0, -6, 'satisfied sigh', fade=.1)
fx(15.3, '0236', 0, 1.6, -7, 'hero and scholar cheer', fade=.1)
fx(T(49), '2338', 0, .6, 0, 'OLDEST stamp thud')
fx(T(49) + .2, '2363', 0, 1.8, -7, 'applause for the stamp', fade=.1)
# ---- the secret (19.25-24.3)
fx(19.28, '2338', 0, .5, -3, 'question mark drum hit')
fx(20.43, '2086', 0, 1.8, -7, 'sunlight enters the glass', fade=.3)
for k, (t, i) in enumerate(zip([20.2, 21.8, 23.4], ['1797', '1796', '1798'])): fx(t, i, 0, .5, -9, 'wave of light arrows')
for k, t in enumerate([21.1, 22.6, 23.7]): fx(t, ['2359', '2358', '0303'][k], .1, .35, -9, 'heat arrows bounce off the glass')
# ---- Mount Abu (24.3-33)
fx(24.27, '0573', 0, 1.4, -8, 'travelling over the dish field')
fx(26.55, '1808', 0, .3, -10, 'mirrors focus: flare')
for t in [27.4, 28.1]: fx(t, '2358', .2, .3, -11, 'ladle clank on the big pot')
fx(29.4, '0194', 5, .6, -9, 'plates clink')
for k in range(4): fx(30.6 + k * .3, '1417', 0, .2, -8, 'counter ticks up', fade=.005)
fx(31.75, '2531', .1, 1.0, -4, '50,000: counter bell', fade=.05)
# ---- finale (33-37)
bed('0491', 2, 33.05, 35.4, -9, 'row of small pots bubbling')
fx(33.05, '0572', 1, 1.4, -9, 'camera glides along the pots')
fx(35.4, '2086', 0, 1.8, -8, 'hero cheers: chime', fade=.3)
fx(35.45, '1482', 0, 2.4, -6, 'ending gong', fade=.3)

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank (CC0 / WTFPL / public domain, see films/sun-cooks-food/sfx/LICENSE.txt). Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 27)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,27]:', dens, 'voice LUFS pre', round(lv, 1))
