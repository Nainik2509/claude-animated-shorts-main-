#!/usr/bin/env python3
"""Batch 7 word-locked recording-only mix. Run with the vee-yt-pipeline Python.

Adapted from films/gta6-cops/audio/build_pro.py: individual voice-relative
levels, speech-ducked beds, gentle high-shelf cuts, volume + alimiter mastering.
Only writes mix.wav, cues-codex.json, LICENSES.md and ../title-description.txt.
No downloads, stems, temporary files, voice edits, synthesis or bytecode caches.
--check-plan validates word anchors, licence coverage and cue density read-only.
"""

import sys
sys.dont_write_bytecode = True

import argparse
import hashlib
import importlib.util
import io
import json
import math
import re
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

A = Path(__file__).resolve().parent
FILM = A.parent
REPO = FILM.parents[1]
PRO = REPO / 'films/gta6-cops/audio/sfx-pro'
BSB = REPO / 'assets/sfx'
SR, FPS = 48000, 30
WIN, HOP = round(.4 * SR), round(.1 * SR)
LEGACY_MARKER = '\n## Earlier mix provenance (preserved)\n\n'

spec = importlib.util.spec_from_file_location('batch7_dsp', REPO / 'templates/audio/dsp.py')
dsp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dsp)


def H(line, word, sound, start, dur, level, action, **options):
    return dict(line=line, word=word, sound=sound, start=start, dur=dur,
                level=level, action=action, kind='hit', **options)


def B(line, word, end, sound, start, level, action, **options):
    """end is another (line, phrase) word anchor, or None for the voice end.

    level is the measured bed RMS under active speech, AFTER up to 6 dB ducking.
    """
    return dict(line=line, word=word, end=end, sound=sound, start=start,
                level=level, action=action, kind='bed', **options)


def db(x):
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-15))


def peak_window(x):
    if len(x) <= WIN:
        return db(x), 0
    starts = np.unique(np.r_[np.arange(0, len(x) - WIN + 1, HOP), len(x) - WIN])
    energy = np.r_[0., np.cumsum(x * x)]
    power = np.maximum(0, (energy[starts + WIN] - energy[starts]) / WIN)
    k = int(np.argmax(power))
    return float(10 * np.log10(power[k] + 1e-30)), int(starts[k])


def key(text):
    return re.sub(r'[^a-z0-9]', '', text.lower())


def frame_at(seconds):
    # Half-up matches the picture board (e.g. mom at 2.75 s -> frame 83).
    return int(math.floor(seconds * FPS + .5 + 1e-9))


def source_path(name):
    if re.fullmatch(r'(?:mk|fs)-\d+', name):
        return PRO / (name + '.wav')
    if re.fullmatch(r'\d{4}', name):
        return BSB / (name + '.mp3')
    raise ValueError(f'Not an allowed recorded source: {name}')


def check_licences(names):
    pro_text = (PRO / 'LICENSES.md').read_text()
    bsb_text = (BSB / 'LICENSE.txt').read_text()
    for name in names:
        assert source_path(name).is_file(), name
        if name.startswith(('mk-', 'fs-')):
            assert f'| {name}.wav |' in pro_text, f'Missing licence row: {name}'
        else:
            assert re.search(rf'\b{name}\b', bsb_text), f'Missing CC0 entry: {name}'


