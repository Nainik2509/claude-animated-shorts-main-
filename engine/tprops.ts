import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {cel,outlined} from './character';
import {hot} from './fx';
// Procedural props for "Tacoma Narrows / Galloping Gertie". Everything is built once; film.ts sets per-frame state.
export const NOINK=3;
export const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
export const smooth=(x:number)=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10);};
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const std=(c:string,r=.55,m=0,e=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,emissive:new THREE.Color(c),emissiveIntensity:e});
export const bx=(w:number,h:number,d:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new RoundedBoxGeometry(w,h,d,2,Math.min(.06,w*.25,h*.25,d*.25)),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const rawbox=(w:number,h:number,d:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const sph=(r:number,m:THREE.Material,x=0,y=0,z=0,s:[number,number,number]=[1,1,1],p?:THREE.Object3D)=>{const b=new THREE.Mesh(new THREE.SphereGeometry(r,24,16),m);b.position.set(x,y,z);b.scale.set(...s);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const cyl=(r0:number,r1:number,h:number,m:THREE.Material,x=0,y=0,z=0,p?:THREE.Object3D,seg=20)=>{const b=new THREE.Mesh(new THREE.CylinderGeometry(r1,r0,h,seg),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;p?.add(b);return b;};
export const cv=(w:number,h:number,fn:(c:CanvasRenderingContext2D,w:number,h:number)=>void)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d')!,w,h);return c;};
export const tex=(c:HTMLCanvasElement,rep:[number,number]=[1,1])=>{const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep[0],rep[1]);return t;};
export function strut(a:THREE.Vector3,b:THREE.Vector3,r:number,m:THREE.Material,p?:THREE.Object3D){const d=b.clone().sub(a),L=d.length();const me=new THREE.Mesh(new THREE.CylinderGeometry(r,r,L,8),m);me.position.copy(a).addScaledVector(d,.5);me.quaternion.setFromUnitVectors(V(0,1,0),d.clone().normalize());me.castShadow=true;p?.add(me);return me;}
/** a movable strut (unit cylinder) that follows two points each frame */
export function link(r:number,m:THREE.Material,p?:THREE.Object3D){const me=new THREE.Mesh(new THREE.CylinderGeometry(r,r,1,6),m);me.castShadow=true;p?.add(me);
 return {mesh:me,set(a:THREE.Vector3,b:THREE.Vector3){const d=_d.copy(b).sub(a),L=d.length();me.position.copy(a).addScaledVector(d,.5);me.scale.set(1,Math.max(1e-3,L),1);if(L>1e-4)me.quaternion.setFromUnitVectors(_y,d.multiplyScalar(1/L));}};}
const _d=new THREE.Vector3(),_y=new THREE.Vector3(0,1,0);

// ---------------- boards: standing sign with a redrawable face ----------------
export function fitText(c:CanvasRenderingContext2D,txt:string,cx:number,cy:number,maxW:number,size:number,fill:string,ink:string,weight=900,lw=.14){
 let fs=size;c.font=`${weight} ${fs}px Montserrat`;while(c.measureText(txt).width>maxW&&fs>10){fs-=3;c.font=`${weight} ${fs}px Montserrat`;}
 c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.lineWidth=fs*lw;c.strokeStyle=ink;c.strokeText(txt,cx,cy);c.fillStyle=fill;c.fillText(txt,cx,cy);return fs;}
export function board(w:number,h:number,draw:(c:CanvasRenderingContext2D,W:number,H:number)=>void,o:{frame?:string,legH?:number,glow?:number,px?:number}={}){
 const g=new THREE.Group();const fr=std(o.frame||'#5a3418',.6,0,.05);
 bx(w+.5,h+.5,.34,fr,0,0,-.02,g);bx(w+.55,.09,.38,std('#ffe9b0',.4,0,.25),0,h/2+.27,-.02,g);
 const px=o.px??1024;const c=document.createElement('canvas');c.width=px;c.height=Math.round(px*h/w);const x=c.getContext('2d')!;
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
 const m=new THREE.MeshBasicMaterial({map:t,toneMapped:false});m.color.setScalar(o.glow??1.12);
 const face=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);face.position.z=.16;face.userData.noInk=true;g.add(face);
 const back=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);back.position.z=-.2;back.rotation.y=Math.PI;back.userData.noInk=true;g.add(back);
 const legH=o.legH??0;if(legH>0){for(const s of[-1,1])bx(.36,legH+h/2,.36,fr,s*(w/2-.4),-(legH+h/2)/2-h/4+h/4,-.3,g);}
 const redraw=(fn:(c:CanvasRenderingContext2D,W:number,H:number)=>void)=>{x.clearRect(0,0,c.width,c.height);fn(x,c.width,c.height);t.needsUpdate=true;};
 redraw(draw);
 return {g,face,redraw,w,h};}
export const frameDraw=(bg:string,edge:string)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle=bg;c.fillRect(0,0,w,h);c.strokeStyle=edge;c.lineWidth=h*.035;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);};

