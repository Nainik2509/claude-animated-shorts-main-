import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import * as PR from '../../engine/tprops';
import words0 from './audio/words-tok.json';
// "A Mill Worker Watched Roulette for a Month" (Joseph Jagger legend). Doodle Story Tales short. Every value is a pure function of the frame number f.
// ORIGINAL stylised world: a generic grand gaming hall with one huge single-zero roulette wheel (37 pockets), generic beans,
// no real casino name, logo, flag, map or person. Hall at the origin, street scene at x=300.
const F=(s:number)=>Math.round(s*30);
const END=F(41.5);
const words=(words0 as any[]).map(w=>({text:w.text,start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1',COVER=Q.get('cover')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const std=PR.std,bx=PR.bx;
const VW=1.7;
// ---- line / word starts (audio/words-tok.json)
const L2=T(12),T_JAG=T(18),T_ERA=T(22),L3=T(27),T_FLAW=T(32),L4=T(37),T_37=T(41),T_ONCE=T(49),L5=T(53),T_TILT=T(58),T_WORN=T(61),T_MORE=T(65),
 L6=T(70),T_MONTH=T(78),T_TRACK=T(81),L7=T(85),T_FAV=T(91),L8=T(94),T_WON=T(99),T_MILL=T(102),L9=T(105),T_MOV=T(109),T_FRUS=T(111),
 L10=T(115),T_HOUSES=T(120),L11=T(124),T_IDEA=T(130),L12=T(134),T_MEAS=T(138),L13=T(141);
const WHEELSEQ=[0,32,15,19,4,21,2,25,17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26];
const REDS=new Set([1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]);
const NP=37,STEP=Math.PI*2/NP;
const FAVN=[25,17,34,6,27];                 // illustrative favoured numbers (adjacent on the wheel: indices 7..11)
const FAVI=FAVN.map(n=>WHEELSEQ.indexOf(n));
const HX=-11.3,HZ=1.6,HYAW=.85;
const TY=2.1;                               // table top height
const WC=V(-4.6,TY,-.2);                    // wheel centre
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});
const rbx=(w:number,h:number,d:number,r:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,3,Math.min(r,w*.45,h*.45,d*.45)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
const cylm=(r:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=20)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.62,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
function label2(l1:string,l2:string,bg:string,w:number,h:number,fg='#ffffff',c2='#ffd23f',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,l1,W_/2,H_*.3,W_*.88,H_*.34,fg,'#14101c',900,.09);PR.fitText(c,l2,W_/2,H_*.72,W_*.88,H_*.36,c2,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
const numCol=(n:number)=>n===0?'#12a05a':REDS.has(n)?'#d8262f':'#1b1626';

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.12,.28,.55,.8,.94,1],sat:[1.22,1.34,1.18],tintS:[.014,-.006],tintM:[.006,.004],tintH:[-.002,.008],vig:[.06,.4]},bloom:.45,ink:{widthNear:5.6,widthFar:3.4,distNear:7,distFar:60}});
camera.far=900;camera.updateProjectionMatrix();
// hall: warm gold practicals against deep teal and violet shadows
const L_HALL={h:['#ffe3b8','#5a4ab0'] as [string,string],hi:1.0,k:'#ffd7a0',ki:2.3,kp:[-6,12,12,0,0] as number[],r:'#7fe0d0',ri:.8,env:.7,bg:'#0d3a4a',lit:'#fff2de',shade:'#7a62d0',rimc:'#ffc27a',dir:[.3,.6,.7]};
const L_DAY={h:['#fff0e0','#6f8cdc'] as [string,string],hi:1.0,k:'#ffe2b0',ki:2.2,kp:[-6,12,12,0,0] as number[],r:'#9cc8ff',ri:.7,env:.85,bg:'#9fd4f5',lit:'#fff6ee',shade:'#8a86dc',rimc:'#ffc9a0',dir:[.3,.6,.7]};
// ================= HALL =================
const HALL=new THREE.Group();scene.add(HALL);
const carpet=PR.tex(PR.cv(512,512,(c,w,h)=>{c.fillStyle='#8e1630';c.fillRect(0,0,w,h);c.strokeStyle='#e8b23a';c.lineWidth=5;for(let i=0;i<4;i++){for(let j=0;j<4;j++){const x=i*128+64,y=j*128+64;c.beginPath();c.moveTo(x,y-46);c.lineTo(x+46,y);c.lineTo(x,y+46);c.lineTo(x-46,y);c.closePath();c.stroke();c.beginPath();c.arc(x,y,12,0,7);c.fillStyle='#e8b23a';c.fill();}}c.strokeStyle='rgba(255,210,120,.35)';c.lineWidth=3;c.strokeRect(2,2,w-4,h-4);}),[10,10]);
{const fl=new THREE.Mesh(new THREE.PlaneGeometry(90,70),new THREE.MeshStandardMaterial({map:carpet,roughness:.9}));fl.rotation.x=-Math.PI/2;fl.position.set(0,0,-6);fl.receiveShadow=true;fl.userData.noInk=true;HALL.add(fl);}
const WALLT=PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#0f7d7a';c.fillRect(0,0,w,h);c.fillStyle='#14908a';c.fillRect(8,8,w-16,h-16);c.strokeStyle='#e8b23a';c.lineWidth=5;c.strokeRect(8,8,w-16,h-16);c.strokeStyle='rgba(232,178,58,.5)';c.lineWidth=2;c.beginPath();c.moveTo(w/2,24);c.lineTo(w-34,h/2);c.lineTo(w/2,h-24);c.lineTo(34,h/2);c.closePath();c.stroke();}),[8,3]);
const WALLZ=-14;
{const wall=new THREE.Mesh(new THREE.PlaneGeometry(90,26),new THREE.MeshStandardMaterial({map:WALLT,roughness:.8}));wall.position.set(0,13,WALLZ);wall.receiveShadow=true;wall.userData.noInk=true;HALL.add(wall);
 for(const s of[-1,1]){const w2=new THREE.Mesh(new THREE.PlaneGeometry(70,26),new THREE.MeshStandardMaterial({map:WALLT,roughness:.8}));w2.rotation.y=-s*Math.PI/2;w2.position.set(s*30,13,-6);w2.userData.noInk=true;HALL.add(w2);}
 bx(90,.5,.5,std('#e8b23a',.35,.6,.1),0,6.0,WALLZ+.3,HALL);bx(90,.8,.6,std('#e8b23a',.35,.6,.1),0,25.2,WALLZ+.3,HALL);
 // columns with gold bands
 for(let i=0;i<9;i++){const x=-32+i*8;cylm(.9,25,std('#f4e6c8',.6),x,12.5,WALLZ+1.2,HALL,24);cylm(1.12,.7,std('#e8b23a',.35,.6,.1),x,.4,WALLZ+1.2,HALL,24);cylm(1.12,.7,std('#e8b23a',.35,.6,.1),x,24.6,WALLZ+1.2,HALL,24);cylm(1.05,.4,std('#e8b23a',.35,.6,.1),x,7,WALLZ+1.2,HALL,24);}
 // tall arched windows between the columns: warm glow (sunset behind teal)
 for(let i=0;i<8;i++){const x=-28+i*8;const g=new THREE.Group();const sh=new THREE.Shape();sh.moveTo(-2.1,0);sh.lineTo(-2.1,8);sh.absarc(0,8,2.1,Math.PI,0,true);sh.lineTo(2.1,0);sh.lineTo(-2.1,0);
  const pane=noInk(new THREE.Mesh(new THREE.ShapeGeometry(sh,24),flat(i%2?'#ffb35c':'#ff8a5c',1.5)));g.add(pane);
  const fr=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(sh.getSpacedPoints(60).map(p=>V(p.x,p.y,0)),true),80,.14,8,true),std('#e8b23a',.35,.6,.1));g.add(fr);
  g.position.set(x,5.2,WALLZ+.06);HALL.add(g);}
 // drapes
 for(const x of[-18,-10,10,18]){rbx(1.6,17,.9,.3,std('#b2163a',.8),x,8.5,WALLZ+1.5,HALL);rbx(1.8,.7,1.0,.3,std('#e8b23a',.4,.6),x,16.6,WALLZ+1.5,HALL);}
 // chandeliers
 for(const [x,z] of[[-6,-4],[8,-5],[-20,-6],[18,-6],[-6,-14],[8,-16]]){const g=new THREE.Group();cylm(.06,5,std('#e8b23a',.4,.6),0,2.5,0,g,6);
  const ring=new THREE.Mesh(new THREE.TorusGeometry(1.5,.09,8,36),std('#e8b23a',.3,.7,.15));ring.rotation.x=Math.PI/2;ring.castShadow=false;g.add(ring);
  for(let k=0;k<10;k++){const a=k/10*Math.PI*2;const b=noInk(new THREE.Mesh(new THREE.SphereGeometry(.2,10,8),flat('#fff2c8',2.4)));b.position.set(Math.cos(a)*1.5,.28,Math.sin(a)*1.5);g.add(b);}
  g.position.set(x,15.5,z);HALL.add(g);}
}
// ---- the roulette table
const TABLE=new THREE.Group();HALL.add(TABLE);
const TX0=-9.8,TX1=11.4,TZ=3.2;
rbx(TX1-TX0+.6,TY-.05,TZ*2+.6,.25,std('#6e1f1a',.55),(TX0+TX1)/2,(TY-.05)/2,0,TABLE);                 // table body
rbx(TX1-TX0+1.3,.22,TZ*2+1.3,.1,std('#e8b23a',.3,.7,.1),(TX0+TX1)/2,TY-.06,0,TABLE);                    // gold edge band
{const felt=new THREE.Mesh(new THREE.BoxGeometry(TX1-TX0,.1,TZ*2),std('#0f9a5a',.95));felt.position.set((TX0+TX1)/2,TY+.03,0);felt.receiveShadow=true;TABLE.add(felt);}
const GX0=1.0,CW=.62,GR=1.22;                                           // layout: x of the 0 cell, column width, row pitch
const cellXZ=(n:number):[number,number]=>n===0?[GX0+CW/2,0]:[GX0+CW+CW*(Math.floor((n-1)/3)+.5),GR-GR*((n-1)%3)];
{const gw=CW*13,gh=GR*3;const cvs=PR.cv(1248,Math.round(1248*gh/gw),(c,w,h)=>{c.fillStyle='#0f9a5a';c.fillRect(0,0,w,h);const cw=w/13,ch=h/3;
  c.fillStyle='#12a05a';c.fillRect(0,0,cw,h);c.strokeStyle='#fff6d8';c.lineWidth=5;c.strokeRect(2,2,cw,h-4);PR.fitText(c,'0',cw/2,h/2,cw*.7,ch*.7,'#ffffff','#0b4a2c',900,.1);
  for(let n=1;n<=36;n++){const col=Math.floor((n-1)/3),row=(n-1)%3;const x=cw*(col+1),y=h-ch*(row+1);c.fillStyle=numCol(n);c.beginPath();c.ellipse(x+cw/2,y+ch/2,cw*.4,ch*.4,0,0,7);c.fill();c.strokeStyle='#fff6d8';c.lineWidth=4;c.strokeRect(x+2,y+2,cw-4,ch-4);PR.fitText(c,String(n),x+cw/2,y+ch/2+2,cw*.72,ch*.52,'#ffffff','#14101c',900,.08);}});
 const lay=new THREE.Mesh(new THREE.PlaneGeometry(gw,gh),new THREE.MeshBasicMaterial({map:PR.tex(cvs),toneMapped:false}));lay.material.color.setScalar(1.05);lay.rotation.x=-Math.PI/2;lay.position.set(GX0+gw/2,TY+.085,0);lay.userData.noInk=true;lay.receiveShadow=true;TABLE.add(lay);}
