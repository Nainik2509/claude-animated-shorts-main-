import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {box,cyl,lathe,col,std,add} from './world';
import {NOINK,cel,outlined} from './character';
// Procedural hero props for "Sun Cooks Food". Every update takes the frame number f (pure functions).
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
const sm=(x:number)=>{x=clamp(x);return x*x*(3-2*x);};
export const setNoInk=(o:THREE.Object3D)=>{o.traverse(x=>x.layers.set(NOINK));return o;};
export const hdr=(c:string,k=3)=>new THREE.Color(c).multiplyScalar(k);
const tex=(cv:HTMLCanvasElement)=>{const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;};
const glowTex=(()=>{let t:THREE.CanvasTexture|null=null;return ()=>{if(t)return t;const cv=document.createElement('canvas');cv.width=cv.height=256;const c=cv.getContext('2d')!;const g=c.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,250,220,.85)');g.addColorStop(.5,'rgba(255,214,120,.25)');g.addColorStop(1,'rgba(255,200,100,0)');c.fillStyle=g;c.fillRect(0,0,256,256);t=tex(cv);return t;};})();
export function flare(color='#fff2c0',size=4,k=3){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(),color:hdr(color,k),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,toneMapped:false}));s.scale.setScalar(size);setNoInk(s);return s;}

// ---------------- generic canvas signboard ----------------
export function board(w:number,h:number,o:{frame?:string,posts?:number,px?:number}={}){
 const px=o.px??1024,cv=document.createElement('canvas');cv.width=px;cv.height=Math.round(px*h/w);const cx=cv.getContext('2d')!;const t=tex(cv);
 const g=new THREE.Group();
 const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:t,toneMapped:false,fog:false}));m.position.z=.14;setNoInk(m);g.add(m);
 box(g,0,0,0,w+.34,h+.34,.2,col(o.frame??'#3a2a1c',.6));
 if(o.posts!==undefined){const gy=o.posts;for(const s of[-1,1])box(g,s*(w/2-.55),-(h/2+gy/2),-.05,.3,gy+h/2,.3,col(o.frame??'#3a2a1c',.6));}
 return {g,cx,cv,tex:t,w,h,draw(fn:(c:CanvasRenderingContext2D,W:number,H:number)=>void){fn(cx,cv.width,cv.height);t.needsUpdate=true;}};
}
export const bigText=(c:CanvasRenderingContext2D,s:string,x:number,y:number,size:number,fill='#fff',ink='#20142a',align:CanvasTextAlign='center',wt=900)=>{c.save();c.font=`${wt} ${size}px Montserrat`;c.textAlign=align;c.textBaseline='middle';c.lineJoin='round';c.lineWidth=size*.16;c.strokeStyle=ink;c.strokeText(s,x,y);c.fillStyle=fill;c.fillText(s,x,y);c.restore();};