// ---------------- the deck: a ribbon whose cross-section is a thin SOLID girder with rails ----------------
type Seg={a:[number,number],b:[number,number],c:string};
export function sectionSegs(hw:number,D:number,rail=true):Seg[]{const K=hw/7,s:Seg[]=[];const S=(a:[number,number],b:[number,number],c:string)=>s.push({a:[a[0]*K,a[1]*K],b:[b[0]*K,b[1]*K],c});
 const T=.25;
 S([-5,0],[-.35,0],'#4a4f5c');S([-.35,0],[.35,0],'#ffd23f');S([.35,0],[5,0],'#4a4f5c');
 S([-6.4,T],[-5,T],'#d8d2c4');S([5,T],[6.4,T],'#d8d2c4');S([-5,0],[-5,T],'#b9b3a6');S([5,0],[5,T],'#b9b3a6');
 S([-7,T],[-6.4,T],'#e9e4d8');S([6.4,T],[7,T],'#e9e4d8');
 S([-7,T],[-7,-D/K],'#9cc0e4');S([7,T],[7,-D/K],'#9cc0e4');
 S([-7,-D/K],[7,-D/K],'#7a90ac');
 if(rail){S([-6.7,T],[-6.7,1.45],'#f4efe4');S([6.7,T],[6.7,1.45],'#f4efe4');S([-6.7,1.45],[-6.7,1.45],'#f4efe4');}
 return s;}
