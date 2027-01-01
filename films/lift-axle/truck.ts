import * as THREE from 'three';
import {std,bx,cyl,sph,cv,tex,V,clamp,smooth,fitText,board,link,NOINK} from '../../engine/tprops';
import {libraryMaterial} from '../../templates/library/library';
// Procedural props for "Why Trucks Raise Their Wheels Off the Road" (lift axle). Everything is built once; film.ts sets per-frame state.
// Truck local frame: heading +x, ground y=0, origin = fifth wheel (x=0, z=0). Trailer runs to -x.
export const WR=1.1;                       // wheel radius
export const DECKB=3.65,DECKT=4.15;        // trailer deck underside / top
export const LIFTH=1.3;                    // how far the lift axle rises
export const AXX=[-8.5,-11.5,-14.5];      // trailer axle x (local); AXX[0] is the lift axle
export const ZW=1.95;                      // wheel centre z
export const CRATE_X=[-5,-9,-13];        // crate centres on the deck (local x)
export const CRATE_H=2.8;

/** one tyre + rim, spins about its local z axis (spin group) */
export function wheel(){
 const g=new THREE.Group(),spin=new THREE.Group();g.add(spin);
 const tyre=std('#24242c',.9),dark=std('#101016',.95),rim=std('#e9edf3',.3,.5),red=std('#ff4a2a',.5,0,.35);
 const t=cyl(WR,WR,.95,tyre,0,0,0,spin,36);t.rotation.x=Math.PI/2;
 for(let i=0;i<16;i++){const a=i/16*Math.PI*2;for(const s of[-1,1]){const b=bx(.34,.14,.36,dark,Math.cos(a)*(WR+.02),Math.sin(a)*(WR+.02),s*.27,spin);b.rotation.z=a-Math.PI/2;}}
 const r=cyl(.66,.66,1.0,rim,0,0,0,spin,28);r.rotation.x=Math.PI/2;
 const c=cyl(.26,.26,1.08,red,0,0,0,spin,16);c.rotation.x=Math.PI/2;
 for(const s of[-1,1]){for(let k=0;k<2;k++){const b=bx(.2,1.1,.06,red,0,0,s*.53,spin);b.rotation.z=k*Math.PI/2+.4;}}
 return {g,spin};}

/** ribbed air bag, unit height ~1.1 centred at the origin; scale it with set(h,r) */
export function bag(color:string){
 const g=new THREE.Group(),m=std(color,.35,0,.25);
 for(let i=0;i<3;i++)sph(.5,m,0,(i-1)*.34,0,[1,.44,1],g);
 const pl=std('#2a2e38',.6,.4);cyl(.34,.34,.08,pl,0,.56,0,g,16);cyl(.34,.34,.08,pl,0,-.56,0,g,16);
 return {g,m,set(h:number,r:number){g.scale.set(r,Math.max(.05,h)/1.12,r);}};}

