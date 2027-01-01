import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop} from '../../engine/kit';
import {Bean,REST,v5,type CastOptions} from '../../engine/character';
import {POSES,act} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,sparks,fire,fxSet,hot} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryEnv,warmLibrary} from '../../templates/library/library';
import * as PR from './props';
import words0 from './audio/words.json';
// "5 Things India Gave The World": Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(33.4)+6;
const ENDS=new Set([6,7,8,21,22,23,36,37,39,48,49,51,63,64,66,80,83,92,96,100]);
const words=(words0 as any[]).map((w,i)=>({text:w.text+(ENDS.has(i)?'.':''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const out3=(x:number)=>1-Math.pow(1-clamp(x),3);
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.035,.14,.31,.58,.83,.95,1],sat:[1.14,1.24,1.12],tintS:[.016,-.004],tintM:[.004,.004],tintH:[-.006,.01],vig:[.08,.55]},bloom:.55});
const L_HALL={h:['#b6c4ff','#5a4a88'] as [string,string],hi:1.15,k:'#ffe2b8',ki:2.5,kp:[-6,16,9,0,0],r:'#7fdcff',ri:.6,env:.5,bg:'#150f33',lit:'#fff1d6',shade:'#a698e8',rimc:'#9fe4ff',dir:[.45,.62,.64]};
// ---- places
const PLC=['#ffc233','#22c58a','#35c6ff','#ff6a2a','#ff4f9a'];
const PL=[{x:2.2,z:-10},{x:-2.2,z:-19},{x:2.2,z:-28},{x:-2.2,z:-37},{x:2.2,z:-46}];
const PTOP=1.52;
const MODELS=['survival.workbench-anvil','survival.tool-hammer','nature.pot_large','nature.pot_small','citysub.building-type-a','citysub.building-type-c','citysub.building-type-d','citysub.building-type-e','citysub.building-type-h','nature.statue_head','furn.rugRound'];
await preloadLibrary([...MODELS,'qwantani_late_afternoon_puresky','Planks037B']);
const sky=await libraryEnv(scene,renderer,'qwantani_late_afternoon_puresky',{background:true,envIntensity:.4,rotation:2.4});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.25,bright:1.15,ink:'pass',...o});
const {std,bx,sph,cyl,lathe,cv,tex,rr}=PR;
const add=<T extends THREE.Object3D>(o:T,p:THREE.Object3D=scene)=>{p.add(o);return o;};
// ================= HALL =================
const HALL=new THREE.Group();scene.add(HALL);
{
 const checker=cv(512,512,(x,w,h)=>{x.fillStyle='#141f3e';x.fillRect(0,0,w,h);x.fillStyle='#1b2c52';x.fillRect(0,0,w/2,h/2);x.fillRect(w/2,h/2,w/2,h/2);x.strokeStyle='#2c4a7c';x.lineWidth=6;x.strokeRect(0,0,w,h);});
 const fm=new THREE.MeshStandardMaterial({map:tex(checker,[10,36]),roughness:.75,metalness:0});
 const fl=new THREE.Mesh(new THREE.PlaneGeometry(32,90),fm);fl.rotation.x=-Math.PI/2;fl.position.set(0,0,-26);fl.receiveShadow=true;fl.userData.noInk=true;HALL.add(fl);
 const rug=cv(256,512,(x,w,h)=>{x.fillStyle='#b8264a';x.fillRect(0,0,w,h);x.strokeStyle='#ffc233';x.lineWidth=14;x.strokeRect(10,0,w-20,h);x.lineWidth=5;x.strokeRect(34,0,w-68,h);x.fillStyle='#ffd978';for(let i=0;i<3;i++){const cy=h*(i+.5)/3;x.beginPath();x.moveTo(w/2,cy-70);x.lineTo(w/2+46,cy);x.lineTo(w/2,cy+70);x.lineTo(w/2-46,cy);x.closePath();x.fill();x.fillStyle='#24a8a0';x.beginPath();x.arc(w/2,cy,14,0,7);x.fill();x.fillStyle='#ffd978';}});
 const rg=new THREE.Mesh(new THREE.PlaneGeometry(5,64),new THREE.MeshStandardMaterial({map:tex(rug,[1,10]),roughness:.85}));rg.rotation.x=-Math.PI/2;rg.position.set(0,.02,-24);rg.receiveShadow=true;rg.userData.noInk=true;HALL.add(rg);
 const wallM=new THREE.MeshStandardMaterial({color:'#1b2f58',roughness:.9});
 for(const s of[-1,1]){const w=new THREE.Mesh(new THREE.PlaneGeometry(90,16),wallM);w.rotation.y=-s*Math.PI/2;w.position.set(s*16,8,-26);w.userData.noInk=true;HALL.add(w);}
 const bw=new THREE.Mesh(new THREE.PlaneGeometry(34,16),wallM);bw.position.set(0,8,-61);bw.userData.noInk=true;HALL.add(bw);
 const cl=new THREE.Mesh(new THREE.PlaneGeometry(34,92),new THREE.MeshStandardMaterial({color:'#1a1440',roughness:1}));cl.rotation.x=Math.PI/2;cl.position.set(0,17.5,-26);cl.userData.noInk=true;HALL.add(cl);
 const fw=new THREE.Mesh(new THREE.PlaneGeometry(34,16),wallM);fw.rotation.y=Math.PI;fw.position.set(0,8,12);fw.userData.noInk=true;HALL.add(fw);
 // colonnade
 const colM=new THREE.MeshStandardMaterial({color:'#f0dca8',roughness:.55,emissive:new THREE.Color('#6a5a30'),emissiveIntensity:.25});
 for(let i=0;i<8;i++)for(const s of[-1,1]){const z=4-i*9;if(s<0&&Math.abs(z+32)<2)continue;const g=new THREE.Group();g.position.set(s*13.6,0,z);
  g.add(lathe([[0,0],[.95,0],[.95,.35],[.6,.5],[.52,.7],[.52,8.4],[.7,8.7],[.95,9.2],[1.0,9.7],[0,9.7]],colM,20));
  const gr=new THREE.Mesh(new THREE.TorusGeometry(.7,.09,8,24),std('#ffc233',.3,.4,.4));gr.rotation.x=Math.PI/2;gr.position.y=8.9;g.add(gr);HALL.add(g);
  // tapestry between columns
  if(i<7){const tz=z-4.5;const tc=cv(256,640,(x,w,h)=>{const pals=[['#e8403a','#ffd23f'],['#1fa59a','#fff0c8'],['#8a3fb0','#ffb04a']][(i+(s>0?1:0))%3];x.fillStyle=pals[0];x.fillRect(0,0,w,h);x.fillStyle=pals[1];for(let k=0;k<4;k++){const cy=90+k*150;x.beginPath();x.arc(w/2,cy,46,0,7);x.fill();x.fillStyle=pals[0];x.beginPath();x.arc(w/2,cy,22,0,7);x.fill();x.fillStyle=pals[1];}x.fillRect(0,0,w,18);x.fillRect(0,h-18,w,18);});
   const tp=new THREE.Mesh(new THREE.PlaneGeometry(3.6,9),new THREE.MeshStandardMaterial({map:tex(tc),roughness:.9,emissive:new THREE.Color('#ffffff'),emissiveMap:tex(tc),emissiveIntensity:.35}));tp.rotation.y=-s*Math.PI/2;tp.position.set(s*15.85,7.2,tz);tp.userData.noInk=true;HALL.add(tp);}
 }
 // hanging lanterns
 const NL=70;const lam=new THREE.InstancedMesh(new THREE.SphereGeometry(.34,14,10),hot(3.2,1.8,.7),NL);lam.layers.set(3);const mm=new THREE.Matrix4();
 for(let i=0;i<NL;i++){const z=10-i*1.05,x0=((i*7)%11-5)*1.25+Math.sin(i)*.4,x=(x0<0?-1:1)*(5.2+Math.abs(x0)*.9),y=11+Math.sin(i*1.9)*1.3;mm.compose(new THREE.Vector3(x,y,z),new THREE.Quaternion(),new THREE.Vector3(1,1.25,1));lam.setMatrixAt(i,mm);
  const st=new THREE.Mesh(new THREE.CylinderGeometry(.015,.015,17.5-y,4),std('#e8c15a'));st.position.set(x,(17.5+y)/2,z);st.layers.set(3);HALL.add(st);}
 HALL.add(lam);
 // decorative pots + library statue heads near the colonnade
 for(let i=0;i<6;i++)for(const s of[-1,1]){if(s<0&&i===3)continue;M(i%2?'nature.pot_large':'nature.pot_small',{height:i%2?2.2:1.5,at:[s*(14.7-(i%3)*.4),0,2-i*10.5],parent:HALL,hue:i%2?'#e8a04a':'#2fb7a8',hueMix:.5});}
}
// ================= PLINTHS, GATES, BACKDROPS =================
type Pk={g:THREE.Group,pool:THREE.Mesh,disc:{mesh:THREE.Mesh,mat:THREE.MeshBasicMaterial},orb:THREE.Mesh,light:THREE.PointLight,beam:THREE.Mesh,item:THREE.Group};
const PK:Pk[]=[];
const backdropTex=[
 (x:CanvasRenderingContext2D,w:number,h:number)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#2a1c5e');g.addColorStop(1,'#101a4a');x.fillStyle=g;x.fillRect(0,0,w,h);x.fillStyle='#ffd978';for(let i=0;i<60;i++){x.beginPath();x.arc((i*97)%w,(i*57)%h,2+(i%4),0,7);x.fill();}x.strokeStyle='#ffc233';x.lineWidth=8;for(let k=1;k<4;k++){x.beginPath();x.arc(w/2,h*.45,k*68,0,7);x.stroke();}},
 (x:CanvasRenderingContext2D,w:number,h:number)=>{x.fillStyle='#0f5e4c';x.fillRect(0,0,w,h);x.fillStyle='#17806a';const s=64;for(let r=0;r<h/s;r++)for(let c=0;c<w/s;c++)if((r+c)%2===0)x.fillRect(c*s,r*s,s,s);x.strokeStyle='#ffe9a8';x.lineWidth=8;x.strokeRect(10,10,w-20,h-20);},
 (x:CanvasRenderingContext2D,w:number,h:number)=>{const g=x.createRadialGradient(w/2,h*.45,20,w/2,h*.45,w*.9);g.addColorStop(0,'#bff0ff');g.addColorStop(.5,'#35a6e8');g.addColorStop(1,'#123a7a');x.fillStyle=g;x.fillRect(0,0,w,h);x.strokeStyle='rgba(255,255,255,.35)';x.lineWidth=5;for(let i=0;i<24;i++){const a=i/24*Math.PI*2;x.beginPath();x.moveTo(w/2,h*.45);x.lineTo(w/2+Math.cos(a)*w,h*.45+Math.sin(a)*w);x.stroke();}},
 (x:CanvasRenderingContext2D,w:number,h:number)=>{const g=x.createLinearGradient(0,h,0,0);g.addColorStop(0,'#ff7a28');g.addColorStop(.45,'#a82a1a');g.addColorStop(1,'#3a1030');x.fillStyle=g;x.fillRect(0,0,w,h);x.fillStyle='rgba(255,210,120,.5)';for(let i=0;i<40;i++){x.beginPath();x.arc((i*131)%w,h-(i*83)%h,3+(i%5),0,7);x.fill();}},
 (x:CanvasRenderingContext2D,w:number,h:number)=>{x.fillStyle='#b8506a';x.fillRect(0,0,w,h);x.fillStyle='#ff8fb0';for(let r=0;r<10;r++)for(let c=0;c<6;c++){x.beginPath();x.arc(c*w/5+(r%2)*w/10,r*h/9,26,0,7);x.fill();}x.strokeStyle='#ffe0c8';x.lineWidth=8;x.strokeRect(10,10,w-20,h-20);},
];
for(let k=0;k<5;k++){
 const {x,z}=PL[k];const col=PLC[k];
 const p=PR.plinth(col,col);p.g.position.set(x,0,z);scene.add(p.g);
 // rib hoop running up both walls behind the plinth (no posts: nothing stands in the aisle)
 const gz=z-4;const side0=x>0?1:-1;const gm=std(col,.35,.2,.55);
 const hoop=new THREE.Mesh(new THREE.TorusGeometry(15.5,.45,12,64,Math.PI),gm);hoop.position.set(0,0,gz);scene.add(hoop);
 const cab=cyl(.03,.03,4.6,std('#e8c15a'),side0*3.1,14.8,gz+.5,scene);void cab;
 // backdrop panel on the plinth's side of the aisle
 const bc=cv(512,768,(x,w,h)=>{backdropTex[k](x,w,h);x.strokeStyle='#ffe9a8';x.lineWidth=16;x.strokeRect(8,8,w-16,h-16);x.strokeStyle=col;x.lineWidth=8;x.strokeRect(26,26,w-52,h-52);});const side=x>0?1:-1;
 const bp=new THREE.Mesh(new THREE.PlaneGeometry(5.2,6.8),new THREE.MeshStandardMaterial({map:tex(bc),roughness:.9,emissive:new THREE.Color('#ffffff'),emissiveMap:tex(bc),emissiveIntensity:.5}));bp.position.set(side*3.2,3.4,z-4.3);bp.userData.noInk=true;scene.add(bp);
 // hanging numeral disc
 const disc=PR.numeralDisc(k+1,col);disc.mesh.scale.setScalar(1.25);disc.mesh.position.set(side*3.1,11.4,gz+.5);scene.add(disc.mesh);
 const orb=new THREE.Mesh(new THREE.SphereGeometry(.6,24,16),hot(Math.min(5,new THREE.Color(col).r*5),Math.min(5,new THREE.Color(col).g*5),Math.min(5,new THREE.Color(col).b*5)));orb.layers.set(3);orb.position.set(x,3.2,z);scene.add(orb);
 const light=new THREE.PointLight(col,0,18,1.5);light.position.set(x,5.5,z+1.5);scene.add(light);
 const beam=new THREE.Mesh(new THREE.CylinderGeometry(.9,1.5,12,24,1,true),new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:.1,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,toneMapped:false}));beam.layers.set(3);beam.position.set(x,PTOP+6,z);scene.add(beam);
 const item=new THREE.Group();item.position.set(x,PTOP,z);scene.add(item);
 PK.push({g:p.g,pool:p.pool,disc,orb,light,beam,item});
}
// reveal times
const RV=[T(8),T(23),T(38),T(50),T(66)];
const START=[T(7),T(22),T(37),T(49),T(64)];
// ================= BRAND (middle third) =================
const brandPosters:THREE.Object3D[]=[];
{const p3=brandSign({w:3.6,h:2.23,style:'poster',bg:'#ffd23f',glow:1.08});p3.position.set(3.2,8.3,PL[2].z-4.1);scene.add(p3);brandPosters.push(p3);
 const pf=new THREE.Mesh(new THREE.BoxGeometry(3.8,2.43,.1),std('#20142a',.6));pf.position.set(3.2,8.3,PL[2].z-4.2);scene.add(pf);for(const s of[-1,1])cyl(.03,.03,8,std('#e8c15a'),3.2+s*1.5,13.5,PL[2].z-4.1,scene);}
