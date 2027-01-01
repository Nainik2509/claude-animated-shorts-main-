# Pacing, motion, sound and story devices: competitor vs ours (analysis v6, 2026-11-16)

This is a private study. Do not publish any competitor frames.
It was triggered by the owner's rejection of `films/forehead-tattoo/Forehead-Tattoo.mp4`: "looks too slow in the start, script and all not good, nowhere near the competitor, we are missing quite a few good things".
Costumes and static look were covered earlier (`films/forehead-tattoo/review/costume-analysis.md`, `films/pirate-study/review/FINDINGS.md`). This report covers only time-based behaviour: hook, pacing, motion, camera, sound, captions and story devices.

## What was measured

| Source | What it is |
|---|---|
| `reel_1.mp4` (86 s), `reel_2.mp4` (162 s) | Competitor reels. Square 720x720, realistic-3D explainers (city gates, island fortress). Copies are in `films/analysis-v6/src/`. Every frame was analysed. |
| `references/sheets/short01-20_sheet.jpg` | The cartoon reference channel: 20 shorts, 60 evenly spaced frames each. Also `references/frames/shortNN_0060.jpg`, the frame at 2.0 s. The 20 source videos are no longer in the repo, so per-frame camera numbers for this channel are quoted from `references/reports/motion.md` and `references/STYLE_BIBLE.md` (same 720-px-wide units). |
| Ours | Forehead Tattoo (rejected), Onoda (look liked), School Bus and Panda Diplomacy (performed poorly), Speed Indonesia, Wallet Road. Every frame was analysed. |

**Method.**
- Optical flow: DIS flow on a 180-px-wide decode. A RANSAC similarity fit to the flow gives the camera move; the residual flow is local (object/character) motion. Units are px/frame at 720 px width.
- The caption band is masked in every measurement.
- Edit detection:
  - A **cut** is a one-frame break where under 30 % of the flow fits the camera model.
  - A **dissolve** is a 3-40 f run of change while the camera moves under 6 px/f.
  - A **fast move** is the same kind of run with the camera at 6 px/f or more.
  - A **visual beat** is any edit, or any frame that differs strongly from the frame 0.5 s earlier (1 - correlation ≥ 0.30, at least 12 f apart).
- The detector was checked by eye on the Forehead dissolves (f248-254, f579-584) and on reel_1's door wipe (f246-254).
- Speech: faster-whisper small.en word timestamps.
- Sound: EBU R128 loudness, 400 ms RMS envelopes, HPSS transients, and a held-tone/silence analysis.

**Scripts and data.** Scripts are in `films/analysis-v6/scripts/` (`video_metrics.py`, `analyze.py`, `audio_metrics.py`, `bed.py`, `sheets.py`, `figures.py`). Numbers are in `films/analysis-v6/data/*.json`.

**Images.**
- `first3s-strips.jpg`: the first 3 s of all 8 videos, frames 0-90 every 10 f, with camera/local-motion sparklines and the words spoken.
- `energy-curves.png`: motion per second, with cuts, dissolves and beats marked.
- `shot-lengths.png`: edit shot lengths and gaps between visual beats.
- `sound-envelopes.png`: level envelopes.
- `frame-at-2s.jpg`: the 20 reference shorts vs our 6 at exactly 2.0 s.

## Headline table

