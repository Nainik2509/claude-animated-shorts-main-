import {run,THREE,V,clamp,smooth,rnd,PR,brandSign,POSES,std,bx,cyl,flat,noInk,win,popS,label,counter} from '../../engine/base';
import words0 from './audio/words-tight.json';
// "How Did a Wave of Molasses Flood Boston?" Doodle Story Tales short. No people are shown in the flood.
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;
const PUNCT:Record<number,string>={6:'.',11:'.',15:'?',25:'.',32:'.',39:'.',43:'.',55:'.',61:',',64:'.',67:'.',72:',',74:'.',84:'.',92:'.'};
const L2=T(7),L3=T(16),L4=T(26),L5=T(33),L6=T(40),L7=T(44),L8=T(56),L9=T(65),L10=T(68),L11=T(75),L12=T(85);
const STREET=0,SPOON=60,TANK=120,COURT=180;
const MOL='#5a2a12';
run({words:words0 as any[],punct:PUNCT,end:30.9,build:(c)=>{
 const {scene,show,putHost,say,face}=c;
 const station=(x:number)=>{const g=new THREE.Group();g.position.x=x;scene.add(g);return g;};
 const ground=(g:THREE.Group,col:string)=>{const m=bx(30,.4,30,std(col,.9),0,-.22,0,g);m.receiveShadow=true;};
 const mol=new THREE.MeshStandardMaterial({color:MOL,roughness:.18,metalness:.15,emissive:new THREE.Color('#2a0e04'),emissiveIntensity:.5});
 // ---------------- the street and the wave
 const street=station(STREET);ground(street,'#8d8798');
 const brick=['#b0523a','#c06a45','#94483c','#b9785a'];
 for(const s of[-1,1])for(let i=0;i<6;i++){const h=4.2+rnd(i*2+s+3)*2.4,z=6-i*3.4;bx(2.6,h,3.0,std(brick[(i+(s>0?2:0))%4],.9),s*5.2,h/2,z,street);
  for(let r=0;r<3;r++)for(const dz of[-.8,.8]){const w=new THREE.Mesh(new THREE.PlaneGeometry(.7,.85),flat('#ffe9b0'));w.position.set(s*3.88,1.2+r*1.35,z+dz);w.rotation.y=-s*Math.PI/2;street.add(w);}}
 const wave=new THREE.Group();street.add(wave);
 // front-facing wall of syrup: three layers with rolling crests, so it reads as a wave coming at the camera
 const crest=(h:number,seed:number,col:string,z:number,depth:number)=>{const sh=new THREE.Shape();sh.moveTo(-4.4,0);sh.lineTo(-4.4,h*.7);
  const n=5,w=8.8/n;for(let i=0;i<n;i++){const x=-4.4+i*w,peak=h*(.82+rnd(seed+i)*.38);sh.bezierCurveTo(x+w*.1,peak*1.12,x+w*.75,peak*1.18,x+w,h*(.66+rnd(seed+i+7)*.14));}
  sh.lineTo(4.4,0);sh.closePath();const m=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth,bevelEnabled:true,bevelSize:.22,bevelThickness:.3,bevelSegments:4,curveSegments:20}),new THREE.MeshStandardMaterial({color:col,roughness:.22,metalness:.15,emissive:new THREE.Color('#2a0e04'),emissiveIntensity:.45}));m.position.z=z;m.castShadow=true;wave.add(m);return m;};
 const LAYERS=[crest(4.4,3,'#4a210e',-1.4,.8),crest(3.2,11,'#6a3216',0,.8),crest(1.7,23,'#82421e',1.2,.8)];
 const GLOBS=Array.from({length:34},(_,i)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.16+rnd(i)*.34,16,12),mol);wave.add(m);return m;});
 const CRATES=Array.from({length:7},(_,i)=>{const m=bx(.5,.5,.5,std('#c69a5a',.8),0,0,0,street);return m;});
 const SNOW=Array.from({length:90},(_,i)=>{const m=noInk(new THREE.Mesh(new THREE.CircleGeometry(.05+rnd(i)*.05,10),flat('#ffffff')));street.add(m);return m;});
 const MPH=counter(3.0,1.5,'WAVE SPEED');street.add(MPH.g);
 const THICK=label('IT THICKENS','#1c4f8a',3.4,.75),DEAD=label('21 DIED','#20242e',3.2,.9);street.add(THICK.g,DEAD.g);
 // ---------------- the spoon
 const spoon=station(SPOON);ground(spoon,'#7a5a48');
 const steel=std('#d7dde8',.2,.7);
 const bowl=new THREE.Mesh(new THREE.SphereGeometry(1.35,36,20,0,Math.PI*2,Math.PI/2,Math.PI/2),steel);bowl.scale.set(1,.55,1.25);bowl.position.set(-.1,4.2,0);spoon.add(bowl);
 const fill=new THREE.Mesh(new THREE.CircleGeometry(1.3,36),mol);fill.rotation.x=-Math.PI/2;fill.scale.y=1.25;fill.position.set(-.1,4.18,0);spoon.add(fill);
 const handle=bx(3.2,.18,.42,steel,-2.7,4.35,0,spoon);handle.rotation.z=-.08;
 const strand=new THREE.Mesh(new THREE.CylinderGeometry(.13,.07,1,16),mol);spoon.add(strand);
 const drop=new THREE.Mesh(new THREE.SphereGeometry(.24,20,16),mol);spoon.add(drop);
 cyl(1.8,1.6,.5,std('#e9e2d4',.5),.55,.25,0,spoon,36);const pool=new THREE.Mesh(new THREE.CircleGeometry(1,36),mol);pool.rotation.x=-Math.PI/2;pool.position.set(.55,.52,0);spoon.add(pool);
 const SLOW=label('SLOW?','#a84a00',2.4,.75),KILL=label('COULD IT KILL?','#c0392b',3.3,.7),SAFE=label('SAFE IN THE JAR','#1c7a3e',3.3,.65);spoon.add(SLOW.g,KILL.g,SAFE.g);
 // ---------------- the tank
 const tank=station(TANK);ground(tank,'#6b6578');
 const iron=std('#8a919f',.45,.55);
 const body=new THREE.Group();tank.add(body);
 const halves=[0,1].map(i=>{const g=new THREE.Group();body.add(g);const m=new THREE.Mesh(new THREE.CylinderGeometry(3,3,5.4,48,1,true,i*Math.PI+Math.PI/2,Math.PI),new THREE.MeshStandardMaterial({color:'#8a919f',roughness:.45,metalness:.5,side:THREE.DoubleSide}));m.position.y=2.7;m.castShadow=true;g.add(m);return g;});
 const top=cyl(3.05,3.05,.25,iron,0,5.5,0,body,48);
 const HOOPS=[.5,1.9,3.3,4.7].map(y=>{const t=new THREE.Mesh(new THREE.TorusGeometry(3.03,.07,8,72),std('#4a505e',.5,.5));t.rotation.x=Math.PI/2;t.position.y=y;body.add(t);return t;});
 for(let i=0;i<60;i++){const a=(i%15)/15*Math.PI-Math.PI/2;const m=new THREE.Mesh(new THREE.SphereGeometry(.07,8,6),std('#3a404c',.5,.5));m.position.set(Math.sin(a)*3.08,.75+Math.floor(i/15)*1.4,Math.cos(a)*3.08);body.add(m);}
 const burst=new THREE.Mesh(new THREE.CylinderGeometry(2.8,2.8,1,48),mol);tank.add(burst);
 const SPRAY=Array.from({length:46},(_,i)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.2+rnd(i)*.42,14,12),mol);tank.add(m);return m;});
 const BUB=Array.from({length:26},(_,i)=>{const m=noInk(new THREE.Mesh(new THREE.SphereGeometry(.1+rnd(i)*.14,12,10),flat('#ffdca0',.85,1.3)));tank.add(m);return m;});
 const thin=noInk(new THREE.Mesh(new THREE.TorusGeometry(.75,.09,10,48),flat('#ff4a2a',1,1.7)));thin.position.set(.9,1.9,3.1);tank.add(thin);
 const GAL=counter(3.6,1.6,'GALLONS');tank.add(GAL.g);
 const THIN=label('WALLS TOO THIN','#c0392b',3.4,.7),GAS=label('GAS PRESSURE','#a84a00',3.2,.7),BURST=label('BURST','#c0392b',2.8,.95);tank.add(THIN.g,GAS.g,BURST.g);
 const needle=PR.link(.07,flat('#ff4a2a',1,1.5),tank);const dial=cyl(.85,.85,.15,std('#f4f1e8',.5),-1.9,2.5,3.3,tank,36);dial.rotation.x=Math.PI/2;
 const SIGN=brandSign({w:4.0,h:.9,style:'banner',bg:'#ffd23f',glow:1.05});SIGN.position.set(-.3,4.45,3.35);tank.add(SIGN);
 // ---------------- the court
 const court=station(COURT);ground(court,'#5a3c30');
 bx(7,3.4,.5,std('#3f2a36',.8),0,4.2,-2,court);bx(5.6,1.9,1.6,std('#8a5636',.7),0,.95,-.3,court);bx(6.0,.2,1.9,std('#a36c44',.6),0,1.95,-.3,court);
 const gavel=new THREE.Group();gavel.position.set(1.7,2.5,.3);court.add(gavel);const head=cyl(.34,.34,1.1,std('#c98a52',.5),-1.5,0,0,gavel,24);const stick=bx(1.7,.16,.16,std('#c98a52',.5),-.65,0,0,gavel);
 cyl(.5,.55,.18,std('#4a2c1c',.6),.2,2.12,.3,court,24);
 const LIABLE=label('OWNERS LIABLE','#1c4f8a',3.8,.8),SABO=label('SABOTAGE?','#c0392b',2.8,.65),CROSS=new THREE.Group();court.add(LIABLE.g,SABO.g,CROSS);
 for(const r of[.55,-.55]){const m=bx(3.1,.14,.06,flat('#ffffff',1,1.4),0,0,0,CROSS);m.rotation.z=r*.45;noInk(m);}
 const COMMENT=label('COMMENT','#c0392b',2.9,.85);spoon.add(COMMENT.g);
 const SIGNS=brandSign({w:4.4,h:.95,style:'banner',bg:'#ffd23f',glow:1.05});SIGNS.position.set(0,8.2,-1);spoon.add(SIGNS);
 {const ST=POSES.stand.pose;say(0,'think',{...ST,rh:[.7,.8,.5],hy:.3});say(L2+1.2,'worry',{...ST,lh:[-.8,.9,.5]},6);say(L11,'smug',{...ST,rh:[.9,.6,.45],hy:.25},0);say(L12,'idea',{...ST,rh:[1.0,.95,.4]},8);}
 // ---------------- cameras
 const S=(a:number,x:number,p0:number[],p1:number[],l0:number[],l1:number[],f0:number,f1:number,bg:string)=>({a,pos:[[x+p0[0],p0[1],p0[2]],[x+p1[0],p1[1],p1[2]]] as any,look:[[x+l0[0],l0[1],l0[2]],[x+l1[0],l1[1],l1[2]]] as any,fov:[f0,f1] as [number,number],bg});
 const shots=[
  S(0,STREET,[1.2,2.4,17],[.4,2.2,13.5],[0,3.0,0],[0,2.8,0],46,44,'#a8c8e8'),
  S(L2,SPOON,[1.0,3.6,11.5],[.6,3.4,10.4],[.5,2.9,0],[.5,2.9,0],44,42,'#3a4a7a'),
  S(L3,TANK,[3.5,4.6,19],[1.2,4.2,17],[0,3.6,0],[0,3.6,0],44,42,'#8fb8e0'),
  S(L4,TANK,[3.8,2.8,11],[2.0,2.4,9],[.6,2.4,1.6],[.7,2.2,2.4],42,40,'#6a7aa8'),
  S(L5,TANK,[-3.4,3.8,14],[-1.2,3.6,12.5],[-.4,3.4,0],[-.4,3.4,0],44,42,'#5a4a78'),
  S(L6,TANK,[.2,4.0,16],[0,3.8,18],[0,2.8,0],[0,2.6,0],44,46,'#5a4a78'),
  S(L7,STREET,[2.4,4.4,14.5],[1.5,2.6,13.5],[0,2.4,0],[0,2.4,1],48,46,'#a8c8e8'),
  S(L8,STREET,[1.5,3.2,13.5],[.6,2.6,11.5],[0,2.2,1],[0,2.0,2],46,44,'#7890b8'),
  S(L9,STREET,[0,3.4,15],[0,3.3,14],[0,2.9,2],[0,2.9,2],44,43,'#48587a'),
  S(L10,COURT,[1.2,3.8,10.6],[.4,3.6,9.4],[0,3.4,0],[0,3.4,0],42,40,'#3a2a3a'),
  S(L11,SPOON,[2.0,3.6,12.5],[1.7,3.5,11.6],[.9,3.0,0],[.9,3.0,0],44,42,'#3a4a7a'),
  S(L12,SPOON,[1.2,3.8,12.5],[.6,4.2,15],[.6,3.4,0],[.2,3.8,0],42,46,'#3a4a7a'),
 ];
 const place=(t:number)=>{
  street.visible=win(t,0,L2)||win(t,L7,L10);spoon.visible=win(t,L2,L3)||t>=L11;tank.visible=win(t,L3,L7);court.visible=win(t,L10,L11);
  // wave: looms in the hook, races, then slows and sets
  const z=t<L2?-7+3.2*smooth(t/L2*.9):t<L8?-8+7.5*smooth((t-L7)/(L8-L7)):-.5+1.3*smooth((t-L8)/1.6);
  wave.position.set(0,0,z);const slump=t<L8?1:1-.45*smooth((t-L8)/1.8);wave.scale.set(1,slump,1);
  GLOBS.forEach((m,i)=>{const live=t<L9?1:.15;const x=(rnd(i)-.5)*7.6,base=2.8+rnd(i+1)*2.4;m.position.set(x,Math.max(.2,base+Math.sin(t*(4+rnd(i+2)*4)+i)*.5*live),-.2+rnd(i+3)*1.8+.3*Math.sin(t*3+i)*live);m.scale.setScalar(.6);});
  LAYERS.forEach((l,i)=>{l.position.y=t<L9?.16*Math.sin(t*5+i*2.1):0;l.position.x=t<L9?.18*Math.sin(t*2.6+i*1.7):0;});
  CRATES.forEach((m,i)=>{const lift=t<L8?.5+.4*Math.abs(Math.sin(t*5+i)):.15;const zz=t<L7?3.2+rnd(i)*3:clamp(z+3+rnd(i)*2.6,-4,7);m.position.set((rnd(i+5)-.5)*6,.35+lift,zz);m.rotation.set(t<L9?t*1.7+i:i,i*.7,t<L9?t+i:i*.3);});
  SNOW.forEach((m,i)=>{const v=win(t,L8,L10);m.visible=v;if(!v)return;const k=((t*.35)+rnd(i))%1;m.position.set((rnd(i+1)-.5)*9,8.5-k*8.5,1+rnd(i+2)*8);face(m);});
  show(MPH,win(t,T(50)-.1,L8),t,T(50),0,5.1,3.5,.65);if(win(t,L7,L8))MPH.set(Math.round(35*smooth((t-T(50))/.8))+' MPH');
  show(THICK,win(t,T(61)-.1,L9),t,T(61),0,4.7,3.5,.68);show(DEAD,win(t,L9,L10),t,L9,0,5.2,4,.85);
  // spoon
  if(spoon.visible){const k=(t*.42)%1;const len=.5+k*2.2;strand.scale.y=len;strand.position.set(.55,3.95-len/2,0);drop.position.set(.55,3.9-len,0);drop.scale.set(1,1.25,1);pool.scale.setScalar(.8+.5*smooth((t-L2)/2));
   const jar=t>=L11&&t<L12;strand.visible=drop.visible=true;void jar;}
  show(SLOW,win(t,T(8)-.1,T(12)),t,T(8),-.2,5.4,.6,.7);show(KILL,win(t,T(12)-.05,L3),t,T(12),.5,5.4,.8,.7);show(SAFE,win(t,T(81)-.1,L12),t,T(81),.2,5.5,.8,.7);
  show(COMMENT,t>=L12,t,L12,-.6,5.8,1,.9);SIGNS.visible=t>=L12+.5;
  putHost(win(t,L2+1.0,L3)||t>=L11,SPOON+2.5,.9,-.45);
  // tank: fills the counter, shows the weak wall, pressurises, splits
  show(GAL,win(t,T(22)-.1,L4),t,T(22),0,7.2,1,1.55);if(win(t,L3,L4))GAL.set(t>=T(24)+.3?'2,000,000+':(Math.round(20*smooth((t-T(21))/1.2))*100000).toLocaleString('en-US'));
  thin.visible=win(t,L4+.3,L5);thin.scale.setScalar(1+.12*Math.sin(t*8));show(THIN,win(t,T(31)-.1,L5),t,T(31),.55,3.4,3.6,.5);
  const press=win(t,L5,L6);BUB.forEach((m,i)=>{m.visible=press;if(!press)return;const k=((t-L5)*.7+rnd(i))%1;m.position.set((rnd(i+1)-.5)*4.6,.4+k*5.0,3.15+rnd(i+2)*.25);});
  dial.visible=needle.mesh.visible=press;if(press){const a=2.4-3.9*smooth((t-L5)/1.8)+.06*Math.sin(t*30);needle.set(V(-1.9,2.5,3.42),V(-1.9+Math.cos(a)*.7,2.5+Math.sin(a)*.7,3.42));noInk(needle.mesh);}
  show(GAS,win(t,T(34)-.1,L6),t,T(34),-.2,6.8,2,.9);
  const open=smooth((t-T(43))/.5)*(t<L7?1:0);halves[0].position.x=-2.3*open;halves[0].rotation.z=.45*open;halves[1].position.x=2.3*open;halves[1].rotation.z=-.45*open;top.position.y=5.5-3.2*open;top.rotation.z=.3*open;HOOPS.forEach((h,i)=>{h.visible=open<.05;});
  burst.visible=win(t,L6,L7);if(burst.visible){const sp=smooth((t-T(43))/.9);burst.scale.set(1+.35*sp,5.1*(1-.92*sp),1+.35*sp);burst.position.y=5.1*(1-.92*sp)/2;burst.visible=open>.02;}
  SPRAY.forEach((m,i)=>{const d=t-T(43);const v=d>.05&&t<L7;m.visible=v;if(!v)return;const k=Math.min(1,d/1.1),a=(rnd(i+1)-.5)*3.4,r=2+4.6*k*(.4+rnd(i+2));m.position.set(Math.sin(a)*r,Math.max(.2,1+rnd(i+3)*3.6+3*k*rnd(i+4)-6*k*k),Math.cos(a)*r);});
  show(BURST,win(t,T(43),L7),t,T(43),0,7.1,2,1);SIGN.visible=t<L4||win(t,L5,T(43));
  // court: the gavel falls
  const hit=T(71);const g=t<hit?.75:Math.max(0,.75-(t-hit)*7);gavel.rotation.z=-g;
  show(LIABLE,win(t,T(72)-.1,L11),t,T(72),0,5.4,.5,.85);show(SABO,win(t,T(73)-.1,L11),t,T(73),0,4.0,.9,1.0);CROSS.visible=win(t,T(74),L11);CROSS.position.set(0,4.0,1.2);
 };
 return {shots,place,signs:[SIGN,SIGNS]};
}});