export class Deck{
 mesh:THREE.Mesh;geo:THREE.BufferGeometry;N:number;segs:Seg[];hw:number;D:number;capPos:number;
 constructor(public xs:number[],o:{hw?:number,D?:number,rail?:boolean,mat?:THREE.Material}={}){
  const hw=this.hw=o.hw??7,D=this.D=o.D??2.6;this.segs=sectionSegs(hw,D,o.rail??true).filter(s=>s.a[0]!==s.b[0]||s.a[1]!==s.b[1]);const N=this.N=xs.length;
  const nv=this.segs.length*N*2+8,pos=new Float32Array(nv*3),colr=new Float32Array(nv*3),idx:number[]=[];const cc=new THREE.Color();
  this.segs.forEach((s,k)=>{for(let i=0;i<N;i++){cc.set(s.c);if(s.c==='#ffd23f'&&(i%4)>=2)cc.set('#4a4f5c');for(let e=0;e<2;e++){const v=(k*N+i)*2+e;colr[v*3]=cc.r;colr[v*3+1]=cc.g;colr[v*3+2]=cc.b;}
    if(i<N-1){const a=(k*N+i)*2,b=(k*N+i+1)*2;idx.push(a,a+1,b,a+1,b+1,b);}}});
  const base=this.segs.length*N*2;this.capPos=base;cc.set('#7a90ac');for(let v=0;v<8;v++){colr[(base+v)*3]=cc.r;colr[(base+v)*3+1]=cc.g;colr[(base+v)*3+2]=cc.b;}
  for(const c of[0,4])idx.push(base+c,base+c+1,base+c+2,base+c,base+c+2,base+c+3);
  const g=this.geo=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('color',new THREE.BufferAttribute(colr,3));g.setIndex(idx);
  this.mesh=new THREE.Mesh(g,o.mat??new THREE.MeshStandardMaterial({vertexColors:true,roughness:.62,metalness:.15,side:THREE.DoubleSide}));this.mesh.castShadow=true;this.mesh.receiveShadow=true;this.mesh.frustumCulled=false;}
 /** Y[i]: height of the road centre line, TH[i]: roll (+ lifts the +z edge). ox/oz shift. */
 update(Y:ArrayLike<number>,TH:ArrayLike<number>,ox=0,oz=0){
  const N=this.N,p=this.geo.attributes.position.array as Float32Array;
  const put=(v:number,x:number,y:number,z:number,c:number,s:number,yc:number)=>{p[v*3]=x+ox;p[v*3+1]=yc+y*c+z*s;p[v*3+2]=oz+z*c-y*s;};
  this.segs.forEach((s,k)=>{for(let i=0;i<N;i++){const c=Math.cos(TH[i]),sn=Math.sin(TH[i]),x=this.xs[i],yc=Y[i];put((k*N+i)*2,x,s.a[1],s.a[0],c,sn,yc);put((k*N+i)*2+1,x,s.b[1],s.b[0],c,sn,yc);}});
  const T=.25,h=this.hw;const cap=(i:number,v0:number)=>{const c=Math.cos(TH[i]),sn=Math.sin(TH[i]),x=this.xs[i],yc=Y[i];
   put(this.capPos+v0,x,T,-h,c,sn,yc);put(this.capPos+v0+1,x,T,h,c,sn,yc);put(this.capPos+v0+2,x,-this.D,h,c,sn,yc);put(this.capPos+v0+3,x,-this.D,-h,c,sn,yc);};
  cap(0,0);cap(N-1,4);
  this.geo.attributes.position.needsUpdate=true;this.geo.computeVertexNormals();}
}

// ---------------- section stand: deep open truss vs thin solid girder (side elevation) ----------------
export function trussSlice(L=9,H=12,col='#e06a2a'){const g=new THREE.Group();const m=std(col,.5,.2),dk=std('#7a3412',.6),sl=std('#cfcbc0',.7);
 bx(L,.5,3.4,sl,0,H+.25,0,g);bx(L,.4,.5,m,0,H-.2,1.4,g);bx(L,.4,.5,m,0,H-.2,-1.4,g);bx(L,.5,.6,m,0,.25,1.4,g);bx(L,.5,.6,m,0,.25,-1.4,g);
 const n=6,dx=L/n;for(const z of[1.4,-1.4]){for(let i=0;i<=n;i++)bx(.34,H-.4,.34,m,-L/2+i*dx,H/2,z,g);
  for(let i=0;i<n;i++){const a=V(-L/2+i*dx,.4,z),b=V(-L/2+(i+1)*dx,H-.4,z);if(i%2)[a.x,b.x]=[b.x,a.x];strut(a,b,.17,dk,g);}}
 for(let i=0;i<=n;i+=2){strut(V(-L/2+i*dx,.4,-1.4),V(-L/2+i*dx,.4,1.4),.14,dk,g);}
 return g;}
export function girderSlice(L=9,H=3.8,col='#4a7fb8'){const g=new THREE.Group();const m=std(col,.45,.25),sl=std('#cfcbc0',.7),fl=std('#9bb8d8',.45,.3);
 bx(L,.5,3.4,sl,0,H+.25,0,g);bx(L,H,.45,m,0,H/2,1.4,g);bx(L,H,.45,m,0,H/2,-1.4,g);bx(L,.35,3.2,fl,0,.18,0,g);
 return g;}
export function dimArrow(h:number,col='#ffd23f'){const g=new THREE.Group();const m=hot(2.2*Math.min(1,.6+ .4),2,.5);m.color.set(col).multiplyScalar(1.6);
 const shaft=cyl(.09,.09,Math.max(.1,h-1.1),m,0,0,0,g,8);const t=new THREE.Mesh(new THREE.ConeGeometry(.28,.6,16),m),b=t.clone();t.position.set(0,h/2-.3,0);b.position.set(0,-h/2+.3,0);b.rotation.z=Math.PI;g.add(t,b);g.traverse(o=>{o.layers.set(NOINK);});void shaft;return g;}

