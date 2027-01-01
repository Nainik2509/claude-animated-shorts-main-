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
import toks from './audio/tokens.json';
// "A Scary Bridge Made Men Call Her. Why?" Doodle Story Tales short. Every value is a pure function of the frame number f.
// ORIGINAL stylised world: a generic rope footbridge over a canyon at sunset, a low solid bridge, a coaster. No logos, flags, maps or real branding.
// Axes (rope bridge): x runs along the bridge (west cliff x<-27, east cliff x>27), z across the deck, y up.
const F=(s:number)=>Math.round(s*30);
const END=F(41.7);
const words=(words0 as any[]).map((w,i)=>({text:(toks as string[])[i],start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;
const TE=(i:number)=>Math.round(((words0 as any)[i].end as number)*30)/30;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
// ---- word anchors (audio/words-tight.json)
const S2=T(13),S3=T(17),S4=T(23),T450=T(29),S5=T(34),S6=T(39),S7=T(46),S8=T(49),T_TALK=T(54),S9=T(59),T_TWO=T(65),T_SIX=T(67),S10=T(73),T_NINE=T(77),T_EIGHT=T(79),
 S11=T(80),T_FEAR=T(82),S12=T(86),T_HER=T(90),S13=T(92),T_MIS=T(95),T_OF=T(96),S14=T(98),T_CHOSE=T(100),S15=T(106),T_NOGAP=T(114),S16=T(115),T_STATS=T(120),S17=T(122),T_POT=T(128),S18=T(130),T_BORROW=T(135),S19=T(138),T_HALF=T(9);
const std=PR.std,bx=PR.bx;
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});
const rbx=(w:number,h:number,d:number,r:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,3,Math.min(r,w*.45,h*.45,d*.45)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
const cylm=(r:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=14,r2?:number)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r2??r,r,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.62,fg,'#14101c',900,.09);},{frame:'#2a1a12'});return b;}
function label2(l1:string,l2:string,bg:string,w:number,h:number,fg='#ffffff',c2='#ffd23f',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,l1,W_/2,H_*.3,W_*.88,H_*.34,fg,'#14101c',900,.09);PR.fitText(c,l2,W_/2,H_*.72,W_*.88,H_*.38,c2,'#14101c',900,.09);},{frame:'#2a1a12'});return b;}
const onTop=(g:THREE.Object3D)=>{g.traverse(o=>{const m=(o as THREE.Mesh).material as any;if(m){for(const mm of Array.isArray(m)?m:[m]){mm.depthTest=false;mm.transparent=true;}(o as any).renderOrder=40;}});};
const dyn=(w:number,h:number,fn:(v:number)=>(c:CanvasRenderingContext2D,W_:number,H_:number)=>void,px=1024)=>{const b=PR.board(w,h,fn(0),{frame:'#2a1a12',px});let k=-99;return {...b,upd:(v:number)=>{if(v!==k){k=v;b.redraw(fn(v));}}};};

