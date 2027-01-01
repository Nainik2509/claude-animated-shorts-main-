import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as PR from '../../engine/tprops';
import {rnd} from '../../engine/kit';
// Props for "Every Indian Note Is Issued by the RBI. Except One". Everything is GENERIC and original: cartoon notes (no emblem, portrait,
// watermark or real note design), a generic bank building (columns and a pediment), a printing press, a balance scale, a wallet.
// Built once; film.ts sets per-frame state.
export const std=PR.std,bx=PR.bx,cyl=PR.cyl,sph=PR.sph;
export const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
export const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});
export const rbx=(w:number,h:number,d:number,r:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,4,Math.min(r,w*.45,h*.45,d*.45)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.66,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
export const redrawLabel=(b:ReturnType<typeof label>,txt:string,bg:string,fg='#ffffff',edge='#ffd23f')=>b.redraw((c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.66,fg,'#14101c',900,.09);});
// two-line board
export function label2(a:string,b:string,bg:string,w:number,h:number,fg='#ffffff',fg2='#ffd23f'){const bd=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,'#ffd23f')(c,W_,H_);PR.fitText(c,a,W_/2,H_*.33,W_*.88,H_*.34,fg,'#14101c',900,.09);PR.fitText(c,b,W_/2,H_*.7,W_*.88,H_*.36,fg2,'#14101c',900,.09);},{frame:'#2a1a12'});bd.g.visible=false;return bd;}

// ---------------- notes ----------------
export const NW=2.8,NH=1.9;
export function squiggle(c:CanvasRenderingContext2D,x0:number,y0:number,w:number,h:number,seed:number,col:string,lw:number){
 c.save();c.strokeStyle=col;c.lineWidth=lw;c.lineCap='round';c.lineJoin='round';c.beginPath();let x=x0,y=y0+h*.5;c.moveTo(x,y);
 const n=7;for(let i=0;i<n;i++){const nx=x0+w*(i+1)/n,ny=y0+h*(.1+.8*rnd(seed+i*3.1)),cx=(x+nx)/2,cy=y0+h*(rnd(seed+i*1.7+9)>.5?-.1:1.1);c.quadraticCurveTo(cx,cy,nx,ny);x=nx;y=ny;}
 c.stroke();c.beginPath();c.moveTo(x0+w*.08,y0+h*.95);c.quadraticCurveTo(x0+w*.5,y0+h*1.05,x0+w*.96,y0+h*.86);c.stroke();c.restore();}
export type NoteOpt={bg:[string,string],acc:string,num:string,top:string,word:string,sig?:string|null,sigCol?:string,seed?:number,w?:number,h?:number,glow?:number};
export function noteTex(o:NoteOpt){const w=o.w??NW,h=o.h??NH;
 return PR.tex(PR.cv(1024,Math.round(1024*h/w),(c,W,H)=>{
  const g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,o.bg[0]);g.addColorStop(1,o.bg[1]);c.fillStyle=g;c.fillRect(0,0,W,H);
  // soft pattern: rings and rays (generic guilloche-style decoration, not any real design)
  c.save();c.globalAlpha=.16;c.strokeStyle='#ffffff';c.lineWidth=3;for(let i=0;i<14;i++){c.beginPath();c.ellipse(W*.62,H*.5,H*(.08+i*.04),H*(.08+i*.04),0,0,7);c.stroke();}c.restore();
  c.strokeStyle=o.acc;c.lineWidth=H*.045;c.strokeRect(H*.06,H*.06,W-H*.12,H-H*.12);c.strokeStyle='rgba(255,255,255,.55)';c.lineWidth=H*.016;c.strokeRect(H*.14,H*.14,W-H*.28,H-H*.28);
  // medallion (a plain disc with a star, no portrait)
  c.fillStyle='rgba(255,255,255,.2)';c.beginPath();c.arc(W*.62,H*.5,H*.26,0,7);c.fill();c.strokeStyle=o.acc;c.lineWidth=H*.03;c.stroke();
  c.fillStyle=o.acc;c.beginPath();for(let i=0;i<10;i++){const r=i%2?H*.06:H*.15,a=-Math.PI/2+i*Math.PI/5;c.lineTo(W*.62+Math.cos(a)*r,H*.5+Math.sin(a)*r);}c.closePath();c.fill();
  // numeral and words
  PR.fitText(c,o.num,W*.2,H*.54,W*.3,H*.62,'#ffffff','#14101c',900,.1);
  PR.fitText(c,o.word,W*.5,H*.14,W*.8,H*.15,'#ffffff','#14101c',900,.14);
  PR.fitText(c,o.top,W*.2,H*.88,W*.26,H*.1,'#ffffff','#14101c',900,.16);
  if(o.sig!==undefined&&o.sig!==null){const sx=W*.46,sy=H*.7,sw=W*.46,sh=H*.2;c.fillStyle='#fffaf0';c.beginPath();c.roundRect(sx,sy,sw,sh,H*.03);c.fill();c.strokeStyle='#14101c';c.lineWidth=H*.012;c.stroke();
   squiggle(c,sx+sw*.1,sy+sh*.08,sw*.8,sh*.62,o.seed??1,o.sigCol??'#1a2fa8',H*.016);
   PR.fitText(c,o.sig,sx+sw/2,sy+sh*.86,sw*.9,H*.065,'#14101c','#fffaf0',900,.02);}
 }));}
