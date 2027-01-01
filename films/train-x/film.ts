import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import * as PR from '../../engine/tprops';
import * as P2 from '../../engine/props2';
import {sparks} from '../../engine/fx';
import words0 from './audio/words-tight.json';
// "Why Every Indian Train Has an X on the Last Coach" Doodle Story Tales short. Every value is a pure function of the frame number f.
// ORIGINAL generic train (no Indian Railways logo, no train name, no flag, no map). World units: x along the track (train runs +x), z across (platform +z), y up.
const F=(s:number)=>Math.round(s*30);
const END=F(37.4);
const PUNCT:Record<number,string>={13:'.',21:'.',25:'.',30:',',38:'.',46:',',50:'.',53:':',58:'.',61:'.',63:',',73:'.',74:',',79:',',82:',',86:'.',93:',',103:'.',107:'.',113:'.',118:':',121:'.',127:'.',132:',',136:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;   // frame-exact, so scene switches land with the cuts
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1',COVER=Q.get('cover')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const add3=(a:P,b:P):P=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
// ---- line / shot starts (word index in words-tight.json)
const S_SAFE=T(10),S_CHAIN=T(14),S_BREAKL=T(22),S_APART=T(26),S_ROLL=T(31),S_STAFF=T(39),S_LOOK=T(47),S_XSAYS=T(51),S_NOTH=T(59),
 S_NIGHT=T(62),S_LAMP=T(67),S_LV=T(74),S_LVN=T(81),S_THIRD=T(83),S_PASS=T(87),S_NEXT=T(94),S_SPLIT=T(104),S_NOTDEC=T(108),S_SAYING=T(114),S_WHOLE=T(119),S_SAVE=T(122),S_WATCH=T(128);
const BX=1000;                                   // station B (the next station)
const std=PR.std,bx=PR.bx;
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});
const rbx=(w:number,h:number,d:number,r:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,4,Math.min(r,w*.45,h*.45,d*.45)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
const plane=(w:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,ry=0)=>{const b=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);b.position.set(x,y,z);b.rotation.y=ry;b.userData.noInk=true;b.layers.set(3);p?.add(b);return b;};
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.62,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}

// ================= world constants =================
const CL=12.6,CW=3.5,CY0=1.35,CH=4.0,GAP=14,NV=9;          // coach length, width, floor height, body height, centre spacing, vehicles (0 = loco ... 8 = last coach)
const VX=(i:number)=>(8-i)*GAP;                            // base centre x of vehicle i (last coach at 0)
const PY=1.0;                                              // platform top

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.4]},bloom:.4});
camera.far=520;camera.updateProjectionMatrix();
const L_DAY={h:['#fff0d8','#c9a070'] as [string,string],hi:1.2,k:'#ffe2b0',ki:2.7,kp:[-6,12,12,0,0] as number[],r:'#bcd8ff',ri:.6,env:.9,bg:'#ffcf9a',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.3,.6,.7]};
const L_NIGHT={h:['#8a8ad8','#2a2050'] as [string,string],hi:.6,k:'#a9bcff',ki:1.2,kp:[-6,12,12,0,0] as number[],r:'#ff9ab0',ri:.5,env:.26,bg:'#0c0f33',lit:'#e8e8ff',shade:'#4a3f8a',rimc:'#ffb0b0',dir:[.3,.6,.7]};
// ================= SKY =================
const skyTex=(night:boolean)=>PR.tex(PR.cv(512,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);
 if(night){g.addColorStop(0,'#070a28');g.addColorStop(.45,'#1d1c66');g.addColorStop(.7,'#5a2f80');g.addColorStop(.86,'#d9607a');g.addColorStop(1,'#a85a4a');}
 else{g.addColorStop(0,'#1f8fd8');g.addColorStop(.4,'#58c0e8');g.addColorStop(.62,'#b6e4f0');g.addColorStop(.78,'#ffe2a8');g.addColorStop(.88,'#ffb070');g.addColorStop(1,'#d9a060');}
 c.fillStyle=g;c.fillRect(0,0,w,h);
 if(night){c.fillStyle='#ffffff';for(let i=0;i<110;i++){c.globalAlpha=.35+rnd(i+5)*.65;c.beginPath();c.arc(rnd(i)*w,rnd(i+1)*h*.62,.8+rnd(i+2)*2,0,7);c.fill();}c.globalAlpha=1;}}),[1,1]);
