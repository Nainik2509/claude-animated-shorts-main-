# Doodle Story Tales: channel context and guidelines

Channel: **Doodle Story Tales**
URL: https://www.youtube.com/@DoodleStoryTalesOfficial
Studio: https://studio.youtube.com/channel/UC8l_U5RtWx22JWIVnln-V4A (open in the user's signed-in Chrome; Claude in Chrome works, the user signs in, never Claude)

Status: the owner has not written an official guideline document. Everything below was observed from the live channel and Studio on 2026-11-26 or decided by the owner in chat. Mark anything new the owner says as OWNER, anything inferred as OBSERVED. Update this file when either changes.

## Rules that decide what we make and publish (OWNER, 2026-12-05)
Read `GROWTH-RULES.md` first. Lane: English why-stories only, Hindi subtitles kept. 2 Shorts a day at 18:00 and 20:00 IST; a slot stays empty rather than take a film that fails the gate in `GROWTH-RULES.md` section 3. It overrides older language, series, CTA and format notes below.

## Brand (OWNER)
- Name: Doodle Story Tales. It replaces "STICKY TALES" everywhere (in-world shirt and sign marks, titles, descriptions, end cards).
- In-world mark: `brandShirt()` and `brandSign()` in `engine/brand.ts` now print DOODLE / STORY / TALES (shirt) and DOODLE / STORY TALES (sign), banner `DOODLE STORY TALES`. At least 2 appearances per short, one in the middle third, each readable >= 1.5 s (rule unchanged).
- The folder name `sticky-tales-director` is a legacy path. Do not rename without being asked.

## Language and voice (OWNER)
- English narration only (OWNER, 2026-12-05). Subtitles in English and Hindi at least; other languages are welcome.
- The 2026-11-26 mixed-language batch rule below is superseded.
- 2026-11-26 (OWNER): for the next 10-topic batch, 4 films are pure English start to finish; the other 6 use whichever language suits the topic (Hindi, English or Hinglish). Assignment is in the chat plan; English subtitle plus Hindi SRT still on every film.
- ElevenLabs is not connected (no API key). Free fallback that worked: `edge-tts`, `en-US-BrianMultilingualNeural`, rate +6%, word timings from the `WordBoundary` stream. Ask before spending on a paid voice.

## Publishing times (decided 2026-12-05)
18:00 and 20:00 IST daily; reasons and review rule in `GROWTH-RULES.md` section 1a.

## Publishing cadence (OBSERVED)
- The queue runs two Shorts a day at **18:00 and 20:00 IST**. Before scheduling, read the Shorts list in Studio (Content > Shorts > the Visibility dropdown shows date and time) and take a free slot. Do not collide with a queued post.
- Studio had no "when your viewers are on YouTube" data yet, so do not claim a data-backed best time.
- Audience (OBSERVED, last 28 days): India-led, about 58% mobile and 33% TV, almost all new viewers. Content mixes Hindi, English and Hinglish.

## Metadata pattern (OBSERVED, follow unless told otherwise)
- Title: hook first, `#Shorts` at the end, <= 100 chars.
- Description: 2 to 4 short paragraphs, a source link for factual stories, a disclosure line (animated retelling, synthetic voice), at most one subscribe line, up to 3 hashtags at the end.
- Tags matter little; a few accurate ones are enough (older films used about 14), include `Doodle Story Tales`, the topic and place names.
- Not made for kids. Category chosen per story (News and politics was used for a news retelling).
- Channel default description (Studio prefill): "Doodle Story Tales: roz ek nayi kahani. Naya Short har din, subscribe karna na bhoolein. Subtitles in English and हिन्दी on every video." Keep the "subtitles in English and Hindi on every video" promise: upload an English and a Hindi SRT for every film.
- Subtitles: SRT per sentence from the voice word timings (word timings are in `audio/words-tight.json`). Upload through Studio > video > Languages: one "Upload manual" for the video language, then Add language per translation (title, description and subtitle file in the same panel). A hashtag at the very end of a translated description opens a suggestion list that swallows the Update click, so end translated descriptions without a trailing hashtag.
- AI disclosure: cartoon animation with a generic synthetic voice was answered "No" to the realistic-AI-content question and disclosed in the description. Revisit if a film ever shows a realistic person or a cloned voice.

## Series and formats already on the channel (OBSERVED; retired 2026-12-05, do not make more)
- Numbered series with "Part N" in the title and a "next part" line in the description (for example the Karna 10-parter).
- Named formats: Doodle Whys, Pinku & Dadi (Cartoon), Dadi's Stories, Strange But True (Facts), true-story and news retellings.
- Some older descriptions say "Viral Reel Studio". Treat as a leftover brand and ask the owner before repeating it.

## Channel state (changed 2026-12-05, owner-approved)
- About text replaced to match the lane: starts "True stories and everyday \"why?\" questions, explained in short animations."
- Long video "The 5 Lives Every Man Lives" set to Unlisted (not deleted).
- Not changed: channel keywords and the default upload description still name the old Hindi and Dadi series ("roz ek nayi kahani"). Replace the prefilled description by hand on each upload until the owner approves new ones.

## Upload mechanics (OBSERVED)
- The Chrome file upload tool only accepts files under 10 MB per call. For a 38 s Short, an 8 MB 1080x1920 H.264 copy at about 1.65 Mbps works. Keep the 1440x2560 master in the film folder. If higher quality matters, the owner drags the master into Studio by hand.
- Direct deep links into Studio Analytics sometimes show "Oops, something went wrong". Navigate from the dashboard sidebar instead.

## First film made to this guideline
- `films/ai-photo-rescue/` (AI photo rescue story): files for upload are in `films/ai-photo-rescue/upload/` (`metadata.json`, `srt/`).

## Films prepared for Mon 30 Nov 2026 (OBSERVED; uploaded and scheduled 2026-11-26)
- `films/india-gave-world/` (English, 18:00 IST) and `films/sun-cooks-food/` (Hindi narration, 20:00 IST). Upload values for every Studio field are in `films/UPLOAD-30NOV.md`. Subtitles for 8 languages per film are in each `upload/srt/`. Language rule for the first 10-topic batch: 4 pure English, the rest by topic (OWNER, 2026-11-26).
- Reference channels studied: Ricks Clips (re-read 2026-12-11, see `references/RICKS-CLIPS-ANALYSIS.md`) and Stick Tales. Plan files: `FINAL-PLAN.md`, `CONTENT-PLAN.md`, `TOPIC-BACKLOG.md`.

## Films prepared for Tue 1 Dec 2026 (OBSERVED, not yet uploaded)
- `films/emu-war/` (English, 18:00 IST) and `films/samosa-origins/` (Hindi narration, 20:00 IST). Upload values for every Studio field: `films/UPLOAD-1DEC.md`; 8-language SRTs in each `upload/srt/`.

## Film prepared 2026-12-04 (OBSERVED, not uploaded)
- `films/lift-axle/` (English, "Why Trucks Drive With Wheels in the Air (Lift Axle)", 41.6 s). Upload values: `films/UPLOAD-LIFTAXLE.md`; 8-language SRTs in `lift-axle/upload/srt/`. Category chosen: Science & Technology.
- `films/eiffel-grows/` (English, 34.8 s, "Does the Eiffel Tower Really Grow 15 cm in Summer?", not uploaded): `films/UPLOAD-EIFFEL.md`.
- `films/comet-windows/` (English, 34.3 s, "Why Airplane Windows Have Rounded Corners (The Comet Disaster)", not uploaded): `films/UPLOAD-COMET.md`.
