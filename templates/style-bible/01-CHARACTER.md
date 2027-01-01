# 01 Character guide

> The raw match-study files named below (`films/_match-study/`) were removed on 2027-01-02. The numbers in this document are the record.

Measurements come from the private match study (`films/_match-study/character/measurements.md`, `gaps.md`) and the owner's feedback rounds of 2026-11-20 (FEEDBACK.md). Units:
- **hw** = head width including the outline.
- Blender values assume head radius R = 0.21 m, so hw ≈ 0.42 m.

Pictures: `refs/characters/` (competitor cutouts `cut_*.png`, annotated crops `anno_*.png`, `expressions.jpg`) and `refs/ours/` (approved and rejected versions). Open them before you start, and put your render next to them before you finish.

## 0. What the owner has rejected (don't repeat)
| Version | Owner's words | What was wrong |
|---|---|---|
| v2 bean2 | "hands and legs roundy… our clothes and hairstyles are very bad" | round shaded tube limbs, cluttered garments, lumpy hair |
| r5 | "legs shorter than ours… elbow too sharp… eyes and expressions too bad… ours looks like a cartoon figure" | legs ~2x torso, angular elbows, big black mascot eyes with a default smile, flat vector shading |
| r6c | "the border is still not perfect… eyes and smile come in different styles" | neck line hidden on the front; one face design for everyone |
| v9 bean3 proof | "what the hell is this cartoon-type world and characters" | flat unlit (near-emission) shading: characters looked like flat stickers |

The consistent message: the character must look like a **3D-rendered, softly lit object with a drawn ink finish**, not a flat drawing, not a toy mascot and not a realistic 3D model.

## 1. Proportions
| Part | Rule | bean3 value |
|---|---|---|
| Head | Big, round, slightly WIDER than tall (W:H 1.03-1.05). About 1/3 of the total height including hair. | R 0.21 (sphere; ellipsoid head is a known gap) |
| Body (the "pill") | Visible height ≈ 1.0 head height. Width 0.58-0.76 hw, varying per character (thin, average, chubby). Slightly pear-shaped: wider at the bottom (taper ~0.90). No neck: the head sits directly on the body. | H 0.48, W 0.27-0.33, taper 0.90 |
| Legs | Thin straight ink lines, 1.25-1.4 head heights below the body, parallel, set at ±0.25 body width. Never longer: the owner rejected long legs. | leg 0.58, hip_x 0.072 |
| Arms | Same stroke as the legs. They start at the TOP of the body side, just under the head, overlapping the shoulder line. They reach roughly to the bottom of the body when hanging. | known gap: ours start ~0.12 m lower |
| Overall | Full body ≈ 3 head heights. Big head, small slim body, thin limbs. | |

## 2. Clothes, hats, hair
- **The pill IS the garment.** One bold flat colour per character. Details are DRAWN AS LINES or small flat shapes:
  - pocket outlines with flap lines
  - a collar V or a single collar button
  - a belt band about 20 % up from the bottom with a coloured buckle
  - shoulder seam lines
  - a badge or star
  - one stripe or band

  Use at most 2-3 details per character.
- **Never** modelled buttons, lapels, pockets that stick out, jagged hems, layered jackets or printed photo textures. The owner said: "I never see such clothes in the competitor's."
- **Hair** is a smooth cap shell in one flat colour, with an ink outline and 1-2 ink strand lines:
  - a side-part cap covering the top ~30 % of the head
  - a bob down to eye level, never to the chin
  - a single curled tuft, a ponytail, spikes or a quiff

  Never lumpy, sculpted, realistic or bowl-cut-on-everyone. Each named character has a different hair silhouette.
- **Hats** are bright, simple and sit HIGH: the band ~20-25 % down from the head top, never covering the brows.
  - Flared crowns about 1.15 hw.
  - A thin visor sliver, not a slab.
  - One big simple emblem (a star, a round badge).
  - Hats CAST a soft shadow on the head (see §4).
