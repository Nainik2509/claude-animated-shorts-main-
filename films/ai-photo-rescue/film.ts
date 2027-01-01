import * as THREE from 'three';
import {stage,V,ready,clamp,smooth} from '../../engine/kit';
import {Bean,REST,v5,type CastOptions} from '../../engine/character';
import {POSES,act,impact} from '../../engine/poses';
import {journey,ease,shake,applyCam,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryMaterial,libraryEnv,warmLibrary} from '../../templates/library/library';
import words0 from './audio/words.json';
// "Her family had one photo." Doodle Story Tales short: UP constable ages a Class 4 photo with AI and finds a woman missing for five years.
// Facts: moneycontrol.com 2026-11-23. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(38);
const VX=0,SX=100,DX=200,FX_=300;// location origins on the x axis
const ENDS=new Set([4,9,17,19,21,25,30,37,50,55,58,59,61,68,75,85,88,91,97]);
const words=(words0 as any[]).map((w,i)=>({text:w.text+(ENDS.has(i)?'.':''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;// start time of word i
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.035,.14,.31,.58,.83,.95,1],sat:[1.12,1.22,1.1],tintS:[.014,-.004],tintM:[.004,.004],tintH:[-.006,.01],vig:[.08,.55]},bloom:.5});
const mk=(h:string,s:string,l:string,k=.3)=>({h:[h,s] as [string,string],hi:1.05,k:l,ki:2.7,kp:[0,0,0],r:'#d8ecff',ri:.6,env:k,bg:'#7ac4ff',lit:'#fff1d6',shade:'#c4c6ea',rimc:'#e4f0ff',dir:[.45,.62,.64]});
const L_DAY={...mk('#fff2dc','#c9a878','#ffd9a0',.6),kp:[-9,17,14,0,-3],dir:[.5,.6,.62]};
const L_IN={...mk('#fff0d8','#a88a70','#ffe2b8',.28),hi:1.15,ki:2.3,kp:[SX-8,18,6,SX,-5],bg:'#2a2236',shade:'#b8a8dc'};
const L_SUN={...mk('#ffe9cf','#d6a070','#ffc27a',.55),kp:[DX-10,12,10,DX+4,-2],dir:[.6,.45,.66],shade:'#c9a8d8'};
const L_FIN={...mk('#fff0d8','#d6a878','#ffd49a',.55),kp:[FX_-9,15,12,FX_,-3],dir:[.5,.55,.66]};
// ---- assets
const MODELS=['citysub.building-type-a','citysub.building-type-c','citysub.building-type-d','citysub.building-type-e','citysub.tree-large','citysub.tree-small','citysub.fence','car.police','nature.cactus_tall','nature.cactus_short','nature.rock_largeF','nature.rock_smallI','furn.bookcaseClosed','furn.coatRack','furn.pottedPlant','furn.rugRectangle','furn.chairDesk','furn.lampRoundFloor','road.electricity-pole','nature.crops_wheatStageB','nature.fence_simple'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','qwantani_late_afternoon_puresky','Ground054','Gravel022','Planks037B','Concrete034']);
const skyDay=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:true,envIntensity:.6,rotation:1.4});
const skyDes=await libraryEnv(scene,renderer,'qwantani_late_afternoon_puresky',{background:true,envIntensity:.55,rotation:2.4});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const mat=(c:string,r=.9)=>new THREE.MeshStandardMaterial({color:c,roughness:r});
const box=(g:THREE.Object3D,w:number,h:number,d:number,m:THREE.Material,x:number,y:number,z:number)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;g.add(b);return b;};
const grnd=(g:THREE.Object3D,m:THREE.Material,w:number,d:number,x:number,z:number)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,d),m);p.rotation.x=-Math.PI/2;p.position.set(x,0,z);p.receiveShadow=true;p.userData.noInk=true;g.add(p);return p;};
// ---- painted portraits (in-world photos)
function portrait(kind:'kid'|'adult'|'mum'|'dad',w=512,h=640){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d')!;
 const bg={kid:'#e9d3a6',adult:'#f6e2c0',mum:'#d9c8e8',dad:'#c8dbe8'}[kind];x.fillStyle=bg;x.fillRect(0,0,w,h);
 const cx=w/2,body={kid:'#f4f1ea',adult:'#1d9a78',mum:'#c2185b',dad:'#4b6a8a'}[kind];
 x.lineWidth=7;x.strokeStyle='#17101f';x.lineJoin='round';
 // shoulders
 x.fillStyle=body;x.beginPath();x.moveTo(cx-190,h);x.quadraticCurveTo(cx-170,h*.66,cx,h*.64);x.quadraticCurveTo(cx+170,h*.66,cx+190,h);x.closePath();x.fill();x.stroke();
 if(kind==='kid'){x.fillStyle='#1c2f6b';x.beginPath();x.moveTo(cx-60,h*.66);x.lineTo(cx+60,h*.66);x.lineTo(cx+90,h);x.lineTo(cx-90,h);x.closePath();x.fill();x.stroke();x.fillStyle='#d8282e';x.fillRect(cx-14,h*.68,28,70);}
 if(kind==='adult'){x.strokeStyle='#ffd54a';x.lineWidth=14;x.beginPath();x.moveTo(cx-170,h*.8);x.quadraticCurveTo(cx,h*.62,cx+170,h*.8);x.stroke();x.strokeStyle='#17101f';x.lineWidth=7;}
 // hair back
 const hairC={kid:'#1b1218',adult:'#1b1218',mum:'#3a2a24',dad:'#2a2a2a'}[kind];x.fillStyle=hairC;x.beginPath();x.ellipse(cx,h*.38,kind==='kid'?132:142,kind==='kid'?150:166,0,0,Math.PI*2);x.fill();x.stroke();
 // head
 const r=kind==='kid'?112:122;x.fillStyle='#ffeee0';x.beginPath();x.ellipse(cx,h*.42,r,r*1.08,0,0,Math.PI*2);x.fill();x.stroke();
 // fringe
 x.fillStyle=hairC;x.beginPath();x.ellipse(cx,h*.42-r*.7,r*.95,r*.42,0,Math.PI,Math.PI*2);x.fill();
 // eyes
 x.fillStyle='#fff';[-1,1].forEach(s=>{x.beginPath();x.ellipse(cx+s*r*.42,h*.43,r*.2,r*.17,0,0,Math.PI*2);x.fill();x.stroke();x.fillStyle='#17101f';x.beginPath();x.arc(cx+s*r*.42,h*.435,r*.07,0,Math.PI*2);x.fill();x.fillStyle='#fff';});
 x.strokeStyle='#17101f';x.lineWidth=6;x.beginPath();x.arc(cx,h*.5,r*.26,.15*Math.PI,.85*Math.PI);x.stroke();
 if(kind==='adult'){x.fillStyle='#d8282e';x.beginPath();x.arc(cx,h*.42-r*.62,7,0,Math.PI*2);x.fill();}
 return c;}
