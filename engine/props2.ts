import * as THREE from 'three';
import {std,bx,cyl,sph,cv,tex,fitText,board,V,NOINK,clamp,smooth,frameDraw} from './tprops';
// Props for "Both Engines Died at 41,000 Feet (The Gimli Glider)". ORIGINAL twin-jet airliner (no airline livery, logos, registration or flag),
// a sailplane, a seat-map board, a glass fuel tank, a clipboard insert, scenery. Everything is built once; film.ts sets per-frame state.
// Airliner local frame: nose +x, up +y, wings along z, centre of the fuselage at the origin.
export const AR=1.9;                 // fuselage radius
export const AJGH=4.2;               // fuselage centre height above the ground on its gear
const AL0=-15,AL1=15;
const rAt=(x:number)=>x>9?AR*Math.sqrt(Math.max(0,1-((x-9)/6)**2)):x>-7?AR:AR*(.22+.78*Math.pow(clamp((x+15)/8),1.1));
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(NOINK);});return o;};
const flat=(color:string,k=1,opacity=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),toneMapped:false,transparent:opacity<1,opacity,depthWrite:opacity>=1,side:THREE.DoubleSide});

function paintFuse(body:string,stripe:string){
 return tex(cv(1024,1024,(c,w,h)=>{c.fillStyle=body;c.fillRect(0,0,w,h);
  c.fillStyle='#c4ccdb';c.fillRect(w*.16,0,w*.18,h);                       // belly
  c.fillStyle=stripe;for(const [a,b] of[[.972,.992],[.508,.528]])c.fillRect(w*a,0,w*(b-a),h*.98);
  for(const uc of[.952,.548]){for(let x=-9.6;x<=8.0;x+=.95){const v=(x+15)/30,cy=(1-v)*h,ww=w*.046,hh=h*.019;
    c.fillStyle='#1b2c5c';c.beginPath();c.roundRect(w*uc-ww/2,cy-hh/2,ww,hh,hh*.4);c.fill();c.fillStyle='rgba(255,255,255,.28)';c.fillRect(w*uc-ww*.35,cy-hh*.38,ww*.25,hh*.76);}}
 }),[1,1]);}
