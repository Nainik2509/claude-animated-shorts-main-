import * as THREE from 'three';
import {cel,ball,outlined,tube} from '../../engine/character';
import {hot} from '../../engine/fx';
// Procedural props for "The Emu War": the cartoon emu, a Lewis-style gun on a tripod, brass bullets, boards, windmill, shed.
// Everything is built once; per-frame state is set by film.ts (pure functions of the frame number).
const NOINK=3;
export const std=(c:string,r=.55,m=0,e=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,emissive:new THREE.Color(c),emissiveIntensity:e});
export const lathe=(pts:number[][],m:THREE.Material,seg=40)=>{const me=new THREE.Mesh(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(p[0],p[1])),seg),m);me.castShadow=me.receiveShadow=true;return me;};
export const bx=(w:number,h:number,d:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const sph=(r:number,m:THREE.Material,x=0,y=0,z=0,s:[number,number,number]=[1,1,1],p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.SphereGeometry(r,28,18),m);b.position.set(x,y,z);b.scale.set(...s);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const cyl=(r0:number,r1:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=24)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r1,r0,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const cv=(w:number,h:number,fn:(c:CanvasRenderingContext2D,w:number,h:number)=>void)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d')!,w,h);return c;};
export const tex=(c:HTMLCanvasElement,rep:[number,number]=[1,1])=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep[0],rep[1]);return t;};
export const rr=(c:CanvasRenderingContext2D,x:number,y:number,w:number,h:number,r:number)=>{c.beginPath();(c as any).roundRect(x,y,w,h,r);};
const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=(x:number)=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10);};
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
// strut between two points
export function strut(a:THREE.Vector3,b:THREE.Vector3,r:number,m:THREE.Material,p?:THREE.Object3D){const d=b.clone().sub(a),L=d.length();const me=new THREE.Mesh(new THREE.CylinderGeometry(r,r,L,8),m);me.position.copy(a).addScaledVector(d,.5);me.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());me.castShadow=true;p?.add(me);return me;}

// ---------------- boards: a real standing sign with thickness, posts, rim light and a redrawable face ----------------
export function board(w:number,h:number,draw:(c:CanvasRenderingContext2D,W:number,H:number)=>void,o:{frame?:string,legs?:number,legH?:number,glow?:number}={}){
 const g=new THREE.Group();const fr=std(o.frame||'#5a3418',.6,0,.05),hi=std('#ffffff',.5,0,.0);
 bx(w+.5,h+.5,.34,fr,0,0,-.02,g);                                   // thick frame slab
 bx(w+.55,.09,.38,std('#ffe9b0',.4,0,.25),0,h/2+.27,-.02,g);          // lit top edge
 const c=document.createElement('canvas');c.width=1024;c.height=Math.round(1024*h/w);const x=c.getContext('2d')!;
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
 const m=new THREE.MeshBasicMaterial({map:t,toneMapped:false});m.color.setScalar(o.glow??1.12);
 const face=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);face.position.z=.16;face.userData.noInk=true;g.add(face);
 const back=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);back.position.z=-.2;back.rotation.y=Math.PI;back.userData.noInk=true;g.add(back);
 const legH=o.legH??0;if(legH>0){for(const s of[-1,1])bx(.36,legH+h,.36,fr,s*(w/2-.4),-legH/2,-.3,g);}
 const redraw=(fn:(c:CanvasRenderingContext2D,W:number,H:number)=>void)=>{x.clearRect(0,0,c.width,c.height);fn(x,c.width,c.height);t.needsUpdate=true;};
 redraw(draw);void hi;
 return {g,face,redraw,w,h};
}
// stencil text that fits
export function fitText(c:CanvasRenderingContext2D,txt:string,cx:number,cy:number,maxW:number,size:number,fill:string,ink:string,weight=900,lw=.14){
 let fs=size;c.font=`${weight} ${fs}px Montserrat`;while(c.measureText(txt).width>maxW&&fs>10){fs-=3;c.font=`${weight} ${fs}px Montserrat`;}
 c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=fs*lw;c.strokeStyle=ink;c.strokeText(txt,cx,cy);c.fillStyle=fill;c.fillText(txt,cx,cy);return fs;}

