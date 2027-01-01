import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd,halos} from '../../engine/kit';
import {Bean,v5,CEL,type CastOptions} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {sparks,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryEnv,warmLibrary,libraryMaterial} from '../../templates/library/library';
import * as PR from '../../engine/tprops';
import * as TW from './tower';
import words0 from './audio/words.json';
// "Does the Eiffel Tower grow 15 cm in summer?" Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(34.8);
const PUNCT:Record<number,string>={4:'.',7:',',11:'.',17:',',24:'.',31:'.',39:'.',45:'?',55:'.',59:',',60:',',69:'.',73:',',81:'.',85:',',92:'.',96:'.',101:'.',105:':',110:'?',112:'.',114:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const lerp=PR.lerp;
/** smooth piecewise value: pts=[[t,v],...] eased (smootherstep) between neighbours */
const kv=(t:number,pts:number[][])=>{if(t<=pts[0][0])return pts[0][1];for(let i=1;i<pts.length;i++){if(t<pts[i][0]){const a=pts[i-1],b=pts[i];return a[1]+(b[1]-a[1])*smooth((t-a[0])/(b[0]-a[0]));}}return pts[pts.length-1][1];};
// ---- world layout. Tower at the origin (90 tall). Park lawn runs to +z. Stage (signs + banner) at z=44. Thermometer left of the front-left leg. Iron bars station on the right.
const STAGE=[0,0,44],THP=[-13.6,0,21.5],BARX=40,HOSTP=[-7.2,0,24.6];
const POLE=[9,0,-9];
const RC=6.5;                                   // exaggerated tip radius (units); the real circle is 15 cm
const CUT=[0,1.55,2.75,3.85,5.10,6.05,7.90,9.15,10.34,11.10,12.88,14.40,15.40,16.88,18.00,19.25,20.90,22.25,23.55,24.73,26.00,27.82,29.05,30.12,31.20,32.95];
const shotAt=(t:number)=>{let i=0;for(let k=0;k<CUT.length;k++)if(t>=CUT[k])i=k;return i;};
// ---- time state (pure functions of t)
const SUNEL_DAY=.751,SUNEL_GOLD=.334;
const sunAz=(t:number)=>t<14.40?.95:t<20.9?Math.PI:t<24.73?Math.PI+2*Math.PI*smooth((t-20.9)/3.45):t<26.0?.95:t<27.82?.95:2.75;
const sunEl=(t:number)=>t<14.40?SUNEL_DAY:(t<24.73?SUNEL_GOLD:t<27.82?SUNEL_DAY:SUNEL_GOLD);
const isGold=(t:number)=>(t>=14.40&&t<24.73)||t>=27.82;
const sunV=(t:number)=>{const a=sunAz(t),e=sunEl(t);return V(Math.cos(a)*Math.cos(e),Math.sin(e),Math.sin(a)*Math.cos(e));};
const leanAmp=(t:number)=>kv(t,[[0,0],[19.25,0],[20.7,1],[24.7,1],[24.73,0],[99,0]]);
const windAmp=(t:number)=>kv(t,[[0,0],[26.0,.0],[26.4,1],[27.8,1],[27.82,0],[29.05,.0],[29.5,1],[30.12,.8],[32.0,.5],[34.8,.4]]);
function towerState(t:number):TW.TowerState{
 const a=sunAz(t),sx=Math.cos(a),sz=Math.sin(a);
 const amp=leanAmp(t);let lx=-RC*amp*sx,lz=-RC*amp*sz;
 const w=windAmp(t);const sw=Math.sin(t*(t<28?4.1:2.7));lx+=w*(t<28?2.6:3.0)*sw;lz+=w*.4*Math.sin(t*3.1+1);
 let g=0;
 g+=kv(t,[[0,0],[2.75,0],[3.7,.028],[3.85,0]]);                                       // shot 2: grows (exaggerated)
 g+=kv(t,[[24.7,0],[24.73,0],[25.1,-.02],[26.0,-.02],[26.01,0]]);                      // winter: shrinks a hair
 const gl=kv(t,[[0,0],[18.0,0],[19.0,.05],[19.25,.05],[20.5,0],[99,0]]);
 const heat=kv(t,[[0,0],[15.5,0],[16.9,.55],[18.0,1],[24.7,1],[24.73,0],[99,0]]);
 const cold=kv(t,[[24.7,0],[24.73,1],[25.99,1],[26.0,0],[99,0]]);
 return {g,gl,lx,lz,sx,sz,heat,cold};}
const tipOf=(t:number)=>{const s=towerState(t);const hh=TW.H*(1+(s.g||0));return V(s.lx!,hh,s.lz!);};
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.5]},bloom:.4});
camera.far=1600;camera.updateProjectionMatrix();
const L_DAY={h:['#cfe6ff','#a8b890'] as [string,string],hi:1.2,k:'#fff1d2',ki:3.0,kp:[-6,16,9,0,0] as number[],r:'#ffe0b0',ri:.5,env:.8,bg:'#9cc8f0',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.45,.62,.64]};
const L_GOLD={h:['#ffcfa0','#6a4a78'] as [string,string],hi:1.0,k:'#ffb468',ki:3.0,kp:[-6,9,9,0,0] as number[],r:'#ff7a4a',ri:.8,env:.7,bg:'#e0805a',lit:'#ffe2c0',shade:'#7a4a98',rimc:'#ff8a5a',dir:[.7,.3,.5]};
const L_WIN={h:['#c8dcff','#9fb2d6'] as [string,string],hi:1.15,k:'#e4eeff',ki:2.4,kp:[-6,14,9,0,0] as number[],r:'#b8d0ff',ri:.6,env:.8,bg:'#b8cce8',lit:'#f2f6ff',shade:'#7a8ac8',rimc:'#cfe0ff',dir:[.45,.62,.64]};
const MODELS=['nature.tree_default','nature.tree_oak','nature.tree_detailed','nature.plant_bushLarge','nature.flower_redA','nature.flower_yellowA','citycom.building-c','citycom.building-f','citycom.building-h','citycom.building-k','citycom.low-detail-building-a','citycom.low-detail-building-d','citycom.low-detail-building-g','ph.street_lamp_01','furn.bench'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','qwantani_late_afternoon_puresky','PavingStones092','Gravel022']);
const skyDay=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:true,envIntensity:.8,rotation:0});
const skyGold=await libraryEnv(scene,renderer,'qwantani_late_afternoon_puresky',{background:true,envIntensity:.7,rotation:0});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const {std,bx,sph,cyl,cv,tex}=PR;
scene.fog=new THREE.Fog('#dcecf4',200,900);
// ================= GROUND, PLAZA, PATHS, LAWN =================
const WORLD=new THREE.Group();scene.add(WORLD);
const grass=cv(512,512,(x,w,h)=>{x.fillStyle='#6fae48';x.fillRect(0,0,w,h);for(let i=0;i<500;i++){x.fillStyle=['#5f9c3c','#82bf56','#74b04a','#8cc660'][i%4];x.globalAlpha=.4;x.beginPath();x.ellipse(rnd(i)*w,rnd(i+9)*h,6+rnd(i+3)*26,4+rnd(i+5)*14,rnd(i)*3,0,7);x.fill();}x.globalAlpha=1;});
const stripes=cv(512,512,(x,w,h)=>{for(let i=0;i<8;i++){x.fillStyle=i%2?'#7cc450':'#5fa63e';x.fillRect(0,i*h/8,w,h/8);}for(let i=0;i<300;i++){x.fillStyle='rgba(255,255,255,.05)';x.fillRect(rnd(i)*w,rnd(i+4)*h,3,10);}});
let SNOW:THREE.Mesh;
{const gp=new THREE.Mesh(new THREE.PlaneGeometry(2000,2000),new THREE.MeshStandardMaterial({map:tex(grass,[110,110]),roughness:1}));gp.rotation.x=-Math.PI/2;gp.position.set(0,-.08,0);gp.receiveShadow=true;gp.userData.noInk=true;WORLD.add(gp);
 const lw=new THREE.Mesh(new THREE.PlaneGeometry(120,300),new THREE.MeshStandardMaterial({map:tex(stripes,[1,12]),roughness:1}));lw.rotation.x=-Math.PI/2;lw.position.set(0,-.04,170);lw.receiveShadow=true;lw.userData.noInk=true;WORLD.add(lw);
 const pv=new THREE.Mesh(new THREE.PlaneGeometry(64,64),libraryMaterial('PavingStones092',10,10,{look:'stylised',tint:'#e8dcc4',bright:1.15}));pv.rotation.x=-Math.PI/2;pv.position.set(0,.02,0);pv.receiveShadow=true;pv.userData.noInk=true;WORLD.add(pv);
 const gv=libraryMaterial('Gravel022',10,40,{look:'stylised',tint:'#e6d4b0',bright:1.25});
 for(const s of[-1,1]){const p=new THREE.Mesh(new THREE.PlaneGeometry(6,300),gv);p.rotation.x=-Math.PI/2;p.position.set(s*20,0,180);p.receiveShadow=true;p.userData.noInk=true;WORLD.add(p);}
 const mp=new THREE.Mesh(new THREE.PlaneGeometry(10,300),gv);mp.rotation.x=-Math.PI/2;mp.position.set(0,0,182);mp.receiveShadow=true;mp.userData.noInk=true;WORLD.add(mp);
 SNOW=new THREE.Mesh(new THREE.PlaneGeometry(2000,2000),new THREE.MeshStandardMaterial({color:'#f4f8ff',roughness:.9,transparent:true,opacity:1}));SNOW.rotation.x=-Math.PI/2;SNOW.position.set(0,.12,0);SNOW.receiveShadow=true;SNOW.userData.noInk=true;SNOW.visible=false;WORLD.add(SNOW);}
