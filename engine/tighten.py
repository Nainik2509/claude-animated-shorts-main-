"""Shorten the silent gaps in a film's narration and re-time its words.

Usage: python3 engine/tighten.py films/<name>

Reads  <film>/audio/voice.mp3 and words.json.
Writes <film>/audio/voice.wav (48 kHz stereo) and words-tight.json.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

RATE = 48000
HOP = RATE // 100              # analysis step: 10 ms
MIN_GAP = 25                   # trim gaps of at least 0.25 s ...
KEPT_GAP = 16                  # ... down to 0.16 s
WORD_MARGIN = 0.03             # seconds; never cut this deep inside a word
SILENCE_RATIO = 0.018          # of the loudest 10 ms block
SILENCE_FLOOR = 0.0015


def load_mono(path):
    raw = subprocess.run(
        ['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, 'float32').copy()


def find_cuts(samples, words):
    """Return (start, end) block ranges to remove: long silences that fall between words."""
    blocks = len(samples) // HOP
    loudness = np.sqrt((samples[:blocks * HOP].reshape(blocks, HOP) ** 2).mean(1))
    silent = loudness < max(loudness.max() * SILENCE_RATIO, SILENCE_FLOOR)

    cuts = []
    i = 0
    while i < blocks:
        if not silent[i]:
            i += 1
            continue
        j = i
        while j < blocks and silent[j]:
            j += 1
        start, end = i / 100, j / 100
        inside_word = any(w['start'] + WORD_MARGIN < start and end < w['end'] - WORD_MARGIN for w in words)
        is_edge = i == 0 or j == blocks
        if j - i >= MIN_GAP and not inside_word and not is_edge:
            cuts.append((i + KEPT_GAP // 2, j - KEPT_GAP // 2))
        i = j
    return cuts


def shift_time(seconds, cuts):
    """Map a time in the original audio to the same moment after the cuts."""
    block = seconds * 100
    removed = sum(min(block, end) - start for start, end in cuts if block > start)
    return round(seconds - removed / 100, 3)


def apply_cuts(samples, cuts):
    pieces = []
    previous = 0
    for start, end in cuts:
        pieces.append(samples[previous * HOP:start * HOP])
        previous = end
    pieces.append(samples[previous * HOP:])
    return np.concatenate(pieces)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    film = Path(sys.argv[1])
    audio = film / 'audio'
    samples = load_mono(audio / 'voice.mp3')
    words = json.loads((audio / 'words.json').read_text())

    cuts = find_cuts(samples, words)
    tight = apply_cuts(samples, cuts)
    timed = [{'text': w['text'], 'start': shift_time(w['start'], cuts), 'end': shift_time(w['end'], cuts)}
             for w in words]

    with open(audio / 'words-tight.json', 'w') as out:
        json.dump(timed, out, ensure_ascii=False, indent=1)
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', 'pipe:0',
         '-c:a', 'pcm_s24le', str(audio / 'voice.wav')],
        input=np.stack([tight, tight], 1).astype('float32').tobytes(), check=True,
    )
    print(film.name, 'seconds', round(len(tight) / RATE, 2), 'cuts', len(cuts), 'last word end', timed[-1]['end'])


if __name__ == '__main__':
    main()
