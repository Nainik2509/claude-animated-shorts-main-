"""Owner's ElevenLabs take (1.0x, natural): trims lead, shortens silent pauses > .7 s to .7 s (comic beats kept), ASR word times mapped onto the
caption tokens (script.json lines; owner-approved 'a childhood') with a fuzzy DP; writes audio/voice.wav, audio/mix.wav (voice
only, -14 LUFS) and timing.json."""
import sys,json,math,re,difflib,unicodedata
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'templates/audio'))
from dsp import integrated
from faster_whisper import WhisperModel
A=Path(__file__).resolve().parent;R=A.parent;SR=48000;FPS=30
S=json.loads((R/'script.json').read_text());LINES=[S[str(i)] for i in range(1,len(S)+1)]
TOK=[t for L in LINES for t in L.split()]
x,_=sf.read(A/'eleven-take.wav')
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=6,local_files_only=True)
P='Singapore, chewing gum, 1992, train doors, pharmacists.'
segs,_=m.transcribe(str(A/'eleven-take.wav'),language='en',word_timestamps=True,beam_size=5,initial_prompt=P,condition_on_previous_text=False)
Wd=[dict(w=w.word.strip(),s=w.start,e=w.end) for s in segs for w in s.words]
print(' '.join(q['w'] for q in Wd))
# cut silent pauses > .5 s down to .5 s
cuts=[]
for u,v in zip(Wd,Wd[1:]):
 g=v['s']-u['e']
 if g>.25:
  c=(u['e']+v['s'])/2;h=(g-.25)/2;seg=x[int((c-h)*SR):int((c+h)*SR)]
  if len(seg) and np.sqrt(np.mean(seg**2))<.015:cuts.append((c-h,c+h))
a0=max(0,Wd[0]['s']-.08)
env=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'));b0=min(len(x)/SR,np.where(env>env.max()*.01)[0][-1]/SR+.06)
out=[];pos=a0
for c,d in cuts:out.append(x[int(pos*SR):int(c*SR)]);pos=d
out.append(x[int(pos*SR):int(b0*SR)])
for k,s in enumerate(out):
 f=min(480,len(s)//4);s=s.copy();s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);out[k]=s
y=np.concatenate(out)
def rm(t):
 r=t-a0
 for c,d in cuts:
  if t>=d:r-=d-c
 return r
for q in Wd:q['s'],q['e']=rm(q['s']),rm(q['e'])
nz=lambda t:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower())
sn=[{'no':'number','mr':'mister'}.get(nz(t),nz(t)) for t in TOK];hn=[{'mr':'mister','twentyone':'21'}.get(nz(q['w']),nz(q['w'])) for q in Wd]
sim=lambda a,b:difflib.SequenceMatcher(None,a,b,autojunk=False).ratio() if a and b else 0.
I,J=len(sn),len(hn);INF=1e9;Dm=[[INF]*(J+1) for _ in range(I+1)];B=[[None]*(J+1) for _ in range(I+1)];Dm[0][0]=0
for i in range(I+1):
 for j in range(J+1):
  if Dm[i][j]>=INF:continue
  st=[]
  if i<I and j<J:st.append((1,1,1-sim(sn[i],hn[j])))
  if i<I and j+1<J:st.append((1,2,1.25-sim(sn[i],hn[j]+hn[j+1])))
  if i+1<I and j<J:st.append((2,1,1.25-sim(sn[i]+sn[i+1],hn[j])))
  if i<I:st.append((1,0,.75))
  if j<J:st.append((0,1,.75))
  for di,dj,c in st:
   if Dm[i][j]+c<Dm[i+di][j+dj]:Dm[i+di][j+dj]=Dm[i][j]+c;B[i+di][j+dj]=(di,dj)
ts=[None]*I;te=[None]*I;i,j=I,J
while i or j:
 di,dj=B[i][j];i0,j0=i-di,j-dj
 if di and dj:
  s_,e_=Wd[j0]['s'],Wd[j-1]['e']
  if di==1:ts[i0],te[i0]=s_,e_
  else:mm=(s_+e_)/2;ts[i0],te[i0],ts[i0+1],te[i0+1]=s_,mm,mm,e_
 i,j=i0,j0
for q in range(I):
 if ts[q] is None:ts[q]=te[q-1] if q else 0;te[q]=ts[q]+.15
for q in range(1,I):ts[q]=max(ts[q],ts[q-1]+.02);te[q]=max(te[q],ts[q]+.05)
F=math.ceil((len(y)/SR+1.3)*FPS);N=F*1600;v=np.zeros(N);v[:len(y)]=y;v2=np.column_stack((v,v))
v2*=.89/np.abs(v2).max();sf.write(A/'voice.wav',v2,SR,subtype='PCM_24')
mx=v2*10**((-14-integrated(v2.T))/20);c=10**(-2.3/20);th=c*.86;a=np.abs(mx);mx=np.sign(mx)*np.where(a>th,th+(c-th)*np.tanh((a-th)/(c-th)),a)
sf.write(A/'mix.wav',mx,SR,subtype='PCM_24')
shots=[];k=0
for li,L in enumerate(LINES):
 n=len(L.split());ws=[dict(text=TOK[k+q],start=round(ts[k+q],4),end=round(te[k+q],4)) for q in range(n)];k+=n
 shots.append({'id':li+1,'a':0 if li==0 else max(0,round(ws[0]['start']*FPS)-3),'text':L,'words':ws})
for li,s in enumerate(shots):s['b']=shots[li+1]['a'] if li+1<len(shots) else F
shots=[{'id':s['id'],'a':s['a'],'b':s['b'],'text':s['text'],'words':s['words']} for s in shots]
(R/'timing.json').write_text(json.dumps({'fps':FPS,'totalFrames':F,'duration':F/FPS,'speed':1.0,'voice':'ElevenLabs PVC Mike - 2D & 3D POV Storytime (owner take, 2026-11-12)','timingSource':'faster-whisper small.en, fuzzy-aligned to caption tokens','shots':shots},indent=1,ensure_ascii=False))
print('frames',F,'seconds',round(F/FPS,2),'cuts',len(cuts))
for s in shots:print(s['id'],s['a'],' '.join(f"{w['text']}@{round(w['start']*FPS)}" for w in s['words']))