| Metric | reel_1 | reel_2 | Ref channel (20 shorts) | **Forehead** | Onoda | School Bus | Panda | Speed | Wallet |
|---|---|---|---|---|---|---|---|---|---|
| Duration s | 86.0 | 161.7 | 31-78 | **41.3** | 39.8 | 43.3 | 34.7 | 52.5 | 37.5 |
| First edit-shot length s | 8.3 | 0.1 | - | **8.4** | 2.6 | 3.3 | 0.7 | 1.8 | 1.2 |
| Camera mean px/f, 0-3 s | 5.2 | 4.5 | - | **2.7** | 4.7 | 3.8 | 3.9 | 1.8 | 1.6 |
| Zoom over 0-3 s | **+135 % (in)** | **+98 % (in)** | push-ins | **-52 % (pull-out)** | -53 % | +46 % | -6 % | -2 % | +30 % |
| Visual beats in 0-3 s / 0-8 s | 2 / 6 | 4 / 9 | - | **1 / 1** | 4 / 8 | 1 / 4 | 4 / 9 | 2 / 8 | 1 / 3 |
| Edits (cut + dissolve) per 10 s | 0.93 | 0.37 | ~0-1 per film | **2.42** | 2.51 | 3.0 | 3.74 | 2.1 | 4.0 |
| Median edit shot s | 8.3 | 18.6 | long | **2.6** | 4.0 | 3.4 | 2.1 | 4.1 | 1.9 |
| Visual beats per 10 s | 4.4 | 8.5 | - | **3.9** | 7.3 | 6.7 | 8.4 | 8.2 | 8.0 |
| Max gap between beats s | 12.1 | 5.2 | - | **8.7** | 4.2 | 4.3 | 4.8 | 6.6 | 4.2 |
| Beats from edits / camera travel / in-world change | 21/37/42 % | 4/88/8 % | - | **62/38/0 %** | 31/52/17 % | 41/55/3 % | 45/21/34 % | 26/60/14 % | 47/40/13 % |
| Camera moving (≥ 2 px/f) | 27 % | 79 % | 65 % | **13 %** | 26 % | 26 % | 4 % | 33 % | 27 % |
| Camera held (< 0.3 px/f) | 20 % | 3 % | 10 % | **36 %** | 21 % | 11 % | 36 % | 6 % | 41 % |
| Camera median / p90 px/f | 1.2 / 4.1 | 4.9 / 20.4 | 3.6 / 16.9 | **0.55 / 2.3** | 1.1 / 4.9 | 0.7 / 6.1 | 0.4 / 0.75 | 1.0 / 4.9 | 0.4 / 5.2 |
| Near-static frames (camera and objects < 0.3 px/f) | 15 % | 2 % | - | **26 %** | 8 % | 3 % | 13 % | 0 % | 18 % |
| 1-s samples that show a new picture / are static | - | - | **49 % / 5 %** (median of 20) | **35 % / 23 %** | 36 / 8 % | 50 / 5 % | 32 / 18 % | 47 / 8 % | 43 / 11 % |
| Words per second | 3.33 | 3.44 | **3.7** (3.5-4.1) | **3.10** | 2.81 | 2.99 | 2.28 | 2.84 | 3.36 |
| Words per sentence | 15.0 | 14.6 | 13.5 | **15.5** | 9.8 | 11.4 | 8.4 | 10.4 | 13.4 |
| Sentences with no visual beat | 21 % | 5 % | - | **38 %** | 0 % | 18 % | 22 % | 14 % | 22 % |
| Sound floor under the voice (dB) | -12.5 | -12.3 | -5 to -10 | **-18.7** | -14.9 | -17.6 | -19.7 | -19.9 | -17.7 |
| Time below -40 dBFS / silence holes < -60 dBFS | 0 % / 0 | 0 % / 0 | - | **2.9 % / 8** | 2.5 % / 4 | 3.0 % / 7 | 4.4 % / 9 | 4.4 % / 5 | 1.9 % / 4 |
| Loudness range LRA (LU) at -14 LUFS | 2.6 | 2.0 | 2.4 | **3.7** | 5.7 | 3.8 | 3.4 | 7.1 | 6.9 |
| Visual events with a sound hit within 100 ms | 72 % | 68 % | - | **53 %** | 65 % | 44 % | 62 % | 56 % | 58 % |
| Words per caption / caption changes per s | 1.0 / 3.3 | 1.0 / 3.4 | 1-2 | **2.1 / 1.4** | 2.0 / 1.4 | 2.2 / 1.3 | 1.9 / 1.15 | 2.0 / 1.4 | 2.45 / 1.3 |

## Findings ranked by impact

### 1. The opening is a still picture for 8 seconds (Forehead), and the hook neither poses a question nor shows an event

