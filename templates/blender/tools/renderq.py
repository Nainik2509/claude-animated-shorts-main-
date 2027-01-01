#!/usr/bin/env python3
"""Sticky Tales render queue: ONE Blender render at a time (the GPU is the bottleneck; parallel renders on
the M3 only slow each other down), resumable, with progress/ETA, verification, encode and audio mux.

Films submit jobs; a single worker drains the queue:

  python3 templates/blender/tools/renderq.py submit --film ex-2am --script films/ex-2am/shots/s01.py \
        --out films/ex-2am/frames/s01 --start 1 --end 240 --preset final [--priority 5] [--args "--foo 1"]
  python3 templates/blender/tools/renderq.py submit --film ex-2am --encode-only --frames-glob "films/ex-2am/frames/*/f_*.png" \
        --mp4 films/ex-2am/Ex-2AM.mp4 --audio films/ex-2am/audio/mix.wav --after ex-2am      (concat all shots + mux)
  python3 templates/blender/tools/renderq.py run            # worker (exits if another worker holds the lock)
  python3 templates/blender/tools/renderq.py status

Contract for shot scripts: `Blender -b -P <script> -- --preset <p> --anim --start A --end B --out <dir> [args]`
writing <dir>/f_####.png (all lib-based scripts do). Resume = render only missing/zero-byte frames.
State: templates/blender/queue/{jobs/*.json, status.json, worker.lock, logs/}.
"""
import argparse, fcntl, glob, json, os, re, shutil, subprocess, sys, time, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
Q = os.path.join(REPO, 'templates', 'blender', 'queue')
JOBS = os.path.join(Q, 'jobs'); LOGS = os.path.join(Q, 'logs')
BLENDER = os.environ.get('BLENDER', '/Applications/Blender.app/Contents/MacOS/Blender')
MIN_FREE_GB = float(os.environ.get('RENDERQ_MIN_FREE_GB', '10'))
CHUNK = 30


def _abs(p): return p if os.path.isabs(p) else os.path.join(REPO, p)


def _write(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f: json.dump(data, f, indent=1)
    os.replace(tmp, path)


def jobs():
    out = []
    for p in sorted(glob.glob(os.path.join(JOBS, '*.json'))):
        try: out.append(json.load(open(p)))
        except Exception: pass
    return sorted(out, key=lambda j: (-j.get('priority', 0), j['submitted']))


def save_job(j): _write(os.path.join(JOBS, j['id'] + '.json'), j)


def free_gb(path=REPO):
    return shutil.disk_usage(path).free / 1e9


def frame_path(out, f): return os.path.join(_abs(out), f'f_{f:04d}.png')


def missing(j):
    m = []
    for f in range(j['start'], j['end'] + 1):
        p = frame_path(j['out'], f)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            if os.path.exists(p): os.remove(p)  # interrupted placeholder
            m.append(f)
    return m


def ranges(frames, chunk):
    out = []; s = p = None
    for f in frames:
        if s is None: s = p = f; continue
        if f == p + 1 and f - s + 1 <= chunk: p = f; continue
        out.append((s, p)); s = p = f
    if s is not None: out.append((s, p))
    return out


def status_update(cur=None):
    js = jobs(); st = {'updated': time.strftime('%Y-%m-%d %H:%M:%S'), 'free_gb': round(free_gb(), 1), 'jobs': []}
    remaining_s = 0.0
    for j in js:
        e = {k: j.get(k) for k in ('id', 'film', 'state', 'preset', 'start', 'end', 'done', 'total', 's_per_frame', 'error', 'mp4')}
        if j['state'] in ('pending', 'running') and j.get('kind') == 'render':
            left = (j.get('total') or 0) - (j.get('done') or 0)
            remaining_s += left * (j.get('s_per_frame') or 6.0)
        st['jobs'].append(e)
    st['eta_all_min'] = round(remaining_s / 60, 1)
    st['current'] = cur
    _write(os.path.join(Q, 'status.json'), st)
    return st


def cmd_submit(a):
    os.makedirs(JOBS, exist_ok=True)
    j = dict(id=time.strftime('%Y%m%d-%H%M%S-') + uuid.uuid4().hex[:4], film=a.film, submitted=time.time(),
             priority=a.priority, state='pending', preset=a.preset, args=a.args, after=a.after)
    if a.encode_only:
        j.update(kind='encode', frames_glob=a.frames_glob, mp4=a.mp4, audio=a.audio, fps=a.fps)
    else:
        j.update(kind='render', script=a.script, out=a.out, start=a.start, end=a.end, total=a.end - a.start + 1, done=0,
                 mp4=a.mp4, audio=a.audio, fps=a.fps)
    save_job(j); status_update(); print(j['id'])


def render(j):
    log = open(os.path.join(LOGS, j['id'] + '.log'), 'a')
    os.makedirs(_abs(j['out']), exist_ok=True)
    todo = missing(j); j['done'] = j['total'] - len(todo); save_job(j)
    t_start = time.time(); rendered = 0
    for s0, s1 in ranges(todo, CHUNK):
        if free_gb() < MIN_FREE_GB:
            j['state'] = 'paused-disk'; j['error'] = f'free disk {free_gb():.1f} GB < {MIN_FREE_GB}'; save_job(j); return False
        cmd = [BLENDER, '-b', '-P', _abs(j['script']), '--', '--preset', j['preset'], '--anim',
               '--start', str(s0), '--end', str(s1), '--out', _abs(j['out'])] + (j['args'].split() if j.get('args') else [])
        log.write('\n$ ' + ' '.join(cmd) + '\n'); log.flush()
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=REPO)
        for line in p.stdout:
            if 'Saved:' in line or 'Traceback' in line or 'Error' in line or line.startswith('['):
                log.write(line); log.flush()
            if 'Saved:' in line:
                rendered += 1; j['done'] += 1
                j['s_per_frame'] = round((time.time() - t_start) / rendered, 2)
                save_job(j); status_update({'id': j['id'], 'film': j['film'], 'frame': j['done'], 'of': j['total'],
                                            'eta_min': round((j['total'] - j['done']) * j['s_per_frame'] / 60, 1)})
        if p.wait() != 0:
            j['state'] = 'failed'; j['error'] = f'blender exit {p.returncode} on {s0}-{s1} (see logs/{j["id"]}.log)'; save_job(j); return False
    left = missing(j)
    if left:
        j['state'] = 'failed'; j['error'] = f'{len(left)} frames missing after render: {left[:10]}'; save_job(j); return False
    j['done'] = j['total']; save_job(j)
    return True


