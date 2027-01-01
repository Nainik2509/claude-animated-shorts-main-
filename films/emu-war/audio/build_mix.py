"""Mix voice.wav + CC0 BigSoundBank SFX (sfx/ symlink) into mix.wav (48 kHz stereo, -14 LUFS), padded/trimmed to the exact video length.
Every SFX is tied to a visible event (comment per line), timed from audio/words.json and the film.ts event times. Writes audio/sfx-used.txt."""
import json, subprocess
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
SFX = HERE.parent / 'sfx'
SR = 48000
FPS = 30
END = round(30.65 * FPS) + 6          # same as film.ts
N = round(END / FPS * SR)             # exact video length in samples
W = json.load(open(HERE / 'words.json'))
T = lambda i: W[i]['start']

def load(path, ch=1):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, 'float32').copy()
    return x.reshape(-1, ch) if ch > 1 else x

def clip(i, start=0., dur=None, speed=1., fade=.012):
    x = load(SFX / f'{i:04d}.mp3')
    if speed != 1.:
        n = int(len(x) / speed); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    s = int(start * SR); x = x[s:s + int((dur or 99) * SR)]
    if not len(x): raise ValueError(f'empty clip {i}@{start}')
    n = min(len(x) // 2, int(fade * SR))
    if n: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    return x / (np.abs(x).max() or 1)

voice = load(HERE / 'voice.wav', 2)
voice = voice[:N] if len(voice) >= N else np.concatenate([voice, np.zeros((N - len(voice), 2), 'float32')])
vrms = np.sqrt((voice ** 2).mean()); vpeak = np.abs(voice).max()
mix = voice.copy()
used = []
def put(i, t, g, start=0., dur=None, speed=1., pan=0.):
    x = clip(i, start, dur, speed) * vpeak * 10 ** (g / 20)
    a = max(0, int(t * SR))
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

CRATE_T = lambda i: 11.2 + i * .08
def burst(i, t0, n, gap, g, start=0., dur=.4, speed=1., dspeed=0., dstart=0., gdb=0.):
    """n repeats of one sample, rendered as ONE sound event (a gun rattle, a pile of crates, a counter running up)."""
    seg = np.zeros(int((n * gap + dur + .1) * SR))
    for k in range(n):
        x = clip(i, start + dstart * k, dur, speed + dspeed * k) * 10 ** (gdb * k / 20)
        a = int(k * gap * SR); seg[a:a + len(x)] += x[:len(seg) - a]
    seg = seg / (np.abs(seg).max() or 1) * vpeak * 10 ** (g / 20)
    a0 = max(0, int(t0 * SR)); seg = seg[:N - a0]
    mix[a0:a0 + len(seg), 0] += seg; mix[a0:a0 + len(seg), 1] += seg
    used.append((i, round(t0, 2), f'{g} x{n}', round(start, 2), round(n * gap + dur, 2), speed))

# ---------------- beds (26-30 dB under the voice) ----------------
bed(935, 0.0, N / SR, 28, start=4, fin=.5, fout=1.0)       # farm birds all through
bed(904, 0.0, N / SR, 30, start=30, fin=.6, fout=1.0)      # light wind over the wheat
bed(2728, 5.6, 9.6, 27, start=60, fin=.5, fout=.6)         # farmers' murmur while they wave and beg

# ---------------- hook: truck skids in, soldiers jump, gun carried and planted (0-4.1) ----------------
put(572, 0.00, -13, 0.4, 1.7)                              # whoosh: truck rushes into frame
put(120, 0.35, -18, 6, 1.8, speed=1.4)                      # truck engine passes and brakes
put(277, 0.95, -19, 0, .45)                                 # truck horn as it stops
put(2531, 0.42, -20, 0.6, 1.2)                              # bell on the 1932 board
put(1489, 1.55, -13, 0, .6)                                 # soldiers land from the truck
put(2358, 1.70, -15, .3, .5, speed=1.2)                     # gun lifted off the bed
put(3024, 1.95, -19, 1.5, 1.6)                              # soldiers jog with the gun
put(2338, T(8), -16, 0, 1.0)                                # "fight": drum hit as the flock stares
put(2359, 3.45, -13, .3, .5)                                # tripod legs clank down
# ---------------- stampede through the wheat (4.1-7.7) ----------------
put(572, 3.95, -15, 0, 1.2)                                 # whoosh: camera tracks the flock
burst(1489, 4.15, 4, .42, -17, 0, .45, 1.1, .08)            # heavy emu thuds as they stampede
put(3024, 4.00, -18, 2, 1.8, speed=1.6)                     # flock of feet
put(572, 5.72, -16, 0, 1.0)                                 # whip to the farmers
burst(13, 6.05, 3, .65, -17, .5, .5, 1.3, 0, .8)            # wheat crunch rustle as heads dip
# ---------------- farmers beg (7.7-9.5) ----------------
put(302, 7.85, -18, 0, 1.0)                                 # farmers drop to their knees (creak)
put(13, 8.3, -17, 2.0, .9)                                  # clasped hands, hats wrung
# ---------------- officer arrives, guns and ten thousand bullets (9.5-13.1) ----------------
put(120, 8.95, -17, 6, 2.2, speed=1.0)                      # truck engine rolls in
put(277, 10.5, -18, 0, .45)                                 # horn
put(2338, T(26), -16, 0, 1.0)                               # "Major" drum hit
put(1685, 11.0, -14, 0, .5)                                 # second gun pops into place
put(572, 11.1, -14, 1.6, 1.4)                               # crane up the guns
burst(1489, CRATE_T(0) + .18, 5, .3, -17, 0, .5, .92, .03)  # crates thud onto the pile
burst(1417, 11.72, 4, .14, -20, 0, .2)                       # counter ticks up to 10,000
put(2531, 12.26, -15, 0, 1.4)                               # counter bell (10,000 reached on 'thousand')
# ---------------- ambush: gun fires and jams (13.1-16.4) ----------------
put(3024, 13.2, -21, .5, 1.6, speed=1.7)                    # the charge (feet)
burst(705, 14.45, 6, .13, -11, .5, .13, 2.0, 0, .31)        # machine-gun rattle with flashes
put(2358, 14.93, -11, .1, .5, speed=1.0)                    # jam clank
put(128, 14.98, -15, 0, .5)                                 # puff of smoke
burst(2359, 15.12, 3, .18, -12, .1, .35, 1.0, -.1)          # soldier bangs the gun
put(1588, 15.6, -13, 0, .35)                                # 12 BIRDS board slams in
put(573, 15.5, -17, 0, 1.0)                                 # whip pan
# ---------------- scatter, chase (16.4-19.2) ----------------
put(572, 16.35, -15, 0, 1.5)                                # crane over the field
put(3024, 16.55, -20, 2, 2.4, speed=1.8)                    # flock scatters
put(120, 17.1, -15, 6, 2.4, speed=1.3)                      # truck rushes past
put(277, 17.25, -19, 0, .45)                                # horn
put(573, 18.65, -15, .5, 1.0)                               # whip pan to the lost group
# ---------------- tally 986 / 10,000 (19.2-23.5) ----------------
put(1685, T(57), -14, 0, .5)                                # tally board pops up
burst(1417, T(60) + .1, 4, .25, -19, 0, .2)                 # 986 counts up
put(2531, 21.5, -15, 0, 1.4)
burst(1417, T(66), 4, .22, -19, 0, .2)                 # bullets count up to 9,860
put(2531, 23.45, -14, 0, 1.4)
# ---------------- ten bullets per bird (23.5-25.5) ----------------
put(572, 23.4, -16, 1.0, 1.2)                               # whoosh: board and mound
burst(194, 23.95, 10, .16, -17, 3, .3, 1.0, .04, .6)        # each of the ten bullets clinks into the stack
put(1588, T(72), -14, 0, .35)                               # "10" appears
put(1588, T(75), -14, 0, .35)                               # "1" appears
# ---------------- army recalled, emus stay (25.5-28) ----------------
put(120, 25.5, -15, 6, 2.6, speed=1.1)                      # truck drives away
put(277, 25.55, -21, 0, .45)                                 # sad little honk
put(3024, 26.2, -25, 4, 1.8, speed=.8)                      # flock strolls back
put(1685, 27.55, -19, 0, .5, speed=.7)                      # one emu turns to the camera
# ---------------- bet: army or emu (28-30.8) ----------------
put(572, 27.95, -14, .4, 1.2)                               # whoosh: pull-back
put(1489, 28.1, -15, 0, .5)                                 # signs plant
put(2086, T(91), -12, 0, 1.2)                               # ARMY sign lights
put(2086, T(93), -12, 0, 1.2, speed=1.3)                    # EMU sign lights
put(2363, 30.1, -18, 0, 2.7)                                # applause at the end

mix = np.tanh(mix * .9) / .9 if np.abs(mix).max() > .95 else mix
tmp = HERE / '_mix_raw.wav'
import scipy.io.wavfile as wf
wf.write(tmp, SR, (np.clip(mix, -1, 1) * 32767).astype('int16'))
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(tmp), '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
j = json.loads(r.stderr[r.stderr.index('{'):r.stderr.rindex('}') + 1])
af = f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample={SR},apad=whole_len={N},atrim=end_sample={N}"
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(tmp), '-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', str(HERE / 'mix.wav')], check=True)
tmp.unlink()
ids = sorted({u[0] for u in used})
with open(HERE / 'sfx-used.txt', 'w') as fh:
    fh.write('SFX used (BigSoundBank, CC0 / public domain; files in sfx/ symlink):\n' + ' '.join(f'{i:04d}' for i in ids) + '\n\nevents: id, time_s, gain/bed, src_start_s, dur_s, speed\n')
    for u in sorted(used, key=lambda u: u[1]): fh.write(f'{u[0]:04d}\t{u[1]}\t{u[2]}\t{u[3]}\t{u[4]}\t{u[5]}\n')
print('events', len(used), 'ids', len(ids), 'samples', N)
