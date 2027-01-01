import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import * as PR from '../../engine/tprops';
import words0 from './audio/words-tight.json';
// "Sweden Moved a 672-Tonne Church Down the Road" Doodle Story Tales short. Every value is a pure function of the frame number f.
// ORIGINAL stylised world (no logos, no flags, no maps, no real people). Units ~ metres x 1.0. Scenes sit side by side along +x:
// ROAD x~0..100 (church rolls along z=0 to the new site at X_STOP), OLD site OX, MINE view MX, CUTAWAY CX, DIAGRAM DX, REBUILD RX.
const F=(s:number)=>Math.round(s*30);
const END=F(36.8);
const PUNCT:Record<number,string>={7:'.',11:',',16:'.',24:'.',26:',',30:':',37:'.',41:'.',50:'.',57:'.',68:'.',73:'.',75:'.',77:'.',82:'.',90:'.',96:'.',105:',',108:',',110:'?',113:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;   // frame-exact, so scene switches land with the cuts
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1',COVER=Q.get('cover')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const add3=(a:P,b:P):P=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
// ---- line / beat starts (word index in audio/words-tight.json)
const L2=T(8),L3=T(17),T_WEAK=T(19),L4=T(25),T_2004=T(26),T_MOVE=T(31),T_3KM=T(35),L5=T(38),T_REB=T(41),T_PROT=T(42),T_1912=T(46),L6=T(51),T_LIFT=T(58),T_STEEL=T(64),T_SELF=T(67),
 L7=T(69),T_DAYS=T(74),T_5KM=T(76),L8=T(78),L9=T(83),T_PLAN=T(91),T_2035=T(96),L10=T(97),T_MV=T(108),T_STAY=T(110),T_WHY=T(111);
const SC0=0,OX=500,MX=1000,CX=1500,DX=2000,RX=2500;
const X_STOP=40;
const std=PR.std,bx=PR.bx;
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});
const rbx=(w:number,h:number,d:number,r:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,3,Math.min(r,w*.45,h*.45,d*.45)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
const plane=(w:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,ry=0)=>{const b=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);b.position.set(x,y,z);b.rotation.y=ry;b.userData.noInk=true;b.layers.set(3);p?.add(b);return b;};
const cyl=(r:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=18)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.62,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
function label2(l1:string,l2:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,l1,W_/2,H_*.3,W_*.86,H_*.34,fg,'#14101c',900,.09);PR.fitText(c,l2,W_/2,H_*.7,W_*.86,H_*.34,'#ffd23f','#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
const AR=(x:number)=>Math.PI*x/180;

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.02,.1,.26,.52,.79,.94,1],sat:[1.38,1.5,1.28],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.4]},bloom:.4,ink:{widthNear:6.2,widthFar:4.8,distNear:8,distFar:70}});
camera.far=900;camera.updateProjectionMatrix();
// arctic day: low warm sun, blue-lilac snow shadows (complementary to the red church and orange machines)
const L_DAY={h:['#fff0e6','#8d9be8'] as [string,string],hi:.95,k:'#ffd9a8',ki:2.15,kp:[-6,12,12,0,0] as number[],r:'#a8c8ff',ri:.7,env:.85,bg:'#bfe0f5',lit:'#fff6ee',shade:'#8c82d8',rimc:'#ffc9a0',dir:[.3,.6,.7]};
const L_MINE={...L_DAY,k:'#ffcf9a',ki:2.9};
const L_CUT={...L_DAY,hi:1.4,ki:2.2};
// ================= SKY / GROUND =================
const skyTex=PR.tex(PR.cv(16,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#2a62d8');g.addColorStop(.35,'#57a8ee');g.addColorStop(.6,'#a8d8f6');g.addColorStop(.8,'#f6e4ee');g.addColorStop(.9,'#ffd2b8');g.addColorStop(1,'#f2e6f8');c.fillStyle=g;c.fillRect(0,0,w,h);}),[1,1]);
const DOME=new THREE.Mesh(new THREE.SphereGeometry(600,24,32),new THREE.MeshBasicMaterial({map:skyTex,side:THREE.BackSide,toneMapped:false,depthWrite:false,fog:false}));DOME.userData.noInk=true;DOME.layers.set(3);DOME.renderOrder=-10;scene.add(DOME);
scene.fog=new THREE.Fog('#dcd4f2',230,720);
const GTEX=PR.tex(PR.cv(512,512,(c,w,h)=>{c.fillStyle='#ffffff';c.fillRect(0,0,w,h);for(let i=0;i<46;i++){c.fillStyle=`rgba(${120+rnd(i)*40|0},${130+rnd(i+1)*40|0},${200+rnd(i+2)*40|0},${.06+rnd(i+3)*.10})`;c.beginPath();c.ellipse(rnd(i+4)*w,rnd(i+5)*h,20+rnd(i+6)*90,8+rnd(i+7)*30,rnd(i+8)*3,0,7);c.fill();}}),[260,60]);
const GROUND=new THREE.Mesh(new THREE.PlaneGeometry(3600,900),new THREE.MeshStandardMaterial({color:'#c9cdf0',map:GTEX,roughness:.97}));GROUND.rotation.x=-Math.PI/2;GROUND.position.set(1250,0,-170);GROUND.receiveShadow=true;GROUND.userData.noInk=true;scene.add(GROUND);
const SC:Record<string,THREE.Group>={};for(const n of['road','old','mine','cut','diag','reb']){SC[n]=new THREE.Group();scene.add(SC[n]);}
// ================= BUILDERS =================
const plankTex=(base:string,line:string,n=14,vert=true)=>PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle=base;c.fillRect(0,0,w,h);for(let i=0;i<n;i++){c.fillStyle=`rgba(0,0,0,${.05+rnd(i+3)*.1})`;c.fillRect(i*w/n,0,w/n,h);c.fillStyle=line;if(vert)c.fillRect(i*w/n,0,3,h);else c.fillRect(0,i*h/n,w,3);}c.fillStyle='rgba(255,255,255,.08)';for(let i=0;i<30;i++)c.fillRect(rnd(i)*w,rnd(i+9)*h,2,14+rnd(i+4)*30);}),[1,1]);
const shingleTex=PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#2b4a72';c.fillRect(0,0,w,h);for(let r=0;r<12;r++){for(let i=0;i<10;i++){const x=i*w/10+(r%2)*w/20,y=r*h/12;c.fillStyle=['#35598a','#2b4a72','#3c6498'][(i+r)%3];c.beginPath();c.roundRect(x,y,w/10-2,h/12-1,6);c.fill();}}}),[1,1]);
const SNOWM=std('#ffffff',.9,0,.12);
const winTex=PR.tex(PR.cv(128,256,(c,w,h)=>{c.fillStyle='#3a1e16';c.beginPath();c.moveTo(0,h);c.lineTo(0,h*.3);c.quadraticCurveTo(w/2,-h*.1,w,h*.3);c.lineTo(w,h);c.fill();c.fillStyle='#ffd47a';c.beginPath();c.moveTo(w*.14,h*.96);c.lineTo(w*.14,h*.32);c.quadraticCurveTo(w/2,h*.02,w*.86,h*.32);c.lineTo(w*.86,h*.96);c.fill();c.fillStyle='#3a1e16';c.fillRect(w*.47,h*.1,w*.06,h*.9);c.fillRect(w*.14,h*.5,w*.72,h*.05);}),[1,1]);
const winMat=new THREE.MeshBasicMaterial({map:winTex,transparent:true,toneMapped:false,side:THREE.DoubleSide});winMat.color.setScalar(1.25);
function mkHouse(w:number,h:number,d:number,col:string,roof:string){const g=new THREE.Group();const parts:{m:THREE.Object3D,home:THREE.Vector3,rot:THREE.Euler}[]=[];
 const add=(m:THREE.Object3D)=>{g.add(m);parts.push({m,home:m.position.clone(),rot:m.rotation.clone()});return m;};
 add(rbx(w,h,d,.15,std(col,.7),0,h/2,0));
 const sl=Math.hypot(d/2+.3,h*.45),an=Math.atan2(h*.45,d/2+.3);
 for(const s of[-1,1]){const r=rbx(w+.6,.3,sl,.06,std(roof,.7),0,h+h*.22,s*(d/4+.1));r.rotation.x=s*an;add(r);const sn=rbx(w+.7,.22,sl*.92,.08,SNOWM,0,h+h*.22+.26,s*(d/4+.1));sn.rotation.x=s*an;add(sn);}
 add(rbx(w*.2,h*.55,.14,.04,std('#5a3320',.8),w*.2,h*.28,d/2+.02));
 for(const s of[-1,1])add(plane(w*.2,h*.26,flat('#ffd36a',1.15),-w*.25*s*-1+0,h*.58,d/2+.03,undefined,0));
 // plane() above is not parented: re-parent so it moves with the house
 for(const p of parts)if(p.m.parent!==g)g.add(p.m);
 add(rbx(.5,h*.45,.5,.06,std('#c8b8a8',.8),w*.3,h+h*.2,-d*.2));
 return {g,parts};}