// trees in rows along the lawn, lamps, benches, bushes, and a cream city skyline behind the tower
const treeList:THREE.Object3D[]=[];
{const names=['nature.tree_default','nature.tree_oak','nature.tree_detailed'];const greens=['#5b9a4c','#4f8a3c','#6a9c44','#78a64a'];let n=0;
 for(let r=0;r<2;r++)for(let i=0;i<14;i++){const z=64+i*13+rnd(i+r*9)*3,x=(r?1:-1)*(34+rnd(i+r*3)*2);if(n>=26)break;n++;
  const t=M(names[(i+r)%3],{height:9+rnd(i*3+r)*3,at:[x,0,z],ry:rnd(i+r)*6,parent:WORLD,hue:greens[(i+r)%4],hueMix:.7});treeList.push(t);}
 for(const [x,z,h] of[[-52,6,9],[-50,-14,10],[66,-26,10],[72,26,9],[-36,-30,10],[38,-34,9]] as number[][]){const t=M(names[Math.abs(x)%3],{height:h,at:[x,0,z],ry:x,parent:WORLD,hue:greens[Math.abs(z)%4],hueMix:.7});treeList.push(t);}
 for(const z of[56,76,98,120])for(const s of[-1,1]){M('ph.street_lamp_01',{height:7.4,at:[s*24,0,z],ry:s>0?Math.PI/2:-Math.PI/2,parent:WORLD});}
 for(const [x,z,ry] of[[-17,50,Math.PI/2],[17,50,-Math.PI/2],[-24,36,Math.PI/2],[24,36,-Math.PI/2]] as number[][])M('furn.bench',{length:3.6,at:[x,0,z],ry,parent:WORLD,hue:'#6a4a30',hueMix:.35});
 for(let i=0;i<14;i++){const x=-60+i*9+rnd(i)*3,z=32+rnd(i+5)*5;if(Math.abs(x)<18&&z>36)continue;M('nature.plant_bushLarge',{height:1.6+rnd(i)*.6,at:[x,0,z],ry:rnd(i)*6,parent:WORLD,hue:'#3f8a42',hueMix:.5});}
 const bl=['citycom.building-c','citycom.building-f','citycom.building-h','citycom.building-k','citycom.low-detail-building-a','citycom.low-detail-building-d','citycom.low-detail-building-g'];
 const cream=['#ecdcb8','#e0cba0','#f0e4c8','#d8c8a4'];
 for(let i=0;i<18;i++){const x=-170+i*20+rnd(i)*6,z=-150-rnd(i+7)*20;M(bl[i%7],{height:14+rnd(i+3)*8,at:[x,0,z],ry:0,parent:WORLD,hue:cream[i%4],hueMix:.55});}
 for(let i=0;i<10;i++){for(const s of[-1,1]){const x=s*(110+rnd(i+s)*10),z=-100+i*20;M(bl[(i+2)%7],{height:13+rnd(i+13)*8,at:[x,0,z],ry:s>0?-Math.PI/2:Math.PI/2,parent:WORLD,hue:cream[(i+1)%4],hueMix:.55});}}
 for(let i=0;i<26;i++){const x=-70+rnd(i+40)*140,z=-40+rnd(i+41)*10;if(Math.abs(x)<20)continue;M('nature.flower_redA',{height:.8,at:[x,0,z+60+rnd(i)*40],parent:WORLD,hue:i%2?'#ff5a6a':'#ffd23f',hueMix:.8});}}
// ================= THE TOWER =================
const TOWER=TW.makeTower();scene.add(TOWER.g);
// tower banner (brand mark) standing on the first platform, facing +z
const BAN1=brandSign({w:11.2,h:3.0,style:'banner',bg:'#ffd23f',glow:1.08});scene.add(BAN1);
const BAN1B=bx(11.7,3.5,.4,std('#20142a',.6),0,0,0,scene);
for(const s of[-1,1])bx(.35,2.6,.35,std('#20142a',.6),s*5.3,-1.0,-.1,BAN1B);
// ================= PROPS =================
// thermometer
const THERMO=(()=>{const g=new THREE.Group();g.position.set(THP[0],0,THP[2]);
 cyl(1.5,1.5,.4,std('#5a4a60',.6),0,.2,0,g,24);bx(1.7,6.6,.34,std('#f6efe0',.5),0,3.7,-.12,g);
 for(let i=0;i<14;i++)bx(i%5===0?.8:.5,.1,.1,std('#20142a',.6),-.62,1.4+i*.36,.12,g);
 const glass=new THREE.Mesh(new THREE.CylinderGeometry(.38,.38,5.4,16),new THREE.MeshStandardMaterial({color:'#dff4ff',transparent:true,opacity:.45,roughness:.2}));glass.position.set(0,4.0,.1);g.add(glass);
 const bulb=sph(.85,std('#ff3a2a',.35,0,.3),0,1.15,.1,[1,1,1],g);
 const liq=new THREE.Mesh(new THREE.CylinderGeometry(.22,.22,1,12),new THREE.MeshStandardMaterial({color:'#ff3a2a',roughness:.3,emissive:new THREE.Color('#ff3a2a'),emissiveIntensity:.35}));liq.castShadow=true;g.add(liq);
 const board=PR.board(2.9,1.5,()=>{},{frame:'#20142a'});board.g.position.set(-2.8,3.7,.1);g.add(board.g);let lk='';
 const set=(lv:number)=>{const t=-10+55*lv,hh=.2+4.9*lv;liq.scale.y=hh;liq.position.set(0,1.3+hh/2,.1);const cold=t<8;const col=cold?'#3aa0ff':'#ff3a2a';(liq.material as THREE.MeshStandardMaterial).color.set(col);(liq.material as THREE.MeshStandardMaterial).emissive.set(col);(bulb.material as THREE.MeshStandardMaterial).color.set(col);(bulb.material as THREE.MeshStandardMaterial).emissive.set(col);
  const k=Math.round(t)+'';if(k!==lk){lk=k;board.redraw((c,w,h)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle=cold?'#6ac8ff':'#ffd23f';c.lineWidth=h*.05;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);PR.fitText(c,Math.round(t)+'°C',w/2,h*.54,w*.84,h*.7,cold?'#8ad8ff':t>=30?'#ff7a5a':'#ffffff','#050a18',900,.08);});}};
 return {g,set};})();