const tex=(c:HTMLCanvasElement)=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;};
const basic=(t:THREE.Texture,g=1)=>{const m=new THREE.MeshBasicMaterial({map:t,toneMapped:false});m.color.setScalar(g);return m;};
function photoCard(kind:'kid'|'adult'|'mum'|'dad',w=1.7,old=false){const g=new THREE.Group();const h=w*1.25;
 const fr=new THREE.Mesh(new THREE.PlaneGeometry(w*1.12,h*1.1),new THREE.MeshBasicMaterial({color:old?'#f2e6c8':'#ffffff',toneMapped:false}));fr.position.z=-.01;fr.userData.noInk=false;g.add(fr);
 const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),basic(tex(portrait(kind)),old?.92:1));p.userData.noInk=true;g.add(p);return g;}
// ---- beans
const stripes=undefined;void stripes;
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const COPSUIT='#c9b27c';
const COP=bean({name:'cop',suit:COPSUIT,paint:brandShirt(undefined,COPSUIT,{scale:1.15}),headwear:'cap',hwColor:'#8a7242',hwBrim:'#2a2a2a',seed:3});
const MUM=bean({name:'mum',suit:'#c2185b',dress:true,hair:'bun-small',hairColor:'#3a2a24',seed:5});
const DAD=bean({name:'dad',suit:'#4b6a8a',hair:'crop',hairColor:'#2a2a2a',seed:7});
const GIRL=bean({name:'girl',suit:'#1d9a78',dress:true,hair:'ponytail-slim',hairColor:'#1b1218',seed:9});
const INFO=bean({name:'informer',suit:'#6b4b8a',headwear:'beanie',hwColor:'#d89a2a',seed:11});
const FOUND=bean({name:'found',suit:'#1d9a78',dress:true,hair:'ponytail-slim',hairColor:'#1b1218',seed:13});
const BEANS=[COP,MUM,DAD,GIRL,INFO,FOUND];
const CAN=window.innerWidth;void CAN;
// ================= LOCATION 1: village at dusk =================
const VIL=new THREE.Group();scene.add(VIL);
grnd(VIL,libraryMaterial('Ground054',14,14,{look:'stylised',hue:'#c9a064',hueMix:.45,sat:1.1,bright:1.18}),160,90,VX,-10);
{const p=new THREE.Mesh(new THREE.PlaneGeometry(90,3.2),mat('#d9b98a',.95));p.rotation.x=-Math.PI/2;p.position.set(VX+22,.03,-1.6);p.receiveShadow=true;VIL.add(p);}
const HOUSE=M('citysub.building-type-a',{height:9.5,at:[VX,0,-9.5],parent:VIL,hue:'#e8b27a',hueMix:.3});
M('citysub.building-type-c',{height:9,at:[VX-14,0,-12],parent:VIL,ry:.15,hue:'#8fc1b0',hueMix:.35});
M('citysub.building-type-d',{height:9.5,at:[VX+14,0,-12],parent:VIL,ry:-.2,hue:'#e8a0a0',hueMix:.3});
M('citysub.building-type-e',{height:9,at:[VX+30,0,-13],parent:VIL,hue:'#f0d28a',hueMix:.3});
for(const [x,z,s] of [[-6,-5,8],[8,-6,7.5],[-20,-6,9],[24,-6,8],[40,-8,8.5],[-3,-16,10],[18,-18,9]] as number[][])M('citysub.tree-large',{height:s,at:[VX+x,0,z],parent:VIL});
for(let i=0;i<9;i++)M('nature.fence_simple',{height:1.6,at:[VX+8+i*3.4,0,-4.2],parent:VIL,ry:0});
M('road.electricity-pole',{height:12,at:[VX+14,0,-12],parent:VIL});M('road.electricity-pole',{height:12,at:[VX+34,0,-12],parent:VIL});
for(let i=0;i<8;i++)M('nature.crops_wheatStageB',{height:2.2,at:[VX-22+i*2.2,0,-4+(i%2)*1.2],parent:VIL});
const PH_A=photoCard('kid',2.1,true);PH_A.position.set(VX+.05,3.55,-.9);VIL.add(PH_A);
const brandPoster=brandSign({w:2.6,h:1.7,style:'poster',bg:'#ffd23f',glow:1.05});brandPoster.position.set(VX+30,4.2,-6.85);VIL.add(brandPoster);// village shop wall (also readable from the B truck)
// ================= LOCATION 2: police station =================
const STA=new THREE.Group();scene.add(STA);
const WALL=mat('#e9d6b6',.95),WALL2=mat('#cdb48c',.95);
grnd(STA,libraryMaterial('Planks037B',9,6,{look:'stylised',hue:'#b07a48',hueMix:.35,bright:1.25}),30,22,SX,-4);
box(STA,30,10,.4,WALL,SX,5,-12.2);box(STA,.4,10,22,WALL2,SX-15,5,-4);box(STA,.4,10,22,WALL2,SX+15,5,-4);box(STA,30,.5,22,mat('#f2e8d4'),SX,10.2,-4);
box(STA,30,1.1,.5,mat('#6a4a36'),SX,.55,-12);// skirting
const DESKM=libraryMaterial('Planks037B',4,2,{look:'stylised',hue:'#8a5a34',hueMix:.5,bright:1.15});
box(STA,6.6,.4,2.8,DESKM,SX,1.95,-6);box(STA,.4,1.9,2.4,DESKM,SX-3,.95,-6);box(STA,.4,1.9,2.4,DESKM,SX+3,.95,-6);box(STA,6,1.7,.3,DESKM,SX,1.05,-7.1);
// monitor: bezel + live canvas screen (drawn every frame)
const screenCv=document.createElement('canvas');screenCv.width=1024;screenCv.height=640;const sc=screenCv.getContext('2d')!;
const screenTex=new THREE.CanvasTexture(screenCv);screenTex.colorSpace=THREE.SRGBColorSpace;screenTex.anisotropy=8;
const SCW=4.2,SCH=SCW*.625;
box(STA,SCW+.35,SCH+.35,.28,mat('#1a1a24',.5),SX,2.2+SCH/2+.55,-6.3);box(STA,.7,.55,.5,mat('#1a1a24',.5),SX,2.45,-6.3);box(STA,2,.12,1,mat('#1a1a24',.5),SX,2.2,-6.1);
const screen=new THREE.Mesh(new THREE.PlaneGeometry(SCW,SCH),basic(screenTex,1.15));screen.position.set(SX,2.75+SCH/2,-6.15);screen.userData.noInk=true;STA.add(screen);
const SY=2.75+SCH/2;
// wall details
const boardCv=document.createElement('canvas');boardCv.width=1100;boardCv.height=720;const bc=boardCv.getContext('2d')!;const boardTex=new THREE.CanvasTexture(boardCv);boardTex.colorSpace=THREE.SRGBColorSpace;boardTex.anisotropy=8;
const BW=7.2,BHt=BW*720/1100;const board=new THREE.Mesh(new THREE.PlaneGeometry(BW,BHt),basic(boardTex,1.05));board.position.set(SX-8.2,5.2,-11.9);board.userData.noInk=true;STA.add(board);
box(STA,BW+.4,BHt+.4,.15,mat('#5a3a24'),SX-8.2,5.2,-11.98);
const stationSign=brandSign({w:5.2,h:3.2,style:'poster',bg:'#ffd23f',glow:1.05});stationSign.position.set(SX+.2,7.4,-11.9);STA.add(stationSign);
M('furn.bookcaseClosed',{height:7,at:[SX+11.5,0,-11],parent:STA,hue:'#7a5a40',hueMix:.3});
M('furn.pottedPlant',{height:4,at:[SX+7.5,0,-10.8],parent:STA});
M('furn.rugRectangle',{width:9,at:[SX,.03,-2.6],parent:STA,hue:'#b04a3a',hueMix:.4});
// lightbulb (idea)
const bulb=new THREE.Group();{const gl=new THREE.Mesh(new THREE.SphereGeometry(.36,24,18),new THREE.MeshBasicMaterial({color:'#fff3a0',toneMapped:false}));gl.userData.noInk=true;bulb.add(gl);const bs=new THREE.Mesh(new THREE.CylinderGeometry(.16,.2,.22,14),mat('#9a9aa8',.4));bs.position.y=-.4;bulb.add(bs);(gl.material as THREE.MeshBasicMaterial).color.setScalar(3);}
bulb.visible=false;STA.add(bulb);
// photos flying into the screen
const FLY_KID=photoCard('kid',1.25,true),FLY_MUM=photoCard('mum',.9),FLY_DAD=photoCard('dad',.9),FLY_SIS=photoCard('mum',.9);
[FLY_KID,FLY_MUM,FLY_DAD,FLY_SIS].forEach(p=>{p.visible=false;STA.add(p);});
const ADULT_OUT=photoCard('adult',2.2);ADULT_OUT.visible=false;STA.add(ADULT_OUT);
// ================= LOCATION 3: Rajasthan =================
const DES=new THREE.Group();scene.add(DES);
grnd(DES,libraryMaterial('Gravel022',16,16,{look:'stylised',hue:'#e2b36a',hueMix:.7,sat:1.15,bright:1.35}),200,90,DX,-12);
{const r=new THREE.Mesh(new THREE.PlaneGeometry(200,5),mat('#5b5256',.95));r.rotation.x=-Math.PI/2;r.position.set(DX,.03,2);r.receiveShadow=true;DES.add(r);
 for(let i=0;i<22;i++){const d=new THREE.Mesh(new THREE.PlaneGeometry(1.6,.18),mat('#f2e6c8'));d.rotation.x=-Math.PI/2;d.position.set(DX-40+i*4.2,.05,2);DES.add(d);}}