const HC=['#ffcf3a','#ff8a4a','#3fc7bd','#f58cb0','#ffe9b8','#7aa8ff','#ff6a5a'],RC=['#b8452c','#5a3a8a','#2b5a8f','#8a3a3a'];
function mkPine(s=1,sd=0){const g=new THREE.Group();cyl(.28,1.4,std('#5a3a26',.9),0,.7,0,g,8);
 for(let i=0;i<3;i++){const r=(2.0-i*.5)*s,h=(2.6-i*.3)*s,y=(1.3+i*1.5)*s;const c=new THREE.Mesh(new THREE.ConeGeometry(r,h,9),std(['#1e7a5c','#2a9a68','#1a6a58'][(sd+i)%3],.85,0,.08));c.position.y=y+h/2-.3;c.castShadow=true;g.add(c);
  const sn=new THREE.Mesh(new THREE.ConeGeometry(r*.92,h*.5,9),SNOWM);sn.position.y=y+h*.72-.3;sn.castShadow=true;g.add(sn);}
 g.scale.setScalar(1);return g;}
function scenery(grp:THREE.Group,cx:number,o:{back?:number,trees?:number,hills?:boolean,zmin?:number,zmax?:number,xspan?:number}={}){
 const xs=o.xspan??150;
 if(o.hills!==false)for(let i=0;i<9;i++){const h=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),std(['#e4e6ff','#cfd8f8','#f0eaff'][i%3],.95,0,.08));h.scale.set(34+rnd(i+cx)*26,12+rnd(i+2+cx)*14,22);h.position.set(cx-xs+i*(xs*2/8),-1.5,-150-rnd(i+4)*30);h.userData.noInk=true;grp.add(h);
  for(let k=0;k<7;k++){const p=mkPine(1.6+rnd(i*7+k)*.8,k);p.position.set(h.position.x+(rnd(i*3+k)-.5)*h.scale.x*1.2,h.scale.y*.55*(1-Math.abs(rnd(i*3+k)-.5)*1.4)-1.5,h.position.z+14+rnd(k+i)*6);grp.add(p);}}
 const n=o.trees??40;for(let i=0;i<n;i++){const x=cx-xs+rnd(i*5+cx)*xs*2,z=(o.zmin??-95)+rnd(i*3+7)*((o.zmax??-30)-(o.zmin??-95));const p=mkPine(.8+rnd(i)*.9,i);p.position.set(x,0,z);grp.add(p);}}
function mkLamp(x:number,z:number,grp:THREE.Group){const g=new THREE.Group();rbx(.2,5,.2,.05,std('#394466',.5),0,2.5,0,g);const hd=noInk(new THREE.Mesh(new THREE.SphereGeometry(.4,12,8),flat('#fff2c8',2.4)));hd.position.y=5.2;g.add(hd);g.position.set(x,0,z);grp.add(g);}
function snowMound(x:number,z:number,s:number,grp:THREE.Group){const m=new THREE.Mesh(new THREE.SphereGeometry(1,16,10),std('#ffffff',.95,0,.1));m.scale.set(s*2.2,s*.45,s);m.position.set(x,0,z);m.receiveShadow=true;grp.add(m);}
// ---- the church (origin: wall base, church centre; tower at +x; plinth below y=0)
function mkChurch(){const g=new THREE.Group();
 const wall=std('#ffffff',.8),wt=plankTex('#b3412a','#6e2414');wall.map=wt;
 const NL=14,ND=9,WH=5.4;
 const nave=rbx(NL,WH,ND,.1,wall,0,WH/2,0,g);void nave;
 // roof (two slopes + snow + gable ends)
 const RH=4.8,sl=Math.hypot(ND/2+.5,RH),an=Math.atan2(RH,ND/2+.5);const roofM=new THREE.MeshStandardMaterial({map:shingleTex,roughness:.8});
 for(const s of[-1,1]){const r=rbx(NL+1.2,.34,sl,.05,roofM,0,WH+RH/2+.05,s*(ND/4+.25),g);r.rotation.x=s*an;const sn=rbx(NL+1.0,.3,sl*.62,.1,SNOWM,0,WH+RH/2+.05+.5*Math.cos(an)*0+.28,s*(ND/4+.25)-s*sl*.16*Math.cos(an)*-1,g);sn.rotation.x=s*an;sn.position.y+=sl*.19*Math.sin(an);sn.position.z+=-s*sl*.19*Math.cos(an)+s*0;}
 for(const e of[-1,1]){const sh=new THREE.Shape();sh.moveTo(-ND/2,0);sh.lineTo(ND/2,0);sh.lineTo(0,RH);sh.closePath();const gm=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:.3,bevelEnabled:false}),std('#9e3622',.8));gm.rotation.y=Math.PI/2;gm.position.set(e*(NL/2)+(e>0?-.25:-.05),WH,0);gm.castShadow=true;g.add(gm);}
 // tower + belfry + spire
 const TW=4.6,TH=10.6,TX=NL/2+TW/2-1.2;const tw=rbx(TW,TH,TW,.1,wall,TX,TH/2,0,g);void tw;
 rbx(TW+.5,.5,TW+.5,.08,std('#f3e3c6',.7),TX,TH,0,g);
 const spire=new THREE.Mesh(new THREE.ConeGeometry(TW*.86,6.6,4),new THREE.MeshStandardMaterial({map:shingleTex,roughness:.8}));spire.rotation.y=Math.PI/4;spire.position.set(TX,TH+3.35,0);spire.castShadow=true;g.add(spire);
 
 rbx(.18,1.6,.18,.04,std('#ffc933',.3,.7,.3),TX,TH+7.1,0,g);rbx(.9,.18,.18,.04,std('#ffc933',.3,.7,.3),TX,TH+7.4,0,g);
 // corner boards, windows, belfry louvres, door
 for(const [x,z] of[[-NL/2,ND/2],[-NL/2,-ND/2],[NL/2,ND/2],[NL/2,-ND/2]])rbx(.3,WH,.3,.05,std('#f3e3c6',.7),x,WH/2,z,g);
 for(const s of[-1,1])for(let i=0;i<5;i++)plane(1.5,2.9,winMat,-5.2+i*2.6,2.9,s*(ND/2+.04),g,s>0?0:Math.PI);
 for(const s of[-1,1])plane(1.3,2.6,winMat,TX,3.2,s*(TW/2+.04),g,s>0?0:Math.PI);
 for(const s of[-1,1])plane(1.6,2.3,winMat,TX,8.2,s*(TW/2+.04),g,s>0?0:Math.PI);
 plane(1.6,2.3,winMat,TX+TW/2+.04,8.2,0,g,Math.PI/2);plane(2.0,3.6,winMat,TX+TW/2+.04,2.0,0,g,Math.PI/2);
 // plinth
 rbx(NL+5.2,1.3,ND+.6,.12,std('#8d88ad',.8),2.3,-.65,0,g);
 return g;}
// ---- self-propelled modular transporters: two trains, many small wheels, the brand banner on the near deck side
const WHEELM=std('#1c1f2a',.55,.3),HUBM=std('#cfd6e4',.4,.5);const WGEO=new THREE.CylinderGeometry(.45,.45,.7,16);
function mkTrain(zc:number,L=22,brand=false){const g=new THREE.Group();const wheels:THREE.Object3D[]=[];
 rbx(L,1.1,3.2,.15,std('#ff9a1a',.5),0,1.45,zc,g);rbx(L-.4,.35,2.9,.08,std('#2a2d40',.7),0,.95,zc,g);
 for(const s of[-1,1])for(let i=0;i<Math.floor(L);i++){const w=new THREE.Group();w.position.set(-L/2+.5+i,.45,zc+s*1.35);const m=new THREE.Mesh(WGEO,WHEELM);m.rotation.x=Math.PI/2;m.castShadow=true;w.add(m);const hb=new THREE.Mesh(new THREE.BoxGeometry(.5,.08,.74),HUBM);w.add(hb);g.add(w);wheels.push(w);}
 // hazard stripe along the deck edge, power pack and exhaust at the rear
 for(const s of[-1,1])plane(L-.6,.22,flat('#ffd23f',1),0,1.0+0*0+1.2*0+.08+.0,zc+s*1.62,g,s>0?0:Math.PI).position.y=1.0;
 rbx(2.4,1.8,2.8,.2,std('#e8e2d4',.5),-L/2+1.7,2.9,zc,g);rbx(.2,1.0,.2,.05,std('#2a2d40',.6),-L/2+1.2,4.1,zc+.9,g);
 return {g,wheels};}
