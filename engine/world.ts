import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
// Painted, ink-lined world. Textures carry hand-made wear and seams; InkPass draws the geometry lines.
export const rnd=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
export function paint(w:number,h:number,draw:(c:CanvasRenderingContext2D)=>void,rx=1,ry=1){const v=document.createElement('canvas');v.width=w;v.height=h;draw(v.getContext('2d')!);const t=new THREE.CanvasTexture(v);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=16;return t;}
export const blotch=(c:CanvasRenderingContext2D,w:number,h:number,n:number,col:string,r=60,seed=1)=>{c.fillStyle=col;for(let i=0;i<n;i++){c.beginPath();c.ellipse(rnd(i+seed)*w,rnd(i*3+seed)*h,r*(.4+rnd(i*7+seed)),r*.5*(.4+rnd(i*5+seed)),rnd(i)*3,0,7);c.fill();}};
export const std=(o:THREE.MeshStandardMaterialParameters)=>new THREE.MeshStandardMaterial({roughness:.7,envMapIntensity:.5,...o});
export const col=(c:string,r=.7)=>std({color:c,roughness:r});
export const glow=(c:string,i=2.5)=>new THREE.MeshStandardMaterial({color:'#000',emissive:c,emissiveIntensity:i});
export function add(g:THREE.Object3D,geo:THREE.BufferGeometry,m:THREE.Material,x=0,y=0,z=0,shadow=true){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=shadow;o.receiveShadow=true;g.add(o);return o;}
export const box=(g:THREE.Object3D,x:number,y:number,z:number,w:number,h:number,d:number,m:THREE.Material)=>add(g,new RoundedBoxGeometry(w,h,d,2,Math.min(.03,w*.2,h*.2,d*.2)),m,x,y,z);
export const cyl=(g:THREE.Object3D,x:number,y:number,z:number,r:number,h:number,m:THREE.Material,r2=r,n=24)=>add(g,new THREE.CylinderGeometry(r,r2,h,n),m,x,y,z);
export const lathe=(g:THREE.Object3D,x:number,y:number,z:number,p:number[][],m:THREE.Material,n=28)=>add(g,new THREE.LatheGeometry(p.map(q=>new THREE.Vector2(q[0],q[1])),n),m,x,y,z);

export const brass=std({color:'#e0a93a',metalness:.75,roughness:.32});
const mahogany=()=>std({map:paint(512,512,c=>{c.fillStyle='#5c2416';c.fillRect(0,0,512,512);for(let i=0;i<90;i++){c.strokeStyle=`rgba(${rnd(i)>.5?'40,12,8':'176,86,44'},.28)`;c.lineWidth=1+rnd(i)*3;const x=rnd(i+3)*512;c.beginPath();c.moveTo(x,0);for(let y=0;y<=512;y+=32)c.lineTo(x+Math.sin(y*.02+i)*8,y);c.stroke();}}),roughness:.42});
function floorTex(){return paint(1024,1024,c=>{const n=4,s=1024/n;for(let i=0;i<n;i++)for(let j=0;j<n;j++){c.fillStyle=(i+j)%2?'#0f8a86':'#fbe7bd';c.fillRect(i*s,j*s,s,s);}
 blotch(c,1024,1024,70,'rgba(50,25,20,.05)',90,4);blotch(c,1024,1024,50,'rgba(255,255,255,.05)',70,9);
 c.strokeStyle='#27141f';c.lineWidth=5;for(let i=0;i<=n;i++){c.beginPath();c.moveTo(i*s,0);c.lineTo(i*s,1024);c.moveTo(0,i*s);c.lineTo(1024,i*s);c.stroke();}},4,4);}
function wallTex(){return paint(512,512,c=>{c.fillStyle='#d98f22';c.fillRect(0,0,512,512);blotch(c,512,512,40,'rgba(255,214,120,.12)',80,2);
 for(let y=0;y<4;y++)for(let x=0;x<4;x++){const px=x*128+(y%2)*64+32,py=y*128+64;c.fillStyle='rgba(172,84,18,.62)';c.save();c.translate(px,py);for(let k=0;k<4;k++){c.rotate(Math.PI/2);c.beginPath();c.ellipse(0,-24,9,23,0,0,7);c.fill();}c.beginPath();c.arc(0,0,8,0,7);c.fill();c.restore();}},5,2);}
