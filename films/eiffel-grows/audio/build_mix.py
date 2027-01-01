"""Eiffel Tower mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/eiffel-grows/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 34.8; N = int(END * SR)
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


# ---- hook: thermometer, tower, ruler
fx(0.0, '1796', 0, .9, -5, 'whoosh: camera pushes up the leg')
for t in (.6, 1.5): fx(t, '1417', 0, .2, -11, 'thermometer mercury ticks up', fade=.005)
fx(3.1, '0303', 0, 1.0, -9, 'the tower grows', speed=.8)
fx(3.85, '1796', 0, .9, -7, 'crane up the tower')
for t in (4.2, 4.5): fx(t, '1417', 0, .2, -10, '330 M counter ticks', fade=.005)
fx(4.78, '2531', .1, .9, -9, '330 M bell', fade=.05)
# ---- puddled iron, cold vs hot
fx(5.15, '0648', 0, .5, -7, 'PUDDLED IRON plaque pops')
fx(6.15, '0648', 0, .5, -7, 'COLD tag pops')
fx(T(23) - .3, '0648', 0, .5, -7, 'HOT tag pops')
fx(T(23), '0952', 0, 1.2, -9, 'hot bar sizzles and sparks')
fx(T(23) + .15, '0303', 0, 1.0, -8, 'hot bar stretches', speed=.8)
# ---- popular vs official
fx(7.90, '1796', 0, .8, -7, 'cut to the sign stage')
fx(T(25) - .1, '0648', 0, .5, -7, 'POPULAR sign pops')
for t in (9.25, 9.5): fx(t, '1417', 0, .2, -10, '15 CM ruler grows', fade=.005)
fx(T(35) - .1, '0648', 0, .5, -7, 'OFFICIAL SITE sign pops')
fx(T(38) + .05, '1417', 0, .2, -10, 'tiny ruler ticks', fade=.005)
fx(11.55, '1796', 0, .8, -7, 'wide: host looks between the signs')
fx(12.88, '1796', 0, .9, -7, 'crane up toward the tower')
fx(T(41) + .1, '0648', 0, .5, -6, 'question mark pops')
# ---- the twist: one of four sides
fx(14.40, '1796', 0, .9, -7, 'golden sun cut')
fx(15.40, '1798', 0, .5, -9, 'cut to the plan view')
fx(15.45, '2086', 0, 1.0, -9, 'sun beam lights one side', speed=.9)
fx(T(54) - .05, '0648', 0, .5, -7, '1 OF 4 pops')
fx(T(58), '0952', 0, 1.3, -10, 'the lit leg heats up')
fx(18.1, '0648', 0, .5, -7, 'EXAGGERATED tag pops')
fx(18.25, '0302', 0, 1.3, -8, 'metal stretches', speed=.7)
for t in (18.5,): fx(t, '1417', 0, .2, -10, 'stretch ticks', fade=.005)
fx(19.25, '1796', 0, .9, -7, 'wide: the tower leans away')
fx(19.5, '0302', 0, 1.4, -6, 'tower groans as it leans', speed=.55)
fx(19.3, '0648', 0, .5, -8, 'EXAGGERATED tag pops')
# ---- time-lapse and the circle
fx(20.9, '1796', 0, 1.0, -7, 'time-lapse whoosh')
for i in range(4): fx(21.1 + i * .8, '1417', 0, .2, -11, 'time-lapse clock tick', fade=.005)
fx(22.25, '1798', 0, .5, -9, 'cut to the top: the tip draws the circle')
fx(24.3, '2086', 0, 1.0, -7, 'the ring closes')
# ---- winter and wind
fx(24.73, '1798', 0, .5, -9, 'cut to winter')
fx(24.8, '0648', 0, .5, -8, 'WINTER tag pops')
fx(25.05, '0302', 0, 1.2, -9, 'frost: the tower shrinks', speed=.6)
fx(26.0, '1796', 0, .9, -7, 'cut: the wind arrives')
fx(26.5, '0302', 0, 1.3, -8, 'tower creaks in the wind', speed=.5)
# ---- built to move
fx(27.82, '1798', 0, .5, -9, 'cut to the curved legs')
fx(T(95) - .05, '0648', 0, .5, -7, 'NOT STIFF tag pops')
fx(28.0, '2086', 0, 1.0, -9, 'the blueprint curve glows', speed=1.2)
fx(T(99) - .05, '0648', 0, .5, -7, 'BUILT TO MOVE pops')
fx(29.35, '0302', 0, 1.3, -10, 'graceful sway', speed=.6)
# ---- comment
fx(30.12, '1796', 0, .9, -7, 'wide: signs')
fx(T(103), '2086', 0, 1.0, -6, 'sign 1 chime')
fx(T(105), '2086', 0, 1.0, -6, 'sign 2 chime', speed=1.19)
fx(31.25, '1798', 0, .5, -9, 'cut to the host close-up')
fx(32.95, '1796', 0, 1.2, -8, 'pull back to the reveal')
fx(T(111), '2086', 0, 1.0, -7, 'YES highlight chime')
fx(T(113), '2086', 0, 1.0, -7, 'NEVER highlight chime', speed=1.19)
fx(34.1, '2363', 0, 1.0, -11, 'applause', fade=.1)
# ---- beds
bed('0904', 30, 0, 34.8, -5, 'park wind')
bed('0935', 10, 0, 24.7, -9, 'birds in the park')
bed('3115', 5, 14.45, 24.6, -10, 'low rumble under the twist')
bed('0904', 60, 24.73, 27.8, -1, 'winter and strong wind')
bed('0935', 40, 27.9, 34.8, -8, 'birds after the twist')

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt; every id was already licence-checked there). No new licence added. Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30, 40)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30,40]:', dens, 'voice LUFS pre', round(lv, 1))