function wingShape(s:number){const sh=new THREE.Shape();const p:[number,number][]=[[4,.4],[-8,13.2],[-10.4,13.2],[-3.5,.4]];p.forEach(([x,y],i)=>i?sh.lineTo(x,y*s):sh.moveTo(x,y*s));sh.closePath();return sh;}
export function makeAirliner(o:{body?:string,stripe?:string,tail?:string}={}){
 const body=o.body??'#f7f3ea',stripe=o.stripe??'#1f6fd0',tailC=o.tail??'#ffb400';
 const g=new THREE.Group();
 const pts:THREE.Vector2[]=[];const N=70;for(let i=0;i<=N;i++){const x=AL0+(AL1-AL0)*i/N;pts.push(new THREE.Vector2(Math.max(.03,rAt(x)),x));}
 const fg=new THREE.LatheGeometry(pts,48);fg.rotateZ(-Math.PI/2);const map=paintFuse(body,stripe);
 const fm=new THREE.MeshStandardMaterial({map,roughness:.45,metalness:.1,emissive:new THREE.Color('#ffffff'),emissiveMap:map,emissiveIntensity:.3});
 const fus=new THREE.Mesh(fg,fm);fus.castShadow=fus.receiveShadow=true;g.add(fus);
 const silver=std('#cfd6e2',.4,.5),wingM=std('#e8ecf4',.4,.2,.12),dark=std('#12141c',.7),tailM=std(tailC,.4,.1,.1);
 // wings with dihedral
 for(const s of[1,-1]){const wg=new THREE.ExtrudeGeometry(wingShape(s),{depth:.38,bevelEnabled:true,bevelSize:.08,bevelThickness:.05,bevelSegments:1});wg.rotateX(Math.PI/2);
  const m=new THREE.Mesh(wg,wingM);m.castShadow=m.receiveShadow=true;m.position.set(0,-.9,0);m.rotation.x=-s*.07;g.add(m);
  const tip=bx(1.6,1.5,.14,tailM,-9.4,-.9+.07*13+.65,s*13.1,g);tip.rotation.z=-.15;}
 // tail fin and tail planes
 {const sh=new THREE.Shape();[[-8.6,.9],[-13.4,7.8],[-15.9,7.8],[-15.2,1.0]].forEach(([x,y],i)=>i?sh.lineTo(x,y):sh.moveTo(x,y));sh.closePath();
  const fg2=new THREE.ExtrudeGeometry(sh,{depth:.36,bevelEnabled:true,bevelSize:.06,bevelThickness:.04,bevelSegments:1});fg2.translate(0,0,-.18);const f=new THREE.Mesh(fg2,tailM);f.castShadow=true;g.add(f);
  for(const s of[1,-1]){const t=new THREE.Shape();[[-11,.3],[-14.2,5.2],[-15.7,5.2],[-14.6,.3]].forEach(([x,y],i)=>i?t.lineTo(x,y*s):t.moveTo(x,y*s));t.closePath();
   const tg=new THREE.ExtrudeGeometry(t,{depth:.24,bevelEnabled:false});tg.rotateX(Math.PI/2);const tm=new THREE.Mesh(tg,wingM);tm.position.set(0,.35,0);tm.castShadow=true;g.add(tm);}}
 // cockpit panes
 for(const s of[1,-1]){const p=bx(.95,.5,.1,dark,12.2,.8,s*1.38,g);p.rotation.y=s*.55;p.rotation.z=-.1;p.userData.noInk=true;}
 const nose=sph(.3,std('#3a3f4c',.8),15.0,0,0,[1,1,1],g);void nose;
 // engines: nacelle, lip, dark inlet, windmilling fan, exhaust cone, smoke
 const fans:THREE.Group[]=[],smokes:{g:THREE.Group,puffs:THREE.Mesh[],s:number}[]=[];
 const smM=new THREE.MeshStandardMaterial({color:'#8d8a99',roughness:.95,emissive:new THREE.Color('#6d6a7a'),emissiveIntensity:.35});
 const engines:THREE.Group[]=[];
 for(const s of[1,-1]){const z=s*5.4,y=-2.1;const e=new THREE.Group();e.position.set(1.0,y,z);g.add(e);engines.push(e);
  const n=cyl(1.0,.72,3.8,silver,0,0,0,e,28);n.rotation.z=Math.PI/2;
  bx(2.0,1.3,.3,std('#d9dee8',.5),-.4,1.25,0,e);                                        // pylon
  const lip=new THREE.Mesh(new THREE.TorusGeometry(1.0,.14,10,32),std('#eef1f7',.3,.5));lip.rotation.y=Math.PI/2;lip.position.x=1.9;lip.castShadow=true;e.add(lip);
  const inlet=new THREE.Mesh(new THREE.CircleGeometry(.98,28),dark);inlet.rotation.y=Math.PI/2;inlet.position.x=1.55;inlet.userData.noInk=true;e.add(inlet);
  const fan=new THREE.Group();fan.position.x=1.62;e.add(fan);fans.push(fan);
  for(let k=0;k<12;k++){const b=new THREE.Group();b.rotation.x=k/12*Math.PI*2;const bl=bx(.05,.78,.2,std('#c8ced8',.3,.7),0,.5,0,b);bl.rotation.x=.25;fan.add(b);}
  sph(.2,std('#e5432a',.4),0,0,0,[1.3,1,1],fan);
  const ex=cyl(.62,.34,.9,std('#59606e',.5,.6),-2.2,0,0,e,20);ex.rotation.z=Math.PI/2;
  const sg=new THREE.Group();sg.position.set(-2.8,0,0);e.add(sg);const puffs:THREE.Mesh[]=[];
  for(let k=0;k<9;k++){const m=new THREE.Mesh(new THREE.IcosahedronGeometry(1,1),smM);m.castShadow=false;m.userData.noInk=true;m.layers.set(NOINK);sg.add(m);puffs.push(m);}
  smokes.push({g:sg,puffs,s});}
 // landing gear (nose + main), collapsible nose
 const gear=new THREE.Group();g.add(gear);const wheelM=std('#22222a',.9),hub=std('#d8dde6',.3,.6);
 const nose_g=new THREE.Group();nose_g.position.set(10.2,-1.5,0);gear.add(nose_g);
 cyl(.14,.14,2.2,silver,0,-1.1,0,nose_g,10);for(const s of[-1,1]){const w=cyl(.5,.5,.3,wheelM,0,-2.2,s*.28,nose_g,20);w.rotation.x=Math.PI/2;const h=cyl(.25,.25,.34,hub,0,-2.2,s*.28,nose_g,12);h.rotation.x=Math.PI/2;}
 for(const s of[1,-1]){const mg=new THREE.Group();mg.position.set(-1.0,-1.3,s*3.0);gear.add(mg);cyl(.2,.2,2.3,silver,0,-1.15,0,mg,10);
  bx(1.8,.22,.5,silver,0,-2.3,0,mg);for(const dx of[-.6,.6])for(const dz of[-.3,.3]){const w=cyl(.7,.7,.32,wheelM,dx,-2.2,dz,mg,22);w.rotation.x=Math.PI/2;const h=cyl(.35,.35,.36,hub,dx,-2.2,dz,mg,12);h.rotation.x=Math.PI/2;}}
 gear.visible=false;
 return {g,fans,smokes,gear,nose:nose_g,engines,
  /** t seconds: windmilling fans, smoke wisps (dead engines trail grey smoke back along -x). */
  anim(t:number,smokeK=1){fans.forEach((f,i)=>{f.rotation.x=t*(2.1+.3*i);});
   for(const sm of smokes)sm.puffs.forEach((m,k)=>{const u=k/8;const sc=(.5+.4*u+.06*Math.sin(t*3+k))*smokeK;m.visible=smokeK>.02;m.scale.set(Math.max(.001,sc*1.5),Math.max(.001,sc),Math.max(.001,sc));m.position.set(-k*1.15,.12*k+.1*Math.sin(t*2.2+k*1.3+sm.s),.15*Math.sin(t*1.7+k)*u);});},
  setGear(v:boolean){gear.visible=v;},
  /** collapse 0..1: the nose wheel folds back into its well. */
  setCollapse(k:number){nose_g.rotation.z=-1.45*smooth(k);nose_g.position.y=-1.5+.35*smooth(k);}};}