def encode(frames, mp4, fps=30, audio=None, log=None):
    mp4 = _abs(mp4); os.makedirs(os.path.dirname(mp4), exist_ok=True)
    lst = mp4 + '.seq'  # sequential symlinks -> exact frame count with the image2 demuxer
    shutil.rmtree(lst, ignore_errors=True); os.makedirs(lst)
    for i, p in enumerate(frames): os.symlink(os.path.abspath(p), os.path.join(lst, f'{i:06d}.png'))
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(lst, '%06d.png')]
    if audio and os.path.exists(_abs(audio)): cmd += ['-i', _abs(audio)]
    else: cmd += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
    cmd += ['-map', '0:v', '-map', '1:a', '-r', str(fps), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', mp4]
    r = subprocess.run(cmd, capture_output=True, text=True)
    shutil.rmtree(lst, ignore_errors=True)
    if r.returncode != 0: raise RuntimeError(r.stderr[-500:])
    n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_frames', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout.strip()
    return int(n or 0)


def finish(j):
    if j.get('kind') == 'encode':
        frames = sorted(glob.glob(_abs(j['frames_glob'])))
        if not frames: raise RuntimeError('no frames for ' + j['frames_glob'])
    else:
        frames = [frame_path(j['out'], f) for f in range(j['start'], j['end'] + 1)]
    if j.get('mp4'):
        n = encode(frames, j['mp4'], j.get('fps', 30), j.get('audio'))
        if n != len(frames): raise RuntimeError(f'encoded {n} frames, expected {len(frames)}')
        j['encoded_frames'] = n


def cmd_run(a):
    os.makedirs(JOBS, exist_ok=True); os.makedirs(LOGS, exist_ok=True)
    lockf = open(os.path.join(Q, 'worker.lock'), 'w')
    try: fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('another worker is running'); return
    lockf.write(str(os.getpid())); lockf.flush()
    while True:
        js = [j for j in jobs() if j['state'] in ('pending', 'running', 'paused-disk')]
        allj = jobs()
        def blocked(j):  # an 'after' job waits until every render job of that film is done
            return bool(j.get('after')) and any(x['film'] == j['after'] and x.get('kind') == 'render' and x['state'] != 'done'
                                                 and x['id'] != j['id'] for x in allj)
        ready = [j for j in js if not blocked(j)]
        if not ready:
            status_update(); print('queue empty'); return
        j = ready[0]; j['state'] = 'running'; j['started'] = time.time(); save_job(j); status_update({'id': j['id'], 'film': j['film']})
        try:
            ok = render(j) if j.get('kind') == 'render' else True
            if ok:
                finish(j); j['state'] = 'done'; j['finished'] = time.time(); j['error'] = None
        except Exception as e:
            j['state'] = 'failed'; j['error'] = str(e)[:500]
        save_job(j); status_update()
        if j['state'] == 'paused-disk':
            print(j['error']); return
        if a.once: return


def cmd_status(a):
    st = status_update(None)
    for j in st['jobs']:
        print(f"{j['id']}  {j['film']:<20} {j['state']:<11} {j.get('done') or 0}/{j.get('total') or '-'}  "
              f"{j.get('s_per_frame') or '-'} s/f  {j.get('error') or ''}")
    print(f"free {st['free_gb']} GB, remaining ~{st['eta_all_min']} min")


def cmd_retry(a):
    for j in jobs():
        if j['id'] == a.id or (a.id == 'failed' and j['state'] == 'failed'):
            j['state'] = 'pending'; j['error'] = None; save_job(j)
    status_update()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('submit'); s.add_argument('--film', required=True); s.add_argument('--script'); s.add_argument('--out')
    s.add_argument('--start', type=int, default=1); s.add_argument('--end', type=int, default=1); s.add_argument('--preset', default='final')
    s.add_argument('--priority', type=int, default=0); s.add_argument('--args', default=''); s.add_argument('--mp4'); s.add_argument('--audio')
    s.add_argument('--fps', type=int, default=30); s.add_argument('--after'); s.add_argument('--encode-only', action='store_true')
    s.add_argument('--frames-glob'); s.set_defaults(fn=cmd_submit)
    r = sp.add_parser('run'); r.add_argument('--once', action='store_true'); r.set_defaults(fn=cmd_run)
    t = sp.add_parser('status'); t.set_defaults(fn=cmd_status)
    rt = sp.add_parser('retry'); rt.add_argument('id'); rt.set_defaults(fn=cmd_retry)
    a = ap.parse_args(); a.fn(a)