def prepare():
    timing = json.loads((FILM / 'timing.json').read_text())
    script = json.loads((FILM / 'script.json').read_text())
    board = (FILM / 'review/action-board.md').read_text()
    assert timing['fps'] == FPS
    info = sf.info(A / 'voice.wav')
    assert info.samplerate == SR and info.channels == 2, info
    assert abs(timing['duration'] - info.duration) <= 1 / FPS
    shots = {int(sh['id']): sh for sh in timing['shots']}

    def anchor(line, phrase, occurrence=0):
        words = shots[line]['words']
        parts = [key(w) for w in phrase.split()]
        matches = [i for i in range(len(words) - len(parts) + 1)
                   if [key(w['text']) for w in words[i:i + len(parts)]] == parts]
        if len(matches) <= occurrence:
            raise ValueError(f'{FILM.name} L{line}: missing word {phrase!r} #{occurrence}')
        i = matches[occurrence]
        w = words[i]
        return dict(line=line, word=w['text'], phrase=phrase, word_index=i,
                    word_start_sec=w['start'], frame=frame_at(w['start']))

    prepared = []
    for event in PLAN:
        assert f'L{event["line"]} ' in board
        assert script[str(event['line'])] == shots[event['line']]['text']
        c = dict(event)
        c.update(anchor(c['line'], c['word'], c.get('occurrence', 0)))
        c['sample'] = c['frame'] * SR // FPS
        assert 0 <= c['sample'] < info.frames
        if c['kind'] == 'bed':
            end_anchor = anchor(*c['end']) if c['end'] is not None else None
            c['end_sample'] = min(info.frames, end_anchor['frame'] * SR // FPS) if end_anchor else info.frames
            c['end_anchor'] = end_anchor
            assert c['end_sample'] > c['sample']
            assert -33 <= c['level'] <= -27
        else:
            assert c['level'] <= -10, 'Hits must sit at least 10 dB below voice reference'
        prepared.append(c)
    prepared.sort(key=lambda c: (c['frame'], c['kind'] != 'bed'))
    check_licences({c['sound'] for c in prepared})
    hits = [c for c in prepared if c['kind'] == 'hit']
    density = len(hits) / info.duration * 10
    windows = [dict(start_sec=t, hits=sum(t <= c['frame'] / FPS < t + 10 for c in hits))
               for t in range(math.floor(info.duration - 10) + 1)]
    assert 6 <= density <= 12, (FILM.name, density)
    assert all(6 <= w['hits'] <= 12 for w in windows), (FILM.name, windows)
    hashes = {p: hashlib.sha256((FILM / p).read_bytes()).hexdigest()
              for p in ['audio/voice.wav', 'script.json', 'timing.json', 'review/action-board.md']}
    return prepared, info, hashes, density, windows


_cache = {}


def load(name):
    if name not in _cache:
        path = source_path(name)
        if path.suffix == '.wav':
            data, rate = sf.read(path, always_2d=True)
            assert rate == SR
            mono = data.mean(axis=1)
        else:
            p = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
                                '-ac', '1', '-ar', str(SR), '-f', 'f32le', 'pipe:1'],
                               capture_output=True, check=True)
            mono = np.frombuffer(p.stdout, '<f4').astype(np.float64)
        assert len(mono) and np.isfinite(mono).all(), name
        _cache[name] = mono
    return _cache[name]


def fades(x, fin, fout):
    a, b = min(len(x) // 3, round(fin * SR)), min(len(x) // 3, round(fout * SR))
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def clip(c, bed=False):
    raw = load(c['sound'])
    speed = c.get('speed', 1.)
    start = round(c['start'] * SR)
    n = min(len(raw) - start, round(c.get('cycle', 8.) * SR)) if bed else round(c['dur'] * speed * SR)
    assert 0 <= start < len(raw) and n > 0 and start + n <= len(raw), (c['sound'], c['start'], n / SR, len(raw) / SR)
    x = raw[start:start + n].copy()
    if not bed:
        # Align the first recorded movement/transient to the word, not leading silence.
        active = np.flatnonzero(np.abs(x) > max(np.abs(x).max() * .025, 1e-7))
        assert len(active), f'Silent source cut: {c}'
        lead = max(0, int(active[0]) - round(.002 * SR))
        start += lead
        x = x[lead:]
    if speed != 1:
        ratio = Fraction(str(speed)).limit_denominator(100)
        x = signal.resample_poly(x, ratio.denominator, ratio.numerator)
    x = signal.sosfilt(signal.butter(2, c.get('hp', 65), 'highpass', fs=SR, output='sos'), x)
    x = dsp.shelf(x, 5000, c.get('hs', -5.))
    if c.get('lp'):
        x = signal.sosfilt(signal.butter(2, c['lp'], fs=SR, output='sos'), x)
    return fades(x, c.get('fi', .008), c.get('fo', .07)), start / SR


def loop_segment(seg, n):
    if len(seg) >= n:
        return seg[:n].copy()
    overlap = min(round(.35 * SR), len(seg) // 4)
    segment = seg.copy()
    segment[:overlap] *= np.linspace(0, 1, overlap)
    segment[-overlap:] *= np.linspace(1, 0, overlap)
    out = np.zeros(n + len(seg))
    for pos in range(0, n, len(seg) - overlap):
        out[pos:pos + len(seg)] += segment
    return out[:n]


def measure_ffmpeg(path):
    p = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', str(path),
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, check=True)
    loudness = re.findall(r'I:\s+(-?[0-9.]+) LUFS', p.stderr)
    peaks = re.findall(r'Peak:\s+(-?[0-9.]+) dBFS', p.stderr)
    assert loudness and peaks, p.stderr[-2000:]
    return float(loudness[-1]), float(peaks[-1])


def master(mix):
    """No loudnorm/AGC: one common gain, oversampled lookahead peak limiting.

    latency=1 compensates the 3 ms lookahead so word sync stays sample-aligned.
    The 192 kHz limiter and -1.94 dB ceiling reserve intersample-peak headroom.
    """
    raw = mix.astype('<f4').tobytes()
    gain = -14 - dsp.integrated(mix.T)
    result = None
    for _ in range(6):
        af = (f'aresample=192000,volume={gain:.8f}dB,'
              'alimiter=limit=0.8:attack=3:release=60:level=disabled:latency=1,'
              f'aresample={SR},apad=whole_len={len(mix)},atrim=end_sample={len(mix)}')
        p = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'f32le',
                            '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-af', af,
                            '-f', 'f32le', 'pipe:1'], input=raw, capture_output=True, check=True)
        result = np.frombuffer(p.stdout, '<f4').reshape(-1, 2).astype(np.float64)
        assert result.shape == mix.shape
        error = -14 - dsp.integrated(result.T)
        if abs(error) < .015:
            break
        gain += error
    # Quantize in memory and measure exactly the PCM bytes that will be delivered.
    wav = io.BytesIO()
    sf.write(wav, result, SR, format='WAV', subtype='PCM_24')
    wav.seek(0)
    pcm, rate = sf.read(wav, always_2d=True)
    loudness, peak = float(dsp.integrated(pcm.T)), float(dsp.true_peak(pcm.T))
    assert pcm.shape == mix.shape and rate == SR and np.isfinite(pcm).all()
    assert abs(loudness + 14) <= .05, loudness
    assert peak <= -1.5, peak
    return wav.getvalue(), loudness, peak, gain, af


