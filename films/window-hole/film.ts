import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import * as PR from '../../engine/tprops';
import words0 from './audio/words-tight.json';
// "Why Do Airplane Windows Have a Tiny Hole?" Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(31.2);
const PUNCT:Record<number,string>={6:'.',8:'.',13:'.',19:'.',27:'.',33:'?',34:'',44:'.',51:'.',60:',',67:'.',81:'.',88:'.',92:',',97:'.',113:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;   // frame-exact, so scene switches land with the cuts
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
// line starts (words-tight.json)
const L2=T(9),L3=T(20),L4=T(28),NO_=T(34),L5=T(35),L6=T(45),L7=T(52),L8=T(61),L9=T(68),L10=T(82),L11=T(89),L12=T(98);
const WY=3.2,WW=3.0,WH=4.2,HOLE_Y=1.9,HOLE_R=.17;
const DX=60;                                   // pane demo station
const std=PR.std,bx=PR.bx;

function rrShape(w:number,h:number,r:number){const s=new THREE.Shape();const x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s;}
function rim(w:number,h:number,r:number,thick:number,mat:THREE.Material){const pts=rrShape(w,h,r).getSpacedPoints(120).map(p=>V(p.x,p.y,0));const c=new THREE.CatmullRomCurve3(pts,true);const m=new THREE.Mesh(new THREE.TubeGeometry(c,200,thick,10,true),mat);m.castShadow=true;return m;}
const flat=(color:string,opacity=1,k=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),transparent:opacity<1,opacity,depthWrite:opacity>=1,toneMapped:false,side:THREE.DoubleSide});
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
/** the breather hole: dark centre, bright ring, pulsing halo */
function holeMark(r:number){const g=new THREE.Group();g.add(new THREE.Mesh(new THREE.CircleGeometry(r*.72,32),flat('#14101c')));
 g.add(new THREE.Mesh(new THREE.TorusGeometry(r,r*.26,12,48),flat('#ff8a1f',1,1.5)));const halo=noInk(new THREE.Mesh(new THREE.RingGeometry(r*1.5,r*1.85,48),flat('#ffc93c',.7,1.6)));g.add(halo);return {g,halo};}
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,'#ffd23f')(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.86,H_*.6,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.4]},bloom:.4});
camera.far=400;camera.updateProjectionMatrix();
const L_CABIN={h:['#fff4e4','#8a8098'] as [string,string],hi:1.15,k:'#fff1d2',ki:2.4,kp:[-6,12,12,0,0] as number[],r:'#bcd8ff',ri:.6,env:.7,bg:'#2c3a66',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.3,.6,.7]};
const L_DEMO={...L_CABIN,bg:'#16264f',hi:1.0,ki:2.2};
// ================= CABIN =================
const CABIN=new THREE.Group();scene.add(CABIN);
{const wall=rrShape(22,20,.1);const cut=rrShape(WW,WH,1.15);wall.holes.push(new THREE.Path(cut.getSpacedPoints(100).map(p=>new THREE.Vector2(p.x,p.y+(WY-6)))));
 const m=new THREE.Mesh(new THREE.ExtrudeGeometry(wall,{depth:.35,bevelEnabled:false,curveSegments:24}),std('#e9e2d4',.8));m.position.set(0,6,-.35);m.receiveShadow=true;CABIN.add(m);
 const r1=rim(WW,WH,1.15,.17,std('#f7f3ea',.5));r1.position.set(0,WY,.03);CABIN.add(r1);const r2=rim(WW+.62,WH+.62,1.4,.07,std('#b9b2c4',.6));r2.position.set(0,WY,.02);CABIN.add(r2);
 const shade=bx(WW-.5,.26,.12,std('#cfc8d8',.6),0,WY+WH/2+.04,.12,CABIN);void shade;
 bx(22,1.3,1.4,std('#d7d0c4',.7),0,8.2,.3,CABIN);bx(22,.16,.2,flat('#fff2c8',1,1.5),0,7.45,1.0,CABIN);   // overhead bin and lamp strip
 bx(22,.5,.2,std('#3b5fbd',.6),0,.55,.02,CABIN);bx(22,.4,6,std('#4a4660',.9),0,-.2,2,CABIN);}
