import * as THREE from 'three';
import {stage,V,ready,clamp,smooth} from '../../engine/kit';
import {Bean,REST,v5,type CastOptions} from '../../engine/character';
import {POSES,act} from '../../engine/poses';
import {journey,ease,applyCam,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,smoke,sparks,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryMaterial,libraryEnv,warmLibrary} from '../../templates/library/library';
import {box,cyl,col,std} from '../../engine/world';
import * as SP from '../../engine/sunprops';
import words0 from './audio/words.json';
// "Sun Cooks Food" Doodle Story Tales short (Hindi). Facts: de Saussure 1767 hot box ~88 C (Britannica / Wikipedia "solar cooker"), Mount Abu solar kitchen (reported "up to 50,000" meals/day).
// Every value below is a pure function of the frame number f. Cues are keyed to word times T(i).
const F=(s:number)=>Math.round(s*30);
const END=F(37.0);
const ENDS:Record<number,string>={5:'।',11:'।',26:'।',39:'।',43:'।',56:'।',59:'?',73:'।',88:'।',101:'।',106:'?',109:'।'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(ENDS[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const NOCAPS=new URLSearchParams(location.search).get('nocaps')==='1';
const WX=100,CTX=200,ABX=400;
const SD=V(-.5,.58,-.64).normalize();// the one sun, same for every place
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.035,.14,.31,.58,.83,.95,1],sat:[1.14,1.24,1.1],tintS:[.014,-.004],tintM:[.006,.004],tintH:[-.006,.012],vig:[.07,.55]},bloom:.55});
scene.fog=new THREE.Fog('#f4dcb0',95,250);
const mk=(x:number,o:any={})=>({h:['#fff2dc','#d6b27c'] as [string,string],hi:1.1,k:'#ffe2b0',ki:2.9,kp:[x-12,20,-2,x,-3],r:'#d8ecff',ri:.6,env:.6,bg:'#7ac4ff',lit:'#fff1d6',shade:'#c4c6ea',rimc:'#e4f0ff',dir:[.45,.62,.64],...o});
const L_COURT=mk(0),L_WORK=mk(WX),L_CUT=mk(CTX,{ki:2.4,hi:1.25}),L_ABU=mk(ABX,{kp:[ABX-12,22,-2,ABX,-10],ki:3.1});
// ---------------- assets
const MODELS=['citysub.building-type-a','citysub.building-type-c','citysub.building-type-d','citysub.building-type-e','citysub.building-type-h','citysub.building-type-i','citysub.tree-large','citysub.tree-small','nature.tree_palmTall','nature.tree_palmDetailedTall','nature.plant_bushLarge','nature.plant_bush','nature.flower_redA','nature.flower_yellowA','nature.flower_purpleA','nature.cactus_tall','nature.cactus_short','nature.cliff_large_rock','nature.rock_tallA','nature.rock_tallC','nature.rock_largeA','nature.rock_largeF','nature.rock_smallI','nature.tent_detailedOpen','survival.barrel','survival.resource-wood','furn.bookcaseClosed','nature.crop_pumpkin','nature.crop_melon','nature.fence_simple','survival.campfire-pit'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','PavingStones092','Gravel022','Planks037B','Concrete034','Rock030']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:false,envIntensity:.62,rotation:1.4});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const grnd=(g:THREE.Object3D,m:THREE.Material,w:number,d:number,x:number,z:number)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,d),m);p.rotation.x=-Math.PI/2;p.position.set(x,0,z);p.receiveShadow=true;p.layers.set(3);g.add(p);return p;};
const dome=SP.skyDome(SD);scene.add(dome.mesh,dome.sun);
// ---------------- beans
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HSUIT='#2f6fe0';
const HERO=bean({name:'hero',suit:HSUIT,paint:brandShirt(undefined,HSUIT,{scale:1.2}),hair:'crop',hairColor:'#3a2418',seed:3});
const SAUS=bean({name:'saussure',suit:'#7a2f58',collar:'#f4efe6',hair:'crop',hairColor:'#e8e2d6',seed:5});
SP.wig(SAUS.head);
const QCOL=['#e8432f','#18a07a','#f2b01e','#8a4bd8','#e86aa6','#1fa8d8','#f07a1a','#4aa83a','#d8328a'];
const QHAIR:any[]=['crop','slick','bun-small','ponytail-slim'];
const QHW:any[]=[undefined,'beanie',undefined,'cap',undefined,'flatcap',undefined,'beanie',undefined];
const queue=QCOL.map((c,i)=>{const o:any={name:'q'+i,suit:c,seed:20+i,hairColor:['#2a1a12','#5a3a22','#1a1a1a','#8a5a2a'][i%4]};if(QHW[i]){o.headwear=QHW[i];o.hwColor=QCOL[(i+4)%9];o.hwBrim='#2a2a2a';}else o.hair=QHAIR[i%4];if(i%3===1)o.dress=true;return bean(o);});
const COOKS=[0,1,2].map(i=>bean({name:'cook'+i,suit:['#1f9d8a','#e8432f','#6a4bd8'][i],headwear:'cap',hwColor:['#ffffff','#f2b01e','#e8432f'][i],hwBrim:'#d8d0c0',seed:40+i,hairColor:'#2a1a12'}));
const BEANS=[HERO,SAUS,...queue,...COOKS];
BEANS.forEach(b=>{b.noBlinkUntil=END;});
// ================= LOCATION 1: hero courtyard =================
const COURT=new THREE.Group();scene.add(COURT);
grnd(COURT,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#ecd0a2',hueMix:.4,sat:1.1,bright:1.25}),260,150,0,-30);
box(COURT,0,2.9,-10,70,5.8,.8,libraryMaterial('Concrete034',6,1,{look:'stylised',hue:'#ee9a60',hueMix:.55,sat:1.15,bright:1.2}));
box(COURT,0,5.95,-10,70.4,.3,1.1,col('#c4552a',.6));
for(const [n,x,z,h,hue,ry] of [['a',-24,-18,11,'#f2c48a',.1],['c',-8,-19,10,'#8fd0c0',-.1],['d',12,-18,11,'#f0a0a0',.12],['e',30,-19,10,'#f4dc8a',-.08],['h',-40,-17,10,'#a8b8f0',.2],['i',46,-17,11,'#f2b07a',-.15]] as any[])M('citysub.building-type-'+n,{height:h,at:[x,0,z],ry,parent:COURT,hue,hueMix:.3});
for(const [x,z,h] of [[-13,-7.5,13],[16,-7.8,12.5],[-30,-8,12],[34,-8,13]] as number[][])M(h>12.6?'nature.tree_palmTall':'nature.tree_palmDetailedTall',{height:h,at:[x,0,z],parent:COURT,ry:x});
for(let i=0;i<26;i++){const x=-24+i*2+((i*7)%3)*.3;M(['nature.flower_redA','nature.flower_yellowA','nature.flower_purpleA'][i%3],{height:.95,at:[x,0,-8.6+(i%3)*.5],parent:COURT});}
for(const [x,z,h] of [[-6,-8.4,2.1],[7,-8.4,2.4],[-18,-8.2,2.3],[20,-8.3,2.2]] as number[][])M('nature.plant_bushLarge',{height:h,at:[x,0,z],parent:COURT,hue:'#4fb04a',hueMix:.4});
const courtBanner=brandSign({w:7.4,h:2.07,style:'banner',bg:'#ffd23f',glow:1.05});courtBanner.position.set(3,4.0,-9.55);COURT.add(courtBanner);
// sun table, long pot table
const tableM=libraryMaterial('Planks037B',3,2,{look:'stylised',hue:'#a86a38',hueMix:.5,bright:1.2});
const sunTable=new THREE.Group();COURT.add(sunTable);cyl(sunTable,0,.65,0,.8,1.3,col('#e6d2ac',.9),.95,32);const slab=cyl(sunTable,0,1.34,0,1.0,.12,col('#cdb58a',.9),1.0,32);void slab;
const rowTable=new THREE.Group();COURT.add(rowTable);box(rowTable,0,1.5,0,15,.3,2.4,tableM);for(const x of[-6.6,6.6])for(const z of[-.9,.9])box(rowTable,x,.72,z,.3,1.4,.3,tableM);
rowTable.position.set(0,0,-5.4);
// the 15 CRORE KM sign
const kmSign=SP.board(3.3,3.6,{frame:'#3a2a1c',posts:3.2});kmSign.g.position.set(1.5,5.0,-3.6);kmSign.g.rotation.y=-.08;COURT.add(kmSign.g);
function drawKm(f:number){const t=f/30,k=smooth(clamp((t-.1)/1.5));kmSign.draw((c,w,h)=>{c.fillStyle='#ff6a1a';c.fillRect(0,0,w,h);c.fillStyle='#ffd23f';c.beginPath();c.arc(w*.18,h*.12,h*.07,0,7);c.fill();
 c.strokeStyle='#fff3d0';c.lineWidth=h*.015;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);
 SP.bigText(c,String(Math.round(15*k)),w*.5,h*.34,h*.5,'#ffffff','#20142a');SP.bigText(c,'CRORE',w*.5,h*.64,h*.17,'#fff3d0','#20142a');SP.bigText(c,'KM',w*.5,h*.84,h*.24,'#ffd23f','#20142a');});}
// ================= LOCATION 2: 1767 workshop courtyard =================
const WORK=new THREE.Group();scene.add(WORK);
grnd(WORK,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#d7c29a',hueMix:.45,sat:1.05,bright:1.22}),260,150,WX,-30);
box(WORK,WX,4,-9,70,8,.9,libraryMaterial('Concrete034',6,1,{look:'stylised',hue:'#f0cc98',hueMix:.6,sat:1.15,bright:1.45}));
box(WORK,WX,8.1,-9,70.4,.35,1.2,col('#8a4a2a',.6));
for(const [x,c] of [[-14,'#3a6aa8'],[-1,'#3a6aa8'],[18,'#3a6aa8'],[30,'#3a6aa8']] as any[]){box(WORK,WX+x,4.6,-8.5,2.2,3.0,.3,col('#26324a',.5));box(WORK,WX+x,4.6,-8.4,2.6,.25,.3,col('#b07a48'));for(const s of[-1,1])box(WORK,WX+x+s*1.5,4.6,-8.35,.9,3.0,.2,col(c,.6));}
for(const [n,x,z,h,hue] of [['h',-26,-18,11,'#e8c48a'],['i',-6,-19,12,'#9ac0e0'],['c',22,-18,10,'#f0b090'],['e',44,-18,11,'#e8d890']] as any[])M('citysub.building-type-'+n,{height:h,at:[WX+x,0,z],parent:WORK,hue,hueMix:.3});
for(const [x,z,h] of [[-24,-8,11],[30,-8.2,12],[44,-8,11]] as number[][])M('citysub.tree-large',{height:h,at:[WX+x,0,z],parent:WORK});
M('furn.bookcaseClosed',{height:7.2,at:[WX-14,0,-7.4],parent:WORK,hue:'#8a5a38',hueMix:.3});M('survival.barrel',{height:2.6,at:[WX-11,0,-7],parent:WORK});
M('survival.barrel',{height:2.4,at:[WX-15,0,-4],parent:WORK,ry:1});M('survival.resource-wood',{height:1.6,at:[WX-17,0,-5],parent:WORK});M('survival.barrel',{height:2.4,at:[WX+19,0,-2.5],parent:WORK});
// bench (building scene), box scene, sun table
const BENCH=new THREE.Group();WORK.add(BENCH);BENCH.position.set(WX-4.5,0,-6.0);
box(BENCH,0,1.55,0,9,.3,2.3,tableM);for(const x of[-4.1,4.1])for(const z of[-.9,.9])box(BENCH,x,.72,z,.3,1.4,.3,tableM);
for(let i=0;i<4;i++)box(BENCH,-3.4+i*.35,1.78+i*.07,.4,2.2,.1,.4,col('#c88a4a',.8));// planks
box(BENCH,3.1,1.8,.2,1.2,.3,1.2,col('#15131c',.5));// black base slab
const STABLE=new THREE.Group();WORK.add(STABLE);STABLE.position.set(WX+7,0,-5);
box(STABLE,0,1.5,0,5.2,.3,2.4,tableM);for(const x of[-2.3,2.3])for(const z of[-.9,.9])box(STABLE,x,.72,z,.3,1.4,.3,tableM);
const yearBoard=SP.board(5.6,2.5,{frame:'#6a4524'});yearBoard.g.position.set(WX-4.5,5.6,-8.3);WORK.add(yearBoard.g);
const workBanner=brandSign({w:7.4,h:2.07,style:'banner',bg:'#ffd23f',glow:1.05});workBanner.position.set(WX+7.5,6.4,-8.5);WORK.add(workBanner);
const BS=.62,sbox=SP.glassBox(tableM);sbox.g.scale.setScalar(BS);WORK.add(sbox.g);
const mallet=new THREE.Group();{const hd=box(mallet,0,.1,0,.34,.3,.34,col('#8a5a30',.7));void hd;cyl(mallet,0,-.35,0,.05,.8,col('#c28a4a',.7));}mallet.visible=false;WORK.add(mallet);
const thermo=SP.thermometer();thermo.g.position.set(WX+12.4,0,-4.4);WORK.add(thermo.g);
const stamp=SP.board(5.6,2.2,{frame:'#7a1010'});stamp.draw((c,w,h)=>{c.fillStyle='#fff0d0';c.fillRect(0,0,w,h);c.strokeStyle='#c8201c';c.lineWidth=h*.06;c.strokeRect(h*.08,h*.08,w-h*.16,h-h*.16);SP.bigText(c,'OLDEST',w/2,h/2,h*.62,'#d8261e','#fff0d0');});
stamp.g.visible=false;WORK.add(stamp.g);
const qmark=SP.board(2.4,3.0,{frame:'#20142a'});qmark.draw((c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);SP.bigText(c,'?',w/2,h*.52,h*.95,'#20142a','#fff3c0');});qmark.g.visible=false;WORK.add(qmark.g);
const rayW=SP.sunRay(SD);WORK.add(rayW.g);
const rayC=SP.sunRay(SD);COURT.add(rayC.g);
const potC=SP.cookPot(.62,'#e0452e');COURT.add(potC.g);
const spoon=SP.ladle(1.1);spoon.scale.setScalar(.8);spoon.visible=false;WORK.add(spoon);
const woodSaus=col('#fff',1);void woodSaus;
// ================= LOCATION 3: cutaway diorama =================
const CUTG=new THREE.Group();scene.add(CUTG);
grnd(CUTG,libraryMaterial('PavingStones092',22,16,{look:'stylised',hue:'#e2cfa6',hueMix:.4,bright:1.2}),260,150,CTX,-30);
const cut=SP.cutaway(tableM);cut.g.position.set(CTX,1.4,0);CUTG.add(cut.g);
const labIn=SP.board(3.3,1.1,{frame:'#20142a'});labIn.draw((c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);SP.bigText(c,'LIGHT IN',w/2,h/2,h*.62,'#20142a','#fff3c0');});labIn.g.position.set(CTX+2.0,10.0,.4);CUTG.add(labIn.g);
const labHeat=SP.board(4.4,1.0,{frame:'#20142a'});labHeat.draw((c,w,h)=>{c.fillStyle='#e8321e';c.fillRect(0,0,w,h);SP.bigText(c,'HEAT TRAPPED',w/2,h/2,h*.46,'#ffffff','#20142a');});labHeat.g.position.set(CTX,1.9,1.12);CUTG.add(labHeat.g);
const stickerBox=brandSign({w:2.6,h:1.6,style:'sticker',bg:'#ffd23f',glow:1});stickerBox.position.set(CTX-9.0,3.4,.4);CUTG.add(stickerBox);
{const bb=SP.board(.1,.1);void bb;}
// ================= LOCATION 4: Mount Abu solar kitchen =================
const ABU=new THREE.Group();scene.add(ABU);
grnd(ABU,libraryMaterial('Gravel022',26,26,{look:'stylised',hue:'#e2b36a',hueMix:.75,sat:1.2,bright:1.5}),400,260,ABX,-60);
// hills
for(const [x,z,h,ry,n] of [[-70,-96,26,.3,'nature.cliff_large_rock'],[-40,-100,32,1.2,'nature.cliff_large_rock'],[0,-104,36,2.1,'nature.cliff_large_rock'],[44,-100,30,.5,'nature.cliff_large_rock'],[80,-92,26,1.8,'nature.cliff_large_rock'],[-96,-60,22,.9,'nature.cliff_large_rock'],[100,-56,24,2.6,'nature.cliff_large_rock'],[-26,-80,16,.2,'nature.rock_tallA'],[28,-84,18,1.0,'nature.rock_tallC'],[62,-70,12,.4,'nature.rock_tallA']] as any[])M(n,{height:h,at:[ABX+x,0,z],ry,parent:ABU,hue:'#cf8e5a',hueMix:.5,sat:1.1,ink:'pass'});
for(const [x,z,h,n] of [[-24,-6,5,'nature.cactus_tall'],[26,-10,4,'nature.cactus_tall'],[-16,-30,3.5,'nature.cactus_short'],[34,-30,3.6,'nature.cactus_short'],[-34,-44,5,'nature.cactus_tall'],[30,-58,5,'nature.cactus_tall']] as any[])M(n,{height:h,at:[ABX+x,0,z],parent:ABU});
for(const [x,z,h] of [[-20,-14,1.4],[22,-18,1.8],[-28,-24,1.5],[10,-23,1.3],[-8,-40,1.9],[24,-44,1.6],[-26,-52,2.0]] as number[][])M('nature.rock_largeF',{height:h,at:[ABX+x,0,z],parent:ABU,ry:x});
// dishes
const FOC=V(ABX,3.6,.2);const dishes:ReturnType<typeof SP.dish>[]=[];const beamsG=new THREE.Group();ABU.add(beamsG);
const rows=[-18,-28,-38,-48];
rows.forEach((z,r)=>{const xs=[-20,-10,0,10,20].map(x=>x+(r%2?5:0)).filter(x=>Math.abs(x)<=23);for(const x of xs){const d=SP.dish(3.3);d.g.position.set(ABX+x,0,z);ABU.add(d.g);const to=FOC.clone().sub(V(ABX+x,3.5,z)).normalize();to.y+=.62;d.aim(to);dishes.push(d);}});
ABU.updateMatrixWorld(true);
const beams:THREE.Mesh[]=[];for(const d of dishes){const c=d.center();const b=SP.beam(c,FOC,.16,'#fff0b0',1.6,.3);beamsG.add(b);beams.push(b);}
const focusFlare=SP.flare('#fff4c8',6,1.8);focusFlare.position.copy(FOC);ABU.add(focusFlare);
const focusLight=new THREE.PointLight('#ffe0a0',28,22,1.3);focusLight.position.copy(FOC);ABU.add(focusLight);
// kitchen
const kmat=libraryMaterial('Concrete034',4,2,{look:'stylised',hue:'#f0d29a',hueMix:.55,bright:1.3});
box(ABU,ABX,3.4,5.1,24,6.8,.6,libraryMaterial('Concrete034',4,2,{look:'stylised',hue:'#d27a40',hueMix:.7,bright:1.2}));box(ABU,ABX,6.9,1.4,25,.4,8.2,col('#d8452a',.55));box(ABU,ABX,7.25,1.4,25.4,.2,8.6,col('#8a2a18',.6));
for(const x of[-13,13])box(ABU,ABX+x,3.4,4.5,.6,6.8,.6,col('#8a4a2a',.6));
box(ABU,ABX,.55,.4,22,1.1,2.8,tableM);box(ABU,ABX,1.2,.4,22.6,.2,3.1,col('#c9ccd4',.35));
const ABUPOTS=[-6,0,6].map(x=>{const p=SP.cookPot(.95,'#c8cdd6',{metal:true});p.g.position.set(ABX+x,1.3,.4);ABU.add(p.g);p.setCooked(1);return p;});
const abuBanner=brandSign({w:6.6,h:1.85,style:'banner',bg:'#ffd23f',glow:1.05});abuBanner.position.set(ABX,5.4,-2.45);abuBanner.rotation.y=Math.PI;ABU.add(abuBanner);
const mealBoard=SP.board(6.6,3.6,{frame:'#20142a',posts:5.2});mealBoard.g.position.set(ABX+5.8,7.0,-5.2);mealBoard.g.rotation.y=.4;ABU.add(mealBoard.g);
function drawMeals(f:number){const t=f/30,k=1-Math.pow(1-clamp((t-T(94))/1.15),3),sh=smooth(clamp((t-T(93)+.25)/.3));mealBoard.draw((c,w,h)=>{c.fillStyle='#1c7a4e';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.025;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);
 SP.bigText(c,'UP TO',w*.5,h*.2,h*.2,'#ffd23f','#0e3a24');const n=Math.round(50000*k*sh);SP.bigText(c,n.toLocaleString('en-US'),w*.5,h*.52,h*.42,'#ffffff','#0e3a24');SP.bigText(c,'MEALS PER DAY',w*.5,h*.84,h*.16,'#ffd23f','#0e3a24');});}
