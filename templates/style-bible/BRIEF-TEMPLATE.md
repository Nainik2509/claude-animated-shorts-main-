# Brief template (the ONLY way to brief a character, world or film agent)

The coordinator never writes look rules from memory into a brief. Partial, paraphrased rules are what broke past rounds. Copy this template, fill in the TASK block, and send it whole. Look rules live in the style bible files, not in the brief.

---
You are building <TASK NAME> for the Sticky Tales channel. Repo: ~/Downloads/claude-animated-shorts-main.

READ FIRST, ALL OF IT, before writing code:
1. templates/style-bible/README.md, then 01-CHARACTER.md, 02-WORLD.md, 03-CAMERA.md, 05-DIRECTION.md and 04-CHECKLIST.md.
2. templates/style-bible/refs/INDEX.md and refs/direction/index.json. OPEN the images it lists for your area: competitor cutouts and annotated crops (private style study, never copy their characters or shots), our approved looks, and our REJECTED looks with the owner's words.
3. PLAYBOOK.md (process) and the top 10 rows of FEEDBACK.md.
4. For a film: films/<film>/review/action-board.md, script.json, timing.json and review/STATUS.md if present.

TASK:
- What to make: <exact deliverable>
- Film entry point (the REAL script the film renders from): <path>; tested kit/preset IDs: <ids>; intended output: <stills / rough MP4 / final>
- One thing to PRESERVE: <e.g. the approved cast, the bridge wide, the ticket insert>
- STOP at stage: <direction plan / cheap stills / rough cut / polish / final>; do not go past it
- Where: work only in <folder>; new kit code only in new files under templates/blender/lib/ (never edit another agent's or a frozen file).
- Starting kits: <from the README kit-status table, with the known non-compliant parts to fix>
- Output paths: <images, scripts>; copy the review images to <~/Downloads/... folder>.
- Budget: <realistic time>. Quality beats speed: if it is not right, say so; never ship a rushed proof as finished.

DONE MEANS:
- Copy 04-CHECKLIST.md to <folder>/style-checklist.md and fill in every line in your area (A character, B world, C camera, D film) with YES/NO and evidence.
- Build side-by-sides with templates/style-bible/tools/sbs.py: ours vs an owner-APPROVED Sticky Tales frame of the same shot type (primary) and a comparable competitor frame (diagnostic), plus matching zoom crops (face, hand, body; or rug, sofa, wall corner, window).
- Stop rule: baseline → named defect → targeted fix → compare at the SAME camera and cue. Stop when the blocking checks pass, or report the blocker. Two repair passes at most; never change an approved shot just to add rounds.
- Say plainly which outputs you visually INSPECTED and which you only implemented. Mark self-review as SELF-REVIEW.
- Run templates/qa/look_gate.py (a floor check, not the goal) and qa_body for posed characters.
- Report: paths, the filled checklist, the side-by-side images, render time per frame, and every remaining NO, honestly.

Rules: no commits, uploads or messages unless the brief says so. Kill only PIDs you launch. Keep ≥ 10 GB free disk. Never copy a competitor character, room layout or shot. Use the owner's script verbatim.
---