export type TruckState={spin:number,lift:number,inf?:number,squat:number,bend:number[],glow:number,xray:number,stress?:number};
export function makeTruck(cab='#e5432a',cab2='#ffd23f'){
 const g=new THREE.Group();
 const redM=std(cab,.4,.15),trim=std(cab2,.45,.1),chrome=std('#d3dae4',.2,.8),glass=std('#8fd0f0',.15,.1,.3),dark=std('#2a2e38',.7,.2),steel=std('#5d6a7c',.5,.4),blue=std('#2f6fd6',.45,.2);
 // ---------- tractor
 for(const s of[-1,1])bx(10.2,.5,.5,dark,2.5,2.35,s*.95,g);
 bx(.5,.4,2.6,dark,7.0,2.2,0,g);bx(.5,.4,2.6,dark,-2.2,2.25,0,g);
 for(const s of[-1,1]){const t=cyl(.55,.55,2.6,chrome,1.0,2.3,s*1.75,g,20);t.rotation.z=Math.PI/2;}
 bx(4.7,4.1,3.7,redM,4.65,4.85,0,g);bx(4.72,.45,3.72,trim,4.65,3.7,0,g);bx(4.8,.6,3.6,dark,4.65,2.62,0,g);
 bx(2.5,1.25,3.5,redM,3.2,7.5,0,g);const fair=bx(1.5,1.1,3.5,redM,4.6,7.45,0,g);fair.rotation.z=-.35;
 bx(.1,1.9,3.3,glass,7.03,5.75,0,g);for(const s of[-1,1])bx(2.4,1.6,.1,glass,5.0,5.8,s*1.86,g);
 bx(.14,1.5,2.8,chrome,7.07,3.55,0,g);for(let i=0;i<4;i++)bx(.18,.08,2.6,dark,7.1,3.0+i*.34,0,g);
 bx(.9,.55,3.9,chrome,7.4,2.55,0,g);
 for(const s of[-1,1]){const l=sph(.3,std('#fff3b0',.2,0,1.5),7.05,3.5,s*1.45,[.5,1,1],g);void l;cyl(.18,.18,4.9,chrome,2.0,5.2,s*1.55,g,12);bx(.14,1.0,.5,dark,6.5,5.3,s*2.15,g);bx(.5,.1,.1,dark,6.5,5.1,s*1.95,g);}
 for(const sx of[5.4])for(const s of[-1,1])bx(2.0,.25,1.2,redM,sx,2.5,s*ZW,g);
 for(const s of[-1,1])bx(4.4,.25,1.2,redM,-.3,2.5,s*ZW,g);
 cyl(1.45,1.45,.55,dark,0,3.0,0,g,28);
 // ---------- tractor wheels
 const tw:{g:THREE.Group,spin:THREE.Group,s:number}[]=[];
 for(const x of[5.4,.9,-1.4])for(const s of[-1,1]){const w=wheel();w.g.position.set(x,WR,s*ZW);g.add(w.g);tw.push({...w,s});}
 // ---------- trailer (the body moves down with the load; the axles stay on the road)
 const body=new THREE.Group();g.add(body);
 const wood=new THREE.MeshStandardMaterial({map:tex(cv(256,128,(c,w,h)=>{c.fillStyle='#b98450';c.fillRect(0,0,w,h);for(let i=0;i<8;i++){c.fillStyle=i%2?'#a8743f':'#c8925a';c.fillRect(0,i*16,w,15);}for(let i=0;i<60;i++){c.fillStyle='rgba(60,36,16,.25)';c.fillRect((i*53)%w,(i*29)%h,14,2);}}),[10,1]),roughness:.85});
 bx(16.0,.5,2.8,wood,-7.1,DECKB+.25,0,body);
 for(const s of[-1,1]){bx(16.0,.22,.14,trim,-7.1,DECKT+.1,s*1.4,body);bx(16.0,.34,.1,blue,-7.1,DECKB+.28,s*1.43,body);bx(15.0,.5,.34,steel,-7.1,DECKB-.25,s*.8,body);}
 for(let i=0;i<6;i++)bx(.3,.28,2.7,dark,.2-i*3.0,DECKB-.14,0,body);
 bx(2.6,.3,2.8,steel,.2,DECKB-.1,0,body);bx(.3,.5,2.8,chrome,-15.5,DECKB-.5,0,body);
 for(const s of[-1,1])sph(.22,std('#ff2a1a',.3,0,1.2),-15.55,DECKB-.5,s*1.1,[.5,1,1],body);
 const cargo=new THREE.Group();cargo.position.y=DECKT;body.add(cargo);
 // ---------- axles
 const halves:{l:THREE.Group,r:THREE.Group,ax:THREE.Group}[]=[];const tl:{g:THREE.Group,spin:THREE.Group,s:number,i:number}[]=[];
 const rideBags:ReturnType<typeof bag>[][]=[],arms:ReturnType<typeof link>[][]=[],hangers:THREE.Mesh[][]=[];
 for(let i=0;i<3;i++){
  const ax=new THREE.Group();ax.position.set(AXX[i],WR,0);g.add(ax);
  const mk=(s:number)=>{const h=new THREE.Group();ax.add(h);const b=cyl(.25,.25,1.95,steel,0,0,-s*.975,h,14);b.rotation.x=Math.PI/2;b.position.set(0,0,s*.975);
   const w=wheel();w.g.position.set(0,0,s*ZW);h.add(w.g);tl.push({...w,s,i});return h;};
  const hr=mk(1),hl=mk(-1);halves.push({l:hl,r:hr,ax});
  sph(.42,dark,0,0,0,[1.1,1,1.3],ax);
  rideBags.push([bag('#2f9bff'),bag('#2f9bff')]);rideBags[i].forEach((b,k)=>{g.add(b.g);b.g.position.set(AXX[i]+.2,2,(k?1:-1)*.8);});
  arms.push([link(.15,dark,g),link(.15,dark,g)]);hangers.push([bx(.35,.8,.35,dark,AXX[i]+1.8,DECKB-.9,-.8,g),bx(.35,.8,.35,dark,AXX[i]+1.8,DECKB-.9,.8,g)]);
 }
 // lift mechanism on axle 0: pivot + lever + orange lift bags that inflate
 const liftBags=[bag('#ff7a1a'),bag('#ff7a1a')],lever=[link(.15,steel,g),link(.15,steel,g)];liftBags.forEach((b,k)=>{g.add(b.g);b.g.position.set(AXX[0]+3.4,2,(k?1:-1)*.8);});
 // ---------- cutaway glass + stress glow
 const xr=new THREE.Mesh(new THREE.BoxGeometry(10.4,3.6,4.9),new THREE.MeshBasicMaterial({color:new THREE.Color('#4adfff').multiplyScalar(1.4),transparent:true,opacity:0,toneMapped:false,depthWrite:false}));xr.position.set((AXX[0]+AXX[2])/2+1,2.4,0);xr.layers.set(NOINK);xr.visible=false;g.add(xr);
 const stressM=new THREE.MeshBasicMaterial({color:new THREE.Color('#ff3a1a').multiplyScalar(2.2),transparent:true,opacity:0,toneMapped:false,depthWrite:false});
 const stress=[0,1,2].map(i=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.9,16,12),stressM.clone());m.scale.set(1,.5,2.6);m.layers.set(NOINK);m.visible=false;g.add(m);return m;});
 const P=(x:number,y:number,z:number)=>V(x,y,z);
 function update(s:TruckState){
  for(const w of tw)w.spin.rotation.z=-s.spin/1;
  for(const w of tl)w.spin.rotation.z=-s.spin;
  body.position.y=-s.squat;
  const top=DECKB-.55-s.squat;
  for(let i=0;i<3;i++){
   const ay=WR+(i===0?s.lift*LIFTH:0);halves[i].ax.position.y=ay;
   const b=s.bend[i]||0;halves[i].l.rotation.x=b;halves[i].r.rotation.x=-b;       // ends rise when the axle bows
   for(let k=0;k<2;k++){const z=(k?1:-1)*.8;const rb=rideBags[i][k];const bot=ay+.3+Math.abs(b)*0,hh=top-bot;rb.g.position.set(AXX[i]+.3,(top+bot)/2,z);rb.set(Math.max(.28,hh),.9+(hh<.7?.25:0)+(s.glow>0?.08*s.glow:0));
    (rb.m as THREE.MeshStandardMaterial).emissiveIntensity=.25+.9*s.glow;
    hangers[i][k].position.set(AXX[i]+1.8,top-.4,z);
    if(i===0){const inf=s.inf??s.lift;const Pv=P(AXX[0]+2.1,top-.2,z),A=P(AXX[0],ay,z),qy=top-(.5+.9*inf);const Q=P(AXX[0]+3.4,qy,z);arms[0][k].set(A,Pv);lever[k].set(Pv,Q);
     const lb=liftBags[k];const hh2=top-qy;lb.g.position.set(AXX[0]+3.4,(top+qy)/2,z);lb.set(hh2,.55+.55*inf);(lb.m as THREE.MeshStandardMaterial).emissiveIntensity=.3+1.4*s.glow;}
    else{arms[i][k].set(P(AXX[i],ay,z),P(AXX[i]+1.8,top-.4,z));}}
  }
  for(const w of tl)w.g.visible=!(s.xray>.5&&w.s>0);
  xr.visible=s.xray>.02;(xr.material as THREE.MeshBasicMaterial).opacity=.15*s.xray;
  stress.forEach((m,i)=>{const a=(s.stress||0)*(i===1?1:i===2?.55:.0);m.visible=a>.02;m.position.set(AXX[i],halves[i].ax.position.y,0);(m.material as THREE.MeshBasicMaterial).opacity=.3*a*(.75+.25*Math.sin(s.spin*5+i));});
 }
 const parts={wood,trim};void parts;
 return {g,body,cargo,update,tw,tl,halves};}

