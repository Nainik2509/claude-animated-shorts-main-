---
name: cartoon-3d-short
description: Make a vertical (9:16) animated story Short with code, using three.js in headless Chrome or Blender, with narration, captions and sound effects. Use when the user asks for a cartoon story short, an animated why-explainer, or says "use the cartoon short skill".
---

# Cartoon 3D story short

**First read `GROWTH-RULES.md`**: lane (English why-stories only), first-second rule, owner's own line, no templated structure or ending, publish gate, monetization rules. Then follow `PLAYBOOK.md` for stages and gates. Every script uses `CRAFT-CARD.md`. Every new story starts with `MASTER-PROMPT.md`. Visual toolkits: `VISUAL-TOOLKITS.md`.

## Render

```bash
node engine/render.mjs templates/starter --stills --frames 30,120
```

`README.md` has the full steps from script to cover. Copy `templates/starter/` to begin a film.

## Reference benchmarks

**Reference channel (Ricks Clips), re-read 2026-12-11:** `references/RICKS-CLIPS-ANALYSIS.md` has the measured benchmarks. Apply these when scripting and packaging, without copying their topics, titles or shots:
- Length: their 56 to 70 s Shorts median 10.3M views, their 30 to 45 s Shorts median 1.7M. Test 55 to 62 s on stories with at least eight real beats (one change at a time, `CRAFT-CARD.md` weekly review). Never pad; a 78 s film got 652K.
- Title: 4 to 8 words, a concrete noun plus a paradox ("The Ancient Jar That Warned an Empire", "Why Perfect Railroads Don't Work"). Do not give the answer away.
- Script: sentence 1 is the premise as a scene with a quoted line. Then the mock-then-proof loop (someone is laughed at, then proven right). The mechanism lands in the last 10 to 15 s and the film ends on the last fact. About 3.5 words a second.
- Topics that won: money and gambling, Japan oddities, history loopholes and mysteries, engineering paradoxes, psychology tricks. Single dry science facts did worse.
- Reach lever to ask the owner about (English-only rule): every Ricks Clips film carries 8 auto-dubbed audio tracks.
- Caveat: their latest films fell to 0.3M to 1.9M and the format is crowded with clones. Our fingerprint (owner line, brand marks, sources, India angle) matters more than their look.

## Rules

- Story, characters and voice are always our own. Reference material is private study; never copy scripts, characters or shots, and never name the reference channel in a film or description.
- Check facts before writing. Keep approved scripts verbatim.
- Review cheap stills and a motion preview before a full-resolution render.
- Final export: 1440x2560, 30 fps, H.264/AAC 48 kHz, -14 LUFS.
