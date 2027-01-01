# Upload sheet: Eiffel Tower "taller in summer" myth (prepared 2026-12-04)

## STATUS (2026-12-04, owner asked for the upload): UPLOADED AND SCHEDULED
- Studio video id `hWhJvxQ3B-8`, https://youtube.com/shorts/hWhJvxQ3B-8. Scheduled public for Sat 5 Dec 2026 18:00 IST (the next free slot; the channel had nothing queued after 3 Dec). This takes a slot that FINAL-PLAN.md had reserved for a film that has not been built; the owner asked for the next best slot.
- Set in Studio: title, full description, 14 tags, cover (text cover from `upload/`), not made for kids, paid promotion No, AI-content question No, category Education, language English, license standard, embedding on, comments on, playlist: Doodle Whys: True Stories & Answers.
- Subtitles: English SRT published; Languages tab has Arabic, French, German, Hindi, Indonesian, Portuguese and Spanish, each with the localized title, description and SRT, all published.
- Not done: pinned comment (add it after the Short goes public; text in `upload/metadata.json`). The Education category's optional "Academic system" block was left untouched where it applies.
- The text below is the pre-upload plan; its schedule and playlist lines are superseded by this status.



Studio: https://studio.youtube.com/channel/UC8l_U5RtWx22JWIVnln-V4A (Claude in Chrome; the owner signs in). Read the Shorts list (Visibility dropdown) and take a free 18:00 or 20:00 IST slot. Suggested: Mon 14 Dec 2026 18:00 IST if lift-axle takes Sat 12 Dec 18:00; the live queue was not re-read.

## Files (all in `films/eiffel-grows/`)
- Upload file: `upload/Doodle-Story-Tales-Eiffel-Grows-1080.mp4` (1080x1920, 7.7 MB). Master: `Doodle-Story-Tales-Eiffel-Grows.mp4` (1440x2560, 30 fps, 1044 frames, 34.8 s, -14.2 LUFS, 140 MB, keep out of git).
- Covers (1080x1920): `upload/cover-1080x1920-taller-in-summer.png` (FIRST CHOICE, "TALLER IN SUMMER?" over the `330 M` frame), `upload/cover-1080x1920-real-15cm.png` (alternate, "THE REAL 15 CM"). Caption-free stills: `upload/cover-candidates/` (01 and 09 still show the old falling streaks; do not use them).
- Title, description, tags, category, audience, language, AI disclosure, pinned comment, localizations: `upload/metadata.json` (copy exactly).
- Subtitles: `upload/srt/` en, hi, es, pt, fr, de, ar, id (19 cues each).
- Research and sources: `eiffel-grows/script-v3.md`. QA: `eiffel-grows/qa/final-delivery.json`.

## Studio fields
- Title: `Does the Eiffel Tower Really Grow 15 cm in Summer? #Shorts` (58 chars)
- Category: Education (same as Tacoma; it adds an optional "Academic system" block that can stay empty). Audience: Not made for kids. Video language: English. Comments: allow. Paid promotion: no. License: standard. Embedding: allowed.
- Altered or synthetic content question: answer No (stylised cartoon, no realistic people); the description discloses the synthetic voice.
- Tags (14): in metadata.json.
- Subtitles: upload `en.srt` as the video-language subtitles (Upload manual), then add hi, es, pt, fr, de, ar, id through Languages with the localized title and description from metadata.json. Localized titles do not end in #Shorts; end translated descriptions without a trailing hashtag.
- Playlist: pick a science or landmarks list in Studio if one exists (Tacoma went to a history list that does not fit).
- Pinned comment (after publishing): metadata.json `pinned_comment`.

## Facts to keep hedged (sources in script-v3.md)
- Read in full on the operator's own page: "a few millimeters" taller in heat; the top moves in a circle "approximately 15 centimeters in diameter" over a clear day; the tower tilts away from the sun because the sun hits only one of its four sides; 330 m with antennas (312 m on opening in 1889).
- The popular "up to 15 cm taller" claim (Phys.org says 12 to 15 cm) is not supported by the operator. The film says so openly. Nobody found a primary source for Gustave Eiffel measuring the movement; do not claim it.
- The film exaggerates the lean, the growth and the 15 CM ring for clarity and labels the growth `EXAGGERATED`.

## Known defects (not yet reviewed by the owner)
- The host shirt is readable 1.8 s only in the CTA close-ups; at the hook it is below the 160 px threshold. The host's arm sometimes covers the first letter of DOODLE.
- Heat on the lit leg reads as warm peach, not saturated orange-red. The gold sky shows a flat beige band in the time-lapse.
- The `?` is partly off frame for 15 frames (13.4 to 13.9 s) and `BUILT TO MOVE` for 5 frames.
- Beats per 10 s, camera-moving share and the push-in ratio were not run through the analysis-v6 tooling.
