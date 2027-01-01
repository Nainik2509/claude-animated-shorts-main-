import * as THREE from 'three';
import {std,bx,cyl,sph,cv,tex,fitText,board,link,NOINK,V,clamp,smooth,lerp} from './tprops';
// Procedural props for "Why Airplane Windows Have Rounded Corners" (Comet window fatigue). Everything is built once;
// film.ts sets per-frame state. ORIGINAL 1950s four-engines-in-the-wing-root jet airliner: no airline names, logos, registrations or flags.
// Jet local frame: nose +x, up +y, wings along z. Fuselage radius JR, length 44, centre of the fuselage at the origin.
export const JR=2.7;                // fuselage radius
export const JGH=5.0;               // fuselage centre height above the ground when parked
export const XS=8.2;                // split station: x >= XS is the "front" piece (cockpit and roof)
const R2=(a:number,b:number)=>a+(b-a);void R2;

// ------------------------------------------------------------- windows
function wShape(w:number,h:number,r:number){const s=new THREE.Shape();const x=-w/2,y=-h/2;r=Math.max(.001,Math.min(r,w/2-1e-3,h/2-1e-3));
 s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0,false);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2,false);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI,false);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,Math.PI*1.5,false);return s;}
const _wg=new Map<string,{frame:THREE.BufferGeometry,glass:THREE.BufferGeometry}>();
export function winGeo(w:number,h:number,r:number,f=.1,depth=.1){const key=[w,h,r,f,depth].map(x=>x.toFixed(3)).join('|');let g=_wg.get(key);if(g)return g;
 const outer=wShape(w+2*f,h+2*f,r+f);outer.holes.push(new THREE.Path(wShape(w,h,r).getPoints(10)));
 const frame=new THREE.ExtrudeGeometry(outer,{depth,bevelEnabled:true,bevelSize:f*.18,bevelThickness:f*.2,bevelSegments:1,curveSegments:10});
 const glass=new THREE.ShapeGeometry(wShape(w,h,r),10);g={frame,glass};_wg.set(key,g);return g;}
const frameM=()=>std('#aeb8c6',.35,.55),glassM=()=>{const m=std('#14234a',.12,.25,.1);m.emissive.set('#1a3a78');m.emissiveIntensity=.35;return m;};
export type WinStyle='square'|'round';
const WS:Record<WinStyle,[number,number,number]>={square:[.6,.78,.05],round:[.62,.82,.31]};
function addWindow(par:THREE.Object3D,style:WinStyle,fm:THREE.Material,gm:THREE.Material){const [w,h,r]=WS[style];const gg=winGeo(w,h,r,.07,.08);
 const g=new THREE.Group();const f=new THREE.Mesh(gg.frame,fm);f.castShadow=true;g.add(f);const gl=new THREE.Mesh(gg.glass,gm);gl.position.z=.07;gl.userData.noInk=true;g.add(gl);par.add(g);return g;}

// ------------------------------------------------------------- the jet
let _fuse:{front:THREE.BufferGeometry,rear:THREE.BufferGeometry,capF:THREE.BufferGeometry}|null=null;
const rAt=(x:number)=>{if(x>14)return JR*Math.sqrt(Math.max(0,1-((x-14)/8)**2));if(x>-8)return JR;return JR*(.2+.8*Math.pow((x+22)/14,1.25));};
function fuseGeo(){if(_fuse)return _fuse;
 const mk=(x0:number,x1:number)=>{const pts:THREE.Vector2[]=[];const n=Math.max(8,Math.round((x1-x0)*1.4));for(let i=0;i<=n;i++){const x=x0+(x1-x0)*i/n;pts.push(new THREE.Vector2(Math.max(.02,rAt(x)),x));}
  const g=new THREE.LatheGeometry(pts,40);g.rotateZ(-Math.PI/2);return g;};
 _fuse={front:mk(XS,22),rear:mk(-22,XS),capF:new THREE.CircleGeometry(JR,32)};return _fuse;}
function paintBody(body:string,stripe:string){return tex(cv(512,64,(c,w,h)=>{c.fillStyle=body;c.fillRect(0,0,w,h);c.fillStyle='#aab3c2';c.fillRect(w*.092,0,w*.315,h);c.fillStyle=stripe;
 for(const [a,b] of[[.018,.062],[.438,.482]])c.fillRect(w*a,0,w*(b-a),h);c.fillStyle='rgba(255,255,255,.55)';for(const [a,b] of[[.066,.07],[.43,.434]])c.fillRect(w*a,0,w*(b-a),h);}),[1,1]);}
