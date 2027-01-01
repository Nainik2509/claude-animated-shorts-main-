"""Mix voice.wav + CC0 BigSoundBank SFX (sfx/ symlink) into mix.wav (48 kHz stereo, -14 LUFS).
Every SFX is tied to a visible event, timed from audio/words.json. Writes audio/sfx-used.txt."""
import json, subprocess, sys
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
SFX = HERE.parent / 'sfx'
SR = 48000
W = json.load(open(HERE / 'words.json'))
T = lambda i: W[i]['start']

def load(path, ch=1):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, 'float32').copy()
    return x.reshape(-1, ch) if ch > 1 else x

def clip(i, start=0., dur=None, speed=1., fade=.015):
    x = load(SFX / f'{i:04d}.mp3')
    if speed != 1.:
        n = int(len(x) / speed); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    s = int(start * SR); x = x[s:s + int((dur or 99) * SR)]
    if not len(x): raise ValueError(f'empty clip {i}@{start}')
    n = min(len(x) // 2, int(fade * SR))
    if n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x / (np.abs(x).max() or 1)

voice = load(HERE / 'voice.wav', 2)
N = len(voice)
vrms = np.sqrt((voice ** 2).mean()); vpeak = np.abs(voice).max()
mix = voice.copy()
used = []
def put(i, t, g, start=0., dur=None, speed=1., pan=0.):
    x = clip(i, start, dur, speed) * vpeak * 10 ** (g / 20)
    a = int(t * SR); a = max(0, a)
    if a >= N: return
    x = x[:N - a]
    l, r = (1 - max(0, pan)), (1 + min(0, pan))
    mix[a:a + len(x), 0] += x * l; mix[a:a + len(x), 1] += x * r
    used.append((i, round(t, 2), g, round(start, 2), dur, speed))
def bed(i, t0, t1, db_under, start=0., fin=.8, fout=.8):
    x = clip(i, start, None, fade=.05)
    while len(x) < int((t1 - t0) * SR): x = np.concatenate([x, x])
    x = x[:int((t1 - t0) * SR)]
    rms = np.sqrt((x ** 2).mean()) or 1
    x = x / rms * vrms * 10 ** (-db_under / 20)
    n = len(x); env = np.ones(n); a = int(fin * SR); b = int(fout * SR)
    env[:a] = np.linspace(0, 1, a); env[-b:] = np.linspace(1, 0, b)
    x = x * env; a0 = int(t0 * SR); x = x[:N - a0]
    mix[a0:a0 + len(x), 0] += x; mix[a0:a0 + len(x), 1] += x
    used.append((i, round(t0, 2), f'bed -{db_under} dB', round(start, 2), round(t1 - t0, 2), 1))

# ---------------- beds (26-30 dB under the voice) ----------------
bed(2118, 0.0, 33.4, 29, start=1.0, fin=.4, fout=1.2)      # hall hum (neon / transformer)
bed(31, 17.4, 22.6, 27, start=3, fin=.6, fout=.5)          # forge fire crackle under the steel beat
bed(904, 22.6, 28.0, 30, start=20, fin=.6, fout=.6)         # light wind in the clay city

# ---------------- hook ----------------
put(572, 0.00, -13, 0.4, 1.7)                               # camera whoosh down the hall
put(1482, T(6), -15, 0, 1.6)                                # gong on "India"
# ---------------- 1 zero ----------------
put(2338, T(8), -12, 0, 1.1)                                # tom hit on "Zero": the ring rises
put(2531, T(10) + .62, -15, 0.6, 1.6)                       # counter bell
put(229, 4.5, -19, 6, 1.6)                                  # chalk on the slate
put(1685, 5.6, -14, 0, .5)                                  # five balls pop
# ---------------- 2 chess ----------------
put(1489, T(23), -12, 0, .8)                                # board lands
put(1588, T(27), -14, 0, .35)                               # CHATURANGA banner gavel
put(3024, 9.8, -20, 1.5, 2.4)                               # marching feet
for i in (32, 33, 34, 36):                                  # four pieces land
    put(1489, T(i) - .02, -11, .2 * (i % 3), .6, speed=1.0 + .12 * (i % 3))
# ---------------- 3 eye ----------------
bed(2118, 14.4, 16.3, 24, start=2, fin=.3, fout=.3)         # wand hum
put(1074, 15.95, -15, 3, 1.4)                               # cloud lifts (bubbles burst)
put(2086, 16.5, -12, 0.2, 1.6, speed=1.3)                   # iris brightens
put(1482, T(45) + .7, -15, 0, 1.4)
# ---------------- 4 steel ----------------
for k, h in enumerate([17.9, 18.5, 19.05]):                 # hammer clanks (every other strike) + sparks
    put(2358 if k % 2 else 2359, h - .02, -13, 0.3, .55, speed=1.35)
put(128, 19.05, -14, 0, .5)                                 # blade born
put(165, 19.85, -16, 1, 1.9, speed=1.5)                     # jog steps
put(120, 19.8, -20, 6, 2.4, speed=1.3)                      # cart rushes west
put(1482, T(62), -14, 0, 1.6)                               # DAMASCUS banner
# ---------------- 5 button ----------------
put(2531, T(67) + .8, -16, 0, 1.6)
for k, h in enumerate([25.3, 26.2]):            # chisel taps
    put(705, h, -17, .5 + .02 * k, .25, speed=1.8)
put(1685, T(78), -12, 0, .5, speed=.8)                      # click: button done
put(2086, T(78) + .05, -13, 0, 1.6, speed=1.2)
# ---------------- 6 shirt ----------------
put(13, 28.0, -14, 1.0, 1.0)                                # cloth rustle
for k, tt in enumerate([T(86), T(87) + .1, T(89) + .1]):    # three buttons pop
    put(648, tt, -13, 0, .6, speed=1 + .12 * k)
put(2086, T(91), -15, .3, 1.2, speed=1.3)
# ---------------- 7 outro ----------------
put(573, 30.5, -14, 0, 1.2)
for k in (0, 2, 4): put(2086, 31.95 + .26 * k, -14, .2 * (k % 3), .7, speed=1 + .12 * k)
put(2363, 32.4, -17, 0, 3.0)                                # applause on the last line

mix = np.tanh(mix * .9) / .9 if np.abs(mix).max() > .95 else mix
tmp = HERE / '_mix_raw.wav'
import scipy.io.wavfile as wf
wf.write(tmp, SR, (np.clip(mix, -1, 1) * 32767).astype('int16'))
# loudnorm two-pass to -14 LUFS integrated, peak <= -1 dBTP
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(tmp), '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
j = json.loads(r.stderr[r.stderr.index('{'):r.stderr.rindex('}') + 1])
af = f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample={SR}"
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp), '-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', str(HERE / 'mix.wav')], check=True)
tmp.unlink()
ids = sorted({u[0] for u in used})
with open(HERE / 'sfx-used.txt', 'w') as fh:
    fh.write('SFX used (BigSoundBank, CC0 / public domain; files in sfx/ symlink):\n' + ' '.join(f'{i:04d}' for i in ids) + '\n\nevents: id, time_s, gain/bed, src_start_s, dur_s, speed\n')
    for u in sorted(used, key=lambda u: u[1]): fh.write(f'{u[0]:04d}\t{u[1]}\t{u[2]}\t{u[3]}\t{u[4]}\t{u[5]}\n')
print('events', len(used), 'ids', len(ids))
