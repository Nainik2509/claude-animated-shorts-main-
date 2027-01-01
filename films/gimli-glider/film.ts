import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import * as PR from '../../engine/tprops';
import * as P2 from '../../engine/props2';
import {glyph} from '../../engine/jet';
import {sparks,dust} from '../../engine/fx';
import words0 from './audio/words-tight.json';
// "Both Engines Died at 41,000 Feet (The Gimli Glider)": Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(43.4);
const PUNCT:Record<number,string>={4:'.',7:'.',10:'.',13:'.',25:'.',30:'.',38:'.',49:'.',51:'.',55:'.',64:'.',78:'.',85:'.',89:'.',95:',',103:'.',107:'.',109:'.',116:'.',118:',',119:',',121:'?',131:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;   // frame-exact, so scene switches land with the cuts
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const add3=(a:P,b:P):P=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
// ---- shot starts (word index in words-tight.json)
const S_FLIGHT=T(5),S_NEW=T(8),S_BOARD=T(11),S_GAUGE=T(14),S_DIP=T(20),S_METRIC=T(26),S_SWAP=T(31),S_TANK=T(39),S_SIL=T(50),S_CLIP=T(52),S_CAPT=T(56),
 S_GL1=T(65),S_GL2=T(72),S_RUN=T(79),S_CAR=T(86),S_HI=T(90),S_SLIP=T(96),S_TOUCH=T(104),S_SAFE=T(108),S_UNIT=T(110),S_ASK=T(117),S_CTA=T(122);
const FX0=100,DX=200,GX=300,AFX=500,RX=1000;      // stations: fuel apron, demo stage, glider field, glide landscape, racetrack runway
const std=PR.std,bx=PR.bx;
const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
function label(txt:string,bg:string,w:number,h:number,fg='#ffffff',edge='#ffd23f'){const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,edge)(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.62,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.4]},bloom:.4});
camera.far=420;camera.updateProjectionMatrix();
const L_DAY={h:['#fff6e4','#9ab0d8'] as [string,string],hi:1.25,k:'#fff1d2',ki:2.6,kp:[-6,12,12,0,0] as number[],r:'#bcd8ff',ri:.6,env:.9,bg:'#7fc2ff',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.3,.6,.7]};
const L_NAVY={...L_DAY,h:['#fff4e4','#8a8098'] as [string,string],hi:1.05,ki:2.3,bg:'#16264f'};
// ================= SHARED: sky dome, jets, tags =================
const DOME=P2.skyDome();scene.add(DOME);
const JET=P2.makeAirliner();scene.add(JET.g);JET.g.visible=false;
const JET2=P2.makeAirliner();scene.add(JET2.g);JET2.g.visible=false;JET2.setGear(true);
const fxGroup=new THREE.Group();scene.add(fxGroup);
const FXL:any[]=[];
// ================= SKY station (shots 1-4, 10) =================
const SKY=new THREE.Group();scene.add(SKY);
for(let i=0;i<46;i++){const c=P2.cloud(i*7,2.4+rnd(i)*2.4);const far=i%3!==0;c.position.set(-110+rnd(i+1)*420,-34+rnd(i+2)*60,far?-95+rnd(i+3)*60:(14+rnd(i+4)*26)*(rnd(i+9)>.5?1:-1));if(!far&&Math.abs(c.position.y)<8)c.position.y+=14*(rnd(i+7)>.5?1:-1);SKY.add(c);}
const STREAK=PR.streaks(34,{x0:-30,x1:30,y0:-14,y1:14,z0:-18,z1:20},[-1,0,0],5,.09,'#ffffff',4);SKY.add(STREAK.im);
const ALT=PR.board(8.4,2.3,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'41,000 FT',w/2,h*.53,w*.9,h*.66,'#ffd23f','#08203a',900,.08);},{frame:'#2a1a12'});SKY.add(ALT.g);
const FUELB=PR.board(6.6,3.2,(c,w,h)=>{c.fillStyle='#c0201a';c.fillRect(0,0,w,h);c.strokeStyle='#fff3c0';c.lineWidth=h*.035;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,'FUEL',w*.5,h*.3,w*.8,h*.36,'#ffffff','#3a0805',900,.08);PR.fitText(c,'EMPTY: 0',w*.5,h*.72,w*.86,h*.36,'#fff3c0','#3a0805',900,.08);},{frame:'#2a1a12'});SKY.add(FUELB.g);
const XM=[0,1].map(()=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(2.4,2.4),new THREE.MeshBasicMaterial({map:PR.tex(PR.cv(256,256,(c,w,h)=>{c.fillStyle='#d3241c';c.beginPath();c.arc(w/2,h/2,h*.46,0,7);c.fill();c.lineWidth=h*.04;c.strokeStyle='#fff';c.stroke();PR.fitText(c,'X',w/2,h*.54,w*.6,h*.72,'#ffffff','#3a0805',900,.06);})),transparent:true,toneMapped:false}));m.userData.noInk=true;m.layers.set(3);SKY.add(m);return m;});
const FLT=label('FLIGHT 143','#1c4f8a',7.6,1.8);SKY.add(FLT.g);
const NEWB=label('BRAND-NEW 767','#c0392b',8.6,1.8);SKY.add(NEWB.g);
const RPM=label('ENGINES: 0 RPM','#c0392b',8.2,1.8);SKY.add(RPM.g);
const SEATS=P2.seatMap();SKY.add(SEATS.g);
const STAR=glyph('NEW','#ffd23f','#c0392b');STAR.scale.setScalar(2.4);SKY.add(STAR);
// ================= FUEL station (shots 5-6) =================
const FUEL=new THREE.Group();FUEL.position.x=FX0;scene.add(FUEL);
{const ap=new THREE.Mesh(new THREE.PlaneGeometry(220,120),new THREE.MeshStandardMaterial({map:P2.asphaltTex(),roughness:.95}));ap.rotation.x=-Math.PI/2;ap.receiveShadow=true;ap.position.set(0,0,-10);ap.userData.noInk=true;FUEL.add(ap);
 for(let i=-6;i<6;i++){const d=new THREE.Mesh(new THREE.PlaneGeometry(6,.5),new THREE.MeshBasicMaterial({color:new THREE.Color('#ffd23f').multiplyScalar(1.2),toneMapped:false}));d.rotation.x=-Math.PI/2;d.position.set(i*12,.02,-4);d.userData.noInk=true;FUEL.add(d);}}
