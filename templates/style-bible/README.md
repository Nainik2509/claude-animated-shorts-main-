# Sticky Tales style bible (single source of truth for the LOOK, 2026-11-20)

Why this exists: owner feedback was spread over FEEDBACK.md, PLAYBOOK.md, older look standards, the batch film brief (since removed), six memory notes and the agents' own reports. Every agent got a different slice of it, so each round fixed one thing and broke another:
- r5: legs too long, mascot eyes
- the v9 proof: flat cartoon, after we chased brightness and lines and lost the 3D depth
- Japan and Finland: too dark, few lines, long lens

The owner: "things are getting apart and instructions are not clear, and every time we end up in the same situation."

From now on this folder is THE look reference. Read ALL of it before touching a character, a set, a light or a camera.

## Files (read in this order)
1. `01-CHARACTER.md`: proportions, clothes and hats, SHADING (most important), hands/eyes/feet, outline weight, faces/expressions, acting.
2. `02-WORLD.md`: 3D form and depth, colour (day and night), light and glow, materials and texture, lines, props and density, signs/text/money, brand.
3. `03-CAMERA.md`: lens, height, framing mix, moves, transitions, pace.
4. `05-DIRECTION.md`: making the PICTURE tell the story (first read, visible change, reveal cue, blind review, issue log). The owner's outside review found this is our biggest gap, more than Blender quality.
5. `04-CHECKLIST.md`: the sign-off form. Every agent fills it in and attaches the comparison images BEFORE reporting work as done.
6. `BRIEF-TEMPLATE.md`: the only allowed way to brief a character, world or film agent.
7. `refs/INDEX.md` + `refs/direction/index.json`: the picture pack. Competitor cutouts and annotated crops (private study only), our approved looks, and our rejected looks with the owner's words. LOOK at the pictures; the text alone is not enough.

## Rule levels
- **MUST PASS (blocking):** owner constraints:
  - the verbatim script and 1x voice
  - the approved cast construction
  - STICKY TALES x2
  - no real logos, flags, maps or politicians
  - no paper props with small text
  - zero character overlaps
  - no blank frames or camera inside geometry
  - delivery specs
  - every shot declares its first read and visible change (look_gate shots)
- **DEFAULT:** the style numbers in 01-03 (proportions, line weights, palette, lens). Follow them unless the shot's job needs otherwise, and say why in the shot plan.
- **DIAGNOSTIC:** brightness/line/saturation ranges, prop counts, framing percentages, push counts, location counts. They warn about monotony and drift; they are never quotas. Never invent a location, a face, a move or a cut to hit a number. Compare a warning against the SAME kind of shot before acting on it: a sunlit village at luma 125 can be right, while a Finland office at 199 can still let the floor beat the faces.
- **Primary target:** owner-approved Sticky Tales frames (`refs/ours/approved_*`). Competitor crops are a diagnostic comparison, not a substitute for an approved channel frame.

## Precedence
- This folder overrides older look rules where they conflict:
  - the character/world lines of PLAYBOOK.md
  - VISUAL-GRAMMAR-V7
  - the memory notes
- PLAYBOOK.md still governs process (stages, scripts, voice, delivery), and FEEDBACK.md still logs new owner comments.
- When the owner gives NEW look feedback, the coordinator updates the relevant file here the same day, and adds the rejected or approved image to `refs/ours/`. Never only a memory note or a brief.

## The three lessons behind every rule
1. **Copy the competitor's CONSTRUCTION and RENDER QUALITY, never its characters or shots.** We use our own faces, costumes, rooms and compositions, built the same way theirs are built.
2. **It is a 3D RENDER with a drawn finish, not a flat cartoon and not a realistic render.**
   - Rounded modelled forms, soft real light and shadow, AO and texture.
   - On top: ink outlines, bold simple faces and a bright clean palette.
   - Lose the 3D and it reads as a "cartoon-type" kids' drawing (rejected 2026-11-20 night).
   - Lose the drawn finish and palette and it reads as a "realistic, boring" render (rejected 2026-11-20 afternoon).
3. **Numbers are a floor, not the goal.** `templates/qa/look_gate.py` checks brightness, black share, saturation and line density. It passed the flat v9 proof, which the owner rejected. The final judge is a side-by-side with the competitor at the SAME zoom: full frame plus crops of a face, a hand, a body, a rug, a sofa and a wall corner.

## Renderer facts (record these in every proof)
- Blender 5.3.0, EEVEE, headless (`/Applications/Blender.app/Contents/MacOS/Blender -b -P script.py -- args`).
- Since EEVEE Next (4.2+) soft shadows are PER LIGHT (light radius/angle, plus jitter), with no global soft-shadow toggle. Bloom is the compositor Glare node, type 'Bloom' (as in look_match.grade).
- Delivered films 32/33 use `--preset cel`: 1080x1920 EEVEE, 6 samples, upscaled to 1440 at encode.
- Every proof records the Blender build, the preset, the view transform, the exposure and the exact render command.

## Kit status (what code you may start from)
Traced 2026-11-20: the delivered films import the OLD kit (Japan: `films/japan-rent-family/shots/common.py`; Finland: `films/finland-day-fine/shots/film2.py`, which imports bean2 + stylise). NO film entry point imports bean3, look_match or rooms_v9 yet. A kit change counts only when a REAL film entry point imports it and renders the proof below; a standalone test scene proves nothing about the film. Don't mark a kit "approved" until the owner approves its proof.

**Kit proof (once per kit change):**
- frozen production camera, hero with hat, an ordinary prop and floor
- a daylight and a night-practical variant with the same geometry, framing and exposure
- a third render moving the key from left to right with the fill fixed: the cheek shading and the hat shadow must change sides
- night: the practical off and on must visibly change the nearby face and desk, not just the bulb
- a near frame, a medium frame and a 2 s movement: check line stability, prop contact, and that soft shading survives phone-size downsampling
- freeze the approved result with its exact config

| Kit | Use | Status |
|---|---|---|
| `templates/blender/lib/bean3.py` | characters | Construction compliant: dot hands, no shoes, lid-bar eyes, outline weights, proportions, our own cast `OUTFITS5`. **Shading NOT compliant**: it is near-flat (`soft=0.9`, no cast shadow). Fix per 01-CHARACTER §4 before any film use; that is the first task when work resumes. |
| `templates/blender/lib/anim2.py`, `qa_body.py` | animation, overlap QA | Use as is. |
| `templates/blender/lib/look_match.py` | paint shader, ink, light | `ink()` (hull + Freestyle) and `paint_checker`/`paint_pattern` patterns are usable. **The emission "paint" shading is BANNED** (it produced the flat-cartoon look); use lit materials per 02-WORLD §4. |
| `templates/blender/lib/rooms_v9.py` | bedroom / night street / café layouts | Layout and prop placement are usable as a starting point. Materials and box-shaped props must be upgraded per 02-WORLD (rounded modelled forms, lit materials, textures). |
| `templates/library` (CC0 models, HDRIs, textures) | props, furniture, buildings | Preferred source of modelled form. Restyle to our palette; add ink. |
| `templates/blender/lib/stylise.py` | grade | Do NOT use its saturation lift or night value multiplier on day scenes (it caused the dark, muddy look). |
| `templates/blender/lib/bean2.py` | old character | Frozen legacy; do not use for new work. |