function tuftTex(){return paint(256,256,c=>{c.fillStyle='#c81f2e';c.fillRect(0,0,256,256);c.strokeStyle='rgba(84,6,20,.8)';c.lineWidth=5;for(let i=-4;i<8;i++){c.beginPath();c.moveTo(i*64,0);c.lineTo(i*64+256,256);c.moveTo(i*64+256,0);c.lineTo(i*64,256);c.stroke();}c.fillStyle='#f0b84a';for(let i=0;i<5;i++)for(let j=0;j<5;j++){c.beginPath();c.arc(i*64,j*64,6,0,7);c.fill();}},2,1);}
function skyline(){return paint(1024,1024,c=>{const g=c.createLinearGradient(0,0,0,1024);g.addColorStop(0,'#0f1460');g.addColorStop(.42,'#2c34b0');g.addColorStop(.68,'#8a3fb8');g.addColorStop(.86,'#f06a8a');g.addColorStop(1,'#ffb36a');c.fillStyle=g;c.fillRect(0,0,1024,1024);
 for(let i=0;i<60;i++){c.fillStyle='rgba(255,255,255,.7)';c.fillRect(rnd(i)*1024,rnd(i*2)*380,2,2);}
 const m=c.createRadialGradient(760,190,10,760,190,170);m.addColorStop(0,'rgba(255,244,210,1)');m.addColorStop(.28,'rgba(255,236,190,.95)');m.addColorStop(.32,'rgba(255,220,170,.28)');m.addColorStop(1,'rgba(255,200,170,0)');c.fillStyle=m;c.fillRect(540,0,484,420);
 c.fillStyle='rgba(255,190,200,.16)';for(let i=0;i<5;i++){c.beginPath();c.ellipse(120+i*210,300+(i%2)*80,190,26,0,0,7);c.fill();}
 for(let layer=0;layer<3;layer++){const col=['#3a3f9c','#2a2c7c','#191a58'][layer];for(let i=0;i<(layer===2?9:13);i++){const w=(70+rnd(i+layer*9)*90)*(1+layer*.35),x=i*(layer===2?124:84)-40+rnd(i)*26,h=(300+layer*-60)+rnd(i*3+layer)*(420-layer*90);c.fillStyle=col;c.fillRect(x,1024-h,w,h);c.fillRect(x+w*.28,1024-h-44,w*.44,46);c.fillRect(x+w*.47,1024-h-92,w*.06,50);c.strokeStyle='#0a0a34';c.lineWidth=2.5;c.strokeRect(x,1024-h,w,h);
  for(let yy=1024-h+16;yy<1012;yy+=26)for(let xx=x+10;xx<x+w-16;xx+=22)if(rnd(xx*.31+yy*.7)>.74){c.fillStyle=rnd(xx+yy)>.25?'#ffc76a':'#8fe8ff';c.globalAlpha=.55+layer*.2;c.fillRect(xx,yy,11,15);c.globalAlpha=1;}}}});}
function board(){return paint(512,640,c=>{c.fillStyle='#143a34';c.fillRect(0,0,512,640);blotch(c,512,640,30,'rgba(255,255,255,.03)',80,3);c.fillStyle='#fdf3d8';c.textAlign='center';c.font='bold 58px Georgia';c.fillText("TODAY'S",256,92);c.fillText('SPECIALS',256,158);c.font='40px Georgia';c.textAlign='left';[['Sirloin','$1.25'],['Pot Roast','.85'],['Apple Pie','.20'],['Coffee','.05']].forEach(([a,b],i)=>{c.fillText(a,44,270+i*82);c.textAlign='right';c.fillText(b,470,270+i*82);c.textAlign='left';});c.strokeStyle='#f2c14e';c.lineWidth=5;c.strokeRect(18,18,476,604);});}
function pic(i:number){return paint(256,320,c=>{const p=[['#1e6fd6','#ffcf4a'],['#d8324a','#fff1cf'],['#15927f','#ffb347']][i%3];c.fillStyle=p[0];c.fillRect(0,0,256,320);c.fillStyle=p[1];c.beginPath();c.arc(128,130,70,0,7);c.fill();c.fillStyle='#20142a';c.fillRect(0,240,256,80);for(let k=0;k<5;k++)c.fillRect(20+k*46,190-rnd(k+i)*70,30,130);});}

