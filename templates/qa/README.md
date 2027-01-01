# templates/qa: quality checkpoint tools

- `checkpoint.py <video>`: motion checkpoint (PLAYBOOK stages 3-4). Writes `qa/checkpoint/{checkpoint.json,report.md,filmstrip.jpg}`. It exits non-zero on a hard-gate failure.
- `REVIEW-RUBRIC.md`: the mandatory look & story review, done by eye on the filmstrip and full frames before anything goes to the owner.
- Reuse: `templates/scripts/short_qa.py` (black/white/frozen/pops, loudness), and the per-film `qa/gates.py` (`STANDARD-V6.md` numbers, secondary only).

## Calibration (2026-11-18)

| video | owner verdict | zoom-dominant share | world-motion share | longest frozen-world run | camera moving |
|---|---|---|---|---|---|
| Frozen Tunnel final | rejected ("just zooms") | 0.296 | 0.99 | 0.17 s | 0.89 |
| Plane Oxygen | liked camera | 0.125 | 0.93 | 1.03 s | 0.93 |
| Competitor reel_1 (first 40 s) | benchmark | 0.286 | 0.71 | 2.27 s | 0.31 |
| Competitor reel_2 (first 40 s) | benchmark | 0.136 | 0.97 | 0.23 s | 0.95 |

Conclusions:
- Zoom dominance separates rejected from liked work (with reel_1 the exception: its opening is a slow push on a gate, but the gate itself opens and transforms), so it is a hard gate at <= 0.20.
- Pixel "world motion" does NOT measure whether the world acts. Particle shimmer scores high, while the competitor's calm, readable holds score low.
- The owner's main complaints (looks 2D/childish, water doesn't look like water, random crops, no visual understanding) are judgements of look and storytelling, so they go through the rubric review, not numbers.
