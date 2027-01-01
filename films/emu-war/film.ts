import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,REST,v5,CEL,type CastOptions} from '../../engine/character';
import {POSES,act} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,smoke,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryEnv,warmLibrary} from '../../templates/library/library';
import * as PR from './emuprops';
import words0 from './audio/words.json';
// "The Emu War": Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(30.65)+6;
const PUNCT:Record<number,string>={0:',',9:'.',19:'.',25:'.',36:'.',47:'.',53:',',56:'.',63:',',68:'.',75:'.',80:',',84:'.',89:'?',93:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const out3=(x:number)=>1-Math.pow(1-clamp(x),3);
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.5]},bloom:.4});
const L_DAY={h:['#cfe6ff','#d9905c'] as [string,string],hi:1.2,k:'#fff1d2',ki:3.1,kp:[-6,16,9,0,0],r:'#ffd9a0',ri:.5,env:.8,bg:'#9cc8f0',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.45,.62,.64]};
const MODELS=['car.truck-flat','nature.crops_wheatStageB','nature.fence_simple','survival.box-large','nature.tree_tall','nature.tree_oak','nature.tree_oak','nature.rock_largeD','nature.rock_largeB','nature.rock_smallH','nature.rock_tallA','nature.plant_bushLarge','nature.cactus_short'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:true,envIntensity:.55,rotation:1.3});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const {std,bx,sph,cyl,cv,tex,rr}=PR;
const add=<T extends THREE.Object3D>(o:T,p:THREE.Object3D=scene)=>{p.add(o);return o;};
scene.fog=new THREE.Fog('#ecd9b4',90,300);
// ================= GROUND =================
const WORLD=new THREE.Group();scene.add(WORLD);
{
 const earth=cv(1024,1024,(x,w,h)=>{x.fillStyle='#8c3f22';x.fillRect(0,0,w,h);for(let i=0;i<700;i++){x.fillStyle=['#a64a28','#c9683a','#b05030','#d07a48'][i%4];x.globalAlpha=.35;x.beginPath();x.ellipse(rnd(i)*w,rnd(i+9)*h,8+rnd(i+3)*40,5+rnd(i+5)*26,rnd(i)*3,0,7);x.fill();}x.globalAlpha=1;});
 const em=new THREE.MeshStandardMaterial({map:tex(earth,[40,40]),roughness:.95});
 const gr=new THREE.Mesh(new THREE.PlaneGeometry(700,700),em);gr.rotation.x=-Math.PI/2;gr.position.set(0,-.02,-60);gr.receiveShadow=true;gr.userData.noInk=true;WORLD.add(gr);
 // road
 const rd=cv(2048,256,(x,w,h)=>{x.fillStyle='#c27a40';x.fillRect(0,0,w,h);for(let i=0;i<500;i++){x.fillStyle=['#b06a32','#cc8a50','#a35f2c'][i%3];x.globalAlpha=.4;x.beginPath();x.ellipse(rnd(i+1)*w,rnd(i+2)*h,6+rnd(i)*30,3+rnd(i+4)*10,0,0,7);x.fill();}x.globalAlpha=.5;x.fillStyle='#a8602c';for(const y of[h*.34,h*.42,h*.62,h*.7]){x.fillRect(0,y,w,h*.035);}x.globalAlpha=1;});
 const road=new THREE.Mesh(new THREE.PlaneGeometry(240,16),new THREE.MeshStandardMaterial({map:tex(rd),roughness:.95}));road.rotation.x=-Math.PI/2;road.position.set(0,.01,2.2);road.receiveShadow=true;road.userData.noInk=true;WORLD.add(road);
 // tilled soil under the wheat + the golden far field
 const soil=cv(512,512,(x,w,h)=>{x.fillStyle='#8c5a2c';x.fillRect(0,0,w,h);for(let i=0;i<16;i++){x.fillStyle=i%2?'#7a4a22':'#9a6a38';x.fillRect(0,i*32,w,16);}});
 const sl=new THREE.Mesh(new THREE.PlaneGeometry(90,60),new THREE.MeshStandardMaterial({map:tex(soil,[10,8]),roughness:1}));sl.rotation.x=-Math.PI/2;sl.position.set(0,.015,-37.5);sl.receiveShadow=true;sl.userData.noInk=true;WORLD.add(sl);
 const far=cv(512,512,(x,w,h)=>{x.fillStyle='#d6a838';x.fillRect(0,0,w,h);for(let i=0;i<24;i++){x.fillStyle=i%2?'#c79a2c':'#e4b84a';x.fillRect(0,i*21,w,11);}for(let i=0;i<300;i++){x.fillStyle=i%2?'#e8c056':'#c08e26';x.globalAlpha=.5;x.fillRect(rnd(i)*w,rnd(i+7)*h,5,14);}x.globalAlpha=1;});
 const fp=new THREE.Mesh(new THREE.PlaneGeometry(700,300),new THREE.MeshStandardMaterial({map:tex(far,[60,24]),roughness:1}));fp.rotation.x=-Math.PI/2;fp.position.set(0,.03,-205);fp.receiveShadow=true;fp.userData.noInk=true;WORLD.add(fp);
 const side=new THREE.Mesh(new THREE.PlaneGeometry(300,60),new THREE.MeshStandardMaterial({map:tex(far,[26,6]),roughness:1}));side.rotation.x=-Math.PI/2;side.position.set(-135,.02,-37.5);side.userData.noInk=true;WORLD.add(side);const side2=side.clone();side2.position.x=135;WORLD.add(side2);
}
// ================= WHEAT (instanced; flattens where emus pass) =================
type WI={x:number,z:number,ry:number,s:number,te:number};
const WHEAT:WI[]=[];
{for(let gx=-36;gx<=36;gx+=.86)for(let gz=-8.4;gz>=-56;gz-=.86){const j=(a:number)=>(rnd(gx*13.1+gz*7.7+a)-.5)*.62;const x=gx+j(1)+(Math.round((gz+8.4)/-.86)%2)*.43,z=gz+j(2);
 if(Math.hypot(x-14.5,z+22)<4.2)continue;if(Math.hypot(x-1,z+17)<1.4)continue;if(Math.hypot(x-(-2.9),z+17)<.9||Math.hypot(x-4.9,z+17)<.9)continue;
 WHEAT.push({x,z,ry:rnd(x*3.3+z)*6.28,s:.9+.35*rnd(x+z*2.7),te:1e9});}}
const wproto=M('nature.crops_wheatStageB',{height:1.15,hue:'#d99a22',hueMix:1,sat:1.5,bright:.92,ink:false,castShadow:false,center:true});wproto.updateMatrixWorld(true);
const wparts:THREE.Mesh[]=[];wproto.traverse(o=>{if((o as THREE.Mesh).isMesh&&!o.userData.libShell)wparts.push(o as THREE.Mesh);});
const wheatIM=wparts.map(m=>{const im=new THREE.InstancedMesh(m.geometry,m.material,WHEAT.length);im.layers.mask=m.layers.mask;im.frustumCulled=false;im.receiveShadow=true;scene.add(im);return im;});
const _wm=new THREE.Matrix4(),_wq=new THREE.Quaternion(),_wp=new THREE.Vector3(),_ws=new THREE.Vector3(),_we=new THREE.Euler(),_mm=new THREE.Matrix4();
function updateWheat(t:number){
 for(let i=0;i<WHEAT.length;i++){const w=WHEAT[i];const k=smooth((t-w.te)/.25);const sy=w.s*(1-.84*k),sxz=w.s*(1+.18*k);
  const sway=Math.sin(t*1.7+w.x*.23+w.z*.17)*.05*(1-k);
  _we.set(sway+k*(rnd(i)-.5)*.5,w.ry,Math.sin(t*1.3+w.x*.19)*.04*(1-k)+k*(rnd(i+3)-.5)*.5);_wq.setFromEuler(_we);_wp.set(w.x,0,w.z);_ws.set(sxz,sy,sxz);_wm.compose(_wp,_wq,_ws);
  for(let p=0;p<wparts.length;p++){_mm.multiplyMatrices(_wm,wparts[p].matrixWorld);wheatIM[p].setMatrixAt(i,_mm);}}
 for(const im of wheatIM)im.instanceMatrix.needsUpdate=true;}
