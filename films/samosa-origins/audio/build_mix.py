"""Samosa Origins mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/samosa-origins/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
TRIM = float(__import__('os').environ.get('TRIM_DB', '0.4')); SR = 48000; END = 1067 / 30; N = int(END * SR)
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

# ---- beds (balanced to ~27 LU under the voice)
bed('0935', 10, 0, 2.95, -4, 'street birds at the stall')
bed('0265', 5, 2.9, 7.9, -3, 'small waves at the harbour and at sea')
bed('2573', 20, 2.9, 7.9, -9, 'harbour gulls')
bed('0904', 40, 7.8, 12.0, -2, 'desert wind')
bed('0137', 8, 7.8, 11.4, -5, 'camel steps in sand')
bed('2857', 15, 11.95, 14.9, -5, 'oil sizzling in the big pan')
bed('0491', 0, 12.4, 14.9, -9, 'syrup and oil bubbling')
bed('0935', 30, 14.8, 18.7, -7, 'quiet courtyard around the cookbook')
bed('2728', 60, 18.6, 24.9, -3, 'tea street market')
bed('2969', 30, 18.6, 24.9, -8, 'queue chatter')
bed('0491', 2, 24.8, 28.7, -8, 'chai pan simmering')
bed('2728', 120, 28.6, 35.6, -6, 'stall street ambience')
# ---- hook (0-3)
fx(0.15, '0572', 0, .6, -9, 'knife raised: whoosh')
fx(0.62, '0128', 0, .5, -4, 'knife swings down')
fx(0.86, '1588', 0, .3, -3, 'cut thud')
fx(1.05, '1796', 0, .7, -8, 'halves swing open')
fx(1.33, '2086', 0, 1.4, -9, 'potato glows: chime', fade=.2)
fx(1.55, '1685', 0, .5, -6, 'question mark pops')
# ---- sea (2.9-7.8)
fx(3.42, '1519', 0, 1.4, -8, 'ship leaves the pier: splash', fade=.1)
fx(3.5, '0573', 0, 1.6, -9, 'ship sails off: whoosh')
fx(5.92, '2338', 0, .8, -4, '400-500 board slams in')
fx(6.4, '1529', 0, 1.0, -9, 'ship docks: splash')
fx(6.75, '1742', 0, .4, -9, 'sack set down')
# ---- caravan (7.8-12)
fx(9.95, '1798', 0, .5, -9, 'first samosa jumps')
for k, t in enumerate([11.05, 11.59]): fx(t, '1742', 0, .4, -7, 'samosa lands on the stall counter', fade=.01)
# ---- jalebi (12-14.9)
fx(12.0, '1796', 0, .6, -9, 'batter squeezed into the pan')
fx(T(40), '2338', 0, .8, -5, 'ZULBIYA board pops in')
for k, t in enumerate([13.9, 14.46]): fx(t, '1531', 0, .8, -9, 'jalebi drops into the syrup', fade=.05)
# ---- cookbook (14.9-18.6)
fx(15.55, '0302', 0, 1.2, -9, 'old book cover creaks open')
fx(16.7, '2797', 0, .9, -6, 'page flips into the full-frame insert')
fx(17.15, '2086', 0, 1.6, -9, 'swirl drawn: chime', fade=.2)
fx(17.75, '1796', 0, .7, -8, 'swirl lifts off the page and turns golden')
# ---- tea street (18.6-24.8)
fx(T(60) + .0, '2338', 0, .8, -4, '1900s board slams in')
for k, t in enumerate([21.2, 22.1, 23.0, 23.9]): fx(t, '0194', 5 + k, .45, -9, 'cup handed over', fade=.01)
for k, t in enumerate([22.7, 24.3]): fx(t, '1405', 0, 1.0, -10, 'sip and sigh', fade=.1)
# ---- chai (24.8-28.6)
fx(T(76), '1529', .1, 1.0, -9, 'milk pours in')
fx(T(78) + .15, '0194', 8, .4, -9, 'sugar cube drops', fade=.01)
fx(27.9, '2086', 0, 1.6, -9, 'chai is ready: chime', fade=.2)
# ---- tray and finale (28.6-35.5)
fx(28.63, '0572', 1, 1.2, -10, 'camera glides along the tray')
fx(30.3, '1796', 0, .6, -9, 'hero grabs the samosa')
fx(30.55, '1430', 3, .7, -7, 'crunchy bite', fade=.02)
fx(30.95, '1405', 0, 1.0, -9, 'happy sigh', fade=.1)
fx(31.65, '2086', 0, 1.6, -9, 'finale chime', fade=.2)
for k, t in enumerate([31.7, 32.7]): fx(t, '0648', 0, .5, -8, 'item pops onto its stand')
fx(33.4, '2363', 0, 2.4, -11, 'applause', fade=.1)
fx(34.0, '1482', 0, 2.0, -11, 'ending gong', fade=.3)

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary,volume=' + str(TRIM) + 'dB', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank (CC0 / WTFPL / public domain, see films/samosa-origins/sfx/LICENSE.txt). Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 25)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,25]:', dens, 'voice LUFS pre', round(lv, 1))