const DHOUSE=M('citysub.building-type-c',{height:8.5,at:[DX+12,0,-6.5],parent:DES,hue:'#e9a97a',hueMix:.45});
for(const [x,z,h,t] of [[-6,-6,7,'tall'],[2,-9,5,'short'],[24,-7,6.5,'tall'],[-18,-10,6,'short'],[32,-12,7.5,'tall'],[8,-14,5,'short'],[-28,-5,6,'tall'],[40,-5,5,'short']] as any[])M('nature.cactus_'+t,{height:h,at:[DX+x,0,z],parent:DES,ry:x});
for(const [x,z,h] of [[-12,-12,4.5],[18,-16,5.5],[-34,-14,6]] as number[][])M('nature.rock_largeF',{height:h,at:[DX+x,0,z],parent:DES,ry:x*.3});
const CAR=M('car.police',{height:3.4,parent:DES,hue:'#f2f2f2',hueMix:0});CAR.visible=false;
const rajCv=document.createElement('canvas');rajCv.width=900;rajCv.height=330;{const x=rajCv.getContext('2d')!;x.fillStyle='#1f6fb2';x.fillRect(0,0,900,330);x.strokeStyle='#fff';x.lineWidth=14;x.strokeRect(14,14,872,302);x.fillStyle='#fff';x.font='900 150px Montserrat';x.textAlign='center';x.textBaseline='middle';x.fillText('RAJASTHAN',450,165);}
const rajSign=new THREE.Mesh(new THREE.PlaneGeometry(5.4,1.98),basic(tex(rajCv),1));rajSign.position.set(DX-2.5,4.4,-1.5);rajSign.userData.noInk=true;DES.add(rajSign);
box(DES,.3,4.6,.3,mat('#554'),DX-2.5,2.3,-1.7);
const doorLight=new THREE.PointLight('#ffd9a0',0,18);doorLight.position.set(DX+11,3,-3);DES.add(doorLight);
// ================= LOCATION 4: finale =================
const FIN=new THREE.Group();scene.add(FIN);
grnd(FIN,libraryMaterial('Gravel022',10,10,{look:'stylised',hue:'#d9b27a',hueMix:.55,bright:1.3}),160,80,FX_,-10);
box(FIN,40,12,.4,mat('#f0c98a',.95),FX_,6,-13);
const FPH_K=photoCard('kid',3.6,true);FPH_K.position.set(FX_-5.2,4.1,-9.8);FPH_K.rotation.y=.18;FIN.add(FPH_K);
const FPH_A=photoCard('adult',3.6);FPH_A.position.set(FX_+5.2,4.1,-9.8);FPH_A.rotation.y=-.18;FIN.add(FPH_A);
for(const s of [-1,1]){box(FIN,.25,2.2,.25,mat('#5a3a24'),FX_+s*5.2,1.1,-9.9);}
const finBanner=brandSign({w:8.5,h:2.4,style:'banner',bg:'#ffd23f',glow:.85});finBanner.position.set(FX_,8.4,-12.7);FIN.add(finBanner);
for(const [x,z,h] of [[-14,-8,9],[15,-9,8.5],[-22,-14,9],[24,-13,9]] as number[][])M('citysub.tree-large',{height:h,at:[FX_+x,0,z],parent:FIN});

