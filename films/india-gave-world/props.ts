import * as THREE from 'three';
import {hot} from '../../engine/fx';
// Procedural hero props for "5 Things India Gave The World". Everything is built once; per-frame state is set by film.ts.
const NOINK=3;
export const std=(c:string,r=.55,m=0,e=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,emissive:new THREE.Color(c),emissiveIntensity:e});
export const lathe=(pts:number[][],m:THREE.Material,seg=40)=>{const me=new THREE.Mesh(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(p[0],p[1])),seg),m);me.castShadow=me.receiveShadow=true;return me;};
export const bx=(w:number,h:number,d:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const sph=(r:number,m:THREE.Material,x=0,y=0,z=0,s:[number,number,number]=[1,1,1],p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.SphereGeometry(r,28,18),m);b.position.set(x,y,z);b.scale.set(...s);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const cyl=(r0:number,r1:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=24)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r1,r0,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const glowMesh=(g:THREE.BufferGeometry,r:number,gg:number,b:number)=>{const m=new THREE.Mesh(g,hot(r,gg,b));m.layers.set(NOINK);return m;};
export const cv=(w:number,h:number,fn:(c:CanvasRenderingContext2D,w:number,h:number)=>void)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d')!,w,h);return c;};
export const tex=(c:HTMLCanvasElement,rep:[number,number]=[1,1])=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep[0],rep[1]);return t;};
export const basicTex=(c:HTMLCanvasElement,g=1,transparent=false)=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=new THREE.MeshBasicMaterial({map:t,toneMapped:false,transparent});m.color.setScalar(g);return m;};
export const rr=(c:CanvasRenderingContext2D,x:number,y:number,w:number,h:number,r:number)=>{c.beginPath();(c as any).roundRect(x,y,w,h,r);};

// ---------------- plinth ----------------
export function plinth(col:string,trim:string){
 const g=new THREE.Group();const base=std('#2b2347',.5),top=std('#3a2f5e',.45),tr=std(trim,.3,.4,.45);
 g.add(lathe([[0,0],[1.75,0],[1.8,.12],[1.55,.22],[1.25,.4],[1.12,.9],[1.2,1.3],[1.72,1.4],[1.74,1.52],[0,1.52]],base));
 const ring=new THREE.Mesh(new THREE.TorusGeometry(1.74,.07,10,48),tr);ring.rotation.x=Math.PI/2;ring.position.y=1.48;g.add(ring);
 const ring2=new THREE.Mesh(new THREE.TorusGeometry(1.2,.05,10,48),tr);ring2.rotation.x=Math.PI/2;ring2.position.y=.62;g.add(ring2);
 void top;
 // floor glow pool
 const pool=new THREE.Mesh(new THREE.RingGeometry(1.9,3.1,64),hot(1,1,1));pool.rotation.x=-Math.PI/2;pool.position.y=.035;pool.layers.set(NOINK);g.add(pool);
 const c=new THREE.Color(col);(pool.material as THREE.MeshBasicMaterial).color.setRGB(c.r*.9,c.g*.9,c.b*.9);(pool.material as THREE.MeshBasicMaterial).transparent=true;(pool.material as THREE.MeshBasicMaterial).opacity=.55;
 return {g,pool,ring};
}
export function numeralDisc(n:number,col:string){
 const c=cv(512,512,(x,w,h)=>{x.clearRect(0,0,w,h);x.fillStyle='#1b1030';x.beginPath();x.arc(w/2,h/2,w*.47,0,7);x.fill();x.lineWidth=w*.05;x.strokeStyle=col;x.stroke();x.fillStyle='#ffffff';x.font='900 360px Montserrat';x.textAlign='center';x.textBaseline='middle';x.fillText(String(n),w/2,h/2+16);});
 const m=basicTex(c,1,true);const me=new THREE.Mesh(new THREE.PlaneGeometry(2.6,2.6),m);me.userData.noInk=true;me.layers.set(NOINK);return {mesh:me,mat:m};
}
export function counterPanel(w=3.8,h=1.7){
 const c=document.createElement('canvas');c.width=1024;c.height=Math.round(1024*h/w);const x=c.getContext('2d')!;
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=new THREE.MeshBasicMaterial({map:t,toneMapped:false,transparent:true});m.color.setScalar(1.15);
 const me=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);me.userData.noInk=true;me.layers.set(NOINK);
 const draw=(txt:string,label:string,col:string)=>{const W=c.width,H=c.height;x.clearRect(0,0,W,H);rr(x,8,8,W-16,H-16,H*.2);x.fillStyle='#150d2a';x.fill();x.lineWidth=H*.045;x.strokeStyle=col;x.stroke();
  x.textAlign='center';x.textBaseline='middle';x.fillStyle='#ffffff';let fs=H*(label?.62:.74);x.font=`900 ${fs}px Montserrat`;while(x.measureText(txt).width>W*.86&&fs>20){fs-=4;x.font=`900 ${fs}px Montserrat`;}
  x.fillText(txt,W/2,label?H*.42:H*.52);if(label){x.fillStyle=col;x.font=`800 ${H*.2}px Montserrat`;(x as any).letterSpacing=`${H*.04}px`;x.fillText(label,W/2,H*.82);(x as any).letterSpacing='0px';}t.needsUpdate=true;};
 return {mesh:me,draw,mat:m};
}
export function labelPlane(text:string,w:number,h:number,bg:string,fg='#ffffff',glow=1.05){
 const c=cv(1024,Math.round(1024*h/w),(x,W,H)=>{x.fillStyle=bg;rr(x,0,0,W,H,H*.28);x.fill();x.lineWidth=H*.06;x.strokeStyle='#20142a';x.stroke();x.fillStyle=fg;x.strokeStyle='#20142a';x.lineJoin='round';let fs=H*.6;x.font=`900 ${fs}px Montserrat`;while(x.measureText(text).width>W*.88)fs-=4,x.font=`900 ${fs}px Montserrat`;x.textAlign='center';x.textBaseline='middle';x.lineWidth=fs*.16;x.strokeText(text,W/2,H*.53);x.fillText(text,W/2,H*.53);});
 const m=basicTex(c,glow,true);const me=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);me.userData.noInk=true;return me;
}

