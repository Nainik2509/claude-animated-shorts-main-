# Visual reference pack (private, internal)

Competitor images here are for private style study only. Never publish, upload or copy characters or shots from them. Every image has a burned-in label strip that says what to look at. Sources are `references/frames/shortNN_0060|0180.jpg` (540x960) and `references/sheets/shortNN_sheet.jpg` (10x6 cells of 180x320, about 0.9 s per cell, `rRcC` = row/column from 0). Crops are upscaled 2x with Lanczos, so treat them as shape/colour guides, not as sharp detail.

## characters/

Transparent cutouts (RGBA PNG, ink outline kept). Most are u2net plus GrabCut. Burned-in captions were inpainted, which leaves a slight smudge where a caption crossed the body.

| File | What it demonstrates |
| --- | --- |
| `cut_short10_kid-glasses.png` | Full body: shaded white head, hair cap with tuft, wire glasses, slim green bean torso, stick legs with hook feet, blob hand holding a mug |
| `cut_short20_smug-bust.png` | Bust under one warm bulb: cream head with a darker lower half, cylindrical blue torso, heavy outline (dark limbs lost against the dark wall) |
| `cut_short08_face-closeup.png` | Large head close-up: white centre with grey falloff, lid-bar eyes, name badge and logo patch on a flat red shirt |
| `cut_short04_cowboy.png` | Cowboy: brim shadow on the head, moustache and straw, shirt plus vest outer layer, stick legs |
| `cut_short14_blacksmith.png` | Fire-lit head turning orange-cream, apron over shirt, moustache, thin arm gripping tongs (legs missing) |
| `cut_short09_desk-pair.png` | Two-character staging with the desk kept for scale: seated kid with shoes and a leaning suit guy |
| `cut_short10_officer.png` | Police officer from a sheet cell: peaked cap with star, navy uniform, belt, badge (low-res, use for shape only) |
| `cut_short13_vendor.png` | Small background character: striped outfit; at about 200 px tall the silhouette still reads from one colour block plus stick legs |
| `anno_shading-head.png` | Head falloff from white centre to cool grey, darker band inside the rim, hat cast shadow, warm bulb and fire light turning the head cream/orange |
| `anno_shading-body.png` | Torso as a soft cylinder: lighter centre, darker sides, head shadow on the chest, arm crossing the body, highlight on a rounded back |
| `anno_hands.png` | Hands as solid dark round blobs with no fingers, gripping a mug, ticket and tongs, and resting on the chest |
| `anno_feet.png` | No shoes: tiny hook feet and stubs; shoes only as a costume exception |
| `anno_eyes.png` | Dark oval eyes cut by a heavy lid bar, thin brow arcs, small mouth line, moustache in place of a mouth |
| `anno_outline.png` | Line weight: thin on the lit top, heavy at the chin, heavy head/body seam, thin hair-cap creases |
| `anno_clothes.png` | One flat garment colour plus line-drawn badge, patch, placket, pockets, belt and buckle; single outer layer (vest, apron) |
| `anno_hats-hair.png` | Hair cap with tuft, cowboy hat with brim shadow, police cap with star, bucket hat with lures, baseball cap |
| `expressions.jpg` | 20 labelled face crops from the sheets: smug, bored, worried with sweat, embarrassed red flush, angry, squint, shouting, terrified, shocked, laughing, happy, grin, sleepy |

## world/

| File | What it demonstrates |
| --- | --- |
| `anno_day-interior.png` | short10 kitchen, short09 classroom, short10 living room: high-key wall colour, window light patches and beams, coloured shadows, falloff to corners |
| `anno_furniture.png` | Puffy rounded couch and armchair, rounded fridge with notes, soft cushion seams, bevelled chunky wood |
| `anno_textures.png` | Crochet rug rings, wood planks and grain, patterned wallpaper, lace curtain folds, quilted red wall, deck planks in perspective |
| `anno_prop-density.png` | 2-5 hung items per wall: calendar, wall phone, window; banner, poster, flag; framed picture, sign |
| `anno_lines.png` | World ink hierarchy: heavy silhouettes against light inner creases and trim (desk, village house, kitchen counter) |
| `anno_night-mood.png` | Coloured darkness plus one warm practical: single bulb (short20), night tower with one warm window (short09), bulb-lit bookie room (short02), neon street (short16) |
| `anno_exterior-day.png` | Western street (short04), village (short13), desert tower (short19): puffy outlined clouds, layered depth, blur on far layers, warm ground with blue shadows |
| `anno_signs.png` | Story words and numbers built into the world: floor numbers 1-14 on a facade, lottery prize text, CRASH SURVIVORS banner, PRIZE HALL sign |
| `palette_short10.png` | Day kitchen palette (10 k-means colours with hex and pixel share) |
| `palette_short09.png` | Day classroom palette |
| `palette_short07.png` | Day bedroom palette (mint wallpaper, wood, rainbow rug) |
| `palette_short04.png` | Exterior day palette: western street |
| `palette_short13.png` | Exterior day palette: village |
| `palette_short19.png` | Exterior day palette: desert tower |
| `palette_short20.png` | Night palette: single bulb, warm brown-olive darkness |
| `palette_short02.png` | Warm interior palette: quilted red, bulb |
| `palette_short09-night.png` | Night palette: blue tower, one warm window |
| `palette_short16.png` | Night palette: neon violet street |
| `palette_short06.png` | Sign/prop palette: lottery ticket |