// a few spare stacks of chips for the table dressing
const CHIPC=['#d8262f','#2a5bd8','#ffd23f','#ffffff','#12a05a'];
const chipStack=(n:number,col:string,x:number,z:number,y=TY+.08,p:THREE.Object3D=TABLE)=>{const g=new THREE.Group();for(let i=0;i<n;i++){cylm(.27,.1,std(col,.45),0,i*.105+.05,0,g,18);cylm(.275,.04,std('#ffffff',.5),0,i*.105+.05,0,g,18);}g.position.set(x,y,z);p.add(g);return g;};
chipStack(6,CHIPC[1],-1.2,2.3);chipStack(4,CHIPC[3],-.7,2.5);chipStack(7,CHIPC[0],10.2,-2.2);chipStack(3,CHIPC[2],9.5,-2.4);chipStack(5,CHIPC[4],.2,-2.4);
// favoured chips: appear on the five favoured numbers at "bet" time
const FCHIPS=FAVN.map((n,k)=>{const [x,z]=cellXZ(n);const g=new THREE.Group();for(let i=0;i<4;i++){cylm(.26,.1,std(CHIPC[(k+i)%3===0?0:(k+i)%3===1?2:1],.4,0,.12),0,i*.105+.05,0,g,18);}g.position.set(x,TY+.1,z);g.visible=false;TABLE.add(g);return {g,n,k};});
const FGLOW=FAVN.map(n=>{const [x,z]=cellXZ(n);const m=noInk(new THREE.Mesh(new THREE.RingGeometry(.3,.52,28),flat('#ffd23f',2.2)));m.rotation.x=-Math.PI/2;m.position.set(x,TY+.1,z);m.visible=false;TABLE.add(m);return m;});
// ---- the wheel (huge, stylised): bowl, ball track, rotor with 37 coloured pockets, lit overlays, partitions
const WHEEL=new THREE.Group();WHEEL.position.copy(WC);HALL.add(WHEEL);
const WOOD=std('#8a2e1c',.4,0,.05),GOLD=std('#e8b23a',.3,.7,.12);
cylm(3.05,.5,WOOD,0,.25,0,WHEEL,40);cylm(2.95,.4,std('#6e1f1a',.5),0,.7,0,WHEEL,40);
{const rm=new THREE.Mesh(new THREE.TorusGeometry(3.0,.11,10,56),GOLD);rm.rotation.x=Math.PI/2;rm.position.y=.93;WHEEL.add(rm);
 const trk=new THREE.Mesh(new THREE.RingGeometry(2.12,2.88,56,1),flat('#b9c8e6',.95));trk.rotation.x=-Math.PI/2;trk.position.y=.96;noInk(trk);WHEEL.add(trk);
 const gr=new THREE.Mesh(new THREE.RingGeometry(2.0,2.14,56),flat('#ffd23f',1.2));gr.rotation.x=-Math.PI/2;gr.position.y=.97;noInk(gr);WHEEL.add(gr);
 for(let i=0;i<8;i++){const a=i/8*Math.PI*2+.2;const d=new THREE.Mesh(new THREE.ConeGeometry(.12,.3,6),GOLD);d.position.set(Math.cos(a)*2.55,1.02,-Math.sin(a)*2.55);WHEEL.add(d);}}
const ROTOR=new THREE.Group();ROTOR.position.y=1.0;WHEEL.add(ROTOR);
const pkAng=(i:number)=>i*STEP;                                   // math angle of the pocket centre (see the rotation note in the notes)
{const RO=2.02,RI=1.08;const cvs=PR.cv(1024,1024,(c,w,h)=>{c.fillStyle='#14101c';c.fillRect(0,0,w,h);const cx=w/2,cy=h/2,s=w/2/2.1;
  for(let i=0;i<NP;i++){const n=WHEELSEQ[i],a0=pkAng(i)-STEP/2,a1=pkAng(i)+STEP/2;c.beginPath();c.moveTo(cx+Math.cos(a0)*RI*s,cy-Math.sin(a0)*RI*s);c.arc(cx,cy,RI*s,-a0,-a1,true);c.lineTo(cx+Math.cos(a1)*RO*s,cy-Math.sin(a1)*RO*s);c.arc(cx,cy,RO*s,-a1,-a0,false);c.closePath();c.fillStyle=numCol(n);c.fill();c.strokeStyle='#e8b23a';c.lineWidth=5;c.stroke();
   c.save();c.translate(cx+Math.cos(pkAng(i))*(RO-.3)*s,cy-Math.sin(pkAng(i))*(RO-.3)*s);c.rotate(-pkAng(i)+Math.PI/2);c.rotate(Math.PI);PR.fitText(c,String(n),0,0,.3*s,.3*s,'#ffffff','#14101c',900,.1);c.restore();}
  c.beginPath();c.arc(cx,cy,RI*s,0,7);c.fillStyle='#f0e0b8';c.fill();});
 const disc=new THREE.Mesh(new THREE.CircleGeometry(2.1,64),new THREE.MeshBasicMaterial({map:PR.tex(cvs),toneMapped:false}));disc.material.color.setScalar(1.08);disc.rotation.x=-Math.PI/2;disc.userData.noInk=true;ROTOR.add(disc);
 const cone=new THREE.Mesh(new THREE.ConeGeometry(1.1,.7,40),GOLD);cone.position.y=.34;cone.castShadow=true;ROTOR.add(cone);
 cylm(.13,1.3,GOLD,0,.95,0,ROTOR,12);const kb=new THREE.Mesh(new THREE.SphereGeometry(.26,16,12),std('#ffd23f',.3,.4,.8));kb.position.y=1.65;ROTOR.add(kb);
 for(let k=0;k<4;k++){const a=k*Math.PI/2+.3;const sp=cylm(.07,1.2,GOLD,Math.cos(a)*.6,1.15,-Math.sin(a)*.6,ROTOR,8);sp.rotation.set(Math.PI/2*Math.sin(a)*1,0,Math.PI/2*Math.cos(a)*-1);sp.rotation.set(0,0,0);sp.rotation.z=Math.PI/2;sp.rotation.y=a;sp.scale.y=1;sp.position.set(Math.cos(a)*.5,1.15,-Math.sin(a)*.5);const bl=new THREE.Mesh(new THREE.SphereGeometry(.14,10,8),GOLD);bl.position.set(Math.cos(a)*1.05,1.15,-Math.sin(a)*1.05);ROTOR.add(bl);}}
// lit pocket overlays (one wedge per pocket) and the movable partitions
const LIT:THREE.Mesh[]=[];const PART:THREE.Mesh[]=[];
for(let i=0;i<NP;i++){const g=new THREE.RingGeometry(1.1,2.0,6,1,pkAng(i)-STEP/2+.02,STEP-.04);const m=new THREE.Mesh(g,flat('#ffd23f',2.3));m.rotation.x=-Math.PI/2;m.position.y=.02;m.visible=false;noInk(m);ROTOR.add(m);LIT.push(m);
 const p=new THREE.Mesh(new THREE.BoxGeometry(.95,.28,.07),std('#ffd23f',.3,.6,.9));const a=pkAng(i)+STEP/2;p.position.set(Math.cos(a)*(1.55+2.6),.14,-Math.sin(a)*(1.55+2.6));p.rotation.y=a;p.visible=false;p.castShadow=true;ROTOR.add(p);PART.push(p);}
