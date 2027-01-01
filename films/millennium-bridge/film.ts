import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL,cel,outlined} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {toonRamp} from '../../engine/fx';
import * as PR from '../../engine/tprops';
import words0 from './audio/words-tight.json';
// "Why the Millennium Bridge Swayed (Crowd Feedback)" Doodle Story Tales short. Every value is a pure function of the frame number f.
// ORIGINAL stylised world: a generic slim steel footbridge (shallow side cables, two Y-piers), no logos, flags, maps or landmarks.
// Axes: x runs along the bridge (south bank x<-40, north bank x>40), z is across the deck (the sway), y up. Deck top y=7.
const F=(s:number)=>Math.round(s*30);
const END=F(39.6);
const PUNCT:Record<number,string>={3:'.',9:'.',10:',',11:'.',15:'.',25:'.',28:'.',33:'.',36:'.',39:',',42:',',50:'.',60:'.',63:'.',67:'.',69:'.',74:'.',78:',',82:'.',85:',',97:'.',101:'.',107:'.',115:'.',124:'?',127:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1',COVER=Q.get('cover')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
// ---- word starts (audio/words-tight.json)
const L2=T(10),T_UP=T(16),L3=T(26),T_CM=T(29),L4=T(34),T_WID=T(41),T_MANY=T(44),T_TIME=T(45),L5=T(51),L6=T(61),T_PUSH=T(64),T_LOOP=T(68),L7=T(70),L8=T(75),T_CLOSED=T(82),
 L9=T(83),T_FIT=T(86),T_FLUID=T(88),T_MORE=T(92),T_TUNED=T(95),L10=T(98),T_FEB=T(101),L11=T(102),T_PROB=T(107),L11B=T(108),T_NOBODY=T(113),L12=T(116),T_TELL=T(125);
const std=PR.std,bx=PR.bx;
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});
const rbx=(w:number,h:number,d:number,r:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,3,Math.min(r,w*.45,h*.45,d*.45)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
const cylm=(r:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=14)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
const plane=(w:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);b.position.set(x,y,z);b.userData.noInk=true;b.layers.set(3);p?.add(b);return b;};
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.62,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
function label2(l1:string,l2:string,bg:string,w:number,h:number,fg='#ffffff',c2='#ffd23f',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,l1,W_/2,H_*.3,W_*.86,H_*.34,fg,'#14101c',900,.09);PR.fitText(c,l2,W_/2,H_*.72,W_*.86,H_*.36,c2,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}

// ---------------- sway model ----------------
const FS=.95,CYC=1.1,VW=CYC*FS;              // stride frequency (Hz) = sway frequency; walking speed (u/s)
const DECK_Y=7,HW=2.6,NSEG=40,SEGL=2,XL=-40;
const shape=(x:number)=>{if(x>=-20&&x<=20)return Math.sin(Math.PI*(x+20)/40);if(x>20&&x<=40)return -.5*Math.sin(Math.PI*(x-20)/20);if(x<-20&&x>=-40)return -.5*Math.sin(Math.PI*(-20-x)/20);return 0;};
// peak sway at mid-span (world units; the real peak was about 7 cm, drawn big so it reads on a phone)
const A_AT=(t:number)=>{
 if(t<L2)return 2.0;
 if(t<L3)return lerp(.35,1.15,smooth((t-L2)/(L3-L2)));
 if(t<L5)return lerp(1.3,1.7,smooth((t-L3)/(L5-L3)));
 if(t<L7)return lerp(1.7,2.15,smooth((t-L5)/(L7-L5)));
 if(t<L8)return 2.1;
 if(t<L9)return .02;
 if(t<T_FLUID-.4)return 1.3;
 if(t<L10)return lerp(1.3,.12,smooth((t-T_FLUID+.4)/2.4));
 return .05;};
