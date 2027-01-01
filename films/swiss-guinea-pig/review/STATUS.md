# Swiss Guinea Pig: status (2026-11-20, afternoon)

The film is built and the addendum fixes are applied. The 540 preview render is queued through `renderq`.

## Where things are
- **`shots/film.py`:** the whole film, following the renderq contract.
  - The location comes from the frame: home f1-373, f457-663, f851-1122; shop f374-456, f664-850. A job must not cross a location boundary.
  - Supporting modules: `shots/world.py` (sets), `shots/drive.py` (bean/pig drivers: tracks + world-space hand targets, outward elbows).
- **Five queue jobs**, outputting to `frames/s1`, `s3`, `s4`, `s5`, `s6`.
  - The old s1 frames, rendered from the pre-addendum version, were deleted.
  - The jobs are reset to pending.
- **QA:**
  - `qa/run_checks.sh` (STEP=1 checks every frame) runs `qa/overlap.py` per range, then the two brand checks, and writes `qa/ovl-*.txt`.
  - `qa/overlap.py` tests penetration over 1 cm with a BVH nearest-normal test plus ray parity, and flags straight arms and framing cuts.
  - Intended contacts: seated on own chair, hands gripping a held prop (3 cm or less), pigs in bedding/hay or inside a carrier.
- **Encode:** `python3 films/swiss-guinea-pig/edit/build.py --out <mp4> --grid films/swiss-guinea-pig/review/grid-1s.jpg`. It burns in captions and uses `audio/mix.wav` (Codex owns the audio and titles; don't edit them).

## Next steps if interrupted
1. `python3 templates/blender/tools/renderq.py status | grep swiss`. Wait until all 5 jobs are done; retry any failed ones.
2. Concatenate `qa/ovl-*.txt` into `review/overlap.txt`; it must show 0 FAIL.
3. Encode, then copy to `~/Downloads/Batch7-previews/swiss-guinea-pig.mp4`.
4. Write `review/rubric.md` from the grid and filmstrip, then report.