const beamMat=std('#2d6be0',.4,.35,.12),beamFl=std('#6a9cf2',.4,.3,.1);
function mkBeam(){const g=new THREE.Group();rbx(.55,.6,12.6,.05,beamMat,0,0,0,g);rbx(1.1,.14,12.6,.03,beamFl,0,.3,0,g);return g;}
const BEAMX=[-6.1,-3.4,-.7,2.0,4.7,7.4,10.1],PIERX=[-4.75,-2.05,.65,3.35,6.05,8.75];
function mkPiers(grp:THREE.Group,x0:number,top=2.0){const g=new THREE.Group();for(const px of PIERX)for(const s of[-1,1]){rbx(1.4,top,1.6,.12,std('#8d88ad',.8),px,top/2,s*5.0,g);rbx(1.5,.2,1.7,.08,SNOWM,px,top+.08,s*5.0,g);}plane(20,top,flat('#3a3560'),2.3,top/2,-4.6,g);g.position.set(x0,0,0);grp.add(g);return g;}
// ---- billboard, trailer-mounted house convoy, steel jacks
function mkJack(){const g=new THREE.Group();cyl(.4,1,std('#ffc233',.4,.5),0,.5,0,g,14);cyl(.25,1,std('#d0d6e4',.3,.8),0,1,0,g,12);return g;}
// ================= ROAD scene =================
const ROAD=SC.road;
{const rd=new THREE.Mesh(new THREE.PlaneGeometry(420,12),new THREE.MeshStandardMaterial({color:'#9aa2c8',roughness:.95}));rd.rotation.x=-Math.PI/2;rd.position.set(30,.05,0);rd.receiveShadow=true;rd.userData.noInk=true;ROAD.add(rd);
 for(const z of[-3.6,3.6])plane(420,.5,flat('#7c83ad'),30,.07,z,ROAD).rotation.x=-Math.PI/2;
 for(let i=0;i<60;i++)plane(2.6,.28,flat('#fff3b8',1.05),-120+i*6,.075,0,ROAD).rotation.x=-Math.PI/2;
 const rd2=new THREE.Mesh(new THREE.PlaneGeometry(420,9),new THREE.MeshStandardMaterial({color:'#9aa2c8',roughness:.95}));rd2.rotation.x=-Math.PI/2;rd2.position.set(30,.05,-34);rd2.receiveShadow=true;rd2.userData.noInk=true;ROAD.add(rd2);
 for(const z of[-1,1])rbx(420,.7,2.4,.3,std('#ffffff',.95,0,.1),30,.3,z*7.6,ROAD);
 for(let i=0;i<30;i++){const x=-110+i*8.6+rnd(i)*3,z=-14-rnd(i+5)*8,hw=5.5+rnd(i+1)*3,hh=4.2+rnd(i+2)*2.6;const hse=mkHouse(hw,hh,5.5,HC[i%HC.length],RC[i%RC.length]);hse.g.position.set(x,0,z);ROAD.add(hse.g);}
 for(let x=-100;x<=150;x+=22)mkLamp(x,-9.5,ROAD);
 scenery(ROAD,30,{trees:34,xspan:170});
 for(let i=0;i<22;i++)snowMound(-110+i*13+rnd(i)*5,10+rnd(i+8)*3,.9+rnd(i+3)*.8,ROAD);}
// foreground: a second street with escort vans, and the house convoy that appears for "still moving"
{const rd=new THREE.Mesh(new THREE.PlaneGeometry(420,9),new THREE.MeshStandardMaterial({color:'#8a90bc',roughness:.95}));rd.rotation.x=-Math.PI/2;rd.position.set(30,.05,17);rd.receiveShadow=true;rd.userData.noInk=true;ROAD.add(rd);
 for(let i=0;i<60;i++)plane(2.6,.26,flat('#fff3b8',1.05),-120+i*6,.075,17,ROAD).rotation.x=-Math.PI/2;
 for(const z of[13.2,20.8])plane(420,.3,flat('#c4c8ec'),30,.07,z,ROAD).rotation.x=-Math.PI/2;
 for(const z of[10.5,24.5])rbx(420,.8,2.6,.35,std('#ffffff',.95,0,.1),30,.3,z,ROAD);}
function mkVan(col:string){const g=new THREE.Group();rbx(5,2,2.4,.25,std(col,.5),0,1.7,0,g);rbx(2,1.6,2.3,.3,std(col,.5),2.6,1.5,0,g);plane(1.2,.8,flat('#243a66'),3.62,1.8,0,g,Math.PI/2);for(const [a,b] of[[-1.6,-1],[-1.6,1],[1.8,-1],[1.8,1]])cyl(.55,.5,WHEELM,a,.55,b*1.1,g,12).rotation.x=Math.PI/2;
 const bc=noInk(new THREE.Mesh(new THREE.SphereGeometry(.35,10,8),new THREE.MeshBasicMaterial({color:'#ff9a1a',toneMapped:false})));bc.position.set(1,3.0,0);g.add(bc);(g as any).bc=bc;g.add(rbx(.5,.3,1.4,.05,std('#2a2d40',.6),1,2.8,0));return g;}
const VANS=[-9,17].map((o,i)=>{const v=mkVan(i?'#ff9a1a':'#ffd23f');v.position.z=18.2;ROAD.add(v);return {v,o};});
const CONV=[0,1,2,3].map(i=>{const g=new THREE.Group();const tr=new THREE.Group();rbx(10,.8,6,.15,std('#ff9a1a',.5),0,1.0,0,tr);const wh:THREE.Object3D[]=[];for(const s_ of[-1,1])for(let k=0;k<8;k++){const w=new THREE.Group();w.position.set(-4.4+k*1.25,.4,s_*2.7);const m=new THREE.Mesh(WGEO,WHEELM);m.rotation.x=Math.PI/2;m.castShadow=true;w.add(m);tr.add(w);wh.push(w);}
 g.add(tr);const h=mkHouse(7.6+i*.3,[5,5.8,4.6,5.4][i],5.2,HC[(i*2)%HC.length],RC[i%RC.length]);h.g.position.y=1.4;g.add(h.g);g.position.z=17.6;ROAD.add(g);return {g,wh,i};});
// the new foundation (ready and waiting at the end of the road) and its filler wall
const NEWP=mkPiers(ROAD,X_STOP);
const FILL=rbx(18.4,2.0,10.4,.15,std('#8d88ad',.8),X_STOP+2.3,1.0,0,ROAD);const FILLS=rbx(18.6,.2,10.6,.08,SNOWM,X_STOP+2.3,2.02,0,ROAD);
// billboard at the new site (brand sign #2)
const SIGN_N=brandSign({w:9.4,h:2.3,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});
const BILL=new THREE.Group();ROAD.add(BILL);for(const s of[-1,1])rbx(.4,5.4,.4,.08,std('#394466',.5),s*4.4,2.7,0,BILL);rbx(10.4,3.2,.4,.12,std('#2a2f55',.6),0,5.6,-.1,BILL);SIGN_N.position.set(0,5.6,.15);BILL.add(SIGN_N);BILL.position.set(X_STOP+16.8,0,-5);
// ================= OLD site (the church waiting on its old piers) =================
const OLD=SC.old;
{OLD.position.x=0;
 for(let i=0;i<22;i++){const x=OX-90+i*9+rnd(i+30)*3,z=-16-rnd(i+8)*10;if(Math.abs(x-OX)<14&&z>-24)continue;const hse=mkHouse(5.5+rnd(i)*3,4.2+rnd(i+2)*2.4,5.5,HC[(i+2)%HC.length],RC[i%RC.length]);hse.g.position.set(x,0,z);OLD.add(hse.g);}
 for(let i=0;i<10;i++){const x=OX-60+i*13+rnd(i+11)*5,z=16+rnd(i+9)*4;const hse=mkHouse(5+rnd(i+4)*3,4+rnd(i+6)*2,5,HC[(i+4)%HC.length],RC[(i+1)%RC.length]);hse.g.position.set(x,0,z);hse.g.rotation.y=.12*(i%2?1:-1);if(Math.abs(x-OX)>22)OLD.add(hse.g);}
 scenery(OLD,OX,{trees:36,xspan:150,zmin:-80,zmax:-26});
 const rd=new THREE.Mesh(new THREE.PlaneGeometry(380,10),new THREE.MeshStandardMaterial({color:'#9aa2c8',roughness:.95}));rd.rotation.x=-Math.PI/2;rd.position.set(OX,.05,16);rd.receiveShadow=true;rd.userData.noInk=true;OLD.add(rd);
 for(let x=OX-80;x<=OX+80;x+=22)mkLamp(x,-11,OLD);
 for(let i=0;i<14;i++)snowMound(OX-70+i*11+rnd(i)*4,24+rnd(i+8)*4,.9+rnd(i+3)*.8,OLD);}
