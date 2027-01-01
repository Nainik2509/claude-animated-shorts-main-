# Swiss Guinea Pig: look & story review (templates/qa/REVIEW-RUBRIC.md)

**Date:** 2026-11-20
**Reviewer:** the film agent (Claude)
**Basis:** the 540 preview (`~/Downloads/Batch7-previews/swiss-guinea-pig.mp4`), `review/grid-1s.jpg`, about 60 full-size check stills per location (`stills/`), and `review/overlap.txt`.

## Answers
| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Detailed 3D world, not flat shapes | yes | Swiss pine-panelled living room: beams, wainscot, cuckoo clock with a swinging pendulum, SWITZERLAND poster, LATER calendar. The window shows an alpine view (snowy procedural peaks, meadow, CC0 pines, chalets, geranium box, green shutters). The pet shop has stocked shelves, a SOCIAL SPECIES display, a wooden aviary with bars and perches, a filtered goldfish bowl and a BUDDY MATCH corkboard. All of it is inked with soft shadows. |
| 2 | Saturated but natural colour, deep shadows | yes | Pilot-like light: a low warm sun through the alpine window, warm practicals (glowing pendants over the pen, dining table and shop counter), a display spot, warm mist depth and f/2.8 DOF. Warm/cool separation; no single-hue wash. |
| 3 | Water looks like water | yes | Goldfish-bowl water uses refraction and a rippling, animated surface, with a filter bubble stream and two swimming fancy goldfish. |
| 4 | One clear subject per frame | yes | Each beat frames one action: the carrier lowering, the nose-to-nose meeting, ALONE/COMPANY cards, the photo placed, the cards slid, the pen meeting, the toast, the phone. |
| 5 | Every move has a purpose | yes | Hook push from pig height to the carrier, crane up to the hero, push to the door at "two", low left-side look at lonely Pip, medium close-up at "law", lateral reveal from the pair to the lone human, push to the BUDDY? phone, pull back to the two-shot. |
| 6 | One continuous space, no re-zooming | yes | Home and shop are each one continuous set. Shots change angle every 0.8–3 s; no composition is held longer than about 3 s (addendum rule 3). |
| 7 | Close-ups framed by preset | yes | Medium close-ups only for emotion (the "law" read, the "dies" beat) and prop pushes (card row, checklist ticks, phone). |
| 8 | Sound-off test per line | yes | L1: a lone pig and a second pig arriving. L2: the meeting. L3: divider ALONE → COMPANY. L4: birds and fish revealed. L5: LATER calendar, untouched bowl. L6: BRUNO photo and empty hide. L7: NEEDS COMPANY card and leaflet. L8: profile cards → pen meeting → MATCH sleeve. L9: pair delivered, checklist ticked. L10: two pigs vs one human, empty chair. L11: BUDDY? / SHARE phone, friend sits. |
| 9 | Something physical on every phrase, full-body acting | yes | See the action table in `action-board.md`; every caption range has a prop or animal action plus hero acting. |
| 10 | Word labels readable ≥ 1 s | yes | SWITZERLAND, care-card pages (GUINEA PIGS 1 PIG NO / 2+ YES, SOCIAL ANIMALS, ALONE, COMPANY, NEEDS COMPANY), LATER, BRUNO, BUDDY MATCH, SOCIAL SPECIES, BIRDS, FISH, "2 or more", DATING APP FOR RODENTS, MEET & GREET, MATCH, CARE CHECK, BUDDY?, SHARE. |
| 11 | Payoff on screen when spoken | yes | "new friends" (25.9 s): the carrier opens and Lulu meets Pip. "dating app for rodents" (27.2 s): the profile cards slide into the MATCH sleeve, which stands up. "than ours" (33.1 s): the deadpan toast beside the empty chair. |
| 12 | STICKY TALES ×2, one in the middle third | yes | `camera.assert_brand`: hero tee 1.97 s (f141–373); counter sign 2.50 s inside f664–748 (middle third). |

## Addendum rules (2026-11-20)
1. **Overlap:** `review/overlap.txt` checks every frame (1–1122) with 0 FAIL. It covers people vs furniture and props, people vs each other, and pigs vs pen, bowls, hides, carriers and each other. The 62 WARNs are characters entering or leaving the frame edge during tracks, plus the medium close-up at "dies".
2. **Natural poses:**
   - No arm exceeds 96% of its reach.
   - Elbows bend outward over walls.
   - Hands rest on top of what they hold, rising before they release.
   - Seated feet rest on the floor.
   - Pigs keep at least 0.52 m nose to nose and at least 0.27 m from bowl centres.
3. **Composition held:** no composition is held longer than about 3 s (see camera keys in `shots/film.py`: CAMS, CAM3, CAM4, CAM5, CAM6).
4. **Lighting:** pilot-like light (see item 2).

## Fixed during review
- Pigs pressing into bowls and the front wall: pigs at scale 0.75, a deeper pen, and a per-segment pen layout.
- The hero's arms straight or through the carrier: he now reaches only the back half, the door opens from a top latch, and he grips the divider by its back post.
- The friend walking through the sofa and pen: he enters from the front and sits on the end chair facing the camera.
- Seated shoes sinking into the floor.
- The worker standing inside the shop display.
- Hidden objects producing false occlusions in the brand check.
- A random-hash phase bug that made pig and cast animation jump between render chunks.

## Known weak spots
- The friend sits on the end chair rather than pulling one out. That beat changed to avoid collisions.
- The phone screen text is small at 540.
- The pigs face away from the camera in two short beats: nosing Bruno's hide, and the hay-pile eating.
