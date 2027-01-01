#!/usr/bin/env python3
"""Look gate v10 (2026-11-20 night): BLOCKING checks vs DIAGNOSTIC warnings.

The style bible (templates/style-bible/) is the real standard; this script is a floor check.
The v9 version treated brightness, line density and framing quotas as pass/fail. It passed the
flat-cartoon proof the owner rejected, and it would have failed good shots (a sunlit village at
luma 125, a locked camera on a moving mechanism). Now only meaningful hard failures exit non-zero.

  1. FRAMES  python3 templates/qa/look_gate.py frames <img_or_dir> [--mood auto|day|night]
     BLOCK: blank/flat frame (luma std < 14 outside the caption band).
     WARN : median luma, near-black %, saturation, line density outside the reference range for its
            mood. Compare against the SAME kind of shot before acting on a warning. Day and night are
            reported separately.
  2. SHOTS   python3 templates/qa/look_gate.py shots films/<film>/shots.json
     BLOCK: every shot declares beat_role, first_read and visible_change; reveal/evidence shots
            declare reveal_cue; lens <= 35 mm; times are ordered and non-overlapping.
     WARN : framing mix, height mix, wide-lens share, characters per shot, long holds, mean shot length,
            transitions per 10 s, moving-camera share, location count (03-CAMERA diagnostics).

shots.json = {"duration": s, "shots": [{"id": "S01", "t0": s, "t1": s,
   "beat_role": "character|mechanism|place|evidence", "first_read": "...", "visible_change": "...",
   "reveal_cue": "word or phrase (evidence/reveal shots)", "reveal_frame": 123 (optional),
   "framing": "XCU|CU|M|F|W|I|T|P", "height": "low|eye|high|top", "lens_mm": 20, "chars": 1,
   "move": "push|pull|crane|orbit|pan|track|static", "transition_in": "cut|wipe|zoom|dissolve|whip|match",
   "location": "office"}]}
Exit code: 0 = no blocking failure (warnings may exist), 1 = a blocking failure.
"""
import json, sys, os, glob
import numpy as np
from PIL import Image

# Reference ranges (diagnostic only). Measured on competitor frames + the match study, 2026-11-20.
# Do not tune these to a handful of frames; build a calibration set of owner-approved/rejected renders.
DAY = dict(luma_med=(140, 225), black_max=10.0, sat=(0.18, 0.48), edges_min=2.0)
NIGHT = dict(luma_med=(40, 150), black_max=45.0, sat=(0.20, 0.70), edges_min=1.5)
FLAT_STD = 14.0  # PLAYBOOK flat-frame rule: luma std below this (0-255) outside the caption band = blank


def frame_stats(p):
    im = Image.open(p).convert('RGB').resize((540, 960))
    a = np.asarray(im).astype(float) / 255
    a = np.concatenate([a[:740], a[840:]])  # mask the caption band (~77-87 % height)
    g = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0).mean()
    gx = np.abs(np.diff(g, axis=1))[:-1]
    gy = np.abs(np.diff(g, axis=0))[:, :-1]
    return dict(luma_med=float(np.median(g) * 255), std=float(g.std() * 255), black=float((g < 0.16).mean() * 100),
                sat=float(sat), edges=float(((gx + gy) > 0.25).mean() * 100))


def gate_frames(paths, mood):
    blocks, groups = 0, {'day': [], 'night': []}
    for p in paths:
        s = frame_stats(p)
        m = mood if mood != 'auto' else ('night' if s['luma_med'] < 120 else 'day')
        groups[m].append(s)
        R = DAY if m == 'day' else NIGHT
        warn = []
        if not R['luma_med'][0] <= s['luma_med'] <= R['luma_med'][1]:
            warn.append(f"luma {s['luma_med']:.0f} outside {R['luma_med']}")
        if s['black'] > R['black_max']:
            warn.append(f"near-black {s['black']:.1f}% > {R['black_max']}")
        if not R['sat'][0] <= s['sat'] <= R['sat'][1]:
            warn.append(f"sat {s['sat']:.2f} outside {R['sat']}")
        if s['edges'] < R['edges_min']:
            warn.append(f"lines {s['edges']:.1f}% < {R['edges_min']}")
        block = s['std'] < FLAT_STD
        blocks += block
        tag = 'BLOCK' if block else ('WARN ' if warn else 'ok   ')
        print(f"{tag} {m:5s} {os.path.basename(p):28s} luma {s['luma_med']:5.0f} std {s['std']:4.0f} black {s['black']:4.1f}% "
              f"sat {s['sat']:.2f} lines {s['edges']:4.1f}%  {'blank/flat frame; ' if block else ''}{'; '.join(warn)}")
    for m, g in groups.items():
        if g:
            print(f"{m}: {len(g)} frames; median luma {np.median([x['luma_med'] for x in g]):.0f}; "
                  f"mean lines {np.mean([x['edges'] for x in g]):.1f}%; mean near-black {np.mean([x['black'] for x in g]):.1f}%")
    n = len(paths)
    print(f"night share {len(groups['night']) / n * 100:.0f}% (diagnostic; style bible: night <= ~50 % of a film)")
    print('BLOCKING FAILURE' if blocks else 'NO BLOCKING FAILURE (read the warnings against comparable shots)')
    return blocks == 0


