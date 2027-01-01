import * as THREE from 'three';
import {box,cyl,lathe,col,std,add,paint,rnd} from '../../engine/world';
import {cel,outlined} from '../../engine/character';
import {board,bigText,hdr,setNoInk,flare} from '../../engine/sunprops';
// Procedural props for "Samosa Origins" (Doodle Story Tales). Every update takes frame-derived values (pure functions).
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
const sm=(x:number)=>{x=clamp(x);return x*x*(3-2*x);};
const tex=(cv:HTMLCanvasElement,rx=1,ry=1)=>{const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);return t;};
const cvs=(w:number,h:number,fn:(c:CanvasRenderingContext2D,w:number,h:number)=>void)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d')!,w,h);return c;};
const INK='#20142a';

// ------------------------------------------------------------------ samosa
const samosaTex=(()=>{let t:THREE.CanvasTexture|null=null;return ()=>t||(t=tex(cvs(256,256,(c,w,h)=>{c.fillStyle='#e0962f';c.fillRect(0,0,w,h);
 for(let i=0;i<90;i++){c.fillStyle=`rgba(${rnd(i)>.5?'255,214,120':'150,80,18'},${.25+.3*rnd(i+4)})`;c.beginPath();c.ellipse(rnd(i+1)*w,rnd(i*3+2)*h,6+rnd(i+9)*20,4+rnd(i+7)*12,rnd(i)*3,0,7);c.fill();}
 for(let i=0;i<40;i++){c.fillStyle='rgba(110,52,10,.55)';c.beginPath();c.arc(rnd(i*5+3)*w,rnd(i*7+1)*h,2+rnd(i)*4,0,7);c.fill();}}),1,1));})();
const faceTex=(()=>{let t:THREE.CanvasTexture|null=null;return ()=>t||(t=tex(cvs(256,320,(c,w,h)=>{c.fillStyle='#d79a3c';c.fillRect(0,0,w,h);c.fillStyle='#f4dca0';c.fillRect(18,18,w-36,h-36);c.fillStyle='#f2b83a';c.fillRect(40,40,w-80,h-80);
 for(let i=0;i<46;i++){c.fillStyle=['#e89a1c','#f6d060','#c8741a','#6aa83a','#e8452a'][i%5];c.beginPath();c.arc(50+rnd(i)*(w-100),50+rnd(i*3+1)*(h-100),3+rnd(i+4)*7,0,7);c.fill();}}),1,1));})();
function roundedPoly(pts:number[][],rad:number[]){const sh=new THREE.Shape();const n=pts.length;
 for(let i=0;i<n;i++){const p=pts[i],a=pts[(i+n-1)%n],b=pts[(i+1)%n],r=rad[i];const sa=[p[0]+(a[0]-p[0])*r,p[1]+(a[1]-p[1])*r],ea=[p[0]+(b[0]-p[0])*r,p[1]+(b[1]-p[1])*r];
  if(i===0)sh.moveTo(sa[0],sa[1]);else sh.lineTo(sa[0],sa[1]);if(r>0)sh.quadraticCurveTo(p[0],p[1],ea[0],ea[1]);else sh.lineTo(p[0],p[1]);}
 sh.closePath();return sh;}
/** A samosa built from two halves (left/right of a vertical cut). hinge groups rotate about the outer vertical edge.
 *  s = base width. Crisp triangle with a crimped ridge down each slanted edge. */
export function samosa(s=1,o:{golden?:string}={}){
 const g=new THREE.Group(),D=.52*s,mat=std({map:samosaTex(),roughness:.55,envMapIntensity:.7,color:o.golden||'#ffffff'});
 const ridgeMat=std({color:'#c27a20',roughness:.6});
 const pivots:THREE.Group[]=[],faces:THREE.Mesh[]=[];
 for(const side of[-1,1]){
  const ox=.5*s;// outer base corner x (in half-local, cut edge at x=0)
  const pts=side<0?[[0,.6*s],[-ox,-.32*s],[0,-.32*s]]:[[0,.6*s],[0,-.32*s],[ox,-.32*s]];
  const rad=side<0?[.12,.2,0]:[.12,0,.2];
  const sh=roundedPoly(pts,rad);
  const geo=new THREE.ExtrudeGeometry(sh,{depth:D*1.05,bevelEnabled:true,bevelThickness:.12*s,bevelSize:.07*s,bevelSegments:4,curveSegments:8});geo.translate(0,0,-D*.525);
  const m=new THREE.Mesh(geo,mat);m.castShadow=true;m.receiveShadow=true;
  // crimped ridge along the slanted outer edge
  const a=V(0,.6*s,0),b=V(side*ox,-.32*s,0),dir=b.clone().sub(a),len=dir.length();dir.normalize();
  const nx=V(dir.y*-1,dir.x,0).normalize();if(nx.x*side<0)nx.multiplyScalar(-1);
  const nb=Math.round(len/(.075*s));
  for(let i=1;i<nb;i++){const p=a.clone().addScaledVector(dir,len*i/nb).addScaledVector(nx,.08*s);
   const bd=new THREE.Mesh(new THREE.SphereGeometry(.04*s,10,8),ridgeMat);bd.scale.set(1.2,1.2,2.0);bd.position.copy(p);bd.rotation.z=Math.atan2(dir.y,dir.x);bd.castShadow=true;m.add(bd);}
  // cut face (inner), faces the other half
  const DT=D*1.05+.24*s;const fg=new THREE.PlaneGeometry(DT*.92,.97*s);const fm=new THREE.Mesh(fg,std({map:faceTex(),roughness:.7}));
  fm.rotation.y=side<0?Math.PI/2:-Math.PI/2;fm.position.set(side<0?.07*s+.003:-.07*s-.003,.14*s,0);m.add(fm);faces.push(fm);
  const pv=new THREE.Group();pv.position.set(side*ox,0,0);m.position.x=-side*ox+side*.07*s;pv.add(m);g.add(pv);pivots.push(pv);
 }
 g.userData.ox=.5*s;
 return {g,L:pivots[0],R:pivots[1],faces,s,D,open(k:number,spread=1){pivots[0].rotation.y=-k*1.55;pivots[1].rotation.y=k*1.55;pivots[0].position.x=-.5*s-k*.35*s*spread;pivots[1].position.x=.5*s+k*.35*s*spread;}};
}

