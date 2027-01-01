import * as THREE from 'three';
import {stage,V,ready,clamp,smooth} from '../../engine/kit';
import {Bean,REST,v5,type CastOptions} from '../../engine/character';
import {POSES,act} from '../../engine/poses';
import {journey,ease,applyCam,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,smoke,sparks,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryMaterial,libraryEnv,warmLibrary} from '../../templates/library/library';
import {box,cyl,col,std,paint,rnd} from '../../engine/world';
import {toonWater} from '../../engine/water';
import * as SP from '../../engine/sunprops';
import * as FP from './foodprops';
import words0 from './audio/words.json';
// "Samosa Origins" Doodle Story Tales short (Hindi). Facts: potato reached India ~400-500 years ago (South America via Portuguese traders),
// samosa came with Central/West Asian traders, jalebi from West Asian zulbiya (10th-century Arabic cookbook), British-run tea industry's 1900s campaigns.
// Every value below is a pure function of the frame number f. Cues are keyed to word times T(i).
const F=(s:number)=>Math.round(s*30);
const END=F(35.35)+6;
const ENDS:Record<number,string>={9:'।',14:',',23:'।',35:'।',43:'।',54:'।',72:'।',83:'।',88:',',92:'।',96:'?',99:'।'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(ENDS[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const NOCAPS=new URLSearchParams(location.search).get('nocaps')==='1';
const SX=300,DX=600,KX=900,TX=1200;
const SD=V(-.5,.58,-.64).normalize();let camLookX=0;
const ih=(t:number,a:number,b:number)=>clamp((t-a)/(b-a));
const mix=(a:number,b:number,k:number)=>a+(b-a)*k;
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.035,.14,.31,.58,.83,.95,1],sat:[1.14,1.24,1.1],tintS:[.014,-.004],tintM:[.006,.004],tintH:[-.006,.012],vig:[.07,.55]},bloom:.55});
scene.fog=new THREE.Fog('#f4dcb0',95,250);
const mk=(x:number,o:any={})=>({h:['#fff2dc','#d6b27c'] as [string,string],hi:1.1,k:'#ffe2b0',ki:2.9,kp:[x-12,20,-2,x,-3],r:'#d8ecff',ri:.6,env:.6,bg:'#7ac4ff',lit:'#fff1d6',shade:'#c4c6ea',rimc:'#e4f0ff',dir:[.45,.62,.64],...o});
const L_STALL=mk(0),L_SEA=mk(SX,{h:['#ffd8b0','#a06a86'],hi:1.0,k:'#ffb27a',ki:2.7,kp:[SX-8,18,20,SX,0],r:'#ffc8a0',ri:.8,env:.5,bg:'#ffb27a',lit:'#ffe6cc',shade:'#b690d0',rimc:'#ffd0a0',dir:[.25,.5,.82]});
const L_DES=mk(DX,{ki:3.1,kp:[DX-12,22,6,DX,-3]}),L_KIT=mk(KX,{k:'#ffd9a0',ki:2.8,kp:[KX-6,20,8,KX+4,-3]}),L_TEA=mk(TX,{ki:2.9,kp:[TX-10,20,8,TX,-3]});
const LOOKS=[L_STALL,L_SEA,L_DES,L_KIT,L_TEA];
// ---------------- assets
const MODELS=['citysub.building-type-a','citysub.building-type-c','citysub.building-type-d','citysub.building-type-e','citysub.building-type-h','citysub.building-type-i','citysub.tree-large','nature.tree_palmTall','nature.tree_palmDetailedTall','nature.tree_palmShort','nature.plant_bushLarge','nature.plant_bush','nature.flower_redA','nature.flower_yellowA','nature.flower_purpleA','nature.cactus_tall','nature.cactus_short','nature.cliff_large_rock','nature.rock_tallA','nature.rock_largeA','nature.rock_largeF','nature.rock_smallI','nature.tent_detailedOpen','survival.barrel','survival.box-large','survival.chest','boat.ship-large','boat.boat-row-small','boat.buoy','nature.crop_pumpkin','furn.bookcaseClosed'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','PavingStones092','Gravel022','Planks037B','Concrete034','Rock030']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:false,envIntensity:.62,rotation:1.4});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const grnd=(g:THREE.Object3D,m:THREE.Material,w:number,d:number,x:number,z:number)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,d),m);p.rotation.x=-Math.PI/2;p.position.set(x,0,z);p.receiveShadow=true;p.layers.set(3);g.add(p);return p;};
const dome=SP.skyDome(SD);scene.add(dome.mesh,dome.sun);
const sdome=FP.sunsetDome();scene.add(sdome.mesh);
// ---------------- beans
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HSUIT='#2f6fe0';
const HERO=bean({name:'hero',suit:HSUIT,paint:brandShirt(undefined,HSUIT,{scale:2.0}),hair:'crop',hairColor:'#3a2418',seed:3});
const QCOL=['#e8432f','#18a07a','#f2b01e','#8a4bd8','#e86aa6','#1fa8d8','#f07a1a','#4aa83a','#d8328a'];
const QHAIR:any[]=['crop','slick','bun-small','ponytail-slim'];
const crowd=(n:number,seed:number,hw?:any)=>Array.from({length:n},(_,i)=>{const o:any={name:'c'+seed+i,suit:QCOL[(i+seed)%9],seed:seed+i,hairColor:['#2a1a12','#5a3a22','#1a1a1a','#8a5a2a'][i%4]};if(hw&&i%2===0){o.headwear=hw[i%hw.length];o.hwColor=QCOL[(i+seed+4)%9];o.hwBrim='#2a2a3a';}else o.hair=QHAIR[i%4];if(i%3===1)o.dress=true;return bean(o);});
const DOCK=crowd(6,60,['cap','bandana']);
const MERCH=[0,1,2].map(i=>bean({name:'m'+i,suit:['#d8324a','#1f9d8a','#e8a21e'][i],headwear:'turban',hwColor:['#ffd23f','#e8432f','#f4efe6'][i],seed:70+i,hairColor:'#2a1a12'}));
const VENDOR=bean({name:'vend',suit:'#8a4bd8',headwear:'cap',hwColor:'#ffffff',hwBrim:'#d8d0c0',seed:80,hairColor:'#2a1a12'});
const COOK=bean({name:'cook',suit:'#e8432f',headwear:'cap',hwColor:'#ffffff',hwBrim:'#e0d8c8',seed:81,hairColor:'#2a1a12'});
const SELLER=bean({name:'seller',suit:'#6a3a8a',headwear:'tophat',hwColor:'#2a2230',seed:82,hairColor:'#2a1a12',collar:'#f4efe6'});
const CUST=crowd(7,90,['beanie','flatcap','cap']);
const BEANS=[HERO,...DOCK,...MERCH,VENDOR,COOK,SELLER,...CUST];
BEANS.forEach(b=>{b.noBlinkUntil=END;});
// ================= LOCATION 0: street stall (hook, chai, tray, finale) =================
const STALL=new THREE.Group();scene.add(STALL);
grnd(STALL,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#ecd0a2',hueMix:.4,sat:1.1,bright:1.25}),260,150,0,-30);
box(STALL,0,4.3,-10,70,8.6,.8,libraryMaterial('Concrete034',6,1,{look:'stylised',hue:'#ee9a60',hueMix:.55,sat:1.15,bright:1.2}));
box(STALL,0,8.75,-10,70.4,.3,1.1,col('#c4552a',.6));
for(const [n,x,z,h,hue,ry] of [['a',-24,-18,11,'#f2c48a',.1],['c',-8,-19,10,'#8fd0c0',-.1],['d',12,-18,11,'#f0a0a0',.12],['e',30,-19,10,'#f4dc8a',-.08],['h',-40,-17,10,'#a8b8f0',.2],['i',46,-17,11,'#f2b07a',-.15]] as any[])M('citysub.building-type-'+n,{height:h,at:[x,0,z],ry,parent:STALL,hue,hueMix:.3});
for(const [x,z,h] of [[-13,-7.5,13],[16,-7.8,12.5],[-30,-8,12],[34,-8,13]] as number[][])M(h>12.6?'nature.tree_palmTall':'nature.tree_palmDetailedTall',{height:h,at:[x,0,z],parent:STALL,ry:x});
for(let i=0;i<26;i++){const x=-24+i*2+((i*7)%3)*.3;M(['nature.flower_redA','nature.flower_yellowA','nature.flower_purpleA'][i%3],{height:.95,at:[x,0,-8.6+(i%3)*.5],parent:STALL});}
for(const [x,z,h] of [[-6,-8.4,2.1],[7,-8.4,2.4],[-18,-8.2,2.3],[20,-8.3,2.2]] as number[][])M('nature.plant_bushLarge',{height:h,at:[x,0,z],parent:STALL,hue:'#4fb04a',hueMix:.4});
const stallBanner=brandSign({w:10.4,h:2.9,style:'banner',bg:'#ffd23f',glow:1.05});stallBanner.position.set(0,6.3,-9.55);STALL.add(stallBanner);
// counter with a painted front, striped awning, marigold garlands
const woodM=libraryMaterial('Planks037B',3,2,{look:'stylised',hue:'#a86a38',hueMix:.5,bright:1.2});
const frontTex=paint(512,256,c=>{c.fillStyle='#c8344a';c.fillRect(0,0,512,256);for(let i=0;i<8;i++)for(let j=0;j<3;j++){c.fillStyle=(i+j)%2?'#e0b048':'#2a9a8a';c.globalAlpha=.55;c.save();c.translate(32+i*64,40+j*84);c.rotate(Math.PI/4);c.fillRect(-12,-12,24,24);c.restore();c.globalAlpha=1;}c.strokeStyle='#20142a';c.lineWidth=8;c.strokeRect(0,0,512,256);},1,1);
box(STALL,0,.8,0,20,1.6,2.0,std({map:frontTex,roughness:.7}));box(STALL,0,1.6,0,20.4,.2,2.4,woodM);
const awnTex=paint(256,32,c=>{for(let i=0;i<8;i++){c.fillStyle=i%2?'#fff6e0':'#e8432f';c.fillRect(i*32,0,32,32);}},4,1);
const awn=new THREE.Mesh(new THREE.BoxGeometry(22,.14,5.6),std({map:awnTex,roughness:.8}));awn.position.set(0,9.2,-3.4);awn.rotation.x=.16;awn.castShadow=true;STALL.add(awn);
for(const x of[-10,10])cyl(STALL,x,4.6,-6,.12,9.2,col('#6a4420',.7));
for(const [x,y] of [[-5,6.0],[5,6.0]]){const gl=FP.garland(10,30,.9);gl.position.set(x,y,.9);STALL.add(gl);}
const BASEY=1.7;// counter top surface
// ---- stall props: giant cut samosa, glowing potato, "?"
const GS=1.5,gs=FP.samosa(GS);gs.g.position.set(.1,BASEY+.39*GS,-.1);STALL.add(gs.g);
const gPot=FP.potato(.46,true);STALL.add(gPot.g);
const gFlare=FP.flare('#ffc060',3.2,.9);STALL.add(gFlare);
const gLight=new THREE.PointLight('#ffc060',0,9,1.6);STALL.add(gLight);
const gQ=FP.questionBadge(1.0);STALL.add(gQ);
const bigKnife=FP.knife(2.4);STALL.add(bigKnife);
const gPlate=FP.plate(1.45,'#fff5e0','#e8432f');gPlate.position.set(.1,BASEY,-.1);STALL.add(gPlate);
// ---- chai props
const stv=FP.stove(.85);stv.g.scale.setScalar(.5);stv.g.position.set(1.7,BASEY,-.2);STALL.add(stv.g);
const pan=FP.chaiPan(.6);pan.g.position.set(1.7,BASEY+.5,-.2);STALL.add(pan.g);
const jug=FP.jug(.4);STALL.add(jug.g);
const milk=new THREE.Mesh(new THREE.CylinderGeometry(.06,.06,1,8),new THREE.MeshBasicMaterial({color:'#fffaf0',toneMapped:false}));STALL.add(milk);
const cubes=Array.from({length:6},()=>{const c=FP.sugarCube(.26);STALL.add(c);return c;});
const cgl=[0,1,2].map(i=>{const g=FP.chaiGlass(.9);g.g.position.set(-.1+i*0,BASEY,0);g.g.visible=false;STALL.add(g.g);return g;});
// ---- tray (samosa, jalebi, chai) and finale stands
const tray=new THREE.Group();STALL.add(tray);
box(tray,0,.08,0,7.4,.16,2.2,col('#8a4a22',.7));for(const s of[-1,1]){box(tray,0,.22,s*1.05,7.4,.16,.12,col('#6a3a18',.7));}for(const s of[-1,1])box(tray,s*3.65,.22,0,.12,.16,2.2,col('#6a3a18',.7));
tray.position.set(0,BASEY,-.1);
const traySam=FP.samosa(1.0);traySam.g.position.set(-2.35,.39+.16,0);tray.add(traySam.g);
const trayJal=FP.jalebi(.85,.1);trayJal.g.position.set(0,.3,0);trayJal.setP(1);tray.add(trayJal.g);
const trayGlass=FP.chaiGlass(1.1);trayGlass.g.position.set(2.35,.16,0);tray.add(trayGlass.g);
const fin=new THREE.Group();STALL.add(fin);
const finX=[-2.5,0,2.5],finCol=['#e8432f','#f2b01e','#1f9d8a'];
finX.forEach((x,i)=>{const s=FP.standDisc(finCol[i]);s.scale.setScalar(.72);s.position.set(x,BASEY,0);fin.add(s);const d=FP.numeralDisc(i+1,finCol[i],.95);d.position.set(x,BASEY+.42,.78);fin.add(d);});
const finSam=FP.samosa(1.0);finSam.g.position.set(-2.5,BASEY+.58+.39*1.0,0);fin.add(finSam.g);
const finJal=FP.jalebi(.95,.1);finJal.g.position.set(0,BASEY+.62,0);finJal.setP(1);fin.add(finJal.g);
const finGlass=FP.chaiGlass(1.1);finGlass.g.position.set(2.5,BASEY+.58,0);fin.add(finGlass.g);
// ================= LOCATION 1: sea =================
const SEA=new THREE.Group();scene.add(SEA);
const water=toonWater({near:'#1fa8d0',far:'#e0a47a',deep:'#1590bc',haze:'#ffc08a'});SEA.add(water.mesh);
const hullFoam=[SX-34,0,9,3.8];
// origin shore (left) + India shore (right)
const shore=(cx:number,tint:string,bld:boolean)=>{
 const g=new THREE.Group();SEA.add(g);
 const ls=new THREE.Mesh(new THREE.CylinderGeometry(34,40,3,36),col(tint,.9));ls.position.set(cx,.4,-40);ls.scale.set(1.6,1,.8);ls.receiveShadow=true;g.add(ls);
 for(let i=0;i<7;i++)M('nature.tree_palmTall',{height:11+(i%3),at:[cx-26+i*8.5,1.6,-34-(i%2)*4],parent:g,ry:i});
 for(let i=0;i<5;i++)M('nature.plant_bushLarge',{height:2.6,at:[cx-18+i*9,1.6,-27],parent:g,hue:'#4fb04a',hueMix:.4});
 if(bld)for(const [n,x,h,hue] of [['c',-14,12,'#f2c48a'],['e',2,13,'#8fd0c0'],['i',18,12,'#f0a0a0']] as any[])M('citysub.building-type-'+n,{height:h,at:[cx+x,1.6,-38],parent:g,hue,hueMix:.3});
 else for(const [x,h] of [[-10,14],[8,16],[24,13]] as number[][])M('nature.cliff_large_rock',{height:h,at:[cx+x,1.2,-46],parent:g,hue:'#5aa860',hueMix:.7});
 return g;};
shore(SX-34,'#6fb84a',false);shore(SX+46,'#e8c07a',true);
const pierA=FP.pier(24,5,.35);pierA.position.set(SX-34,0,-1);SEA.add(pierA);
const pierB=FP.pier(24,5,.35);pierB.position.set(SX+46,0,-1);SEA.add(pierB);
const paSign=SP.board(6.6,2.0,{frame:'#3a2a1c',posts:4.2});paSign.draw((c,w,h)=>{c.fillStyle='#1f9d8a';c.fillRect(0,0,w,h);c.strokeStyle='#fff3d0';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'SOUTH AMERICA',w/2,h*.52,h*.3,'#ffffff','#0e3a34');});paSign.g.position.set(SX-35,7.2,-1.2);SEA.add(paSign.g);
const yearBoard=SP.board(8.4,4.6,{frame:'#3a2a1c',posts:5});SEA.add(yearBoard.g);yearBoard.g.position.set(SX+55,9.2,-1.2);
const drawYears=(t:number)=>{const k=SP.bigText;void k;yearBoard.draw((c,w,h)=>{c.fillStyle='#d8324a';c.fillRect(0,0,w,h);c.strokeStyle='#fff3d0';c.lineWidth=h*.025;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'400-500',w/2,h*.4,h*.38,'#ffffff','#3a0c14');SP.bigText(c,'YEARS',w/2,h*.78,h*.26,'#ffd23f','#3a0c14');});};drawYears(0);
const shipG=new THREE.Group();SEA.add(shipG);
const ship=M('boat.ship-large',{length:13,at:[0,0,0]});ship.traverse(o=>{if(/^flag/.test(o.name))o.visible=false;});ship.rotation.y=-Math.PI/2;shipG.add(ship);
const deckSacks=Array.from({length:6},(_,i)=>{const s=FP.sack(.5);s.position.set(-1.8+i*.7,2.3+((i%2)?.1:0),(i%2?.7:-.7));shipG.add(s);return s;});
const sacksA=Array.from({length:7},(_,i)=>{const s=FP.sack(.62);s.position.set(SX-43+(i%4)*1.2,.5,-1.6+((i/4|0)?1.2:-.4));SEA.add(s);return s;});
const sacksB=Array.from({length:7},(_,i)=>{const s=FP.sack(.62);s.position.set(SX+51+(i%4)*1.2,.5,-1.6+((i/4|0)?1.2:-.4));SEA.add(s);return s;});
const carried=Array.from({length:6},()=>{const s=FP.sack(.5);SEA.add(s);return s;});
const crates=[[SX-40,-2.6],[SX-27,-2.4],[SX+44,-2.6]].map(([x,z])=>{const c=FP.crate(1.2);c.position.set(x,.5,z);SEA.add(c);return c;});void crates;
// ================= LOCATION 2: desert =================
const DES=new THREE.Group();scene.add(DES);
grnd(DES,libraryMaterial('Gravel022',26,26,{look:'stylised',hue:'#e8b86a',hueMix:.85,sat:1.2,bright:1.5}),500,300,DX,-60);
for(const [x,z,w,h,d] of [[-60,-50,60,9,36],[-10,-70,70,12,40],[40,-62,64,10,40],[90,-48,50,8,30],[-95,-44,50,8,30],[10,-24,40,2.2,14],[-40,-26,36,1.8,12],[70,-30,40,2.4,14]] as number[][]){const d1=FP.dune(w,h,d);d1.position.set(DX+x,0,z);DES.add(d1);}
for(const [x,z,h,n] of [[-22,-16,4.5,'nature.cactus_tall'],[34,-30,4,'nature.cactus_tall'],[-34,-22,3.2,'nature.cactus_short'],[20,-22,3.4,'nature.cactus_short']] as any[])M(n,{height:h,at:[DX+x,0,z],parent:DES});
for(const [x,z,h] of [[-14,-8,1.5],[26,-12,1.8],[-28,-12,1.6]] as number[][])M('nature.rock_largeF',{height:h,at:[DX+x,0,z],parent:DES,ry:x});
const gateG=FP.cityGate(15,11.5,5.4);gateG.position.set(DX+2,0,-12);DES.add(gateG);
for(const [n,x,z,h,hue] of [['a',-6,-16,11,'#f0c08a'],['d',26,-17,12,'#f0b090'],['h',34,-16,10,'#e8d090']] as any[])M('citysub.building-type-'+n,{height:h,at:[DX+x,0,z],parent:DES,hue,hueMix:.35});
for(const [x,z,h] of [[-1,-9,10],[22,-9,11]] as number[][])M('nature.tree_palmDetailedTall',{height:h,at:[DX+x,0,z],parent:DES,ry:x});
const dstall=new THREE.Group();DES.add(dstall);dstall.position.set(DX+11,0,-3);
box(dstall,0,.85,0,6.6,1.7,2.2,std({map:frontTex,roughness:.7}));box(dstall,0,1.75,0,7.0,.2,2.6,woodM);
{const a2=new THREE.Mesh(new THREE.BoxGeometry(7.6,.12,4.2),std({map:awnTex,roughness:.8}));a2.position.set(0,5.4,-.4);a2.rotation.x=.14;a2.castShadow=true;dstall.add(a2);for(const x of[-3.5,3.5])cyl(dstall,x,2.7,1.4,.1,5.4,col('#6a4420',.7));for(const x of[-3.5,3.5])cyl(dstall,x,2.7,-2.2,.1,5.4,col('#6a4420',.7));}
const camels=[0,1,2].map(i=>{const c=FP.camel(['#d8a860','#c89450','#e4b878'][i]);DES.add(c.g);const bl=[-1,1].map(s=>{const b=FP.basket(.58,true,.36);b.g.position.set(.2,2.4+2.25-1.2,s*1.28);c.body.add(b.g);b.g.position.set(.2,.45-.2,s*1.0);b.g.position.y=-.1;return b;});return {c,bl};});
const hopS=Array.from({length:5},()=>{const s=FP.samosa(1.0);DES.add(s.g);s.g.visible=false;return s;});
const stallSam=Array.from({length:5},(_,i)=>{const s=FP.samosa(.62);s.g.position.set(-2.6+i*.9,2.15+.3,-.1);s.g.visible=false;dstall.add(s.g);return s;});
const ropes=MERCH.map(()=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.03,.03,1,6),col('#6a4420',.8));DES.add(m);return m;});
// ================= LOCATION 3: kitchen (jalebi + cookbook) =================
const KIT=new THREE.Group();scene.add(KIT);
grnd(KIT,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#e2cfa6',hueMix:.4,bright:1.2}),260,150,KX,-30);
box(KIT,KX+4,3.4,-10.5,44,6.8,.8,libraryMaterial('Concrete034',6,1,{look:'stylised',hue:'#f0b070',hueMix:.55,sat:1.1,bright:1.3}));
box(KIT,KX+4,6.9,-10.5,44.4,.3,1.2,col('#8a3a1a',.6));
for(const x of[-7,5,16]){const g=FP.cityGate(8,8.2,4.0);g.position.set(KX+x,0,-9.7);g.scale.set(1,1,.5);KIT.add(g);}
for(const [n,x,z,h,hue] of [['a',-18,-20,11,'#f2c48a'],['e',2,-21,12,'#8fd0c0'],['d',22,-20,11,'#f0a0a0']] as any[])M('citysub.building-type-'+n,{height:h,at:[KX+x,0,z],parent:KIT,hue,hueMix:.3});
for(const [x,z,h] of [[-12,-8,12],[24,-8,12]] as number[][])M('nature.tree_palmTall',{height:h,at:[KX+x,0,z],parent:KIT,ry:x});
const kitBanner=brandSign({w:9,h:2.5,style:'banner',bg:'#ffd23f',glow:1.05});kitBanner.position.set(KX-1.5,7.0,-6.5);KIT.add(kitBanner);for(const sx of[-4.2,4.2])cyl(KIT,KX-1.5+sx,3.5,-6.6,.14,7,col('#3a2a1c',.7));
const kstove=FP.stove(2.5);kstove.g.scale.set(1,.8,1);kstove.g.position.set(KX-4,0,-1.2);KIT.add(kstove.g);
const kpan=new THREE.Group();kpan.position.set(KX-4,.95,-1.2);kpan.scale.setScalar(.82);KIT.add(kpan);
{const iron=std({color:'#3a3a44',roughness:.4,metalness:.8,side:THREE.DoubleSide,envMapIntensity:1});
 const pm=new THREE.Mesh(new THREE.LatheGeometry([[.001,0],[1.6,0],[2.5,.35],[2.9,.8],[3.05,.95]].map(p=>new THREE.Vector2(p[0],p[1])),40),iron);pm.castShadow=true;kpan.add(pm);
 const rim=new THREE.Mesh(new THREE.TorusGeometry(3.0,.1,8,40),iron);rim.rotation.x=Math.PI/2;rim.position.y=.96;kpan.add(rim);
 const oil=new THREE.Mesh(new THREE.CircleGeometry(2.7,40),std({color:'#e8a820',roughness:.15,metalness:.1,emissive:new THREE.Color('#a85a00'),emissiveIntensity:.4,envMapIntensity:1.5}));oil.rotation.x=-Math.PI/2;oil.position.y=.78;kpan.add(oil);}
const JX=[-1.35,1.35,0],JZ=[-1.5,-1.5,-2.7];
const jals=[0,1,2].map((i)=>{const j=FP.jalebi(.9,.11);j.g.position.set(KX-4+JX[i],1.8,-1.2+JZ[i]);j.setP(0);KIT.add(j.g);return j;});
const syrup=new THREE.Group();syrup.position.set(KX+4.4,0,-1.2);KIT.add(syrup);
{const m=std({color:'#d8d0c0',roughness:.35,metalness:.6,side:THREE.DoubleSide});const t=new THREE.Mesh(new THREE.LatheGeometry([[.001,0],[2.7,0],[3.1,.4],[3.2,.8]].map(p=>new THREE.Vector2(p[0],p[1])),40),m);t.castShadow=true;syrup.add(t);
 const sy=new THREE.Mesh(new THREE.CircleGeometry(2.95,40),std({color:'#ffb020',roughness:.1,emissive:new THREE.Color('#e07a00'),emissiveIntensity:.55,envMapIntensity:1.6}));sy.rotation.x=-Math.PI/2;sy.position.y=.62;syrup.add(sy);box(syrup,0,-.0,0,0,0,0,m);}
box(KIT,KX+4.4,.5,-1.2,6.4,1.0,2.4,col('#8a3a24',.8));syrup.position.y=1.0;
const zBoard=SP.board(7.4,2.3,{frame:'#3a2a1c',posts:3.2});zBoard.draw((c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);c.strokeStyle='#20142a';c.lineWidth=h*.04;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'ZULBIYA',w/2,h*.54,h*.5,'#d8321e','#fff6df');});zBoard.g.position.set(KX+4.4,7.6,-3.2);KIT.add(zBoard.g);
const skim=SP.ladle(1.6);KIT.add(skim);
const batter=new THREE.Mesh(new THREE.ConeGeometry(.5,1.5,12),std({color:'#fff6e8',roughness:.9}));KIT.add(batter);
// book table
const btab=new THREE.Group();btab.position.set(KX+12.5,0,-3.2);KIT.add(btab);
box(btab,0,1.5,0,6.4,.3,3.2,woodM);for(const x of[-2.9,2.9])for(const z of[-1.3,1.3])box(btab,x,.7,z,.3,1.4,.3,woodM);
const stand=box(btab,0,2.3,-.4,4.6,1.7,.5,col('#6a3a18',.7));stand.rotation.x=-.5;
const book=FP.cookbook(3.4,4.5,.55);book.g.position.set(0,4.1,-.3);book.g.rotation.x=-.18;btab.add(book.g);
const bookSticker=brandSign({w:6.4,h:1.8,style:'banner',bg:'#ffd23f',glow:1.05});bookSticker.visible=false;
const lamp=new THREE.PointLight('#ffd890',22,14,1.4);lamp.position.set(KX+12.5,6.5,1.5);KIT.add(lamp);
const bookJ=FP.jalebi(1.3,.12);btab.add(bookJ.g);bookJ.g.visible=false;