// ---------------- the zero ----------------
export function zeroRing(){
 const g=new THREE.Group();const m=std('#ffc233',.3,.5,.5);
 const r=new THREE.Mesh(new THREE.TorusGeometry(1.35,.5,28,64),m);r.castShadow=true;g.add(r);
 const glow=new THREE.Mesh(new THREE.TorusGeometry(1.35,.56,12,64),hot(2.4,1.5,.3));glow.layers.set(NOINK);glow.scale.set(1,1,.35);g.add(glow);
 return {g,mat:m,glow};
}
export function ballRow(n=5,col='#35c6ff'){
 const g=new THREE.Group();const balls:THREE.Mesh[]=[];const m=std(col,.25,.1,.5);
 for(let i=0;i<n;i++){const b=sph(.3,m,(i-(n-1)/2)*.78,0,0,[1,1,1],g);balls.push(b);}
 return {g,balls};
}

// ---------------- chaturanga pieces (rounded toy figures) ----------------
const base=(g:THREE.Object3D,col:string)=>{g.add(lathe([[0,0],[.32,0],[.34,.05],[.3,.1],[.2,.14],[0,.14]],std(col,.4,.1,.15)));};
export function soldier(){
 const g=new THREE.Group();const body=std('#e84a3a',.5),skin=std('#fffaf0',.6),steel=std('#c9d2de',.3,.6);
 base(g,'#f3b63c');g.add(lathe([[0,.1],[.26,.1],[.22,.25],[.17,.5],[.2,.62],[0,.62]],body));
 sph(.19,skin,0,.8,0,[1,1.05,1],g);const hel=new THREE.Mesh(new THREE.SphereGeometry(.215,24,14,0,Math.PI*2,0,Math.PI*.55),steel);hel.position.set(0,.84,0);hel.castShadow=true;g.add(hel);
 bx(.04,.14,.04,std('#e84a3a'),0,1.08,0,g);
 const sp=cyl(.02,.02,1.5,std('#8a5a34',.7),.34,.8,.05,g);cyl(0,.07,.2,steel,.34,1.6,.05,g);
 const sh=cyl(.26,.26,.06,std('#f3b63c',.4,.2),-.28,.5,.1,g);sh.rotation.x=Math.PI/2;sh.rotation.z=.3;
 void sp;return g;
}
export function horse(col='#8a5a34',mane='#2a1a14'){
 const g=new THREE.Group();base(g,'#f3b63c');const m=std(col,.55),mm=std(mane,.8);
 sph(.34,m,0,.52,-.04,[.82,.78,1.25],g);
 for(const [x,z] of [[-.14,.2],[.14,.2],[-.14,-.26],[.14,-.26]])cyl(.07,.08,.38,m,x,.3,z,g);
 const curve=new THREE.CatmullRomCurve3([new THREE.Vector3(0,.62,.1),new THREE.Vector3(0,.88,.2),new THREE.Vector3(0,1.12,.34)]);
 const nk=new THREE.Mesh(new THREE.TubeGeometry(curve,12,.18,12),m);nk.castShadow=true;g.add(nk);
 const hd=sph(.2,m,0,1.2,.46,[.85,1,1.55],g);hd.rotation.x=.55;
 const mz=sph(.13,m,0,1.06,.74,[.95,.9,1.1],g);void mz;
 sph(.03,std('#101010'),-.05,1.02,.86,[1,1,1],g);sph(.03,std('#101010'),.05,1.02,.86,[1,1,1],g);
 for(const s of[-1,1]){const e=new THREE.Mesh(new THREE.ConeGeometry(.06,.2,8),m);e.position.set(s*.1,1.46,.3);e.rotation.x=-.2;g.add(e);sph(.045,std('#101010'),s*.15,1.25,.58,[1,1,1],g);}
 const mn=new THREE.Mesh(new THREE.BoxGeometry(.09,.62,.14),mm);mn.position.set(0,1.1,.12);mn.rotation.x=-.45;mn.castShadow=true;g.add(mn);
 return g;
}
export function elephant(){
 const g=new THREE.Group();const sk=std('#8f9cb8',.6),dk=std('#7a86a6',.6);base(g,'#f3b63c');
 for(const [x,z] of [[-.16,-.12],[.16,-.12],[-.16,.18],[.16,.18]])cyl(.09,.1,.34,sk,x,.3,z,g);
 sph(1,sk,0,.66,0,[.3,.27,.4],g);
 sph(.27,sk,0,.84,.4,[1,1,1],g);
 for(const s of[-1,1]){const ear=sph(.22,dk,s*.3,.88,.34,[.25,1,.9],g);ear.rotation.y=s*.3;sph(.03,std('#101010'),s*.12,.9,.65,[1,1,1],g);
  const tk=new THREE.Mesh(new THREE.ConeGeometry(.04,.3,10),std('#fff6e0',.4));tk.position.set(s*.13,.66,.62);tk.rotation.x=Math.PI/2+.5;g.add(tk);}
 const curve=new THREE.CatmullRomCurve3([new THREE.Vector3(0,.78,.62),new THREE.Vector3(0,.5,.74),new THREE.Vector3(0,.22,.72),new THREE.Vector3(0,.18,.86)]);
 const tr=new THREE.Mesh(new THREE.TubeGeometry(curve,16,.08,10),sk);tr.castShadow=true;g.add(tr);
 bx(.4,.06,.5,std('#d8282e',.5),0,1.07,0,g);const can=new THREE.Mesh(new THREE.ConeGeometry(.3,.22,4),std('#ffcf3a',.4,.2,.2));can.position.y=1.24;can.rotation.y=Math.PI/4;g.add(can);
 return g;
}
export function chariot(){
 const g=new THREE.Group();const wood=std('#a8672f',.6),gold=std('#f3b63c',.35,.3,.15);base(g,'#f3b63c');
 bx(.62,.1,.8,wood,0,.4,0,g);bx(.62,.34,.06,wood,0,.6,-.37,g);for(const s of[-1,1])bx(.05,.3,.74,wood,s*.3,.58,0,g);
 for(const s of[-1,1]){const w=new THREE.Group();w.position.set(s*.38,.34,0);const t=new THREE.Mesh(new THREE.TorusGeometry(.26,.045,10,24),gold);t.rotation.y=Math.PI/2;w.add(t);for(let i=0;i<4;i++){const sp=bx(.04,.5,.04,gold,0,0,0,w);sp.rotation.x=i*Math.PI/4;}g.add(w);}
 const pole=cyl(.03,.03,1.0,wood,0,.46,.88,g);pole.rotation.x=Math.PI/2;
 sph(.17,std('#fffaf0',.6),0,.98,-.1,[1,1.05,1],g);const hl=new THREE.Mesh(new THREE.SphereGeometry(.2,20,12,0,Math.PI*2,0,Math.PI*.5),std('#c9d2de',.3,.6));hl.position.set(0,1.02,-.1);g.add(hl);
 bx(.04,.5,.04,std('#d8282e'),-.26,1.1,-.34,g);const fl=bx(.3,.2,.02,std('#d8282e',.5,0,.2),-.12,1.28,-.34,g);void fl;
 return g;
}
// ivory chess pieces
const ivory=std('#f5ead2',.35,.05,.1);
const latheP=(pts:number[][],top?:(g:THREE.Group)=>void)=>{const g=new THREE.Group();g.add(lathe(pts.map(p=>[p[0],p[1]]),ivory));top?.(g);return g;};
export function chessPawn(col=ivory){return (()=>{const g=new THREE.Group();g.add(lathe([[0,0],[.3,0],[.32,.07],[.22,.14],[.14,.3],[.12,.5],[.2,.55],[.12,.6],[0,.6]],col));sph(.19,col,0,.72,0,[1,1,1],g);return g;})();}
export function chessRook(col=ivory){const g=new THREE.Group();g.add(lathe([[0,0],[.32,0],[.34,.07],[.24,.14],[.2,.6],[.28,.66],[.28,.9],[0,.9]],col));for(let i=0;i<4;i++){const a=i*Math.PI/2+Math.PI/4;bx(.15,.14,.15,col,Math.cos(a)*.2,.95,Math.sin(a)*.2,g);}return g;}
export function chessBishop(col=ivory){const g=new THREE.Group();g.add(lathe([[0,0],[.3,0],[.32,.07],[.2,.14],[.14,.4],[.1,.68],[.2,.72],[.13,.78],[0,.78]],col));const ov=sph(.2,col,0,.98,0,[.85,1.3,.85],g);void ov;sph(.07,col,0,1.28,0,[1,1,1],g);bx(.05,.18,.05,std('#2b2347'),.09,1.0,.1,g).rotation.z=-.7;return g;}
export function chessKnight(col=ivory){const g=horse('#f5ead2','#c9b890');g.children[0].visible=false;g.add(lathe([[0,0],[.34,0],[.36,.07],[.26,.14],[.0,.14]],col));g.scale.setScalar(.8);return g;}