const mkDome=(night:boolean)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(400,24,32),new THREE.MeshBasicMaterial({map:skyTex(night),side:THREE.BackSide,toneMapped:false,depthWrite:false,fog:false}));m.userData.noInk=true;m.layers.set(3);m.renderOrder=-10;scene.add(m);return m;};
const DOME_D=mkDome(false),DOME_N=mkDome(true);
const MOON=noInk(new THREE.Mesh(new THREE.CircleGeometry(14,32),flat('#fff6d0',1.2)));scene.add(MOON);
// ================= STATION builder =================
const TILE=PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#e9dcc0';c.fillRect(0,0,w,h);c.strokeStyle='rgba(120,90,50,.28)';c.lineWidth=4;c.strokeRect(2,2,w-4,h-4);c.fillStyle='rgba(255,255,255,.18)';c.fillRect(8,8,w/2-12,h/2-12);}),[90,8]);
const BALLAST=PR.tex(PR.cv(128,128,(c,w,h)=>{c.fillStyle='#7b7466';c.fillRect(0,0,w,h);for(let i=0;i<90;i++){c.fillStyle=rnd(i)>.5?'rgba(255,255,255,.1)':'rgba(0,0,0,.14)';c.fillRect(rnd(i+1)*w,rnd(i+2)*h,4,3);}c.fillStyle='#5a3a24';c.fillRect(0,h*.2,w,h*.34);c.fillStyle='rgba(255,255,255,.12)';c.fillRect(0,h*.2,w,h*.05);}),[330,1]);
function buildStation(v:{ground:string,plat:string,roof:string,houses:string[]}){
 const g=new THREE.Group();
 const gr=new THREE.Mesh(new THREE.PlaneGeometry(520,300),new THREE.MeshStandardMaterial({color:v.ground,roughness:.98}));gr.rotation.x=-Math.PI/2;gr.position.set(30,0,-60);gr.receiveShadow=true;gr.userData.noInk=true;g.add(gr);
 for(const z of[0,-9]){const bl=new THREE.Mesh(new THREE.PlaneGeometry(460,5.4),new THREE.MeshStandardMaterial({map:BALLAST,roughness:.95}));bl.rotation.x=-Math.PI/2;bl.position.set(30,.03,z);bl.receiveShadow=true;bl.userData.noInk=true;g.add(bl);
  for(const s of[-1,1])rbx(460,.16,.2,.04,std('#aab3c4',.3,.7,.1),30,.3,z+s*1.0,g);}
 // platform
 const pl=new THREE.Mesh(new RoundedBoxGeometry(220,PY,16,3,.12),new THREE.MeshStandardMaterial({map:TILE,color:v.plat,roughness:.8}));pl.position.set(10,PY/2,2.4+8);pl.castShadow=pl.receiveShadow=true;g.add(pl);
 plane(220,.55,flat('#ffd23f',1),10,PY+.01,2.85,g).rotation.x=-Math.PI/2;
 for(let i=0;i<110;i++)plane(.5,.55,flat('#d49a10',.85),-98+i*2,PY+.012,2.85,g).rotation.x=-Math.PI/2;
 // shelter at the far end (rear views see it in the distance)
 const sx0=56,sx1=92;rbx(sx1-sx0,.35,7.4,.12,std(v.roof,.55),(sx0+sx1)/2,7.2,6.8,g);
 for(let x=sx0+2;x<=sx1;x+=8)rbx(.36,6.2,.36,.1,std('#394466',.5),x,PY+3.1,3.4,g);
 // lamp posts, benches, poles, hoardings
 for(let x=-70;x<=90;x+=22){rbx(.22,5.2,.22,.06,std('#394466',.5),x,PY+2.6,12.4,g);const hd=noInk(new THREE.Mesh(new THREE.SphereGeometry(.42,14,10),flat('#fff2c8',2.6)));hd.position.set(x,PY+5.4,12.4);hd.name='lamp';g.add(hd);}
 for(const x of[-34,18,52]){const b=new THREE.Group();rbx(3.4,.22,1.0,.06,std('#a0642a',.7),0,.62,0,b);rbx(3.4,.9,.18,.05,std('#a0642a',.7),0,1.1,-.46,b);for(const s of[-1,1])rbx(.2,.62,.8,.04,std('#30344a',.6),s*1.4,.3,0,b);b.position.set(x,PY,13.2);g.add(b);}
 for(let x=-100;x<=150;x+=22){rbx(.26,11,.26,.06,std('#7b8396',.4,.6),x,5.5,-4.2,g);rbx(.2,.2,5.6,.05,std('#7b8396',.4,.6),x,9.6,-1.6,g);}
 // background: houses, trees, hills
 for(let i=0;i<34;i++){const x=-130+i*11+rnd(i)*5,z=-30-rnd(i+3)*26,h=4+rnd(i+5)*5,w=5+rnd(i+7)*3;const c=v.houses[i%v.houses.length];
  const hb=new THREE.Group();rbx(w,h,5,.15,std(c,.7),0,h/2,0,hb);const rf=new THREE.Mesh(new THREE.ConeGeometry(w*.78,2.2,4),std('#b8452c',.7));rf.rotation.y=Math.PI/4;rf.position.y=h+1.0;rf.castShadow=true;hb.add(rf);
  for(let k=0;k<2;k++)plane(.9,1.2,flat('#2a2f55'),-w*.2+k*w*.4,h*.55,2.55,hb);hb.position.set(x,0,z);g.add(hb);}
 for(let i=0;i<46;i++){const x=-140+i*7.2+rnd(i+30)*4,z=-16-rnd(i+8)*34;const tr=new THREE.Group();rbx(.45,2.2,.45,.1,std('#6a4326',.8),0,1.1,0,tr);const cr=new THREE.Mesh(new THREE.SphereGeometry(1.8+rnd(i)*.8,14,10),std(['#2f9a52','#43b04a','#1f8a60'][i%3],.85,0,.06));cr.position.y=3.6;cr.castShadow=true;tr.add(cr);tr.position.set(x,0,z);g.add(tr);}
 for(let i=0;i<9;i++){const h=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),std(['#3a8f6a','#5aa860','#2f7f7a'][i%3],.9,0,.08));h.scale.set(34+rnd(i)*24,12+rnd(i+2)*14,20);h.position.set(-120+i*52,-2,-135-rnd(i+4)*30);h.userData.noInk=true;g.add(h);}
 return g;}
const STN_A=buildStation({ground:'#dcae62',plat:'#fff0d0',roof:'#e5432a',houses:['#ffd23f','#ff8a5a','#7ad3c8','#f4a6c0','#fff0c8']});scene.add(STN_A);
const STN_B=buildStation({ground:'#9ccb6a',plat:'#ffe6c0',roof:'#17b3a6',houses:['#f4a6c0','#ffd23f','#9ad0ff','#ffb46a','#fff0c8']});STN_B.position.x=BX;scene.add(STN_B);
STN_B.add((()=>{const g=new THREE.Group();// signal: red, with a pole
 rbx(.4,8.6,.4,.1,std('#394466',.5),20,4.3,-3.3,g);rbx(2.4,3.6,.6,.14,std('#1c2038',.6),20,8.6,-3.3,g);
 const red=noInk(new THREE.Mesh(new THREE.SphereGeometry(.85,16,12),flat('#ff1a10',1.6)));red.position.set(20,9.5,-2.9);g.add(red);
 const grn=noInk(new THREE.Mesh(new THREE.SphereGeometry(.75,16,12),flat('#1a4a2a',1)));grn.position.set(20,7.7,-2.9);g.add(grn);return g;})());
// ================= TRAIN =================
const sideTex=(night:boolean)=>PR.tex(PR.cv(1600,508,(c,w,h)=>{c.fillStyle=night?'#1a3a96':'#2a5fe0';c.fillRect(0,0,w,h);
 c.fillStyle=night?'#8a93aa':'#cfd6e4';c.fillRect(0,0,w,h*.07);c.fillStyle=night?'#12236a':'#1a37a8';c.fillRect(0,h*.86,w,h*.14);
 c.fillStyle=night?'#bdb7a6':'#f7f0de';c.fillRect(0,h*.66,w,h*.065);c.fillStyle=night?'#b88a1a':'#ffc933';c.fillRect(0,h*.735,w,h*.03);
 for(const dx of[.02,.925]){c.fillStyle=night?'#3a4f9a':'#f2e8cc';c.beginPath();c.roundRect(w*dx,h*.18,w*.055,h*.64,10);c.fill();c.fillStyle=night?'#12236a':'#1a37a8';c.beginPath();c.roundRect(w*dx+8,h*.22,w*.055-16,h*.56,8);c.fill();c.fillStyle=night?'#ffcf5a':'#27456f';c.fillRect(w*dx+14,h*.27,w*.055-28,h*.2);}
 const n=9;for(let i=0;i<n;i++){const cx=w*(.14+.72*i/(n-1)),ww=w*.07,wy=h*.2,wh=h*.34;c.fillStyle=night?'#ffcf5a':'#27456f';c.beginPath();c.roundRect(cx-ww/2,wy,ww,wh,14);c.fill();
  if(!night){c.fillStyle='rgba(255,255,255,.28)';c.beginPath();c.moveTo(cx-ww*.3,wy+4);c.lineTo(cx+ww*.05,wy+4);c.lineTo(cx-ww*.25,wy+wh-4);c.lineTo(cx-ww*.45,wy+wh-4);c.fill();}
  if(rnd(i*3+1)>.45){c.fillStyle=['#ffb48a','#f4a6c0','#ffd23f','#e0925a'][i%4];c.beginPath();c.arc(cx,wy+wh*.55,wh*.2,0,7);c.fill();c.fillStyle=['#e5432a','#17b3a6','#8a4fd8','#ff8a1f'][(i+1)%4];c.beginPath();c.ellipse(cx,wy+wh*.98,wh*.38,wh*.24,0,Math.PI,0);c.fill();}
  c.strokeStyle=night?'#12236a':'#14245a';c.lineWidth=7;c.beginPath();c.roundRect(cx-ww/2,wy,ww,wh,14);c.stroke();}
 }),[1,1]);