- **Competitor.**
  - Both reels start moving at frame 0 and push in hard: +135 % and +98 % zoom over 3 s, a mean of 4.5-5.2 px/f, peaks of 23-47 px/f.
  - The thing the voice asks about happens on screen within 1.5 s:
    - reel_1, f40-48 (1.4 s): the gate doors swing open. By 2.7-3.0 s they demonstrate outward vs inward opening.
    - reel_2, f3: a cut from the finished fortress to the bare island. From 0.8 s the city builds itself while the camera dives in, and the gate tower assembles at 1.7-2.3 s.
  - The hooks are a question ("Why did ancient city gates have to open inward instead of outward?", 12 words, 3.2 s) or a second-person hypothetical ("If you build a fortified city on a small island...").
  - Reel_2's first sentence lasts 11.5 s and carries 11 visual beats.
  - At t = 2.0 s, the 20 reference shorts show (`frame-at-2s.jpg`, by eye):
    - 7/20 macro or insert shots of the key prop or face (telescope, lottery ticket, slot machine with banknote, brain jar, extreme close-up face);
    - 5 medium shots, 5 wides, 2 aerials;
    - most at a low, high or tilted angle with a foreground object close to the lens.
- **Ours.**
  - **Forehead Tattoo's first edit shot is 8.37 s.** It has one visual beat at 1.23 s and the next at 8.37 s, so the frame barely changes for **7.1 s**.
  - Over 0-3 s the camera **pulls out** (-52 %) at 2.7 px/f, with a mean of 2.0-3.5 px/f per second. The only events are a sparkle (0.57 s) and a forehead tap (3.5 s). The "$150,000" pop-up arrives at 5.4 s.
  - The hook sentence runs 16 words and 7.6 s, and states the outcome ("tattooed... because they were promised $150,000") instead of opening a question.
  - All 6 of our frames at 2.0 s are eye-level, front-on medium shots with no macro inserts.
  - Wallet Road also goes dead at 2-3 s (camera 0.2 px/f, local motion 0.2 px/f).
  - School Bus (bus driving at the lens, +46 % push) and Onoda (leaflet "1945" flies in at 1.0-1.5 s, 4 beats in 3 s) are our best openings.
- **Targets (checked by the scripts):**
  - first visual event ≤ 0.5 s;
  - ≥ 2 visual beats in 0-3 s and ≥ 6 in 0-8 s (reels: 2-4 and 6-9; Forehead: 1 and 1);
  - camera moving from frame 0 with a net **push-in ≥ +30 %** over 0-3 s;
  - no edit shot longer than 3 s in the first 10 s;
  - hook ≤ 12 words / ≤ 3.5 s, phrased as a question or paradox that the picture is about to answer.
- Keep the 2026-11-09 rule: open on the character doing the intriguing thing in a rich set, not a prop alone. Use the macro inserts from about 2 s onward.

### 2. Our "pace" comes from cuts; theirs comes from the world changing and the camera travelling

- **Competitor.**
  - They edit **less** than we do: 0.37-0.93 edits per 10 s, median edit shots of 8-19 s. The reference channel has 0-1 hard cuts per film in 12/20 (STYLE_BIBLE).
  - They still get 4.4-8.5 visual beats per 10 s, because:
    - 79-96 % of beats come from camera travel or an in-world change (reel_1: 37 % camera, 42 % in-world; reel_2: 88 % camera);
    - and the in-world changes are big: doors swing, a boulder drops behind the door, a drawbridge rises, a battering cart rolls in, the fortress assembles block by block, and red attack lines draw themselves on the terrain.
  - Reel_1 even replaces cuts with an in-world wipe: new doors slide in from the sides (f246-254).
- **Ours.**
  - Forehead: 2.4 edits per 10 s, but 62 % of its beats are edits and **0 % are in-world events**. It has 3.9 beats per 10 s (lowest of all eight) and a longest gap of 8.7 s.
  - Our characters fidget more than theirs: 2.8-5.5 local-motion bursts per 10 s vs 0.6-1.7. So "more character animation" is not the fix; big physical events are.