// ---------------- 1940 coupe with an open window, and Tubby ----------------
export function coupe(body='#c0392b'){const g=new THREE.Group();const m=std(body,.38,.2),tr=std('#1d1c22',.8),ch=std('#e8e4da',.3,.7),gl=std('#a9d6ea',.2,0,.1);
 // lower body, rounded fenders, cabin, hood, running boards
 bx(5.4,1.15,2.3,m,0,1.0,0,g);bx(2.3,1.2,2.1,m,-.4,2.0,0,g);bx(1.9,.14,2.2,m,-.4,2.65,0,g);
 bx(1.6,.9,2.25,m,1.9,1.35,0,g);                                       // hood
 for(const sx of[-1,1])for(const sz of[-1,1]){const w=new THREE.Group();w.position.set(sx*1.75,.62,sz*1.2);g.add(w);cyl(.62,.62,.38,tr,0,0,0,w,24).rotation.x=Math.PI/2;cyl(.36,.36,.4,ch,0,0,0,w,20).rotation.x=Math.PI/2;
  const fen=sph(.82,m,sx*1.75,.9,sz*1.17,[1.1,.62,.5],g);void fen;}
 bx(5.0,.12,.3,tr,0,.6,1.25,g);bx(5.0,.12,.3,tr,0,.6,-1.25,g);
 for(const sz of[-.55,.55])sph(.26,std('#fff6c0',.2,0,.8),2.75,1.45,sz,[.6,1,1],g);cyl(.14,.14,.08,ch,2.75,1.0,0,g);bx(.18,.7,1.9,ch,2.82,.95,0,g);
 const wsh=bx(.08,.9,1.9,gl,.58,2.0,0,g);wsh.rotation.z=-.35;
 // window openings: leave the side open so the dog's head shows
 bx(.1,.5,.1,tr,-1.4,2.0,1.06,g);bx(.1,.5,.1,tr,.55,2.0,1.06,g);
 return g;}
export class Tubby{
 root=new THREE.Group();head=new THREE.Group();jaw=new THREE.Group();earL=new THREE.Mesh();earR=new THREE.Mesh();pupils:THREE.Mesh[]=[];
 constructor(){const f=cel({color:'#2b2430',soft:.05}),f2=cel({color:'#4a3c44',soft:.05}),w=cel({color:'#ffffff',soft:.02}),pk=cel({color:'#e86a7a',soft:.04}),tn=cel({color:'#c8894c',soft:.05});
  const ball=(r:number,m:THREE.Material,x:number,y:number,z:number,s:[number,number,number],p:THREE.Object3D)=>{const me=new THREE.Mesh(new THREE.SphereGeometry(r,20,14),m);me.position.set(x,y,z);me.scale.set(...s);me.castShadow=true;p.add(me);outlined(me,.02/Math.max(...s));return me;};
  ball(.62,f,0,.5,-.2,[1,.9,1.15],this.root);for(const sx of[-.3,.3])ball(.22,f,sx,.14,.1,[1,1.2,1],this.root);     // body + paws
  this.root.add(this.head);this.head.position.set(0,1.18,.15);
  ball(.62,f,0,0,0,[1,.92,.95],this.head);ball(.34,tn,0,-.12,.5,[1,.78,1.1],this.head);ball(.12,cel({color:'#150f16',soft:.02}),0,-.02,.82,[1.2,.9,1],this.head);   // head, muzzle, nose
  for(const sx of[-1,1]){ball(.17,w,sx*.25,.2,.52,[1,1.1,.5],this.head);const p=ball(.09,cel({color:'#150f16',soft:.02}),sx*.25,.2,.62,[1,1.15,.5],this.head);this.pupils.push(p);
   const e=ball(.3,f2,sx*.62,-.02,-.02,[.42,1.7,.9],this.head);e.rotation.z=sx*.18;if(sx<0)this.earL=e;else this.earR=e;
   const b=ball(.1,f2,sx*.25,.42,.5,[1.6,.5,.7],this.head);b.rotation.z=sx*-.25;}
  this.head.add(this.jaw);this.jaw.position.set(0,-.34,.46);ball(.28,f,0,-.04,.14,[1,.4,1.2],this.jaw);ball(.14,pk,0,.04,.28,[1,.3,1.2],this.jaw);
  for(const sx of[-1,1])ball(.04,w,sx*.12,.1,.5,[1,2.5,1],this.head);
  this.root.scale.setScalar(1.1);}
 set(o:{look?:number,open?:number,lean?:number,bob?:number,ear?:number}){const {look=0,open=0,lean=0,bob=0,ear=0}=o;this.head.rotation.set(-.05+lean,look,0);this.head.position.y=1.18+bob;this.jaw.rotation.x=open*.6;this.earL.rotation.z=-.18-ear;this.earR.rotation.z=.18+ear;this.earL.rotation.x=this.earR.rotation.x=ear*.6;}
}