const SIDE_D=sideTex(false),SIDE_N=sideTex(true);
const SIDE_MAT=new THREE.MeshBasicMaterial({map:SIDE_D,toneMapped:false,side:THREE.DoubleSide});
const endTex=PR.tex(PR.cv(448,512,(c,w,h)=>{c.fillStyle='#2a5fe0';c.fillRect(0,0,w,h);c.fillStyle='#cfd6e4';c.fillRect(0,0,w,h*.06);c.fillStyle='#1a37a8';c.fillRect(0,h*.9,w,h*.1);
 c.fillStyle='#2556cc';c.beginPath();c.roundRect(w*.08,h*.1,w*.84,h*.78,22);c.fill();}),[1,1]);
const XTEX=PR.tex(PR.cv(512,512,(c,w,h)=>{c.lineCap='butt';const d=(a:number)=>{c.beginPath();c.moveTo(w*.14,h*.14);c.lineTo(w*.86,h*.86);c.moveTo(w*.86,h*.14);c.lineTo(w*.14,h*.86);c.stroke();};
 c.strokeStyle='#0c1030';c.lineWidth=122;d(0);c.strokeStyle='#fffbe8';c.lineWidth=84;d(0);}),[1,1]);
const HALOTEX=PR.tex(PR.cv(256,256,(c,w,h)=>{const g=c.createRadialGradient(w/2,h/2,10,w/2,h/2,w/2);g.addColorStop(0,'rgba(255,240,150,.95)');g.addColorStop(.5,'rgba(255,200,60,.4)');g.addColorStop(1,'rgba(255,200,60,0)');c.fillStyle=g;c.fillRect(0,0,w,h);}),[1,1]);
const LOCOTEX=PR.tex(PR.cv(448,420,(c,w,h)=>{c.fillStyle='#ee5a24';c.fillRect(0,0,w,h);c.fillStyle='#1a2038';c.beginPath();c.roundRect(w*.1,h*.08,w*.8,h*.36,28);c.fill();c.fillStyle='rgba(255,255,255,.22)';c.fillRect(w*.14,h*.12,w*.22,h*.12);
 for(const x of[.26,.74]){c.fillStyle='#fff6c0';c.beginPath();c.arc(w*x,h*.62,h*.1,0,7);c.fill();c.strokeStyle='#5a1a08';c.lineWidth=6;c.stroke();}
 c.save();c.beginPath();c.rect(0,h*.78,w,h*.22);c.clip();c.fillStyle='#ffd23f';c.fillRect(0,h*.78,w,h*.22);c.fillStyle='#1a2038';for(let i=-2;i<14;i++){c.beginPath();c.moveTo(i*w/9,h);c.lineTo(i*w/9+w/18,h);c.lineTo(i*w/9+w/18+h*.22,h*.78);c.lineTo(i*w/9+h*.22,h*.78);c.fill();}c.restore();}),[1,1]);
const metal=std('#ffc233',.35,.6,.3),metalHot=new THREE.MeshBasicMaterial({color:new THREE.Color('#ff5a2a').multiplyScalar(2.2),toneMapped:false});
const RING_R=.56,RING_T=.19;
const ringGeo=new THREE.TorusGeometry(RING_R,RING_T,10,28),openGeo=new THREE.TorusGeometry(RING_R,RING_T,10,28,5.2);
const wheelMat=std('#1c1f2a',.5,.3),hubMat=std('#d0d6e4',.4,.5);
type Veh={g:THREE.Group,wheels:THREE.Object3D[],ringF:THREE.Mesh|null,ringR:THREE.Mesh|null,ringFopen?:THREE.Mesh};
function makeVeh(i:number):Veh{const g=new THREE.Group();const wheels:THREE.Object3D[]=[];const loco=i===0;
 const dark=std('#1d2030',.7);
 rbx(CL-.8,.55,2.8,.12,dark,0,1.1,0,g);
 for(const bxp of[-4.2,4.2]){rbx(3.6,.5,2.4,.12,dark,bxp,.95,0,g);for(const ax of[-.95,.95])for(const s of[-1,1]){const w=new THREE.Group();w.position.set(bxp+ax,.75,s*1.05);const cy=new THREE.Mesh(new THREE.CylinderGeometry(.62,.62,.22,22),wheelMat);cy.rotation.x=Math.PI/2;cy.castShadow=true;w.add(cy);const hb=new THREE.Mesh(new THREE.BoxGeometry(1.0,.14,.26),hubMat);hb.position.z=s*.02;w.add(hb);g.add(w);wheels.push(w);}}
 if(!loco){
  rbx(CL,CH,CW,.55,std('#2a5fe0',.55),0,CY0+CH/2,0,g);
  rbx(CL-.4,.35,CW-.9,.15,std('#cfd6e4',.5),0,CY0+CH+.1,0,g);
  for(const s of[-1,1]){plane(CL-.3,CH-.1,SIDE_MAT,0,CY0+CH/2,s*(CW/2+.02),g,s>0?0:Math.PI);}
  // end walls
  for(const e of[-1,1]){const w=new THREE.Mesh(new THREE.PlaneGeometry(CW-.15,CH-.15),new THREE.MeshBasicMaterial({map:endTex,toneMapped:false,side:THREE.DoubleSide}));w.position.set(e*(CL/2+.015),CY0+CH/2,0);w.rotation.y=e>0?Math.PI/2:-Math.PI/2;w.userData.noInk=true;w.layers.set(3);g.add(w);}
 }else{
  rbx(CL+.4,3.6,CW,.7,std('#ee5a24',.5),0,CY0+1.8,0,g);rbx(5.4,1.7,CW-.1,.5,std('#c8420f',.5),-3.3,CY0+4.1,0,g);rbx(CL-.5,.3,CW-1.2,.12,std('#cfd6e4',.5),0,CY0+3.7,0,g);
  for(const s of[-1,1]){plane(4.2,1.0,flat('#1a2038'),-3.3,CY0+4.15,s*(CW/2-.02),g,s>0?0:Math.PI);plane(CL,.28,flat('#ffd23f',1),0,CY0+1.1,s*(CW/2+.02),g,s>0?0:Math.PI);}
  const fc=new THREE.Mesh(new THREE.PlaneGeometry(CW-.2,3.4),new THREE.MeshBasicMaterial({map:LOCOTEX,toneMapped:false,side:THREE.DoubleSide}));fc.position.set(CL/2+.22,CY0+1.9,0);fc.rotation.y=Math.PI/2;fc.userData.noInk=true;fc.layers.set(3);g.add(fc);
  const hl=noInk(new THREE.Mesh(new THREE.SphereGeometry(.34,14,10),flat('#fff6c0',2.6)));hl.position.set(CL/2+.3,CY0+1.55,0);hl.visible=false;g.add(hl);}
 let ringF:THREE.Mesh|null=null,ringR:THREE.Mesh|null=null,ringFopen:THREE.Mesh|undefined;
 if(!loco){ringF=new THREE.Mesh(ringGeo,metal);ringF.position.set(CL/2+.45,1.75,0);ringF.castShadow=true;g.add(ringF);ringFopen=new THREE.Mesh(openGeo,metalHot);ringFopen.position.copy(ringF.position);ringFopen.rotation.z=.5;ringFopen.visible=false;g.add(ringFopen);}
 if(i<8){ringR=new THREE.Mesh(ringGeo,metal);ringR.position.set(-CL/2-.45,1.75,0);ringR.rotation.x=Math.PI/2;ringR.castShadow=true;g.add(ringR);}
 return {g,wheels,ringF,ringR,ringFopen};}
