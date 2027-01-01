# Japan: Rent a Family - status (2026-11-20, after the ADDENDUM pass)

Addendum applied: review/overlap.txt = PASS for all four location scripts (kit qa_overlap, 0 failures, 0 straight arms);
cut-aware blending, floor-height function, seated-pose rework, hug/handshake spacing, camera beats (close-ups on the
client at shame/loneliness, hug push-in), warmer practicals + mist haze + shallower DOF in wedding/office/school/home.

Preview jobs (queue, preset preview): s01 home 1-95, s02 wedding 96-193, s03 office 194-400, s04 wedding 401-504,
s05 school 505-634, s06 home 635-1322 -> films/japan-rent-family/frames/sNN/.

If interrupted:
1. `python3 templates/blender/tools/renderq.py status` ; `retry failed` ; `run` (resumes missing frames only).
2. All six done: `~/Desktop/vee-yt-pipeline/.venv/bin/python films/japan-rent-family/edit/encode.py --out ~/Downloads/Batch7-previews/japan-rent-family.mp4 --grid films/japan-rent-family/review/grid-1s.jpg`
3. Write review/rubric.md, report, STOP.

## 2026-11-20 12:50: preview DONE
~/Downloads/Batch7-previews/japan-rent-family.mp4 (also Japan-Rent-Family-preview.mp4 here), review/rubric.md, review/grid-1s.jpg,
review/overlap.txt (PASS x4), qa/checkpoint/. Waiting for owner approval before the final render (preset final via the queue).

## 2026-11-20 15:12: v2 (bean2 r6d + stylised sets) FINAL RENDERING
Owner rejected the old cast -> migrated to bean2/anim2: shots/c2.py (helpers), home2.py, wedding2.py, office2.py, school2.py
(old *.py kept). Sets restyled with lib/stylise (per-location palettes: home cream/green wallpaper, wedding cream/gold +
peach checker, office teal, school cream building 'day' sky). Fast cel preset `--preset cel` (common.setup): ~2 s/frame 1080x1920.
QA: review/qa2-{home,wedding,office,school}.txt = PASS (qa_body per baked group, every 3rd frame). Brand: tee 3.7 s,
wedding easel 3.5 s (film 400-503, middle third). Grids: review/v2r6e/grid-vs-competitor.jpg.
Final jobs (renderq, preset cel, priority 50, edit/submit_final.sh) -> frames/s01..s06.
If interrupted:
1. `python3 templates/blender/tools/renderq.py status`; if no worker: `python3 templates/blender/tools/renderq.py run` (resumes missing frames).
2. Encode: `~/Desktop/vee-yt-pipeline/.venv/bin/python films/japan-rent-family/edit/encode.py --scale 1440 --out "$HOME/Downloads/Sticky-Tales-Instagram-Uploads/32 In Japan, You Can Rent a Dad.mp4" --grid films/japan-rent-family/review/final-grid-1s.jpg`
3. Cover: `.../python films/japan-rent-family/edit/cover.py frames/s06/f_1001.png "$HOME/Downloads/Sticky-Tales-Instagram-Uploads/32 In Japan, You Can Rent a Dad - cover.jpg"`
4. Flat/black frame check + 0.5 s filmstrip, then delete frames/.

## 2026-11-20 15:50: DELIVERED (v2, bean2 r6d)
~/Downloads/Sticky-Tales-Instagram-Uploads/32 In Japan, You Can Rent a Dad.mp4 (1440x2560, 30 fps, 1322 frames, 44.07 s, H.264/AAC 48 kHz stereo, -14.0 LUFS)
+ " - cover.jpg" (RENT A DAD, side-hug frame) + " - title-description.txt". Render: 1322 frames at 1080x1920 preset cel, queue-measured
0.8-1.6 s/frame incl. build (~1.4 avg), ~31 min wall for the whole film (15:12-15:43). Encode with captions, upscaled to 1440 (2.5 min).
Checks: 0 flat frames (luma std min 43), no black frames, no frozen runs; 0.5 s filmstrip reviewed. PNG frames deleted.
Final grid: review/final-grid-1s.jpg.

## 2026-11-20 17:11: v2 POLISH DELIVERED (replaces v1; v1 kept at ~/Downloads/Batch7-previews/32 In Japan, You Can Rent a Dad (v1).mp4)
Second half re-cut: top-down table, close-ups (why / shame / loneliness / clients start / mean it / the hugs are), photo-frame
push-in inserts (pressure to look normal; new snapshot on L11), night doorway arrival from a low inside angle (L12), and the
L13 payoff lineup (4 candidate dads, spotlight + gold disc on the hero at "pick", smug thumbs-up, push-in). Paper/text props
removed (envelopes, COWORKERS card, desk tent cards, 1 DAY stub, ACTOR tag, all clip-on badges, FAMILY/NOV labels); kept the
YEARS strip and the STICKY TALES easel. Hug = side-by-side embrace, both faces to camera (not a wrap-around).
qa_body: PASS all groups (review/qa3-*.txt + group 635-1042 rerun after the last camera/timer tweak). Render 16:29-17:09
(1322 frames, cel preset, ~1.5-1.7 s/f with Finland contention). Final: 1440x2560, 1322 frames, 44.07 s, -14.0 LUFS,
0 flat/black/frozen frames. Cover: hug close-up "RENT A DAD". Frames deleted.