// ------------------------------------------------------------------ potato
const potatoTex=(()=>{let t:THREE.CanvasTexture|null=null;return ()=>t||(t=tex(cvs(256,256,(c,w,h)=>{c.fillStyle='#b27a40';c.fillRect(0,0,w,h);
 for(let i=0;i<70;i++){c.fillStyle=`rgba(${rnd(i)>.5?'110,66,28':'214,162,92'},${.25+.3*rnd(i+3)})`;c.beginPath();c.ellipse(rnd(i+1)*w,rnd(i*3+2)*h,10+rnd(i+9)*26,6+rnd(i+7)*14,rnd(i)*3,0,7);c.fill();}
 for(let i=0;i<46;i++){c.fillStyle='rgba(70,40,16,.7)';c.beginPath();c.arc(rnd(i*5+3)*w,rnd(i*7+1)*h,1.5+rnd(i)*3.5,0,7);c.fill();}
 for(let i=0;i<9;i++){const x=rnd(i*11+4)*w,y=h*.2+rnd(i*13+5)*h*.6;c.fillStyle='#4a2a10';c.beginPath();c.ellipse(x,y,9,5,.4,0,7);c.fill();c.strokeStyle='#8a5a2a';c.lineWidth=3;c.beginPath();c.ellipse(x,y,14,9,.4,0,7);c.stroke();}}),1,1));})();
export function potato(r=.5,glow=false){
 const g=new THREE.Group();const geo=new THREE.IcosahedronGeometry(r,4);const p=geo.attributes.position;
 for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=1+.17*Math.sin(x*5+1)*Math.cos(z*4)+.12*Math.sin(y*7+2)+.07*Math.sin(x*11+z*9);p.setXYZ(i,x*k*1.28,y*k*.9,z*k);}
 geo.computeVertexNormals();
 const m=std({map:potatoTex(),color:'#ffffff',roughness:.75,emissive:new THREE.Color(glow?'#ff9a20':'#000000'),emissiveIntensity:glow?.28:0});
 const me=new THREE.Mesh(geo,m);me.castShadow=true;g.add(me);outlined(me,.05/ r*r);
 for(let i=0;i<7;i++){const e=new THREE.Mesh(new THREE.SphereGeometry(r*.1,8,6),col('#3a200c',.9));const a=i*1.5+.3,y=Math.sin(i*2.3)*.55;const rr=Math.sqrt(1-y*y);e.scale.set(1.2,.8,1);e.position.set(Math.cos(a)*r*1.25*rr*.98,y*r*.86,Math.sin(a)*r*rr*.98);g.add(e);}
 return {g,mat:m};
}
export function questionBadge(size=1.8){const b=board(size,size*1.2,{frame:INK});b.draw((c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);c.strokeStyle='#fff3c0';c.lineWidth=h*.02;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);bigText(c,'?',w/2,h*.55,h*.86,'#20142a','#fff3c0');});return b.g;}

// ------------------------------------------------------------------ jalebi (spiral tube, drawn progressively)
export function jalebi(r=.6,tube=.1){
 const N=160,R=10,turns=2.3;const pts:THREE.Vector3[]=[];
 for(let i=0;i<=N;i++){const t=i/N,a=t*Math.PI*2*turns+.4,rad=r*(.1+.9*Math.pow(t,.8));pts.push(V(Math.cos(a)*rad,.03*r*Math.sin(t*38)+.01,Math.sin(a)*rad));}
 const curve=new THREE.CatmullRomCurve3(pts);const geo=new THREE.TubeGeometry(curve,N,tube*r,R,false);
 const mat=std({color:'#f28a10',roughness:.22,metalness:.05,envMapIntensity:1.4,emissive:new THREE.Color('#d85a00'),emissiveIntensity:.35});
 const me=new THREE.Mesh(geo,mat);me.castShadow=true;const g=new THREE.Group();g.add(me);
 const total=geo.index!.count;
 return {g,mesh:me,mat,setP(p:number){geo.setDrawRange(0,Math.floor(total*clamp(p)/6)*6);me.visible=p>0.001;},tip(p:number){const t=clamp(p);return curve.getPoint(t).multiplyScalar(g.scale.x).applyEuler(g.rotation).add(g.position);},curve};
}

