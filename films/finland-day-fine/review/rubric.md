# Look & story rubric: finland-day-fine preview (2026-11-20)

Checked on review/grid-1s.jpg, review/stills/* (540 preview frames), the encoded preview
(~/Downloads/Batch7-previews/finland-day-fine.mp4) and review/overlap.txt.

| # | Question | Answer | Notes |
|---|---|---|---|
| 1 | Detailed 3D world | yes | Modern Finnish blocks (render + larch bays, glass-railed balconies, lit shops with signs KAHVILA/APTEEKKI...), procedural birches with leaf cards, red bike lane, curbs, CC0 lamps, police car, parked cars; office set with desk, notice board, chairs. Ground-floor shop glass is noisy at 6 samples (should clean up at final). |
| 2 | Colour saturated but natural | yes, mostly | Warm late-afternoon sun + warm lamp/shop practicals + cool sky; mustard/plum/teal accents. look_metrics not run. Office is brighter/flatter than the street. |
| 3 | Water/fire/smoke | n/a | none in this film |
| 4 | One clear subject per frame | yes | Prop text ($50, >€100,000, CASE 2002, YACHT SALE, SHARE) carries each beat. |
| 5 | Every move has a purpose | yes | establish → track to the student's slip → to the hero's receipt; office lateral to folder, tabletop to stacks; push to wallet then the student's wince; push to the >€100,000 sheet; pan to the 50 sign; push to the stacks on "equally"; push to the phone, then the receipt caught in the door. |
| 6 | One continuous space | yes | One street stop (established once from an elevated 3/4) + one office. |
| 7 | Close-ups by preset/reason | yes | Student wince (L4), assessment sheet (L6), phone/receipt (L11). |
| 8 | Sound-off test | yes | Each line has its prop action (see shot list). |
| 9 | Something physical every phrase | yes | slips spring from the printer, receipt unrolls, folder lifted, FIXED PRICE stamped and knocked flat, day tabs flip up, income stacks grow, cash handed over, receipt grows on the ground, case file/card/assessment/radar slip, strips aligned, fine portions slide into the DAY FINE box, brochure closed, belt/helmet strap, phone SHARE, receipt tugged from the door. |
| 10 | Labels readable >= 1 s | yes | $50, $100,000+, DAY FINE, FIXED PRICE, TRAFFIC POLICE / FINE = DAYS OF INCOME, DAILY INCOME, CASE 2002, PHONE EXEC, >€100,000, 75 km/h, 50 sign, 10 DAYS, YACHT SALE, SHARE. Small hood props (DAYS strips, stack labels) are only just readable at 540. |
| 11 | Payoff on screen when spoken | yes | ">€100,000" sheet raised on "euros" (f691) and held through f786; 75 km/h slip + 50 sign on their words. |
| 12 | STICKY TALES x2, one in middle third | yes | Hero tee: assert_brand 2.33 s in L5 (f480-580) and 3.0 s in L6; city-light poster: 2.87 s continuous (f623-709, middle third 408-815). |

## Addendum rules (2026-11-20)
1. Overlap: review/overlap.txt PASS, 0 failures (templates/blender/lib/qa_overlap.py, every 3rd frame, 408 sampled frames). Intended contacts listed there; the seated driver's shins/shoes sit inside the convertible's footwell, which the smoothed car mesh closes under the dash cowl (hidden by the door). This is allowed as a seat contact and documented in film.py CONTACTS.
2. Natural poses: lib/keypose.py now keeps soft knees (3.5 cm), clamps hands to 88% reach (bent elbows), and keeps standing feet planted through sags/flinches. Straight-arm warnings: 0.
3. Composition: static_check (no 3 s window with eye < 0.35 m and target < 0.3 m movement) reports 0 windows. The weakest is the office (6-13 s): several front-of-desk framings in a row.
4. Lighting: low warm sun, warm lamp and shop practicals, warm mist haze, f/1.8 DOF; office uses a warm key, a desk-lamp practical and a cool rim.

## Fixed during review
Officer occluding the hero in the hook and L5, characters off-frame in L6, L7/L8 depth stacking, far skyline facing away, flat dark office, overlaps (shoes in floor/road, driver in seat/dash, student's hair in the helmet, desk false positives from library cache objects).