// ---------------- toy horse (Galloping Gertie) ----------------
export function horse(){const g=new THREE.Group();const m=cel({color:'#8a5a32',soft:.05}),d=cel({color:'#3a2418',soft:.05}),w=cel({color:'#f2e6d0',soft:.04});
 const part=(geo:THREE.BufferGeometry,mat:THREE.Material,p:number[],r:number[]=[0,0,0],par:THREE.Object3D=g)=>{const me=new THREE.Mesh(geo,mat);me.position.set(p[0],p[1],p[2]);me.rotation.set(r[0],r[1],r[2]);me.castShadow=true;par.add(me);outlined(me,.03);return me;};
 const body=new THREE.Group();g.add(body);part(new THREE.CapsuleGeometry(.62,1.5,8,16),m,[0,1.5,0],[0,0,Math.PI/2],body);
 const neck=new THREE.Group();neck.position.set(1.05,1.8,0);body.add(neck);part(new THREE.CapsuleGeometry(.32,.9,6,12),m,[.3,.45,0],[0,0,-.6],neck);part(new THREE.CapsuleGeometry(.28,.55,6,12),m,[.82,.95,0],[0,0,-1.3],neck);
 part(new THREE.ConeGeometry(.1,.3,8),d,[.55,1.25,.14],[0,0,0],neck);part(new THREE.ConeGeometry(.1,.3,8),d,[.55,1.25,-.14],[0,0,0],neck);
 for(const z of[-.1,.1])part(new THREE.SphereGeometry(.06,8,6),cel({color:'#111',soft:.02}),[.98,1.12,z*2.2],[0,0,0],neck);
 part(new THREE.CapsuleGeometry(.18,.9,4,8),d,[-1.6,1.6,0],[0,0,1.0],body);                   // tail
 part(new THREE.CapsuleGeometry(.22,.7,4,8),d,[.6,2.15,0],[0,0,-.4],neck);                    // mane
 const legs:THREE.Group[]=[];for(const [x,z] of[[.9,.35],[.9,-.35],[-.9,.35],[-.9,-.35]]){const l=new THREE.Group();l.position.set(x,1.1,z);body.add(l);part(new THREE.CapsuleGeometry(.15,.85,4,8),m,[0,-.55,0],[0,0,0],l);part(new THREE.SphereGeometry(.17,10,8),w,[0,-1.1,0],[0,0,0],l);legs.push(l);}
 return {g,body,legs,neck,gallop(t:number){const p=t*9;body.position.y=Math.abs(Math.sin(p))*.35;body.rotation.z=.08*Math.sin(p);neck.rotation.z=-.12*Math.sin(p+1);legs.forEach((l,i)=>{l.rotation.z=.9*Math.sin(p+(i<2?0:Math.PI*.7)+(i%2)*.5);});}};}