// ------------------------------------------------------------------ chai things
export function chaiGlass(h=.7){
 const g=new THREE.Group();const gm=new THREE.MeshPhysicalMaterial({color:'#e4f6ff',transparent:true,opacity:.34,roughness:.06,clearcoat:1,side:THREE.DoubleSide,depthWrite:false});
 const glass=lathe(g,0,0,0,[[h*.3,0],[h*.34,h*.02],[h*.42,h*.55],[h*.46,h]],gm);glass.castShadow=false;
 const liq=std({color:'#c8863a',roughness:.35,emissive:new THREE.Color('#6a3208'),emissiveIntensity:.35});
 const tea=lathe(g,0,.02*h,0,[[0,0],[h*.29,0],[h*.4,h*.5],[h*.42,h*.84],[0,h*.84]],liq);tea.castShadow=false;
 const rim=new THREE.Mesh(new THREE.TorusGeometry(h*.46,h*.016,6,24),std({color:'#f4fbff',roughness:.2}));rim.rotation.x=Math.PI/2;rim.position.y=h;g.add(rim);
 return {g,h,top:()=>g.localToWorld(V(0,h*.9,0)),setTea:(k:number)=>{tea.visible=k>.02;tea.scale.y=clamp(k)||.01;}};
}
export function cup(h=.5,color='#e8d2a6'){// clay kulhad
 const g=new THREE.Group();const m=std({color,roughness:.8});
 lathe(g,0,0,0,[[h*.26,0],[h*.38,h*.4],[h*.46,h],[h*.42,h]],m).material.side=THREE.DoubleSide;
 const tm=std({color:'#c8863a',roughness:.35,emissive:new THREE.Color('#6a3208'),emissiveIntensity:.35});
 const t=new THREE.Mesh(new THREE.CircleGeometry(h*.42,20),tm);t.rotation.x=-Math.PI/2;t.position.y=h*.88;g.add(t);
 return {g,h,tea:t};
}
export function chaiPan(r=.9){
 const g=new THREE.Group();const steel=std({color:'#cfd6e0',roughness:.28,metalness:.85,envMapIntensity:1.2,side:THREE.DoubleSide});
 lathe(g,0,0,0,[[.001,0],[r*.85,0],[r*.98,r*.08],[r*1.0,r*.9],[r*.96,r*.92]],steel);
 const rim=new THREE.Mesh(new THREE.TorusGeometry(r*.98,r*.05,8,32),steel);rim.rotation.x=Math.PI/2;rim.position.y=r*.9;rim.castShadow=true;g.add(rim);
 const hd=cyl(g,r*1.45,r*.78,0,r*.055,r*1.1,col('#2a2230',.5));hd.rotation.z=Math.PI/2;
 const liqMat=new THREE.MeshStandardMaterial({color:'#ffffff',roughness:.3,emissiveIntensity:.3});
 const cv=cvs(256,256,()=>{});const liqTex=new THREE.CanvasTexture(cv);liqTex.colorSpace=THREE.SRGBColorSpace;liqMat.map=liqTex;
 const liq=new THREE.Mesh(new THREE.CircleGeometry(r*.93,40),liqMat);liq.rotation.x=-Math.PI/2;liq.position.y=r*.72;liq.receiveShadow=true;g.add(liq);
 const draw=(k:number,spin:number)=>{// k: 0 milk-white/water -> 1 rich tea; swirl rotates
  const c=cv.getContext('2d')!;const w=256;c.fillStyle='#eadfc8';c.fillRect(0,0,w,w);const tea=new THREE.Color('#9a5a22').lerp(new THREE.Color('#c88838'),.3),mix=new THREE.Color('#eadfc8').lerp(tea,clamp(k));
  c.fillStyle='#'+mix.getHexString();c.fillRect(0,0,w,w);c.save();c.translate(128,128);c.rotate(spin);c.lineCap='round';
  for(let a=0;a<3;a++){c.rotate(Math.PI*2/3);c.strokeStyle=`rgba(255,244,220,${.55*clamp(k*1.2)*(1-clamp((k-.8)*3))+.28})`;c.lineWidth=22;c.beginPath();for(let i=0;i<=40;i++){const t=i/40,ang=t*5,rad=14+t*100;c.lineTo(Math.cos(ang)*rad,Math.sin(ang)*rad);}c.stroke();}
  c.restore();liqTex.needsUpdate=true;};
 return {g,r,liq,draw,top:V(0,r*.72,0)};
}
export function jug(r=.42,color='#f4f4ee'){
 const g=new THREE.Group();const m=std({color,roughness:.35,metalness:.1});
 lathe(g,0,0,0,[[.001,0],[r*.8,0],[r,r*.15],[r*.95,r*1.5],[r*.7,r*1.9],[r*.62,r*2.05]],m).material.side=THREE.DoubleSide;
 const band=lathe(g,0,r*.8,0,[[r*.99,0],[r*1.0,r*.28],[r*.99,r*.28]],std({color:'#2a7ad8',roughness:.5}));void band;
 const lip=new THREE.Mesh(new THREE.ConeGeometry(r*.32,r*.5,8),m);lip.position.set(r*.78,r*1.95,0);lip.rotation.z=-Math.PI/2+.5;g.add(lip);
 const hd=new THREE.Mesh(new THREE.TorusGeometry(r*.55,r*.09,8,18,Math.PI*1.2),m);hd.position.set(-r*.95,r*1.2,0);hd.rotation.z=Math.PI/2+.3;g.add(hd);
 return {g,lip:V(r*1.0,r*2.0,0),r};
}
export function sugarCube(s=.26){const m=box(new THREE.Group(),0,0,0,s,s,s,std({color:'#fffdf4',roughness:.8}));return m;}
export function flameSet(r=.7){
 const g=new THREE.Group();const fl:THREE.Mesh[]=[];
 for(let i=0;i<7;i++){const a=i/7*Math.PI*2,m=new THREE.Mesh(new THREE.ConeGeometry(r*.14,r*.5,8),new THREE.MeshBasicMaterial({color:hdr(i%2?'#ffb02e':'#ff6a1a',1.8),toneMapped:false,fog:false}));m.position.set(Math.cos(a)*r*.55,r*.25,Math.sin(a)*r*.55);setNoInk(m);g.add(m);fl.push(m);}
 return {g,update(f:number,on=1){fl.forEach((m,i)=>{const s=on*(.8+.35*Math.sin(f*.7+i*2.1)+.15*Math.sin(f*1.3+i));m.scale.set(1,Math.max(.001,s),1);m.visible=on>.01;});}};
}
export function stove(r=1.0){const g=new THREE.Group();cyl(g,0,.5,0,r,1.0,col('#8a3a24',.8),r*1.1);cyl(g,0,1.02,0,r*.98,.08,col('#2a2230',.6));const fl=flameSet(r*.9);fl.g.position.y=1.0;g.add(fl.g);return {g,fl};}

// ------------------------------------------------------------------ knife, tray, plates, stands
export function knife(len=1.5){
 const g=new THREE.Group();const blade=std({color:'#e4e9f0',metalness:.9,roughness:.2,envMapIntensity:1.4});
 box(g,0,0,.3+len*.5,.05,len*.1,len,blade);box(g,0,-len*.04,.3+len,.05,len*.03,.18,blade);
 box(g,0,0,0,.16,.2,.62,col('#6a3a1c',.7));box(g,0,0,.32,.1,.28,.06,col('#c9a24a',.4,0) as any);
 return g;
}
export function plate(r=.5,color='#fff5e0',rim='#e8432f'){const g=new THREE.Group();lathe(g,0,0,0,[[.001,0],[r*.7,0],[r,r*.1],[r*.96,r*.12],[r*.6,r*.04],[.001,r*.04]],std({color,roughness:.4,side:THREE.DoubleSide}));const rg=new THREE.Mesh(new THREE.TorusGeometry(r*.98,r*.025,6,32),col(rim,.5));rg.rotation.x=Math.PI/2;rg.position.y=r*.11;g.add(rg);return g;}
export function standDisc(color='#e8432f',trim='#ffd23f'){const g=new THREE.Group();const base=col('#2b2347',.5),tr=std({color:trim,roughness:.3,metalness:.4});
 lathe(g,0,0,0,[[.001,0],[1.0,0],[1.05,.08],[.7,.16],[.4,.34],[.36,.55],[.8,.68],[.84,.76],[.001,.76]],std({color,roughness:.4}));
 const ring=new THREE.Mesh(new THREE.TorusGeometry(.84,.04,8,36),tr);ring.rotation.x=Math.PI/2;ring.position.y=.75;g.add(ring);return g;}
