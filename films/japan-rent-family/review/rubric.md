# Look & story review: Japan, Rent a Family (540 preview), 2026-11-20

Checked against the 1 s grid (review/grid-1s.jpg), the 0.4 s filmstrip (qa/checkpoint/filmstrip.jpg) and full-size stills (review/stills/).
- Preview: ~/Downloads/Batch7-previews/japan-rent-family.mp4 (540x960, 1322 frames, 44.07 s, audio/mix.wav, burned-in captions).
- Checkpoint: 0 flat frames, zoom-dominant 2.6 % of moving shots (gate 20 %), longest frozen world 2.4 s.

## Look
1. **Detailed 3D world? Yes.**
   - Home: a Japanese house with a timber frame, a genkan (stone tiles, raised step, shoe cabinet, slippers), shoji, a tatami corner, a tokonoma scroll, a noren and paper lanterns.
   - Wedding hall: a gold byobu screen, kohaku curtains, paper-crane strings and sake barrels.
   - Agency office: a booking wall and role cards.
   - School gate: sakura trees and falling petals.
   - Everything has ink outlines, soft shadows and reflections.
2. **Colour natural, with deep shadows? Yes.** Warm practicals (lanterns, desk lamp, string lights, a byobu spot) plus a cool window light. Mist haze and a shallower depth of field were added in every set. The wedding hall and the office are no longer evenly lit. look_metrics was not run.
3. **Water, fire or smoke? Not applicable.**
4. **One clear subject per frame? Mostly yes.** Two frames have busy foregrounds:
   - L1: the grandfather's back on the left.
   - L2: guests stream past the camera at about 4 s.

## Camera
5. **Every move has a purpose? Yes.**
   - Diagonal track into the greeting.
   - Crane down over the filling hall.
   - Lateral track along the role pairs, then back along the unrolling YEARS strip.
   - Over-the-shoulder track to the empty row, ending on the easel.
   - Low track to the gate.
   - Arc from the rehearsed smile to the empty chair.
   - Close-ups on the client at "shame" and "loneliness".
   - Follow on the departure, a two-shot of the hug, then a push-in.
6. **One continuous space? Yes.** There is one world per location. The cuts are only at line or time changes: L7, L11 at the table, the evening at L12, and L13.
7. **Close-ups framed by preset? Yes.** Only the client's emotional beats (L8) and the hug (L10) are close.

## Story (sound-off test)
8. **Each line shows its sentence? Yes.**
   - L1: DAD and MOM tags at the door.
   - L2: GUEST-tagged guests fill the rows, and an envelope labelled WEDDING PARTY changes hands.
   - L3: DAD, FRIEND and HUSBAND are demonstrated as a collar straighten, a fist bump and holding hands.
   - L4: a torn 1 DAY stub, then a 2026-2032 YEARS strip.
   - L5: COWORKERS are seated in the empty row with glasses up.
   - L6: the kneel, the hand and the walk in at the SCHOOL plaque.
   - L7: he puts the fee aside and the DAD tag is replaced by ACTOR on the table.
   - L8: a FAMILY DAY invitation is hidden in her lap, then she touches the empty chair.
   - L9: SESSION ENDED, he leaves, she catches his sleeve, he puts the bag down.
   - L10: the child's hug.
   - L11: the FAMILY photo frame.
   - L12: he comes home with groceries in the evening.
   - L13: a stern face, a bento, then DAD? and SHARE on the phone.
9. **Something physical on every phrase? Yes.** The checkpoint shows the world moving in 83 % of frames.
10. **Labels readable for at least 1 s? Yes.** Role tags, cards, the YEARS strip, COWORKERS, SCHOOL, SESSION ENDED, FAMILY and SHARE. Some tags are small at 540 px and will be sharper at 1080.
11. **Payoff on screen when spoken? Yes.** On "the hugs are real" (f964-1041) the child runs in, he kneels and hugs back with his eyes closed, and the camera pushes in.
12. **STICKY TALES twice? Yes.**
    - Hero tee: readable 3.17 s in L1 (assert_brand).
    - Wedding welcome easel: 2.13 s inside f440-503, in the middle third.

## Addendum checks
- **Overlap:** review/overlap.txt passes for home, wedding, office and school: 0 failures at more than 1 cm.
  - Kit checker: templates/blender/lib/qa_overlap.py.
  - Sampled every 2-4 frames.
  - The only allowed contacts are hands, seats and the hug.
- **Straight arms:** 0. Hands are clamped to 90 % of reach.
- **No composition held over about 3 s:** the camera keys change at least every 1.5-3 s.
- **Lighting:** see item 2.

## Fixed in this pass
- Overlaps:
  - Seated guests and the client were sitting in chairbacks; they now sit forward on the seat.
  - Shoes were sinking into the floor; there is now a floor-height function and a foot lift.
  - The handshake and hug spacing caused intersections.
  - Cast members were blending across hard cuts; there is now cut-aware blending.
  - The wedding queue collided; it is now single file.
  - Families walked into the gate posts.
- Walks that were too short for their path; a walk-short check was added.
- Added camera beats in L7-L8 and a hug push-in.
- Pilot-like lighting.
