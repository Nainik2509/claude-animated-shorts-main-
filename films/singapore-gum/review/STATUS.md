# Singapore Gum: status (2026-11-20)

- Shot script: `films/singapore-gum/shots/film.py` (one scene, three sets: shop+pharmacy at the origin, metro carriage at x=60, lift lobby at x=-60). Film frame f renders as Blender frame f+1. Uses the new kit module `templates/blender/lib/keyact.py`.
- Preview job in the queue: `20261120-110002-9b2b` (frames 1-1171, preset preview, out `films/singapore-gum/frames/preview`). The queue resumes it automatically; check with `python3 templates/blender/tools/renderq.py status`.
- Scene cache: `films/singapore-gum/cache/scene-<hash>.blend` (rebuilt automatically when any source changes; safe to delete).
- Sound: audio/ is owned by Codex (do not edit). Encode uses audio/mix.wav, or audio/voice.wav as a fallback.

## Addendum pass (2026-11-20, after the owner's awake-11-days feedback)
- Overlap: templates/blender/lib/qa_overlap.py via `film.py -- --preset preview --overlap --ostep 3` -> review/overlap.txt = PASS, 0 failures (391 sampled frames).
- Fixed: heading wrap spins (keyact unwrap), counter/rack/cabinet penetrations, hand-overs re-staged so arms stay bent, door/rail heights for 2 m beans.
- Camera: 23 eased segments, none longer than 2.3 s. Lighting: warm pendant practicals, sconces, mist haze, f/1.8 DOF.

## Next steps
1. When the job is done: `python3 films/singapore-gum/edit/encode.py --frames films/singapore-gum/frames/preview --out films/singapore-gum/Singapore-Gum-preview.mp4`
   (also writes review/grid-1s.jpg), then copy the mp4 to `~/Downloads/Batch7-previews/singapore-gum.mp4`.
2. Watch it, write review/rubric.md (templates/qa/REVIEW-RUBRIC.md), report to the coordinator and STOP for owner approval.
3. After approval only: submit the `final` preset through the queue, cover/title/delivery, then delete the frame folders.
