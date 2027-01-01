"""Comet windows mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/comet-windows/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 34.27; N = int(END * SR)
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



TB1, TB2, TSNAP, TBURST = 5.75, 9.42, 26.77, T(61)
TSPL = 14.5
# ---- hook: sharp corner, jet over the sea
fx(0.0, '1796', 0, .9, -5, 'whoosh: hard push at the sharp corner')
for t in (.5,): fx(t, '1417', 0, .2, -10, 'stress ticks at the glowing corner', fade=.005)
fx(1.2, '1798', 0, .5, -9, 'cut to the jet in the sky')
fx(1.25, '2478', 2.0, 2.6, -10, 'jet passes overhead', fade=.3)
fx(T(9), '0648', 0, .5, -7, 'FIRST JET AIRLINER tag pops')
fx(4.0, '1798', 0, .5, -9, 'cut to the calendar')
fx(T(13), '0648', 0, .5, -7, 'JAN 1954 board pops')
# ---- first break-up
fx(TB1, '3113', 0, 2.4, -8, 'break-up boom', speed=.9, fade=.15)
fx(TB1 + .02, '1588', 0, .32, -5, 'airframe cracks')
fx(T(19), '0648', 0, .5, -8, '35 board pops')
for t in (7.15, 7.4): fx(t, '1417', 0, .2, -11, 'counter ticks to 35', fade=.005)
fx(7.5, '1519', 0, 1.2, -10, 'piece splashes into the sea (far)')
fx(8.32, '2797', 0, .8, -9, 'calendar page flips')
fx(8.55, '0648', 0, .5, -7, 'APR 1954 pops')
# ---- second jet
fx(TB2, '3113', 0, 1.6, -9, 'second break-up boom', speed=1.0, fade=.1)
fx(9.97, '0648', 0, .5, -8, '21 board pops')
for t in (10.1,): fx(t, '1417', 0, .2, -11, 'counter ticks to 21', fade=.005)
# ---- grounded
for k in (0, 2): fx(T(33) + .14 * k, '0648', 0, .4, -8, f'GROUNDED tags pop {k}')
fx(10.7, '1796', 0, .9, -7, 'dive over the apron')
fx(T(35), '0648', 0, .5, -7, 'big question mark pops')
for t in (12.45,): fx(t, '1489', 0, .4, -14, 'head scratch', fade=.01)
# ---- tank test
fx(13.05, '1796', 0, .9, -7, 'cut: lab wide')
fx(13.85, '0302', 0, 1.2, -11, 'crane cable groans as the section lowers', speed=.6)
fx(TSPL, '1519', 0, 1.3, -6, 'section splashes into the tank')
#fx(T(46), '0648', 0, .5, -7, 'WATER TANK label pops')
ph = lambda n: next(x / 100 for x in range(0, 600) if 1.3 * (x / 100) + .55 * (x / 100) ** 2 >= n)
for n in range(2, 8, 2):
    t = T(49) - .05 + ph(n)
    if t < TBURST - .1:
        fx(t, '2358', 0, .4, -13, f'pump stroke {n}')
for k in range(1): fx(16.6 + k * 1.2, '1417', 0, .2, -12 + (1 if k > 3 else 0), 'FLIGHTS counter ticks', fade=.005)
fx(18.65, '2531', .1, 1.0, -7, 'counter reaches 3,060: bell', fade=.05)
# ---- it splits open
fx(19.05, '1796', 0, .8, -8, 'cut: wide, section about to burst')
fx(TBURST, '1588', 0, .32, -4, 'hatch cracks')
fx(TBURST + .05, '3113', 0, 2.2, -7, 'burst boom', speed=.9, fade=.15)
fx(TBURST + .1, '1519', 0, 1.3, -5, 'water bursts out')
# ---- the crack at the corner
fx(20.4, '0302', 0, 1.2, -10, 'metal creaks as the crack starts', speed=.5)
fx(T(68), '0648', 0, .5, -7, 'WINDOW CORNER label pops')
# ---- the twist
fx(22.45, '1798', 0, .5, -9, 'cut: pivot, dusk')
fx(22.7, '0303', 0, 1.2, -9, 'stress builds at the corners', speed=.8)
bed('3115', 5, 22.45, 27.3, -7, 'ominous low rumble at the twist')
# ---- paperclip
fx(24.0, '1798', 0, .5, -9, 'cut: host with the paperclip')
for k in range(10):
    t = 24.1 + .81 * (k + 1)
    if t < TSNAP - .1:
        fx(t, '0302', 0, .22, -12, f'wire bends back and forth {k+1}', speed=1.4, fade=.01)
        fx(t + .02, '1417', 0, .2, -12, 'BENDS counter ticks', fade=.005)
fx(TSNAP, '1588', 0, .32, -2, 'paperclip snaps')
fx(TSNAP + .02, '3113', 0, 1.8, -9, 'snap thump', speed=1.2, fade=.1)
# ---- rounded windows
fx(T(93), '2086', 0, 1.0, -8, 'window rounds off: chime')
fx(28.85, '2086', 0, 1.0, -9, 'glow turns green: chime', speed=1.19)
fx(29.0, '1796', 0, .8, -8, 'cut: later jet')
fx(29.05, '2478', 2.5, 2.4, -11, 'later jet flies past', fade=.3)
# ---- call to action
fx(29.75, '1798', 0, .5, -9, 'cut: host close-up')
fx(T(97), '2086', 0, 1.0, -7, 'sign 1 chime')
fx(T(99), '2086', 0, 1.0, -7, 'sign 2 chime', speed=1.19)
fx(31.45, '1796', 0, 1.0, -8, 'pull back to the signs')
fx(T(106), '2086', 0, 1.0, -7, 'One: sign 1 chime again')
fx(T(108), '2086', 0, 1.0, -7, 'Two: sign 2 chime again', speed=1.19)
fx(T(112) + .1, '2363', 0, 1.4, -11, 'applause', fade=.1)
# ---- beds
bed('0265', 20, 1.0, 10.7, -6, 'small waves at the pontoon')
bed('0904', 30, 0, 10.7, -6, 'sea wind')
bed('0904', 40, 10.7, 34.27, -7, 'apron wind')
bed('0935', 10, 27.3, 34.27, -9, 'birds after the pivot')

# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt) and Freesound CC0 recording fs-705390 Air Brake Applied (chungus43A, CC0 1.0; copied to audio/sfx-extra/, licence checked 2026-11-19/20 in films/gta6-cops/audio/sfx-pro/LICENSES.md); 2478 is BigSoundBank Passage of Small Propeller Plane (CC0), used for the flybys because no jet recording is in the local library. Recordings used:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30]:', dens, 'voice LUFS pre', round(lv, 1))
