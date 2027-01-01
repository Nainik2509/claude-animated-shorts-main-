"""Bridge attraction mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words-tight.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/bridge-attraction/audio/build_mix.py"""
import json, subprocess, re, math
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; END = 41.7; N = int(END * SR)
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
S2,S3,S4,T450,S5,S6,S7,S8,S9,T_TWO,S10,T_NINE,S11,T_FEAR,S12,T_HER,S13,T_MIS,T_OF,S14,T_CHOSE,S15,T_NOGAP,S16,S17,T_POT,S18,T_BORROW,S19,T_HALF,T_NUM = [T(i) for i in (13,17,23,29,34,39,46,49,59,65,73,77,80,82,86,90,92,95,96,98,100,106,114,115,122,128,130,135,138,9,4)]
POP = lambda t, why: fx(t, '0648', 0, .5, -9, why)
CUT = lambda t, why, i='1796': fx(t - .03, i, 0, .8, -11, why)
CR = lambda t, why, s=0., d=1.2, db=-14, pan=0.: fx(t, '0302', s, d, db, why, pan=pan)
RING = lambda t, why, db=-12, pan=0.: fx(t, '2531', 0, .7, db, why, pan=pan, fade=.01)
# ---------------- window 0-10 s
CR(.2, 'frame 0: the rope bridge creaks under the woman', 0, 1.3, -13)
POP(.25, 'FEAR OR LOVE? board is up; the CALL ME card flashes')
RING(T_HALF + .1, 'half of them called: the phone in his hand rings', -11)
CUT(S2, 'cut: wide on the queue', '1798'); POP(S2 + .05, 'BRITISH COLUMBIA 1974 board pops')
CR(S2 + .7, 'the bridge sways with the queue', 0, 1.4, -14, -.3)
CUT(S3, 'cut: two psychologists at the gate'); POP(S3 + .35, 'psychologists lean in (soft pop)')
CUT(S4, 'cut: along the swaying planks', '1798')
for k in range(2): CR(S4 + .15 + k * 1.6, f'planks creak as the walker crosses ({k+1}/2)', k * .5, 1.2, -13)
POP(S4 + 1.05, 'HIGH, SWAYING board pops'); POP(T450, '450 FT board pops')
# ---------------- window 10-20 s
CUT(S5, 'cut: the low solid bridge'); POP(S5 + .05, 'LOW, SOLID board pops')
CUT(S6, 'cut: she stops a man on the low bridge', '1798')
CUT(S7, 'cut: she stops a man on the swaying bridge'); POP(S7 + .27, 'QUICK SURVEY board pops'); CR(S7 + .1, 'the deck creaks under them', 0, 1.0, -14)
CUT(S8, 'cut: she offers the card', '1798'); POP(S8 + .3, 'the CALL ME card is held out')
CR(S8 + 1.2, 'deck creaks while he reads the number', .6, 1.2, -15, .3)
RING(T_TWO + .02, 'low bridge wall: first phone rings', -12, -.2); RING(T_TWO + .36, 'low bridge wall: second phone rings', -12, .25)
CUT(S9, 'cut: the low-bridge phone wall', '1798'); POP(S9 + .05, 'LOW BRIDGE board and 2 OF 16 pop')
# ---------------- window 20-30 s
CUT(S10, 'cut: the swaying-bridge phone wall'); POP(S10 + .05, 'SWAYING BRIDGE board and 9 OF 18 pop')
for k, dt in enumerate((0, .17, .34, .6, .85)): RING(T_NINE + dt, f'swaying wall: phones ring in turn ({k+1}/5)', -13 - (k > 2) * 2, -.4 + .2 * k)
CUT(S11, 'cut: close on the frightened man', '1798')
for k, dt in enumerate((.1, .62, 1.1, 1.52, 1.9)): fx(S11 + dt, '2338', 0, .45, -9 - k * .6, f'his heart pounds ({k+1}/5)', speed=1.05)
CR(S11 + .3, 'the bridge sways under his feet', 0, 1.4, -13); POP(T_FEAR, 'FEAR arrow pops')
CUT(S12, 'cut: the two of them'); fx(T_HER - .1, '2086', 0, 1.4, -13, 'the arrow flips from FEAR to HER?'); POP(T_HER + .2, 'MISTAKEN FOR LOVE? board pops')
for k, dt in enumerate((.1, .62)): fx(S12 + dt, '2338', 0, .45, -11, f'heart still pounding ({k+1}/2)', speed=1.05)
CUT(S13, 'cut: the psychologists', '1798'); POP(S13 + .2, 'MISATTRIBUTION board pops'); POP(T_OF, 'OF AROUSAL line appears')
# ---------------- window 30-41.7 s
CUT(S14, 'cut: the fork in the path'); POP(T_CHOSE, 'THEY PICKED THEIR OWN BRIDGE board pops')
bed('0165', 0, T_CHOSE + 1.3, T_CHOSE + 2.6, -5, 'two men walk off down their own paths')
CUT(S15, 'cut: the male interviewer', '1798'); POP(S15 + .3, 'MALE INTERVIEWER board pops')
fx(T_NOGAP + .05, '1405', 0, 1.5, -13, 'NO CLEAR GAP: a quiet sigh')
CUT(S16, 'cut: the stats chart'); POP(S16 + .2, 'THE STATS chart pops'); POP(S16 + 1.5, 'the red circle and cross are drawn on the chart')
CUT(S17, 'cut: no love potion', '1798'); POP(S17 + .25, 'NO LOVE POTION board pops'); fx(T_POT - .3, '2338', 0, .8, -10, 'the no-symbol stamps on the potion')
CUT(S18, 'cut: heart and face'); POP(T_BORROW - .25, 'A RACING HEART BORROWS A FACE board pops'); fx(T_BORROW - .1, '2086', 0, 1.5, -12, 'the face flies from her to him')
CUT(S19, 'cut: the coaster', '1798'); POP(S19 + .2, 'FIRST DATE board pops'); fx(S19 + .35, '0236', 0, 1.6, -13, 'the two beans cheer on the coaster')
CR(S19 + .5, 'the coaster cart rattles', 0, 1.6, -15)
# beds
bed('0904', 20, .05, END - .1, -1, 'wind over the canyon')
bed('0165', 0, S4 + .1, S5 - .1, -6, 'footsteps of the man walking along the deck')
# ---------------- balance: voice at -16 LUFS, beds 24 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 24), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
TITLES = {'0904': 'Wind in the Trees (3:39)', '0302': 'Creaking Door #1 (2 s)', '0165': 'Man Footsteps on the Wooden Floor (9 s)', '0648': 'Champagne cork #2 (board pop)', '1796': 'Whoosh #4 (long rope)', '1798': 'Whoosh #10 (large bamboo stick)', '2338': 'Bass Tom #1 (heartbeat stand-in)', '2531': 'Counter Bell #3 (phone-ring stand-in)', '1405': 'Sigh by the Mouth', '2086': 'Chimes "Dream" #8', '0236': 'Shouts and Applauses of Teens #1'}
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (assets/sfx; no synthesis, no music). Every sound page was re-opened 2026-12-11 (title, duration, "CC0 (public domain): Free and royalty-free") for these ids: ' + ' '.join(sorted(used)) + '. The roles are my choices and NOBODY HAS LISTENED to the final mix yet.\nStand-ins and caveats: Counter Bell #3 = a phone ringing (no phone-ring recording is in the folder), Bass Tom #1 = a heartbeat, Creaking Door #1 = rope and plank creak, Champagne cork = every board pop, Sigh by the Mouth = the quiet sigh at NO CLEAR GAP (the earlier film logs called id 1405 a gasp; the page title is Sigh by the Mouth). Wind in the Trees = wind over the canyon (bed). The footsteps are on a wooden floor, close to a plank deck.\n' + '\n'.join(f'{i}  {TITLES[i]}: ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30, 40)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30,40]:', dens, 'voice LUFS pre', round(lv, 1))