const ladles=COOKS.map(()=>SP.ladle(1.5));ladles.forEach(l=>{ABU.add(l);});
const plates=queue.map((_,i)=>SP.plate(['#d9822b','#e8432f','#8bc34a'][i%3]));plates.forEach(p=>ABU.add(p));
// ================= effects =================
const fxC=fxSet(
 smoke({at:F(T(6)+.2),origin:[0,2.5,-2.6],loop:true,until:F(4.2),count:26,size:[.12,.3],rise:2.2,life:[26,44],spread:[.25,.1,.25],out:[.2,.7],wind:[.4,0,0],seed:9}),
 sparks({at:F(T(6)),origin:[0,2.3,-2.6],dir:[0,1,.2],count:40,spread:1.1,speed:[3,8],gravity:9,seed:4}),
 flash({at:F(T(6)),origin:[0,2.3,-2.6],size:.55,light:30,frames:6}),
);COURT.add(fxC.group);
const rowPotCols=['#e8432f','#18a07a','#f2b01e','#8a4bd8','#e86aa6','#1fa8d8'];
const rowPots=rowPotCols.map((c,i)=>{const p=SP.cookPot(.58,c,{lid:i%2===0});p.g.position.set(-5+i*2,1.65,-5.4+(i%2?.2:-.2));COURT.add(p.g);p.setCooked(1);return p;});
const steamCols=[['#ffffff','#f4f0ec'],['#e8fff2','#d8f4e4'],['#fff4d6','#fbe8b8'],['#f2e6ff','#e0ccf8'],['#ffe6f0','#fbd0e4'],['#e0f4ff','#c8e6fa']];
const fxRow=fxSet(...rowPots.map((p,i)=>smoke({at:F(T(102)-.4),origin:[p.g.position.x,2.5,p.g.position.z],loop:true,count:14,size:[.1,.22],rise:1.5+i*.12,life:[30,52],spread:[.15,.05,.15],out:[.1,.5],wind:[(i%2?.5:-.4),0,0],colors:steamCols[i],seed:20+i})));COURT.add(fxRow.group);
const fxW=fxSet(
 smoke({at:F(T(40)),origin:[WX+7,2.6,-5],loop:true,until:F(T(44)),count:8,size:[.1,.22],rise:2.0,life:[24,44],spread:[.45,.1,.35],out:[.2,.8],wind:[.3,0,0],seed:3}),
 smoke({at:F(T(33)-.5),origin:[WX+7,3.4,-5],loop:true,until:F(T(40)),count:6,size:[.1,.22],rise:1.8,life:[30,50],colors:['#fff5d8','#ffe9b0'],spread:[.8,.05,.5],out:[.1,.4],seed:6}),
 dust({at:F(T(49)+.05),origin:[WX+9.0,1.2,-8.2],count:22,size:[.2,.5],radius:2.2,seed:11,ink:false}),
 flash({at:F(T(49)+.02),origin:[WX+9.0,4.4,-8],size:1.2,light:20,frames:5}),
);WORK.add(fxW.group);
const fxA=fxSet(...ABUPOTS.map((p,i)=>smoke({at:0,origin:[p.g.position.x,2.4,.4],loop:true,count:14,size:[.18,.38],rise:2.4,life:[30,56],spread:[.5,.1,.5],out:[.3,1.0],wind:[.7,0,0],seed:30+i})));ABU.add(fxA.group);
// ================= acting =================
const G=(s:number)=>F(s);
const stand={...POSES.stand.pose};
HERO.say({f:0,snap:true,face:'alert',pose:{...REST,hp:-.38,lean:-.1}});
HERO.say({f:G(1.2),d:10,face:'idea',pose:{hp:-.5,lean:-.14}});
HERO.say({f:G(2.34),snap:true,face:'alert',pose:{...stand,hp:-.05,lean:0,twist:.1,hy:-.2}});
act(HERO,G(2.55),'recoilBack',6,{face:'shock'});
HERO.say({f:G(3.05),d:8,face:'idea',pose:{...stand,lh:[-.6,.8,.5],rh:[.6,.8,.5]}});
act(HERO,G(3.2),'jump',8,{face:'beam',after:'cheer'});
HERO.say({f:G(4.1),snap:true,face:'content',pose:{...stand}});
HERO.say({f:G(9.4),snap:true,face:'think',pose:{...POSES.thinkChin.pose,hp:.12}});
HERO.say({f:G(11.55),snap:true,face:'think',pose:{...POSES.thinkChin.pose,hy:.2}});
act(HERO,G(12.75),'recoilBack',6,{face:'shock'});
HERO.say({f:G(13.2),d:8,face:'beam',pose:{...POSES.cheer.pose}});
HERO.say({f:G(13.9),snap:true,face:'beam',pose:{...stand,lh:[-.5,.9,.4],rh:[.5,.9,.4]}});
act(HERO,G(15.3),'cheer',8,{face:'beam'});
HERO.say({f:G(16.6),d:10,face:'proud',pose:{...POSES.proud.pose}});
HERO.say({f:G(19.25),snap:true,face:'think',pose:{...POSES.shrug.pose}});
HERO.say({f:G(33.0),snap:true,face:'content',pose:{...stand}});
HERO.say({f:G(33.1),d:10,face:'smug',pose:{...POSES.point.pose,hy:-.2}});
HERO.say({f:G(34.3),d:12,face:'think',pose:{...POSES.thinkChin.pose}});
HERO.say({f:G(35.4),d:10,face:'beam',pose:{...POSES.cheer.pose}});
SAUS.say({f:0,snap:true,face:'think',pose:{...stand,lean:.1,hp:.1}});
SAUS.say({f:G(6.4),snap:true,face:'content',pose:{...stand,lean:.06,hp:.04}});
SAUS.say({f:G(8.95),d:8,face:'proud',pose:{...stand,lean:.12}});
SAUS.say({f:G(9.4),snap:true,face:'proud',pose:{...POSES.armsCrossed.pose}});
SAUS.say({f:G(13.6),snap:true,face:'alert',pose:{...stand,lean:.1,hp:.04}});
SAUS.say({f:G(14.4),d:8,face:'chew',pose:{...stand,lean:.1,hp:-.05}});
SAUS.say({f:G(15.1),d:10,face:'beam',pose:{...POSES.cheer.pose}});
SAUS.say({f:G(16.9),d:10,face:'proud',pose:{...POSES.proud.pose}});
COOKS.forEach((c,i)=>c.say({f:0,snap:true,face:'content',pose:{...stand,lean:.2,hp:.06,hipY:1.4}}));
queue.forEach((q,i)=>q.say({f:0,snap:true,face:['content','smile','neutral','proud'][i%4],pose:{...stand}}));
queue.forEach((q,i)=>q.say({f:G(T(94)),d:14,face:i%2?'beam':'grin',pose:{lh:[-.5,.55,.5],rh:[.4,.9,.35]}}));
// ================= cameras =================
const cam=(pos:P,look:P,fov=62,dof=1.8,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],lk:P[],fov:[number,number],o:{dof?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.drift)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(lk,k),fov[0]+(fov[1]-fov[0])*k,o.dof??1.8,0);}});
const S=(s:number)=>F(s);
const CUTS=[0,2.36,4.15,6.4,9.4,11.5,13.87,15.3,19.25,20.1,24.27,26.2,28.85,30.4,33.05,35.4];
const MOVES:Move[]=[
 shot(S(0),S(2.36),[[3.0,1.0,6.6],[2.2,1.4,5.8],[1.4,1.9,5.2]],[[-24,30,-58],[-6,12,-22],[.2,3.4,-2.2]],[72,64],{dof:1.6,e:ease.inOut}),
 shot(S(2.36),S(4.15),[[3.6,1.5,4.6],[1.4,2.2,5.2]],[[-.8,2.7,-2.4],[-1.3,3.0,-2.4]],[62,62],{dof:1.6}),
 shot(S(4.15),S(6.4),[[WX-12,1.3,1.4],[WX-3.5,1.7,-1.6]],[[WX-6.6,3.2,-6.8],[WX-3.8,3.6,-7.4]],[68,62],{dof:1.8}),
 shot(S(6.4),S(9.4),[[WX-1.0,3.4,.4],[WX-6.8,3.8,-.2]],[[WX-4.5,3.2,-6.8],[WX-4.5,3.5,-7.2]],[62,54],{dof:2.2}),
 shot(S(9.4),S(11.5),[[WX+8.6,1.4,4.2],[WX+6.8,2.4,3.0]],[[WX+6.0,3.6,-5.2],[WX+6.8,4.2,-5.4]],[68,62],{dof:1.6}),
 shot(S(11.5),S(13.87),[[WX+8.4,1.0,2.6],[WX+9.6,5.2,2.4]],[[WX+12.2,2.6,-4.3],[WX+12.2,8.4,-4.3]],[68,62],{dof:1.6,e:ease.inOut}),
 shot(S(13.87),S(15.3),[[WX+4.6,3.4,-.2],[WX+6.0,3.8,-.8]],[[WX+7,3.4,-6.0],[WX+7.2,3.5,-6.4]],[58,54],{dof:1.6}),
 shot(S(15.3),S(19.25),[[WX+11,2.0,4.5],[WX+4.5,2.6,5.0]],[[WX+7.2,3.6,-5.0],[WX+7.0,3.9,-5.4]],[64,66],{dof:1.8}),
 shot(S(19.25),S(20.1),[[WX+9.6,1.2,2.6],[WX+7.6,2.0,.4]],[[WX+7,3.2,-5.2],[WX+7,3.2,-5.2]],[66,58],{dof:1.4}),
 shot(S(20.1),S(24.27),[[CTX-1.5,7.0,16],[CTX+1.5,7.4,15],[CTX+2,7.5,14.2]],[[CTX-.3,4.4,0],[CTX+.3,4.2,0],[CTX+.5,4.0,0]],[64,62],{dof:2.2}),
 shot(S(24.27),S(26.2),[[ABX+22,8.0,-6],[ABX-6,8.6,-7]],[[ABX+6,1.0,-34],[ABX-6,1.2,-32]],[70,68],{dof:2.4}),
 shot(S(26.2),S(28.85),[[ABX-13,3.2,-8],[ABX-4,3.4,-7]],[[ABX-5,3.0,2.0],[ABX+1,3.2,2.2]],[66,62],{dof:1.8}),
 shot(S(28.85),S(30.4),[[ABX+13.5,2.2,4],[ABX+9.5,2.5,3]],[[ABX+5.8,2.8,-8],[ABX+5.6,3.2,-13]],[66,64],{dof:2}),
 shot(S(30.4),S(33.05),[[ABX+17,1.4,2.0],[ABX+19,3.4,8.0]],[[ABX+5.8,6.4,-5.2],[ABX+5.8,4.8,-6.0]],[66,62],{dof:2.2}),
 shot(S(33.05),S(35.4),[[5.0,1.7,3.6],[1.4,2.3,3.4]],[[-.6,2.6,-4.2],[-1.6,2.9,-4.4]],[64,60],{dof:1.8}),
 shot(S(35.4),S(37.0),[[-.5,2.8,8.0],[.5,4.0,11.0]],[[.2,3.0,-5.5],[.4,3.4,-5.5]],[60,58],{dof:3}),
];
const cutFrames=CUTS.map(S);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= place =================
const locOf=(f:number)=>f<S(4.15)?0:f<S(19.25+.85)?1:f<S(24.27)?2:f<S(33.05)?3:0;
const LOOKS=[L_COURT,L_WORK,L_CUT,L_ABU];
const Z3=V();
const place=(b:Bean,vis:boolean,x:number,z:number,ry:number,s=1)=>{b.root.visible=vis;if(vis){b.root.position.set(x,0,z);b.root.rotation.y=ry;b.root.scale.setScalar(s);}};
const wp=(b:Bean,p:P)=>{b.root.updateMatrixWorld(true);return b.root.localToWorld(V(...p));};
function worldFrame(f:number){
 const t=f/30,loc=locOf(f);COURT.visible=loc===0;WORK.visible=loc===1;CUTG.visible=loc===2;ABU.visible=loc===3;
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 if(loc===0){
  const s1=f<S(2.36);
  rayC.g.visible=true;drawKm(f);kmSign.g.visible=s1;sunTable.visible=!s1&&f<S(4.15);rowTable.visible=f>=S(33.05);
  rowPots.forEach(p=>{p.g.visible=f>=S(33.05);p.bubbles(f,1);});
  potC.g.visible=f<S(4.15);
  if(s1){place(HERO,true,-1.5,-1.6,.3);const lift=smooth(clamp((t-.3)/1.8))*.35;const c=wp(HERO,[0,1.45+lift,1.0]);potC.g.position.set(c.x,c.y-.62*.5,c.z);potC.g.rotation.y=.32;potC.g.updateMatrixWorld(true);
   HERO.grip[0]=potC.handle(-1);HERO.grip[1]=potC.handle(1);potC.soup.visible=false;potC.heat(0);potC.bubbles(f,0);
   rayC.update(f,V(c.x,c.y+.4,c.z),smooth(clamp(t/1.0)));}
  else if(f<S(4.15)){place(HERO,true,-2.7,-1.9,.8);potC.g.position.set(0,1.4,-2.6);potC.g.rotation.y=0;potC.g.updateMatrixWorld(true);potC.soup.visible=true;
   const k=clamp((t-T(6))/1.2);potC.setCooked(smooth(k));potC.heat(k>0?.5+.3*Math.sin(f*.5):0);potC.bubbles(f,k>.2?1:0);rayC.update(f,V(0,2.2,-2.6),1);}
  else {rayC.g.visible=false;}
  if(f>=S(33.05)){const k=clamp((t-T(102))/1.2);place(HERO,true,-1.6,-3.2,f<S(34.0)?-.1:.0);void k;
   const sp=wp(HERO,[.6,1.9,.9]);spoon.visible=false;void sp;}
  void Z3;
 } else if(loc===1){
  const bench=f<S(9.4);const BP=bench?V(WX-4.5,1.55,-6.4):V(WX+7,1.55,-5.0);
  sbox.g.position.copy(BP);sbox.g.rotation.y=0;
  rayW.g.visible=!bench&&t<T(44);if(rayW.g.visible)rayW.update(f,V(WX+7,2.9,-5),smooth(clamp((t-T(27))/.8)),24,1);
  yearBoard.g.visible=bench;
  {const k=smooth(clamp((t-T(12))/(T(14)+.35-T(12))));const yr=Math.round(1700+67*k);yearBoard.draw((c,w,h)=>{c.fillStyle='#1d5a43';c.fillRect(0,0,w,h);c.strokeStyle='#e8dcc0';c.lineWidth=h*.025;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,String(yr),w/2,h/2,h*.72,'#fffbea','#0e2a20');});}
  // pane path (box-local units): hover in hands, lower onto the box at "laga", later lift and lay aside
  const pane=sbox.pane;pane.rotation.set(0,0,0);let px=0,py=sbox.H,pz=0;
  if(bench){const hov=sbox.H+.55;const k=smooth(clamp((t-(T(22)))/(T(25)-T(22)-.1)));py=hov+(sbox.H-hov)*k;if(t<T(22))py=hov;}
  else{const lift=smooth(clamp((t-(T(40)-.1))/.5)),slide=smooth(clamp((t-(T(41)+.1))/.9));py=(sbox.H+.33*lift)*(1-slide)+.12*slide;px=3.1*slide;}
  pane.position.set(px,py,pz);
  sbox.pot.setCooked(bench?0:smooth(clamp((t-T(36))/(T(41)-T(36)))));sbox.pot.bubbles(f,!bench&&t>T(39)?1:0);sbox.pot.heat(0);
  sbox.pot.soup.visible=true;
  // thermometer
  const temp=25+63*smooth(clamp((t-T(33))/(T(38)+.25-T(33))));thermo.set(temp);thermo.g.visible=!bench;thermo.g.position.set(WX+12.4,0,-4.4);thermo.g.scale.setScalar(1);
  const Tc=SAUS;void Tc;
  stamp.g.visible=t>=T(49)&&f<S(19.25);if(stamp.g.visible){const k=clamp((t-T(49))/.14);stamp.g.position.set(WX+9.9,4.9-.2*(1-k),-8.3+1.2*(1-k));stamp.g.scale.setScalar((.7+.3*(1-(1-k)**2)+(k>=1?.06*Math.exp(-(t-T(49)-.14)*10):0))*.56);stamp.g.rotation.z=-.1;}
  qmark.g.visible=f>=S(19.25)&&f<S(19.25+.85);qmark.g.position.set(WX+7,6.2+.15*Math.sin(f*.3),-5.0);qmark.g.scale.setScalar(.8+.2*smooth(clamp((t-19.25)/.2)));
  sbox.g.updateMatrixWorld(true);
  const paneW=(x:number,z:number)=>pane.localToWorld(V(x,.02,z));
  if(bench){
   const sx=WX-4.5;place(SAUS,true,sx,-8.0,0,1.12);
   mallet.visible=t<T(19)+.4;
   if(t<6.3){// build: mallet taps the box top, left hand steadies it
    const tap=Math.abs(Math.sin(t*9));const top=sbox.g.localToWorld(V(sbox.W/2-.4,sbox.H+.1,-sbox.D/2+.5));
    SAUS.grip[1]=V(top.x+.2,top.y+.55-.55*tap,top.z+.05);mallet.position.copy(SAUS.grip[1]).add(V(0,.15,0));mallet.rotation.set(0,0,.3);
    SAUS.grip[0]=sbox.g.localToWorld(V(-sbox.W/2+.5,sbox.H+.05,-sbox.D/2+.3));
    pane.visible=false;
   } else {
    pane.visible=true;mallet.visible=false;pane.updateMatrixWorld(true);
    if(t<T(25)+.5){SAUS.grip[0]=paneW(-sbox.W/2+.12,-sbox.D/2+.12);SAUS.grip[1]=paneW(sbox.W/2-.12,-sbox.D/2+.12);}
    else if(t<T(26)+.3){SAUS.grip[1]=paneW(.4,-.3);}
   }
  } else {
   const sx=WX+7;
   place(SAUS,true,sx,-6.95,0,1.12);mallet.visible=false;spoon.visible=false;pane.visible=true;pane.updateMatrixWorld(true);
   if(t>=T(40)-.25&&t<T(41)+.15){SAUS.grip[0]=paneW(-sbox.W/2+.12,-sbox.D/2+.12);SAUS.grip[1]=paneW(sbox.W/2-.12,-sbox.D/2+.12);}
   else if(t>=T(41)+.15&&t<T(44)-.2){// spoon: pot -> mouth
    const dip=smooth(clamp((t-(T(41)+.15))/.35)),up=smooth(clamp((t-(T(41)+.65))/.45));
    SAUS.root.updateMatrixWorld(true);const pot=sbox.pot.g.localToWorld(V(0,sbox.pot.h*.8,0));const mouth=wp(SAUS,[0,2.95,.55]);
    const hp=V().lerpVectors(pot.clone().add(V(0,.5,.3)),mouth,up);hp.y+=.0;spoon.visible=true;spoon.position.copy(hp);spoon.lookAt(hp.clone().add(V(0,-.4*(1-up)-.2,-1)));
    SAUS.grip[1]=hp;void dip;}
   if(t>=T(44)-.2)spoon.visible=false;
   // hero: watches the box, then the thermometer, then cheers beside the table
   if(t<T(33)-.1)place(HERO,true,WX+3.8,-2.2,.55);else if(t<T(40)-.3)place(HERO,true,WX+15.2,-3.4,-1.15);else if(t<T(44))place(HERO,true,WX+2.8,-4.4,.8);else place(HERO,true,WX+5.0,-2.4,.55);
  }
  // box sitting on stable top is box local origin at table top; pot visible
 } else if(loc===2){
  cut.update(f);cut.g.visible=true;void cut;
  thermo.g.visible=true;thermo.g.position.set(CTX+10.5,0,2.0);thermo.g.scale.setScalar(.78);
  const temp=25+63*smooth(clamp((t-20.3)/3.8));thermo.set(temp);
  place(HERO,false,0,0,0);
 } else {
  const ts=t;
  for(let i=0;i<3;i++){const x=ABX+[-6,0,6][i];place(COOKS[i],true,x,2.5,Math.PI,1.3);const c=COOKS[i];c.root.updateMatrixWorld(true);
   const ph=ts*3.2+i*2.1,rad=.42;const potP=V(x,2.15,.4);const tip=V(x+Math.cos(ph)*rad,potP.y-.15+Math.sin(ph*2)*.05,.4+Math.sin(ph)*rad);
   const hand=c.root.localToWorld(V(.12,2.0,.85));const lad=ladles[i];lad.visible=true;lad.position.copy(hand);lad.lookAt(tip);const L=hand.distanceTo(tip);lad.scale.setScalar(1);
   c.grip[1]=hand;c.grip[0]=V(x+.55,1.4,1.55);void L;}
  const q0=Math.max(0,ts-T(89));const sp=.52;
  queue.forEach((q,i)=>{if(f<S(28.85)-1){q.root.visible=false;return;}const z0=-3.7-i*1.45,z=z0+sp*(ts-28.85)*(i<9?1:0),qx=ABX+5.8+((i*13)%5-2)*.18;
   place(q,true,qx,z,0);const walking=1;q.setWalk((ts-28.85)*sp+i*.37,walking);
   const pl=plates[i];pl.visible=true;const hand=wp(q,[.18,1.95,.95]);pl.position.copy(hand).add(V(0,-.02,0));q.grip[0]=hand.clone().add(V(-.3,0,0));q.grip[1]=hand.clone().add(V(.3,0,.0));});
  void q0;
  drawMeals(f);
  const p=1+.12*Math.sin(f*.4);focusFlare.scale.setScalar(6*p);beams.forEach((b,i)=>{(b.material as THREE.MeshBasicMaterial).opacity=.3+.08*Math.sin(f*.2+i);});
  dishes.forEach((d,i)=>{(d.mir as THREE.MeshStandardMaterial).emissiveIntensity=.16+.14*Math.max(0,Math.sin(f*.09+i*1.3));});
 }
 if(loc!==3){ladles.forEach(l=>l.visible=false);plates.forEach(p=>p.visible=false);}
}
// ================= frame =================
function renderWorld(f:number,draw=true){
 const loc=locOf(f);look(LOOKS[loc]);sky.apply();scene.background=null;
 const sh=(key.shadow.camera as THREE.OrthographicCamera);const big=loc===3?30:14;if(sh.right!==big){Object.assign(sh,{left:-big,right:big,top:big,bottom:-big});sh.updateProjectionMatrix();}
 key.target.position.set(LOOKS[loc].kp[3],0,LOOKS[loc].kp[4]);
 worldFrame(f);
 const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=f<S(2.36)?c.pos.distanceTo(V(-1.5,2.6,-1.6)):c.pos.distanceTo(c.look);lens.cInf=f<S(2.36)?4:c.dof;
 dome.mesh.position.copy(camera.position);dome.sun.position.copy(camera.position).addScaledVector(SD,215);
 fxC.update(f);fxW.update(f);fxRow.update(f);fxA.update(f);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++){const l=locOf(f);void l;Ty.heads[f]=[];}
// pre-pass for caption head boxes (poses are pure functions of f)
for(let f=0;f<END;f+=1)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
