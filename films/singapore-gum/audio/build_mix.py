"""Singapore Gum SFX mix: owner's ElevenLabs voice (untouched, 1x) + licensed REAL recordings only
(Mixkit Sound Effects Free License, Freesound CC0). No synthesis, no music. Sources + licences: audio/LICENSES.md.
Modelled on films/gta6-cops/audio/build_pro.py.

Timing: every cue is keyed to a named event. If films/singapore-gum/events.json exists
({"events":[{"event": name, "frame": n}, ...]}) the frame of each named event (case-insensitive exact name) comes
from it; otherwise the defaults in DEFAULTS below are used. Bed boundaries are events too:
'bed train' (default 229), 'bed lobby' (366), 'bed shop 2' (453).
Levels are RELATIVE TO THE VOICE: hits are scaled so their loudest 0.4 s sits `rel` dB from the voice's median
speaking level; beds by their average, and are ducked ~6 dB under speech.
Writes audio/mix.wav (48 kHz stereo 24-bit, exactly END frames long, -14 LUFS via alimiter; voice-only original kept
as audio/mix-voice.wav), audio/sfx-stem.wav, audio/cues.json, audio/listen-check.txt; prints LEV lines + loudness.
Run from the repo root:
  python3 films/singapore-gum/audio/build_mix.py"""
import json, subprocess, re, shutil
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

A = Path(__file__).resolve().parent; R = A.parent; S = A / 'sfx'
SR = 48000; FPS = 30; T = json.loads((R / 'timing.json').read_text()); END = T['totalFrames']; N = END * SR // FPS
VOICE = A / 'voice.wav'
v, vsr = sf.read(VOICE, always_2d=True); assert vsr == SR
v = np.pad(v[:N], ((0, max(0, N - len(v))), (0, 0)))
if v.shape[1] == 1: v = np.repeat(v, 2, 1)

# ---------------- events: events.json first, defaults as fallback ----------------
DEFAULTS = {
    'drawer shut': 6, 'coin tap': 60, 'shutter down': 121, 'card flip': 155, 'tray set down': 212,
    'bed train': 229, 'gum stick': 245, 'door chime': 300, 'doors close': 310, 'doors jam': 322, 'doors reopen': 332,
    'train stop': 349, 'bed lobby': 366, 'button press': 409, 'sticky peel': 418, 'mail flap': 429,
    'envelope peel': 440, 'bed shop 2': 453, 'invoice unroll': 468, 'shutter latch': 531, 'drawer latch': 586,
    'step': 592, 'drawer open': 633, 'pack rustle': 713, 'pen scratch': 800, 'carton slide': 893,
    'hatch latch': 905, 'bag fold': 1020, 'wrapper crinkle': 1104, 'bin lid': 1140,
}
EJ = json.loads((R / 'events.json').read_text()) if (R / 'events.json').exists() else {'events': []}
EVJ = {e['event'].strip().lower(): int(e['frame']) for e in EJ.get('events', []) if 'event' in e and 'frame' in e}
SRC = {}
def at(key):
    k = key.lower()
    if k in EVJ: SRC[key] = 'events.json'; return EVJ[k]
    SRC[key] = 'default'; return DEFAULTS[k]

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
def highpass(x, f): return signal.sosfilt(signal.butter(2, f, fs=SR, output='sos', btype='high'), x)
def cut(name, s=0., d=None, fi=.01, fo=.06, hs=-4., lp=None, hp=None):
    x = load(name); i = int(s * SR); x = x[i:] if d is None else x[i:i + int(d * SR)]; x = x.copy()
    if hs: x = shelf(x, hs)
    if lp: x = lowpass(x, lp)
    if hp: x = highpass(x, hp)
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

sfx = np.zeros((N, 2)); amb = np.zeros((N, 2)); cues = []; SIG = []
def put(buf, x, i, pan):
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; buf[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2) * np.sqrt(2); buf[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2) * np.sqrt(2)
def hit(key, name, s, d, rel, why, lead=0., pan=0., **k):
    """one sound tied to a named picture event; `lead` = seconds of the clip before its sync point
    (so the transient lands on the event frame); rel = loudest 0.4 s vs voice median (dB)"""
    f = at(key); x = cut(name, s, d, **k); x = x * 10 ** ((VREF + rel - peak_lev(x)) / 20)
    i = int(round((f / FPS - lead) * SR)); put(sfx, x, i, pan)
    cues.append(dict(event=key, frame=f, src=SRC[key], time=round(f / FPS, 2), sound=name, start=s, lead=lead,
                     dur=round(len(x) / SR, 2), rel=rel, why=why, _i=i)); SIG.append(x)