export function numeralDisc(n:number,color:string,size=.9){const c=cvs(256,256,(x,w,h)=>{x.fillStyle='#fff6df';x.beginPath();x.arc(w/2,h/2,w*.47,0,7);x.fill();x.lineWidth=w*.07;x.strokeStyle=color;x.stroke();bigText(x,String(n),w/2,h*.54,h*.7,color,'#fff6df');});
 const m=new THREE.Mesh(new THREE.CircleGeometry(size/2,32),new THREE.MeshBasicMaterial({map:tex(c),transparent:true,toneMapped:false,fog:false}));setNoInk(m);return m;}
export function garland(len=8,n=34,sag=.7){const g=new THREE.Group();const cols=['#ff9a1a','#ffc21a','#ff7a10','#f2b01e'];
 for(let i=0;i<n;i++){const t=i/(n-1),x=-len/2+len*t,y=-sag*4*t*(1-t);const m=new THREE.Mesh(new THREE.SphereGeometry(.2,10,8),col(cols[i%4],.6));m.scale.set(1,1,.8);m.position.set(x,y,0);m.castShadow=true;g.add(m);outlined(m,.05);}
 return g;}
export function wovenTex(c1='#b88a4a',c2='#8a6228'){return tex(cvs(256,256,(c,w,h)=>{c.fillStyle=c1;c.fillRect(0,0,w,h);c.strokeStyle=c2;c.lineWidth=8;for(let i=0;i<w;i+=22){c.beginPath();c.moveTo(i,0);c.lineTo(i,h);c.stroke();}for(let j=0;j<h;j+=22){c.beginPath();c.moveTo(0,j+(j%44?11:0));c.lineTo(w,j+(j%44?11:0));c.stroke();}}),2,1);}
export function basket(r=.6,withSamosas=true,s=.42){
 const g=new THREE.Group();const m=std({map:wovenTex(),roughness:.9,side:THREE.DoubleSide});
 lathe(g,0,0,0,[[.001,0],[r*.75,0],[r*1.0,r*.55],[r*1.05,r*.85]],m);
 const rim=new THREE.Mesh(new THREE.TorusGeometry(r*1.04,r*.07,8,28),std({color:'#7a5420',roughness:.8}));rim.rotation.x=Math.PI/2;rim.position.y=r*.86;g.add(rim);
 const items:ReturnType<typeof samosa>[]=[];
 if(withSamosas){const pos=[[0,0,.0,0],[.34,0,.1,.5],[-.34,0,.05,-.4],[.12,.28,-.1,.2],[-.16,.3,.1,-.2],[0,.55,0,.1]];
  for(const [x,y,z,ry] of pos){const sa=samosa(s);sa.g.position.set(x*r*1.3,r*.78+y*r,z*r);sa.g.rotation.y=ry;sa.g.rotation.z=(x*.5);g.add(sa.g);items.push(sa);}}
 return {g,items,r};
}
// ------------------------------------------------------------------ sacks, crates, pier
export function sack(r=.7,color='#c9a566'){
 const g=new THREE.Group();const m=std({map:wovenTex(color,'#a98040'),roughness:.95,side:THREE.DoubleSide});
 const me=lathe(g,0,0,0,[[.001,0],[r*.7,0],[r*1.0,r*.3],[r*1.02,r*.8],[r*.8,r*1.25],[r*.4,r*1.5],[r*.34,r*1.65],[r*.55,r*1.85],[r*.3,r*1.8]],m);me.castShadow=true;outlined(me,.03);
 const tie=new THREE.Mesh(new THREE.TorusGeometry(r*.36,r*.07,6,16),col('#6a4a20',.8));tie.rotation.x=Math.PI/2;tie.position.y=r*1.55;g.add(tie);
 const p1=potato(r*.22);p1.g.position.set(r*.12,r*1.78,r*.05);g.add(p1.g);
 return g;
}
export function pier(len=16,w=5,h=1.2){
 const g=new THREE.Group();const wood=std({map:tex(cvs(256,256,(c,W,H)=>{c.fillStyle='#a8743c';c.fillRect(0,0,W,H);c.strokeStyle='#5a3a1c';c.lineWidth=5;for(let i=0;i<W;i+=64){c.beginPath();c.moveTo(i,0);c.lineTo(i,H);c.stroke();}for(let i=0;i<30;i++){c.strokeStyle='rgba(60,30,10,.25)';c.lineWidth=2;const x=rnd(i)*W;c.beginPath();c.moveTo(x,0);c.lineTo(x+rnd(i+2)*10,H);c.stroke();}}),len/4,w/4),roughness:.85});
 box(g,0,h,0,len,.3,w,wood);
 for(let i=0;i<=6;i++)for(const s of[-1,1])cyl(g,-len/2+.4+i*(len-.8)/6,h/2-.5,s*(w/2-.2),.25,h+1.2,col('#6a4a2a',.8));
 for(const s of[-1,1])for(const x of[-len/2+.5,len/2-.5])cyl(g,x,h+.5,s*(w/2-.3),.2,.7,col('#3a2a1c',.7));
 return g;
}
export function crate(s=.9,color='#b07a3a'){const g=new THREE.Group();const m=col(color,.8);box(g,0,s/2,0,s,s,s,m);for(const y of[.12*s,.88*s])box(g,0,y,0,s*1.03,.1*s,s*1.03,col('#6a4420',.8));return g;}
// ------------------------------------------------------------------ camel
export function camel(color='#d8a860'){
 const g=new THREE.Group();const fur=cel({color,soft:.14}),dark=cel({color:'#8a5a2a',soft:.12}),belly=cel({color:'#f0d8a0',soft:.14});
 const mk=(geo:THREE.BufferGeometry,mat:THREE.Material,p:number[],s:number[]=[1,1,1],w=.03)=>{const m=new THREE.Mesh(geo,mat);m.position.set(p[0],p[1],p[2]);m.scale.set(s[0],s[1],s[2]);m.castShadow=true;if(w)outlined(m,w/Math.max(...s));g.add(m);return m;};
 const body=new THREE.Group();body.position.y=2.35;g.add(body);
 const mkb=(geo:THREE.BufferGeometry,mat:THREE.Material,p:number[],s:number[]=[1,1,1],w=.03,parent:THREE.Object3D=body)=>{const m=new THREE.Mesh(geo,mat);m.position.set(p[0],p[1],p[2]);m.scale.set(s[0],s[1],s[2]);m.castShadow=true;if(w)outlined(m,w/Math.max(...s));parent.add(m);return m;};
 const sph=new THREE.SphereGeometry(1,24,18);
 mkb(sph,fur,[0,0,0],[1.55,.78,.78]);mkb(sph,belly,[.1,-.35,0],[1.2,.5,.62],.0);
 const hump=mkb(sph,fur,[-.1,.78,0],[.52,.66,.5]);void hump;
 // neck + head
 const neckC=new THREE.CatmullRomCurve3([V(1.2,.25,0),V(1.7,.65,0),V(2.0,1.0,0),V(2.2,1.2,0)]);
 const neck=new THREE.Mesh(new THREE.TubeGeometry(neckC,14,.3,12),fur);neck.castShadow=true;outlined(neck,.03);body.add(neck);
 const head=new THREE.Group();head.position.set(2.32,1.25,0);head.rotation.z=-.5;body.add(head);
 mkb(sph,fur,[0,0,0],[.5,.3,.3],.03,head);mkb(sph,dark,[.5,-.06,0],[.28,.2,.22],.03,head);
 for(const z of[-1,1]){mkb(sph,dark,[-.28,.26,z*.2],[.1,.2,.07],.02,head);mkb(sph,col('#101010',1),[.18,.1,z*.24],[.05,.05,.05],0,head);}
 // tail
 mkb(new THREE.CylinderGeometry(.05,.09,.9,8),dark,[-1.6,-.1,0],[1,1,1],.02).rotation.z=.5;
 // legs: pivot at hip, thigh+shin
 const legs:THREE.Group[]=[];
 for(const [x,z,ph] of [[.95,-.4,0],[.95,.4,Math.PI],[-.95,-.4,Math.PI],[-.95,.4,0]] as number[][]){
  const hip=new THREE.Group();hip.position.set(x,-.45,z);body.add(hip);hip.userData.ph=ph;
  const cylG=new THREE.CylinderGeometry(.24,.18,1.0,12);
  mkb(cylG,fur,[0,-.5,0],[1,1,1],.025,hip);
  const knee=new THREE.Group();knee.position.set(0,-1.0,0);hip.add(knee);
  mkb(new THREE.CylinderGeometry(.18,.14,1.0,12),fur,[0,-.5,0],[1,1,1],.025,knee);
  mkb(sph,dark,[.08,-1.0,0],[.32,.15,.26],.025,knee);
  legs.push(hip);}
 // blanket
 const blanket=mkb(new THREE.BoxGeometry(1.1,.08,1.2),std({color:'#d8324a',roughness:.8}),[.2,.78,0],[1,1,1],.0);blanket.rotation.z=0;
 for(const z of[-1,1]){const side=mkb(new THREE.BoxGeometry(1.0,.7,.08),std({color:'#d8324a',roughness:.8}),[.25,.38,z*.72],[1,1,1],.0);side.rotation.x=z*.1;
  const st=mkb(new THREE.BoxGeometry(1.0,.09,.09),std({color:'#ffd23f',roughness:.6}),[.25,.35,z*.78],[1,1,1],0);void st;}
 const saddleTop=V(0,.9,0);void saddleTop;
 return {g,body,head,legs,
  setWalk(ph:number,amp=1,bob=1){legs.forEach(l=>{const a=Math.sin(ph+l.userData.ph);l.rotation.z=a*.5*amp;(l.children[1] as THREE.Group).rotation.z=Math.max(0,-Math.sin(ph+l.userData.ph+.8))*.7*amp;});
   body.position.y=2.35+Math.abs(Math.sin(ph))*.06*bob;body.rotation.z=Math.sin(ph*2)*.012*bob;head.rotation.z=-.5+Math.sin(ph*2+1)*.07*bob;},
  basketAt(side:number){return g.localToWorld(V(.1,2.35+.1,side*1.0));},
  nose(){return g.localToWorld(V(2.8,2.35+1.1,0));}};
}
// ------------------------------------------------------------------ city gate + dunes + adobe
export function adobeTex(c1='#e0a26a'){return tex(cvs(256,256,(c,w,h)=>{c.fillStyle=c1;c.fillRect(0,0,w,h);for(let i=0;i<70;i++){c.fillStyle=`rgba(${rnd(i)>.5?'120,60,20':'255,225,170'},${.1+.15*rnd(i+3)})`;c.beginPath();c.ellipse(rnd(i+1)*w,rnd(i*3+2)*h,14+rnd(i+5)*30,8+rnd(i+7)*16,rnd(i)*3,0,7);c.fill();}}),3,2);}
export function cityGate(w=14,h=11,archW=5.2){
 const g=new THREE.Group();const m=std({map:adobeTex(),roughness:.9});
 const sh=new THREE.Shape();sh.moveTo(-w/2,0);sh.lineTo(w/2,0);sh.lineTo(w/2,h);sh.lineTo(-w/2,h);sh.closePath();
 const hole=new THREE.Path();const aw=archW/2,ah=h*.52;hole.moveTo(-aw,0);hole.lineTo(-aw,ah);hole.absarc(0,ah,aw,Math.PI,0,true);hole.lineTo(aw,0);hole.closePath();sh.holes.push(hole);
 const geo=new THREE.ExtrudeGeometry(sh,{depth:2.2,bevelEnabled:true,bevelThickness:.12,bevelSize:.1,bevelSegments:2,curveSegments:20});geo.translate(0,0,-1.1);
 const me=new THREE.Mesh(geo,m);me.castShadow=me.receiveShadow=true;g.add(me);
 for(let i=0;i<7;i++){box(g,-w/2+.9+i*(w-1.8)/6,h+.45,0,1.2,.9,2.3,m);}
 const tr=new THREE.Mesh(new THREE.TorusGeometry(aw+.12,.16,8,28,Math.PI),col('#ffd23f',.5));tr.position.set(0,ah,1.15);g.add(tr);
 for(const s of[-1,1]){const dome=new THREE.Mesh(new THREE.SphereGeometry(1.5,16,10,0,Math.PI*2,0,Math.PI/2),col('#2a9d8f',.5));dome.position.set(s*(w/2-1.4),h+.9,0);dome.castShadow=true;g.add(dome);outlined(dome,.04);}
 return g;
}
export function dune(w=30,h=5,d=18,color='#f0c476'){const m=new THREE.Mesh(new THREE.SphereGeometry(1,40,20,0,Math.PI*2,0,Math.PI/2),cel({color,soft:.18}));m.scale.set(w/2,h,d/2);m.receiveShadow=true;m.castShadow=false;return m;}
// ------------------------------------------------------------------ book
export function cookbook(W=3.2,H=4.2,T=.5){
 const g=new THREE.Group();const coverTex=tex(cvs(512,672,(c,w,h)=>{c.fillStyle='#7a2020';c.fillRect(0,0,w,h);
  for(let i=0;i<260;i++){c.fillStyle=`rgba(${rnd(i)>.5?'40,8,8':'160,70,50'},.13)`;c.fillRect(rnd(i+1)*w,rnd(i*3)*h,3+rnd(i)*14,2);}
  c.strokeStyle='#f0c050';c.lineWidth=14;c.strokeRect(26,26,w-52,h-52);c.lineWidth=5;c.strokeRect(50,50,w-100,h-100);
  for(const [x,y] of [[70,70],[w-70,70],[70,h-70],[w-70,h-70]]){c.fillStyle='#f0c050';c.beginPath();c.arc(x,y,20,0,7);c.fill();}
  bigText(c,'10th',w/2,h*.3,h*.2,'#ffd870','#3a0c0c');bigText(c,'CENTURY',w/2,h*.46,h*.1,'#ffd870','#3a0c0c');
  c.strokeStyle='#ffd870';c.lineWidth=18;c.lineCap='round';c.beginPath();for(let i=0;i<=80;i++){const t=i/80,a=t*Math.PI*5,r=18+t*98;const x=w/2+Math.cos(a)*r,y=h*.7+Math.sin(a)*r*.9;if(i)c.lineTo(x,y);else c.moveTo(x,y);}c.stroke();}));
 const leather=std({map:coverTex,roughness:.6});const edge=col('#4a1010',.7);
 box(g,0,0,-T/2,W,H,.12,edge);box(g,0,0,-T/2+.1,W-.12,H-.12,T*.8,col('#f2e2b8',.9));
 const hinge=new THREE.Group();hinge.position.set(-W/2,0,T/2);g.add(hinge);
 const front=new THREE.Mesh(new THREE.BoxGeometry(W,H,.12),[edge,edge,edge,edge,leather,edge]);front.position.set(W/2,0,0);front.castShadow=true;hinge.add(front);outlined(front,.02);
 const pageTex=tex(cvs(512,672,(c,w,h)=>{c.fillStyle='#f2e0b0';c.fillRect(0,0,w,h);c.strokeStyle='#b8862a';c.lineWidth=10;c.strokeRect(30,30,w-60,h-60);c.strokeStyle='#c8421e';c.lineWidth=22;c.lineCap='round';c.beginPath();for(let i=0;i<=90;i++){const t=i/90,a=t*Math.PI*5.2,r=14+t*120;const x=w/2+Math.cos(a)*r,y=h*.45+Math.sin(a)*r*.9;if(i)c.lineTo(x,y);else c.moveTo(x,y);}c.stroke();
  c.fillStyle='#e8c070';for(let i=0;i<9;i++){c.fillRect(70,h*.8+ (i%3)*0,0,0);}
  c.strokeStyle='#8a6a30';c.lineWidth=8;for(let i=0;i<5;i++){c.beginPath();c.moveTo(80,h*.78+i*26);c.lineTo(w-80-(i%2)*80,h*.78+i*26);c.stroke();}}));
 const page=new THREE.Mesh(new THREE.PlaneGeometry(W-.3,H-.3),new THREE.MeshBasicMaterial({map:pageTex,toneMapped:false}));page.position.set(0,0,T/2-.02);setNoInk(page);g.add(page);
 const pageL=new THREE.Mesh(new THREE.PlaneGeometry(W-.3,H-.3),std({color:'#f2e0b0',roughness:.9}));pageL.position.set(-W/2-.15,0,.0);hinge.add(pageL);pageL.visible=false;
 return {g,hinge,front,page,W,H,T,open(k:number){hinge.rotation.y=-k*Math.PI*.96;}};
}
// full-frame 2D insert: old cookbook page with a big swirl and "10th CENTURY"
export function drawBookInsert(c:CanvasRenderingContext2D,W:number,H:number,t:number,dur:number){
 const u=W/1080;const k=sm(t/.32),wob=Math.sin(t*3)*.01;
 c.save();c.fillStyle='#2a1810';c.fillRect(0,0,W,H);
 const g=c.createRadialGradient(W/2,H*.4,W*.1,W/2,H*.4,W*.9);g.addColorStop(0,'#6a3a20');g.addColorStop(1,'#1c0e08');c.fillStyle=g;c.fillRect(0,0,W,H);
 c.translate(W/2,H*.42);c.rotate(wob);const sc=.9+.1*clamp(t/dur);c.scale(sc*(.15+.85*k),sc);
 const pw=W*.86,ph=H*.66;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=40*u;c.shadowOffsetY=18*u;
 c.fillStyle='#f4e2b4';c.beginPath();(c as any).roundRect(-pw/2,-ph/2,pw,ph,36*u);c.fill();c.shadowColor='transparent';
 c.strokeStyle='#b7852a';c.lineWidth=14*u;c.strokeRect(-pw/2+36*u,-ph/2+36*u,pw-72*u,ph-72*u);c.lineWidth=5*u;c.strokeRect(-pw/2+60*u,-ph/2+60*u,pw-120*u,ph-120*u);
 for(const [x,y] of [[-1,-1],[1,-1],[-1,1],[1,1]]){c.fillStyle='#c8421e';c.beginPath();c.arc(x*(pw/2-60*u),y*(ph/2-60*u),22*u,0,7);c.fill();}
 c.fillStyle='#b7852a';for(let i=0;i<14;i++){c.beginPath();c.arc(-pw/2+110*u+i*(pw-220*u)/13,-ph/2+96*u,7*u,0,7);c.fill();c.beginPath();c.arc(-pw/2+110*u+i*(pw-220*u)/13,ph/2-96*u,7*u,0,7);c.fill();}
 bigText(c,'10th',0,-ph*.25,ph*.24,'#c8421e','#fff6dc');bigText(c,'CENTURY',0,-ph*.07,ph*.105,'#3a1a10','#fff6dc');
 // swirl draws itself, then lifts off the page and turns into a glossy golden jalebi
 const p=clamp((t-.28)/.8),L=sm(clamp((t-1.0)/.55)),G=sm(clamp((t-1.15)/.5));const N=120;const cy=ph*.24-L*ph*.085,cs=1+.14*L;
 const path=(dy:number,rs:number)=>{c.beginPath();let first=true;for(let i=0;i<=N*p;i++){const q=i/N,a=q*Math.PI*5.2,r=(20+q*210)*u*rs;const x=Math.cos(a)*r,y=cy+dy+Math.sin(a)*r*.86;if(first){c.moveTo(x,y);first=false;}else c.lineTo(x,y);}};
 c.lineCap='round';c.lineJoin='round';
 if(L>0){c.strokeStyle=`rgba(60,30,10,${.3*L})`;c.lineWidth=46*u;path(ph*.085*L+8*u,1);c.stroke();}
 const col1=G>0?'#f29a12':'#e8751a';c.strokeStyle='#8a3a08';c.lineWidth=(44+10*G)*u*cs;path(0,cs);c.stroke();
 const gr=c.createLinearGradient(-pw*.3,cy-200*u,pw*.3,cy+200*u);gr.addColorStop(0,'#ffc03a');gr.addColorStop(.5,col1);gr.addColorStop(1,'#d8600a');c.strokeStyle=gr;c.lineWidth=(36+10*G)*u*cs;path(0,cs);c.stroke();
 c.strokeStyle=`rgba(255,246,200,${.35+.4*G})`;c.lineWidth=10*u;path(-9*u,cs);c.stroke();
 if(G>.2){for(let i=0;i<6;i++){const a=i*1.05+t*1.5,rr=(150+60*(i%3))*u,x=Math.cos(a)*rr*1.2,y=cy+Math.sin(a)*rr*.8,sz=(10+8*Math.abs(Math.sin(t*6+i)))*u*G;c.fillStyle='#fffbe0';c.beginPath();c.moveTo(x,y-sz*2);c.lineTo(x+sz*.6,y-sz*.6);c.lineTo(x+sz*2,y);c.lineTo(x+sz*.6,y+sz*.6);c.lineTo(x,y+sz*2);c.lineTo(x-sz*.6,y+sz*.6);c.lineTo(x-sz*2,y);c.lineTo(x-sz*.6,y-sz*.6);c.closePath();c.fill();}}
 c.restore();
}
// ------------------------------------------------------------------ posters, tea cart
export function posterTex(kind:number){
 return cvs(768,1056,(c,w,h)=>{const pal=[['#f2c14e','#d8324a','#fff6e0'],['#2a9d8f','#ffd23f','#fff6e0'],['#e8751a','#2a1a5a','#fff6e0']][kind%3];
  c.fillStyle=pal[0];c.fillRect(0,0,w,h);c.save();c.translate(w/2,h*.46);for(let i=0;i<20;i++){c.rotate(Math.PI/10);c.fillStyle=i%2?'rgba(255,255,255,.18)':'rgba(255,255,255,.04)';c.beginPath();c.moveTo(0,0);c.lineTo(-60,-h);c.lineTo(60,-h);c.fill();}c.restore();
  c.strokeStyle=pal[1];c.lineWidth=26;c.strokeRect(24,24,w-48,h-48);
  // big cup + steam
  c.fillStyle=pal[2];c.strokeStyle=INK;c.lineWidth=14;c.beginPath();c.moveTo(w*.26,h*.46);c.lineTo(w*.74,h*.46);c.quadraticCurveTo(w*.72,h*.7,w*.5,h*.72);c.quadraticCurveTo(w*.28,h*.7,w*.26,h*.46);c.fill();c.stroke();
  c.beginPath();c.arc(w*.77,h*.54,w*.09,-Math.PI/2,Math.PI/2);c.stroke();
  c.fillStyle=pal[1];c.beginPath();c.ellipse(w*.5,h*.46,w*.24,h*.022,0,0,7);c.fill();c.stroke();
  c.strokeStyle=pal[1];c.lineWidth=28;c.lineCap='round';for(const x of[.38,.5,.62]){c.beginPath();c.moveTo(w*x,h*.4);c.bezierCurveTo(w*(x-.1),h*.32,w*(x+.1),h*.26,w*x,h*.17);c.stroke();}
  c.fillStyle=pal[1];c.beginPath();c.ellipse(w*.5,h*.86,w*.3,h*.04,0,0,7);c.fill();
 });
}
export function teaCart(){
 const g=new THREE.Group();const wood=std({map:wovenTex('#b0743a','#7a4a22'),roughness:.85});
 box(g,0,1.55,0,5.4,1.5,2.6,wood);box(g,0,.9,0,5.0,.2,2.4,col('#6a4420',.8));
 for(const s of[-1,1]){const w=new THREE.Group();w.position.set(s*2.2,.9,1.4);const t=new THREE.Mesh(new THREE.TorusGeometry(.8,.12,8,24),col('#3a2a1c',.7));w.add(t);for(let i=0;i<4;i++){const sp=box(w,0,0,0,.1,1.5,.1,col('#3a2a1c'));sp.rotation.z=i*Math.PI/4;}g.add(w);const w2=w.clone();w2.position.z=-1.4;g.add(w2);}
 // striped canopy
 const strip=std({map:tex(cvs(128,16,(c,w,h)=>{for(let i=0;i<8;i++){c.fillStyle=i%2?'#fff6e0':'#e8432f';c.fillRect(i*16,0,16,h);}}),1,1),roughness:.8,side:THREE.DoubleSide});
 const can=new THREE.Mesh(new THREE.BoxGeometry(6.2,.12,3.8),strip);can.position.set(0,4.9,0);can.rotation.x=.12;can.castShadow=true;g.add(can);outlined(can,.02);
 for(const x of[-2.8,2.8])for(const z of[-1.2,1.2])cyl(g,x,3.3,z,.09,3.4,col('#6a4420',.7));
 const sign=board(3.6,1.1,{frame:INK});sign.draw((c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);bigText(c,'FREE',w*.5,h*.54,h*.82,'#e8321e','#fff6df');});sign.g.position.set(0,2.4,1.45);g.add(sign.g);
 return {g,counterY:2.3};
}
export function bigKettle(r=.7){const g=new THREE.Group();const m=std({color:'#d8dde6',roughness:.25,metalness:.85,envMapIntensity:1.3});
 lathe(g,0,0,0,[[.001,0],[r*.9,0],[r*1.0,r*.25],[r*.85,r*1.0],[r*.5,r*1.2],[r*.3,r*1.3],[.001,r*1.32]],m);
 const sp=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(r*.85,r*.4,0),V(r*1.3,r*.9,0),V(r*1.55,r*1.3,0)]),10,r*.1,8),m);g.add(sp);
 const hd=new THREE.Mesh(new THREE.TorusGeometry(r*.8,r*.07,8,20,Math.PI),col('#2a2230',.6));hd.position.y=r*1.2;g.add(hd);return g;}