- **Targets:**
  - ≥ 6 visual beats per 10 s;
  - ≥ 60 % of beats from camera travel or in-world change;
  - ≥ 1 physical in-world event (prop arrives, breaks, assembles, fills, lights up) per sentence;
  - no gap between beats over 3 s;
  - no more edits than now: ≤ 2.5 per 10 s, and prefer continuous travel within one set.

### 3. The camera is parked

- **Camera numbers (720-px-wide units):**

  | Video | Moving ≥ 2 px/f | Held | Median px/f | p90 px/f |
  |---|---|---|---|---|
  | Reference channel | 65 % | 10 % | 3.6 | 16.9 |
  | reel_2 | 79 % | 3 % | 4.9 | 20.4 |
  | reel_1 (calmest) | 27 % | 20 % | 1.2 | 4.1 |
  | **Forehead** | **13 %** | **36 %** | **0.55** | **2.3** (max 9.3) |
  | Panda | 4 % | 36 % | 0.4 | - |
  | Wallet | 27 % | 41 % | - | - |

- **Camera roll.** Roll is active in 70 % of reel_2's frames and 24 % of reel_1's, vs 15 % in Forehead.
- **Push-ins.** Push-ins during quiet frames: 50-58 % for the reels vs 36 % for Forehead.
- **Targets:**
  - camera moving ≥ 50 % of frames;
  - held ≤ 15 %;
  - median ≥ 2.5 px/f;
  - p90 ≥ 12 px/f;
  - near-static frames ≤ 5 %;
  - a slow push of 0.15-0.35 %/f on every hold.
- **How to move (motion.md, still valid).** Moves are symmetric ease-in-out glides of 18-40 f with a peak of about 15 px/f. Owner feedback of 2026-11-07 said "too much motion in a short span", so the answer is continuous, smooth travel, not snaps or shake.

### 4. One spoken sentence = one picture

- **Visual beats per spoken second.** reel_2 0.86, reel_1 0.44, **Forehead 0.29** (lowest), Onoda 0.69.
- **Sentences with no visual beat at all.** **38 %** in Forehead vs 5 % in reel_2 and 0 % in Onoda.
- **Beats on the sentence's last word.** A beat lands on the last word of only **12 %** of Forehead's sentences, vs 32-53 % for the reels and 73 % for Onoda.
- **Sampled at 1-s intervals, like the sheets.**
  - Reference channel: 49 % of adjacent samples show a new picture and 5 % are static.
  - **Forehead: 35 % new and 23 % static.** Panda 32 % / 18 %.
- **Targets:**
  - ≥ 2 visual beats per sentence;
  - 0 sentences without a beat;
  - a beat within ±0.4 s of the payoff word of ≥ 60 % of sentences;
  - 1-s sampled new-picture share ≥ 45 % and static ≤ 8 %.

### 5. Sound: no music bed, and silence holes between lines

- **Competitor.**
  - Both reels carry a continuous bed. The spectrograms show held tonal lines (about 600 / 1000 / 1250 Hz) running under and between words.
  - The floor sits at -12.3 / -12.5 dB under the voice, and the 10th-percentile level is -22 dBFS.
  - Time below -40 dBFS is **0 %**, with **0** holes below -60 dBFS.
  - LRA is 2.0-2.6 LU. The reference channel: bed 5-10 dB under speech, LRA 2.4.
- **Ours.**
  - All six `audio/build.py` files say "no synth, no music". Only SFX plus quiet room-tone beds (-24 to -38 dB).
  - The floor sits 14.9-19.9 dB under the voice, and the 10th-percentile level is -23 to -33 dBFS.
  - 1.9-4.4 % of the time is below -40 dBFS, and **4-9 digital-silence holes** per film (Forehead 8). You can see them in `sound-envelopes.png` and as black gaps in the Forehead spectrogram.
  - LRA is 3.4-7.1 LU.
  - SFX quantity is not the problem: we already place 6-18 non-ambient cues per 10 s (Forehead 6.3, Panda 17.6, from `cues.json`).
  - Sync is: 53 % of Forehead's visual events have a sound hit within 100 ms, vs 68-72 % for the reels.