scene.add(THERMO.g);
// height ruler pole behind the tower top, with a red reference arm at the original height
const RULER=new THREE.Group();RULER.position.set(POLE[0],0,POLE[2]);scene.add(RULER);
{cyl(.22,.22,98,std('#f0f0f0',.5),0,49,0,RULER,10);bx(.9,.5,.9,std('#20142a',.6),0,.25,0,RULER);
 for(let i=0;i<=30;i++){const y=80+i*.5;bx(i%2?.5:.9,.09,.09,std('#20142a',.6),0,y,.28,RULER).position.x=i%2?.2:.35;}
 bx(.1,.5,.1,std('#ff3a2a',.5,0,.6),0,90,0,RULER);
 const arm=PR.bx(8.4,.16,.16,new THREE.MeshBasicMaterial({color:new THREE.Color('#ff3a2a').multiplyScalar(1.6),toneMapped:false}),-4.2,90,0,RULER);arm.rotation.y=Math.PI/4;arm.position.set(-3.0,90,3.0);arm.userData.noInk=true;RULER.userData.arm=arm;}
// iron bars station: a wall, a COLD bar and a HOT bar that stretches
const BARS=new THREE.Group();BARS.position.set(BARX,0,18);scene.add(BARS);
const coldBarMat=std('#4a78c8',.35,.4,.12),hotBarMat=new THREE.MeshBasicMaterial({color:new THREE.Color(.3,.45,.82),toneMapped:false});
const barA=new THREE.Group(),barB=new THREE.Group();barA.position.set(.8,4.9,0);barB.position.set(.8,2.7,0);BARS.add(barA,barB);
bx(1,.9,1.5,coldBarMat,.5,0,0,barA);const hb=bx(1,.9,1.5,hotBarMat,.5,0,0,barB);hb.userData.noInk=false;
bx(1.6,7.4,3.2,std('#b34a34',.8),0,3.7,0,BARS);for(const y of[2.7,4.9]){bx(.8,1.4,2.0,std('#3a3f4c',.5,.4),.9,y,0,BARS);}
bx(11,.4,3.0,std('#5a4a60',.7),5.5,.2,0,BARS);
bx(.22,7.6,.22,std('#ffd23f',.5,0,.4),8.8,3.8,1.0,BARS);bx(.22,.22,2.0,std('#ffd23f',.5,0,.4),8.8,7.6,.0,BARS);
bx(.5,2.3,2.4,std('#5a4a60',.6),8.8,1.1,-.2,BARS);bx(.9,.5,2.4,std('#5a4a60',.6),.2,.25,0,BARS);
const BARA_LABEL_Y=6.9;
// sign stage: two signs, rulers, banner
const lab=(txt:string,bg:string,w=5.4,h=1.8,fg='#ffffff',ink='#20142a',legH=0)=>{const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,'#ffd23f')(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.64,fg,ink,900,.09);},{frame:'#2a1a12',legH});b.g.visible=false;scene.add(b.g);return b;};
const signFace=(l1:string,l2:string,bg:string,ink:string)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{PR.frameDraw(bg,'#ffe9b0')(c,w,h);PR.fitText(c,l1,w/2,h*.27,w*.86,h*.22,'#ffe9b0',ink,900,.1);PR.fitText(c,l2,w/2,h*.62,w*.9,h*.46,'#ffffff',ink,900,.08);};
const SIGN1=PR.board(3.7,3.0,signFace('POPULAR:','15 CM','#c0392b','#2a0a00'),{frame:'#2a1a12',legH:1.7});
const SIGN2=PR.board(3.7,3.0,signFace('OFFICIAL SITE:','A FEW MM','#1c4f8a','#08203a'),{frame:'#2a1a12',legH:1.7});
SIGN1.g.position.set(STAGE[0]-3.4,3.3,STAGE[2]);SIGN2.g.position.set(STAGE[0]+3.4,3.3,STAGE[2]);
const signCTA=(n:string,w:string,bg:string,ink:string)=>(c:CanvasRenderingContext2D,W_:number,H_:number)=>{PR.frameDraw(bg,'#ffe9b0')(c,W_,H_);PR.fitText(c,n,W_*.2,H_*.52,W_*.3,H_*.84,'#ffd23f',ink,900,.08);PR.fitText(c,w,W_*.62,H_*.52,W_*.64,H_*.5,'#ffffff',ink,900,.1);};
for(const s of[SIGN1,SIGN2]){s.g.visible=false;scene.add(s.g);}
const RULER1=new THREE.Group(),RULER2=new THREE.Group();RULER1.position.set(STAGE[0]-6.5,0,STAGE[2]+1.4);RULER2.position.set(STAGE[0]+6.5,0,STAGE[2]+1.4);scene.add(RULER1,RULER2);
const mkRule=(len:number,g:THREE.Group,n:number)=>{const r=new THREE.Group();g.add(r);bx(.7,1,.18,std('#ffd23f',.5,0,.3),0,.5,0,r);for(let i=0;i<=n;i++){const k=i/n;const t=bx(i%5===0?.46:.28,.07/Math.max(1,len)*2,.2,std('#20142a',.6),-.1,k,.1,r);t.scale.y=Math.max(.5,.15/len*8);}return r;};
const R1=mkRule(5.4,RULER1,15);R1.scale.y=5.4;const R2=mkRule(.4,RULER2,4);R2.scale.y=.4;
RULER1.visible=RULER2.visible=false;
const STG=new THREE.Group();STG.position.set(STAGE[0],0,STAGE[2]);scene.add(STG);STG.visible=false;
const BANNER=new THREE.Group();BANNER.position.set(STAGE[0],0,STAGE[2]-.6);scene.add(BANNER);BANNER.visible=false;
{const p=brandSign({w:11.2,h:3.1,style:'banner',bg:'#ffd23f',glow:1.08});p.position.set(0,12.8,0);BANNER.add(p);bx(11.7,3.6,.4,std('#20142a',.6),0,12.8,-.25,BANNER);for(const s of[-1,1])cyl(.3,.3,14.4,std('#6a4020',.7),s*5.75,7.2,-.3,BANNER);}
const brandSigns:THREE.Object3D[]=[BANNER.children[0],BAN1];
// glow props
const glyph=(txt:string,fg='#ffd23f',bg='#20142a')=>{const c=cv(256,256,(x,w,h)=>{x.fillStyle=bg;x.beginPath();x.arc(w/2,h/2,h*.46,0,Math.PI*2);x.fill();x.lineWidth=h*.04;x.strokeStyle='#ffffff';x.stroke();PR.fitText(x,txt,w/2,h*.54,w*.6,h*.7,fg,'#08040f',900,.06);});
 const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.MeshBasicMaterial({map:tex(c),transparent:true,toneMapped:false}));m.userData.noInk=true;(m.material as THREE.MeshBasicMaterial).color.setScalar(1.15);return m;};