def licence_text(cues, hashes, metrics):
    existing_path = A / 'LICENSES.md'
    old = existing_path.read_text() if existing_path.exists() else ''
    legacy = (old.split(LEGACY_MARKER, 1)[1] if LEGACY_MARKER in old
              else old if old and not old.startswith('# Codex audio mix:') else '')
    names = sorted({c['sound'].rsplit('.', 1)[0] for c in cues})
    pro = (PRO / 'LICENSES.md').read_text().splitlines()
    bsb = (BSB / 'LICENSE.txt').read_text().splitlines()
    lines = [f'# Codex audio mix: {FILM.name}', '',
             'Uses only existing recordings in `films/gta6-cops/audio/sfx-pro/` and '
             '`assets/sfx/`. No downloads, synthesised tones, music, '
             'game audio or copies of raw assets. The voice remains the owner-supplied `voice.wav`.', '',
             '## Licence lines copied from the local source manifests', '',
             'Source: `films/gta6-cops/audio/sfx-pro/LICENSES.md`. Its verification date '
             'is retained below; no new online licence check is claimed.', '']
    for prefix, label in [('fs-', '- **Freesound CC0**'), ('mk-', '- **Mixkit Sound Effects Free License**')]:
        if any(n.startswith(prefix) for n in names):
            lines += [next(x for x in pro if x.startswith(label)), '']
    if any(n.startswith(('mk-', 'fs-')) for n in names):
        lines += ['Original source rows (the original "used for" column describes the GTA6 mix):', '',
                  '| file | title | author | source page | licence | used for | checked |',
                  '|---|---|---|---|---|---|---|']
        lines += [next(x for x in pro if x.startswith(f'| {n}.wav |'))
                  for n in names if n.startswith(('mk-', 'fs-'))]
    bsb_names = [n for n in names if n.isdigit()]
    if bsb_names:
        lines += ['', 'Source: `assets/sfx/LICENSE.txt` (verbatim relevant lines):', '']
        lines += ['> ' + x for x in bsb[:4]]
        lines += ['> ' + x for x in bsb[4:]
                  if not x.startswith('Own synthesized') and any(re.search(rf'\b{n}\b', x) for n in bsb_names)]
    lines += ['', '## Uses in this mix', '', '| Recording | Audible action / treatment |', '|---|---|']
    for name in names:
        uses = list(dict.fromkeys(c['action'] for c in cues if c['sound'].rsplit('.', 1)[0] == name))
        lines.append(f'| `{source_path(name).relative_to(REPO)}` | ' + '; '.join(uses) + ' |')
    lines += ['', 'Exact trims, playback-rate changes, filters, pans and measured voice-relative '
              'levels are in `cues-codex.json`. Foley substitutes are described as such; '
              'pitching a recorded pop does not synthesise a new tone.', '',
              '## Build and verification', '',
              f'- {metrics["hits"]} hits + {metrics["beds"]} beds; {metrics["density"]:.2f} hits per 10 s.',
              f'- {metrics["samples"]} samples/channel, 48 kHz stereo PCM 24-bit; exactly the voice length.',
              f'- BS.1770 integrated loudness {metrics["lufs"]:.3f} LUFS; 4x true peak {metrics["peak"]:.3f} dBTP.',
              f'- Independent FFmpeg EBU R128: {metrics["ff_lufs"]:.1f} LUFS, {metrics["ff_peak"]:.1f} dBTP.',
              f'- Master common gain {metrics["gain"]:.4f} dB; volume + 192 kHz alimiter, automatic gain disabled, latency compensated.',
              f'- Voice median speaking reference {metrics["voice_ref"]:.3f} dBFS. Hit levels measure the loudest 400 ms (whole clip if shorter); bed levels measure RMS during speech after ducking. All cue levels precede the common master gain.',
              '- Review method: manual script/word/action-board mapping plus automated source licence, '
              'cue density, per-cue level, loudness, true-peak, unchanged-input hash and exact-duration checks. '
              'No listening audition, finished-picture sync review or external model review is claimed.',
              '', 'Input SHA-256 at build time:', '']
    lines += [f'- `{path}`: `{digest}`' for path, digest in hashes.items()]
    result = '\n'.join(lines).rstrip() + '\n'
    if legacy:
        result += LEGACY_MARKER + legacy.rstrip() + '\n'
    return result