- **Colours:** saturated but clean (royal blue `#2b58c4`, teal `#2fa98c`, tomato, tangerine, raspberry, olive, sunflower). Each character in a scene has a different body colour that also differs from the set behind them.
- **Brand:** the hero wears the STICKY TALES tee (`tee_brand`), readable for ≥ 1.5 s at least once.

## 3. Hands, feet, eyes, mouth
**Hands**
- Small SOLID BLACK (ink-colour) round blobs, diameter ≈ 2.2x the arm stroke (bean3 r = 0.0175 m).
- No white mittens, no thumbs, no fingers.
- A resting hand may occasionally be a hollow ink ring.
- Hands are always DOING something: holding a cup or phone, on the hip, pointing, gesturing. Never hanging stiff.

**Feet**
- NO shoes. The leg line ends in a tiny forward hook about 2-3 stroke widths long.

**Eyes** (the face that reads "smug/bored", the channel signature)
- Two small solid DARK GREY ovals (`#2e282c`, never pure black, never white sclera with pupils).
- Size: ~10 % hw wide, ~12 % hw tall. Centres ~27 % hw apart, at ~50 % of head height.
- A heavy flat EYELID BAR (ink, ~2.3 % hw thick, ~1.3-1.4x the eye width, overhanging both sides) cuts the TOP of each eye.
- Default cut 25-45 % of the eye (deadpan/smug). The lid angle carries the emotion.
- Big black mascot ovals were rejected (r5). The eyes must stay SMALL.

**Brows**
- Separate thin arcs (~2-3 % hw thick, 15-20 % hw wide), ~12-19 % hw above the eyes, curved.

**Mouth**
- Small, low: ~68-72 % of head height.
- Default: a flat bar ~16 % hw wide, or an off-centre smirk curve.
- Open: a dark half-oval with a flat top and a round bottom, with optional teeth when grinning or shocked.
- Colour dark grey-brown `#2a2024`, never red.

**Extras**
- Glasses are thin round ink rings ~1.4x the eye width, with the lid-cut eyes inside.
- A moustache is a bold black handlebar right under the nose line, as wide as the eye span.
- A sweat drop (light blue) shows stress, and a red face flush shows anger or embarrassment.

**Face styles per character** (bean3 `face_style`)
- `lid` default, `halflid`, `worried` (wider, sad brows), `narrow` (suspicious), `roundglasses`.
- Every named character in a film has a distinct face style or accessory.

## 4. SHADING: THE MOST IMPORTANT SECTION
The competitor's characters are LIT LIKE 3D OBJECTS in the scene. Our flat-shaded versions are exactly why the owner says "cartoon-type". See `refs/characters/anno_shading*.png`.

**Head**
- Lit by the scene's key light, with a SOFT spherical falloff.
- The lit area is ivory `#f6f5f2` (day). It rolls off over a WIDE soft gradient (about 40 % of the head) to a cool grey-lavender `#c9ccd8` on the shadow side and under the chin.
- No hard cel band, no visible terminator line.
- A slightly darker airbrushed rim inside the outline on the shadow side.

**Cast shadows ON the character** (this is what makes them 3D)
- Hat brims and hair cast a soft cool shadow band on the forehead (the cowboy reference).
- The head casts a soft shadow onto the top of the body.
- Arms cast faint shadows on the body.
- The character casts a soft contact shadow on the floor and furniture.

**Body and garment**
- The same principle on a cylinder: a lighter centre, darker sides, and the shadow side ~25-30 % darker in value with the hue shifted toward cool.
- The garment colour stays recognisable in the shade (it never goes grey or black).

**Light colour**
- The character takes the scene light colour:
  - a warm bulb turns the head cream `#f3e0c8` with a soft hotspot
  - night turns it bluish-lavender on the shadow side
  - a window turns it bright neutral-cool
- A rim light from a practical behind is welcome at night.

**Never**
- flat unlit colour (emission or near-constant ramp)
- hard two-tone cel bands
- glossy or specular highlights
- realistic skin, subsurface glow or visible noise or grain