const TRAIN=new THREE.Group();scene.add(TRAIN);
const VEH:Veh[]=[];for(let i=0;i<NV;i++){const v=makeVeh(i);VEH.push(v);TRAIN.add(v.g);}
// the last coach's markers (rear face, facing -x): X, halo, tail lamp, LV board
const LC=VEH[8].g,RX_=-(CL/2)-.05;
const XMAT=new THREE.MeshBasicMaterial({map:XTEX,transparent:true,toneMapped:false,side:THREE.DoubleSide,depthWrite:false});
const XM=plane(2.7,2.7,XMAT,RX_-.02,3.95,0,LC,-Math.PI/2);XM.renderOrder=3;XM.userData.noOcc=true;
const HALOM=new THREE.MeshBasicMaterial({map:HALOTEX,transparent:true,toneMapped:false,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending});
const HALO=plane(4.4,4.4,HALOM,RX_-.05,3.95,0,LC,-Math.PI/2);HALO.renderOrder=2;HALO.userData.noOcc=true;
const LAMPM=new THREE.MeshBasicMaterial({color:new THREE.Color('#4a0e0e'),toneMapped:false});
{rbx(.2,.62,.62,.08,std('#2a2d40',.6),RX_-.1,2.15,-1.05,LC);}
const LAMP=noInk(new THREE.Mesh(new THREE.SphereGeometry(.25,16,12),LAMPM));LAMP.position.set(RX_-.3,2.15,-1.05);LC.add(LAMP);
const LAMPHALO=plane(1.7,1.7,new THREE.MeshBasicMaterial({map:HALOTEX,color:new THREE.Color('#ff3020').multiplyScalar(.8),transparent:true,toneMapped:false,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending}),RX_-.5,2.15,-1.05,LC,-Math.PI/2);
LAMPHALO.userData.noOcc=true;
const LAMPL=new THREE.PointLight('#ff2a1a',0,16,1.6);LAMPL.position.set(RX_-1.0,2.3,-1.05);LC.add(LAMPL);
const LVG=new THREE.Group();LVG.position.set(RX_-.2,2.15,1.0);LC.add(LVG);
{const lv=PR.board(1.5,.95,(c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);c.strokeStyle='#14101c';c.lineWidth=h*.06;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,'LV',w/2,h/2,w*.8,h*.8,'#14101c','#ffd23f',900,.02);},{frame:'#1c1f2a',px:512});lv.g.rotation.y=-Math.PI/2;lv.g.scale.setScalar(.5);LVG.add(lv.g);}
const LVHALO=plane(2.0,2.0,new THREE.MeshBasicMaterial({map:HALOTEX,color:new THREE.Color('#ffd23f').multiplyScalar(1.0),transparent:true,toneMapped:false,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending}),RX_-.5,2.15,1.0,LC,-Math.PI/2);
LVHALO.userData.noOcc=true;
// ground-level pulse for the chain (travelling highlight) is done through emissive scale on each ring
const markNoOcc=(o:THREE.Object3D)=>{o.userData.noOcc=true;return o;};
const JH=Array.from({length:NV},()=>{const m=plane(3.6,3.6,new THREE.MeshBasicMaterial({map:HALOTEX,color:new THREE.Color('#ffc233').multiplyScalar(2.4),transparent:true,toneMapped:false,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending,opacity:0}),0,1.75,0,TRAIN);m.visible=false;markNoOcc(m);return m;});
// ================= GANTRY + HOARDING (brand signs) =================
const GANT=new THREE.Group();scene.add(GANT);
{for(const z of[-5.6,5.4])rbx(.5,13.2,.5,.12,std('#394466',.5),0,6.6,z,GANT);rbx(.5,.5,12.2,.1,std('#394466',.5),0,13.0,0,GANT);}
const SIGN_G=brandSign({w:7.6,h:1.9,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});SIGN_G.position.set(-.35,8.1,0);SIGN_G.rotation.y=-Math.PI/2;GANT.add(SIGN_G);
const HOARD=new THREE.Group();scene.add(HOARD);
{for(const x of[-5.6,5.6])rbx(.4,7.2,.4,.1,std('#394466',.5),x,3.6,0,HOARD);rbx(13.6,3.6,.4,.12,std('#2a2f55',.6),0,8.0,-.1,HOARD);}
const SIGN_H=brandSign({w:12.4,h:3.1,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});SIGN_H.position.set(0,8.0,.15);HOARD.add(SIGN_H);
// ================= CAST =================
const mkBean=(name:string,suit:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit,seed,hairColor:'#2a1a12',...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const MSUIT='#fbf3e0';
const MASTER=mkBean('master',MSUIT,3,{hair:undefined,headwear:'cap',hwColor:'#1c3a8a',hwTrim:'#ffd23f',paint:brandShirt(undefined,MSUIT,{scale:1.3,y:.84}),pants:'#1c2038'});
const FLAGMAN=mkBean('flagman','#ff7a1a',7,{hair:undefined,headwear:'cap',hwColor:'#ffd23f',hwTrim:'#c8420f',pants:'#1c2038'});
const PAX=[mkBean('p1','#e5457a',21,{hair:'ponytail-slim',hairColor:'#3a2418'}),mkBean('p2','#17b3a6',22,{hair:'crop',hairColor:'#1a1a1a'}),mkBean('p3','#8a4fd8',23,{hair:'bun-small',hairColor:'#6a3a1a'})];
const ST=POSES.stand.pose;
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const WAVE=(a:number)=>({rh:[.8,1.35+a,.25] as [number,number,number]});
K(MASTER,0,'neutral',{...ST});K(MASTER,1.2,'alert',{...ST,hy:-.3},10);K(MASTER,S_STAFF,'alert',{...ST,hy:-.55,lh:[-.5,.6,.5]},8);K(MASTER,T(43),'content',{...ST,hy:-.7,lh:[-.5,.7,.5],lean:.05},12);
K(MASTER,S_LOOK,'alert',{...POSES.point.pose,twist:.15,hy:.1},8);K(MASTER,S_XSAYS,'beam',{...ST,...WAVE(0),hy:.1},8);K(MASTER,S_NOTH,'proud',{...POSES.proud.pose},8);
K(MASTER,S_NIGHT,'content',{...ST,hy:-.2},10);K(MASTER,S_PASS-.1,'neutral',{...ST,hy:-.5},0);K(MASTER,S_PASS+.5,'shock',{...ST,lh:[-.9,.8,.5],rh:[.6,.9,.3],hy:-.4},6);K(MASTER,T(91),'worry',{...ST,lh:[-.5,.5,.55],rh:[.5,.5,.55],hy:-.3},8);
K(MASTER,S_WHOLE,'smile',{...ST,...WAVE(0)},8);K(MASTER,S_SAVE,'beam',{...POSES.proud.pose},8);K(MASTER,T(125),'beam',{...POSES.point.pose,twist:-.3,hy:.3},10);
K(FLAGMAN,0,'neutral',{...ST});K(FLAGMAN,S_NEXT,'alert',{...ST,rh:[.9,1.6,.3],hy:-.2},6);K(FLAGMAN,S_NEXT+.6,'shock',{...ST,rh:[.8,1.2,.3],lh:[-.7,.9,.4],hy:-.2},6);K(FLAGMAN,T(100),'alert',{...ST,rh:[.9,1.6,.3],lh:[-.9,1.3,.3],hy:-.2},6);K(FLAGMAN,T(103),'worry',{...ST,rh:[.9,1.4,.3],lh:[-.5,.6,.5]},8);
PAX.forEach((b,i)=>{K(b,0,'neutral',{...ST});K(b,2.5+i*.7,'content',{...ST,hy:.3,lh:[-.5,.6,.5]},10);K(b,9+i*.5,'alert',{...ST,hy:-.4},8);K(b,15+i*.4,'smile',{...ST,...WAVE(-.2)},8);K(b,30+i*.3,'beam',{...POSES.cheer.pose},8);});
const flagMat=(c:string)=>new THREE.MeshBasicMaterial({color:c,toneMapped:false,side:THREE.DoubleSide});
const mkFlag=(c:string)=>{const g=new THREE.Group();const pole=new THREE.Mesh(new THREE.CylinderGeometry(.045,.045,2.6,8),std('#e9e2d4',.5));pole.position.y=1.3;g.add(pole);const cl=new THREE.Mesh(new THREE.PlaneGeometry(1.5,1.0,6,2),flagMat(c));cl.position.set(.78,2.15,0);cl.userData.noInk=true;cl.layers.set(3);g.add(cl);g.visible=false;scene.add(g);return {g,cl};};
const FLAG=mkFlag('#1fae4a'),FLAG2=mkFlag('#e5232a');const FM_RED=flagMat('#e5232a'),FM_GRN=flagMat('#1fae4a');
// ================= BOARDS =================
const B={
 why:label('WHY THE X?','#c0392b',6.4,1.5),safe:label('SAFETY CHECK','#1c7a3e',7.0,1.45),
 every:label('EVERY TRAIN','#1c4f8a',6.2,1.4),last:label('LAST COACH','#1c7a3e',6.4,1.45),nothing:label('NOTHING MISSING','#1c4f8a',8.0,1.5),
 lamp:label('RED LAMP','#c0392b',6.0,1.45),lvn:label('LAST VEHICLE','#a86a00',7.2,1.45),
 n1:label('1','#c0392b',1.5,1.5),n2:label('2','#c0392b',1.5,1.5),n3:label('3','#c0392b',1.5,1.5),
 nosign:label('NO SIGN!','#c0392b',6.2,1.6),stop:label('STOP','#c0392b',4.6,1.7),check:label('CHECK','#1c4f8a',5.0,1.5),split:label('MAY HAVE SPLIT?','#a86a00',8.2,1.5),
 notdec:label('NOT DECORATION','#c0392b',8.2,1.5),whole:label('I AM WHOLE','#1c7a3e',6.8,1.6),
 save:PR.board(4.4,1.6,(c,w,h)=>{PR.frameDraw('#c0392b','#ffd23f')(c,w,h);PR.fitText(c,'SAVE',w*.6,h*.52,w*.62,h*.62,'#ffffff','#3a0805',900,.08);c.fillStyle='#ffd23f';c.beginPath();c.moveTo(w*.08,h*.18);c.lineTo(w*.24,h*.18);c.lineTo(w*.24,h*.82);c.lineTo(w*.16,h*.68);c.lineTo(w*.08,h*.82);c.closePath();c.fill();},{frame:'#2a1a12'}),
};
B.save.g.visible=false;Object.values(B).forEach(b=>scene.add(b.g));
const SPLITPIC=PR.board(7.4,2.6,(c,w,h)=>{PR.frameDraw('#26335f','#ffd23f')(c,w,h);const car=(x:number,col:string)=>{c.fillStyle=col;c.beginPath();c.roundRect(x,h*.34,w*.12,h*.3,10);c.fill();c.fillStyle='#fff';c.fillRect(x+6,h*.42,w*.12-12,h*.07);};
 car(w*.08,'#ee5a24');car(w*.21,'#2a5fe0');car(w*.34,'#2a5fe0');c.strokeStyle='#ffd23f';c.setLineDash([12,10]);c.lineWidth=8;c.beginPath();c.moveTo(w*.48,h*.5);c.lineTo(w*.72,h*.5);c.stroke();c.setLineDash([]);car(w*.78,'#2a5fe0');PR.fitText(c,'?',w*.74,h*.2,w*.1,h*.3,'#ff5a4a','#14101c',900,.1);},{frame:'#2a1a12'});SPLITPIC.g.visible=false;scene.add(SPLITPIC.g);
// ================= SPARKS (the chain snaps) =================
const FXL:any[]=[];const SNAP=S_BREAKL+.62;
FXL.push(sparks({at:F(SNAP),origin:[21-.3,1.8,0],dir:[0,1,.4],count:70,spread:1.1,speed:[3,10],life:[8,18],seed:12}));
FXL.forEach(f=>scene.add(f.group));
// ================= TRAIN STATE =================
const BSTOP=10-118.5;                       // station B: loco front at BX+10 when stopped
function trainState(t:number){
 let sR=0,sF=0,TX=0,rearVis=true,frontVis=true;
 if(t<S_CHAIN){sR=sF=.5*2.4*t*t;}
 else if(t<S_APART){sR=sF=0;}
 else if(t<S_STAFF){const u=Math.max(0,t-(S_APART+.5));sR=0;sF=.5*3.0*u*u+2.0*u;}
 else if(t<S_XSAYS){sR=sF=2+10*(t-12.9);}
 else if(t<S_NOTH){sR=sF=.5*1.1*(t-S_XSAYS)**2;}
 else if(t<S_NIGHT){sR=sF=0;}
 else if(t<S_LV){sR=sF=1+.5*1.0*(t-S_NIGHT)**2;}
 else if(t<S_PASS){sR=sF=0;}
 else if(t<S_NEXT){rearVis=false;sF=-9.75+7*(t-S_PASS);}
 else if(t<S_NOTDEC){TX=BX;const Te=S_SPLIT-.2,d=Math.max(0,Te-t);sF=BSTOP-.5*(12/(Te-S_NEXT))*d*d;sR=-160;}
 else if(t<S_SAYING){sR=sF=0;}
 else if(t<S_SAVE){sR=sF=1+.5*1.3*(t-S_SAYING)**2;}
 else if(t<S_WATCH){sR=sF=-7.4+8*(t-S_SAVE-1.68);}
 else{sR=sF=6.56+3.0*(t-S_WATCH);}
 return {sR,sF,TX,rearVis,frontVis};}
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
const sOf=(t:number)=>trainState(t).sR,sFOf=(t:number)=>trainState(t).sF;
type Spec={a:number,st:'A'|'B',pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,rel?:(t:number)=>P,relP?:(t:number)=>P,sh?:number,m?:[number,number,number],fm?:[number,number,number],pax?:boolean,hx?:number,hd?:boolean,gy?:number,gx?:number};
const rel=(k:number)=>(t:number):P=>[k*sOf(t),0,0];
const SHOTS:Spec[]=[
 /*1 hook: rear of the train pulling away, X fills the screen*/ {a:0,st:'A',pos:[[-15.6,3.0,-1.5],[-14.8,3.1,-1.3]],look:[[-6.3,3.85,.0],[-6.3,3.9,.0]],fov:[45,44],e:ease.out,dof:1,rel:rel(.7),relP:rel(.62)},
 /*2 safety check: close on the X*/ {a:S_SAFE,st:'A',pos:[[-12.5,3.5,-3.6],[-11.5,3.8,-3.0]],look:[[-6.3,3.95,0],[-6.3,3.95,0]],fov:[42,38],dof:1,rel:rel(1)},
 /*3 chain of coaches: the links run down the train*/ {a:S_CHAIN,st:'A',pos:[[-2,3.6,11],[12,3.8,11]],look:[[22,2.4,0],[36,2.4,0]],fov:[50,50],dof:1.2,hd:true,gx:60},
 /*4 a chain can break: close on the link*/ {a:S_BREAKL,st:'A',pos:[[21.4,2.55,4.4],[21.2,2.5,3.9]],look:[[21,1.8,0],[21,1.8,0]],fov:[44,38],dof:1,sh:12},
 /*5 comes apart: high three-quarter*/ {a:S_APART,st:'A',pos:[[2,8.5,12],[6,8.0,11]],look:[[22,2.4,0],[24,2.4,0]],fov:[50,50],dof:.9,sh:34,hd:true,gx:60},
 /*6 front half rolls on*/ {a:S_ROLL,st:'A',pos:[[2,3.0,10.5],[3,3.2,10.5]],look:[[19,2.7,0],[21,2.9,0]],fov:[56,54],dof:.9,sh:34,rel:(t)=>[.42*sFOf(t),0,0],relP:(t)=>[.18*sFOf(t),0,0],hd:true,gx:80},
 /*7 staff watch every train go by*/ {a:S_STAFF,st:'A',pos:[[-4.6,2.8,9.4],[-3.8,2.9,9.0]],look:[[1.4,2.7,3],[1.0,2.8,3]],fov:[46,44],dof:1.6,sh:20,m:[0,4.4,.62],hd:true,gx:80},
 /*8 looking for the end: close on the master, last coach arrives*/ {a:S_LOOK,st:'A',pos:[[2.6,2.9,8.4],[3.6,3.0,8.0]],look:[[-.8,2.6,2.4],[-1.4,2.7,2.6]],fov:[50,48],dof:1.6,sh:20,m:[0,4.4,.5],hd:true,gx:80},
 /*9 the X says: last coach, nothing is missing*/ {a:S_XSAYS,st:'A',pos:[[-24,3.4,-1.2],[-21,3.5,-1.0]],look:[[-6.3,4.4,.2],[-6.3,4.4,.2]],fov:[42,42],dof:1,rel:rel(.95),relP:rel(.85),gy:11.2,gx:10},
 /*10 nothing missing: master beside the lit X*/ {a:S_NOTH,st:'A',pos:[[-17,3.4,6.8],[-15,3.5,6.4]],look:[[-6.8,3.5,.4],[-6.8,3.6,.4]],fov:[46,44],dof:1.2,m:[-10.2,3.4,-.9]},
 /*11 night: wide, the train pulls away*/ {a:S_NIGHT,st:'A',pos:[[-20,3.4,-2.2],[-18,3.6,-1.8]],look:[[-4,3.4,0],[-4,3.3,0]],fov:[48,46],dof:1.1,rel:rel(.5),relP:rel(.4),gy:11.2},
 /*12 night: the red lamp at the rear*/ {a:S_LAMP,st:'A',pos:[[-11.2,2.1,-3.4],[-10.4,2.05,-3.0]],look:[[-6.8,1.8,-1.0],[-6.8,1.85,-1.0]],fov:[42,38],dof:.8,rel:rel(.9)},
 /*13 LV board*/ {a:S_LV,st:'A',pos:[[-10.4,2.3,3.6],[-9.4,2.25,3.2]],look:[[-6.5,1.8,.9],[-6.5,1.85,.9]],fov:[44,40],dof:.8},
 /*15 three signs*/ {a:S_THIRD,st:'A',pos:[[-16.5,3.5,-2.6],[-14.5,3.6,-2.2]],look:[[-6.5,3.2,0],[-6.5,3.2,0]],fov:[46,44],dof:1},
 /*16 a train passes without a sign*/ {a:S_PASS,st:'A',pos:[[-4,3.1,5.8],[-3,3.2,5.4]],look:[[14,3.0,.6],[16,3.0,.6]],fov:[52,50],dof:1.3,sh:26,m:[3.4,4.6,-.9],gy:11.2,gx:90},
 /*17 the next station is told to stop it*/ {a:S_NEXT,st:'B',pos:[[BX+31,3.3,3.7],[BX+28.5,3.3,3.3]],look:[[BX+7,3.6,0],[BX+7,3.6,0]],fov:[46,44],dof:1.2,sh:34,fm:[BX+19.5,3.0,1.4]},
 /*18 it may have split*/ {a:S_SPLIT,st:'B',pos:[[BX-102,3.4,-3.0],[BX-104,3.5,-2.6]],look:[[BX-210,2.6,0],[BX-210,2.6,0]],fov:[40,40],dof:2.5,sh:34},
 /*19 not decoration*/ {a:S_NOTDEC,st:'A',pos:[[-13.5,3.9,-3.4],[-11.5,4.0,-2.8]],look:[[-6.4,3.95,0],[-6.4,3.95,0]],fov:[42,40],dof:1},
 /*20 I am whole: the whole train rolls on*/ {a:S_SAYING,st:'A',pos:[[-17,3.4,-4.6],[-15.6,3.7,-4.0]],look:[[-5,3.5,0],[-5,3.5,0]],fov:[44,42],dof:1.1,rel:rel(.55),relP:rel(.4)},
 /*21 save: master beams while the train passes*/ {a:S_SAVE,st:'A',pos:[[-6,2.9,9.5],[-5.6,3.0,9.1]],look:[[2.6,3.0,2.8],[2.6,3.1,2.8]],fov:[48,46],dof:1.5,sh:22,m:[1.6,4.2,-.5],hd:true,gx:80},
 /*22 watch the last coach pass: rear view, X glows*/ {a:S_WATCH,st:'A',pos:[[-17.5,2.8,-1.6],[-16.5,3.0,-1.3]],look:[[-6.3,4.6,.2],[-6.3,4.7,.2]],fov:[46,46],dof:1,rel:rel(.85),relP:rel(.8),gy:11.4,gx:60},
];
const CUT=SHOTS.map(s=>s.a);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const t=f/30;const k=(s.e||ease.drift)(clamp((t-a)/(b-a)));const o=s.rel?s.rel(t):[0,0,0] as P;const op=s.relP?s.relP(t):o;return cam(add3(lerp3(s.pos[0],s.pos[1],k),op),add3(lerp3(s.look[0],s.look[1],k),o),lerp(s.fov[0],s.fov[1],k),s.dof??1.2);}};});
const cutFrames=CUT.map(F);
const shotAt=(t:number)=>{let i=0;for(let k=0;k<CUT.length;k++)if(t>=CUT[k])i=k;return i;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
let LOOKP=V();
const ovF=(b:{g:THREE.Group,w:number},v:boolean,t:number,t0:number,fx:number,fy:number,frac:number)=>{b.g.visible=v;if(!v)return;const q=camera.quaternion;const d=Math.max(3,camera.position.distanceTo(LOOKP)*.8);const hh=Math.tan(camera.fov*Math.PI/360)*d,ww=hh*W/H;
 const p=camera.position.clone().addScaledVector(V(0,0,-1).applyQuaternion(q),d).addScaledVector(V(1,0,0).applyQuaternion(q),fx*ww).addScaledVector(V(0,1,0).applyQuaternion(q),fy*hh);
 b.g.position.copy(p);b.g.quaternion.copy(q);b.g.scale.setScalar(frac*2*ww/(b.w+.5)*popS(t,t0));};
const atW=(b:{g:THREE.Group,w:number},v:boolean,t:number,t0:number,pos:THREE.Vector3,frac:number)=>{b.g.visible=v;if(!v)return;const d=camera.position.distanceTo(pos);const hh=Math.tan(camera.fov*Math.PI/360)*d,ww=hh*W/H;b.g.position.copy(pos);b.g.quaternion.copy(camera.quaternion);b.g.scale.setScalar(frac*2*ww/(b.w+.5)*popS(t,t0));};
const inNight=(t:number)=>win(t,S_NIGHT,S_LV)||win(t,S_THIRD,S_PASS);
function xlit(t:number){if(t<S_XSAYS)return .12;if(t<S_NIGHT)return smooth((t-S_XSAYS-.02)/.25);if(t<S_LV)return .75;if(t<S_THIRD)return .35;if(t<S_PASS)return 1;if(t<S_NOTDEC)return .6;return smooth((t-S_NOTDEC)/.3);}
function place(f:number){const t=f/30;const si=shotAt(t),sp=SHOTS[si];const st=trainState(t);const night=inNight(t);
 const onB=sp.st==='B';
 STN_A.visible=!onB;STN_B.visible=onB;DOME_D.visible=!night;DOME_N.visible=night;MOON.visible=night;
 const dome=night?DOME_N:DOME_D;dome.position.copy(camera.position);MOON.position.set(camera.position.x+120,camera.position.y+80,camera.position.z-300);
 for(const stn of[STN_A,STN_B])stn.traverse(o=>{if(o.name==='lamp'){const m=(o as THREE.Mesh).material as THREE.MeshBasicMaterial;m.color.set('#fff2c8').multiplyScalar(night?3:1.3);}});
 // train
 TRAIN.visible=true;SIDE_MAT.map=night?SIDE_N:SIDE_D;SIDE_MAT.needsUpdate=true;
 VEH.forEach((v,i)=>{const s=i>=7?st.sR:st.sF;const x=st.TX+VX(i)+s;v.g.position.set(x,0,0);v.g.visible=i>=7?st.rearVis:st.frontVis;
  v.wheels.forEach(w=>{w.rotation.z=-x/.62;});});
 // chain: travelling highlight while the camera trucks along it, hot break link
 const chainOn=win(t,S_CHAIN,S_BREAKL);
 for(let i=1;i<NV;i++){const gx=VX(i)+GAP/2;const k=chainOn?Math.max(0,1-Math.abs(gx-(14+(t-S_CHAIN)/(S_BREAKL-S_CHAIN)*40))/7):0;const m=VEH[i].ringF;if(m){(m.material as THREE.MeshStandardMaterial).emissiveIntensity=.3+1.8*k;const big=chainOn?smooth((t-S_CHAIN)/.25)*1.5:0;m.scale.setScalar(1+big+.6*k);}const rr_=VEH[i-1].ringR;if(rr_)rr_.scale.setScalar(1+(chainOn?smooth((t-S_CHAIN)/.25)*1.5:0)+.6*k);const jh=JH[i];jh.visible=chainOn&&k>.02;if(jh.visible){jh.position.set(VX(i)+GAP/2+st.sF*(i>=7?0:1),1.75,0);jh.quaternion.copy(camera.quaternion);(jh.material as THREE.MeshBasicMaterial).opacity=.95*k;jh.scale.setScalar(.9+.5*k);}}
 {const crack=t>=S_BREAKL+.58;const m=VEH[7].ringF!;m.visible=!crack;VEH[7].ringFopen!.visible=crack&&t<S_STAFF;const hot=win(t,S_BREAKL+.3,S_BREAKL+.58);(m.material as THREE.MeshStandardMaterial).emissive.set(hot?'#ff3a1a':'#ffc233');if(hot)(m.material as THREE.MeshStandardMaterial).emissiveIntensity=2.2;}
 // markers on the last coach
 {const xl=xlit(t);XMAT.color.setScalar(1+2.2*xl*(.88+.12*Math.sin(t*9)));{const bursts=[S_XSAYS+.02,S_THIRD,S_NOTDEC+.05];let burst=0;for(const b0 of bursts){const d=t-b0;if(d>=0&&d<1.0)burst=Math.max(burst,Math.exp(-d*4.2));}HALOM.opacity=Math.min(1,(.32+.7*burst)*xl*(.8+.2*Math.sin(t*9)));HALO.scale.setScalar(1+1.1*burst);HALO.visible=xl>.05;}
  const blink=t>=S_NIGHT&&t<S_PASS||t>=S_NOTDEC?(Math.floor(t*2.6)%2===0):false;LAMPM.color.set(blink?'#ff2a1a':'#4a0e0e').multiplyScalar(blink?3.2:1);LAMPHALO.visible=blink;LAMPL.intensity=blink&&night?2.2:0;
  const lvOn=win(t,S_LV,S_THIRD+1.0);LVHALO.visible=lvOn;(LVHALO.material as THREE.MeshBasicMaterial).opacity=.45+.3*Math.sin(t*8);}
 // gantry + hoarding follow the station
 GANT.position.set(st.TX+(sp.gx??26),0,0);GANT.visible=!onB;SIGN_G.position.y=sp.gy??8.1;HOARD.position.set(LOOKP.x+(sp.hx||0),0,-11.5);HOARD.visible=!onB&&!!sp.hd;
 // cast
 const mp=sp.m;MASTER.root.visible=!!mp&&!onB;
 if(mp){MASTER.root.position.set(mp[0],PY,mp[1]);MASTER.root.rotation.set(0,mp[2],0);MASTER.root.scale.setScalar(.8);}
 {const fm=sp.fm;FLAGMAN.root.visible=!!fm;if(fm){FLAGMAN.root.position.set(fm[0],PY,fm[1]);FLAGMAN.root.rotation.set(0,fm[2],0);FLAGMAN.root.scale.setScalar(.8);}}
 PAX.forEach((b,i)=>{const v=!!sp.pax||false;b.root.visible=v;if(v){b.root.position.set([8,13,18][i],PY,[6,7.4,5.6][i]);b.root.rotation.set(0,[-.4,-.7,-.3][i],0);}});
 // flags
 const redFlag=t>=S_PASS&&t<S_NEXT;FLAG.g.visible=MASTER.root.visible;FLAG.cl.material=redFlag?FM_RED:FM_GRN;
 FLAG2.g.visible=FLAGMAN.root.visible;
 // boards
 const ft=(f:number)=>f;void ft;
 ovF(B.why,t<S_SAFE&&!COVER,t,-1,0,.8,.74);
 ovF(B.safe,win(t,S_SAFE,S_CHAIN),t,S_SAFE,0,.56,.8);
 ovF(B.last,win(t,T(57),S_NOTH),t,T(57),0,.72,.66);
 ovF(B.nothing,win(t,S_NOTH,S_NIGHT),t,S_NOTH,0,.7,.86);
 ovF(B.lamp,win(t,T(65),S_LV),t,T(65),0,.72,.66);
 ovF(B.lvn,win(t,S_LVN,S_THIRD),t,S_LVN,0,.72,.76);
 {const nx=win(t,S_THIRD,S_PASS),rx=st.sR-6.45;const pj=(y:number,z:number)=>V(rx,y,z).project(camera);const a=pj(3.95,0),b=pj(2.15,-1.05),c2=pj(2.15,1.0);ovF(B.n1,nx,t,S_THIRD+.05,a.x+.5,a.y+.38,.15);ovF(B.n2,nx,t,S_THIRD+.35,b.x-.32,b.y+.2,.15);ovF(B.n3,nx,t,S_THIRD+.65,c2.x+.34,c2.y+.2,.15);}
 ovF(B.nosign,win(t,T(91),S_NEXT),t,T(91),0,.74,.7);
 ovF(B.stop,win(t,T(100),T(103)),t,T(100),0,.74,.5);
 ovF(B.check,win(t,T(103),S_SPLIT),t,T(103),0,.74,.54);
 ovF(B.split,win(t,S_SPLIT,S_NOTDEC),t,S_SPLIT,0,.82,.84);ovF(SPLITPIC,win(t,S_SPLIT,S_NOTDEC),t,S_SPLIT+.1,0,.48,.8);
 ovF(B.notdec,win(t,T(112),S_SAYING),t,T(112),0,.72,.86);
 ovF(B.whole,win(t,S_WHOLE,S_SAVE),t,S_WHOLE,0,.72,.7);
 ovF(B.save,t>=S_SAVE+.3,t,S_SAVE+.3,0,.72,.5);
 void LOOKP;
}
const OCC=new THREE.Raycaster();let OCCL:THREE.Object3D[]=[];
scene.traverse(o=>{});
const buildOcc=()=>{OCCL=[];for(const root of[TRAIN,GANT,STN_A,STN_B,MASTER.root,FLAGMAN.root,FLAG.g,FLAG2.g]){root.traverse(o=>{if((o as THREE.Mesh).isMesh&&!o.userData.noOcc)OCCL.push(o);});}};
const occluded=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);const ws:THREE.Vector3[]=[V(0,0,0),V(-w*.45,-h*.4,0),V(w*.45,-h*.4,0),V(-w*.45,h*.4,0),V(w*.45,h*.4,0)].map(p=>p.applyMatrix4(o.matrixWorld));
 for(const p of ws){const d=p.clone().sub(camera.position),L=d.length();OCC.set(camera.position,d.normalize());OCC.far=L-.15;const hit=OCC.intersectObjects(OCCL.filter(x=>{let v=true;x.traverseAncestors(a=>{if(!a.visible)v=false;});return v&&x.visible;}),false);if(hit.length)return true;}return false;};
