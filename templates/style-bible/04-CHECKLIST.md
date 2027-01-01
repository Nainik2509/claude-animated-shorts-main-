# 04 Sign-off checklist (fill this in BEFORE reporting work as done)

Every character, world or film agent copies this file to `films/<film>/review/style-checklist.md` (or its own work folder) and answers every line in its area with **PASS / FAIL / UNCERTAIN / NOT INSPECTED / N/A, plus evidence**: an image path, a number, a timestamp or a crop.

**Levels:**
- **BLOCK:** must pass. A FAIL stops the work from going to the owner.
- **WARN:** a diagnostic. Explain a FAIL against a comparable shot ("intentional: the hold is the point"); it does not stop delivery.

**Rules for answers:**
- `N/A`: allowed only with a reason ("N/A: no hats in this film"). Never valid for owner, brand, safety, script or delivery lines (marked ★).
- `NOT INSPECTED`: write it when you only implemented something and did not look at the pixels or the playback. A code change, metadata or a filmstrip is never evidence of a visual or motion PASS.
- Mark self-review as SELF-REVIEW. Independent approval needs a fresh reviewer or the owner (05-DIRECTION §6).

**What the coordinator does:**
- Opens the comparison images.
- WATCHES the actual preview MP4 at 1x with the voice (timing, hand contact, silhouettes, the reveal), then replays dense motion muted.
- Uses the 0.9 s contact sheet next to a competitor sheet for framing only. It is not evidence of timing or motion quality.

## How to build the comparison images
`python3 templates/style-bible/tools/sbs.py --ours <png> --ref <ref> --out <jpg> [--crop x,y,w,h ...] [--refcrop ...]`
- The primary reference is an owner-approved Sticky Tales frame of the same shot type (`refs/ours/approved_*`).
- The diagnostic reference is a comparable competitor frame (same shot type and mood).

`python3 templates/style-bible/tools/review_strip.py rough.mp4 shots.json strip.jpg`: 3 samples per shot (start/middle/end) from a rendered preview. Step to exact contact or reveal frames by hand.

## A. Character (01-CHARACTER)
| # | Level | Check | Answer + evidence |
|---|---|---|---|
| A1 | BLOCK | Approved construction: head ≈ 1/3 of height; body ≈ 1 head tall, 0.58-0.76 hw; legs 1.25-1.4 head heights; dot hands; no shoes; lid-bar eyes; unshaded ink limbs | |
| A2 | BLOCK | SHADING is lit, not flat: soft spherical falloff on the head and body, coloured cool shade, hat/hair/head/arm cast shadows, floor contact shadow (4x crop next to `refs/characters/anno_shading*.png`) | |
| A3 | BLOCK | Light response: in 3/4 view under daylight and a warm practical, the face changes; key moved left→right, the cheek shading and hat shadow follow (kit proof; reuse an approved proof if the kit is unchanged) | |
| A4 | WARN | Garment is the pill + ≤ 3 line-drawn details; hair/hat a simple cap or high hat; a distinct silhouette per character | |
| A5 | WARN | Outline weight varies (thin top/lit side, heavy chin/shadow side, heavy front neck seam); line widths scaled for the shot distance | |
| A6 | BLOCK | Hands land on what they touch; a short MOVING contact test shows no float or penetration; qa_body 0 failures ★ | |
| A7 | WARN | Expressions read at phone size; per-character face style | |
| A8 | WARN | Each character-led beat has one purposeful action OR a legible reaction/eyeline (no random prop gestures) | |
| A9 | BLOCK | Original design: not a copy of any competitor character ★ | |

## B. World (02-WORLD)
| # | Level | Check | Answer + evidence |
|---|---|---|---|
| B1 | BLOCK | Lit materials with real soft shadows + AO + falloff; NOT emission flat paint; no raw-box props in view | |
| B2 | BLOCK | The first-read subject wins: the named `quiet` area (floor, ceiling, signs, background) does not out-shout it at phone size (~360 px), captions off and then on | |
| B3 | WARN | Bevels and rounding read at the camera size; hard edges only where the object needs them | |
| B4 | WARN | Day and night reported SEPARATELY (look_gate frames); each WARN compared against a comparable shot (name the metric and the comparison frame) | |
| B5 | WARN | Shadows are hue-shifted colour, not grey or black; saturation soft | |
| B6 | WARN | Painted textures on soft surfaces; no photo textures; no gloss or reflections | |
| B7 | WARN | Ink: silhouettes + light creases; moderate; text excluded from outlines | |
| B8 | WARN | Furnished establishing wides feel lived-in (~13-17 props diagnostic); intentional clear space is fine and named | |
| B9 | WARN | Its own location palette; practicals glow where they deserve contrast; painterly visible sky on exteriors | |
| B10 | BLOCK | No paper props with small text; money as cartoon props; documents only as full-frame designed inserts ★ | |
| B11 | BLOCK | No blank or flat frames (look_gate frames BLOCK) ★ | |

## C. Direction, camera and edit (03-CAMERA, 05-DIRECTION)
| # | Level | Check | Answer + evidence |
|---|---|---|---|
| C1 | BLOCK | `shots.json` has beat_role, first_read, visible_change (+ reveal_cue for evidence/reveal shots) for every shot; look_gate shots shows no BLOCK | |
| C2 | BLOCK | Lenses: 18-20 mm for wide/medium/full, 24-28 mm for close-ups, never > 35 mm; no animated focal length | |
| C3 | BLOCK | Blind review: a reviewer without the plan watched the rough cut and named the first read, the visible change and the moment of understanding. Mismatches are logged in the issue log (or SELF-REVIEW is stated) | |
| C4 | BLOCK | Each reveal is independently readable on its cue (`reveal_frame` recorded); no later reveal is spoiled ★ | |
| C5 | WARN | Framing mix, height mix, characters per shot, mean shot length, transitions, push count and location count are near the 03-CAMERA diagnostics, or each deviation is explained by its beat_role | |
| C6 | WARN | No static hold > 3.5 s unless the hold is the point (stated in first_read) | |
| C7 | WARN | 0.9 s/cell contact sheet next to a competitor sheet reviewed for framing variety | |

## D. Film delivery (PLAYBOOK stage 5)
| # | Level | Check | Answer + evidence |
|---|---|---|---|
| D1 | BLOCK | Coordinator watched the preview MP4 at 1x with the voice, then replayed dense motion muted (timing, hand contact, silhouettes, the reveal). Not a filmstrip ★ | |
| D2 | BLOCK | qa_body 0 failures; no camera inside geometry; no black/flat frames ★ | |
| D3 | BLOCK | STICKY TALES on the hero tee + an in-world sign, one in the middle third, each ≥ 1.5 s ★ | |
| D4 | BLOCK | Voice 1x verbatim; captions small and low; -14 LUFS; licensed SFX; final encode checked on playback ★ | |
| D5 | BLOCK | Proof records: Blender build, preset, view transform, exposure, render command, frame cost | |
