# 02 World guide (sets, colour, light, glow, materials)

> The raw match-study files named below (`films/_match-study/`) were removed on 2027-01-02. The numbers in this document are the record.

Sources:
- the private match study: `films/_match-study/world/measurements.md`, `gaps.md`
- owner-approved looks:
  - the library look test, "pretty perfect and awesome"
  - the Onoda lookdev, "absolutely brilliant, looks real and perfect as competitor"
  - the Blender pilot, "can outshine the competitor"
- every world rejection, listed in §0

Pictures: `refs/world/` (annotated competitor crops and palettes) and `refs/ours/` (approved_* and rejected_*).

## 0. What the owner has rejected (don't repeat)
| When | Owner's words | What was wrong |
|---|---|---|
| Frozen Tunnel 11-18 | "2D kid's drawing, water isn't water, static" | primitives + saturated flat colour, frozen props |
| Wallet Road 11-13 | "very bad street views… don't drift from shadow and depth, colour and glow" | flat box streets, warm-on-warm front light, no glow, sky hidden |
| Blender v2 11-20 | "realistic colouring, boring, not satisfying" | realistic neutral PBR street with a neutral grade |
| Japan/Finland 11-20 | "still not comparable for some reason" | 2x too dark (median luma 44-113 vs 175-211), 16-45 % near-black, over-saturated (0.45-0.61), 1/3 of the lines, glossy reflections, a 30 mm lens far away, sparse rooms |
| v9 proof 11-20 night | "what the hell is this cartoon-type world" | flat emission paint, raw box props, no shading or AO: a vector cartoon |

Lose the 3D form and it is a "kid's drawing". Lose the stylised palette and ink and it is "realistic, boring". Go dark and heavy and it is "not comparable". The target sits between all three.

## 1. The target in one paragraph
A bright, clean, high-key 3D render. Rounded modelled furniture and buildings with real soft shadows, ambient occlusion and light falling off across walls and floors. Painted, not photographic, textures on soft things. A saturated-but-soft palette with COLOURED shadows. Ink outlines on silhouettes and key edges. Glowing practicals. A painterly sky. Dense storytelling props. It should look like a frame from a stylised animated film, not a game engine, not a vector illustration, not a photo.

## 2. Form and depth (3D)
- **Modelled, rounded forms.** Bevel edges and subdivide soft furniture, judged at the FINAL camera size (not a fixed centimetre value for everything). Hard corners, thin sheet material and precise edges are right where the object needs them (a ticket, a blade, a window frame, a phone). Puffy cushions, domed retro fridges, rounded chairs, blankets with folds, curtains with folds. Never raw boxes or cylinders as finished props.
- Prefer `templates/library` CC0 models (Kenney/Quaternius stylised family) restyled to our palette. Build bespoke hero props only where the library has a gap, and model them properly (panels, rims, handles).
- **One style family per shot.** Don't mix photoreal Poly Haven props with toy models unless they are restyled.
- **Layered depth:**
  - a foreground element (furniture edge, plant, prop) in ~20 %+ of shots
  - the midground action
  - a detailed background wall or skyline
  - exteriors add soft atmospheric haze toward the back
- **Depth of field:**
  - none on wide establishing shots
  - mild on mediums
  - stronger on close-ups and prop inserts (f/1.8-2.8)
  - the Onoda look used blurred foreground framing well
- **Ambient occlusion and contact shadows** under every object, in every corner and where furniture meets the floor.

## 3. Colour
**Day interiors and exteriors (high key)**
- Typical median luma 150-215 (0-255): a DIAGNOSTIC for comparable shots, not a target. A sunlit village with a dark foreground (125) can be right. Compare a kitchen with a kitchen and a face under a hat with a face under a hat. Near-black under ~5 % (only ink lines).
- No dark woods, dark floors or black skies in day scenes.
- Use light woods, pastel or butter walls and white trims.