const TANK1=new THREE.Group();FUEL.add(TANK1);TANK1.position.set(7,0,.5);
{bx(6.4,1.8,3.4,std('#d94a3a',.5),0,.9,0,TANK1);bx(6.5,.3,3.5,std('#f2ede0',.5),0,1.95,0,TANK1);const hatch=PR.cyl(.7,.7,.26,std('#cfd6e2',.3,.6),2.0,2.2,.4,TANK1,20);void hatch;
 const sg=PR.board(3.4,1.0,(c,w,h)=>{PR.frameDraw('#fff3c0','#d94a3a')(c,w,h);PR.fitText(c,'FUEL',w/2,h/2,w*.8,h*.7,'#c0392b','#ffffff',900,.05);},{frame:'#2a1a12'});sg.g.position.set(-.8,.9,1.75);sg.g.scale.setScalar(.85);TANK1.add(sg.g);}
const drawGauges=(blink:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#1a1d28';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);
 PR.fitText(c,'FUEL GAUGES',w*.5,h*.12,w*.8,h*.15,'#ffffff','#050a18',900,.08);
 for(let i=0;i<3;i++){const cx=w*(.2+.3*i),cy=h*.55,R=h*.24;c.fillStyle='#e9ecf3';c.beginPath();c.arc(cx,cy,R,0,7);c.fill();c.strokeStyle='#14101c';c.lineWidth=R*.1;c.stroke();
  c.strokeStyle='#14101c';c.lineWidth=R*.06;for(let a=0;a<=6;a++){const t=Math.PI*(1.0+a/6);c.beginPath();c.moveTo(cx+Math.cos(t)*R*.72,cy+Math.sin(t)*R*.72);c.lineTo(cx+Math.cos(t)*R*.9,cy+Math.sin(t)*R*.9);c.stroke();}
  c.fillStyle='rgba(0,0,0,.18)';c.fillRect(cx-R*.95,cy-R*.95,R*1.9,R*.95);
  c.strokeStyle='#d3241c';c.lineWidth=R*.14;c.lineCap='round';c.beginPath();c.moveTo(cx,cy);c.lineTo(cx-R*.8,cy+R*.05);c.stroke();
  PR.fitText(c,'---',cx,cy-R*.35,R*1.2,R*.5,blink?'#d3241c':'#7a1a14','#ffffff',900,.1);}
 c.fillStyle=blink?'#ff3a2a':'#8a1a14';c.fillRect(w*.08,h*.84,w*.84,h*.12);PR.fitText(c,'FAILED',w*.5,h*.9,w*.8,h*.11,'#ffffff','#3a0805',900,.06);};
const GAU=PR.board(6.8,4.0,drawGauges(1),{frame:'#2a1a12',legH:1.8});FUEL.add(GAU.g);GAU.g.position.set(-3.4,2.4,3.4);let gaugeK=-1;
const STICK=new THREE.Group();FUEL.add(STICK);
{const sc=PR.cv(128,512,(c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);c.fillStyle='#20142a';for(let i=0;i<=10;i++){const y=h*(1-i/10);c.fillRect(0,y-h*.006,i%5===0?w*.9:w*.5,h*.012);}for(const [i,tx] of[[2,'2'],[4,'4'],[6,'6'],[8,'8']] as [number,string][])PR.fitText(c,tx,w*.68,h*(1-i/10)-h*.04,w*.5,h*.06,'#20142a','#ffd23f',900,.02);});
 const st=new THREE.Mesh(new THREE.BoxGeometry(.55,3.0,.12),new THREE.MeshBasicMaterial({map:PR.tex(sc),toneMapped:false}));st.userData.noInk=true;STICK.add(st);
 const wet=new THREE.Mesh(new THREE.BoxGeometry(.58,1.15,.14),new THREE.MeshBasicMaterial({color:new THREE.Color('#ff8a1f').multiplyScalar(1.15),toneMapped:false,transparent:true,opacity:.92}));wet.position.y=-1.5+.575;wet.userData.noInk=true;STICK.add(wet);}