// ------------------------------------------------------------------ sunset sky
export function sunsetDome(){
 const W=2048,H=1024,cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d')!;
 const g=c.createLinearGradient(0,0,0,H/2);g.addColorStop(0,'#3a3fa8');g.addColorStop(.35,'#9a4fb4');g.addColorStop(.6,'#f0627a');g.addColorStop(.82,'#ff9a4a');g.addColorStop(1,'#ffd27a');c.fillStyle=g;c.fillRect(0,0,W,H/2);
 const g2=c.createLinearGradient(0,H/2,0,H);g2.addColorStop(0,'#ffd27a');g2.addColorStop(1,'#ff9a4a');c.fillStyle=g2;c.fillRect(0,H/2,W,H/2);
 // sun at the horizon, azimuth to +x (u=0.5 faces -x? we place it at u=.75)
 const sx=W*.72,sy=H*.5-18;const gl=c.createRadialGradient(sx,sy,10,sx,sy,520);gl.addColorStop(0,'rgba(255,250,210,1)');gl.addColorStop(.18,'rgba(255,214,120,.85)');gl.addColorStop(.5,'rgba(255,140,80,.3)');gl.addColorStop(1,'rgba(255,120,80,0)');c.fillStyle=gl;c.fillRect(sx-560,sy-560,1120,1120);
 c.fillStyle='#fff6c0';c.beginPath();c.arc(sx,sy,64,0,7);c.fill();
 const cloud=(x:number,y:number,s:number,a:string,b:string)=>{const bl=[[0,0,1],[.9,.1,.8],[-.9,.15,.78],[1.7,.28,.55],[-1.7,.3,.5]];for(const [dx,dy,k] of bl){c.fillStyle=b;c.beginPath();c.ellipse(x+dx*s,y+dy*s+s*.1,s*k*.62*1.3,s*k*.3,0,0,7);c.fill();}for(const [dx,dy,k] of bl){c.fillStyle=a;c.beginPath();c.ellipse(x+dx*s,y+dy*s,s*k*.6*1.3,s*k*.28,0,0,7);c.fill();}};
 for(let i=0;i<22;i++){const x=rnd(i)*W,y=200+rnd(i*3+1)*230;cloud(x,y,36+rnd(i*5)*50,'#ffb89a','#c4506a');}
 const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;
 const mesh=new THREE.Mesh(new THREE.SphereGeometry(250,48,32),new THREE.MeshBasicMaterial({map:t,side:THREE.BackSide,fog:false,depthWrite:false,toneMapped:false}));mesh.renderOrder=-10;mesh.frustumCulled=false;setNoInk(mesh);
 return {mesh,sunDir:()=>{const th=Math.PI*(H*.5-18)/H,u=.72;const ph=u*2*Math.PI;return V(-Math.cos(ph)*Math.sin(th),Math.cos(th),Math.sin(ph)*Math.sin(th));}};
}
export {flare};