// ================= FENCE, TREES, ROCKS, FARMSTEAD =================
const FENCEZ=-7;
for(let x=-34;x<=34;x+=4.6)M('nature.fence_simple',{length:4.6,at:[x,0,FENCEZ],parent:scene,hue:'#b5864f',hueMix:.55});
{const trees:[string,number,number,number,string][]=[['nature.tree_tall',-30,6,9,'#74894a'],['nature.tree_oak',-27,20,8,'#8a9a52'],['nature.tree_oak',35,20,7.5,'#6d8446'],['nature.tree_tall',34,5,10,'#74894a'],['nature.tree_oak',22,25,8,'#8a9a52'],['nature.tree_tall',-38,15,11,'#6a7f44'],['nature.tree_oak',46,12,8,'#8a9a52'],['nature.tree_tall',-12,20,10,'#74894a'],['nature.tree_oak',48,-3,9,'#74894a'],['nature.tree_tall',-44,-4,10,'#6d8446']];
 const TREES:THREE.Object3D[]=[];for(const [n,x,z,h,c] of trees)TREES.push(M(n,{height:h,at:[x,0,z],ry:rnd(x)*6,parent:scene,hue:c,hueMix:.92}));(window as any).TREES=TREES;
 const rocks:[string,number,number,number][]=[['nature.rock_largeD',-27,-3.4,2.4],['nature.rock_largeB',25,-3.8,1.8],['nature.rock_smallH',-17,-4.2,1.1],['nature.rock_tallA',34,-3.2,3.0],['nature.rock_largeD',-38,3.5,2.2],['nature.rock_smallH',17,-4.0,.8]];
 for(const [n,x,z,h] of rocks)M(n,{height:h,at:[x,0,z],ry:rnd(x+z)*6,parent:scene,hue:'#b0502c',hueMix:.7});
}
const WM=PR.windmill(14);WM.g.position.set(14.5,0,-22);WM.g.rotation.y=-.35;scene.add(WM.g);
const TANK=PR.waterTank(1.8,3.4);TANK.position.set(19.6,0,-24.5);scene.add(TANK);
const SHED=PR.shed(11,7,4.6);SHED.position.set(-33,0,-1);SHED.rotation.y=.25;scene.add(SHED);
const SHED2=PR.shed(8,6,4);SHED2.position.set(40,0,-1);SHED2.rotation.y=-.3;scene.add(SHED2);
// ================= SIGNS =================
const brandSigns:THREE.Object3D[]=[];
// brand billboard standing in the paddock behind the fence (middle third)
const BB=new THREE.Group();scene.add(BB);BB.position.set(1,0,-17);
{const p=brandSign({w:8.6,h:5.3,style:'poster',bg:'#ffd23f',glow:1.08});p.position.set(0,7.4,0);BB.add(p);brandSigns.push(p);
 bx(8.9,5.6,.28,std('#20142a',.6),0,7.4,-.2,BB);for(const s of[-1,1])cyl(.24,.24,10,std('#6a4020',.7),s*3.9,5,-.28,BB);
 bx(9.2,.18,.5,std('#fff3c0',.4,0,.3),0,10.3,-.2,BB);}
// final banner (brand) above the closing shot
const BAN=new THREE.Group();scene.add(BAN);BAN.position.set(0,0,-4);BAN.visible=false;
{const p=brandSign({w:11.5,h:3.4,style:'poster',bg:'#ffd23f',glow:1.08});p.position.set(0,8.6,0);BAN.add(p);brandSigns.push(p);bx(11.8,3.7,.3,std('#20142a',.6),0,8.6,-.2,BAN);for(const s of[-1,1])cyl(.26,.26,10.6,std('#6a4020',.7),s*5.6,5.3,-.3,BAN);}
// 1932 board by the road
const B1932=PR.board(6.6,4.2,(c,w,h)=>{c.fillStyle='#f7e8bd';c.fillRect(0,0,w,h);c.strokeStyle='#5a3418';c.lineWidth=h*.035;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);PR.fitText(c,'1932',w/2,h*.5,w*.9,h*.78,'#c0281e','#3a1a10',900,.1);},{legH:4.6});
B1932.g.position.set(8.4,4.6+2.0,-11.0);B1932.g.rotation.y=0;scene.add(B1932.g);
// WHEAT sign
const BWH=PR.board(5.0,2.4,(c,w,h)=>{c.fillStyle='#2f8a3e';c.fillRect(0,0,w,h);c.strokeStyle='#ffe9a8';c.lineWidth=h*.04;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,'WHEAT',w/2,h*.55,w*.82,h*.62,'#fff3c0','#16401c',900,.12);
 c.strokeStyle='#ffe9a8';c.lineWidth=7;for(let i=0;i<3;i++){const x0=w*.1+i*w*.04;c.beginPath();c.moveTo(x0,h*.9);c.lineTo(x0,h*.35);c.stroke();}},{legH:2.0,frame:'#5a3418'});
BWH.g.position.set(-3.4,2.0+1.2,FENCEZ+1.8);scene.add(BWH.g);
// counters
const drawNum=(num:string,label:string,col='#ffd23f',sub?:string)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#1b1233';c.fillRect(0,0,w,h);c.strokeStyle=col;c.lineWidth=h*.03;c.strokeRect(h*.035,h*.035,w-h*.07,h-h*.07);
 PR.fitText(c,num,w/2,h*(label?.42:.5),w*.86,h*(label?.5:.7),'#ffffff','#0a0618',900,.07);if(label){PR.fitText(c,label,w/2,h*.8,w*.8,h*.2,col,'#0a0618',900,.08);}void sub;};
const BAMMO=PR.board(7.4,3.0,drawNum('0','BULLETS'),{legH:1.1});BAMMO.g.visible=false;
const BBIRD=PR.board(5.4,3.8,drawNum('12','BIRDS','#ff7a3a'),{legH:2.2});BBIRD.g.position.set(16.2,2.2+1.9,FENCEZ+2.4);scene.add(BBIRD.g);BBIRD.g.visible=false;
const BTAL=PR.board(7.4,7.4,()=>{},{legH:1.6});BTAL.g.position.set(-14,1.6+3.7,-1);scene.add(BTAL.g);BTAL.g.visible=false;
const drawTally=(a:number,b:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#1b1233';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.025;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);
 c.strokeStyle='rgba(255,210,63,.4)';c.lineWidth=5;c.beginPath();c.moveTo(w*.08,h*.5);c.lineTo(w*.92,h*.5);c.stroke();
 PR.fitText(c,String(a),w/2,h*.2,w*.86,h*.27,'#ffffff','#0a0618',900,.07);PR.fitText(c,'EMUS',w/2,h*.4,w*.6,h*.11,'#6ae0ff','#0a0618',900,.08);
 PR.fitText(c,b.toLocaleString('en-US'),w/2,h*.67,w*.86,h*.27,'#ffffff','#0a0618',900,.07);PR.fitText(c,'BULLETS',w/2,h*.87,w*.7,h*.11,'#ffb347','#0a0618',900,.08);};
const BTEN=PR.board(7.6,3.7,()=>{},{legH:7.6});BTEN.g.position.set(26,7.6+1.85,-3.8);scene.add(BTEN.g);BTEN.g.visible=false;
const drawTen=(showA:boolean,showB:boolean)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#1b1233';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.035,h*.035,w-h*.07,h-h*.07);
 if(showA)PR.fitText(c,'10',w*.27,h*.52,w*.4,h*.66,'#ffb347','#0a0618',900,.07);PR.fitText(c,':',w*.5,h*.5,w*.1,h*.6,'#ffffff','#0a0618',900,.07);if(showB)PR.fitText(c,'1',w*.73,h*.52,w*.3,h*.66,'#6ae0ff','#0a0618',900,.07);};