// ---------- cargo crate with a weight stencil
export function makeCrate(txt='10 T'){
 const g=new THREE.Group();
 const wood=new THREE.MeshStandardMaterial({map:tex(cv(256,256,(c,w,h)=>{c.fillStyle='#d6a15c';c.fillRect(0,0,w,h);for(let i=0;i<8;i++){c.fillStyle=i%2?'#c28f4a':'#e0b070';c.fillRect(0,i*32,w,30);}for(let i=0;i<50;i++){c.fillStyle='rgba(70,40,16,.22)';c.fillRect((i*71)%w,(i*37)%h,22,2);}c.strokeStyle='#8a5a2a';c.lineWidth=14;c.strokeRect(7,7,w-14,h-14);c.beginPath();c.moveTo(7,7);c.lineTo(w-7,h-7);c.moveTo(w-7,7);c.lineTo(7,h-7);c.stroke();})),roughness:.8});
 bx(3.3,CRATE_H,2.7,wood,0,CRATE_H/2,0,g);
 const dk=std('#2a2e38',.6,.3);for(const y of[.35,CRATE_H-.35])bx(3.36,.22,2.76,dk,0,y,0,g);
 const lab=cv(256,128,(c,w,h)=>{c.fillStyle='#fff3c8';c.fillRect(0,0,w,h);c.strokeStyle='#c8261a';c.lineWidth=h*.08;c.strokeRect(h*.06,h*.06,w-h*.12,h-h*.12);fitText(c,txt,w/2,h/2,w*.78,h*.62,'#c8261a','#fff3c8',900,.04);});
 for(const s of[-1,1]){const p=new THREE.Mesh(new THREE.PlaneGeometry(2.1,1.05),new THREE.MeshBasicMaterial({map:tex(lab),toneMapped:false}));p.position.set(0,CRATE_H*.52,s*1.36);if(s<0)p.rotation.y=Math.PI;p.userData.noInk=true;g.add(p);}
 return g;}