const OLDP=mkPiers(OLD,OX);
// ================= the hero church + transport (shared between ROAD and OLD) =================
const ASM=new THREE.Group();scene.add(ASM);
const CH=mkChurch();ASM.add(CH);
const TRN=[mkTrain(2.4,22,true),mkTrain(-2.4,22)];TRN.forEach(t=>{t.g.position.x=2;ASM.add(t.g);});
const BEAMS=BEAMX.map(x=>{const b=mkBeam();b.position.set(x,2.3,0);ASM.add(b);return b;});
const JACKS=[[-5,3.2],[-5,-3.2],[8.5,3.2],[8.5,-3.2]].map(([x,z])=>{const j=mkJack();j.position.set(x,0,z);scene.add(j);return j;});
// the banner on the near deck side (brand sign #1, middle third)
const SIGN_T=brandSign({w:16.4,h:1.1,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:false});SIGN_T.position.set(2.3,-.65,(9+.6)/2+.03);CH.add(SIGN_T);
// ================= MINE view =================
const MINE=SC.mine;
{const CHB=mkChurch();CHB.position.set(MX-14,3.3,-4);CHB.scale.setScalar(.82);MINE.add(CHB);rbx(20,2.0,10.4,.15,std('#8d88ad',.8),MX-14+1.9,1.0,-4,MINE);
 for(let i=0;i<14;i++){const x=MX-52+i*7+rnd(i)*2,z=-16+rnd(i+3)*16+(i%2?6:0);if(Math.abs(x-(MX-14))<13&&Math.abs(z+4)<10)continue;const hse=mkHouse(5+rnd(i)*3,4+rnd(i+2)*2.4,5,HC[i%HC.length],RC[i%RC.length]);hse.g.position.set(x,0,z);MINE.add(hse.g);}
 for(let i=0;i<5;i++)mkLamp(MX-48+i*12,8,MINE);
 const rd=new THREE.Mesh(new THREE.PlaneGeometry(200,8),new THREE.MeshStandardMaterial({color:'#9aa2c8',roughness:.95}));rd.rotation.x=-Math.PI/2;rd.position.set(MX-10,.05,10);rd.receiveShadow=true;rd.userData.noInk=true;MINE.add(rd);
 // the mine: terraced rust-red mountain, headframe, conveyor, sheds, ore trucks
 const MC=V(MX+40,0,-52);const tiers=[[66,54,7,'#c9472b'],[54,44,6,'#e0793f'],[44,36,6,'#b5391f'],[34,27,5,'#d9633a'],[23,18,5,'#a8321e']];let yy=0;
 for(const [rb,rt,h,c] of tiers){const m=new THREE.Mesh(new THREE.CylinderGeometry(rt,rb,h,28),std(c as string,.85,0,.12));m.position.set(MC.x,yy+h/2,MC.z);m.castShadow=m.receiveShadow=true;MINE.add(m);const sn=new THREE.Mesh(new THREE.CylinderGeometry(rt*.99,rt*.99,.5,28),SNOWM);sn.position.set(MC.x,yy+h+.15,MC.z);MINE.add(sn);yy+=h;}
 const HF=new THREE.Group();const hm=std('#2d6be0',.4,.4,.1);for(const [a,b] of[[-3,-3],[3,-3],[-3,3],[3,3]])rbx(.6,16,.6,.08,hm,a*.5,8,b*.5,HF);rbx(4,.5,4,.1,hm,0,16,0,HF);for(let k=0;k<4;k++){const c=rbx(.4,4.6,.4,.04,hm,0,2+k*3.6,0,HF);c.rotation.z=k%2?.5:-.5;c.position.x=(k%2?1:-1)*.2;}
 const wheel=new THREE.Mesh(new THREE.TorusGeometry(2.2,.35,10,24),std('#ffc233',.4,.6,.15));wheel.position.set(0,17.4,0);HF.add(wheel);(HF as any).wheel=wheel;HF.position.set(MC.x-6,yy,MC.z+4);MINE.add(HF);(MINE as any).HF=HF;
 for(let i=0;i<4;i++)rbx(8+i*1.5,4.5,5,.3,std(['#e8e2d4','#3fc7bd','#e8e2d4','#ffd23f'][i],.6),MC.x-52+i*11,2.3,MC.z+40+i%2*4,MINE);
 for(let i=0;i<5;i++)plane(1.2,1.4,flat('#ffd36a',1.2),MC.x-52+i*9,3,MC.z+42.6,MINE);
 const cv0=rbx(60,1.2,2,.1,std('#394466',.6),MC.x-20,16,MC.z+30,MINE);cv0.rotation.z=.3;cv0.position.y=20;
 (MINE as any).trucks=[0,1,2].map(i=>{const t=new THREE.Group();rbx(3.4,1.6,2.2,.2,std('#ff9a1a',.5),0,1.7,0,t);rbx(1.6,1.3,2.0,.2,std('#2d6be0',.5),1.9,1.5,0,t);for(const [a,b] of[[-1,-1],[-1,1],[1,-1],[1,1]])cyl(.55,.5,WHEELM,a*1.1,.55,b*1.0,t,12).rotation.x=Math.PI/2;t.userData.i=i;MINE.add(t);return t;});
 scenery(MINE,MX,{trees:26,xspan:150,zmin:-48,zmax:-24,hills:false});
 for(let i=0;i<8;i++)snowMound(MX-60+i*14,20+rnd(i)*4,1.1,MINE);}
// ================= CUTAWAY =================
const CUT=SC.cut;const CUTP=[{n:'L',x0:-11,x1:-3.6},{n:'M',x0:-3.6,x1:3.6},{n:'R',x0:3.6,x1:11}].map(p=>{const g=new THREE.Group();g.position.x=CX;CUT.add(g);const w=p.x1-p.x0,cxm=(p.x0+p.x1)/2;
 const layer=(y0:number,y1:number,c:string,e=0)=>{const b=bx(w,y0-y1,6,std(c,.85,0,e),cxm,(y0+y1)/2,-3,g);b.castShadow=false;return b;};
 layer(0,-.9,'#ffffff',.14);layer(-.9,-4.8,'#8a5236',.1);layer(-4.8,-12.4,'#4c4c92',.12);layer(-12.4,-16,'#33336e',.1);
 // iron ore body (red) sloping through the rock, tunnels (dark with warm lights)
 const ore=bx(w,2.6,6.02,std('#e5452a',.5,0,.4),cxm,-8.4-(cxm*.12),-3,g);ore.rotation.z=-.12;
 const tun=bx(w,1.5,6.04,std('#171220',.9),cxm,-11.6,-3,g);const tun2=bx(w,1.5,6.04,std('#171220',.9),cxm,-6.4,-3,g);void tun;void tun2;
 for(let i=0;i<4;i++)plane(.28,.28,flat('#ffd36a',1.6),p.x0+.9+i*(w/4),-10.95,.03,g).position.x+=0;
 return {...p,g,w,cxm};});
{const back=plane(22.4,16.4,flat('#120d1c'),CX,-8,-6.2,CUT);}
const CUTH=[[-8,0],[-1.6,0],[1.8,0],[8,0]].map(([x],i)=>{const h=mkHouse(3.6,3.2,3.4,HC[(i*2+1)%HC.length],RC[i%RC.length]);const grp=i===1||i===2?CUTP[1].g:i===0?CUTP[0].g:CUTP[2].g;h.g.position.set(x,0,-1.8);grp.add(h.g);h.g.position.x=x;return h;});
for(const [x,s] of[[-10.2,1],[10.4,1.1],[-9.8,.8]]){const p=mkPine(s,1);p.position.set(CX+x,0,-4.2);CUT.add(p);}
for(let i=0;i<8;i++){const p=mkPine(1.2,i);p.position.set(CX-30+i*8,0,-24-rnd(i)*10);CUT.add(p);}
const CRK=new THREE.Group();CUT.add(CRK);const CRKS:{m:any,t0:number}[]=[];
{const mk=(pts:[number,number][],t0:number)=>{for(let i=1;i<pts.length;i++){const l=PR.link(.075,flat('#ffffff',1.6),CRK);l.set(V(CX+pts[i-1][0],pts[i-1][1],.12),V(CX+pts[i][0],pts[i][1],.12));noInk(l.mesh);CRKS.push({m:l.mesh,t0:t0+i*.05});}};
 const k0=L3+1.0;mk([[-3.6,-5.6],[-3.9,-4.2],[-3.5,-3.0],[-3.9,-1.7],[-3.4,-.9],[-3.6,0.3]],k0);mk([[3.6,-5.6],[3.9,-4.2],[3.4,-3.0],[3.8,-1.7],[3.5,-.9],[3.6,0.3]],k0+.1);mk([[-.2,-4.8],[.3,-3.6],[-.4,-2.4],[.2,-1.4]],k0+.3);mk([[-3.6,-5.6],[-2.2,-5.1],[-.6,-5.3],[1.4,-4.9],[3.6,-5.6]],k0+.15);}