let _wing:THREE.BufferGeometry[]|null=null;
function wingGeo(){if(_wing)return _wing;
 const mk=(s:number)=>{const sh=new THREE.Shape();sh.moveTo(4,0);sh.lineTo(-9,21*s);sh.lineTo(-12.5,21*s);sh.lineTo(-6,0);sh.lineTo(4,0);
  const g=new THREE.ExtrudeGeometry(sh,{depth:.34,bevelEnabled:true,bevelSize:.08,bevelThickness:.06,bevelSegments:1});g.rotateX(Math.PI/2);return g;};
 _wing=[mk(1),mk(-1)];return _wing;}
let _fin:THREE.BufferGeometry|null=null;
function finGeo(){if(_fin)return _fin;const sh=new THREE.Shape();sh.moveTo(-13.2,2);sh.lineTo(-19.4,8.6);sh.lineTo(-22.2,8.6);sh.lineTo(-22,1.5);sh.lineTo(-13.2,2);
 _fin=new THREE.ExtrudeGeometry(sh,{depth:.4,bevelEnabled:true,bevelSize:.06,bevelThickness:.05,bevelSegments:1});_fin.translate(0,0,-.2);return _fin;}

export type JetOpts={body?:string,stripe?:string,tail?:string,style?:WinStyle,gear?:boolean};
export function makeJet(o:JetOpts={}){
 const body=o.body??'#f5f0e4',stripe=o.stripe??'#1f6fd0',tailC=o.tail??'#e5432a',style=o.style??'square';
 const g=new THREE.Group(),front=new THREE.Group(),rear=new THREE.Group();g.add(rear,front);
 const F=fuseGeo();const bm=new THREE.MeshStandardMaterial({map:paintBody(body,stripe),roughness:.45,metalness:.25,side:THREE.DoubleSide});
 for(const [grp,geo] of[[front,F.front],[rear,F.rear]] as [THREE.Group,THREE.BufferGeometry][]){const m=new THREE.Mesh(geo,bm);m.castShadow=m.receiveShadow=true;grp.add(m);}
 const cap=std('#3a3f4c',.8);{const a=new THREE.Mesh(F.capF,new THREE.MeshStandardMaterial({color:'#4a4338',roughness:.9,side:THREE.DoubleSide}));a.position.x=XS;a.rotation.y=Math.PI/2;a.userData.noInk=true;front.add(a);
  const b=a.clone();b.position.x=XS-.02;rear.add(b);}
 // wings, root-mounted engines (two per side), tail
 const silver=std('#c9d0da',.4,.5),wingM=std('#d9dee6',.45,.4),dark=std('#12141c',.7),tailM=std(tailC,.4,.15);
 const wg=wingGeo();for(const k of[0,1]){const m=new THREE.Mesh(wg[k],wingM);m.position.set(0,-1.15,0);m.castShadow=m.receiveShadow=true;rear.add(m);}
 for(const s of[-1,1])for(const zz of[3.4,6.0]){const le=4-13*zz/21,tipx=le+1.7;
  const n=cyl(.74,.74,6,silver,tipx-3,-1.1,s*zz,rear,20);n.rotation.z=Math.PI/2;
  const d=new THREE.Mesh(new THREE.CircleGeometry(.6,20),dark);d.position.set(tipx+.01,-1.1,s*zz);d.rotation.y=Math.PI/2;d.userData.noInk=true;rear.add(d);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(.7,.09,8,24),std('#e8ecf2',.3,.6));ring.position.set(tipx,-1.1,s*zz);ring.rotation.y=Math.PI/2;rear.add(ring);
  cyl(.5,.3,.9,std('#5a3a30',.6,.4),tipx-6.4,-1.1,s*zz,rear,14).rotation.z=Math.PI/2;}
 const fin=new THREE.Mesh(finGeo(),tailM);fin.castShadow=true;rear.add(fin);
 for(const k of[0,1]){const m=new THREE.Mesh(wg[k],wingM);m.scale.set(.36,1.1,.34);m.position.set(-17.4,.5,0);m.castShadow=true;rear.add(m);}
 // cabin windows (squarish or rounded), a row per side; cockpit panes and the ADF roof windows
 const fm=frameM(),gm=glassM();const wins:THREE.Group[]=[];
 for(const s of[-1,1])for(let i=0;i<10;i++){const x=7-2.1*i,y=.85,z=Math.sqrt(JR*JR-y*y);const w=addWindow(rear,style,fm,gm);w.position.set(x,y,s*(z-.01));const a=Math.asin(y/JR);w.rotation.x=s>0?-a:a;if(s<0)w.rotation.y=Math.PI;wins.push(w);}
 for(const s of[-1,1]){const w=addWindow(front,'square',fm,gm);const y=.95,x=16,z=Math.sqrt(Math.max(.5,rAt(x)**2-y*y));w.position.set(x,y,s*(z-.01));w.rotation.set(s>0?-.38:.38,s>0?-.45:Math.PI+.45,0);w.scale.set(1.25,.8,1);
  const w2=addWindow(front,style==='round'?'round':'square',fm,gm);w2.position.set(9.4,JR-.03,s*.62);w2.rotation.x=-Math.PI/2;w2.scale.setScalar(.9);}   // roof ADF window pair
 const ws=bx(.12,1.15,2.4,dark,19.0,.55,0,front);ws.rotation.z=-.62;
 // landing gear (parked jets)
 const gear=new THREE.Group();g.add(gear);const wheelM=std('#22222a',.9),hub=std('#d8dde6',.3,.6);
 const wheel=(x:number,z:number,r=.9,wd=.5)=>{const t=cyl(r,r,wd,wheelM,x,-JGH+r,z,gear,24);t.rotation.x=Math.PI/2;const h=cyl(r*.5,r*.5,wd+.04,hub,x,-JGH+r,z,gear,14);h.rotation.x=Math.PI/2;};
 wheel(13,0);wheel(-1.5,4.7);wheel(-1.5,6.1);wheel(-1.5,-4.7);wheel(-1.5,-6.1);
 cyl(.18,.18,1.9,silver,13,-3.3,0,gear,10);for(const s of[-1,1]){cyl(.22,.22,3.1,silver,-1.5,-2.6,s*5.4,gear,10);bx(.3,.3,1.8,silver,-1.5,-4.0,s*5.4,gear);}
 gear.visible=o.gear??false;
 // split animation: dt seconds after the break (negative = intact)
 function setBreak(dt:number){const d=Math.max(0,dt);if(dt<0){front.position.set(0,0,0);front.rotation.set(0,0,0);rear.position.set(0,0,0);rear.rotation.set(0,0,0);g.userData.fall=0;return;}
  front.position.set(1.8*d,1.4*d-5.5*d*d,.4*d);front.rotation.set(1.6*d,.5*d,-.75*d*(1+d));
  rear.position.set(-.8*d,-2.6*d*d,0);rear.rotation.set(.7*d,0,-.18*d);g.userData.fall=4.2*d*d;}
 return {g,front,rear,gear,wins,setBreak,setGear(v:boolean){gear.visible=v;}};}

