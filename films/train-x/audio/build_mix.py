"""Train X mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/train-x/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 37.4; N = int(END * SR)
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



S = dict(SAFE=T(10), CHAIN=T(14), BRK=T(22), APART=T(26), ROLL=T(31), STAFF=T(39), LOOK=T(47), XS=T(51), NOTH=T(59), NIGHT=T(62), LAMP=T(67), LV=T(74), LVN=T(81), THIRD=T(83), PASS=T(87), NEXT=T(94), SPLIT=T(104), NOTDEC=T(108), SAYING=T(114), WHOLE=T(119), SAVE=T(122), WATCH=T(128))
# 0648 board pop, 1798 cut click, 1796 whoosh, 2086 chime, 1417 tick, 2358/2359 clank, 1588 snap, 0952 welds, 2531 alarm bell, 0277 train horn, 0900 train passing slowly, 0120 train passage, 3115 low rumble
fx(.12, '0648', 0, .5, -8, 'WHY THE X? board pops')
fx(.2, '0277', 0, 1.6, -11, 'train horn at the platform')
fx(.6, '0900', 2.0, 2.1, -13, 'train pulls away', fade=.2)
fx(S['SAFE'] + .05, '0648', 0, .5, -8, 'SAFETY CHECK board pops')
for k, tt in enumerate((3.99, 5.44)): fx(tt, '2359', 0, .45, -13, 'link lights up (chain pulse)', fade=.03)
fx(S['BRK'], '1798', 0, .5, -9, 'cut: close on the link')
fx(S['BRK'] + .62, '1588', 0, .32, -6, 'the link snaps')
fx(S['BRK'] + .62, '0952', 0, 1.0, -10, 'sparks fly from the snap', speed=.9)
fx(S['APART'] + .55, '2358', 0, 1.2, -9, 'coupling clanks free; front half pulls away')
fx(S['APART'] + .9, '0900', 4.0, 3.0, -12, 'front half rolls away', fade=.25)
fx(S['STAFF'], '1798', 0, .5, -9, 'cut: staff watch the train')
fx(S['STAFF'] + .05, '0120', 3.0, 3.6, -10, 'whole train passes the station master')
fx(S['XS'], '1798', 0, .5, -9, 'cut: rear of the last coach')
fx(S['XS'] + .1, '2086', 0, 1.4, -10, 'the X lights up')
fx(T(57) + .02, '0648', 0, .5, -8, 'LAST COACH board pops')
fx(S['NOTH'] + .02, '0648', 0, .5, -8, 'NOTHING MISSING board pops')
fx(S['NIGHT'], '1796', 0, .8, -10, 'cut: night, the train pulls away')
fx(S['NIGHT'] + .2, '0277', 0, 1.6, -14, 'distant night horn')
fx(T(65) + .02, '0648', 0, .5, -8, 'RED LAMP board pops')
for k, tt in enumerate((18.15, 19.30)): fx(tt, '1417', 0, .2, -14, 'red lamp blinks', fade=.005)
fx(S['LV'], '1798', 0, .5, -9, 'cut: the small LV board')
fx(S['LVN'] + .02, '0648', 0, .5, -8, 'LAST VEHICLE board pops')
for k in (0,): fx(S['THIRD'] + .1 + k * .3, '0648', 0, .5, -10, f'sign number {k+1} pops')
fx(S['PASS'], '1798', 0, .5, -9, 'cut: a train passes without a sign')
fx(S['PASS'] + .25, '2531', 0, 1.6, -11, 'station alarm bell')
fx(T(91) + .02, '0648', 0, .5, -8, 'NO SIGN! board pops')
fx(S['NEXT'] + .15, '0277', 0, 1.6, -9, 'train horn as it brakes')
fx(T(100) + .02, '0648', 0, .5, -8, 'STOP board pops')
fx(T(103) + .02, '0648', 0, .5, -8, 'CHECK board pops')
fx(S['SPLIT'] - .15, '2358', 0, 1.2, -9, 'train stops, couplings clank')
fx(S['SPLIT'] + .12, '0648', 0, .5, -8, 'MAY HAVE SPLIT? board pops')
fx(S['NOTDEC'] + .1, '2086', 0, 1.4, -10, 'the X lights up again')
fx(T(112) + .02, '0648', 0, .5, -8, 'NOT DECORATION board pops')
fx(S['SAYING'], '1798', 0, .5, -9, 'cut: the whole train rolls on')
fx(S['SAYING'] + .3, '0900', 7.0, 2.2, -13, 'whole train rolls away', fade=.2)
fx(S['WHOLE'] + .02, '0648', 0, .5, -8, 'I AM WHOLE board pops')
fx(S['WHOLE'] + .1, '2086', 0, 1.4, -10, 'I am whole chime')
fx(S['SAVE'], '1798', 0, .5, -9, 'cut: station master beams')
fx(S['SAVE'] + .1, '0120', 7.0, 3.4, -11, 'last train passes behind the station master')
fx(S['SAVE'] + .3, '0648', 0, .5, -7, 'SAVE board pops')
fx(S['SAVE'] + .35, '2086', 0, 1.2, -11, 'save chime')
fx(S['WATCH'], '1796', 0, .8, -10, 'cut: rear view, the X glows')
fx(S['WATCH'] + .2, '0277', 0, 1.7, -10, 'train horn as the last coach pulls away')
bed('0935', 10, 0, S['NIGHT'], -7, 'birds at the station')
bed('0904', 60, S['NIGHT'], S['PASS'] - .1, -9, 'night air')
bed('0935', 40, S['PASS'], END, -9, 'birds after the alarm')
bed('3115', 3, S['SPLIT'], S['NOTDEC'], -11, 'ominous low rumble: it may have split')
# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (CC0 / WTFPL / public domain, see assets/sfx/LICENSE.txt; 0120 high-speed train passage, 0277 train horn, 0900 train passing slowly and 0952 short welds were logged there for chenab-bridge on 2026-11-18, page checked then, not re-checked now). Names for the other ids come from the logs of earlier films (0648 board pop, 1796 whoosh, 1798 cut click, 1588 snap, 2086 chime, 1417 tick, 2358/2359 clank/clunk, 2531 alarm bell, 3113 boom, 3115 low rumble, 0904 wind, 0935 birds, 0302 groan, 2338 thud). Nobody has listened to the final mix yet:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30]:', dens, 'voice LUFS pre', round(lv, 1))
