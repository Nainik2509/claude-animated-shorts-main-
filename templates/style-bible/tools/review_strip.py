#!/usr/bin/env python3
"""Build time-labelled shot strips from a *rendered* animatic and JSON shot list.
Requires: Python 3.9+, Pillow, ffmpeg and ffprobe on PATH. Does not score art.
Example: python review_strip.py rough.mp4 shots.json review.jpg
"""
import argparse, io, json, math, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def sample(video, t):
    args=['ffmpeg','-v','error','-ss',f'{t:.6f}','-i',str(video),'-map','0:v:0','-frames:v','1','-vf','scale=162:288:force_original_aspect_ratio=decrease,pad=162:288:(ow-iw)/2:(oh-ih)/2','-f','image2pipe','-c:v','png','pipe:1']
    # -ss can hit EOF beyond the last encoded frame: parent bounds it using duration and fps.
    raw=subprocess.check_output(args,stderr=subprocess.PIPE)
    if not raw: raise ValueError(f'No frame at {t:.3f}s. Check shot boundaries against video stream.')
    return Image.open(io.BytesIO(raw)).convert('RGB')


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('video',type=Path);ap.add_argument('shots',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args()
    for x in ['ffmpeg','ffprobe']:
        if not shutil.which(x): raise ValueError(f'{x} not found on PATH')
    metadata=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration,avg_frame_rate:format=duration','-of','json',str(a.video)],stderr=subprocess.PIPE)); s=metadata['streams'][0]; duration=float(s.get('duration') or metadata['format']['duration']); num,den=map(float,s.get('avg_frame_rate','0/1').split('/')); frame=den/num if num>0 and den>0 else 1/24
    shots=json.loads(a.shots.read_text())['shots']; seen=set(); prev=0
    if not shots: raise ValueError('No shots in manifest')
    for sh in shots:
        i=str(sh['id']);start=float(sh['start']);end=float(sh['end'])
        if not i or i in seen or not(math.isfinite(start) and math.isfinite(end) and 0<=start<end<=duration+0.001 and start>=prev-0.00001): raise ValueError(f'Invalid, overlapping or out-of-bounds shot: {i}; video is {duration:.3f}s')
        seen.add(i);prev=end
    if a.output.suffix.lower() not in {'.jpg','.jpeg','.png'}:raise ValueError('Use .jpg or .png output')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    # Three start/middle/end samples per shot, six shots per page. Labels give requested seek times.
    for idx in range(0,len(shots),6):
        batch=shots[idx:idx+6]; page=Image.new('RGB',(536,52+len(batch)*330),(24,31,30));d=ImageDraw.Draw(page);d.text((15,15),'SHOT REVIEW  /  three samples per shot',fill='white');
        for r,sh in enumerate(batch):
            y=48+r*330;start=float(sh['start']);end=float(sh['end']);d.text((15,y),str(sh['id']),fill='white')
            for c,p in enumerate((0.08,.50,.92)):
                t=max(0,min(start+p*(end-start),duration-frame)); x=15+c*171;page.paste(sample(a.video,t),(x,y+17)); d.text((x,y+307),f'{t:.2f}s',fill=(194,209,199))
        path=a.output if idx==0 else a.output.with_name(f'{a.output.stem}_{idx//6+1:02}{a.output.suffix}');page.save(path);print(path)

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,KeyError,IndexError,subprocess.CalledProcessError) as exc:
        sys.exit(f'Review strip failed: {exc}')