// ------------------------------------------------------------- window panel: a skin specimen with one big window, stress overlay, crack, morph
export function makeWindowPanel(o:{plate?:boolean,legH?:number,size?:number}={}){
 const S=o.size??5,g=new THREE.Group();const fm=frameM(),gm=glassM();
 if(o.plate!==false){const pc=cv(512,512,(c,w,h)=>{c.fillStyle='#f3eee0';c.fillRect(0,0,w,h);c.fillStyle='#aab3c2';c.fillRect(0,h*.82,w,h*.18);c.fillStyle='#1f6fd0';c.fillRect(0,h*.72,w,h*.07);
  c.strokeStyle='rgba(40,40,60,.35)';c.lineWidth=3;for(const y of[.1,.9])for(let i=0;i<24;i++){c.beginPath();c.arc(w*(i+.5)/24,h*y,3.2,0,7);c.stroke();}
  for(const x of[.05,.95])for(let i=0;i<24;i++){c.beginPath();c.arc(w*x,h*(i+.5)/24,3.2,0,7);c.stroke();}
  c.strokeStyle='rgba(40,40,60,.22)';c.lineWidth=2;for(const y of[.5]){c.beginPath();c.moveTo(0,h*y);c.lineTo(w,h*y);c.stroke();}
  // rivet rings around the window
  c.fillStyle='rgba(60,60,80,.5)';for(let i=0;i<36;i++){const a=i/36*Math.PI*2;c.beginPath();c.arc(w/2+Math.cos(a)*w*.27,h/2+Math.sin(a)*h*.31,3.4,0,7);c.fill();}});
  const pm=new THREE.MeshStandardMaterial({map:tex(pc),roughness:.5,metalness:.15});const p=bx(S,S,.14,pm,0,0,-.04,g);p.castShadow=true;
  const legH=o.legH??0;if(legH>0)for(const s of[-1,1])bx(.36,legH+S/2,.36,std('#2a1a12',.6),s*(S/2-.4),-(legH+S/2)/2-S/4+S/4,-.3,g);}
 const win=new THREE.Group();win.position.z=.02;g.add(win);
 const frame=new THREE.Mesh(winGeo(1.5,1.9,.07,.12,.12).frame,fm),glass=new THREE.Mesh(winGeo(1.5,1.9,.07,.12,.12).glass,gm);glass.position.z=.11;glass.userData.noInk=true;frame.castShadow=true;win.add(frame,glass);
 // a faint sky reflection on the glass
 const refl=new THREE.Mesh(new THREE.PlaneGeometry(.5,1.5),new THREE.MeshBasicMaterial({color:new THREE.Color('#8ab8ff').multiplyScalar(.6),transparent:true,opacity:.28,toneMapped:false,depthWrite:false}));refl.position.set(-.3,.1,.125);refl.rotation.z=.4;refl.layers.set(NOINK);win.add(refl);
 let curK=-1,W=1.5,H=1.9,Rr=.07;
 function setShape(k:number){const q=Math.round(clamp(k)*30);if(q===curK)return;curK=q;const kk=smooth(q/30);W=lerp(1.5,1.56,kk);H=lerp(1.9,2.1,kk);Rr=lerp(.07,Math.min(W,H)/2*.998,kk);
  const gg=winGeo(W,H,Rr,.12,.12);frame.geometry=gg.frame;glass.geometry=gg.glass;refl.visible=true;}
 // stress overlay (canvas texture on a plane just above the skin)
 const px=512,ov=document.createElement('canvas');ov.width=ov.height=px;const oc=ov.getContext('2d')!;const ot=new THREE.CanvasTexture(ov);ot.colorSpace=THREE.SRGBColorSpace;
 const om=new THREE.MeshBasicMaterial({map:ot,transparent:true,toneMapped:false,depthWrite:false});om.color.setScalar(1.7);
 const plane=new THREE.Mesh(new THREE.PlaneGeometry(S,S),om);plane.position.z=.22;plane.layers.set(NOINK);g.add(plane);plane.visible=false;
 let sig='';const U=px/S;
 const mix=(a:number[],b:number[],t:number)=>a.map((v,i)=>Math.round(v+(b[i]-v)*t));
 function setStress(a:{conc:number,hue:number,spread:number,amp:number,crack:number,lines?:number}){
  if(a.amp<.01&&a.crack<.01){plane.visible=false;return;}plane.visible=true;
  const key=[a.conc,a.hue,a.spread,a.amp,a.crack,a.lines??1,curK].map(x=>(+x).toFixed(2)).join('|');if(key===sig)return;sig=key;
  oc.clearRect(0,0,px,px);oc.save();oc.translate(px/2,px/2);const hw=W/2*U,hh=H/2*U;
  const hot=mix([255,70,30],[60,235,130],a.hue),core=mix([255,235,170],[200,255,210],a.hue);
  oc.globalCompositeOperation='lighter';
  // edge band: even glow all around the opening
  const path=()=>{const r=Rr*U;oc.beginPath();oc.moveTo(-hw+r,-hh);oc.lineTo(hw-r,-hh);oc.arcTo(hw,-hh,hw,-hh+r,r);oc.lineTo(hw,hh-r);oc.arcTo(hw,hh,hw-r,hh,r);oc.lineTo(-hw+r,hh);oc.arcTo(-hw,hh,-hw,hh-r,r);oc.lineTo(-hw,-hh+r);oc.arcTo(-hw,-hh,-hw+r,-hh,r);oc.closePath();};
  for(let j=0;j<4;j++){path();oc.lineWidth=U*(.1+.22*a.spread*(j+1)/2);oc.strokeStyle=`rgba(${hot},${a.amp*(.1+.22*(1-a.conc))/(j+1)})`;oc.stroke();}
  // corner hot spots
  for(const [sx,sy] of[[-1,-1],[1,-1],[1,1],[-1,1]]){const cx=sx*hw,cy=sy*hh,Rg=U*(.4+.7*a.spread)*(1.0-.4*(1-a.conc));
   const gr=oc.createRadialGradient(cx,cy,0,cx,cy,Rg);gr.addColorStop(0,`rgba(${core},${a.amp*(.12+.7*a.conc)})`);gr.addColorStop(.28,`rgba(${hot},${a.amp*(.08+.5*a.conc)})`);gr.addColorStop(1,`rgba(${hot},0)`);oc.fillStyle=gr;oc.beginPath();oc.arc(cx,cy,Rg,0,Math.PI*2);oc.fill();
   if(a.conc>.12&&(a.lines??1)>0){const q0=sx>0?(sy>0?0:-Math.PI/2):(sy>0?Math.PI/2:Math.PI);for(let j=0;j<6;j++){const rr=U*(.14+.15*j)*(.6+.8*a.spread);oc.lineWidth=U*.03;oc.strokeStyle=`rgba(${j<2?core:hot},${a.amp*a.conc*(1-j*.13)*(a.lines??1)})`;oc.beginPath();oc.arc(cx,cy,rr,q0,q0+Math.PI/2);oc.stroke();}}}
  oc.globalCompositeOperation='destination-out';oc.globalAlpha=.78;path();oc.fill();oc.globalAlpha=1;
  // the crack: grows from the upper-left corner outward
  if(a.crack>.005){oc.globalCompositeOperation='source-over';const L=U*1.9*a.crack,x0=-hw,y0=-hh;const R=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
   const pts:[number,number][]=[[x0,y0]];const n=Math.max(2,Math.round(L/22));let ang=-2.35,px_=x0,py_=y0;for(let i=0;i<n;i++){ang+=(R(i+3)-.5)*.9;px_+=Math.cos(ang)*L/n;py_+=Math.sin(ang)*L/n;pts.push([px_,py_]);}
   const stroke=(w:number,col:string)=>{oc.lineWidth=w;oc.strokeStyle=col;oc.lineJoin='round';oc.lineCap='round';oc.beginPath();pts.forEach((p,i)=>i?oc.lineTo(p[0],p[1]):oc.moveTo(p[0],p[1]));oc.stroke();};
   stroke(U*.12,'rgba(255,120,60,.35)');stroke(U*.06,'#0a0610');stroke(U*.022,'#ffb070');
   if(a.crack>.3){const bi=Math.floor(n*.5),b0=pts[bi];oc.lineWidth=U*.035;oc.strokeStyle='#0a0610';oc.beginPath();oc.moveTo(b0[0],b0[1]);oc.lineTo(b0[0]+L*.22*Math.cos(ang+.9),b0[1]+L*.22*Math.sin(ang+.9));oc.stroke();}}
  oc.restore();ot.needsUpdate=true;}
 setShape(0);
 return {g,win,frame,glass,plane,setShape,setStress,get W(){return W;},get H(){return H;},S};}