def loop(name, s0, n, xf=.5, **k):
    seg = cut(name, s0, None, fi=.02, fo=.02, **k); out = np.zeros(n + len(seg)); p = 0; m = int(xf * SR); r = np.linspace(0, 1, m)
    while p < n:
        q = seg.copy(); q[:m] *= r; q[-m:] *= r[::-1]; out[p:p + len(q)] += q; p += len(q) - m
    return out[:n]
def bed(key, f0, f1, name, s0, rel, why, fade=.5, pan=0., **k):
    f0, f1 = int(f0), int(min(END, f1)); n = int((f1 - f0) / FPS * SR); x = loop(name, s0, n, **k)
    m = min(n // 3, int(fade * SR)); x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m)
    x = x * 10 ** ((VREF + rel - lev(x[m:-m] if n > 3 * m else x)) / 20); i = int(f0 * SR / FPS); put(amb, x, i, pan)
    cues.append(dict(event=key, frame=f0, end=f1, time=round(f0 / FPS, 2), sound=name, start=s0, dur=round(n / SR, 2),
                     rel=rel, why=why, bed=True, _i=i)); SIG.append(x)

# ================= BEDS (ducked under the voice) =================
TR, LO, SH2 = at('bed train'), at('bed lobby'), at('bed shop 2')
X = 6  # frames of overlap so bed changes crossfade instead of dropping out
bed('bed shop', 0, TR + X, 'mk-1837', 1, -30, 'shop: refrigerator hum room tone', hp=60)
bed('bed train', TR - X, LO + X, 'mk-1639', 2, -28, 'metro station / train ambience (no speech)', hp=40)
bed('bed lobby', LO - X, SH2 + X, 'mk-3199', 0, -31, 'quiet indoor lobby room tone')
bed('bed shop 2', SH2 - X, END, 'mk-1837', 12, -30, 'shop: refrigerator hum room tone (return)', hp=60)

# ================= HITS (each tied to a visible event) =================
hit('drawer shut', 'mk-1907', .7, 1.1, -16, 'wooden drawer slides shut', lead=.3)
hit('coin tap', 'fs-563265', 4.15, .6, -17, 'coin placed on the counter', lead=.18)
hit('shutter down', 'fs-335364', 7.6, 2.0, -18, 'small roller shutter rattles down, clunks shut', fi=.12, fo=.3)
hit('card flip', 'mk-1104', 0, .45, -18, 'card flip', lead=.12)
hit('tray set down', 'mk-3204', .03, .9, -16, 'plastic tray set on the counter', lead=.02, lp=6000)
hit('gum stick', 'mk-324', .03, 1.0, -18, 'sticky gum squish', lead=.03)
hit('door chime', 'mk-224', 0, 2.4, -21, 'generic 3-tone door chime (ascending triad)', fo=.8)
hit('doors close', 'mk-1638', 2.3, .38, -19, 'sliding door motor / slide closing', fi=.05, fo=.08)
hit('doors jam', 'mk-1638', 2.98, .55, -16, 'doors bump on the jam (soft thunk)', lead=.07, lp=2500)
hit('doors reopen', 'mk-1637', .2, 2.0, -19, 'sliding door motor: reopen', fo=.5)
hit('train stop', 'fs-705390', .25, 1.55, -19, 'air brake hiss / pneumatic release', fi=.03, fo=.6, hs=-6)
hit('button press', 'mk-1117', 0, .28, -18, 'button click', lead=.1)
hit('sticky peel', 'mk-3102', 1.3, .9, -18, 'sticky peel off the button')
hit('mail flap', 'fs-383804', 1.05, .7, -16, 'metal mailbox flap clack', lead=.15)
hit('envelope peel', 'mk-3100', .25, .8, -19, 'envelope flap peel')
hit('invoice unroll', 'mk-2383', 0, .9, -19, 'paper invoice unrolls', fo=.3)
hit('shutter latch', 'mk-2854', 0, .3, -17, 'shutter latch / padlock click')
hit('drawer latch', 'mk-2857', 0, .3, -19, 'small drawer latch click')
hit('step', 'fs-689125', 1.1, .45, -21, 'soft shoe step', lead=.1)
hit('drawer open', 'mk-1906', .3, 1.3, -17, 'drawer slides open', fo=.3)
hit('pack rustle', 'mk-2385', .35, 1.0, -20, 'small package rustle', fo=.3)
hit('pen scratch', 'mk-2370', 0, 1.7, -21, 'pen writing on paper', fo=.25)
hit('carton slide', 'fs-344432', 1.85, 1.4, -18, 'cardboard carton slides', fi=.05, fo=.3)
hit('hatch latch', 'mk-2858', 0, .45, -17, 'hatch latch', lead=.03)
hit('bag fold', 'mk-2996', 0, 1.0, -19, 'paper bag crinkle / fold', fo=.25)
hit('wrapper crinkle', 'fs-269338', .2, 1.3, -19, 'candy wrapper crinkle', fo=.3)
hit('bin lid', 'mk-486', .3, .37, -16, 'pedal bin lid clicks shut', lead=.05)

# ================= MIX =================
e = signal.sosfiltfilt(signal.butter(2, 6, fs=SR, output='sos'), np.abs(v.mean(1))); duck = 1 - .5 * np.clip(e / (e.max() * .25), 0, 1)
ambd = amb * duck[:, None]; st = sfx + ambd; m = v + st
print(f'voice median speaking level {VREF:.1f} dBFS (pre-normalisation); events from {"events.json" if EVJ else "defaults"}')
for c, x in zip(cues, SIG):
    i = c.pop('_i'); j = max(0, -i); i = max(0, i); x = x[j:][:N - i]
    if c.get('bed'):
        x = x * duck[i:i + len(x)]; q = int(.5 * SR); seg = x[q:-q]; i0 = i + q
        c['lev_vs_voice_db'] = round(float(lev(seg) - VREF), 1); vw = _vm[i0:i0 + len(seg)]
    else:
        c['lev_vs_voice_db'] = round(float(peak_lev(x) - VREF), 1)
        k = int(np.argmax([lev(x[q:q + W4]) for q in range(0, max(1, len(x) - W4), W4 // 4)])) * (W4 // 4)
        vw = _vm[i + k:i + k + W4]
    c['voice_in_window_db'] = round(float(lev(vw) - VREF), 1)
    c['cue_minus_voice_here_db'] = round(c['lev_vs_voice_db'] - c['voice_in_window_db'], 1)
nb = [c for c in cues if not c.get('bed')]
for c in sorted(cues, key=lambda c: c['frame']):
    print(f"LEV {c['frame']:4d} {c['sound']:10s} {c['lev_vs_voice_db']:6.1f}  (voice here {c['voice_in_window_db']:6.1f})  {'BED ' if c.get('bed') else ''}{c['event']}: {c['why']}")
dens = [sum(1 for c in nb if w <= c['time'] < w + 10) for w in range(0, int(END / FPS), 5)]
sf.write(A / 'sfx-stem.wav', st * .9 / max(1e-9, np.abs(st).max()), SR, subtype='PCM_24')
sf.write(A / '_pre.wav', m * .89 / np.abs(m).max(), SR, subtype='PCM_24')
def _I(path, af='anull'):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', af + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[0-9.inf]+) dBFS', o)[-1])
g = -14 - _I(A / '_pre.wav')[0]
for _ in range(5):
    af = f'volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=disabled'
    got = _I(A / '_pre.wav', af)[0]; g += -14 - got
    if abs(-14 - got) < .15: break
if (A / 'mix.wav').exists() and not (A / 'mix-voice.wav').exists(): shutil.copy2(A / 'mix.wav', A / 'mix-voice.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / '_pre.wav'), '-af', af + f',apad,atrim=end_sample={N}', '-ar', '48000', '-ac', '2',
                '-c:a', 'pcm_s24le', str(A / 'mix.wav')], check=True); (A / '_pre.wav').unlink()
I, TP = _I(A / 'mix.wav'); nsmp = sf.info(A / 'mix.wav').frames
(A / 'cues.json').write_text(json.dumps(dict(voice_ref_dbfs=round(VREF, 1), events_source='events.json' if EVJ else 'defaults',
                                             cues=sorted(cues, key=lambda c: c['frame'])), indent=1, ensure_ascii=False))
L = [f'Singapore Gum SFX listen-check  (voice median = 0 dB; hits target -12..-21, beds -27..-32 before ducking)',
     f'integrated {I:.2f} LUFS, true peak {TP:.2f} dBTP, length {nsmp} samples = {nsmp / SR:.4f} s (target {N}), {len(nb)} hits + {len(cues) - len(nb)} beds',
     'hits per 10 s window (step 5 s): ' + ' '.join(map(str, dens)), '',
     f"{'frame':>5} {'time':>6} {'src':>11} {'sound':10} {'cue_vs_vref':>11} {'voice_here':>10} {'cue-voice_here':>14}  event: why"]
for c in sorted(cues, key=lambda c: c['frame']):
    L.append(f"{c['frame']:5d} {c['time']:6.2f} {c.get('src', '-'):>11} {c['sound']:10} {c['lev_vs_voice_db']:11.1f} {c['voice_in_window_db']:10.1f} {c['cue_minus_voice_here_db']:14.1f}  {'[bed] ' if c.get('bed') else ''}{c['event']}: {c['why']}")
(A / 'listen-check.txt').write_text('\n'.join(L) + '\n')
assert nsmp == N, (nsmp, N)
print(f'LOUDNESS I={I:.2f} LUFS TP={TP:.2f} dBTP | length {nsmp / SR:.4f} s | {len(nb)} hits; window counts {dens}; loudest hit vs voice {max(c["lev_vs_voice_db"] for c in nb):.1f} dB')