// ================= ITEM 1: zero =================
const RING=PR.zeroRing();scene.add(RING.g);RING.g.visible=false;
const BALLS=PR.ballRow(5,'#35c6ff');scene.add(BALLS.g);BALLS.g.visible=false;
const CNT628=PR.counterPanel(3.6,1.6);scene.add(CNT628.mesh);CNT628.mesh.visible=false;
const SLATE=PR.chalkSlate();SLATE.g.position.set(-1.6,2.5,-11.0);SLATE.g.rotation.y=.5;SLATE.g.scale.setScalar(.62);scene.add(SLATE.g);SLATE.g.visible=false;
// ================= ITEM 2: chess =================
const BOARD=new THREE.Group();scene.add(BOARD);
{const wood=std('#7a4a26',.6);bx(4.6,.26,4.6,wood,0,.13,0,BOARD);
 const bt=cv(512,512,(x,w,h)=>{const s=w/8;for(let r=0;r<8;r++)for(let c=0;c<8;c++){x.fillStyle=(r+c)%2?'#1c6a52':'#f3e6c4';x.fillRect(c*s,r*s,s,s);}});
 const top=new THREE.Mesh(new THREE.PlaneGeometry(4.0,4.0),new THREE.MeshStandardMaterial({map:tex(bt),roughness:.45}));top.rotation.x=-Math.PI/2;top.position.y=.27;top.receiveShadow=true;BOARD.add(top);}