// ================= effects =================
const HIT_IDEA=F(T(37)),HIT_YES=F(T(59));
const FXs=fxSet(
 flash({at:HIT_IDEA,origin:[SX-4.6,7.3,-5.4],size:.9,light:26,frames:5}),
 dust({at:F(T(21)),origin:[VX+23,.05,-2.6],count:14,size:[.12,.3],radius:1,seed:7,ink:false}),
 flash({at:HIT_YES,origin:[SX+5.5,5.4,-4.6],size:.7,light:20,frames:4}),
);scene.add(FXs.group);
// ================= acting =================
const G=(f:number,s:number)=>f+Math.round(s*30);
// mum: holds the photo, then watches the screen, then reunion
MUM.say({f:0,snap:true,face:'grief',pose:{...REST,lh:[-.3,1.0,.6],rh:[.3,1.0,.6]}});
MUM.say({f:F(2.4),d:16,face:'cry',pose:{hp:.12,lh:[-.3,1.0,.6],rh:[.3,1.0,.6]}});
MUM.say({f:F(8.4),d:6,face:'grief',pose:{lh:[-.3,-.3,.05],rh:[.3,-.3,.05]}});
MUM.say({f:F(18.8),snap:true,face:'worry',pose:{...POSES.stand.pose,lh:[-.35,.9,.5],rh:[.35,.9,.5]}});
MUM.say({f:F(21.6),d:14,face:'alert',pose:{lean:.18,hp:.1,lh:[-.3,.8,.5],rh:[.3,.8,.5]}});
act(MUM,HIT_YES,'cheer',10,{face:'beam'});
MUM.say({f:F(25),d:14,face:'beam',pose:{...POSES.stand.pose,lh:[-.3,-.3,.05],rh:[.3,-.3,.05]}});
MUM.say({f:F(35.6),snap:true,face:'beam',pose:{...POSES.stand.pose,lh:[-.5,.95,.25],rh:[.5,.95,.25]}});
MUM.say({f:F(36.4),d:12,face:'cry',pose:{lh:[-.6,.9,.4],rh:[.6,.9,.4],lean:.14}});
DAD.say({f:0,snap:true,face:'worry',pose:{...POSES.stand.pose}});
DAD.say({f:F(21.6),d:14,face:'alert',pose:{lean:.16,hp:.08}});
act(DAD,HIT_YES+4,'cheer',10,{face:'beam'});
// girl (walks away at 5-8 s)
GIRL.say({f:0,snap:true,face:'content',pose:{...POSES.stand.pose}});
// constable
COP.say({f:0,snap:true,face:'neutral',pose:{...POSES.stand.pose,twist:.2}});
COP.say({f:F(9.2),d:10,face:'worry',pose:{lean:.1,hp:.12,lh:[-.3,-.28,.06],rh:[.3,-.28,.06]}});
act(COP,F(10.2),'shrug',10,{face:'sheepish'});
COP.say({f:F(11.9),d:8,face:'think',pose:{...POSES.thinkChin.pose}});
act(COP,HIT_IDEA,{pose:{hipY:1.46,lean:-.14,hp:-.2,lh:[-.3,-.28,.06],rh:[.55,1.5,.2]},face:'idea'},6);
COP.say({f:F(15.2),d:10,face:'content',pose:{...POSES.stand.pose,twist:-.3,hy:.3,lh:[-.3,-.28,.06],rh:[.8,.75,.5]}});
COP.say({f:F(19.6),d:10,face:'alert',pose:{...POSES.stand.pose,twist:-.25,hy:.25,lh:[-.3,-.28,.06],rh:[.8,.9,.5]}});
COP.say({f:F(24.5),d:10,face:'proud',pose:{...POSES.point.pose,hy:-.3}});
COP.say({f:F(28.8),d:10,face:'content',pose:{...POSES.stand.pose}});
COP.say({f:F(32.7),d:10,face:'proud',pose:{...POSES.proud.pose}});
COP.say({f:F(34),d:8,face:'beam',pose:{...POSES.cheer.pose}});
INFO.say({f:0,snap:true,face:'smug',pose:{...POSES.stand.pose,lh:[-.3,.5,.45],rh:[.3,-.3,.05]}});
INFO.say({f:F(27),d:10,face:'content',pose:{...POSES.stand.pose,hy:-.25,rh:[.5,.7,.5]}});
FOUND.say({f:0,snap:true,face:'shock',pose:{...POSES.stand.pose,lh:[-.3,.8,.5],rh:[.3,.8,.5]}});
FOUND.say({f:F(31.6),d:16,face:'cry',pose:{...POSES.stand.pose,lh:[-.5,.9,.4],rh:[.5,.9,.4],hy:-.2}});
FOUND.say({f:F(36.2),d:12,face:'beam',pose:{...POSES.stand.pose,lh:[-.55,.95,.35],rh:[.55,.95,.35]}});
BEANS.forEach(b=>{b.noBlinkUntil=END;});
// ================= cameras (per shot; positions are absolute) =================
const cam=(pos:P,look:P,fov=62,dof=1.8,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],look:P[],fov:[number,number],o:{dof?:number,roll?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.drift)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(look,k),fov[0]+(fov[1]-fov[0])*k,o.dof??1.8,o.roll??0);}});
// girl's walk path (village, 5.4 s - 8.0 s)
const GW0=F(T(11)),GW1=F(T(20))-6;const gPos=(f:number):P=>{const k=clamp((f-GW0)/(GW1-GW0));return [VX+2.2+k*k*(3-2*k)*25,0,-3.6+k*1.2];};
const S=(s:number)=>F(s);
const MOVES:Move[]=[
 // A: hook, push to the old photo then up to the mother's face
 shot(0,S(3.6),[[VX+2.6,2.6,5.4],[VX+.6,3.7,1.4],[VX-.2,4.4,2.5]],[[VX,3.5,-.9],[VX,3.55,-.9],[VX,3.9,-.8]],[64,60],{dof:1.2}),
 // B: village aerial drop, then travel with the girl; ends on the empty path
 {a:S(3.6),b:S(9),blend:0,at(f){const gp=gPos(f);const kA=smooth(clamp((f-S(3.6))/(S(5.0)-S(3.6))));
   const aerial=cam([VX-12,12,16],[VX+2,3,-5],60,2.4);const follow=cam([gp[0]-5.5,2.4,gp[2]+5.2],[gp[0]+3,2.2,gp[2]-.4],64,1.8);
   if(f>=S(7.9)){const k=smooth(clamp((f-S(7.9))/(S(9)-S(7.9))));return cam(lerp3([GW1?gPos(S(7.9))[0]-5.5:0,2.4,2],[VX+26,5,7],k),lerp3([gPos(S(7.9))[0]+3,2.2,-3],[VX+30,2.5,-3],k),64,3);}
   return cam(lerp3(aerial.pos.toArray() as P,follow.pos.toArray() as P,kA),lerp3(aerial.look.toArray() as P,follow.look.toArray() as P,kA),aerial.fov+(follow.fov-aerial.fov)*kA,2);}},
 // C: station: wide to the empty board, push in
 shot(S(9),S(12.4),[[SX+7,4.2,3.6],[SX-.5,4.1,-1.6],[SX-6,4.6,-5.4]],[[SX-1,3,-7],[SX-6,4.4,-11],[SX-8.2,5.2,-11.9]],[62,56]),
 // D: low push to the constable; the idea
 shot(S(12.4),S(15.2),[[SX-1,2.1,.4],[SX-3.4,3.2,-1.6]],[[SX-4.4,3.8,-5.4],[SX-4.7,4.2,-5.4]],[64,58],{dof:1.4}),
 // E: toward the monitor: photos fly in
 shot(S(15.2),S(19.8),[[SX-1.4,3.6,3.8],[SX-.2,4.4,2.4],[SX,4.6,1.6]],[[SX-1,4.2,-6.2],[SX,4.7,-6.2],[SX,4.8,-6.2]],[62,54],{dof:2.4}),
 // F: AI ages her face; family leans in
 shot(S(19.8),S(24.4),[[SX,4.7,1.8],[SX+2.6,4.4,2.6],[SX+3.4,3.8,3.4]],[[SX,4.8,-6.2],[SX+.4,4.8,-6.2],[SX+3.4,4.4,-5.2]],[54,58],{dof:2.6}),
 // G: case board: one clue, informers, field work
 shot(S(24.4),S(29.2),[[SX-4,4.4,3],[SX-7.5,4.6,1.8],[SX-9.5,4.8,1.2]],[[SX-8.6,5.2,-11.9],[SX-7.6,5.2,-11.9],[SX-7.2,5.2,-11.9]],[62,56],{dof:3}),
 // H: Rajasthan, car arrives, she is found
 shot(S(29.2),S(31),[[DX-24,2.8,11],[DX-7,3.6,13]],[[DX-12,2.8,2],[DX-2.5,3.4,0]],[66,70]),
 shot(S(31),S(32.4),[[DX+2,3.4,10],[DX+7.8,3.4,5.6]],[[DX+4,3,0],[DX+8.4,3.4,-.6]],[62,48],{dof:1.6}),
 // I: finale pull-back
 shot(S(32.4),S(33.8),[[FX_-2.5,3.6,-2.5],[FX_-4,4,-3.2]],[[FX_-5.2,4.1,-9.8],[FX_-5.2,4.1,-9.8]],[56,52],{dof:2}),
 shot(S(33.8),S(35.2),[[FX_-1,2.6,1.8],[FX_-.6,3.4,.2]],[[FX_-.2,3.0,-3.2],[FX_-.2,3.6,-3.2]],[60,52],{dof:1.6}),
 shot(S(35.2),S(38),[[FX_+1,3.4,3.4],[FX_,4.2,6.4]],[[FX_+.8,3.2,-3.8],[FX_,3.8,-5]],[62,62],{dof:3}),
];
const cutFrames=[0,S(3.6),S(9),S(12.4),S(15.2),S(19.8),S(24.4),S(29.2),S(31),S(32.4),S(33.8),S(35.2)];
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots,'Montserrat');
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= screen / board painters =================
const rr=(c:CanvasRenderingContext2D,x:number,y:number,w:number,h:number,r:number)=>{c.beginPath();(c as any).roundRect(x,y,w,h,r);};
const adultC=portrait('adult',200,250),kidC=portrait('kid',200,250);
function drawScreen(f:number){
 const c=sc,w=1024,h=640;c.clearRect(0,0,w,h);c.fillStyle='#141824';c.fillRect(0,0,w,h);
 const t0=T(38),tPhoto=T(42),tFam=T(45),tGpt=T(48),tGem=T(50),tAge=T(53);const t=f/30;
 c.textBaseline='middle';c.textAlign='left';
 // title bar
 c.fillStyle='#1d2536';c.fillRect(0,0,w,64);c.fillStyle='#8fa6d8';c.font='700 30px Montserrat';c.fillText('AI PHOTO LAB',28,34);
 // two assistants (generic icons, names only)
 const panel=(x:number,name:string,col:string,show:number)=>{const k=smooth(clamp(show));if(k<=0)return;c.save();c.globalAlpha=k;c.translate(0,(1-k)*30);rr(c,x,84,470,110,28);c.fillStyle='#1f2940';c.fill();c.lineWidth=6;c.strokeStyle=col;c.stroke();
  c.fillStyle=col;rr(c,x+22,104,70,70,18);c.fill();c.fillStyle='#fff';c.font='900 34px Montserrat';c.textAlign='center';c.fillText('AI',x+57,140);c.textAlign='left';c.font='800 46px Montserrat';c.fillText(name,x+110,140);c.restore();};
 panel(30,'ChatGPT','#19c37d',(t-tGpt+.05)/.3);panel(524,'Gemini','#7c8cff',(t-tGem+.05)/.3);
 if(t<tPhoto+.2){c.setLineDash([14,10]);c.strokeStyle='#4a5f95';c.lineWidth=5;rr(c,w/2-130,214,260,300,20);c.stroke();c.setLineDash([]);c.fillStyle='#6f84bd';c.font='800 34px Montserrat';c.textAlign='center';c.fillText('DROP PHOTO',w/2,364);c.textAlign='left';}
 // school photo arrives
 const ph=smooth(clamp((t-(tPhoto+.2))/.3));
 if(ph>0&&t<tAge+.05){c.save();c.globalAlpha=ph;c.drawImage(kidC,w/2-110,214,220,275);c.font='800 34px Montserrat';c.fillStyle='#c8d4f0';c.textAlign='center';c.fillText('CLASS 4 PHOTO',w/2,512);c.restore();}
 if(t>tFam+.2&&t<tAge+.05){const k=smooth(clamp((t-tFam-.2)/.35));c.save();c.globalAlpha=k;for(let i=0;i<3;i++){const cv=portrait(i===1?'dad':'mum',92,115);c.drawImage(cv,w/2-205+i*150,528-12*(1-k),92,104);}c.restore();}
 // aging: kid -> adult with a scan line and progress bar
 if(t>=tAge){const k=clamp((t-tAge-.1)/1.4);c.fillStyle='#141824';c.fillRect(0,64,w,h-64);
  panel(30,'ChatGPT','#19c37d',1);panel(524,'Gemini','#7c8cff',1);
  rr(c,w/2-170,206,340,350,26);c.fillStyle='#1f2940';c.fill();c.lineWidth=5;c.strokeStyle='#8fa6d8';c.stroke();
  c.save();rr(c,w/2-160,216,320,330,18);c.clip();
  c.globalAlpha=1-smooth(k);c.drawImage(kidC,w/2-160,216,320,330);c.globalAlpha=smooth(k);c.drawImage(adultC,w/2-160,216,320,330);c.globalAlpha=1;
  const sy=216+330*((k*1.2)%1);if(k<1){c.fillStyle='rgba(120,220,255,.55)';c.fillRect(w/2-160,sy-4,320,8);}c.restore();
  c.fillStyle='#2a3550';rr(c,w/2-170,566,340,16,8);c.fill();c.fillStyle=k<1?'#7ad4ff':'#37d67a';rr(c,w/2-170,566,340*smooth(k),16,8);c.fill();
  c.font='800 30px Montserrat';c.textAlign='right';c.fillStyle='#fff';c.fillText(k<1?'AGING...':'DONE',w-28,34);
  c.font='900 40px Montserrat';c.textAlign='center';c.fillStyle='#37d67a';const yk=smooth(clamp((t-T(59)+.05)/.25));if(yk>0){c.globalAlpha=yk;c.fillText('FAMILY SAYS: YES!',w/2,614);c.globalAlpha=1;}}
 void t0;screenTex.needsUpdate=true;}