// ---------------- cooking pot ----------------
export function cookPot(r=.6,color='#d94a3a',o:{lid?:boolean,metal?:boolean}={}){
 const g=new THREE.Group(),h=r*1.0;
 const body=std({color,roughness:o.metal?.3:.45,metalness:o.metal?.7:.2,envMapIntensity:.9,side:THREE.DoubleSide,emissive:new THREE.Color('#ff5a1a'),emissiveIntensity:0});
 lathe(g,0,0,0,[[.001,0],[r*.8,0],[r*.95,r*.09],[r*1.0,h*.35],[r*1.03,h*.8],[r*1.0,h]],body,36);
 lathe(g,0,0,0,[[.001,r*.1],[r*.8,r*.1],[r*.93,h*.4],[r*.96,h*.92]],col('#2a1b1b',.8),36);
 const rim=new THREE.Mesh(new THREE.TorusGeometry(r*1.0,r*.065,10,40),body);rim.rotation.x=Math.PI/2;rim.position.y=h;rim.castShadow=true;g.add(rim);
 for(const s of[-1,1]){const hd=new THREE.Mesh(new THREE.TorusGeometry(r*.2,r*.055,8,18),std({color:'#2a2230',roughness:.5}));hd.position.set(s*r*1.1,h*.72,0);hd.castShadow=true;g.add(hd);}
 const soupM=std({color:'#d9c58a',roughness:.35,emissive:new THREE.Color('#7a3d08'),emissiveIntensity:.0});
 const soup=new THREE.Mesh(new THREE.CircleGeometry(r*.93,32),soupM);soup.rotation.x=-Math.PI/2;soup.position.y=h*.8;g.add(soup);
 const bub:THREE.Mesh[]=[];for(let i=0;i<9;i++){const b=new THREE.Mesh(new THREE.SphereGeometry(r*.1,10,8),std({color:'#ffe3a6',roughness:.3,emissive:new THREE.Color('#b25a10'),emissiveIntensity:.4}));const a=i*2.4,rr=r*(.25+.5*((i*37%10)/10));b.position.set(Math.cos(a)*rr,h*.8,Math.sin(a)*rr);g.add(b);bub.push(b);}
 const lid=new THREE.Group();lid.position.y=h;g.add(lid);
 if(o.lid){const l=new THREE.Mesh(new THREE.SphereGeometry(r*1.04,28,10,0,Math.PI*2,0,Math.PI*.22),body);l.position.y=-r*.8;l.scale.set(1.5,1,1.5);l.castShadow=true;lid.add(l);const kn=new THREE.Mesh(new THREE.SphereGeometry(r*.12,10,8),std({color:'#2a2230'}));kn.position.y=r*.28;lid.add(kn);}
 const cooked=new THREE.Color('#d9822b'),raw=new THREE.Color('#d8cf9e');
 return {g,lid,soup,r,h,body,
  handle:(side:number)=>g.localToWorld(V(side*r*1.1,h*.72,0)),
  setCooked(k:number){soupM.color.copy(raw).lerp(cooked,clamp(k));soupM.emissiveIntensity=.6*clamp(k);},
  heat(k:number){body.emissiveIntensity=clamp(k)*.9;},
  bubbles(f:number,on:number){for(let i=0;i<bub.length;i++){const p=Math.sin(f*.22+i*1.7)*.5+.5,s=on*(.4+.9*p);bub[i].scale.setScalar(Math.max(.001,s));bub[i].position.y=h*.8+r*.06*p*on;}soup.visible=true;}};
}

// ---------------- ladle / mallet / plate ----------------
export function ladle(len=1.5){const g=new THREE.Group();const m=std({color:'#c8ccd4',metalness:.7,roughness:.3,envMapIntensity:.9});
 const sh=new THREE.Mesh(new THREE.CylinderGeometry(.045,.045,len,8),m);sh.rotation.x=Math.PI/2;sh.position.z=len/2;sh.castShadow=true;g.add(sh);
 const bw=new THREE.Mesh(new THREE.SphereGeometry(.2,14,10,0,Math.PI*2,Math.PI/2,Math.PI/2),m);bw.material=m.clone();(bw.material as any).side=THREE.DoubleSide;bw.position.z=len;bw.castShadow=true;g.add(bw);return g;}
export function plate(food='#d9822b'){const g=new THREE.Group();cyl(g,0,.03,0,.34,.06,col('#fff5e0',.5));const f=new THREE.Mesh(new THREE.SphereGeometry(.2,12,8,0,Math.PI*2,0,Math.PI/2),col(food,.7));f.position.y=.05;f.scale.y=.6;g.add(f);return g;}

