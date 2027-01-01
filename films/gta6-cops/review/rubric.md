# Look & story rubric: GTA 6 Cops (2026-11-19, 540 preview v2 vs the v8 benchmark films/_quality-lab/assets/look-test.jpg)
Evidence:
- qa/checkpoint/filmstrip.jpg (first 15 s)
- qa/checkpoint-all/ (full film)
- review/grid-1s.jpg
- 540 stills in qa/full-frame-*.png

Checkpoint (full 45.6 s):
- flat frames: 0 (PASS)
- zoom-dominant share: 0.081 (PASS)
- world motion: 0.885
- longest frozen-world stretch: 1.5 s
- clip guard: 0 hits

| # | item | answer | notes |
|---|---|---|---|
| 1 | detailed 3D world, not primitives | PARTLY | Library city (132 pastel buildings, palms, parasols, traffic, real moving sea) with an HDRI sky, 4k sun shadows, SSAO (verified on in the diagnostics) and ink. Still Kenney low-poly, so it is less dense than "AAA". |
| 2 | colour saturated + natural, real shadows | YES | v8 lab light recipe (lower ambient, warm sun, warm grade); glossy clearcoat cars. Exception: the garage (L11) is still a little washed out. |
| 3 | water / fire / smoke look real | YES | The sea uses water.ts WaterSurface (in the background). The paint and clothes smoke puffs read as smoke. |
| 4 | one clear subject per frame | PARTLY | Most frames have one clear subject. In the hero medium shots (2-4 s, outfit), the coupe body fills the frame and he shows only above the window sill; the windshield reads as white reflective glass. |
| 5 | every move has a purpose | YES | Chase cam, track, orbit reveal, crane up/down, whip montage (clues), crane to the hot zone, dolly, double-take whip, lead cam, settle on the poster. All are named in the action board. |
| 6 | travels through one continuous space | YES | One boulevard world. Cuts happen only at the clue montage, the dusk street, the alley, the garage and the return to the boulevard. |
| 7 | close-ups by preset | YES | Clue macros: monitor medium, plate macro, over-the-CCTV. The double take is a medium on the cop. |
| 8 | sound off: frames say each line | YES | Every line is tied to a HUD/radar change (stars hollow/red/flash, clue badges, HOT ZONE on the radar) plus a world action. |
| 9 | something physical on every phrase | YES | Except a 1.5 s hold during "who did it" / the alley start (26-27 s). |
| 10 | word labels readable >= 1 s | YES | GOLD & GEMS neon, SUSPECT FILE monitor, B3AN plate, PAINT SHOP neon, WANTED/UNKNOWN poster, NO MATCH stamp, plus game pop-up cards. |
| 11 | twist shown at its line | YES | On "identity" (f1309) the poster face dissolves to "?" and NO MATCH stamps. |
| 12 | STICKY TALES x2, one in the middle third | YES | Corner billboard (L4, ~11-12 s); dusk-street billboard (L8, 23-26 s, middle third); hero tee; garage sign. |

## Honest verdict
Not all 12 are "yes": items 1 and 4 are only partly met.

What still needs fixing before the 1440 final:
- **Hero medium shots (2-4 s and the outfit beat):** pull the camera back and higher, so his face, the open window and the car all read.
- **HOT ZONE in the aerial (31-32 s):** the red dome is weak; only the radar circle reads. It needs a stronger ground glow.
- **Garage exposure:** it is still a little washed out.

## Fixed in this revision (owner/coordinator notes)
- v8 lighting: SSAO on with the lab parameters, ink distFar 220, warm sun, warm grade, 4k shadows.
- Cars: glossy repainted cars with glass; emissive red/blue light bars plus light spill on the road; contact shadows under cars.
- Text and UI: the block-text tags are gone (neon signs instead). Seven polished game pop-ups with icons, slide-in and soft shadow.
- Radar: larger and cleaner.
- HUD: scale 1.3 in the corner. During L4-L7 the HUD is centred and the world behind it is blurred and darkened.
- No moustaches on any bean; the disguise is a bandana mask plus shades.
- L13 is short and clean: the stars blink out, then the COPS LOST card shows.

## Re-review, preview v3 (after the coordinator's notes)
This review uses the pro mix muxed in.

Checkpoint (full film):
- flat frames: 0
- zoom-dominant share: 0.09
- clip guard: 0 hits

Changes:
- **L1-L3 restaged:**
  - L1: chase cam, then a side track with the car and a cruiser, then a front 3/4 medium. The hero cars are now glossy convertibles, so his face, cap, shades and smirk read.
  - L2: a wide track past the GOLD & GEMS neon and the shattered window.
  - L3: a cut to the CCTV heads swivelling after the car, then a cut to the witness pointing with her phone.
- **L9:** he is visible peeking from the parked car while the stars are red.
- **L11:** the garage exposure is down, the puffs are smaller and the depth of field is off, so it is sharp. Each change reads: new blue car, hoodie, bandana.
- **L10:** a glowing red HOT ZONE dome over the blocks, and the aerial is wider.

Updated items:
- **Item 4 (one clear subject): now YES.** The giant-door frames are gone.
- **Item 1 (detailed world): still PARTLY.** It is a Kenney low-poly library city, though dense and lit with the v8 recipe.

Known minor issues:
- ~0.3 s of mostly sky at the start of the CCTV cut (8.0 s).
- The car swap at 33 s reads a bit small in frame.