function drawBoard(f:number){const c=bc,w=1100,h=720,t=f/30;c.fillStyle='#8a5a34';c.fillRect(0,0,w,h);c.fillStyle='#c9a06a';c.fillRect(24,24,w-48,h-48);
 c.fillStyle='#3b2a1c';c.font='900 56px Montserrat';c.textAlign='center';c.textBaseline='middle';c.fillText('CASE FILE',w/2,86);
 const pin=(x:number,y:number)=>{c.fillStyle='#d8282e';c.beginPath();c.arc(x,y,13,0,Math.PI*2);c.fill();};
 // before the idea: an empty slot with a question mark
 if(t<T(52)+5){c.fillStyle='#e6dcc4';rr(c,60,140,340,520,16);c.fill();c.strokeStyle='#17101f';c.lineWidth=6;c.stroke();pin(230,160);
  c.fillStyle='#b8ad94';c.beginPath();c.arc(230,330,95,0,Math.PI*2);c.fill();c.beginPath();c.ellipse(230,560,150,120,0,Math.PI,Math.PI*2);c.fill();
  c.fillStyle='#5a4a3a';c.font='900 150px Montserrat';c.fillText('?',230,340);c.font='800 40px Montserrat';c.fillText('NO PHOTO',230,625);}
 const card=(x:number,y:number,lab:string,col:string,t0:number,rot:number,icon?:string)=>{const k=smooth(clamp((t-t0)/.3));if(k<=0)return;c.save();c.translate(x,y);c.rotate(rot);c.scale(.6+.4*k,.6+.4*k);c.globalAlpha=k;
  c.fillStyle='#fff';rr(c,-170,-110,340,220,16);c.fill();c.strokeStyle='#17101f';c.lineWidth=6;c.stroke();c.fillStyle=col;rr(c,-170,-110,340,70,16);c.fill();
  c.fillStyle='#fff';c.font='900 40px Montserrat';c.fillText(lab,0,-74);
  if(icon==='photo'){c.drawImage(kidC,-130,-30,80,100);c.fillStyle='#17101f';c.font='900 56px Montserrat';c.fillText('→',-10,22);c.drawImage(adultC,50,-30,80,100);}
  else{c.fillStyle='#17101f';c.font='800 34px Montserrat';c.fillText(icon||'',0,30);}
  pin(0,-110);c.restore();};
 card(520,360,'1. AI PHOTO','#1d9a78',T(62),-.04,'photo');
 card(850,210,'2. INFORMERS','#6b4b8a',T(69),.05,'TIPS + TALK');
 card(850,500,'3. FIELD WORK','#c2185b',T(71)+.1,-.05,'ON THE GROUND');
 c.textAlign='left';boardTex.needsUpdate=true;}
