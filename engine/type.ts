// Sticky Tales editorial type: one family, two weights, one accent, no outlines or bounces.
// Every text block is placed in a slot that faces do not pass through, decided once per block from precomputed head boxes.
export type Box={x:number,y:number,w:number,h:number};
const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
const out3=(t:number)=>1-Math.pow(1-clamp(t),3);
const inOut=(t:number)=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;};
export const ACCENT='#ffd54a';
// Frosted plate: blur what is already drawn under the rectangle, then a soft dark tint.
function frost(c:CanvasRenderingContext2D,x:number,y:number,w:number,h:number,r:number,a:number,u:number){if(a<=0)return;c.save();c.globalAlpha=1;c.beginPath();c.roundRect(x,y,w,h,r);c.clip();c.filter=`blur(${Math.round(22*u)}px)`;c.globalAlpha=a;c.drawImage(c.canvas,0,0);c.filter='none';c.fillStyle=`rgba(14,11,26,${.42*a})`;c.fillRect(x,y,w,h);c.restore();
 c.save();c.globalAlpha=a*.5;c.strokeStyle='rgba(255,255,255,.22)';c.lineWidth=1.5*u;c.beginPath();c.roundRect(x+.5,y+.5,w-1,h-1,r);c.stroke();c.restore();}
// Caption font: the default also covers Hindi. Pass 'Montserrat' for Latin-only captions.
export function makeType(W:number,H:number,shots:any[],family='"Kohinoor Devanagari", Montserrat'){
 const u=W/1080;const heads:Box[][]=[];const m=document.createElement('canvas').getContext('2d')!;
 const overlap=(r:Box,f0:number,f1:number)=>{let n=0;for(let f=f0;f<=f1;f++)for(const h of heads[f]||[]){const ix=Math.min(r.x+r.w,h.x+h.w)-Math.max(r.x,h.x),iy=Math.min(r.y+r.h,h.y+h.h)-Math.max(r.y,h.y);if(ix>0&&iy>0)n+=ix*iy;}return n;};
 const pick=(c:Box[],f0:number,f1:number)=>{let best=c[0],bn=Infinity;for(const r of c){const n=overlap(r,f0,f1);if(n<bn*.7||(n===0&&bn>0)){bn=n;best=r;}}return best;};
 // ---------- captions: 1-3 words, revealed as spoken, placed off faces ----------
 const words=shots.flatMap((s:any)=>s.words.map((w:any)=>({t:w.text as string,a:Math.round(w.start*30),e:Math.round(w.end*30)})));
 const groups:{w:typeof words,a:number,e:number,y?:number}[]=[];let cur:typeof words=[];
 const flush=()=>{if(cur.length)groups.push({w:cur,a:cur[0].a,e:cur[cur.length-1].e});cur=[];};
 for(const w of words){if(cur.length){const txt=cur.map(x=>x.t).join(' '),p=cur[cur.length-1].t;if(/[.,?!।]$/.test(p)||cur.length>=3||txt.length+1+w.t.length>15)flush();}cur.push(w);}flush();
 const EM=W*.0629,LH=EM*1.25;
 const font=(wt=800,s=EM)=>`${wt} ${s}px ${family}`;
 function drawCaptions(c:CanvasRenderingContext2D,f:number){
  let gi=-1;for(let i=0;i<groups.length;i++)if(groups[i].a-2<=f)gi=i;if(gi<0)return;const g=groups[gi],nx=groups[gi+1];
  const end=nx?Math.min(nx.a-2,g.e+16):g.e+20;if(f>end)return;
  c.save();c.font=font(700);const full=g.w.map(x=>x.t).join(' '),tw=c.measureText(full).width;
  if(g.y===undefined){const ys=[.745,.815,.665];g.y=pick(ys.map(y=>({x:W/2-tw/2-20*u,y:H*y-LH/2,w:tw+40*u,h:LH})),g.a,end).y+LH/2;}
  const fadeOut=clamp((end-f)/4);const gin=out3((f-g.a+2)/5);void gin;c.font=font(700);let x=W/2-tw/2;const sp=c.measureText(' ').width;
  c.textBaseline='middle';
  for(const w of g.w){const ww=c.measureText(w.t).width;const k=out3((f-g.a+2)/3);if(k>0){const a=k*fadeOut;const y=g.y+(1-k)*6*u;
    c.globalAlpha=a;c.lineJoin='round';c.miterLimit=2;c.shadowColor='rgba(0,0,0,.65)';c.shadowBlur=EM*.2;c.shadowOffsetY=EM*.05;c.strokeStyle='#000';c.lineWidth=EM*.19;c.strokeText(w.t,x,y);c.shadowColor='transparent';c.fillStyle=/[0-9$₿]/.test(w.t)?ACCENT:'#ffffff';c.fillText(w.t,x,y);}
   x+=ww+sp;}
  c.restore();}
 // ---------- tag: accent bar + tracked kicker (+ optional title), mask reveal ----------
 type Tag={t0:number,t1:number,kicker:string,title?:string,slot?:Box};
 function tag(c:CanvasRenderingContext2D,f:number,o:Tag){
  if(f<o.t0||f>o.t1)return;const ks=30*u,ts=84*u;c.save();c.font=font(700,ks);(c as any).letterSpacing=`${ks*.16}px`;const kw=c.measureText(o.kicker).width;
  c.font=font(800,ts);(c as any).letterSpacing='0px';const tw=o.title?c.measureText(o.title).width:0;const bw=Math.max(kw,tw)+60*u,bh=o.title?ks+ts*1.1+22*u:ks+24*u;
  if(!o.slot){const L=74*u,cands=[{x:L,y:H*.085,w:bw,h:bh},{x:W-L-bw,y:H*.085,w:bw,h:bh},{x:L,y:H*.17,w:bw,h:bh},{x:W-L-bw,y:H*.17,w:bw,h:bh}];o.slot=pick(cands,o.t0,o.t1);}
  const s=o.slot,d=f-o.t0,rev=inOut(d/9),bar=out3(d/6),fade=clamp((o.t1-f)/6);frost(c,s.x-26*u,s.y-22*u,bw+40*u,bh+44*u,26*u,out3(d/7)*fade,u);c.globalAlpha=fade;
  c.shadowColor='rgba(8,6,18,.5)';c.shadowBlur=26*u;c.shadowOffsetY=4*u;
  c.fillStyle=ACCENT;c.fillRect(s.x,s.y,6*u,bh*bar);
  c.beginPath();c.rect(s.x+22*u,s.y,bw,bh*rev+2);c.clip();const dy=(1-rev)*18*u;c.textBaseline='top';
  c.font=font(700,ks);(c as any).letterSpacing=`${ks*.16}px`;c.fillStyle='rgba(255,255,255,.88)';c.fillText(o.kicker,s.x+24*u,s.y+4*u+dy);
  if(o.title){c.font=font(800,ts);(c as any).letterSpacing='0px';c.fillStyle='#ffffff';c.fillText(o.title,s.x+22*u,s.y+ks+18*u+dy);}
  c.restore();}
 // ---------- stat: one big number with a small label, counted with ease-out ----------
 type Stat={t0:number,t1:number,text:(k:number)=>string,label:string,dur?:number,slot?:Box,measure?:string};
 function stat(c:CanvasRenderingContext2D,f:number,o:Stat){
  if(f<o.t0||f>o.t1)return;const ns=118*u,ls=32*u;const k=out3((f-o.t0)/(o.dur||18));const txt=o.text(k);
  c.save();c.font=font(800,ns);const nw=c.measureText(o.measure||o.text(1)).width;const bh=ns+ls+30*u;
  if(!o.slot){const cands=[.11,.19,.58].map(y=>({x:W/2-nw/2-30*u,y:H*y,w:nw+60*u,h:bh}));o.slot=pick(cands,o.t0,o.t1);}
  const s=o.slot,d=f-o.t0,rev=inOut(d/9),fade=clamp((o.t1-f)/6);c.globalAlpha=fade;c.beginPath();c.rect(0,s.y-10*u,W,(bh+20*u)*rev);c.clip();
  const dy=(1-rev)*24*u;c.textAlign='center';c.textBaseline='top';c.shadowColor='rgba(8,6,18,.6)';c.shadowBlur=34*u;c.shadowOffsetY=6*u;
  c.fillStyle='#ffffff';c.fillText(txt,W/2,s.y+dy);c.font=font(700,ls);(c as any).letterSpacing=`${ls*.2}px`;if(o.label){c.fillStyle=ACCENT;c.fillText(o.label,W/2,s.y+ns+14*u+dy);}c.restore();}
 return {heads,groups,drawCaptions,tag,stat,inOut,out3};
}
// Head boxes in screen pixels for a set of beans (call after the camera and poses are set).
export function headBoxes(beans:{root:any,head:any}[],camera:any,W:number,H:number,V:(x?:number,y?:number,z?:number)=>any){
 const out:Box[]=[];const up=V(0,1,0).applyQuaternion(camera.quaternion);
 for(const b of beans){if(!b.root.visible)continue;let vis=true;b.root.traverseAncestors((a:any)=>{if(!a.visible)vis=false;});if(!vis)continue;
  const p=b.head.getWorldPosition(V());const s=b.root.scale.x;const q=p.clone().project(camera);if(q.z>1)continue;const r2=p.clone().addScaledVector(up,.62*s).project(camera);
  const x=(q.x+1)/2*W,y=(1-q.y)/2*H,r=Math.abs((1-r2.y)/2*H-y);out.push({x:x-r*1.15,y:y-r*1.3,w:r*2.3,h:r*2.6});}
 return out;}