const BARMY=PR.board(3.1,1.9,(c,w,h)=>{c.fillStyle='#4f6f2a';c.fillRect(0,0,w,h);c.strokeStyle='#e8d890';c.lineWidth=h*.05;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);PR.fitText(c,'ARMY',w/2,h*.52,w*.84,h*.55,'#f4ecc0','#1c2a0c',900,.1);},{legH:2.2,frame:'#4a3018'});
const BEMU=PR.board(3.1,1.9,(c,w,h)=>{c.fillStyle='#a8602e';c.fillRect(0,0,w,h);c.strokeStyle='#ffe2b0';c.lineWidth=h*.05;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);PR.fitText(c,'EMU',w/2,h*.52,w*.78,h*.58,'#fff3d8','#3a1c0a',900,.1);},{legH:2.2,frame:'#4a3018'});
BARMY.g.position.set(-2.8,2.2+.95,-1.4);BEMU.g.position.set(2.8,2.2+.95,-1.4);for(const b of[BARMY,BEMU]){scene.add(b.g);b.g.visible=false;}
// ================= TRUCK =================
const TRK=M('car.truck-flat',{length:7.4,hue:'#7e8650',hueMix:.8,sat:1.0,bright:.9});scene.add(TRK);
const TRKLEN=7.4;
// ================= CRATES (ammo pyramid) =================
const CRG=new THREE.Group();scene.add(CRG);const CRATES:THREE.Group[]=[];const CRATE_POS:[number,number,number][]=[];
{[5,4,3,2,1].forEach((cnt,r)=>{for(let i=0;i<cnt;i++){const c=M('survival.box-large',{length:1.8,hue:'#6d7a3a',hueMix:.6,parent:CRG});c.visible=false;CRATES.push(c);CRATE_POS.push([(i-(cnt-1)/2)*1.9,r*1.02,(r%2)*.1]);}});}
const CRATE_T=(i:number)=>11.2+i*.08;
BAMMO.g.position.set(0,5.1+1.1+1.5+.1,.1);CRG.add(BAMMO.g);
// ================= GUNS =================
const GUN1=PR.lewisGun(),GUN2=PR.lewisGun(),GUN0=PR.lewisGun();for(const g of[GUN1,GUN2,GUN0]){scene.add(g.g);g.g.visible=false;}
const GUNS=[GUN1,GUN2];
// ================= BULLET ICONS (10:1) =================
const BUL:THREE.Group[]=[];for(let i=0;i<10;i++){const b=PR.bullet(1.5);b.visible=false;scene.add(b);BUL.push(b);}
const MOUND=new THREE.Mesh(new THREE.CylinderGeometry(2.2,3.2,.9,28),std('#b5602f',.9));MOUND.position.set(26,.45,-.5);MOUND.castShadow=MOUND.receiveShadow=true;scene.add(MOUND);MOUND.visible=false;
// ================= EMUS =================
const NE=24;const EM:PR.Emu[]=[];for(let i=0;i<NE;i++){const e=new PR.Emu(i);scene.add(e.root);EM.push(e);}
const EH=new PR.Emu(5);scene.add(EH.root);const EF=new PR.Emu(2);scene.add(EF.root);
// ================= BEANS =================
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HOSTSUIT='#2f63e6';
const HOST=bean({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.25,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3});
const FARM2=bean({name:'farm2',suit:'#58a458',hair:'crop',hairColor:'#caa062',stache:true,stacheColor:'#7a4a2a',seed:5});
const FARM3=bean({name:'farm3',suit:'#e0709a',dress:true,hair:'bun-small',hairColor:'#5a3020',freckles:true,seed:7});
const OFF=bean({name:'officer',suit:'#5b7a3a',pants:'#47602c',headwear:'cap',hwColor:'#506e30',hwBrim:'#231c10',hwTrim:'#506e30',stache:'neat',stacheColor:'#2e2016',seed:9});
const KH='#c4a65a';
const SOL1=bean({name:'sol1',suit:KH,pants:'#8a7a48',headwear:'cap',hwColor:'#b8994c',hwBrim:'#5d4e26',hwTrim:'#b8994c',seed:11});
const SOL2=bean({name:'sol2',suit:KH,pants:'#8a7a48',headwear:'cap',hwColor:'#b8994c',hwBrim:'#5d4e26',hwTrim:'#b8994c',glasses:true,seed:13});
const SOL3=bean({name:'sol3',suit:KH,pants:'#8a7a48',headwear:'cap',hwColor:'#b8994c',hwBrim:'#5d4e26',hwTrim:'#b8994c',stache:true,stacheColor:'#4a3220',seed:15});
const SOLF=bean({name:'solF',suit:KH,pants:'#8a7a48',headwear:'cap',hwColor:'#b8994c',hwBrim:'#5d4e26',hwTrim:'#b8994c',seed:17});
const BEANS=[HOST,FARM2,FARM3,OFF,SOL1,SOL2,SOL3,SOLF];
const HAT=[PR.strawHat(),PR.strawHat(),PR.strawHat()];for(const h of HAT){scene.add(h);h.visible=false;}
// ================= TRUCK STATE =================
const TZ=1.8,DECK=1.35;
const truckAt=(t:number)=>{let x=.5,vis=true,v=0;
 if(t<1.2){const u=t/1.2;x=.5+16.5*(1-u)*(1-u);v=2*16.5*(1-u)/1.2;}
 else if(t<4.1){x=.5;}
 else if(t<6.4){const u=(t-4.1)/2.3;x=.5-70*u*u;v=2*70*u/2.3;}
 else if(t<9.0){vis=false;x=-80;}
 else if(t<10.9){const u=(t-9)/1.9;x=.5+40*(1-u)*(1-u);v=2*40*(1-u)/1.9;}
 else if(t<17.0){x=.5;}
 else if(t<19.4){const u=(t-17)/2.4;x=.5-48*u*u;v=2*48*u/2.4;}
 else if(t<25.3){vis=false;x=-80;}
 else if(t<25.5){vis=false;x=-80;}
 else{const d=t-25.5;x=14-.5*14*d*d;v=14*d;}
 return {x,vis,v};};
// ================= EMU SIMULATION (precomputed, deterministic) =================
type Seg={t0:number,t1:number,k:'stand'|'go'|'tele'|'hide';x?:number,z?:number,a?:number,d?:number,eat?:number,alert?:number,look?:number,face?:number};
type Sim={x:Float32Array,z:Float32Array,yaw:Float32Array,dist:Float32Array,speed:Float32Array,eat:Float32Array,alert:Float32Array,look:Float32Array,vis:Uint8Array};
const angd=(a:number,b:number)=>{let d=(b-a)%(Math.PI*2);if(d>Math.PI)d-=Math.PI*2;if(d<-Math.PI)d+=Math.PI*2;return d;};
function eT(u:number,a:number,d:number){u=clamp(u);const tot=1-(a+d)/2;let I:number,vv:number;
 if(u<a){I=u*u/(2*a);vv=u/a;}else if(u<=1-d){I=a/2+(u-a);vv=1;}else{const r=(1-u)/d;I=a/2+(1-d-a)+d*(1-r*r)/2;vv=r;}return [I/tot,vv/tot];}
function simulate(segs:Seg[],x0:number,z0:number,yaw0:number):Sim{
 const S:Sim={x:new Float32Array(END),z:new Float32Array(END),yaw:new Float32Array(END),dist:new Float32Array(END),speed:new Float32Array(END),eat:new Float32Array(END),alert:new Float32Array(END),look:new Float32Array(END),vis:new Uint8Array(END)};
 let px=x0,pz=z0,yaw=yaw0,dist=0,vis=1,last=-1,sx=x0,sz=z0;
 for(let f=0;f<END;f++){const t=f/30;let si=-1;for(let i=0;i<segs.length;i++)if(t>=segs[i].t0&&t<segs[i].t1)si=i;
  if(si!==last){if(last>=0&&segs[last].k==='go'){px=segs[last].x!;pz=segs[last].z!;}
   if(si>=0){const g=segs[si];if(g.k==='tele'){px=g.x!;pz=g.z!;vis=1;}if(g.k==='hide')vis=0;}sx=px;sz=pz;last=si;}
  let sp=0,eat=0,alert=0,look=0;
  if(si>=0){const g=segs[si];eat=g.eat||0;alert=g.alert||0;look=g.look||0;
   if(g.k==='go'){const u=(t-g.t0)/(g.t1-g.t0);const [I,vv]=eT(u,g.a??.2,g.d??.2);const dx=g.x!-sx,dz=g.z!-sz;px=sx+dx*I;pz=sz+dz*I;sp=Math.hypot(dx,dz)*vv/(g.t1-g.t0);
    if(sp>.4){yaw+=clamp(angd(yaw,Math.atan2(dx,dz)),-8/30,8/30);}}
   else if(g.k==='stand'&&g.face!==undefined){yaw+=clamp(angd(yaw,g.face),-5/30,5/30);}}
  dist+=sp/30;S.x[f]=px;S.z[f]=pz;S.yaw[f]=yaw;S.dist[f]=dist;S.speed[f]=sp;S.eat[f]=eat;S.alert[f]=alert;S.look[f]=look;S.vis[f]=vis;}
 return S;}