// ================= frame =================
const locOf=(f:number)=>f<S(9)?0:f<S(29.2)?1:f<S(32.4)?2:3;
const LOOKS=[L_DAY,L_IN,L_SUN,L_FIN];
function place(f:number){
 const loc=locOf(f);VIL.visible=loc===0;STA.visible=loc===1;DES.visible=loc===2;FIN.visible=loc===3;
 for(const b of BEANS)b.root.visible=false;
 const put=(b:Bean,vis:boolean,x:number,z:number,ry:number,s=1)=>{b.root.visible=vis;if(vis){b.root.position.set(x,0,z);b.root.rotation.y=ry;b.root.scale.setScalar(s);}};
 if(loc===0){
  const inA=f<S(3.6);
  put(MUM,f<S(9),VX+(inA?0:-4.2),inA?-3.2:-3.4,inA?0:.5);
  put(GIRL,f>=S(3.6)&&f<GW1+4,0,0,0);
  if(GIRL.root.visible){const p=gPos(f),k=clamp((f-GW0)/(GW1-GW0));if(f<GW0){GIRL.root.position.set(VX+2.2,0,-3.6);GIRL.root.rotation.y=.9;GIRL.setWalk(0,0);}else{GIRL.root.position.set(p[0],0,p[2]);GIRL.root.rotation.y=1.45;GIRL.setWalk(k*46,Math.min(1,k*8)*(k<1?1:0));}}
  PH_A.visible=inA;
 } else if(loc===1){
  const g=f;
  put(COP,true,SX-4.6,-5.4,f>S(24.4)?.55:-.4);
  put(MUM,f>=S(18.6)&&f<S(29.2),SX+6.2,-5.0,-.55);put(DAD,f>=S(18.6)&&f<S(29.2),SX+4.4,-5.4,-.45);
  put(INFO,f>=S(25.5),SX-9.6,-6.8,.8);
  if(f>=S(25.5)){COP.root.position.set(SX-5.6,0,-6.4);COP.root.rotation.y=-.35;}
  // idea bulb
  const bk=(g-HIT_IDEA)/6;bulb.visible=g>=HIT_IDEA&&g<F(T(38)+.3);if(bulb.visible){bulb.position.set(SX-4.6,7.2+Math.sin(g*.2)*.06,-5.4);bulb.scale.setScalar(.2+Math.min(1,bk)*1.0+(bk<1?0:Math.sin(g*.3)*.04));}
  // photos flying into the screen
  const fly=(o:THREE.Object3D,t0:number,t1:number,from:P,to:P,sz=1)=>{const k=(f/30-t0)/(t1-t0);o.visible=k>=0&&k<=1;if(o.visible){const e=smooth(k);const p=lerp3(from,to,e);p[1]+=Math.sin(e*Math.PI)*1.4;o.position.set(...p);o.scale.setScalar(sz*(1-.15*e)*(1-.9*Math.max(0,(k-.82)/.18)));o.rotation.set(0,0,(1-e)*.3);}};
  fly(FLY_KID,T(40)+.1,T(42)+.5,[SX-4.2,4.6,-5.2],[SX,SY,-6],1);
  fly(FLY_MUM,T(44)+.1,T(45)+.45,[SX+6.2,4.8,-5],[SX-1.1,SY-.3,-6]);fly(FLY_DAD,T(45)+.2,T(46)+.5,[SX+4.4,4.8,-5.3],[SX,SY-.3,-6]);fly(FLY_SIS,T(46)+.1,T(47)+.2,[SX+6.2,4.4,-5],[SX+1.1,SY-.3,-6]);
  // the aged portrait lifts out of the screen
  const ak=(f/30-(T(60)-.2))/.6;ADULT_OUT.visible=ak>=0&&f<S(29.2)&&f<F(T(62)+.9);if(ADULT_OUT.visible){const e=smooth(clamp(ak));ADULT_OUT.position.set(SX+.2,SY+e*.3,-6+e*3.4);ADULT_OUT.scale.setScalar(.5+.55*e*(1+.05*Math.sin(g*.2)));}
  drawScreen(f);drawBoard(f);
 } else if(loc===2){
  const k=clamp((f/30-T(76))/(T(81)+.2-T(76)));const cx=DX-30+smooth(k)*34;CAR.visible=true;CAR.position.set(cx,0,3.4);CAR.rotation.y=Math.PI/2;
  put(COP,f>=S(30.9),DX+3.4,.6,-.5);put(FOUND,true,DX+8.4,-.6,.15);
  doorLight.intensity=60;
 } else {
  put(FOUND,f>=S(35.1),FX_+1.8,-3.8,-.45);put(MUM,f>=S(35.4),FX_+.2,-3.9,.5);
  put(COP,f>=S(33.7),FX_-.2,-3.2,.1);
  FPH_K.visible=f>=S(32.4);FPH_A.visible=f>=S(35.0);
 }
}
const brandF=new Set<number>();void brandF;
function renderWorld(f:number,draw=true){
 const loc=locOf(f);look(LOOKS[loc]);(loc===2?skyDes:skyDay).apply();
 if(loc===1){scene.background=new THREE.Color('#2a2236');scene.environmentIntensity=.3;}else scene.environmentIntensity=.58;
 key.target.position.set(LOOKS[loc].kp[3],0,LOOKS[loc].kp[4]);
 place(f);
 const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 doorLight.intensity=loc===2?60:0;
 FXs.update(f);for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);Ty.drawCaptions(out,f);
 // diegetic counter: "5 YEARS" while the narrator says it
 Ty.stat(out,f,{t0:F(T(18)),t1:F(T(21))+10,text:()=>'5 YEARS',label:'MISSING',measure:'5 YEARS'});
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