const SYNC=(t:number)=>t<L2?.7:t<L4?lerp(.15,.3,smooth((t-L2)/(L4-L2))):t<T_TIME+.9?lerp(.3,1,smooth((t-T_WID+.4)/(T_TIME+.9-T_WID+.4))):t<L8?1:t<T_FLUID?.9:t<L10?lerp(.9,.15,smooth((t-T_FLUID)/2.5)):.1;
const swing=(t:number)=>Math.sin(2*Math.PI*FS*t+.4);
const deckZ=(x:number,t:number)=>A_AT(t)*shape(x)*swing(t);
const deckDZ=(x:number,t:number)=>(deckZ(x+.25,t)-deckZ(x-.25,t))/.5;

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.12,.28,.54,.8,.94,1],sat:[1.3,1.42,1.22],tintS:[.014,-.006],tintM:[.006,.004],tintH:[-.002,.008],vig:[.06,.4]},bloom:.4,ink:{widthNear:6.2,widthFar:4.6,distNear:8,distFar:80}});
camera.far=700;camera.updateProjectionMatrix();
// bright opening day: warm low sun, blue-teal shadows (complementary to the coral rails and the crowd's clothes)
const L_DAY={h:['#fff0e0','#6f8cdc'] as [string,string],hi:.98,k:'#ffd6a0',ki:2.25,kp:[-6,12,12,0,0] as number[],r:'#9cc8ff',ri:.7,env:.85,bg:'#9fd4f5',lit:'#fff6ee',shade:'#8a86dc',rimc:'#ffc9a0',dir:[.3,.6,.7]};
const L_UNDER={...L_DAY,hi:1.15,ki:1.7,shade:'#7a80d8'};
// ================= SKY / WATER / BANKS =================
const skyTex=PR.tex(PR.cv(16,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#2060d4');g.addColorStop(.3,'#4aa0ee');g.addColorStop(.55,'#9ad8f6');g.addColorStop(.78,'#ffe0c0');g.addColorStop(.9,'#ffc8a0');g.addColorStop(1,'#ffd8c0');c.fillStyle=g;c.fillRect(0,0,w,h);}),[1,1]);
const DOME=new THREE.Mesh(new THREE.SphereGeometry(650,24,32),new THREE.MeshBasicMaterial({map:skyTex,side:THREE.BackSide,toneMapped:false,depthWrite:false,fog:false}));DOME.userData.noInk=true;DOME.layers.set(3);DOME.renderOrder=-10;scene.add(DOME);
scene.fog=new THREE.Fog('#ffd9c4',190,520);
// soft clouds painted on cards
const cloudTex=PR.tex(PR.cv(256,128,(c,w,h)=>{c.fillStyle='#ffffff';for(let i=0;i<7;i++){c.globalAlpha=.9;c.beginPath();c.ellipse(w*(.2+i*.1),h*(.55+.12*Math.sin(i*2)),30+rnd(i)*26,18+rnd(i+3)*14,0,0,7);c.fill();}}));
for(let i=0;i<9;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(90+rnd(i)*60,40),new THREE.MeshBasicMaterial({map:cloudTex,transparent:true,opacity:.85,depthWrite:false,toneMapped:false,fog:false}));m.position.set(-300+i*80,110+rnd(i+2)*60,-340+rnd(i+4)*120);m.rotation.y=.25;m.userData.noInk=true;m.layers.set(3);scene.add(m);}
const rippleTex=PR.tex(PR.cv(512,512,(c,w,h)=>{c.fillStyle='#ffffff';c.fillRect(0,0,w,h);c.strokeStyle='rgba(255,255,255,.0)';for(let i=0;i<64;i++){c.fillStyle=`rgba(${60+rnd(i)*40|0},${170+rnd(i+1)*40|0},${200+rnd(i+2)*30|0},.2)`;c.beginPath();c.ellipse(rnd(i+3)*w,rnd(i+4)*h,40+rnd(i+5)*80,5+rnd(i+6)*10,0,0,7);c.fill();}
 c.strokeStyle='rgba(255,255,255,.55)';c.lineWidth=3;for(let i=0;i<46;i++){const x=rnd(i+7)*w,y=rnd(i+8)*h,r=24+rnd(i+9)*50;c.beginPath();c.arc(x,y,r,.2,2.2);c.stroke();}}),[6,32]);
const WATER=new THREE.Mesh(new THREE.PlaneGeometry(84,760),new THREE.MeshStandardMaterial({color:'#17b4bf',map:rippleTex,roughness:.45,metalness:.1,emissive:'#0a6f86',emissiveIntensity:.35}));WATER.rotation.x=-Math.PI/2;WATER.position.set(0,1,0);WATER.receiveShadow=true;WATER.userData.noInk=true;scene.add(WATER);
const PLAZA_Y=DECK_Y-.08;const STONE=std('#e9d3b3',.9),STONE2=std('#d6b894',.9);
for(const s of[-1,1]){ // embankment + plaza
 rbx(100,7.2,780,.2,STONE2,s*92,3.1,0,scene);                                  // body below the plaza
 const top=new THREE.Mesh(new THREE.PlaneGeometry(100,780),new THREE.MeshStandardMaterial({color:'#f2dcc0',roughness:.95,map:PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#ffffff';c.fillRect(0,0,w,h);c.strokeStyle='rgba(150,110,80,.28)';c.lineWidth=3;for(let i=0;i<=8;i++){c.beginPath();c.moveTo(i*w/8,0);c.lineTo(i*w/8,h);c.stroke();c.beginPath();c.moveTo(0,i*h/8);c.lineTo(w,i*h/8);c.stroke();}}),[16,160])}));top.rotation.x=-Math.PI/2;top.position.set(s*92,PLAZA_Y+.02,0);top.receiveShadow=true;top.userData.noInk=true;scene.add(top);
 rbx(1.6,1.2,780,.3,std('#fff0dc',.8),s*41.2,PLAZA_Y+.5,0,scene);              // quay edge
 for(let k=0;k<26;k++){const z=-300+k*24+(s>0?8:0);const lp=new THREE.Group();cylm(.18,6,std('#2c3d6e',.5),0,3,0,lp,8);const hd=noInk(new THREE.Mesh(new THREE.SphereGeometry(.55,12,8),flat('#fff2c8',2.2)));hd.position.y=6.3;lp.add(hd);lp.position.set(s*44,PLAZA_Y,z);scene.add(lp);}
}
// generic city blocks (pastel, windows, no landmarks)
const winTex=(col:string,n:number)=>PR.tex(PR.cv(128,256,(c,w,h)=>{c.fillStyle='#ffffff';c.fillRect(0,0,w,h);for(let y=0;y<n;y++)for(let x=0;x<4;x++){c.fillStyle=(x+y*3)%5===0?'#ffd978':'#3e7fb8';c.beginPath();c.roundRect(10+x*30,10+y*(236/n),20,(236/n)*.58,4);c.fill();}}),[1,1]);
const BC=['#ffb89a','#ffd68a','#f4a0b0','#fff0c8','#ffa66e','#b8e0d0','#f8c8a0','#e8b0d0'];
const BW=[winTex('',6),winTex('',8),winTex('',5)];
for(let i=0;i<120;i++){const s=i%2?1:-1;const x=s*(52+rnd(i*3+1)*86),z=-380+rnd(i*7+2)*760,w=10+rnd(i*5+3)*14,d=10+rnd(i*5+4)*14,h=9+rnd(i*3+5)*26;
 if(Math.abs(z)<17&&Math.abs(x)<90)continue;
 const m=new THREE.MeshStandardMaterial({color:BC[i%BC.length],roughness:.85,map:BW[i%3]});(m.map as THREE.Texture).repeat.set(Math.max(1,Math.round(w/8)),Math.max(1,Math.round(h/12)));
 const b=rbx(w,h,d,.3,m,x,PLAZA_Y+h/2,z,scene);b.userData.bld=1;
 rbx(w+.6,.6,d+.6,.2,std('#fff0e0',.8),x,PLAZA_Y+h+.2,z,scene);}
// round candy trees along the plaza
for(let i=0;i<46;i++){const s=i%2?1:-1;const x=s*(46+rnd(i+31)*18),z=-300+rnd(i*5+9)*600;if(Math.abs(z)<9&&Math.abs(x)<70)continue;const g=new THREE.Group();cylm(.3,2.2,std('#7a4a2a',.9),0,1.1,0,g,8);const m=new THREE.Mesh(new THREE.SphereGeometry(1.9,14,10),std(['#25b86a','#7ed321','#ff8aa8','#ffb400'][i%4],.85,0,.08));m.position.y=3.6;m.castShadow=true;g.add(m);g.position.set(x,PLAZA_Y,z);scene.add(g);}

// ================= THE BRIDGE =================
const BR=new THREE.Group();scene.add(BR);
const deckTex=PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#e6d9c2';c.fillRect(0,0,w,h);c.fillStyle='rgba(120,90,60,.22)';for(let i=0;i<8;i++)c.fillRect(0,i*h/8,w,3);c.fillStyle='rgba(255,210,60,.65)';c.fillRect(w*.485,0,w*.03,h);}),[1,1]);
const deckTop=new THREE.MeshStandardMaterial({color:'#ffffff',map:deckTex,roughness:.85});
const SEG:THREE.Group[]=[];
const railCol=std('#ff6a3d',.45,.1,.06),postCol=std('#2c3d6e',.5,.3),beamCol=std('#cfe0f4',.4,.4),underCol=std('#2c3d6e',.5,.3);
for(let i=0;i<NSEG;i++){const g=new THREE.Group();
 const slab=rbx(SEGL+.04,.34,2*HW,.05,std('#c9d4e6',.5,.3),0,-.17,0,g);void slab;
 const top=new THREE.Mesh(new THREE.PlaneGeometry(SEGL+.02,2*HW-.2),deckTop);top.rotation.x=-Math.PI/2;top.position.y=.01;top.receiveShadow=true;top.userData.noInk=true;g.add(top);
 for(const s of[-1,1]){rbx(SEGL+.04,.5,.5,.12,beamCol,0,-.28,s*(HW-.05),g);rbx(SEGL+.02,.14,.14,.05,railCol,0,1.72,s*(HW+.12),g);rbx(.14,1.7,.14,.04,postCol,-SEGL/2+.2,.85,s*(HW+.12),g);rbx(.14,1.7,.14,.04,postCol,SEGL/2-.2,.85,s*(HW+.12),g);rbx(SEGL,.08,.08,.03,railCol,0,.95,s*(HW+.12),g);}
 rbx(.5,.3,2*HW+1.2,.06,underCol,0,-.56,0,g);
 g.position.set(XL+SEGL/2+i*SEGL,DECK_Y,0);BR.add(g);SEG.push(g);}
// shallow side cables (they dip BELOW the deck at mid-span) + two Y-piers
const cableY=(x:number)=>{const a=Math.abs(x);if(a<=20){const u=a/20;return lerp(4.3,11.2,u*u);}const u=(a-20)/20;return lerp(11.2,6.6,u)-2.2*4*u*(1-u);};
const CB=std('#fff3d8',.4,.3,.12);
for(const s of[-1,1]){const pts:THREE.Vector3[]=[];for(let x=-40;x<=40;x+=2)pts.push(V(x,cableY(x),s*(HW+2.1)));const tube=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),120,.17,8,false),CB);tube.castShadow=true;BR.add(tube);
 for(const x of[-40,40])rbx(1.6,1.6,1.6,.3,STONE,x,PLAZA_Y-.6,s*(HW+2.1),BR);}
const OUT:{l:ReturnType<typeof PR.link>,i:number,s:number}[]=[];
for(let i=1;i<NSEG;i+=2)for(const s of[-1,1]){const l=PR.link(.07,CB,BR);OUT.push({l,i,s});}
for(const px of[-20,20]){for(const s of[-1,1]){const leg=rbx(1.3,14,1.5,.35,std('#2c3d6e',.5,.3),px,5.4,s*(HW+2.1),BR);leg.rotation.x=s*.04;}
 rbx(1.4,.7,2*(HW+2.1)+1.4,.25,std('#2c3d6e',.5,.3),px,11.5,0,BR);
 rbx(3.4,2.4,2*(HW+2.1)+4,.4,STONE,px,1.2,0,BR);}
// ---- the gate at the south bank + brand banner on a scaffold facing the river approach
const GATE=new THREE.Group();scene.add(GATE);
for(const s of[-1,1])rbx(.7,9,.7,.2,std('#2c3d6e',.5,.3),-41.5,DECK_Y+4.5,s*(HW+.9),GATE);
const GATEBAR=rbx(.8,.9,2*(HW+.9)+.7,.2,std('#ff6a3d',.5,.1,.06),-41.5,DECK_Y+9,0,GATE);void GATEBAR;
const OPEN=label2('OPENING DAY','JUNE 2000','#1c4f8a',8.2,2.8);OPEN.g.visible=true;OPEN.g.rotation.y=-Math.PI/2;OPEN.g.position.set(-41.9,DECK_Y+11.3,0);GATE.add(OPEN.g);
// barrier leaves (swing shut across the deck two days after opening)
const BARR=[-1,1].map(s=>{const g=new THREE.Group();g.position.set(-39.2,DECK_Y,s*(HW+.15));rbx(.34,2.0,.34,.1,std('#2c3d6e',.5,.3),0,1.0,0,g);const arm=new THREE.Group();g.add(arm);
 const BL=(HW+.15)/4;for(let k=0;k<4;k++)rbx(.24,.5,BL-.02,.05,std(k%2?'#ff3a2f':'#ffffff',.6),0,1.45,-s*(BL*(k+.5)),arm);
 (g as any).arm=arm;scene.add(g);return g;});
// ---- brand banner (river approach, faces -z) and the brand sign hung on the barrier
const SIGN_B=brandSign({w:6.2,h:1.7,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});SIGN_B.position.set(-41.3,DECK_Y+7.0,0);SIGN_B.rotation.y=-Math.PI/2;scene.add(SIGN_B);
const SIGN_G=brandSign({w:6.2,h:1.7,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});SIGN_G.position.set(-39.6,DECK_Y+4.9,0);SIGN_G.rotation.y=-Math.PI/2;SIGN_G.visible=false;scene.add(SIGN_G);
for(const s of[-1,1])rbx(.3,5.9,.3,.1,std('#2c3d6e',.5,.3),-39.7,DECK_Y+2.95,s*3.4,scene);
const SIGN_E=brandSign({w:12,h:3.3,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});
const FINALSET=new THREE.Group();scene.add(FINALSET);FINALSET.visible=false;
// ================= UNDER-DECK GEAR (fluid dampers, tuned-mass weights, work platform) =================
const DAMPCOL=std('#2f8cff',.35,.4,.18),RODCOL=std('#e8eef6',.2,.9);
type Damp={g:THREE.Group,rod:THREE.Mesh,seg:number,s:number,t0:number};
const DAMPS:Damp[]=[];
for(let k=0;k<37;k++){const seg=Math.min(NSEG-2,Math.max(1,Math.round(1+k*(NSEG-3)/36)));const s=k%2?1:-1;const g=new THREE.Group();
 const body=cylm(.17,1.5,DAMPCOL,0,0,0,g,12);body.rotation.z=Math.PI/2;const rod=cylm(.07,1.3,RODCOL,.8,0,0,g,8);rod.rotation.z=Math.PI/2;rbx(.28,.3,.3,.06,std('#2c3d6e',.5,.3),-.82,0,0,g);rbx(.28,.3,.3,.06,std('#2c3d6e',.5,.3),1.55,0,0,g);
 g.rotation.y=s*.55;g.visible=false;SEG[seg].add(g);g.position.set(0,-.55,s*(HW*.5));DAMPS.push({g,rod,seg,s,t0:T_FLUID+.1+k*.075});}
type Tmd={g:THREE.Group,blk:THREE.Group,seg:number,t0:number,ph:number};
const TMDS:Tmd[]=[];
for(let k=0;k<30;k++){const seg=Math.min(NSEG-1,Math.round(.5+k*(NSEG-1)/30));const g=new THREE.Group();
 rbx(.2,.7,.2,.06,std('#2c3d6e',.5,.3),0,-.3,0,g);const blk=new THREE.Group();g.add(blk);rbx(.9,.7,.9,.15,std('#ff8a1f',.5,.2,.1),0,-1.3,0,blk);rbx(.7,.18,.7,.06,std('#ffd23f',.5,.2,.12),0,-.88,0,blk);
 for(let q=0;q<5;q++)rbx(.08,.12,.5*(q%2?1:-1)*.0+.4,.03,std('#cfd6e4',.3,.9),(q%2?.18:-.18)*1,-.5-q*.0,0,blk).position.y=-.62-q*.0;
 g.visible=false;SEG[seg].add(g);g.position.set(((k%3)-1)*.5,-.7,(k%2?1:-1)*(HW*.55));TMDS.push({g,blk,seg,t0:T_TUNED-.05+k*.05,ph:k});}
const BARGE=new THREE.Group();scene.add(BARGE);BARGE.visible=false;
rbx(8.4,.95,4.0,.25,std('#ffd23f',.55,.1,.05),0,0,0,BARGE);rbx(8.5,.18,4.1,.08,std('#2c3d6e',.6,.3),0,.52,0,BARGE);
for(const sx of[-1,1])cylm(.09,1.0,std('#ff6a3d',.5,.2),sx*3.9,1.0,1.8,BARGE,8);for(const sx of[-1,1])cylm(.09,1.0,std('#ff6a3d',.5,.2),sx*3.9,1.0,-1.8,BARGE,8);
rbx(7.9,.1,.1,.03,std('#ff6a3d',.5,.2),0,1.5,1.8,BARGE);rbx(7.9,.1,.1,.03,std('#ff6a3d',.5,.2),0,1.5,-1.8,BARGE);
const SPARE=new THREE.Group();{const g=SPARE;const body=cylm(.17,1.5,DAMPCOL,0,0,0,g,12);body.rotation.z=Math.PI/2;const rod=cylm(.07,1.2,RODCOL,.75,0,0,g,8);rod.rotation.z=Math.PI/2;g.position.set(-2.4,.9,0);g.scale.setScalar(1.1);BARGE.add(g);}
// ================= MINI CROWD (instanced beans, far and mid distance) =================
const NCROWD=440,LANES=[-2.1,-1.05,0,1.05,2.1];const X0=-70,XCYC=150;
const PAL=['#ff5a3c','#ffb400','#14c2a3','#3a7bff','#ff4d9a','#8a5cf5','#7ed321','#ff8a1f','#00b5ff','#e83a3a','#f5d90a','#1fb26b'];
type Mem={lane:number,p:number,off:number,col:number,cap:number,sc:number,scat:number};
const MEM:Mem[]=[];
for(let l=0;l<5;l++){const n=NCROWD/5;for(let i=0;i<n;i++){const j=MEM.length;MEM.push({lane:l,p:(i+ (l%2?.5:.15)+rnd(j+1)*.3)*XCYC/n,off:rnd(j*3+2),col:Math.floor(rnd(j*5+3)*PAL.length),cap:rnd(j*7+4)<.45?1:0,sc:.94+rnd(j*11+5)*.14,scat:(rnd(j*13+6)-.5)});}}
const memX=(m:Mem,t:number)=>X0+(((m.p+VW*t)%XCYC)+XCYC)%XCYC;
const plazaK=(x:number)=>x<-40?smooth((-40-x)/12):x>40?smooth((x-40)/12):0;
const memZ=(m:Mem,x:number,t:number)=>LANES[m.lane]+(x>=-40&&x<=40?deckZ(x,t):(x<-40?deckZ(-40,t):deckZ(40,t)))+m.scat*5*plazaK(x)+m.scat*.2*(1-plazaK(x));
const bodyG=new THREE.CapsuleGeometry(.36,.95,4,10),headG=new THREE.SphereGeometry(.55,14,10),legG=new THREE.CapsuleGeometry(.075,1.15,3,6),capG=new THREE.SphereGeometry(.585,12,6,0,Math.PI*2,0,Math.PI*.42);
const eyeG=(()=>{const a=new THREE.SphereGeometry(.07,6,5);a.scale(1,1.4,.6);const b=a.clone();a.translate(-.2,.04,.5);b.translate(.2,.04,.5);return mergeGeometries([a,b])!;})();
const tm=(c:string)=>new THREE.MeshToonMaterial({color:c,gradientMap:toonRamp()});
const iBody=new THREE.InstancedMesh(bodyG,tm('#ffffff'),NCROWD),iHead=new THREE.InstancedMesh(headG,tm('#fff6e6'),NCROWD),iEyes=new THREE.InstancedMesh(eyeG,new THREE.MeshBasicMaterial({color:'#20142a'}),NCROWD),
 iLegL=new THREE.InstancedMesh(legG,tm('#2a2a4a'),NCROWD),iLegR=new THREE.InstancedMesh(legG,tm('#2a2a4a'),NCROWD),iCap=new THREE.InstancedMesh(capG,tm('#ffffff'),NCROWD);
const col=new THREE.Color();MEM.forEach((m,i)=>{col.set(PAL[m.col]);iBody.setColorAt(i,col);col.set(PAL[(m.col+5)%PAL.length]);iCap.setColorAt(i,col);});
for(const im of[iBody,iHead,iEyes,iLegL,iLegR,iCap]){im.frustumCulled=false;im.castShadow=im!==iEyes;im.receiveShadow=false;scene.add(im);}
iEyes.userData.noInk=true;
const HID=new THREE.Matrix4().makeScale(0,0,0);
const _m=new THREE.Matrix4(),_r=new THREE.Matrix4(),_q=new THREE.Quaternion(),_e=new THREE.Euler(),_p=new THREE.Vector3(),_s=new THREE.Vector3(),_o=new THREE.Matrix4();
const put=(im:THREE.InstancedMesh,i:number,root:THREE.Matrix4,lx:number,ly:number,lz:number,rx=0,sc=1)=>{_q.setFromEuler(_e.set(rx,0,0));_o.compose(_p.set(lx,ly,lz),_q,_s.set(sc,sc,sc));_m.multiplyMatrices(root,_o);im.setMatrixAt(i,_m);};
let PROMO:Set<number>=new Set();
const poseOf=(m:Mem,j:number,t:number)=>{const x=memX(m,t);const z=memZ(m,x,t);const s=SYNC(t);const ph=FS*t+m.off*(1-s);return {x,z,ph};};
const rollAt=(t:number)=>{const a=A_AT(t);return .24*Math.min(1,a/1.1)*Math.cos(2*Math.PI*FS*t+.4);};
function updateMinis(t:number,on:boolean,clr:[number,number]|null=null){const roll=rollAt(t),yaw=Math.PI/2;
 MEM.forEach((m,i)=>{if(!on||PROMO.has(i)){for(const im of[iBody,iHead,iEyes,iLegL,iLegR,iCap])im.setMatrixAt(i,HID);return;}
  const {x,z,ph}=poseOf(m,i,t);if(x>85||(clr&&x>clr[0]&&x<clr[1])||(Math.hypot(x-camera.position.x,DECK_Y+1.7-camera.position.y,z-camera.position.z)<5.5)){for(const im of[iBody,iHead,iEyes,iLegL,iLegR,iCap])im.setMatrixAt(i,HID);return;}
  const bob=-.07*(.5+.5*Math.cos(ph*4*Math.PI));_p.set(x,DECK_Y+bob,z);_q.setFromEuler(_e.set(roll,yaw,0));_r.compose(_p,_q,_s.set(1,1,1));
  const sw=Math.sin(ph*2*Math.PI)*.5;
  put(iBody,i,_r,0,2.15,0,.05,m.sc);put(iHead,i,_r,0,3.2*m.sc,0,0,m.sc);put(iEyes,i,_r,0,3.2*m.sc,0,0,m.sc);if(m.cap)put(iCap,i,_r,0,3.25*m.sc,-.02,-.2,m.sc);else iCap.setMatrixAt(i,HID);
  put(iLegL,i,_r,-.13,1.45-.55,Math.sin(sw)*.55,-sw*.0+sw*0,1);put(iLegR,i,_r,.13,1.45-.55,-Math.sin(sw)*.55,0,1);
  // tilt legs about the hip by swinging their centres (cheap, reads at distance)
  const lq=new THREE.Quaternion().setFromEuler(new THREE.Euler(-sw*.9,0,0));_o.compose(_p.set(-.13,1.0,Math.sin(sw)*.5),lq,_s.set(1,1,1));_m.multiplyMatrices(_r,_o);iLegL.setMatrixAt(i,_m);
  const rq=new THREE.Quaternion().setFromEuler(new THREE.Euler(sw*.9,0,0));_o.compose(_p.set(.13,1.0,-Math.sin(sw)*.5),rq,_s.set(1,1,1));_m.multiplyMatrices(_r,_o);iLegR.setMatrixAt(i,_m);});
 for(const im of[iBody,iHead,iEyes,iLegL,iLegR,iCap])im.instanceMatrix.needsUpdate=true;}
// ================= FULL BEANS (crowd near the camera + cast) =================
const mkBean=(name:string,suit:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit,seed,hairColor:'#2a1a12',...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const HAIR=['slick','crop','bun-small','ponytail-slim'];const HEADW=['cap','beanie','bandana','flatcap'];
const NPOOL=30;
const POOL:Bean[]=[];
for(let k=0;k<NPOOL;k++){const h=k%3===0?{headwear:HEADW[(k/3|0)%4],hwColor:PAL[(k+4)%PAL.length],hwTrim:PAL[(k+7)%PAL.length],hwBrim:'#20142a',hwPattern:'#ffffff'}:{hair:HAIR[k%4],hairColor:['#2a1a12','#6a3a1a','#c79a3a','#20142a','#8a2a2a'][k%5]};
 POOL.push(mkBean('c'+k,PAL[k%PAL.length],k+11,{...h,pants:['#2a2a4a','#3a2a3a','#1c3a4a'][k%3]} as any));}
const HSUIT='#2f63e6';
const HERO=mkBean('hero',HSUIT,3,{hair:'slick',hairColor:'#3a2418',paint:brandShirt(undefined,HSUIT,{scale:1.3,y:.84}),pants:'#1c2038'});
const VEST=(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#fff6d8';c.fillRect(w*.3,h*.18,w*.05,h*.7);c.fillRect(w*.65,h*.18,w*.05,h*.7);c.fillRect(0,h*.62,w,h*.05);};
const ENG=mkBean('eng','#ffb400',31,{hair:'crop',hairColor:'#20142a',glasses:true,pants:'#2a2a4a',paint:VEST});
ENG.head.add((PR as any).hardHat('#ffd23f'));
const ENG2=mkBean('eng2','#ff8a1f',41,{hair:'bun-small',hairColor:'#8a2a2a',pants:'#2a2a4a',paint:VEST});
ENG2.head.add((PR as any).hardHat('#ff5a3c'));
const BEANS=[...POOL,HERO,ENG,ENG2];
const ROWB=[HERO,POOL[25],POOL[26],POOL[27],POOL[28]],ROWZ=[0,-2.1,-1.05,1.05,2.1],ROWOFF=[.55,0,.27,.8,.42];
const ST=POSES.stand.pose;
const FACE_MIX=['worry','alert','worry','shock','smile','alert','worry','grin','shock','content'];
const K=(b:Bean,t:number,face:string|null,pose:Partial<import('../../engine/character').Pose>|null,d=0)=>{if(face)b.say({f:F(t),face,snap:true} as any);if(pose)b.say({f:F(t),d:d||undefined,snap:d===0,pose} as any);};
POOL.forEach((b,k)=>{const f0=FACE_MIX[k%FACE_MIX.length];const arms=k%4;const A=arms===0?[[-.9,.85,.2],[.9,.85,.2]]:arms===1?[[-.8,.55,.35],[.8,.55,.35]]:arms===2?[[-.95,.95,.12],[.7,.45,.4]]:[[-.7,.45,.4],[.95,.95,.12]];
 K(b,0,f0,{...ST,lh:A[0],rh:A[1]});K(b,L5,k%3?'worry':'alert',{...ST,lh:A[0],rh:A[1]});K(b,L8,'neutral',{...ST,lh:[-.3,-.28,.06],rh:[.3,-.28,.06]},8);K(b,L9,'alert',{...ST,lh:[-.8,.7,.3],rh:[.8,.7,.3]},8);
 K(b,L10,'smile',{...ST,lh:[-.5,.2,.3],rh:[.5,.2,.3]},8);K(b,L11,'content',null);});
K(HERO,0,'worry',{...ST,lh:[-.9,.85,.2],rh:[.9,.85,.2]});K(HERO,L5,'alert',{...ST,lh:[-.8,.6,.3],rh:[.8,.6,.3]},8);K(HERO,L8,'shock',{...ST,lh:[-.3,-.28,.06],rh:[.3,-.28,.06]},8);K(HERO,T_CLOSED,'worry',null);
K(HERO,L10,'smile',{...ST,lh:[-.5,.3,.3],rh:[.5,.3,.3]},8);K(HERO,L12-.1,'beam',{...POSES.point.pose,hy:.1,twist:-.3},0);K(HERO,T_TELL-.1,'beam',{...POSES.cheer.pose},6);
const HOLD={rh:[.45,.62,.62] as [number,number,number],lh:[-.4,.2,.3] as [number,number,number]};
K(ENG,0,'alert',{...ST,...HOLD});K(ENG,L7-.5,'worry',{...ST,lh:[-.8,.7,.5],rh:[.4,.9,.5],hy:.2},6);K(ENG,L7+.7,'shock',{...ST,lh:[-.9,.85,.5],rh:[.7,1.0,.4],hy:-.2},8);
K(ENG,L8,'alert',{...ST,...HOLD},8);K(ENG,L9,'alert',{...ST,rh:[.9,.9,.5],lh:[-.4,.2,.3]},8);K(ENG,T_FIT,'strain',{...ST,rh:[.7,1.05,.6],lh:[-.7,1.0,.55]},8);K(ENG,T_MORE,'content',{...ST,rh:[.5,.9,.6],lh:[-.5,.9,.6],hy:.3},8);
K(ENG,L10,'smile',{...ST,...HOLD},8);K(ENG,L11,'content',{...ST,...HOLD},8);K(ENG,L11B,'think',{...POSES.thinkChin.pose},8);K(ENG,T_NOBODY,'shame',{...ST,rh:[.5,.6,.5],lh:[-.5,.6,.5]},8);K(ENG,L12,'smile',{...ST,rh:[.9,1.0,.45],lh:[-.4,.2,.3]},8);
K(ENG2,0,'alert',{...ST,...HOLD});K(ENG2,T_FIT,'strain',{...ST,rh:[.7,1.05,.6],lh:[-.7,1.0,.55]},8);K(ENG2,T_MORE,'content',{...ST,rh:[.6,.9,.5],lh:[-.6,.9,.5]},8);K(ENG2,L11,'content',{...ST,...HOLD},8);
// ================= FOOTFALL LIGHTS, ARROWS, GAUGE =================
const FOOT=Array.from({length:60},()=>{const m=noInk(new THREE.Mesh(new THREE.CircleGeometry(.36,18),flat('#ffd23f',1.8)));m.rotation.x=-Math.PI/2;m.visible=false;scene.add(m);return m;});
const PUSHA=Array.from({length:8},()=>{const a=PR.arrow3(2.0,'#ff8a1f',.14,1.7);a.visible=false;scene.add(a);return a;});
const WIDEA=Array.from({length:5},()=>{const a=new THREE.Group();const l=PR.arrow3(.8,'#4ad8ff',.08,1.8),r=PR.arrow3(.8,'#4ad8ff',.08,1.8);l.rotation.x=Math.PI/2;r.rotation.x=-Math.PI/2;a.add(l,r);a.visible=false;scene.add(a);return a;});
const SWAYA=new THREE.Group();{const l=PR.arrow3(4.2,'#4ad8ff',.2,1.8),r=PR.arrow3(4.2,'#4ad8ff',.2,1.8);l.rotation.x=Math.PI/2;r.rotation.x=-Math.PI/2;SWAYA.add(l,r);SWAYA.visible=false;scene.add(SWAYA);}
const GAUGE=new THREE.Group();scene.add(GAUGE);GAUGE.visible=false;
const RULE_Y=11.9;
const RULER=PR.board(5.0,1.1,(c,w,h)=>{c.fillStyle='#fff6d8';c.fillRect(0,0,w,h);c.strokeStyle='#14101c';c.lineWidth=h*.03;c.strokeRect(0,0,w,h);for(let i=0;i<=7;i++){const x=w*.06+i*(w*.88/7);c.fillStyle='#14101c';c.fillRect(x-4,h*.1,8,h*.4);PR.fitText(c,String(i),x,h*.78,w*.08,h*.3,'#14101c','#fff6d8',900,.05);}PR.fitText(c,'CM',w*.5,h*.3,w*.14,h*.2,'#c0392b','#fff6d8',900,.05);},{frame:'#2a1a12'});
RULER.g.position.set(0,RULE_Y+.6,0);RULER.g.rotation.y=Math.PI/2;GAUGE.add(RULER.g);
for(const s of[-1,1])cylm(.17,13,std('#2c3d6e',.5,.3),0,7.5,s*3.1,GAUGE,10);
const PTR={pole:PR.link(.09,std('#ff3a2f',.5,.2,.2),GAUGE),arm:PR.link(.08,std('#ff3a2f',.5,.2,.2),GAUGE),tip:noInk(new THREE.Mesh(new THREE.ConeGeometry(.3,.7,3),flat('#ff3a2f',1.7)))};GAUGE.add(PTR.tip);
// ================= BOARDS =================
const B={
 side:label('SIDEWAYS','#1c4f8a',7.4,1.6),cm:label2('7 CM','MOST','#c0392b',6.2,2.6),
 wider:label('STEP WIDER','#1c7a3e',7.6,1.6),same:label('SAME STEP','#a86a00',7.6,1.6),push:label('PUSH','#c0392b',5.4,1.7),
 plan:label2('NOT IN','THE PLAN','#c0392b',6.6,2.5),
 day2:label2('2 DAYS','AFTER OPENING','#1c4f8a',7.6,2.4),
 test:label('CROWD TEST','#1c4f8a',8.4,1.7),fluid:label2('FLUID DAMPERS','37','#1c4f8a',8.2,2.8),tuned:label2('TUNED MASS DAMPERS','50+','#a86a00',9.6,2.8),
 feb:label2('REOPENED','FEB 2002','#1c7a3e',7.2,2.5),steel:label2('STEEL','FINE','#1c7a3e',6.2,2.5),
};
const onTop=(g:THREE.Object3D)=>{g.traverse(o=>{const m=(o as THREE.Mesh).material as any;if(m){for(const mm of Array.isArray(m)?m:[m])mm.depthTest=false;(o as any).renderOrder=40;}});};
Object.values(B).forEach(b=>{b.g.visible=false;scene.add(b.g);onTop(b.g);});
const dyn=(w:number,h:number,fn:(v:number)=>(c:CanvasRenderingContext2D,W_:number,H_:number)=>void,px=1024,ontop=false)=>{const b=PR.board(w,h,fn(0),{frame:'#2a1a12',px});b.g.visible=false;scene.add(b.g);if(ontop)onTop(b.g);let k=-1;return {...b,upd:(v:number)=>{if(v!==k){k=v;b.redraw(fn(v));}}};};
// the feedback loop: SWAY -> STEP IN TIME -> PUSH -> SWAY MORE (nodes light as they are spoken)
const LOOP=dyn(7,7,(v)=>(c,w,h)=>{c.fillStyle='#14203f';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.012;c.strokeRect(h*.02,h*.02,w-h*.04,h-h*.04);
 const cx=w/2,cy=h*.52,R=h*.27;const nodes=[['SWAY',0,'#3a8dff',.26],['STEP IN TIME',1,'#ffb400',.3],['PUSH',2,'#ff5a3c',.26],['SWAY MORE',3,'#e83a8a',.3]] as [string,number,string,number][];
 const ang=(i:number)=>-Math.PI/2+i*Math.PI/2;
 for(let i=0;i<4;i++){const a0=ang(i)+.62,a1=ang(i+1)-.62;const on=v>=i+1.5;c.strokeStyle=on?'#ffd23f':'#4a5a8a';c.lineWidth=h*.03;c.beginPath();c.arc(cx,cy,R,a0,a1);c.stroke();const hx=cx+Math.cos(a1)*R,hy=cy+Math.sin(a1)*R,tx=-Math.sin(a1),ty=Math.cos(a1);c.fillStyle=c.strokeStyle;c.beginPath();c.moveTo(hx+tx*h*.05,hy+ty*h*.05);c.lineTo(hx-ty*h*.04,hy+tx*h*.04);c.lineTo(hx+ty*h*.04,hy-tx*h*.04);c.closePath();c.fill();}
 nodes.forEach(([t,i,colr,bwf])=>{const on=v>=i+1;const x=cx+Math.cos(ang(i))*R*(i%2?1:1),y=cy+Math.sin(ang(i))*R*(i%2?1:1.18);const bw=w*bwf*(t.length>8?1.0:1),bh=h*.12;c.globalAlpha=on?1:.38;c.fillStyle=colr;c.beginPath();c.roundRect(x-bw/2,y-bh/2,bw,bh,bh*.3);c.fill();c.lineWidth=h*.012;c.strokeStyle=on?'#ffffff':'#14203f';c.stroke();c.globalAlpha=1;PR.fitText(c,t,x,y,bw*.9,bh*.62,'#ffffff','#14101c',900,.1);});
 if(v>=5){PR.fitText(c,'A LOOP',cx,cy,w*.17,h*.07,'#ffd23f','#14101c',900,.1);}},1024,true);
const COUNT=dyn(8.4,2.8,(v)=>(c,w,h)=>{PR.frameDraw('#c0392b','#ffd23f')(c,w,h);PR.fitText(c,'UP TO',w*.5,h*.26,w*.5,h*.26,'#ffffff','#14101c',900,.09);PR.fitText(c,v.toLocaleString('en-US'),w*.5,h*.68,w*.74,h*.52,'#ffd23f','#14101c',900,.08);},1024,true);
const CLOSEDB=PR.board(8.2,2.4,(c,w,h)=>{PR.frameDraw('#c0392b','#ffffff')(c,w,h);PR.fitText(c,'CLOSED',w/2,h/2,w*.86,h*.66,'#ffffff','#14101c',900,.09);},{frame:'#2a1a12'});CLOSEDB.g.visible=false;scene.add(CLOSEDB.g);
const PARTS=dyn(7.6,6.4,(v)=>(c,w,h)=>{c.fillStyle='#f6f0dc';c.fillRect(0,0,w,h);c.strokeStyle='#2a1a12';c.lineWidth=h*.025;c.strokeRect(0,0,w,h);PR.fitText(c,'PARTS',w/2,h*.1,w*.5,h*.1,'#2a1a12','#f6f0dc',900,.05);
 const rows=[['STEEL','#1c7a3e'],['CABLES','#1c7a3e'],['DECK','#1c7a3e'],['CROWD','#c0392b']];rows.forEach(([t,colr],i)=>{if(v<i+1)return;const y=h*(.27+i*.17);PR.fitText(c,t,w*.3,y,w*.34,h*.1,'#2a1a12','#f6f0dc',900,.05);
  if(i<3){c.strokeStyle=colr;c.lineWidth=h*.03;c.beginPath();c.moveTo(w*.66,y);c.lineTo(w*.72,y+h*.05);c.lineTo(w*.84,y-h*.06);c.stroke();}else{PR.fitText(c,v>=5?'NOT COUNTED':'?',w*.73,y,v>=5?w*.42:w*.1,h*.085,'#c0392b','#f6f0dc',900,.06);}});});
const QB=dyn(8.4,2.8,(v)=>(c,w,h)=>{PR.frameDraw(v>=1?'#c0392b':'#1c4f8a','#ffd23f')(c,w,h);if(v>=1){PR.fitText(c,'TELL US',w/2,h*.3,w*.86,h*.34,'#ffffff','#14101c',900,.09);PR.fitText(c,'WHERE',w/2,h*.72,w*.86,h*.36,'#ffd23f','#14101c',900,.09);}else{PR.fitText(c,'FELT A CROWD',w/2,h*.3,w*.9,h*.34,'#ffffff','#14101c',900,.09);PR.fitText(c,'MOVE IT?',w/2,h*.72,w*.86,h*.36,'#ffd23f','#14101c',900,.09);}},1024,true);
// banner poles for the final shot
const FINAL=new THREE.Group();scene.add(FINAL);FINAL.visible=false;
for(const s of[-1,1])rbx(.4,9,.4,.1,std('#2c3d6e',.5,.3),s*6.4,DECK_Y+4.4,3.3,FINAL);
SIGN_E.position.set(0,DECK_Y+7.6,3.2);FINAL.add(SIGN_E);
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
type Spec={id:string,a:number,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,rel?:boolean,trk?:boolean,row?:boolean,clrm?:number,sh?:number,env?:string,crowd?:number,mini?:boolean,clr?:[number,number]};
let HEROI=0;
{let best=1e9;MEM.forEach((m,i)=>{if(m.lane!==2)return;const x=memX(m,L4);const d=Math.abs(x-1);if(d<best){best=d;HEROI=i;}});}
const rowX=(t:number)=>memX(MEM[HEROI],t);
const SHOTS:Spec[]=[
 {id:'hook',a:0,trk:true,pos:[[15.0,12.8,-1.6],[14.2,12.2,-1.2]],look:[[-8,8.0,.4],[-9,8.0,.4]],fov:[52,50],dof:1.1,crowd:28,e:ease.out,clr:[10,80],clrm:3},
 {id:'pour',a:L2,pos:[[-62,16.5,-3.4],[-56,17.5,-2.8]],look:[[-30,10.6,0],[-28,11.0,0]],fov:[50,48],dof:1.1,crowd:24,sh:44},
 {id:'side',a:L3,pos:[[-9,31,2],[-6,27,1.5]],look:[[6,7.2,.4],[7,7.2,.4]],fov:[48,46],dof:1.1,crowd:26,sh:44},
 {id:'cm',a:T_CM,trk:true,pos:[[12,10.8,.8],[11.4,10.5,.6]],look:[[0,11.2,0],[0,11.2,0]],fov:[44,42],dof:2.2,crowd:16,sh:30,clr:[9,80]},
 {id:'hero',a:L4,rel:true,row:true,pos:[[10.5,9.7,.5],[9.4,9.5,.3]],look:[[0,9.2,0],[0,9.2,0]],fov:[42,41],dof:1.6,crowd:22,sh:30},
 {id:'feet',a:T_WID-.1,rel:true,row:true,pos:[[10.8,7.5,.3],[11.8,7.45,.5]],look:[[0,8.0,0],[0,8.0,0]],fov:[54,52],dof:1.0,crowd:22,sh:26},
 {id:'sync',a:T_MANY+.1,rel:true,row:true,pos:[[13,10.8,3.4],[12,10.3,2.8]],look:[[0,8.0,-.2],[0,8.0,-.2]],fov:[46,45],dof:1.1,crowd:22,sh:34},
 {id:'push',a:L5,rel:true,row:true,pos:[[12,10.8,-.4],[10.8,10.2,-.4]],look:[[0,8.0,0],[0,8.0,0]],fov:[48,47],dof:1.2,crowd:22,sh:30},
 {id:'loop',a:L6,pos:[[22,12.5,-17],[18,12.2,-14.5]],look:[[-2,8.2,0],[-1,8.2,0]],fov:[44,43],dof:1.3,crowd:0,sh:44},
 {id:'plan',a:L7,pos:[[-71,10.3,-1.6],[-69,10.2,-1.5]],look:[[-40,9.4,-.4],[-40,9.4,-.4]],fov:[42,41],dof:1.4,crowd:0,sh:40,clr:[-80,-46]},
 {id:'closed',a:L8,pos:[[-62,11.6,-1.0],[-59,11.3,-.8]],look:[[-39.5,10.0,0],[-39.5,10.0,0]],fov:[40,39],dof:1.1,crowd:0,mini:false,sh:36},
 {id:'test',a:L9,pos:[[15,10.8,-1.0],[14.5,10.4,-.8]],look:[[0,8.5,.3],[0,8.5,.3]],fov:[48,46],dof:1.2,crowd:0,mini:false,sh:44},
 {id:'fluid',a:T_FIT+.25,env:'under',pos:[[-8,2.3,-10.5],[-6,2.4,-9.5]],look:[[3,5.0,0],[3,5.1,0]],fov:[54,52],dof:1.2,crowd:0,mini:false,sh:34},
 {id:'tmd',a:T_MORE-.05,env:'under',pos:[[12,3.0,-1.4],[10.5,3.2,-1.2]],look:[[0,6.0,.2],[-1,6.0,.2]],fov:[52,50],dof:1.2,crowd:0,mini:false,sh:30},
 {id:'open',a:L10,pos:[[-12,25,-7],[-8,23,-5]],look:[[4,7.2,.2],[5,7.2,.2]],fov:[50,48],dof:1.1,crowd:26,sh:44},
 {id:'steel',a:L11,trk:true,pos:[[10,9.6,-13],[6,9.4,-12.5]],look:[[-2,7.8,0],[-5,7.8,0]],fov:[46,45],dof:1.2,crowd:12,sh:30},
 {id:'count',a:L11B,pos:[[13,10.2,-9.5],[11,10.0,-8.8]],look:[[3,9.2,-1],[2,9.2,-1]],fov:[46,44],dof:1.3,crowd:0,sh:34,clr:[-1,15]},
 {id:'cta',a:L12,pos:[[0,10.0,-10.6],[0,9.9,-10.0]],look:[[0,10.0,0],[0,10.0,0]],fov:[46,45],dof:1.4,crowd:0,mini:false,sh:30},
];
const CUT=SHOTS.map(s=>s.a);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const t=f/30;const k=(s.e||ease.drift)(clamp((t-a)/(b-a)));const rx=s.rel?rowX(t):s.trk?VW*(t-a):0;const p=lerp3(s.pos[0],s.pos[1],k),l=lerp3(s.look[0],s.look[1],k);return cam([p[0]+rx,p[1],p[2]],[l[0]+rx,l[1],l[2]],lerp(s.fov[0],s.fov[1],k),s.dof??1.2);}};});
const cutFrames=CUT.map(F);
const shotAt=(t:number)=>{let i=0;for(let k=0;k<CUT.length;k++)if(t>=CUT[k])i=k;return i;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
const rowOn=(t:number)=>t>=L4&&t<L6;
// ---- promote the nearest members to full beans for every shot (fixed per shot, so the crowd is continuous inside a shot)
const PROMO_BY:number[][]=SHOTS.map((s,si)=>{if(!s.crowd)return [];const a=s.a,b=si<SHOTS.length-1?SHOTS[si+1].a:END/30;const tm=(a+b)/2;const c=MOVES[si].at(F(tm));applyCam(camera,c);camera.fov=c.fov;camera.aspect=W/H;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
 const cand:{i:number,d:number}[]=[];const rx=rowX(tm);const cx0=c.pos.x;
 MEM.forEach((m,i)=>{if(i===HEROI)return;const x=memX(m,tm),z=memZ(m,x,tm);
  if(s.row){if(x>rx-1.5||x<rx-17)return;cand.push({i,d:rx-x+Math.abs(z)*.3});return;}
  const p=V(x,DECK_Y+1.7,z);const d=p.distanceTo(c.pos);if(d<3.4)return;const q=p.clone().project(camera);if(q.z>1||Math.abs(q.x)>1.7||Math.abs(q.y)>1.5)return;
  if(x<-42&&s.id!=='pour')return;if(s.trk&&s.clr&&x>cx0-s.clr[0]+(s.clrm??0))return;cand.push({i,d});});
 cand.sort((u,v)=>u.d-v.d);return cand.slice(0,Math.min(s.crowd,25)).map(c=>c.i);});
// ================= per-frame world =================
let LOOKP=V();
const ovF=(b:{g:THREE.Group,w:number},v:boolean,t:number,t0:number,fx:number,fy:number,frac:number)=>{b.g.visible=v;if(!v)return;const q=camera.quaternion;const d=Math.max(3,camera.position.distanceTo(LOOKP)*.5);const hh=Math.tan(camera.fov*Math.PI/360)*d,ww=hh*W/H;
 const p=camera.position.clone().addScaledVector(V(0,0,-1).applyQuaternion(q),d).addScaledVector(V(1,0,0).applyQuaternion(q),fx*ww).addScaledVector(V(0,1,0).applyQuaternion(q),fy*hh);
 b.g.position.copy(p);b.g.quaternion.copy(q);b.g.scale.setScalar(frac*2*ww/(b.w+.5)*popS(t,t0));};
const faceTo=(b:Bean,tx:number,tz:number)=>{b.root.rotation.set(0,Math.atan2(tx-b.root.position.x,tz-b.root.position.z),0);};
const stand=(b:Bean,x:number,y:number,z:number,tx:number,tz:number)=>{b.root.visible=true;b.root.position.set(x,y,z);b.root.scale.setScalar(1);faceTo(b,tx,tz);b.setWalk(0,0);b.stance=.13;};
const _z=V();
function place(f:number){const t=f/30;const si=shotAt(t),sp=SHOTS[si];
 const under=sp.env==='under';
 rippleTex.offset.y=-t*.012;
 SEG.forEach((g,i)=>{const x=g.position.x;g.position.z=deckZ(x,t);g.rotation.y=-Math.atan(deckDZ(x,t));});
 for(const o of OUT){const x=SEG[o.i].position.x,z=deckZ(x,t);o.l.set(V(x,DECK_Y+.1,z+o.s*(HW+.1)),V(x,cableY(x),o.s*(HW+2.1)));}
 // ---- barrier and gate sign (closed shot): leaves swing shut at 'closed'
 const bc=smooth((t-(L8+.2))/(T_CLOSED-L8-.2+.45));BARR.forEach((g,i)=>{const s=i?1:-1;(g as any).arm.rotation.y=s*(Math.PI/2)*(1-bc);g.visible=t>=L8-.1&&t<L9+.2;});
 SIGN_G.visible=win(t,L8,L9);
 const cb=win(t,T_CLOSED-.02,L9);CLOSEDB.g.visible=cb;if(cb){CLOSEDB.g.position.set(-39.2,DECK_Y+1.6,0);CLOSEDB.g.rotation.set(0,-Math.PI/2,0);CLOSEDB.g.scale.setScalar(.55*popS(t,T_CLOSED));}
 // ---- under-deck gear
 DAMPS.forEach((d)=>{const v=t>=d.t0;d.g.visible=v;if(v){d.g.scale.setScalar(Math.max(.001,popS(t,d.t0,1.05,.25)));const x=SEG[d.seg].position.x;const vel=(deckZ(x,t+.05)-deckZ(x,t-.05))*4;d.rod.position.x=.8+Math.max(-.22,Math.min(.22,vel*d.s));}});
 TMDS.forEach((m)=>{const v=t>=m.t0;m.g.visible=v;if(v){m.g.scale.setScalar(1.5*Math.max(.001,popS(t,m.t0,1.05,.25)));m.blk.position.z=-Math.sin(2*Math.PI*FS*t+.4)*.5*Math.min(1,A_AT(t)/1.3+.25);}});
 BARGE.visible=sp.id==='fluid';if(under){BARGE.position.set(2.2,1.45,.2);BARGE.rotation.y=0;}
 // ---- cast
 PROMO=new Set(PROMO_BY[si]);
 POOL.forEach(b=>b.root.visible=false);HERO.root.visible=false;ENG.root.visible=false;ENG2.root.visible=false;
 const used:Bean[]=[];
 const showRow=rowOn(t)&&['hero','feet','sync','push'].includes(sp.id);
 const rx=rowX(t);const rs=smooth((t-(T_MANY-.1))/.9);const stance=.13+.42*smooth((t-T_WID)/.45)*(t<L6?1:0);
 if(PROMO_BY[si].length&&!win(t,L8,L9)){PROMO_BY[si].forEach((mi,k)=>{const m=MEM[mi];const b=POOL[k];const s=SYNC(t);const x=memX(m,t);const z=memZ(m,x,t);b.root.visible=true;b.root.position.set(x,DECK_Y,z);b.root.rotation.set(rollAt(t),Math.PI/2,0);b.root.scale.setScalar(m.sc);b.stance=.13;
   b.setWalk(CYC*(FS*t+m.off*(1-s)),1);used.push(b);});}
 if(showRow){ROWB.forEach((b,k)=>{const x=rx;const z=ROWZ[k]+deckZ(x,t);b.root.visible=true;b.root.position.set(x,DECK_Y,z);b.root.rotation.set(rollAt(t),Math.PI/2+(k===0?.1:0),0);b.root.scale.setScalar(1);b.stance=stance;b.setWalk(CYC*(FS*t+ROWOFF[k]*(1-rs)),1);used.push(b);});}
 if(sp.id==='plan'){stand(ENG,-52.4,PLAZA_Y,-2.4,-71,-1.6);}
 if(sp.id==='closed'){stand(HERO,-44.2,PLAZA_Y,-2.0,-39.2,0);HERO.root.rotation.y+=.35;stand(ENG,-44.6,PLAZA_Y,2.2,-39.2,0);ENG.root.rotation.y-=.3;}
 if(sp.id==='test'){const x0=-4+VW*(t-L9);for(let k=0;k<20;k++){const b=POOL[k];const lane=k%5,row=Math.floor(k/5);const x=x0+row*1.55,z=LANES[lane]+deckZ(x,t);b.root.visible=true;b.root.position.set(x,DECK_Y,z);b.root.rotation.set(rollAt(t),Math.PI/2,0);b.root.scale.setScalar(1);b.stance=.13;b.setWalk(CYC*(FS*t+((k*7)%10)*.05*(1-SYNC(t))),1);used.push(b);}
  const ex=x0+6.6;ENG.root.visible=true;ENG.root.position.set(ex,DECK_Y,deckZ(ex,t));ENG.root.rotation.set(rollAt(t),Math.PI/2-.2,0);ENG.stance=.13;ENG.setWalk(CYC*FS*t,1);used.push(ENG);
  const ex2=x0-2.2;ENG2.root.visible=true;ENG2.root.position.set(ex2,DECK_Y,deckZ(ex2,t));ENG2.root.rotation.set(rollAt(t),Math.PI/2+.2,0);ENG2.stance=.13;ENG2.setWalk(CYC*FS*t+.5,1);used.push(ENG2);}
 if(sp.id==='fluid'){stand(ENG,.6,3.35,.2,-8,-10.5);ENG.root.position.y=BARGE.position.y+.52;stand(ENG2,4.4,0,.6,-8,-10.5);ENG2.root.position.y=BARGE.position.y+.52;}
 
 if(sp.id==='count'){stand(ENG,5.0,DECK_Y,-.9,13,-9.5);}
 if(sp.id==='cta'){stand(HERO,-1.15,DECK_Y,-.2,0,-14);HERO.root.rotation.y+=.3;stand(ENG,1.15,DECK_Y,-.2,0,-14);ENG.root.rotation.y-=.3;}
 // ---- instanced mini crowd for everything not promoted
 let clr:[number,number]|null=sp.clr??null;if(sp.trk&&sp.clr)clr=[camera.position.x-sp.clr[0],camera.position.x+sp.clr[1]];if(showRow)clr=[rx-1.2,rx+34];
 const miniOn=sp.mini!==false&&!under&&!win(t,L8,L9)&&sp.id!=='loop'&&sp.id!=='cta';
 updateMinis(t,miniOn,clr);
 // ---- boards
 COUNT.upd(Math.round(smooth((t-T_UP)/1.5)*2000/50)*50);
 ovF(COUNT,win(t,T_UP-.05,L3),t,T_UP,0,.34,.92);
 ovF(B.side,win(t,L3,T_CM)&&sp.id==='side',t,L3,0,.5,.78);
 ovF(B.cm,win(t,T_CM,L4),t,T_CM,0,.8,.52);
 ovF(B.wider,win(t,T_WID-.1,T_MANY),t,T_WID,0,.62,.84);
 ovF(B.same,win(t,T_MANY+.05,L5),t,T_MANY+.1,0,.62,.84);
 ovF(B.push,win(t,L5+.1,L6),t,L5+.1,0,.66,.5);
 {const v=win(t,L6,L7);LOOP.g.visible=v;if(v){LOOP.upd(t<T_PUSH?1:t<T_LOOP?3:5);ovF(LOOP,true,t,L6,0,.26,.96);}}
 ovF(B.plan,win(t,L7,L8),t,L7,0,.46,.62);
 ovF(B.day2,win(t,L8,T_CLOSED-.02),t,L8,0,.55,.7);
 ovF(B.test,win(t,L9,T_FIT),t,L9,0,.6,.76);
 ovF(B.fluid,win(t,T_FLUID-.05,T_MORE-.05),t,T_FLUID,0,.6,.8);
 ovF(B.tuned,win(t,T_TUNED-.12,L10),t,T_TUNED-.1,0,.6,.9);
 ovF(B.feb,win(t,T_FEB-.05,L11),t,T_FEB,0,.55,.66);
 ovF(B.steel,win(t,L11+.15,L11B),t,L11+.15,0,.52,.58);
 {const v=sp.id==='count';PARTS.g.visible=v;if(v){PARTS.upd(t<T(110)?1:t<T(111)?2:t<L11B+1.1?3:t<T_NOBODY?4:5);PARTS.g.position.set(.6,10.2,-.6);PARTS.g.rotation.set(0,.05,0);PARTS.g.scale.setScalar(.62*popS(t,L11B));}}
 {const v=sp.id==='cta';FINAL.visible=false;QB.upd(t>=T_TELL-.05?1:0);ovF(QB,v,t,L12,0,.42,.9);}
 // ---- gauge on the rail (7 cm shot)
 {const v=sp.id==='cm';GAUGE.visible=v;if(v){const u=.5+.5*swing(t)*Math.min(1,A_AT(t)/1.2);const zr=-2.2+4.4*u,pz=deckZ(0,t)+HW+.12;PTR.pole.set(V(0,DECK_Y+.1,pz),V(0,RULE_Y-.45,pz));PTR.arm.set(V(0,RULE_Y-.45,pz),V(0,RULE_Y-.45,zr));PTR.tip.position.set(.45,RULE_Y+.12,zr);PTR.tip.scale.setScalar(1.5);}}
 // ---- footfall lights, pushes, wide-stance arrows, sideways arrow
 let fi=0;const showFoot=showRow&&t>=T_WID&&t<L6;
 FOOT.forEach(m=>m.visible=false);PUSHA.forEach(a=>a.visible=false);WIDEA.forEach(a=>a.visible=false);
 SWAYA.visible=sp.id==='side'&&win(t,L3,T_CM);if(SWAYA.visible){SWAYA.position.set(0,DECK_Y+6.2,deckZ(0,t));SWAYA.scale.setScalar(.9+.1*Math.sin(t*8));}
 if(showFoot){for(const b of ROWB){for(let k=0;k<2;k++){if(fi>=FOOT.length)break;const wp=b.feet[k].getWorldPosition(V());const m=FOOT[fi++];const ph=(b as any).walk.d/CYC;const q=(((ph+k*.5)%1)+1)%1;const lit=Math.max(0,1-q*2.6);m.visible=true;m.position.set(wp.x,DECK_Y+.05,wp.z);m.scale.setScalar(.8+.9*lit);(m.material as THREE.MeshBasicMaterial).color.set(rs>.6?'#ffd23f':'#8aa0e8').multiplyScalar(lit>.05?2.0:.5);}}}
 if(showRow&&sp.id==='push'){let ai=0;const dir=Math.sign(Math.cos(2*Math.PI*FS*t+.4)+1e-6);const k=(((t*FS)%1)+1)%1;for(const b of ROWB){const a=PUSHA[ai++];a.visible=true;a.position.set(b.root.position.x+.2,DECK_Y+.2,b.root.position.z-dir*.3);a.rotation.set(dir*Math.PI/2,0,0);a.scale.setScalar(.6+.6*Math.abs(Math.sin(Math.PI*k)));}}
 if(showRow&&sp.id==='feet'&&win(t,T_WID,T_MANY+.4)){let ai=0;for(const b of ROWB){const a=WIDEA[ai++];a.visible=true;a.position.set(b.root.position.x+.15,DECK_Y+.25,b.root.position.z);a.scale.setScalar(1.2+.25*Math.sin(t*9+ai));}}
}
const signBox=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);let x0=9,x1=-9,y0=9,y1=-9,behind=false;for(const [a,b] of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld).project(camera);if(p.z>1)behind=true;x0=Math.min(x0,p.x);x1=Math.max(x1,p.x);y0=Math.min(y0,p.y);y1=Math.max(y1,p.y);}return {x0,x1,y0,y1,w:(x1-x0)/2,inside:!behind&&x0>-.94&&x1<.94&&y0>-.9&&y1<.9};};
const OCC=new THREE.Raycaster();let OCCL:THREE.Object3D[]=[];
const buildOcc=()=>{OCCL=[];scene.traverse(o=>{if((o as THREE.Mesh).isMesh&&!o.userData.noInk&&!(o as any).isInstancedMesh&&o.layers.test(camera.layers)){let skip=false;o.traverseAncestors(a=>{if(a===DOME||a===WATER)skip=true;});if(!skip&&o!==DOME&&o!==WATER)OCCL.push(o);}});};
const occluded=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);const ws:THREE.Vector3[]=[V(0,0,0),V(-w*.45,-h*.4,0),V(w*.45,-h*.4,0),V(-w*.45,h*.4,0),V(w*.45,h*.4,0)].map(p=>p.applyMatrix4(o.matrixWorld));
 const cand=OCCL.filter(x=>{let v=x.visible;if(v)x.traverseAncestors(a=>{if(!a.visible)v=false;});return v&&!(o.children.includes(x))&&!o.getObjectById(x.id);});
 for(const p of ws){const d=p.clone().sub(camera.position),L=d.length();OCC.set(camera.position,d.normalize());OCC.far=L-.2;const hit=OCC.intersectObjects(cand,false);if(hit.length)return true;}return false;};
