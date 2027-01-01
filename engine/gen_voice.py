"""Generate narration and word timings with edge-tts.

Run inside a film's audio folder, which holds script.txt:
    python3 ../../../engine/gen_voice.py en-US-BrianMultilingualNeural +8%

Writes voice.mp3 and words.json. Next step: engine/tighten.py.
"""
import asyncio
import json
import sys
from pathlib import Path

import edge_tts

TICKS_PER_SECOND = 1e7  # edge-tts reports times in 100 ns ticks


async def main(voice, rate):
    lines = Path('script.txt').read_text().splitlines()
    text = ' '.join(line.strip() for line in lines if line.strip())

    words, audio = [], bytearray()
    stream = edge_tts.Communicate(text, voice, rate=rate, boundary='WordBoundary').stream()
    async for chunk in stream:
        if chunk['type'] == 'audio':
            audio += chunk['data']
        elif chunk['type'] == 'WordBoundary':
            words.append({
                'text': chunk['text'],
                'start': chunk['offset'] / TICKS_PER_SECOND,
                'end': (chunk['offset'] + chunk['duration']) / TICKS_PER_SECOND,
            })

    Path('voice.mp3').write_bytes(audio)
    Path('words.json').write_text(json.dumps(words, indent=1))
    print(len(words), 'words', words[-1]['end'])


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    asyncio.run(main(sys.argv[1], sys.argv[2]))