const CART=new THREE.Group();rbx(1.6,.8,1.1,.1,std('#ff9a1a',.5),0,0,0,CART);for(let i=0;i<3;i++){const o=new THREE.Mesh(new THREE.SphereGeometry(.34,10,8),std('#e5452a',.5,0,.4));o.position.set(-.4+i*.4,.5,0);CART.add(o);}for(const a of[-.55,.55])cyl(.22,.2,WHEELM,a,-.4,.5,CART,10).rotation.x=Math.PI/2;CART.position.z=-.5;CUT.add(CART);
const MINER=new THREE.Group();rbx(.5,1.3,.5,.1,std('#ffd23f',.5),0,.65,0,MINER);cyl(.3,.2,std('#ffd23f',.4),0,1.45,0,MINER,10);MINER.position.set(CX+7.8,-11.0,-.6);CUT.add(MINER);
// ================= DIAGRAM scene =================
const DIAG=SC.diag;
{scenery(DIAG,DX,{trees:30,xspan:70,zmin:-70,zmax:-18});for(let i=0;i<10;i++){const hse=mkHouse(5,4.2,5,HC[i%HC.length],RC[i%RC.length]);hse.g.position.set(DX-45+i*10,0,-30-rnd(i)*8);DIAG.add(hse.g);}
 for(let i=0;i<8;i++)snowMound(DX-30+i*9,12+rnd(i)*3,1,DIAG);}
const drawDiag=(p:number,ph:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#11304a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.025;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);
 if(ph===0){PR.fitText(c,'2004',w/2,h*.5,w*.86,h*.62,'#ffd23f','#14101c',900,.07);return;}
 PR.fitText(c,'2004 PLAN',w/2,h*.12,w*.7,h*.12,'#ffffff','#14101c',900,.08);
 const sq=(x:number,y:number,col:string,a=1)=>{c.globalAlpha=a;c.fillStyle=col;c.beginPath();c.roundRect(x,y,w*.065,w*.065,6);c.fill();c.strokeStyle='#14101c';c.lineWidth=4;c.stroke();c.globalAlpha=1;};
 // OLD block (left) and NEW block (right); the old block slides east along the arrow
 const gx=(i:number)=>i%3*w*.08,gy=(i:number)=>Math.floor(i/3)*w*.08;
 for(let i=0;i<9;i++){sq(w*.62+gx(i),h*.4+gy(i)-h*.0,'#ffd23f',.25);}
 PR.fitText(c,'NEW',w*.62+w*.115,h*.34,w*.3,h*.1,'#ffd23f','#14101c',900,.1);PR.fitText(c,'OLD',w*.1+w*.115,h*.34,w*.3,h*.1,'#9ab0d8','#14101c',900,.1);
 for(let i=0;i<9;i++){const dx=(w*.52)*p;sq(w*.1+gx(i)+dx,h*.4+gy(i),p<.98?'#8ea4d0':'#ffd23f');}
 c.strokeStyle='#ff8a1f';c.lineWidth=h*.035;c.beginPath();c.moveTo(w*.12,h*.8);c.lineTo(w*.82,h*.8);c.stroke();c.fillStyle='#ff8a1f';c.beginPath();c.moveTo(w*.9,h*.8);c.lineTo(w*.78,h*.72);c.lineTo(w*.78,h*.88);c.fill();
 PR.fitText(c,'3 KM',w*.5,h*.68,w*.34,h*.13,'#ffffff','#14101c',900,.09);PR.fitText(c,'EAST',w*.5,h*.92,w*.2,h*.07,'#ff8a1f','#14101c',900,.08);};
const DBOARD=PR.board(7.4,8.2,drawDiag(0,0),{frame:'#2a1a12',legH:3,px:1024});DBOARD.g.position.set(DX-1.8,5.0,0);DIAG.add(DBOARD.g);let dk='';
// ================= REBUILD scene =================
const REB=SC.reb;
{scenery(REB,RX,{trees:26,xspan:60,zmin:-60,zmax:-16});for(let i=0;i<8;i++){const hse=mkHouse(5,4.2,5,HC[(i+3)%HC.length],RC[i%RC.length]);hse.g.position.set(RX-40+i*11,0,-26-rnd(i)*8);REB.add(hse.g);}for(let i=0;i<8;i++)snowMound(RX-24+i*8,10+rnd(i)*3,1,REB);}
const RH=mkHouse(8,6,6.5,'#ffcf3a','#b8452c');REB.add(RH.g);
RH.parts.forEach((p,i)=>{(p as any).sc=V((rnd(i*3+1)-.5)*12,2+rnd(i*3+2)*6,(rnd(i*3+3)-.5)*3);(p as any).sr=V((rnd(i+9)-.5)*3,(rnd(i+7)-.5)*3,(rnd(i+5)-.5)*3);});
// ================= CAST =================
const mkBean=(name:string,suit:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit,seed,hairColor:'#2a1a12',...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const OSUIT='#ff7a1a';
const OLLE=mkBean('olle',OSUIT,3,{hair:undefined,headwear:'cap',hwColor:'#ffd23f',hwTrim:'#c8420f',paint:brandShirt(undefined,OSUIT,{scale:1.3,y:.84}),pants:'#1c2038'});
const SOFIA=mkBean('sofia','#17b3a6',22,{hair:undefined,headwear:'beanie',hwColor:'#e5457a',pants:'#2a2a4a'});
const ST=POSES.stand.pose;
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),face,snap:true} as any,{f:F(t),d:d||undefined,snap:d===0,pose} as any);};   // face snaps (never a half-blended face on screen), pose blends
const HOLD={rh:[.45,.62,.62] as [number,number,number],lh:[-.4,.2,.3] as [number,number,number]};
K(OLLE,0,'alert',{...ST,...HOLD});
K(OLLE,L4,'alert',{...POSES.point.pose,twist:-.15,hy:.2},8);K(OLLE,T_MOVE,'smug',{...POSES.point.pose,twist:-.35,hy:.3,rh:[1.05,1.0,.52]},10);K(OLLE,T_3KM+.2,'proud',{...POSES.point.pose,twist:-.3,hy:.25,rh:[1.1,.78,.45]},10);
K(OLLE,L5,'alert',{...ST,...HOLD},8);K(OLLE,L6,'alert',{...ST,...HOLD,hy:-.2},8);K(OLLE,T_SELF,'content',{...ST,...HOLD,rh:[.5,.78,.62],hy:-.15},10);
K(OLLE,L7,'alert',{...ST,...HOLD},8);K(OLLE,L8,'alert',{...ST,...HOLD},6);K(OLLE,T(81),'beam',{...POSES.cheer.pose},8);
K(OLLE,L10,'content',{...ST,rh:[.5,.5,.5]},10);K(OLLE,T_MV,'smile',{...ST,lh:[-1.0,.7,.5],hy:-.3,twist:.25},8);K(OLLE,T_STAY,'smug',{...ST,rh:[1.0,.7,.5],hy:.3,twist:-.25},8);K(OLLE,T_WHY,'beam',{...ST,rh:[.9,1.1,.45],lh:[-.9,1.1,.45]},8);
K(SOFIA,0,'neutral',{...ST});K(SOFIA,L5,'content',{...ST,rh:[.6,.62,.5],hy:.2},10);K(SOFIA,T_REB,'smile',{...POSES.cheer.pose,lh:[-.5,.6,.3]},8);K(SOFIA,L10,'worry',{...ST,lh:[-.4,.5,.55],rh:[.4,.5,.55],hy:-.3},10);K(SOFIA,T_MV,'think',{...POSES.thinkChin.pose},10);K(SOFIA,T_STAY,'worry',{...POSES.thinkChin.pose,hy:.3},10);K(SOFIA,T_WHY,'smile',{...ST,rh:[.9,1.05,.4]},8);
// the remote
const REMOTE=new THREE.Group();{rbx(.5,.26,.7,.08,std('#1c1f2a',.5),0,0,0,REMOTE);const led=noInk(new THREE.Mesh(new THREE.SphereGeometry(.07,8,6),flat('#46ff6a',2.2)));led.position.set(0,.16,.1);REMOTE.add(led);const ant=cyl(.025,.8,std('#1c1f2a',.5),.18,.45,-.2,REMOTE,6);void ant;(REMOTE as any).led=led;REMOTE.visible=false;scene.add(REMOTE);}
// ================= BOARDS =================
const B={
 hook:label2('A CHURCH.','ON WHEELS.','#c0392b',7.2,2.7),
 kiruna:label2('KIRUNA','SWEDEN','#1c4f8a',6.2,2.5),mine:label('IRON MINE','#a8321e',5.8,1.4),
 weak:label('WEAK GROUND','#c0392b',7.2,1.5),
 reb:label('REBUILD','#1c7a3e',5.2,1.5),prot:label('PROTECTED','#c0392b',6.4,1.5),
 y1912:PR.board(4.6,2.0,(c,w,h)=>{PR.frameDraw('#6a3a14','#ffd23f')(c,w,h);PR.fitText(c,'1912',w/2,h*.52,w*.86,h*.72,'#ffd23f','#14101c',900,.08);},{frame:'#2a1a12'}),
 apart:label('NOT TAKEN APART','#c0392b',8.6,1.5),whole:label('LIFTED WHOLE','#1c7a3e',7.4,1.5),steel:label('STEEL BEAMS','#1c4f8a',6.6,1.5),self:label('SELF-PROPELLED','#a86a00',8.2,1.5),
 piece:label('IN ONE PIECE','#1c7a3e',7.2,1.55),still:label('STILL MOVING','#a86a00',7.2,1.5),y2035:label('PLAN: 2035','#1c4f8a',6.2,1.55),
};
Object.values(B).forEach(b=>{b.g.visible=false;scene.add(b.g);});
const dyn=(w:number,h:number,fn:(v:number)=>(c:CanvasRenderingContext2D,W_:number,H_:number)=>void)=>{const b=PR.board(w,h,fn(0),{frame:'#2a1a12'});b.g.visible=false;scene.add(b.g);let k=-1;return {...b,upd:(v:number)=>{if(v!==k){k=v;b.redraw(fn(v));}}};};
const SPEED=dyn(7.2,2.4,(v)=>(c,w,h)=>{PR.frameDraw('#10131c','#ffd23f')(c,w,h);PR.fitText(c,v>=.5?'0.5':v.toFixed(1),w*.36,h*.5,w*.5,h*.7,'#46ff6a','#050a18',900,.06);PR.fitText(c,'KM/H',w*.8,h*.52,w*.34,h*.36,'#ffffff','#050a18',900,.08);});
const DAYS=dyn(6.4,2.4,(v)=>(c,w,h)=>{PR.frameDraw('#10131c','#ffd23f')(c,w,h);PR.fitText(c,'2 DAYS',w/2,h*.5,w*.84,h*.66,'#ffd23f','#050a18',900,.07);});
const KM=dyn(6.8,2.4,(v)=>(c,w,h)=>{PR.frameDraw('#10131c','#ffd23f')(c,w,h);PR.fitText(c,v.toFixed(1),w*.38,h*.5,w*.5,h*.7,'#4ad8ff','#050a18',900,.06);PR.fitText(c,'KM',w*.8,h*.52,w*.3,h*.4,'#ffffff','#050a18',900,.08);});
const QB=dyn(9.4,3.1,(v)=>(c,w,h)=>{c.fillStyle='#14101c';c.fillRect(0,0,w,h);const half=(x:number,t:string,col:string,on:boolean)=>{c.globalAlpha=on?1:.55;c.fillStyle=col;c.beginPath();c.roundRect(x,h*.08,w*.43,h*.84,26);c.fill();c.globalAlpha=1;c.strokeStyle=on?'#ffd23f':'#14101c';c.lineWidth=h*.05;c.stroke();PR.fitText(c,t,x+w*.215,h*.5,w*.34,h*.5,'#ffffff','#14101c',900,.09);};
 half(w*.03,'MOVE','#1c7a3e',v>=1&&v<2||v>=3);half(w*.54,'STAY','#c0392b',v>=2);PR.fitText(c,'OR',w/2,h*.5,w*.08,h*.2,'#ffd23f','#14101c',900,.1);});