// ------------------------------------------------------------- tank fuselage section: shell, flap that bursts open, cap, windows, a hero window
export function makeSection(){
 const g=new THREE.Group(),swell=new THREE.Group();g.add(swell);const L=9,R=JR;
 const sm=new THREE.MeshStandardMaterial({color:'#efe9da',roughness:.5,metalness:.2,side:THREE.DoubleSide}),inner=std('#4a4338',.9);
 const th0=.2,th1=1.25,fx0=-2.6,fx1=2.6;     // the flap: theta .2..1.25 rad, x -2.6..2.6
 const shellM=new THREE.Mesh(new THREE.CylinderGeometry(R,R,L,56,1,true,th1,Math.PI*2-(th1-th0)),sm);shellM.rotation.z=Math.PI/2;shellM.castShadow=true;shellM.receiveShadow=true;swell.add(shellM);
 // patches of shell above/below the flap along x so the flap is the only gap
 for(const [x0,x1] of[[-L/2,fx0],[fx1,L/2]]){const m=new THREE.Mesh(new THREE.CylinderGeometry(R,R,x1-x0,24,1,true,th0,th1-th0),sm);m.rotation.z=Math.PI/2;m.position.x=(x0+x1)/2;m.castShadow=true;swell.add(m);}
 const hy=R*Math.sin(th1),hz=R*Math.cos(th1);const hinge=new THREE.Group();hinge.position.set(0,hy,hz);swell.add(hinge);
 const flap=new THREE.Mesh(new THREE.CylinderGeometry(R*1.004,R*1.004,fx1-fx0,24,1,true,th0,th1-th0),sm);flap.rotation.z=Math.PI/2;flap.position.set(0,-hy,-hz);flap.castShadow=true;hinge.add(flap);
 // hero window on the flap (a window-only panel; the window sits at theta .72)
 const PN=makeWindowPanel({plate:false,size:5});const tw=.72;PN.g.position.set(0,R*Math.sin(tw)-hy+.02,R*Math.cos(tw)-hz+.02);PN.g.rotation.x=-tw;PN.g.scale.setScalar(.62);hinge.add(PN.g);
 // cabin window row on the equator (+z side) and ribs
 const fm=frameM(),gm=glassM();for(let i=0;i<5;i++){const w=addWindow(swell,'square',fm,gm);const x=-3.9+i*1.95;w.position.set(x,-.1,R-.01);w.rotation.x=0;}
 for(const x of[-L/2+.05,L/2-.05]){const rib=new THREE.Mesh(new THREE.TorusGeometry(R+.03,.1,8,40),std('#7a8496',.5,.5));rib.rotation.y=Math.PI/2;rib.position.x=x;swell.add(rib);}
 const stripe=new THREE.Mesh(new THREE.CylinderGeometry(R*1.006,R*1.006,L-.4,56,1,true,-.62,.34),new THREE.MeshStandardMaterial({color:'#1f6fd0',roughness:.5,side:THREE.DoubleSide}));stripe.rotation.z=Math.PI/2;swell.add(stripe);
 for(const x of[-L/2,L/2]){const c=new THREE.Mesh(new THREE.CircleGeometry(R,40),inner);c.rotation.y=x<0?Math.PI/2:-Math.PI/2;c.position.x=x;c.userData.noInk=true;swell.add(c);}
 // port for the hose on the +x end cap
 cyl(.35,.35,.7,std('#9aa4b4',.4,.6),L/2+.3,.3,0,swell,16).rotation.z=Math.PI/2;
 return {g,swell,flap:hinge,PN,hinge,L,R,setOpen(a:number){hinge.rotation.x=-a;},setSwell(s:number){swell.scale.set(1,1+s,1+s);}};}

