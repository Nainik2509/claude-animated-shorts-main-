"""Motion checkpoint (PLAYBOOK stage 3/4): measures what the owner judges, not just camera numbers.

usage (repo root, vee venv python):
  python templates/qa/checkpoint.py <video.mp4> [--out DIR] [--seconds 12] [--competitor films/analysis-v6/src/reel_1/reel_1.mp4] [--start 0] [--dur 0]

Per frame pair (180x320 gray, caption band .62-.92 masked):
  - camera motion = similarity transform from tracked features (LK flow + RANSAC);
  - WORLD motion = residual difference after warping the previous frame by the camera transform
    (things moving in the scene, not the camera); a frame "has world motion" if > 1.5% of pixels change by > 12 levels;
  - zoom-dominant = camera moving mainly by scale (|log scale| large, translation/rotation small).
Outputs DIR/checkpoint.json, DIR/report.md, DIR/filmstrip.jpg (competitor top, ours bottom, 0.4 s steps).
Hard gates (calibrated, see templates/qa/README.md): flat frames == 0; zoom-dominant share of moving-camera frames <= 0.20.
Everything else is info; the look & story review (REVIEW-RUBRIC.md) is mandatory.
"""
import sys, os, json, subprocess, argparse
import numpy as np, cv2

W, H = 180, 320
CAP = (0.62, 0.92)


def frames(path, start=0.0, dur=0.0, fps=30):
    args = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', path, '-vf', f'fps={fps},scale={W}:{H},format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)


def analyse(fr):
    mask = np.ones((H, W), np.uint8); mask[int(H * CAP[0]):int(H * CAP[1])] = 0
    n = len(fr); world = np.zeros(n); zoomdom = np.zeros(n, bool); moving = np.zeros(n, bool); sd = np.zeros(n)
    for i in range(n):
        sd[i] = fr[i][mask > 0].std()
        if i == 0: continue
        a, b = fr[i - 1], fr[i]
        pts = cv2.goodFeaturesToTrack(a, 300, 0.01, 6, mask=mask)
        M = None
        if pts is not None and len(pts) >= 8:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(a, b, pts, None, winSize=(21, 21), maxLevel=3)
            good = st.ravel() == 1
            if good.sum() >= 8:
                M, inl = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if M is None: M = np.array([[1, 0, 0], [0, 1, 0]], np.float32)
        warped = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        valid = cv2.warpAffine(np.ones((H, W), np.uint8), M, (W, H)) > 0
        m = (mask > 0) & valid
        diff = cv2.absdiff(warped, b)
        world[i] = float((diff[m] > 12).mean()) if m.any() else 0.0
        s = float(np.hypot(M[0, 0], M[1, 0])); rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
        tx, ty = float(M[0, 2] + (s - 1) * W / 2), float(M[1, 2] + (s - 1) * H / 2)  # translation about the frame centre
        trans = np.hypot(tx, ty); zs = abs(np.log(max(s, 1e-6))) * W / 2  # zoom expressed as edge pixels moved
        moving[i] = (trans + zs + abs(rot) * 3) > 0.6
        zoomdom[i] = moving[i] and zs > 1.5 * (trans + abs(rot) * 3)
    return dict(world=world, zoomdom=zoomdom, moving=moving, sd=sd)


def summary(r, fps=30):
    wm = r['world'] > 0.015
    run = best = 0
    for v in wm[1:]:
        run = 0 if v else run + 1; best = max(best, run)
    mv = r['moving'][1:]
    return dict(frames=int(len(r['sd'])),
                flat_frames=int((r['sd'] < 14).sum()),
                world_motion_share=round(float(wm[1:].mean()), 3),
                longest_frozen_world_s=round(best / fps, 2),
                camera_moving_share=round(float(mv.mean()), 3),
                zoom_dominant_share_of_moving=round(float(r['zoomdom'][1:][mv].mean()) if mv.any() else 0.0, 3))


# Calibration 2026-11-18 (templates/qa/README.md): only these discriminate rejected vs liked/competitor films.
# world_motion_share / longest_frozen_world_s are reported as info: particle shimmer scores as "motion" (rejected Tunnel 0.99)
# and the competitor's calm holds score as "frozen" (reel_1 2.27 s), so pixels cannot judge whether the world ACTS.
GATES = [('flat_frames', lambda v: v == 0, '== 0'), ('zoom_dominant_share_of_moving', lambda v: v <= 0.20, '<= 0.20')]
INFO = ['world_motion_share', 'longest_frozen_world_s', 'camera_moving_share']


def filmstrip(ours, comp, out, seconds):
    def strip(path):
        d = f'{out}/_strip_{abs(hash(path))}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(seconds), '-i', path, '-vf', 'fps=2.5,scale=120:-1,tile=15x2:padding=2', '-frames:v', '1', d], check=True)
        return d
    a, b = strip(comp), strip(ours)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-i', b, '-filter_complex', '[0][1]vstack=2', f'{out}/filmstrip.jpg'], check=True)
    for p in (a, b): os.remove(p)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--out'); ap.add_argument('--seconds', type=float, default=12)
    ap.add_argument('--competitor', default='films/analysis-v6/src/reel_1/reel_1.mp4'); ap.add_argument('--start', type=float, default=0); ap.add_argument('--dur', type=float, default=0)
    o = ap.parse_args(); out = o.out or os.path.join(os.path.dirname(os.path.abspath(o.video)), 'qa', 'checkpoint'); os.makedirs(out, exist_ok=True)
    res = summary(analyse(frames(o.video, o.start, o.dur)))
    comp = None
    if o.competitor and os.path.exists(o.competitor):
        cpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'competitor-reference.json')
        if os.path.exists(cpath): comp = json.load(open(cpath))
        else:
            comp = summary(analyse(frames(o.competitor, 0, 40))); json.dump(comp, open(cpath, 'w'), indent=1)
        filmstrip(o.video, o.competitor, out, o.seconds)
    verdict = {k: ('PASS' if f(res[k]) else 'FAIL') for k, f, _ in GATES}
    json.dump(dict(video=o.video, ours=res, competitor=comp, verdict=verdict), open(f'{out}/checkpoint.json', 'w'), indent=1)
    lines = [f'# Motion checkpoint: {o.video}', '', '| metric | ours | competitor | gate | verdict |', '|---|---|---|---|---|']
    for k, f, g in GATES: lines.append(f"| {k} | {res[k]} | {comp.get(k) if comp else '-'} | {g} | {verdict[k]} |")
    lines += [f"| {k} | {res[k]} | {comp.get(k) if comp else '-'} | info | |" for k in INFO]
    lines += ['', 'Filmstrip: filmstrip.jpg (competitor top, ours bottom, 0.4 s steps).',
              'MANDATORY next: the LOOK & STORY REVIEW in templates/qa/REVIEW-RUBRIC.md, done on the filmstrip + full frames. Numbers do not prove quality.']
    open(f'{out}/report.md', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
    sys.exit(0 if all(v == 'PASS' for v in verdict.values()) else 1)


if __name__ == '__main__':
    main()