const BALL=new THREE.Mesh(new THREE.SphereGeometry(.23,16,12),std('#ffffff',.2,.1,.5));BALL.castShadow=true;WHEEL.add(BALL);
// scratch on a worn pocket (a white zig-zag)
const SCR=new THREE.Group();{const pts=[[0,0],[.12,.1],[.02,.2],[.16,.32],[.06,.42]];for(let i=1;i<pts.length;i++){const l=PR.link(.028,flat('#ffffff',2.4),SCR);l.set(V(pts[i-1][0],0,pts[i-1][1]),V(pts[i][0],0,pts[i][1]));noInk(l.mesh);}SCR.visible=false;WHEEL.add(SCR);}
// the ball: a spin every 5 s (orbit, drop, ride); numbers biased to the favoured sector
const CYC=5.0,ORB=3.3,DROP=.8,WR=1.5,BW=6.2;       // rotor speed (rad/s), ball speed
const LANDS=[17,25,6,3,27,25,34,17,9,6,27,25,17,34,6,22];
const rotorA=(t:number)=>WR*t;
const wrap=(a:number)=>{a=a%(Math.PI*2);return a>Math.PI?a-Math.PI*2:a<-Math.PI?a+Math.PI*2:a;};
function ballAt(t:number){const k=Math.floor(t/CYC),u=t-k*CYC;const n=LANDS[k%LANDS.length];const idx=WHEELSEQ.indexOf(n);const aT=(tt:number)=>pkAng(idx)+rotorA(tt);
 const t0=k*CYC;const orbA=(tt:number)=>-BW*(tt-t0)+k*1.7;
 if(u<ORB){const k2=smooth((u-(ORB-1.2))/1.2);return {a:orbA(t),r:lerp(2.5,2.38,k2),y:1.07,rest:false,n};}
 const td=t0+ORB;if(u<ORB+DROP){const kk=smooth((u-ORB)/DROP);const delta=wrap(orbA(td)-aT(td))-Math.PI*2;const a=aT(t)+(1-kk)*delta;return {a,r:lerp(2.38,1.64,kk),y:1.07+.12*Math.abs(Math.sin(kk*9))*(1-kk),rest:false,n};}
 return {a:aT(t),r:1.64,y:1.12,rest:true,n};}
