"""Mix: voice (king) + each shot's own game audio ducked ~25 dB under it + a few
licensed SFX (audio/sfx-pro, see LICENSES.md). Loudness-normalised to -14 LUFS.
usage: python audio.py [out.wav]"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

FILM = B.FILM
SFX = os.path.join(FILM, 'audio', 'sfx-pro')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B.HERE, 'mix.wav')
DUR = B.TOTAL / B.FPS
VOICE_MEAN = -22.3
CLIP_MEAN = {'53C6gUqRpK4': -12.6, 'GVTE_MuInQg': -11.0, 'L-9NI3mHZVo': -14.9, B.T1: -16.6, B.T2: -14.0}
REL = -25.0  # clip audio sits this far under the voice


def sfx_list():
    w = B.word_frame
    cues = [
        # (file, timeline frame, gain dB, src offset s, dur s, why)
        ('mk-1641', 0, -21, 0.0, 3.2, 'police siren under the hook chase'),
        ('mk-2700', 98, -20, 2.0, 2.1, 'helicopter rotor under the heli shot'),
        ('mk-1898', 304, -14, 0.0, 0.9, 'soft swish as the meter card arrives'),
        ('mk-2354', w('face'), -12, 0.0, 0.8, 'pop: FACE icon'),
        ('mk-2354', w('outfit'), -12, 0.0, 0.8, 'pop: OUTFIT icon'),
        ('mk-2354', w('getaway'), -12, 0.0, 0.8, 'pop: CAR icon'),
        ('mk-1133', w('CCTV'), -10, 0.0, 0.35, 'shutter: CCTV icon'),
        ('fs-825989', w('Red'), -22, 0.0, 0.36, 'radio chirp: red stars, the search'),
        ('mk-1898', 1009, -16, 0.0, 0.8, 'cloth swish: change clothes'),
        ('fs-825989', 1062, -22, 0.0, 0.36, 'radio chirp: one officer'),
    ]
    return cues


def main():
    inputs = ['-i', os.path.join(FILM, 'audio', 'voice.wav')]
    chains = ['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=%.4f[v]' % DUR]
    mix = ['[v]']
    k = 1
    log = []
    for s in B.EDL:
        if s['mode'] == 'card' or s.get('speed', 1) == 0:
            continue
        a0 = max(s['a'] - B.XF // 2, 0); b0 = min(s['b'] + B.XF // 2, B.TOTAL)
        t = s['t'] - (s['a'] - a0) / B.FPS
        d = (b0 - a0) / B.FPS
        g = VOICE_MEAN + REL - CLIP_MEAN[s['src']]
        inputs += ['-ss', f'{t:.3f}', '-t', f'{d:.3f}', '-i', os.path.join(B.SRC, s['src'] + '.mp4')]
        chains.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.1f}dB,'
                      f'afade=t=in:d=0.15,afade=t=out:st={d - .2:.3f}:d=0.2,adelay={int(a0 / B.FPS * 1000)}:all=1[c{k}]')
        mix.append(f'[c{k}]'); log.append(dict(shot=s['id'], src=s['src'], t=round(t, 3), dur=round(d, 3), gain_db=round(g, 1)))
        k += 1
    for name, f, g, off, d, why in sfx_list():
        inputs += ['-ss', f'{off:.3f}', '-t', f'{d:.3f}', '-i', os.path.join(SFX, name + '.wav')]
        chains.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,'
                      f'afade=t=out:st={max(d - .15, 0):.3f}:d=0.15,adelay={int(f / B.FPS * 1000)}:all=1[c{k}]')
        mix.append(f'[c{k}]'); log.append(dict(sfx=name, frame=f, gain_db=g, why=why))
        k += 1
    chains.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{DUR:.4f}[pre]')
    pre = OUT.replace('.wav', '-pre.wav')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y'] + inputs +
                          ['-filter_complex', ';'.join(chains), '-map', '[pre]', '-c:a', 'pcm_s24le', pre])
    # two-pass loudnorm to -14 LUFS, -1.5 dBTP
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-ar', '48000', '-c:a', 'pcm_s16le', OUT])
    os.remove(pre)
    json.dump(log, open(OUT.replace('.wav', '-cues.json'), 'w'), indent=1)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