// ---------------- thermometer ----------------
export const T_LO=20,T_HI=100,TUBE_H=5.0;
export function thermometer(){
 const g=new THREE.Group();const bw=1.7,bh=7.2;
 const cv=document.createElement('canvas');cv.width=340;cv.height=1440;const c=cv.getContext('2d')!;
 c.fillStyle='#fff6df';c.fillRect(0,0,340,1440);c.strokeStyle='#20142a';c.lineWidth=10;c.strokeRect(5,5,330,1430);
 const y0=1440-(1440-bh*0+0)*0;// tube bottom at y=1.4 above board bottom
 const yOf=(T:number)=>1440*(1-(1.2+TUBE_H*(T-T_LO)/(T_HI-T_LO))/bh);
 for(let T=T_LO;T<=T_HI;T+=10){const y=yOf(T),big=T%20===0;c.fillStyle='#20142a';c.fillRect(big?160:180,y-4,big?100:70,8);if(big){c.font='900 64px Montserrat';c.textAlign='left';c.textBaseline='middle';c.fillStyle='#20142a';c.fillText(String(T),30,y);}}
 void y0;
 const t=tex(cv);const bm=new THREE.Mesh(new THREE.PlaneGeometry(bw,bh),new THREE.MeshBasicMaterial({map:t,toneMapped:false,fog:false}));bm.position.set(0,bh/2,.14);setNoInk(bm);g.add(bm);
 box(g,0,bh/2,0,bw+.3,bh+.3,.2,col('#e07a2a',.6));
 const tube=new THREE.Mesh(new THREE.CylinderGeometry(.17,.17,TUBE_H+.2,16),std({color:'#e8f6ff',transparent:true,opacity:.55,roughness:.1}));tube.position.set(.15,1.2+TUBE_H/2,.3);g.add(tube);
 const colGeo=new THREE.CylinderGeometry(.1,.1,1,12);colGeo.translate(0,.5,0);
 const red=new THREE.Mesh(colGeo,new THREE.MeshBasicMaterial({color:hdr('#ff2418',1.6),toneMapped:false,fog:false}));red.position.set(.15,1.2,.3);setNoInk(red);g.add(red);
 const bulb=new THREE.Mesh(new THREE.SphereGeometry(.38,20,14),new THREE.MeshBasicMaterial({color:hdr('#ff2418',1.6),toneMapped:false,fog:false}));bulb.position.set(.15,1.0,.3);setNoInk(bulb);g.add(bulb);
 const ring=new THREE.Mesh(new THREE.TorusGeometry(.4,.05,8,20),col('#e8f6ff',.3));ring.position.copy(bulb.position);g.add(ring);
 const ro=board(2.9,1.3,{frame:'#20142a'});ro.g.position.set(0,bh+1.35,0);g.add(ro.g);
 return {g,set(Tc:number,showTxt=true){const k=clamp((Tc-T_LO)/(T_HI-T_LO));red.scale.y=Math.max(.01,TUBE_H*k);
   ro.draw((c,W,H)=>{c.fillStyle='#10141f';c.fillRect(0,0,W,H);c.fillStyle='#ff4a2a';if(showTxt)bigText(c,Math.round(Tc)+' °C',W/2,H/2,H*.62,'#ff5a30','#10141f');});},tubeTop:(Tc:number)=>g.localToWorld(V(.15,1.2+TUBE_H*clamp((Tc-T_LO)/(T_HI-T_LO)),.3))};
}