// ================= STREET (houses) =================
const STREET=new THREE.Group();STREET.position.set(300,0,0);scene.add(STREET);
const HOUSEC=['#ff6a4a','#ffc23a','#3fc2b0','#6a7bff','#ff7ab6'];
const HOUSES=HOUSEC.map((col,i)=>{const g=new THREE.Group();const w=4.4,h=4.2;rbx(w,h,3.6,.15,std(col,.7),0,h/2,0,g);
 const roof=new THREE.Mesh(new THREE.ConeGeometry(3.4,2.0,4),std('#6a2a3a',.7));roof.rotation.y=Math.PI/4;roof.scale.set(1,1,.82);roof.position.y=h+.95;roof.castShadow=true;g.add(roof);
 rbx(.9,1.9,.2,.05,std('#4a2a1a',.7),0,.95,1.85,g);rbx(1.0,1.0,.15,.05,std('#bfe6ff',.2,0,.5),-1.4,2.6,1.82,g);rbx(1.0,1.0,.15,.05,std('#bfe6ff',.2,0,.5),1.4,2.6,1.82,g);rbx(.7,1.4,.7,.05,std('#c9b9a4',.9),1.4,h+1.4,-.6,g);
 g.position.set(-8+i*4.9,0,-7.5);g.visible=false;STREET.add(g);return g;});
{const gnd=new THREE.Mesh(new THREE.PlaneGeometry(200,120),new THREE.MeshStandardMaterial({color:'#6fcf6a',roughness:1}));gnd.rotation.x=-Math.PI/2;gnd.receiveShadow=true;gnd.userData.noInk=true;gnd.position.set(0,0,-20);STREET.add(gnd);
 const road=new THREE.Mesh(new THREE.PlaneGeometry(200,5.2),new THREE.MeshStandardMaterial({color:'#8a8fa6',roughness:.9}));road.rotation.x=-Math.PI/2;road.position.set(0,.03,-2);road.userData.noInk=true;STREET.add(road);
 for(let i=0;i<9;i++){const t=new THREE.Group();cylm(.3,2.4,std('#7a4a2a',.9),0,1.2,0,t,8);const s=new THREE.Mesh(new THREE.SphereGeometry(1.5+rnd(i)*.5,14,10),std(i%2?'#2fb55a':'#1c9a50',.8));s.position.y=3.4;s.castShadow=true;t.add(s);t.position.set(-30+i*9+rnd(i+3)*3,0,-16-rnd(i+5)*6);STREET.add(t);}
 for(let i=0;i<7;i++){const lp=new THREE.Group();cylm(.12,5,std('#2c3d6e',.5),0,2.5,0,lp,8);const hd=noInk(new THREE.Mesh(new THREE.SphereGeometry(.4,12,8),flat('#fff2c8',2.2)));hd.position.y=5.2;lp.add(hd);lp.position.set(-18+i*7,0,.6);STREET.add(lp);}
 const sky=PR.tex(PR.cv(16,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#2060d4');g.addColorStop(.35,'#4aa0ee');g.addColorStop(.6,'#9ad8f6');g.addColorStop(.85,'#ffe0c0');g.addColorStop(1,'#ffd8c0');c.fillStyle=g;c.fillRect(0,0,w,h);}));
 const dome=new THREE.Mesh(new THREE.SphereGeometry(500,24,32),new THREE.MeshBasicMaterial({map:sky,side:THREE.BackSide,toneMapped:false,depthWrite:false,fog:false}));dome.userData.noInk=true;dome.layers.set(3);dome.renderOrder=-10;STREET.add(dome);
 const cl=PR.tex(PR.cv(256,128,(c,w,h)=>{c.fillStyle='#ffffff';for(let i=0;i<7;i++){c.globalAlpha=.9;c.beginPath();c.ellipse(w*(.2+i*.1),h*(.55+.12*Math.sin(i*2)),30+rnd(i)*26,18+rnd(i+3)*14,0,0,7);c.fill();}}));
 for(let i=0;i<7;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(70+rnd(i)*40,30),new THREE.MeshBasicMaterial({map:cl,transparent:true,opacity:.85,depthWrite:false,toneMapped:false,fog:false}));m.position.set(-120+i*40,60+rnd(i+2)*30,-200);m.userData.noInk=true;m.layers.set(3);STREET.add(m);}}
STREET.visible=false;
// ================= BRAND SIGNS (in-world) =================
const POLES:THREE.Mesh[]=[];const SIGN_H=brandSign({w:3.2,h:2.0,style:'poster',bg:'#ffd23f',glow:1.25,frame:'#20142a',doubleSided:true});
const SIGNG=new THREE.Group();{const g=SIGNG;for(const sx of[-1,1])POLES.push(cylm(.11,4.4,std('#2c3d6e',.5),sx*1.75,2.2,0,g,8));SIGN_H.position.set(0,3.9,.05);g.add(SIGN_H);HALL.add(g);}
const SIGN_S=brandSign({w:3.6,h:1.1,style:'banner',bg:'#ffd23f',glow:1.2});SIGN_S.position.set(.8,5.4,-.8);STREET.add(SIGN_S);for(const sx of[-1,1])cylm(.12,5.4,std('#2c3d6e',.5),.8+sx*1.7,2.7,-.85,STREET,8);
// ================= BOARDS (screen-anchored overlays) =================
const onTop=(g:THREE.Object3D)=>{g.userData.overlay=true;g.traverse(o=>{const m=(o as THREE.Mesh).material as any;if(m){for(const mm of Array.isArray(m)?m:[m])mm.depthTest=false;(o as any).renderOrder=40;}});};
const B:Record<string,ReturnType<typeof label>>={
 hook:label('WATCH. THEN WIN.','#c0392b',9,1.6),jag:label2('JOSEPH JAGGER','THE LEGEND','#1c4f8a',8.6,2.6),era:label2('LATE','1800s','#a86a00',6.2,2.7),
 luck:label('NOT LUCK','#c0392b',7,1.7),flaw:label('A FLAW','#a86a00',6,1.7),p37:label2('37','POCKETS','#1c4f8a',6.4,2.7),one:label2('1 IN 37','EACH SPIN','#1c7a3e',7.8,2.5),
 perf:label('NO WHEEL IS PERFECT','#c0392b',9,1.6),tilt:label('A TINY TILT','#a86a00',7.6,1.7),worn:label('A WORN PART','#c0392b',8,1.7),
 bet:label2('BET THE','FAVOURITES','#1c7a3e',8.2,2.6),won:label2('OVER 1,000,000','FRANCS? (REPUTED)','#c0392b',9.2,2.7),
 mov:label2('MOVABLE','PARTITIONS','#a86a00',8.2,2.6),home:label2('HOUSES FOR','HIS FAMILY','#1c7a3e',8.2,2.6),disp:label('DISPUTED?','#c0392b',7,1.7),idea:label2('THE IDEA','STANDS','#1c4f8a',7,2.6),meas:label('MEASURED','#1c7a3e',7.4,1.7),
};
Object.values(B).forEach(b=>{b.g.visible=false;scene.add(b.g);onTop(b.g);});
const dyn=(w:number,h:number,fn:(v:number)=>(c:CanvasRenderingContext2D,W_:number,H_:number)=>void,px=1024)=>{const b=PR.board(w,h,fn(0),{frame:'#2a1a12',px});b.g.visible=false;scene.add(b.g);onTop(b.g);let k=-1;return {...b,upd:(v:number)=>{if(v!==k){k=v;b.redraw(fn(v));}}};};
const CAL=dyn(6.2,7,(v)=>(c,w,h)=>{c.fillStyle='#fff6d8';c.fillRect(0,0,w,h);c.fillStyle='#c0392b';c.fillRect(0,0,w,h*.2);PR.fitText(c,'ONE MONTH',w/2,h*.1,w*.8,h*.13,'#ffffff','#14101c',900,.07);
 PR.fitText(c,'DAY '+v,w/2,h*.4,w*.82,h*.26,'#14101c','#fff6d8',900,.04);const cw=w/10,ch=h*.11;for(let i=0;i<30;i++){const x=(i%10)*cw+cw/2,y=h*.64+Math.floor(i/10)*ch;c.fillStyle=i<v?'#1c7a3e':'#e6dcbc';c.beginPath();c.roundRect(x-cw*.4,y-ch*.4,cw*.8,ch*.8,8);c.fill();if(i<v){c.strokeStyle='#ffffff';c.lineWidth=h*.012;c.beginPath();c.moveTo(x-cw*.2,y);c.lineTo(x-cw*.05,y+ch*.2);c.lineTo(x+cw*.22,y-ch*.2);c.stroke();}}});
const CHART=dyn(7.6,5.2,(v)=>(c,w,h)=>{c.fillStyle='#14203f';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.015;c.strokeRect(h*.02,h*.02,w-h*.04,h-h*.04);PR.fitText(c,'WHICH NUMBERS WIN?',w/2,h*.1,w*.86,h*.1,'#ffffff','#14101c',900,.08);
 const nums=[25,17,34,6,27,12,3,31];const hs=[1,.9,.78,.7,.62,.28,.22,.2];nums.forEach((n,i)=>{const fav=i<5;const bw=w*.09,x=w*.1+i*(w*.115);const bh=h*.56*hs[i]*Math.min(1,v*(fav?1.0:.7));c.fillStyle=fav?'#ffd23f':'#6a7bff';c.fillRect(x,h*.82-bh,bw,bh);PR.fitText(c,String(n),x+bw/2,h*.89,bw*1.2,h*.08,'#ffffff','#14101c',900,.08);});
 c.strokeStyle='#ff5a3c';c.lineWidth=h*.008;c.setLineDash([h*.02,h*.02]);c.beginPath();c.moveTo(w*.08,h*.82-h*.56*.25);c.lineTo(w*.94,h*.82-h*.56*.25);c.stroke();c.setLineDash([]);PR.fitText(c,'FAIR SHARE',w*.82,h*.82-h*.56*.25-h*.05,w*.28,h*.06,'#ff9a8a','#14101c',900,.08);});
// ================= props: notebook, pages, coins, bills, chips, wrench, bag =================
const NBM=(col:string)=>std(col,.6);
const mkNote=()=>{const g=new THREE.Group();rbx(.98,1.28,.07,.03,NBM('#d8262f'),0,0,-.09,g);rbx(.9,1.2,.14,.02,std('#fff8e6',.9),0,0,.0,g);
 const pv=new THREE.Group();pv.position.set(-.49,0,.06);g.add(pv);const cov=rbx(.98,1.28,.07,.03,NBM('#d8262f'),.49,0,0,pv);
 const face=PR.cv(256,256,(c,w,h)=>{c.fillStyle='#d8262f';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=7;c.strokeRect(12,12,w-24,h-24);PR.fitText(c,'NOTES',w/2,h*.3,w*.7,h*.2,'#ffffff','#14101c',900,.08);for(let i=0;i<4;i++){for(let k=0;k<4;k++){c.fillStyle='#fff6d8';c.fillRect(w*.2+k*w*.1,h*.5+i*h*.1,w*.035,h*.07);}c.fillRect(w*.18,h*.55+i*h*.1,w*.4,h*.01);}});
 const fm=new THREE.Mesh(new THREE.PlaneGeometry(.9,1.2),new THREE.MeshBasicMaterial({map:PR.tex(face),toneMapped:false}));fm.position.set(.49,0,.04);fm.userData.noInk=true;pv.add(fm);
 const lines=PR.cv(256,256,(c,w,h)=>{c.fillStyle='#fffbea';c.fillRect(0,0,w,h);c.strokeStyle='#4a6fa8';c.lineWidth=2;for(let i=0;i<10;i++){c.beginPath();c.moveTo(14,h*.1+i*h*.085);c.lineTo(w-14,h*.1+i*h*.085);c.stroke();}c.fillStyle='#14101c';for(let i=0;i<9;i++){const n=(i*7+3)%5+1;for(let k=0;k<n;k++)c.fillRect(24+k*18+(k===4?-60:0),h*.1+i*h*.085-14,4,h*.065);}});
 const pg=new THREE.Mesh(new THREE.PlaneGeometry(.86,1.16),new THREE.MeshBasicMaterial({map:PR.tex(lines),toneMapped:false}));pg.position.set(0,0,.073);pg.userData.noInk=true;g.add(pg);
 (g as any).pv=pv;return g;};
const NOTE=mkNote();scene.add(NOTE);NOTE.scale.setScalar(1.0);
const NOTE2=mkNote();HALL.add(NOTE2);NOTE2.rotation.x=-Math.PI/2;NOTE2.position.set(-8.6,TY+.2,1.5);NOTE2.rotation.z=.25;NOTE2.scale.setScalar(1.5);
const PAGES=Array.from({length:30},(_,i)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(1.2,.05,1.55),std(i%3?'#fff8e6':'#f2e8c4',.9));m.castShadow=true;m.visible=false;HALL.add(m);return m;});
const PILEP=V(-8.8,TY+.12,-1.0);
const NCOIN=120,NBILL=40;
const coinG=new THREE.CylinderGeometry(.3,.3,.08,16);
const COINS=new THREE.InstancedMesh(coinG,std('#ffcf3a',.3,.7,.25),NCOIN),BILLS=new THREE.InstancedMesh(new THREE.BoxGeometry(1.0,.04,.5),std('#37b36a',.6,0,.12),NBILL);
for(const im of[COINS,BILLS]){im.frustumCulled=false;im.castShadow=true;HALL.add(im);}
const PILE=V(9.2,TY+.08,.2);
const pileH=(x:number,z:number)=>Math.max(0,2.0*(1-Math.hypot(x,z)/2.7));
const coinSpec=Array.from({length:NCOIN},(_,i)=>({ts:L8+.1+i*(2.2/NCOIN),x:(rnd(i+1)-.5)*3.6,z:(rnd(i+2)-.5)*3.6,sp:rnd(i+3)*8,rz:rnd(i+4)*6}));
const billSpec=Array.from({length:NBILL},(_,i)=>({ts:L8+.4+i*(2.0/NBILL),x:(rnd(i+11)-.5)*3.4,z:(rnd(i+12)-.5)*3.4,sp:rnd(i+13)*5,rz:rnd(i+14)*6}));
const dum=new THREE.Object3D();
function updMoney(t:number,on:boolean){const g=44;
 const put=(im:THREE.InstancedMesh,arr:typeof coinSpec,pil:number)=>arr.forEach((s,i)=>{if(!on||t<s.ts){dum.position.set(0,-50,0);dum.scale.setScalar(.001);dum.updateMatrix();im.setMatrixAt(i,dum.matrix);return;}
  const rest=TY+.08+pileH(s.x,s.z)+(i%7)*.05+pil;const dt=t-s.ts;const y0=TY+14;const y=Math.max(rest,y0-.5*g*dt*dt);const fall=y>rest+.001;
  dum.position.set(PILE.x+s.x*(fall?1:1),y,PILE.z+s.z);dum.rotation.set(fall?s.sp*dt*3:(i%5)*.2,s.rz,fall?s.sp*dt*2:(i%3)*.15);dum.scale.setScalar(1);dum.updateMatrix();im.setMatrixAt(i,dum.matrix);});
 put(COINS,coinSpec,0);put(BILLS,billSpec,.18);COINS.instanceMatrix.needsUpdate=true;BILLS.instanceMatrix.needsUpdate=true;}