const QM=glyph('?');QM.visible=false;scene.add(QM);
const glowM=(r:number,g:number,b:number,op=1)=>{const m=new THREE.MeshBasicMaterial({color:new THREE.Color(r,g,b),toneMapped:false,transparent:op<1,opacity:op,depthWrite:op>=1});return m;};
// dimension line up the tower (330 M)
const DIM=new THREE.Group();DIM.position.set(23,0,23);scene.add(DIM);DIM.visible=false;
const dimBar=new THREE.Mesh(new THREE.CylinderGeometry(.28,.28,1,10),glowM(3,2.4,.5));dimBar.userData.noInk=true;dimBar.layers.set(3);DIM.add(dimBar);
const dimCone=new THREE.Mesh(new THREE.ConeGeometry(.9,1.8,14),glowM(3,2.4,.5));dimCone.layers.set(3);DIM.add(dimCone);
// sun, beams, plan wedges
const SUNSPR=halos(scene)(0,0,0,80,'#fff0c0',.55);const SUNCORE=halos(scene)(0,0,0,26,'#ffffff',.9);
const BEAMS=new THREE.Group();scene.add(BEAMS);BEAMS.visible=false;
for(let i=0;i<6;i++){const c=new THREE.Mesh(new THREE.CylinderGeometry(.9,.9,160,10,1,true),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffd27a').multiplyScalar(1.4),transparent:true,opacity:.2,toneMapped:false,depthWrite:false,blending:THREE.AdditiveBlending,fog:false}));c.layers.set(3);BEAMS.add(c);}
const WEDGES=new THREE.Group();WEDGES.position.y=.18;scene.add(WEDGES);WEDGES.visible=false;
{const R=48;const tri=(pts:number[][],col:string,op:number)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pts.flatMap(p=>[p[0],0,p[1]]),3));g.setIndex([0,1,2]);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:op,side:THREE.DoubleSide,toneMapped:false,depthWrite:false}));m.layers.set(3);return m;};
 WEDGES.add(tri([[0,0],[-R,R],[-R,-R]],'#ffc23a',.62),tri([[0,0],[R,-R],[R,R]],'#2a3a8a',.42),tri([[0,0],[-R,R],[R,R]],'#2a3a8a',.42),tri([[0,0],[R,-R],[-R,-R]],'#2a3a8a',.42));
 for(const a of[Math.PI/4,-Math.PI/4]){const l=new THREE.Mesh(new THREE.BoxGeometry(2*R*1.42,.12,.5),new THREE.MeshBasicMaterial({color:'#ffffff',toneMapped:false}));l.rotation.y=a;l.layers.set(3);WEDGES.add(l);}}