// ---------------- glass-top solar box (Saussure) ----------------
export function glassBox(woodMat:THREE.Material){
 const g=new THREE.Group();const W=3.4,D=2.6,H=1.7,t=.28;
 box(g,0,H/2,D/2-t/2,W,H,t,woodMat);box(g,0,H/2,-D/2+t/2,W,H,t,woodMat);box(g,-W/2+t/2,H/2,0,t,H,D,woodMat);box(g,W/2-t/2,H/2,0,t,H,D,woodMat);
 box(g,0,.14,0,W,.28,D,woodMat);
 const ins=col('#f2d58a',.9);box(g,0,H/2-.1,D/2-t-.08,W-t*2,H-.3,.12,ins);box(g,0,H/2-.1,-D/2+t+.08,W-t*2,H-.3,.12,ins);box(g,-W/2+t+.08,H/2-.1,0,.12,H-.3,D-t*2,ins);box(g,W/2-t-.08,H/2-.1,0,.12,H-.3,D-t*2,ins);
 box(g,0,.34,0,W-t*2-.1,.1,D-t*2-.1,col('#14121a',.5));
 const pane=new THREE.Group();pane.position.y=H;g.add(pane);
 const glassM=std({color:'#bfe8ff',transparent:true,opacity:.34,roughness:.05,metalness:0,envMapIntensity:2,depthWrite:false});
 const gl=new THREE.Mesh(new THREE.BoxGeometry(W-.05,.06,D-.05),glassM);gl.castShadow=false;pane.add(gl);
 const fr=col('#eaf6ff',.35);box(pane,0,.04,D/2-.07,W,.14,.14,fr);box(pane,0,.04,-D/2+.07,W,.14,.14,fr);box(pane,-W/2+.07,.04,0,.14,.14,D,fr);box(pane,W/2-.07,.04,0,.14,.14,D,fr);
 for(const [x,w] of [[-.7,.28],[.1,.14]]){const sh=new THREE.Mesh(new THREE.PlaneGeometry(w,D*.8),new THREE.MeshBasicMaterial({color:hdr('#ffffff',1.2),transparent:true,opacity:.55,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false,fog:false}));sh.rotation.x=-Math.PI/2;sh.rotation.z=.5;sh.position.set(x,.05,0);setNoInk(sh);pane.add(sh);}
 const pot=cookPot(.62,'#d94a3a');pot.g.position.set(0,.4,0);g.add(pot.g);pot.setCooked(0);
 return {g,pane,pot,W,D,H};
}

// ---------------- reflector dish ----------------
export function dish(r=2.5){
 const g=new THREE.Group();
 const prof:number[][]=[];for(let i=0;i<=12;i++){const x=r*i/12;prof.push([Math.max(.001,x),.42*x*x/r]);}
 const mir=std({color:'#f8efd6',roughness:.1,metalness:1,envMapIntensity:1.5,side:THREE.DoubleSide,emissive:new THREE.Color('#ffcf70'),emissiveIntensity:.3});
 const cup=new THREE.Group();g.add(cup);
 lathe(cup,0,0,0,prof,mir,40);
 const ring=new THREE.Mesh(new THREE.TorusGeometry(r,.1,8,40),col('#2a3a52',.5));ring.rotation.x=Math.PI/2;ring.position.y=.42*r;ring.castShadow=true;cup.add(ring);
 const stand=new THREE.Group();g.add(stand);cyl(stand,0,r*.55,0,.14,r*1.1,col('#394b66',.5));cyl(stand,0,.06,0,r*.5,.12,col('#394b66',.5));
 cup.position.y=r*1.05;
 return {g,cup,mir,aim(n:THREE.Vector3){cup.quaternion.setFromUnitVectors(V(0,1,0),n.clone().normalize());},center:()=>cup.localToWorld(V(0,.2*r,0))};
}
export function beam(a:THREE.Vector3,b:THREE.Vector3,r=.07,color='#fff0b0',k=2.2,opacity=.28){
 const len=a.distanceTo(b),m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,len,8,1,true),new THREE.MeshBasicMaterial({color:hdr(color,k),transparent:true,opacity,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,toneMapped:false,side:THREE.DoubleSide}));
 m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(V(0,1,0),b.clone().sub(a).normalize());setNoInk(m);return m;}