// ------------------------------------------------------------- water tank
export function makeTank(TX=14,TY=8.6,TZ=8.4){
 const g=new THREE.Group();const steel=std('#4a5568',.5,.5),conc=std('#8a909c',.8);
 bx(TX+1.6,.8,TZ+1.6,conc,0,-.4,0,g);
 for(const sx of[-1,1])for(const sz of[-1,1])bx(.42,TY+.4,.42,steel,sx*TX/2,TY/2,sz*TZ/2,g);
 for(const y of[.2,TY]){for(const sz of[-1,1])bx(TX+.4,.36,.36,steel,0,y,sz*TZ/2,g);for(const sx of[-1,1])bx(.36,.36,TZ+.4,steel,sx*TX/2,y,0,g);}
 const gl=new THREE.MeshStandardMaterial({color:'#bfe6ff',transparent:true,opacity:.14,roughness:.05,depthWrite:false,side:THREE.DoubleSide});
 const panes:THREE.Mesh[]=[];for(const [w,h,x,z,ry] of[[TX,TY,0,TZ/2,0],[TX,TY,0,-TZ/2,0],[TZ,TY,TX/2,0,Math.PI/2],[TZ,TY,-TX/2,0,Math.PI/2]] as number[][]){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),gl);m.position.set(x,TY/2,z);m.rotation.y=ry;m.layers.set(NOINK);g.add(m);panes.push(m);}
 const wm=new THREE.MeshBasicMaterial({color:new THREE.Color('#2aa8d8').multiplyScalar(1.0),transparent:true,opacity:.42,depthWrite:false,toneMapped:false});
 const water=new THREE.Mesh(new THREE.BoxGeometry(TX-.3,1,TZ-.3),wm);water.layers.set(NOINK);water.renderOrder=5;g.add(water);
 const top=new THREE.Mesh(new THREE.PlaneGeometry(TX-.3,TZ-.3),new THREE.MeshBasicMaterial({color:new THREE.Color('#9fe8ff').multiplyScalar(1.2),transparent:true,opacity:.55,depthWrite:false,toneMapped:false}));top.rotation.x=-Math.PI/2;top.layers.set(NOINK);top.renderOrder=6;g.add(top);
 return {g,water,top,TX,TY,TZ,setLevel(h:number){const hh=Math.max(.02,h);water.scale.y=hh;water.position.y=hh/2;top.position.y=hh;water.visible=top.visible=h>.05;}};}