def main(check_plan=False):
    prepared, info, hashes, density, windows = prepare()
    hits = sum(c['kind'] == 'hit' for c in prepared)
    if check_plan:
        print(f'{FILM.name}: {hits} hits + {len(prepared) - hits} beds; {density:.2f}/10s; '
              f'full 10s windows {min(w["hits"] for w in windows)}..{max(w["hits"] for w in windows)}; {TITLE}')
        return
    voice, _ = sf.read(A / 'voice.wav', always_2d=True)
    mono = voice.mean(axis=1)
    levels = np.array([db(mono[i:i + WIN]) for i in range(0, len(mono) - WIN + 1, WIN)])
    voice_ref = float(np.median(levels[levels > levels.max() - 25]))
    envelope = np.maximum(0, signal.sosfiltfilt(signal.butter(2, 6, fs=SR, output='sos'), np.abs(mono)))
    threshold = max(np.percentile(envelope, 75) * .32, 1e-8)
    speaking = envelope >= threshold
    duck = 1 - .5 * np.clip(envelope / threshold, 0, 1)
    sfx, ambience = np.zeros_like(voice), np.zeros_like(voice)
    cues = []
    print(f'{FILM.name}: voice speaking reference {voice_ref:.2f} dBFS', flush=True)
    for c in prepared:
        is_bed = c['kind'] == 'bed'
        x, source_start = clip(c, is_bed)
        i = c['sample']
        if is_bed:
            n = c['end_sample'] - i
            x = fades(loop_segment(x, n), .35, .4)
            x *= duck[i:i + n]
            mask = speaking[i:i + n].copy()
            edge = min(n // 4, round(.4 * SR))
            mask[:edge] = False
            mask[-edge:] = False
            measure = x[mask] if mask.any() else x
            x *= 10 ** ((voice_ref + c['level'] - db(measure)) / 20)
            measured = db(x[mask] if mask.any() else x)
            voice_here = db(mono[i:i + n][mask] if mask.any() else mono[i:i + n])
        else:
            x = x[:len(voice) - i]
            x *= 10 ** ((voice_ref + c['level'] - peak_window(x)[0]) / 20)
            measured, peak_start = peak_window(x)
            voice_here = db(mono[i + peak_start:i + peak_start + min(WIN, len(x))])
        pan = c.get('pan', 0.)
        assert -.6 <= pan <= .6
        stereo = x[:, None] * np.array([np.sqrt(1 - pan), np.sqrt(1 + pan)])
        (ambience if is_bed else sfx)[i:i + len(x)] += stereo
        cue = {k: c[k] for k in ['line', 'word', 'phrase', 'word_index', 'word_start_sec', 'frame', 'kind', 'action']}
        cue.update(time_sec=round(i / SR, 6), sample=i,
                   sound=source_path(c['sound']).name,
                   source=str(source_path(c['sound']).relative_to(REPO)),
                   level=round(measured - voice_ref, 3), level_unit='dB relative to median speaking voice',
                   target_level_db=c['level'], voice_reference_dbfs=round(voice_ref, 3),
                   voice_in_window_dbfs=round(voice_here, 3), cue_minus_voice_here_db=round(measured - voice_here, 3),
                   duration_sec=round(len(x) / SR, 6), source_start_sec=round(source_start, 6),
                   requested_source_start_sec=c['start'], pan=pan,
                   processing=dict(playback_speed=c.get('speed', 1.), high_shelf_db=c.get('hs', -5.),
                                   high_shelf_hz=5000, high_pass_hz=c.get('hp', 65), low_pass_hz=c.get('lp'),
                                   attack_fade_sec=c.get('fi', .008), tail_fade_sec=c.get('fo', .07)))
        if is_bed:
            cue.update(end_sample=c['end_sample'], end_anchor=c['end_anchor'],
                       speech_duck_db=-6.0206, loop_crossfade_sec=.35,
                       bed_fade_in_sec=.35, bed_fade_out_sec=.4,
                       level_measurement='RMS during active speech, after ducking')
        else:
            cue['level_measurement'] = 'loudest 400 ms; whole cue for shorter recordings'
        cues.append(cue)
        print(f'LEV L{c["line"]:02d} f{c["frame"]:04d} {cue["word"]:15s} '
              f'{cue["sound"]:16s} {cue["level"]:6.1f} dB vs voice '
              f'[{c["kind"]}] {c["action"]}', flush=True)
    wav, loudness, peak, gain, af = master(voice + sfx + ambience)
    for path, digest in hashes.items():
        assert hashlib.sha256((FILM / path).read_bytes()).hexdigest() == digest, f'Input changed during build: {path}'
    (A / 'mix.wav').write_bytes(wav)
    ff_lufs, ff_peak = measure_ffmpeg(A / 'mix.wav')
    assert abs(ff_lufs + 14) <= .1 and ff_peak <= -1.5, (ff_lufs, ff_peak)
    out_info = sf.info(A / 'mix.wav')
    assert out_info.frames == info.frames and out_info.samplerate == SR and out_info.channels == 2
    metrics = dict(hits=hits, beds=len(cues) - hits, density=density, samples=info.frames,
                   lufs=loudness, peak=peak, ff_lufs=ff_lufs, ff_peak=ff_peak,
                   gain=gain, voice_ref=voice_ref, master_filter=af)
    (A / 'cues-codex.json').write_text(json.dumps(cues, indent=2, ensure_ascii=False) + '\n')
    (A / 'LICENSES.md').write_text(licence_text(cues, hashes, metrics))
    (FILM / 'title-description.txt').write_text(TITLE + '\n\n' + DESCRIPTION + '\n\n' + HASHTAGS + '\n')
    print(f'SUMMARY {FILM.name}: {len(cues)} cues ({hits} hits + {len(cues)-hits} beds), '
          f'{loudness:.3f} LUFS, {peak:.3f} dBTP; {TITLE}', flush=True)


# FILM-SPECIFIC PLAN
TITLE = 'Even Guinea Pigs Get Matchmakers in Switzerland'
DESCRIPTION = ('Guinea pigs need company, and Switzerland\'s social-housing rule creates a problem when one loses its companion. '
               'A matching service helps lonely guinea pigs find new friends, leading to a familiar joke about human loneliness.')
HASHTAGS = '#stickytales #Switzerland #GuineaPigs #AnimalStories #AnimatedShorts'
PLAN = [
    B(1, 'In', (4, 'The'), '2118', 1., -30, 'Quiet living-room room tone beside the habitat', lp=800),
    B(4, 'The', (5, 'And'), '2118', 2., -31, 'Animal-care shop room tone', lp=1100),
    B(4, 'goldfish', (5, 'And'), '0491', .4, -29, 'Recorded water-bubble foley for the aquarium filter', lp=1700, cycle=5.),
    B(5, 'And', (8, 'So'), '2118', .5, -31, 'Gentle home room tone through the loss and care decision', lp=700),
    B(8, 'So', (9, 'In'), '2118', 1.5, -30, 'Matching-counter room tone', lp=1100),
    B(9, 'In', None, '2118', 1., -30, 'Home room tone around the matched pair and human friends', lp=850),
    H(1, 'In', 'fs-334219', .1, .6, -24, 'Soft recorded rustle foley for hay at the empty feeding spot', lp=4500),
    H(1, 'owning', '2452', .1, .35, -23, 'Second carrier is set beside the habitat', lp=1700),
    H(1, 'illegal', '2797', .3, .5, -23, 'Owner lifts the social-housing care card'),
    H(1, 'two', '0648', .18, .35, -20, 'Carrier latch opens for the second guinea pig', lp=3800),
    H(2, 'guinea', '1074', .15, .23, -24, 'Cute animal squeak from a pitched soft recorded mouth pop', speed=1.3, lp=4600, pan=-.15),
    H(2, 'social', '1074', 2.81, .23, -25, 'Companion replies with a different pitched soft pop', speed=1.2, lp=4400, pan=.15),
    H(2, 'animals', 'fs-334219', .8, .5, -25, 'Quiet hay-chewing and bedding rustle foley'),
    H(3, 'stressed', 'fs-334219', .2, .6, -25, 'Small paws move through bedding in the alone comparison'),
    H(3, 'law', '2797', .7, .5, -23, 'Owner reads and turns the care card'),
    H(3, 'alone', '0303', .1, .6, -23, 'Habitat divider slides aside', lp=2900),
    H(4, 'birds', 'mk-1898', .1, .55, -23, 'Recorded fabric-flutter foley for the birds changing perch', lp=4500),
    H(4, 'goldfish', '3205', .2, .45, -24, 'Aquarium viewing-panel hinge opens', lp=2800),
    H(5, 'And', '2797', .3, .55, -22, 'Calendar turns to a later date'),
    H(5, 'funny', '1489', .1, .23, -25, 'Hay scoop gently contacts the unused feeding bowl', lp=2100),
    H(6, 'dies', '1489', .3, .25, -25, 'Memorial photo frame is placed gently on the shelf', lp=1800),
    H(6, 'problem', 'fs-334219', .9, .45, -26, 'Survivor noses the empty hide with soft bedding movement'),
    H(7, 'survivor', '2797', .2, .55, -23, 'Owner opens the companion-service leaflet'),
    H(7, 'alone', '0648', .18, .35, -23, 'Carrier handle and latch are checked', lp=3300),
    H(8, 'service', '2797', .7, .55, -22, 'Survivor profile card is placed on the matching counter'),
    H(8, 'matches', '2797', .25, .6, -21, 'Candidate profile cards slide beside the survivor photo'),
    H(8, 'new', '0648', .18, .35, -20, 'Introduction-pen carrier latch opens', lp=3800),
    H(8, 'friends', '1074', 4.29, .25, -23, 'New companion gives a cute pitched recorded-pop squeak', speed=1.25, lp=4500),
    H(8, 'dating app', '2797', .8, .55, -22, 'Matched paper profiles slide into their sleeve'),
    H(9, 'Switzerland', '3205', .2, .4, -23, 'Transport-carrier door opens back at home', lp=3000),
    H(9, 'loneliness', 'fs-334219', .1, .6, -25, 'Two hay portions and bedding shift under the worker hands'),
    H(9, 'seriously', '2797', .4, .35, -25, 'Paper-friction foley for the care-sheet pencil tick', hp=700, lp=4300),
    H(10, 'Maybe', 'fs-334219', .8, .45, -26, 'Contented pair keep nibbling hay beside the human table'),
    H(10, 'ours', '0194', 3., .3, -24, 'Soft small-metal contact foley for the lonely mug toast', lp=2900),
    H(11, 'Send', '1489', .1, .23, -25, 'Phone case is handled for the earnest buddy-profile pose', lp=1700),
    H(11, "who'd", '0303', .1, .6, -23, 'Human friend slides out the empty chair', lp=2800),
    H(11, 'friend', '0194', 3.6, .3, -24, 'Softened mug set-down foley as the friend joins him', lp=2900),
]

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-plan', action='store_true')
    main(parser.parse_args().check_plan)