// ---------------- sky dome + sun ----------------
export function skyDome(sunDir:THREE.Vector3){
 const W=2048,H=1024,cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d')!;
 const g=c.createLinearGradient(0,0,0,H/2);g.addColorStop(0,'#2a62d8');g.addColorStop(.4,'#3f9bec');g.addColorStop(.78,'#9ad8f6');g.addColorStop(1,'#ffe9bd');c.fillStyle=g;c.fillRect(0,0,W,H/2);
 const g2=c.createLinearGradient(0,H/2,0,H);g2.addColorStop(0,'#ffe9bd');g2.addColorStop(1,'#f4d6a2');c.fillStyle=g2;c.fillRect(0,H/2,W,H/2);
 const th=Math.acos(sunDir.y),ph=Math.atan2(sunDir.z,-sunDir.x),sx=(ph<0?ph+2*Math.PI:ph)/(2*Math.PI)*W,sy=th/Math.PI*H;
 const rnd=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
 // sun glow and painted rays
 const gl=c.createRadialGradient(sx,sy,10,sx,sy,420);gl.addColorStop(0,'rgba(255,248,200,.95)');gl.addColorStop(.25,'rgba(255,226,140,.5)');gl.addColorStop(1,'rgba(255,214,120,0)');c.fillStyle=gl;c.fillRect(sx-450,sy-450,900,900);
 c.save();c.translate(sx,sy);for(let i=0;i<16;i++){c.rotate(Math.PI*2/16);c.fillStyle='rgba(255,244,190,.16)';c.beginPath();c.moveTo(0,-30);c.lineTo(46,-520);c.lineTo(-46,-520);c.closePath();c.fill();}c.restore();
 // toon clouds
 const cloud=(x:number,y:number,s:number)=>{const bl=[[0,0,1],[.9,.1,.8],[-.9,.15,.78],[1.7,.28,.55],[-1.7,.3,.5],[.2,-.35,.7]];for(const [dx,dy,k] of bl){c.fillStyle='#d4e6f8';c.beginPath();c.ellipse(x+dx*s,y+dy*s+s*.1,s*k*.62,s*k*.42,0,0,7);c.fill();}for(const [dx,dy,k] of bl){c.fillStyle='#ffffff';c.beginPath();c.ellipse(x+dx*s,y+dy*s,s*k*.6,s*k*.4,0,0,7);c.fill();}};
 for(let i=0;i<26;i++){const x=rnd(i)*W,y=200+rnd(i*3+1)*250;if(Math.hypot(x-sx,y-sy)<200)continue;cloud(x,y,40+rnd(i*5)*55);}
 const mesh=new THREE.Mesh(new THREE.SphereGeometry(250,48,32),new THREE.MeshBasicMaterial({map:tex(cv),side:THREE.BackSide,fog:false,depthWrite:false,toneMapped:false}));mesh.renderOrder=-10;mesh.frustumCulled=false;setNoInk(mesh);
 // sun disc sprite
 const sc=document.createElement('canvas');sc.width=sc.height=512;const s=sc.getContext('2d')!;
 const sg=s.createRadialGradient(256,256,0,256,256,256);sg.addColorStop(0,'rgba(255,255,235,1)');sg.addColorStop(.55,'rgba(255,240,170,1)');sg.addColorStop(.6,'rgba(255,214,90,1)');sg.addColorStop(.7,'rgba(255,190,60,.55)');sg.addColorStop(1,'rgba(255,180,60,0)');s.fillStyle=sg;s.fillRect(0,0,512,512);
 const sun=new THREE.Sprite(new THREE.SpriteMaterial({map:tex(sc),color:hdr('#ffffff',2.6),transparent:true,depthWrite:false,fog:false,toneMapped:false}));sun.scale.setScalar(80);sun.position.copy(sunDir).multiplyScalar(215);setNoInk(sun);
 return {mesh,sun};
}

// ---------------- sun ray: beads travelling from the sun to a target ----------------
export function sunRay(sunDir:THREE.Vector3,L=170){
 const g=new THREE.Group();const D=sunDir.clone().normalize();
 const glowM=new THREE.MeshBasicMaterial({color:hdr('#ffe9a0',1.6),transparent:true,opacity:.34,blending:THREE.AdditiveBlending,depthWrite:false,fog:false,toneMapped:false});
 const line=new THREE.Mesh(new THREE.CylinderGeometry(.16,.16,1,10,1,true),glowM);setNoInk(line);g.add(line);
 const N=70;const beads=new THREE.InstancedMesh(new THREE.SphereGeometry(1,10,8),new THREE.MeshBasicMaterial({color:hdr('#fff6c8',4),fog:false,toneMapped:false}),N);beads.frustumCulled=false;setNoInk(beads);g.add(beads);
 const m=new THREE.Matrix4(),q=new THREE.Quaternion().setFromUnitVectors(V(0,1,0),D),Z=new THREE.Matrix4().makeScale(0,0,0);
 return {g,update(f:number,P0:THREE.Vector3,reveal:number,speed=24,width=1){
  const R=Math.max(.01,reveal)*L;line.scale.set(width,R,width);line.position.copy(P0).addScaledVector(D,R/2);line.quaternion.copy(q);glowM.opacity=reveal>0?.34:0;
  const step=L/N;for(let i=0;i<N;i++){let d=((i*step-f/30*speed)%L+L)%L;if(d>R||reveal<=0){beads.setMatrixAt(i,Z);continue;}const rad=(.16+d*.0045)*width;m.compose(P0.clone().addScaledVector(D,d),q,V(rad,rad,rad));beads.setMatrixAt(i,m);}
  beads.instanceMatrix.needsUpdate=true;}};
}