**Saturation**
- Soft and clean, mean ~0.28-0.40. Author the final colours directly.
- No global saturation lift (stylise's 1.45 lift made everything muddy), no AgX. Use the Standard view or a mild Filmic only if the colours are re-authored.

**Shadow colour**
- Shadows are a HUE-SHIFTED shade of the surface, never grey or black:
  - mint `#9af4d8` → teal `#449cb9`
  - yellow `#fbe06b` → ochre `#e0a94a`
  - white → lavender `#c6c5d5`
  - red couch → deep crimson `#76131d`
- Shade value ≈ 0.74-0.78x the lit value in day scenes (open, airy).

**Palette per location**
- Every location has its OWN 3-4 colour scheme, written in the action board before building. Examples:
  - butter-yellow + teal checker kitchen
  - mint stripes + coral bedroom
  - peach + teal café
  - blue night street + warm windows
- Never the same wall colour in every location (Japan had one blue wall everywhere).

**Night and dusk** (at most 50 % of a film)
- Dark but COLOURED: deep blue, violet or maroon shade (median luma 45-140), never black.
- ONE strong warm practical (a bulb, lamp, shop window or fire) with a soft falloff pool.
- A cool rim on the characters.
- Lit windows are warm `#ffd27a`-ish against a blue-violet sky.

**Complementary contrast**
- Cool shadows/ambient against warm practicals.
- Bold patterns are welcome: diagonal checker floors at 45°, striped wallpaper, gingham, rugs with rings or borders.
- Sampled competitor palettes are in `refs/world/palette_*.png`. Use lighting and palette references of comparable mood AND shot type.

## 4. Light and glow
**Shading model: LIT materials.**
- Real lights must shade the forms and cast soft shadows.
- A toon-ish ramp on top is fine: a Diffuse → Shader-to-RGB → wide smooth ColorRamp mixing the authored lit and shade colours, keeping real shadows.
- The emission "paint" shader (look_match `paint()`) is BANNED. It killed all form.

**Key**
- One soft key: sun or window, from the upper side, angle ~5-10° (soft edges).
- Never warm-on-warm front light from behind the camera (Wallet Road).

**Ambient**
- High and slightly cool (`#e8ecff`, strength ~0.5-0.7) in day interiors, so the shade sides stay open and coloured.

**Falloff**
- Brighter near windows and lamps, gently darker into corners and under furniture.
- A soft window light patch on the floor.
- Big flat walls carry a subtle gradient (lighter centre, darker corners). Perfectly even walls look fake.

**Practicals and glow**
- Lamps, bulbs, screens, signs and shop windows are emissive.
- Bloom ONLY on them: threshold ~1.0-1.2, moderate strength. Screens glow onto faces at night.
- No bloom wash over the whole frame, no vignette in day interiors, no fog that flattens colour.

**Exteriors**
- A painterly HDRI or gradient sky that is VISIBLE (blue to pale horizon by day; violet to deep blue with stars by night).
- Sun with long soft shadows. A blue haze in depth.
- Keep a visible share of sky/azure blue: the Wallet Road audit measured 6 % vs 24-27 % in the benchmark.

## 5. Materials and texture
- **Painted, not photographic.** Flat-ish colour with gentle variation on hard surfaces (walls, cabinets, appliances).
- **Texture goes on soft and natural surfaces:**
  - rug pile and fuzz
  - wood planks with grain lines
  - wallpaper stripes or patterns
  - curtain folds
  - fabric weave on sofas and blankets
  - brick and stone on exteriors, painted
- **No gloss, no mirror reflections:** our coated tables reflected the characters and read as CG. Allow at most a faint sheen on appliances and leather (roughness ≥ 0.4, specular ≤ 0.1).
- Screen-space reflections are off.
- Grain or noise must stay subtle and never look like photo texture or dirt.

## 6. Lines (ink)
- **Silhouette lines** on every prop and character, about 3-5 px at 1080 width for objects 2-3 m away. Use the inverted hull, scaled with distance (thinner near the camera).
- **Crease and edge lines**, lighter, ~1-2 px: cabinet door insets, door panels, window muntins, trims, the wall-to-ceiling and wall-to-floor corners (Freestyle at ~1.4 px, crease ~140°).
- Moderate overall. Lines define shapes; they do not cage every panel. If the frame looks like a colouring book, it is too much.
- Walls are one boolean-cut mesh (separate boxes make false seam lines). Insets are modelled so they get lines.
- **Text is excluded** from outlines. Letters stay bold and readable.
- Ink colour: dark navy/warm grey `#1a1a2a`.

## 7. Props and density (where the camera looks)
- **Diagnostic, not a minimum:** a FURNISHED ESTABLISHING WIDE typically shows 13-17 readable props plus small decals. Mediums and close-ups need only what supports the beat.
- **Every important shot names ONE subject to notice first and the background detail to QUIET** (05-DIRECTION §1). Intentional clear space behind a face, a moving part, a caption or a proof object is NOT a defect. In the night tower board, the repeated quiet blue windows are what make the single warm window work.
- Finland lesson: the yellow/cyan checker floor and bright ceiling out-shouted the drivers, at the same overall brightness as a competitor kitchen. Patterns and highlights must point at the subject or recede.
- **Every visible wall** carries 2-5 items at eye height: frames, a calendar, a clock, a shelf with objects, a phone, a poster with ONE short word, a plant, bunting.
- **Surfaces** have clutter: desks, counters and tables carry mugs, papers, books and gadgets. The floor has a few items too: slippers, a bag, a ball.
- **Nothing empty** for more than ~25 % of the frame width. Large bare floor, rug or ceiling bands are failures:
  - the v9 proof had half-frame rugs and empty ceiling bands
  - fix it with framing (03-CAMERA) and with lamps, beams or shelves
- **Storytelling first:** props relate to the script, and the hero prop of each line is big and readable.
- **The world ACTS:** doors swing, screens change, objects fall or pour, practicals flicker on. Nothing frozen.

## 8. Signs, words, numbers, money
- Short words in the world are encouraged: shop signs, a menu board with 2-3 big lines, posters with one word, LED counters, giant numbers built into buildings (competitor short20: floor numbers on a tower).
- No real logos, flags, maps or politicians.
- **NEVER** small text on paper props: receipts, tickets or notes (owner 2026-11-20).
  - Money is physical and cartoonish: stacks, flying bills, coin piles.
  - A key document appears only as a full-frame designed insert (bold illustrated type, colour, a seal) for ~1.5-2 s.
- **Brand:** STICKY TALES appears on the hero's tee AND on one in-world sign or prop, one of them in the middle third of the film, each readable ≥ 1.5 s.

## 9. Blender setup summary (EEVEE)
- Blender 5.3.0 EEVEE. 1080x1920 (upscale to 1440 at encode), 16-32 samples as needed for soft shadows. View transform Standard (or re-authored Filmic); record the exposure.
- Soft shadows are set PER LIGHT (radius for point/spot/area, angle for sun, plus shadow jitter if needed); there is no global toggle since EEVEE Next. AO via the world/material settings available in this build; check the actual UI or API rather than older tutorials.
- Lit toon-ramp materials as above. `look_match.paint_checker`/`paint_pattern` logic is fine for patterns, but feed it into LIT shading, not emission.
- Ink: `look_match.ink()` (hull + Freestyle) with per-shot width scaling. Exclude text collections.
- Grade: no saturation lift; bloom = compositor Glare node type 'Bloom', threshold ~1.1, only where a practical deserves it; no vignette (day), no fog (interiors).
- Check `templates/qa/look_gate.py frames` as a FLOOR (brightness, black share, saturation, line density). Then do the side-by-side crop review (04-CHECKLIST §B), which is the real gate.
