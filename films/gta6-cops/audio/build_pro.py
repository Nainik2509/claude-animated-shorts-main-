"""GTA6 Cops PRO mix: owner's ElevenLabs voice + licensed library recordings (Mixkit Sound Effects Free License,
Freesound CC0). No synthesis, nothing ripped from any game. Sources + licences: audio/sfx-pro/LICENSES.md.
Every cue is keyed to an event of events.json (written from the same cues.ts that drives the picture); if the
picture agent renames an event the word-timing fallback in timing.json is used, so a re-timed voice re-times the sound.
Levels are set RELATIVE TO THE VOICE: each cue is scaled so its loudest 0.4 s (beds: its average) sits `rel` dB
from the voice's median speaking level. Beds are additionally ducked ~6 dB under speech.
Writes audio/mix.wav (-14 LUFS, alimiter; previous mix kept as audio/mix-v1.wav), audio/sfx-pro-stem.wav,
audio/sfx-pro/cues.json, audio/sfx-pro/listen-check.txt and audio/sfx-pro/listen-20s.wav; prints LEV lines and loudness.
Run from the repo root: <venv python> films/gta6-cops/audio/build_pro.py"""
import json, subprocess, re, shutil
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

A = Path(__file__).resolve().parent; R = A.parent; S = A / 'sfx-pro'
SR = 48000; FPS = 30; T = json.loads((R / 'timing.json').read_text()); END = T['totalFrames']; N = END * SR // FPS
v, _ = sf.read(A / 'voice.wav', always_2d=True); v = np.pad(v[:N], ((0, max(0, N - len(v))), (0, 0)))
if v.shape[1] == 1: v = np.repeat(v, 2, 1)

# ---------------- timing: events.json first, word timing as fallback ----------------
WORDS = [w for s in T['shots'] for w in s['words']]
kw = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
def Wd(p, n=0):
    ks = [kw(x) for x in p.split()]; c = 0
    for i in range(len(WORDS) - len(ks) + 1):
        if all(kw(WORDS[i + j]['text']) == k for j, k in enumerate(ks)):
            if c == n: return round(WORDS[i]['start'] * FPS)
            c += 1
    raise KeyError(p)
EJ = json.loads((R / 'events.json').read_text()) if (R / 'events.json').exists() else {'events': []}
EV = EJ['events']
def at(key, word=None, n=0):
    m = [e['frame'] for e in EV if key.lower() in e['event'].lower()]
    if len(m) > n: return m[n]
    if word: return Wd(word)
    raise KeyError(key)

# ---------------- clip loading / processing ----------------
_cache = {}
def load(name):
    if name not in _cache:
        x, sr = sf.read(S / f'{name}.wav', always_2d=True); assert sr == SR, name
        _cache[name] = x.mean(1).astype(np.float64)
    return _cache[name]