// ================= LOCATION 4: tea street =================
const TEA=new THREE.Group();scene.add(TEA);
grnd(TEA,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#e6cca0',hueMix:.45,sat:1.1,bright:1.2}),260,150,TX,-30);
box(TEA,TX,3.4,-10.5,70,6.8,.8,libraryMaterial('Concrete034',6,1,{look:'stylised',hue:'#d8c4a0',hueMix:.5,sat:1.05,bright:1.3}));
box(TEA,TX,6.95,-10.5,70.4,.3,1.1,col('#7a4a2a',.6));
for(const [n,x,z,h,hue,ry] of [['a',-30,-20,12,'#d8b890',.1],['c',-10,-21,11,'#a8c8d8',-.1],['h',14,-20,12,'#e8b8a0',.12],['i',34,-20,11,'#c8d8a8',-.08]] as any[])M('citysub.building-type-'+n,{height:h,at:[TX+x,0,z],parent:TEA,hue,hueMix:.3});
for(const [x,z,h] of [[-20,-8,12],[28,-8,12.5]] as number[][])M('citysub.tree-large',{height:h,at:[TX+x,0,z],parent:TEA,ry:x});
const teaBanner=brandSign({w:11,h:3.1,style:'banner',bg:'#ffd23f',glow:1.05});teaBanner.position.set(TX+9.5,7.4,-10.0);TEA.add(teaBanner);
const posters=[[-14,0],[-7,1],[0,2]].map(([x,k])=>{const g=new THREE.Group();const b=SP.board(5,6.9,{frame:'#3a2a1c',posts:1.6});const tx=new THREE.CanvasTexture(FP.posterTex(k));tx.colorSpace=THREE.SRGBColorSpace;(b.g.children[0] as THREE.Mesh).material=new THREE.MeshBasicMaterial({map:tx,toneMapped:false,fog:false});g.add(b.g);g.position.set(TX+x,5.4,-9.2);TEA.add(g);return g;});
const eraBoard=SP.board(7.2,3.4,{frame:'#3a2a1c'});SEA.visible=true;TEA.add(eraBoard.g);eraBoard.g.position.set(TX-.5,10.8,-5.2);
const drawEra=()=>eraBoard.draw((c,w,h)=>{c.fillStyle='#1f6fb8';c.fillRect(0,0,w,h);c.strokeStyle='#fff3d0';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,'1900s',w/2,h*.54,h*.66,'#ffffff','#0e2a4a');});drawEra();
const cart=FP.teaCart();cart.g.position.set(TX+4,0,-2);TEA.add(cart.g);
const cups=Array.from({length:8},()=>{const c=FP.cup(.62);TEA.add(c.g);return c;});
const kettleBig=FP.bigKettle(.9);kettleBig.position.set(TX+5.8,2.35,-2.3);TEA.add(kettleBig);
// ================= effects =================
const fxS=fxSet(
 sparks({at:F(.88),origin:[.1,3.0,-.1],dir:[0,1,.4],count:46,spread:1.2,speed:[3,8],gravity:8,seed:4}),
 flash({at:F(.88),origin:[.1,3.0,.3],size:.8,light:24,frames:6}),
);STALL.add(fxS.group);
const stW=[FP.steam(3,2.4,.8),FP.steam(2,2.0,.7),FP.steam(2,2.0,.7),FP.steam(2,2.4,.8),FP.steam(2,2.4,.8)];
stW[0].g.position.set(1.7,BASEY+1.35,.1);STALL.add(stW[0].g);
traySteamAt();
function traySteamAt(){stW[1].g.position.set(2.35,1.8,0);tray.add(stW[1].g);stW[2].g.position.set(3.3,.6+1.25,0);finGlass.g.parent!.add(stW[2].g);stW[2].g.position.set(2.5,BASEY+.58+1.2,0);stW[3].g.position.set(2.0,1.6,.4);}
const fxK=fxSet();KIT.add(fxK.group);
const kW=[FP.steam(4,3.2,1.6),FP.steam(4,3.2,1.6)];kW[0].g.position.set(KX-4,2.0,-1.2);kW[1].g.position.set(KX+4.4,2.0,-1.2);KIT.add(kW[0].g,kW[1].g);
const fxT=fxSet(
 dust({at:F(T(60)+.02),origin:[TX-7,9,-5],count:20,size:[.3,.6],radius:2.4,seed:15,ink:false}),
 flash({at:F(T(60)+.02),origin:[TX-7,10.5,-4],size:1.2,light:18,frames:5}),
);TEA.add(fxT.group);
const tW=FP.steam(3,2.0,.8);tW.g.position.set(TX+5.8,3.9,-2.3);TEA.add(tW.g);
const fxD=fxSet();DES.add(fxD.group);
const fxSea=fxSet();SEA.add(fxSea.group);
// ================= acting =================
const stand0={...POSES.stand.pose};
const G=(s:number)=>F(s);
HERO.say({f:0,snap:true,face:'smug',pose:{...stand0,twist:.1,hy:.1}});
HERO.say({f:G(.55),d:6,face:'glare',pose:{...stand0,lean:-.15,hp:-.12}});
HERO.say({f:G(.9),snap:true,face:'alert',pose:{...stand0,lean:.18,hp:.05}});
act(HERO,G(1.08),'recoilBack',6,{face:'shock'});
HERO.say({f:G(1.7),d:8,face:'idea',pose:{...stand0,lh:[-.6,.8,.5],rh:[.6,.8,.5]}});
HERO.say({f:G(2.5),d:8,face:'shock',pose:{...POSES.thinkChin.pose}});
HERO.say({f:G(24.8),snap:true,face:'smile',pose:{...stand0,twist:.1}});
HERO.say({f:G(27.4),d:8,face:'proud',pose:{...stand0,lean:-.12}});
HERO.say({f:G(28.63),snap:true,face:'content',pose:{...stand0}});
HERO.say({f:G(30.3),d:8,face:'chew',pose:{...stand0}});
HERO.say({f:G(30.9),d:8,face:'beam',pose:{...stand0}});
HERO.say({f:G(31.65),d:8,face:'grin',pose:{...POSES.cheer.pose}});
HERO.say({f:G(32.7),d:10,face:'smug',pose:{...POSES.point.pose,hy:-.05,twist:-.35}});
HERO.say({f:G(33.4),d:8,face:'grin',pose:{...POSES.point.pose,hy:0,twist:-.1}});
HERO.say({f:G(34.4),d:10,face:'beam',pose:{...POSES.point.pose,hy:0,twist:-.1,lean:.05}});
for(const b of BEANS)if(b!==HERO)b.say({f:0,snap:true,face:'content',pose:{...stand0}});
DOCK.forEach((d,i)=>{d.say({f:G(5.8),d:10,face:i%2?'beam':'grin',pose:{...stand0}});});
MERCH.forEach(m=>{m.say({f:0,snap:true,face:'smile',pose:{...stand0}});m.say({f:G(10.4),d:10,face:'beam',pose:{...stand0}});});
VENDOR.say({f:G(9.5),d:10,face:'alert',pose:{...stand0}});VENDOR.say({f:G(10.6),d:8,face:'beam',pose:{...POSES.cheer.pose}});
COOK.say({f:0,snap:true,face:'grin',pose:{...stand0,lean:.14}});COOK.say({f:G(13.4),d:8,face:'proud',pose:{...stand0}});
SELLER.say({f:0,snap:true,face:'smile',pose:{...stand0}});
CUST.forEach((c,i)=>c.say({f:G(21.0+.9*i+1.2),d:10,face:'beam',pose:{...stand0}}));
// ================= cameras =================
const cam=(pos:P,look:P,fov=62,dof=1.8,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],lk:P[],fov:[number,number],o:{dof?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.drift)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(lk,k),fov[0]+(fov[1]-fov[0])*k,o.dof??1.8,0);}});
const S=(s:number)=>F(s);
// ship path (x relative to SX)
const shipX=(t:number)=>{const k=smooth(ih(t,3.45,6.3));return mix(-34,46,k);};
const shipPos=(t:number)=>V(SX+shipX(t),0,-7.6);
const chase=(a:number,b:number):Move=>({a,b,blend:0,at(f){const t=f/30,k=ease.drift(clamp((f-a)/(b-a))),sp=shipPos(t);
 return cam([sp.x+mix(-20,10,k),mix(3.4,7,k),mix(14,22,k)],[sp.x+mix(5,4,k),mix(3.8,4.4,k),-4],62,1.8,0);}});