// ---------------- rope bridge model ----------------
const BL=27,NPL=56,HWD=2.5,SAG=1.7,SWF=.55,DX=2*BL/(NPL-1);
const deckBase=(x:number)=>-SAG*(1-(x/BL)*(x/BL));
const shp=(x:number)=>Math.cos(Math.PI/2*x/BL);
const SHOT_AMP:Record<number,[number,number,number]>={}; // per shot: [lateral, vertical, roll]
let AMP:[number,number,number]=[1,.3,.08];
const deckPt=(x:number,t:number)=>{const s=shp(x),ph=2*Math.PI*SWF*t;return {y:deckBase(x)+AMP[1]*s*Math.sin(ph*2+x*.18),z:AMP[0]*s*Math.sin(ph),roll:AMP[2]*s*Math.cos(ph+.4)};};

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.12,.28,.54,.8,.94,1],sat:[1.22,1.3,1.16],tintS:[.014,-.008],tintM:[.006,.004],tintH:[-.002,.008],vig:[.06,.4]},bloom:.42,ink:{widthNear:6.0,widthFar:3.6,distNear:7,distFar:70}});
camera.far=900;camera.updateProjectionMatrix();
// sunset: warm key from the camera side, violet shadows (complementary), orange rim
const L_SUN={h:['#ffe9d6','#7a62c8'] as [string,string],hi:1.0,k:'#ffc58a',ki:2.2,kp:[-6,12,12,0,0] as number[],r:'#ffa860',ri:.9,env:.8,bg:'#ffb070',lit:'#fff3e6',shade:'#8066c8',rimc:'#ffb070',dir:[.3,.6,.7]};
// ================= SKY, SUN, MOUNTAINS (follow the camera) =================
const BACK=new THREE.Group();scene.add(BACK);
const skyTex=PR.tex(PR.cv(16,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#3c2a94');g.addColorStop(.3,'#b13fa0');g.addColorStop(.5,'#ff6f6a');g.addColorStop(.66,'#ffa24e');g.addColorStop(.8,'#ffd776');g.addColorStop(.9,'#ffe7a8');g.addColorStop(1,'#ffe7a8');c.fillStyle=g;c.fillRect(0,0,w,h);}),[1,1]);
const DOME=new THREE.Mesh(new THREE.SphereGeometry(700,24,32),new THREE.MeshBasicMaterial({map:skyTex,side:THREE.BackSide,toneMapped:false,depthWrite:false,fog:false}));noInk(DOME);DOME.renderOrder=-10;BACK.add(DOME);
const SUN=noInk(new THREE.Mesh(new THREE.CircleGeometry(36,40),flat('#fff2b0',2.6)));(SUN.material as any).fog=false;SUN.position.set(60,118,-560);SUN.lookAt(0,0,0);BACK.add(SUN);
const glowTex=PR.tex(PR.cv(256,256,(c)=>{const g=c.createRadialGradient(128,128,4,128,128,126);g.addColorStop(0,'rgba(255,214,120,1)');g.addColorStop(.35,'rgba(255,170,70,.45)');g.addColorStop(1,'rgba(255,150,60,0)');c.fillStyle=g;c.fillRect(0,0,256,256);}));
const GLOW=noInk(new THREE.Mesh(new THREE.PlaneGeometry(430,430),new THREE.MeshBasicMaterial({map:glowTex,transparent:true,opacity:.8,depthWrite:false,toneMapped:false,fog:false,blending:THREE.AdditiveBlending})));GLOW.position.set(60,118,-555);GLOW.lookAt(0,0,0);BACK.add(GLOW);
const ridge=(seed:number,col0:string,col1:string,amp:number,base:number)=>{const cv=PR.cv(2048,256,(c,w,h)=>{const g=c.createLinearGradient(0,h*.1,0,h);g.addColorStop(0,col0);g.addColorStop(1,col1);c.fillStyle=g;c.beginPath();c.moveTo(0,h);for(let x=0;x<=w;x+=8){const u=x/w*Math.PI*2;const y=base-amp*(.5+.5*Math.sin(u*3+seed)*.5+.25*Math.sin(u*7+seed*2)+.15*Math.sin(u*17+seed*5)+.1*Math.sin(u*31+seed*7));c.lineTo(x,y*h);}c.lineTo(w,h);c.closePath();c.fill();});return cv;};
[[330,0,'#f58aa6','#d0649c',.32,.8],[290,1.7,'#c25aa4','#8a449e',.34,.84],[250,3.1,'#8a449e','#53348a',.3,.89]].forEach(([R,sd,c0,c1,a,b])=>{const t=PR.tex(ridge(sd as number,c0 as string,c1 as string,a as number,b as number),[1,1]);t.wrapS=THREE.ClampToEdgeWrapping;
 const m=noInk(new THREE.Mesh(new THREE.CylinderGeometry(R as number,R as number,120,48,1,true),new THREE.MeshBasicMaterial({map:t,transparent:true,side:THREE.BackSide,depthWrite:false,toneMapped:false,fog:false})));m.position.y=30;BACK.add(m);});
// clouds
const cloudTex=PR.tex(PR.cv(256,96,(c,w,h)=>{c.fillStyle='#ffd0a0';for(let i=0;i<7;i++){c.globalAlpha=.8;c.beginPath();c.ellipse(w*(.2+i*.1),h*(.55+.1*Math.sin(i*2)),28+rnd(i)*26,12+rnd(i+3)*10,0,0,7);c.fill();}}));
for(let i=0;i<10;i++){const m=noInk(new THREE.Mesh(new THREE.PlaneGeometry(110+rnd(i)*60,36),new THREE.MeshBasicMaterial({map:cloudTex,transparent:true,opacity:.75,depthWrite:false,toneMapped:false,fog:false})));const a=-1.3+i*.26;m.position.set(Math.sin(a)*480,95+rnd(i+2)*55,-Math.cos(a)*480);m.lookAt(0,60,0);BACK.add(m);}
scene.fog=new THREE.Fog('#ff9c70',150,620);
// ================= TERRAIN: canyon, cliffs, river =================
const rockTex=PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#9a5878';c.fillRect(0,0,w,h);for(let i=0;i<14;i++){c.fillStyle=['rgba(120,60,100,.55)','rgba(200,120,130,.35)','rgba(90,50,100,.5)'][i%3];c.fillRect(0,rnd(i+3)*h,w,8+rnd(i+4)*26);}}),[14,2]);
const rockMat=std('#8a4a70',.95);const strataMat=new THREE.MeshStandardMaterial({color:'#ffffff',map:rockTex,roughness:.95});
const grassMat=std('#79b13a',.9),grass2=std('#5e9a34',.9);
for(const s of[-1,1]){ // the two canyon banks of the rope bridge (cliffs end at x=+-27, deck is at y=0)
 rbx(90,70,400,.8,rockMat,s*(BL+45),-35,0,scene);
 const top=rbx(90.4,.8,400.4,.3,grassMat,s*(BL+45),.1,0,scene);void top;
 rbx(70,.6,170,.3,grass2,s*(BL+35),.55,-6,scene);
 const face=new THREE.Mesh(new THREE.PlaneGeometry(400,70),strataMat);face.rotation.y=-s*Math.PI/2;face.position.set(s*(BL-.06),-35,0);face.receiveShadow=true;scene.add(face);}
const RIVER=new THREE.Mesh(new THREE.PlaneGeometry(500,700),new THREE.MeshStandardMaterial({color:'#17b0c4',roughness:.4,emissive:'#0b6f88',emissiveIntensity:.5}));RIVER.rotation.x=-Math.PI/2;RIVER.position.set(0,-58,0);RIVER.userData.noInk=true;scene.add(RIVER);
const rapids=new THREE.Mesh(new THREE.PlaneGeometry(20,700),new THREE.MeshBasicMaterial({map:PR.tex(PR.cv(64,512,(c,w,h)=>{c.fillStyle='rgba(255,255,255,0)';c.clearRect(0,0,w,h);c.fillStyle='rgba(255,255,255,.7)';for(let i=0;i<46;i++){c.beginPath();c.ellipse(8+rnd(i)*48,rnd(i+2)*h,3+rnd(i+3)*10,10+rnd(i+4)*30,0,0,7);c.fill();}}),[1,3]),transparent:true,toneMapped:false,depthWrite:false}));rapids.rotation.x=-Math.PI/2;rapids.position.set(0,-57.8,0);noInk(rapids);scene.add(rapids);
const pine=(x:number,z:number,y:number,s:number,p:THREE.Object3D=scene)=>{const g=new THREE.Group();cylm(.35,2,std('#6a3a2a',.9),0,1,0,g,8);const cols=['#1b8a6a','#157a62','#22966e'];for(let k=0;k<3;k++){const c=new THREE.Mesh(new THREE.ConeGeometry(2.6-k*.6,3.4,10),std(cols[(x*7|0)%3&3?0:1],.8,0,.05));c.position.y=3.4+k*2.1;c.castShadow=true;g.add(c);}g.scale.setScalar(s);g.position.set(x,y,z);p.add(g);return g;};
for(let i=0;i<60;i++){const s=i%2?1:-1;const x=s*(BL+4+rnd(i*3+1)*60),z=-90+rnd(i*5+2)*180;if(Math.abs(z)<9&&Math.abs(x)<BL+14)continue;if(Math.abs(x+BL+34)<22&&z>-2)continue;pine(x,z,.5,1.3+rnd(i)*1.2);}
// ---- gate at the west bank: posts + the brand banner
const SIGN0=brandSign({w:5.2,h:1.5,style:'banner',bg:'#ffd23f',glow:1.1,doubleSided:true});
const GZ=-4.2,GX=-BL-2.2;
for(const s of[-1,1])rbx(.6,8.4,.6,.2,std('#6a3a2a',.8),GX+s*3.1,4.2,GZ,scene);
rbx(6.8,.6,.6,.2,std('#6a3a2a',.8),GX,8.5,GZ,scene);SIGN0.position.set(GX,7.3,GZ+.1);scene.add(SIGN0);
// signpost for the "they picked their own bridge" shot (west bank)
const FX=-BL-34;const FORK=new THREE.Group();scene.add(FORK);FORK.position.set(FX,.85,3);
cylm(.22,7.4,std('#6a3a2a',.9),0,3.7,0,FORK,8);
const arm=(txt:string,col:string,y:number,dirx:number)=>{const b=PR.board(3.4,.9,(c,W_,H_)=>{PR.frameDraw(col,'#fff6d8')(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.82,H_*.56,'#ffffff','#14101c',900,.09);},{frame:'#2a1a12'});b.g.position.set(dirx*2.0,y,.1);b.g.scale.setScalar(.9);FORK.add(b.g);};
arm('SWAYING →','#c0392b',6.5,1);arm('← LOW','#1c7a3e',5.3,-1);
// ================= THE ROPE BRIDGE =================
const BR=new THREE.Group();scene.add(BR);
const woodA=std('#d89a56',.8),woodB=std('#b87a3e',.8),ropeM=std('#fff0c8',.55,0,.1),ropeD=std('#e8c98a',.7);
const PLK:THREE.Mesh[]=[];for(let i=0;i<NPL;i++){const m=rbx(.82,.18,2*HWD,.05,i%2?woodA:woodB,0,0,0,BR);PLK.push(m);}
type Lk=ReturnType<typeof PR.link>;const mk=(n:number,r:number,m:THREE.Material)=>Array.from({length:n},()=>PR.link(r,m,BR));
const RAILS=[mk(NPL-1,.09,ropeM),mk(NPL-1,.09,ropeM)],EDGE=[mk(NPL-1,.07,ropeD),mk(NPL-1,.07,ropeD)],POSTS=[mk(NPL,.05,ropeD),mk(NPL,.05,ropeD)];
for(const s of[-1,1])for(const x of[-BL-1,BL+1])rbx(.6,3.6,.6,.15,std('#6a3a2a',.8),x,1.7,s*HWD,scene);
const _a=V(),_b=V();
const railPt=(i:number,s:number,h:number,t:number,out:THREE.Vector3)=>{const x=-BL+i*DX,p=deckPt(x,t),c=Math.cos(p.roll),sn=Math.sin(p.roll),zl=s*HWD;return out.set(x,p.y+h*c-zl*sn,p.z+h*sn+zl*c);};
let NEAR=false;
function updBridge(t:number){for(let i=0;i<NPL;i++){const x=-BL+i*DX,p=deckPt(x,t);PLK[i].position.set(x,p.y,p.z);PLK[i].rotation.set(p.roll,0,0);}
 for(let si=0;si<2;si++){const s=si?1:-1;for(let i=0;i<NPL;i++){if(i<NPL-1){RAILS[si][i].set(railPt(i,s,1.75,t,_a).clone(),railPt(i+1,s,1.75,t,_b).clone());EDGE[si][i].set(railPt(i,s,.1,t,_a).clone(),railPt(i+1,s,.1,t,_b).clone());}
  POSTS[si][i].set(railPt(i,s,.1,t,_a).clone(),railPt(i,s,1.75,t,_b).clone());}}
 for(const l of RAILS[1])l.mesh.visible=NEAR;for(const l of POSTS[1])l.mesh.visible=NEAR;}
// ================= LOW SOLID BRIDGE (own set at x=300) =================
const LX=300,LOW=new THREE.Group();LOW.position.x=LX;scene.add(LOW);
{const stream=new THREE.Mesh(new THREE.PlaneGeometry(300,300),new THREE.MeshStandardMaterial({color:'#2ec4d0',roughness:.35,emissive:'#0c7f94',emissiveIntensity:.5}));stream.rotation.x=-Math.PI/2;stream.position.y=-1.6;stream.userData.noInk=true;LOW.add(stream);
 for(const s of[-1,1]){rbx(60,3.4,300,.4,rockMat,s*(12+30),-1.1,0,LOW);rbx(60.4,.5,300.4,.2,grassMat,s*(12+30),.55,0,LOW);}
 // the bridge: a thick solid slab on stone piers, low stone parapet, a little above the stream
 rbx(25,1.1,5.4,.3,std('#c9a67c',.85),0,-.05,0,LOW);rbx(25.6,.3,5.9,.12,std('#8a6a50',.9),0,.55,0,LOW);
 for(const z of[-2.5,2.5])rbx(25.6,.95,.55,.18,std('#a98a64',.9),0,1.1,z,LOW);
 for(const x of[-8,0,8])rbx(1.4,2.4,5.0,.3,std('#8a6a50',.9),x,-1.2,0,LOW);
 for(let i=0;i<10;i++){const a=i%2?1:-1;pine(LX*0+(-30-rnd(i)*40)*a*(i%3?1:-1)+(i%2?60:-60)*0,-30+rnd(i+4)*60,.55,1.2+rnd(i)*1,LOW);}
 for(let i=0;i<8;i++){const m=new THREE.Mesh(new THREE.SphereGeometry(1+rnd(i)*.8,10,8),std('#7a6a7a',.9));m.position.set(-9+i*2.6+rnd(i+5),-1.5,3.4+rnd(i+6)*3);m.scale.y=.55;LOW.add(m);}
 // big blue-green reeds / round trees near the banks
 for(let i=0;i<9;i++){const g=new THREE.Group();cylm(.3,2,std('#6a3a2a',.9),0,1,0,g,8);const m=new THREE.Mesh(new THREE.SphereGeometry(2.1,14,10),std(['#4fb04a','#86c53c','#2a9a6a'][i%3],.85,0,.05));m.position.y=3.6;m.castShadow=true;g.add(m);g.position.set((i%2?1:-1)*(19+rnd(i)*20),.6,-14+rnd(i+3)*10);LOW.add(g);}}
// ================= COASTER (own set at x=700) =================
const CX=700,COA=new THREE.Group();COA.position.x=CX;scene.add(COA);
const TRK=new THREE.CatmullRomCurve3([V(-18,1.2,0),V(-9,1.6,0),V(-4,6,0),V(.2,11.5,0),V(4.4,6.2,0),V(8,1.8,0),V(14,1.4,0),V(19,2.4,0)],false,'catmullrom',.5);
{const g=new THREE.Mesh(new THREE.PlaneGeometry(400,200),new THREE.MeshStandardMaterial({color:'#6cae3a',roughness:.95}));g.rotation.x=-Math.PI/2;g.position.set(0,-.1,-20);g.receiveShadow=true;g.userData.noInk=true;COA.add(g);
 const pts=TRK.getSpacedPoints(160);const railM=std('#ff5a3c',.4,.3,.12);for(const z of[-.9,.9]){const c=new THREE.CatmullRomCurve3(pts.map(p=>V(p.x,p.y,z)));const t=new THREE.Mesh(new THREE.TubeGeometry(c,200,.13,8,false),railM);t.castShadow=true;COA.add(t);}
 for(let i=0;i<pts.length;i+=3){const p=pts[i];rbx(.2,.12,2.1,.04,std('#fff0c8',.6),p.x,p.y-.14,0,COA);if(i%12===0&&p.y>2){cylm(.14,p.y,std('#6a3a2a',.8),p.x,p.y/2-.1,0,COA,8);}}
 for(const s of[-1,1])rbx(.6,5,.6,.15,std('#6a3a2a',.8),s*20.5,2.5,1.5,COA);}
const CART=new THREE.Group();COA.add(CART);{rbx(4.1,1.1,2.4,.28,std('#2f7ad0',.45,.1,.08),0,.55,0,CART);rbx(.5,1.5,2.5,.2,std('#ffd23f',.5),2.0,.85,0,CART);rbx(3.6,.3,2.6,.1,std('#ff5a3c',.5),0,1.15,0,CART);}
const UT=TRK.getSpacedPoints(400);
const trkU=(t:number)=>clamp((t-S19-.2)/(END/30-S19-.5));
const cartPt=(t:number)=>{const xt=-1.0+2.0*trkU(t);return TRK.getPointAt(Math.max(0,UT.findIndex(p=>p.x>=xt))/400);};
// ================= BEANS =================
const mkBean=(name:string,suit:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit,seed,hairColor:'#2a1a12',...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const WSUIT='#13a89e',MSUIT='#3558d6';
const WOMAN=mkBean('woman',WSUIT,5,{hair:'ponytail-slim',hairColor:'#3a1d2a',lashes:true,lips:'#e8456f',paint:brandShirt(undefined,WSUIT,{scale:1.3,y:.84}),pants:'#2a2850'});
const MAN1=mkBean('man1',MSUIT,9,{hair:'crop',hairColor:'#2a1a12',pants:'#2a2a3a'});
const Q1=mkBean('q1','#ff8a1f',12,{hair:'slick',hairColor:'#1a1a1a'}),Q2=mkBean('q2','#8f3fd0',13,{hair:'crop',hairColor:'#6a3a1a'}),
 Q3=mkBean('q3','#2fa84f',14,{headwear:'cap',hwColor:'#ffd23f',hwBrim:'#20142a'}),Q4=mkBean('q4','#e3b21e',15,{hair:'crop',hairColor:'#d8b24a',glasses:true}),Q5=mkBean('q5','#d23a4a',16,{headwear:'beanie',hwColor:'#fff0c8'});
const PSY1=mkBean('psy1','#f3f4fa',21,{hair:'crop',hairColor:'#9a9aa8',glasses:true,pants:'#3a3a5a',stache:'neat',stacheColor:'#9a9aa8'}),PSY2=mkBean('psy2','#f3f4fa',22,{hair:'bun-small',hairColor:'#5a3a2a',glasses:true,pants:'#3a3a5a',lashes:true});
const MINT=mkBean('mint','#6b7a99',23,{hair:'slick',hairColor:'#4a2a1a',glasses:true,pants:'#2a2a3a'});
const LM1=mkBean('lm1','#e0457b',24,{hair:'crop',hairColor:'#2a1a12'}),LM2=mkBean('lm2','#16a0d8',25,{headwear:'flatcap',hwColor:'#20142a'});
const CH1=mkBean('ch1','#7a4fd6',26,{hair:'slick',hairColor:'#2a1a12'}),CH2=mkBean('ch2','#e8742a',27,{hair:'crop',hairColor:'#4a2a1a'});
const BEANS=[WOMAN,MAN1,Q1,Q2,Q3,Q4,Q5,PSY1,PSY2,MINT,LM1,LM2,CH1,CH2];
const K=(b:Bean,t:number,face:string|null,pose:Partial<import('../../engine/character').Pose>|null,d=0)=>{if(face)b.say({f:F(t),face,snap:true} as any);if(pose)b.say({f:F(t),d:d||undefined,snap:d===0,pose} as any);};
const G=.08,ST=POSES.stand.pose;
const BAL={...ST,hipY:1.3,lh:[-.92,.78,.12],rh:[.92,.78,.12],lf:[-.28,G,0],rf:[.28,G,0]};
const BAL2={...ST,hipY:1.34,lh:[-.85,.6,.3],rh:[.95,.95,.1],lf:[-.26,G,0],rf:[.26,G,0]};
const OFFER={...ST,hipY:1.4,lean:-.04,twist:-.2,lh:[-.3,.5,1.05],rh:[.3,.4,.3],hy:-.2};
const CLIPP={...ST,lh:[-.32,.66,.58],rh:[.5,.8,.5],hy:-.1};
const HOLDUP={...ST,rh:[.62,1.12,.62],lh:[-.3,.2,.3]};
const LOWWAVE={...ST,rh:[.9,1.05,.45],lh:[-.34,.62,.55]};
const CARDHAND={...ST,rh:[.55,.85,.6],lh:[-.3,.2,.3]};
// ---- timelines
K(WOMAN,0,'smile',OFFER);K(WOMAN,S6,'alert',LOWWAVE);K(WOMAN,S7,'smile',CLIPP,6);K(WOMAN,S8,'beam',OFFER,8);K(WOMAN,S11,'smile',{...ST,rh:[.3,.3,.3]},6);K(WOMAN,S12-.1,'smile',{...ST,lh:[-.4,.5,.5]},8);K(WOMAN,S19-.2,'beam',{...POSES.cheer.pose},10);
K(MAN1,0,'alert',{...BAL2,hy:.2});K(MAN1,T_HALF-.1,'grin',{...BAL2,rh:[.55,1.15,.55],hy:.1},8);K(MAN1,S7,'alert',{...BAL},8);K(MAN1,S8+.3,'shock',{...BAL2},8);K(MAN1,T_TALK,'smile',{...ST,rh:[.5,.6,.5]},8);
K(MAN1,S11,'panic',{...BAL},0);K(MAN1,S12,'worry',{...BAL,hy:-.3},8);K(MAN1,S18-.4,'smile',{...ST,lh:[-.5,.7,.5],rh:[.5,.7,.5]},8);K(MAN1,S19-.2,'panic',{...POSES.cheer.pose},10);
[Q1,Q2,Q3].forEach((b,i)=>{K(b,0,i%2?'worry':'shock',i%2?BAL:BAL2);});
K(Q4,S4,'worry',BAL);K(Q4,S15,'unimpressed',{...ST,lh:[-.5,.55,.55],rh:[.5,.4,.3]});K(Q5,S15-.2,'neutral',ST);
K(PSY1,S3,'smile',{...ST,rh:[.5,.7,.5],lh:[-.3,.2,.3]});K(PSY1,T(21)-.2,'think',POSES.thinkChin.pose,8);K(PSY1,S13,'smile',{...ST,rh:[.9,1.0,.5],lh:[-.3,.2,.3]},8);
K(PSY2,S3,'alert',{...ST,lh:[-.4,.65,.6],rh:[.5,.75,.5]});K(PSY2,T(21),'smug',{...ST,lh:[-.4,.65,.6],rh:[.5,.75,.5]},6);K(PSY2,S16,'alert',{...ST,rh:[.8,1.0,.55],lh:[-.4,.65,.6]},8);
K(MINT,S15,'unimpressed',{...ST,lh:[-.5,.7,.55],rh:[.5,.6,.5]});K(MINT,T_NOGAP,'shame',{...ST,lh:[-.5,.7,.55],rh:[.6,.8,.4]},8);
K(LM1,S5,'content',ST);K(LM1,S6,'alert',{...ST,lh:[-.3,.5,.4]},6);K(LM2,S5,'content',ST);
K(CH1,S14,'think',POSES.thinkChin.pose);K(CH1,T_CHOSE+1.3,'grin',{...ST,rh:[.9,1.0,.4]},8);K(CH2,S14,'worry',{...ST,lh:[-.5,.5,.5],rh:[.5,.5,.5]});K(CH2,T_CHOSE+1.3,'smile',{...ST,rh:[.6,.6,.5]},8);
// ================= PROPS =================
const cardTex=(()=>{const c=PR.cv(768,512,(c,w,h)=>{c.fillStyle='#fffaf0';c.beginPath();c.roundRect(10,10,w-20,h-20,50);c.fill();c.lineWidth=14;c.strokeStyle='#20142a';c.stroke();c.fillStyle='#ff3b6b';c.beginPath();c.roundRect(40,40,w-80,h*.42,34);c.fill();PR.fitText(c,'CALL ME',w/2,h*.31,w*.74,h*.26,'#ffffff','#20142a',900,.1);PR.fitText(c,'555-0100',w/2,h*.7,w*.8,h*.24,'#20142a','#fffaf0',900,.04);PR.fitText(c,'☎',w*.14,h*.86,w*.1,h*.1,'#ff3b6b','#fffaf0',900,.05);});return PR.tex(c);})();
const CARD=new THREE.Mesh(new RoundedBoxGeometry(1.9,1.28,.1,2,.08),[std('#fffaf0',.7),std('#fffaf0',.7),std('#fffaf0',.7),std('#fffaf0',.7),new THREE.MeshBasicMaterial({map:cardTex,toneMapped:false}),std('#fffaf0',.7)]);CARD.castShadow=true;scene.add(CARD);CARD.visible=false;
const CLIP=new THREE.Group();{rbx(1.5,2.0,.12,.06,std('#a8662f',.7),0,0,0,CLIP);const paper=PR.tex(PR.cv(256,320,(c,w,h)=>{c.fillStyle='#fffaf0';c.fillRect(0,0,w,h);c.strokeStyle='#4a5a8a';c.lineWidth=4;for(let i=0;i<7;i++){c.beginPath();c.moveTo(24,50+i*38);c.lineTo(w-24,50+i*38);c.stroke();}c.fillStyle='#14a05a';for(let i=0;i<3;i++)c.fillRect(24,40+i*38,16,16);PR.fitText(c,'SURVEY',w/2,22,w*.6,22,'#c0392b','#fffaf0',900,.04);}));const pm=noInk(new THREE.Mesh(new THREE.PlaneGeometry(1.3,1.65),new THREE.MeshBasicMaterial({map:paper,toneMapped:false})));pm.position.z=.07;CLIP.add(pm);rbx(.5,.22,.14,.05,std('#9aa6b8',.4,.6),0,.98,.02,CLIP);}
CLIP.visible=false;scene.add(CLIP);
const phoneScreen=(ring:boolean)=>PR.tex(PR.cv(128,224,(c,w,h)=>{c.fillStyle=ring?'#25d366':'#2c2c44';c.fillRect(0,0,w,h);if(ring){c.fillStyle='#ffffff';c.beginPath();c.arc(w/2,h*.42,34,0,7);c.fill();PR.fitText(c,'☎',w/2,h*.42,60,54,'#25d366','#ffffff',900,.02);c.fillStyle='#ffffff';c.fillRect(w*.2,h*.72,w*.6,12);}else{c.fillStyle='#4a4a6a';c.fillRect(w*.3,h*.46,w*.4,10);}}));
const PTX={on:phoneScreen(true),off:phoneScreen(false)};
function mkPhone(){const g=new THREE.Group();rbx(.7,1.2,.12,.12,std('#23233a',.4,.3),0,0,0,g);const sc=noInk(new THREE.Mesh(new THREE.PlaneGeometry(.56,1.0),new THREE.MeshBasicMaterial({map:PTX.off,toneMapped:false})));sc.position.z=.07;g.add(sc);
 const arcs=new THREE.Group();for(let k=0;k<2;k++){const a=noInk(new THREE.Mesh(new THREE.TorusGeometry(.62+k*.3,.045,6,16,Math.PI*.8),flat('#7dff9a',1.9)));a.rotation.z=Math.PI*.1;arcs.add(a);const b=a.clone();b.rotation.z=Math.PI*1.1;arcs.add(b);}arcs.position.z=.1;arcs.visible=false;g.add(arcs);
 (g as any).sc=sc;(g as any).arcs=arcs;return g;}
const setPhone=(g:THREE.Group,ring:boolean,t:number,k=1)=>{const sc=(g as any).sc as THREE.Mesh;(sc.material as THREE.MeshBasicMaterial).map=ring?PTX.on:PTX.off;(g as any).arcs.visible=ring;if(ring){g.rotation.z=.12*Math.sin(t*38);g.position.x=(g.userData.bx??0)+.03*Math.sin(t*61);(g as any).arcs.scale.setScalar(1+.12*Math.sin(t*14)*k);}else{g.rotation.z=0;g.position.x=g.userData.bx??0;}};
// the hand phone (man) with ring arcs
const HPHONE=mkPhone();HPHONE.visible=false;scene.add(HPHONE);
// phone walls: 16 and 18 phones in 4 columns
const wall=(rows:number,n:number,title:string,sub:string,hot:number[],bg:string)=>{const g=new THREE.Group();const w=6.0,h=rows*1.55+3.0;rbx(w,h,.3,.2,std(bg,.7),0,0,0,g);
 const head=PR.board(5.6,1.0,(c,W_,H_)=>{PR.frameDraw('#14101c','#ffd23f')(c,W_,H_);PR.fitText(c,title,W_/2,H_/2,W_*.9,H_*.62,'#ffffff','#14101c',900,.08);},{frame:'#2a1a12'});head.g.position.set(0,h/2-.75,.3);g.add(head.g);
 const ph:THREE.Group[]=[];for(let i=0;i<n;i++){const p=mkPhone();const r=Math.floor(i/4),c=i%4;p.userData.bx=-2.0+c*1.33;p.position.set(p.userData.bx,h/2-2.0-r*1.55-.3,.3);g.add(p);ph.push(p);}
 const cnt=PR.board(5.6,1.1,(c,W_,H_)=>{PR.frameDraw(sub==='2'?'#1c7a3e':'#c0392b','#ffd23f')(c,W_,H_);PR.fitText(c,sub==='2'?'2 OF 16':'9 OF 18',W_/2,H_/2,W_*.9,H_*.8,'#ffd23f','#14101c',900,.08);},{frame:'#2a1a12'});cnt.g.position.set(0,-h/2+.85,.3);g.add(cnt.g);
 (g as any).ph=ph;(g as any).hot=hot;(g as any).h=h;(g as any).w=w+.5;(g as any).cnt=cnt;(g as any).k=Array(n).fill(0);return g;};
const WALL_L=wall(4,16,'LOW BRIDGE','2',[5,11],'#233a2e'),WALL_S=wall(5,18,'SWAYING BRIDGE','9',[0,2,4,5,7,9,12,14,16],'#3a2350');
for(const w of[WALL_L,WALL_S]){w.visible=false;scene.add(w);}
// heart (extruded) + faces
const heartShape=(()=>{const s=new THREE.Shape();s.moveTo(25,25);s.bezierCurveTo(25,25,20,0,0,0);s.bezierCurveTo(-30,0,-30,35,-30,35);s.bezierCurveTo(-30,55,-10,77,25,95);s.bezierCurveTo(60,77,80,55,80,35);s.bezierCurveTo(80,35,80,0,50,0);s.bezierCurveTo(35,0,25,25,25,25);return s;})();
const mkHeart=(sc:number)=>{const m=new THREE.Mesh(new THREE.ExtrudeGeometry(heartShape,{depth:16,bevelEnabled:true,bevelThickness:6,bevelSize:5,bevelSegments:3,curveSegments:20}),std('#ff2d55',.35,0,.35));m.geometry.translate(-25,-47,-8);m.geometry.scale(sc/50,-sc/50,sc/50);m.castShadow=true;const g=new THREE.Group();g.add(m);return g;};
const HEART=mkHeart(2.4);HEART.visible=false;scene.add(HEART);
const HEART2=mkHeart(3.6);HEART2.visible=false;scene.add(HEART2);
const faceIcon=PR.tex(PR.cv(512,512,(c,w,h)=>{c.lineJoin='round';c.fillStyle='#3a1d2a';c.beginPath();c.ellipse(w*.78,h*.4,w*.1,h*.2,.5,0,7);c.fill();c.strokeStyle='#20142a';c.lineWidth=14;c.stroke();c.fillStyle='#fff3e4';c.beginPath();c.arc(w*.46,h*.5,w*.36,0,7);c.fill();c.stroke();c.fillStyle='#3a1d2a';c.beginPath();c.ellipse(w*.46,h*.28,w*.37,h*.2,0,Math.PI,0);c.fill();c.fillStyle='#20142a';for(const dx of[-.14,.14]){c.beginPath();c.ellipse(w*(.46+dx),h*.52,w*.04,h*.058,0,0,7);c.fill();}c.fillStyle='rgba(255,90,120,.5)';for(const dx of[-.22,.22]){c.beginPath();c.arc(w*(.46+dx),h*.62,w*.05,0,7);c.fill();}c.strokeStyle='#e8456f';c.lineWidth=16;c.lineCap='round';c.beginPath();c.arc(w*.46,h*.6,w*.1,.25,Math.PI-.25);c.stroke();}));
const mkFace=(r:number)=>{const m=noInk(new THREE.Mesh(new THREE.CircleGeometry(r,36),new THREE.MeshBasicMaterial({map:faceIcon,transparent:true,toneMapped:false})));return m;};
// flip arrow: front FEAR, back her face
const FLIP=new THREE.Group();{const mk=(txt:string,bg:string,face:boolean)=>{const b=PR.board(3.6,1.3,(c,W_,H_)=>{c.fillStyle=bg;c.beginPath();c.moveTo(0,0);c.lineTo(W_*.72,0);c.lineTo(W_,H_/2);c.lineTo(W_*.72,H_);c.lineTo(0,H_);c.closePath();c.fill();c.lineWidth=H_*.04;c.strokeStyle='#ffd23f';c.stroke();PR.fitText(c,txt,W_*(face?.52:.42),H_/2,W_*(face?.38:.62),H_*.6,'#ffffff','#14101c',900,.09);},{frame:'#2a1a12'});return b;};
 const a=mk('FEAR','#6a3fd0',false);FLIP.add(a.g);const b=mk('HER?','#e0407a',true);b.g.rotation.y=Math.PI;FLIP.add(b.g);const fc=mkFace(.62);fc.position.set(-1.0,0,-.22);fc.rotation.y=Math.PI;b.g.add(fc);}
FLIP.visible=false;scene.add(FLIP);
// ================= BOARDS =================
const B={
 fearlove:label2('FEAR','OR LOVE?','#c0392b',5.2,2.6),half:label('HALF CALLED','#1c7a3e',5.6,1.2),bc:label2('BRITISH COLUMBIA','1974','#1c4f8a',6.6,2.4),high:label('HIGH, SWAYING','#c0392b',6.4,1.3),ft:label('450 FT','#a86a00',4.0,1.2),
 low:label('LOW, SOLID','#1c7a3e',5.8,1.3),survey:label('QUICK SURVEY','#1c4f8a',5.8,1.2),mis:dyn(6.4,3.0,(v)=>(c,w,h)=>{PR.frameDraw('#5a2a8a','#ffd23f')(c,w,h);if(v>=1)PR.fitText(c,'MISATTRIBUTION',w/2,h*.32,w*.9,h*.3,'#ffffff','#14101c',900,.09);if(v>=2)PR.fitText(c,'OF AROUSAL',w/2,h*.72,w*.86,h*.34,'#ffd23f','#14101c',900,.09);}),
 mistaken:label2('MISTAKEN','FOR LOVE?','#e0407a',5.6,2.4),pick:label2('THEY PICKED','THEIR OWN BRIDGE','#c0392b',6.6,2.4),
 nogap:dyn(6.4,4.4,(v)=>(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'MALE INTERVIEWER',w/2,h*.13,w*.9,h*.13,'#ffffff','#14101c',900,.08);
  for(const [x,col,t] of [[.3,'#1c7a3e','LOW'],[.7,'#c0392b','SWAY']] as [number,string,string][]){const bh=h*.4*(v>=1?smooth(Math.min(1,v-0))*.5+.0:0);c.fillStyle=col;c.fillRect(w*(x-.1),h*.74-bh,w*.2,bh);PR.fitText(c,t,w*x,h*.8,w*.2,h*.08,'#ffffff','#14101c',900,.06);}
  if(v>=2)PR.fitText(c,'NO CLEAR GAP',w/2,h*.92,w*.8,h*.14,'#ffd23f','#14101c',900,.09);}),
 crit:label2('CRITICS:','FLAWS IN THE STATS','#a86a00',6.8,2.4),potion:label('NO LOVE POTION','#c0392b',6.0,1.2),borrow:label2('A RACING HEART','BORROWS A FACE','#e0407a',6.6,2.4),
 cta:label2('FIRST DATE','SOMEWHERE SCARY?','#c0392b',7.2,2.8),
};
for(const b of Object.values(B)){b.g.visible=false;scene.add(b.g);onTop(b.g);}
const chart=dyn(5.6,4.0,(v)=>(c,w,h)=>{c.fillStyle='#f6f0dc';c.fillRect(0,0,w,h);c.strokeStyle='#2a1a12';c.lineWidth=h*.025;c.strokeRect(0,0,w,h);PR.fitText(c,'THE STATS',w/2,h*.11,w*.6,h*.1,'#2a1a12','#f6f0dc',900,.05);
 const hs=[.35,.55,.42,.7,.5];hs.forEach((q,i)=>{const bh=h*.55*q*smooth(Math.min(1,v));c.fillStyle=['#3a7bff','#14c2a3','#ffb400','#8a5cf5','#ff8a1f'][i];c.fillRect(w*(.12+i*.17),h*.86-bh,w*.12,bh);});
 if(v>=1.4){c.strokeStyle='#d62828';c.lineWidth=h*.035;c.beginPath();c.ellipse(w*.62,h*.52,w*.2,h*.17,0,0,7);c.stroke();c.beginPath();c.moveTo(w*.5,h*.34);c.lineTo(w*.74,h*.7);c.moveTo(w*.74,h*.34);c.lineTo(w*.5,h*.7);c.stroke();}});
chart.g.visible=false;scene.add(chart.g);onTop(chart.g);
const dim=(len:number,col:string)=>{const g=new THREE.Group();const m=new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(2),toneMapped:false});const sh=new THREE.Mesh(new THREE.CylinderGeometry(.18,.18,len-3,10),m);sh.rotation.z=Math.PI/2;g.add(sh);for(const s of[-1,1]){const h=new THREE.Mesh(new THREE.ConeGeometry(.75,1.7,14),m);h.rotation.z=-s*Math.PI/2;h.position.x=s*(len/2-.8);g.add(h);}g.traverse(o=>o.layers.set(3));return g;};
const DIM=dim(2*BL,'#ffd23f');DIM.visible=false;scene.add(DIM);
const POTION=new THREE.Group();{const gl=new THREE.MeshStandardMaterial({color:'#ffb0d0',transparent:true,opacity:.75,roughness:.1,emissive:'#ff3a8a',emissiveIntensity:.25});const bd=new THREE.Mesh(new THREE.SphereGeometry(1.3,24,18),gl);bd.position.y=1.3;bd.castShadow=true;POTION.add(bd);cylm(.45,1.4,gl,0,2.9,0,POTION,14);cylm(.5,.5,std('#a8662f',.7),0,3.75,0,POTION,12);
 const lq=new THREE.Mesh(new THREE.SphereGeometry(1.2,24,18,0,Math.PI*2,Math.PI*.35,Math.PI*.5),std('#ff3a7a',.3,0,.3));lq.position.y=1.15;POTION.add(lq);const hh=mkHeart(.8);hh.position.set(0,1.3,1.32);POTION.add(hh);
 const ban=new THREE.Group();const ring=noInk(new THREE.Mesh(new THREE.TorusGeometry(2.4,.28,10,40),flat('#e23b3b',1.8)));const bar=noInk(new THREE.Mesh(new THREE.BoxGeometry(5.2,.5,.2),flat('#e23b3b',1.8)));bar.rotation.z=Math.PI/4;ban.add(ring,bar);ban.position.set(0,1.9,1.6);POTION.add(ban);(POTION as any).ban=ban;}