// ---------- overhead gantry crane: two portal frames, a long beam, three hoists
export function makeGantry(x0:number,x1:number,yb=18.5){
 const g=new THREE.Group();const yel=std('#ffc61a',.45,.2),dk=std('#3a3f4c',.6,.3);
 for(const x of[x0,x1]){for(const z of[-8,8])bx(.9,yb,.9,yel,x,yb/2,z,g);bx(1.0,1.0,17.4,yel,x,yb+.4,0,g);}
 bx(x1-x0+2,1.0,1.1,yel,(x0+x1)/2,yb+1.3,0,g);
 const hoists=[0,1,2].map(()=>{const t=bx(1.6,.7,1.8,dk,0,yb+.5,0,g);const hook=bx(.9,.7,.9,std('#d83a1a',.4),0,0,0,g);const cab=link(.12,dk,g),s1=link(.07,dk,g),s2=link(.07,dk,g);return {t,hook,cab,s1,s2};});
 return {g,hoists,yb};}

// ---------- the cab dashboard set (driver sits behind it; the camera looks over his shoulder)
export function makeDash(){
 const g=new THREE.Group();const dark=std('#2b303c',.55,.3),panel=std('#3b414f',.5,.3),cabC=std('#e5432a',.4,.15),chrome=std('#d3dae4',.2,.8),seatM=std('#6a3a2a',.8);
 bx(10,1.0,8,std('#4a4f5c',.7),0,-.5,-.6,g);
 for(const s of[-1,1]){bx(.6,8.6,.6,cabC,s*4.6,4.2,-3.4,g);bx(.5,3.2,5.8,cabC,s*4.9,1.6,-.6,g);}
 bx(10,.8,1.0,cabC,0,8.5,-3.4,g);
 bx(2.4,.55,2.4,seatM,-.3,.7,.5,g);bx(2.4,2.6,.5,seatM,-.3,2.2,1.5,g);
 bx(10,2.2,2.4,dark,0,1.3,-2.4,g);
 // steering wheel
 const sw=new THREE.Group();sw.position.set(-.3,2.7,-.8);sw.rotation.x=-.9;g.add(sw);const tor=new THREE.Mesh(new THREE.TorusGeometry(1.2,.17,10,36),std('#171a22',.5,.2));tor.castShadow=true;sw.add(tor);cyl(.3,.3,.3,dark,0,0,0,sw,16).rotation.x=Math.PI/2;for(let k=0;k<3;k++){const b=bx(.16,1.1,.12,dark,0,0,0,sw);b.rotation.z=k*Math.PI*2/3;b.position.set(Math.cos(k*2.094+Math.PI/2)*.6,Math.sin(k*2.094+Math.PI/2)*.6,0);}
 // sloped instrument panel
 const pn=new THREE.Group();pn.position.set(.4,2.95,-1.55);pn.rotation.x=-.5;g.add(pn);
 bx(9.4,.25,2.5,panel,0,0,-.1,pn);
 const dial=(x:number,txt:string,mx:number)=>{const c=cv(256,256,(cx,w,h)=>{cx.fillStyle='#10131c';cx.fillRect(0,0,w,h);cx.strokeStyle='#e8ecf4';cx.lineWidth=14;cx.beginPath();cx.arc(w/2,h*.62,h*.4,Math.PI*1.1,Math.PI*1.9);cx.stroke();cx.lineWidth=8;for(let a=0;a<=4;a++){const t=Math.PI*1.1+(Math.PI*.8)*a/4;cx.beginPath();cx.moveTo(w/2+Math.cos(t)*h*.32,h*.62+Math.sin(t)*h*.32);cx.lineTo(w/2+Math.cos(t)*h*.4,h*.62+Math.sin(t)*h*.4);cx.stroke();}fitText(cx,txt,w/2,h*.88,w*.7,h*.17,'#ffd23f','#10131c',900,.06);fitText(cx,'E',w*.2,h*.48,w*.2,h*.14,'#ff6a4a','#10131c',900,.05);fitText(cx,'F',w*.8,h*.48,w*.2,h*.14,'#7affb0','#10131c',900,.05);});
  const m=new THREE.Mesh(new THREE.CircleGeometry(1.35,32),new THREE.MeshBasicMaterial({map:tex(c),toneMapped:false}));m.position.set(x,0,.2);m.rotation.x=0;m.userData.noInk=true;
  const pl=new THREE.Group();pl.add(m);pn.add(pl);const rim=new THREE.Mesh(new THREE.TorusGeometry(1.38,.11,8,36),chrome);rim.position.set(x,0,.2);pl.add(rim);
  const nd=new THREE.Group();nd.position.set(x,-.35,.3);pl.add(nd);const nb=bx(.12,1.05,.06,std('#ff3a1a',.4,0,.6),0,.5,0,nd);void nb;sph(.14,chrome,0,0,.04,[1,1,1],nd);
  // the dial centre is at y=-.35 below the circle centre (arc centre 0.62h); needle rotates about it
  return {nd,m:pl};};
 const fuel=dial(-3.1,'FUEL',0);dial(3.3,'SPEED',0);
 // switch bank
 bx(3.9,1.7,.18,std('#20242e',.6,.3),.5,0,.12,pn);
 const sws:THREE.Group[]=[];for(let k=0;k<3;k++){const x=-.7+k*1.2;bx(.8,1.1,.16,chrome,x,.0,.24,pn);const pv=new THREE.Group();pv.position.set(x,0,.34);pn.add(pv);const lv=bx(.3,.3,.9,k===1?std('#ff8a1a',.4,0,.4):std('#c8ccd6',.4,.5),0,0,.45,pv);void lv;pv.rotation.x=.6;sws.push(pv);}
 // lift switch is index 1; lamp above it
 const lamp=sph(.2,std('#ffb020',.3,0,1.6),.5,1.05,.3,[1,1,1],pn);lamp.userData.noInk=true;
 return {g,fuelNeedle:fuel.nd,sw:sws[1],lamp,pn,seat:V(-.3,0,.5)};}