const DRIPS=[0,1,2].map(i=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.12,10,8),new THREE.MeshBasicMaterial({color:new THREE.Color('#ff8a1f').multiplyScalar(1.2),toneMapped:false}));m.userData.noInk=true;FUEL.add(m);return m;});
const MEAS=label('BY HAND','#1c7a3e',5.2,1.3);FUEL.add(MEAS.g);
// ================= DEMO stage (shots 7-9, 11) =================
const DEMO=new THREE.Group();DEMO.position.x=DX;scene.add(DEMO);
{const slab=bx(18,.4,12,std('#2b3d6e',.8),0,.2,0,DEMO);slab.receiveShadow=true;}
{const bg=new THREE.Mesh(new THREE.PlaneGeometry(90,60),new THREE.MeshBasicMaterial({map:PR.tex(PR.cv(512,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#0e1c44');g.addColorStop(.6,'#1a3a78');g.addColorStop(1,'#2a5a98');c.fillStyle=g;c.fillRect(0,0,w,h);for(let i=0;i<46;i++){c.fillStyle=`rgba(255,${200+i%50},120,${.05+.06*((i*7)%5)/5})`;c.beginPath();c.arc(((i*97)%100)/100*w,((i*53)%100)/100*h,10+(i*13)%34,0,7);c.fill();}})),toneMapped:false}));bg.position.set(0,12,-16);bg.userData.noInk=true;bg.layers.set(3);DEMO.add(bg);}
const METB=PR.board(7.2,3.2,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'METRIC',w/2,h*.34,w*.86,h*.4,'#ffffff','#08203a',900,.08);
 c.fillStyle='#ffd23f';c.fillRect(w*.08,h*.62,w*.84,h*.14);c.fillStyle='#20142a';for(let i=0;i<=20;i++)c.fillRect(w*.08+w*.84*i/20-2,h*.62,4,h*(i%5===0?.14:.07));
 PR.fitText(c,'KG   L   M',w/2,h*.86,w*.7,h*.14,'#ffd23f','#08203a',900,.08);},{frame:'#2a1a12',legH:1.6});DEMO.add(METB.g);
const mkNum=(unit:string,bg:string)=>PR.board(6.6,4.0,(c,w,h)=>{PR.frameDraw(bg,'#ffd23f')(c,w,h);PR.fitText(c,'1.77',w/2,h*.4,w*.88,h*.52,'#ffffff','#14101c',900,.07);PR.fitText(c,unit,w/2,h*.8,w*.8,h*.24,'#ffd23f','#14101c',900,.08);},{frame:'#2a1a12',legH:1.4});
const NUM_LB=mkNum('LB / L','#a84a00'),NUM_KG=mkNum('KG / L','#1c4f8a');
const NUMP=[new THREE.Group(),new THREE.Group()];NUMP[0].add(NUM_LB.g);NUMP[1].add(NUM_KG.g);NUMP.forEach(p=>DEMO.add(p));
const KGQ=label('KG?','#c0392b',3.4,1.9);DEMO.add(KGQ.g);
const LBQ=label('POUNDS','#a84a00',3.8,1.3);DEMO.add(LBQ.g);
const TANK=P2.fuelTank();DEMO.add(TANK.g);TANK.g.position.set(0,.4,0);
const SIGN_T=brandSign({w:7.0,h:1.5,style:'banner',bg:'#ffd23f',glow:1.08,doubleSided:true});DEMO.add(SIGN_T);
const NEEDED=label('NEEDED: 100%','#c0392b',5.4,1.1);DEMO.add(NEEDED.g);
const HALF=label('45%','#a84a00',3.2,1.7);DEMO.add(HALF.g);
const LESS=label('LESS THAN HALF','#c0392b',6.6,1.2);DEMO.add(LESS.g);
const CLIP=PR.board(7.2,8.4,()=>{},{frame:'#2a1a12',legH:0});DEMO.add(CLIP.g);let clipK=-1;
const drawClip=(n:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#f6f1e3';c.fillRect(0,0,w,h);c.fillStyle='#1f6fd0';c.fillRect(0,0,w,h*.14);PR.fitText(c,'EMERGENCY CHECKLIST',w/2,h*.07,w*.9,h*.07,'#ffffff','#08203a',900,.06);
 const rows=['ENGINE FIRE','ENGINE FAIL','FUEL LEAK'];rows.forEach((r,i)=>{const y=h*(.24+.13*i);c.fillStyle='#e6e1d2';c.fillRect(w*.06,y-h*.05,w*.88,h*.1);PR.fitText(c,r,w*.38,y,w*.5,h*.075,'#20142a','#f6f1e3',900,.02);
  if(n>=1){c.strokeStyle='#1c7a3e';c.lineWidth=h*.014;c.lineCap='round';c.lineJoin='round';c.beginPath();c.moveTo(w*.78,y);c.lineTo(w*.82,y+h*.03);c.lineTo(w*.9,y-h*.035);c.stroke();}});
 if(n>=2){c.fillStyle='#c0201a';c.fillRect(w*.04,h*.64,w*.92,h*.14);PR.fitText(c,'BOTH ENGINES OUT',w/2,h*.71,w*.86,h*.085,'#ffffff','#3a0805',900,.06);}
 if(n>=3){PR.fitText(c,'?',w/2,h*.89,w*.5,h*.2,'#c0201a','#f6f1e3',900,.06);}};
// ================= FIELD station (shot 12) =================
const FIELD=new THREE.Group();FIELD.position.x=GX;scene.add(FIELD);
{const gr=new THREE.Mesh(new THREE.PlaneGeometry(260,200),new THREE.MeshStandardMaterial({map:P2.grassTex([5,4]),color:'#b8c8b0',roughness:.95}));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;gr.userData.noInk=true;FIELD.add(gr);
 for(let i=0;i<7;i++){const h=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),std(['#3f9a46','#52b04c','#2f8a50'][i%3],.9,0,.08));h.scale.set(26+rnd(i)*20,6+rnd(i+2)*8,16);h.position.set(-70+i*24,-1,-48-rnd(i+4)*14);h.userData.noInk=true;FIELD.add(h);}}
for(let i=0;i<9;i++){const c=P2.cloud(i*5+1,2.6+rnd(i)*2);c.position.set(-80+i*22,34+rnd(i+3)*20,-70-rnd(i+5)*40);FIELD.add(c);}
const GLIDER=P2.makeSailplane();GLIDER.position.set(-2.5,.75,-3.6);GLIDER.rotation.y=.22;FIELD.add(GLIDER);
const GPILOT=label('GLIDER PILOT','#1c4f8a',7.4,1.7);FIELD.add(GPILOT.g);
const SIGN_F=brandSign({w:8.4,h:1.8,style:'banner',bg:'#ffd23f',glow:1.08});FIELD.add(SIGN_F);
// ================= AIRFIELD glide landscape (shots 13-14) =================
const AF=new THREE.Group();AF.position.x=AFX;scene.add(AF);
{const gr=new THREE.Mesh(new THREE.PlaneGeometry(1400,900),new THREE.MeshStandardMaterial({map:P2.fieldsTex([9,6]),color:'#c4cfc0',roughness:.95}));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;gr.userData.noInk=true;gr.position.set(200,0,0);AF.add(gr);
 const rw=new THREE.Mesh(new THREE.PlaneGeometry(190,16),new THREE.MeshStandardMaterial({map:P2.asphaltTex(),roughness:.9}));rw.rotation.x=-Math.PI/2;rw.position.set(430,.05,0);rw.receiveShadow=true;rw.userData.noInk=true;AF.add(rw);
 for(let i=0;i<14;i++){const d=new THREE.Mesh(new THREE.PlaneGeometry(7,.7),new THREE.MeshBasicMaterial({color:'#ffffff',toneMapped:false}));d.rotation.x=-Math.PI/2;d.position.set(345+i*13,.1,0);d.userData.noInk=true;AF.add(d);}
 for(let i=0;i<5;i++)bx(14,5+i%2*2,9,std(['#d9d2c0','#c9d2de','#e5432a'][i%3],.6),360+i*22,2.6,-26-(i%2)*6,AF);
 const gm=PR.board(40,11,(c,w,h)=>{PR.frameDraw('#1c7a3e','#ffd23f')(c,w,h);PR.fitText(c,'GIMLI',w/2,h/2,w*.9,h*.7,'#ffffff','#08203a',900,.07);},{frame:'#2a1a12',legH:5});gm.g.position.set(320,9,-14);AF.add(gm.g);}
for(let i=0;i<14;i++){const c=P2.cloud(i*9+2,3+rnd(i)*2.5);c.position.set(-100+i*55,70+rnd(i+2)*26,-120-rnd(i+4)*80);AF.add(c);}
const CNT=label('17 MIN','#1c4f8a',6.2,1.7);scene.add(CNT.g);let cntK=-1;
const drawCnt=(n:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,`${n} MIN`,w*.5,h*.34,w*.88,h*.5,'#ffffff','#08203a',900,.08);PR.fitText(c,'NO POWER',w*.5,h*.78,w*.8,h*.26,'#ffd23f','#08203a',900,.08);};
CNT.redraw(drawCnt(0));
// ================= RACETRACK runway (shots 15-23) =================
const RW=new THREE.Group();RW.position.x=RX;scene.add(RW);
{const gr=new THREE.Mesh(new THREE.PlaneGeometry(700,320),new THREE.MeshStandardMaterial({map:P2.grassTex([14,6]),color:'#b8c8b0',roughness:.95}));gr.rotation.x=-Math.PI/2;gr.receiveShadow=true;gr.userData.noInk=true;gr.position.set(110,0,0);RW.add(gr);
 const rw=new THREE.Mesh(new THREE.PlaneGeometry(500,15),new THREE.MeshStandardMaterial({map:P2.asphaltTex(),roughness:.9}));rw.rotation.x=-Math.PI/2;rw.position.set(110,.04,0);rw.receiveShadow=true;rw.userData.noInk=true;RW.add(rw);
 for(let i=0;i<40;i++){const d=new THREE.Mesh(new THREE.PlaneGeometry(5,.5),new THREE.MeshBasicMaterial({color:'#ffffff',toneMapped:false}));d.rotation.x=-Math.PI/2;d.position.set(-130+i*13,.08,0);d.userData.noInk=true;RW.add(d);}
 for(let i=0;i<34;i++)for(const s of[-1,1]){const bxp=-20+i*7.2;if(bxp>112&&bxp<190)continue;}
 for(let i=0;i<34;i++)for(const s of[-1,1])if(!((-20+i*7.2)>112&&(-20+i*7.2)<190))bx(3.6,1.0,1.0,std(i%2?'#e5432a':'#f7f3ea',.6),-20+i*7.2,.55,s*8.4,RW);
 [[-10,-18,'#ffb400'],[16,-20,'#1f6fd0'],[60,-19,'#e5432a'],[92,-21,'#17b3a6'],[132,-19,'#ffb400'],[170,-20,'#8a4fd8']].forEach(([x,z,c],i)=>{const k=P2.camper(c as string);k.position.set(x as number,0,z as number);k.rotation.y=(i%2?.1:-.12);RW.add(k);});
 [[-2,-27],[30,-26],[76,-28],[112,-27],[150,-26]].forEach(([x,z],i)=>{const t=P2.tent(['#ff7a1a','#17b3a6','#ffd23f','#e5432a','#8a4fd8'][i]);t.position.set(x,0,z);RW.add(t);});}
for(let i=0;i<12;i++){const c=P2.cloud(i*11+3,3+rnd(i)*2.5);c.position.set(-60+i*38,40+rnd(i+2)*26,-110-rnd(i+4)*70);RW.add(c);}
const GANT=PR.board(15,2.8,(c,w,h)=>{c.fillStyle='#ffffff';c.fillRect(0,0,w,h);const n=30,cw=w/n;c.fillStyle='#14101c';for(let i=0;i<n;i++)for(let j=0;j<2;j++)if((i+j)%2===0)c.fillRect(i*cw,j*h*.12,cw,h*.12);for(let i=0;i<n;i++)for(let j=0;j<2;j++)if((i+j)%2===0)c.fillRect(i*cw,h*.76+j*h*.12,cw,h*.12);PR.fitText(c,'RACE TODAY',w/2,h/2,w*.84,h*.46,'#c0201a','#ffffff',900,.1);},{frame:'#2a1a12',legH:3.6});RW.add(GANT.g);GANT.g.position.set(62,8.2,-7.6);GANT.g.visible=false;
const CARS=['#e5432a','#ffb400','#17b3a6'].map(c=>{const g=PR.coupe(c);g.scale.setScalar(.9);g.visible=false;RW.add(g);return g;});
const mkBean=(name:string,suit:string,hair:string,hc:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit,hair,hairColor:hc,seed,...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const CROWD=[mkBean('c1','#e5432a','crop','#2a1a12',11),mkBean('c2','#17b3a6','bun-small','#6a3a1a',12),mkBean('c3','#ffb400','slick','#1a1a1a',13),mkBean('c4','#8a4fd8','ponytail-slim','#3a2418',14)];
const SAFE=label('ALL 69 SAFE','#1c7a3e',8.0,1.9);scene.add(SAFE.g);
const WRONG=label('1 WRONG UNIT','#c0392b',8.2,1.8);scene.add(WRONG.g);
const LIVES=label('69 LIVES','#c0392b',6.4,1.8);scene.add(LIVES.g);
const KILOS=label('KILOS?','#1c4f8a',5.6,2.0);scene.add(KILOS.g);const POUNDS=label('POUNDS?','#a84a00',6.4,2.0);scene.add(POUNDS.g);
const CONV=label('1 KG = 2.2 LB','#1c4f8a',8.2,1.9);scene.add(CONV.g);
const SAVEB=PR.board(4.2,1.6,(c,w,h)=>{PR.frameDraw('#c0392b','#ffd23f')(c,w,h);PR.fitText(c,'SAVE',w*.58,h*.52,w*.6,h*.62,'#ffffff','#3a0805',900,.08);c.fillStyle='#ffd23f';c.beginPath();c.moveTo(w*.08,h*.18);c.lineTo(w*.24,h*.18);c.lineTo(w*.24,h*.82);c.lineTo(w*.16,h*.68);c.lineTo(w*.08,h*.82);c.closePath();c.fill();},{frame:'#2a1a12'});SAVEB.g.visible=false;scene.add(SAVEB.g);
const HI1=label('TOO HIGH','#c0392b',6.0,1.7);scene.add(HI1.g);const HI2=label('TOO FAST','#a84a00',6.0,1.7);scene.add(HI2.g);
const SLIPB=label('THE SLIP','#1c4f8a',6.0,1.7);scene.add(SLIPB.g);
const NGB=label('NOSE GEAR','#c0392b',6.6,1.6);scene.add(NGB.g);
const SIGN_E=brandSign({w:6.4,h:1.35,style:'banner',bg:'#ffd23f',glow:1.08});scene.add(SIGN_E);
// ================= CAST =================
const HOSTSUIT='#2f63e6';
const mkHost=(name:string,seed:number,extra:any={})=>{const b=new Bean(v5({name,suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.3,y:.84}),hair:'slick',hairColor:'#3a2418',seed,...extra} as CastOptions));b.noBlinkUntil=0;scene.add(b.root);b.root.visible=false;return b;};
const CAPT=mkHost('capt',3,{hair:undefined,headwear:'cap',hairColor:'#20142a'});
const HOST=mkHost('host',5);
const WORKER=new Bean(v5({name:'worker',suit:'#ff7a1a',hair:'crop',hairColor:'#2a1a12',seed:7} as CastOptions));WORKER.noBlinkUntil=0;scene.add(WORKER.root);WORKER.root.visible=false;
const ST=POSES.stand.pose;
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
K(CAPT,0,'neutral',{...ST});K(CAPT,S_CAPT+.3,'smug',{...ST,lh:[-.3,.3,.1]},6);K(CAPT,T(62),'proud',{...POSES.proud.pose},8);K(CAPT,T(63)-.1,'smile',{...POSES.point.pose,twist:.25},8);
K(HOST,0,'neutral',{...ST});K(HOST,S_UNIT,'worry',{...ST,lh:[-.6,.8,.5]},8);K(HOST,T(115),'shock',{...ST,lh:[-.9,.8,.5],rh:[.6,.9,.3]},6);
K(HOST,S_ASK,'idea',{...ST,lh:[-1.0,.75,.45],hy:-.25},6);K(HOST,T(119),'smug',{...POSES.point.pose,twist:-.1,hy:.2},6);K(HOST,T(121),'smug',{...POSES.point.pose,twist:.3,hy:-.2},6);K(HOST,S_CTA,'beam',{...POSES.proud.pose},10);
K(WORKER,0,'neutral',{...ST});K(WORKER,S_DIP,'content',{...ST,lh:[-.55,.7,.85],hy:.1},0);K(WORKER,S_DIP+.9,'smile',{...ST,lh:[-.5,1.45,.8],lean:-.04,hy:.12},12);
CROWD.forEach((b,i)=>{K(b,0,'neutral',{...ST});K(b,S_RUN,'neutral',{...ST});K(b,T(85),'beam',{...POSES.cheer.pose},6);K(b,S_SAFE,'beam',{...POSES.cheer.pose},4);K(b,S_SAFE+.35+i*.1,'grin',{...POSES.jump.pose,air:.5},5);K(b,S_SAFE+.7+i*.1,'beam',{...POSES.cheer.pose},6);});
// ================= flight paths =================
type Pose3={pos:P,yaw:number,roll:number,pitch:number,vis:boolean,gear:boolean,col:number,pivot?:boolean};
const jetSky=(t:number):P=>[t*9,1.3*Math.sin(t*.9),0];
const AFT0=S_GL1;
const jetAF=(t:number):P=>{const s=t-AFT0;return [AFX+s*38,46-5.2*s,0];};
const GROUNDK=-1;void GROUNDK;
const A_SL=S_SLIP,A_TD=S_TOUCH;
function jetRW(t:number):Pose3{
 const base:Pose3={pos:[0,0,0],yaw:0,roll:0,pitch:0,vis:t>=S_HI,gear:true,col:0};
 if(t<S_HI)return base;
 if(t<S_SLIP){const u=(t-S_HI)/(S_SLIP-S_HI);base.pos=[RX-78+u*88,34-8*u,0];base.pitch=-.03;return base;}
 if(t<S_TOUCH){const u=clamp((t-S_SLIP)/(S_TOUCH-S_SLIP));const env=smooth(clamp((t-S_SLIP)/.35))*(1-smooth((t-(S_TOUCH-.6))/.45));
  base.pos=[RX+10+88*u,lerp(26,P2.AJGH+.25,Math.pow(u,1.5)),0];base.yaw=-.62*env;base.roll=.32*env;base.pitch=-.05*env+.05*smooth((t-(S_TOUCH-.5))/.5);return base;}
 const col=smooth((t-(S_TOUCH+.06))/.28);base.col=col;
 const u=clamp((t-S_TOUCH)/(S_SAFE-S_TOUCH));const x=RX+98+34*(1-Math.pow(1-u,2));
 base.pitch=-.17*col;base.pivot=true;base.pos=[x,0,0];return base;}