def shelf(x, db=-4., f0=5000.):
    """gentle high-shelf cut (RBJ biquad) for harsh sources"""
    Aa = 10 ** (db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / 2 * np.sqrt(2); c = np.cos(w)
    b = [Aa * ((Aa + 1) + (Aa - 1) * c + 2 * np.sqrt(Aa) * al), -2 * Aa * ((Aa - 1) + (Aa + 1) * c), Aa * ((Aa + 1) + (Aa - 1) * c - 2 * np.sqrt(Aa) * al)]
    a = [(Aa + 1) - (Aa - 1) * c + 2 * np.sqrt(Aa) * al, 2 * ((Aa - 1) - (Aa + 1) * c), (Aa + 1) - (Aa - 1) * c - 2 * np.sqrt(Aa) * al]
    return signal.lfilter(b, a, x)
def lowpass(x, f): return signal.sosfilt(signal.butter(2, f, fs=SR, output='sos'), x)
def cut(name, s=0., d=None, fi=.01, fo=.06, hs=-4., lp=None):
    x = load(name); i = int(s * SR); x = x[i:] if d is None else x[i:i + int(d * SR)]; x = x.copy()
    if hs: x = shelf(x, hs)
    if lp: x = lowpass(x, lp)
    a = min(len(x) // 3, int(fi * SR)); b = min(len(x) // 3, int(fo * SR))
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x
W4 = int(.4 * SR)
lev = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def peak_lev(x):
    if len(x) <= W4: return lev(x)
    return max(lev(x[i:i + W4]) for i in range(0, len(x) - W4, W4 // 4))
_vm = v.mean(1); _l = np.array([lev(_vm[i:i + W4]) for i in range(0, len(_vm) - W4, W4)]); VREF = float(np.median(_l[_l > _l.max() - 25]))

sfx = np.zeros((N, 2)); amb = np.zeros((N, 2)); cues = []; SIG = []  # SIG[k] = cue k's own signal, for isolated level checks
def put(buf, x, f, pan):
    i = int(f * SR / FPS)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; buf[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2) * np.sqrt(2); buf[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2) * np.sqrt(2)
def hit(f, name, s, d, rel, why, pan=0., **k):
    """one sound tied to a visible event; rel = loudest 0.4 s vs voice median (dB)"""
    f = int(round(f)); x = cut(name, s, d, **k); x = x * 10 ** ((VREF + rel - peak_lev(x)) / 20); put(sfx, x, f, pan)
    cues.append(dict(frame=f, time=round(f / FPS, 2), sound=name, start=s, dur=round(len(x) / SR, 2), rel=rel, why=why)); SIG.append(x)
def loop(name, s0, n, xf=.5, **k):
    seg = cut(name, s0, None, fi=.02, fo=.02, **k); out = np.zeros(n + len(seg)); p = 0; m = int(xf * SR); r = np.linspace(0, 1, m)
    while p < n:
        q = seg.copy(); q[:m] *= r; q[-m:] *= r[::-1]; out[p:p + len(q)] += q; p += len(q) - m
    return out[:n]
def bed(f0, f1, name, s0, rel, why, fade=.6, pan=0., **k):
    f0, f1 = int(f0), int(min(END, f1)); n = int((f1 - f0) / FPS * SR); x = loop(name, s0, n, **k)
    m = min(n // 3, int(fade * SR)); x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m)
    x = x * 10 ** ((VREF + rel - lev(x[m:-m] if n > 3 * m else x)) / 20); put(amb, x, f0, pan)
    cues.append(dict(frame=f0, end=f1, time=round(f0 / FPS, 2), sound=name, start=s0, dur=round(n / SR, 2), rel=rel, why=why, bed=True)); SIG.append(x)

SH = EJ.get('shots', {'stop': Wd('Look under') - 3, 'search': Wd('Hollow') - 3, 'hide': Wd('Red stars') - 3, 'garage': Wd('So switch') - 3, 'spot': Wd('Because one') - 3, 'poster': Wd('GTA 6 is')})

# ================= BEDS (ducked under the voice) =================
bed(0, SH['search'], 'mk-2930', 8, -29, 'city traffic ambience (boulevard)')
bed(SH['search'], SH['garage'] + 4, 'mk-2930', 30, -32, 'city traffic, quieter (dusk street / alley)')
bed(SH['spot'], END, 'mk-2930', 50, -30, 'city traffic (spotted street, poster)')
bed(0, SH['stop'], 'mk-361', 10, -30, 'downtown crowd murmur (boulevard)')
bed(SH['spot'], SH['poster'], 'mk-361', 60, -31, 'downtown crowd murmur (sidewalk cop)')
bed(0, SH['stop'] + 10, 'mk-1641', 0, -27, 'US police siren wail/yelp chasing (hook)', hs=-6)
bed(at('engine boost'), SH['stop'] - 4, 'fs-113205', 6, -29, 'sports-car engine under the chase')
bed(at('stars turn red', 'Red'), SH['garage'], 'mk-2700', 2, -29, 'police helicopter rotor overhead: the search', pan=-.3)
bed(at('sirens back on', 'chase'), END, 'fs-223824', 0, -28, 'sirens back on: wail + yelp (chase back)', hs=-6)

# ================= HITS (each tied to a visible event) =================
# hook / chase
hit(0, 'fs-614627', 12.4, 1.5, -12, 'tyre screech: getaway coupe fishtails', hs=-6)
hit(0, 'fs-159744', 15.0, 5.0, -14, 'cruiser siren passes the camera (real Doppler pass-by)', fi=.3, fo=1., hs=-6, pan=.3)
hit(at('WANTED pop'), 'mk-786', 1.2, 2.2, -21, 'HUD: WANTED + 3 stars, warning swell', fi=.25, fo=.6)
hit(at('engine boost'), 'fs-339703', 0.0, 3.0, -12, 'engine rev + acceleration: pulling away', fo=.5)
hit(at('orbit round') - 15, 'mk-1490', 0, 1.2, -17, 'transition whoosh: orbit to the front')
hit(at('4th star'), 'mk-1436', 0.0, .8, -17, 'CCTV servo whirr: camera snaps onto him')
hit(at('CCTV servo whirr x3'), 'mk-1436', 1.0, 1.3, -18, 'CCTV cameras swivel (servo)')
hit(at('phone camera shutter'), 'mk-1430', 0, .6, -14, 'witness phone camera shutter')
hit(at('clue badge pop (face)'), 'mk-2357', 0, .38, -18, 'HUD: clue badge pop')
# the meter
hit(at('stop at the red light') - 6, 'fs-233558', 0, 1.6, -10, 'tyre screech: stop at the red light', hs=-6)
hit(at('crane up to the meter') - 15, 'mk-1489', 0, 1.6, -19, 'whoosh: crane up to the meter')
hit(at('police radio'), 'fs-825989', 0, .36, -15, 'police radio squelch chirp (dispatch opens)')
hit(at('police radio') + 11, 'mk-2561', 0, 1.25, -21, 'radio static tail (no speech)', lp=6000)
for k, (key, nm) in enumerate([('CLUE ADDED card: FACE', 'face'), ('CLUE ADDED card: OUTFIT', 'outfit'), ('CLUE ADDED card: CAR', 'car'), ('CLUE ADDED card: CCTV', 'CCTV')]):
    hit(at(key, nm), 'mk-2354', 0, .6, -16, f'HUD: CLUE ADDED soft pop ({nm})')
hit(at('whip whoosh to the face') - 8, 'mk-1491', 0, .9, -20, 'whip whoosh to the face macro')
hit(at('camera lens zoom'), 'mk-1436', 2.2, 1.0, -17, 'CCTV lens zoom servo whirr')
hit(at('camera lens zoom') + 14, 'mk-1133', 0, .35, -14, 'CCTV camera shutter: caught')
# stars
hit(at('HUD star 1') - 8, 'mk-786', 0, 3.6, -16, 'warning swell as the six stars appear', fi=.2, fo=.8)
hit(at('police car skids in'), 'fs-71736', 5.6, 1.4, -13, 'police car skids in (tyres)', hs=-6)
hit(at('HUD star 6'), 'fs-157866', 0, 1.6, -15, 'sirens flare: yelp burst on star 6', fo=.4, hs=-6)
# hollow / red / hot
hit(at('to the dusk street') - 30, 'mk-1492', 0, 1.33, -17, 'transition whoosh to the dusk street')
hit(Wd('Hollow') + 3, 'mk-1107', 0, 1.6, -15, 'HUD: stars turn hollow, gentle chime')
hit(at('walkie-talkie') + 10, 'fs-825989', 0, .36, -17, 'walkie-talkie squelch')
hit(at('rolls into the alley'), 'fs-152660', 2.0, 3.5, -16, 'getaway car rolls into the alley', fi=.3, fo=.8)
hit(at('stars turn red', 'Red'), 'mk-2298', 0, 4.8, -22, 'HUD: red stars, low tense pulse', fi=.15, fo=1.2)
hit(at('CHASE ESCAPED'), 'mk-2867', 0, 1.3, -18, 'HUD: CHASE ESCAPED soft tone')
hit(at('engine off') + 10, 'mk-1564', 0, .7, -14, 'car door closes in the alley')
hit(at('patrol car passes') - 24, 'fs-159742', 19.0, 4.2, -14, 'patrol car passes the alley (siren Doppler)', fi=.4, fo=1., hs=-6, pan=-.4)
hit(at('crane up to the hot zone') - 15, 'mk-1489', 0, 1.6, -19, 'whoosh: crane up to the hot zone')
hit(at('hot zone alarm'), 'mk-2295', 0, 2.6, -20, 'HUD: hot zone, low pulse', fo=.8)
# garage quick-change
hit(at('spray paint burst') - 22, 'fs-707374', 0, 1.94, -14, 'spray can shake + hiss: new car colour', hs=-5)
hit(at('zip + cloth') - 37, 'mk-1898', 0, 1.75, -15, 'clothes swish: new outfit')
hit(at('disguise on') - 10, 'fs-334219', 0, 1.7, -18, 'cloth rustle: cap/glasses on')
hit(at('disguise on'), 'mk-2358', 0, .48, -18, 'HUD: disguise on, soft pop')
# spotted
hit(at('car rolls past the cop') - 6, 'fs-339700', 0, 1.75, -15, 'car rolls past the cop')
hit(at('double-take'), 'mk-2569', 0, 1.2, -15, 'HUD: RECOGNIZED tense tone')
hit(at('peel out') - 4, 'fs-233558', 0, 1.6, -12, 'police cars peel out (tyres)', hs=-6)
hit(at('peel out') + 6, 'fs-157866', 3.0, 1.5, -16, 'yelp: pursuit restarts', fo=.4, hs=-6)
hit(at('engine floors it'), 'fs-339703', 4.0, 3.0, -12, 'engine floors it', fo=.6)
hit(at('engine roar pulling away') + 8, 'mk-1538', .5, 3.0, -16, 'fast car drive-by: pulling away', fo=.8)
hit(at('COPS LOST'), 'mk-1107', 0, 1.6, -16, 'HUD: COPS LOST, stars blink out (chime)')
hit(at('passes the poster') - 10, 'fs-339700', 0, 1.75, -17, 'car passes the poster')
hit(at('face dissolves') - 30, 'mk-1492', 0, 1.33, -18, 'whoosh: face dissolves to ?')
hit(at('NO MATCH'), 'mk-2297', 0, .9, -12, 'NO MATCH stamp thud', fo=.5, lp=900)

# ================= MIX =================
e = signal.sosfiltfilt(signal.butter(2, 6, fs=SR, output='sos'), np.abs(v.mean(1))); duck = 1 - .5 * np.clip(e / (e.max() * .25), 0, 1)
ambd = amb * duck[:, None]; st = sfx + ambd; m = v + st
mono = st.mean(1)
print(f'voice median speaking level {VREF:.1f} dBFS (pre-normalisation)')
for c, x in zip(cues, SIG):
    i = int(c['frame'] * SR / FPS); x = x[:N - i]
    if c.get('bed'): x = x * duck[i:i + len(x)]
    seg = x if not c.get('bed') else x[int(.6 * SR):-int(.6 * SR)]; i0 = i if not c.get('bed') else i + int(.6 * SR)
    c['lev_vs_voice_db'] = round(float((peak_lev(seg) if not c.get('bed') else lev(seg)) - VREF), 1)   # this cue alone (beds: after ducking)
    k = int(np.argmax([lev(seg[q:q + W4]) for q in range(0, max(1, len(seg) - W4), W4 // 4)])) * (W4 // 4) if not c.get('bed') else 0
    vw = _vm[i0 + k:i0 + k + (W4 if not c.get('bed') else len(seg))]
    c['voice_in_window_db'] = round(float(lev(vw) - VREF), 1)   # voice level in that same window (very low = cue sits in a gap)
    c['cue_minus_voice_here_db'] = round(c['lev_vs_voice_db'] - c['voice_in_window_db'], 1)
for c in sorted(cues, key=lambda c: c['frame']):
    print(f"LEV {c['frame']:4d} {c['sound']:10s} {c['lev_vs_voice_db']:6.1f}  (voice here {c['voice_in_window_db']:6.1f})  {'BED ' if c.get('bed') else ''}{c['why']}")
nb = [c for c in cues if not c.get('bed')]
dens = [sum(1 for c in nb if w <= c['time'] < w + 10) for w in range(0, int(END / FPS), 5)]
sf.write(A / 'sfx-pro-stem.wav', st * .9 / max(1e-9, np.abs(st).max()), SR, subtype='PCM_24')
sf.write(A / '_pre.wav', m * .89 / np.abs(m).max(), SR, subtype='PCM_24')
def _I(path, af='anull'):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', af + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[0-9.inf]+) dBFS', o)[-1])
g = -14 - _I(A / '_pre.wav')[0]
for _ in range(4):
    af = f'volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=disabled'
    got = _I(A / '_pre.wav', af)[0]; g += -14 - got
    if abs(-14 - got) < .15: break
if (A / 'mix.wav').exists() and not (A / 'mix-v1.wav').exists(): shutil.copy2(A / 'mix.wav', A / 'mix-v1.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / '_pre.wav'), '-af', af, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', str(A / 'mix.wav')], check=True); (A / '_pre.wav').unlink()
I, TP = _I(A / 'mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix.wav'), '-t', '20', '-c:a', 'pcm_s24le', str(S / 'listen-20s.wav')], check=True)
(S / 'cues.json').write_text(json.dumps(sorted(cues, key=lambda c: c['frame']), indent=1, ensure_ascii=False))
L = [f'GTA6 Cops PRO mix listen-check  (voice median = 0 dB; hits target <= -8, beds -26..-33 before ducking)',
     f'integrated {I:.2f} LUFS, true peak {TP:.2f} dBTP, {len(nb)} hits + {len(cues) - len(nb)} beds over {END / FPS:.1f} s',
     'hits per 10 s window (step 5 s): ' + ' '.join(map(str, dens)), '',
     f"{'frame':>5} {'time':>6} {'sound':10} {'cue_vs_voiceref':>15} {'voice_here':>10} {'cue-voice_here':>14}  why"]
for c in sorted(cues, key=lambda c: c['frame']):
    L.append(f"{c['frame']:5d} {c['time']:6.2f} {c['sound']:10} {c['lev_vs_voice_db']:15.1f} {c['voice_in_window_db']:10.1f} {c['cue_minus_voice_here_db']:14.1f}  {'[bed] ' if c.get('bed') else ''}{c['why']}")
(S / 'listen-check.txt').write_text('\n'.join(L) + '\n')
print(f'LOUDNESS I={I:.2f} LUFS TP={TP:.2f} dBTP | {len(nb)} hits, {round(len(nb) / (END / FPS) * 10, 1)} per 10 s; window counts {dens}; loudest hit vs voice {max(c["lev_vs_voice_db"] for c in nb):.1f} dB')