const CHESS=[PR.chessPawn(),PR.chessKnight(),PR.chessBishop(),PR.chessRook()];
CHESS.forEach((c,i)=>{c.position.set((i-1.5)*.95,.27,-1.3);c.scale.setScalar(1.15);BOARD.add(c);});
const ARMY=[PR.soldier(),PR.horse(),PR.elephant(),PR.chariot()];
const ARMY_T=[T(32),T(33),T(34),T(36)];
const ARMY_X=[-1.4,-.47,.47,1.4];
ARMY.forEach(a=>{scene.add(a);a.visible=false;});
const CHAT=PR.labelPlane('CHATURANGA',4.6,.95,'#d8282e');CHAT.visible=false;scene.add(CHAT);
BOARD.visible=false;
// ================= ITEM 3: eye =================
const EYE=PR.bigEye();EYE.g.position.set(PL[2].x,3.3,PL[2].z);scene.add(EYE.g);EYE.g.visible=false;
const WAND=PR.wand(1.6);scene.add(WAND.g);WAND.g.visible=false;
const CNT2000=PR.counterPanel(3.6,1.5);scene.add(CNT2000.mesh);CNT2000.mesh.visible=false;
// ================= ITEM 4: forge, blade, cart, bay =================
const FORGE=PR.forgeHouse();FORGE.g.position.set(PL[3].x,0,PL[3].z-3.5);scene.add(FORGE.g);
const WOOTZ=PR.labelPlane('WOOTZ STEEL',3.8,.9,'#ff6a2a');WOOTZ.position.set(PL[3].x,4.6,PL[3].z-3.5+1.3);WOOTZ.visible=false;scene.add(WOOTZ);
const ANVIL=M('survival.workbench-anvil',{height:1.1,at:[-1.55,PTOP,-36.5],parent:scene});
const HAMMER=M('survival.tool-hammer',{height:1.3,parent:scene});HAMMER.visible=false;
const INGOT=PR.ingot();INGOT.mesh.visible=false;scene.add(INGOT.mesh);
const BLADE=PR.bladeMesh();BLADE.g.visible=false;scene.add(BLADE.g);
const BLADE2=PR.bladeMesh();BLADE2.g.visible=false;scene.add(BLADE2.g);
const CART=PR.cartMesh();scene.add(CART);
const TRAIL:THREE.Mesh[]=[];for(let i=0;i<20;i++){const d=new THREE.Mesh(new THREE.SphereGeometry(.14,10,8),hot(3.6,2.6,.5));d.layers.set(3);d.visible=false;scene.add(d);TRAIL.push(d);}
const BAYX=-14.6,BAYZ=-35.2;
{const pnl=cv(512,512,(x,w,h)=>{x.fillStyle='#7a1830';x.fillRect(0,0,w,h);x.fillStyle='#b8305a';for(let r=0;r<8;r++)for(let c=0;c<8;c++)if((r+c)%2===0){x.beginPath();x.moveTo(c*64+32,r*64);x.lineTo(c*64+64,r*64+32);x.lineTo(c*64+32,r*64+64);x.lineTo(c*64,r*64+32);x.closePath();x.fill();}x.strokeStyle='#ffc233';x.lineWidth=10;x.strokeRect(8,8,w-16,h-16);});
 const bp=new THREE.Mesh(new THREE.PlaneGeometry(9,7.5),new THREE.MeshStandardMaterial({map:tex(pnl),roughness:.9,emissive:new THREE.Color('#fff'),emissiveMap:tex(pnl),emissiveIntensity:.4}));bp.rotation.y=Math.PI/2;bp.position.set(BAYX-.9,4,BAYZ);bp.userData.noInk=true;scene.add(bp);
 for(const s of[-1,1])cyl(.4,.4,8,std('#ff6a2a',.35,.2,.5),BAYX+.2,4,BAYZ+s*4.6,scene);
 const arc=new THREE.Mesh(new THREE.TorusGeometry(4.6,.3,12,40,Math.PI),std('#ff6a2a',.35,.2,.5));arc.rotation.y=Math.PI/2;arc.position.set(BAYX+.2,8,BAYZ);scene.add(arc);
 const stage2=new THREE.Mesh(new THREE.CylinderGeometry(3.4,3.6,.3,40),std('#1e1640',.9));stage2.position.set(BAYX+2.2,.15,BAYZ);scene.add(stage2);}
const RACK=PR.rackBlades();RACK.g.position.set(BAYX+1.4,0,BAYZ-2.9);RACK.g.rotation.y=.6;RACK.g.visible=false;scene.add(RACK.g);
RACK.arr.forEach((a,i)=>{const th=Math.PI/2+(i-1)*.5;a.rotation.set(0,0,th);a.position.set(Math.cos(th)*1.3,2.3+Math.sin(th)*1.3,0);});
const DAMA=PR.labelPlane('DAMASCUS',4.2,1.0,'#7a1830');DAMA.rotation.y=.7;DAMA.position.set(BAYX+.9,7.6,BAYZ-2.9);DAMA.visible=false;scene.add(DAMA);
{const pb=brandSign({w:2.6,h:1.6,style:'poster',bg:'#ffd23f',glow:1.08});pb.rotation.y=.7;pb.position.set(BAYX-.5,4.6,BAYZ+.8);scene.add(pb);brandPosters.push(pb);}
const fireFx=fire({at:F(T(49)),origin:[PL[3].x,.9,PL[3].z-2.2],area:[1.6,.4],height:2.0,light:0,seed:9});scene.add(fireFx.group);
// ================= ITEM 5: shell button + clay city =================
const SHELL=PR.shellMesh();scene.add(SHELL.g);SHELL.g.visible=false;
const BUTTON=PR.shellButton(.98,true);scene.add(BUTTON.g);BUTTON.g.visible=false;
const CNT5000=PR.counterPanel(3.4,1.4);scene.add(CNT5000.mesh);CNT5000.mesh.visible=false;
const CHISEL=PR.chisel();scene.add(CHISEL);CHISEL.visible=false;const MALLET=PR.mallet();scene.add(MALLET);MALLET.visible=false;
{const city=new THREE.Group();scene.add(city);
 const brick=cv(256,256,(x,w,h)=>{x.fillStyle='#c4683a';x.fillRect(0,0,w,h);x.strokeStyle='#8a3f20';x.lineWidth=5;for(let r=0;r<8;r++){const y=r*32;x.beginPath();x.moveTo(0,y);x.lineTo(w,y);x.stroke();for(let c=0;c<4;c++){const xx=c*64+(r%2?32:0);x.beginPath();x.moveTo(xx,y);x.lineTo(xx,y+32);x.stroke();}}});
 const bm=new THREE.MeshStandardMaterial({map:tex(brick,[2,2]),roughness:.9});
 const blocks:[number,number,number,number,number][]=[[-1,-55.5,5,4.5,3.4],[5.2,-56,4.4,6.4,3.4],[11,-53.5,4.2,3.8,3.4],[-7,-52,4,3.2,3],[9.5,-47.5,3.4,3.0,3],[-9,-46,3.8,4.2,3.6],[14,-57,5,5.5,3.4],[-13,-56,5,6,3.4],[2,-58,3.2,8.6,3],[6.5,-52.4,2.2,2.6,2.2]];
 blocks.forEach(([x,z,w,h,d],i)=>{const b=bx(w,h,d,bm,x,h/2,z,city);b.castShadow=true;bx(w+.4,.3,d+.4,std(i%2?'#e0a070':'#d98a58',.9),x,h+.15,z,city);
  // doorway + window slots
  bx(.9,1.7,.08,std('#2a1810',.9),x-w*.2,.85,z+d/2+.02,city);bx(.7,.7,.08,std('#2a1810',.9),x+w*.2,h*.62,z+d/2+.02,city);});
 // stepped granary + pots
 bx(5.5,1.3,3.6,bm,-4.6,.65,-50.2,city);bx(4.2,1.3,2.8,bm,-4.6,1.95,-50.2,city);bx(2.8,1.2,2,bm,-4.6,3.2,-50.2,city);
 for(let i=0;i<5;i++)M('nature.pot_large',{height:1.4+.2*(i%3),at:[4.4+i*1.2,0,-49.8+(i%2)*.7],parent:city,hue:'#d98a58',hueMix:.7});
 city.userData.city=true;}