// ring trace (beads) + dimension arrow + tip bead
const NB=170;const beads=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.17,1),glowM(3.2,2.6,.6),NB);beads.frustumCulled=false;beads.layers.set(3);scene.add(beads);
const tipBead=new THREE.Mesh(new THREE.IcosahedronGeometry(.5,1),glowM(4,3.2,.8));tipBead.layers.set(3);scene.add(tipBead);
const RDIM=new THREE.Group();scene.add(RDIM);RDIM.visible=false;
{const m=glowM(3,3,3);const sh=new THREE.Mesh(new THREE.CylinderGeometry(.09,.09,2*RC-1.6,8),m);sh.rotation.z=Math.PI/2;sh.layers.set(3);RDIM.add(sh);for(const s of[-1,1]){const c=new THREE.Mesh(new THREE.ConeGeometry(.3,.8,12),m);c.rotation.z=-s*Math.PI/2;c.position.x=s*(RC-.4);c.layers.set(3);RDIM.add(c);}}
// push arrows / stretch arrows
const PUSH=[0,1,2,3].map(()=>{const a=PR.arrow3(9,'#ffd23f',.5);a.rotation.z=-Math.PI/2;a.visible=false;scene.add(a);return a;});
const STRETCH=[0,1,2].map(()=>{const a=PR.arrow3(6,'#ffd23f',.35);a.visible=false;scene.add(a);return a;});
// blueprint curve + backdrop for the curved legs
const CURVE=new THREE.Group();scene.add(CURVE);CURVE.visible=false;const curveSegs:THREE.Mesh[]=[];
{const m=glowM(.5,2.6,3.4);const N=34;for(let i=0;i<N;i++){const s=new THREE.Mesh(new THREE.CylinderGeometry(.36,.36,1,8),m);s.layers.set(3);CURVE.add(s);curveSegs.push(s);}}
const BLUE=PR.board(70,70,(c,w,h)=>{c.fillStyle='#12306a';c.fillRect(0,0,w,h);c.strokeStyle='rgba(180,220,255,.5)';c.lineWidth=2;for(let i=0;i<=28;i++){c.beginPath();c.moveTo(i*w/28,0);c.lineTo(i*w/28,h);c.moveTo(0,i*h/28);c.lineTo(w,i*h/28);c.stroke();}c.strokeStyle='rgba(220,240,255,.85)';c.lineWidth=5;c.setLineDash([22,14]);c.beginPath();for(let y=0;y<=1;y+=.02){const yy=y*90;const x=(TW.hw(yy)/30)*w*.5+w*.5,py=h*(1-y*.92)-h*.02;y?c.lineTo(x,py):c.moveTo(x,py);}c.stroke();c.beginPath();for(let y=0;y<=1;y+=.02){const yy=y*90;const x=-(TW.hw(yy)/30)*w*.5+w*.5,py=h*(1-y*.92)-h*.02;y?c.lineTo(x,py):c.moveTo(x,py);}c.stroke();c.setLineDash([]);},{frame:'#12306a'});BLUE.g.visible=false;scene.add(BLUE.g);
// flakes + wind streaks + heat shimmer
const NF=420;const flakes=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.1,0),new THREE.MeshBasicMaterial({color:'#ffffff',toneMapped:false}),NF);flakes.frustumCulled=false;flakes.layers.set(3);flakes.visible=false;scene.add(flakes);
const windS=PR.streaks(80,{x0:-70,x1:70,y0:3,y1:80,z0:10,z1:46},[1,0,.1],5,.09,'#ffffff',3);windS.im.visible=false;scene.add(windS.im);
const shimL=PR.streaks(30,{x0:-22,x1:-8,y0:1,y1:24,z0:8,z1:26},[0,1,0],1.5,.16,'#ffd9a0',5);shimL.im.visible=false;scene.add(shimL.im);
const shimB=PR.streaks(26,{x0:BARX+.5,x1:BARX+9,y0:4,y1:10,z0:16,z1:20},[0,1,0],2,.06,'#ffd9a0',7);shimB.im.visible=false;scene.add(shimB.im);
// ================= CAST =================
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HOSTSUIT='#2f63e6';
const HOST=bean({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.25,y:.84}),hair:'slick',hairColor:'#3a2418',headwear:'flatcap',hwColor:'#c0392b',hwBrim:'#8a2418',pants:'#2a3a52',seed:3} as any);
const BEANS=[HOST];BEANS.forEach(b=>{b.noBlinkUntil=0;});
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const ST=POSES.stand.pose;
K(HOST,0,'beam',{...ST,rh:[.55,1.6,.25],hy:.45,lean:-.1},0);K(HOST,1.3,'beam',{...ST,rh:[.6,1.65,.3],hy:.5,lean:-.12},6);K(HOST,1.7,'alert',{...ST,rh:[.5,.5,.5],hy:-.5},8);K(HOST,2.2,'sheepish',{...POSES.shrug.pose,hy:-.4},8);
K(HOST,7.9,'unimpressed',{...POSES.armsCrossed.pose,hy:.1},6);K(HOST,9.1,'alert',{...ST,lh:[-1.0,.9,.5],twist:.2,hy:.5},8);K(HOST,10.3,'glare',{...ST,rh:[1.0,.9,.5],twist:-.2,hy:-.5},8);
for(let t=11.6,k=0;t<12.8;t+=.4,k++)K(HOST,t,k%2?'unimpressed':'alert',{...ST,hy:k%2?-.55:.55,lean:.04},5);
K(HOST,12.9,'think',{...POSES.thinkChin.pose},8);
K(HOST,29.0,'smug',{...ST,hy:0,hp:0},0);for(let t=29.15,k=0;t<30.1;t+=.34,k++)K(HOST,t,'smug',{...ST,hp:k%2?-.04:.22,lh:[-.44,.3,-.04],rh:[.44,.3,-.04]},4);
K(HOST,30.12,'beam',{...ST},0);K(HOST,T(103)-.1,'idea',{...ST,lh:[-1.0,.95,.4],rh:[.36,-.28,.06],twist:.15},6);K(HOST,T(105)-.1,'idea',{...ST,rh:[1.0,.95,.4],lh:[-.36,-.28,.06],twist:-.15},6);
K(HOST,31.3,'sheepish',{...POSES.shrug.pose},8);K(HOST,32.2,'alert',{...ST,rh:[.5,.7,.5],hy:.2},8);
K(HOST,T(111)-.1,'beam',{...ST,lh:[-1.0,.95,.4],twist:.15},6);K(HOST,T(113)-.1,'smug',{...ST,rh:[1.0,.95,.4],twist:-.15},6);K(HOST,34.1,'smug',{...POSES.proud.pose},10);
// ================= CAMERA =================
const cam=(pos:P,look:P,fov=62,dof=2,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
type Spec={pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,roll?:[number,number]};
const SHOTS:Spec[]=[
 /*0 hook: low, hard push up the leg*/ {pos:[[-5.6,.9,29.6],[-11.4,2.7,22.2]],look:[[-12,3.6,16],[-14.2,10.5,14.6]],fov:[66,62],e:ease.out},
 /*1 thermometer climbs*/ {pos:[[-4.6,2.0,34.5],[-6.4,3.0,33.5]],look:[[-13.0,3.2,21.5],[-13.2,4.2,21.5]],fov:[56,52]},
 /*2 the top rises against a fixed ruler*/ {pos:[[-20,76,36],[-14,84,34]],look:[[1,86,0],[1,90,0]],fov:[44,40]},
 /*3 330 M: crane up the tower*/ {pos:[[10,3,38],[16,50,64]],look:[[0,6,0],[0,48,0]],fov:[60,56],e:ease.inOut},
 /*4 macro on the lattice*/ {pos:[[-21,5,25.5],[-19,8.4,22.6]],look:[[-13.8,6.2,14.8],[-13.8,9,14.8]],fov:[40,38]},
 /*5 cold bar vs hot bar*/ {pos:[[BARX+10,3.4,42],[BARX+13,4.2,38]],look:[[BARX+5.2,3.8,18],[BARX+5.6,3.9,18]],fov:[52,48]},
 /*6 popular sign*/ {pos:[[-14,1.6,57],[-9.2,2.4,52.6]],look:[[-3,3.2,44],[-3.6,3.3,44]],fov:[54,50]},
 /*7 15 cm ruler*/ {pos:[[-9.8,2.9,55.4],[-8.2,3.2,53.6]],look:[[-4.4,3.4,44],[-4.1,3.6,44]],fov:[52,50]},
 /*8 official site*/ {pos:[[10.4,2.4,55.4],[8.8,2.6,53.6]],look:[[4.4,2.8,44],[4.1,2.8,44]],fov:[52,50]},
 /*9 host between the signs*/ {pos:[[-7,3.4,72],[5,3.8,66]],look:[[0,4.6,44],[0,4.8,44]],fov:[56,54]},
 /*10 where does 15 come from: crane up to the tower*/ {pos:[[-9,2.6,54],[-3,28,68]],look:[[-3.4,4.6,44],[0,40,0]],fov:[54,56],e:ease.inOut},
 /*11 golden sun behind the lattice*/ {pos:[[58,2.2,8],[50,3.4,5]],look:[[-25,17,2],[-30,22,0]],fov:[60,58]},
 /*12 plan view: one of four sides*/ {pos:[[0,128,16],[0,112,10]],look:[[0,0,0],[0,0,0]],fov:[54,52]},
 /*13 the lit leg heats up*/ {pos:[[-35,9,36],[-27,12,28]],look:[[-14,12,14.5],[-14,16,14.5]],fov:[50,46]},
 /*14 the lit leg stretches*/ {pos:[[-31,5,42],[-31,32,44]],look:[[-9,16,10],[-7,40,8]],fov:[54,54]},
 /*15 the tower leans away*/ {pos:[[26,38,126],[-6,40,120]],look:[[0,46,0],[2,46,0]],fov:[52,52]},
 /*16 time-lapse wide*/ {pos:[[-48,26,108],[36,34,108]],look:[[0,44,0],[0,44,0]],fov:[54,54]},
 /*17 the top draws the circle*/ {pos:[[16,99,26],[-12,98,26]],look:[[0,90,0],[0,90,0]],fov:[48,48]},
 /*18 ring closed from above*/ {pos:[[0,119,7],[0,113,3]],look:[[0,90,0],[0,90,0]],fov:[50,50],roll:[-.12,.12]},
 /*19 winter: it shrinks*/ {pos:[[24,82,34],[19,86,30]],look:[[4,87,-2],[3,89,-2]],fov:[48,46]},
 /*20 wind: it sways*/ {pos:[[-36,8,74],[-20,26,70]],look:[[0,38,0],[0,44,0]],fov:[60,58]},
 /*21 curved legs, blueprint*/ {pos:[[-30,2,36],[-21,10,29]],look:[[-13,10,15],[-9,34,10]],fov:[54,52]},
 /*22 host nods, tower sways behind*/ {pos:[[1.0,1.9,10.45],[.55,2.2,10.25]],look:[[0,2.45,8.5],[0,2.55,8.5]],fov:[52,50]},
 /*23 comment: signs pop*/ {pos:[[-4,3,66],[-1.5,3.4,64.5]],look:[[0,4.4,44],[0,4.6,44]],fov:[56,56]},
 /*24 host asks*/ {pos:[[.8,2.4,46.1],[.45,2.45,45.85]],look:[[0,2.45,44],[0,2.5,44]],fov:[50,48]},
 /*25 pull-back reveal*/ {pos:[[0,3.6,62],[0,26,96]],look:[[0,5,44],[0,34,0]],fov:[54,56],e:ease.inOut},
];
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const k=(s.e||ease.drift)(clamp((f-F(a))/(F(b)-F(a))));const p=lerp3(s.pos[0],s.pos[1],k),l=lerp3(s.look[0],s.look[1],k);
 return cam(p,l,s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??2,s.roll?s.roll[0]+(s.roll[1]-s.roll[0])*k:0);}};});