function probe(){const res:any[]=[];
 const test=(id:string,o:THREE.Object3D,w:number,h:number)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const b=signBox(o,w,h);const c=V().setFromMatrixPosition(o.matrixWorld);const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(camera.position).toFixed(1),wf:+b.w.toFixed(2),inside:b.inside});};
 test('sign-bank',SIGN_B,6.2,1.7);test('sign-gate',SIGN_G,6.2,1.7);test('sign-end',SIGN_E,12,3.3);
 if(HERO.root.visible){const wp=HERO.torso.getWorldPosition(V());const q=wp.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id:'shirt-hero',cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+wp.distanceTo(camera.position).toFixed(1),inside:true});}
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;const si=shotAt(t),sp=SHOTS[si];
 look(sp.env==='under'?L_UNDER:L_DAY);
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);LOOKP=c.look;
 DOME.position.copy(camera.position);
 place(f);scene.updateMatrixWorld(true);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);scene.updateMatrixWorld(true);
 if(!OCCL.length)buildOcc();
 // brand signs: only drawn while fully in frame and not hidden behind anything (never half-cut)
 {const bv=sp.id==='pour'||sp.id==='plan';SIGN_B.visible=bv;if(bv){SIGN_B.updateMatrixWorld(true);SIGN_B.visible=signBox(SIGN_B,6.2,1.7).inside&&!occluded(SIGN_B,6.2,1.7);}}
 if(sp.id==='cta'){SIGN_E.visible=true;SIGN_E.updateMatrixWorld(true);SIGN_E.visible=signBox(SIGN_E,12,3.3).inside&&!occluded(SIGN_E,12,3.3);}else SIGN_E.visible=false;
 if(SIGN_G.visible){SIGN_G.updateMatrixWorld(true);SIGN_G.visible=signBox(SIGN_G,6.2,1.7).inside&&!occluded(SIGN_G,6.2,1.7);}
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const sh=sp.sh??30;const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==sh){Object.assign(shc,{left:-sh,right:sh,top:sh,bottom:-sh,far:90+sh});shc.updateProjectionMatrix();}
 scene.updateMatrixWorld(true);
 Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