// ---------------- eye ----------------
export function bigEye(){
 const g=new THREE.Group();const ball=new THREE.Group();g.add(ball);
 const R=1.15;const scl=std('#fffdf6',.25,0,.18);ball.add(Object.assign(new THREE.Mesh(new THREE.SphereGeometry(R,48,32),scl),{castShadow:true}));
 const irisC=cv(256,256,(x,w,h)=>{const gr=x.createRadialGradient(w/2,h/2,10,w/2,h/2,w/2);gr.addColorStop(0,'#173f5a');gr.addColorStop(.35,'#2a8fc8');gr.addColorStop(.8,'#6ad4f2');gr.addColorStop(1,'#1d6ea0');x.fillStyle=gr;x.fillRect(0,0,w,h);x.strokeStyle='rgba(255,255,255,.35)';x.lineWidth=3;for(let i=0;i<28;i++){const a=i/28*Math.PI*2;x.beginPath();x.moveTo(w/2+Math.cos(a)*40,h/2+Math.sin(a)*40);x.lineTo(w/2+Math.cos(a)*115,h/2+Math.sin(a)*115);x.stroke();}});
 const irisM=new THREE.MeshStandardMaterial({map:tex(irisC),roughness:.3,emissive:new THREE.Color('#2a8fc8'),emissiveIntensity:.25,emissiveMap:tex(irisC)});
 const irisG=new THREE.SphereGeometry(R*1.012,40,20,0,Math.PI*2,0,.62);irisG.rotateX(Math.PI/2);
 // uv remap so the radial texture sits on the cap
 {const p=irisG.getAttribute('position'),uv=irisG.getAttribute('uv');const rr2=R*1.012*Math.sin(.62);for(let i=0;i<p.count;i++)uv.setXY(i,.5+p.getX(i)/(2*rr2),.5+p.getY(i)/(2*rr2));}
 const iris=new THREE.Mesh(irisG,irisM);ball.add(iris);
 const pg=new THREE.SphereGeometry(R*1.02,32,16,0,Math.PI*2,0,.26);pg.rotateX(Math.PI/2);const pupil=new THREE.Mesh(pg,std('#07070c',.2));ball.add(pupil);
 const gl=sph(.12,hot(5,5,5) as any,.34,.42,R*.98,[1,1,1],ball);gl.layers.set(NOINK);
 const gl2=sph(.06,hot(5,5,5) as any,-.2,-.3,R*1.0,[1,1,1],ball);gl2.layers.set(NOINK);
 // cataract: milky lens cap in front of the iris
 const cg=new THREE.SphereGeometry(R*1.05,40,20,0,Math.PI*2,0,.68);cg.rotateX(Math.PI/2);
 const cm=new THREE.MeshStandardMaterial({color:'#f2efe6',roughness:.9,transparent:true,opacity:.9,depthWrite:false});const cloud=new THREE.Mesh(cg,cm);cloud.layers.set(NOINK);ball.add(cloud);
 // brow + lashes so it reads as a cartoon eye
 const brow=new THREE.Mesh(new THREE.TorusGeometry(1.3,.14,12,32,Math.PI*.7),std('#2a1a14',.7));brow.position.set(0,.34,-.1);brow.rotation.z=Math.PI*.15;g.add(brow);
 // puffs that carry the cloud away
 const puffs:THREE.Mesh[]=[];const pm=new THREE.MeshStandardMaterial({color:'#f4f1ea',roughness:.9,transparent:true,opacity:.0,depthWrite:false});
 for(let i=0;i<7;i++){const p=sph(.28+.07*(i%3),pm.clone(),0,0,0,[1,.8,1],g);p.layers.set(NOINK);puffs.push(p);}
 return {g,ball,iris,irisM,cloud,cm,puffs,R};
}
export function wand(len=1.6){
 const g=new THREE.Group();const m=cyl(.03,.045,len,std('#e8c15a',.3,.6,.2),0,len/2,0,g);void m;
 const tip=sph(.1,hot(4,3,1.2) as any,0,len,0,[1,1,1],g);tip.layers.set(NOINK);
 const halo=sph(.22,new THREE.MeshBasicMaterial({color:'#ffe9a0',transparent:true,opacity:.35,depthWrite:false}),0,len,0,[1,1,1],g);halo.layers.set(NOINK);
 return {g,tip,halo,len};
}