const TELL=label('TELL US WHY','#1c4f8a',7.4,1.5);scene.add(TELL.g);
// ================= SNOW (small soft flakes, pure function of time) =================
const flake=PR.tex(PR.cv(64,64,(c)=>{const g=c.createRadialGradient(32,32,2,32,32,30);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.5,'rgba(255,255,255,.8)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,64,64);}));
const SNOW=[{n:150,px:3.2},{n:80,px:5.5},{n:34,px:9}].map(({n,px},k)=>{const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));const m=new THREE.PointsMaterial({map:flake,size:px*W/540,sizeAttenuation:false,transparent:true,opacity:.9,depthWrite:false,toneMapped:false,fog:false,color:'#ffffff'});const pts=new THREE.Points(geo,m);pts.frustumCulled=false;pts.userData.noInk=true;pts.layers.set(3);scene.add(pts);return {pts,n,k};});
function snowAt(t:number){const q=camera.quaternion;const fw=V(0,0,-1).applyQuaternion(q),rt=V(1,0,0).applyQuaternion(q),up=V(0,1,0).applyQuaternion(q);const hh0=Math.tan(camera.fov*Math.PI/360);
 for(const s of SNOW){const arr=(s.pts.geometry.attributes.position as THREE.BufferAttribute).array as Float32Array;for(let i=0;i<s.n;i++){const r1=rnd(i*3+s.k*91),r2=rnd(i*3+1+s.k*91),r3=rnd(i*3+2+s.k*91);const d=7+r1*(s.k===2?14:s.k===1?32:60);const hh=hh0*d,ww=hh*W/H;
  const xo=((r2+Math.sin(t*.9+r3*9)*.012*(1+s.k))*2-1)*ww*1.05;const yo=((((r3-t*(.07+.05*s.k+.03*r1)/ (hh*.06+1)*8)%1)+1)%1*2-1)*hh;
  arr[i*3]=camera.position.x+fw.x*d+rt.x*xo+up.x*yo;arr[i*3+1]=camera.position.y+fw.y*d+rt.y*xo+up.y*yo;arr[i*3+2]=camera.position.z+fw.z*d+rt.z*xo+up.z*yo;}
  s.pts.geometry.attributes.position.needsUpdate=true;}}
// ================= STATE =================
const ax=(t:number)=>{const ta=25.6;if(t<ta)return X_STOP-1.95-3*(ta-t);const k=clamp((t-ta)/1.3);return X_STOP-1.95*(1-k)*(1-k);};
const walkD=(t:number)=>ax(t);
const sceneOf=(t:number)=>t<L2?'road':t<L3?'mine':t<L4?'cut':t<L5?'diag':t<T_PROT?'reb':t<L7?'old':t<L9?'road':'road';
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
type Spec={a:number,sc:string,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,rp?:number,rl?:number,sh?:number,ol?:(t:number)=>[number,number,number,number?,number?],so?:[number,number,number,number?],asm?:boolean};
const roadRel=(k:number)=>(t:number)=>k*ax(t);
const SHOTS:Spec[]=[
 /*1 hook*/ {a:0,sc:'road',pos:[[26+.3*ax(0),12,58],[24+.3*ax(0),11.4,54]],look:[[4.5+.3*ax(0),6.6,0],[4.5+.3*ax(0),6.8,0]],fov:[44,43],rp:.7,rl:.7,sh:34,e:ease.out},
 /*2 Kiruna beside a giant iron mine*/ {a:L2,sc:'mine',pos:[[MX-30,18,66],[MX-6,34,72]],look:[[MX+12,10,-30],[MX+28,13,-40]],fov:[46,48],dof:1.3,sh:70},
 /*3 weakened ground (cutaway)*/ {a:L3,sc:'cut',pos:[[CX-6,-4,44],[CX+2,-6,40]],look:[[CX,-6,0],[CX,-6,0]],fov:[48,50],dof:1.5,sh:26},
 /*4 plan 2004*/ {a:L4,sc:'diag',pos:[[DX+1.5,3.4,28],[DX-.2,3.8,25]],look:[[DX,4.0,0],[DX-.4,4.2,0]],fov:[44,43],dof:1.5,sh:20,ol:(t)=>[DX+3.3,1.5,-.55,1.3]},
 /*5a houses can be rebuilt*/ {a:L5,sc:'reb',pos:[[RX+3,5.4,40],[RX+1,5.6,36]],look:[[RX,3.8,0],[RX,3.9,0]],fov:[44,43],dof:1.5,sh:20,so:[RX-6.5,6,.5,1.35]},
 /*5b protected wooden church*/ {a:T_PROT,sc:'old',pos:[[OX+20,11,58],[OX+16,10,54]],look:[[OX+2.5,6.8,0],[OX+2.5,7,0]],fov:[44,43],dof:1.1,sh:34},
 /*5c from 1912*/ {a:T_1912,sc:'old',pos:[[OX+24,6,36],[OX+19,9,31]],look:[[OX+5,9,0],[OX+7,12,0]],fov:[46,46],dof:1.3,sh:30},
 /*6a not taken apart*/ {a:L6,sc:'old',pos:[[OX-14,10,54],[OX-4,10,56]],look:[[OX+2,6.8,0],[OX+3,7,0]],fov:[44,44],dof:1.1,sh:34},
 /*6b lifted onto steel beams*/ {a:T_LIFT,sc:'old',pos:[[OX+14,2.6,40],[OX+9,3,36]],look:[[OX+2,5.6,0],[OX+3,5.4,0]],fov:[48,46],dof:1,sh:30},
 /*6c self-propelled trailers*/ {a:T_STEEL+.55,sc:'old',asm:true,pos:[[OX+8,8,50],[OX+5,8,47]],look:[[OX+2,5.4,0],[OX+3,5.6,0]],fov:[46,44],dof:1.2,sh:34,ol:(t)=>[OX+1,19.5,.45,1.35]},
 /*7a half a kilometre an hour*/ {a:L7,sc:'road',pos:[[2,10,46],[6,10,44]],look:[[2,6,0],[4,6,0]],fov:[48,46],rp:.9,rl:.95,sh:34,ol:(t)=>[ax(t)+2,19.5,1.25,1.35,walkD(t)]},
 /*7b two days*/ {a:T_DAYS,sc:'road',pos:[[20,11,52],[18,11,50]],look:[[2.5,6.8,0],[2.5,7,0]],fov:[44,43],rp:.9,rl:.95,sh:34},
 /*7c five kilometres*/ {a:T_5KM,sc:'road',pos:[[-26,10,52],[-18,10,50]],look:[[-4,6.5,0],[0,6.8,0]],fov:[48,46],rp:.85,rl:.9,sh:34},
 /*8 arrived in one piece*/ {a:L8,sc:'road',pos:[[X_STOP+22,10,52],[X_STOP+16,11,48]],look:[[X_STOP+3,6.8,0],[X_STOP+3,7.2,0]],fov:[46,44],dof:1.1,sh:34,ol:(t)=>[X_STOP+3+(ax(t)-X_STOP)*1,19.5,.7,1.35,walkD(t)]},
 /*9a still moving*/ {a:L9,sc:'road',pos:[[X_STOP-26,9,58],[X_STOP-14,10,56]],look:[[X_STOP-8,5.5,10],[X_STOP,6,8]],fov:[48,46],dof:1.3,sh:46},
 /*9b 2035*/ {a:T_PLAN,sc:'road',pos:[[X_STOP-12,10,60],[X_STOP-2,11,58]],look:[[X_STOP-4,5.5,10],[X_STOP+2,6,8]],fov:[50,48],dof:1.4,sh:46},
 /*10 question*/ {a:L10,sc:'road',pos:[[X_STOP+9,10,64],[X_STOP+7,10.4,62]],look:[[X_STOP+6.5,7.4,0],[X_STOP+6.5,7.6,0]],fov:[52,50],dof:1.4,sh:34,ol:(t)=>[X_STOP+6.5,21,-.25,2.0],so:[X_STOP-1.5,21.5,.3,1.9]},
];
const CUTF=SHOTS.map(s=>s.a);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUTF[i],b=i<SHOTS.length-1?CUTF[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const t=f/30;const k=(s.e||ease.drift)(clamp((t-a)/(b-a)));const rp:P=[(s.rp||0)*ax(t)*(s.sc==='road'?1:0),0,0],rl:P=[(s.rl||0)*ax(t)*(s.sc==='road'?1:0),0,0];return cam(add3(lerp3(s.pos[0],s.pos[1],k),rp),add3(lerp3(s.look[0],s.look[1],k),rl),lerp(s.fov[0],s.fov[1],k),s.dof??1.2);}};});
const cutFrames=CUTF.map(F);
const shotAt=(t:number)=>{let i=0;for(let k=0;k<CUTF.length;k++)if(t>=CUTF[k])i=k;return i;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
let LOOKP=V();
const ovF=(b:{g:THREE.Group,w:number},v:boolean,t:number,t0:number,fx:number,fy:number,frac:number)=>{b.g.visible=v;if(!v)return;const q=camera.quaternion;const d=Math.max(3,camera.position.distanceTo(LOOKP)*.8);const hh=Math.tan(camera.fov*Math.PI/360)*d,ww=hh*W/H;
 const p=camera.position.clone().addScaledVector(V(0,0,-1).applyQuaternion(q),d).addScaledVector(V(1,0,0).applyQuaternion(q),fx*ww).addScaledVector(V(0,1,0).applyQuaternion(q),fy*hh);
 b.g.position.copy(p);b.g.quaternion.copy(q);b.g.scale.setScalar(frac*2*ww/(b.w+.5)*popS(t,t0));};
const BEANS=[OLLE,SOFIA];
const ASMVIS=(t:number)=>true;void ASMVIS;
function place(f:number){const t=f/30;const si=shotAt(t),sp=SHOTS[si];
 for(const n of Object.keys(SC))SC[n].visible=n===sp.sc;
 DOME.position.copy(camera.position);
 const road=sp.sc==='road',old=sp.sc==='old';
 // ---- church assembly: road convoy / old site lift
 ASM.visible=road||(old);
 const mined=sp.sc==='mine';void mined;
 let ox=road?ax(t):OX;
 ASM.position.set(ox,0,0);
 let cy=3.9,beams=true,trains=true,jacks=false;
 if(old){cy=3.3+1.4*smooth((t-(T_LIFT+.1))/1.1)-.8*smooth((t-22.25)/.55);beams=t>=T_STEEL-.35;trains=t>=T_STEEL+.2;jacks=t>=T_LIFT-.1&&t<T_STEEL+1.0;}
 else if(road){cy=3.9-.6*smooth((t-26.95)/.45);trains=t<L9;beams=t<L9;if(t>=L9)cy=3.3;}
 // sign #1 only while its train is on screen
 CH.position.set(0,cy,0);
 BEAMS.forEach((b,i)=>{const bz=old?13*(1-smooth((t-(T_STEEL-.35)-i*.06)/.6)):0;b.visible=beams;b.position.set(BEAMX[i],road&&t>=26.95?2.3-.6*smooth((t-26.95)/.45):2.3,bz);});
 const trx=old?-26*(1-smooth((t-(T_STEEL+.2)))*0+0)*(1-smooth((t-(T_STEEL+.2))/1.45)):0;
 TRN.forEach((tr,i)=>{tr.g.visible=trains;tr.g.position.set(2+trx,road&&t>=26.95?-.6*smooth((t-26.95)/.45):0,0);const dist=road?ox:trx;tr.wheels.forEach(w=>{w.rotation.z=-dist/.45;});});
 JACKS.forEach((j,i)=>{j.visible=old&&jacks;j.position.x=OX+(i<2?-5:8.5);const pb=cy-1.3;j.scale.y=Math.max(.2,(pb-.1)/2);j.position.y=0;});
 FILL.visible=FILLS.visible=road&&t>=L9;
 NEWP.visible=road&&t>=L8-.25&&t<L9;OLDP.position.y=old?-2.6*smooth((t-(T_STEEL+.85))/.5):0;
 // ---- mine
 {const HF:any=(MINE as any).HF;HF.wheel.rotation.z=t*1.4;(MINE as any).trucks.forEach((tk:THREE.Group)=>{const i=tk.userData.i;const u=((t*.12+i/3)%1);tk.position.set(MX+46-30+u*58,3+u*0,-58+30-u*38);tk.rotation.y=-Math.atan2(-38,58)+Math.PI/2*0+0;tk.rotation.y=Math.atan2(38,58);tk.position.y=0;});}
 // ---- cutaway: the middle block sinks, houses tilt, cracks open
 {const sink=smooth((t-(T_WEAK-.2))/1.4);const wob=Math.sin(t*38)*.025*Math.min(1,sink*(1-sink)*4);CUTP[1].g.position.y=-1.5*sink+wob;CUTP[0].g.position.y=-.25*sink;CUTP[2].g.position.y=-.35*sink;
  CUTH.forEach((h,i)=>{h.g.rotation.z=(i===1?.09:i===2?-.11:i===0?.03:-.03)*sink;});
  CRKS.forEach(c=>{c.m.visible=t>=c.t0;});CART.position.set(CX-8+((t*2.4)%16),-11.0,-.5);MINER.position.y=-11.0+Math.abs(Math.sin(t*5))*.12;}
 // ---- diagram board
 {const ph=t<T_MOVE-.05?0:1;const p=ph?smooth((t-T_MOVE-.15)/1.9):0;const key_=ph+':'+p.toFixed(2);if(key_!==dk){dk=key_;DBOARD.redraw(drawDiag(p,ph));}}
 // ---- rebuild house: intact, flies apart, rebuilds
 {const t0=L5+.05;RH.g.position.set(RX,0,0);const out_=smooth((t-t0)/.3)*(1-smooth((t-(t0+.42))/.6))*.6;RH.parts.forEach((p:any,i)=>{const k=out_;p.m.position.set(p.home.x+p.sc.x*k,p.home.y+p.sc.y*k,p.home.z+p.sc.z*k);p.m.rotation.set(p.rot.x+p.sr.x*k,p.rot.y+p.sr.y*k,p.rot.z+p.sr.z*k);});}
 // ---- sign #2 at the new site
 BILL.visible=road;
 VANS.forEach(({v,o},i)=>{v.visible=road&&t<L9;v.position.x=ax(t)+o+(i?0:0);v.rotation.y=0;(v as any).bc.visible=Math.floor(t*4+i)%2===0;v.children.forEach(c=>{if((c as any).geometry&&(c as any).geometry.type==='CylinderGeometry')c.rotation.z=-ax(t)/.55*0;});});
 CONV.forEach(c=>{c.g.visible=road&&t>=L9-.1&&t<L10;const x=X_STOP-60+4.4*(t-L9)+c.i*17;c.g.position.x=x;c.wh.forEach(w=>{w.rotation.z=-x/.4;});});
 // ---- cast
 const ol=sp.ol,so=sp.so;
 OLLE.root.visible=!!ol;SOFIA.root.visible=!!so;
 if(ol){const o=ol(t);OLLE.root.position.set(o[0],0,o[1]);OLLE.root.rotation.set(0,o[2],0);OLLE.root.scale.setScalar(o[3]??1.25);const wd=o[4];const mv=Math.abs(ax(t+.04)-ax(t-.04))>.01?1:0;OLLE.setWalk(wd??0,wd!==undefined?mv:0,.7);}
 if(so){SOFIA.root.position.set(so[0],0,so[1]);SOFIA.root.rotation.set(0,so[2],0);SOFIA.root.scale.setScalar(so[3]??1.25);SOFIA.setWalk(0,0);}
 // beans at the question shot stand on the road in front of the church
 REMOTE.visible=OLLE.root.visible&&(sp.sc==='old'||sp.sc==='road');
 // ---- boards
 const topy=.78,midy=.5;
 ovF(B.hook,t<L2&&!COVER,t,-1,0,topy,.62);
 ovF(B.kiruna,win(t,L2,T(15)),t,L2,0,topy,.6);ovF(B.mine,win(t,T(15),L3),t,T(15),0,topy,.56);
 ovF(B.weak,win(t,T_WEAK,L4),t,T_WEAK,0,topy,.74);
 ovF(B.reb,win(t,T_REB-.1,T_PROT),t,T_REB-.1,0,topy,.56);ovF(B.prot,win(t,T_PROT,T_1912),t,T_PROT,0,topy,.66);ovF(B.y1912,win(t,T_1912,L6),t,T_1912,0,topy-.04,.5);
 ovF(B.apart,win(t,L6,T_LIFT),t,L6,0,topy,.86);ovF(B.whole,win(t,T_LIFT,T_STEEL),t,T_LIFT,0,topy,.76);ovF(B.steel,win(t,T_STEEL,T_SELF),t,T_STEEL,0,topy,.68);ovF(B.self,win(t,T_SELF,L7),t,T_SELF,0,topy,.84);
 {const sv=clamp((t-L7-.05)/.9);SPEED.upd(Math.round(sv*5)/10);ovF(SPEED,win(t,L7,T_DAYS),t,L7,0,topy,.7);}
 {DAYS.upd(t>=T_DAYS+.28?2:1);ovF(DAYS,win(t,T_DAYS,T_5KM),t,T_DAYS,0,topy,.62);}
 {KM.upd(Math.round(clamp((t-T_5KM-.05)/.85)*50)/10);ovF(KM,win(t,T_5KM,L8),t,T_5KM,0,topy,.66);}
 ovF(B.piece,win(t,L8,L9),t,L8,0,topy,.72);
 ovF(B.still,win(t,L9,T_PLAN),t,L9,0,topy,.72);ovF(B.y2035,win(t,T_PLAN,L10),t,T_PLAN,0,topy,.62);
 {QB.upd(t>=T_STAY?2:t>=T_MV?1:0.5);const qv=t<T(106)?0:t<T_MV?.5:t<T_STAY?1:t<T_WHY?2:3;QB.upd(qv);ovF(QB,t>=L10+.1,t,L10+.1,0,topy-.02,.92);}
 ovF(TELL,t>=T_WHY,t,T_WHY,0,topy-.3,.78);
 snowAt(t);
}
const OCC=new THREE.Raycaster();let OCCL:THREE.Object3D[]=[];
const buildOcc=()=>{OCCL=[];for(const root of[ASM,OLD,ROAD,OLLE.root,SOFIA.root]){root.traverse(o=>{if((o as THREE.Mesh).isMesh&&!o.userData.noOcc&&!o.userData.noInk)OCCL.push(o);});}};
const occluded=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);const ws:THREE.Vector3[]=[V(0,0,0),V(-w*.45,-h*.4,0),V(w*.45,-h*.4,0),V(-w*.45,h*.4,0),V(w*.45,h*.4,0)].map(p=>p.applyMatrix4(o.matrixWorld));
 const cand=OCCL.filter(x=>{let v=x.visible;if(v)x.traverseAncestors(a=>{if(!a.visible)v=false;});return v;});
 for(const p of ws){const d=p.clone().sub(camera.position),L=d.length();OCC.set(camera.position,d.normalize());OCC.far=L-.15;const hit=OCC.intersectObjects(cand,false);if(hit.length)return true;}return false;};
