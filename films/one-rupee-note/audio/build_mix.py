"""One Rupee Note mix: voice.wav + CC0 BigSoundBank recordings only (no synthesis, no music).
Every cue is keyed to a word time (words-tight.json) or to a visible event time in film.ts. Writes audio/mix.wav (-14 LUFS), audio/sfx-used.txt, audio/cues.json.
Run from the repo root: python3 films/one-rupee-note/audio/build_mix.py"""
import json, subprocess, re
from pathlib import Path
import numpy as np
from scipy.io import wavfile
A = Path(__file__).resolve().parent; R = A.parent; LIB = R / 'sfx'
SR = 48000; W = json.loads((A / 'words-tight.json').read_text()); T = lambda i: W[i]['start']
END = round((W[134]['end'] + 1.05) * 30) / 30; N = int(END * SR)

def clip(i, start=0., dur=None, speed=1., fade=.015, peak=.9):
    f = []
    if speed != 1: f.append(f'asetrate={int(SR*speed)},aresample={SR}')
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(LIB / f'{i}.mp3')] + (['-t', str(dur * speed)] if dur else []) + ['-ac', '1', '-ar', str(SR)] + (['-af', ','.join(f)] if f else []) + ['-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, 'float32').copy()
    if not len(x): raise ValueError(f'empty clip {i} at {start}')
    n = min(len(x) // 2, int(fade * SR))
    if n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x / (np.abs(x).max() or 1) * peak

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
def bed(i, s0, t0, t1, db, why, fade=.4):
    x = clip(i, s0, t1 - t0, fade=fade, peak=.8); put(bd, x, t0, db); cues.append(dict(t=round(t0, 2), id=i, db=db, why=why, bed=True)); used.setdefault(i, []).append(why + ' (bed)')

# ids (BigSoundBank titles, pages opened 2026-12-11): 0648 Champagne cork #2 (board pop), 1796 Whoosh #4, 1798 Whoosh #10 (cut), 2086 Chimes "Dream" #8, 1417 Beep of a Cash Register #1 (tick),
# 1588 Gavel 1 blow (stamp), 2338 Bass Tom #1 (thud), 2359 Metal Barrier: Closure #2 (clunk), 2797 Road map #2 (paper unfolding/rustle), 0194 Coins #2, 3408 Heidelberg printing press #5,
# 0236 Shouts and Applauses of Teens #1, 1405 Sigh by the Mouth, 0502 Noisy office industry
L2, L3, L3B, GOVT, L4, L4B, L5, AS, COIN, L6, L6B, L7, L7B, L7C, L8, L9, L9B, L10, L11 = T(10), T(20), T(26), T(27), T(32), T(37), T(43), T(51), T(53), T(54), T(60), T(68), T(74), T(78), T(86), T(92), T(104), T(111), T(124)
STP1, STP2 = T(69), T(79)
pop = lambda t, why, db=-9: fx(t + .02, '0648', 0, .5, db, why)
cut = lambda t, why, db=-10: fx(t, '1798', 0, .5, db, why)
whoosh = lambda t, why, db=-9: fx(t, '1796', 0, .9, db, why)
# ---- A: hand, fan, glowing note
pop(.0, 'NOT FROM THE RBI tag appears', -10)
fx(.15, '2086', 0, 1.6, -13, 'the one note glows')
whoosh(T(8) - .05, 'the glowing note lifts out of the fan')
fx(L2 + .15, '2797', .3, .9, -12, 'note unfolds, hand drops away')
pop(T(17), 'NO GOVERNOR board pops', -9)
fx(T(19), '1417', 0, .2, -13, 'signature strip frame lights up')
# ---- B: two signatures, stamp
whoosh(L3, 'cut: the host and two notes')
pop(T(21), 'FINANCE SECRETARY label pops', -11)
fx(GOVT + .14, '1588', 0, .5, -6, 'GOVERNMENT OF INDIA stamp lands')
# ---- C: the bank
whoosh(L4, 'cut: the bank, crane up')
pop(T(38), 'SOLE RIGHT TO ISSUE NOTES pops', -8)
fx(T(41) + .0, '2797', 0, .9, -11, 'notes fly out of the doorway')
# ---- D: Coinage Act, note becomes a coin
fx(AS + .02, '1796', 0, .5, -12, 'the note spins into a coin', speed=1.1)
fx(COIN, '0194', 4.0, 1.2, -9, 'coin appears (coins clink)')
# ---- E: 1917
whoosh(L6, 'cut: the 1917 timeline')
pop(T(58), '1917 WORLD WAR I board pops', -9)
fx(L6B + .05, '2338', 0, .7, -12, 'metal ingots land')
fx(T(66) - .02, '0648', 0, .5, -8, 'SAVE METAL board pops')
# ---- F: the press
whoosh(L7, 'cut: the press, running')
fx(L7, '3408', 4.0, STP1 - L7 + .1, -9, 'press runs', fade=.12)
fx(STP1, '2338', 0, .8, -7, 'the press stops')
pop(T(71), '1926 STOPPED board pops', -9)
fx(L7B + .05, '3408', 10.0, STP2 - L7B + .1, -9, 'press runs again', fade=.15)
pop(T(76), '1940 RESUMED board pops', -9)
fx(STP2 + .02, '2359', 0, 1.0, -9, 'the press stops again: clunk')
pop(T(83), 'THE 90s TOO COSTLY board pops', -8)
fx(L8 + .05, '3408', 17.0, L9 - L8 + .1, -9, 'press runs for good', fade=.15)
pop(T(89), '2015 BACK! board pops', -9)
fx(T(89) + .02, '0236', 0, 2.2, -9, 'operator and confetti cheer')
bed('0502', 6.0, L7, L9, -13, 'office and workshop hum under the press', fade=.6)
# ---- G: the scale
whoosh(L9, 'cut: the scale')
fx(T(97) + .45, '2359', 0, 1.0, -7, 'cost block lands on the pan')
pop(T(100) - .02, 'COST 1.14 board pops', -9)
pop(L9B + .04, 'A LATER REPLY board pops', -10)
fx(T(107) + .35, '2359', 0, 1.0, -9, 'beam swings back: cost lighter')
# ---- H: wallet
whoosh(L10, 'cut: the host holds up the note')
fx(L10 + .15, '2086', 0, 1.4, -13, 'the note glows')
pop(T(121) + .0, 'GOVT SIGNS IT board pops', -10)
fx(L11 + .35, '2797', .2, .9, -10, 'note slides out of the wallet')
fx(L11 + .55, '0648', 0, .5, -7, 'SAVE board pops')
pop(T(129) - .0, 'WHOSE NAME? board pops', -9)
fx(T(129) + .15, '2086', 0, 1.4, -11, 'note glows as it is raised')
# ---- balance: voice -16 LUFS, beds 27 LU under it, events 12 LU under it (sparse), then -14 LUFS final
lv = lufs(v); v *= 10 ** ((-16 - lv) / 20)
for buf, tgt in ((bd, -16 - 27), (ev, -16 - 12)):
    l = lufs(buf); buf *= 10 ** ((tgt - l) / 20)
mix = v + ev + bd
wavfile.write(A / 'mix-pre.wav', SR, mix.astype('float32'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix-pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-ar', str(SR), '-c:a', 'pcm_s16le', str(A / 'mix.wav')], check=True)
(A / 'mix-pre.wav').unlink()
(A / 'sfx-used.txt').write_text('BigSoundBank recordings only (assets/sfx; no synthesis, no music). Every id below had its BigSoundBank page opened on 2026-12-11 (ids reused from earlier films were re-opened too; ids 2797 and 0236 were reused by other films before). Licence line on each page: "CC0 (public domain): Free and royalty-free". Titles from those pages; roles are my choices and NOBODY HAS LISTENED to the final mix yet. Stand-ins and caveats: champagne cork = every board pop; Road map #2 = paper unfolding / a note sliding; Coins #2 is a long clatter of coins used in short slices; Heidelberg printing press #5 is a real offset press used for the cartoon press (slices at 4 s, 10 s and 17 s); Gavel = the stamp landing; Bass Tom = thumps:\n' + '\n'.join(f'{i}  ' + '; '.join(sorted(set(w))) for i, w in sorted(used.items())) + '\n')
(A / 'cues.json').write_text(json.dumps(cues, indent=1))
ev_only = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in ev_only if a <= c['t'] < a + 10) for a in (0, 10, 20, 30)]
print('events', len(ev_only), 'beds', len(cues) - len(ev_only), 'events per window [0,10,20,30]:', dens, 'voice LUFS pre', round(lv, 1), 'END', END)