// ---------------- emu ----------------
const A1=1.3,A2=1.35;
function solve2(a:THREE.Vector3,t:THREE.Vector3,u:number,l:number,pole:THREE.Vector3){
 const d0=t.clone().sub(a),dist=d0.length(),d=clamp(dist,Math.abs(u-l)+.001,u+l-.002),dir=d0.divideScalar(Math.max(dist,1e-4));
 const p=pole.clone().addScaledVector(dir,-pole.dot(dir)).normalize(),along=(u*u-l*l+d*d)/(2*d),h=Math.sqrt(Math.max(0,u*u-along*along));
 return {joint:a.clone().addScaledVector(dir,along).addScaledVector(p,h),end:a.clone().addScaledVector(dir,d)};
}
export type EmuSet={x:number,z:number,yaw:number,dist:number,speed:number,neck:number,peck:number,headYaw:number,headPitch:number,t:number,scale?:number,alert?:number,y?:number};
export const EMU_PALETTE=[['#8a6a4e','#6d5039','#a58463'],['#7d6048','#5e4533','#9a7a5c'],['#92715a','#74553f','#ad8d6e'],['#6f5a4a','#54402f','#8e7458']];
export class Emu{
 root=new THREE.Group();bodyG=new THREE.Group();head=new THREE.Group();neckM:THREE.Mesh;legM:THREE.Mesh[]=[];feet:THREE.Group[]=[];seed:number;
 hipY=2.3;
 constructor(seed:number){
  this.seed=seed;const pal=EMU_PALETTE[seed%EMU_PALETTE.length];
  const fur=cel({color:pal[0],soft:.08}),dark=cel({color:pal[1],soft:.08}),light=cel({color:pal[2],soft:.08});
  const skin=cel({color:'#9db4c8',soft:.08}),leg=cel({color:'#b3a08a',soft:.08}),beak=cel({color:'#e2c08e',soft:.06}),eyeW=cel({color:'#fffdf4',soft:.05}),pup=cel({color:'#150d12',soft:.04}),iris=cel({color:'#e08a1e',soft:.05});
  this.root.add(this.bodyG);this.bodyG.position.y=this.hipY;
  const B=this.bodyG;
  const hash=(n:number)=>{const x=Math.sin((n+seed*7.7)*127.1+311.7)*43758.5453;return x-Math.floor(x);};
  // body painted with shaggy feather strokes (flow: down and back)
  const ft=document.createElement('canvas');ft.width=512;ft.height=256;{const c=ft.getContext('2d')!;c.fillStyle=pal[0];c.fillRect(0,0,512,256);c.lineCap='round';
   for(let i=0;i<1100;i++){const x=hash(i)*512,y=hash(i+400)*256,L=18+hash(i+800)*34;c.strokeStyle=i%3===0?pal[2]:pal[1];c.globalAlpha=.5+.3*hash(i+1200);c.lineWidth=2.5+hash(i+1600)*4.5;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+7,y+L*.5,x+(hash(i+2000)-.5)*16,y+L);c.stroke();}c.globalAlpha=1;}
  const ftx=new THREE.CanvasTexture(ft);ftx.colorSpace=THREE.SRGBColorSpace;ftx.wrapS=THREE.RepeatWrapping;
  const furT=cel({map:ftx,soft:.08});
  ball(B,1,furT,[.54,.58,1.0],[0,.3,-.05],.028);
  // hanging shaggy tufts that break the silhouette (back ridge, belly, rump)
  for(let i=0;i<14;i++){const top=i%2===0,zz=-.75+hash(i+20)*1.5,ry=Math.sqrt(Math.max(.05,1-(zz/1.0)*(zz/1.0)));
   const x=(hash(i)-.5)*.4,y=.3+(top?1:-1)*.58*ry*.97;
   const m=ball(B,.1+.045*hash(i+3),i%3===0?light:i%3===1?dark:fur,[.7,1.9,.8],[x,y+(top?-.05:-.12),zz],0);m.rotation.set(top?.5:-.2,0,-x*.6);}
  const plumeM=cel({map:ftx,color:'#cfc0b0',soft:.08});
  ball(B,.4,plumeM,[.85,.95,1.0],[0,.22,-.92],.022);                     // rear plume
  for(let i=0;i<7;i++){const ang=(i/7-.5)*2.4;ball(B,.12,i%2?dark:fur,[.7,1.8,.8],[Math.sin(ang)*.34,.0+.12*Math.cos(i),-1.15],.008).rotation.set(.45,0,-Math.sin(ang)*.4);}
  // neck + head
  this.neckM=new THREE.Mesh(new THREE.BufferGeometry(),skin);this.neckM.castShadow=true;this.neckM.frustumCulled=false;B.add(this.neckM);outlined(this.neckM,.018);
  B.add(this.head);
  ball(this.head,.2,skin,[.82,.9,1.25],[0,0,0],.016);
  ball(this.head,.085,beak,[.62,.5,1.8],[0,-.05,.28],.012);
  for(const s of[-1,1]){ball(this.head,.085,eyeW,[1,1.05,.7],[s*.12,.07,.12],.01);ball(this.head,.046,iris,[1,1,.6],[s*.136,.07,.168],0);ball(this.head,.03,pup,[1,1,.6],[s*.15,.07,.19],0);
   ball(this.head,.03,dark,[.5,1.6,.5],[s*.05,.24,-.02],.0).rotation.z=s*.4;}
  ball(this.head,.05,dark,[.5,1.8,.5],[0,.23,-.04],0);
  // legs: noodle tubes + 3-toe feet
  for(let k=0;k<2;k++){const m=new THREE.Mesh(new THREE.BufferGeometry(),leg);m.castShadow=true;m.frustumCulled=false;this.root.add(m);outlined(m,.02);this.legM.push(m);
   const f=new THREE.Group();this.root.add(f);this.feet.push(f);
   for(const [tx,ry,L] of [[0,0,1],[-.15,.5,.82],[.15,-.5,.82]] as number[][]){const t=ball(f,.07,leg,[.75,.55,2.7*L],[tx*.9,.04,.2*L],.012);t.rotation.y=ry;ball(f,.035,dark,[.8,.7,1.2],[tx*1.6+Math.sin(ry)*.35,.04,.5*L],0);}
  }
  this.set({x:0,z:0,yaw:0,dist:0,speed:0,neck:1,peck:0,headYaw:0,headPitch:0,t:0});
 }
 set(s:EmuSet){
  const sc=s.scale??1;this.root.scale.setScalar(sc);this.root.position.set(s.x,s.y??0,s.z);this.root.rotation.y=s.yaw;
  const run=clamp((s.speed-3)/5),mov=clamp(s.speed/1.2);
  // gait
  const A=(.12+.34*clamp(s.speed/3.2)+.55*run)*(mov>.02?1:0),st=.64-.2*run,lift=.12+.5*clamp(s.speed/3)+.3*run,D=Math.max(.3,2*A/st);
  const cyc=s.dist/D;const hipY=this.hipY-.18*run;
  const bob=mov*(.05+.16*run)*Math.abs(Math.sin(cyc*Math.PI*2));
  this.bodyG.position.y=hipY+bob+.0;this.bodyG.rotation.x=.04+.16*run+(s.alert?-.05:0);this.bodyG.rotation.z=Math.sin(cyc*Math.PI*2)*.04*mov;
  const hips:THREE.Vector3[]=[],ft:THREE.Vector3[]=[];
  for(let k=0;k<2;k++){const side=k?1:-1;let u=((cyc+(k?.5:0))%1+1)%1;let z=0,y=0;
   if(A>0){if(u<st){z=A-2*A*(u/st);y=0;}else{const w=(u-st)/(1-st);z=-A+2*A*smooth(w);y=Math.sin(Math.PI*w)*lift;}}
   const foot=V(side*.3,.07+y,z+.12);const hip=V(side*.34,hipY+bob-.35,-.05+.0);hips.push(hip);ft.push(foot);
   const hp=V(side*.3,hipY+bob+.15,-.05);
   const sol=solve2(hp,foot,A1,A2,V(0,0,-1));
   tube(this.legM[k],hp,sol.joint,sol.end,.062);
   this.feet[k].position.copy(sol.end).setY(Math.max(.0,sol.end.y-.06));this.feet[k].rotation.set(-.25*Math.max(0,y)/Math.max(.1,lift)*1.0,0,0);
  }
  // neck
  const up=clamp(s.neck),pk=clamp(s.peck);
  const bobN=Math.sin(cyc*Math.PI*4)*.07*run;
  const yawL=clamp(s.headYaw,-1.3,1.3);
  const Bp=V(0,.5,.7);
  const Hup=V(Math.sin(yawL)*.22,2.5+(s.alert||0)*.25+bobN,1.0+.3*run+Math.cos(yawL)*.1);
  const Hdn=V(0,-this.hipY-bob+.5,1.62);
  const Hk=Hup.clone().lerp(Hdn,1-up*(1-pk*.0));
  // peck dips toward the ground
  const Hf=Hk.clone().lerp(V(Hdn.x,Hdn.y+.05,Hdn.z+.05),pk);
  const mid=Bp.clone().lerp(Hf,.5);mid.z-=.2*up*(1-pk)-.1*pk;mid.y+=.1*up;mid.x+=Math.sin(yawL)*.1;
  tube(this.neckM,Bp,mid,Hf,.105);
  this.head.position.copy(Hf);
  const dir=Hf.clone().sub(mid).normalize();dir.y=clamp(dir.y,-.9,.35);dir.normalize();
  this.head.quaternion.setFromUnitVectors(V(0,0,1),dir);this.head.rotateY(yawL*.7);this.head.rotateX(s.headPitch+(1-up)*.2+pk*.55);
 }
 // is it inside the camera frustum? (cull per frame)
 cull(frustum:THREE.Frustum,pad=3){const p=this.root.position;const s=new THREE.Sphere(V(p.x,2.5,p.z),pad+3*(this.root.scale.x));this.root.visible=frustum.intersectsSphere(s);return this.root.visible;}
}