const signBox=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);let x0=9,x1=-9,y0=9,y1=-9,behind=false;for(const [a,b] of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld).project(camera);if(p.z>1)behind=true;x0=Math.min(x0,p.x);x1=Math.max(x1,p.x);y0=Math.min(y0,p.y);y1=Math.max(y1,p.y);}return {x0,x1,y0,y1,w:(x1-x0)/2,inside:!behind&&x0>-.94&&x1<.94&&y0>-.94&&y1<.94};};
function probe(){const res:any[]=[];
 const test=(id:string,o:THREE.Object3D)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const box=new THREE.Box3().setFromObject(o);const c=box.getCenter(V());const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(camera.position).toFixed(1)});};
 test('sign-gantry',SIGN_G);test('sign-hoard',SIGN_H);if(MASTER.root.visible)test('shirt-master',MASTER.torso);
 for(const [id,o,w,h] of[['sign-gantry',SIGN_G,7.6,1.9],['sign-hoard',SIGN_H,12.4,3.1]] as [string,THREE.Object3D,number,number][]){let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)continue;const bx_=signBox(o,w,h);const r=res.find(q=>q.id===id);if(r){r.wf=+bx_.w.toFixed(2);r.inside=bx_.inside;}}
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;const sp=SHOTS[shotAt(t)];look(inNight(t)?L_NIGHT:L_DAY);
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);LOOKP=c.look;
 place(f);scene.updateMatrixWorld(true);
 if(!OCCL.length)buildOcc();SIGN_G.visible=GANT.visible&&(sp.gx??26)<60&&signBox(SIGN_G,7.6,1.9).inside&&!occluded(SIGN_G,7.6,1.9);{const hv=HOARD.visible&&signBox(SIGN_H,12.4,3.1).inside&&!occluded(SIGN_H,12.4,3.1);HOARD.visible=hv;}
 FXL.forEach(x=>x.update(f));
 // flags follow the hands
 for(const b of[MASTER,FLAGMAN])if(b.root.visible)b.setFrame(f);scene.updateMatrixWorld(true);
 {const hp=MASTER.hands[1].getWorldPosition(V());FLAG.g.position.copy(hp).add(V(.0,-.9,.0));FLAG.g.rotation.set(0,Math.atan2(camera.position.x-FLAG.g.position.x,camera.position.z-FLAG.g.position.z),-.15+.18*Math.sin(f*.25));
  const hp2=FLAGMAN.hands[1].getWorldPosition(V());FLAG2.g.position.copy(hp2).add(V(.0,-.9,.0));FLAG2.g.rotation.set(0,Math.atan2(camera.position.x-FLAG2.g.position.x,camera.position.z-FLAG2.g.position.z),-.2+.28*Math.sin(f*.5));}
 for(const b of PAX)if(b.root.visible)b.setFrame(f);
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const sh=sp.sh??18;const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==sh){Object.assign(shc,{left:-sh,right:sh,top:sh,bottom:-sh,far:90+sh});shc.updateProjectionMatrix();}
 scene.updateMatrixWorld(true);
 Ty.heads[f]=headBoxes([MASTER,FLAGMAN,...PAX].filter(b=>b.root.visible),camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