- **Targets:**
  - a music/pad bed at -12 ± 3 dB under the voice for the whole film;
  - 400 ms RMS never below -30 dBFS between the first and last word, and 0 holes below -60 dBFS;
  - LRA ≤ 3 LU;
  - ≥ 70 % of visual beats with a transient within 100 ms.
- Music is a sound-direction change, so confirm it with the owner first. `PRODUCTION_MEMORY.md` only records music as "measured, not fixed", not as rejected.

### 6. Narration is slower than both competitors

- **Words per second.**
  - Reference channel: 3.7 median (3.5-4.1). Reels: 3.33-3.44.
  - Ours: Forehead 3.10, Onoda 2.81, School Bus 2.99, Speed 2.84, **Panda 2.28**, Wallet 3.36.
  - The owner approved 1.2x (about 3.67 w/s) on 2026-11-07, but the recent ElevenLabs takes ship at 1.0-1.06x.
- **Pauses over 250 ms.** The reference channel totals under 1 s per film. Ours: Forehead 1.7 s (fine), Panda 6.8 s, Speed 12.0 s.
- **Targets:** ≥ 3.5 w/s and total pauses over 250 ms ≤ 1.5 s. Use time-stretch or pause trims, with the words unchanged.

### 7. Captions are too wordy, too slow and jump around

- **Competitor reels.**
  - Exactly 1 word per caption, about 3.3 changes per second.
  - Small text: cap height about 1.5 % of frame height. Bold geometric sans in Title Case with wide tracking and a soft dark glow.
  - Fixed at frame centre (50 % height).