// ================= CAST =================
const PAL=['#ff5a3c','#ffb400','#14c2a3','#3a7bff','#ff4d9a','#8a5cf5','#7ed321','#ff8a1f','#00b5ff','#e83a3a','#f5d90a','#1fb26b'];
const HAIR=['slick','crop','bun-small','ponytail-slim'];const HEADW=['cap','beanie','bandana','flatcap'];
const mkBean=(name:string,suit:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit,seed,hairColor:'#2a1a12',...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const NPOOL=16;const POOL:Bean[]=[];
for(let k=0;k<NPOOL;k++){const h=k%3===0?{headwear:HEADW[(k/3|0)%4],hwColor:PAL[(k+4)%PAL.length],hwTrim:PAL[(k+7)%PAL.length],hwBrim:'#20142a',hwPattern:'#ffffff'}:{hair:HAIR[k%4],hairColor:['#2a1a12','#6a3a1a','#c79a3a','#20142a','#8a2a2a'][k%5]};
 POOL.push(mkBean('c'+k,PAL[(k*5+2)%PAL.length],k+21,{...h,pants:['#2a2a4a','#3a2a3a','#1c3a4a'][k%3],glasses:k===5||k===11,stache:k===7?'neat':undefined} as any));}
const HSUIT='#2f63e6';
const HERO=mkBean('hero',HSUIT,3,{hair:'slick',hairColor:'#3a2418',paint:brandShirt(undefined,HSUIT,{scale:1.3,y:.62}),pants:'#1c2038'});
const DEAL=mkBean('dealer','#14101c',51,{hair:'crop',hairColor:'#20142a',pants:'#14101c',paint:(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#d8262f';c.fillRect(w*.44,h*.2,w*.12,h*.5);c.fillStyle='#ffd23f';for(let i=0;i<4;i++)c.fillRect(w*.47,h*.28+i*h*.1,w*.06,h*.03);}});
const MAKER=mkBean('maker','#ff8a1f',61,{headwear:'flatcap',hwColor:'#3a2a4a',hwTrim:'#ffd23f',hwBrim:'#20142a',hwPattern:'#ffffff',pants:'#2a2a4a',stache:'neat',stacheColor:'#5a3a1a'} as any);
const HIST1=mkBean('hist1','#6a4aa8',71,{hair:'crop',hairColor:'#cfcfd8',glasses:true,pants:'#2a2a4a',stache:'neat',stacheColor:'#cfcfd8'} as any);
const HIST2=mkBean('hist2','#1fb26b',81,{hair:'bun-small',hairColor:'#3a2418',glasses:true,pants:'#2a2a4a'} as any);
const FAM=[mkBean('fam1','#ff4d9a',91,{hair:'ponytail-slim',hairColor:'#6a3a1a',pants:'#3a2a3a'} as any),mkBean('fam2','#ffb400',92,{hair:'bun-small',hairColor:'#2a1a12',pants:'#2a2a4a'} as any),mkBean('fam3','#00b5ff',93,{hair:'crop',hairColor:'#c79a3a',pants:'#1c3a4a'} as any)];
const BEANS=[...POOL,HERO,DEAL,MAKER,HIST1,HIST2,...FAM];
const ST=POSES.stand.pose;
const K=(b:Bean,t:number,face:string|null,pose:Partial<import('../../engine/character').Pose>|null,d=0)=>{if(face)b.say({f:F(t),face,snap:true} as any);if(pose)b.say({f:F(t),d:d||undefined,snap:d===0,pose} as any);};
const HOLD={lh:[-.8,.46,.42],rh:[.4,.52,.55]};                           // notebook up, pencil hand near it
K(HERO,0,'smug',{...ST,...HOLD,hy:-.25,lean:.04});K(HERO,L2,'smug',{...ST,...HOLD,hy:.1},8);K(HERO,T_ERA,'content',{...ST,...HOLD,hy:-.2,lean:.06},8);
K(HERO,L3,'smug',{...ST,...HOLD,hy:.0},8);K(HERO,T_FLAW,'idea',{...ST,lh:[-.55,.5,.55],rh:[.75,.95,.35],hy:-.2},6);K(HERO,L4,'alert',{...ST,...HOLD,hy:-.3},8);
K(HERO,L5,'alert',{...ST,...HOLD,hy:-.3},8);K(HERO,L6,'think',{...ST,lh:[-.5,.45,.58],rh:[.28,.5,.62],hy:.1,lean:.18},8);K(HERO,T_TRACK,'smug',{...ST,lh:[-.5,.45,.58],rh:[.3,.55,.6],hy:-.1,lean:.2},8);
K(HERO,L7,'grin',{...ST,...HOLD,hy:-.3},8);K(HERO,L8,'beam',{...ST,lh:[-.55,.5,.55],rh:[.9,1.15,.25],hy:0},6);K(HERO,L9,'worry',{...ST,...HOLD,hy:-.25},8);
K(HERO,L10,'content',{...ST,lh:[-.35,-.1,.2],rh:[.4,.15,.3]},8);K(HERO,L12,'smug',{...ST,...HOLD,hy:.05},8);K(HERO,T_MEAS,'smug',{...ST,...HOLD},6);K(HERO,L13,'smile',{...ST,lh:[-.55,.5,.55],rh:[.75,.8,.4]},8);
K(DEAL,0,'deadpan',{...ST,rh:[.45,.6,.65],lh:[-.3,-.1,.2]});K(DEAL,T_MOV,'alert',{...ST,rh:[.5,.65,.6],lh:[-.3,-.1,.2]},8);
const WRENCH=new THREE.Group();{cylm(.07,1.5,std('#b6bccb',.3,.8),0,.35,0,WRENCH,8);const hd=new THREE.Mesh(new THREE.TorusGeometry(.2,.07,8,14,Math.PI*1.5),std('#b6bccb',.3,.8));hd.position.y=1.15;WRENCH.add(hd);WRENCH.visible=false;scene.add(WRENCH);}
K(MAKER,0,'content',{...ST,rh:[.6,.8,.5],lh:[-.3,-.1,.2]});K(MAKER,T_MOV,'smug',{...ST,rh:[.7,.9,.55],lh:[-.35,.3,.35],hy:.2},8);K(MAKER,T_FRUS,'grin',{...ST,rh:[.5,1.1,.45],lh:[-.4,.4,.35]},8);
const BAG=new THREE.Group();rbx(1.4,1.0,.5,.1,std('#8a5a2a',.7),0,0,0,BAG);rbx(.5,.25,.52,.05,std('#e8b23a',.4,.5),0,.2,0,BAG);const handle=new THREE.Mesh(new THREE.TorusGeometry(.28,.05,8,14,Math.PI),std('#3a2a1a',.7));handle.position.y=.5;BAG.add(handle);BAG.visible=false;scene.add(BAG);
K(HIST1,0,'worry',{...ST,lh:[-.6,.7,.45],rh:[.55,.8,.4]});K(HIST1,L11,'glare',{...ST,lh:[-.75,.8,.4],rh:[.95,.95,.3],hy:.25},6);K(HIST1,T_IDEA,'smile',{...ST,lh:[-.5,.45,.5],rh:[.5,.45,.5]},8);
K(HIST2,0,'worry',{...ST,lh:[-.5,.6,.4]});K(HIST2,L11,'unimpressed',{...POSES.point.pose,hy:-.3},6);K(HIST2,T_IDEA,'smile',{...ST,lh:[-.45,.4,.5],rh:[.45,.4,.5]},8);
FAM.forEach((b,i)=>{K(b,0,'smile',{...ST,rh:[.9,1.2,.2],lh:[-.9,1.1,.2]});K(b,T_HOUSES+.9,'beam',{...POSES.cheer.pose},8);});
// ---- crowd: 16 spots around the table, each shot a different arrangement (so no repeated row)
const FACE_MIX=['alert','shock','smile','worry','grin','alert','content','shock'];
const ARMS=[[[-.9,.85,.2],[.9,.85,.2]],[[-.8,.55,.35],[.8,.55,.35]],[[-.95,.95,.12],[.7,.45,.4]],[[-.7,.45,.4],[.95,.95,.12]],[[-.3,-.28,.06],[.3,-.28,.06]]];
type Spec={id:string,a:number,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,orb?:{c:[number,number],r:[number,number],a:[number,number],y:[number,number]},env?:'hall'|'street',hero?:'left'|'pile'|'bag'|'none'|'desk'|'front',hyaw?:number,ys?:number,lx?:number,trk?:boolean,crowd?:number,sh?:number};
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
const HC=(d:number,h:number,ang:number):P=>[HX+Math.sin(HYAW+ang)*d,h,HZ+Math.cos(HYAW+ang)*d];
const HL:P=[HX,3.0,HZ];
const SHOTS:Spec[]=[
 {id:'hook',a:0,hyaw:1.05,pos:[[-20.2,6.5,2.5],[-18.2,6.1,2.7]],look:[[-6.2,3.2,0],[-5.8,3.0,-.3]],fov:[40,37],dof:1.3,ys:.1,lx:.3,crowd:9,sh:34},
 {id:'jag',a:L2,pos:[HC(8.2,4.6,0),HC(7.2,4.5,-.2)],look:[HL,HL],fov:[36,34],dof:1.2,ys:.06,crowd:5,sh:26},
 {id:'era',a:T_ERA-.55,pos:[[-9,8.8,11.5],[-3,9.0,10.5]],look:[[-4.6,3.4,-3],[-4.0,3.6,-3]],fov:[48,48],dof:1.0,ys:.05,crowd:10,sh:36},
 {id:'luck',a:L3,pos:[HC(8.0,4.4,.2),HC(7.2,4.4,.35)],look:[HL,HL],fov:[38,36],dof:1.3,ys:.06,crowd:0,sh:26},
 {id:'flaw',a:T_FLAW-.15,pos:[[-9.0,7.4,5.8],[-7.4,6.9,4.6]],look:[[-4.6,2.5,-.4],[-4.6,2.5,-.4]],fov:[44,40],dof:1.1,ys:.06,crowd:4,sh:26},
 {id:'p37',a:L4,pos:[[-4.6,20,1.6],[-4.6,17.5,1.2]],look:[[-4.6,TY,.9],[-4.6,TY,.6]],fov:[40,40],dof:1.0,ys:0,crowd:0,sh:26},
 {id:'once',a:T_ONCE-.5,orb:{c:[-4.6,-.2],r:[10.5,9.0],a:[-.7,-.15],y:[7.5,7.0]},pos:[[0,0,0],[0,0,0]],look:[[-4.6,2.2,-.2],[-4.6,2.3,-.2]],fov:[42,40],dof:1.1,ys:.04,crowd:8,sh:26},
 {id:'perf',a:L5,pos:[[-1.0,6.8,9.2],[-2.8,6.4,8.4]],look:[[-4.6,2.6,-.5],[-4.6,2.6,-.5]],fov:[42,42],dof:1.1,ys:.03,crowd:7,sh:26},
 {id:'tilt',a:T_TILT-.3,pos:[[2.6,3.6,8.6],[-.2,3.4,8.0]],look:[[-4.6,2.6,-.3],[-4.6,2.6,-.3]],fov:[40,38],dof:1.0,ys:.06,crowd:0,sh:26},
 {id:'worn',a:T_WORN-.35,pos:[[1.6,7.6,4.8],[.8,6.8,4.0]],look:[[-2.6,3.0,-1.2],[-2.6,3.0,-1.2]],fov:[38,32],dof:1.0,ys:.1,crowd:0,sh:26},
 {id:'bias',a:T_MORE-.1,pos:[[-4.6,10.5,8.6],[-4.6,9.6,7.6]],look:[[-4.6,2.4,-1.0],[-4.6,2.4,-1.0]],fov:[44,44],dof:1.1,ys:-.06,crowd:0,sh:26},
 {id:'month',a:L6,pos:[HC(8.6,4.9,.3),HC(7.6,4.7,.4)],look:[HL,HL],fov:[38,36],dof:1.2,ys:.1,lx:.28,crowd:4,sh:26},
 {id:'pile',a:T_MONTH+.2,pos:[[-7.6,7.8,4.4],[-8.2,7.0,3.6]],look:[[-8.8,2.8,-.7],[-8.8,2.8,-.7]],fov:[46,44],dof:1.0,ys:.06,crowd:0,sh:26},
 {id:'bets',a:L7,pos:[[4.6,14.5,4.2],[5.0,12.5,3.4]],look:[[5.2,TY,1.6],[5.2,TY,1.2]],fov:[46,46],dof:1.0,ys:0,crowd:0,sh:30},
 {id:'fav',a:T_FAV-.4,pos:[[2.0,5.0,5.6],[7.2,4.6,5.0]],look:[[5.4,2.4,.2],[6.2,2.4,.2]],fov:[42,40],dof:1.0,ys:.05,crowd:0,sh:30},
 {id:'pour',a:L8,hero:'pile',pos:[[5.6,6.6,10.4],[7.4,7.0,9.4]],look:[[9.6,4.0,1.0],[9.8,3.8,1.0]],fov:[46,44],dof:1.2,ys:.1,crowd:0,sh:34},
 {id:'pile2',a:T_WON-.35,hero:'pile',pos:[[13.8,5.2,9.6],[12.8,5.0,8.4]],look:[[10.6,3.4,1.2],[10.6,3.4,1.2]],fov:[48,46],dof:1.1,ys:.08,crowd:0,sh:30},
 {id:'part',a:L9,pos:[[-4.6,17.5,1.9],[-4.4,15,1.5]],look:[[-4.6,TY,1.2],[-4.6,TY,.9]],fov:[40,40],dof:1.0,ys:0,crowd:0,sh:26},
 {id:'maker',a:T_MOV-.1,pos:[[-.5,5.0,10.5],[-1.5,4.8,9.5]],look:[[-4.0,3.3,2.0],[-4.0,3.3,2.0]],fov:[44,42],dof:1.1,ys:.04,crowd:0,sh:26},
 {id:'frus',a:T_FRUS-.2,pos:[HC(6.4,4.1,.15),HC(5.6,4.1,.25)],look:[HL,HL],fov:[34,32],dof:1.2,ys:.06,crowd:3,sh:26},
 {id:'home',a:L10,env:'street',hero:'bag',trk:true,pos:[[294.0,3.4,9.0],[293.6,3.3,8.6]],look:[[290.6,3.2,.9],[290.6,3.2,.9]],fov:[46,44],dof:1.2,ys:.2,sh:34},
 {id:'houses',a:L10+1.0,env:'street',hero:'bag',pos:[[296,6.4,13],[301,7.2,11.5]],look:[[302,3.2,-3],[303,3.2,-3]],fov:[50,50],dof:1.0,ys:.1,sh:40},
 {id:'hist',a:L11,pos:[[8.6,5.2,3.0],[9.4,5.0,2.4]],look:[[8.6,3.7,-6.0],[8.6,3.7,-6.0]],fov:[46,42],dof:1.1,ys:.1,crowd:0,sh:30},
 {id:'idea',a:T_IDEA-.2,pos:[[-9.0,5.0,6.8],[-7.6,4.6,5.6]],look:[[-4.6,3.2,-.6],[-4.6,3.2,-.6]],fov:[44,40],dof:1.1,ys:.14,crowd:6,sh:26},
 {id:'beat',a:L12,pos:[HC(7.0,4.4,-.1),HC(6.4,4.4,-.2)],look:[HL,HL],fov:[34,34],dof:1.2,ys:.06,crowd:0,sh:26},
 {id:'closed',a:T_MEAS-.15,hero:'desk',pos:[[-6.8,9.2,3.2],[-7.9,8.0,2.6]],look:[[-8.6,TY,1.5],[-8.6,TY,1.5]],fov:[40,36],dof:1.0,ys:0,crowd:0,sh:26},
 {id:'cta',a:L13,hero:'front',pos:[[-1.6,5.4,13.2],[-3.4,5.6,14.2]],look:[[-5.0,3.4,2.0],[-5.2,3.4,2.0]],fov:[44,44],dof:1.3,ys:.05,crowd:10,sh:34},
];
const CUT=SHOTS.map(s=>s.a);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const k=(s.e||ease.drift)(clamp((f/30-a)/(b-a)));let p=lerp3(s.pos[0],s.pos[1],k);let l=lerp3(s.look[0],s.look[1],k);
 if(s.orb){const r=lerp(s.orb.r[0],s.orb.r[1],k),an=lerp(s.orb.a[0],s.orb.a[1],k),y=lerp(s.orb.y[0],s.orb.y[1],k);p=[s.orb.c[0]+Math.sin(an)*r,y,s.orb.c[1]+Math.cos(an)*r];}
 if(s.trk){const d=VW*(f/30-a);p=[p[0]+d,p[1],p[2]];l=[l[0]+d,l[1],l[2]];}
 const fov=lerp(s.fov[0],s.fov[1],k);const ys=s.ys??.12;const lx=s.lx??0;if(ys||lx){const pv=V(...p),lv=V(...l),dir=lv.clone().sub(pv),dist=dir.length();dir.normalize();const right=V().crossVectors(dir,V(0,1,0));if(right.lengthSq()<1e-6)right.set(1,0,0);right.normalize();const up=V().crossVectors(right,dir).normalize();
  lv.addScaledVector(up,-ys*2*dist*Math.tan(fov*Math.PI/360));lv.addScaledVector(right,lx*dist*Math.tan(fov*Math.PI/360)*W/H);l=[lv.x,lv.y,lv.z];}
 return cam(p,l,fov,s.dof??1.2);}};});