def gate_shots(path):
    d = json.load(open(path))
    shots, dur = d['shots'], d['duration']
    blocks, warns = [], []
    prev = 0.0
    for s in shots:
        sid = s.get('id', f"{s.get('t0')}")
        for k in ('beat_role', 'first_read', 'visible_change'):
            if not str(s.get(k, '')).strip():
                blocks.append(f"{sid}: missing {k}")
        if s.get('beat_role') == 'evidence' or s.get('reveal'):
            if not str(s.get('reveal_cue', '')).strip():
                blocks.append(f"{sid}: evidence/reveal shot without reveal_cue")
        if s.get('lens_mm', 20) > 35:
            blocks.append(f"{sid}: lens {s['lens_mm']} mm > 35")
        if not (s['t0'] >= prev - 1e-6 and s['t1'] > s['t0']):
            blocks.append(f"{sid}: times out of order or overlapping")
        prev = s['t1']
    tot = sum(s['t1'] - s['t0'] for s in shots)
    share = lambda f: sum(s['t1'] - s['t0'] for s in shots if f(s)) / tot * 100
    n10 = dur / 10
    diags = [
        ("face close-ups (CU+XCU) ~14 %", share(lambda s: s.get('framing') in ('CU', 'XCU')) >= 14),
        ("prop inserts (I) ~9-12 %", share(lambda s: s.get('framing') == 'I') >= 9),
        ("medium+full <= ~55 %", share(lambda s: s.get('framing') in ('M', 'F')) <= 55),
        ("a top-down (T) and a through-object (P) shot", any(s.get('framing') == 'T' for s in shots) and any(s.get('framing') == 'P' for s in shots)),
        ("low angle ~18-25 %", share(lambda s: s.get('height') == 'low') >= 18),
        ("high/top angle ~15-20 %", share(lambda s: s.get('height') in ('high', 'top')) >= 15),
        ("lens <= 28 mm on most of the film", share(lambda s: s.get('lens_mm', 20) <= 28) >= 70),
        ("<= 2 characters on ~75 % of time", share(lambda s: s.get('chars', 1) <= 2) >= 75),
        ("no static hold > 3.5 s / moving hold > 5.5 s (fine if the hold IS the point: say so in first_read)",
         all((s['t1'] - s['t0']) <= (5.5 if s.get('move', 'static') != 'static' else 3.5) for s in shots)),
        ("mean shot ~<= 2.0 s", tot / len(shots) <= 2.0),
        ("designed transitions ~1 per 10 s", sum(s.get('transition_in', 'cut') != 'cut' for s in shots) / n10 >= 0.8),
        ("moving camera most of the time (a locked camera on a moving mechanism is fine)", share(lambda s: s.get('move', 'static') != 'static') >= 80),
        ("~5 locations in a 45 s film (never invent one to hit this)", len({s.get('location') for s in shots}) >= 5),
    ]
    for b in blocks:
        print(f"BLOCK {b}")
    for name, ok in diags:
        print(f"{'ok   ' if ok else 'WARN '} {name}")
    print('BLOCKING FAILURE' if blocks else 'NO BLOCKING FAILURE (warnings are diagnostics, not quotas)')
    return not blocks


if __name__ == '__main__':
    mode, target = sys.argv[1], sys.argv[2]
    if mode == 'frames':
        mood = sys.argv[sys.argv.index('--mood') + 1] if '--mood' in sys.argv else 'auto'
        paths = sorted(glob.glob(os.path.join(target, '*.[pj][np]g'))) if os.path.isdir(target) else [target]
        sys.exit(0 if gate_frames(paths, mood) else 1)
    sys.exit(0 if gate_shots(target) else 1)
