# GTA 6 Cops Don't Forget You: action board (PLAYBOOK stage 2)

Timing: timing.json (owner's ElevenLabs take, 1x, 1369 frames = 45.6 s). Every cue is word-keyed through cues.ts (`T.*`).

## One world, one geography
- **The city.** One continuous, original sunny coastal city. A beach boulevard runs along +x (palms, sea wall, beach, parasols, and a real moving sea from water.ts on the south side). On the north side are dense pastel library buildings: citycom/citysub, 132 lots, a second street, cross streets every 120 u, shopfronts, street lights, CCTV poles and parked traffic.
- **Light.** The light is v8: an HDRI sky, a warm low sun (golden hour), 4k soft shadows, SSAO, ink and a warm grade. The search runs at dusk and the garage scene is an interior.
- **Screen direction.** The chase ALWAYS moves left to right: the car heads +x, and the side cameras sit on the sea side, looking north at the city. The hero sits in the right-hand seat with that window down, so his medium shots also keep the left-to-right direction, with the shopfronts behind him.
- **The explanation is the UI.**
  - HUD: the Codex meter, six stars plus clue badges, top right at scale 1.3. It moves to centre-top at 1.6 only for lines 4-7.
  - Radar: our own round mini-map, bottom-left. It shows roads, the player arrow, red/blue police dots and the red HOT ZONE circle.
  - Captions: they sit at 57-77% height, clear of both the HUD and the radar.
- **Game pop-ups.** Polished pop-ups (an icon, a slide-in and a soft shadow) appear at only seven moments: WANTED, the four CLUE ADDED cards, RECOGNIZED and COPS LOST.

| # | frames | (a) idea the viewer must get | (b) world + HUD/radar visual | (c) camera: start -> end, move, why | (d) hero acting | (e) text in shot |
|---|---|---|---|---|---|---|
| 1 | 0-155 | You can shake the police chase, but they still know it's you | f0: the magenta getaway coupe tears down the boulevard with two police cruisers on its tail, light bars flashing red/blue and spilling onto the asphalt. The HUD has 3 flashing stars; the radar shows the arrow with red/blue dots right behind it. "lose the cops": the coupe boosts away, the cruisers fall back, the radar dots drop behind and the stars go hollow. "lose YOU": a CCTV camera snaps onto him, a 4th star flashes in and the face badge pulses | 0-56: the gameplay chase cam behind and above the car (`follow`, the game view, so viewers instantly read "GTA chase"). 56-98: `trackAlongside` medium on the hero at the open window (who we're with). 98-155: `orbitReveal` round to the front of the car (reveals his face for "YOU") | grips the wheel, smirks, arm out of the window and a little wave back at the cops, then a startled glance up at the CCTV on "YOU" | WANTED pop (f2) |
| 2 | 155-240 | It's not just the crime they remember | The coupe passes the robbed jewellery shop: GOLD & GEMS neon, a shattered window and a spinning red alarm light. The stars hold | `trackAlongside` from the sea side (car left to right, shop behind), wide enough for car + shopfront (purpose: show the crime scene he leaves) | smug, eyes forward | GOLD & GEMS neon sign |
| 3 | 240-308 | They remember the CLUES | Three CCTV cameras on poles swivel to follow the car, red LEDs blinking. A witness on the sidewalk raises her phone, then points. On "clues" and "behind" a CCTV badge and then a face badge pop into the HUD | continues `trackAlongside` and drifts a little lower, so the poles and witness pass between camera and city (follow the evidence) | glances nervously at the cameras | (badges only) |
| 4 | 308-353 | Look UNDER the stars | The coupe skids to a stop at a red light. The HUD glides from the corner to centre-top (scale 1.6), and an empty clue row sits under the six-star meter | `keyedPath` crane up and back over the intersection (motivated: from the street up to "the meter"; the sky gives the HUD clean space). A billboard (STICKY TALES) passes on the corner | stops hard, leans back | STICKY TALES billboard (brand #1, ~10.5-12 s) |
| 5 | 353-450 | The icons = what the police KNOW | Across the junction, a cop at a cruiser studies the SUSPECT FILE laptop on its hood. It has 4 empty "?" slots (FACE / OUTFIT / CAR / CCTV). Radio chatter plays | `keyedPath` crane down from the high wide into an over-the-shoulder of the cop at the laptop (from the meter to the police's own file) | (cop) types, leans in | SUSPECT FILE UI on the monitor |
| 6 | 450-604 | Four clue types | Each named clue gets a world macro plus its HUD badge popping in with a gold highlight ring and a CLUE ADDED card. "face": the hero's face photo fills slot 1 on the laptop. "outfit": a medium on his tropical shirt over the STICKY TALES tee (brand on the hero). "getaway car": the B3AN plate on the coupe. "CCTV": the corner camera's lens turns to him, then reverses to show what it sees: his car | 4 matched macros joined by `whipTo` smears (montage of evidence; each framed by preset: monitor medium, chest medium, plate macro, lens macro -> pull back) | poses for the "outfit" shot, adjusts his collar, then freezes as the lens turns | CLUE ADDED: FACE / OUTFIT / CAR / CCTV cards, B3AN plate |
| 7 | 604-687 | Stars = how exposed you are | Cruisers pull in one by one from behind, from ahead and from the cross street, boxing in the coupe. With each arrival a star fills, 1 to 6, ending in 6 flashing stars. The radar fills with dots | `orbitReveal` rising around the stopped car (the threat surrounds him; the orbit shows every arrival) | sinks in the seat, then hands up | EXPOSED label under the meter |
| 8 | 687-795 | Hollow = they know a crime happened, not WHO | Dusk, a quiet side street. Two cops sweep flashlight beams and find nothing; they shrug and a neon "?" glows above them. The stars are hollow and the radar shows no player arrow near them | `trackAlongside` the walking cops (we search with them). A STICKY TALES billboard is at the end of the street (brand #2, middle third, 23-26 s) | (cops) sweep, look around, shrug | neon "?", STICKY TALES billboard |
| 9 | 795-919 | Red = escaped the chase, NOT the search | The hero rolls into an alley and hides beside a dumpster, lights off. A cruiser passes on the boulevard behind, siren on. On "Red" the stars turn red; the radar shows a dot sweeping past | slow `trackAlongside` creep down the alley towards the boulevard (hiding with him; the patrol crosses the background) | ducks low, peeks over the door | CHASE ESCAPED card ("escaped") |
| 10 | 919-980 | The whole NEIGHBOURHOOD stays hot | A red HOT ZONE dome spreads over the blocks around him while patrols cruise the streets inside it. The radar zooms out and its red circle grows to match | `craneUp` from the alley to a high aerial (consequence and scale: how far it spreads) | hidden (a dot at the centre) | HUD label HOT ZONE |
| 11 | 980-1059 | How to beat it: switch car, clothes, face | In a neon PAINT SHOP garage: "switch cars": a paint-smoke burst and the coupe becomes a blue hatchback. "change clothes": a clothes puff and he's in a grey hoodie and beanie. "hide your face": shades and a fake moustache pop on. The HUD is hidden (off the grid) | one lateral `trackAlongside` dolly from the car to him (the three changes read in one move) | spins in the puff, poses, smug | PAINT SHOP neon, (garage brand sign) |
| 12 | 1059-1175 | One officer recognising you brings it ALL back | Back on the boulevard: the disguised hero cruises past a cop sipping coffee. The cop glances, looks away, then does a DOUBLE TAKE and points. The face badge pops, the stars go 2 then 6 flashing, two cruisers peel out of the cross street behind, and the radar dots light up | `trackAlongside` medium on him at the window -> `whipTo` the cop (the glance that turns the story) -> `orbitReveal` on the double take -> crane up as the chase restarts behind the car | relaxed, then a "uh-oh" | RECOGNIZED card, stars back |
| 13 | 1175-1253 | GTA 5: you lost the cops | A lead cam ahead of the car looks back: the cruisers shrink behind as he pulls away. The stars blink out (hollow then off) and the radar dots fall off the edge | lead-car `trackAlongside` (front) (the receding chase IS "losing the cops") | grins, waves | COPS LOST card |
| 14 | 1253-1369 | GTA 6: you lose your IDENTITY (payoff on screen) | The car passes a WANTED poster with his face. On "identity" the face dissolves into a big "?" and a NO MATCH stamp lands. The HUD shows 0 stars and the label IDENTITY: ??? | the camera lets the car go by, then settles on and `approach`es the poster (the payoff must fill the frame at its word) | (poster) | WANTED / UNKNOWN poster, NO MATCH stamp |

## Library assets
- citycom.building-a..n, citysub.building-type-a/c/f/h (pastel repaint)
- nature.tree_palmDetailedTall/palmBend/palmDetailedShort, road.light-curved, road.traffic-light, road.dumpster, citycom.detail-parasol-a/b, citycom.detail-awning-wide
- car.sedan-sports (hero coupe, glossy clearcoat repaint, glass), car.hatchback-sports (disguise car), car.police (cruisers + emissive light bar + light spill), car.sedan/taxi/suv/van (traffic)
- ph.metal_toolbox, car.debris-tire, survival.barrel, v5.wooden_crate_01, road.construction-cone
- Textures: Asphalt010, PavingStones092, Ground054, Concrete034/046
- HDRI: kloofendal_43d_clear_puresky, industrial_sunset_puresky
- Water: templates/shots/water.ts WaterSurface

## Sound off test
Each line's frames show its sentence:
- L1: chase, then shake-off, then the camera finds him.
- L3: cameras swivel and the witness points.
- L6: four labelled clues.
- L7: stars fill as the cars box him in.
- L8: hollow stars and a "?" over the searching cops.
- L9: red stars while he hides.
- L10: the red zone on the map.
- L11: three visible changes.
- L12: the double take and the stars returning.
- L14: the face dissolving to "?".

## Camera budget
Plain push-ins: only the L14 approach and the L5 crane-down. The rest are travel, orbit, track, crane or whip moves. Close-ups only for clue macros (preset framings) and the double take.

## Legal
- Original world, cast and HUD. No game logos, fonts, characters, place names or real brands.
- "POLICE" is generic.
- No department insignia; caps carry no badge.