const CAMQ=Q.get('cam');if(CAMQ){const c=CAMQ.split(',').map(Number);MOVES.length=0;MOVES.push({a:0,b:END,blend:0,at(){return cam([c[0],c[1],c[2]],[c[3],c[4],c[5]],c[6]||50,2);}});}
const cutFrames=CUT.map(F);
// ================= tags: floating labels anchored to a shot's camera (so they are always in frame) =================
type Tg={id:string,b:ReturnType<typeof PR.board>,shot:number,t0:number,pos:THREE.Vector3,fx:number,fy:number,dist:number,sc:number,follow:number,counter?:boolean};
const TAGS:Tg[]=[];
const camMid=(shot:number,k=.5)=>{if(CAMQ)return MOVES[0].at(0);const m=MOVES[shot];return m.at(Math.round(m.a+(m.b-m.a)*k));};
const basis=(c:Cam)=>{const fwd=c.look.clone().sub(c.pos).normalize();const right=new THREE.Vector3().crossVectors(fwd,V(0,1,0)).normalize();if(right.lengthSq()<1e-6)right.set(1,0,0);const up=new THREE.Vector3().crossVectors(right,fwd).normalize();return {fwd,right,up};};
const anchorPos=(c:Cam,dist:number,sx:number,sy:number)=>{const {fwd,right,up}=basis(c);const th=Math.tan(c.fov*Math.PI/360),vh=2*dist*th,vw=vh*W/H;return c.pos.clone().addScaledVector(fwd,dist).addScaledVector(right,sx*vw/2).addScaledVector(up,sy*vh/2);};
const tag=(id:string,shot:number,t0:number,txt:string,bg:string,w:number,h:number,dist:number,sx:number,sy:number,frac=.62,follow=0,fg='#ffffff',ink='#20142a')=>{
 const b=lab(txt,bg,w,h,fg,ink,0);const c=camMid(shot);const th=Math.tan(c.fov*Math.PI/360),vw=2*dist*th*W/H;const sc=frac*vw/w;
 const tg:Tg={id,b,shot,t0,pos:anchorPos(c,dist,sx,sy),fx:sx,fy:sy,dist,sc,follow};TAGS.push(tg);return tg;};
tag('exag1',2,2.85,'EXAGGERATED','#c0392b',7.4,1.5,30,0,.62,.74,.3);
const T330=tag('330',3,T(13)-.1,'0 M','#1c4f8a',5.6,2.4,26,0,.6,.7,1,'#ffd23f','#08203a');T330.counter=true;
tag('plaque',4,5.15,'PUDDLED IRON','#7a2a14',7,1.7,5,0,.62,.7,1,'#ffe9b0','#2a0a00');
const COLDT=lab('COLD','#1c4f8a',3.6,1.5,'#ffffff','#08203a'),HOTT=lab('HOT','#c0392b',3.2,1.5,'#ffffff','#2a0a00');
tag('exag2',14,18.1,'EXAGGERATED','#c0392b',7.4,1.5,30,0,.66,.74,1);
tag('exag3',15,19.3,'EXAGGERATED','#c0392b',7.4,1.5,60,0,.62,.8,1);
tag('1of4',12,T(54)-.05,'1 OF 4','#b8620a',5,2.4,30,0,.52,.62,0,'#fff2c0','#3a1800');
tag('15cm',18,23.55,'15 CM','#1c7a3e',5,2.4,34,0,.42,.6,0,'#ffffff','#082a14');
tag('winter',19,24.8,'WINTER','#1c4f8a',5.6,1.6,36,0,.66,.6,.5,'#ffffff','#08203a');
tag('wind',20,26.1,'STRONG WIND','#0a7a9a',7.4,1.6,80,0,.6,.7,.5);
tag('notstiff',21,T(95)-.05,'NOT STIFF','#c0392b',6.4,1.7,30,0,.6,.7,.8,'#ffffff','#2a0a00');
tag('btm',22,T(99)-.05,'BUILT TO MOVE','#1c7a3e',7,1.7,14,0,.62,.84,.2,'#ffffff','#082a14');
// ================= FX =================
const FX_LIST:any[]=[];
FX_LIST.push(sparks({at:F(7.3),origin:[BARX+5,2.6,19],dir:[0,1,.2],count:90,spread:1.2,speed:[3,10],life:[8,26],seed:5}));
const FXs=fxSet(...FX_LIST);scene.add(FXs.group);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const qy=(a:number)=>new THREE.Quaternion().setFromAxisAngle(V(0,1,0),a);
const put=(b:Bean,vis:boolean,x:number,z:number,ry:number,y=0)=>{b.root.visible=vis;if(vis){b.root.position.set(x,y,z);b.root.quaternion.copy(qy(ry));}};
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const bb=new THREE.Box3();
const tmpM=new THREE.Matrix4(),tmpQ=new THREE.Quaternion(),tmpS=new THREE.Vector3(),tmpP=new THREE.Vector3();
const ringBeads=(t:number)=>{const t0=20.95;let n=0;if(t>t0+.05&&t<24.73){const tt1=Math.min(t,24.45);for(let k=0;k<NB;k++){const u=k/(NB-1);const tp=tipOf(t0+(tt1-t0)*u);tmpP.set(tp.x,tp.y,tp.z);const s=.7+.5*Math.sin(Math.PI*u)+(t>24.2?.2:0);tmpM.compose(tmpP,tmpQ.identity(),tmpS.set(s,s,s));beads.setMatrixAt(k,tmpM);n++;}}
 beads.count=n;beads.instanceMatrix.needsUpdate=true;beads.visible=n>0;};
