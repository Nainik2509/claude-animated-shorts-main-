# 03 Camera and editing guide

Proof that we can do it: `refs/ours/approved_camera-test-compare.jpg` (the 10 s match test: the camera moves reproduced well; the opening was too high and wide).

## 0. What went wrong before
| When | Owner's words / finding | What was wrong |
|---|---|---|
| Frozen Tunnel | "camera just zooms twice" | zoom-only, static tableaux |
| awake-11-days preview | "same static desk shot" | one composition held repeatedly |
| Japan/Finland vs competitor (measured) | see the gap list below | 70-78 % medium or full-body group shots, close-ups 4 %, one camera height, 30 mm lens far away, 0 designed transitions, 1 shot held 8 s, 4-8 small characters per frame |

## 1. Lens and distance
- Default lens **18-20 mm** for wide, medium and full shots, with the camera CLOSE to the subject:
  - medium at 1.1-1.4 m
  - full body at 1.9-2.3 m
- Close-ups: 24-28 mm at 0.55-0.75 m. Extreme close-ups: 20 mm at 0.3-0.38 m (a slight bulge is fine).
- Prop inserts: 18-20 mm at 0.25-0.5 m from the prop, with background DOF.
- Never above 35 mm. Never animate the lens (no zooms); move the camera.

## 2. Height
- ~25 % of setups LOW: 0.5-0.9 m for characters (looking up 8-15°), floor level only for inserts of floor props.
  - Not so low that the floor fills half the frame (a failure in the v9 proof).
- ~20 % HIGH or top-down: 2.2-4 m, looking down 25-90°.
- The rest at head height (1.0-1.3 m), slightly above the bean's eyes and pitched down a little.
- Never lock every camera to one height (Finland clamped z = 1.0).

## 3. Framing mix (share of screen time per film): DIAGNOSTIC
These percentages, the push counts and the location count describe the competitor's average. They warn against monotonous footage; they are not quotas. Never invent a location, a face, a move or a cut to hit them. Each shot's `beat_role` decides its framing first.
| Framing | Share |
|---|---|
| Face close-up | ~14 % |
| Extreme close-up | ~3 % (the hook and the twist) |
| Medium | ~25 % |
| Full body | ~20 % |
| Wide / establishing | ~22 % (one per location) |
| Prop insert of the named noun | ~12 % |
| Top-down + through-object/POV (peephole, window, screen, cup, porthole) | ≥ 1 of each per film |

- Medium + full ≤ 55 % of the time.
- Never 3 setups in a row at the same size.

**Character size and count**
- A medium shot's head is 25-30 % of frame width, and a close-up's face 45-60 %.
- Full body is ~45-60 % of frame height in mediums, and 1/4-1/3 in wides.
- 1-2 characters per shot for ≥ 75 % of the time. Crowds only in brief establishing wides.

**Placement**
- Eyes at 25-40 % from the top, clear of the caption band (~77-87 % height).
- The key sign word is never covered by a head.

## 4. Pace
- A new setup every ~1.6 s on average: 60 % last 0.6-1.2 s, 30 % 1.5-3 s, 10 % 3.5-5.5 s.
- Any hold > 3 s carries a push or a crane. No static hold > 3.5 s.
- At least 5 locations in a 45 s film. Don't stay in one place > 12 s without a new angle family.
- Cuts land 0-3 frames before the word they illustrate.

## 5. Moves
- **Push-in:** ~3 per 10 s. +20-25 % subject size over 30-40 frames, smootherstep, stopping dead on a reveal or impact.
- **Pull-back reveal:** for "and then everyone…" lines. From close-up to 2.5-3x the distance, rising 0.6 m, over 36-50 frames.
- **Crane down into a new location:** one FIXED lens (20 mm), from 3.2 m high and 4 m away looking down to 1.3 m and 1.6 m level, over 60-90 frames, with a 15-25° orbit.
- **Orbit** while a character reacts: 20-35° over 40-60 frames.
- **Low hero:** 0.6-0.8 m, 18-20 mm, with a foreground object covering 20-35 % of one frame edge.
- **Roll accent:** ±3-6° on emphasis words, over 15-20 frames.
- **Impact kick:** 6-8 frames of tiny alternating offset.
- **No idle camera shake or float.** Most shots move, but a LOCKED camera is right when the subject or mechanism moves and the comparison must stay readable (Taipei: hold steady while the tower and the mass move relative to each other).

## 6. Transitions (one designed transition every ~8-10 s; hard cuts otherwise)
- **Foreground wipe:** a near object (a body, a door, a plant, a hand with a prop) crosses the lens. Cut at ≥ 95 % cover, and the next shot starts with a matching object.
- **Zoom-through:** push into a peephole, window, screen, cup or pupil, then come out into the POV or the next place (1-2 per film).
- **Follow-object move:** track a thrown, poured or moving thing from A to B.
- **Dissolve:** only for a time or place jump, 6-10 frames.
- **Whip pan:** rare, 7-12 frames, with motion blur on those frames only.

## 7. Every phrase shows something
| Share | Treatment |
|---|---|
| ~50 % | literal action by a character |
| ~20 % | insert of the named object |
| ~20 % | face reaction close-up |
| ≤ 10 % | establishing shot |

Standing-and-talking with no action never lasts more than one phrase. The twist or payoff is SHOWN on screen at the moment it is spoken.

## 8. Planning artefact
Before any 3D, write `films/<film>/shots.json`, timed to `timing.json`. Per shot it gives:
- **REQUIRED (blocking):**
  - `beat_role`: character / mechanism / place / evidence (declare the primary one)
  - `first_read`: what the viewer sees first
  - `visible_change`: before → after
  - for an evidence or reveal shot, `reveal_cue`: the narration word, plus `reveal_frame` once rendered (the first frame where the evidence is legible)
- **Also:** `quiet` (what must recede), `keep_fixed` (what stays the same for comparison), framing, height, lens, character count, move, transition, location.

Run `python3 templates/qa/look_gate.py shots films/<film>/shots.json`. Missing required fields block; the framing and pace numbers are warnings.

Then test without showing the plan: play the shot at phone size with captions off and ask the shot's question ("What moved relative to what?", "What is the same on both tickets?"). If the answer is "the camera moved", the shot failed its job, even if the lens, palette and props all pass (05-DIRECTION §6).
