"""Iron Pillar mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/iron-pillar/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; END = 29.85; N = int(END * SR)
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
bed('0097', 20, 0, 13.1, -5, 'courtyard countryside')
bed('0904', 30, 0, 2.9, -3, 'weather wind (hook)')
bed('2857', 10, 14.9, 16.5, -9, 'chemistry crackle')
bed('0097', 20, 23.8, 29.85, -5, 'courtyard countryside (finale)')
# ---- hook
fx(0.05, '1796', 0, .9, -6, 'whoosh up the pillar')
for k, t in enumerate([.5, 1.0, 1.5, 2.0, 2.5]): fx(t, '1417', 0, .2, -9, 'year counter ticks', fade=.005)
fx(T(9), '1798', 0, .5, -8, 'cut to the courtyard')
fx(T(17), '2358', .2, .4, -8, '7 m board clank')
fx(T(21), '2338', 0, .5, -4, '6 ton board thud')
fx(T(24), '1482', 0, 1.8, -7, 'Gupta era gong', fade=.3)
fx(T(35), '1798', 0, .5, -9, 'cut to tourists')
# ---- the twist
fx(T(44), '2338', 0, .5, -2, 'RUST! stamp thud')
fx(T(44) + .02, '2857', 6, 1.5, -6, 'rust sizzle', fade=.1)
fx(T(44) + .2, '1405', 0, 1.0, -7, 'gasp', fade=.1)
fx(T(51), '1797', 0, .6, -7, 'cut to the cross-section')
fx(T(58), '1808', 0, .4, -8, 'shield flare')
fx(T(58) + .05, '2531', .1, 1.0, -5, 'shield layer bell', fade=.05)
for k, t in enumerate([T(67) + .2, T(67) + .8, T(67) + 1.4, T(67) + 2.0]): fx(t, '1417', 0, .2, -9, 'years counter ticks', fade=.005)
fx(T(77), '2338', 0, .4, -6, '1/20 mm thud')
fx(T(81), '0236', 0, 1.6, -5, 'cheer: shield armour', fade=.1)
fx(T(81) + .05, '2363', 0, 1.8, -7, 'applause', fade=.1)
fx(T(81) + .1, '1482', 0, 2.0, -7, 'gold gong', fade=.3)
fx(T(90), '1798', 0, .5, -9, 'cut to the question')
fx(28.9, '1482', 0, 1.6, -8, 'ending gong', fade=.3)

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank (CC0 / WTFPL / public domain, see films/iron-pillar/sfx/LICENSE.txt). Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 27)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,27]:', dens, 'voice LUFS pre', round(lv, 1))
