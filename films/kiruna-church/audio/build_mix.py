"""Kiruna church mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/kiruna-church/audio/build_mix.py"""
import json, subprocess, re, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'; EXTRA = A / 'sfx-extra'
SR = 48000; END = 36.8; N = int(END * SR)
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



L2, T_IRON, L3, T_WEAK, L4, T_2004, T_MOVE, L5, T_REB, T_PROT, T_1912, L6, T_LIFT, T_STEEL, T_SELF, L7, T_DAYS, T_5KM, L8, L9, T_PLAN, T_2035, L10, T_MV, T_STAY, T_WHY = [T(i) for i in (8, 15, 17, 19, 25, 26, 31, 38, 41, 42, 46, 51, 58, 64, 67, 69, 74, 76, 78, 83, 91, 96, 97, 108, 110, 111)]
# 0648 board pop (champagne cork), 1796 whoosh #4, 1798 whoosh #10 (cut), 1588 gavel (crack), 0302 creaking door (wood strain), 2338 bass tom (thud),
# 1417 register beep (counter tick), 2086 chimes, 2358/2359 metal barrier (beam clunks), 1482 gong (church bell stand-in), 2363 applause, 0236 teens' shouts and applause,
# 0277 train horn (escort van / transporter), 0904 wind in the trees, 1442 truck engine, 1305 dig with a shovel, 3115 thunder (low rumble)
# ---- window 0-10 s
fx(.12, '0648', 0, .5, -8, 'A CHURCH. ON WHEELS. board pops')
fx(.18, '0277', 0, 1.6, -15, 'escort van horn beside the rolling church')
fx(L2 - .02, '1796', 0, .8, -10, 'cut: over the town to the iron mine')
fx(L2 + .1, '0648', 0, .5, -8, 'KIRUNA SWEDEN board pops')
fx(T_IRON + .02, '0648', 0, .5, -8, 'IRON MINE board pops')
fx(L3, '1798', 0, .5, -9, 'cut: cutaway of the ground')
fx(T_WEAK + .02, '0648', 0, .5, -8, 'WEAK GROUND board pops')
fx(L3 + 1.05, '1588', 0, .32, -8, 'crack opens in the ground')
fx(T_WEAK + .85, '0302', 0, 1.3, -10, 'ground creaks as the middle block sinks')
fx(T_WEAK + 1.15, '2338', 0, 1.0, -9, 'middle block drops: thud')
fx(L4, '1798', 0, .5, -9, 'cut: the 2004 board')
fx(T_2004 + .05, '0648', 0, .5, -8, '2004 board shown')
# ---- window 10-20 s
fx(T_MOVE + .35, '1417', 0, .2, -14, 'OLD block slides east: tick')
fx(T_MOVE + 2.0, '2086', 0, 1.4, -10, 'NEW block lights up gold: chime')
fx(L5, '1798', 0, .5, -9, 'cut: the small house')
fx(L5 + .12, '2358', 0, 1.0, -10, 'house flies apart')
fx(T_REB + .02, '0648', 0, .5, -8, 'REBUILD board pops')
fx(T_REB + .4, '2359', 0, .6, -11, 'house parts drop back into place')
fx(T_PROT + .02, '0648', 0, .5, -8, 'PROTECTED board pops')
fx(T_1912 + .02, '1482', 0, 2.4, -10, '1912: the church bell (soft gong stands in)')
fx(L6 + .02, '0648', 0, .5, -8, 'NOT TAKEN APART board pops')
fx(T_LIFT + .06, '0648', 0, .5, -8, 'LIFTED WHOLE board pops')
fx(T_LIFT + .12, '0302', 0, 1.3, -10, 'the church creaks as the jacks lift it')
# ---- window 20-30 s
fx(T_LIFT + .95, '0302', .1, 1.1, -12, 'wood strains at the top of the lift')
fx(T_STEEL + .1, '2359', 0, .6, -11, 'steel beam clunks in')
fx(T_SELF + .15, '0277', 0, 1.5, -14, 'transporters arrive: horn')
fx(22.3, '2358', 0, 1.0, -10, 'the church is lowered onto the beams')
fx(22.78, '2338', 0, 1.0, -10, 'church settles on the beams: thud')
fx(L7 - .02, '1796', 0, .8, -10, 'cut: rolling down the road')
fx(L7 + .05, '0648', 0, .5, -8, '0.5 KM/H counter pops')
fx(L7 + .45, '1417', 0, .2, -14, 'speed counter ticks')
fx(T_DAYS + .02, '0648', 0, .5, -8, '2 DAYS board pops')
fx(T_5KM + .02, '0648', 0, .5, -8, '5 KM counter pops')
fx(T(81) + .02, '2363', 0, 3.0, -14, 'the operator cheers: it arrived in one piece')
fx(L8 + .85, '1482', 0, 2.6, -10, 'church arrives: the bell')
# ---- window 30-36.8 s
fx(T_2035 + .02, '2086', 0, 1.4, -10, 'PLAN: 2035 lights up: chime')
fx(L10 - .02, '1798', 0, .5, -9, 'cut: beans in front of the church')
fx(L10 + .12, '0648', 0, .5, -8, 'MOVE or STAY board pops')
fx(T_MV + .02, '2086', 0, 1.2, -12, 'MOVE lights up')
fx(T_STAY + .02, '2086', 0, 1.2, -12, 'STAY lights up')
fx(T_WHY + .02, '0648', 0, .5, -8, 'TELL US WHY board pops')
fx(T_WHY + .25, '0236', 0, 2.4, -17, 'the two beans cheer')
bed('0904', 20, 0, END, -3, 'snow wind')
bed('1442', 2, 0.05, L2, -10, 'transporter engine under the rolling church')
bed('1305', 20, L2 + .3, L3, -9, 'digging at the mine')
bed('3115', 3, T_WEAK - .2, L4, -9, 'low rumble: weak ground')
bed('1442', 6, T_STEEL + .5, L8 + .9, -10, 'transporter engines under the move')
bed('1442', 9, L9 + .1, L10, -14, 'house convoy engines')
# ---- balance: voice at -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
TITLES = {'0648': 'Champagne cork #2 (board pop)', '0277': 'Train horn #1', '1796': 'Whoosh #4', '1798': 'Whoosh #10 (cut)', '1588': 'Gavel, 1 blow (crack)', '0302': 'Creaking Door #1 (wood strain)', '2338': 'Bass Tom #1 (thud)', '1417': 'Beep of a Cash Register #1 (counter tick)', '2086': 'Chimes "Dream" #8', '2358': 'Metal barrier: Closure #1', '2359': 'Metal Barrier: Closure #2', '1482': 'Gong, sweet (stands in for a church bell)', '2363': 'Applause #1', '0236': 'Shouts and Applauses of Teens #1', '0904': 'Wind in the Trees', '1442': 'Truck engine #1', '1305': 'Dig With a Shovel', '3115': 'Thunder #4 (low rumble)'}
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (assets/sfx; no synthesis, no music). Every id below had its BigSoundBank page opened on 2026-12-08: titles as listed, licence line on each page: "CC0 (public domain): Free and royalty-free". Titles come from those pages; the roles are my choices and NOBODY HAS LISTENED to the final mix yet (several are stand-ins: a champagne cork for the board pop, a gong for the church bell, a train horn for the escort van, a creaking door for wood strain).\n' + '\n'.join(f'{i}  {TITLES[i]}: ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30]:', dens, 'voice LUFS pre', round(lv, 1))
