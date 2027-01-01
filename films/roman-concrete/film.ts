import {run,THREE,V,clamp,smooth,rnd,PR,brandSign,POSES,std,bx,cyl,flat,noInk,win,popS,label,counter} from '../../engine/base';
import words0 from './audio/words-tight.json';
// "Why Does Roman Concrete Heal Itself?" Doodle Story Tales short.
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;
const PUNCT:Record<number,string>={6:'.',15:',',19:'.',29:'.',37:'.',47:'.',55:'.',65:'.',71:',',78:'.',86:'.',92:'.',102:'.',108:'.'};
const L2=T(7),L3=T(20),L4=T(30),L5=T(38),L6=T(48),L7=T(56),L8=T(66),L9=T(72),L10=T(79),L11=T(87),L12=T(93),L13=T(103);
const WALL=0,DOME=60,CUT_=120,PIT=180,CRK=240,TEST=300;
run({words:words0 as any[],punct:PUNCT,end:33.6,build:(c)=>{
 const {scene,show,putHost,say,face}=c;
 const station=(x:number)=>{const g=new THREE.Group();g.position.x=x;scene.add(g);return g;};
 const ground=(g:THREE.Group,col:string)=>{const m=bx(26,.4,18,std(col,.9),0,-.22,0,g);m.receiveShadow=true;};
 const jag=(pts:[number,number][],z:number,r:number,col:string,k:number,p:THREE.Object3D)=>pts.slice(1).map((b,i)=>{const a=pts[i];const l=PR.link(r,flat(col,1,k),p);l.set(V(a[0],a[1],z),V(b[0],b[1],z));noInk(l.mesh);return l.mesh;});
 // ---------------- wall (hook)
 const wall=station(WALL);ground(wall,'#8a7860');
 const stones=['#d9b98c','#cfae80','#e2c596','#c6a477'];
 for(let r=0;r<8;r++)for(let i=-4;i<=4;i++){const x=i*1.55+(r%2?.75:0),y=.4+r*.8;bx(1.48,.74,.8,std(stones[(r*3+i+12)%4],.9),x,y,-.45,wall);}
 for(let i=0;i<26;i++){const m=new THREE.Mesh(new THREE.CircleGeometry(.09+rnd(i)*.1,16),flat('#fff8ec'));m.position.set((rnd(i+3)-.5)*5.6,.5+rnd(i+9)*5.6,-.03);wall.add(m);}
 const wp:[number,number][]=[[.55,6.0],[.1,5.2],[.45,4.5],[-.15,3.8],[.2,3.0],[-.35,2.3],[.05,1.6],[-.2,.9]];
 const crackW=jag(wp,.02,.085,'#1d0f08',1,wall),glowW=jag(wp,.05,.05,'#6ff2ff',2,wall);
 const hostSay=()=>{const ST=POSES.stand.pose;say(0,'neutral',{...ST});say(L4,'think',{...ST,rh:[.8,.9,.4],lh:[-.8,.9,.4]},0);say(L12,'smug',{...ST,lh:[-1.0,.7,.45],hy:-.25},0);say(L13,'beam',{...POSES.proud.pose},8);};
 hostSay();
 const SUB=label('SUBSCRIBE','#c0392b',2.9,.8);wall.add(SUB.g);
 const SIGNW=brandSign({w:4.4,h:.95,style:'banner',bg:'#ffd23f',glow:1.05});SIGNW.position.set(0,6.75,.3);wall.add(SIGNW);
 // ---------------- the Pantheon
 const dome=station(DOME);ground(dome,'#a8927a');
 const marble=std('#efe4d0',.75),stone=std('#d8c4a0',.85);
 cyl(3.6,3.6,3.2,stone,0,1.6,-3,dome,48);
 const cap=new THREE.Mesh(new THREE.SphereGeometry(3.55,48,24,0,Math.PI*2,0,Math.PI/2),std('#8f7a68',.8));cap.position.set(0,3.2,-3);cap.scale.y=.72;dome.add(cap);
 cyl(.7,.7,.2,std('#6a5846',.8),0,5.76,-3,dome,32);
 bx(6.4,.45,2.4,marble,0,.22,1.1,dome);for(let i=0;i<6;i++){cyl(.25,.23,3.0,marble,-2.6+i*1.04,1.95,1.7,dome,20);}
 bx(6.2,.55,2.0,marble,0,3.72,1.2,dome);
 const ped=new THREE.Shape();ped.moveTo(-3.1,0);ped.lineTo(3.1,0);ped.lineTo(0,1.35);ped.closePath();
 const pm=new THREE.Mesh(new THREE.ExtrudeGeometry(ped,{depth:1.9,bevelEnabled:false}),marble);pm.position.set(0,4.0,.25);dome.add(pm);
 const YEARS=counter(3.2,1.5,'YEARS STANDING');dome.add(YEARS.g);
 // ---------------- cutaway block with lumps
 const cut=station(CUT_);ground(cut,'#6a5c72');
 bx(5.6,5.2,1.6,std('#b7a48c',.95),0,2.8,-.9,cut);
 for(let i=0;i<60;i++){const m=new THREE.Mesh(new THREE.DodecahedronGeometry(.12+rnd(i+1)*.22),std(['#7c6a58','#96795c','#6d6a70'][i%3],.9));m.position.set((rnd(i+2)-.5)*5.0,.5+rnd(i+5)*4.6,-.1);m.scale.z=.35;cut.add(m);}
 const LUMPS=[[-1.5,4.0],[1.3,3.6],[-.2,2.6],[1.7,1.5],[-1.7,1.4],[.4,4.5],[.2,1.0]].map(([x,y],i)=>{const g=new THREE.Group();g.position.set(x,y,0);cut.add(g);const m=new THREE.Mesh(new THREE.DodecahedronGeometry(.34+rnd(i)*.1,1),std('#fffaf0',.6,0,.25));m.scale.z=.45;g.add(m);const h=noInk(new THREE.Mesh(new THREE.RingGeometry(.52,.62,40),flat('#ffc93c',.8,1.6)));h.position.z=.12;g.add(h);return {g,h};});
 const WHITE=label('WHITE LUMPS','#1c4f8a',3.0,.7),SLOPPY=label('SLOPPY MIXING?','#c0392b',3.4,.7),KIT=label('REPAIR KIT','#1c7a3e',3.2,.85);cut.add(WHITE.g,SLOPPY.g,KIT.g);
 // ---------------- hot mixing pit
 const pit=station(PIT);ground(pit,'#5a4a48');
 cyl(2.5,2.2,1.7,std('#7a5a40',.9),0,.85,0,pit,40);
 const lime=new THREE.Mesh(new THREE.CircleGeometry(2.3,48),flat('#ff9a3a',1,1.25));lime.rotation.x=-Math.PI/2;lime.position.y=1.72;pit.add(lime);
 const BITS=Array.from({length:22},(_,i)=>{const m=new THREE.Mesh(new THREE.DodecahedronGeometry(.16+rnd(i)*.12),std('#fff6e4',.6,0,.2));pit.add(m);return m;});
 const puff=PR.tex(PR.cv(128,128,(x)=>{const g=x.createRadialGradient(64,64,4,64,64,62);g.addColorStop(0,'rgba(255,255,255,.9)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);}));
 const STEAM=Array.from({length:26},(_,i)=>{const m=noInk(new THREE.Mesh(new THREE.PlaneGeometry(1.1,1.1),new THREE.MeshBasicMaterial({map:puff,transparent:true,opacity:.45,depthWrite:false,toneMapped:false})));pit.add(m);return m;});
 const HOT=label('HOT MIX','#a84a00',2.6,.75),QUICK=label('QUICKLIME','#1c4f8a',2.8,.65);pit.add(HOT.g,QUICK.g);
 const SIGNP=brandSign({w:4.2,h:.9,style:'banner',bg:'#ffd23f',glow:1.05});SIGNP.position.set(0,5.5,-1.5);pit.add(SIGNP);
 // ---------------- crack meets lump, rain, healing
 const crk=station(CRK);ground(crk,'#4a5270');
 bx(5.4,5.6,1.2,std('#b7a48c',.95),0,3.0,-.65,crk);
 const big=new THREE.Mesh(new THREE.DodecahedronGeometry(.9,1),std('#fffaf0',.6,0,.2));big.position.set(0,2.5,-.02);big.scale.z=.3;crk.add(big);
 const cp:[number,number][]=[[.5,5.75],[.15,5.1],[.5,4.5],[-.05,3.9],[.2,3.35],[0,2.9],[-.1,2.45]];
 const crackC=jag(cp,.32,.1,'#1d0f08',1,crk),healC=jag(cp,.37,.12,'#bff7ff',1.4,crk);
 const DROPS=Array.from({length:44},(_,i)=>{const m=noInk(new THREE.Mesh(new THREE.CapsuleGeometry(.05,.18,4,8),flat('#4ad8ff',.9,1.4)));crk.add(m);return m;});
 const CRYS=Array.from({length:22},(_,i)=>{const m=new THREE.Mesh(new THREE.OctahedronGeometry(.13+rnd(i)*.08),std('#eafcff',.3,0,.35));crk.add(m);return m;});
 const CALC=label('CALCIUM','#1c4f8a',2.3,.62),CRACKL=label('CRACK','#c0392b',2.0,.62),SEAL=label('FILLED','#1c7a3e',2.2,.7);crk.add(CALC.g,CRACKL.g,SEAL.g);
 // ---------------- the two samples
 const test=station(TEST);ground(test,'#57607e');
 const sample=(x:number)=>{bx(2.1,.5,1.6,std('#3b4360',.8),x,.5,0,test);bx(1.9,1.9,1.4,std('#b7a48c',.95),x,2.7,0,test);
  const cr=jag([[x-.15,3.65],[x+.12,3.1],[x-.08,2.6],[x+.1,1.75]],.73,.05,'#1d0f08',1,test);
  const pour=noInk(new THREE.Mesh(new THREE.CylinderGeometry(.09,.09,1.6,12),flat('#4ad8ff',.85,1.3)));pour.position.set(x,4.45,.3);test.add(pour);
  const leak=noInk(new THREE.Mesh(new THREE.CylinderGeometry(.07,.12,1.0,12),flat('#4ad8ff',.85,1.3)));leak.position.set(x+.1,1.2,.73);test.add(leak);return {cr,leak,pour};};
 const A=sample(-1.35),B=sample(1.35);
 const WITH=label('WITH LUMPS','#1c7a3e',2.3,.55),WITHOUT=label('WITHOUT','#c0392b',1.9,.55);test.add(WITH.g,WITHOUT.g);
 const DAY=counter(2.4,1.2,'DAY');test.add(DAY.g);
 // ---------------- cameras
 const S=(a:number,x:number,p0:number[],p1:number[],l0:number[],l1:number[],f0:number,f1:number,bg:string)=>({a,pos:[[x+p0[0],p0[1],p0[2]],[x+p1[0],p1[1],p1[2]]] as any,look:[[x+l0[0],l0[1],l0[2]],[x+l1[0],l1[1],l1[2]]] as any,fov:[f0,f1] as [number,number],bg});
 const shots=[
  S(0,WALL,[.9,3.4,11.5],[.2,3.3,7.4],[0,3.4,0],[0,3.4,0],40,36,'#9fd0f4'),
  S(L2,DOME,[7.5,3.4,21],[4.0,3.8,19.5],[0,3.6,0],[0,3.8,0],46,44,'#7fc0f0'),
  S(L3,CUT_,[.6,3.0,11.5],[-.2,2.9,8.6],[0,2.8,0],[0,2.8,0],40,38,'#243568'),
  S(L4,CUT_,[1.9,3.1,12.0],[1.7,3.0,11.0],[1.0,2.7,0],[1.0,2.7,0],42,40,'#243568'),
  S(L5,PIT,[2.5,5.6,11.0],[-1.0,4.9,9.8],[0,2.4,0],[0,2.4,0],42,40,'#3a2440'),
  S(L6,CUT_,[-.2,2.9,5.2],[-.25,2.7,4.2],[-.2,2.65,0],[-.2,2.6,0],40,38,'#243568'),
  S(L7,CRK,[1.0,3.4,10.4],[.4,3.2,9.2],[0,3.3,0],[0,3.1,0],40,38,'#24305c'),
  S(L8,CRK,[-1.6,3.8,9.6],[-.8,3.4,8.6],[0,3.4,0],[0,3.1,0],40,38,'#1c2650'),
  S(L9,CRK,[.6,3.2,8.0],[.2,3.0,6.4],[0,3.2,0],[0,3.2,0],40,38,'#1c2650'),
  S(L10,TEST,[.3,3.4,13.0],[-.2,3.2,12.0],[0,2.7,0],[0,2.7,0],42,40,'#2b3a6e'),
  S(L11,CUT_,[.5,3.0,10.4],[0,2.9,9.2],[0,2.9,0],[0,2.9,0],40,38,'#243568'),
  S(L12,WALL,[1.7,3.2,12.0],[1.5,3.1,11.0],[.8,2.9,0],[.8,2.9,0],42,40,'#9fd0f4'),
  S(L13,WALL,[1.4,3.1,11.0],[.3,3.9,15.0],[.7,3.0,0],[0,3.6,0],40,44,'#9fd0f4'),
 ];
 const place=(t:number)=>{
  wall.visible=win(t,0,L2)||t>=L12;dome.visible=win(t,L2,L3);cut.visible=win(t,L3,L5)||win(t,L6,L7)||win(t,L11,L12);pit.visible=win(t,L5,L6);crk.visible=win(t,L7,L10);test.visible=win(t,L10,L11);
  // wall: the crack closes from the bottom up
  const heal=t>=L12?1:smooth((t-.25)/(L2-.5));crackW.forEach((m,i)=>{const k=clamp(heal*7.6-(6-i));m.visible=k<1;m.scale.x=m.scale.z=Math.max(.001,1-k);});
  glowW.forEach((m,i)=>{const k=clamp(heal*7.6-(6-i));const g=t<L12&&k>0&&k<1;m.visible=g||(t<L12&&i===Math.max(0,6-Math.floor(heal*7.6)));});
  putHost(win(t,L4,L5)||t>=L12,t>=L12?WALL+2.2:CUT_+2.3,1.1,-.35);
  show(SUB,t>=L13,t,L13,.15,5.05,1.2,.82);SIGNW.visible=t>=L13+.6;
  show(YEARS,win(t,T(11)-.1,L3),t,T(11),0,7.1,1.0);if(win(t,L2,L3))YEARS.set(Math.round(1900*smooth((t-T(11))/1.4)/50)*50>=1900?'ABOUT 1,900':String(Math.round(1900*smooth((t-T(11))/1.4)/50)*50));
  // lumps pulse when named
  const lit=win(t,T(27)-.1,L4)||win(t,L6,L7)||t>=L11;LUMPS.forEach((l,i)=>{l.h.visible=lit;const s=1+.18*Math.max(0,Math.sin(t*6+i));l.h.scale.setScalar(s);});
  show(WHITE,win(t,T(28)-.1,L4),t,T(28),0,4.65,.8,.65);show(SLOPPY,win(t,T(36)-.1,L5),t,T(36),.4,5.0,.8,.7);show(KIT,win(t,T(91)-.1,L12),t,T(91),0,4.9,1.0,.75);
  // hot pit
  if(pit.visible){BITS.forEach((m,i)=>{const k=((t-L5)*.55+rnd(i+4))%1;const a=rnd(i)*6.28+t*1.4;const r=.3+rnd(i+2)*1.7;m.position.set(Math.cos(a)*r,1.8+(k<.4?(.4-k)*6:0)+.08*Math.sin(t*9+i),Math.sin(a)*r);m.rotation.set(t*2+i,t+i,0);});
   STEAM.forEach((m,i)=>{const k=((t*.55)+rnd(i+7))%1;m.position.set((rnd(i)-.5)*3.2,2.0+k*3.0,(rnd(i+3)-.5)*2);m.scale.setScalar(.5+k*1.1);(m.material as THREE.MeshBasicMaterial).opacity=.5*(1-k);face(m);});
   (lime.material as THREE.MeshBasicMaterial).color.set('#ff9a3a').multiplyScalar(1.15+.3*Math.sin(t*7));}
  show(QUICK,win(t,T(46)-.1,L6),t,T(46),-.7,4.45,.3,.62);show(HOT,win(t,T(47)-.1,L6),t,T(47),.75,3.55,.9,.62);
  // crack, rain, filling
  const grow=smooth((t-L7-.3)/1.6),fill=smooth((t-L9)/1.7);crackC.forEach((m,i)=>{m.visible=grow*6>i;});healC.forEach((m,i)=>{m.visible=fill*6>5-i;});
  const raining=win(t,L8,L10);DROPS.forEach((m,i)=>{m.visible=raining&&i<(t<L9?44:14);if(!m.visible)return;const k=((t-L8)*1.5+rnd(i))%1;const nearC=i%3===0;m.position.set(nearC?.3+(rnd(i+1)-.5)*.5:(rnd(i+1)-.5)*5,7.4-k*(nearC?4.6:7),nearC?.55:.55+rnd(i+2)*.7);});
  CRYS.forEach((m,i)=>{const v=t>=L9+.25+i*.055&&t<L10;m.visible=v;if(!v)return;const j=Math.floor(rnd(i)*6),a=cp[j],b=cp[j+1],u=rnd(i+8);m.position.set(a[0]+(b[0]-a[0])*u+(rnd(i+2)-.5)*.22,a[1]+(b[1]-a[1])*u,.42);m.rotation.set(i,i*2,t*.4);m.scale.setScalar(popS(t,L9+.25+i*.055));});
  show(CRACKL,win(t,T(59)-.1,L8),t,T(59),-.8,4.6,.9,.6);show(CALC,win(t,T(71)-.1,L9),t,T(71),-.8,3.0,1.2,.55);show(SEAL,win(t,T(76)-.1,L10),t,T(76),-.4,4.0,.9,.5);
  // samples: the left one stops leaking
  if(test.visible){const k=smooth((t-T(83))/.5);A.leak.visible=k<1;A.leak.scale.set(Math.max(.001,1-k),1,Math.max(.001,1-k));A.cr.forEach(m=>{m.visible=k<.9;});B.leak.visible=true;B.leak.scale.y=1+.12*Math.sin(t*13);A.pour.scale.x=1+.15*Math.sin(t*17);B.pour.scale.x=1+.15*Math.sin(t*15);DAY.set(String(Math.round(1+13*smooth((t-L10)/(T(83)-L10)))));}
  show(WITH,test.visible,t,L10+.1,-1.15,5.65,.8,.8);show(WITHOUT,test.visible,t,L10+.3,1.15,5.65,.8,.8);show(DAY,test.visible,t,T(84),0,4.55,.8,.5);
 };
 return {shots,place,signs:[SIGNW,SIGNP]};
}});