// ------------------------------------------------------------- pump cart with gauge and a flywheel
export function makePump(){
 const g=new THREE.Group();const blue=std('#2f6fd6',.45,.3),dk=std('#2a2e38',.6,.3),chrome=std('#d3dae4',.2,.8),red=std('#e5432a',.45,.2);
 bx(5,.5,3,dk,0,.7,0,g);for(const s of[-1,1])for(const t of[-1,1]){const w=cyl(.5,.5,.4,std('#22222a',.9),s*1.8,.5,t*1.5,g,18);w.rotation.x=Math.PI/2;}
 bx(3.4,2.0,2.4,blue,-.5,1.95,0,g);bx(3.0,.2,2.0,red,-.5,3.0,0,g);
 const cylG=cyl(.55,.55,2.2,chrome,1.9,2.2,0,g,18);cylG.rotation.z=Math.PI/2;
 const rod=cyl(.2,.2,1.6,chrome,3.2,2.2,0,g,10);rod.rotation.z=Math.PI/2;const ram=new THREE.Group();ram.position.set(3.2,2.2,0);g.add(ram);bx(.5,1.1,1.1,red,.6,0,0,ram);cyl(.15,.15,1.6,chrome,-.2,0,0,ram,10).rotation.z=Math.PI/2;
 const fw=new THREE.Group();fw.position.set(-1.5,2.9,1.4);g.add(fw);const tor=new THREE.Mesh(new THREE.TorusGeometry(.8,.14,10,28),dk);fw.add(tor);for(let k=0;k<3;k++){const b=bx(.12,1.7,.1,dk,0,0,0,fw);b.rotation.z=k*Math.PI/3;}bx(.4,.4,.3,red,.6,0,.1,fw);
 // gauge
 const gc=cv(256,256,(x,w,h)=>{x.fillStyle='#10131c';x.beginPath();x.arc(w/2,h/2,h*.48,0,7);x.fill();x.strokeStyle='#e8ecf4';x.lineWidth=10;x.beginPath();x.arc(w/2,h/2,h*.4,Math.PI*.75,Math.PI*2.25);x.stroke();x.lineWidth=6;for(let a=0;a<=8;a++){const t=Math.PI*.75+Math.PI*1.5*a/8;x.beginPath();x.moveTo(w/2+Math.cos(t)*h*.32,h/2+Math.sin(t)*h*.32);x.lineTo(w/2+Math.cos(t)*h*.4,h/2+Math.sin(t)*h*.4);x.stroke();}fitText(x,'PSI',w/2,h*.74,w*.4,h*.14,'#ffd23f','#050a18',900,.06);});
 const gauge=new THREE.Group();gauge.position.set(.45,1.55,1.28);gauge.scale.setScalar(.85);g.add(gauge);const gm=new THREE.Mesh(new THREE.CircleGeometry(.95,32),new THREE.MeshBasicMaterial({map:tex(gc),toneMapped:false}));gm.userData.noInk=true;gauge.add(gm);
 const rim=new THREE.Mesh(new THREE.TorusGeometry(.97,.09,8,32),chrome);gauge.add(rim);const nd=new THREE.Group();nd.position.z=.02;gauge.add(nd);bx(.07,.72,.04,std('#ff3a1a',.4,0,.6),0,.34,.02,nd);
 const port=V(3.9,3.5,0);cyl(.28,.28,.8,chrome,2.4,3.35,0,g,12).rotation.x=0;
 return {g,ram,fw,nd,port:port.clone(),set(ph:number,amp:number){ram.position.x=3.2-.9*(.5-.5*Math.cos(ph))*amp;fw.rotation.z=-ph;nd.rotation.z=-(.2+2.5*(.5-.5*Math.cos(ph))*amp+.3*amp);}};}