const CUTS=[0,1.45,2.93,5.95,7.84,9.75,11.99,14.85,16.7,18.63,21.35,24.8,26.8,28.63,30.3,31.65,33.4];
const follow=(a:number,b:number,o0=-.6,o1=.6,d=19):Move=>({a,b,blend:0,at(f){const t=f/30,k=ease.drift(clamp((f-a)/(b-a))),x=camelX(0,t)+1.0;return cam([x+2.0+mix(o0,o1,k),3.4,d],[x+2.0+mix(o0,o1,k)+mix(0,.4,k),3.0,0],62,2.4,0);}});
const MOVES:Move[]=[
 shot(S(0),S(1.45),[[1.2,3.3,8.6],[-.2,3.3,7.8]],[[-1.2,2.9,-.5],[-1.0,2.9,-.4]],[62,60],{dof:1.6}),
 shot(S(1.45),S(2.93),[[2.8,3.0,7.6],[.8,3.4,8.0],[-1.6,3.3,7.6]],[[-.5,3.2,-.2],[-.8,3.4,-.2]],[62,62],{dof:1.6,e:ease.inOut}),
 chase(S(2.93),S(5.95)),
 shot(S(5.95),S(7.84),[[SX+24,3.5,16],[SX+34,5,17],[SX+40,6,17]],[[SX+44,5,-4],[SX+47,6,-5],[SX+49,8,-6]],[64,62],{dof:2.2}),
 follow(S(7.84),S(9.75)),
 follow(S(9.75),S(11.99),.4,3.0,19),
 shot(S(11.99),S(14.85),[[KX-5,4.8,12.5],[KX-1,5.2,12.5],[KX+3,5.6,13]],[[KX-3.8,3.6,-2],[KX+1,3.8,-2],[KX+3.5,4.6,-2.2]],[62,62],{dof:2.2}),
 shot(S(14.85),S(16.7),[[KX+9.4,2.7,10.2],[KX+11.8,3.0,9.6]],[[KX+12.5,3.0,-2.6],[KX+12.5,3.5,-2.8]],[60,58],{dof:1.8}),
 shot(S(16.7),S(18.63),[[KX+12,3.4,4.8],[KX+12,3.6,4.2]],[[KX+12.5,4.2,-2.8],[KX+12.5,4.2,-2.8]],[58,58],{dof:1.6}),
 shot(S(18.63),S(21.35),[[TX-14,3.4,13],[TX-5,4.2,13.5],[TX+1,4.6,14]],[[TX-8,4.6,-3],[TX-3,4.4,-3],[TX+3,3.6,-2]],[64,64],{dof:2.6}),
 shot(S(21.35),S(24.8),[[TX-2,3.2,11],[TX+4,3.6,11.5],[TX+10,3.8,12]],[[TX+2,3.0,0],[TX+6,3.0,0],[TX+11,3.0,1]],[62,62],{dof:2.2}),
 shot(S(24.8),S(26.8),[[-2.0,4.3,7.0],[-.2,4.6,6.6]],[[1.0,2.9,-.5],[1.3,3.0,-.4]],[56,56],{dof:1.8}),
 shot(S(26.8),S(28.63),[[3.0,3.8,6.8],[.8,4.2,7.2]],[[1.2,3.0,-.5],[.6,3.1,-.6]],[56,56],{dof:1.8}),
 shot(S(28.63),S(30.3),[[-5.6,4.6,7.2],[-1.0,5.0,6.8],[4.2,4.6,7.2]],[[-2.4,2.3,-.2],[0,2.2,-.2],[2.4,2.5,-.2]],[58,58],{dof:1.8}),
 shot(S(30.3),S(31.65),[[-1.8,3.4,8.2],[-2.3,3.6,6.4]],[[-2.4,3.1,-1.4],[-2.4,3.1,-1.4]],[54,52],{dof:1.4}),
 shot(S(31.65),S(33.4),[[-4.8,3.6,8.2],[0,3.8,8.2],[4.8,3.6,8.4]],[[-2.5,3.0,0],[0,3.0,0],[2.5,3.0,0]],[60,60],{dof:2.0}),
 shot(S(33.4),S(END/30),[[.2,3.4,7.4],[.1,3.6,8.4]],[[0,3.7,-1.4],[0,3.7,-1.4]],[60,60],{dof:2.2}),
];
const cutFrames=CUTS.map(S);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= place =================
const locOf=(f:number)=>f<S(2.93)?0:f<S(7.84)?1:f<S(11.99)?2:f<S(18.63)?3:f<S(24.8)?4:0;
const Z3=V();void Z3;
const place=(b:Bean,vis:boolean,x:number,z:number,ry:number,s=1,y=0)=>{b.root.visible=vis;if(vis){b.root.position.set(x,y,z);b.root.rotation.y=ry;b.root.scale.setScalar(s);}};
const wp=(b:Bean,p:P)=>{b.root.updateMatrixWorld(true);return b.root.localToWorld(V(...p));};
const camelXs=(t:number)=>{const tt=Math.max(0,t-7.0),p=22*(1-Math.pow(1-clamp(tt/5.0),1.3));return p;};
const camelX=(i:number,t:number)=>DX-18+camelXs(t)-i*7;
// samosa hop paths: start at camel baskets, land on the stall counter
const hopT=(i:number)=>9.9+i*.27;
const hopFrom=(i:number,t:number)=>V(camelX(i%2,t)+.3,4.4,i%2?1.2:-1.2);
const hopTo=(i:number)=>V(DX+11-2.6+i*.9,2.7,-3.1);
const cupSlot=(i:number)=>21.2+.9*i;
function worldFrame(f:number){
 const t=f/30,loc=locOf(f);STALL.visible=loc===0;SEA.visible=loc===1;DES.visible=loc===2;KIT.visible=loc===3;TEA.visible=loc===4;
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 dome.mesh.visible=loc!==1;dome.sun.visible=loc!==1;sdome.mesh.visible=loc===1;
 if(loc===0){
  // ---- hook (0-2.93)
  const hook=t<2.93,chai=t>=24.8&&t<28.63,tr=t>=28.63&&t<31.65,fn=t>=31.65;
  gs.g.visible=hook;gPlate.visible=hook;gPot.g.visible=hook;gFlare.visible=hook;gQ.visible=hook;bigKnife.visible=hook&&t<1.7;gLight.visible=hook;
  stv.g.visible=chai;pan.g.visible=chai;jug.g.visible=chai;milk.visible=false;cubes.forEach(c=>c.visible=false);cgl.forEach(g=>g.g.visible=false);
  tray.visible=tr;fin.visible=fn;
  if(hook){
   const op=sm01(ih(t,.84,1.22));gs.open(op*.58,1);
   const over=op>.0?Math.sin(clamp((t-.84)/.5)*Math.PI)*.12:0;gs.L.rotation.y-=over;gs.R.rotation.y+=over;
   // hero beside the samosa, turned toward it
   place(HERO,true,-2.6,-1.5,.55);
   // knife: raised, chop at .84
   const up=1-sm01(ih(t,.15,.55)),chop=sm01(ih(t,.6,.84)),ret=sm01(ih(t,1.0,1.4));
   const hand0=wp(HERO,[.7,2.55+.55*up-.25*chop,.7+.15*chop]);
   HERO.grip[1]=t<1.5?hand0.clone():null;
   bigKnife.position.copy(hand0);bigKnife.lookAt(V(.1,3.7-1.7*chop+.9*ret,-.1));
   HERO.grip[0]=null;
   // potato rises out of the cut, floats, spins; "?" pops
   const pr=sm01(ih(t,.95,1.55)),pf=clamp((t-1.55)/1.2);const py=BASEY+.39*GS+.62+pr*.2+Math.sin(t*3)*.05*sm01(pf*4);
   gPot.g.visible=t>.9;gPot.g.position.set(.1,py,.3);gPot.g.rotation.set(0,Math.sin(t*1.4)*.5,Math.sin(t*2)*.08);gPot.g.scale.setScalar(.25+.8*pr);
   gFlare.position.set(.1,py,-.5);gFlare.scale.setScalar(3.0*pr*(1+.06*Math.sin(f*.5)));gLight.position.set(.1,py+.3,1.4);gLight.intensity=pr*12;
   const qk=FP_pop(ih(t,1.3,1.6));gQ.visible=t>1.3;gQ.position.set(.1,py+1.5+Math.sin(t*3.2)*.06,.3);gQ.scale.setScalar(.2+qk*.8);
  }
  if(chai){
   place(HERO,true,.25,-1.45,.72);
   const k1=sm01(ih(t,T(75)-.5,T(75)+.1)),k2=sm01(ih(t,27.45,27.9));
   const fillMilk=ih(t,T(76),T(76)+.9);const cubeT=T(78);
   const potP=V(1.7,BASEY+.5+.6*.9+.1,-.2);
   // jug in hands; pours milk at T(76) .. T(77)+
   const jh=wp(HERO,[.5,2.3,.95]);const pourK=sm01(ih(t,T(76)-.1,T(76)+.35))*(1-sm01(ih(t,T(77)+.2,T(77)+.7)));
   jug.g.visible=t<T(78)+.25;const jpos=V().lerpVectors(jh,V(potP.x-.5,potP.y+.9,potP.z),pourK);jug.g.position.copy(jpos);jug.g.rotation.set(0,Math.PI,-pourK*1.05);jug.g.rotation.y=0;jug.g.rotation.z=-pourK*1.0;
   jug.g.rotation.y=0;jug.g.position.copy(jpos);
   HERO.grip[0]=jpos.clone().add(V(-.3,.55,.15));HERO.grip[1]=jpos.clone().add(V(-.5,.9,-.1));
   if(t<T(78)+.2){HERO.grip[1]=jpos.clone().add(V(-.35,.7,.2));}
   milk.visible=pourK>.5&&t<T(77)+.5;if(milk.visible){const from=jug.g.localToWorld(V(jug.lip.x*1,jug.lip.y,0)),to=V(1.7,BASEY+.5+.72*.6,-.2);milk.position.copy(from).add(to).multiplyScalar(.5);milk.scale.set(1,from.distanceTo(to),1);milk.quaternion.setFromUnitVectors(V(0,1,0),from.clone().sub(to).normalize());}
   // sugar cubes drop one by one after T(78)
   cubes.forEach((c,i)=>{const t0=cubeT+.1+i*.16,u=(t-t0)/.55;c.visible=u>0&&u<1;if(c.visible){const x0=1.7-.5+i*.1;c.position.set(x0+(1.7-x0)*u*.3,potP.y+1.6-1.6*u*u-0.0,-.2+(i%3-1)*.15);c.rotation.set(u*5,u*4,0);}});
   // chai: milk white -> tea, swirling
   const tk=ih(t,T(77),T(79)+.8);pan.draw(Math.max(tk,fillMilk*.12),t*3.5*(1+tk));
   pan.liq.visible=true;
   if(t>=27.3){cgl.forEach((g,i)=>{g.g.visible=true;g.setTea(1);g.g.position.set(-.5-i*1.0+1.8,BASEY+.1,1.1);});}
   if(t>=T(79)+.4){/* hero lifts a full glass */const gh=wp(HERO,[.55,2.2,.9]);cgl[0].g.position.copy(gh).add(V(0,-.5,.2));cgl[0].g.visible=true;HERO.grip[1]=cgl[0].g.position.clone().add(V(-.25,.5,0));HERO.grip[0]=null;cgl[1].g.visible=false;cgl[2].g.visible=false;jug.g.visible=false;}
   void k1;void k2;
  }
  if(tr){
   const hx=-2.4+ih(t,28.9,29.5)*0;place(HERO,true,t<30.0?hx:-2.4,-1.5,t<30.0?.25:.1);
   const sam=traySam.g;sam.visible=true;
   if(t>=30.3){const hh=ih(t,30.3,30.7),mouth=wp(HERO,[0,2.75,.55]);const base=V(-2.4,BASEY+.16+.39,-.1);
    const pos=V().lerpVectors(base,mouth.add(V(.55,-.75,.15)),sm01(hh));const bite=ih(t,30.8,31.0);
    sam.parent!.updateMatrixWorld(true);const lp=tray.worldToLocal(pos);sam.position.copy(lp);sam.rotation.set(0,0,-.5*sm01(hh));
    HERO.grip[0]=pos.clone().add(V(-.28,-.2,.2));HERO.grip[1]=pos.clone().add(V(.28,-.2,.2));void bite;}
   else{sam.position.set(-2.35,.39+.16,0);sam.rotation.set(0,0,0);}
   trayJal.g.rotation.y=t*.4;
  }
  if(fn){
   place(HERO,true,0,t<33.4?-1.5:-1.35,0,t<33.4?1:1.25);finSam.g.rotation.y=Math.sin(t*1.5)*.3;finJal.g.rotation.y=t*.6;
   const k=ih(t,31.65,32.4);fin.children.forEach((c,i)=>{});void k;
   fin.children.forEach(o=>{});
   [finSam.g,finJal.g,finGlass.g].forEach((o,i)=>{const kk=FP_pop(ih(t,31.7+i*.5,32.0+i*.5));o.scale.setScalar(Math.max(.01,kk));});
   if(t>=33.4)HERO.grip[1]=wp(HERO,[.6,2.82,1.15]);
  }
 } else if(loc===1){
  const sp=shipPos(t);const bob=Math.sin(t*2.3)*.14,roll=Math.sin(t*1.7)*.035;
  shipG.position.set(sp.x,.0+bob,sp.z);shipG.rotation.set(0,0,roll);
  sacksA.forEach((s,i)=>{s.visible=t<3.0+i*.0&&true;});
  // dockers A: carry sacks from the pile to the ship while docked
  const docked=t<3.5,arrived=t>6.4;
  deckSacks.forEach((s,i)=>{s.visible=t>2.6+i*.28;s.position.y=2.3+((i%2)?.1:0);});
  carried.forEach(s=>s.visible=false);
  water.update(f,camera.position);
  (water.mat.uniforms.uFoam.value as THREE.Vector4[])[0].set(sp.x,sp.z,9,3.6);(water.mat.uniforms.uFoam.value as THREE.Vector4[])[1].set(SX-34,-1,13,3.4);(water.mat.uniforms.uFoam.value as THREE.Vector4[])[2].set(SX+46,-1,13,3.4);
  for(let i=0;i<3;i++){
   const d=DOCK[i];const pile=SX-37+i*.9;const per=1.5,ph=(((t-2.2+i*.5)%per)+per)%per/per;
   if(t<3.9){// loading: walk pile -> ship, hand over, return
    const ship0=SX-30;const carry=ph<.45,x=carry?mix(pile,ship0-1.2,ph/.45):mix(ship0-1.2,pile,(ph-.5)/.5);const x2=ph>=.45&&ph<.5?ship0-1.2:x;
    place(d,true,ph>=.45&&ph<.5?x2:x,-.6-(i-1)*.15,carry?Math.PI/2:-Math.PI/2,1,.5);d.setWalk(t*1.8+i,ph>=.45&&ph<.5?0:1);
    const c=carried[i];c.visible=carry;if(carry){const hp=wp(d,[0,1.3,.95]);c.position.copy(hp).add(V(0,-.55,0));d.grip[0]=hp.clone().add(V(-.5,0,.0));d.grip[1]=hp.clone().add(V(.5,0,0));}
   } else if(t<6.3){place(d,true,pile,-.4-(i-1)*.2,.5,1,.5);d.setWalk(0,0);sacksA[i].visible=false;}
   else place(d,false,0,0,0);
  }
  sacksA.forEach((s,i)=>{s.visible=i<4?t<2.5+i*.4:t<2.9+i*.12;});
  // dockers B at the India pier: unload
  for(let i=3;i<6;i++){const d=DOCK[i];const j=i-3;const pile=SX+53+j*.9;const per=1.5,ph=(((t-6.4+j*.5)%per)+per)%per/per;
   if(t>6.2){const ship0=SX+47;const carry=ph<.45;const x=carry?mix(ship0+1.2,pile,ph/.45):mix(pile,ship0+1.2,(ph-.5)/.5);
    place(d,true,x,-.6+(j-1)*.15,carry?-Math.PI/2:Math.PI/2,1,.5);d.setWalk(t*1.8+i,1);
    const c=carried[i];c.visible=carry;if(carry){const hp=wp(d,[0,1.3,.95]);c.position.copy(hp).add(V(0,-.55,0));d.grip[0]=hp.clone().add(V(-.5,0,0));d.grip[1]=hp.clone().add(V(.5,0,0));}
   } else place(d,false,0,0,0);}
  sacksB.forEach((s,i)=>{s.visible=t>6.6+i*.2;});
  const yk=FP_pop(ih(t,5.9,6.25));yearBoard.g.visible=t>5.85;yearBoard.g.scale.setScalar(Math.max(.01,yk));
  void docked;void arrived;
  // keep water under the camera
  water.mesh.position.set(camera.position.x,-.6,camera.position.z);
 } else if(loc===2){
  const lead=camelX(0,t);
  for(let i=0;i<3;i++){const c=camels[i].c,x=camelX(i,t);c.g.visible=true;c.g.position.set(x,0,.2+(i%2)*.3);c.g.rotation.y=0;const v=camelXs(t+.03)-camelXs(t);c.setWalk(camelXs(t)*2.6+i*1.1,clamp(v*30/4),1);
   camels[i].bl.forEach((b,bi)=>{b.items.forEach((s,si)=>{const k=si*2+bi;s.g.visible=!(i===0&&k<5&&t>hopT(k));});});
   const m=MERCH[i];const mx=x+3.2,mz=.2+(i%2)*.3+1.35;place(m,true,mx,mz,Math.PI/2);m.setWalk(camelXs(t)*.9+i*.3,clamp((camelXs(t+.03)-camelXs(t))*30/3.5));
   c.g.updateMatrixWorld(true);const nose=c.nose();const hand=wp(m,[-.1,2.3,.6]);m.grip[1]=hand.clone();
   const r=ropes[i];r.visible=true;const mid=nose.clone().add(hand).multiplyScalar(.5);r.position.copy(mid);r.scale.set(1,nose.distanceTo(hand),1);r.quaternion.setFromUnitVectors(V(0,1,0),hand.clone().sub(nose).normalize());}
  // hopping samosas: camel 0 baskets shed samosas that arc to the stall counter
  const sh=t>=10.3;
  hopS.forEach((s,i)=>{const t0=hopT(i),u=(t-t0)/1.15;const on=u>0&&u<1;s.g.visible=on;stallSam[i].g.visible=u>=1;
   if(on){const a=hopFrom(i,t0),b=hopTo(i);const pp=V().lerpVectors(a,b,u);pp.y+=Math.sin(u*Math.PI)*4.2;s.g.position.copy(pp);s.g.rotation.set(u*Math.PI*2,u*3,Math.sin(u*Math.PI*4)*.4);const sq=1+.25*Math.sin(u*Math.PI*2);s.g.scale.set(1/Math.sqrt(sq),sq,1/Math.sqrt(sq));}
   else s.g.scale.setScalar(1);});
  void sh;void lead;
  place(VENDOR,true,DX+11,-4.6,0,1);VENDOR.setWalk(0,0);
 } else if(loc===3){
  // ---- jalebi
  const tj=[11.99,12.5,13.0];
  place(COOK,true,KX-4,-3.6,0,1.3);const cookTarget=jals.length;void cookTarget;
  let active=-1;for(let i=0;i<3;i++)if(t>=tj[i])active=i;
  const bags=batter;bagsUpdate(t,tj,active);
  jals.forEach((j,i)=>{const p=ih(t,tj[i],tj[i]+.5);j.setP(p);const cook=ih(t,tj[i]+.5,tj[i]+1.4);
   const lift=ih(t,13.2+i*.28,13.2+i*.28+.7);
   if(lift>0){const from=V(KX-4+JX[i],1.8,-1.2+JZ[i]),to=V(KX+4.4+[-1.3,0,1.2][i],1.78,-1.2+[.4,-.5,.4][i]);const pp=V().lerpVectors(from,to,smooth(lift));pp.y+=Math.sin(lift*Math.PI)*2.4;j.g.position.copy(pp);j.g.rotation.set(Math.sin(lift*Math.PI)*.5,lift*2.0,0);}
   else{j.g.position.set(KX-4+JX[i],1.8,-1.2+JZ[i]);j.g.rotation.set(0,0,0);}
   const m=j.mat as THREE.MeshStandardMaterial;m.color.set('#f6e0a0').lerp(new THREE.Color('#ff9a1a'),smooth(cook));m.emissiveIntensity=.1+.45*smooth(cook);});
  kstove.fl.update(f,1);
  const zk=FP_pop(ih(t,T(40)-.05,T(40)+.3));zBoard.g.visible=t>T(40)-.1;zBoard.g.scale.setScalar(Math.max(.01,zk));
  skim.visible=false;
  // ---- cookbook
  const open=sm01(ih(t,15.6,16.3));book.open(open);
  const lift=ih(t,17.7,18.4);
  bookJ.g.visible=false;const bp=V();
  btab.visible=true;void bp;
  place(COOK,true,KX-4,-3.6,0,1.3);
  COOK.grip[0]=null;COOK.grip[1]=null;
  if(t<14.85){const ph=t*4.0,tp=active>=0?jals[active].g.position.clone():V(KX-4,1.8,-1.2);const r=.7;const hand=V(tp.x+Math.cos(ph)*r*.6,tp.y+1.5,tp.z+Math.sin(ph)*r*.6);COOK.grip[1]=hand.clone();COOK.grip[0]=wp(COOK,[-.4,2.0,.5]);
   batter.visible=t<13.7;batter.position.copy(hand).add(V(0,-.4,0));batter.rotation.set(Math.PI,0,0);batter.scale.set(1,1,1);}
  else{batter.visible=false;COOK.root.visible=false;}
  if(t>=13.2&&t<14.85){COOK.grip[1]=null;COOK.grip[0]=null;}
 } else {
  // ---- tea street
  place(SELLER,true,TX+4,-2.7+.0,0);SELLER.setWalk(0,0);
  const idxs=[0,1,2,3,4,5,6];
  idxs.forEach(i=>{const b=CUST[i],ta=cupSlot(i);const z=2.3;const c=cups[i];c.g.visible=false;
   const ax=TX+2.2;// where they stop at the cart
   if(t<ta-.3){const x=ax-(ta-.3-t)*1.9;place(b,true,x,z,Math.PI/2);b.setWalk((t)*1.9,1);}
   else if(t<ta+.65){const u=ih(t,ta-.3,ta);const ry=mix(Math.PI/2,Math.PI*.92,sm01(u));place(b,true,ax,z,ry);b.setWalk(0,0);
    const rh=V(ax+.3,2.85,z-.9);const sellerHand=V(TX+3.4+i*0,2.95,z-.8);const cp=V().lerpVectors(V(TX+4.2,2.45,-.9),sellerHand,sm01(ih(t,ta-.2,ta+.05)));c.g.visible=true;c.g.position.copy(cp);
    SELLER.grip[1]=V(TX+4.2+(ax-TX-4.2)*.3,2.9,z-1.2).lerp(V(TX+4.4,2.7,-.2),0);
    if(t>ta+.1)c.g.position.copy(wp(b,[.18,1.95,.95]));b.grip[1]=c.g.position.clone().add(V(0,.1,0));}
   else{const u=ih(t,ta+.65,ta+1.7),fx=ax+4.4+(i%3)*1.6+(i/3|0)*.0;const x=mix(ax,fx,sm01(u)),ry=mix(Math.PI*.92,.3+(i%3-1)*.15,sm01(ih(t,ta+.65,ta+1.0)));
    place(b,true,x,z+(i%3)*.5,ry);b.setWalk((t-ta)*1.6,u<1?1:0);
    c.g.visible=true;const mouth=wp(b,[0,2.6,.62]),chest=wp(b,[.18,1.95,.95]);const sip=sm01(Math.sin((t-ta)*2.4)*.5+.5)*(u>=1?1:.0)+(u<1?0:0);
    const hp=V().lerpVectors(chest,mouth.add(V(.0,-.15,.05)),clamp(sip*1.2));c.g.position.copy(hp);b.grip[1]=hp.clone().add(V(.0,.05,0));}
  });
  const ek=FP_pop(ih(t,T(60),T(60)+.3));eraBoard.g.visible=t>T(60)-.02;eraBoard.g.scale.setScalar(Math.max(.01,ek));eraBoard.g.position.x=camLookX-.2;
  const sh=Math.sin(t*3)*.0;void sh;
  const idleK=kettleBig;void idleK;
 }
 if(loc!==3){batter.visible=false;skim.visible=false;}
}
function bagsUpdate(_t:number,_tj:number[],_a:number){}
function sm01(x:number){return smooth(x);}
function FP_pop(t:number){t=clamp(t);return t<.6?t/.6*1.14:1.14-.14*(t-.6)/.4;}
// ================= frame =================
function renderWorld(f:number,draw=true){
 const loc=locOf(f);look(LOOKS[loc]);sky.apply();scene.background=null;
 const sh=(key.shadow.camera as THREE.OrthographicCamera);const big=loc===1||loc===2?34:loc===3?20:14;if(sh.right!==big){Object.assign(sh,{left:-big,right:big,top:big,bottom:-big});sh.updateProjectionMatrix();}
 key.target.position.set(LOOKS[loc].kp[3],0,LOOKS[loc].kp[4]);
 const c=journey(MOVES,f,0);camLookX=c.look.x;applyCam(camera,c);worldFrame(f);
 camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 dome.mesh.position.copy(camera.position);dome.sun.position.copy(camera.position).addScaledVector(SD,215);sdome.mesh.position.copy(camera.position);
 fxS.update(f);fxK.update(f);fxT.update(f);fxD.update(f);fxSea.update(f);
 {const t=f/30,hook=locOf(f)===0;stW[0].update(f,hook&&t>=T(77)&&t<28.63?1:0);stW[1].update(f,hook&&t>=28.63&&t<31.65?1:0);stW[2].update(f,hook&&t>=T(93)-.4?1:0);stW[3].update(f,0);
  kW[0].update(f,locOf(f)===3&&t>=12.2?1:0);kW[1].update(f,locOf(f)===3&&t>=13.4?1:0);tW.update(f,locOf(f)===4?1:0);}
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++){Ty.heads[f]=[];}
for(let f=0;f<END;f+=1)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);
 if(f>=S(16.7)&&f<S(18.63)){FP.drawBookInsert(out,W,H,(f-S(16.7))/30,(S(18.63)-S(16.7))/30);}
 if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}

