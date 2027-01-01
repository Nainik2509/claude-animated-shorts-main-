import * as THREE from 'three';
import {stage,V,ready,clamp,smooth} from '../../engine/kit';
import {Bean,REST,v5,type CastOptions} from '../../engine/character';
import {POSES,act} from '../../engine/poses';
import {journey,ease,applyCam,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,debris,sparks,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryMaterial,libraryEnv,warmLibrary} from '../../templates/library/library';
import {box,cyl,lathe,col,std,paint,rnd} from '../../engine/world';
import * as SP from '../../engine/sunprops';
import words0 from './audio/words.json';
// "Delhi's Iron Pillar" Doodle Story Tales short (Hindi, Devanagari). Facts (Wikipedia "Iron pillar of Delhi", R. Balasubramaniam IIT Kanpur, Current Science):
// 7.21 m total height (1.12 m below ground), more than 6 tonnes, attributed to Chandragupta II (c.375-415 CE), forge-welded wrought iron, ~1,600 years.
// It does corrode: a protective crystalline iron hydrogen phosphate hydrate / misawite layer forms; in 1,600 years the film grew only ~1/20 mm.
// Every value below is a pure function of the frame number f. Cues are keyed to word times T(i).
const F=(s:number)=>Math.round(s*30);
const END=F(29.85);
const ENDS:Record<number,string>={2:'।',3:',',4:'।',8:'?',16:'।',19:',',23:'।',34:'।',37:',',43:'।',50:'।',55:',',66:'।',80:'।',89:'।',94:'?',100:'।'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(ENDS[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const NOCAPS=new URLSearchParams(location.search).get('nocaps')==='1';
const CX=200;
const SD=V(-.5,.6,.6).normalize();
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.035,.14,.31,.58,.83,.95,1],sat:[1.14,1.24,1.1],tintS:[.014,-.004],tintM:[.006,.004],tintH:[-.006,.012],vig:[.07,.55]},bloom:.55});
scene.fog=new THREE.Fog('#f4dcb0',95,260);
const L0={h:['#fff2dc','#d6b27c'] as [string,string],hi:1.1,k:'#ffe2b0',ki:2.9,kp:[-12,20,6,0,-4] as number[],r:'#d8ecff',ri:.6,env:.6,bg:'#7ac4ff',lit:'#fff1d6',shade:'#c4c6ea',rimc:'#e4f0ff',dir:[.45,.62,.64]};
const LC={...L0,kp:[CX-12,20,6,CX,0],ki:2.6};
const MODELS=['citysub.building-type-a','citysub.building-type-c','citysub.building-type-d','citysub.building-type-e','nature.tree_palmTall','nature.tree_palmDetailedTall','nature.plant_bushLarge','nature.flower_redA','nature.flower_yellowA','nature.flower_purpleA','nature.statue_column','nature.statue_columnDamaged'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','PavingStones092','Concrete034','Rock030']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:false,envIntensity:.62,rotation:1.4});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const grnd=(g:THREE.Object3D,m:THREE.Material,w:number,d:number,x:number,z:number)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,d),m);p.rotation.x=-Math.PI/2;p.position.set(x,0,z);p.receiveShadow=true;p.layers.set(3);g.add(p);return p;};
const dome=SP.skyDome(SD);scene.add(dome.mesh,dome.sun);
// ---------------- cast
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HSUIT='#2f6fe0';
const HERO=bean({name:'hero',suit:HSUIT,paint:brandShirt(undefined,HSUIT,{scale:1.2}),hair:'crop',hairColor:'#3a2418',seed:3});
const KING=bean({name:'king',suit:'#7a2f9a',collar:'#ffd23f',headwear:'cap',hwColor:'#ffcf3a',hwBrim:'#ffcf3a',seed:8,hairColor:'#1a1210',browThick:1});
const TCOL=['#e8432f','#18a07a','#f2b01e','#e86aa6','#1fa8d8','#f07a1a'];
const TOUR=TCOL.map((c,i)=>{const o:any={name:'t'+i,suit:c,seed:20+i,hairColor:['#2a1a12','#5a3a22','#1a1a1a','#8a5a2a'][i%4]};if(i%3===1){o.headwear='cap';o.hwColor=TCOL[(i+3)%6];o.hwBrim='#2a2a2a';}else o.hair=(['crop','slick','bun-small','ponytail-slim'] as any[])[i%4];if(i%3===2)o.dress=true;return bean(o);});
const BEANS=[HERO,KING,...TOUR];
BEANS.forEach(b=>{b.noBlinkUntil=END;});
// ================= COURT: Qutb-style courtyard with the pillar =================
const COURT=new THREE.Group();scene.add(COURT);
grnd(COURT,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#e8cc9c',hueMix:.5,sat:1.1,bright:1.3}),260,150,0,-30);
const sand=libraryMaterial('Concrete034',6,1,{look:'stylised',hue:'#e8a870',hueMix:.7,sat:1.1,bright:1.25});
// arcade wall: columns + lintel + arches
box(COURT,0,5.4,-16,76,.7,2.2,col('#d8884e',.6));box(COURT,0,10.9,-16,76,.7,2.2,col('#c8723c',.6));
for(let i=-7;i<=7;i++){const x=i*5;cyl(COURT,x,2.6,-16,.62,5.2,sand);box(COURT,x,5.2,-16,1.6,.4,1.8,col('#c8723c',.6));
 if(i<7){const a=new THREE.Mesh(new THREE.TorusGeometry(2.1,.34,8,24,Math.PI),col('#d8884e',.6));a.position.set(x+2.5,5.3,-16);a.castShadow=true;COURT.add(a);}
 cyl(COURT,x,8.2,-16,.5,5.0,sand);}
for(const [n,x,z,h,hue,ry] of [['a',-34,-26,13,'#f2c48a',.1],['c',-10,-28,12,'#e8b890',-.1],['d',16,-27,13,'#f0a878',.12],['e',38,-26,12,'#f4dc8a',-.08]] as any[])M('citysub.building-type-'+n,{height:h,at:[x,0,z],ry,parent:COURT,hue,hueMix:.3});
for(const [x,z,h] of [[-20,-12,12],[20,-12,12.5],[-40,-10,12],[42,-10,13]] as number[][])M(h>12.4?'nature.tree_palmTall':'nature.tree_palmDetailedTall',{height:h,at:[x,0,z],parent:COURT,ry:x});
for(let i=0;i<22;i++){const x=-22+i*2+((i*7)%3)*.3;M(['nature.flower_redA','nature.flower_yellowA','nature.flower_purpleA'][i%3],{height:.95,at:[x,0,-12.4+(i%3)*.5],parent:COURT});}
for(const [x,z,h] of [[-10,-12,2.1],[11,-12,2.4],[-26,-12,2.3],[28,-12,2.2]] as number[][])M('nature.plant_bushLarge',{height:h,at:[x,0,z],parent:COURT,hue:'#4fb04a',hueMix:.4});
const courtBanner=brandSign({w:8,h:2.24,style:'banner',bg:'#ffd23f',glow:1.05});courtBanner.position.set(9,8.2,-14.8);COURT.add(courtBanner);
// the pillar: tapered shaft with a bell capital; canvas texture rusts with time
const PH=15,PX=0,PZ=-4;
const rustCv=document.createElement('canvas');rustCv.width=128;rustCv.height=512;const rc=rustCv.getContext('2d')!;const rustTex=new THREE.CanvasTexture(rustCv);rustTex.colorSpace=THREE.SRGBColorSpace;rustTex.wrapS=THREE.RepeatWrapping;
function drawRust(k:number,glow:number){rc.fillStyle='#4a4d58';rc.fillRect(0,0,128,512);for(let i=0;i<220;i++){rc.fillStyle=`rgba(${60+rnd(i)*30|0},${62+rnd(i+1)*30|0},${72+rnd(i+2)*30|0},.4)`;rc.fillRect(rnd(i*3)*128,rnd(i*7)*512,4+rnd(i)*10,2+rnd(i*5)*14);}
 const n=Math.floor(260*k);for(let i=0;i<n;i++){const r=2+rnd(i*11)*6;rc.fillStyle=`rgba(${190+rnd(i)*40|0},${80+rnd(i+4)*40|0},${22+rnd(i+9)*20|0},${.55+.4*rnd(i+3)})`;rc.beginPath();rc.ellipse(rnd(i*13+1)*128,rnd(i*17+2)*512,r,r*1.6,rnd(i)*3,0,7);rc.fill();}
 if(glow>0){const g=rc.createLinearGradient(0,0,0,512);g.addColorStop(0,`rgba(255,214,90,${.5*glow})`);g.addColorStop(1,`rgba(255,240,170,${.5*glow})`);rc.fillStyle=g;rc.fillRect(0,0,128,512);}
 rustTex.needsUpdate=true;}
const pillar=new THREE.Group();pillar.position.set(PX,0,PZ);COURT.add(pillar);
const ironM=std({map:rustTex,metalness:.55,roughness:.5,envMapIntensity:.9,emissive:new THREE.Color('#ffcf3a'),emissiveIntensity:0});
cyl(pillar,0,.25,0,1.7,.5,sand,1.75,36);cyl(pillar,0,.7,0,1.1,.4,sand,1.2,36);
const shaft=cyl(pillar,0,PH/2+.2,0,.5,PH-1.4,ironM,.62,32);
lathe(pillar,0,PH-.6,0,[[.001,0],[.62,0],[.72,.25],[.52,.55],[.6,.8],[.86,1.1],[.001,1.1]],ironM,32);
cyl(pillar,0,PH+.7,0,.3,.3,ironM,.5,24);
const shield=new THREE.Mesh(new THREE.CylinderGeometry(.95,1.0,PH-1.0,36,1,true),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffd23f').multiplyScalar(2.2),transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,toneMapped:false}));shield.position.set(0,PH/2+.5,0);SP.setNoInk(shield);pillar.add(shield);
// boards
const yrBoard=SP.board(4.6,2.6,{frame:'#3a2a1c',posts:3.0});yrBoard.g.position.set(-5.6,4.2,-1.2);yrBoard.g.rotation.y=.35;COURT.add(yrBoard.g);
function drawYr(f:number){const t=f/30,k=smooth(clamp((t-.1)/2.4));const y=Math.round(1600*k);yrBoard.draw((c,w,h)=>{c.fillStyle='#8a2a1a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,y.toLocaleString('en-US'),w*.5,h*.4,h*.4,'#ffffff','#2a0a00');SP.bigText(c,'YEARS',w*.5,h*.78,h*.2,'#ffd23f','#2a0a00');});}
const sizeBoard=SP.board(4.4,2.4,{frame:'#20142a',posts:2.6});sizeBoard.g.position.set(5.4,3.6,-1.0);sizeBoard.g.rotation.y=-.3;COURT.add(sizeBoard.g);
function drawSize(f:number){const t=f/30,a=smooth(clamp((t-T(17))/.9)),b=smooth(clamp((t-T(21))/.9));sizeBoard.draw((c,w,h)=>{c.fillStyle='#1c4f8a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);
 SP.bigText(c,'7 M',w*.5,h*.3,h*.34*(.4+.6*a),'#ffffff','#08203a');SP.bigText(c,'6+ TON',w*.5,h*.72,h*.34*(.4+.6*b),'#ffd23f','#08203a');});}
const eraBoard=SP.board(5.2,2.0,{frame:'#3a2a1c',posts:2.6});eraBoard.g.position.set(-5.4,3.0,-1.0);eraBoard.g.rotation.y=.3;COURT.add(eraBoard.g);
eraBoard.draw((c,w,h)=>{c.fillStyle='#6a2a8a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'GUPTA ERA',w*.5,h*.38,h*.3,'#ffd23f','#200a30');SP.bigText(c,'1,600 YEARS AGO',w*.5,h*.74,h*.2,'#ffffff','#200a30');});
const neverBoard=SP.board(5.4,2.4,{frame:'#20142a'});neverBoard.g.position.set(-3.2,7.0,.8);COURT.add(neverBoard.g);
neverBoard.draw((c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);c.strokeStyle='#20142a';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'NEVER RUSTS?',w*.5,h*.52,h*.32,'#20142a','#fff3c0');});
const rustBoard=SP.board(5.2,2.6,{frame:'#7a1010'});rustBoard.draw((c,w,h)=>{c.fillStyle='#fff0d0';c.fillRect(0,0,w,h);c.strokeStyle='#c8201c';c.lineWidth=h*.06;c.strokeRect(h*.08,h*.08,w-h*.16,h-h*.16);SP.bigText(c,'RUST!',w/2,h/2,h*.62,'#d8261e','#fff0d0');});rustBoard.g.visible=false;COURT.add(rustBoard.g);
const askBoard=SP.board(6.4,3.4,{frame:'#20142a',posts:3});askBoard.g.position.set(3.4,4.2,2.0);askBoard.g.rotation.y=-.3;askBoard.g.scale.setScalar(.8);COURT.add(askBoard.g);
askBoard.draw((c,w,h)=>{c.fillStyle='#1c7a4e';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'DID YOU KNOW?',w*.5,h*.27,h*.17,'#ffd23f','#0e3a24');SP.bigText(c,'YES  /  NO',w*.5,h*.62,h*.36,'#ffffff','#0e3a24');SP.bigText(c,'COMMENT BELOW',w*.5,h*.88,h*.1,'#ffd23f','#0e3a24');});
// weather over the pillar in the hook
const rain=new THREE.Group();COURT.add(rain);const drops:THREE.Mesh[]=[];const dm=new THREE.MeshBasicMaterial({color:'#bfe0ff',transparent:true,opacity:.75,toneMapped:false});
for(let i=0;i<160;i++){const d=new THREE.Mesh(new THREE.CylinderGeometry(.03,.03,.9,5),dm);d.position.set(-9+rnd(i)*18,0,-9+rnd(i+5)*11);rain.add(d);drops.push(d);}
const sunFlare=SP.flare('#fff4c8',9,1.8);sunFlare.position.set(7,16,-8);COURT.add(sunFlare);
// ================= CUT: cross-section diorama =================
const CUTG=new THREE.Group();scene.add(CUTG);
grnd(CUTG,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#e2cfa6',hueMix:.4,bright:1.2}),260,150,CX,-30);
const SW=8,SD2=3.2;
const backWall=new THREE.Mesh(new THREE.PlaneGeometry(80,50),new THREE.MeshBasicMaterial({color:'#1a2b44',toneMapped:false,fog:false}));backWall.position.set(CX,10,-3);backWall.layers.set(3);CUTG.add(backWall);
const slabBase=new THREE.Group();slabBase.position.set(CX,0,0);CUTG.add(slabBase);
box(slabBase,0,1.9,0,SW,3.8,SD2,std({color:'#7d8392',metalness:.5,roughness:.5}));
const rustL=box(slabBase,0,4.0,0,SW,.6,SD2,std({color:'#c8541e',roughness:.8}));
const shieldL=box(slabBase,0,3.85,SD2/2+.02,SW,.12,.1,new THREE.MeshBasicMaterial({color:new THREE.Color('#7affb0').multiplyScalar(1.6),toneMapped:false}));
const airL=box(slabBase,0,6.4,0,SW,4.0,SD2,std({color:'#cfe8ff',transparent:true,opacity:.18,roughness:.2}));
const pDots:THREE.Mesh[]=[];for(let i=0;i<16;i++){const m=new THREE.Mesh(new THREE.SphereGeometry(.2,12,10),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffe14a').multiplyScalar(1.6),toneMapped:false}));slabBase.add(m);pDots.push(m);}
const lab=(txt:string,bg:string,fg:string,w:number,x:number,y:number,z=.2)=>{const b=SP.board(w,1.1,{frame:'#20142a'});b.draw((c,ww,h)=>{c.fillStyle=bg;c.fillRect(0,0,ww,h);SP.bigText(c,txt,ww/2,h/2,h*.58,fg,'#20142a');});b.g.position.set(CX+x,y,SD2/2+z);CUTG.add(b.g);return b;};
const labIron=lab('IRON','#5a6070','#ffffff',2.6,-2.6,.9);
const labRust=lab('RUST','#e8641e','#ffffff',2.6,2.8,5.5);
const labP=lab('PHOSPHORUS','#ffd23f','#20142a',4.6,-1.6,2.5,.5);
const labSh=lab('SHIELD LAYER','#2ac878','#06240f',4.8,-2.2,5.6,.5);
const thickBoard=SP.board(5.8,2.8,{frame:'#20142a',posts:2.4});thickBoard.g.position.set(CX,9.4,SD2/2+.4);CUTG.add(thickBoard.g);
function drawThick(f:number){const t=f/30,k=smooth(clamp((t-T(67)+.1)/3.2));const yr=Math.round(1600*k);thickBoard.draw((c,w,h)=>{c.fillStyle='#16384a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);
 SP.bigText(c,yr.toLocaleString('en-US')+' YEARS',w*.5,h*.28,h*.2,'#ffffff','#08202e');SP.bigText(c,'= 1/20 MM',w*.5,h*.62,h*.28,'#7affb0','#08202e');SP.bigText(c,'0.05 mm thick',w*.5,h*.88,h*.1,'#ffd23f','#08202e');});}
const stickerCut=brandSign({w:3.2,h:2,style:'sticker',bg:'#ffd23f',glow:1});stickerCut.position.set(CX-8.4,3.4,.8);CUTG.add(stickerCut);
// ================= effects =================
const fxRust=fxSet(dust({at:F(T(44)),origin:[0,6,-3],count:26,size:[.3,.7],radius:2.2,seed:5,ink:false,colors:['#c8541e','#e87a2c']}),flash({at:F(T(44)),origin:[0,6,-2],size:1.1,light:14,frames:5}));COURT.add(fxRust.group);
const fxGold=fxSet(sparks({at:F(T(81)),origin:[0,6,-3.2],dir:[0,1,0],count:60,spread:1.4,speed:[2,6],gravity:1,color:[1,.8,.2],seed:3}),flash({at:F(T(81)),origin:[0,5,-3],size:1.4,light:18,frames:6}));COURT.add(fxGold.group);
const fxLayer=fxSet(sparks({at:F(T(58)),origin:[CX,3.9,1.6],dir:[0,1,.2],count:50,spread:1.1,speed:[2,6],gravity:2,color:[.4,1,.7],seed:6}),flash({at:F(T(58)),origin:[CX,3.9,1.8],size:1.2,light:14,frames:6}));CUTG.add(fxLayer.group);
// ================= helpers =================
const place=(b:Bean,x:number,z:number,ry:number,s=1)=>{b.root.visible=true;b.root.position.set(x,0,z);b.root.rotation.y=ry;b.root.scale.setScalar(s);};
const hide=(...bs:Bean[])=>bs.forEach(b=>{b.root.visible=false;});
// ================= acting =================
const stand={...POSES.stand.pose};
HERO.say({f:0,snap:true,face:'alert',pose:{...stand,hp:-.4}});
HERO.say({f:F(T(9)),d:8,face:'idea',pose:{...POSES.point.pose}});
HERO.say({f:F(T(17)),d:8,face:'alert',pose:{...stand,hp:-.5,lean:-.15}});
HERO.say({f:F(T(24)),d:8,face:'content',pose:{...stand}});
HERO.say({f:F(T(35)),d:8,face:'smug',pose:{...POSES.armsCrossed.pose}});
act(HERO,F(T(44)),'recoilBack',6,{face:'shock'});
HERO.say({f:F(T(47)),d:8,face:'idea',pose:{...POSES.thinkChin.pose}});
HERO.say({f:F(T(81)),d:8,face:'beam',pose:{...POSES.cheer.pose}});
HERO.say({f:F(T(90)),d:10,face:'smug',pose:{...POSES.point.pose,hy:-.1}});
KING.say({f:0,snap:true,face:'proud',pose:{...POSES.proud.pose}});KING.say({f:F(T(81)),d:8,face:'beam',pose:{...POSES.cheer.pose}});
TOUR.forEach((t,i)=>{t.say({f:0,snap:true,face:['content','smile','neutral','proud'][i%4],pose:{...stand}});t.say({f:F(T(35)+.1*i),d:8,face:'think',pose:{...POSES.thinkChin.pose}});t.say({f:F(T(44)+.05*i),d:6,face:'shock',pose:{...POSES.recoilBack.pose}});t.say({f:F(T(81)+.1*i),d:8,face:'beam',pose:{...POSES.cheer.pose}});});
// ================= cameras =================
const cam=(pos:P,look:P,fov=62,dof=1.8,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],lk:P[],fov:[number,number],o:{dof?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.drift)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(lk,k),fov[0]+(fov[1]-fov[0])*k,o.dof??1.8,0);}});
const S=(s:number)=>F(s);
const CUTS=[0,T(9),T(17),T(24),T(35),T(44),T(51),T(67),T(81),T(90)];
const MOVES:Move[]=[
 shot(S(0),S(CUTS[1]),[[1.4,1.2,4.2],[2.2,2.2,3.0],[1.0,7.6,-.4]],[[0,3,-4],[0,7,-4],[0,13,-4]],[72,62],{dof:1.6,e:ease.inOut}),
 shot(S(CUTS[1]),S(CUTS[2]),[[-9,1.6,9],[-3,2.2,6.2]],[[0,6,-4],[0,6.6,-4]],[66,60],{dof:2}),
 shot(S(CUTS[2]),S(CUTS[3]),[[7.2,1.4,3.6],[5.4,6.2,2.8],[3.6,11.2,1.8]],[[0,3.4,-4],[0,8.2,-4],[0,12.4,-4]],[66,62],{dof:1.8,e:ease.inOut}),
 shot(S(CUTS[3]),S(CUTS[4]),[[-9,2.0,5.6],[-4.4,2.4,4.6]],[[-1.2,3,-3],[-.2,3.4,-3.4]],[62,58],{dof:1.8}),
 shot(S(CUTS[4]),S(CUTS[5]),[[8,1.8,7],[4,2.3,5.4]],[[-1,3.6,-2],[-1,4.0,-2]],[64,58],{dof:2}),
 shot(S(CUTS[5]),S(CUTS[6]),[[3.6,3.4,-.4],[1.4,5.2,-1.2]],[[0,5.4,-4],[0,6.6,-4]],[58,50],{dof:1.4}),
 shot(S(CUTS[6]),S(CUTS[7]),[[CX-1.8,4.4,17],[CX+1,4.6,15.5],[CX+.4,4.6,14]],[[CX-1,3.8,0],[CX,4.2,0],[CX,4.3,0]],[62,56],{dof:2.4}),
 shot(S(CUTS[7]),S(CUTS[8]),[[CX+1.2,7.4,17],[CX+.2,5.4,14.5],[CX-.2,4.5,12.6]],[[CX,6.8,0],[CX,4.6,0],[CX,3.95,1.5]],[58,44],{dof:2.4}),
 shot(S(CUTS[8]),S(CUTS[9]),[[-3.2,1.4,6.6],[3.6,5.4,5.8],[1.8,9.2,3.6]],[[0,4.2,-4],[0,7.4,-4],[0,10.5,-4]],[66,60],{dof:2,e:ease.inOut}),
 shot(S(CUTS[9]),S(29.85),[[1.2,1.8,6.2],[.4,2.2,7.8]],[[0,3.0,-.6],[0,3.1,-.6]],[60,56],{dof:2.4}),
];
const cutFrames=CUTS.map(S);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= place =================
const locOf=(f:number)=>(f>=S(T(51))&&f<S(T(81)))?1:0;
function worldFrame(f:number){
 const t=f/30,loc=locOf(f);COURT.visible=loc===0;CUTG.visible=loc===1;
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 if(loc===1){
  // phosphorus atoms drift to the interface, rust stops growing, shield forms, then thickness stays tiny
  const rise=smooth(clamp((t-T(53))/(T(58)-T(53)))),form=smooth(clamp((t-T(58))/.7)),rk=smooth(clamp((t-T(51)+.2)/(T(55)-T(51))));
  rustL.scale.y=.4+.9*rk;rustL.position.y=3.8+.3*(.4+.9*rk);
  pDots.forEach((p,i)=>{const bx=-4.3+(i%8)*1.2+((i*5)%3)*.2,by0=.7+(i>7?1.3:0)+((i*3)%3)*.4;p.position.set(bx*.8+.6,by0+1+(3.78-by0-1)*rise,SD2/2+.05);p.scale.setScalar(Math.max(.001,1-.8*form));p.visible=true;});
  shieldL.scale.y=.25+.75*form;shieldL.position.y=3.78+.06*(.25+.75*form);(shieldL.material as THREE.MeshBasicMaterial).opacity=1;
  labP.g.visible=t<T(58)+1.2;labSh.g.visible=t>=T(58)-.2;labRust.g.visible=true;drawThick(f);thickBoard.g.visible=t>=T(67)-.2;
  const bz=t>=T(67)&&t<T(81);shieldL.scale.y=bz?.25+.75*Math.max(0,1-smooth(clamp((t-T(69))/1.4))*.7):shieldL.scale.y;
  return;}
 drawYr(f);drawSize(f);
 yrBoard.g.visible=t<T(9)+.6;sizeBoard.g.visible=t>=T(17)-.2&&t<T(24);eraBoard.g.visible=t>=T(24)-.1&&t<T(35)+.3;neverBoard.g.visible=t>=T(35)+.1&&t<T(44);
 rustBoard.g.visible=t>=T(44)&&t<T(51);if(rustBoard.g.visible){const k=clamp((t-T(44))/.14);rustBoard.g.position.set(3.4,7.2-.2*(1-k),-1.2);rustBoard.g.scale.setScalar((.7+.3*(1-(1-k)**2))*.8);rustBoard.g.rotation.z=-.1;}
 askBoard.g.visible=t>=T(90)-.2;
 // pillar rust: none, then spots appear at "jang lagti hai"
 const rk=smooth(clamp((t-T(44))/1.2)),gk=smooth(clamp((t-T(81))/1.0));drawRust(t<T(44)?0:rk,gk);ironM.emissiveIntensity=.5*gk;
 (shield.material as THREE.MeshBasicMaterial).opacity=.28*gk*(.8+.2*Math.sin(f*.2));
 // rain only in the hook
 const rainOn=t>.5&&t<1.9;rain.visible=rainOn;if(rainOn)drops.forEach((d,i)=>{const y=((rnd(i+9)*16-f*.9)%16+16)%16;d.position.y=y;});
 sunFlare.visible=t>1.7&&t<T(9)+.3;
 // cast
 if(t<T(9)){place(HERO,3.4,-.6,-.2);}
 else if(t<T(17)){place(HERO,-1.6,1.6,.5);}
 else if(t<T(24)){place(HERO,1.2,-1.6,-.5);}
 else if(t<T(35)){place(HERO,-1.6,-1.0,.3);place(KING,2.0,-1.0,-.4);KING.root.scale.setScalar(1.15);}
 else if(t<T(51)){place(HERO,1.0,.4,-.2);TOUR.forEach((p,i)=>place(p,-5.6+i*2.0,2.4+(i%2)*.8,.12*(i-2.5)));}
 else if(t<T(81)){}
 else if(t<T(90)){place(HERO,-1.5,0,.2);place(KING,2.0,0,-.3);KING.root.scale.setScalar(1.15);TOUR.forEach((p,i)=>{place(p,-6+i*2.4,3+(i%2)*.8,.1*(i-2.5));p.root.position.y=.45*Math.abs(Math.sin((t-T(81))*6+i*1.3));});}
 else {place(HERO,0,0.6,0);TOUR.forEach((p,i)=>{place(p,-6.4+i*2.6,2.8+(i%2)*.9,.1*(i-2.5));});}
}
// ================= frame =================
function renderWorld(f:number,draw=true){
 const loc=locOf(f);look(loc===1?LC:L0);sky.apply();scene.background=null;
 const sh=(key.shadow.camera as THREE.OrthographicCamera);const big=loc===1?16:22;if(sh.right!==big){Object.assign(sh,{left:-big,right:big,top:big,bottom:-big});sh.updateProjectionMatrix();}
 key.target.position.set(loc===1?CX:0,0,loc===1?0:-3);
 worldFrame(f);
 const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 dome.mesh.position.copy(camera.position);dome.sun.position.copy(camera.position).addScaledVector(SD,215);
 fxRust.update(f);fxGold.update(f);fxLayer.update(f);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
for(let f=0;f<END;f+=1)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
