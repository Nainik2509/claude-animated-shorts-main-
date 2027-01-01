"""Window-hole mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/window-hole/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 31.2; N = int(END * SR)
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



L2, L3, L4, NO_, L5, L6, L7, L8, L9, L10, L11, L12 = [T(i) for i in (9, 20, 28, 34, 35, 45, 52, 61, 68, 82, 89, 98)]
fx(0.0, '1796', 0, .9, -6, 'push in on the hole')
fx(T(7), '0648', 0, .5, -7, 'ON PURPOSE board pops')
fx(L2, '1798', 0, .5, -9, 'cut to the pane demo')
fx(L2 + .2, '1796', 0, .9, -10, 'panes pull apart')
for k in range(3): fx(T(14) + .18 * k, '0648', 0, .4, -9, f'pane name {k + 1} pops')
fx(L3, '1798', 0, .5, -10, 'push to the middle pane')
fx(T(22), '2086', 0, 1.0, -10, 'the hole: chime')
fx(L4, '1798', 0, .5, -9, 'cut to the worried passenger')
fx(L4 + .25, '0648', 0, .5, -7, 'LEAK? board pops')
fx(NO_, '0648', 0, .5, -4, 'NO board slams in')
fx(L5, '1798', 0, .5, -9, 'cut to the side view')
for k in range(3): fx(L5 + .15 + k * .28, '1417', 0, .2, -10, 'cabin arrows arrive', fade=.005)
fx(L6, '1798', 0, .5, -11, 'swing to the outside air')
fx(L6 + .5, '0648', 0, .5, -9, 'PUSH gauge pops')
fx(L7, '1796', 0, .9, -10, 'push flows through the hole')
fx(L8, '0303', 0, 1.2, -9, 'outer pane takes the load', speed=.8)
fx(T(65), '0648', 0, .5, -7, 'TAKES THE LOAD pops')
fx(L9, '1798', 0, .5, -9, 'cut: what if a pane fails')
fx(T(73), '1588', 0, .32, -9, 'ghost crack')
fx(T(79), '2086', 0, 1.0, -8, 'FARTHEST FROM YOU chime')
fx(L10, '1798', 0, .5, -9, 'back at the window')
fx(T(90), '1796', 0, 1.0, -10, 'fog drawn into the hole')
fx(T(95), '2086', 0, 1.0, -9, 'NO FOG chime', speed=1.19)
fx(L12, '1798', 0, .5, -9, 'cut to the passenger')
fx(T(108), '1796', 0, 1.0, -9, 'pull back reveal')
bed('0904', 40, 0, 31.2, -6, 'air outside the cabin')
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