// seats at the edges: they sell "aircraft cabin" in frame 0
for(const s of[-1,1]){const seat=new THREE.Group();bx(1.5,3.0,.6,std('#2f55b8',.8),0,1.5,0,seat);bx(1.25,.85,.72,std('#24458f',.8),0,3.1,.02,seat);bx(1.0,.4,.75,std('#f2ede0',.7),0,3.3,.04,seat);seat.position.set(s*2.25,-1.5,2.4);seat.rotation.y=-s*.18;CABIN.add(seat);}
// outside: sky, clouds and a wing, seen through the window
{const sky=PR.cv(512,1024,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#1f6fd0');g.addColorStop(.62,'#8fc8f4');g.addColorStop(1,'#e8f4ff');c.fillStyle=g;c.fillRect(0,0,w,h);
  c.fillStyle='#ffffff';for(let i=0;i<46;i++){const x=rnd(i)*w,y=h*(.66+rnd(i+9)*.34),r=18+rnd(i+3)*52;c.globalAlpha=.55+rnd(i+5)*.4;c.beginPath();c.ellipse(x,y,r*1.9,r*.7,0,0,7);c.fill();}});
 const p=noInk(new THREE.Mesh(new THREE.PlaneGeometry(11,18),new THREE.MeshBasicMaterial({map:PR.tex(sky),toneMapped:false})));p.position.set(0,3.2,-6);CABIN.add(p);
 const wg=new THREE.Shape();wg.moveTo(-3.4,-.9);wg.lineTo(1.5,.75);wg.lineTo(2.0,.75);wg.lineTo(-.2,-1.9);wg.lineTo(-3.4,-1.9);
 const wing=new THREE.Mesh(new THREE.ExtrudeGeometry(wg,{depth:.18,bevelEnabled:false}),std('#cfd6e2',.35,.5));wing.position.set(.25,2.55,-3.2);CABIN.add(wing);
 const tip=bx(.16,.8,.3,std('#e5432a',.5),1.5,3.55,-3.0,CABIN);tip.rotation.z=-.3;wing.position.x=-.45;
 const pod=new THREE.Mesh(new THREE.CylinderGeometry(.34,.28,1.25,24),std('#8f9ab0',.35,.5));pod.rotation.z=Math.PI/2-.35;pod.position.set(-1.45,1.45,-2.9);CABIN.add(pod);
 for(const k of[0,1]){const l=noInk(new THREE.Mesh(new THREE.PlaneGeometry(3.2,.045),flat('#5a6784')));l.position.set(-.7+k*.35,2.25-k*.35+.15,-2.95);l.rotation.z=.4;CABIN.add(l);}}