const nudgeX=(x:number)=>{if(Math.abs(x+2.9)<1.3)x+=1.8;if(Math.abs(x-4.9)<1.3)x-=1.8;return x;};
const HOME:{x:number,z:number}[]=[];
const SIMS:Sim[]=[];
for(let i=0;i<NE;i++){const col=i%6,row=Math.floor(i/6),r=(k:number)=>rnd(i*7.3+k);
 const hx=nudgeX(-8+col*4.9+(row%2)*2.3+(r(1)-.5)*1.6),hz=-11.0-row*3.4+(r(2)-.5)*1.3;HOME.push({x:hx,z:hz});
 const gp=i%3;const ax=nudgeX(-7+(i/NE)*25+(r(3)-.5)*1.5),az0=-52-(i%4)*3.4,az1=-12.8-(i%4)*.7;
 const rx=-hx+0;void rx;
 const w1x=hx-17-2*r(4),w1z=hz+(r(5)-.5)*2.5;
 const w2x=w1x-4-3*r(6),w2z=w1z+(r(7)-.5)*2;
 const sx=ax+(i%2?6:-6),sz=-10.2-r(8)*1.2;
 const fx=gp===0?sx+30:gp===1?sx-30:sx+(r(9)-.5)*8,fz=gp===2?-48-r(10)*6:sz-6-r(11)*8;
 const returnX=-4+(i%8)*1.6+(r(12)-.5)*1.2,returnZ=-8.4-(Math.floor(i/8))*1.2-r(13);
 const goX=returnX+(r(14)-.5)*3,goZ=-16-Math.floor(i/8)*3.2-r(15)*2;
 const hero=i===3;
 const segs:Seg[]=[
  {t0:0,t1:3.55,k:'stand',look:1,alert:i%3===0?.9:.35},
  {t0:3.55,t1:3.95,k:'stand',alert:1,look:1},
  {t0:3.95,t1:5.75,k:'go',x:w1x,z:w1z,a:.25,d:.22},
  {t0:5.75,t1:12.0,k:'go',x:w2x,z:w2z,a:.15,d:.15,eat:1},
  {t0:12.0,t1:12.05,k:'tele',x:ax,z:az0},
  {t0:12.05,t1:15.6,k:'go',x:ax,z:az1,a:.22,d:.08,alert:1},
  {t0:15.6,t1:16.45,k:'go',x:sx,z:sz,a:.05,d:.05},
  {t0:16.45,t1:19.1,k:'go',x:fx,z:fz,a:.12,d:.2},
  {t0:19.1,t1:19.15,k:'hide'},
  {t0:26.0,t1:26.05,k:'tele',x:returnX,z:returnZ},
  hero?{t0:26.05,t1:27.35,k:'go',x:1.2,z:-12.4,a:.2,d:.35}:{t0:26.05,t1:28.4,k:'go',x:goX,z:goZ,a:.2,d:.3},
  ...(hero?[{t0:27.35,t1:30.9,k:'stand' as const,face:0,look:1,alert:.2}]:[])];
 SIMS.push(simulate(segs,hx,hz,0));}
// wheat: first time each plant is trampled/eaten
{const CELL=3,cells=new Map<number,number[]>();const key=(ix:number,iz:number)=>ix*1000+iz;
 WHEAT.forEach((w,i)=>{const k=key(Math.floor(w.x/CELL),Math.floor(w.z/CELL));const a=cells.get(k);a?a.push(i):cells.set(k,[i]);});
 const hit=(cx:number,cz:number,R:number,t:number)=>{for(let ix=Math.floor((cx-R)/CELL);ix<=Math.floor((cx+R)/CELL);ix++)for(let iz=Math.floor((cz-R)/CELL);iz<=Math.floor((cz+R)/CELL);iz++){const a=cells.get(key(ix,iz));if(!a)continue;for(const i of a){const w=WHEAT[i];if(w.te<=t)continue;if((w.x-cx)**2+(w.z-cz)**2<R*R)w.te=t;}}};
 for(let f=0;f<END;f++){const t=f/30;for(let i=0;i<NE;i++){const S=SIMS[i];if(!S.vis[f])continue;const moving=S.speed[f]>1.2,eating=S.eat[f]>0;if(!moving&&!eating)continue;if(S.z[f]>-6.5||S.z[f]<-62)continue;
   const fy=S.yaw[f],fx=Math.sin(fy),fz=Math.cos(fy);hit(S.x[f]+fx*.5,S.z[f]+fz*.5,moving?1.5:1.1,t);if(eating)hit(S.x[f]+fx*1.9,S.z[f]+fz*1.9,1.2,t+.1);}}}
