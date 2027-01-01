# GTA 6 Cops Don't Forget You (Real Clips): edit decision list (v2, delivered)

Editorial cut: official Rockstar footage full-bleed, one idea per shot, 10-frame blur-dissolves on voice beats, consistent push-in Ken Burns, one grade (LUT S-curve) + one vignette on every clip, parallax push on stills. Host: bean presenter (`host/host.mp4`, green-keyed in numpy with despill + soft shadow) bottom-left on every line. Markers: thin CCTV corner brackets (snap in 7 frames, one scan line, REC dot + monospace timecode, small label). Captions: Montserrat 700 64 px (auto-shrinks to fit), white with soft shadow, y 82.5%, centred in the space right of the host (per `host/layout.json`); off during the A/B cards. Card centre y 890 (upper half). Source of truth: `build.py` EDL, `audio.py`, `cover.py`, `qa.py`.

Clip ids: T1 Trailer 1 `QdBZY2fkU-0`, T2 Trailer 2 `VQRLujxTm3c`, CHASE `53C6gUqRpK4`, HELI `GVTE_MuInQg`, CREW `L-9NI3mHZVo`, SKY `MJOrsRRa9GM`. No ESRB/RP badges, logos or end cards are used.

| # | Frames | Voice | Clip in (speed) | Treatment / overlay |
|---|---|---|---|---|
| 1a | 0-98 | "In GTA 6, you can lose the cops," | CHASE 11.85 s | push-in; police SUV skids, flips, explodes |
| 1b | 98-155 | "but the cops don't lose YOU." | HELI 4.5 s (0.7x) | brackets on helicopter, POLICE HELI |
| 2 | 155-240 | "...they don't just remember the crime." | T1 63.75 s still, Weazel News LIVE | 16:9 inset (y 500-1310) over blurred copy, parallax push |
| 3 | 240-308 | "They remember the clues you left behind." | T1 57.45 s (0.78x), in-game phone video | 9:16 crop zoomed past its UI text; brackets on her face, WITNESS |
| card1 | 308-737 | lines 4-8a | SKY 2.0 s (0.38x), blurred | WANTED LEVEL card with bracket accent: stars on "six-star", slots on "icons", FACE/OUTFIT/CAR/CCTV on their words, dim on "stars tell you", pulse on "exposed", hollow on "Hollow"; STICKY TALES corner (brand 1) |
| 8b | 737-795 | "...a crime happened, but don't know who did it." | T1 67.0 s still, Weazel "DIRT-BIKE DIRT-BAGS: cops fail to stop thugs" | 16:9 inset, parallax push |
| card2 | 795-879 | "Red stars mean you've escaped the chase," | card | stars turn red |
| 9b | 879-919 | "but not the search." | T1 60.55 s (0.5x), driver POV | brackets on the cruiser, PATROL CAR |
| 10 | 919-980 | "The entire neighborhood stays hot." | T2 153.9 s, sunset aerial | warm centre glow |
| 11a | 980-1009 | "So switch cars," | CREW 9.2 s | crew dives into the van |
| 11b | 1009-1059 | "change clothes, hide your face," | CREW 4.1 s | bandana up, hoodie |
| 12a | 1059-1116 | "Because one officer recognizing you" | T2 108.35 s (0.45x) | brackets on his face, ONE OFFICER |
| 12b | 1116-1175 | "can bring the entire chase back." | HELI 7.6 s | police SUVs charge, shootout |
| 13 | 1175-1253 | "GTA 5 was about losing the cops." | CHASE 8.0 s, blurred + part-desaturated | A/B card (top): GTA 5 / LOSE THE COPS |
| 14 | 1253-1369 | "GTA 6 is about losing your identity." | T1 76.5 s (0.46x), masked robbers burst out | matching A/B card: GTA 6 / LOSE YOUR IDENTITY; STICKY TALES end tag (brand 2) |

Brand: STICKY TALES on the card (308-879) + end tag (1321-1369); the host also wears the STICKY TALES tee.

Sound: voice 1x; each moving clip's own audio ~25 dB under the voice; licensed SFX (audio/sfx-pro, LICENSES.md): siren under hook, rotor under heli, card swish, three soft pops + CCTV shutter, two radio chirps, cloth swish. Two-pass loudnorm -14 LUFS.