function applyJetRW(j:P2.Airliner,t:number){const p=jetRW(t);j.g.visible=p.vis;if(!p.vis)return p;
 j.setGear(p.gear);j.setCollapse(p.col);
 if(p.pivot){const th=p.pitch;const c=Math.cos(th),s=Math.sin(th);const px=-1.0,py=-P2.AJGH;const rx=px*c-py*s,ry=px*s+py*c;j.g.rotation.set(0,0,th);j.g.position.set(p.pos[0]-rx,-ry+.0,0);}
 else{j.g.rotation.set(p.roll,p.yaw,p.pitch,'YXZ');j.g.position.set(p.pos[0],p.pos[1],p.pos[2]);}
 return p;}
const noseWorld=(t:number)=>{const j=P2.makeAirliner;void j;const p=jetRW(t);const th=p.pitch;const c=Math.cos(th),s=Math.sin(th);const nx=15,ny=-1.4;const rx=nx*c-ny*s,ry=nx*s+ny*c;let ox=p.pos[0],oy=p.pos[1];if(p.pivot){const px=-1.0,py=-P2.AJGH;const qx=px*c-py*s,qy=px*s+py*c;ox=p.pos[0]-qx;oy=-qy;}return V(ox+rx,oy+ry,0);};
// scrape sparks and dust along the slide
for(let i=0;i<7;i++){const t=S_TOUCH+.08+i*.17;const o=noseWorld(t);const a=F(t);
 FXL.push(sparks({at:a,origin:[o.x,Math.max(.2,o.y),o.z],dir:[.5,.7,0],count:i===0?60:34,spread:1.0,speed:[4,12],life:[8,18],seed:30+i}));
 FXL.push(dust({at:a,origin:[o.x,.4,o.z],count:12,size:[.5,1.2],radius:2.2,seed:40+i,ink:false,colors:['#e8d8b8','#d8c49c','#f4ead2']}));}
