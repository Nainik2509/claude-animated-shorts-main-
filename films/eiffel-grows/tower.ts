import * as THREE from 'three';
// Procedural Eiffel Tower for "Does the Eiffel Tower grow 15 cm in summer?" (stylised, ~1:3.7 metres, 90 units tall).
// One merged lattice mesh. Per-vertex CPU deformation (so the ink pass sees the same shape): uniform stretch g, differential
// stretch on the sun-lit side gl, lean (the top moves, the base stays), plus per-vertex heat/cold colour. Pure function of the state.
export const H=90;
export const P1=15.5,P2=31,P3=75;
/** half width of the outer corner columns at height y (curved, exponential taper) */
export const hw=(y:number)=>2.6*Math.pow(Math.max(0,1-y/H),.8)+14.9*Math.exp(-y/22);
const sLeg=(y:number)=>2.4*Math.pow(Math.max(0,1-y/P2),1.2);
const aLeg=(y:number)=>hw(y)-sLeg(y);
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const sm=(a:number,b:number,x:number)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};

class Mesher{
 P:number[]=[];N:number[]=[];C:number[]=[];I:number[]=[];private c=new THREE.Color();
 strut(a:THREE.Vector3,b:THREE.Vector3,r:number,col:string,seg=6,r2=r){
  const d=b.clone().sub(a),L=d.length();if(L<1e-4)return;d.multiplyScalar(1/L);
  const t=Math.abs(d.y)<.9?V(0,1,0):V(1,0,0);const u=new THREE.Vector3().crossVectors(d,t).normalize(),v=new THREE.Vector3().crossVectors(d,u);
  this.c.set(col);const base=this.P.length/3;
  for(let e=0;e<2;e++){const p=e?b:a,rr=e?r2:r;for(let k=0;k<seg;k++){const th=k/seg*Math.PI*2,cs=Math.cos(th),sn=Math.sin(th);
   const nx=u.x*cs+v.x*sn,ny=u.y*cs+v.y*sn,nz=u.z*cs+v.z*sn;this.P.push(p.x+nx*rr,p.y+ny*rr,p.z+nz*rr);this.N.push(nx,ny,nz);this.C.push(this.c.r,this.c.g,this.c.b);}}
  for(let k=0;k<seg;k++){const k2=(k+1)%seg;const a0=base+k,a1=base+k2,b0=base+seg+k,b1=base+seg+k2;this.I.push(a0,a1,b0,a1,b1,b0);}
 }
 box(cx:number,cy:number,cz:number,w:number,h:number,d:number,col:string){
  this.c.set(col);const hx=w/2,hy=h/2,hz=d/2;const F:[number[],number[]][]=[[[1,0,0],[0,1,0]],[[-1,0,0],[0,1,0]],[[0,1,0],[1,0,0]],[[0,-1,0],[1,0,0]],[[0,0,1],[0,1,0]],[[0,0,-1],[0,1,0]]];
  for(const [n,up] of F){const base=this.P.length/3;const nn=V(...n),uu=V(...up),rr=new THREE.Vector3().crossVectors(uu,nn);
   const ext=(vv:THREE.Vector3)=>Math.abs(vv.x)*hx+Math.abs(vv.y)*hy+Math.abs(vv.z)*hz;
   for(const [su,sr] of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=V(cx,cy,cz).addScaledVector(nn,ext(nn)).addScaledVector(uu,su*ext(uu)).addScaledVector(rr,sr*ext(rr));this.P.push(p.x,p.y,p.z);this.N.push(n[0],n[1],n[2]);this.C.push(this.c.r,this.c.g,this.c.b);}
   this.I.push(base,base+1,base+2,base,base+2,base+3);}
 }
}