function place(f:number){const t=f/30;let sh=0;for(let k=0;k<cutFrames.length;k++)if(f>=cutFrames[k])sh=k;
 // ---- lighting-dependent scene state
 const gold=isGold(t),winter=t>=24.73&&t<26.0;
 SNOW.visible=winter;flakes.visible=winter;
 // ---- tower
 const st=towerState(t);TOWER.set(st);
 BAN1.visible=BAN1B.visible=true;{const p=TOWER.pt(0,TW.P1+2.05,TW.hw(TW.P1)+1.9);BAN1.position.set(p.x,p.y,p.z+.22);BAN1B.position.set(p.x,p.y-.05,p.z+.0);}
 // ---- thermometer reading: the hook climbs to hot, then winter drops it
 THERMO.set(kv(t,[[0,.52],[1.55,.58],[2.75,.9],[24.7,.9],[24.73,.1],[26.0,.1],[26.01,.72],[99,.72]]));
 // ---- ruler, bars, stage, plan, ring, curve visibility (per shot windows)
 RULER.visible=sh===2||sh===19;
 BARS.visible=sh===5;
 {const hot=smooth((t-T(23))/.7);hotBarMat.color.setRGB(.30+1.9*hot,.45+.2*hot,.82-.7*hot);barB.scale.x=8+1.5*smooth((t-T(23)-.1)/.6);barA.scale.x=8;
  const bs=barB.scale.x;void bs;shimB.im.visible=sh===5&&t>T(23);shimB.update(t,5,sh===5?smooth((t-T(23))/.4):0);}
 const stageOn=(sh>=6&&sh<=10)||sh>=23;STG.visible=stageOn;
 SIGN1.g.visible=SIGN2.g.visible=stageOn;BANNER.visible=stageOn&&!(sh>=6&&sh<=8);RULER1.visible=RULER2.visible=sh>=6&&sh<=10;
 if(stageOn){const cta=sh>=23;
  const f1=cta?signCTA('1','YES','#1c7a3e','#082a14'):signFace('POPULAR:','15 CM','#c0392b','#2a0a00');const f2=cta?signCTA('2','NEVER','#c0392b','#2a0a00'):signFace('OFFICIAL SITE:','A FEW MM','#1c4f8a','#08203a');
  const key1=(cta?'c':'p'),k1=(SIGN1 as any)._k;if(k1!==key1){(SIGN1 as any)._k=key1;SIGN1.redraw(f1);SIGN2.redraw(f2);}
  // pop-ins: sign 1 at "popular", sign 2 at "website"; CTA: 1 at "1", 2 at "2"; highlights at yes / never
  const t1=cta?T(103)-.15:T(25)-.1,t2=cta?T(105)-.15:T(35)-.1;
  const pk=(x:number)=>1+.14*Math.sin(clamp(x/.5)*Math.PI);
  const h1=cta?T(111):99,h2=cta?T(113):99;
  const pp=(t:number,t0:number)=>t<t0?.001:Math.min(1.06,pop((t-t0+.05)/.3));
  SIGN1.g.scale.setScalar(Math.max(.001,pp(t,t1)*(cta?pk(t-h1):1)));SIGN2.g.scale.setScalar(Math.max(.001,pp(t,t2)*(cta?pk(t-h2):1)));
  SIGN1.g.position.set(STAGE[0]-3.4,3.3,STAGE[2]);SIGN2.g.position.set(STAGE[0]+3.4,3.3,STAGE[2]);
  (SIGN1.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+(cta&&t>h1?.9*Math.exp(-(t-h1)*1.5)+.3:0));(SIGN2.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+(cta&&t>h2?.9*Math.exp(-(t-h2)*1.5)+.3:0));
  // rulers grow: 15 CM ruler at "fifteen", the tiny one at "few"
  R1.scale.y=.01+5.4*smooth((t-T(30)+.1)/.5);R2.scale.y=.01+.4*smooth((t-T(38)+.1)/.3);
  RULER1.visible=RULER2.visible=!cta&&sh>=6&&sh<=10;
  QM.visible=win(t,T(41),13.9);{const p=popS(t,T(41),1.12,.35);QM.scale.setScalar(1.6*p);QM.position.set(STAGE[0]-3.4,6.6+.15*Math.sin(t*5),STAGE[2]+.6);const c=MOVES[sh].at(f);QM.quaternion.copy(camera.quaternion);void c;}
 }
 else QM.visible=false;
 // ---- sun, beams, plan wedges
 const sv=sunV(t);const cp=MOVES[sh].at(f).pos;
 SUNSPR.position.copy(cp).addScaledVector(sv,700);SUNCORE.position.copy(SUNSPR.position);SUNSPR.visible=SUNCORE.visible=gold||t<14.40;
 SUNSPR.scale.setScalar((gold?160:110)*(1));SUNCORE.scale.setScalar(gold?52:36);
 BEAMS.visible=sh===12||sh===13;if(BEAMS.visible){const dir=sv.clone();const up=V(0,1,0);for(let i=0;i<BEAMS.children.length;i++){const c=BEAMS.children[i];const off=V(0,-0.0,0);const tgt=V(-16.5,3+i*3.2,-10+i*4.0).add(off);c.position.copy(tgt).addScaledVector(dir,80);c.quaternion.setFromUnitVectors(up,dir);}}
 WEDGES.visible=sh===12;
 // ---- dimension line (330 M), ring dim, ring/tip beads
 DIM.visible=sh===3;if(DIM.visible){const u=smooth((t-T(13))/.8),hh=Math.max(.01,TW.H*u);dimBar.scale.y=hh;dimBar.position.y=hh/2;dimCone.position.y=hh+.9;}
 {const tp=tipOf(t);tipBead.position.set(tp.x,tp.y+.2,tp.z);tipBead.visible=t>=20.9&&t<24.73;const bs=1+.2*Math.sin(t*14);tipBead.scale.setScalar(bs);
  RDIM.visible=sh===18||(sh===17&&t>23);RDIM.position.set(0,TW.H+.2,0);RDIM.rotation.y=0;ringBeads(t);}
 // ---- push / stretch arrows / curve / blueprint
 {const on=sh===15;PUSH.forEach((a,i)=>{a.visible=on;const w2=.6+.4*Math.sin(t*7+i);a.position.set(-30-2*Math.sin(t*6+i*2)+smooth((t-T(62))/.6)*6,18+i*18,6);a.scale.setScalar(.9+.1*w2);});
  const on2=sh===14;STRETCH.forEach((a,i)=>{a.visible=on2;const cy=((t*9+i*12)%30);a.position.set(-14.5-2.2,TOWER.pt(-14.5,8+cy,14.5).y-8+8+0,17.6);a.position.y=6+cy*1.2;a.scale.setScalar(1.0+.1*Math.sin(t*9+i));a.rotation.y=0;});}
 CURVE.visible=sh===21||sh===22;BLUE.g.visible=sh===21;
 if(CURVE.visible){const u=smooth((t-27.85)/1.0);const N=curveSegs.length;for(let i=0;i<N;i++){const y0=i/N*46,y1=(i+1)/N*46;const a=TOWER.pt(-TW.hw(y0)-.5,y0,TW.hw(y0)+.5),b=TOWER.pt(-TW.hw(y1)-.5,y1,TW.hw(y1)+.5);const s=curveSegs[i];s.visible=i/N<u;const d=b.clone().sub(a),L=d.length();s.position.copy(a).addScaledVector(d,.5);s.scale.set(1,L*1.04,1);s.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());}}
 if(BLUE.g.visible){const c=MOVES[21].at(f);const {fwd}=basis(c);const p=c.pos.clone().addScaledVector(fwd,70);BLUE.g.position.copy(V(-4,38,-30));BLUE.g.lookAt(c.pos);void p;}
 // ---- snow, wind streaks, heat shimmer, sway of trees
 if(winter){const c=MOVES[sh].at(f);const cx=c.pos.x,cy=c.pos.y,cz=c.pos.z;for(let i=0;i<NF;i++){const r1=rnd(i*3+1),r2=rnd(i*5+2),r3=rnd(i*7+3);const R=44;const x=cx+(((r1*2-1)*R+Math.sin(t*1.3+i)*.8+t*1.2)%R);const z=cz+(r2*2-1)*R*.7-8;const rangeY=60;const y=cy+rangeY/2-((r3*rangeY+t*(4+3*r1))%rangeY);tmpM.compose(tmpP.set(x,y,z),tmpQ.identity(),tmpS.set(1,1,1));flakes.setMatrixAt(i,tmpM);}flakes.instanceMatrix.needsUpdate=true;}
 windS.im.visible=sh===20||sh===22||sh===21;windS.update(t,26,windS.im.visible?1:0);
 {const heatOn=sh===13||sh===14;shimL.im.visible=heatOn;shimL.update(t,4,heatOn?1:0);}
 {const w=windAmp(t);const on=sh===20?1:0;treeList.forEach((o,i)=>{o.rotation.z=on*.09*Math.sin(t*5+i)*w;});}
 // ---- tags
 for(const g of TAGS){const [a,b]=[cutFrames[g.shot]/30,g.shot<CUT.length-1?cutFrames[g.shot+1]/30:END/30];const vis=t>=g.t0-.05&&t>=a&&t<b;g.b.g.visible=vis;if(!vis)continue;
  const c=MOVES[g.shot].at(f);const cur=anchorPos(c,g.dist,g.fx,g.fy);const p=g.pos.clone().lerp(cur,g.follow);p.y+=.12*Math.sin(t*3+g.shot);
  g.b.g.position.copy(p);g.b.g.lookAt(c.pos);g.b.g.scale.setScalar(g.sc*popS(t,g.t0));
  if(g.counter){const v=Math.round(330*smooth((t-T(13))/.72));const k='c'+v;if((g as any)._k!==k){(g as any)._k=k;g.b.redraw((cc,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(cc,w,h);PR.fitText(cc,v+' M',w/2,h/2,w*.9,h*.72,'#ffd23f','#08203a',900,.09);});}}}
 // COLD / HOT labels at the bars
 {const c=MOVES[5].at(f);COLDT.g.visible=sh===5&&t>=6.15;HOTT.g.visible=sh===5&&t>=T(23)-.3;
  for(const [L,y,t0,bg] of[[COLDT,BARA_LABEL_Y,6.15,0],[HOTT,.0,T(23)-.3,0]] as any[]){void bg;if(L.g.visible){L.g.position.set(BARX+5.0,y===0?.2+.95:y,18+1.8);L.g.lookAt(c.pos);L.g.scale.setScalar(.74*popS(t,t0));}}}
 // ---- cast
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 if(sh<=1)put(HOST,true,HOSTP[0],HOSTP[2],.31);
 else if(sh>=6&&sh<=10)put(HOST,true,STAGE[0],STAGE[2],0);
 else if(sh===22)put(HOST,true,0,8.5,0);
 else if(sh>=23)put(HOST,true,STAGE[0],STAGE[2],0);
}
// ---- brand probe + frustum check
const REGT:{id:string,o:THREE.Object3D,w:number,h:number}[]=[];
function probe(f:number){const res:any[]=[];const cp=camera.position;
 const proj=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);const cs=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld));const pr=cs.map(p=>p.clone().project(camera));return {cs,pr};};
 const vis=(o:THREE.Object3D)=>{let v=o.visible;o.traverseAncestors(a=>{if(!a.visible)v=false;});return v;};
 const test=(id:string,o:THREE.Object3D,w:number,h:number)=>{if(!vis(o))return;const {cs,pr}=proj(o,w,h);const n=V(0,0,1).transformDirection(o.matrixWorld);const c=cs[0].clone().add(cs[2]).multiplyScalar(.5);
  const facing=n.dot(cp.clone().sub(c))>0;if(pr.some(p=>p.z>1))return;
  const xs=pr.map(p=>(p.x+1)/2*W),ys=pr.map(p=>(1-p.y)/2*H);const x0=Math.max(0,Math.min(...xs)),x1=Math.min(W,Math.max(...xs)),y0=Math.max(0,Math.min(...ys)),y1=Math.min(H,Math.max(...ys));
  const full=(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys));const ar=Math.max(0,x1-x0)*Math.max(0,y1-y0);
  res.push({id,facing,frac:full>0?+(ar/full).toFixed(2):0,wpx:+(x1-x0).toFixed(0),cx:+((x0+x1)/2/W).toFixed(2),cy:+((y0+y1)/2/H).toFixed(2)});};
 brandSigns.forEach((p,i)=>{const m=p.children[0] as THREE.Mesh;test('sign'+i,m,(m.geometry as THREE.PlaneGeometry).parameters.width*.84,(m.geometry as THREE.PlaneGeometry).parameters.height*.66);});
 // the tower banner is a Group itself
 if(HOST.root.visible){const c=HOST.torso.localToWorld(V(0,.84*1.08,.3));const pr=c.clone().project(camera);const fw=V(0,0,1).transformDirection(HOST.root.matrixWorld);
  const p2=HOST.torso.localToWorld(V(.2,.84*1.08,.3)).project(camera);const wpx=Math.abs(p2.x-pr.x)*W/2*2;
  if(pr.z<1)res.push({id:'shirt',facing:fw.dot(cp.clone().sub(c))>0,frac:Math.abs(pr.x)<1&&Math.abs(pr.y)<1?1:0,wpx:+wpx.toFixed(0),cx:+((pr.x+1)/2).toFixed(2),cy:+((1-pr.y)/2).toFixed(2)});}
 // labels fully inside the frame?
 const lab2:any[]=[];const chk=(id:string,o:THREE.Object3D,w:number,h:number)=>{if(!vis(o))return;const {pr}=proj(o,w,h);if(pr.some(p=>p.z>1)){lab2.push({id,frac:0});return;}const xs=pr.map(p=>p.x),ys=pr.map(p=>p.y);const fw=Math.max(...xs)-Math.min(...xs),fh=Math.max(...ys)-Math.min(...ys);const iw=Math.max(0,Math.min(1,Math.max(...xs))-Math.max(-1,Math.min(...xs))),ih=Math.max(0,Math.min(1,Math.max(...ys))-Math.max(-1,Math.min(...ys)));lab2.push({id,frac:+((iw*ih)/(fw*fh||1)).toFixed(2)});};
 for(const g of TAGS)chk(g.id,g.b.g,g.b.w,g.b.h);chk('sign1',SIGN1.g,3.7,3);chk('sign2',SIGN2.g,3.7,3);chk('cold',COLDT.g,3.6,1.5);chk('hot',HOTT.g,3.2,1.5);chk('qm',QM,2,2);
 // clearance: nearest bean / prop to the camera
 let clr=1e9,who='';
 for(const b of BEANS)if(b.root.visible){const p=b.root.position,d=Math.hypot(p.x-cp.x,p.y+1.7-cp.y,p.z-cp.z)-.9;if(d<clr){clr=d;who=b.root.name;}}
 for(const [nm,o] of[['THERMO',THERMO.g],['BARS',BARS],['SIGN1',SIGN1.g],['SIGN2',SIGN2.g],['BANNER',BANNER],['BAN1B',BAN1B],['RULER',RULER]] as [string,THREE.Object3D][]){if(!vis(o))continue;bb.setFromObject(o);const d=bb.distanceToPoint(cp);if(d<clr){clr=d;who=nm;}}
 (window as any).contactDiagnostics={brand:res,labels:lab2,clear:+clr.toFixed(2),who};}