const cutFrames=CUT.map(F);
{const mi=SHOTS.findIndex(x=>x.id==='month');const c=MOVES[mi].at(F(19.5));applyCam(camera,c);camera.fov=c.fov;camera.aspect=W/H;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
 const D=19.5,hh=Math.tan(c.fov*Math.PI/360)*D,ww=hh*W/H;const nx=.27,ny=.4;
 const p=camera.position.clone().addScaledVector(V(0,0,-1).applyQuaternion(camera.quaternion),D).addScaledVector(V(1,0,0).applyQuaternion(camera.quaternion),nx*ww).addScaledVector(V(0,1,0).applyQuaternion(camera.quaternion),ny*hh);
 SIGNG.position.set(p.x,0,p.z);SIGNG.rotation.y=Math.atan2(camera.position.x-p.x,camera.position.z-p.z);const y=p.y;SIGN_H.position.y=y;POLES.forEach(m=>{m.scale.y=y/2.2;m.position.y=y/2-.2;});}
const shotAt=(t:number)=>{let i=0;for(let k=0;k<CUT.length;k++)if(t>=CUT[k])i=k;return i;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
let LOOKP=V();
const ovF=(b:{g:THREE.Group,w:number},v:boolean,t:number,t0:number,fx:number,fy:number,frac:number)=>{b.g.visible=v;if(!v)return;const q=camera.quaternion;const d=Math.max(3,camera.position.distanceTo(LOOKP)*.5);const hh=Math.tan(camera.fov*Math.PI/360)*d,ww=hh*W/H;
 const p=camera.position.clone().addScaledVector(V(0,0,-1).applyQuaternion(q),d).addScaledVector(V(1,0,0).applyQuaternion(q),fx*ww).addScaledVector(V(0,1,0).applyQuaternion(q),fy*hh);
 b.g.position.copy(p);b.g.quaternion.copy(q);b.g.scale.setScalar(frac*2*ww/(b.w+.5)*popS(t,t0));};
const faceTo=(b:Bean,tx:number,tz:number)=>{b.root.rotation.set(0,Math.atan2(tx-b.root.position.x,tz-b.root.position.z),0);};
const stand=(b:Bean,x:number,y:number,z:number,tx:number,tz:number)=>{b.root.visible=true;b.root.position.set(x,y,z);b.root.scale.setScalar(1);faceTo(b,tx,tz);b.setWalk(0,0);};
const idle=(b:Bean,t:number,k:number)=>{b.root.position.y+=.04*Math.abs(Math.sin(t*2.1+k));b.root.rotation.y+=.05*Math.sin(t*1.3+k);};
const SPOTS:[number,number][]=[[-9,-5.4],[-6.6,-6.2],[-3.0,-5.6],[-.4,-6.6],[2.6,-5.4],[5.2,-6.4],[8.0,-5.4],[10.6,-6.6],[-11.6,-3.2],[-12.4,-.6],[12.9,-2.4],[13.4,1.0],[-7.8,-8.6],[-1.6,-9.0],[4.0,-8.6],[9.6,-9.0]];
// each shot gets its own mix: which pool bean stands where, and a small offset
const crowdPlace=(si:number,t:number,n:number,skipNear:P|null)=>{let used=0;const arr=SPOTS.map((s,i)=>i);const off=(si*5+3)%SPOTS.length;
 for(let j=0;j<SPOTS.length&&used<n;j++){const i=arr[(j+off)%SPOTS.length];const sp=SPOTS[i];const x=sp[0]+Math.sin(si*1.7+i)*.7,z=sp[1]+Math.cos(si*2.3+i*1.3)*.5;
  if(x>-6&&x<-3.2&&z<-.5&&z>-3.4)continue;                       // keep the dealer lane free behind the wheel
  const b=POOL[(i*3+si*5)%NPOOL];if(b.root.visible)continue;
  if(skipNear&&Math.hypot(x-skipNear[0],z-skipNear[2])<5.0)continue;
  b.root.visible=true;b.root.position.set(x,0,z);b.root.scale.setScalar(.96+rnd(i+si)*.1);faceTo(b,-2+Math.sin(si+i)*3,0);b.setWalk(0,0);
  const arms=ARMS[(i+si)%ARMS.length];const bob=Math.sin(t*3.1+i*1.9)*.5+.5;
  (b as any)._arms=arms;b.root.position.y+=0;b.root.rotation.y+=Math.sin(t*1.3+i)*.05+(bob-.5)*.03;used++;}};
// crowd beans' keys are set once per frame in place(); to keep it deterministic every key is re-issued from the frame number
function crowdKeys(si:number,f:number){POOL.forEach((b,k)=>{(b as any).keys=[];const i=(k*3+si*5)%SPOTS.length;const arms=ARMS[(k+si)%ARMS.length];const t=f/30;
  const face=t>=L8&&t<L9?(t<L8+3.6?'beam':'shock'):t>=L13?'smile':FACE_MIX[(k+si)%FACE_MIX.length];
  const sway=Math.sin(t*2.2+k*1.7);
  b.say({f:0,face,snap:true} as any);
  b.say({f:0,snap:true,pose:{...ST,lh:[arms[0][0],arms[0][1]+.08*sway,arms[0][2]],rh:[arms[1][0],arms[1][1]-.08*sway,arms[1][2]],hy:.25*Math.sin(t*.9+k)}} as any);});}
function place(f:number){const t=f/30;const si=shotAt(t),sp=SHOTS[si];
 const street=sp.env==='street';HALL.visible=!street;STREET.visible=street;
 const hs=sp.hero??'left';
 BEANS.forEach(b=>b.root.visible=false);
 // ---- wheel: rotor spin, ball, lit pockets, tilt, scratch, partitions
 ROTOR.rotation.y=rotorA(t);
 const tilt=smooth((t-(T_TILT-.2))/.7)*(t<L6?1:0)*.26;WHEEL.rotation.set(tilt*.45*Math.sin(t*1.1)+tilt*.5,0,-tilt+(t>=T_TILT&&t<L6?.02*Math.sin(t*5):0));
 const bl=ballAt(t);BALL.position.set(Math.cos(bl.a)*bl.r,bl.y,-Math.sin(bl.a)*bl.r);
 {const sw=smooth((t-(L4+.18))/2.6);const nL=t<L4+.18?0:Math.floor(sw*NP);const allOff=t>=T_ONCE-.4;const oneI=WHEELSEQ.indexOf(17);
  for(let i=0;i<NP;i++){let v=false;const m=LIT[i].material as THREE.MeshBasicMaterial;
   if(t>=L4+.18&&t<T_ONCE-.4)v=i<nL||t>L4+2.9;
   else if(t>=T_ONCE-.4&&t<L5){v=i===oneI;}
   else if(t>=T_FLAW-.1&&t<L4){v=FAVI.includes(i)&&Math.sin(t*14)>-.3;}
   else if(t>=T_MORE&&t<L9){v=FAVI.includes(i);}
   LIT[i].visible=v;if(v){const hot=(t>=T_MORE&&t<L9)||t<L4;m.color.set(hot?'#ff8a1f':'#ffd23f').multiplyScalar(2.1+.5*Math.sin(t*9+i));}
   void allOff;}}
 {const v=win(t,T_WORN-.3,T_MORE+.1);SCR.visible=v;if(v){SCR.position.set(Math.cos(.5)*2.5,.95,-Math.sin(.5)*2.5);SCR.rotation.y=-.5+1.2;SCR.scale.setScalar(popS(t,T_WORN-.3,1.2,.3)*1.9);}}
 PART.forEach((p,i)=>{const t0=T_MOV-.85+i*.03;const v=t>=t0&&t<L10+.1;p.visible=v;if(v){const k=smooth((t-t0)/.35);const a=pkAng(i)+STEP/2,r=lerp(1.55+2.6,1.55,k);p.position.set(Math.cos(a)*r,.14,-Math.sin(a)*r);}});
 // ---- chips / glow on the favoured numbers
 FCHIPS.forEach((c,i)=>{const v=t>=L7+.15+i*.28&&t<L8+.1;c.g.visible=v;if(v)c.g.scale.setScalar(popS(t,L7+.15+i*.28,1.08,.25));});
 FGLOW.forEach((m,i)=>{const v=t>=T_FAV-.1&&t<L8+.1;m.visible=v;if(v)m.scale.setScalar(1+.18*Math.sin(t*9+i));});
 // ---- notebook pages piling (pile shot) and the table notebook (closes at "measured")
 PAGES.forEach((p,i)=>{const t0=T_MONTH-.9+i*.06;const v=t>=t0&&t<L7+2;p.visible=v&&(sp.id==='pile'||sp.id==='month');if(!p.visible)return;const dt=t-t0;const rest=PILEP.y+i*.045+.025;const y=Math.max(rest,PILEP.y+9-.5*38*dt*dt);
  p.position.set(PILEP.x+Math.sin(i*1.9)*.18,y,PILEP.z+Math.cos(i*2.3)*.18);p.rotation.set(y>rest+.01?dt*2:0,i*.7+(y>rest+.01?dt*3:0),0);});
 NOTE2.visible=sp.id==='closed';{const k=smooth((t-(T_MEAS-.05))/.6);(NOTE2 as any).pv.rotation.y=-Math.PI*(1-k)*.97;}
 NOTE2.position.set(-8.6,TY+.2,1.5);
 // ---- money
 updMoney(t,win(t,L8,L10)&&(sp.id==='pour'||sp.id==='pile2'));
 // ---- wrench in the maker's hand
 // ---- cast
 const crowdOn=!!sp.crowd&&!street;
 if(crowdOn){crowdKeys(si,f);crowdPlace(si,t,sp.crowd!,(hs==='left'||hs==='front'||hs==='desk')?[hs==='front'?-4.3:HX,0,hs==='front'?5.9:HZ]:null);}
 const heroPos=hs==='left'?[HX,0,HZ]:hs==='pile'?[12.2,0,2.9]:hs==='bag'?[0,0,0]:hs==='desk'?[HX,0,1.0]:null;
 if(hs==='front'){stand(HERO,-4.3,0,5.9,-1.0,14);HERO.root.rotation.y+=.15;}
 if(hs==='left'||hs==='pile'||hs==='desk'){const tx=hs==='pile'?10.2:-4.6,tz=hs==='pile'?.2:-.2;stand(HERO,heroPos![0],0,heroPos![2],tx,tz);(HERO.root.rotation.y=0);HERO.root.rotation.y=hs==='pile'?Math.atan2(9.2-12.2,.2-2.9)+.5:(sp.hyaw??HYAW);}
 if(hs==='bag'){const d=VW*(t-L10);const x0=289.5+d;stand(HERO,x0,0,.9,x0+5,.9);HERO.root.rotation.y=Math.PI/2-.35;HERO.setWalk(d,t<T_HOUSES+.3?1:smooth(1-(t-T_HOUSES-.3)/.6));}
 if(!street){stand(DEAL,-4.6,0,-5.2,-4.6,0);DEAL.root.position.y=0;}
 if(sp.id==='maker'||sp.id==='part'||sp.id==='frus'){stand(MAKER,-3.0,0,5.4,-1.0,13);MAKER.root.rotation.y+=.1;}
 if(sp.id==='frus'){}
 if(sp.id==='hist'){stand(HIST1,7.4,0,-6.0,9.2,-6.0);HIST1.root.rotation.y=1.1;stand(HIST2,9.8,0,-6.1,7.6,-6.0);HIST2.root.rotation.y=-1.1;}
 if(street){FAM.forEach((b,i)=>{stand(b,300-1.6+i*3.4+(i===1?1.4:0),0,-4.2+(i===2?.8:0),300+(i*3.4)-4,6);});FAM[2].root.scale.setScalar(.78);}
 if(HERO.root.visible&&hs!=='bag')idle(HERO,t,0);if(DEAL.root.visible)idle(DEAL,t,1.3);if(MAKER.root.visible)idle(MAKER,t,2.1);if(HIST1.root.visible){idle(HIST1,t,3.2);idle(HIST2,t,4.4);}FAM.forEach((b,i)=>{if(b.root.visible)idle(b,t,5+i);});
 // houses pop in
 HOUSES.forEach((g,i)=>{const t0=T_HOUSES+i*.2;const v=street&&t>=t0;g.visible=v;if(v)g.scale.setScalar(Math.max(.001,popS(t,t0,1.06,.3)));});
 // hero notebook and wrench on the hand
 {const hv=HERO.root.visible&&hs!=='bag'&&hs!=='desk'&&hs!=='pile';NOTE.visible=hv;WRENCH.visible=MAKER.root.visible&&win(t,T_MOV,L10);BAG.visible=HERO.root.visible&&hs==='bag';}
 // ---- boards
 const SR=sp.id; void SR;
 ovF(B.hook,t<L2-.05,t,-.4,0,.78,.8);ovF(B.jag,win(t,L2,T_ERA-.55),t,L2,0,.74,.74);ovF(B.era,win(t,T_ERA-.55,L3),t,T_ERA-.5,0,.72,.5);
 ovF(B.luck,win(t,L3,T_FLAW-.45),t,L3,0,.74,.6);ovF(B.flaw,win(t,T_FLAW-.45,L4),t,T_FLAW-.4,0,.62,.62);
 ovF(B.p37,win(t,L4,T_ONCE-.5),t,L4,0,.76,.5);ovF(B.one,win(t,T_ONCE-.5,L5),t,T_ONCE-.45,0,.74,.6);
 ovF(B.perf,win(t,L5,T_TILT-.3),t,L5,0,.78,.78);ovF(B.tilt,win(t,T_TILT-.3,T_WORN-.35),t,T_TILT-.25,0,.76,.62);ovF(B.worn,win(t,T_WORN-.35,T_MORE-.1),t,T_WORN-.3,0,.76,.64);
 {const v=win(t,T_MORE-.1,L6);CHART.g.visible=v;if(v){CHART.upd(Math.round(smooth((t-T_MORE-.1)/.9)*10)/10);ovF(CHART,true,t,T_MORE-.1,0,.5,.74);}}
 {const v=win(t,L6,T_MONTH+.2);CAL.g.visible=v;if(v){CAL.upd(Math.max(1,Math.min(30,1+Math.floor(smooth((t-L6)/(T_MONTH-L6+.2))*29))));ovF(CAL,true,t,L6,-.5,.76,.3);}}
 ovF(B.bet,win(t,L7,L8),t,L7,0,.76,.62);
 ovF(B.won,win(t,L8+.9,L9),t,L8+.9,0,.76,.82);
 ovF(B.mov,win(t,L9,L10),t,L9,0,.76,.62);ovF(B.home,win(t,L10+1.0,L11),t,L10+1.0,0,.76,.62);
 ovF(B.disp,win(t,L11,T_IDEA),t,L11,0,.76,.56);ovF(B.idea,win(t,T_IDEA,L12),t,T_IDEA,0,.76,.54);ovF(B.meas,win(t,T_MEAS-.15,L13),t,T_MEAS-.1,0,.76,.56);
 {const v=t>=L13;QB.g.visible=v;if(v){QB.upd(0);ovF(QB,true,t,L13,0,.74,.84);}}
}
const QB=dyn(8.4,2.8,(v)=>(c,w,h)=>{PR.frameDraw(v>=1?'#c0392b':'#1c4f8a','#ffd23f')(c,w,h);if(v>=1){PR.fitText(c,'WATCH THE WHEEL',w/2,h*.3,w*.9,h*.34,'#ffffff','#14101c',900,.09);PR.fitText(c,'A WHOLE MONTH?',w/2,h*.72,w*.9,h*.36,'#ffd23f','#14101c',900,.09);}else{PR.fitText(c,'WOULD YOU WATCH',w/2,h*.3,w*.9,h*.34,'#ffffff','#14101c',900,.09);PR.fitText(c,'A MONTH?',w/2,h*.72,w*.86,h*.36,'#ffd23f','#14101c',900,.09);}});
void QB;
const signBox=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);let x0=9,x1=-9,y0=9,y1=-9,behind=false;for(const [a,b] of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld).project(camera);if(p.z>1)behind=true;x0=Math.min(x0,p.x);x1=Math.max(x1,p.x);y0=Math.min(y0,p.y);y1=Math.max(y1,p.y);}return {x0,x1,y0,y1,w:(x1-x0)/2,inside:!behind&&x0>-.94&&x1<.94&&y0>-.9&&y1<.9};};
const OCC=new THREE.Raycaster();let OCCL:THREE.Object3D[]=[];
const buildOcc=()=>{OCCL=[];scene.traverse(o=>{if((o as THREE.Mesh).isMesh&&!o.userData.noInk&&!(o as any).isInstancedMesh&&o.layers.test(camera.layers)){let ov=false;o.traverseAncestors(a=>{if(a.userData.overlay)ov=true;});if(!ov)OCCL.push(o);}});};
const occluded=(o:THREE.Object3D,w:number,h:number)=>{o.updateWorldMatrix(true,false);const ws:THREE.Vector3[]=[V(0,0,0),V(-w*.45,-h*.4,0),V(w*.45,-h*.4,0),V(-w*.45,h*.4,0),V(w*.45,h*.4,0)].map(p=>p.applyMatrix4(o.matrixWorld));
 const cand=OCCL.filter(x=>{let v=x.visible;if(v)x.traverseAncestors(a=>{if(!a.visible)v=false;});return v&&!o.getObjectById(x.id);});
 for(const p of ws){const d=p.clone().sub(camera.position),L=d.length();OCC.set(camera.position,d.normalize());OCC.far=L-.2;const hit=OCC.intersectObjects(cand,false);if(hit.length){(window as any).occHit=[hit[0].object.geometry?.type,hit[0].object.position.toArray().map((v:number)=>+v.toFixed(1)),hit[0].object.parent?.position.toArray().map((v:number)=>+v.toFixed(1))];return true;}}return false;};