// ---------------- forge / blade ----------------
export function bladeMesh(){
 const g=new THREE.Group();
 const tx=cv(1024,160,(x,w,h)=>{const gr=x.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#f4f8ff');gr.addColorStop(.5,'#9aa6c0');gr.addColorStop(1,'#eef3fb');x.fillStyle=gr;x.fillRect(0,0,w,h);x.lineWidth=7;
  for(let k=0;k<26;k++){x.strokeStyle=`rgba(18,24,52,${.45+.4*((k*37)%10)/10})`;x.beginPath();for(let i=0;i<=w;i+=8){const y=h*(k/26)+Math.sin(i*.022+k*1.7)*h*.09+Math.sin(i*.07+k)*h*.025;i?x.lineTo(i,y):x.moveTo(i,y);}x.stroke();}});
 const t=tex(tx);const m=new THREE.MeshStandardMaterial({map:t,roughness:.42,metalness:.3,color:'#e6ecf6',emissive:new THREE.Color('#6f82a8'),emissiveIntensity:.2});
 const S=new THREE.Shape();S.moveTo(-1.3,-.34);S.lineTo(.9,-.42);S.quadraticCurveTo(1.75,-.3,2.0,.34);S.quadraticCurveTo(1.3,.14,.9,.3);S.lineTo(-1.3,.34);S.lineTo(-1.3,-.34);
 const ge=new THREE.ExtrudeGeometry(S,{depth:.14,bevelEnabled:true,bevelSize:.04,bevelThickness:.02,bevelSegments:2});
 {const p=ge.getAttribute('position'),uv=ge.getAttribute('uv');for(let i=0;i<p.count;i++)uv.setXY(i,(p.getX(i)+1.3)/3.2,(p.getY(i)+.45)/.9);}
 const bl=new THREE.Mesh(ge,m);bl.castShadow=true;bl.position.z=-.03;g.add(bl);
 const gold=std('#f3b63c',.3,.5,.25);bx(.14,.62,.16,gold,-1.36,0,0,g);cyl(.06,.06,.9,std('#5a2a18',.6),-1.88,0,0,g).rotation.z=Math.PI/2;sph(.1,gold,-2.36,0,0,[1,1,1],g);
 // gleam
 const gleam=new THREE.Mesh(new THREE.PlaneGeometry(.12,.34),hot(2.6,2.6,2.8));gleam.layers.set(NOINK);gleam.position.set(0,0,.1);gleam.rotation.z=.5;g.add(gleam);
 return {g,gleam,mat:m};
}
export function ingot(){const m=hot(4,1.7,.3);const me=new THREE.Mesh(new THREE.BoxGeometry(1.5,.34,.62),m);me.castShadow=true;return {mesh:me,mat:m as THREE.MeshBasicMaterial};}
export function forgeHouse(){
 const g=new THREE.Group();const br=std('#a8472e',.85),brd=std('#7d3220',.9);
 const brick=cv(256,256,(x,w,h)=>{x.fillStyle='#b4502f';x.fillRect(0,0,w,h);x.strokeStyle='#6b2a18';x.lineWidth=5;for(let r=0;r<8;r++){const y=r*32;x.beginPath();x.moveTo(0,y);x.lineTo(w,y);x.stroke();for(let c=0;c<4;c++){const xx=c*64+(r%2?32:0);x.beginPath();x.moveTo(xx,y);x.lineTo(xx,y+32);x.stroke();}}});
 const bm=new THREE.MeshStandardMaterial({map:tex(brick,[2.2,2.2]),roughness:.9});void br;void brd;
 bx(5.4,5.6,2.4,bm,0,2.8,0,g);
 const mouth=new THREE.Mesh(new THREE.CircleGeometry(1.1,32,0,Math.PI),hot(3.2,1.2,.2));mouth.position.set(0,1.2,1.22);mouth.layers.set(NOINK);g.add(mouth);bx(2.2,1.2,.02,hot(3.2,1.2,.2),0,.6,1.22,g).layers.set(NOINK);
 const chim=bx(1.4,3.2,1.4,bm,1.4,7,-.2,g);void chim;
 return {g,mouth};
}
export function cartMesh(){
 const g=new THREE.Group();const wood=std('#a8672f',.65),dark=std('#6a3d1c',.7),gold=std('#f3b63c',.35,.3,.12);
 bx(2.2,.18,1.0,wood,0,.72,0,g);bx(2.2,.3,.06,dark,0,.9,.5,g);bx(2.2,.3,.06,dark,0,.9,-.5,g);bx(.06,.3,1.0,dark,1.1,.9,0,g);
 for(const z of[-.62,.62]){const w=new THREE.Group();w.position.set(0,.5,z);const t=new THREE.Mesh(new THREE.TorusGeometry(.5,.07,10,28),dark);w.add(t);for(let i=0;i<4;i++){const sp=bx(.07,1.0,.06,dark,0,0,0,w);sp.rotation.z=i*Math.PI/4;}sph(.1,gold,0,0,0,[1,1,1],w);g.add(w);(g as any)['w'+(z>0?1:0)]=w;}
 // two shafts towards -x: the puller walks between them
 for(const z of[-.38,.38]){const L=2.7,dx=-2.5,dy=.7;const b=cyl(.04,.04,Math.hypot(dx,dy)+.2,dark,-1.1+dx/2,.9+dy/2,z,g);b.rotation.z=Math.atan2(-dx,dy);void L;}
 return g;
}
export function rackBlades(){
 const g=new THREE.Group();const arr:THREE.Group[]=[];
 for(let i=0;i<3;i++){const b=bladeMesh();b.g.scale.setScalar(.9);b.g.position.set(0,3.2,(i-1)*.0);b.g.rotation.z=Math.PI/2+(i-1)*.42;g.add(b.g);arr.push(b.g);}
 return {g,arr};
}

