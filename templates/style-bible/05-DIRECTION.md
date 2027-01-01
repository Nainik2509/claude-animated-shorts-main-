# 05 Direction guide: make the picture tell the story

Source: the owner's outside review of our six best sheets against eleven competitor sheets (2026-11-20 night), plus its director kit, merged here. Board: `refs/direction/visual-audit-board.html`; crops and notes: `refs/direction/index.json`.

## The finding
The biggest gap is **shot direction, not Blender quality**. Our best frames already hold up beside the competitor's:
- the fire-lit overhead in Onoda (22)
- the red piston under the Taipei damper (26)
- the bridge towering over the Eiffel Tower comparison (30)
- the pilot's tilted cockpit reaction (27)

Don't replace the characters or the renderer because of the sheets.

The difference is how consistently the IMAGE does the storytelling:
- **In our weaker sequences**, the image establishes the topic and the narrator explains what matters.
- **In the competitor's**, the viewer SEES what matters: a couch foot moved off its mark, a hand feeding another bill into a slot machine, a wrist display becoming the thing the experiment tests.

## The six principles (each has paired crops in `refs/direction/`)
| # | Principle | Test | Our example → what to change |
|---|---|---|---|
| 1 | **Direct the eye** | Look for one second: what did you see first, a face, the object or the floor? | Finland office (`ours33_r2c4`): the yellow/cyan checkerboard, ceiling and signs out-shout the drivers. Quiet the floor and ceiling; give the driver's face or the ticket the brightest readable area. The competitor's patterned floor (`short20_r1c2`) POINTS at the subject. |
| 2 | **Show the rule, not just the result** | Does the image show what changes and what stays the same? | Finland (`ours33_r4c5`): driver + car + cash give the subject, not why fines differ. Put two tickets side by side: the same offense row, different incomes, then the amounts, each on its narration cue. |
| 3 | **Choose whose view matters** | Could a viewer tell what the character is looking at or deciding? | Rent a Dad (`ours32_r4c7`, `ours32_r3c10`): the family photo is small in the room. Let the character look at the photo, hesitate with a hand at its edge, then look at the other person. Eyelines and hand poses before any rig rebuild. |
| 4 | **Change the kind of image** | Start with the visible event; enter the mechanism only when the viewer needs it. | Taipei (`ours26_r3c4`, `ours26_r4c5`): the cutaway and the red piston insert are strong. Use inserts, cutaways and blueprints when the viewer needs NEW information, not just a new angle. |
| 5 | **Keep the scale; spend it at the payoff** | Which frame would survive losing its caption? | Chenab (`ours30_r1c4`): the Eiffel comparison earns its wide. The narrowing arch gap is the event; an insert of the joint can carry it. |
| 6 | **Make the reveal independently readable** | Could someone point to what is missing without being told? | F-15 (`ours27_r1c3`): the bank hides the missing wing. Give the AUDIENCE one unambiguous silhouette, then cut to the cockpit reaction (`ours27_r2c9`). Keep what the audience knows separate from what the pilot knows. |

## Process (it wraps the existing stages in PLAYBOOK.md; it does not replace them)
**1. Direct the story before building a scene**
- Group the approved script into changes in VIEWER UNDERSTANDING, not sentences. Identify the hook, the mechanism/turn and the payoff.
- For each beat, record in `shots.json` (03-CAMERA §8):
  - `beat_role`: character / mechanism / place / evidence
  - `first_read`: what the eye must land on first
  - `quiet`: what must recede
  - `visible_change`: before → after
  - `keep_fixed`: what stays the same for comparison
  - `reveal_cue` (and `reveal_frame` once rendered): the narration word where the evidence becomes legible
- Causal lines need a VISIBLE OPERATION (same offense fixed, income changes, amount changes).
- Emotional lines need an OBSERVABLE CHOICE (look at the photo → hesitate → look at the person).
- A cut, a zoom, a title, a generic hand wave or more items in a room is NOT evidence by itself. Stillness is valid when the hold is the point.
- Reveal only facts in the approved script, on cue. Never spoil a later reveal.

**2. Make the expensive decisions cheaply**
- For the hook, the hardest explanatory beat and the payoff, propose TWO meaningfully different stagings (for example, characters-led vs evidence-led). Pick one and say why.
- Render cheap 9:16 stills with the production rig and camera (simple values, silhouettes), not drawings the rig can't reproduce. One frame for every other beat.
- Make a caption-free board, plus one version with caption and safe-area guides.

**3. Look at the PIXELS, at phone thumbnail size (~360 px wide)**
- Name the first-read subject, what the image shows and the strongest distraction.
- Mark PASS / FAIL / UNCERTAIN with the shot ID and evidence. The author's written intention is not evidence. If nothing was viewed, write NOT INSPECTED.

**4. Rough cut before polish**
- Low-cost motion (360x640, preview rate) with the production camera and rigs and the REAL voice timing.
- Make a muted caption-free version plus one with voice and captions.
- Inspect the start, contact, settle and before/reveal/after moments (`tools/review_strip.py rough.mp4 shots.json strip.jpg` samples 3 frames per shot; check exact payoff frames by stepping).
- Never add idle bounce, an orbit or fast cuts to satisfy a quota. Lock the comparison camera when motion would hide the difference.

**5. Polish approved shots only, in this order**
1. composition and scale
2. pose, eyeline, contact
3. values and lighting: choose what deserves contrast and soften what fights it
4. material accents
5. captions and SFX

- Don't default to vignette, bloom, grain, blur or rim light. An explanatory diagram may need flat light.
- Test one beauty frame per lighting setup.

**6. Separate making, critique and approval**
- **BLIND REVIEW:** a fresh reviewer (a new agent with no shot plan, or the owner) first sees only the rendered frames or the silent clip and answers: "What happened? What did you notice first? At what frame were you sure?" Only then compare with the plan.
- An agent that just wrote "the audience notices the missing wing" will repeat that intention without checking that the wing is visibly missing. Without a fresh reviewer, mark the result SELF-REVIEW and don't claim independent approval.
- **Issue log** (`examples/review_log.template.md`):
  - shot/cue
  - blind read
  - intended read
  - status + type (STORY / FOCUS / POSE / TIMING / LIGHT / LEGIBILITY / FACT)
  - ONE isolated fix
  - ONE thing to preserve
  - evidence
- **Stop rule:** baseline → named defect → targeted fix → compare at the SAME camera and cue. Two automated repair passes at most; anything unresolved goes back as a decision, not a PASS. Re-render only touched shots and their neighbours.
- **Saving notes:** don't add vague rules ("make scenes less flat"). Save a FRAME PAIR + ONE instruction, for example "Finland office: the floor wins over the faces. Lower its contrast; preserve the ticket and character colours." Promote it to these guides only when the pattern recurs or the owner adopts it.

## First pilot (when the owner says go): Finland opening, ~12 s
Same script, voice, rigs and renderer. Two separate passes, so we know which fix belongs to the kit and which to direction:
- **Pass A (look only):** freeze the old office camera, assets and poses. Change only lighting, materials and contrast:
  - bring down the competing floor and ceiling highlights
  - keep contact shadows, face volume and channel colours
  - deliver matched frames
- **Pass B (staging only):** keep Pass A's look. Change framing and staging so the same speeding event vs a different fine is legible (two tickets side by side as a full-frame designed insert with large type; the reaction after the evidence). Render the shortest complete beat with the voice:
  - an MP4
  - a caption-free comparison at matching cues
  - the issue log

`examples/finland_pilot.example.json` is an illustrative excerpt only: replace it with the real narration timing, and use no figures beyond the approved script.