function probe(){const res:any[]=[];
 const test=(id:string,o:THREE.Object3D,w:number,h:number)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const b=signBox(o,w,h);const c=V().setFromMatrixPosition(o.matrixWorld);const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(camera.position).toFixed(1),wf:+b.w.toFixed(2),inside:b.inside});};
 test('sign-back',SIGN_H,3.2,2.0);test('sign-street',SIGN_S,3.6,1.1);
 if(HERO.root.visible){const wp=HERO.torso.getWorldPosition(V());const q=wp.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1){const face=V(0,0,1).applyQuaternion(HERO.root.quaternion);const toCam=camera.position.clone().sub(wp).normalize();res.push({id:'shirt-hero',cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+wp.distanceTo(camera.position).toFixed(1),facing:+face.dot(toCam).toFixed(2),inside:true});}}
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;const si=shotAt(t),sp=SHOTS[si];
 look(sp.env==='street'?L_DAY:L_HALL);
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);LOOKP=c.look;
 place(f);scene.updateMatrixWorld(true);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 // notebook / wrench / bag follow the hands (after the pose is solved)
 scene.updateMatrixWorld(true);
 if(NOTE.visible){const hp=HERO.hands[0].getWorldPosition(V());const yaw=HERO.root.rotation.y;NOTE.position.copy(hp).add(V(Math.sin(yaw)*.12,.02,Math.cos(yaw)*.06));NOTE.rotation.set(-.35,yaw+Math.PI*.0-.25,0);(NOTE as any).pv.rotation.y=-Math.PI*.96;}
 if(WRENCH.visible){const hp=MAKER.hands[1].getWorldPosition(V());WRENCH.position.copy(hp).add(V(0,-.35,.0));WRENCH.rotation.set(0,MAKER.root.rotation.y,-.5+.2*Math.sin(t*6));}
 if(BAG.visible){const hp=HERO.hands[1].getWorldPosition(V());BAG.position.copy(hp).add(V(0,-.55,0));BAG.rotation.set(0,HERO.root.rotation.y,.05*Math.sin(t*5));}
 scene.updateMatrixWorld(true);
 if(!OCCL.length)buildOcc();
 // brand signs: only drawn while fully in frame and not hidden behind anything (never half-cut)
 const gated=(S:THREE.Object3D,on:boolean,w:number,h:number)=>{S.visible=on;if(on){S.updateMatrixWorld(true);S.visible=signBox(S,w,h).inside&&!occluded(S,w,h);}};
 gated(SIGN_H,sp.env!=='street',3.2,2.0);POLES.forEach(m=>m.visible=SIGN_H.visible);gated(SIGN_S,sp.env==='street',3.6,1.1);
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const sh=sp.sh??30;const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==sh){Object.assign(shc,{left:-sh,right:sh,top:sh,bottom:-sh,far:90+sh});shc.updateProjectionMatrix();}
 scene.updateMatrixWorld(true);
 Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);
 if(HERO.root.visible&&sp.env!=='street'||HERO.root.visible&&sp.env==='street'){const wp=HERO.torso.getWorldPosition(V());const q=wp.clone().project(camera);if(q.z<1){const dist=wp.distanceTo(camera.position),ppu=H/(2*dist*Math.tan(camera.fov*Math.PI/360));const bw=2.6*ppu,bh=1.5*ppu;Ty.heads[f].push({x:(q.x+1)/2*W-bw/2,y:(1-q.y)/2*H-bh/2,w:bw,h:bh} as any);}}
 probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
void COVER;(window as any).brandScan=(f:number)=>{renderWorld(f,false);const dbg:any={};for(const [id,S,w,h] of [['H',SIGN_H,3.2,2.0],['S',SIGN_S,3.6,1.1]] as any[]){const v=S.visible;S.visible=true;S.updateMatrixWorld(true);const b=signBox(S,w,h);dbg[id]={x0:+b.x0.toFixed(2),x1:+b.x1.toFixed(2),y0:+b.y0.toFixed(2),y1:+b.y1.toFixed(2),in:b.inside,occ:b.inside?occluded(S,w,h):null,hit:(window as any).occHit};S.visible=v;}return {...(window as any).contactDiagnostics,dbg};};
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