// ---------- road test slab: grid of chunks that heave, crack and fall apart
export function makeSlab(cx:number,cz:number,cols=4,rows=3,cw=1.7,rd=1.75){
 const g=new THREE.Group();g.position.set(cx,0,cz);
 const asph=libraryMaterial('Asphalt010',1.2,1,{look:'stylised',tint:'#d8d2c8',bright:1.15,sat:.9});
 const pit=new THREE.Mesh(new THREE.PlaneGeometry(cols*cw+.9,rows*rd+.9),new THREE.MeshStandardMaterial({color:'#3a281c',roughness:1}));pit.rotation.x=-Math.PI/2;pit.position.y=.025;pit.userData.noInk=true;g.add(pit);
 const ch:{m:THREE.Mesh,x:number,z:number,r:number[]}[]=[];
 const R=(k:number)=>{const x=Math.sin(k*127.1+311.7)*43758.5453;return x-Math.floor(x);};
 for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){const m=bx(cw-.04,.6,rd-.04,asph,0,0,0,g);const x=(i-(cols-1)/2)*cw,z=(j-(rows-1)/2)*rd;ch.push({m,x,z,r:[R(i*7+j*3),R(i*5+j*11+2),R(i*13+j*17+5),R(i+j*19+9)]});}
 // crack lines plane
 const c=document.createElement('canvas');c.width=512;c.height=Math.round(512*(rows*rd)/(cols*cw));const cx2=c.getContext('2d')!;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;
 const lines=new THREE.Mesh(new THREE.PlaneGeometry(cols*cw,rows*rd),new THREE.MeshBasicMaterial({map:t,transparent:true,toneMapped:false,depthWrite:false}));lines.rotation.x=-Math.PI/2;lines.position.y=.075;lines.userData.noInk=true;g.add(lines);
 let last=-1;
 const drawCracks=(k:number)=>{cx2.clearRect(0,0,c.width,c.height);cx2.strokeStyle='#120a06';cx2.lineCap='round';cx2.lineJoin='round';const W=c.width,H=c.height;
  const branch=(x:number,y:number,a:number,len:number,w:number,seed:number,depth:number)=>{const n=Math.max(2,Math.round(len/26));cx2.lineWidth=w;cx2.beginPath();cx2.moveTo(x,y);let px=x,py=y;for(let s=0;s<n;s++){a+=(R(seed+s*3)-.5)*.9;px+=Math.cos(a)*len/n;py+=Math.sin(a)*len/n;cx2.lineTo(px,py);if(depth<2&&R(seed+s*7+1)>.62)branch(px,py,a+(R(seed+s)>.5?1:-1)*.8,len*.5,w*.6,seed+s*11,depth+1);}cx2.stroke();};
  for(let b=0;b<9;b++){const a=b/9*Math.PI*2+.3;branch(W/2,H/2,a,(W*.14+W*.34*k)*(.6+R(b*3)*.6),2+6*k,b*31+5,0);}
  cx2.lineWidth=3+8*k;cx2.beginPath();cx2.arc(W/2,H/2,W*.08*k+4,0,Math.PI*2);cx2.stroke();t.needsUpdate=true;};
 function update(k:number){
  const kk=Math.round(clamp(k)*14);if(kk!==last){last=kk;drawCracks(kk/14);}
  lines.visible=k>.02&&k<.999;
  const b=smooth((k-.45)/.55),h=smooth(k/.5);
  for(const o of ch){const d=Math.hypot(o.x,o.z)/3;const sink=-.1*h*(1.2-d*.5)-.36*b*(1.2-d);
   o.m.position.set(o.x+o.x*.1*b*(1+o.r[0]),.06-.3+sink+ (o.r[3]>.5?.12*h*d:0)+.1*b*o.r[2]*d,o.z+o.z*.1*b*(1+o.r[1]));
   o.m.rotation.set((o.r[0]-.5)*.5*b+(o.z>0?-.05:.05)*h,(o.r[1]-.5)*.5*b,(o.r[2]-.5)*.5*b+(o.x>0?-.05:.05)*h);}
 }
 update(0);
 return {g,update};}

// ---------- billboard glyph (a big ? / ! pop)
export function glyph(txt:string,fg='#ffd23f',bg='#20142a'){
 const c=cv(256,256,(x,w,h)=>{x.fillStyle=bg;x.beginPath();x.arc(w/2,h/2,h*.46,0,Math.PI*2);x.fill();x.lineWidth=h*.04;x.strokeStyle='#ffffff';x.stroke();fitText(x,txt,w/2,h*.54,w*.6,h*.7,fg,'#08040f',900,.06);});
 const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.MeshBasicMaterial({map:tex(c),transparent:true,toneMapped:false}));m.userData.noInk=true;m.material.color.setScalar(1.15);return m;}
export const rr=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
export {board,V,clamp,smooth};