**Limbs**
- Flat ink (unshaded). They are lines, not tubes.

**Blender recipe** (start here, then match the crops):
- Diffuse BSDF → Shader to RGB → a ColorRamp with a WIDE smooth gradient (e.g. stops at 0.15 and 0.75, ease) → mix between the authored shade colour and lit colour.
- Shadows stay ON (EEVEE soft shadows, light radius ≥ 0.3 m) so cast shadows fall on the head and body.
- Add a Layer Weight/Facing multiply (~0.85 at the rim) for the airbrushed edge.
- Use the SAME key direction as the set.
- Check: render the head under the scene light, crop it 4x and put it next to the annotated competitor crop. If ours looks like a flat white disc, it fails.
- Light-response test (README kit proof): the same character in 3/4 view under daylight AND under a warm practical. The environment must change the character's light, including under the hat and the chin. Move the key from left to right: the shading and the hat shadow must follow.
- Contact test: a short MOVING clip of a hand picking up and holding a prop (not only a posed sheet). The hand stays on the prop, with no float or penetration.

## 5. Outline weight (it varies)
| Line | Weight (fraction of hw) | Notes |
|---|---|---|
| Head outline, top and lit side | 1.5-3.7 % | thin |
| Head outline, chin and shadow side | ~6.5 % | heavy; pressure-weighted, like a pen pressed harder underneath |
| Head/body seam (front arc) | ~6.7 % | the heaviest line on the figure; a continuous arc across the FRONT |
| Body outline | 4.5-6.7 % | heaviest at the bottom |
| Limbs | 4.5-5.2 % | uniform, flat |
| Clothing detail lines (pockets, seams) | ~1.5-2 % | darker shade of the garment colour or ink |

- Ink colour: a very dark warm grey/navy `#1c1820`, not pure black.
- Lines may taper slightly at the ends. Our uniform tubes are a known gap, and hand-drawn taper is a bonus.
- Scale line widths with camera distance so close-ups don't turn into black blobs. The v9 proof needed 0.5x on close-ups and 0.8x on mediums.

## 6. Expressions and acting
- **Default face:** deadpan/smug (half lid, flat or smirk mouth), not smiling.
- **Range:** smug, bored, suspicious (narrow), worried (wide eyes, sad brows, sweat drop), shocked (wide open eyes, open half-oval mouth with teeth), angry (low angled brows, red flush), laughing (closed arc eyes, open mouth), sleepy. Expressions must read at phone size: exaggerate the lids, brows and mouth. Mild expressions were a weakness in the v9 proof.
- **Poses:**
  - soft curved bends at the elbows and knees (never ruler-straight, never sharp angles)
  - weight on one leg
  - head tilt
  - a hand on a prop
- **Acting:** every character-led beat has ONE purposeful action OR a legible reaction: pour, carry, phone, point, slam, hold up; or look at the photo, hesitate, look at the person. An intentional pause, an eyeline or a settling hand is valid. Never add a random prop gesture just to keep hands busy. Stress is physical (hands up, slump, sweat). Faces turn toward the camera on key lines. Eyelines must make clear WHAT the character is looking at or deciding (05-DIRECTION §3).
- **Timing:** snappy, with anticipation and overshoot (`anim2`). No floaty slow moves.
- **QA:** zero penetration into furniture or other characters (`qa_body` 0 failures), and hands land exactly on what they touch.

## 7. Cast design checklist (per film)
- 1 hero + up to 3-4 named characters, each with a distinct silhouette (hair or hat shape, body width, body colour, face style or glasses).
- Our own designs. Never recreate a competitor character (no police officer copied from their short, no "kid with glasses in teal" copy).
- Make a character sheet before any film:
  - full-body turnaround (front and 3/4)
  - 3 acting poses
  - 6 expressions
  - a close-up under the film's actual key light

  Put it next to `refs/characters/cut_*.png` at the same scale, and fill in 04-CHECKLIST §A.