// ---------------- Lewis-style gun on a tripod. Local: barrel along +z, tripod stands on y=0 ----------------
export function lewisGun(){
 const g=new THREE.Group();const steel=std('#5a5e62',.5,.22),dk=std('#34373a',.55,.2),brass=std('#d9a43a',.35,.6,.1),wood=std('#8a5630',.65),olive=std('#5d6b36',.7);
 const pivot=new THREE.Group();pivot.position.y=1.55;g.add(pivot);
 // tripod (folded away while the gun is carried)
 const tripod=new THREE.Group();g.add(tripod);
 const top=V(0,1.5,0);for(const [x,z] of [[0,1.15],[.95,-.6],[-.95,-.6]])strut(top,V(x,0,z),.07,dk,tripod);
 cyl(.18,.18,.24,dk,0,1.42,0,tripod);
 // receiver + cooling jacket (fat) + muzzle + pan magazine + stock
 bx(.3,.34,1.15,steel,0,0,-.05,pivot);
 const jk=cyl(.2,.2,1.55,steel,0,.0,.95,pivot,20);jk.rotation.x=Math.PI/2;
 for(let i=0;i<5;i++){const r=new THREE.Mesh(new THREE.TorusGeometry(.215,.03,8,20),dk);r.position.set(0,0,.5+i*.28);r.castShadow=true;pivot.add(r);}
 const mz=cyl(.08,.08,.5,dk,0,0,1.95,pivot,12);mz.rotation.x=Math.PI/2;
 const mzf=cyl(.14,.14,.12,dk,0,0,2.14,pivot,12);mzf.rotation.x=Math.PI/2;
 const pan=cyl(.62,.62,.2,olive,0,.4,-.02,pivot,28);cyl(.2,.2,.26,brass,0,.4,-.02,pivot,16);
 for(let i=0;i<10;i++){const a=i/10*Math.PI*2;bx(.06,.22,.12,dk,Math.sin(a)*.5,.4,Math.cos(a)*.5-.02,pivot).rotation.y=a;}
 bx(.2,.28,.9,wood,0,-.1,-.95,pivot);
 for(const s of[-1,1])bx(.06,.34,.06,dk,s*.16,-.28,-.62,pivot);
 const handle=bx(.5,.07,.07,dk,0,-.26,-.62,pivot);void handle;
 const muz=new THREE.Object3D();muz.position.set(0,0,2.25);pivot.add(muz);
 return {g,pivot,tripod,muz,gripFront:V(0,0,.95),gripBack:V(0,-.26,-.62)};
}
// brass bullet (icon-size): casing + copper tip, standing along +y
export function bullet(len=1.2){
 const g=new THREE.Group();const brass=std('#e8b13c',.28,.65,.25),cop=std('#c8651f',.3,.6,.2);const r=len*.19;
 g.add(lathe([[0,0],[r*1.06,0],[r,len*.06],[r,len*.62],[0,len*.62]],brass));
 g.add(lathe([[r*.99,len*.62],[r*.98,len*.7],[r*.6,len*.9],[r*.2,len*.99],[0,len],[0,len*.62]],cop));
 const rim=new THREE.Mesh(new THREE.TorusGeometry(r*1.02,r*.1,8,20),brass);rim.rotation.x=Math.PI/2;rim.position.y=len*.03;g.add(rim);
 return g;
}
// ---------------- windmill: lattice tower, multi-blade wheel, tail vane ----------------
export function windmill(H=13){
 const g=new THREE.Group();const m=std('#cfd6dc',.5,.5),dk=std('#59626b',.5,.4),red=std('#c8382e',.55);
 const b=3.0,t=.9;const legs=[[1,1],[-1,1],[-1,-1],[1,-1]];
 for(const [sx,sz] of legs)strut(V(sx*b,0,sz*b),V(sx*t,H,sz*t),.14,m,g);
 for(let k=1;k<=6;k++){const y0=H*(k-1)/6,y1=H*k/6,w0=b+(t-b)*(k-1)/6,w1=b+(t-b)*k/6;
  for(let i=0;i<4;i++){const [ax,az]=legs[i],[cx,cz]=legs[(i+1)%4];strut(V(ax*w0,y0,az*w0),V(cx*w1,y1,cz*w1),.06,dk,g);strut(V(cx*w0,y0,cz*w0),V(ax*w1,y1,az*w1),.06,dk,g);strut(V(ax*w1,y1,az*w1),V(cx*w1,y1,cz*w1),.08,dk,g);}}
 const head=new THREE.Group();head.position.set(0,H+.5,0);g.add(head);
 bx(.9,.9,1.5,dk,0,0,0,head);
 const wheel=new THREE.Group();wheel.position.set(0,0,1.0);head.add(wheel);
 const hub=cyl(.4,.4,.5,red,0,0,0,wheel);hub.rotation.x=Math.PI/2;
 for(let i=0;i<18;i++){const a=i/18*Math.PI*2;const blade=bx(.55,2.5,.08,i%2?red:std('#e9e6dc',.5),Math.cos(a)*2.3,Math.sin(a)*2.3,0,wheel);blade.rotation.z=a-Math.PI/2+.45;}
 const ring=new THREE.Mesh(new THREE.TorusGeometry(3.4,.1,8,40),dk);wheel.add(ring);
 const tail=new THREE.Group();head.add(tail);bx(.12,.12,4.2,dk,0,0,-2.6,tail);const vane=bx(.12,1.8,1.6,red,0,.2,-4.6,tail);void vane;
 return {g,head,wheel};
}
// corrugated shed + water tank
export function shed(w=9,d=6,h=4.4){
 const g=new THREE.Group();
 const wall=tex(cv(256,256,(x,W,H)=>{x.fillStyle='#b9bfc2';x.fillRect(0,0,W,H);for(let i=0;i<32;i++){x.fillStyle=i%2?'#a6adb1':'#cbd1d4';x.fillRect(i*8,0,8,H);}x.fillStyle='rgba(150,70,30,.25)';for(let i=0;i<30;i++){x.fillRect((i*53)%W,(i*91)%H,10,26);}}),[w/3,h/3]);
 const wm=new THREE.MeshStandardMaterial({map:wall,roughness:.6,metalness:.2});
 const body=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),wm);body.position.y=h/2;body.castShadow=body.receiveShadow=true;g.add(body);
 const roofM=new THREE.MeshStandardMaterial({map:tex(cv(256,256,(x,W,H)=>{x.fillStyle='#b8382c';x.fillRect(0,0,W,H);for(let i=0;i<32;i++){x.fillStyle=i%2?'#a02e24':'#cf4a3a';x.fillRect(i*8,0,8,H);}}),[w/3,d/3]),roughness:.55,metalness:.2});
 const roof=new THREE.Mesh(new THREE.BoxGeometry(w+.8,.28,d/2+.9),roofM);for(const s of[-1,1]){const r=roof.clone();r.position.set(0,h+.9,s*d*.23);r.rotation.x=s*.42;r.castShadow=true;g.add(r);}
 bx(w*.34,h*.72,.12,std('#3a2a20',.8),-w*.18,h*.36,d/2+.04,g);
 const win=bx(1.6,1.3,.1,std('#243a52',.3,.1,.1),w*.26,h*.55,d/2+.05,g);void win;
 bx(1.9,.16,.2,std('#fff',.6),w*.26,h*.55-.8,d/2+.1,g);
 return g;
}
export function waterTank(r=1.6,h=3.2){
 const g=new THREE.Group();const m=new THREE.MeshStandardMaterial({map:tex(cv(256,64,(x,W,H)=>{x.fillStyle='#9bb0bd';x.fillRect(0,0,W,H);for(let i=0;i<24;i++){x.fillStyle=i%2?'#8aa0ae':'#b0c3ce';x.fillRect(i*11,0,11,H);}}),[4,1]),roughness:.45,metalness:.35});
 const t=cyl(r,r,h,m,0,h/2+1.2,0,g,36);void t;const cap=new THREE.Mesh(new THREE.ConeGeometry(r*1.04,.8,36),std('#b8382c',.55));cap.position.y=h+1.6;cap.castShadow=true;g.add(cap);
 for(const [x,z] of [[1,1],[-1,1],[-1,-1],[1,-1]])strut(V(x*r*.8,0,z*r*.8),V(x*r*.7,1.3,z*r*.7),.1,std('#59626b',.5,.4),g);
 return g;
}
// hat prop (straw)
export function strawHat(r=.42){
 const g=new THREE.Group();const m=cel({color:'#e6c56c',soft:.05}),band=cel({color:'#b0462c',soft:.05});
 const brim=ball(g,r,m,[1,.14,1],[0,0,0],.02);void brim;ball(g,r*.5,m,[1,.9,1],[0,.14,0],.02);const bd=new THREE.Mesh(new THREE.CylinderGeometry(r*.52,r*.52,.07,24),band);bd.position.y=.06;g.add(bd);
 return g;
}
export function clipper(){return V();}
export {hot,NOINK};