export function mkNote(o:NoteOpt){const w=o.w??NW,h=o.h??NH;const g=new THREE.Group();
 const paper=rbx(w,h,.05,.08,std('#fff6e0',.7),0,0,0,g);void paper;
 const tx=noteTex(o);const k=o.glow??1.12;
 const front=new THREE.Mesh(new THREE.PlaneGeometry(w-.02,h-.02),new THREE.MeshBasicMaterial({map:tx,toneMapped:false}));(front.material as THREE.MeshBasicMaterial).color.setScalar(k);front.position.z=.03;front.userData.noInk=true;front.layers.set(3);g.add(front);
 const back=front.clone();back.rotation.y=Math.PI;back.position.z=-.03;g.add(back);
 return {g,front,tex:tx,w,h};}

// radial glow card (additive), for bloom behind a note, a coin, a lamp
export function haloMat(color:string,k=3){const t=PR.tex(PR.cv(128,128,(c)=>{const g=c.createRadialGradient(64,64,2,64,64,62);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.4,'rgba(255,255,255,.55)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,128,128);}));
 const m=new THREE.MeshBasicMaterial({map:t,color:new THREE.Color(color).multiplyScalar(k),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,toneMapped:false,side:THREE.DoubleSide});return m;}
export function halo(w:number,h:number,color='#ffc83a',k=3){const m=noInk(new THREE.Mesh(new THREE.PlaneGeometry(w,h),haloMat(color,k)));return m;}

// ---------------- giant mitten hand fanning notes ----------------
export function mitten(){const g=new THREE.Group();const skin=std('#fff6ea',.55,0,.08),cuff=std('#2f63e6',.5,0,.1),sleeve=std('#2f63e6',.6);
 rbx(3.3,2.7,.9,.5,skin,0,-1.45,-.25,g);                                  // back of the hand (behind the notes)
 for(let i=0;i<4;i++){const x=-1.12+i*.75;const f=new THREE.Mesh(new THREE.CapsuleGeometry(.34,.95,6,14),skin);f.position.set(x,-.32+(i===1||i===2?.1:0),.5);f.castShadow=true;g.add(f);}  // fingers in front
 const th=new THREE.Mesh(new THREE.CapsuleGeometry(.36,.9,6,14),skin);th.position.set(-1.85,-.95,.4);th.rotation.z=.75;th.castShadow=true;g.add(th);
 rbx(3.5,1.1,1.2,.35,cuff,0,-3.1,-.25,g);                                 // cuff
 rbx(2.9,4.8,1.0,.45,sleeve,0,-6.1,-.25,g);                              // arm going down out of frame
 return g;}

// ---------------- generic coin ----------------
export function mkCoin(r=.9,txt='1'){const side=std('#e8a81c',.3,.7,.18);const face=new THREE.MeshStandardMaterial({map:PR.tex(PR.cv(256,256,(c,w,h)=>{const g=c.createRadialGradient(w/2,h/2,10,w/2,h/2,w/2);g.addColorStop(0,'#ffe27a');g.addColorStop(1,'#e8a81c');c.fillStyle=g;c.fillRect(0,0,w,h);c.strokeStyle='#a86a00';c.lineWidth=14;c.beginPath();c.arc(w/2,h/2,w*.42,0,7);c.stroke();c.lineWidth=4;c.beginPath();c.arc(w/2,h/2,w*.34,0,7);c.stroke();c.fillStyle='#fff3b0';c.strokeStyle='#7a4a00';c.lineWidth=8;c.beginPath();for(let i=0;i<10;i++){const r=i%2?w*.09:w*.22,a=-Math.PI/2+i*Math.PI/5;c.lineTo(w/2+Math.cos(a)*r,h/2+Math.sin(a)*r);}c.closePath();c.fill();c.stroke();void txt;})),roughness:.35,metalness:.5,emissive:new THREE.Color('#ffb400'),emissiveIntensity:.22});
 const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,r*.2,40),[side,face,face]);m.rotation.x=Math.PI/2;m.castShadow=true;const g=new THREE.Group();g.add(m);return g;}

// ---------------- generic bank building (columns + pediment, no emblem) ----------------
export function mkBank(){const g=new THREE.Group();const cream=std('#fff0d2',.7),warm=std('#ffe2b0',.7),dk=std('#1c3a66',.6);
 rbx(10.4,.5,6.4,.1,warm,0,.25,0,g);rbx(9.4,.5,5.6,.1,cream,0,.75,0,g);rbx(8.4,.5,4.8,.1,warm,0,1.25,0,g);
 rbx(7.8,.35,4.2,.08,cream,0,1.65,-.15,g);
 for(let i=0;i<4;i++){const x=-2.85+i*1.9;cyl(.52,.46,6.0,cream,x,4.9,1.4,g,24);rbx(1.3,.3,1.3,.08,warm,x,1.95,1.4,g);rbx(1.3,.3,1.3,.08,warm,x,7.95,1.4,g);}
 rbx(8.6,1.2,4.2,.1,cream,0,8.7,-.1,g);
 const sh=new THREE.Shape();sh.moveTo(-4.5,0);sh.lineTo(4.5,0);sh.lineTo(0,2.4);sh.closePath();const pd=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:3.8,bevelEnabled:true,bevelSize:.08,bevelThickness:.08,bevelSegments:2}),std('#2a8f9e',.6));pd.position.set(0,9.3,-1.9);pd.castShadow=true;g.add(pd);
 rbx(6.2,5.6,.5,.1,dk,0,4.7,-.6,g);
 const door=noInk(new THREE.Mesh(new THREE.PlaneGeometry(2.0,3.6),flat('#ffcf6a',1.1)));door.position.set(0,3.5,-.28);g.add(door);
 rbx(8.4,5.8,.4,.1,cream,0,4.9,-2.2,g);
 const plaque=PR.board(4.4,1.2,(c,W_,H_)=>{c.fillStyle='#0e2a52';c.fillRect(0,0,W_,H_);c.strokeStyle='#ffd23f';c.lineWidth=H_*.05;c.strokeRect(H_*.05,H_*.05,W_-H_*.1,H_-H_*.1);PR.fitText(c,'RBI',W_/2,H_/2,W_*.7,H_*.82,'#ffd23f','#14101c',900,.08);},{frame:'#e8a81c',glow:1.15});
 plaque.g.position.set(0,8.7,2.05);g.add(plaque.g);
 const lamp=noInk(new THREE.Mesh(new THREE.SphereGeometry(.4,16,12),flat('#ffd23f',2.6)));lamp.position.set(0,11.5,1.0);g.add(lamp);
 return {g,plaque};}