export type TowerState={g?:number,gl?:number,lx?:number,lz?:number,sx?:number,sz?:number,heat?:number,cold?:number};
export function makeTower(){
 const M=new Mesher();
 const IRON='#9c4f22',BRACE='#cc7f3a',ARCH='#8a4420',SAND='#ecc98a',DARK='#4a2a1c',RIV='#e8b070';
 const legs=[[-1,-1],[1,-1],[-1,1],[1,1]];
 const colAt=(lx:number,lz:number,ox:number,oz:number,y:number)=>{const s=sLeg(y),a=aLeg(y);return V(lx*a+ox*s,y,lz*a+oz*s);};
 const rc=(y:number)=>.14+.26*hw(y)/17.5;          // column radius
 const rb=(y:number)=>.07+.09*hw(y)/17.5;          // brace radius
 // ---- footings
 for(const [lx,lz] of legs)M.box(lx*aLeg(0),.7,lz*aLeg(0),2*(sLeg(0)+1.1),1.4,2*(sLeg(0)+1.1),'#d6cdb8');
 // ---- pylons (4 legs), y 0..31 : four columns each, converging into one corner column at P2
 const ys=[0,2.6,5.2,7.8,10.4,13,P1,18.6,21.7,24.8,27.9,P2];
 const OO=[[-1,-1],[1,-1],[1,1],[-1,1]];
 for(const [lx,lz] of legs){
  for(const [ox,oz] of OO){const outer=ox===lx&&oz===lz;
   for(let i=0;i<ys.length-1;i++){const y0=ys[i],y1=ys[i+1];const a=colAt(lx,lz,ox,oz,y0),b=colAt(lx,lz,ox,oz,y1);M.strut(a,b,rc((y0+y1)/2)*(outer?1.15:.85),outer?IRON:ARCH,7);
    // rivet heads on the outward-facing columns
    if(outer||(ox===lx)||(oz===lz))for(let k=0;k<3;k++){const q=a.clone().lerp(b,(k+.5)/3);M.box(q.x+ox*rc(y0)*.8,q.y,q.z+oz*rc(y0)*.8,.2,.2,.2,RIV);}}}
  const bp=[0,3.5,7,10.4,P1,22,P2];
  for(let f=0;f<4;f++){const [ax,az]=OO[f],[bx,bz]=OO[(f+1)%4];
   for(let i=0;i<bp.length-1;i++){const y0=bp[i],y1=bp[i+1];
    const a0=colAt(lx,lz,ax,az,y0),a1=colAt(lx,lz,ax,az,y1),b0=colAt(lx,lz,bx,bz,y0),b1=colAt(lx,lz,bx,bz,y1);const r=rb((y0+y1)/2);
    M.strut(a0,b1,r,BRACE,5);M.strut(b0,a1,r,BRACE,5);if(i>0)M.strut(a0,b0,r*1.1,IRON,5);}}
 }
 // ---- upper tower: four outer corner columns y P2..P3 (+ to 86), faces X-braced
 const bp2=[P1,23,P2,38.5,46,53,60,67.5,P3];
 const corner=(lx:number,lz:number,y:number)=>V(lx*hw(y),y,lz*hw(y));
 for(const [lx,lz] of legs){
  // P2..86 column in short pieces
  const yy:number[]=[];for(let y=P2;y<86;y+=4.2)yy.push(y);yy.push(86);
  for(let i=0;i<yy.length-1;i++){M.strut(corner(lx,lz,yy[i]),corner(lx,lz,yy[i+1]),rc(yy[i])*1.15,IRON,6);}
  // P1..P2 : inter-leg outer line (the pylons carry it); thin tie column
 }
 const faces:[number[],number[]][]=[[[-1,-1],[1,-1]],[[1,-1],[1,1]],[[1,1],[-1,1]],[[-1,1],[-1,-1]]];
 for(const [A,B] of faces){
  for(let i=0;i<bp2.length-1;i++){const y0=bp2[i],y1=bp2[i+1];const a0=corner(A[0],A[1],y0),a1=corner(A[0],A[1],y1),b0=corner(B[0],B[1],y0),b1=corner(B[0],B[1],y1);const r=rb((y0+y1)/2)*1.1;
   M.strut(a0,b1,r,BRACE,5);M.strut(b0,a1,r,BRACE,5);M.strut(a0,b0,r*1.15,IRON,5);
   // diamond inside each panel for extra lattice
   const m0=a0.clone().lerp(b0,.5),m1=a1.clone().lerp(b1,.5),l=a0.clone().lerp(a1,.5),rr=b0.clone().lerp(b1,.5);M.strut(l,m1,r*.6,BRACE,4);M.strut(m1,rr,r*.6,BRACE,4);M.strut(rr,m0,r*.6,BRACE,4);M.strut(m0,l,r*.6,BRACE,4);}
 }
 // ---- the big arches between the legs (on the four faces), spandrel posts up to the first platform
 const faceAt=(f:number,u:number,y:number)=>{const h=hw(y);return f===0?V(u,y,-h):f===1?V(h,y,u):f===2?V(u,y,h):V(-h,y,u);};
 for(let f=0;f<4;f++){
  for(const [xa,ya,r,c] of[[11.4,11.2,.42,ARCH],[10.0,9.6,.22,BRACE]] as [number,number,number,string][]){
   const n=20;let prev:THREE.Vector3|null=null;for(let k=0;k<=n;k++){const th=Math.PI*k/n;const p=faceAt(f,xa*Math.cos(th),ya*Math.sin(th)+.02);if(prev)M.strut(prev,p,r,c,6);prev=p;}}
  for(let u=-9;u<=9.01;u+=1.5){const ay=11.2*Math.sqrt(Math.max(0,1-(u/11.4)**2));M.strut(faceAt(f,u,ay+.1),faceAt(f,u,P1-.5),.1,BRACE,4);}
  for(const u of[-8,-4,0,4,8]){M.strut(faceAt(f,u,12.8),faceAt(f,u+3.2,P1-.5),.07,BRACE,4);}
  M.strut(faceAt(f,-11.4,12.8),faceAt(f,11.4,12.8),.12,IRON,5);
 }
 // ---- platforms
 const deck=(y:number,half:number,thick:number,par:number)=>{M.box(0,y,0,2*half,thick,2*half,SAND);
  for(const s of[-1,1]){M.box(0,y+thick/2+par/2,s*half,2*half,par,.28,'#f6e6bf');M.box(s*half,y+thick/2+par/2,0,.28,par,2*half,'#f6e6bf');}
  M.box(0,y-thick/2-.35,0,2*half-1.0,.7,2*half-1.0,DARK);};
 deck(P1,hw(P1)+1.7,.9,1.1);deck(P2,hw(P2)+1.3,.7,.9);deck(P3,hw(P3)+1.3,.5,.6);
 // third-floor lantern, roof, mast, beacon
 M.strut(V(0,P3+.3,0),V(0,P3+3.0,0),1.25,'#f6e6bf',12);
 M.strut(V(0,P3+3.0,0),V(0,P3+5.2,0),1.35,'#c0392b',12,.18);
 M.strut(V(0,P3+5.1,0),V(0,H,0),.34,DARK,6,.07);
 for(const y of[80,83,86])M.strut(V(-.55,y,0),V(.55,y,0),.08,BRACE,4);
 M.box(0,H+.35,0,.5,.5,.5,'#ff3a2a');
 // ---- finish geometry
 const geo=new THREE.BufferGeometry();const n=M.P.length/3;
 const pos=new Float32Array(M.P),nor=new Float32Array(M.N),col=new Float32Array(M.C);
 geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('normal',new THREE.BufferAttribute(nor,3));geo.setAttribute('color',new THREE.BufferAttribute(col,3));geo.setIndex(M.I);
 const mat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.5,metalness:.15,side:THREE.DoubleSide,envMapIntensity:.6});
 const mesh=new THREE.Mesh(geo,mat);mesh.castShadow=true;mesh.receiveShadow=true;mesh.frustumCulled=false;
 const g=new THREE.Group();g.add(mesh);
 const bx=Float32Array.from(pos),bcol=Float32Array.from(col);const hwv=new Float32Array(n);for(let i=0;i<n;i++)hwv[i]=Math.max(.9,hw(bx[i*3+1]));
 let S:Required<TowerState>={g:0,gl:0,lx:0,lz:0,sx:-1,sz:0,heat:0,cold:0};
 const hotC=[2.2,.5,.08],frost=[.8,.9,1.0];
 const lit=(x:number,z:number,w:number)=>sm(.1,1.0,(x*S.sx+z*S.sz)/w);
 /** deformed position of the base point (x,y,z) with the current state */
 const pt=(x:number,y:number,z:number,w=Math.max(.9,hw(y)))=>{const l=lit(x,z,w);const yy=y*(1+S.g+S.gl*l);const q=(yy/H)*(yy/H);return V(x+S.lx*q,yy,z+S.lz*q);};
 function set(st:TowerState){
  S={...S,...st};
  for(let i=0;i<n;i++){const x=bx[i*3],y=bx[i*3+1],z=bx[i*3+2],w=hwv[i];const l=lit(x,z,w);const yy=y*(1+S.g+S.gl*l);const q=(yy/H)*(yy/H);
   pos[i*3]=x+S.lx*q;pos[i*3+1]=yy;pos[i*3+2]=z+S.lz*q;
   const m=Math.min(.85,S.heat*l*1.15),c=Math.min(1,S.cold*(.3+.25*sm(0,H,y)));
   for(let k=0;k<3;k++){let v=bcol[i*3+k]*(1-m)+hotC[k]*m;v=v*(1-c)+frost[k]*c;col[i*3+k]=v;}}
  (geo.attributes.position as THREE.BufferAttribute).needsUpdate=true;(geo.attributes.color as THREE.BufferAttribute).needsUpdate=true;
 }
 set({});
 return {g,mesh,set,pt,state:()=>S,tip:()=>pt(0,H,0),hw};
}