export function table(g:THREE.Group,x:number,z:number,r=1.12,cloth='#fffaf0',h=1.46){
 const t=new THREE.Group();t.position.set(x,0,z);g.add(t);
 const geo=new THREE.CylinderGeometry(r,r*1.05,.34,48,5,true);const p=geo.getAttribute('position');for(let i=0;i<p.count;i++){const a=Math.atan2(p.getZ(i),p.getX(i)),d=(.17-p.getY(i))/.34,k=1+d*.045*Math.sin(a*11);p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k);}geo.computeVertexNormals();
 const cm=std({color:cloth,roughness:.85,side:THREE.DoubleSide});add(t,geo,cm,0,h-.17,0);cyl(t,0,h,0,r,.02,cm,r,48);
 cyl(t,0,.6,0,.09,1.2,col('#3a1b24',.4));cyl(t,0,.04,0,.55,.07,col('#3a1b24',.4),.6);
 return t;
}
export function plate(g:THREE.Object3D,x:number,y:number,z:number,food=true){
 const p=new THREE.Group();p.position.set(x,y,z);g.add(p);
 lathe(p,0,0,0,[[0,.01],[.2,.012],[.33,.05],[.34,.06],[.2,.03],[0,.03]],std({color:'#fffdf4',roughness:.3}));
 lathe(p,0,.002,0,[[.3,.05],[.312,.05]],col('#1e7fc2'));
 if(food){const s=add(p,new THREE.SphereGeometry(.18,20,12),col('#8f3f1c',.45),.03,.065,0);s.scale.set(1.15,.34,.82);add(p,new THREE.SphereGeometry(.07,12,8),col('#f2c94a',.5),-.16,.07,.1).scale.set(1,.7,1);for(let i=0;i<5;i++)add(p,new THREE.SphereGeometry(.03,8,6),col('#35b24a',.6),-.13+rnd(i)*.1,.07,-.13+rnd(i+2)*.07);}
 return p;
}
const glass=new THREE.MeshPhysicalMaterial({color:'#dff4ff',transparent:true,opacity:.34,roughness:.08,metalness:0,clearcoat:1});
function wine(g:THREE.Object3D,x:number,y:number,z:number,c='#a4122c'){lathe(g,x,y,z,[[.085,0],[.012,.02],[.012,.2],[.1,.3],[.09,.46]],glass);lathe(g,x,y+.02,z,[[0,.275],[.082,.3],[.088,.37],[0,.37]],std({color:c,roughness:.2}));}
function candle(g:THREE.Object3D,x:number,y:number,z:number){lathe(g,x,y,z,[[0,0],[.11,0],[.12,.06],[.1,.22],[.085,.24]],std({color:'#e0243b',transparent:true,opacity:.75,emissive:'#ff4020',emissiveIntensity:1.1,roughness:.2}));add(g,new THREE.SphereGeometry(.035,10,8),glow('#ffc060',6),x,y+.26,z,false).scale.set(.7,1.5,.7);}
export function chair(g:THREE.Group,x:number,z:number,yaw=0){const c=new THREE.Group();c.position.set(x,0,z);c.rotation.y=yaw;g.add(c);const w=col('#5a2212',.45);for(const a of[-1,1])for(const b of[-1,1])cyl(c,a*.38,.48,b*.38,.04,.96,w,.03,10);box(c,0,1,0,.92,.11,.92,std({color:'#a81422',roughness:.55}));for(const a of[-1,1])cyl(c,a*.38,1.55,-.42,.04,1.1,w,.04,10);box(c,0,2.02,-.42,.9,.17,.08,w);box(c,0,1.66,-.42,.8,.06,.05,w);return c;}
export function lamp(g:THREE.Group,x:number,z:number,y=5.3,c='#ffbf5e'){cyl(g,x,y+1.1,z,.012,2.2,col('#20142a'),.012,6);const shade=[[.06,.34],[.2,.27],[.46,0],[.47,-.03]];lathe(g,x,y,z,shade,std({color:'#0d6f6b',side:THREE.DoubleSide,roughness:.4}));add(g,new THREE.SphereGeometry(.15,16,12),glow(c,5),x,y-.02,z,false);}
function sconce(g:THREE.Group,x:number,y:number,z:number){box(g,x,y-.1,z-.04,.14,.34,.05,brass);lathe(g,x,y+.1,z+.14,[[.08,-.13],[.17,.13],[.15,.14]],glow('#ffc878',2.4));cyl(g,x,y-.06,z+.08,.02,.2,brass);}
function bottle(g:THREE.Object3D,x:number,y:number,z:number,c:string,s=1){const b=lathe(g,x,y,z,[[0,0],[.08,0],[.085,.3],[.03,.42],[.03,.56],[0,.56]],std({color:c,roughness:.2,metalness:.05}),14);b.scale.setScalar(s);box(g,x,y+.15*s,z+.075*s,.11*s,.12*s,.01,col('#fff1cf'));}

