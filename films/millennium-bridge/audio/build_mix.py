"""Millennium Bridge mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/millennium-bridge/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 39.6; N = int(END * SR)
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



import math
FS = .95
Tt = T
L2, T_UP, L3, T_CM, L4, T_WID, T_MANY, L5, L6, T_PUSH, T_LOOP, L7, T_DES, L8, T_CLOSED, L9, T_FIT, T_FLUID, T_MORE, T_TUNED, L10, T_FEB, L11, L11B, T_CROWD, T_NOBODY, L12, T_TELL = [Tt(i) for i in (10, 16, 26, 29, 34, 41, 44, 51, 61, 64, 68, 70, 72, 75, 82, 83, 86, 88, 92, 95, 98, 101, 102, 108, 109, 113, 116, 125)]
# BigSoundBank ids (pages opened 2026-12-08, all "CC0 (public domain): Free and royalty-free"):
# 0648 Champagne cork #2 (board pop), 1796 Whoosh #4, 1798 Whoosh #10 (cut), 1417 Beep of a Cash Register #1 (tick), 2086 Chimes "Dream" #8, 2338 Bass Tom #1 (thud),
# 1588 Gavel 1 blow (CLOSED stamp), 0303 Grinding Metal Gate #1 (metal groan, 2 s), 0302 Creaking Door #1 (2 s), 2358/2359 Metal barrier: Closure #1/#2 (clunks, 5 s each),
# 2363 Applause #1 (8 s), 0236 Shouts and Applauses of Teens #1 (5 s), 3024 Marching in #2 (12 pairs of boots, 11 s), 0165 Man Footsteps on the Wooden Floor (9 s, 13 steps),
# 2969 Outside Talks #2 (about a hundred people chatting outdoors, 2:15), 0904 Wind in the Trees (3:39), 0265 Beach: Small Waves (58 s)
# ---- window 0-10 s
fx(.30, '0303', 0, 1.8, -9, 'the packed deck groans as it sways (hook)')
fx(1.55, '0302', 0, 1.5, -12, 'second groan as the crowd leans the other way')
fx(L2 - .02, '1796', 0, .8, -10, 'cut: to the crowd streaming onto the bridge')
fx(T_UP + .02, '0648', 0, .5, -8, 'UP TO 2,000 board pops')
for k in range(3):
    fx(T_UP + .3 + k * .5, '1417', 0, .2, -15, f'counter ticks up ({k + 1}/3)')
fx(L3 - .02, '1798', 0, .5, -9, 'cut: top-down view of the deck')
fx(L3 + .05, '0648', 0, .5, -8, 'SIDEWAYS board pops')
fx(T_CM + .02, '0648', 0, .5, -8, '7 CM board pops')
fx(T_CM + 1.0, '2086', 0, 1.4, -13, 'the pointer reaches the 7 mark')
# ---- window 10-20 s
fx(L4 - .02, '1798', 0, .5, -9, 'cut: row of worried walkers')
fx(T_WID + .02, '0648', 0, .5, -8, 'STEP WIDER board pops')
fx(T_MANY + .15, '0648', 0, .5, -8, 'SAME STEP board pops')
for k in range(4):
    fx((math.floor((T_MANY + .3) * FS * 2) + 2 * k + 1) / (FS * 2), '2338', 0, .5, -16, f'footlights flash together ({k + 1}/4)')
fx(L5 + .1, '0648', 0, .5, -8, 'PUSH board pops')
for k in range(1):
    fx(math.ceil((L5 + .2) * FS - .5) / FS + (k + .5) / FS + .0, '0303', 0, 1.1, -14, f'orange push arrow swells ({k + 1}/1)')
fx(L6 + .1, '2086', 0, 1.2, -13, 'SWAY lights up')
fx(T_PUSH + .02, '2086', 0, 1.2, -12, 'STEP IN TIME and PUSH light up')
fx(T_LOOP + .02, '2086', 0, 1.8, -10, 'A LOOP: the ring closes')
# ---- window 20-30 s
fx(L7 + .08, '0648', 0, .5, -8, 'NOT IN THE PLAN board pops')
fx(L8 + .05, '0648', 0, .5, -8, '2 DAYS AFTER OPENING board pops')
fx(T_CLOSED + .1, '2359', 0, 1.0, -9, 'barrier leaves swing shut')
fx(T_CLOSED - .03, '1588', 0, .5, -8, 'CLOSED stamp')
fx(L9 + .05, '0648', 0, .5, -8, 'CROWD TEST board pops')
fx(T_FLUID + .02, '0648', 0, .5, -8, 'FLUID DAMPERS 37 board pops')
for k in range(2):
    fx(T_FLUID + .12 + k * .9, '2359' if k % 2 else '2358', 0, .8, -13, f'damper clunks into place ({k + 1}/2)')
fx(T_TUNED - .1, '0648', 0, .5, -8, 'TUNED MASS DAMPERS 50+ board pops')
for k in range(1):
    fx(T_TUNED + .35 + k * .5, '2358', 0, .9, -12, f'orange weight swings into place ({k + 1}/1)')
# ---- window 30-39.6 s
fx(L10 - .02, '1796', 0, .8, -10, 'cut: the straight deck from above')
fx(T_FEB + .02, '0648', 0, .5, -8, 'REOPENED FEB 2002 board pops')
fx(T_FEB + .08, '2363', 0, 3.2, -15, 'the crowd applauds the reopening')
fx(T_FEB + .1, '2086', 0, 1.4, -12, 'REOPENED chime')
fx(L11 + .17, '0648', 0, .5, -8, 'STEEL FINE board pops')
fx(L11B + .05, '0648', 0, .5, -8, 'PARTS board pops')
fx(T_CROWD + .02, '1417', 0, .2, -12, 'CROWD row appears with a question mark')
fx(T_NOBODY + .02, '2338', 0, .8, -9, 'NOT COUNTED stamp')
fx(L12 + .08, '0648', 0, .5, -8, 'FELT A CROWD MOVE IT? board pops')
fx(T_TELL + .02, '0648', 0, .5, -8, 'TELL US WHERE board pops')
fx(T_TELL + .25, '0236', 0, 2.2, -16, 'the two beans cheer')
bed('0904', 20, 0, END, -3, 'wind over the river')
bed('2969', 6, 0.05, L8, -2, 'the crowd talks and murmurs on the bridge')
bed('0165', 0, 0.05, T_WID - .1, -8, 'many feet on the deck')
bed('3024', 0, T_MANY + .3, L6 - .1, -7, 'the crowd marches in step')
bed('0265', 6, T_FIT, L10, -6, 'river water under the deck')
bed('2969', 30, L10 + .05, L11B, -5, 'a calmer crowd after the reopening')
bed('0265', 12, L11 + .1, L11B, -9, 'river below the calm bridge')
# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
TITLES = {'0648': 'Champagne cork #2 (board pop)', '1796': 'Whoosh #4', '1798': 'Whoosh #10 (cut)', '1417': 'Beep of a Cash Register #1 (tick)', '2086': 'Chimes "Dream" #8', '2338': 'Bass Tom #1 (thud)', '1588': 'Gavel, 1 blow (stamp)', '0303': 'Grinding Metal Gate #1 (metal groan)', '0302': 'Creaking Door #1', '2358': 'Metal barrier: Closure #1', '2359': 'Metal Barrier: Closure #2', '2363': 'Applause #1', '0236': 'Shouts and Applauses of Teens #1', '3024': 'Marching in #2 (12 pairs of boots)', '0165': 'Man Footsteps on the Wooden Floor', '2969': 'Outside Talks #2 (about a hundred people chatting outdoors)', '0904': 'Wind in the Trees', '0265': 'Beach: Small Waves'}
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (assets/sfx; no synthesis, no music). Every id below had its BigSoundBank page opened on 2026-12-08 (ids already used in earlier films were re-opened too): titles as listed, licence line on each page: "CC0 (public domain): Free and royalty-free". Titles come from those pages; the roles are my choices and NOBODY HAS LISTENED to the final mix yet. Stand-ins and caveats: champagne cork = every board pop; Beach: Small Waves = river water (it is a sea-shore recording); Outside Talks #2 is French-speaking chatter used only as a crowd murmur bed; Man Footsteps on the Wooden Floor = steps on a steel deck; Metal Gate / Creaking Door = bridge groans; Metal barrier closures = barrier and damper clunks; Marching in #2 = a crowd stepping together.\n' + '\n'.join(f'{i}  {TITLES[i]}: ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30]:', dens, 'voice LUFS pre', round(lv, 1))