// ------------------------------------------------------------- paperclip: a thick wire that bends at the hinge (a back-and-forth fatigue demo)
export function makePaperclip(L=1.25,r=.065){
 const g=new THREE.Group();const m=std('#cfd6e2',.25,.8),hotM=new THREE.MeshBasicMaterial({color:new THREE.Color('#ff3a1a').multiplyScalar(2.4),toneMapped:false,transparent:true,opacity:0});
 const arm=(s:number)=>{const a=new THREE.Group();const c=cyl(r,r,L,m,s*L/2,0,0,a,12);c.rotation.z=Math.PI/2;const tip=sph(r*1.15,m,s*L,0,0,[1,1,1],a);void tip;g.add(a);return a;};
 const A1=arm(-1),A2=arm(1);const joint=sph(r*1.2,m,0,0,0,[1,1,1],g);const glow=new THREE.Mesh(new THREE.SphereGeometry(r*2.6,16,12),hotM);glow.layers.set(NOINK);g.add(glow);
 // pose(th): arms rise/fall by th/2 about the hinge; hot (0..1) glows red at the bend; snapped: arms separate
 function pose(th:number,hot:number,snap:number,t:number){A1.rotation.z=-th/2;A2.rotation.z=th/2;(glow.material as THREE.MeshBasicMaterial).opacity=Math.min(1,hot*(.35+.2*Math.sin(t*20)));glow.scale.setScalar(.8+hot*.6);
  joint.visible=snap<.01;glow.visible=hot>.02&&snap<.5;
  if(snap>0){A1.position.set(-.5*snap-.2*snap*snap,.9*snap-3.2*snap*snap,.2*snap);A1.rotation.z=-th/2-1.4*snap;A2.position.set(.5*snap+.2*snap*snap,.7*snap-3.8*snap*snap,-.2*snap);A2.rotation.z=th/2+1.6*snap;}else{A1.position.set(0,0,0);A2.position.set(0,0,0);}}
 const end=(i:number)=>{const a=i?A2:A1;return a.localToWorld(V((i?1:-1)*L,0,0));};
 return {g,pose,end,L,A1,A2};}