export type Restaurant={group:THREE.Group,seats:{frank:THREE.Vector3,wife:THREE.Vector3},tableTop:number,update:(time:number)=>void,bill:THREE.Group,cash:THREE.Group,napkin:THREE.Object3D};
export function createRestaurant():Restaurant{
 const g=new THREE.Group();g.name='restaurant';
 const W=20,D=16,zb=-6.5;
 const floor=add(g,new THREE.PlaneGeometry(W,D+12),std({map:floorTex(),roughness:.36,envMapIntensity:.7}),0,0,1,false);floor.rotation.x=-Math.PI/2;floor.castShadow=false;
 // Back wall with the big night window that sets the blue-against-amber palette.
 const wallM=std({map:wallTex(),roughness:.85});
 const wall=(x:number,w:number)=>add(g,new THREE.PlaneGeometry(w,7.4),wallM,x,3.7,zb,false);
 wall(-7.25,5.5);wall(7.25,5.5);add(g,new THREE.PlaneGeometry(9,1.2),wallM,0,6.8,zb,false);add(g,new THREE.PlaneGeometry(9,1.5),wallM,0,.75,zb,false);
 for(const s of[-1,1]){const w=add(g,new THREE.PlaneGeometry(D+12,7.4),wallM,s*W/2,3.7,1,false);w.rotation.y=-s*Math.PI/2;}
 const city=add(g,new THREE.PlaneGeometry(16,12),new THREE.MeshBasicMaterial({map:skyline(),toneMapped:false}),0,4.2,zb-4,false);(city.material as THREE.MeshBasicMaterial).color.setScalar(.72);
 const mah=mahogany();
 box(g,0,1.45,zb+.1,9.3,.22,.3,mah);box(g,0,6.2,zb+.1,9.3,.2,.28,mah);for(const x of[-4.5,-1.5,1.5,4.5])box(g,x,3.8,zb+.08,x%3?.26:.16,4.7,.24,mah);box(g,0,4.2,zb+.06,9,.09,.14,mah);
 // Neon sign in the window, seen from inside.
 const neon=new THREE.Group();neon.position.set(-3,4.9,zb-.4);g.add(neon);
 const sign=paint(512,192,c=>{c.fillStyle='#000';c.fillRect(0,0,512,192);c.fillStyle='#ff4fa8';c.font='bold 118px Georgia';c.textAlign='center';c.fillText('GRILL',256,136);c.strokeStyle='#62e8ff';c.lineWidth=7;c.strokeRect(14,14,484,164);});
 const nm=new THREE.MeshBasicMaterial({map:sign,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,toneMapped:false});nm.color.setScalar(1);const np=new THREE.Mesh(new THREE.PlaneGeometry(2.1,.8),nm);neon.add(np);
 // Wainscot with raised panels all round.
 for(let i=0;i<7;i++){const x=-9.2+i*3.07;box(g,x,1.1,zb+.04,3.05,2.2,.1,mah);box(g,x,1.1,zb+.11,2.5,1.65,.06,std({color:'#74301f',roughness:.45}));}
 box(g,0,2.26,zb+.1,W,.14,.2,mah);
 for(const s of[-1,1]){box(g,s*(W/2-.05),1.1,1,.1,2.2,D+12,mah);box(g,s*(W/2-.1),2.26,1,.2,.14,D+12,mah);}
 // Ceiling: teal pressed tin between dark beams.
 const ceil=add(g,new THREE.PlaneGeometry(W,D+12),std({map:paint(256,256,c=>{c.fillStyle='#17666a';c.fillRect(0,0,256,256);c.strokeStyle='#0a3a44';c.lineWidth=7;c.strokeRect(0,0,256,256);c.strokeStyle='#2c9090';c.lineWidth=4;c.beginPath();c.arc(128,128,70,0,7);c.stroke();c.strokeRect(58,58,140,140);},6,8),roughness:.5}),0,7.4,1,false);ceil.rotation.x=Math.PI/2;
 for(let z=-6;z<=12;z+=4.5)box(g,0,7.3,z,W,.26,.32,mah);
 // Booths along the back wall.
 const tuft=std({map:tuftTex(),roughness:.42});
 for(const x of[-7.3,7.3]){box(g,x,.62,zb+1,4.2,1.24,1.5,tuft);box(g,x,2.05,zb+.42,4.2,2,.42,tuft);box(g,x,3.1,zb+.42,4.3,.12,.5,mah);}
 // Specials board, pictures, clock, sconces.
 add(g,new THREE.PlaneGeometry(1.75,2.2),std({map:board(),roughness:.7}),-7.2,4.75,zb+.1,false);box(g,-7.2,4.75,zb+.05,1.95,2.4,.07,mah);
 [[6.1,4.7],[8.3,4.7]].forEach(([x,y],i)=>{box(g,x,y,zb+.05,1.3,1.6,.08,brass);add(g,new THREE.PlaneGeometry(1.1,1.4),std({map:pic(i)}),x,y,zb+.1,false);});
 for(const x of[-5.1,5.1])sconce(g,x,4.6,zb+.06);
 const clock=new THREE.Group();clock.position.set(-9.9,5.1,-1);clock.rotation.y=Math.PI/2;g.add(clock);cyl(clock,0,0,0,.62,.08,brass,.62,40).rotation.x=Math.PI/2;add(clock,new THREE.CircleGeometry(.54,40),std({color:'#fff6df'}),0,0,.05,false);
 // Bar along the right wall with bottles and warm under-glow.
 const bar=new THREE.Group();bar.position.set(9,0,3);g.add(bar);box(bar,-.9,1.12,0,1.2,2.24,9,mah);box(bar,-1,2.3,0,1.6,.12,9.2,col('#3a1b24',.25));box(bar,.75,4.2,0,.4,.1,8.5,mah);box(bar,.75,5.05,0,.4,.1,8.5,mah);
 for(let i=0;i<30;i++){const c=['#14a37f','#d8452e','#e8b02a','#2a55d8','#7c2a8c'][i%5];bottle(bar,.72,i%2?5.1:4.25,-4+i*.27,c,.92);}
 for(const z of[-3,0,3]){cyl(g,7,.75,3+z,.05,1.5,brass);cyl(g,7,1.56,3+z,.32,.14,std({color:'#c81f2e',roughness:.4}),.32,24);cyl(g,7,.05,3+z,.34,.08,brass);}
 // Coat rack with hats by the door on the left.
 const door=new THREE.Group();door.position.set(-9.85,0,3);door.rotation.y=Math.PI/2;g.add(door);box(door,0,2.5,0,2.4,5,.14,mah);box(door,0,3.4,.08,1.5,1.8,.05,glow('#3c62e8',.8));cyl(door,.92,2.4,.15,.07,.12,brass);
 const rack=new THREE.Group();rack.position.set(-8.4,0,-3.9);g.add(rack);cyl(rack,0,2.35,0,.05,4.7,mah);cyl(rack,0,.06,0,.55,.1,mah,.6);for(let i=0;i<3;i++){const hy=4.2-i*.1,a=i*2.2,x=Math.cos(a)*.34,z=Math.sin(a)*.34;cyl(rack,x,hy,z,.32,.02,col(['#3b4a6b','#6b4a2e','#2e5a4a'][i]),.34);cyl(rack,x,hy+.16,z,.2,.3,col(['#3b4a6b','#6b4a2e','#2e5a4a'][i]),.22);}
 // Palm in the foreground gives the blurred framing object.
 const palm=new THREE.Group();palm.position.set(-2.7,0,6.4);g.add(palm);lathe(palm,0,0,0,[[0,0],[.42,0],[.6,1.1],[.64,1.2],[.5,1.2]],std({color:'#c8452a',roughness:.5}));
 for(let i=0;i<11;i++){const a=i*2.4,l=2.2+rnd(i)*.8,leaf=new THREE.Group();leaf.position.y=1.25;leaf.rotation.y=a;palm.add(leaf);const sh=new THREE.Shape();sh.moveTo(0,0);sh.quadraticCurveTo(l*.5,.42,l,0);sh.quadraticCurveTo(l*.5,-.05,0,0);const m=add(leaf,new THREE.ExtrudeGeometry(sh,{depth:.01,bevelEnabled:false}),std({color:i%2?'#1da15a':'#14864a',side:THREE.DoubleSide}));m.rotation.set(Math.PI/2,-.95+rnd(i)*.5,0);}
 // Hero table and background tables.
 const hero=table(g,0,0);plate(hero,-.52,1.47,.12);plate(hero,.52,1.47,.12);wine(hero,-.62,1.47,-.34);wine(hero,.62,1.47,-.34,'#e6b43c');candle(hero,0,1.47,.1);
 const fork=box(hero,-.9,1.49,.3,.04,.015,.34,std({color:'#e6e6ee',metalness:.8,roughness:.3}));fork.rotation.y=.2;box(hero,.9,1.49,.3,.04,.015,.34,std({color:'#e6e6ee',metalness:.8,roughness:.3})).rotation.y=-.2;
 const napkin=box(hero,.72,1.5,.45,.3,.05,.2,col('#d8324a'));
 for(const [x,z,c] of [[-3,-3.7,'#fffaf0'],[3.2,-3.8,'#fff0c9'],[5.6,1.8,'#fffaf0'],[-6.1,1.4,'#fff0c9']] as [number,number,string][]){const t=table(g,x,z,1.02,c);plate(t,-.42,1.47,.1);plate(t,.42,1.47,.1);candle(t,0,1.47,-.15);wine(t,.2,1.47,-.38);chair(g,x-1.3,z,Math.PI/2);chair(g,x+1.3,z,-Math.PI/2);}
 chair(g,-1.55,-.05,Math.PI/2+.05);chair(g,1.55,-.05,-Math.PI/2-.05);
 // Pendant lamps are the visible light sources.
 for(const [x,z] of [[0,0],[-3,-3.7],[3.2,-3.8],[5.6,2],[-6,1.5],[0,6]])lamp(g,x,z);
 // Story props: the bill folder and the wife's cash.
 const bill=new THREE.Group();g.add(bill);box(bill,0,.01,0,.46,.03,.62,col('#1b1422',.5));const slip=add(bill,new THREE.PlaneGeometry(.36,.5),std({map:paint(256,352,c=>{c.fillStyle='#fffdf2';c.fillRect(0,0,256,352);c.fillStyle='#20142a';c.font='bold 30px Georgia';c.textAlign='center';c.fillText('THE BILL',128,48);c.font='22px Georgia';c.textAlign='left';for(let i=0;i<5;i++){c.fillRect(24,76+i*38,120,5);c.fillRect(180,76+i*38,46,5);}c.font='bold 40px Georgia';c.fillText('$4.60',76,316);c.fillRect(24,272,208,5);})}),0,.03,0,false);slip.rotation.x=-Math.PI/2;
 const cash=new THREE.Group();g.add(cash);for(let i=0;i<3;i++){const n=box(cash,i*.03,i*.012,i*.02,.42,.01,.2,col('#4faa62',.7));n.rotation.y=(i-1)*.14;}
 const flames:{o:THREE.Object3D,p:number}[]=[];
 g.traverse(o=>{const m=(o as THREE.Mesh).material as THREE.MeshStandardMaterial;if(m&&m.emissiveIntensity===6)flames.push({o,p:flames.length});});
 return {group:g,seats:{frank:new THREE.Vector3(-1.55,0,-.05),wife:new THREE.Vector3(1.55,0,-.05)},tableTop:1.48,bill,cash,napkin,update(t){for(const f of flames){const s=1+.18*Math.sin(t*19+f.p*2)+.1*Math.sin(t*31+f.p);f.o.scale.set(.7,1.5*s,.7);}}};
}