const glass=noInk(new THREE.Mesh(new THREE.ShapeGeometry(rrShape(WW-.12,WH-.12,1.1),32),flat('#cfeaff',.12)));glass.position.set(0,WY,-.06);CABIN.add(glass);
const glint=noInk(new THREE.Mesh(new THREE.PlaneGeometry(.34,3.2),flat('#ffffff',.14)));glint.position.set(-.75,WY+.1,-.04);glint.rotation.z=-.28;CABIN.add(glint);
const HOLE=holeMark(HOLE_R);HOLE.g.position.set(0,HOLE_Y,.0);CABIN.add(HOLE.g);
// fog between the panes, drawn into the hole
const puff=PR.tex(PR.cv(128,128,(c)=>{const g=c.createRadialGradient(64,64,4,64,64,62);g.addColorStop(0,'rgba(255,255,255,.95)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,128,128);}));
const FOG=Array.from({length:110},(_,i)=>{const d=.34+rnd(i)*.42;const m=noInk(new THREE.Mesh(new THREE.PlaneGeometry(d,d),new THREE.MeshBasicMaterial({map:puff,transparent:true,opacity:.55,depthWrite:false,toneMapped:false})));const x=(rnd(i+1)-.5)*2.1,y=HOLE_Y-.2+rnd(i+2)*1.7;m.position.set(x,y,-.03);CABIN.add(m);return {m,x,y,i};});
const PURPOSE=label('ON PURPOSE','#c0392b',2.5,.66);CABIN.add(PURPOSE.g);
const LEAK=label('LEAK?','#c0392b',1.7,.75);CABIN.add(LEAK.g);const NOSIGN=label('NO.','#1c7a3e',2.4,1.3);CABIN.add(NOSIGN.g);
const NOFOG=label('NO FOG','#1c4f8a',2.4,.75);CABIN.add(NOFOG.g);
const SIGN0=brandSign({w:5.6,h:1.15,style:'banner',bg:'#ffd23f',glow:1.05});SIGN0.position.set(0,6.55,.45);CABIN.add(SIGN0);
// ================= PANE DEMO =================
const DEMO=new THREE.Group();DEMO.position.x=DX;scene.add(DEMO);
const mkPane=(col:string,hole:boolean,sm:boolean)=>{const g=new THREE.Group();const w=sm?WW*.94:WW,h=sm?WH*.94:WH;const fill=noInk(new THREE.Mesh(new THREE.ShapeGeometry(rrShape(w,h,1.1),32),flat(col,.2)));g.add(fill);
 const frameMat=std(col,.35,0,.35);g.add(rim(w,h,1.1,.1,frameMat));let hm:ReturnType<typeof holeMark>|null=null;if(hole){hm=holeMark(HOLE_R);hm.g.position.set(0,HOLE_Y-WY,.02);g.add(hm.g);}DEMO.add(g);return {g,fill,frameMat,hm};};
const OUT=mkPane('#4ab4ff',false,false),MID=mkPane('#ffc93c',true,false),INN=mkPane('#f4f1ff',false,true);
const stand=bx(5.4,.35,5.4,std('#2b3d6e',.8),0,.55,0,DEMO);stand.receiveShadow=true;
const NM=[label('OUTER','#1c4f8a',1.55,.5),label('MIDDLE','#a86a00',1.65,.5),label('INNER','#4a4670',1.45,.5)];NM.forEach(n=>DEMO.add(n.g));
const SIGN1=brandSign({w:4.2,h:.9,style:'banner',bg:'#ffd23f',glow:1.1,doubleSided:true});DEMO.add(SIGN1);
const arrowSet=(n:number,len:number,col:string,r:number)=>Array.from({length:n},()=>{const a=PR.arrow3(len,col,r,1.5);a.visible=false;DEMO.add(a);return a;});
const IN=arrowSet(12,1.45,'#ff8a1f',.075),OUTA=arrowSet(3,.75,'#4ad8ff',.05),FLOW=arrowSet(7,.6,'#ff8a1f',.05);
const CABL=label('CABIN AIR','#a84a00',2.1,.6),OUTL=label('OUTSIDE','#1c4f8a',1.9,.6);DEMO.add(CABL.g,OUTL.g);
const drawGauge=(v:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.fillStyle='#ffd23f';PR.fitText(c,'PUSH',w/2,h*.14,w*.5,h*.17,'#ffd23f','#050a18',900,.08);
 const bar=(x:number,frac:number,col:string,t:string)=>{c.fillStyle='#2a3350';c.fillRect(x,h*.28,w*.22,h*.52);c.fillStyle=col;c.fillRect(x,h*(.8-.52*frac),w*.22,h*.52*frac);PR.fitText(c,t,x+w*.11,h*.9,w*.4,h*.1,'#ffffff','#050a18',900,.08);};
 bar(w*.2,.96*v,'#ff8a1f','INSIDE');bar(w*.58,.24*v,'#4ad8ff','OUT');};
const GAUGE=PR.board(2.5,2.3,drawGauge(0),{frame:'#2a1a12'});GAUGE.g.visible=false;DEMO.add(GAUGE.g);let gk=-1;
const TAKES=label('TAKES THE LOAD','#c0392b',3.4,.66);DEMO.add(TAKES.g);
const FAR=label('FARTHEST FROM YOU','#1c7a3e',3.9,.66);DEMO.add(FAR.g);
const CRACK=new THREE.Group();OUT.g.add(CRACK);
{const seg=(a:[number,number],b:[number,number])=>{const m=PR.link(.028,flat('#ffffff',1,2),CRACK);m.set(V(a[0],a[1],.1),V(b[0],b[1],.1));noInk(m.mesh);};
 const path:[number,number][]=[[1.3,1.4],[.8,.95],[.95,.55],[.35,.3],[.5,-.15],[-.1,-.4],[0,-.95],[-.6,-1.35]];for(let i=1;i<path.length;i++)seg(path[i-1],path[i]);seg([.35,.3],[-.35,.55]);seg([-.1,-.4],[-.8,-.3]);}
// ================= CAST =================
const HOSTSUIT='#2f63e6';
const HOST=new Bean(v5({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.3,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3} as CastOptions));scene.add(HOST.root);HOST.noBlinkUntil=0;
const K=(t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{HOST.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const ST=POSES.stand.pose;
K(0,'neutral',{...ST});K(L4,'worry',{...ST,lh:[-.75,.7,.5],hy:-.35,lean:.1},0);K(L4+.7,'shock',{...ST,lh:[-.9,.8,.5],rh:[.6,.9,.3],hy:-.2},6);K(NO_,'neutral',{...ST},6);
K(L12,'idea',{...ST,lh:[-1.0,.75,.45],hy:-.25},0);K(L12+1.5,'smug',{...ST,lh:[-.9,.5,.45]},8);K(29.3,'beam',{...POSES.proud.pose},10);
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
type Spec={a:number,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number};
const SHOTS:Spec[]=[
 {a:0,   pos:[[.55,3.0,10.4],[.12,2.2,6.2]],look:[[0,2.85,0],[0,2.1,0]],fov:[40,34],e:ease.out},          // hook: plane window, hole, push in
 {a:T(7),pos:[[.35,2.0,4.4],[.1,1.95,3.8]],look:[[0,2.15,0],[0,2.15,0]],fov:[40,36],dof:2.5},             // on purpose
 {a:L2,  pos:[[DX+2.0,4.0,13.5],[DX+7.6,4.8,10.4]],look:[[DX,3.2,0],[DX,3.3,0]],fov:[44,46]},             // not one pane
 {a:T(14),pos:[[DX+8.4,5.0,9.6],[DX+7.2,4.4,9.0]],look:[[DX,3.3,0],[DX,3.2,0]],fov:[47,45]},              // it's three
 {a:L3,  pos:[[DX+5.4,3.2,8.0],[DX+2.6,2.3,5.0]],look:[[DX,2.8,0],[DX,2.0,0]],fov:[42,36]},               // hole in the middle one
 {a:L4,  pos:[[1.1,3.1,11.4],[1.05,2.9,10.4]],look:[[.8,2.7,0],[.8,2.65,0]],fov:[42,40]},               // doubter
 {a:NO_, pos:[[.8,3.2,11.0],[.75,3.2,10.4]],look:[[.6,2.9,0],[.6,2.9,0]],fov:[42,40]},                     // no
 {a:L5,  pos:[[DX+13.5,4.0,4.2],[DX+12.4,3.8,3.4]],look:[[DX,3.1,.5],[DX,3.1,.3]],fov:[60,58]},           // push from inside
 {a:L6,  pos:[[DX+12.6,3.6,-2.4],[DX+12.2,3.6,-1.6]],look:[[DX,3.1,-.4],[DX,3.1,-.4]],fov:[60,58]},       // thin outside
 {a:L7,  pos:[[DX+9.6,3.2,4.6],[DX+8.2,2.6,2.6]],look:[[DX,2.4,0],[DX,2.2,-.4]],fov:[48,44]},             // through the hole
 {a:L8,  pos:[[DX+8.8,3.8,-7.0],[DX+7.4,3.6,-7.6]],look:[[DX,3.1,-.8],[DX,3.1,-.9]],fov:[46,44]},         // outer takes the load
 {a:L9,  pos:[[DX+7.8,4.4,9.6],[DX+6.4,4.0,10.4]],look:[[DX,3.2,0],[DX,3.2,0]],fov:[47,46]},              // farthest from you
 {a:L10, pos:[[.2,2.9,9.4],[.15,2.8,8.2]],look:[[0,2.8,0],[0,2.75,0]],fov:[40,38]},                       // second job
 {a:L11, pos:[[-.5,2.5,7.4],[0,2.2,5.6]],look:[[0,2.55,0],[0,2.3,0]],fov:[38,36]},                        // fog drawn in
 {a:L12, pos:[[1.1,3.1,11.2],[.95,3.0,10.2]],look:[[.8,2.7,0],[.8,2.7,0]],fov:[42,40]},                  // host
 {a:T(108),pos:[[.95,3.0,10.2],[.2,3.9,15.5]],look:[[.8,2.7,0],[0,3.5,0]],fov:[40,44],e:ease.inOut},      // reveal
];
const CUT=SHOTS.map(s=>s.a);
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const k=(s.e||ease.drift)(clamp((f/30-a)/(b-a)));return cam(lerp3(s.pos[0],s.pos[1],k),lerp3(s.look[0],s.look[1],k),s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??1.2);}};});
const cutFrames=CUT.map(F);
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const face=(o:THREE.Object3D)=>o.quaternion.copy(camera.quaternion);
const show=(b:{g:THREE.Group},v:boolean,t:number,t0:number,x:number,y:number,z:number,k=1)=>{b.g.visible=v;if(v){b.g.position.set(x,y,z);b.g.scale.setScalar(k*popS(t,t0));face(b.g);}};
function place(f:number){const t=f/30;
 const inDemo=win(t,L2,L4)||win(t,L5,L10);CABIN.visible=!inDemo;DEMO.visible=inDemo;
 // ---- hole pulse
 const pulse=1+.22*Math.max(0,Math.sin(t*7));HOLE.halo.scale.setScalar(pulse);if(MID.hm)MID.hm.halo.scale.setScalar(pulse);
 // ---- cabin boards
 show(PURPOSE,win(t,T(7)-.05,L2),t,T(7),0,2.75,.5,.4);
 show(LEAK,win(t,L4+.25,NO_),t,L4+.25,-.35,4.6,1.0,.62);show(NOSIGN,win(t,NO_,L5),t,NO_,-.1,4.35,1.1,.6);
 show(NOFOG,win(t,T(95)-.05,L12),t,T(95),0,4.6,.9,.65);
 SIGN0.visible=t>=T(108)+1.0;
 // ---- fog
 const fv=win(t,L10+.25,L12);FOG.forEach(o=>{o.m.visible=fv;if(!fv)return;const inK=smooth((t-L10-.25-rnd(o.i+4)*.5)/.5),outK=smooth((t-T(90)-rnd(o.i+7)*1.0)/.75);
  o.m.position.set(o.x*(1-outK),o.y+(HOLE_Y-o.y)*outK,-.03);o.m.scale.setScalar(Math.max(.001,inK*(1-outK*outK)));});
 // ---- host
 const hv=win(t,L4,L5)||t>=L12;HOST.root.visible=hv;if(hv){HOST.root.position.set(1.8,0,1.15);HOST.root.rotation.set(0,-.38,0);}
 // ---- panes
 const sep=smooth((t-L2-.15)/1.4);const gap=.14+1.55*sep;
 const bow=smooth((t-L8)/.5)*(t<L9?1:.35);const crack=smooth((t-T(73))/.6)*(t<L10?1:0);
 OUT.g.position.set(0,WY,-gap-.22*bow);MID.g.position.set(0,WY,0);INN.g.position.set(0,WY,gap);
 const hot=smooth((t-L8)/.35);(OUT.fill.material as THREE.MeshBasicMaterial).color.set('#4ab4ff').lerp(new THREE.Color('#ff3a1f'),hot);(OUT.fill.material as THREE.MeshBasicMaterial).opacity=.2+.35*hot;
 OUT.g.scale.set(1+.035*bow,1+.025*bow,1);
 CRACK.visible=crack>0;CRACK.scale.setScalar(Math.max(.001,crack));
 // pane names: while introducing the panes and for the fail-safe view
 const names=win(t,T(14)-.05,L3)||win(t,L9,T(79)-.05);
 const ny=[5.75,6.75,5.75],nz=[-gap-.45,.1,gap-.15],nx=[-.2,-.2,.3];
 NM.forEach((n,i)=>show(n,names&&(t>=L9||t>=T(14)+i*.18-.05),t,t>=L9?L9+i*.12:T(14)+i*.18,nx[i],ny[i],nz[i]));
 SIGN1.position.set(0,7.6,0);SIGN1.visible=true;SIGN1.quaternion.copy(camera.quaternion);
 // pressure arrows: many from the cabin (+z), few weak ones from outside (-z)
 IN.forEach((a,i)=>{const col=i%3,row=Math.floor(i/3);const v=win(t,L5+.12+i*.07,L7);a.visible=v;if(!v)return;const bob=.18*Math.sin(t*8+i);a.position.set((col-1)*.8,1.9+row*.85,gap+1.75+bob);a.rotation.set(-Math.PI/2,0,0);a.scale.setScalar(popS(t,L5+.12+i*.07,1.05,.25));});
 OUTA.forEach((a,i)=>{const v=win(t,L6+.15+i*.2,L7);a.visible=v;if(!v)return;a.position.set(0,2.0+i*1.1,-gap-1.35+.05*Math.sin(t*5+i));a.rotation.set(Math.PI/2,0,0);a.scale.setScalar(popS(t,L6+.15+i*.2));});
 show(CABL,win(t,L5+.3,L7),t,L5+.3,0,5.7,gap+.55,.85);show(OUTL,win(t,L6+.2,L7),t,L6+.2,0,5.7,-gap-.7,.85);
 {const v=win(t,L6+.5,L7);GAUGE.g.visible=v;if(v){GAUGE.g.position.set(3.2,-1.0,-.2);face(GAUGE.g);GAUGE.g.scale.setScalar(.62*popS(t,L6+.5));const val=Math.round(smooth((t-L6-.6)/.9)*20)/20;if(val!==gk){gk=val;GAUGE.redraw(drawGauge(val));}}}
 // the push travels through the hole to the outer pane
 const hy=HOLE_Y;FLOW.forEach((a,i)=>{const v=win(t,L7,L9);a.visible=v;if(!v)return;const k=((t-L7)*.85+i/7)%1;const z0=gap+1.2,z1=-gap+.35;const z=z0+(z1-z0)*k;const fan=clamp((-z)/Math.max(.1,gap-.35));a.position.set(0,hy+fan*Math.sin(i*2.2)*1.1,z);a.rotation.set(-Math.PI/2,0,0);a.scale.setScalar(.9);});
 show(TAKES,win(t,T(65)-.05,L9),t,T(65),.4,6.25,-gap+.3,.92);
 show(FAR,win(t,T(79)-.05,L10),t,T(79),-.3,6.3,-gap*.4,.95);
}
function probe(){const res:any[]=[];const cp=camera.position;
 const test=(id:string,o:THREE.Object3D)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const box=new THREE.Box3().setFromObject(o);const c=box.getCenter(V());const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(cp).toFixed(1)});};
 test('sign-cabin',SIGN0);test('sign-demo',SIGN1);if(HOST.root.visible)test('shirt',HOST.torso);
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;
 const demo=win(t,L2,L4)||win(t,L5,L10);look(demo?L_DEMO:L_CABIN);
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);
 place(f);scene.updateMatrixWorld(true);
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==16){Object.assign(shc,{left:-16,right:16,top:16,bottom:-16,far:80});shc.updateProjectionMatrix();}
 if(HOST.root.visible)HOST.setFrame(f);scene.updateMatrixWorld(true);
 Ty.heads[f]=headBoxes(HOST.root.visible?[HOST]:[],camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