// ================= BEANS =================
await Promise.resolve();
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HOSTSUIT='#ef5b3a';
const hostPaint=(c:CanvasRenderingContext2D,w:number,h:number)=>{const y=(v:number)=>h*(1-(v+.02)/1.12);c.strokeStyle='rgba(60,20,10,.45)';c.lineWidth=5;c.beginPath();c.moveTo(w/2,y(.68));c.lineTo(w/2,y(-.02));c.stroke();};
const HOST=bean({name:'host',suit:HOSTSUIT,paint:brandShirt(hostPaint,HOSTSUIT,{scale:1.2,y:.84}),hair:'slick',hairColor:'#2a1a14',seed:3});
const SCH=bean({name:'scholar',suit:'#e8c15a',headwear:'turban',hwColor:'#fffaf0',stache:'neat',stacheColor:'#2a1a14',seed:5});
const SUR=bean({name:'surgeon',suit:'#f4f4ec',dress:true,hair:'bun-small',hairColor:'#2a1a14',glasses:true,seed:7});
const SMI=bean({name:'smith',suit:'#7a4a2a',headwear:'bandana',hwColor:'#d8282e',stache:true,stacheColor:'#2a1a14',seed:9});
const CRA=bean({name:'craftsman',suit:'#d9893b',headwear:'flatcap',hwColor:'#8a5a34',seed:11});
const BEANS=[HOST,SCH,SUR,SMI,CRA];
// host shirt buttons: placed on the real torso surface (analytic lathe radius) so they sit on the chest
const BUT:THREE.Mesh[]=[],BUTG:THREE.Mesh[]=[];
{const TL=1.08;const zs=.76,low=-.02,Hh=1.1;const rad=(y:number)=>{const t=(y-low)/(Hh-low),n=t*2-1;return .405*.84*Math.sqrt(Math.max(0,1-Math.pow(Math.abs(n),2.5)))*(1-.34*t);};
 const pearl=cv(128,128,(x,w,h)=>{x.fillStyle='#fffaf2';x.beginPath();x.arc(w/2,h/2,w/2-2,0,7);x.fill();x.strokeStyle='#c9a0b0';x.lineWidth=8;x.beginPath();x.arc(w/2,h/2,w*.36,0,7);x.stroke();x.fillStyle='#4a2a3a';for(const [a,b] of [[-1,-1],[1,-1],[-1,1],[1,1]]){x.beginPath();x.arc(w/2+a*18,h/2+b*18,9,0,7);x.fill();}});
 const bm=new THREE.MeshStandardMaterial({map:tex(pearl),roughness:.3,emissive:new THREE.Color('#ffd8e8'),emissiveIntensity:.15});
 [.52,.40,.28].forEach((y,i)=>{const z=rad(y)*zs;const b=new THREE.Mesh(new THREE.CylinderGeometry(.062,.062,.03,24),[std('#fbe9ee',.3),bm,bm]);b.rotation.x=Math.PI/2;b.position.set(0,y*TL,z+.012);HOST.torso.add(b);BUT.push(b);
  const g=new THREE.Mesh(new THREE.CircleGeometry(.2,20),new THREE.MeshBasicMaterial({color:'#fff0a0',transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false}));g.position.set(0,y*TL,z+.05);g.layers.set(3);HOST.torso.add(g);BUTG.push(g);});}