export type Airliner=ReturnType<typeof makeAirliner>;

// ---------------------------------------------------------------- sailplane (long thin wings, T-tail)
export function makeSailplane(){
 const g=new THREE.Group();const white=std('#fbf9f2',.4,.1,.12),accent=std('#1f6fd0',.4,.1,.1),red=std('#ff7a1a',.4,.1,.1),dark=std('#243a66',.15,.3,.2);
 const pts:THREE.Vector2[]=[];for(let i=0;i<=24;i++){const x=-5+9.4*i/24;const r=x>2?.42*Math.sqrt(Math.max(0,1-((x-2)/2.4)**2)):x>-1?.42:.42*(.18+.82*Math.pow((x+5)/4,1.2));pts.push(new THREE.Vector2(Math.max(.03,r),x));}
 const fg=new THREE.LatheGeometry(pts,24);fg.rotateZ(-Math.PI/2);const f=new THREE.Mesh(fg,white);f.castShadow=true;g.add(f);
 const can=sph(.42,dark,1.4,.28,0,[2.2,.8,.9],g);void can;
 for(const s of[1,-1]){const sh=new THREE.Shape();[[.4,0],[-.1,8],[-.55,8],[-.7,0]].forEach(([x,y],i)=>i?sh.lineTo(x,y*s):sh.moveTo(x,y*s));sh.closePath();
  const wg=new THREE.ExtrudeGeometry(sh,{depth:.12,bevelEnabled:false});wg.rotateX(Math.PI/2);const m=new THREE.Mesh(wg,white);m.position.set(.3,.25,0);m.rotation.x=-s*.05;m.castShadow=true;g.add(m);
  bx(.7,.16,.7,accent,-.2,.2,s*7.6,g);
  const st=new THREE.Shape();[[-4.4,0],[-5.1,1.6],[-5.5,1.6],[-5.3,0]].forEach(([x,y],i)=>i?st.lineTo(x,y*s):st.moveTo(x,y*s));st.closePath();
  const sg=new THREE.ExtrudeGeometry(st,{depth:.08,bevelEnabled:false});sg.rotateX(Math.PI/2);const sm=new THREE.Mesh(sg,white);sm.position.set(0,1.75,0);g.add(sm);}
 {const fn=new THREE.Shape();[[-4.0,0],[-5.3,1.9],[-5.8,1.9],[-5.3,0]].forEach(([x,y],i)=>i?fn.lineTo(x,y):fn.moveTo(x,y));fn.closePath();
  const fgm=new THREE.ExtrudeGeometry(fn,{depth:.14,bevelEnabled:false});fgm.translate(0,0,-.07);const m=new THREE.Mesh(fgm,red);m.position.y=.1;g.add(m);}
 const w=cyl(.2,.2,.1,std('#22222a',.9),.3,-.4,0,g,12);w.rotation.x=Math.PI/2;
 return g;}