## ours/

These are our own approved and rejected examples, so agents can see the boundary. The label strips are green for approved and red for rejected, and quote the owner's words.

| File | What it demonstrates |
| --- | --- |
| `approved_quality-lab-look-test.jpg` | CC0 library look test the owner loved (real models, HDRI, shadows, SSAO): the benchmark for 3D depth and materials |
| `approved_blender-pilot-compare.jpg` | Blender pilot next to the old three.js look and competitor frames; led to the Blender standard |
| `approved_onoda-film-frames.jpg` | Onoda look recipe ("absolutely brilliant ... perfect as competitor"). These are frames at 6/16/28 s from `films/onoda/Onoda.mp4`, because the original `review/styleframes.jpg` is no longer present |
| `approved_camera-test-compare.jpg` | Match-study camera test. Use for camera language only (lens, distance, framing), not for the look |
| `rejected_v9-grid-r2.jpg` | "what the hell is this cartoon-type world and characters": flat paint, boxy props, unshaded sticker characters |
| `rejected_world-v9-grid.jpg` | Same v9 rejection, worlds only |
| `rejected_character-v2-r5.jpg` | "ours looks like a cartoon figure": legs too long, sharp elbows, mascot eyes, flat shading |
| `rejected_rent-a-dad-22s.jpg` | Japan upload at 22 s, "still not comparable": too dark and saturated, few lines, long lens from far away |

## direction/

From the owner's outside review (2026-11-20 night): paired crops for the six direction principles in `05-DIRECTION.md`. `index.json` gives each pair's principle, test and treatment. `visual-audit-board.html` is the original offline comparison board; open it in a browser.

| File | What it demonstrates |
| --- | --- |
| `ours33_r2c4.png` | Finland office: the checker floor, ceiling and signs out-shout the drivers (FOCUS fail) |
| `short20_r1c2.png` | Competitor: the bulb, dark wall and floor rings all point at the seated subject |
| `ours22_r3c7.png` | Onoda: the fire is the brightest point; the overhead + dark forest sell "alone" (positive) |
| `ours33_r4c5.png` | Finland: driver + car + cash show the subject, not why fines differ |
| `short17_r5c9.png` | Competitor: inside the slot machine, the hidden weighting made visible |
| `ours33_r3c7.png` | Finland ticket insert: strong; use it as a comparison surface |
| `ours32_r4c7.png` | Rent a Dad two-shot: closeness, but the pose can't show hired vs real attachment |
| `short10_r5c3.png` | Competitor: a couch foot and its floor mark fill the frame; the evidence is the shot |
| `ours32_r3c10.png` | Rent a Dad: the family photo is present but small; it could be the shot's subject |
| `ours26_r3c4.png` | Taipei cutaway places the hidden mass in the building (positive) |
| `short18_r4c4.png` | Competitor: a blueprint interrupts the scene to show what the test measures |
| `ours26_r4c5.png` | Taipei red piston against the gold mass: a strong specific insert (positive) |
| `ours30_r1c4.png` | Chenab bridge vs the Eiffel Tower: the scale reference earns the wide (positive) |
| `short19_r3c3.png` | Competitor: numbers inside a familiar object (an elevator panel) plus a pointing hand |
| `ours30_r4c3.png` | Chenab: the narrowing arch gap is the event; an insert of the joint could carry it |
| `ours27_r1c3.png` | F-15: the bank and perspective hide the missing wing (reveal not independently readable) |
| `short10_r1c5.png` | Competitor: a character, a measuring tool and a light isolate a tiny clue |
| `ours27_r2c9.png` | F-15 cockpit reaction: reads instantly; keep it AFTER the audience sees the wing (positive) |