// ---------------- shell + button ----------------
export function shellMesh(){
 const g=new THREE.Group();
 const ge=new THREE.SphereGeometry(1,72,44);
 {const q=ge.getAttribute('position'),uv=ge.getAttribute('uv');for(let i=0;i<q.count;i++){let x=q.getX(i),y=q.getY(i),z=q.getZ(i);const a=Math.atan2(y,x),rb=1+.07*Math.sin(a*14);x*=rb;y*=rb;z*=.3;y=y*.92+(y<0?y*.1:0);q.setXYZ(i,x*.95,y,z);uv.setXY(i,(a+Math.PI)/(2*Math.PI)*7,Math.hypot(x,y));}ge.computeVertexNormals();}
 const tx=cv(128,64,(x,w,h)=>{const gr=x.createLinearGradient(0,0,w,0);for(let i=0;i<=10;i++)gr.addColorStop(i/10,i%2?'#f6c9d8':'#fff3ea');x.fillStyle=gr;x.fillRect(0,0,w,h);});
 const m=new THREE.MeshStandardMaterial({map:tex(tx),roughness:.32,metalness:.1});const me=new THREE.Mesh(ge,m);me.castShadow=true;g.add(me);
 for(const s of[-1,1]){const ear=bx(.5,.2,.2,std('#f0d0d8',.35),s*.34,-.86,0,g);ear.rotation.z=s*-.5;}
 return {g,mat:m};
}
export function shellButton(r=.95,withRim=true){
 const g=new THREE.Group();
 const top=cv(512,512,(x,w,h)=>{const gr=x.createRadialGradient(w/2,h/2,20,w/2,h/2,w/2);gr.addColorStop(0,'#fffaf2');gr.addColorStop(.7,'#f7dfe6');gr.addColorStop(1,'#d9ecf6');x.fillStyle=gr;x.fillRect(0,0,w,h);x.strokeStyle='rgba(200,150,170,.7)';x.lineWidth=10;x.beginPath();x.arc(w/2,h/2,w*.36,0,7);x.stroke();
  x.fillStyle='#4a2a3a';for(const [dx,dy] of [[-1,-1],[1,-1],[-1,1],[1,1]]){x.beginPath();x.arc(w/2+dx*w*.1,h/2+dy*h*.1,w*.055,0,7);x.fill();}});
 const tm=new THREE.MeshStandardMaterial({map:tex(top),roughness:.25,metalness:.1,emissive:new THREE.Color('#ffd0e0'),emissiveIntensity:.12});
 const side=std('#f3dbe2',.3);
 const c=new THREE.Mesh(new THREE.CylinderGeometry(r,r,.22,56),[side,tm,tm]);c.rotation.x=Math.PI/2;c.castShadow=true;g.add(c);
 if(withRim){const rim=new THREE.Mesh(new THREE.TorusGeometry(r,.1,14,56),std('#fbe9ee',.28));g.add(rim);}
 return {g,mat:tm};
}
export function pearlButton(){return shellButton(.062,false);}