(window as any).dbg={scene,camera,BEANS,TOWER,renderer,place,composer};
function renderWorld(f:number,draw=true){const t=f/30;
 const gold=isGold(t),winter=t>=24.73&&t<26.0;
 look(winter?L_WIN:gold?L_GOLD:L_DAY,winter?L_WIN:gold?L_GOLD:L_DAY,0);
 const sky=gold?skyGold:skyDay;sky.apply();const rot=.628-sunAz(t);scene.environmentRotation.set(0,rot,0);scene.backgroundRotation.set(0,rot,0);
 const fc=winter?'#d4e0ee':gold?'#f0c8a0':'#dcecf4';(scene.fog as THREE.Fog).color.set(fc);(scene.fog as THREE.Fog).near=winter?120:200;(scene.fog as THREE.Fog).far=winter?520:900;
 scene.environmentIntensity=winter?.9:gold?.7:.8;
 place(f);const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 // key light follows the sun direction; shadow box grows with the camera distance
 const sv=sunV(t);const dist=c.pos.distanceTo(c.look);const R=clamp(dist*.55,22,110);
 key.position.copy(c.look).addScaledVector(sv,150);key.target.position.copy(c.look);key.target.position.y=Math.min(c.look.y,20)*.5;
 CEL.uL.value.copy(sv).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(Math.abs(shc.right-R)>1){Object.assign(shc,{left:-R,right:R,top:R,bottom:-R,near:1,far:320});shc.updateProjectionMatrix();}
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 FXs.update(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe(f);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
const PRE=Q.get('pre')!=='0';
if(PRE){for(let f=0;f<END;f+=1)renderWorld(f,false);}
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