// ------------------------------------------------------------- misc small props
/** wheel chock (wedge) */
export function chock(){const g=new THREE.Group();const m=std('#ffd23f',.5);const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(1.4,0);s.lineTo(0,.9);s.lineTo(0,0);const gm=new THREE.ExtrudeGeometry(s,{depth:.8,bevelEnabled:false});gm.translate(-.7,0,-.4);const me=new THREE.Mesh(gm,m);me.castShadow=true;g.add(me);bx(.2,.4,.82,std('#20142a',.6),-.7,.2,0,g);return g;}
export function hangar(w=60,d=34,h=16){const g=new THREE.Group();const m=new THREE.MeshStandardMaterial({color:'#c9d2de',roughness:.6,metalness:.3,side:THREE.DoubleSide});
 const arc=new THREE.Mesh(new THREE.CylinderGeometry(h,h,d,32,1,true,Math.PI/2,Math.PI),m);arc.rotation.x=Math.PI/2;arc.scale.set(w/(2*h),1,1);arc.position.y=0;arc.castShadow=arc.receiveShadow=true;g.add(arc);
 const back=new THREE.Mesh(new THREE.CircleGeometry(h,32,0,Math.PI),std('#a8b2c0',.7));back.scale.set(w/(2*h),1,1);back.position.z=-d/2;g.add(back);
 for(let i=0;i<7;i++){const rib=new THREE.Mesh(new THREE.TorusGeometry(h,.18,6,28,Math.PI),std('#6a7486',.5,.5));rib.scale.set(w/(2*h),1,1);rib.position.z=-d/2+i*d/6;g.add(rib);}
 return g;}
/** billboard glyph (a big ? pop) */
export function glyph(txt:string,fg='#ffd23f',bg='#20142a'){
 const c=cv(256,256,(x,w,h)=>{x.fillStyle=bg;x.beginPath();x.arc(w/2,h/2,h*.46,0,Math.PI*2);x.fill();x.lineWidth=h*.04;x.strokeStyle='#ffffff';x.stroke();fitText(x,txt,w/2,h*.54,w*.6,h*.7,fg,'#08040f',900,.06);});
 const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.MeshBasicMaterial({map:tex(c),transparent:true,toneMapped:false}));m.userData.noInk=true;m.layers.set(NOINK);m.material.color.setScalar(1.15);return m;}
export {board,link,V};