// ---------------- tools ----------------
export function chisel(){const g=new THREE.Group();cyl(0,.035,.3,std('#cfd6e2',.3,.7),0,.15,0,g);cyl(.05,.05,.42,std('#7a5a3a',.7),0,.51,0,g);return g;}
export function mallet(){const g=new THREE.Group();cyl(.035,.035,.9,std('#7a5a3a',.7),0,.45,0,g);const h=cyl(.14,.14,.36,std('#a8672f',.6),0,.95,0,g);h.rotation.z=Math.PI/2;return g;}
export function chalkSlate(){
 const g=new THREE.Group();const frame=std('#5a3a24',.7);
 bx(4.4,2.7,.14,frame,0,0,0,g);const c=document.createElement('canvas');c.width=1024;c.height=640;const x=c.getContext('2d')!;
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=new THREE.MeshBasicMaterial({map:t,toneMapped:false});m.color.setScalar(1.08);
 const me=new THREE.Mesh(new THREE.PlaneGeometry(4.1,2.4),m);me.position.z=.08;me.userData.noInk=true;g.add(me);
 for(const s of[-1,1])cyl(.06,.06,2.4,frame,s*1.9,-2.5,-.2,g).rotation.z=s*.06;
 const draw=(lines:{txt:string,k:number}[])=>{x.fillStyle='#16352f';x.fillRect(0,0,1024,640);x.strokeStyle='#2c5a4e';x.lineWidth=10;x.strokeRect(10,10,1004,620);x.textAlign='center';x.textBaseline='middle';
  lines.forEach((l,i)=>{if(l.k<=0)return;x.save();x.beginPath();x.rect(0,150+i*270-110,1024*Math.min(1,l.k),230);x.clip();x.fillStyle='#fff7d6';x.font='900 150px Montserrat';x.fillText(l.txt,512,150+i*270);x.restore();});t.needsUpdate=true;};
 return {g,draw};
}
