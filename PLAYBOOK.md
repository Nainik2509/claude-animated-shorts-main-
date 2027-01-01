# Doodle Story Tales production playbook (channel: https://www.youtube.com/@DoodleStoryTalesOfficial, see CHANNEL.md) (single source of truth, 2026-11-18)

Every film follows this file, stage by stage, and every agent prompt is "PLAYBOOK.md + this film's brief". If anything elsewhere (CLAUDE.md, PRODUCTION_MEMORY.md, older templates) conflicts with it, this file wins. New owner feedback is logged the same day in FEEDBACK.md (quote, cause, rule, enforcement point) and the rule is added here.

Why it exists: lessons were scattered over about 8 documents, each new agent re-derived the method, and we repeated mistakes. In the worst case, Frozen Tunnel (2026-11-18) passed our camera-motion numbers while the owner called it "static, zoom-only, a kid's 2D drawing, water doesn't look like water".

## Owner's non-negotiables
- YOUTUBE SEO (2026-12-05): GROWTH-RULES section 3a, before scripting and again at upload.
- TOOLKITS (2026-12-05): `VISUAL-TOOLKITS.md` covers lemo-opuscar, pixelfx and video-shotcraft. One style per film; script gate first.
- GROWTH RULES (2026-12-05): `GROWTH-RULES.md` decides lane, language, first second, ending, fingerprint, originality, packaging and the publish gate, and wins over older lines on those points. Lane: English why-stories only.
- STYLE BIBLE (2026-11-20 night, supersedes the character/world-colour lines below): templates/style-bible/ is the single source for the look: characters, world, colour, light, materials and camera. Every look-related agent is briefed ONLY with templates/style-bible/BRIEF-TEMPLATE.md and must hand in a filled 04-CHECKLIST.md with side-by-side images.
- RENDERER (2026-11-20): animated films are made in Blender (templates/blender: scripted, headless EEVEE) using the CC0 library + procedural hero assets + the bean kit, with the speed presets (target ~2-3 h per film on the M3). Real-world topics may use the real-clips editorial format (films/gta6-cops/edit). The three.js pipeline is legacy.
- Clean, detailed, professional 3D worlds like the competitor's: modelled buildings, vehicles and props with real form, soft shadows and ambient occlusion. Never flat primitive shapes or saturated colour standing in for detail. Use templates/library (CC0 models) for environments and props. Build procedurally only when no model fits.
- The world ACTS on every phrase. Nothing frozen. The camera travels with purpose; no random zooms or giant crops (templates/style-bible/VISUAL-GRAMMAR-V7.md).
- Short word labels and counters in the world (signs, tanks, screens). Words are allowed; real logos are not. NEVER plain paper receipts/tickets/notes with small text (2026-11-20): show money as physical cartoon props (stacks, flying bills, coin piles), a key document only as a full-frame designed insert (bold illustrated type, colour, seal) for ~1.5-2 s, and numbers built big into the world.
- Characters (2026-11-20, supersedes the old cast): competitor-style beans (templates/blender/lib/bean2.py): a big ivory/light-tan head with a heavy slightly varying outline; FACE = white eyes with small dot pupils, heavy half-lid eyelids, short angled thick brows, a small mouth, default deadpan/smug (not smiling); a LONG pill body (legs ~1.1-1.3x the torso) that IS the garment (one bold flat colour + 1-2 graphic details, no button/pocket clutter); limbs = thin black ink lines with SOFT curved bends (never round shaded tubes, never sharp angles); hands doing something, never hanging stiff; illustrated (soft gradient + grain), not a toy/mascot; small white mittens; smooth simple hair caps with a few ink strands, or hats. Check against references/frames before every film.
- World colour (2026-11-20): stylised and film-like, never realistic neutral colouring: saturated complementary palette (deep blue/teal shadows vs warm glowing practicals), bold patterns, bloom/glow, ink outlines on props, painterly sky.
- DOODLE STORY TALES in-world x2 (replaces STICKY TALES, 2026-11-26): the hero's shirt + one sign/prop, one of them in the middle third, each readable >= 1.5 s (engine/brand.ts).
- The twist or payoff is shown on screen at the moment it is spoken.
- Voice: the owner's ElevenLabs take at 1x. Trim only silent gaps over .25 s. Scripts never use [whispers] or [short pause]; no "..." pauses. Scripts stay verbatim unless the owner approves an edit, and facts are checked before writing.
- No flags, insignia, real logos, maps or real politicians. No synthesized music. CC0 SFX only.
- Delivery: 1440x2560, 30 fps, H.264/AAC 48 kHz, -14 LUFS, v3 captions; a cover with 2-3 words inside the centred 3:4 crop; title + description; ~/Downloads/Sticky-Tales-Instagram-Uploads/<NN> <Title>.mp4.
- Estimates: give the realistic single number, not a padded upper bound.

## Stages and gates. Each gate must PASS before the next stage starts.