const signBox=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);let x0=9,x1=-9,y0=9,y1=-9,behind=false;for(const [a,b] of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld).project(camera);if(p.z>1)behind=true;x0=Math.min(x0,p.x);x1=Math.max(x1,p.x);y0=Math.min(y0,p.y);y1=Math.max(y1,p.y);}return {x0,x1,y0,y1,w:(x1-x0)/2,inside:!behind&&x0>-.94&&x1<.94&&y0>-.94&&y1<.94};};
// the sign is only drawn while it is fully in frame and unobstructed (so a brand mark is never half-cut)
const faceOK=(o:THREE.Object3D)=>{const n=V(0,0,1).transformDirection(o.matrixWorld);const p=V().setFromMatrixPosition(o.matrixWorld);return n.dot(camera.position.clone().sub(p).normalize())>.2;};
function probe(){const res:any[]=[];
 const test=(id:string,o:THREE.Object3D)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const box=new THREE.Box3().setFromObject(o);const c=box.getCenter(V());const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(camera.position).toFixed(1)});};
 test('sign-trailer',SIGN_T);test('sign-new',SIGN_N);if(OLLE.root.visible)test('shirt-olle',OLLE.torso);
 for(const [id,o,w,h] of[['sign-trailer',SIGN_T,16.4,1.1],['sign-new',SIGN_N,9.4,2.3]] as [string,THREE.Object3D,number,number][]){let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)continue;const b=signBox(o,w,h);const r=res.find(q=>q.id===id);if(r){r.wf=+b.w.toFixed(2);r.inside=b.inside;}}
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;const sp=SHOTS[shotAt(t)];look(sp.sc==='mine'?L_MINE:sp.sc==='cut'?L_CUT:L_DAY);
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);LOOKP=c.look;
 place(f);scene.updateMatrixWorld(true);
 if(!OCCL.length)buildOcc();
 // beans, remote
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);scene.updateMatrixWorld(true);
 if(REMOTE.visible){const hp=OLLE.hands[1].getWorldPosition(V());REMOTE.position.copy(hp).add(V(0,.05,.18));REMOTE.rotation.set(-.4,OLLE.root.rotation.y,0);(REMOTE as any).led.visible=Math.floor(t*3)%2===0;}
 scene.updateMatrixWorld(true);
 SIGN_T.visible=ASM.visible&&signBox(SIGN_T,16.4,1.1).inside&&faceOK(SIGN_T)&&!occluded(SIGN_T,16.4,1.1);
 {const road=sp.sc==='road';BILL.visible=road&&signBox(SIGN_N,9.4,2.3).inside&&!occluded(SIGN_N,9.4,2.3)||false;if(road&&!BILL.visible){/* keep posts, hide only the sign */BILL.visible=true;SIGN_N.visible=false;}else SIGN_N.visible=true;}
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const sh=sp.sh??26;const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==sh){Object.assign(shc,{left:-sh,right:sh,top:sh,bottom:-sh,far:90+sh});shc.updateProjectionMatrix();}
 scene.updateMatrixWorld(true);
 Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