// ---------------- hard hat (parented to a bean's head) ----------------
export function hardHat(col='#ffd23f'){const t=new THREE.Group();const m=cel({color:col,soft:.05}),r=cel({color:new THREE.Color(col).multiplyScalar(.8).getStyle(),soft:.05});
 const dome=new THREE.Mesh(new THREE.SphereGeometry(.56,28,14,0,Math.PI*2,0,Math.PI/2),m);dome.scale.set(1,.82,1.04);dome.castShadow=true;t.add(dome);outlined(dome,.022);
 const brim=new THREE.Mesh(new THREE.CylinderGeometry(.62,.64,.05,32),r);brim.position.set(0,-.01,.1);brim.scale.set(1,1,1.1);t.add(brim);outlined(brim,.02);
 const ridge=new THREE.Mesh(new THREE.BoxGeometry(.12,.1,1.0),r);ridge.position.set(0,.43,0);t.add(ridge);outlined(ridge,.015);
 t.position.set(0,.34,-.02);t.rotation.set(-.1,0,0);return t;}
export function lemon(){const g=new THREE.Group();const m=cel({color:'#ffe23a',soft:.04});const s=new THREE.Mesh(new THREE.SphereGeometry(.2,18,12),m);s.scale.set(1.25,1,1);g.add(s);outlined(s,.015);const n=new THREE.Mesh(new THREE.SphereGeometry(.07,10,8),m);n.position.set(.26,0,0);g.add(n);return g;}
export function coin(){const m=std('#ffcf3a',.3,.7,.15);const c=cyl(.55,.55,.14,m,0,0,0,undefined,24);return c;}
export function moneyBag(){const g=new THREE.Group();const m=std('#c9a063',.8);sph(.9,m,0,.9,0,[1,1.05,1],g);cyl(.3,.55,.6,m,0,1.9,0,g);cyl(.4,.4,.14,std('#b03a2a',.6),0,1.55,0,g);
 const c=cv(128,128,(x,w,h)=>{fitText(x,'$',w/2,h/2,w*.9,h*.9,'#2b5a2b','#f7ecd0',900,.12);});const p=new THREE.Mesh(new THREE.PlaneGeometry(.9,.9),new THREE.MeshBasicMaterial({map:tex(c),transparent:true,toneMapped:false}));p.position.set(0,1.0,.88);p.userData.noInk=true;g.add(p);return g;}
export function pretzel(){
 const P:THREE.Vector3[]=[];for(let i=0;i<=240;i++){const t=i/240*Math.PI*2;const x=Math.sin(t)+2*Math.sin(2*t),y=Math.cos(t)-2*Math.cos(2*t);P.push(V(-x*.5,-y*.5+.25,Math.sin(3*t)*.28));}
 const curve=new THREE.CatmullRomCurve3(P,true);
 const m=new THREE.Mesh(new THREE.TubeGeometry(curve,320,.27,14,true),new THREE.MeshStandardMaterial({color:'#c9873a',roughness:.55}));m.castShadow=true;outlined(m,.03);
 const g=new THREE.Group();g.add(m);
 for(let i=0;i<70;i++){const t=i/70,pt=curve.getPoint(t);const s=new THREE.Mesh(new THREE.BoxGeometry(.09,.06,.06),std('#fff8e8',.4));s.position.copy(pt).add(V(0,.24,.1));s.rotation.set(i,i*2,i*3);g.add(s);}
 return g;}
export function snail(){const g=new THREE.Group();const b=cel({color:'#d8c28a',soft:.05}),s=cel({color:'#8a5a9a',soft:.05});
 const body=new THREE.Mesh(new THREE.CapsuleGeometry(.14,.7,6,12),b);body.rotation.z=Math.PI/2;body.position.set(0,.14,0);g.add(body);outlined(body,.012);
 const shell=new THREE.Mesh(new THREE.SphereGeometry(.28,18,14),s);shell.position.set(-.1,.4,0);shell.scale.set(1,1,.8);g.add(shell);outlined(shell,.015);
 for(const z of[-.08,.08]){const st=new THREE.Mesh(new THREE.CylinderGeometry(.015,.015,.28,6),b);st.position.set(.42,.34,z);st.rotation.z=-.35;g.add(st);const e=new THREE.Mesh(new THREE.SphereGeometry(.045,8,6),b);e.position.set(.47,.47,z);g.add(e);}
 g.scale.setScalar(1.3);return g;}
