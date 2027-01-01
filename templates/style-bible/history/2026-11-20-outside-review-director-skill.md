---
name: sticky-tales-director
description: Direct and review a Sticky Tales vertical animated short from an approved script or revise an existing scene. Use before committing to full animation, lighting, or a final render.
---

# Sticky Tales / Director pass

The goal is not to copy competitors. The goal is for viewers to see the evidence, feel the turn, and know where to look. Preserve the channel's own characters, assets and approved story. This is an extra stage around the project’s existing skills, not a replacement renderer.

## Before changing the repo

Read the existing project instructions and relevant art, animation, factual-review, and rendering skills. Locate the actual entry point, renderer for this shot, camera, rigs, caption compositor, voice timing and preview command. Record what already exists and where changes would go. Do not invent APIs, new services, file paths inside the project, or a second rendering implementation. Respect project constraints; surface conflicts. Use one renderer per shot unless an existing compositing path already combines them. Preserve delivery specs and versions. Keep reference images out of final exports.

Read `references/index.json`; open the two or three **actual images** relevant to this scene. Use one Sticky Tales positive example whenever possible. Cite a frame by ID and the decision it illustrates. Learn principles, not distinctive designs, assets or jokes. Do not infer competitor software, timing or rig complexity from stills.

## 1. Direct the story before making a scene

Group the approved script into changes in viewer understanding, not sentences or subtitle fragments. A beat can span clauses or several cuts. Write the intended audience knowledge before and after each major beat. Separate what the viewer knows from what a character knows. Identify hook, mechanism/turn and payoff; name any factual implications not licensed by the script. Preserve approved VO. For fiction, comedy and emotional scenes, evidence may be a choice, reaction or piece of blocking, not a diagram.

For each major beat record: exact VO anchor; intended viewer takeaway; subject or relationship that leads the eye; framing; visible change (before → after); what remains fixed for comparison; secondary subject/eyeline; action/reveal cue; and a reason for either cutting or holding. Use the existing word/phrase timing when available. Mark provisional timings as such; do not call an animatic synced until real VO is available. See `examples/finland_pilot.json` for an excerpt, not a template to copy literally.

Design a *visible operation* for causal lines: e.g., same offense fixed, income changes, amount changes. Design an *observable choice* for emotional lines: look at photo → hesitate → look at person. A cut, zoom, title, generic hand wave, or more items in a room is not evidence by itself. Stillness is valid when the hold is the point.

## 2. Render the expensive decisions cheaply

For the hook, hardest-to-explain beat, and payoff, propose two **meaningfully different** stagings (e.g., same-axis comparison vs. document insert). Pick an approach and state why; only render both where a visual decision is genuinely open. Use a 9:16 cheap still with simple values, silhouettes and the intended camera, not a drawing that the production rig cannot reproduce. For the other beats render one selected storyboard frame. Deliver a caption-free board plus one version with production caption/safe-area guides. Prefer the team's actual platform guides, not arbitrary universal margins.

Look at the **pixels**, first at phone thumbnail size. Name the first-read subject, what the image shows, and the strongest distraction. For a hook, can a viewer recognize the unusual situation? For a mechanism, can they point to what changes? For a payoff, is the reveal already spoiled or buried? Mark FAIL/UNCERTAIN/PASS with evidence and shot ID. The author’s written intention is not evidence. A single still need not communicate a whole causal chain; evaluate the ordered frames as needed. If no visual inspection is available, write NOT INSPECTED and deliver the board for human review.

## 3. Build a watchable rough cut before polish

Render low-cost motion using the production camera and rigs (suggested pilot: 360×640, 24 fps or project preview rate). Use final VO when available. Generate muted, caption-free playback and a version with VO/caption overlay. Inspect start/contact/settle or before/reveal/after moments. A useful character action has an eyeline, a readable silhouette, and a change at the payoff. Do not add idle bounce, an orbit, or fast cuts to satisfy a quota. Reuse sets: change to an insert, reaction, scale reference or internal view when the viewer needs new information. Preserve screen direction and the identity of props; lock a comparison camera when motion would conceal the difference. Time sound accents only to meaningful actions and judge them from playback, not a sheet.

Use `scripts/review_strip.py` when helpful to export before/middle/after strips from this preview. It samples frames, not intent; manually inspect an exact payoff frame when it falls between samples. Keep the proxy and time-coded shot IDs so an editor can request a precise change.

## 4. Polish approved shots, not the whole project

Work in this order: composition and scale → body pose/eyeline/contact → values and lighting → material accents → captions/SFX. For lighting, choose what deserves contrast, soften the part of the set fighting it and check feet/props feel grounded. Use the current material library; add roughness variation, bevels or localized highlights only where they help shape or scale. Do not default to vignette, bloom, film grain, blur, rim light or more polygons. An explanatory diagram may need flat light. A wide hero shot may legitimately dominate. Test one beauty frame per *lighting setup* and review in the production output color path before spending on the whole shot. Avoid encoding unapproved numbers as decoration, even when tiny.

## 5. Separate production, critique, and approval

Use a fresh review context when available. Give the reviewer the rendered silent frames/clip first, without the author's proposed explanation: “What happened? What did you notice first? At what frame were you sure?” Then reveal the approved script and expected answer. Report mismatches, distinguish unclear from factually wrong, and note anything not viewed or heard. A machine may flag clipping or missing assets; human taste and story comprehension are not deterministic pixel thresholds. Ask for one human decision on the highest-risk board/rough cut in a new style. For established styles use human review only for unresolved choices or factual risk. Do not pretend approval was granted.

Tag issues by shot and type: STORY / FOCUS / POSE / TIMING / LIGHT / LEGIBILITY / FACT. Log observed failure, evidence (frame or timestamp), one isolated fix and one thing to preserve. Cap automated review at two repair passes by default; unresolved issues return as decisions, not as PASS. Cache approved shots; rerender only touched shots and dependents, then check neighboring cuts in assembly. Compare old/new at the same VO cue. Separate episode-specific fixes from recurring rules; add a paired frame and rule to the reusable references only when the pattern recurs or the director explicitly adopts it.

## Deliverable contract

In pilot mode stop after review; no full episode render. Produce a beat/shot plan, small board, rough MP4, old/new comparison where an old render exists, and a concise issue log. State plainly what was rendered, actually inspected, unresolved, estimated, or missing. In production mode render the final only after selected shots pass visual review and all material factual/safety issues are resolved; verify the final encoding, captions and audio on playback. This skill is not a binary that can render a project without its assets or environment.