for(const x of[-.9,.9]){const o=V(RX+88,.5,x*3.1);FXL.push(dust({at:F(S_TOUCH-.02),origin:[o.x,o.y,o.z],count:14,size:[.7,1.6],radius:2.8,seed:55+x,ink:false,colors:['#f4ead2','#e8d8b8','#ffffff']}));}
FXL.forEach(f=>fxGroup.add(f.group));
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
type Spec={a:number,st:string,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number,rel?:(t:number)=>P,relP?:(t:number)=>P,sh?:number};
const SHOTS:Spec[]=[
 /*1 hook: jet, both engines dead*/ {a:0,st:'sky',rel:jetSky,pos:[[29,-4.8,8.4],[27.6,-4.4,8.0]],look:[[0,-.4,0],[0,-.4,0]],fov:[52,50],e:ease.out,dof:.6,sh:30},
 /*2 flight 143: dolly along the side*/ {a:S_FLIGHT,st:'sky',rel:jetSky,pos:[[-22,2,22],[14,2,22]],look:[[-8,1.5,0],[8,1.5,0]],fov:[52,52],dof:.8,sh:30},
 /*3 brand-new 767: low up at the nose*/ {a:S_NEW,st:'sky',rel:jetSky,pos:[[26,-9,6],[20,-8,10]],look:[[8,1.5,0],[6,1.2,0]],fov:[58,54],dof:.8,sh:30},
 /*4 69 on board*/ {a:S_BOARD,st:'sky',rel:jetSky,pos:[[2,6,28],[3,5.4,21]],look:[[0,5,6],[0,5,6]],fov:[48,46],dof:1.2},
 /*5 gauges failed*/ {a:S_GAUGE,st:'fuel',pos:[[FX0-8.5,3.4,21],[FX0-5.5,3.2,18]],look:[[FX0-3.4,1.4,3.4],[FX0-3.4,1.3,3.4]],fov:[48,46],dof:1.2},
 /*6 dipstick by hand*/ {a:S_DIP,st:'fuel',pos:[[FX0+3,3.4,14.5],[FX0+5.5,3.6,11.5]],look:[[FX0+9.4,2.8,.5],[FX0+9.9,3.0,.5]],fov:[48,44],dof:1.4},
 /*7 metric*/ {a:S_METRIC,st:'demo',pos:[[DX-7,4.4,17.5],[DX-3,4.0,15]],look:[[DX,2.5,0],[DX,2.6,0]],fov:[50,48],dof:1.4},
 /*8 pounds taken for kilograms*/ {a:S_SWAP,st:'demo',pos:[[DX+6.5,4.6,17],[DX+2.8,4.2,14.5]],look:[[DX,3.0,0],[DX,3.0,0]],fov:[50,48],dof:1.4},
 /*9 tank, less than half*/ {a:S_TANK,st:'demo',pos:[[DX-4,4.2,17.5],[DX-2,4.8,16]],look:[[DX,5.8,0],[DX,6.0,0]],fov:[52,50],dof:1.2},
 /*10 silence*/ {a:S_SIL,st:'sky',rel:jetSky,pos:[[-30,3.5,24],[-27,2.6,21]],look:[[1,0,0],[1,-.1,0]],fov:[54,50],dof:.6,sh:30},
 /*11 no checklist*/ {a:S_CLIP,st:'demo',pos:[[DX+4,3.6,23],[DX+2,3.4,20]],look:[[DX,3.4,0],[DX,3.3,0]],fov:[50,47],dof:1.4},
 /*12 captain, glider pilot*/ {a:S_CAPT,st:'field',pos:[[GX-3,3.4,20],[GX+1.5,3.8,17]],look:[[GX+.3,3.4,0],[GX+.5,3.6,0]],fov:[52,48],dof:1.5},
 /*13 glide, side tracking*/ {a:S_GL1,st:'af',rel:(t)=>[jetAF(t)[0]-AFX,jetAF(t)[1],0],pos:[[AFX-18,-9,46],[AFX-8,-7,40]],look:[[AFX,0,0],[AFX+3,0,0]],fov:[50,50],dof:.8,sh:40},
 /*14 glide toward the old air base*/ {a:S_GL2,st:'af',rel:(t)=>[jetAF(t)[0]-AFX,jetAF(t)[1],0],pos:[[AFX-46,8,8],[AFX-40,6,6]],look:[[AFX+150,-38,-3],[AFX+170,-40,-3]],fov:[56,52],dof:.8,sh:40},
 /*15 racetrack wide*/ {a:S_RUN,st:'rwy',pos:[[RX+8,6,31],[RX+30,4.6,27]],look:[[RX+40,2.6,0],[RX+54,2.6,0]],fov:[56,52],dof:.9,sh:50},
 /*16 a race was on: cars rush the lens*/ {a:S_CAR,st:'rwy',pos:[[RX+92,1.6,4.5],[RX+86,1.8,3.2]],look:[[RX+30,2.2,0],[RX+36,2.4,0]],fov:[58,60],dof:.9,sh:50},
 /*17 high and fast*/ {a:S_HI,st:'rwy',rel:(t)=>[jetRW(t).pos[0]-RX,jetRW(t).pos[1]-26,0],relP:(t)=>[.45*(jetRW(t).pos[0]-RX),0,0],pos:[[RX-26,3,46],[RX-22,6,46]],look:[[RX+4,26,0],[RX+4,26,0]],fov:[56,54],dof:.8,sh:50},
 /*18 the slip*/ {a:S_SLIP,st:'rwy',pos:[[RX+58,3.4,38],[RX+70,3.2,33]],look:[[RX+30,16,0],[RX+84,6,0]],fov:[52,50],dof:.8,sh:50},
 /*19 touchdown, nose gear collapses*/ {a:S_TOUCH,st:'rwy',rel:(t)=>[jetRW(t).pos[0]-RX,0,0],pos:[[RX+6,2.2,27],[RX+10,2.8,24]],look:[[RX+8,3.2,0],[RX+10,3.0,0]],fov:[52,48],dof:.9,sh:50},
 /*20 everyone survived*/ {a:S_SAFE,st:'rwy',pos:[[RX+168,3.2,16],[RX+160,3.6,12]],look:[[RX+134,4.2,1],[RX+138,4.4,1]],fov:[56,54],dof:1.3,sh:50},
 /*21 one wrong unit*/ {a:S_UNIT,st:'rwy',pos:[[RX+158,3.4,21],[RX+153,3.8,18]],look:[[RX+144,4.8,2],[RX+142,5.0,2]],fov:[52,48],dof:1.3,sh:50},
 /*22 kilos or pounds*/ {a:S_ASK,st:'rwy',pos:[[RX+150,3.8,22],[RX+148,4.0,19.5]],look:[[RX+145,5.4,2.5],[RX+145,5.5,2.5]],fov:[48,46],dof:1.3,sh:50},
 /*23 save this*/ {a:S_CTA,st:'rwy',pos:[[RX+146,5.0,17],[RX+144,5.6,20]],look:[[RX+146,6.4,2.5],[RX+145,6.8,2.5]],fov:[50,50],e:ease.inOut,dof:1.3,sh:50},
];
const CUT=SHOTS.map(s=>s.a);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const t=f/30;const k=(s.e||ease.drift)(clamp((t-a)/(b-a)));const o=s.rel?s.rel(t):[0,0,0] as P;const op=s.relP?s.relP(t):o;return cam(add3(lerp3(s.pos[0],s.pos[1],k),op),add3(lerp3(s.look[0],s.look[1],k),o),lerp(s.fov[0],s.fov[1],k),s.dof??1.2);}};});
const cutFrames=CUT.map(F);
const shotAt=(t:number)=>{let i=0;for(let k=0;k<CUT.length;k++)if(t>=CUT[k])i=k;return i;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const face=(o:THREE.Object3D)=>o.quaternion.copy(camera.quaternion);
const show=(b:{g:THREE.Group},v:boolean,t:number,t0:number,x:number,y:number,z:number,k=1)=>{b.g.visible=v;if(v){b.g.position.set(x,y,z);b.g.scale.setScalar(k*popS(t,t0));face(b.g);}};
const showO=(o:THREE.Object3D,v:boolean,t:number,t0:number,p:P,k=1)=>{o.visible=v;if(v){o.position.set(...p);o.scale.setScalar(k*popS(t,t0));face(o);}};
const ov=(b:{g:THREE.Group},v:boolean,t:number,t0:number,fx:number,fy:number,dist:number,k:number)=>{const q=camera.quaternion;const p=camera.position.clone().addScaledVector(V(0,0,-1).applyQuaternion(q),dist).addScaledVector(V(1,0,0).applyQuaternion(q),fx).addScaledVector(V(0,1,0).applyQuaternion(q),fy);show(b,v,t,t0,p.x,p.y,p.z,k);};
function place(f:number){const t=f/30;const si=shotAt(t),st=SHOTS[si].st;
 SKY.visible=st==='sky';FUEL.visible=st==='fuel';DEMO.visible=st==='demo';FIELD.visible=st==='field';AF.visible=st==='af';RW.visible=st==='rwy';DOME.visible=st!=='demo';
 DOME.position.copy(camera.position);
 // ---------- SKY
 const jp=jetSky(t);
 if(st==='sky'){JET.g.visible=true;JET.setGear(false);JET.setCollapse(0);JET.g.position.set(...jp);JET.g.rotation.set(.05*Math.sin(t*.7)+.06,0,-.03+.02*Math.sin(t*.5),'YXZ');JET.anim(t,win(t,S_SIL-.3,S_CLIP)?1.25:1);}
 else if(st==='af'){JET.g.visible=true;const p=jetAF(t);JET.setGear(false);JET.setCollapse(0);JET.g.position.set(...p);JET.g.rotation.set(.04*Math.sin(t*.8),0,-.07,'YXZ');JET.anim(t,1);}
 else if(st==='rwy'){applyJetRW(JET,t);JET.anim(t,0);}
 else JET.g.visible=false;
 if(st==='fuel'){JET2.g.visible=true;JET2.g.position.set(FX0-14,P2.AJGH,-30);JET2.g.rotation.set(0,.12,0);JET2.anim(t,0);}else JET2.g.visible=false;
 STREAK.update(t,win(t,S_SIL,S_CLIP)?0:70,win(t,S_SIL,S_CLIP)?0:1,1);STREAK.im.position.set(jp[0],jp[1],jp[2]);STREAK.im.visible=st==='sky';
 {const sv=st==='sky';
  const ab=win(t,0,S_FLIGHT);show(ALT,sv&&ab,t,-1,jp[0]-1,jp[1]+11.8,jp[2]+4,.9);
  const fb=win(t,0,S_FLIGHT);show(FUELB,sv&&fb,t,-1,jp[0]-1,jp[1]+7.4,jp[2]+4,.85);if(fb){const bl=1+.28*Math.max(0,Math.sin(t*13));(FUELB.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1*bl);}
  XM.forEach((m,i)=>{m.visible=sv&&(win(t,0,S_FLIGHT)||win(t,S_SIL,S_CLIP));if(m.visible){const s=i?-1:1;m.position.set(jp[0]+4.2,jp[1]-1.2,jp[2]+s*5.4);m.scale.setScalar(.95+.12*Math.sin(t*9+i));face(m);}});
  show(FLT,sv&&win(t,S_FLIGHT,S_NEW),t,S_FLIGHT,jp[0]+lerp(-8,8,clamp((t-S_FLIGHT)/(S_NEW-S_FLIGHT))),jp[1]+8.2,jp[2]+3,.9);
  show(NEWB,sv&&win(t,S_NEW,S_BOARD),t,S_NEW,jp[0]+12,jp[1]+7.4,jp[2]+4,.85);
  STAR.visible=false;if(STAR.visible){STAR.position.set(jp[0]+16,jp[1]+3.2,jp[2]+3.6);STAR.scale.setScalar(1.15*popS(t,T(9)));face(STAR);}
  const sb=win(t,S_BOARD,S_GAUGE);SEATS.g.visible=sv&&sb;if(sb){SEATS.g.position.set(jp[0]+1,jp[1]+5.6,jp[2]+6);face(SEATS.g);SEATS.g.scale.setScalar(popS(t,S_BOARD,1.05,.35));SEATS.set(Math.round(69*smooth((t-S_BOARD)/.8)));}
  show(RPM,sv&&win(t,S_SIL,S_CLIP),t,S_SIL+.1,jp[0]-1.5,jp[1]+8.2,jp[2]+5,.95);}
 // ---------- FUEL
 if(st==='fuel'){const bl=Math.floor(t*4)%2;if(bl!==gaugeK){gaugeK=bl;GAU.redraw(drawGauges(bl));}
  WORKER.root.visible=win(t,S_DIP,S_METRIC);WORKER.root.position.set(FX0+10.4,0,1.2);WORKER.root.rotation.set(0,.1,0);if(WORKER.root.visible){WORKER.setFrame(f);WORKER.root.updateMatrixWorld(true);}
  const hand=WORKER.hands[0];const hp=hand?hand.getWorldPosition(V()):V(FX0+9,3.3,-1.5);
  const lift=smooth((t-S_DIP)/.85);STICK.visible=t>=S_DIP;STICK.position.set(hp.x-FX0-.05,hp.y-1.0,hp.z+.1);STICK.rotation.set(0,0,0);
  DRIPS.forEach((d,i)=>{const v=t>S_DIP+.95&&t<S_METRIC;d.visible=v;if(v){const u=((t-S_DIP-.95)*1.5+i/3)%1;d.position.set(STICK.position.x,STICK.position.y-1.6-u*1.7,STICK.position.z+.1);d.scale.setScalar(.7+.5*(1-u));}});void lift;
  show(MEAS,win(t,T(23),S_METRIC),t,T(23),10.2,6.4,-.5,.55);}
 // ---------- DEMO
 if(st==='demo'){
  const met=win(t,S_METRIC,S_SWAP);METB.g.visible=met;METB.g.position.set(0,3.4,0);METB.g.scale.setScalar(popS(t,S_METRIC));
  const num=t>=S_SWAP&&t<S_TANK;const flip=smooth((t-T(34))/.28);
  NUMP[0].visible=num&&flip<.5;NUMP[1].visible=num&&flip>=.5;
  NUMP[0].position.set(0,3.8,0);NUMP[1].position.set(0,3.8,0);NUMP[0].rotation.y=flip*Math.PI;NUMP[1].rotation.y=(flip-1)*Math.PI;
  NUMP.forEach(p=>p.scale.setScalar(popS(t,S_SWAP,1.04,.3)));
  LBQ.g.visible=false;
  {const Rv=V(1,0,0).applyQuaternion(camera.quaternion);const p=V(DX,3.2,2).addScaledVector(Rv,2.6);show(KGQ,num&&t>=T(38),t,T(38),p.x-DX,p.y,p.z,.62);}
  // tank
  const tk=win(t,S_TANK,S_SIL);TANK.g.visible=tk;SIGN_T.visible=tk;
  if(tk){const lvl=.45*smooth((t-S_TANK-.4)/1.05);TANK.setLevel(lvl);TANK.outline.visible=true;TANK.outline.scale.setScalar(Math.max(.001,smooth((t-S_TANK)/.2)));
   SIGN_T.position.set(0,10.8,-.5);face(SIGN_T);
   show(NEEDED,true,t,S_TANK+.1,-.2,8.0,2.1,.7);
   show(HALF,t>=T(45),t,T(45),1.7,3.0,3.2,.6);LESS.g.visible=false;}
  else{NEEDED.g.visible=false;HALF.g.visible=false;LESS.g.visible=false;}
  const cl=win(t,S_CLIP,S_CAPT);CLIP.g.visible=cl;if(cl){CLIP.g.position.set(0,5.0,0);CLIP.g.scale.setScalar(popS(t,S_CLIP,1.03,.3));
   const n=t>=T(55)?3:t>=T(53)?2:t>=S_CLIP+.12?1:0;if(n!==clipK){clipK=n;CLIP.redraw(drawClip(n));}}
  }
 // ---------- FIELD
 if(st==='field'){CAPT.root.visible=true;CAPT.root.position.set(GX+3.2,0,1.6);CAPT.root.rotation.set(0,-.3,0);
  show(GPILOT,t>=T(63)-.05,t,T(63),-.2,5.4,2.6,.62);
  SIGN_F.visible=true;SIGN_F.position.set(.5,9.4,-5);face(SIGN_F);
  GLIDER.position.y=.75+.03*Math.sin(t*1.7);}
 else CAPT.root.visible=false;
 // ---------- AF (glide)
 {const gl=st==='af';CNT.g.visible=gl;if(gl){const p=jetAF(t);CNT.g.position.set(p[0]+2,p[1]+10.5,p[2]+8);face(CNT.g);CNT.g.scale.setScalar(1.1);
   const n=Math.round(17*smooth((t-T(70))/1.3));if(n!==cntK){cntK=n;CNT.redraw(drawCnt(n));}}}
 // ---------- RWY
 const rw=st==='rwy';
 {const jr=jetRW(t);const jx=jr.pos[0],jy=jr.pos[1];
  GANT.g.visible=rw&&t>=T(85)&&t<S_HI;if(GANT.g.visible){GANT.g.scale.setScalar(.62*popS(t,T(85),1.03,.4));}
  const lane=[-3.4,0,3.4],sp=[36,32,29],x0=[-10,-30,-52];
  CARS.forEach((c,i)=>{const v=rw&&t>=S_RUN+.55&&t<S_HI;c.visible=v;if(v){const tt=t-(S_RUN+.55);c.position.set(x0[i]+tt*sp[i],0,lane[i]);c.rotation.set(0,0,0);c.position.y=0+.04*Math.sin(t*40+i);}});
  CROWD.forEach((b,i)=>{const v=rw&&(win(t,S_RUN,S_CAR+1.05)||win(t,S_SAFE,S_UNIT));b.root.visible=v;if(v){if(t<S_HI)b.root.position.set(RX+50+i*5.2,0,-11.4+i%2*.8);else b.root.position.set(RX+150+i*3.1-3,0,[-2.5,4.8,-5,2.2][i]);b.root.rotation.set(0,t<S_HI?.15:-.3+i*.12,0);}});
  const jv=rw&&t>=S_HI;
  show(HI1,jv&&win(t,T(93),T(95)),t,T(93),jx+1,jy+8.5,6,.95);show(HI2,jv&&win(t,T(95),S_SLIP),t,T(95),jx+1,jy+8.5,6,.95);
  ov(SLIPB,jv&&win(t,T(97),T(101)+.9),t,T(97),0,6.2,24,.95);
  show(NGB,jv&&win(t,T(105),S_SAFE),t,T(105),jx+9,8.6,-6,1.5);
  ov(SAFE,rw&&win(t,S_SAFE,S_UNIT),t,S_SAFE,0,6.0,20,.85);
  show(WRONG,rw&&win(t,S_UNIT,T(115)),t,S_UNIT,RX+146,9.6,6,.7);show(LIVES,rw&&win(t,T(115),S_ASK),t,T(115),RX+146,9.6,6,.74);
  {const Rv=V(1,0,0).applyQuaternion(camera.quaternion);const Lk=V(RX+145,8.6,2.5);const k1=Lk.clone().addScaledVector(Rv,-2.3),k2=Lk.clone().addScaledVector(Rv,2.3);show(KILOS,rw&&win(t,T(119),S_CTA),t,T(119),k1.x,k1.y,k1.z,.5);show(POUNDS,rw&&win(t,T(121),S_CTA),t,T(121),k2.x,k2.y,k2.z,.5);}
  show(CONV,rw&&t>=S_CTA,t,S_CTA,RX+145.5,10.9,6,.62);
  SAVEB.g.visible=rw&&t>=S_CTA+.5;if(SAVEB.g.visible){ov(SAVEB,SAVEB.g.visible,t,S_CTA+.5,-2.5,-1.4,14,.42);}
  SIGN_E.visible=rw&&t>=S_CTA;if(SIGN_E.visible){SIGN_E.position.set(RX+145.5,8.2,4);face(SIGN_E);}
  HOST.root.visible=rw&&t>=S_UNIT;if(HOST.root.visible){HOST.root.position.set(RX+145,0,3.4);HOST.root.rotation.set(0,-.08,0);}}
 if(!rw)HOST.root.visible=false;
}
function probe(){const res:any[]=[];
 const test=(id:string,o:THREE.Object3D)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const box=new THREE.Box3().setFromObject(o);const c=box.getCenter(V());const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(camera.position).toFixed(1)});};
 test('sign-tank',SIGN_T);test('sign-field',SIGN_F);test('sign-end',SIGN_E);if(CAPT.root.visible)test('shirt-capt',CAPT.torso);if(HOST.root.visible)test('shirt-host',HOST.torso);
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;
 const st=SHOTS[shotAt(t)].st;look(st==='demo'?L_NAVY:L_DAY);
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);
 place(f);scene.updateMatrixWorld(true);
 FXL.forEach(x=>x.update(f));
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const sh=SHOTS[shotAt(t)].sh??16;const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==sh){Object.assign(shc,{left:-sh,right:sh,top:sh,bottom:-sh,far:90+sh});shc.updateProjectionMatrix();}
 for(const b of[CAPT,HOST,WORKER,...CROWD])if(b.root.visible)b.setFrame(f);scene.updateMatrixWorld(true);
 Ty.heads[f]=headBoxes([CAPT,HOST,WORKER,...CROWD].filter(b=>b.root.visible),camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