### Stage 1: script (owner-supplied or written for him)
- [ ] Facts verified with sources; numbers consistent.
- [ ] Hook <= 12 words; every sentence adds a new fact or turn; twist at 55-85%; the ending adds something new (templates/qa/STANDARD-V6.md section 1).
- [ ] `GROWTH-RULES.md` gate items 1, 4, 6, 7: in lane; value written in one line; topic searched and our angle differs; structure and ending differ from the last two films.
- [ ] `MASTER-PROMPT.md` run: problems scored, angle picked, text and verbal hook, Hook/Value/Solution/CTA.
- [ ] Craft card (`CRAFT-CARD.md`) filled in the script; `templates/qa/script_gate.py` passes.
- [ ] An `OWNER LINE:` (the owner's own line, joke or opinion) is in the script; ask for it, never invent it.
- [ ] Frame 0 shows the danger, surprise or rule itself, readable with sound off (no standing or waving character, no abstract macro).
- [ ] ElevenLabs-ready: no [whispers]/[short pause]/"...".

### Stage 2: action board (before any 3D)
For every script phrase: what physically happens in the world, where the camera starts and ends and why, the labels and counters visible, the SFX.
- [ ] "Sound off" test: each line's planned frames say the sentence.
- [ ] One continuous world per location, established once (aerial), then moved within.
- [ ] Plain push-ins are at most 1 in 4 moves; close-ups only for a reason (reaction, prop reveal), framed by preset, never random crops.
- [ ] Library assets chosen per shot from templates/library/CATALOGUE.json.

### Stage 3: lookdev, shown to the owner
Stills alone are not enough. Deliver:
- a character sheet
- 6-8 style frames built with library assets and real lighting (HDRI + sun shadows + AO)
- AND a 10-15 s moving animatic of the opening (camera + world motion, voice on)
- [ ] `templates/qa/checkpoint.py <animatic.mp4>` passes (flat frames 0, zoom-dominant moves <= 20%) and its filmstrip (competitor top, ours bottom) shows the world changing, the camera travelling, and clean readable frames.
- [ ] Look & story review written to review/rubric.md using templates/qa/REVIEW-RUBRIC.md (all 12 = yes).
- [ ] Look metrics vs the competitor (look_metrics.py): mean L* 45-58 with deep shadows, chroma >= the competitor's, no single-hue wash.
- [ ] Owner approval of the motion, not just the stills.

### Stage 4: film
- Build in Blender from templates/blender (kit) and templates/library (models), following templates/style-bible. Everything is a pure function of the frame number. Cues are word-keyed (cues.ts).
- [ ] Clipping guard: the camera never enters a body or prop (per-frame check); positions reset on every shot change.
- [ ] Character overlap check (Blender: templates/blender/lib/qa_overlap.py): no character intersects furniture/sets or another character (> 1 cm), except intended contacts; natural bent-limb poses; no composition held > ~3 s.
- [ ] Flat-frame scan: luma std < 14 outside the caption band = fail.
- [ ] checkpoint.py on the full preview passes; REVIEW-RUBRIC.md redone on the full film.
- [ ] STANDARD-V6 numeric gates (qa/gates.py) as a secondary check only. They do not prove quality.
- [ ] Coordinator review of a full 0.4 s filmstrip and a 1-s frame grid. A still-frame grid alone is never enough to call a film done.

### Stage 5: sound, final, delivery
- [ ] SFX: high-quality, instantly recognisable recordings from licensed free libraries (Pixabay / Mixkit / Freesound CC0; every licence logged in audio/sfx-pro/LICENSES.md); never synthesized or game-ripped; 6-12 per 10 s, each tied to a visible event, well under the voice (beds -26 to -30 dB), no UI beep spam; -14 LUFS.
- [ ] 1440 final + short_qa + flat-frame scan + clipping report; cover; title and description.
- [ ] Owner has watched the whole film before it is scheduled (`GROWTH-RULES.md` gate item 9).
- [ ] 48 h after publishing: log stayed-to-watch and average percentage viewed in `films/RESULTS.md`.
- [ ] Deliver, commit (git-ignore mp4 > 95 MB), and append a lesson to the "Lessons" section below.

## Process rules for the coordinator (Claude)
- One film goes through stages 2-3 with the owner before parallel production. Run films in parallel only once the method is proven on a pilot.
- Do not approve or report "checks out" from still grids. Watch the motion via filmstrips.
- Keep the Mac awake during long jobs (caffeinate). If interrupted, write films/RESUME-*.md.
- Agents work only in their own folders, and shared files get appended, never rewritten. When several films render in parallel, an agent stops only its OWN render (kill the PID it launched, never `pkill -f` with a pattern that matches other films), deletes only its own render cache, and checks free disk (>= 10 GB) before starting a 1440 final.

## Lessons (newest first)
- 2026-11-20 Private competitor match study: our worlds were 2x too dark, over-saturated, with ~1/3 of the competitor's lines, glossy, shot on 30 mm from far; our characters had mittens, shoes, white eyes and uniform thin outlines; 70-78 % of our screen time was medium/full-body group shots, with no close-ups, low angles or transitions. Fixed by the style bible + look_gate.py (competitor frames 8/8 PASS, our films 32/33 FAIL, the match test PASS).
- 2026-11-18 Five parallel 1440 renders filled the disk (0.3 GB free): failed renders, a WebGL context loss and black frames. One agent's `pkill -f` pattern also killed other films' renders. Fixes: own-PID kills only, a free-disk check, and frame-count + flat-scan verification before delivery.
- 2026-11-18 Owner APPROVED the library look test (now templates/style-bible/refs/ours/approved_quality-lab-look-test.jpg): "pretty perfect and awesome, keep that up". It is the visual benchmark for every film.
- 2026-11-18 Frozen Tunnel rejected. The cause was primitives + saturated colour (read as a 2D kid's drawing), frozen particle water, zoom-only camera, and random close-ups. Fixes: this playbook, the library, the shots, the animatic gate.
- 2026-11-17 Rain Car: the camera flew through the waitress's head. Add a clipping guard and a flat-frame scan, and check bystanders too.
- 2026-11-16 Plane Oxygen: the owner liked its camera. A jet fly-by hook, a push through the window, and an x-ray cutaway with a glowing path were reused in later films.
- 2026-11-16 Forehead Tattoo rejected (slow start, weak script). This led to STANDARD-V6 hook/pace rules.
- 2026-11-16 Costume standard approved (forehead-tattoo v3).
- Older: see PRODUCTION_MEMORY.md.