// ---- brand-mark probe (review evidence): screen size, in-frame and occlusion fractions of each in-world mark for frame f
const BRAND_MARKS:{n:string,o:THREE.Object3D,w:number,h:number}[]=[{n:'stall banner',o:stallBanner,w:10.4,h:2.9},{n:'kitchen banner',o:kitBanner,w:9,h:2.5},{n:'tea banner',o:teaBanner,w:11,h:3.1},{n:'book banner',o:bookSticker,w:6.4,h:1.8}];
const rc=new THREE.Raycaster();
(window as any).brandProbe=(f:number)=>{renderWorld(f,false);const res:any[]=[];const k=1440/W;
 const vis=(o:THREE.Object3D)=>{let v=true;o.traverseAncestors(a=>{if(!a.visible)v=false;});return v&&o.visible;};
 const blockers:THREE.Object3D[]=[];scene.traverse(o=>{const m=o as THREE.Mesh;if(m.isMesh&&vis(o)&&!(m.material as any).transparent&&!(m as any).isSprite&&o.layers.test(camera.layers)&&!o.userData.noInk&&!(o.parent&&o.parent.userData.brand))blockers.push(o);});
 for(const m of BRAND_MARKS){if(!vis(m.o))continue;m.o.updateMatrixWorld(true);const c=V().setFromMatrixPosition(m.o.matrixWorld);const q=new THREE.Quaternion();m.o.getWorldQuaternion(q);const sc=V();m.o.getWorldScale(sc);
  const rx=V(1,0,0).applyQuaternion(q),uy=V(0,1,0).applyQuaternion(q),nz=V(0,0,1).applyQuaternion(q);
  if(nz.dot(camera.position.clone().sub(c))<=0)continue;
  let inF=0,occ=0,cap=0,n=0;let ymin=1e9,ymax=-1e9;
  for(let i=-2;i<=2;i++)for(let j=-1;j<=1;j++){n++;const p=c.clone().addScaledVector(rx,i*m.w*sc.x*.2).addScaledVector(uy,j*m.h*sc.y*.4);const pr=p.clone().project(camera);
   if(Math.abs(pr.x)<.98&&Math.abs(pr.y)<.98&&pr.z<1){inF++;const sy=(1-pr.y)/2;if(sy>.69&&sy<.83)cap++;rc.set(camera.position,p.clone().sub(camera.position).normalize());rc.far=p.distanceTo(camera.position)-.15;const hit=rc.intersectObjects(blockers,false);if(hit.length)occ++;}
   const pr2=p.clone().project(camera);ymin=Math.min(ymin,pr2.y);ymax=Math.max(ymax,pr2.y);}
  const hpx=(ymax-ymin)/2*H*k*(2/ (2*.8))*1; // projected height of the middle rows (j=-1..1 spans .8 of plane height)
  res.push({mark:m.n,inFrame:inF/n,occluded:occ/Math.max(1,inF),underCaption:cap/Math.max(1,inF),planeHeightPx1440:Math.round(hpx/.8*.8)});}
 // hero shirt chest patch
 if(HERO.root.visible&&vis(HERO.root)){const ch=wp(HERO,[0,2.1,.36]),pr=ch.clone().project(camera);const fw=V(0,0,1).applyQuaternion(HERO.root.getWorldQuaternion(new THREE.Quaternion()));const facing=fw.dot(camera.position.clone().sub(ch).normalize());
  const e=wp(HERO,[0,2.1+.5,.36]).project(camera);const hpx=Math.abs(e.y-pr.y)/2*H*k;res.push({mark:'hero shirt',inFrame:Math.abs(pr.x)<.95&&Math.abs(pr.y)<.95?1:0,facing:+facing.toFixed(2),chestPatchHeightPx1440:Math.round(hpx)});}
 return res;};
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