// ================= effects =================
const sp=(at:number,o:P,dir:P,n=60,seed=3,col:[number,number,number]=[7,3.6,.9])=>sparks({at,origin:o,dir,count:n,spread:.9,speed:[3,10],life:[8,18],color:col,gravity:8,seed,stretch:.04});
const HITS=[17.9,18.2,18.5,18.8,19.05];
const ANV_S=V(-1.55,2.62,-36.5);
const FX_LIST:any[]=[
 flash({at:F(RV[0]),origin:[PL[0].x,3.2,PL[0].z],size:.75,frames:7}),
 flash({at:F(RV[1]),origin:[PL[1].x,3.2,PL[1].z],size:.75,frames:7}),
 flash({at:F(RV[2]),origin:[PL[2].x,3.3,PL[2].z],size:.75,frames:7}),
 flash({at:F(RV[3]),origin:[PL[3].x,3.3,PL[3].z],size:.75,frames:6}),
 flash({at:F(RV[4]),origin:[PL[4].x,3.2,PL[4].z],size:.75,frames:7}),
 flash({at:F(16.5),origin:[PL[2].x-.1,3.4,PL[2].z+1.4],size:.75,frames:7,color:[6,6,7]}),
 flash({at:F(HITS[4]+.03),origin:[ANV_S.x,3.2,ANV_S.z],size:.75,frames:7}),
 flash({at:F(T(62)),origin:[BAYX+1,3.8,BAYZ],size:.75,frames:7,color:[8,4,2]}),
 flash({at:F(T(78)),origin:[PL[4].x,2.9,PL[4].z+.4],size:.75,frames:7,color:[7,5,6]}),
 flash({at:F(T(11)-.55),origin:[PL[0].x,3.15,PL[0].z+.2],size:.75,frames:6}),
 flash({at:F(T(84)),origin:[0,2.85,-1.8],size:.55,frames:5,color:[7,6,3]}),
];
HITS.forEach((h,i)=>FX_LIST.push(sp(F(h),[ANV_S.x,2.7,ANV_S.z],[.4,.6,.8],70,10+i)));
ARMY_T.forEach((a,i)=>FX_LIST.push(dust({at:F(a),origin:[PL[1].x+ARMY_X[i],PTOP+.3,PL[1].z+1.0],count:10,size:[.1,.26],radius:.6,seed:20+i,ink:false})));
const CH_HITS=[25.0,25.3,25.6,25.9,26.2,26.5,26.8];
const CH_POS=V(1.45,2.75,-45.4);
CH_HITS.forEach((h,i)=>{FX_LIST.push(dust({at:F(h),origin:[CH_POS.x+.2,CH_POS.y,CH_POS.z],count:7,size:[.06,.16],radius:.5,seed:40+i,ink:false,colors:['#fff6ee','#f6dce6','#ffffff']}));FX_LIST.push(sp(F(h),[CH_POS.x,CH_POS.y,CH_POS.z],[-.5,.5,.6],26,60+i,[5,4.5,5]));});
const FXs=fxSet(...FX_LIST);scene.add(FXs.group);
// ================= acting =================
const S=F;
HOST.say({f:0,snap:true,face:'beam',pose:{...POSES.stand.pose,twist:.1,hy:-.25,lh:[-.85,.95,.45],rh:[.85,.95,.45],hipY:1.46}});
HOST.say({f:F(1.1),d:12,face:'grin',pose:{lh:[-.9,1.2,.3],rh:[.9,1.2,.3]}});
HOST.say({f:S(8.9),snap:true,face:'alert',pose:{...POSES.point.pose,twist:-.15,hy:.4}});
act(HOST,F(T(32)),'cheer',8,{face:'beam'});
HOST.say({f:S(12.2),d:10,face:'grin',pose:{...POSES.stand.pose,lh:[-.5,.9,.3],rh:[.5,.9,.3]}});
HOST.say({f:S(28.0),snap:true,face:'worry',pose:{...POSES.stand.pose,hp:.55,lean:.12,lh:[-.3,-.28,.06],rh:[.12,.74,.46],hipY:1.42}});
HOST.say({f:F(T(84)-.1),d:8,face:'shock',pose:{hp:.6,rh:[.2,.5,.5],lh:[-.3,-.28,.06]}});
HOST.say({f:F(29.9),d:10,face:'beam',pose:{hp:.25,rh:[.62,.55,.28],lh:[-.62,.55,.28]}});
HOST.say({f:S(30.55),snap:true,face:'think',pose:{...POSES.shrug.pose}});
HOST.say({f:F(31.2),d:6,face:'think',pose:{...POSES.shrug.pose,hr:-.2}});
HOST.say({f:S(31.88),snap:true,face:'grin',pose:{...POSES.stand.pose,lh:[-.45,.9,.2],rh:[.45,.9,.2]}});
act(HOST,F(T(98)-.05),'cheer',10,{face:'beam'});
SCH.say({f:0,snap:true,face:'content',pose:{...POSES.stand.pose,twist:.1}});
SCH.say({f:F(T(11)),d:8,face:'think',pose:{lean:.12,hp:.1}});
SCH.say({f:F(T(15)),d:8,face:'proud',pose:{lean:.08,hp:.05}});
SUR.say({f:0,snap:true,face:'alert',pose:{...POSES.stand.pose,twist:.1,hp:.1}});
SUR.say({f:F(T(46)),d:8,face:'beam',pose:{lean:-.06,hp:-.1}});
SMI.say({f:0,snap:true,face:'strain',pose:{...POSES.stand.pose,lean:.2,hp:.12}});
SMI.say({f:F(19.2),d:6,face:'grin',pose:{lean:.1}});
SMI.say({f:F(T(62)),d:8,face:'beam',pose:{lean:-.05}});
CRA.say({f:0,snap:true,face:'content',pose:{...POSES.stand.pose,lean:.14,hp:.12}});
CRA.say({f:F(T(78)-.1),d:8,face:'proud',pose:{lean:.05,hp:.05}});
BEANS.forEach(b=>{b.noBlinkUntil=END;});
// ================= cameras =================
const cam=(pos:P,look:P,fov=62,dof=1.8,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],look:P[],fov:[number,number],o:{dof?:number,roll?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.inOut)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(look,k),fov[0]+(fov[1]-fov[0])*k,o.dof??1.8,o.roll??0);}});
// cart motion (shared by the camera and the props)
const CART_T0=T(56),CART_T1=T(62)+.05,CART_X0=-5.2,CART_X1=-9.0,CART_Z=-34.2;
const cartX=(t:number)=>CART_X0+(CART_X1-CART_X0)*smooth(clamp((t-CART_T0)/(CART_T1-CART_T0)));
const CUT=[0,2.29,4.1,7.07,8.9,12.6,14.35,17.5,19.6,22.6,24.8,28.0,28.85,30.55,31.88].map(F);
const tr=(f:number)=>f/30;
const MOVES:Move[]=[
 shot(CUT[0],CUT[1],[[2.4,1.3,6.2],[1.0,3.0,1.6],[-0.6,5.4,-3.4]],[[-1.2,3.2,-0.4],[0,5.4,-14],[0.4,6.4,-34]],[64,70],{dof:2.2,e:(x:number)=>smooth(clamp((x-.18)/.82))}),
 shot(CUT[1],CUT[2],[[-6.6,1.3,-1.0],[-4.6,2.0,-2.4]],[[2.2,4.0,-10],[2.2,4.4,-10]],[64,60],{dof:2}),
 shot(CUT[2],CUT[3],[[0.8,2.5,-2.8],[2.8,3.2,-1.0]],[[-2.0,2.8,-11],[2.2,3.2,-10]],[58,56],{dof:2,e:(x:number)=>smooth(clamp((x-.48)/.4))+.03*x}),
 shot(CUT[3],CUT[4],[[-7.0,1.0,-13.4],[-3.0,2.0,-13.6]],[[-2.2,2.6,-19],[-2.2,3.1,-19]],[64,58],{dof:2}),
 shot(CUT[4],CUT[5],[[0.1,5.0,-12.8],[-1.6,5.4,-13.2],[-5.2,4.4,-13.8]],[[-2.2,2.2,-19],[-2.2,2.2,-19],[-2.2,2.4,-19]],[60,60],{dof:2.4}),
 shot(CUT[5],CUT[6],[[0.9,1.4,-19.6],[1.3,3.0,-20.4]],[[2.2,2.4,-28],[2.2,3.3,-28]],[64,58],{dof:2}),
 shot(CUT[6],CUT[7],[[0.8,3.4,-19.8],[1.5,3.6,-20.4],[2.6,3.9,-21.0]],[[1.0,3.3,-27.2],[1.6,3.8,-27.6],[2.4,4.9,-28]],[62,60],{dof:2}),
 shot(CUT[7],CUT[8],[[-3.8,1.7,-30.4],[-3.0,2.2,-31.6]],[[-1.9,2.9,-36.6],[-1.9,3.1,-36.6]],[66,62],{dof:2}),
 {a:CUT[8],b:CUT[9],blend:0,at(f){const t=tr(f),cx=cartX(t),k=smooth(clamp((t-21.1)/1.2));
   const p=lerp3([cx-1.5,2.4,-26.8],[-6.2,3.3,-29.6],k),l=lerp3([cx-1.6,1.9,CART_Z],[-12.6,3.1,-35.8],k);return cam(p,l,64,2.2);}},
 shot(CUT[9],CUT[10],[[4.4,1.0,-37.2],[3.6,2.5,-37.6],[2.9,4.4,-38.0]],[[2.2,2.4,-46],[2.2,3.0,-46],[2.2,4.8,-46]],[66,60],{dof:2}),
 shot(CUT[10],CUT[11],[[7.4,4.6,-38.5],[5.4,3.6,-40.8],[3.5,3.1,-41.2]],[[-1.0,3.2,-49.5],[1.6,3.0,-47],[1.7,2.8,-45.8]],[62,56],{dof:2.4}),
 shot(CUT[11],CUT[12],[[.7,2.0,3.2],[.5,2.2,2.6]],[[0,2.7,-2.2],[0,2.7,-2.2]],[60,58],{dof:2}),
 shot(CUT[12],CUT[13],[[.5,2.7,3.4],[.1,2.4,1.9]],[[0,2.5,-2.2],[0,2.2,-2.2]],[58,54],{dof:1.4,e:ease.inOut}),
 shot(CUT[13],CUT[14],[[.4,2.5,.2],[1.4,3.2,6.0]],[[0,2.6,-2.4],[0,3.4,-8]],[58,64],{dof:2}),
 shot(CUT[14],END,[[0,3.0,2.8],[0,5.0,6.5],[0,6.2,8.6]],[[0,4.2,-20],[0,4.6,-30],[0,5.0,-36]],[66,68],{dof:3}),
];
const cutFrames=CUT;
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots,'Montserrat');
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const bill=(o:THREE.Object3D,cx:number,cz:number)=>{o.rotation.y=Math.atan2(camera.position.x-cx,camera.position.z-cz);};
const put=(b:Bean,vis:boolean,x:number,z:number,ry:number)=>{b.root.visible=vis;if(vis){b.root.position.set(x,0,z);b.root.rotation.y=ry;}};
const loc=(b:Bean,lx:number,y:number,lz:number):THREE.Vector3=>{const ry=b.root.rotation.y,p=b.root.position;return V(p.x+lx*Math.cos(ry)+lz*Math.sin(ry),y,p.z-lx*Math.sin(ry)+lz*Math.cos(ry));};
const tmp=V(),up=V(0,1,0);
const orient=(o:THREE.Object3D,from:THREE.Vector3,to:THREE.Vector3)=>{const d=to.clone().sub(from);const L=d.length();o.position.copy(from);o.quaternion.setFromUnitVectors(up,d.normalize());return L;};
const swing=(t:number,hits:number[],lead=.28)=>{let n=1e9;for(const h of hits)if(h>=t-.001){n=h;break;}const dt=n-t;return n>1e8?.25:smooth(clamp(dt/lead));};
const brandLog:any={};
function place(f:number){
 const t=f/30;
 HALL.visible=true;
 // ---- plinths, orbs, numerals
 const hookT=[.12,.48,.82,1.18,1.55];
 for(let k=0;k<5;k++){const p=PK[k];const x=PL[k].x,z=PL[k].z;
  p.orb.visible=t<RV[k]+.02;const sh=1-smooth((t-(RV[k]-.18))/.18);p.orb.scale.setScalar(Math.max(.01,.55*(1+.1*Math.sin(f*.25+k))*sh+.001));p.orb.position.set(x,3.2+.12*Math.sin(f*.15+k),z);
  // numeral brightness
  let b=.55;const hk=t-hookT[k];if(hk>0)b=.55+.5*smooth(hk/.15)*(1-smooth((hk-.8)/.5))+.25*smooth(hk/.15);
  if(t>=START[k])b=Math.max(b,1.0+.25*Math.sin(f*.2+k));
  const fk=t-(31.95+.26*k);if(fk>0&&t<34)b=Math.max(b,2.7*(1-smooth(fk/.9))+1.2);
  p.disc.mat.color.setScalar(.35+b*.75);const pops=(hk>0&&hk<.5?.2*Math.sin(hk/.5*Math.PI):0)+(fk>0&&fk<.5?.28*Math.sin(fk/.5*Math.PI):0);p.disc.mesh.scale.setScalar(1.25*[1,1,1.12,1.3,1.5][k]*(1+pops));
  if(k===4&&t>=32.5){p.disc.mesh.position.set(-.9,10.5,PL[0].z+3.5);p.disc.mesh.scale.multiplyScalar(.9);}
  bill(p.disc.mesh,p.disc.mesh.position.x,z-3.5);
  p.light.intensity=18+40*smooth((t-START[k]+.2)/.4)*(1-.5*smooth((t-START[k]-6)/1))+(fk>0?30*Math.max(0,1-fk):0)+(hk>0&&hk<.6?35*Math.sin(hk/.6*Math.PI):0);
  (p.pool.material as THREE.MeshBasicMaterial).opacity=.35+.3*smooth((t-START[k])/.4)*(1-.4*smooth((t-START[k]-6)/1));
  (p.beam.material as THREE.MeshBasicMaterial).opacity=.08+.12*smooth(b-.5);
  void x;}
 // ---- 1 zero
 {const x=PL[0].x,z=PL[0].z;const rk=t-RV[0];RING.g.visible=rk>=0;
  if(rk>=0){const y=PTOP+1.1+(3.15-PTOP-1.1)*out3(rk/.55);RING.g.position.set(x,y,z);RING.g.scale.setScalar(Math.min(1.1,pop(rk/.45)));RING.g.rotation.y=out3(rk/.9)*Math.PI*2+.3*Math.sin(t*1.7);RING.g.rotation.x=.08*Math.sin(t*1.3);
   const pulse=Math.max(0,1-Math.abs(t-5.12)*5)+[0,1,2,3,4].reduce((s,i)=>s+Math.max(0,1-Math.abs(t-(6.4+.1*i))*7)*.5,0);(RING.glow.material as THREE.MeshBasicMaterial).color.setRGB(2.4+pulse*3,1.5+pulse*2,.3+pulse*1.5);RING.glow.scale.set(1+pulse*.12,1+pulse*.12,.35);}
  BALLS.g.visible=t>=4.8&&t<7.1;
  if(BALLS.g.visible){BALLS.g.position.set(x,PTOP+.55,z+.7);
   BALLS.balls.forEach((b,i)=>{const t0=4.85+i*.1;const home=V((i-2)*.78,0,0);let s=pop((t-t0)/.25);const ts=5.94+.12*i,ue=clamp((t-ts)/.5);
    const tgt=V(0,3.15-(PTOP+.55),-.7);const e=smooth(ue);b.position.copy(home).lerp(tgt,e);b.position.y+=Math.sin(e*Math.PI)*.9;s*=(1-smooth((ue-.55)/.45));b.scale.setScalar(Math.max(.001,s));b.visible=s>.01&&t>=t0;});}
  CNT628.mesh.visible=t>=T(10)&&t<7.05;
  if(CNT628.mesh.visible){const k=out3((t-T(10))/.6);CNT628.mesh.position.set(x,5.95,z+.4);CNT628.mesh.scale.setScalar(Math.min(1.08,pop((t-T(10))/.3)));bill(CNT628.mesh,x,z);CNT628.draw(String(Math.round(628*k)),'',PLC[0]);}
  SLATE.g.visible=t>=2.29&&t<7.07;
  if(SLATE.g.visible){const k1=smooth((t-T(12)+.1)/.7),k2=smooth((t-(T(14)+.2))/.7);SLATE.draw([{txt:'5 + 0 = 5',k:k1},{txt:'5 × 0 = 0',k:k2}]);}
 }
 // ---- 2 chess
 {const rk=t-RV[1];BOARD.visible=rk>=0;if(rk>=0){const x=PL[1].x,z=PL[1].z;BOARD.position.set(x,PTOP,z);BOARD.scale.setScalar(Math.max(.01,pop(rk/.5)));BOARD.rotation.y=(1-out3(rk/.8))*Math.PI*1.4;
   const pl=t>12.1&&t<12.7?Math.sin((t-12.1)/.6*Math.PI):0;CHESS.forEach((c,i)=>{c.scale.setScalar(1.15*(1+.18*pl));c.rotation.y=(i===1?.95:0)+pl*.8*(i%2?1:-1);});}
  ARMY.forEach((a,i)=>{const lt=ARMY_T[i],u=clamp((t-(lt-.3))/.3);a.visible=t>=lt-.3;if(a.visible){const h=4.5*Math.pow(1-u,2);const sq=t>lt?Math.exp(-(t-lt)*12)*Math.sin((t-lt)*30)*.22:0;
    a.position.set(PL[1].x+ARMY_X[i],PTOP+.27+h,PL[1].z+1.0);a.scale.set(1.15*(1+sq),1.15*(1-sq),1.15*(1+sq));a.rotation.y=(i===1?.95:.12*(i%2?1:-1))+(t>12.1?pl2(t,i):0);}});
  CHAT.visible=t>=T(27)&&t<12.6;if(CHAT.visible){CHAT.position.set(PL[1].x,6.9,PL[1].z-2.0);CHAT.scale.setScalar(.8*Math.min(1.08,pop((t-T(27))/.3)));bill(CHAT,PL[1].x,PL[1].z);}}
 // ---- 3 eye
 {const x=PL[2].x,z=PL[2].z;const rk=t-RV[2];EYE.g.visible=rk>=0;
  if(rk>=0){const blink=[13.9,15.2,16.9].reduce((s,b)=>s+Math.max(0,1-Math.abs(t-b)*9),0);EYE.g.position.set(x,3.35+.06*Math.sin(t*2),z);
   EYE.g.scale.set(Math.min(1.1,pop(rk/.5)),Math.min(1.1,pop(rk/.5))*(1-.7*Math.min(1,blink)),Math.min(1.1,pop(rk/.5)));
   const gx=t<14.3?.5*Math.sin(t*2.6):t<16.4?-.35:.0,gy=t<14.3?.18*Math.sin(t*3.4):-.02;EYE.ball.rotation.set(-gy,gx-.12,0);
   const clear=T(43)+.45;const cl=1-smooth((t-clear)/.5);EYE.cm.opacity=.92*cl;EYE.cloud.visible=cl>.01;
   EYE.puffs.forEach((p,i)=>{const u=clamp((t-clear-.05*i)/1.1);(p.material as THREE.MeshStandardMaterial).opacity=u>0?.85*(1-u)*Math.min(1,u*6):0;p.visible=u>0&&u<1;p.position.set(Math.sin(i*2.3)*.5*(.4+u),.1+u*2.3+Math.cos(i*1.7)*.15,.95+Math.cos(i*1.3)*.2);p.scale.setScalar(.6+u*.9);});
   const br=smooth((t-T(46))/.5);EYE.irisM.emissiveIntensity=.15+1.3*br;EYE.irisM.emissive.set(br>.1?'#6adaff':'#2a8fc8');}
  const sv=t>=14.35&&t<17.55;put(SUR,sv,x-2.7,z+1.95,2.0);
  WAND.g.visible=sv;
  if(sv){const hand=V(x-2.15,2.62,z+1.65);SUR.grip[1]=hand;
   const approach=smooth((t-14.4)/.5),touch=smooth((t-T(42))/.3)*(1-smooth((t-(T(43)+.5))/.4)),scoop=touch*.18*Math.sin((t-T(42))*9);
   const far=V(x-1.7,3.95,z+.5),near=V(x-.45+scoop*.4,3.3+scoop,z+1.28);const tip=far.clone().lerp(near,approach);
   const retreat=smooth((t-(T(43)+.6))/.35);tip.lerp(V(x-1.5,4.1,z+.7),retreat);
   const L=orient(WAND.g,hand,tip);WAND.g.scale.set(1,L/1.6,1);WAND.tip.scale.setScalar(1+.35*Math.sin(f*.6)*touch);(WAND.halo.material as THREE.MeshBasicMaterial).opacity=.2+.35*touch;}
  CNT2000.mesh.visible=t>=T(45)&&t<17.5;
  if(CNT2000.mesh.visible){const k=out3((t-T(45))/.7);CNT2000.mesh.position.set(x,6.0,z+.5);CNT2000.mesh.scale.setScalar(Math.min(1.08,pop((t-T(45))/.3)));bill(CNT2000.mesh,x,z);CNT2000.draw((k>=.995?'2000+':String(Math.round(2000*k))),'YEARS',PLC[2]);}}
 // ---- 4 steel
 {const x=PL[3].x,z=PL[3].z;const lab=t>=RV[3];WOOTZ.visible=lab&&t<22.6;if(WOOTZ.visible){WOOTZ.scale.setScalar(Math.min(1.08,pop((t-RV[3])/.3)));}
  const sv=t>=17.5&&t<22.6;
  const nh=HITS.filter(h=>t>=h).length;
  const smithWalk=t>=19.6;
  // smith: forge pose, then pulls the cart
  if(sv){if(!smithWalk){put(SMI,true,-.5,-35.75,-2.15);SMI.setWalk(0,0);}
   else{const cx=cartX(t);const dist=Math.abs(cx-CART_X0);const wk=smooth((t-CART_T0)/.25)*(1-smooth((t-(CART_T1-.15))/.3));put(SMI,true,cx-3.2,CART_Z,-Math.PI/2);SMI.setWalk(dist*1.0,wk);}
   SMI.grip[0]=null;SMI.grip[1]=null;
   if(!smithWalk){const hand=V(-.6,3.2+1.1*swing(t,HITS)*0.0,-35.4);
    const sw=swing(t,HITS);const handDown=V(-.85,3.1,-35.9),handUp=V(-.6,3.35,-35.5);const hnd=handDown.clone().lerp(handUp,sw);SMI.grip[1]=hnd;void hand;
    const dDown=ANV_S.clone().sub(handDown).normalize(),dUp=V(-.15,.9,-.35).normalize();const d=dDown.clone().lerp(dUp,sw).normalize();
    HAMMER.visible=true;HAMMER.position.copy(hnd);HAMMER.quaternion.setFromUnitVectors(up,d.clone().negate().multiplyScalar(-1));HAMMER.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(V(1,0,0),0));
    HAMMER.position.copy(hnd).addScaledVector(d,-.05);}
   else HAMMER.visible=false;}
  else{HAMMER.visible=false;put(SMI,false,0,0,0);}
  // ingot morph, blade
  INGOT.mesh.visible=t>=RV[3]&&t<HITS[4]+.03;if(INGOT.mesh.visible){INGOT.mesh.position.set(ANV_S.x,ANV_S.y+.17,ANV_S.z);INGOT.mesh.scale.set(1+.14*nh,1-.12*nh,1-.08*nh);INGOT.mat.color.setRGB(4-.35*nh,1.7-.2*nh,.3);}
  const bt=t-(HITS[4]+.03);BLADE.g.visible=bt>=0&&t<22.7;
  if(BLADE.g.visible){const fly=smooth((t-19.45)/.35);const cx=cartX(t);
   const hover=V(ANV_S.x,3.6+.2*Math.sin(t*3),ANV_S.z),onCart=V(cx,1.55,CART_Z+.05);const pos=hover.clone().lerp(onCart,fly);pos.y+=Math.sin(fly*Math.PI)*.8;
   BLADE.g.position.copy(pos);BLADE.g.scale.setScalar((.8+.18*fly)*Math.min(1.1,pop(bt/.35)));BLADE.g.rotation.set(0,fly>0?0:t*3,0);BLADE.g.rotation.z=(1-fly)*.4;BLADE.g.rotation.y=(1-fly)*(t*2.5)+fly*0;
   (BLADE.gleam.material as THREE.MeshBasicMaterial).color.setScalar(1.5+2.5*Math.max(0,Math.sin(t*9)));}
  CART.visible=t>=17.5;{const cx=cartX(t);CART.position.set(cx,0,CART_Z);const wr=-(cx-CART_X0)/.5;(CART as any).w0.rotation.z=wr;(CART as any).w1.rotation.z=wr;}
  TRAIL.forEach((d,i)=>{const dx=CART_X0-1.2-i*.34;const tt=CART_T0-.2+i*.06;d.visible=t>=tt&&t<22.6;if(d.visible){d.position.set(dx,.12,CART_Z);d.scale.setScalar(.7+.3*Math.sin(f*.3+i));}});
  RACK.g.visible=t>=T(62)-.05&&t<22.7;if(RACK.g.visible){RACK.g.scale.setScalar(Math.min(1.7,1.6*pop((t-T(62)+.05)/.4)));}
  DAMA.visible=t>=T(62)&&t<22.7;if(DAMA.visible)DAMA.scale.setScalar(Math.min(1.08,pop((t-T(62))/.3)));
  BLADE2.g.visible=t>=22.0;if(BLADE2.g.visible){BLADE2.g.position.set(x,3.7+.15*Math.sin(t*2),z);BLADE2.g.scale.setScalar(.62*Math.min(1.1,pop((t-22.0)/.4)));BLADE2.g.rotation.set(0,t*1.2,.5);}}
 // ---- 5 button
 {const x=PL[4].x,z=PL[4].z;const sv=t>=22.6&&t<28.0;put(CRA,sv,.3,-44.5,2.17);
  const rk=t-RV[4];const carved=clamp((t-25.0)/(T(78)-25.0));
  SHELL.g.visible=rk>=0&&t<T(78);
  const sc=V(x-.17,2.75,z+.3);
  if(SHELL.g.visible){SHELL.g.position.set(sc.x,sc.y,sc.z);SHELL.g.scale.setScalar(Math.min(1.08,pop(rk/.4))*(1-.35*carved));SHELL.g.rotation.set(0,-.5+.12*Math.sin(t*2.1),.05*Math.sin(t*3.3));}
  const bk=t-T(78);BUTTON.g.visible=bk>=0;if(BUTTON.g.visible){BUTTON.g.position.set(sc.x,sc.y+.05+.05*Math.sin(t*2.2),sc.z);BUTTON.g.scale.setScalar(Math.min(1.1,pop(bk/.4)));BUTTON.g.rotation.set(0,Math.PI*.12+t*1.5*(1-out3(bk/1.2))+Math.sin(t*1.2)*.25,0);}
  CNT5000.mesh.visible=t>=T(67)&&t<25.6;
  if(CNT5000.mesh.visible){const k=out3((t-T(67))/.8);CNT5000.mesh.position.set(x,6.2,z+.4);CNT5000.mesh.scale.setScalar(Math.min(1.08,pop((t-T(67))/.3)));bill(CNT5000.mesh,x,z);CNT5000.draw(String(Math.round(5000*k)),'YEARS',PLC[4]);}
  CHISEL.visible=MALLET.visible=sv;
  if(sv){const lh=loc(CRA,-.2,2.62,.8),C=loc(CRA,-.1,2.74,1.5);CRA.grip[0]=lh;
   const dir=C.clone().sub(lh);const dl=dir.length();dir.normalize();CHISEL.position.copy(C);CHISEL.quaternion.setFromUnitVectors(up,dir.clone().negate());CHISEL.scale.setScalar(1);void dl;
   const topC=C.clone().addScaledVector(dir,-.78);const sw=swing(t,CH_HITS,.26);
   const rh=loc(CRA,.22,3.0+.28*sw,.55);CRA.grip[1]=rh;const headT=topC.clone().add(V(0,.2+.7*sw,-.05*sw));const md=headT.clone().sub(rh);const L=md.length();md.normalize();MALLET.position.copy(rh);MALLET.quaternion.setFromUnitVectors(up,md);MALLET.scale.set(1,Math.max(.4,L/.95),1);}
  else{CRA.grip[0]=null;CRA.grip[1]=null;}}
 // ---- host + shirt buttons
 const hv=t<2.29||(t>=8.9&&t<12.6)||t>=28.0;
 if(t<2.29)put(HOST,true,-3.2,-0.5,.8);
 else if(t>=8.9&&t<12.6)put(HOST,true,-5.6,-20.8,.9);
 else if(t>=28.0&&t<31.88)put(HOST,true,0,-2.2,0);
 else if(t>=31.88)put(HOST,true,0,-2.2,Math.PI);
 else put(HOST,false,0,0,0);
 void hv;
 if(NOCAPS){CNT628.mesh.visible=CNT2000.mesh.visible=CNT5000.mesh.visible=false;}
 BUT.forEach((b,i)=>{const t0=[T(86),T(87)+.1,T(89)+.1][i];const k=t-t0;b.scale.setScalar(k>0?1+.55*Math.sin(clamp(k/.5)*Math.PI)*(k<.5?1:0)+.0:1);
  const gm=BUTG[i].material as THREE.MeshBasicMaterial;const glow=k>0?Math.max(.0,1-Math.abs(k-.15)/.6)+(t>T(91)?.4+.2*Math.sin(f*.4+i):0):0;gm.opacity=Math.min(.95,glow);BUTG[i].scale.setScalar(1+.8*glow);bill(BUTG[i],0,0);});
 SCH.root.visible=false;
 put(SCH,t>=2.29&&t<7.07,-2.77,-9.51,2.68);
 if(SCH.root.visible){const k1=smooth((t-T(12)+.1)/.7),k2=smooth((t-(T(14)+.2))/.7);const s=SLATE.g;const r=s.rotation.y;const xl=V(Math.cos(r),0,-Math.sin(r)),n=V(Math.sin(r),0,Math.cos(r));
  const wr=(k:number,y:number)=>s.position.clone().addScaledVector(xl,-1.0+1.1*k).addScaledVector(n,.1).add(V(0,y*.62+Math.sin(t*14)*.03,0));
  const line=t<T(14)+.2?0:1;SCH.grip[1]=line?wr(k2,-.375):wr(k1,.64);}
}
const pl2=(t:number,i:number)=>.25*Math.sin((t-12.1)*14+i);
// ---- brand probe (is each brand mark on screen, facing the lens, away from heads)
function probe(f:number){
 const res:any[]=[];const cp=camera.position;
 const test=(id:string,o:THREE.Object3D,w:number,h:number)=>{if(!o.visible)return;let vis=true;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;o.updateWorldMatrix(true,false);
  const cs=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld));const n=V(0,0,1).transformDirection(o.matrixWorld);const c=cs[0].clone().add(cs[2]).multiplyScalar(.5);
  const facing=n.dot(cp.clone().sub(c))>0;const pr=cs.map(p=>p.clone().project(camera));if(pr.some(p=>p.z>1))return;
  const xs=pr.map(p=>(p.x+1)/2*W),ys=pr.map(p=>(1-p.y)/2*H);const x0=Math.max(0,Math.min(...xs)),x1=Math.min(W,Math.max(...xs)),y0=Math.max(0,Math.min(...ys)),y1=Math.min(H,Math.max(...ys));
  const full=(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys));const ar=Math.max(0,x1-x0)*Math.max(0,y1-y0);
  res.push({id,facing,frac:full>0?+(ar/full).toFixed(2):0,wpx:+(x1-x0).toFixed(0),cx:+((x0+x1)/2/W).toFixed(2),cy:+((y0+y1)/2/H).toFixed(2)});};
 brandPosters.forEach((p,i)=>{const m=p.children[0] as THREE.Mesh;test('sign'+i,m,(m.geometry as THREE.PlaneGeometry).parameters.width,(m.geometry as THREE.PlaneGeometry).parameters.height);});
 if(HOST.root.visible){const c=HOST.torso.localToWorld(V(0,.84*1.08,.3));const pr=c.clone().project(camera);const fw=V(0,0,1).transformDirection(HOST.root.matrixWorld);
  const p2=HOST.torso.localToWorld(V(.2,.84*1.08,.3)).project(camera);const wpx=Math.abs(p2.x-pr.x)*W/2*2;
  if(pr.z<1)res.push({id:'shirt',facing:fw.dot(cp.clone().sub(c))>0,frac:Math.abs(pr.x)<1&&Math.abs(pr.y)<1?1:0,wpx:+wpx.toFixed(0),cx:+((pr.x+1)/2).toFixed(2),cy:+((1-pr.y)/2).toFixed(2)});}
 (window as any).contactDiagnostics={brand:res};brandLog[f]=res;
}
function renderWorld(f:number,draw=true){
 look(L_HALL);sky.apply();scene.background=new THREE.Color('#150f33');scene.environmentIntensity=.42;
 place(f);
 const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 key.position.set(c.look.x-6,16,c.look.z+9);key.target.position.set(c.look.x,0,c.look.z);
 // billboards that depend on the camera (positions set in place() use the camera of the previous frame, so refresh here)
 PK.forEach((p,k)=>bill(p.disc.mesh,p.disc.mesh.position.x,PL[k].z-3.5));
 FXs.update(f);fireFx.update(f);for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe(f);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
(window as any).brandLog=brandLog;
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