// ---------------------------------------------------------------- seat map: 69 little people
const PAL=['#e5432a','#1f6fd0','#ffb400','#17b3a6','#8a4fd8','#ff7ab0','#43b84a'];
export function seatMap(){
 const b=board(4.6,6.0,()=>{},{frame:'#2a1a12',px:1024});let cur=-1;
 const draw=(n:number)=>(c:CanvasRenderingContext2D,W:number,H:number)=>{c.fillStyle='#14224a';c.fillRect(0,0,W,H);c.strokeStyle='#ffd23f';c.lineWidth=H*.012;c.strokeRect(H*.02,H*.02,W-H*.04,H-H*.04);
  fitText(c,'ON BOARD',W*.31,H*.095,W*.5,H*.1,'#ffffff','#050a18',900,.1);fitText(c,String(n),W*.8,H*.1,W*.3,H*.17,'#ffd23f','#050a18',900,.1);
  const cols=7,rows=10,gx=W/(cols+.4),gy=(H*.8)/rows;let k=0;
  for(let r=0;r<rows;r++)for(let q=0;q<cols;q++){k++;if(k>n||k>69)continue;const cx=W*.08+W*.84*(q+.5)/cols,cy=H*.2+gy*(r+.5),rr=gy*.2;
   c.fillStyle=PAL[(q*3+r*5)%PAL.length];c.beginPath();c.ellipse(cx,cy+rr*1.35,rr*1.25,rr*.85,0,Math.PI,0);c.fill();
   c.fillStyle='#fff4e0';c.strokeStyle='#1a1224';c.lineWidth=rr*.16;c.beginPath();c.arc(cx,cy,rr,0,7);c.fill();c.stroke();
   c.fillStyle='#1a1224';for(const d of[-1,1]){c.beginPath();c.arc(cx+d*rr*.38,cy-rr*.1,rr*.13,0,7);c.fill();}
   c.beginPath();c.arc(cx,cy+rr*.2,rr*.4,.15*Math.PI,.85*Math.PI);c.lineWidth=rr*.14;c.stroke();}};
 return {g:b.g,set(n:number){n=Math.max(0,Math.min(69,Math.round(n)));if(n===cur)return;cur=n;b.redraw(draw(n));}};}

// ---------------------------------------------------------------- glass fuel tank with an amber level
export function fuelTank(){
 const g=new THREE.Group();const TX=4.2,TY=6.4,TZ=3.0;const steel=std('#4a5568',.5,.5);
 bx(TX+1.2,.6,TZ+1.2,std('#2b3d6e',.8),0,-.3,0,g);
 for(const sx of[-1,1])for(const sz of[-1,1])bx(.3,TY+.3,.3,steel,sx*TX/2,TY/2,sz*TZ/2,g);
 for(const y of[.15,TY]){for(const sz of[-1,1])bx(TX+.3,.28,.28,steel,0,y,sz*TZ/2,g);for(const sx of[-1,1])bx(.28,.28,TZ+.3,steel,sx*TX/2,y,0,g);}
 const gl=new THREE.MeshStandardMaterial({color:'#bfe6ff',transparent:true,opacity:.12,roughness:.05,depthWrite:false,side:THREE.DoubleSide});
 for(const [w,h,x,z,ry] of[[TX,TY,0,TZ/2,0],[TX,TY,0,-TZ/2,0],[TZ,TY,TX/2,0,Math.PI/2],[TZ,TY,-TX/2,0,Math.PI/2]] as number[][]){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),gl);m.position.set(x,TY/2,z);m.rotation.y=ry;m.layers.set(NOINK);g.add(m);}
 const liq=new THREE.Mesh(new THREE.BoxGeometry(TX-.2,1,TZ-.2),flat('#ff9a1f',1.25,.88));liq.layers.set(NOINK);liq.renderOrder=5;g.add(liq);
 const top=new THREE.Mesh(new THREE.PlaneGeometry(TX-.2,TZ-.2),flat('#ffd070',1.4,.95));top.rotation.x=-Math.PI/2;top.layers.set(NOINK);top.renderOrder=6;g.add(top);
 // scale ticks (front) every 25 %
 for(let i=0;i<=4;i++){const t=bx(.9,.1,.1,std(i===4?'#ff3a2a':'#ffffff',.5,0,.3),-TX/2-.55,TY*i/4,TZ/2+.05,g);void t;}
 // red 'needed' ring at the top edge
 const ol=new THREE.Group();ol.position.y=TY+.02;g.add(ol);const rm=flat('#ff3a2a',1.7);for(const sz of[-1,1]){const m=new THREE.Mesh(new THREE.BoxGeometry(TX+.5,.16,.16),rm);m.position.set(0,0,sz*TZ/2);m.layers.set(NOINK);ol.add(m);}for(const sx of[-1,1]){const m=new THREE.Mesh(new THREE.BoxGeometry(.16,.16,TZ+.5),rm);m.position.set(sx*TX/2,0,0);m.layers.set(NOINK);ol.add(m);}
 return {g,TY,TX,TZ,outline:ol,setLevel(k:number){const h=Math.max(.02,TY*k);liq.scale.y=h;liq.position.y=h/2;top.position.y=h;liq.visible=top.visible=k>.01;}};}