// ================= ACTING KEYS =================
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const ST=POSES.stand.pose;
const KNEEL={hipY:1.02,lean:.24,hp:.16,lf:[-.2,.08,.55],rf:[.2,.42,-.95]};
const CROUCH={hipY:.98,lean:.3,hp:.12,lf:[-.22,.08,.5],rf:[.22,.08,-.12]};
// HOST (farmer lead + final hero)
K(HOST,0,'neutral',{...ST});
K(HOST,5.6,'panic',{...ST,lean:.12,hp:.05});
K(HOST,7.62,'worry',{...ST,...KNEEL});
K(HOST,9.2,'shame',{...ST,...KNEEL,lean:.3,hp:.3},8);
K(HOST,28.0,'grin',{...ST,lh:[-.45,.9,.2],rh:[.45,.9,.2]});
K(HOST,T(91)-.1,'beam',{...ST,lh:[-1.05,.9,.45],rh:[.36,-.28,.06],twist:.12},6);
K(HOST,T(93)-.12,'beam',{...ST,rh:[1.05,.9,.45],lh:[-.36,-.28,.06],twist:-.12},6);
K(HOST,30.15,'beam',{...POSES.cheer.pose},8);
// FARM2 / FARM3
K(FARM2,0,'neutral',{...ST});K(FARM2,5.6,'panic',{...ST,lean:.14});K(FARM2,7.62,'grief',{...ST,...KNEEL,hipY:1.1});
K(FARM3,0,'neutral',{...ST});K(FARM3,5.6,'shock',{...ST,lean:.1,hp:.06});K(FARM3,7.62,'worry',{...ST,hipY:1.3,lean:.12,hp:.1});
// OFFICER
K(OFF,0,'proud',{...POSES.proud.pose});K(OFF,9.2,'proud',{...POSES.proud.pose,twist:.1});
K(OFF,T(31),'grin',{...POSES.proud.pose,rh:[.9,1.05,.4]},6);K(OFF,12.6,'proud',{...POSES.proud.pose});
K(OFF,13.2,'alert',{...ST,rh:[.35,1.14,.62],lh:[-.3,-.28,.06],hp:.1});
K(OFF,14.7,'shock',{...ST,lh:[-.8,1.2,.2],rh:[.8,1.2,.2],lean:-.15},6);
K(OFF,15.4,'worry',{...ST,hp:.1,lh:[-.5,.6,.4],rh:[.5,.6,.4]},8);
K(OFF,19.1,'proud',{...POSES.proud.pose,twist:-.2});
K(OFF,T(60)-.1,'beam',{...ST,rh:[1.05,.88,.52],lh:[-.36,.3,-.04],twist:-.2,lean:-.1},6);
K(OFF,T(66)-.1,'proud',{...POSES.proud.pose,rh:[1.0,1.0,.5],twist:-.2},6);
K(OFF,25.2,'unimpressed',{...POSES.sitOnFloor.pose});
// SOLDIERS
for(const s of[SOL1,SOL2,SOL3]){K(s,0,'neutral',{...ST,lean:.05});K(s,1.15,'alert',{...POSES.jumpTuck.pose,air:0} as any,3);K(s,1.55,'strain',{...ST,lean:.12},4);}
K(SOL1,3.5,'alert',{...CROUCH});K(SOL2,3.5,'alert',{...CROUCH,hipY:1.05});K(SOL3,3.5,'think',{...CROUCH,hipY:1.05,rh:[.28,1.3,.62],lh:[-.3,-.28,.06]});
K(SOL1,8.8,'unimpressed',{...ST,...POSES.armsCrossed.pose,twist:.15});
K(SOL1,9.0,'neutral',{...ST});K(SOL2,9.0,'neutral',{...ST});
K(SOL3,10.95,'alert',{...CROUCH});K(SOL1,10.95,'alert',{...CROUCH});K(SOL2,10.95,'beam',{...ST,lh:[-.8,1.2,.2],rh:[.8,1.2,.2]});
K(SOL3,14.4,'glare',{...CROUCH,lean:.38,hp:.18});K(SOL3,14.92,'shock',{...CROUCH,lean:.3},3);K(SOL3,15.1,'strain',{...CROUCH,lean:.42},4);
K(SOL1,14.4,'alert',{...CROUCH,hipY:1.05});K(SOL1,14.95,'worry',{...CROUCH,hipY:1.05},4);
for(const s of[SOL1,SOL2,SOL3]){K(s,15.6,'strain',{...ST,lean:.1,lh:[-.5,.9,.3],rh:[.7,1.3,.5]});K(s,19.3,'beam',{...ST,lh:[-.8,1.2,.2],rh:[.8,1.2,.2]},8);K(s,25.2,'shame',{...POSES.sitOnFloor.pose},4);}
K(SOLF,0,'neutral',{...ST});K(SOLF,28.0,'smile',{...ST,rh:[.3,.8,.35],lh:[-.3,-.28,.06]});K(SOLF,T(91),'beam',{...ST,rh:[.42,1.55,.18],lh:[-.3,-.28,.06]},6);
// ================= camera =================
const cam=(pos:P,look:P,fov=62,dof=2,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],look:P[],fov:[number,number],o:{dof?:number,roll?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.inOut)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(look,k),fov[0]+(fov[1]-fov[0])*k,o.dof??2,o.roll??0);}});
const lin=(x:number)=>x;
const CUT=[0,1.3,2.6,4.1,5.8,7.7,9.5,11.0,13.1,14.4,15.6,16.4,17.9,19.2,22.1,23.5,25.5,26.9,28.0,29.0].map(F);
const tr=(f:number)=>f/30;
const MOVES:Move[]=[
 // S1 truck skids in (hook): low-ish wide, tracking the truck, flock + windmill + billboard behind
 {a:CUT[0],b:CUT[1],blend:0,at(f){const t=tr(f),k=ease.inOut(clamp(t/1.3));const tx=truckAt(t).x;return cam([lerp(17.5,8.5,k),lerp(2.0,2.4,k),lerp(10,9.5,k)],[.8*tx+.6,3.5,-3],64,2.4);}},
 // S2 soldiers jump out and lift the gun at the tail gate
 shot(CUT[1],CUT[2],[[13,2.2,8.5],[11.5,2.4,7.4],[10,2.6,6.4]],[[5,2.4,1.5],[5.4,2.3,.8],[5.8,2.2,-.2]],[64,60],{dof:2}),
 // S3 behind-left of the gun: soldiers plant it, barrel into the field, emus watch
 shot(CUT[2],CUT[3],[[15.5,2.6,3],[14.5,3.0,.5],[13.5,3.2,-1.2]],[[6.8,2.6,-3],[6.2,2.8,-7],[4.5,3.0,-14]],[58,56],{dof:2.4}),
 // S4 stampede side-track over the fence
 shot(CUT[3],CUT[4],[[15,3.4,3],[5,3.5,2.0],[-7,3.7,1.0]],[[-2,3.0,-15],[-12,3.0,-16],[-22,3.0,-17]],[68,64],{dof:2.4,e:lin}),
 // S5 from the road: farmers wave hats, the flock gobbles behind them
 shot(CUT[4],CUT[5],[[-3,2.7,2.6],[-5.5,2.9,1.8],[-7.5,3.1,1.2]],[[-12.2,3.2,-8],[-12.6,3.2,-8.5],[-13,3.2,-9]],[62,58],{dof:2.4}),
 // S6 begging at the road, seen in profile
 shot(CUT[5],CUT[6],[[-18.5,1.8,13.5],[-14.5,2.1,13],[-10.6,2.2,12.2]],[[-14,2.3,5],[-13.4,2.4,5],[-13,2.5,5]],[62,60],{dof:2}),
 // S7 truck rolls in with the officer
 {a:CUT[6],b:CUT[7],blend:0,at(f){const t=tr(f),tx=truckAt(t).x;const k=clamp((t-9.5)/1.5);return cam([lerp(20,-2,k),1.8+.5*k,12],[tx+1.2,3.2,TZ],64,2);}},
 // S8 low on the guns, crane up the ammo stack to the 10,000 board
 shot(CUT[7],CUT[8],[[13.5,1.8,-.5],[4,6.2,10.5],[-6,7.8,11]],[[6.5,2.4,-6],[-6,3.6,-3],[-10.5,6.8,-3]],[66,62],{dof:2.2}),
 // S9 low behind the fence, emus charge
 shot(CUT[8],CUT[9],[[13.5,2.2,3.0],[12.4,2.3,2.3],[11.4,2.4,1.6]],[[1,2.8,-26],[1.5,2.8,-22],[2,2.6,-18]],[60,60],{dof:2.4}),
 // S10 side close on the gun that jams (from the west)
 shot(CUT[9],CUT[10],[[11.4,2.7,-1.2],[10.9,2.6,-1.9],[10.4,2.5,-2.6]],[[5.8,3.0,-9],[5.4,3.0,-9.4],[5.0,3.0,-9.8]],[58,55],{dof:2.0}),
 // S11 whip to the 12 BIRDS board
 shot(CUT[10],CUT[11],[[9.5,2.6,6.0],[12.4,2.8,4.6],[14.6,3.0,3.2]],[[9,3.0,-9],[13.5,3.6,-5.5],[15.4,3.9,-4.8]],[64,60],{dof:2,e:ease.out}),
 // S12 high crane: the flock splits in three
 shot(CUT[11],CUT[12],[[14,12,6],[8,17,2],[2,22,-3]],[[-2,.5,-21],[-2,0,-25],[-2,0,-27]],[66,64],{dof:3.2,e:lin}),
 // S13 whip pans: the truck chases and loses them
 {a:CUT[12],b:CUT[13],blend:0,at(f){const t=tr(f),tx=truckAt(t).x;const k=smooth(clamp((t-18.75)/.45));const p:P=[lerp(2,-12,clamp((t-17.9)/1.3)),1.9,12.5];const lk:P=lerp3([tx-1.5,2.8,TZ],[-31,2.2,-20],k);return cam(p,lk,64,2.4);}},
 // S14 proud officer, push to the tally board
 shot(CUT[13],CUT[14],[[-3,1.4,9.2],[-7.5,2.0,9.5],[-11,3.2,9.6]],[[-8.5,2.6,1.5],[-12,3.6,.6],[-14,5.0,-1]],[64,64],{dof:2}),
 // S15 slide down to the BULLETS row
 shot(CUT[14],CUT[15],[[-18,3.0,9],[-15,2.4,9.6],[-12.5,2.0,10.2]],[[-14.2,5.0,-1],[-14,3.8,-1],[-13.7,3.0,-1]],[64,64],{dof:2}),
 // S16 low orbit around the emu and the ten bullets
 shot(CUT[15],CUT[16],[[31,1.6,12],[26,2.0,13.5],[21.5,2.4,12]],[[26,5.4,-1.5],[26,6.0,-1.5],[26,6.4,-1.5]],[66,62],{dof:2.2}),
 // S17 the truck drives away
 {a:CUT[16],b:CUT[17],blend:0,at(f){const t=tr(f),tx=truckAt(t).x;const cx=lerp(18,13,clamp((t-25.5)/1.4));return cam([cx,2.6,10.2],[tx+.5,2.8,TZ],62,2.2);}},
 // S18 the flock strolls back into the wheat
 shot(CUT[17],CUT[18],[[-3,2.6,-3.4],[-1.4,2.5,-3.6],[.2,2.5,-3.8]],[[-1,2.4,-14],[0,2.5,-15],[1,2.7,-16]],[58,52],{dof:2.4}),
 // S19 who would you bet on: medium, pulling back
 shot(CUT[18],CUT[19],[[.3,2.6,10.4],[0,3.0,12.4]],[[0,3.9,1.2],[0,4.2,.8]],[60,62],{dof:2.4}),
 // S20 wide front-facing hero with the signs
 shot(CUT[19],END,[[0,2.9,11],[0,3.4,13.2],[0,4.2,15.0]],[[0,3.3,1.5],[0,3.8,1],[0,4.4,.2]],[60,62],{dof:2.6}),
];
const CAMQ=Q.get('cam');if(CAMQ){const c=CAMQ.split(',').map(Number);MOVES.length=0;MOVES.push({a:0,b:END,blend:0,at(){return cam([c[0],c[1],c[2]],[c[3],c[4],c[5]],c[6]||50,2);}});}
const cutFrames=CUT;
// ================= FX =================
const GP1=V(7,0,-5.9),GP2=V(-.5,0,-5.9);
const muzzle=(g:V3)=>V(g.x,1.55,g.z-2.25);
type V3=THREE.Vector3;
const FX_LIST:any[]=[];
for(const t of[.5,.7,.9,1.1])FX_LIST.push(dust({at:F(t),origin:[truckAt(t).x+3,.4,TZ+.6],count:10,size:[.5,1.1],radius:2,seed:30+F(t),ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));
for(const t of[3.0,4.2,4.5])FX_LIST.push(dust({at:F(t),origin:[truckAt(t).x+3,.4,TZ],count:8,size:[.5,1.0],radius:2,seed:60+F(t),ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));
for(const t of[9.8,10.1,10.4,10.7,10.95])FX_LIST.push(dust({at:F(t),origin:[truckAt(t).x+3,.4,TZ+.6],count:10,size:[.5,1.1],radius:2,seed:90+F(t),ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));
for(let k=0;k<9;k++){const t=17.1+k*.25;FX_LIST.push(dust({at:F(t),origin:[truckAt(t).x+3.5,.4,TZ],count:9,size:[.6,1.3],radius:2.2,seed:120+k,ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));}
for(let k=0;k<8;k++){const t=25.6+k*.22;FX_LIST.push(dust({at:F(t),origin:[truckAt(t).x+3.5,.4,TZ],count:8,size:[.5,1.1],radius:2,seed:150+k,ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));}
// stampede dust along the flock
for(let k=0;k<7;k++){const t=4.0+k*.26;const mx=-2-(t-3.95)*9.5;FX_LIST.push(dust({at:F(t),origin:[mx,.4,-18],count:12,size:[.8,1.6],radius:5,seed:170+k,ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));}
for(let k=0;k<6;k++){const t=13.4+k*.4;FX_LIST.push(dust({at:F(t),origin:[2+(k%3)*4,.4,-30+k*2.5],count:12,size:[.8,1.6],radius:5,seed:190+k,ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));}
for(const [x,z,t] of [[4,-12,16.5],[-20,-14,17.5],[20,-14,17.8],[0,-30,18],[-25,-22,18.6],[28,-16,18.8]] as number[][])FX_LIST.push(dust({at:F(t),origin:[x,.4,z],count:12,size:[.8,1.6],radius:5,seed:210+F(t),ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));
// muzzle flashes + smoke + the jam
for(let k=0;k<8;k++)FX_LIST.push(flash({at:F(14.45)+k*3,origin:[muzzle(GP1).x,1.55,muzzle(GP1).z-.3],size:.62+(k%2)*.2,frames:2,seed:k}));
FX_LIST.push(smoke({at:F(14.5),origin:[7,1.55,-8.3],dir:[0,.15,-1],count:14,size:[.3,.7],spread:[.2,.15,.3],out:[1,3],rise:.6,life:[20,40],stagger:12,colors:['#f4f0ea','#d8d4d0','#e8e4e0'],seed:41,ink:false}));
FX_LIST.push(smoke({at:F(14.92),origin:[7,1.9,-5.7],dir:[0,1,.1],count:22,size:[.25,.55],spread:[.2,.1,.2],out:[.6,1.6],rise:1.2,life:[22,40],stagger:6,dark:true,colors:['#8a8690','#76727c','#9a96a0'],seed:43,ink:false}));
for(const h of[15.12,15.3,15.48])FX_LIST.push(flash({at:F(h),origin:[7,1.8,-5.6],size:.35,frames:3,color:[7,6,3],seed:3}));
// crate landings + bullet drops
for(const i of[0,5,9,12,14])FX_LIST.push(dust({at:F(CRATE_T(i)+.15),origin:[-10.5+CRATE_POS[i][0],CRATE_POS[i][1]+.2,-2.8],count:6,size:[.3,.6],radius:1.4,seed:230+i,ink:false,colors:['#e8c088','#d9a870','#f2d4a4']}));
for(let k=0;k<10;k++)FX_LIST.push(flash({at:F(23.75+.16*k)+14,origin:[26+((k%4)-1.5)*.9,5.2,-1.5],size:.4,frames:4,color:[7,6,3],seed:k}));
const FXs=fxSet(...FX_LIST);scene.add(FXs.group);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots,'Montserrat');
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const put=(b:Bean,vis:boolean,x:number,z:number,ry:number,y=0)=>{b.root.visible=vis;if(vis){b.root.position.set(x,y,z);b.root.rotation.y=ry;}};
const orient=(o:THREE.Object3D,from:V3,to:V3)=>{const d=to.clone().sub(from);o.position.copy(from);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());};
const wrapAng=(a:number)=>Math.atan2(Math.sin(a),Math.cos(a));
(window as any).dbg={scene,EM,EH,EF,TRK,WM,TANK,SHED,SHED2,BB,BAN,GUN1,GUN2,CRG,BEANS,wheatIM,renderer,camera,FXs,WORLD,draw:()=>composer.render(1/30)};
const bb=new THREE.Box3();
const PROPS:[string,THREE.Object3D][]=[['B1932',B1932.g],['BWH',BWH.g],['BBIRD',BBIRD.g],['BTAL',BTAL.g],['BTEN',BTEN.g],['BARMY',BARMY.g],['BEMU',BEMU.g],['BB',BB],['BAN',BAN],['CRG',CRG],['SHED',SHED],['SHED2',SHED2],['TANK',TANK],['WM',WM.g],['MOUND',MOUND],...((window as any).TREES as THREE.Object3D[]).map((t,i):[string,THREE.Object3D]=>['tree'+i,t])];
const brandLog:any={};
const frustum=new THREE.Frustum(),pm=new THREE.Matrix4();
const BTN=(fn:()=>void)=>fn();void BTN;
let lastAmmo='',lastTal='',lastTen='';
function setGun(g:ReturnType<typeof PR.lewisGun>,vis:boolean){g.g.visible=vis;}
const HATP=V();
function hatAt(i:number,p:V3|null,tilt=0){HAT[i].visible=!!p;if(p){HAT[i].position.copy(p);HAT[i].rotation.set(tilt,0,.2);}}
function place(f:number){const t=f/30;
 updateWheat(t);WM.wheel.rotation.z=-t*1.4;WM.head.rotation.y=.2*Math.sin(t*.5);
 const TK=truckAt(t);TRK.visible=TK.vis;TRK.position.set(TK.x,.04*Math.sin(f*1.7)*Math.min(1,TK.v/6),TZ);TRK.rotation.y=-Math.PI/2;
 const onT=(lx:number,lz:number)=>[TK.x+lx,DECK+.04*Math.sin(f*1.7)*Math.min(1,TK.v/6),TZ+lz] as number[];
 // ---- emus
 camera.updateMatrixWorld(true);pm.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);frustum.setFromProjectionMatrix(pm);
 EM.forEach((e,i)=>{const S=SIMS[i];if(!S.vis[f]){e.root.visible=false;return;}
  const sp=S.speed[f],eatk=S.eat[f];
  let peck=0;if(eatk>0)peck=Math.pow(.5+.5*Math.sin(Math.PI*2*(t*(sp>1?1.9:1.4)+i*.37)),1.4)*(sp>1?.75:1);
  else if(S.alert[f]<.5&&sp<.5){const b=Math.sin(t*.7+i*2.3);peck=b>.93?smooth((b-.93)/.07):0;}
  let hy=0;if(S.look[f]>0){const dx=camera.position.x-S.x[f],dz=camera.position.z-S.z[f];hy=wrapAng(Math.atan2(dx,dz)-S.yaw[f]);}
  else hy=.35*Math.sin(t*.8+i*1.7)*(sp<1?1:0);
  const up=1,alert=S.alert[f]*(sp>3?0:1);
  e.set({x:S.x[f],z:S.z[f],yaw:S.yaw[f],dist:S.dist[f],speed:sp,neck:up,peck,headYaw:clamp(hy,-1.3,1.3),headPitch:0,t,alert,scale:.95});
  e.cull(frustum,2);});
 // ---- 1932 board, wheat sign etc
 B1932.g.visible=t<4.6;BWH.g.visible=t>=3.8&&t<9.6;
 // ---- soldiers, guns
 const GX0=onT(1.6,0);
 for(const b of BEANS){b.grip[0]=null;b.grip[1]=null;b.setWalk(0,0);}
 for(const h of[0,1,2])hatAt(h,null);
 // gun 1: on the bed, carried, planted
 let G1v=true;
 {const carry=smooth((t-1.6)/1.8);const gx=lerp(5.2,7.0,carry),gz=lerp(2.2,-5.2,carry);
  if(t<1.6){GUN1.g.position.set(TK.x+2.4,DECK+.4,TZ);GUN1.g.rotation.y=Math.PI/2;GUN1.tripod.visible=false;}
  else if(t<3.35){const y=.5+.04*Math.sin(t*12);GUN1.g.position.set(gx,y,gz);GUN1.g.rotation.y=Math.PI/2;GUN1.tripod.visible=false;}
  else if(t<3.75){const u=smooth((t-3.35)/.4);GUN1.g.position.set(7.0,lerp(.5,0,u),lerp(-5.2,-5.9,u));GUN1.g.rotation.y=lerp(Math.PI/2,Math.PI,u);GUN1.tripod.visible=t>3.45;}
  else{GUN1.g.position.set(7,0,-5.9);GUN1.g.rotation.y=Math.PI;GUN1.tripod.visible=true;}
  GUN1.g.visible=t<19.2;
  // recoil / jam
  const burst=t>=14.45&&t<14.92;GUN1.pivot.position.z=burst?-.09*Math.abs(Math.sin(f*2.2)):0;GUN1.pivot.rotation.x=burst?.025*Math.sin(f*3.1):(t>=15.05&&t<15.55?.02*Math.sin(f*2):0);
  G1v=GUN1.g.visible;void G1v;
  // gun 2
  GUN2.g.visible=t>=11.0&&t<19.2;const g2=smooth((t-11.0)/.25);GUN2.g.position.set(GP2.x,0,GP2.z);GUN2.g.rotation.y=Math.PI;GUN2.g.scale.setScalar(Math.max(.01,Math.min(1.08,pop((t-11.0)/.3))));void g2;}
 // SOL carriers (1.2 - 3.6)
 const carry=smooth((t-1.6)/1.8);const GX=lerp(5.2,7.0,carry),GZ=lerp(2.2,-5.2,carry),pathLen=Math.hypot(1.8,7.4)*carry;
 const jump=(u:number,x0:number,z0:number,x1:number,z1:number):[number,number,number]=>[lerp(x0,x1,u),lerp(DECK,0,u*u)+Math.sin(Math.PI*u)*1.1,lerp(z0,z1,u)];
 // ---- SOL1 / SOL2 / SOL3
 const bedS=[[1.0,.9],[2.0,-.8],[3.0,.7]];
 const SOLS=[SOL1,SOL2,SOL3];
 if(t<1.2){SOLS.forEach((s,i)=>put(s,true,TK.x+bedS[i][0],TZ+bedS[i][1],i%2?Math.PI*.7:Math.PI*.2,DECK+.04*Math.sin(f*1.7+i)*Math.min(1,TK.v/6)));}
 else if(t<3.55){
  // SOL1 / SOL2 jump off at the tail then carry
  const ju=clamp((t-1.2)/.38);
  if(t<1.6){[0,1].forEach(i=>{const p=jump(ju,TK.x+bedS[i][0],TZ+bedS[i][1],i?6.8:3.3,i?TZ+.4:TZ+.4);put(SOLS[i],true,p[0],p[2],Math.PI*.5,p[1]);});}
  else{const w=smooth((t-1.6)/.3)*(1-smooth((t-3.25)/.3));
   put(SOL1,true,GX-1.95,GZ-.2,Math.PI,0);SOL1.setWalk(pathLen,w);put(SOL2,true,GX+2.25,GZ-.2,Math.PI,0);SOL2.setWalk(pathLen,w);
   const gy=GUN1.g.position.y;
   if(t<3.35){SOL1.grip[1]=V(GX-.95,gy+1.5,GZ);SOL2.grip[0]=V(GX+1.35,gy+1.5,GZ);}
   else{const u=smooth((t-3.35)/.4);SOL1.grip[1]=V(lerp(GX-.95,6.75,u),gy+1.5,lerp(GZ,-5.3,u));SOL2.grip[0]=V(lerp(GX+1.35,7.25,u),gy+1.5,lerp(GZ,-5.3,u));}}
  // SOL3: leaps down a bit later, jogs to the fence
  if(t<1.7)put(SOL3,true,TK.x+bedS[2][0],TZ+bedS[2][1],Math.PI*.5,DECK);
  else if(t<2.1){const p=jump(clamp((t-1.7)/.38),TK.x+bedS[2][0],TZ+.7,4.6,TZ+.2);put(SOL3,true,p[0],p[2],Math.PI,p[1]);}
  else{const k=smooth((t-2.1)/1.45),d=Math.hypot(4.2,9.6)*k;put(SOL3,true,lerp(4.6,8.9,k),lerp(TZ+.2,-4.7,k),Math.PI,0);SOL3.setWalk(d,smooth((t-2.1)/.3)*(1-smooth((t-3.25)/.3)));}
 }
 else if(t<9.0){
  // planted: gunner, loader, spotter
  const GP=GP1;
  put(SOL1,true,GP.x,GP.z+1.85,Math.PI,0);SOL1.grip[0]=V(GP.x+.26,1.3,GP.z+.62);SOL1.grip[1]=V(GP.x-.26,1.3,GP.z+.62);
  put(SOL2,true,GP.x+2.0,GP.z+1.3,Math.PI*1.15,0);SOL2.grip[1]=V(GP.x+.05,2.0,GP.z+.05);
  put(SOL3,true,GP.x-2.1,GP.z+1.5,Math.PI*.9,0);
 }
 else if(t<10.95){
  put(SOL1,true,TK.x+1.3,TZ+.9,Math.PI*.6,DECK);put(SOL2,true,TK.x+2.6,TZ-.9,Math.PI*.4,DECK);put(SOL3,false,0,0,0);
 }
 else if(t<15.6){
  // two gunners + loader
  put(SOL3,true,GP1.x,GP1.z+1.85,Math.PI,0);SOL3.grip[0]=V(GP1.x+.26,1.3,GP1.z+.62);
  const bang=t>=15.05&&t<15.6?Math.max(0,Math.sin((t-15.05)*Math.PI/.18)):0;
  SOL3.grip[1]=t>=14.95&&t<15.6?V(GP1.x-.2,1.78+.95*bang*(t<15.5?1:0),GP1.z+.1):V(GP1.x-.26,1.3,GP1.z+.62);
  put(SOL1,true,GP2.x,GP2.z+1.85,Math.PI,0,0);SOL1.grip[0]=V(GP2.x+.26,1.3,GP2.z+.62);SOL1.grip[1]=V(GP2.x-.26,1.3,GP2.z+.62);
  put(SOL2,t<15.6&&t>=11,GP2.x-3.0,GP2.z+1.7,Math.PI*.9,0);
 }
 else if(t<19.2){
  const bd=[[1.0,.9],[2.0,-.8],[3.0,.7]];
  SOLS.forEach((s,i)=>put(s,true,TK.x+bd[i][0]+1.5*i*0,TZ+bd[i][1],Math.PI*.5*(i%2?1:.5)-.3,DECK));
  SOL1.grip[1]=V(TK.x+1.2+.9,DECK+2.3,TZ+.9);
 }
 else if(t<25.3){
  put(SOL1,t<25.3,-21,2.2,.5);put(SOL2,t<25.3,-23,0.8,.7);put(SOL3,t<25.3,-19.2,3.4,.3);
 }
 else{
  const bd=[[3.0,.9],[1.8,-.8],[.7,.9]];
  SOLS.forEach((s,i)=>put(s,t<28.0,TK.x+bd[i][0],TZ+bd[i][1],Math.PI*.5,DECK+(t>=25.3?.0:0)));
 }
 // ---- officer
 if(t<9.0)put(OFF,false,0,0,0);
 else if(t<10.95)put(OFF,true,TK.x+1.0-.0,TZ-.1,Math.PI*.45,DECK+.04*Math.sin(f*1.7)*Math.min(1,TK.v/6));
 else if(t<13.1)put(OFF,true,-6.6,-1.0,.5,0);
 else if(t<15.6)put(OFF,true,-2.6,-2.4,Math.PI-.3,0);
 else if(t<19.2)put(OFF,true,TK.x+3.6,TZ,Math.PI*.55-.3,DECK);
 else if(t<25.3)put(OFF,true,-8.4,2.4,-.55,0);
 else put(OFF,t<28.0,TK.x+5.2,TZ+.6,Math.PI*.5,DECK);
 // ---- farmers
 {const w1=t>=5.8&&t<7.7,w2=t>=7.7&&t<9.5;
  const lw=(b:Bean,lx:number,y:number,lz:number)=>{const ry=b.root.rotation.y,p=b.root.position;return V(p.x+lx*Math.cos(ry)+lz*Math.sin(ry),y,p.z-lx*Math.sin(ry)+lz*Math.cos(ry));};
  const hands=(b:Bean,hi:number,ph:number)=>{const wv=Math.sin(t*10+ph),wv2=Math.sin(t*10+ph+1.6);b.grip[1]=lw(b,.8+.1*wv,3.7+.45*wv,.35);b.grip[0]=lw(b,-.85+.1*wv2,3.4+.5*wv2,.25);hatAt(hi,b.grip[1].clone().add(V(0,.12,0)),.2*wv);};
  if(w1){const hop=.12*Math.abs(Math.sin(t*10));put(HOST,true,-11.2,-5.0,.55,hop);hands(HOST,0,0);put(FARM2,true,-9.4,-5.3,.4,.1*Math.abs(Math.sin(t*10+1)));hands(FARM2,1,1.3);put(FARM3,true,-13.3,-5.1,.7,.1*Math.abs(Math.sin(t*10+2)));hands(FARM3,2,2.6);}
  else if(w2){put(HOST,true,-15.0,5.0,Math.PI*.5,0);const cl=(b:Bean,hi:number)=>{const p=lw(b,0,1.9,.62);b.grip[0]=p.clone().add(lw(b,-.1,0,0)).sub(b.root.position.clone().setY(0));b.grip[1]=p.clone().add(lw(b,.1,0,0)).sub(b.root.position.clone().setY(0));hatAt(hi,lw(b,0,1.62,.7),.3);};
   cl(HOST,0);put(FARM2,true,-14.2,3.2,Math.PI*.5,0);cl(FARM2,1);put(FARM3,true,-16.5,6.7,Math.PI*.5,.0);cl(FARM3,2);}
  else if(t>=28.0)put(HOST,true,0,3.2,0,0);
  else put(HOST,false,0,0,0);
  if(!(w1||w2)){put(FARM2,false,0,0,0);put(FARM3,false,0,0,0);}
  if(w2)put(SOL1,true,-11.3,5.0,-Math.PI*.5,0);
  if(w2){SOL1.grip[0]=null;}
 }
 // finale cast
 const fin=t>=28.0;put(SOLF,fin,-2.5,3.6,.3);EF.root.visible=fin;
 if(fin){const e=t-28.0;EF.set({x:2.9,z:3.5,yaw:-.2,dist:0,speed:0,neck:1,peck:0,headYaw:Math.min(.7,Math.max(-.3,.25*Math.sin(t*1.2)))+(t>=T(93)?.2*Math.sin((t-T(93))*9):0),headPitch:0,t,alert:t>=T(93)-.1?1:0,scale:.95});void e;}
 // ---- hero emu on the mound
 const hv=t>=23.4&&t<25.6;EH.root.visible=hv;MOUND.visible=hv;
 if(hv)EH.set({x:26,z:-.5,yaw:.1*Math.sin(t*.6),dist:0,speed:0,neck:1,peck:0,headYaw:.5*Math.sin(t*.9),headPitch:.1,t,alert:0,scale:1,y:.8});
 // ---- ammo crates
 CRG.position.set(t<19.1?-10.5:-22.6,0,t<19.1?-2.8:-2.6);CRG.rotation.y=t<19.1?0:.0;
 CRATES.forEach((c,i)=>{const ct=CRATE_T(i),u=clamp((t-ct)/.22);c.visible=(t>=ct&&t<16.4)||(t>=19.1&&t<25.3&&t>=ct);if(c.visible){const h=3.6*(1-u)*(1-u);c.position.set(CRATE_POS[i][0],CRATE_POS[i][1]+.0+h,CRATE_POS[i][2]);c.rotation.y=(i%3-1)*.06*(u<1?1:0);}});
 BAMMO.g.visible=t>=11.6&&t<16.4;if(BAMMO.g.visible){const k=out3((t-11.7)/.5);const n=Math.round(10000*k);const s=k>=.999?'10,000':n.toLocaleString('en-US');if(s!==lastAmmo){lastAmmo=s;BAMMO.redraw(drawNum(s,'BULLETS','#ffb347'));}BAMMO.g.scale.setScalar(Math.min(1.06,pop((t-11.6)/.3)));}
 BBIRD.g.visible=t>=15.5&&t<19.2;if(BBIRD.g.visible)BBIRD.g.scale.setScalar(Math.min(1.08,pop((t-15.5)/.25)));
 BTAL.g.visible=t>=19.1&&t<23.6;if(BTAL.g.visible){const a=Math.round(986*out3((t-T(60))/(T(63)-T(60)+.25))),b=Math.round(9860*out3((t-(T(66)-.02))/.85));const key2=a+'|'+b;if(key2!==lastTal){lastTal=key2;BTAL.redraw(drawTally(a,b));}BTAL.g.scale.setScalar(Math.min(1.06,pop((t-19.1)/.3)));}
 BTEN.g.visible=t>=23.4&&t<25.6;if(BTEN.g.visible){if(lastTen!=='x'){lastTen='x';BTEN.redraw(drawTen(true,true));}BTEN.g.scale.setScalar(Math.min(1.06,pop((t-23.4)/.3)));}
 // ---- bullets (10:1)
 BUL.forEach((b,i)=>{const t0=23.75+.16*i;const u=clamp((t-t0)/.22);b.visible=t>=t0&&t<25.6;if(b.visible){const row=i<4?0:i<7?1:i<9?2:3,idx=i<4?i:i<7?i-4:i<9?i-7:0,cnt=[4,3,2,1][row];
   const x=26+(idx-(cnt-1)/2)*.62,y=5.2+row*.6;const drop=9*(1-u)*(1-u);b.position.set(x,y+drop,-1.5);b.rotation.set(0,0,Math.PI/2*1+.0);b.scale.setScalar(Math.min(1.1,pop((t-t0)/.2)));}});
 // ---- signs
 BAN.visible=t>=28.0;BB.visible=t<28.0;
 {const pa=t>=T(91)?smooth((t-T(91))/.15)*(1-.0):0,pe=t>=T(93)?smooth((t-T(93))/.15):0;
  BARMY.g.visible=BEMU.g.visible=t>=27.9;
  const pk=(x:number)=>1+.14*Math.sin(clamp(x/.5)*Math.PI);
  BARMY.g.scale.setScalar(t>=28.0?Math.min(1.06,pop((t-28.0)/.3))*pk(t-T(91)):.01);BEMU.g.scale.setScalar(t>=28.0?Math.min(1.06,pop((t-28.0)/.3))*pk(t-T(93)):.01);
  (BARMY.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*pa*Math.exp(-(t-T(91))*1.5)+(t>T(91)?.35:0));(BEMU.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*pe*Math.exp(-(t-T(93))*1.5)+(t>T(93)?.35:0));}
 // ---- ammo-crate location banner dependency: nothing
}
// ---- brand probe (is each brand mark on screen, facing the lens, away from heads) + clearance guard
function probe(f:number){
 const res:any[]=[];const cp=camera.position;
 const test=(id:string,o:THREE.Object3D,w:number,h:number)=>{let vis=true;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis||!o.visible)return;o.updateWorldMatrix(true,false);
  const cs=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld));const n=V(0,0,1).transformDirection(o.matrixWorld);const c=cs[0].clone().add(cs[2]).multiplyScalar(.5);
  const facing=n.dot(cp.clone().sub(c))>0;const pr=cs.map(p=>p.clone().project(camera));if(pr.some(p=>p.z>1))return;
  const xs=pr.map(p=>(p.x+1)/2*W),ys=pr.map(p=>(1-p.y)/2*H);const x0=Math.max(0,Math.min(...xs)),x1=Math.min(W,Math.max(...xs)),y0=Math.max(0,Math.min(...ys)),y1=Math.min(H,Math.max(...ys));
  const full=(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys));const ar=Math.max(0,x1-x0)*Math.max(0,y1-y0);
  res.push({id,facing,frac:full>0?+(ar/full).toFixed(2):0,wpx:+(x1-x0).toFixed(0),cx:+((x0+x1)/2/W).toFixed(2),cy:+((y0+y1)/2/H).toFixed(2)});};
 brandSigns.forEach((p,i)=>{const m=p.children[0] as THREE.Mesh;test('sign'+i,m,(m.geometry as THREE.PlaneGeometry).parameters.width*.84,(m.geometry as THREE.PlaneGeometry).parameters.height*.66);});
 if(HOST.root.visible){const c=HOST.torso.localToWorld(V(0,.84*1.08,.3));const pr=c.clone().project(camera);const fw=V(0,0,1).transformDirection(HOST.root.matrixWorld);
  const p2=HOST.torso.localToWorld(V(.2,.84*1.08,.3)).project(camera);const wpx=Math.abs(p2.x-pr.x)*W/2*2;
  if(pr.z<1)res.push({id:'shirt',facing:fw.dot(cp.clone().sub(c))>0,frac:Math.abs(pr.x)<1&&Math.abs(pr.y)<1?1:0,wpx:+wpx.toFixed(0),cx:+((pr.x+1)/2).toFixed(2),cy:+((1-pr.y)/2).toFixed(2)});}
 // clearance: nearest emu body / bean / truck to the camera
 let clr=1e9,who='';
 for(const e of EM)if(e.root.visible){const p=e.root.position,d=Math.hypot(p.x-cp.x,p.y+2.6-cp.y,p.z-cp.z)-1.9;if(d<clr){clr=d;who='emu';}}
 for(const e of[EH,EF])if(e.root.visible){const p=e.root.position,d=Math.hypot(p.x-cp.x,p.y+2.6-cp.y,p.z-cp.z)-1.9;if(d<clr){clr=d;who='emuH';}}
 for(const b of BEANS)if(b.root.visible){const p=b.root.position,d=Math.hypot(p.x-cp.x,p.y+1.7-cp.y,p.z-cp.z)-.9;if(d<clr){clr=d;who=b.root.name;}}
 for(const [nm,o] of PROPS){let v=true;o.traverseAncestors(a=>{if(!a.visible)v=false;});if(!v||!o.visible)continue;bb.setFromObject(o);const d=bb.distanceToPoint(cp);if(d<clr){clr=d;who=nm;}}
 if(TRK.visible){const p=TRK.position,dx=Math.max(0,Math.abs(cp.x-p.x)-3.7),dy=Math.max(0,cp.y-3.3,0.2-cp.y),dz=Math.max(0,Math.abs(cp.z-p.z)-1.6);const d=Math.hypot(dx,dy,dz);if(d<clr){clr=d;who='truck';}}
 (window as any).contactDiagnostics={brand:res,clear:+clr.toFixed(2),who};brandLog[f]=res;
}
function renderWorld(f:number,draw=true){
 look(L_DAY);sky.apply();scene.environmentIntensity=.8;
 const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-6).add(V(0,16,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 place(f);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 FXs.update(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe(f);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
(window as any).brandLog=brandLog;
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