export function anemometer(){const g=new THREE.Group();cyl(.08,.08,2.2,std('#444',.5),0,1.1,0,g);const rot=new THREE.Group();rot.position.y=2.25;g.add(rot);
 for(let i=0;i<3;i++){const a=i/3*Math.PI*2;const arm=cyl(.04,.04,.9,std('#444',.5),Math.cos(a)*.45,0,Math.sin(a)*.45,rot,6);arm.rotation.set(0,0,Math.PI/2);arm.rotation.y=-a;arm.rotation.z=Math.PI/2;arm.quaternion.setFromEuler(new THREE.Euler(0,-a,Math.PI/2,'YXZ'));
  const c=sph(.22,std(['#e8432f','#ffd23f','#2f8ae6'][i],.4),Math.cos(a)*.9,0,Math.sin(a)*.9,[1,.8,1],rot);void c;}
 return {g,rot};}
export function jack(){const g=new THREE.Group();const m=std('#2f7ad0',.4,.3),mt=std('#d8dce2',.3,.9);
 bx(1.2,.3,1.2,std('#333',.6),0,.15,0,g);cyl(.42,.42,1.6,m,0,1.1,0,g,20);const piston=cyl(.2,.2,1.6,mt,0,2.6,0,g,14);bx(1.0,.25,1.0,std('#333',.6),0,3.55,0,g);
 return {g,piston,set(k:number){piston.position.y=2.3+.55*k;piston.scale.y=1;}};}
export function calendar(w=5,h=5.4){return board(w,h,()=>{},{frame:'#2a1a12',legH:2});}
export function clockFace(c:CanvasRenderingContext2D,W:number,H:number,txt:string,sub:string,bg='#16213a',fg='#ffd23f'){c.fillStyle=bg;c.fillRect(0,0,W,H);c.strokeStyle=fg;c.lineWidth=H*.035;c.strokeRect(H*.05,H*.05,W-H*.1,H-H*.1);fitText(c,txt,W/2,H*.5,W*.8,H*.52,'#ffffff','#050a18',900,.08);if(sub)fitText(c,sub,W/2,H*.86,W*.7,H*.14,fg,'#050a18',900,.1);}

// ---------------- streaks (wind lines), instanced ----------------
export function streaks(n:number,box:{x0:number,x1:number,y0:number,y1:number,z0:number,z1:number},dir:[number,number,number],len=2.4,w=.06,col='#ffffff',seed=1){
 const m=new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(1.5),transparent:true,opacity:.7,toneMapped:false,fog:false});
 const im=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),m,n);im.frustumCulled=false;im.layers.set(NOINK);
 const R=(k:number)=>{const x=Math.sin(k*127.1+seed*311.7)*43758.5453;return x-Math.floor(x);};const D=V(...dir).normalize();const mx=new THREE.Matrix4(),q=new THREE.Quaternion().setFromUnitVectors(V(1,0,0),D);
 const span=Math.abs(D.x)>.5?box.x1-box.x0:Math.abs(D.z)>.5?box.z1-box.z0:box.y1-box.y0;
 return {im,update(t:number,speed:number,on:number,scale=1){for(let i=0;i<n;i++){const ph=R(i*3+1),u=((ph+t*speed/span*(.7+.6*R(i*7)))%1+1)%1;const along=u*span;
   const p=V(box.x0+R(i*3+2)*(box.x1-box.x0),box.y0+R(i*5+3)*(box.y1-box.y0),box.z0+R(i*11+4)*(box.z1-box.z0));
   if(Math.abs(D.x)>.5)p.x=box.x0+along;else if(Math.abs(D.z)>.5)p.z=D.z>0?box.z0+along:box.z1-along;else p.y=box.y0+along;
   const fade=Math.sin(Math.PI*u),s=on*fade*scale;mx.compose(p,q,V(len*(.6+.8*R(i*13)),w*s,w*s));im.setMatrixAt(i,mx);}im.instanceMatrix.needsUpdate=true;}};}

