"""Jagger roulette mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words-tight.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/jagger-roulette/audio/build_mix.py"""
import json, subprocess, re, math
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; END = 41.5; N = int(END * SR)
W = json.loads((A / 'words-tight.json').read_text()); T = lambda i: W[i]['start']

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
# word / shot start times (same indices as film.ts)
L2, T_ERA, L3, T_FLAW, L4, T_ONCE, L5, T_TILT, T_WORN, T_MORE, L6, T_MONTH, L7, T_FAV, L8, T_WON, L9, T_MOV, T_FRUS, L10, T_HOUSES, L11, T_IDEA, L12, T_MEAS, L13, T_Q = [T(i) for i in (12, 22, 27, 32, 37, 49, 53, 58, 61, 65, 70, 78, 85, 91, 94, 99, 105, 109, 111, 115, 120, 124, 130, 134, 138, 141, 147)]
POP = lambda t, why: fx(t, '0648', 0, .5, -8, why)
CUT = lambda t, why, i='1796': fx(t - .03, i, 0, .8, -10, why)
# ---------------- window 0-10 s
POP(.12, 'WATCH. THEN WIN. board pops')
for k, tt in enumerate((.6, 1.9)): fx(tt, '0194', 2 + k * 3.1, .45, -14, f'ball rattles round the track ({k+1}/2)', speed=1.15)
CUT(L2, 'cut: close on the man with the notebook'); POP(L2 + .05, 'JOSEPH JAGGER board pops')
POP(T_ERA - .5, 'LATE 1800s board pops')
POP(L3 + .05, 'NOT LUCK board pops')
fx(T_FLAW - .12, '1588', 0, .5, -9, 'A FLAW: the gavel strikes')
fx(8.38, '0194', 20, .7, -12, 'ball drops into a pocket (rattle)')
CUT(L4, 'cut: top-down on the wheel', '1798'); POP(L4 + .05, '37 POCKETS board pops')
for k in range(2): fx(L4 + .35 + k * .6, '1417', 0, .2, -15, f'pockets light up in a sweep ({k+1}/2)', speed=.9 + k * .1)
# ---------------- window 10-20 s
fx(T_ONCE + .55, '2086', 0, 1.4, -13, 'one pocket glows: 1 in 37')
fx(13.38, '0194', 20, .7, -12, 'ball drops into a pocket (rattle)')
CUT(L5, 'cut: the wheel from the front')
fx(T_TILT - .25, '0302', 0, 1.8, -10, 'the wheel creaks as it tilts')
fx(T_WORN - .3, '0303', 0, .9, -12, 'a worn part: metal grinds')
POP(T_MORE - .05, 'chart board pops')
fx(18.33, '0194', 20, .7, -12, 'ball drops into a pocket (rattle)')
CUT(L6, 'cut: the man writes in his notebook', '1798'); POP(L6 + .05, 'ONE MONTH calendar pops')
# ---------------- window 20-30 s
for k in range(2): fx(L6 + .6 + k * .6, '1417', 0, .2, -15, f'calendar day counter ticks ({k+1}/2)', speed=.8 + k * .05)
for k, tt in enumerate((T_MONTH + .4, T_MONTH + 1.0)): fx(tt, '2797', .1 * k, 1.2, -9, f'pages drop on the pile ({k+1}/2)')
POP(L7 + .05, 'BET THE FAVOURITES board pops')
for k in (0, 4): fx(L7 + .15 + k * .28, '0194', 4 + k * 5.3, .22, -11, f'chip stack lands on a favoured number ({k//4+1}/2)', speed=1.1)
CUT(L8, 'cut: francs pour in', '1798')
fx(L8 + .3, '0194', 3, 2.6, -10, 'coins pour onto the table')
POP(L8 + .95, 'OVER 1,000,000 FRANCS? board pops'); fx(L8 + 1.1, '0236', 0, 2.2, -16, 'the winner cheers')
POP(L9 + .05, 'MOVABLE PARTITIONS board pops')
fx(L9 + .9, '2358', 0, 1.2, -10, 'partitions slide into the wheel')
# ---------------- window 30-41.5 s
fx(T_MOV + .6, '2359', 1.5, .8, -11, 'the wheel maker taps a partition with the wrench')
fx(T_FRUS - .15, '2338', 0, .8, -10, 'his method is frustrated: a low thud')
CUT(L10, 'cut: out onto the street', '1798')
bed('0137', 8, L10 + .05, L10 + 2.4, -4, 'steps of the man walking home')
for k in (0, 2, 4): POP(T_HOUSES + k * .2 + .02, f'house {k+1} pops up')
fx(T_HOUSES + 1.0, '0236', 0, 1.8, -18, 'the family cheers outside the houses')
POP(L11 + .05, 'DISPUTED? board pops')
fx(T_IDEA - .15, '2086', 0, 1.6, -12, 'the idea stands: chime')
fx(T_MEAS - .5, '2338', 0, .8, -11, 'he did not beat luck: low thud')
POP(T_MEAS - .1, 'MEASURED board pops'); fx(T_MEAS + .5, '1588', 0, .5, -10, 'the notebook closes: a soft knock')
POP(L13 + .1, 'WOULD YOU WATCH board pops'); fx(T_Q + .1, '2086', 0, 1.6, -13, 'final question chime')
# beds
bed('2969', 6, .05, END - .1, -2, 'murmur of the crowd in the hall')
bed('0097', 0, L10 + .1, L11 + .2, -3, 'a quiet street with trees')
bed('0935', 4, L10 + .1, L11 + .2, -5, 'birds by the houses')
# ---------------- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
TITLES = {'0194': 'Coins #2 (45 coins falling into a small terracotta pot)', '2797': 'Road map #2 (handling a large paper or a road map)', '0648': 'Champagne cork #2 (board pop)', '1417': 'Beep of a Cash Register #1 (counter tick)', '2086': 'Chimes "Dream" #8', '1796': 'Whoosh #4 (long rope)', '1798': 'Whoosh #10 (large bamboo stick)', '0303': 'Grinding Metal Gate #1 (metal groan)', '0302': 'Creaking Door #1', '2358': 'Metal barrier: Closure #1', '2359': 'Metal Barrier: Closure #2', '1588': 'Gavel, 1 blow', '2338': 'Bass Tom #1', '2969': 'Outside Talks #2 (about a hundred people chatting outdoors)', '0236': 'Shouts and Applauses of Teens #1', '2363': 'Applause #1', '0137': 'Feet in Leaves #1', '0097': 'courtyard countryside ambience (title not re-read)', '0935': 'birds ambience (title not re-read)'}
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (assets/sfx; no synthesis, no music). No roulette-wheel or roulette-ball recording exists in that folder, so those sounds are STAND-INS (see below). Page re-opened 2026-12-11 for these ids (title, duration, "CC0 (public domain): Free and royalty-free"): 0194 0648 1417 1796 1798 0303 0302 2358 2359 2969 2363 2086 0236 2338 1588 0137 0165-not-used 2797. NOT re-opened this time: 0097 and 0935 (ambience beds; they were logged as page-checked on 2026-11-07 in assets/sfx/LICENSE.txt). The roles are my choices and NOBODY HAS LISTENED to the final mix yet.\nStand-ins and caveats: Coins #2 (coins in a pot) = ball rattling on the wheel, chip stacks landing, coins and bills pouring; champagne cork = every board pop; Grinding Metal Gate = worn wheel part; Creaking Door = tilting wheel; Metal barrier closures = partitions sliding in and a wrench tap; Road map #2 = notebook pages; Gavel = A FLAW strike and notebook closing; Feet in Leaves = steps on a street; Outside Talks #2 is French chatter used only as a hall murmur bed. No wheel spin whirr is in the mix at all.\n' + '\n'.join(f'{i}  {TITLES[i]}: ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30, 40)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30,40]:', dens, 'voice LUFS pre', round(lv, 1))