// ---------------------------------------------------------------- scenery
const rr=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
export function grassTex(rep:[number,number]=[1,1]){return tex(cv(512,512,(c,w,h)=>{c.fillStyle='#4a9a3c';c.fillRect(0,0,w,h);for(let i=0;i<70;i++){const x=rr(i)*w,y=rr(i+9)*h,r=26+rr(i+3)*70;c.fillStyle=['#58aa42','#3f9034','#62ba48','#7fb445'][i%4];c.globalAlpha=.55;c.beginPath();c.ellipse(x,y,r*1.4,r*.8,rr(i+5)*3,0,7);c.fill();}c.globalAlpha=1;}),rep);}
export function fieldsTex(rep:[number,number]=[1,1]){return tex(cv(1024,1024,(c,w,h)=>{c.fillStyle='#5fb04a';c.fillRect(0,0,w,h);const cols=['#5fb04a','#8fc24d','#e8c84a','#4a9a42','#a8c85a','#d9a53c','#3f8a45'];for(let gy=0;gy<8;gy++)for(let gx=0;gx<8;gx++){c.fillStyle=cols[Math.floor(rr(gx*8+gy)*cols.length)];c.fillRect(gx*128+3,gy*128+3,122,122);c.strokeStyle='rgba(0,0,0,.08)';for(let k=0;k<8;k++){c.beginPath();c.moveTo(gx*128+3,gy*128+3+k*16);c.lineTo(gx*128+125,gy*128+3+k*16);c.stroke();}}
 for(let i=0;i<4;i++){c.fillStyle='#3fa6d8';c.beginPath();c.ellipse(rr(i+40)*w,rr(i+50)*h,60+rr(i)*90,34+rr(i+2)*50,rr(i)*3,0,7);c.fill();}}),rep);}
export function asphaltTex(){return tex(cv(512,512,(c,w,h)=>{c.fillStyle='#5e6270';c.fillRect(0,0,w,h);for(let i=0;i<500;i++){c.fillStyle=rr(i)>.5?'rgba(255,255,255,.05)':'rgba(0,0,0,.08)';c.fillRect(rr(i+1)*w,rr(i+2)*h,3,3);}}),[1,1]);}
export function cloud(seed:number,s=1){const g=new THREE.Group();const m=std('#ffffff',.95,0,.42);const n=5+Math.floor(rr(seed)*3);
 for(let i=0;i<n;i++){const k=sph(1,m,(i-n/2)*1.3*s+rr(seed+i)*.8,rr(seed+i+3)*.8*s,rr(seed+i+6)*s,[1.8*s,(.9+rr(seed+i+9)*.5)*s,1.2*s],g);k.castShadow=false;k.receiveShadow=false;k.userData.noInk=true;k.layers.set(NOINK);}
 return g;}
export function skyDome(){const c=cv(16,512,(x,w,h)=>{const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,'#0f4fc2');g.addColorStop(.38,'#2f86e8');g.addColorStop(.62,'#8ec8f6');g.addColorStop(.8,'#cfe9ff');g.addColorStop(.86,'#ffe6c8');g.addColorStop(1,'#9ad0a0');x.fillStyle=g;x.fillRect(0,0,w,h);});
 const m=new THREE.Mesh(new THREE.SphereGeometry(300,24,32),new THREE.MeshBasicMaterial({map:tex(c),side:THREE.BackSide,toneMapped:false,depthWrite:false,fog:false}));m.userData.noInk=true;m.layers.set(NOINK);m.renderOrder=-10;return m;}
export function camper(col:string){const g=new THREE.Group();bx(5.2,2.6,2.6,std(col,.5),0,1.8,0,g);bx(1.8,1.8,2.5,std('#e9e2d4',.5),2.0,1.4,0,g);bx(.12,.8,1.2,std('#243a66',.2),2.62,2.1,0,g);for(const dx of[-1.5,1.5])for(const s of[-1,1]){const w=cyl(.55,.55,.3,std('#22222a',.9),dx,.55,s*1.3,g,18);w.rotation.x=Math.PI/2;}bx(2.2,.7,.1,std('#243a66',.2),-.4,2.4,1.32,g);return g;}
export function tent(col:string){const g=new THREE.Group();const m=new THREE.Mesh(new THREE.ConeGeometry(2.2,2.6,4),std(col,.7));m.rotation.y=Math.PI/4;m.position.y=1.3;m.castShadow=true;g.add(m);return g;}
export {frameDraw};