POTION.visible=false;scene.add(POTION);
const BORFACE=mkFace(1.35);BORFACE.visible=false;scene.add(BORFACE);
const SIGN2=brandSign({w:5.0,h:1.4,style:'banner',bg:'#ffd23f',glow:1.1,doubleSided:true});SIGN2.visible=false;SIGN2.position.set(CX+1,13.2,-1);scene.add(SIGN2);
const CTAB=B.cta;
// ================= CAMERA =================
const camR=(pos:P,lk:P,fov:number,dof=1.3,roll=0):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll});
type Spec={id:string,a:number,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,sw?:number,amp?:[number,number,number]};
const SHOTS:Spec[]=[
 {id:'hook',a:0,pos:[[-.8,3.4,12.6],[.6,3.2,10.8]],look:[[0,.5,0],[0,.6,0]],fov:[44,44],sw:.035,amp:[1.1,.4,.07],e:ease.out},
 {id:'bc',a:S2,pos:[[11,3.6,19],[7,3.0,16.5]],look:[[.6,-.4,0],[.6,-.3,0]],fov:[46,44],sw:.02,amp:[1.1,.3,.07]},
 {id:'psy',a:S3,pos:[[-29.2,3.6,17],[-29.2,4.0,15.2]],look:[[-29.2,5.2,0],[-29.2,5.2,0]],fov:[48,46],amp:[.4,.1,.03]},
 {id:'along',a:S4,pos:[[-33,4.4,.6],[-27.6,4.2,.4]],look:[[10,-1,0],[10,-1,0]],fov:[52,52],sw:.05,amp:[1.8,.5,.12]},
 {id:'low',a:S5,pos:[[LX-22,6,14],[LX-16,5,12]],look:[[LX,1.5,0],[LX,1.6,0]],fov:[48,46]},
 {id:'stopLow',a:S6,pos:[[LX-3.5,4.1,9.5],[LX-2.2,4.0,8.4]],look:[[LX,3.2,0],[LX,3.2,0]],fov:[44,42]},
 {id:'stopSway',a:S7,pos:[[-14.5,4.2,10.5],[-15.5,4.0,9.2]],look:[[-23.5,3.4,0],[-23.5,3.4,0]],fov:[46,44],sw:.03,amp:[.9,.3,.06]},
 {id:'card',a:S8,pos:[[-20.4,4.2,13.6],[-20.8,4.3,12.4]],look:[[-26.2,4.2,-1],[-26.2,4.2,-1]],fov:[50,47],sw:.03,amp:[.9,.3,.06]},
 {id:'low2',a:S9,pos:[[LX+2,5.5,15],[LX+1,5.8,13.5]],look:[[LX,4.2,0],[LX,4.5,0]],fov:[42,42]},
 {id:'sway2',a:S10,pos:[[LX+2,5.5,15],[LX+1,5.8,13.5]],look:[[LX,5.0,0],[LX,5.0,0]],fov:[42,42]},
 {id:'fear',a:S11,pos:[[3.0,1.9,11.5],[3.6,1.8,10.2]],look:[[4,.9,0],[4,.9,0]],fov:[44,42],sw:.04,amp:[1.4,.4,.1]},
 {id:'her',a:S12,pos:[[1.6,1.9,15],[1.5,1.7,13.5]],look:[[1.3,1.0,0],[1.3,1.0,0]],fov:[46,44],sw:.04,amp:[1.4,.4,.1]},
 {id:'mis',a:S13,pos:[[-34.0,3.8,10.5],[-34.3,3.7,9.5]],look:[[-37.4,3.6,.8],[-37.5,3.6,.8]],fov:[46,44]},
 {id:'fork',a:S14,pos:[[FX,4.6,17.5],[FX,4.4,16.2]],look:[[FX,4.4,3],[FX,4.4,3]],fov:[50,48]},
 {id:'mint',a:S15,pos:[[9.0,4.2,8.6],[8.2,4.0,7.6]],look:[[4.6,3.2,0],[4.6,3.2,0]],fov:[46,44],sw:.03,amp:[.9,.3,.06]},
 {id:'crit',a:S16,pos:[[-34.0,3.8,10.5],[-34.3,3.7,9.5]],look:[[-37.4,4.2,.8],[-37.5,4.2,.8]],fov:[46,44]},
 {id:'potion',a:S17,pos:[[.1,.5,12],[.4,.4,10.8]],look:[[.4,-.4,0],[.6,-.4,0]],fov:[44,42],sw:.03,amp:[1.0,.3,.07]},
 {id:'borrow',a:S18,pos:[[-.6,1.8,14],[-.4,1.7,12.5]],look:[[-.5,1.0,0],[-.3,1.0,0]],fov:[46,44],sw:.03,amp:[1.0,.3,.07]},
 {id:'cta',a:S19,pos:[[CX-3,12.4,17.5],[CX-.2,12.8,15.5]],look:[[CX-2,13.6,0],[CX+.2,13.8,0]],fov:[46,44]},
];
const CUT=SHOTS.map(s=>s.a);
const cutFrames=CUT.map(F);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){if(s.id==='cta'){const p=cartPt(f/30);return camR([CX+p.x-.6,p.y+3.4,15.5],[CX+p.x,p.y+2.7,0],45,1.3,0);}const k=(s.e||ease.drift)(clamp((f/30-a)/(b-a)));return camR(lerp3(s.pos[0],s.pos[1],k),lerp3(s.look[0],s.look[1],k),s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??1.3,(s.sw||0)*Math.sin(2*Math.PI*SWF*f/30+.3));}};});
const shotIdx=(t:number)=>{let i=0;for(let k=0;k<SHOTS.length;k++)if(t>=CUT[k])i=k;return i;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const _q=new THREE.Quaternion(),_v=V(),_f=V(),_r=V(),_u=V();
const hudPlace=(o:THREE.Object3D,xf:number,yf:number,d:number)=>{_f.set(0,0,-1).applyQuaternion(camera.quaternion);_r.set(1,0,0).applyQuaternion(camera.quaternion);_u.set(0,1,0).applyQuaternion(camera.quaternion);o.position.copy(camera.position).addScaledVector(_f,d).addScaledVector(_r,xf).addScaledVector(_u,yf);o.quaternion.copy(camera.quaternion);};
// board: vis, pop time, width as a fraction of frame width, centre in frame fractions (x right, y up from centre)
const HB=(b:{g:THREE.Group,w?:number},vis:boolean,t:number,t0:number,wf:number,x:number,y:number,k=1)=>{b.g.visible=vis;if(!vis)return;const d=10,fw=2*d*Math.tan(camera.fov*Math.PI/360)*W/H;hudPlace(b.g,x*fw,y*fw*H/W,d);const wu=(b as any).w??(b.g as any).w??6;b.g.scale.setScalar(wf*fw/(wu+.55)*k*popS(t,t0));};
const faceCam=(o:THREE.Object3D)=>o.quaternion.copy(camera.quaternion);
const putB=(b:Bean,x:number,yaw:number,t:number,zo=0,vis=true,lean=1)=>{b.root.visible=vis;if(!vis)return;const p=deckPt(x,t);b.root.position.set(x,p.y+.1,p.z+zo);b.root.rotation.set(p.roll*lean,yaw,0);};
const putAt=(b:Bean,x:number,y:number,z:number,yaw:number,vis=true)=>{b.root.visible=vis;if(!vis)return;b.root.position.set(x,y,z);b.root.rotation.set(0,yaw,0);};
const handPos=(b:Bean,i:number)=>b.hands[i].getWorldPosition(V());
let AFTER:(()=>void)[]=[];
function place(f:number){AFTER=[];const t=f/30,si=shotIdx(t);const sh=SHOTS[si];AMP=sh.amp||[.2,.05,.02];
 BACK.position.set(camera.position.x,0,camera.position.z);
 NEAR=['bc','along'].includes(SHOTS[si].id);updBridge(t);
 for(const b of BEANS){b.root.visible=false;b.setWalk(0,0);}
 for(const o of[CARD,CLIP,HPHONE,WALL_L,WALL_S,HEART,HEART2,FLIP,POTION,BORFACE,DIM,SIGN2,chart.g])o.visible=false;
 for(const b of Object.values(B))b.g.visible=false;
 const id=sh.id;
 const faceCard=(hi:Bean,hand:number,sc=1,dy=.0,dx=.6)=>{AFTER.push(()=>{CARD.visible=true;const hp=handPos(hi,hand);CARD.position.copy(hp).add(V(dx*sc,.15*sc+dy,.1));CARD.scale.setScalar(sc);faceCam(CARD);CARD.rotateZ(-.08);});};
 const holdClip=(hi:Bean,hand:number)=>{AFTER.push(()=>{CLIP.visible=true;const hp=handPos(hi,hand);CLIP.position.copy(hp).add(V(0,.2,0));faceCam(CLIP);CLIP.rotateZ(.14);});};
 if(id==='hook'){
  const q=Math.min(1,t/3.4);
  putB(WOMAN,-1.5,1.05,t);putB(MAN1,1.55,-.8,t);
  putB(Q1,3.0,-1.0,t,-1.3);putB(Q2,4.3,-1.1,t,1.0);putB(Q3,6.1,-1.2,t,-.4);
  faceCard(WOMAN,0,1.0,.0);
  HB(B.fearlove,true,t,-.4,.5,-.0,.36,1);
  if(t>=T_HALF){AFTER.push(()=>{HPHONE.visible=true;const hp=handPos(MAN1,1);HPHONE.position.copy(hp).add(V(.0,.35,.1));faceCam(HPHONE);HPHONE.userData.bx=0;setPhone(HPHONE,true,t);HPHONE.scale.setScalar(popS(t,T_HALF)*1.15);});HB(B.half,true,t,T_HALF,.62,0,.2);}
 }
 if(id==='bc'){HB(B.bc,t>S2,t,S2,.7,0,.3);putB(WOMAN,-3.2,1.2,t);putB(MAN1,-.5,-1.2,t);putB(Q1,2.0,-1.4,t);putB(Q2,4.3,-1.4,t);putB(Q3,6.6,-1.4,t);
  for(const b of[WOMAN,MAN1,Q1,Q2,Q3])b.root.scale.setScalar(1);}
 if(id==='psy'){putAt(PSY1,GX-2.3,.85,1.2,.35);putAt(PSY2,GX+2.3,.85,1.4,-.35);SIGN0.visible=true;}
 if(id==='along'){putB(Q4,-17+Math.min(1,(t-S4)/3.2)*10,Math.PI/2,t);Q4.setWalk((t-S4)*1.3,.9);
  HB(B.high,t>S4+1.0,t,S4+1.0,.74,0,.31);HB(B.ft,t>=T450,t,T450,.4,.2,.2);DIM.visible=t>=T450-.1;DIM.position.set(0,-9.5,-4.8);DIM.scale.setScalar(1);}
 if(id==='low'){HB(B.low,t>S5,t,S5,.62,0,.3);putAt(LM1,LX-5,.6,.4,Math.PI/2);LM1.setWalk((t-S5)*1.5+3,.9);putAt(LM2,LX+7,.6,-.4,-Math.PI/2);LM2.setWalk((t-S5)*1.5+1,.9);
  LM1.root.position.x=LX-8+(t-S5)*1.6;LM2.root.position.x=LX+9-(t-S5)*1.5;}
 if(id==='stopLow'){putAt(WOMAN,LX-1.7,.6,0,.9);putAt(LM1,LX+1.4,.6,0,-.7);faceCam(CLIP);holdClip(WOMAN,0);}
 if(id==='stopSway'){putB(WOMAN,-24.3,.9,t);putB(MAN1,-21.6,-.7,t);SIGN0.visible=true;holdClip(WOMAN,0);HB(B.survey,t>S7+.25,t,S7+.25,.62,0,.3);}
 if(id==='card'){putB(WOMAN,-24.9,.6,t);putB(MAN1,-23.3,-.6,t);SIGN0.visible=true;faceCard(WOMAN,0,1.0,.05,-1.25);}
 if(id==='low2'){WALL_L.visible=true;WALL_L.position.set(LX,5.2,0);hudPlace(WALL_L,0,0,12);const h=(WALL_L as any).h;void h;
  WALL_L.visible=true;const d=12,fw=2*d*Math.tan(camera.fov*Math.PI/360)*W/H;const wf=.62;hudPlace(WALL_L,0,fw*H/W*.1,d);WALL_L.scale.setScalar(wf*fw/(WALL_L as any).w*popS(t,S9));
  const hot=(WALL_L as any).hot as number[],ph=(WALL_L as any).ph as THREE.Group[];ph.forEach((p,i)=>{const hi=hot.indexOf(i);const on=hi>=0&&t>=(hi?T_TWO+.34:T_TWO+.02)+.0;setPhone(p,on,t);});}
 if(id==='sway2'){const d=12,fw=2*d*Math.tan(camera.fov*Math.PI/360)*W/H;hudPlace(WALL_S,0,fw*H/W*.1,d);WALL_S.visible=true;WALL_S.scale.setScalar(.6*fw/(WALL_S as any).w*popS(t,S10));
  const hot=(WALL_S as any).hot as number[],ph=(WALL_S as any).ph as THREE.Group[];ph.forEach((p,i)=>{const hi=hot.indexOf(i);const on=hi>=0&&t>=T_NINE+hi*.085;setPhone(p,on,t);});}
 const dyc=(x:number)=>deckPt(x,t).y;
 const FLIPB={g:FLIP,w:3.6};
 if(id==='fear'){putB(MAN1,4,-.5,t);HEART.visible=true;const beat=1+.22*Math.max(0,Math.sin(t*(7+(t-S11)*2.2)))**2;HEART.position.set(5.1,dyc(4)+3.9,1.0);HEART.scale.setScalar(.24*beat*popS(t,S11+.1));faceCam(HEART);HEART.quaternion.multiply(_q.setFromEuler(new THREE.Euler(0,-.35,0)));
  if(t>=T_FEAR){HB(FLIPB,true,t,T_FEAR,.6,-.02,.33);}
}
 if(id==='her'){putB(MAN1,3.7,-1.0,t);putB(WOMAN,-1.4,.95,t);HEART.visible=true;const beat=1+.2*Math.max(0,Math.sin(t*10))**2;HEART.position.set(5.0,dyc(3.7)+3.9,1.0);HEART.scale.setScalar(.25*beat);faceCam(HEART);
  const fl=smooth((t-T_HER+.9)/.45);HB(FLIPB,true,t,S12-.2,.56,-.02,.33);FLIP.rotateY(Math.PI*fl);
  HB(B.mistaken,t>=T_HER+.2,t,T_HER+.2,.5,.0,.22);}
 if(id==='mis'){putAt(PSY1,-38.6,.85,1.0,.3);putAt(PSY2,-36.1,.85,1.4,-.2);B.mis.upd((t>=T_MIS?1:0)+(t>=T_OF?1:0));HB(B.mis,t>=S13+.2,t,S13+.2,.78,0,.3);HEART.visible=false;}
 if(id==='fork'){putAt(CH1,FX+1.7,.85,3.6,.9);putAt(CH2,FX-1.7,.85,3.4,-.9);FORK.visible=true;
  const k=smooth((t-T_CHOSE-1.3)/1.3);CH1.root.position.x=FX+1.7+k*6;CH1.root.rotation.y=.9*(1-k)+1.5*k;CH1.setWalk(k*6,k>0&&k<1?.9:0);CH2.root.position.x=FX-1.7-k*6;CH2.root.rotation.y=-.9*(1-k)-1.5*k;CH2.setWalk(k*6,k>0&&k<1?.9:0);
  HB(B.pick,t>=T_CHOSE,t,T_CHOSE,.78,0,.39);}
 if(id==='mint'){putB(MINT,2.9,.9,t);putB(Q4,5.9,-.8,t);SIGN0.visible=true;
  B.nogap.upd((t>=S15+.8?1:0)+(t>=T_NOGAP?1:0)+(t>=T_NOGAP+.5?0:0));HB(B.nogap,t>=S15+.3,t,S15+.3,.74,0,.3);faceCard(MINT,0,.8,.15);}
 if(id==='crit'){putAt(PSY2,-36.1,.85,1.3,-.3);putAt(PSY1,-38.6,.85,1.0,.35);chart.upd(Math.min(2,(t-S16)*1.4));chart.g.visible=t>S16;if(chart.g.visible){const d=10,fw=2*d*Math.tan(camera.fov*Math.PI/360)*W/H;hudPlace(chart.g,0,fw*H/W*.235,d);chart.g.scale.setScalar(.5*fw/(5.6+.55)*popS(t,S16+.2));}HB(B.crit,t>=S16,t,S16,.76,0,.42);}
 if(id==='potion'){putB(MAN1,-1.0,-.5,t);POTION.visible=true;POTION.position.set(1.4,.1+dyc(1.4),.6);POTION.scale.setScalar(.5*popS(t,S17));POTION.rotation.set(deckPt(1.4,t).roll,-.3,0);(POTION as any).ban.visible=t>=T_POT-.4;HB(B.potion,t>=S17+.2,t,S17+.2,.74,0,.37);}
 if(id==='borrow'){putB(MAN1,1.6,-.9,t);putB(WOMAN,-2.6,1.0,t);HEART2.visible=true;const beat=1+.2*Math.max(0,Math.sin(t*12))**2;HEART2.position.set(2.1,dyc(1.6)+4.3,.4);HEART2.scale.setScalar(.17*beat);faceCam(HEART2);
  const k=smooth((t-T_BORROW+.5)/.8);BORFACE.visible=true;const from=V(-2.6,dyc(-2.6)+4.1,1),to=V(1.3,dyc(1.6)+4.5,1.6);BORFACE.position.copy(from).lerp(to,k);BORFACE.position.y+=Math.sin(Math.PI*k)*.6;BORFACE.scale.setScalar(lerp(.45,.8,k));faceCam(BORFACE);
  HB(B.borrow,t>=T_BORROW-.3,t,T_BORROW-.3,.76,0,.35);}
 if(id==='cta'){const xt=-1.0+2.0*trkU(t),u=Math.max(0,UT.findIndex(p=>p.x>=xt))/400,pt=TRK.getPointAt(u),tg=TRK.getTangentAt(Math.min(.999,u+.001));const ang=Math.atan2(tg.y,tg.x);
  const ca=ang*.4;CART.position.set(pt.x,pt.y+.15,0);CART.rotation.set(0,0,ca);
  for(const [b,dx] of [[WOMAN,-.8],[MAN1,.8]] as [Bean,number][]){b.root.visible=true;b.root.rotation.order='ZYX';const c=Math.cos(ca);b.root.position.set(CX+pt.x+dx*c,pt.y+.7+dx*Math.sin(ca),0);b.root.rotation.set(0,.25*(dx>0?-1:1),ca*.6);}
  HB(B.cta,t>=S19+.15,t,S19+.15,.84,0,.36);}
 if(id!=='cta'){for(const b of[WOMAN,MAN1])b.root.rotation.order='XYZ';}
 CART.visible=id==='cta';
 SIGN0.visible=SIGN0.visible;
}
function probe(){const res:any[]=[];const cp=camera.position;
 const test=(idn:string,o:THREE.Object3D)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const box=new THREE.Box3().setFromObject(o);const c=box.getCenter(V());const sz=box.getSize(V());const q=c.clone().project(camera);const lo=box.min.clone().project(camera),hi=box.max.clone().project(camera);if(q.z<1)res.push({id:idn,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(cp).toFixed(1),w:+sz.x.toFixed(1)});void lo;void hi;};
 test('sign-gate',SIGN0);test('sign-coaster',SIGN2);if(WOMAN.root.visible)test('shirt',WOMAN.torso);
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;
 look(L_SUN);
 let c=journey(MOVES,f,0);{const dc=Q.get('cam');if(dc){const a=dc.split(',').map(Number);c=camR([a[0],a[1],a[2]],[a[3],a[4],a[5]],a[6]||44,1.2,0);}}applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);
 place(f);scene.updateMatrixWorld(true);
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==18){Object.assign(shc,{left:-18,right:18,top:18,bottom:-18,far:90});shc.updateProjectionMatrix();}
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);scene.updateMatrixWorld(true);
 for(const fn of AFTER)fn();scene.updateMatrixWorld(true);
 // held props follow hands after the beans are posed
 const sh=SHOTS[shotIdx(t)];void sh;
 Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
