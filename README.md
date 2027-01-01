# Claude Animated Shorts: make vertical animated story videos with code

Claude Animated Shorts is a code-based pipeline for making vertical (9:16) animated story videos with [Claude Code](https://claude.com/claude-code). Scenes are written in TypeScript with [three.js](https://threejs.org/), drawn frame by frame in headless Chrome, and encoded to 1440x2560, 30 fps H.264 with FFmpeg. A second set of tools builds films in Blender with Python. No AI video generator is used.

It is the production repository of the [Doodle Story Tales](https://www.youtube.com/@DoodleStoryTalesOfficial) YouTube channel.

## What do I need to run it?

- Node.js and npm
- FFmpeg
- Google Chrome (set `CHROME_PATH` if it is not in the default macOS location)
- The [Montserrat](https://fonts.google.com/specimen/Montserrat) variable font, saved as `engine/fonts/Montserrat.ttf`
- Python 3 for narration and sound: `numpy`, `scipy`, `edge-tts`
- Blender, only for the Blender films

It has been developed and tested on macOS.

## How do I render my first frames?

```bash
npm install
```

```bash
node engine/render.mjs templates/starter --stills --frames 30,120
```

The images appear in `templates/starter/qa/`.

## How do I make a new short?

1. Copy `templates/starter/` to `films/<name>/` and write the scene in `film.ts`.
2. Write the narration in `films/<name>/audio/script.txt`.
3. Generate the voice and word timings, from inside that `audio/` folder:
   ```bash
   python3 ../../../engine/gen_voice.py en-US-BrianMultilingualNeural +8%
   ```
4. Trim the silent gaps:
   ```bash
   python3 engine/tighten.py films/<name>
   ```
5. Mix sound into `films/<name>/audio/mix.wav`. Existing films do this in `audio/build_mix.py`.
6. Check stills, then render the full video:
   ```bash
   node engine/render.mjs films/<name>
   ```
7. Make the cover:
   ```bash
   node engine/cover.mjs --bg still.png --l1 "TINY HOLE" --l2 "WHY?" --out cover.png
   ```

A render resumes from the last finished shot if it is interrupted.

## What is in each folder?

| Path | Contents |
|---|---|
| `engine/` | Shared renderer, camera, characters, effects, captions, voice and cover tools |
| `templates/starter/` | Smallest working film, meant to be copied |
| `templates/blender/` | Headless Blender kit: characters, rooms, render queue |
| `templates/library/` | Catalogue and loader for CC0 3D models |
| `templates/style-bible/` | Rules for characters, worlds, camera and direction |
| `templates/qa/`, `templates/scripts/` | Script, look and video checks |
| `films/` | One folder per short: scene code, narration timings, upload text |
| `references/` | Written study of the visual format |

## What is not in this repository?

Video, audio, images, fonts and 3D model files are not committed. That covers narration, sound effects, rendered films and the model library. A clone gives you the code and notes; full renders of existing films need those files.

## How do I use it with Claude Code?

Open the folder in Claude Code. `AGENTS.md` tells the agent what to read, and `PLAYBOOK.md` lists the stages and quality gates for a film. To install it as a skill, copy the folder to `~/.claude/skills/cartoon-3d-short/`; see `SKILL.md`.

## Who made it, and what is the license?

The repository began from the free Claude skill published by Varshit Mehta with the video "How to Make Viral Animated Shorts Using Claude (Full Workflow)". Code and docs are MIT licensed; see [LICENSE](LICENSE).