// ------------------------------------------------------------------ steam wisps (soft curly planes, pure function of f)
const wispTex=(()=>{let t:THREE.CanvasTexture|null=null;return ()=>t||(t=tex(cvs(128,256,(c,w,h)=>{c.lineCap='round';for(const [lw,a] of [[34,.18],[20,.3],[9,.55]] as number[][]){c.strokeStyle=`rgba(255,255,255,${a})`;c.lineWidth=lw;c.beginPath();for(let i=0;i<=40;i++){const q=i/40;const x=w/2+Math.sin(q*Math.PI*2.2)*w*.22*(.4+q),y=h*(1-q*.92)-8;if(i)c.lineTo(x,y);else c.moveTo(x,y);}c.stroke();}}),1,1));})();
export function steam(n=3,h=2.2,w=.9,startF=0){
 const g=new THREE.Group();const ws:THREE.Mesh[]=[];
 for(let i=0;i<n;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:wispTex(),transparent:true,depthWrite:false,toneMapped:false,fog:false,opacity:0}));m.position.x=(i-(n-1)/2)*w*.55;setNoInk(m);g.add(m);ws.push(m);}
 return {g,update(f:number,on=1){ws.forEach((m,i)=>{const per=56,u=(((f-startF+i*per/n)%per)+per)%per/per;m.position.y=h*.5+u*h*.5;m.scale.set(.8+.5*u,.7+.5*u,1);(m.material as THREE.MeshBasicMaterial).opacity=on*Math.sin(Math.PI*u)**1.2*.75;m.rotation.z=Math.sin(f*.05+i)*.08;m.visible=on>.01;});}};
}