// ---------------- arrows ----------------
export function arrow3(len:number,col='#4ad8ff',r=.18,k=2.2){const g=new THREE.Group();const m=new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(k),toneMapped:false});
 const sh=new THREE.Mesh(new THREE.CylinderGeometry(r,r,len-r*4,10),m);sh.position.y=(len-r*4)/2;const hd=new THREE.Mesh(new THREE.ConeGeometry(r*2.4,r*5,14),m);hd.position.y=len-r*2.5;g.add(sh,hd);g.traverse(o=>o.layers.set(NOINK));return g;}
export function ringArrows(R=5,n=4,col='#ffd23f'){const g=new THREE.Group();const m=new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(2),toneMapped:false});
 const tor=new THREE.Mesh(new THREE.TorusGeometry(R,.13,8,64),new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(1.2),toneMapped:false,transparent:true,opacity:.45}));tor.layers.set(NOINK);g.add(tor);
 const heads:THREE.Mesh[]=[];for(let i=0;i<n;i++){const h=new THREE.Mesh(new THREE.ConeGeometry(.55,1.3,14),m);h.layers.set(NOINK);g.add(h);heads.push(h);}
 return {g,tor,set(a:number){heads.forEach((h,i)=>{const t=a+i/n*Math.PI*2;h.position.set(Math.cos(t)*R,Math.sin(t)*R,0);h.rotation.z=t+Math.PI;});}};}

// ---------------- wind tunnel (axis along x; flow +x) ----------------
export function tunnel(L=24,Wd=10,Ht=7){const g=new THREE.Group();const fr=std('#e9eef5',.4,.3),glass=new THREE.MeshStandardMaterial({color:'#bfe6ff',transparent:true,opacity:.2,roughness:.1,side:THREE.DoubleSide,depthWrite:false});
 for(const y of[0,Ht])for(const z of[-Wd/2,Wd/2])bx(L,.34,.34,fr,0,y,z,g);for(const z of[-Wd/2,Wd/2])for(const x of[-L/2,L/2])bx(.34,Ht,.34,fr,x,Ht/2,z,g);
 for(let i=1;i<6;i++){const x=-L/2+i*L/6;for(const z of[-Wd/2,Wd/2])bx(.22,Ht,.22,fr,x,Ht/2,z,g);for(const y of[0,Ht])bx(.22,.22,Wd,fr,x,y,0,g);}
 const front=new THREE.Mesh(new THREE.PlaneGeometry(L,Ht),glass);front.position.set(0,Ht/2,Wd/2);g.add(front);const back=front.clone();back.position.z=-Wd/2;g.add(back);const top=new THREE.Mesh(new THREE.PlaneGeometry(L,Wd),glass);top.rotation.x=Math.PI/2;top.position.set(0,Ht,0);g.add(top);
 bx(L+2,.5,Wd+1.4,std('#556070',.7),0,-.25,0,g);
 // fan housing at -x end
 const fan=new THREE.Group();fan.position.set(-L/2-2.2,Ht/2,0);g.add(fan);const ring=new THREE.Mesh(new THREE.TorusGeometry(3.1,.4,12,36),std('#d4442c',.45,.3));ring.rotation.y=Math.PI/2;ring.castShadow=true;fan.add(ring);
 const rot=new THREE.Group();fan.add(rot);for(let i=0;i<5;i++){const b=new THREE.Mesh(new THREE.BoxGeometry(.18,2.9,.9),std('#f4f0e4',.5));b.position.y=1.6;const p=new THREE.Group();p.rotation.x=i/5*Math.PI*2;p.add(b);b.rotation.y=.5;rot.add(p);b.castShadow=true;}
 cyl(.7,.7,.9,std('#2b3340',.5),0,0,0,rot,20).rotation.z=Math.PI/2;
 bx(.5,Ht/2,.5,std('#2b3340',.5),-L/2-2.2,Ht/4-.2,0,g);
 return {g,fan:rot,L,Wd,Ht};}

// ---------------- small helpers ----------------
export const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
export const out3=(x:number)=>1-Math.pow(1-clamp(x),3);