// ---------------- wig for the 1767 scholar ----------------
export function wig(head:THREE.Object3D){
 const m=cel({color:'#f4efe6',soft:.1});const g=new THREE.Group();head.add(g);
 const ball=(r:number,s:number[],p:number[])=>{const b=new THREE.Mesh(new THREE.SphereGeometry(r,18,14),m);b.scale.set(s[0],s[1],s[2]);b.position.set(p[0],p[1],p[2]);b.castShadow=true;g.add(b);outlined(b,.024);return b;};
 ball(.62,[1.12,.78,1.02],[0,.72,-.1]);ball(.46,[1.1,.6,.95],[0,1.0,-.08]);
 for(const s of[-1,1]){for(let i=0;i<3;i++)ball(.22,[1.1,.85,1.1],[s*.66,.34-i*.24,-.05]);ball(.2,[.9,1,.9],[s*.4,.5,.42]);}
 ball(.28,[.9,1.1,.9],[0,-.1,-.62]);
 return g;
}

// ---------------- the cutaway diorama (glass pane, black base, arrows) ----------------
export const CUT={W:8.0,gy:4.0,bt:1.15,wx:3.6};
export function cutaway(woodMat:THREE.Material){
 const g=new THREE.Group();const {W,gy,bt}=CUT;
 // back panel
 const cv=document.createElement('canvas');cv.width=256;cv.height=256;const c=cv.getContext('2d')!;const gr=c.createLinearGradient(0,0,0,256);gr.addColorStop(0,'#3a3a78');gr.addColorStop(1,'#1d1c48');c.fillStyle=gr;c.fillRect(0,0,256,256);
 const back=new THREE.Mesh(new THREE.PlaneGeometry(W,gy-bt),new THREE.MeshBasicMaterial({map:tex(cv),toneMapped:false,fog:false}));back.position.set(0,(gy+bt)/2,-.9);setNoInk(back);g.add(back);
 // walls (cut faces to the camera), base, pedestal
 box(g,-W/2-.3,(gy)/2,0,.6,gy+.3,1.9,woodMat);box(g,W/2+.3,(gy)/2,0,.6,gy+.3,1.9,woodMat);
 box(g,0,bt/2-.1,0,W+1.2,bt+.2,1.9,col('#15131c',.45));// black base
 box(g,0,-.7,0,W+1.8,1.4,2.4,woodMat);
 // glass pane + frame + shines
 const glassM=std({color:'#b4e4ff',transparent:true,opacity:.42,roughness:.05,envMapIntensity:2,depthWrite:false});
 const pane=new THREE.Mesh(new THREE.BoxGeometry(W+.8,.14,1.9),glassM);pane.position.set(0,gy+.1,0);g.add(pane);
 const fr=col('#eaf6ff',.35);box(g,0,gy+.2,.95,W+.9,.2,.16,fr);box(g,0,gy+.2,-.95,W+.9,.2,.16,fr);box(g,-W/2-.4,gy+.2,0,.18,.2,1.9,fr);box(g,W/2+.4,gy+.2,0,.18,.2,1.9,fr);
 for(const [x,w] of [[-2.4,.5],[-1.4,.22],[1.8,.35]]){const sh=new THREE.Mesh(new THREE.PlaneGeometry(w,1.7),new THREE.MeshBasicMaterial({color:hdr('#ffffff',1.3),transparent:true,opacity:.6,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false,fog:false}));sh.rotation.x=-Math.PI/2;sh.rotation.z=.6;sh.position.set(x,gy+.2,.0);setNoInk(sh);g.add(sh);}
 // heat tint inside
 const heat=new THREE.Mesh(new THREE.PlaneGeometry(W,gy-bt),new THREE.MeshBasicMaterial({color:hdr('#ff3a10',1.2),transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false,toneMapped:false,fog:false}));heat.position.set(0,(gy+bt)/2,-.6);setNoInk(heat);g.add(heat);
 // arrows
 const shaft=new THREE.CylinderGeometry(.1,.1,.9,8);shaft.rotateZ(-Math.PI/2);shaft.translate(-.25,0,0);
 const head=new THREE.ConeGeometry(.27,.55,12);head.rotateZ(-Math.PI/2);head.translate(.5,0,0);
 const geo=mergeGeometries([shaft,head])!;const NW=5,NI=8,N=NW*NI;
 const arrows=new THREE.InstancedMesh(geo,new THREE.MeshBasicMaterial({color:'#ffffff',fog:false,toneMapped:false}),N);arrows.frustumCulled=false;setNoInk(arrows);g.add(arrows);
 const d0=V(.5,-1,0).normalize(),top=9.6,t0=20.2,dtW=.82,dtI=.1,spd=8;
 const L1=(top-bt-.35)/(-d0.y);
 const tri=(a:number)=>{const m=((a%2)+2)%2;return m<1?m:2-m;};
 const x0=(i:number)=>-W/2+.7+i*((W-1.4)/(NI-1));
 const M=new THREE.Matrix4(),Zm=new THREE.Matrix4().makeScale(0,0,0),qq=new THREE.Quaternion(),col1=new THREE.Color();
 const yel=new THREE.Color('#ffc800'),ora=new THREE.Color('#ff7a00'),red=new THREE.Color('#ff1a08');
 function pos(ai:number,f:number){const w=Math.floor(ai/NI),i=ai%NI,ts=t0+w*dtW+i*dtI,s=(f/30-ts)*spd;if(s<0)return null;
  const sx=x0(i)-d0.x*L1*.5; // arrows start so they land across the base
  if(s<=L1){return {p:V(sx+d0.x*s,top+d0.y*s,0),dir:d0.clone(),age:-1,land:0};}
  const u=s-L1,lx=sx+d0.x*L1,sg=(i%2?1:-1)*(w%2?-1:1),vx=2.6*sg,vy=2.5+.15*i;
  const X=(t:number)=>{const a=(lx+W/2-.5+vx*t)/(W-1);return -W/2+.5+(W-1)*tri(a);};
  const Y=(t:number)=>bt+.35+(gy-.35-bt-.35)*tri(vy*t/(gy-bt-.7)+.0);
  const p=V(X(u),Y(u),0),p2=V(X(u+.02),Y(u+.02),0);let dir=p2.sub(p.clone());if(dir.lengthSq()<1e-8)dir=V(1,0,0);dir.normalize();return {p,dir,age:u/spd,land:u};}
 return {g,pane,heat,update(f:number){let n=0;
   for(let a=0;a<N;a++){const r=pos(a,f);if(!r){arrows.setMatrixAt(a,Zm);continue;}n++;
    qq.setFromUnitVectors(V(1,0,0),r.dir);const sc=r.age<0?1.5:1.15;M.compose(r.p,qq,V(sc,sc,sc));arrows.setMatrixAt(a,M);
    if(r.age<0)col1.copy(yel).multiplyScalar(1.5);else{const k=clamp(r.age/2.4);col1.copy(ora).lerp(red,k).multiplyScalar(1.5);}arrows.setColorAt(a,col1);}
   arrows.instanceMatrix.needsUpdate=true;if(arrows.instanceColor)arrows.instanceColor.needsUpdate=true;
   (heat.material as THREE.MeshBasicMaterial).opacity=clamp((f/30-21.2)/3)*.32;}};
}