// ---------------- printing press ----------------
export const BELT_X0=.7,BELT_X1=4.3;
export function mkPress(){const g=new THREE.Group();const body=std('#2f6fb8',.5,.1,.08),dark=std('#1c3a66',.6),steel=std('#cfd6e2',.3,.7,.1),orange=std('#ff8a1f',.5,0,.12);
 rbx(9.2,1.2,3.6,.2,dark,.4,.6,0,g);rbx(4.4,3.4,3.2,.3,body,-1.5,2.9,0,g);rbx(2.2,1.4,2.8,.2,orange,-2.3,5.2,0,g);
 rbx(1.9,.5,2.4,.05,std('#fffaf0',.8),-2.3,6.1,0,g);
 const rolls:THREE.Mesh[]=[];for(const [x,y] of [[-2.2,3.3],[-.6,2.5]] as [number,number][]){const r=new THREE.Mesh(new THREE.CylinderGeometry(.75,.75,3.5,28),std('#59647a',.35,.6,.1));r.rotation.x=Math.PI/2;r.position.set(x,y,0);r.castShadow=true;g.add(r);
  for(const sy of [1,-1]){const mk=new THREE.Mesh(new THREE.BoxGeometry(1.3,.08,.2),std('#ff8a1f',.5,0,.3));mk.position.y=sy*1.76;r.add(mk);const mk2=mk.clone();mk2.rotation.y=Math.PI/2;r.add(mk2);}rolls.push(r);}
 g.userData.fly=1;
 rbx(4.0,.35,3.0,.1,dark,(BELT_X0+BELT_X1)/2,1.55,0,g);
 for(let i=0;i<4;i++)rbx(.16,.1,2.8,.03,std('#0e1a38',.7),BELT_X0+.3+i*.9,1.76,0,g);
 const lampMat=new THREE.MeshBasicMaterial({color:new THREE.Color('#ff2a1a').multiplyScalar(2.4),toneMapped:false});const lamp=new THREE.Mesh(new THREE.SphereGeometry(.55,20,14),lampMat);lamp.position.set(1.6,5.3,.6);g.add(lamp);cyl(.14,.14,1.5,steel,1.6,4.4,.6,g);
 const lever=new THREE.Group();lever.position.set(-3.9,2.6,1.7);g.add(lever);cyl(.1,.1,1.6,steel,0,.8,0,lever);sph(.28,std('#ff4a2a',.4,0,.2),0,1.7,0,[1,1,1],lever);
 const bn:THREE.Group[]=[];for(let i=0;i<5;i++){const n=mkNote({bg:['#ffe27a','#ffb400'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'',seed:3+i,w:1.35,h:.92});n.g.rotation.x=-Math.PI/2;g.add(n.g);bn.push(n.g);}
 return {g,rolls,lampMat,lever,bn};}

// ---------------- balance scale ----------------
export function mkScale(){const g=new THREE.Group();const steel=std('#cfd6e2',.3,.7,.12),gold=std('#e8a81c',.35,.6,.15),navy=std('#1c3a66',.6);
 cyl(1.9,2.2,.6,navy,0,.3,0,g,32);cyl(.28,.4,5.6,steel,0,3.2,0,g);sph(.5,gold,0,6.1,0,[1,1,1],g);
 const beam=new THREE.Group();beam.position.set(0,6.1,0);g.add(beam);rbx(5.8,.28,.4,.1,gold,0,0,0,beam);sph(.26,gold,-2.9,0,0,[1,1,1],beam);sph(.26,gold,2.9,0,0,[1,1,1],beam);
 const mkPan=()=>{const p=new THREE.Group();cyl(1.4,1.4,.2,gold,0,0,0,p,32);return p;};
 const panL=mkPan(),panR=mkPan();g.add(panL,panR);
 const chains=[0,1,2,3].map(()=>PR.link(.045,std('#7a5a14',.5),g));
 return {g,beam,panL,panR,chains};}

// ---------------- wallet ----------------
export function mkWallet(){const g=new THREE.Group();const leather=std('#8a4a22',.7,0,.06),dark=std('#5a2e12',.7),stitch=std('#ffd23f',.5,0,.25);
 rbx(4.6,3.0,.9,.3,leather,0,0,0,g);rbx(4.6,1.2,1.1,.25,std('#9a5a2c',.7,0,.06),0,-.9,.05,g);                 // body + front pocket
 rbx(4.3,.24,.2,.05,dark,0,.2,.52,g);                                                                           // slot shadow
 for(let i=0;i<9;i++)rbx(.28,.08,.06,.02,stitch,-1.8+i*.45,-.35,.62,g);
 return g;}

// ---------------- book (generic "COINAGE ACT" cover) ----------------
export function mkBook(){const g=new THREE.Group();const cover=std('#1c4f8a',.6,0,.08);
 rbx(3.0,3.8,.7,.1,std('#fff6e0',.8),.06,0,-.02,g);rbx(3.0,3.8,.3,.1,cover,0,0,.28,g);
 const face=noInk(new THREE.Mesh(new THREE.PlaneGeometry(2.7,3.5),new THREE.MeshBasicMaterial({map:PR.tex(PR.cv(512,700,(c,w,h)=>{c.fillStyle='#1c4f8a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=14;c.strokeRect(24,24,w-48,h-48);PR.fitText(c,'COINAGE',w/2,h*.3,w*.8,h*.17,'#ffd23f','#0b1a33',900,.1);PR.fitText(c,'ACT',w/2,h*.5,w*.8,h*.2,'#ffffff','#0b1a33',900,.1);PR.fitText(c,'2011',w/2,h*.72,w*.6,h*.14,'#ffd23f','#0b1a33',900,.1);}),[1,1]),toneMapped:false})));face.position.z=.44;g.add(face);
 return g;}

// ---------------- metal ingot ----------------
export function mkIngot(col='#cfd6e2'){const sh=new THREE.Shape();sh.moveTo(-1.1,0);sh.lineTo(1.1,0);sh.lineTo(.8,.75);sh.lineTo(-.8,.75);sh.closePath();
 const m=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:1.3,bevelEnabled:true,bevelSize:.08,bevelThickness:.08,bevelSegments:2}),std(col,.22,.9,.12));m.position.z=-.65;m.castShadow=m.receiveShadow=true;const g=new THREE.Group();g.add(m);return g;}

// ---------------- scene set: floor + all-round backdrop + floating coins ----------------
export function mkSet(o:{sky:[string,string,string],floor:string,floor2?:string,stripe?:string,R?:number,noFloor?:boolean}){const g=new THREE.Group();const R=o.R??26;
 const tx=PR.tex(PR.cv(1024,512,(c,w,h)=>{const gr=c.createLinearGradient(0,0,0,h);gr.addColorStop(0,o.sky[0]);gr.addColorStop(.55,o.sky[1]);gr.addColorStop(1,o.sky[2]);c.fillStyle=gr;c.fillRect(0,0,w,h);
  c.fillStyle=o.stripe||'#ffffff';for(let i=0;i<40;i++){c.globalAlpha=.07+.06*rnd(i+2);c.beginPath();c.arc(rnd(i)*w,h*(.25+.7*rnd(i+1)),20+rnd(i+3)*70,0,7);c.fill();}c.globalAlpha=.08;for(let i=0;i<16;i++)c.fillRect(i*w/16,0,w/32,h);c.globalAlpha=1;}),[1,1]);
 const wall=noInk(new THREE.Mesh(new THREE.CylinderGeometry(R,R,140,48,1,true),new THREE.MeshBasicMaterial({map:tx,side:THREE.BackSide,toneMapped:false})));wall.position.y=52;g.add(wall);
 const ft=PR.tex(PR.cv(512,512,(c,w,h)=>{c.fillStyle=o.floor;c.fillRect(0,0,w,h);c.strokeStyle=o.floor2||'rgba(255,255,255,.22)';c.lineWidth=6;for(let i=0;i<4;i++){c.beginPath();c.arc(w/2,h/2,w*(.1+i*.11),0,7);c.stroke();}for(let i=0;i<12;i++){c.beginPath();c.moveTo(w/2,h/2);c.lineTo(w/2+Math.cos(i*Math.PI/6)*w*.5,h/2+Math.sin(i*Math.PI/6)*h*.5);c.stroke();}}),[1,1]);
 const fl=new THREE.Mesh(new THREE.CircleGeometry(R+4,64),new THREE.MeshStandardMaterial({map:ft,roughness:.85}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;fl.userData.noInk=true;fl.visible=!o.noFloor;g.add(fl);
 const floaters:THREE.Group[]=[];for(let i=0;i<14;i++){const a=-Math.PI*.9+i*.24+rnd(i)*.1,r=17+rnd(i+3)*5;const c=mkCoin(.7+rnd(i+5)*.7,'1');c.position.set(Math.sin(a)*r,3+rnd(i+7)*13,-Math.cos(a)*r);c.userData.b=rnd(i+9)*6;g.add(c);floaters.push(c);}
 return {g,floaters};}