- **Reference channel.** One word (sometimes 2-3), white bold with a black outline, fixed at about 70 % height. Hard swap on each word.
- **Ours.**
  - 2.0-2.45 words per group, 1.15-1.4 changes per second.
  - The vertical slot alternates between 66.5, 74.5, 81.5 and 88.5 % of height to avoid faces (`type.ts`), so the eye has to hunt for it.
  - Numbers are in the yellow accent (keep that; it matches the competitor's emphasis).
- **Targets:**
  - 1 word per caption (2 only for short function-word pairs such as "of the");
  - ≥ 2.8 caption changes per second;
  - one fixed y position (move the staging, not the caption);
  - caption font ≤ 4 % of frame height.

### 8. Camera language: no macro inserts, no aerials, everything at eye level

- **Reference channel** (sheets plus the frames at 2 s; framing classified by eye, because automatic head detection failed on lit heads).
  - Mixes extreme scales: macros of the key prop (button with scratch marks, powder bag, gauge, ledger page, inside a cannon barrel), crowds of hundreds, aerial establishing shots, and low or high angles with dutch tilts.
  - In short12 (60 samples), roughly 25 % are macro/insert, 40 % medium and 35 % wide or aerial.
- **Reels.** Aerial overviews of the whole mechanism (map-like). Each location is established wide and then explored by flying through it. They close on a pull-back reveal of the whole city (reel_1 f2460-2520).
- **Ours.**
  - Mostly front-on medium and wide shots at about eye level. Forehead at 1 fps: almost every sample is a medium or wide of characters standing in a set.
  - No macro inserts of the money, the tattoo, the contract or the gavel. The money is a screen-space pop-up instead.
- **Targets per film:**
  - ≥ 25 % of visual beats are macro/insert shots of the key prop;
  - ≥ 1 aerial or extreme-wide establishing shot per location;
  - ≥ 30 % of shots off eye level (low, high or dutch);
  - an end pull-back reveal.

### 9. Story devices the competitor uses and we don't

Everything below is visible in the sheets and reels.

- **Diegetic numbers and counters:** a mechanical counter ticking 0047 → 0048, a HAPPINESS gauge needle, a "YEAR 2025 SOLD" ledger, "1000 lbs" painted on a cannonball, a price board. We put numbers on screen ($150,000; $30,000 x5) as overlays.
- **Labels on props:** crates "CARCASS", "LANGRAGE"/"GARBAGE" barrels, a "HOT SHOT" furnace sign, a "STORM OIL" can.
  - The owner banned word overlays and plates (2026-11-09), but these are painted on in-world props.
  - Ask before using words. Numbers on props are already allowed.
- **Cutaways and cross-sections:** inside the cannon barrel, inside the furnace, a personified powder bag that sweats. Reels: a gate passage seen from inside, chains across the river.
- **Escalation ladders:** "levels" of weapons; defences stacked one after another in reel_2 (chain, fleet, cliff stair, walls, terraces, moat); a crowd growing to hundreds; fire spreading.
- **Before/after and A/B demonstrations:** doors opening outward vs inward, a boulder blocking the inward door, a drawbridge.
- **Lighting and time-of-day turns** at the story pivot (day → sunset → night → sunrise in short05, short01 and short03).
- **Diagram marks drawn in the world:** glowing red path/attack lines on the terrain (reel_2 f2880, f3480, f4200).
- **Ours (Forehead):** 6 sets, with the parlour reused 3 times. Story told by characters standing and reacting, 2 polaroids, money pop-ups. There is no counter, no escalation visual, no cutaway and no reveal; the "lawsuit", "court" and "never paid" beats are standing shots.
- **Targets per film:**
  - ≥ 1 diegetic counter or gauge that changes on the payoff number;
  - ≥ 3-step visible escalation;
  - ≥ 1 cutaway, cross-section or A/B demonstration;
  - 1 lighting turn at the pivot;
  - an end reveal.

### 10. Script structure

- **Competitor.**
  - The reels ask a question or pose "If you..." in sentence 1, then answer it mechanically one beat at a time.
  - Reference channel (STYLE_BIBLE, 20/20):
    1. a paradox hook of 10-16 words;
    2. a concrete setting;
    3. 3-6 escalation beats with short in-character lines;
    4. a mystery beat ("Wait...?");
    5. a "You see," pivot (14/20);
    6. an ironic payoff on the last word.
- **Forehead.**
  - Sentence 1 gives away both the act and the money.
  - Sentence 2 ("And the station actually let them do it") gives away the station's complicity.
  - The rest is a chronological recap: 8 sentences at 15.5 words each (the longest of ours), no dialogue line, no pivot, and the only mystery beat ("And the most ridiculous part?") comes at 80 % of the runtime.
- **Targets:**
  - hook ≤ 12 words with an open question;
  - withhold the twist until the last 20 %;
  - ≥ 3 escalation beats;
  - ≥ 1 short in-character line;
  - median sentence ≤ 12 words.
- Script edits need the owner's approval, as always. Present the restructure as a proposal.

## What is NOT the gap

- **Loudness.** All eight videos are at -14 LUFS integrated.
- **Leading silence.** Ours starts the voice within 0.02-0.17 s, as theirs does.
- **SFX quantity.** Ours already has 6-18 non-ambient cues per 10 s.
- **Character fidget.** Ours already has more local motion than the reels.
- **Lens.** Forehead's `camera.ts` already uses a 58-66° vertical FOV.
- **Edit count.** Ours already cuts 2-4x more often than the competitor.

The gap is: a parked camera, no in-world events, one picture per sentence, a slow voice with no music bed, and a hook that shows the end state instead of a question.

## Caveats

- The two reels are long-form realistic-3D explainers in a square 720x720 crop, not cartoon shorts. Their numbers are a style benchmark, not an exact length benchmark.
- For the cartoon reference channel, only the sheets (about 1-s sampling) and the earlier motion.md measurements are available.
- Visual-beat and edit detection is automatic and was spot-checked. Expect ±1 event per film.
- "Flash" events are one-frame big-object pops or bounces (Panda's hopping ball, photo flashes). They are counted as beats, not edits.
- The music-bed evidence is spectral (held tones plus a raised floor). It is not source separation.
- Automatic framing classification by white-head size failed on lit, shaded heads, so the framing numbers are manual (n = 20 frames at 2 s, plus 1 sheet).
