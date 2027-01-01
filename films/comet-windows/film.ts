import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,CEL,type CastOptions} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,shake,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,debris,smoke,splash,sparks,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryEnv,warmLibrary,libraryMaterial} from '../../templates/library/library';
import * as PR from '../../engine/tprops';
import * as J from '../../engine/jet';
import {toonWater} from '../../engine/water';
import words0 from './audio/words.json';
// "Why Airplane Windows Have Rounded Corners" (1954 Comet fatigue): Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(34.27);
const PUNCT:Record<number,string>={4:'.',11:'.',13:',',18:'.',21:'.',24:',',28:'.',33:',',37:'.',47:',',54:'.',62:'.',72:'.',75:'.',85:',',88:'.',95:'.',99:':',105:'?',107:',',112:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const lerp=PR.lerp;
const kv=(t:number,pts:number[][])=>{if(t<=pts[0][0])return pts[0][1];for(let i=1;i<pts.length;i++){if(t<pts[i][0]){const a=pts[i-1],b=pts[i];return a[1]+(b[1]-a[1])*smooth((t-a[0])/(b[0]-a[0]));}}return pts[pts.length-1][1];};
// ---- stations. SEA: pontoon with calendar, counter, window specimen. APRON: grounded column. LAB: tank on a plinth. DEMO: host + paperclip. FINALE: signs.
const PX=-300,ZB=1.5,CALX=PX-12,PANX=PX+14;
const TC=[235,3,-8];                       // tank group origin (base of the glass), on a 3 high plinth
const DEMO=[200,0,16],FIN=[330,0,10];const P2X=TC[0]-17,P2Y=3.7,ZP2=TC[2]+9;const FLX=TC[0]-10.4;
const TB1=5.75,TB2=9.42,TSNAP=26.77,TBURST=T(61)-.0;
const JV=24;
const HJ=[[0,-20],[16,-72],[-14,-124],[8,-176]];
const jetP=(k:string,t:number):P=>{
 if(k==='JA'){const d=Math.max(0,t-TB1);return [PX+JV*(t-4.7),28-4.2*d*d,-32];}
 if(k==='JB'){const d=Math.max(0,t-TB2);return [PX+JV*(t-TB2),28-4.2*d*d,-32];}
 return [-338+110*(t-29),16,-8];};
const secY=(t:number)=>TC[1]+kv(t,[[0,13.8],[13.75,13.8],[15.25,4.5],[99,4.5]]);
let TSPL=14.5;for(let t=13.75;t<15.25;t+=.01){if(secY(t)-J.JR<=TC[1]+7.2){TSPL=t;break;}}
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.5]},bloom:.4});
camera.far=1600;camera.updateProjectionMatrix();
const L_DAY={h:['#cfe6ff','#a8b890'] as [string,string],hi:1.2,k:'#fff1d2',ki:3.0,kp:[-6,16,9,0,0] as number[],r:'#ffe0b0',ri:.5,env:.8,bg:'#9cc8f0',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.45,.62,.64]};
const L_RISE={h:['#ffd2a8','#7a6a8a'] as [string,string],hi:1.0,k:'#ffb878',ki:2.9,kp:[-6,9,9,0,0] as number[],r:'#ff8a5a',ri:.7,env:.65,bg:'#f0a878',lit:'#fff0d8',shade:'#8a68b8',rimc:'#ff9a6a',dir:[.7,.3,.5]};
const L_DUSK={h:['#ffb890','#5a3a78'] as [string,string],hi:.9,k:'#ff8a4a',ki:2.8,kp:[-6,9,9,0,0] as number[],r:'#ff6a4a',ri:.85,env:.5,bg:'#c8603a',lit:'#ffe0b8',shade:'#6a3a98',rimc:'#ff7a4a',dir:[.7,.3,.5]};
const MODELS=['nature.tree_default','nature.tree_oak','nature.tree_cone','nature.rock_largeD','cityind.shipping-container-a','cityind.shipping-container-b','cityind.shipping-container-c','cityind.building-c','cityind.building-h','cityind.building-l','factory.cone','cityind.detail-tank-large'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','industrial_sunset_puresky','Concrete034','Gravel022','Ground054']);
const skyDay=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:true,envIntensity:.6,rotation:1.3});
const skyRise=await libraryEnv(scene,renderer,'industrial_sunset_puresky',{background:true,envIntensity:.6,rotation:2.2});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const {std,bx,sph,cyl,cv,tex}=PR;
scene.fog=new THREE.Fog('#dcecf4',160,820);
// ================= SEA, APRON, HILLS =================
const WORLD=new THREE.Group();scene.add(WORLD);
const water=toonWater({near:'#16a2c8',far:'#4cc0d2',deep:'#1388b8',haze:'#c4e8ee',foam:[[PX,0,24,7],[PX+8,0,6,3]]});water.mesh.scale.setScalar(2.2);water.mesh.position.set(-450,-.6,0);WORLD.add(water.mesh);
const nearDay=new THREE.Color('#16a2c8'),nearRise=new THREE.Color('#2a8fae'),farDay=new THREE.Color('#4cc0d2'),farRise=new THREE.Color('#8ab0b0'),hazeDay=new THREE.Color('#c4e8ee'),hazeRise=new THREE.Color('#f4bc98');
{const ap=new THREE.Mesh(new THREE.PlaneGeometry(640,400),libraryMaterial('Concrete034',44,28,{look:'stylised',tint:'#8c93a6',bright:.82}));ap.rotation.x=-Math.PI/2;ap.position.set(180,-.01,-90);ap.receiveShadow=true;ap.userData.noInk=true;WORLD.add(ap);
 const lines=cv(1024,1024,(x,w,h)=>{x.clearRect(0,0,w,h);x.fillStyle='#ffd23f';for(let i=0;i<5;i++){x.fillRect(w*.1+i*w*.2,0,10,h);}x.fillStyle='rgba(255,255,255,.7)';x.fillRect(0,h*.45,w,8);});
 const lp=new THREE.Mesh(new THREE.PlaneGeometry(640,400),new THREE.MeshBasicMaterial({map:tex(lines,[2,1]),transparent:true,opacity:.0,toneMapped:false,depthWrite:false}));void lp;
 const wall=bx(4,1.8,420,std('#9aa2b0',.8),-130,-.9,-90,WORLD);wall.userData.noInk=true;
 const gv=libraryMaterial('Gravel022',100,2,{look:'stylised',tint:'#c8b898',bright:1.2});void gv;}
{const hc=['#4f8f48','#5fa052','#3f7f4c','#6aa95a','#487f58'];
 for(let i=0;i<24;i++){const x=-100+i*34+rnd(i)*20,z=-420-rnd(i+3)*180,r=60+rnd(i+7)*60;const h=new THREE.Mesh(new THREE.SphereGeometry(r,24,14),new THREE.MeshStandardMaterial({color:hc[i%5],roughness:1}));h.scale.set(1.5,.5+rnd(i+1)*.3,1);h.position.set(x,-r*.25,z);h.userData.noInk=true;WORLD.add(h);}
 for(let i=0;i<6;i++){const x=-560+i*34,z=-380-rnd(i+20)*80,r=40+rnd(i+8)*30;const h=new THREE.Mesh(new THREE.SphereGeometry(r,20,12),new THREE.MeshStandardMaterial({color:hc[(i+2)%5],roughness:1}));h.scale.set(1.5,.5,1);h.position.set(x,-r*.35,z);h.userData.noInk=true;WORLD.add(h);}
 const mt=new THREE.Mesh(new THREE.ConeGeometry(240,330,28),new THREE.MeshStandardMaterial({color:'#8fa4c4',roughness:.9}));mt.position.set(250,150,-760);mt.userData.noInk=true;WORLD.add(mt);
 const cap=new THREE.Mesh(new THREE.ConeGeometry(100,140,28),new THREE.MeshStandardMaterial({color:'#f6f9ff',roughness:.8}));cap.position.set(250,250,-760);cap.userData.noInk=true;WORLD.add(cap);}
// buildings and containers behind the apron (kept out of the camera lanes)
{const cs=['cityind.shipping-container-a','cityind.shipping-container-b','cityind.shipping-container-c'];
 [[60,-260],[78,-262],[96,-262],[300,-60],[300,-80],[290,-120],[150,-250],[170,-252]].forEach(([x,z],i)=>{M(cs[i%3],{length:11,at:[x,0,z],ry:i>2&&i<6?Math.PI/2:0,parent:WORLD});});
 M('cityind.building-c',{height:12,at:[110,0,-250],ry:0,parent:WORLD});M('cityind.building-h',{height:10,at:[280,0,-210],ry:0,parent:WORLD});M('cityind.building-l',{height:13,at:[330,0,-80],ry:-Math.PI/2,parent:WORLD});
 M('cityind.detail-tank-large',{height:10,at:[300,0,-150],ry:0,parent:WORLD});
 const hg=J.hangar(76,44,19);hg.position.set(40,0,-250);WORLD.add(hg);
 for(let i=0;i<10;i++)M('factory.cone',{height:1.8,at:[-30+i*3,0,38],parent:WORLD});}
// ================= SEA STATION: pontoon with the boards =================
const SEA=new THREE.Group();scene.add(SEA);
{const pd=bx(46,.9,11,std('#6a7a8a',.7,.3),PX,.35,0,SEA);pd.userData.noInk=true;bx(46.4,.3,11.4,std('#8f9aaa',.8),PX,.78,0,SEA);for(const zz of[-5.45,5.45])bx(46.4,.32,.5,std('#ffd23f',.5),PX,.79,zz,SEA);bx(46,.9,.6,std('#e5432a',.6),PX,.35,5.6,SEA);
 for(let i=0;i<6;i++){const b=cyl(.9,.9,1.8,std('#e5432a',.5),PX-20+i*8,-.6,5.9,SEA,16);b.userData.noInk=true;}}
const drawCal=(m:string)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#f7f1e3';c.fillRect(0,0,w,h);c.fillStyle='#d8261e';c.fillRect(0,0,w,h*.36);for(let i=0;i<6;i++){c.fillStyle='#20142a';c.beginPath();c.arc(w*(.12+i*.152),h*.03,h*.022,0,7);c.fill();}
 PR.fitText(c,m,w/2,h*.19,w*.82,h*.27,'#ffffff','#5a0a08',900,.08);PR.fitText(c,'1954',w/2,h*.67,w*.88,h*.42,'#20142a','#f7f1e3',900,.05);c.strokeStyle='#8a1a14';c.lineWidth=h*.03;c.strokeRect(h*.02,h*.02,w-h*.04,h-h*.04);};
const CAL=PR.board(5.0,4.2,drawCal('JAN'),{frame:'#2a1a12',legH:2.2});CAL.g.visible=false;scene.add(CAL.g);let calK='JAN';
const drawLives=(n:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#14203a';c.fillRect(0,0,w,h);c.strokeStyle='#cfe4ff';c.lineWidth=h*.03;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,String(n),w/2,h*.42,w*.7,h*.62,'#ffffff','#050a18',900,.07);PR.fitText(c,'LIVES LOST',w/2,h*.84,w*.7,h*.15,'#cfe4ff','#050a18',900,.08);};
const CNT=PR.board(5.4,4.0,drawLives(0),{frame:'#2a1a12',legH:2.4});CNT.g.visible=false;scene.add(CNT.g);let cntK=-1;
const PAN1=J.makeWindowPanel({plate:true,legH:1.4,size:5});PAN1.g.visible=false;scene.add(PAN1.g);
const TAG1=(()=>{const b=PR.board(8.8,1.7,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'FIRST JET AIRLINER',w/2,h/2,w*.88,h*.58,'#ffffff','#08203a',900,.09);},{frame:'#2a1a12'});b.g.visible=false;scene.add(b.g);return b;})();
// ================= JETS =================
const mkJ=(o:J.JetOpts)=>{const j=J.makeJet(o);j.g.visible=false;scene.add(j.g);return j;};
const JA=mkJ({tail:'#e5432a',stripe:'#1f6fd0'}),JB=mkJ({tail:'#2f6fd6',stripe:'#e5432a',body:'#f2ede0'});
const HJS=[['#e5432a','#1f6fd0'],['#2f6fd6','#e5432a'],['#2aa86a','#ffb020'],['#ffb020','#2f6fd6']].map(([t,s])=>mkJ({tail:t,stripe:s,gear:true}));
const JRN=mkJ({tail:'#22b8a8',stripe:'#ff7a1a',body:'#f7f4ea',style:'round',gear:false});
const CHK:THREE.Object3D[]=[];for(const [x,z] of HJ){for(const s of[-1,1]){const c=J.chock();c.position.set(x,0,z+13+s*1.5);c.rotation.y=s>0?Math.PI/2*0+Math.PI:0;c.scale.setScalar(.9);c.visible=false;scene.add(c);CHK.push(c);}}
const lab=(txt:string,bg:string,w=5.4,h=1.8,fg='#ffffff',ink='#20142a',legH=0)=>{const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,'#ffd23f')(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.64,fg,ink,900,.09);},{frame:'#2a1a12',legH});b.g.visible=false;scene.add(b.g);return b;};
const GRD=HJ.map(()=>lab('GROUNDED','#c0392b',5.0,1.5,'#ffffff','#2a0a00',1.2));
const QM=J.glyph('?');QM.visible=false;scene.add(QM);
// ================= LAB STATION =================
const LABG=new THREE.Group();scene.add(LABG);
const TANK=J.makeTank(14,8.6,8.4);TANK.g.position.set(TC[0],TC[1],TC[2]);LABG.add(TANK.g);
bx(15.6,TC[1],10.0,std('#8a909c',.8),TC[0],TC[1]/2,TC[2],LABG);bx(16.0,.3,10.4,std('#6a7080',.8),TC[0],TC[1]-.15,TC[2],LABG);
const PLATE=brandSign({w:11,h:2.5,style:'banner',bg:'#ffd23f',glow:1.1});PLATE.position.set(TC[0],1.5,TC[2]+5.06);LABG.add(PLATE);bx(11.6,2.9,.1,std('#20142a',.6),TC[0],1.5,TC[2]+5.0,LABG);
const SEC=J.makeSection();LABG.add(SEC.g);
const PN2=SEC.PN;
const PAN2=J.makeWindowPanel({plate:true,legH:1.2,size:5});PAN2.g.visible=false;PAN2.g.position.set(P2X,P2Y,ZP2);scene.add(PAN2.g);
const PUMP=J.makePump();PUMP.g.position.set(TC[0]+17,0,TC[2]+1);PUMP.g.scale.x=-1;LABG.add(PUMP.g);
// crane: two A-frames, a main beam, a trolley and slings
{const yel=std('#ffc61a',.45,.2),dk=std('#3a3f4c',.6,.3);for(const sx of[-1,1]){for(const sz of[-1,1])bx(.7,19.5,.7,yel,TC[0]+sx*10.5,9.75,TC[2]+sz*6.5,LABG);bx(.9,.9,14,yel,TC[0]+sx*10.5,19.8,TC[2],LABG);}
 bx(22,.9,1.1,yel,TC[0],20.6,TC[2],LABG);bx(2,.8,1.8,dk,0,20.6,TC[2],LABG).name='trolley';}
const trolley=LABG.children[LABG.children.length-1] as THREE.Mesh;trolley.position.x=TC[0];
const CAB=PR.link(.1,std('#2a2e38',.6),LABG),SL1=PR.link(.07,std('#2a2e38',.6),LABG),SL2=PR.link(.07,std('#2a2e38',.6),LABG);const hook=bx(1,.8,1,std('#d83a1a',.4),TC[0],0,TC[2],LABG);
let hoseMesh:THREE.Mesh|null=null,hoseK=-99;const hoseM=std('#2a2a30',.7,.2);
const WTANK=lab('WATER TANK','#1c4f8a',7.6,1.7,'#ffffff','#08203a',1.0);
const drawFlights=(n:number,hot:boolean)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle=hot?'#ff5a3a':'#ffd23f';c.lineWidth=h*.035;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,'FLIGHTS',w/2,h*.17,w*.55,h*.2,'#ffd23f','#050a18',900,.08);PR.fitText(c,n.toLocaleString('en-US'),w/2,h*.62,w*.88,h*.52,hot?'#ff6a4a':'#ffffff','#050a18',900,.08);};
const FLT=PR.board(5.6,3.0,drawFlights(0,false),{frame:'#20142a',legH:2.0});FLT.g.visible=false;scene.add(FLT.g);let fltK='';
const LBL=PR.board(4.0,.9,(c,w,h)=>{PR.frameDraw('#c0392b','#ffd23f')(c,w,h);PR.fitText(c,'WINDOW CORNER',w/2,h/2,w*.9,h*.6,'#ffffff','#2a0a00',900,.09);},{frame:'#2a1a12'});LBL.g.visible=false;PAN2.g.add(LBL.g);LBL.g.position.set(0,-1.62,.3);LBL.g.scale.setScalar(.75);
const ARR=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([sx,sy])=>{const a=PR.arrow3(1.3,'#4ad8ff',.09);a.visible=false;PAN2.g.add(a);return {a,sx,sy};});
// ================= DEMO: paperclip + counter =================
const CLIP=J.makePaperclip(1.0,.07);CLIP.g.visible=false;scene.add(CLIP.g);
const BENDB=PR.board(1.25,1.0,()=>{},{frame:'#20142a'});BENDB.g.visible=false;scene.add(BENDB.g);let bendK='';
const drawBends=(n:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle=n>8?'#ff5a3a':'#ffd23f';c.lineWidth=h*.05;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);PR.fitText(c,'BENDS',w/2,h*.2,w*.7,h*.22,'#ffd23f','#050a18',900,.08);PR.fitText(c,String(n),w/2,h*.62,w*.6,h*.6,n>8?'#ff6a4a':'#ffffff','#050a18',900,.08);};
// ================= FINALE =================
const SIGN1=PR.board(6.2,3.0,(c,w,h)=>{PR.frameDraw('#1c7a3e','#ffe9b0')(c,w,h);PR.fitText(c,'1',w*.14,h*.5,w*.2,h*.8,'#ffffff','#082a14',900,.08);PR.fitText(c,'YES',w*.6,h*.5,w*.62,h*.46,'#ffffff','#082a14',900,.1);},{frame:'#2a1a12',legH:1.6});
const SIGN2=PR.board(6.2,3.0,(c,w,h)=>{PR.frameDraw('#c0392b','#ffe9b0')(c,w,h);PR.fitText(c,'2',w*.12,h*.5,w*.2,h*.8,'#ffffff','#2a0a00',900,.08);PR.fitText(c,"I'LL WAIT",w*.6,h*.5,w*.7,h*.34,'#ffffff','#2a0a00',900,.1);},{frame:'#2a1a12',legH:1.6});
for(const s of[SIGN1,SIGN2]){s.g.visible=false;scene.add(s.g);}
const BANNER=new THREE.Group();BANNER.position.set(FIN[0],0,FIN[2]-4);scene.add(BANNER);BANNER.visible=false;
{const p=brandSign({w:19,h:5.4,style:'banner',bg:'#ffd23f',glow:1.08});p.position.set(0,15,0);BANNER.add(p);bx(19.4,5.8,.4,std('#20142a',.6),0,15,-.25,BANNER);for(const s of[-1,1])cyl(.3,.3,15,std('#6a4020',.7),s*9.2,7.5,-.3,BANNER);}
const brandSigns:THREE.Object3D[]=[PLATE,BANNER.children[0]];
// ================= CAST =================
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HOSTSUIT='#2f63e6';
const HOST=bean({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.25,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3});HOST.head.add(PR.hardHat('#ffd23f'));
const ENG1=bean({name:'eng1',suit:'#e8e8ee',pants:'#2a3a52',headwear:'cap',hwColor:'#e5432a',hwBrim:'#a02a1a',glasses:true,seed:9});
const ENG2=bean({name:'eng2',suit:'#ff8a2a',pants:'#3a4a6a',headwear:'flatcap',hwColor:'#2a3a52',seed:17,stache:'neat',stacheColor:'#3a3a3a'});
const BEANS=[HOST,ENG1,ENG2];BEANS.forEach(b=>{b.noBlinkUntil=0;});
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const ST=POSES.stand.pose;
// host: bends the clip (24.0-26.8), shock at the snap, then the CTA close-up with the signs
K(HOST,0,'neutral',{...ST});K(HOST,23.6,'alert',{...ST,rh:[.5,.55,.5],lh:[-.5,.55,.5]},8);K(HOST,24.0,'glare',{...ST,hy:.2},6);K(HOST,25.4,'strain',{...ST},8);K(HOST,TSNAP-.02,'strain',{...ST},3);K(HOST,TSNAP+.12,'shock',{...ST,lean:-.15,lh:[-.8,1.0,.3],rh:[.8,1.0,.3]},3);K(HOST,27.2,'smug',{...ST},10);
K(HOST,29.6,'beam',{...ST},6);K(HOST,T(97)-.02,'idea',{...ST,lh:[-1.0,.95,.4],rh:[.36,-.28,.06],twist:.15},6);K(HOST,T(99)-.02,'idea',{...ST,rh:[1.0,.95,.4],lh:[-.36,-.28,.06],twist:-.15},6);K(HOST,T(106)-.02,'idea',{...ST,lh:[-1.0,.95,.4],rh:[.36,-.28,.06],twist:.15},6);K(HOST,T(108)-.02,'idea',{...ST,rh:[1.0,.95,.4],lh:[-.36,-.28,.06],twist:-.15},6);K(HOST,33.7,'smug',{...POSES.proud.pose},10);
// engineers scratching their heads (11.9-13.05)
K(ENG1,11.8,'worry',{...ST});K(ENG2,11.8,'worry',{...ST});
for(let t=11.95,k=0;t<13.05;t+=.18,k++){K(ENG1,t,'worry',{...ST,rh:[.28+(k%2?.1:-.04),1.35,.5],lh:[-.3,-.28,.06],hy:.2},3);K(ENG2,t+.05,'think',{...POSES.shrug.pose,rh:[.3,1.25+(k%2?.08:0),.45],hy:-.2},3);}
// ================= CAMERA =================
const cam=(pos:P,look:P,fov=62,dof=2,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
type Spec={pos:[P,P],look:[P,P],fov:[number,number],dof?:number,pr?:string,pn?:boolean,e?:(x:number)=>number};
const SHOTS:Spec[]=[
 /*0 hook: hard push at the sharp corner of the window*/ {pos:[[-284.9,5.95,6.1],[-285.45,5.88,2.7]],look:[[-285.35,5.65,1.55],[-285.3,5.75,1.55]],fov:[50,36],dof:3,e:ease.out},
 /*1 jet through the sky*/ {pos:[[-338,3,10],[-334,4.5,10]],look:[[-384,26,-32],[-350,26,-32]],fov:[66,58],e:ease.linear},
 /*2 tracking: first jet airliner*/ {pos:[[12,-9,30],[-6,-5,26]],look:[[2,0,0],[-3,0,0]],fov:[54,48],pr:'JA'},
 /*3 calendar JAN 1954*/ {pos:[[CALX+.8,5.4,23],[CALX+.4,5.2,19]],look:[[CALX,3.3,ZB],[CALX,3.5,ZB]],fov:[48,44]},
 /*4 break-up, tracking the front*/ {pos:[[22,-2,34],[15,1,28]],look:[[5,2,0],[7,1,0]],fov:[54,48],pr:'JA'},
 /*5 pieces fall toward the sea*/ {pos:[[-262,32,12],[-262,26,10]],look:[[-262,14,-32],[-262,6,-32]],fov:[58,52]},
 /*6 35*/ {pos:[[PX+.4,5.0,23],[PX,5.0,19]],look:[[PX,3.2,ZB],[PX,3.3,ZB]],fov:[46,42]},
 /*7 APR 1954*/ {pos:[[CALX-.2,5.2,22.5],[CALX+.2,5.2,19]],look:[[CALX,3.0,ZB],[CALX,3.1,ZB]],fov:[46,42]},
 /*8 second jet breaks*/ {pos:[[22,-2,34],[15,1,28]],look:[[5,2,0],[7,1,0]],fov:[54,48],pr:'JB'},
 /*9 21*/ {pos:[[PX-.4,5.0,23],[PX,5.0,19]],look:[[PX,3.2,ZB],[PX,3.3,ZB]],fov:[46,42]},
 /*10 apron aerial: grounded column*/ {pos:[[8,22,66],[5,8.5,46]],look:[[4,5,-40],[4,4,-14]],fov:[60,56],e:ease.inOut},
 /*11 engineers*/ {pos:[[0,3.0,31],[.2,3.2,28.4]],look:[[0,2.9,15.5],[0,3.2,15.5]],fov:[48,44]},
 /*12 lab wide: crane lowers the section*/ {pos:[[210,15,44],[218,13,36]],look:[[237,11,-8],[236,10,-8]],fov:[64,60]},
 /*13 section enters the water*/ {pos:[[212,6,26],[222,8,22]],look:[[233,10,-8],[235,10,-8]],fov:[58,54]},
 /*14 pump close*/ {pos:[[241,4.8,11],[246,4.8,8.2]],look:[[251,3,-6],[252,3,-6]],fov:[52,46]},
 /*15 the section swells, counter ticks*/ {pos:[[233.5,8.5,28],[231,8.8,23]],look:[[231.5,8,-8],[232,8.5,-8]],fov:[54,50]},
 /*16 counter races*/ {pos:[[FLX+.6,5.0,26],[FLX+.2,4.4,21]],look:[[FLX,2.6,2],[FLX,2.7,2]],fov:[46,42]},
 /*17 it splits open*/ {pos:[[222,14,26],[228,12.5,23]],look:[[236,10,-8],[235.5,9.5,-8]],fov:[54,50]},
 /*18 macro: crack starts at the corner*/ {pos:[[P2X+1.8,P2Y+1.4,ZP2+6.2],[P2X+.35,P2Y+1.0,ZP2+3.3]],look:[[P2X-.4,P2Y+.7,ZP2],[P2X-.7,P2Y+.9,ZP2]],fov:[46,38]},
 /*19 squarish window and the label*/ {pos:[[P2X-1.6,P2Y+.8,ZP2+6.2],[P2X-.8,P2Y+.4,ZP2+7.4]],look:[[P2X-.2,P2Y-.1,ZP2],[P2X,P2Y-.4,ZP2]],fov:[46,52]},
 /*20 pivot: stress focuses at the corners*/ {pos:[[P2X+2.6,P2Y+1.4,ZP2+5.2],[P2X-2.2,P2Y+.9,ZP2+5.0]],look:[[P2X,P2Y,ZP2],[P2X-.2,P2Y+.1,ZP2]],fov:[46,44]},
 /*21 host bends the paperclip*/ {pos:[[DEMO[0]+.6,2.4,DEMO[2]+8.0],[DEMO[0]+.55,2.2,DEMO[2]+6.6]],look:[[DEMO[0]+.5,2.05,DEMO[2]],[DEMO[0]+.45,1.95,DEMO[2]+.4]],fov:[40,38]},
 /*22 snap macro*/ {pos:[[DEMO[0]+.4,1.9,DEMO[2]+6.2],[DEMO[0]+.1,1.7,DEMO[2]+4.2]],look:[[DEMO[0],1.6,DEMO[2]+1.1],[DEMO[0],1.5,DEMO[2]+1.1]],fov:[36,28]},
 /*23 window morphs to an oval*/ {pos:[[PANX,5.0,16],[PANX,4.9,11.6]],look:[[PANX,4.8,ZB],[PANX,4.8,ZB]],fov:[46,42]},
 /*24 later jet flies past*/ {pos:[[PX+.5,4.5,12],[PX+2,5.5,11]],look:[[PX-16,12,-8],[PX-4,13,-8]],fov:[60,56],e:ease.linear},
 /*25 host close-up for the call to action*/ {pos:[[FIN[0]+.2,3.0,FIN[2]+7.8],[FIN[0],3.0,FIN[2]+6.6]],look:[[FIN[0],2.7,FIN[2]],[FIN[0],2.7,FIN[2]]],fov:[42,40]},
 /*26 pull-back reveal*/ {pos:[[FIN[0],3.0,FIN[2]+6.6],[FIN[0]+2,13,FIN[2]+56]],look:[[FIN[0],2.7,FIN[2]],[FIN[0],6.5,FIN[2]-8]],fov:[40,58],e:(x:number)=>ease.inOut(clamp((x-.05)/.7))},
];
const CUT=[0,1.2,2.35,4.0,5.4,6.3,7.0,8.2,9.2,9.95,10.7,11.9,13.05,14.45,15.9,16.9,17.6,19.05,20.05,21.4,22.45,24.0,26.4,27.3,29.0,29.75,31.45];
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const t=f/30,k=(s.e||ease.drift)(clamp((f-F(a))/(F(b)-F(a))));let p=lerp3(s.pos[0],s.pos[1],k),l=lerp3(s.look[0],s.look[1],k);
 if(s.pn){const pw=PN2.g.localToWorld(V(...p)),lw=PN2.g.localToWorld(V(...l));p=[pw.x,pw.y,pw.z];l=[lw.x,lw.y,lw.z];}
 else if(s.pr){const A=jetP(s.pr,t);p=[p[0]+A[0],p[1]+A[1],p[2]+A[2]];l=[l[0]+A[0],l[1]+A[1],l[2]+A[2]];}
 return cam(p,l,s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??2,0);}};});
const CAMQ=Q.get('cam');if(CAMQ){const c=CAMQ.split(',').map(Number);MOVES.length=0;MOVES.push({a:0,b:END,blend:0,at(){return cam([c[0],c[1],c[2]],[c[3],c[4],c[5]],c[6]||50,2);}});}
const cutFrames=CUT.map(F);
// ================= FX =================
const FX_LIST:any[]=[];
const brk=(t0:number,A:string)=>{const o=jetP(A,t0);const org:P=[o[0]+J.XS+1.5,o[1],o[2]];
 FX_LIST.push(flash({at:F(t0),origin:org,size:3.2,light:0,frames:7}));
 FX_LIST.push(smoke({at:F(t0),origin:org,dir:[.3,.4,.4],mass:true,camera,count:30,size:[1.6,3.4],spread:[2.5,1.8,2.5],out:[.4,1.6],rise:.5,life:[24,50],stagger:2,lit:'#ffffff',shade:'#9aa8cc',rim:'#dfe8ff',seed:A==='JA'?3:5}));
 FX_LIST.push(debris({at:F(t0),origin:org,dir:[.5,.1,.5],count:26,spread:1.4,speed:[3,10],size:[.25,.8],gravity:10,floorY:-1,colors:['#f5f0e4','#c9d0da','#1f6fd0','#e5432a'],seed:A==='JA'?7:9}));
 return org;};
brk(TB1,'JA');brk(TB2,'JB');
// pieces hit the sea
FX_LIST.push(splash({at:F(7.5),origin:[jetP('JA',7.5)[0]+12,-.4,-31],size:3.4,drops:50,seed:11,life:46}));FX_LIST.push(splash({at:F(7.85),origin:[jetP('JA',7.85)[0]+2,-.4,-33],size:4.2,drops:60,seed:12,life:50}));
FX_LIST.push(splash({at:F(TSPL),origin:[TC[0],TC[1]+7.25,TC[2]],size:2.6,drops:70,seed:13,life:44}));
FX_LIST.push(splash({at:F(TBURST),origin:[TC[0],TC[1]+7.3,TC[2]+1.4],size:2.6,drops:90,seed:14,life:48}));
FX_LIST.push(flash({at:F(TBURST),origin:[TC[0],TC[1]+5.6,TC[2]+3.6],size:2.0,light:0,frames:6,color:[3,6,8]}));
FX_LIST.push(dust({at:F(TBURST),origin:[TC[0],TC[1]+8.6,TC[2]+1.4],count:16,size:[.5,1.2],radius:2.6,seed:15,ink:false,colors:['#e8f8ff','#cfeeff','#ffffff']}));
const clipC=V(DEMO[0],1.45,DEMO[2]+1.05);
FX_LIST.push(sparks({at:F(TSNAP),origin:[clipC.x,clipC.y,clipC.z],dir:[0,.6,.5],count:48,spread:1.5,speed:[3,9],life:[8,20],seed:21}));
FX_LIST.push(flash({at:F(TSNAP),origin:[clipC.x,clipC.y,clipC.z+.2],size:.7,light:0,frames:5}));
const FXs=fxSet(...FX_LIST);scene.add(FXs.group);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const qy=(a:number)=>new THREE.Quaternion().setFromAxisAngle(V(0,1,0),a);
const put=(b:Bean,vis:boolean,x:number,z:number,ry:number,y=0)=>{b.root.visible=vis;if(vis){b.root.position.set(x,y,z);b.root.quaternion.copy(qy(ry));}};
const bb=new THREE.Box3();
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const faceCam=(o:THREE.Object3D)=>{o.quaternion.copy(camera.quaternion);};
const waterLevel=(t:number)=>7.2+.35*smooth((t-TSPL)/.7)+(t>TBURST?.3*Math.exp(-(t-TBURST)*3)*Math.sin((t-TBURST)*14):0);
const flapOpen=(t:number)=>kv(t,[[0,0],[TBURST-.001,0],[TBURST+.16,1.05],[TBURST+.6,.85],[99,.85]]);
const pumpPh=(t:number)=>{const u=Math.max(0,t-T(49)+.05);return 2*Math.PI*(1.3*u+.55*u*u);};
const flightsN=(t:number)=>Math.round(3060*Math.pow(clamp((t-16.0)/2.65),1.7));
const clipTh=(t:number)=>{const u=t-24.1,amp=.7+.55*smooth(u/2.6);return u<0?0:amp*Math.sin(2*Math.PI*u/.54);};
const bendsN=(t:number)=>Math.max(1,Math.min(11,Math.floor(2*(t-24.1)/.54)+1));
const hotOf=(t:number)=>Math.pow(smooth((t-24.1)/2.67),1.4);
function hose(yc:number){const k=Math.round(yc*20);if(k===hoseK)return;hoseK=k;PUMP.g.updateMatrixWorld(true);const pp=PUMP.g.localToWorld(PUMP.port.clone());const pt=V(TC[0]+J.JR+2.1,yc+.3,TC[2]);
 const c=new THREE.CatmullRomCurve3([pp,V(pp.x-1.4,pp.y+1.5,pp.z-3),V(TC[0]+13,TC[1]+11.5,TC[2]-1.5),V(TC[0]+8,TC[1]+11.8,TC[2]),V(pt.x+1,Math.max(pt.y+1.4,TC[1]+9),TC[2]),pt],false,'catmullrom',.4);
 const g=new THREE.TubeGeometry(c,40,.2,8,false);if(!hoseMesh){hoseMesh=new THREE.Mesh(g,hoseM);hoseMesh.castShadow=true;LABG.add(hoseMesh);}else{hoseMesh.geometry.dispose();hoseMesh.geometry=g;}}
function place(f:number){const t=f/30;
 // ---- jets
 const jp=(j:typeof JA,k:string,t0:number)=>{const p=jetP(k,t);j.g.position.set(p[0],p[1],p[2]);j.g.rotation.set(.04*Math.sin(t*1.7),0,.012*Math.sin(t*1.1));j.setBreak(t-t0);
};
 JA.g.visible=win(t,1.0,8.4);if(JA.g.visible)jp(JA,'JA',TB1);
 JB.g.visible=win(t,9.0,10.8);if(JB.g.visible)jp(JB,'JB',TB2);
 // later jet: flies past, then stands behind the finale
 if(t>=29.75){JRN.g.visible=true;JRN.g.position.set(FIN[0]+4,J.JGH,FIN[2]-38);JRN.g.rotation.set(0,0,0);JRN.setGear(true);JRN.setBreak(-1);}
 else{JRN.g.visible=win(t,28.9,29.75);const p=jetP('JR',t);JRN.g.position.set(p[0],p[1],p[2]);JRN.g.rotation.set(.05,0,.06);JRN.setGear(false);JRN.setBreak(-1);}
 const apron=win(t,10.5,13.2);HJS.forEach((j,i)=>{j.g.visible=apron;if(apron){j.g.position.set(HJ[i][0],J.JGH,HJ[i][1]);j.g.rotation.set(0,-Math.PI/2,0);j.setBreak(-1);}});
 CHK.forEach(c=>{c.visible=apron;});
 GRD.forEach((b,i)=>{b.g.visible=apron&&t>=T(33)+i*.14-.05;b.g.position.set(HJ[i][0]+7,1.2+.75+.0,HJ[i][1]+28);b.g.scale.setScalar(popS(t,T(33)+i*.14));b.g.rotation.y=.12*(i%2?-1:1);});
 // ---- sea boards
 {const flip=t<8.55?'JAN':'APR';if(flip!==calK){calK=flip;CAL.redraw(drawCal(flip));}
  const sy=t<8.55?1-smooth((t-8.3)/.25):smooth((t-8.55)/.25);const calV=win(t,T(13)-.1,5.4)||win(t,8.2,9.2);
  CAL.g.visible=calV;CAL.g.position.set(CALX,.8+2.2+2.1,ZB);CAL.g.scale.set(1,Math.max(.001,t>=8.2?sy:1)*(t<8.2?popS(t,T(13)):1),1);if(t<8.2)CAL.g.scale.x=popS(t,T(13));
  const n=win(t,6.95,8.2)?Math.round(35*smooth((t-T(19))/.55)):Math.round(21*smooth((t-9.95)/.32));const cv_=win(t,6.95,8.2)||win(t,9.9,10.7);
  CNT.g.visible=cv_;CNT.g.position.set(PX,.8+2.4+2.0,ZB);CNT.g.scale.setScalar(popS(t,t<9?T(19):T(27),1.05,.25));
  if(cv_&&n!==cntK){cntK=n;CNT.redraw(drawLives(n));}
  PAN1.g.visible=win(t,0,1.2)||win(t,27.3,29.0);PAN1.g.position.set(PANX,.8+1.4+2.5,ZB);
  TAG1.g.visible=win(t,T(9)-.05,4.0);{const A=jetP('JA',t);TAG1.g.position.set(A[0]-2,A[1]+7.2,A[2]+6);TAG1.g.scale.setScalar(popS(t,T(9)));}}
 // ---- window specimen: sharp corner glow (hook), then the morph to an oval
 if(PAN1.g.visible){if(t<1.3){const a=.78+.22*Math.sin(t*16);PAN1.setShape(0);PAN1.setStress({conc:1,hue:0,spread:.35+.15*Math.sin(t*9),amp:Math.round(a*20)/20,crack:0});}
  else{const k=smooth((t-28.35)/.75);PAN1.setShape(k);PAN1.setStress({conc:Math.round((1-k)*20)/20,hue:Math.round(k*20)/20,spread:Math.round((.3+1.2*k)*20)/20,amp:Math.round((.9-.5*k)*20)/20,crack:0,lines:1});}}
 // ---- lab: section, crane, water, pump, counters
 {const yc=secY(t);SEC.g.position.set(TC[0],yc,TC[2]);SEC.g.visible=t>=12.5;SEC.setOpen(flapOpen(t));
  const sw=win(t,T(49),TBURST)?(.032*(.5-.5*Math.cos(pumpPh(t)))+.0*Math.sin(t)):(t>=TBURST?-.01*Math.exp(-(t-TBURST)*4):0);SEC.setSwell(sw);
  TANK.setLevel(waterLevel(t));
  const top=yc+J.JR+.1;trolley.position.set(TC[0],20.6,TC[2]);const hy=Math.min(19.6,top+2.6);hook.position.set(TC[0],hy,TC[2]);hook.visible=SL1.mesh.visible=SL2.mesh.visible=CAB.mesh.visible=t<15.8;
  CAB.set(V(TC[0],20.2,TC[2]),V(TC[0],hy+.4,TC[2]));SL1.set(V(TC[0],hy-.3,TC[2]),V(TC[0]-3.2,yc+J.JR*.55,TC[2]));SL2.set(V(TC[0],hy-.3,TC[2]),V(TC[0]+3.2,yc+J.JR*.55,TC[2]));
  if(hoseMesh)hoseMesh.visible=t>=12.5;hose(yc);
  PUMP.set(pumpPh(t),t>=T(49)&&t<TBURST+.3?1:t>=TBURST+.3?0:.0);
  WTANK.g.visible=win(t,T(46)-.05,16.9);WTANK.g.position.set(TC[0],TC[1]+8.7+1.0+.85,TC[2]+3.8);WTANK.g.scale.setScalar(popS(t,T(46)));
  const fv=win(t,15.8,19.1);FLT.g.visible=fv;FLT.g.position.set(FLX,2.0+1.5,TC[2]+10);FLT.g.scale.setScalar(popS(t,16.0,1.05,.3));
  if(fv){const n=flightsN(t),hot=n>=3060,k=n+(hot&&Math.floor(t*6)%2?'h':'');if(k!==fltK){fltK=k;FLT.redraw(drawFlights(n,hot&&Math.floor(t*6)%2===0));}}}
 // ---- window on the section: crack, stress, label, arrows
 {const sv=win(t,20.0,24.0);PAN2.g.visible=sv;LBL.g.visible=sv&&win(t,T(68)-.05,22.45);LBL.g.scale.setScalar(.75*popS(t,T(68)));
  if(sv){PAN2.setShape(0);const crack=smooth((t-20.15)/1.6);const piv=smooth((t-22.4)/.5);const a=Math.round((.45+.5*piv+.1*Math.sin(t*14)*piv)*20)/20;
   PAN2.setStress({conc:Math.round((.45+.55*piv)*20)/20,hue:0,spread:.45,amp:t<20.0?0:a,crack:Math.round(crack*40)/40,lines:1});}
  ARR.forEach((o,i)=>{const v=win(t,22.55,24.0);o.a.visible=v;if(v){const bob=.25*Math.sin(t*9+i),d=1.15+bob;o.a.position.set(o.sx*(.75+.55*d),o.sy*(.95+.55*d),.5);o.a.rotation.z=Math.atan2(o.sx,-o.sy);o.a.scale.setScalar(.55*popS(t,22.55));}});}
 // ---- paperclip demo
 {const vis=win(t,23.95,27.35);CLIP.g.visible=vis;
  if(vis){const hx=DEMO[0],hz=DEMO[2];CLIP.g.position.copy(clipC);const sn=clamp((t-TSNAP)/.7);CLIP.pose(t<TSNAP?clipTh(t):0,t<TSNAP+.1?hotOf(t):0,t>=TSNAP?sn+.001:0,t);
   BENDB.g.visible=t<TSNAP+.4;BENDB.g.position.set(hx+1.3,3.65,hz-.7);BENDB.g.rotation.y=-.15;BENDB.g.scale.setScalar(popS(t,24.0));const bn=bendsN(t);const k='b'+bn;if(k!==bendK){bendK=k;BENDB.redraw(drawBends(bn));}}
  else BENDB.g.visible=false;}
 // ---- finale signs
 {const fv=t>=T(96)-.3;SIGN1.g.visible=SIGN2.g.visible=fv;BANNER.visible=t>=29.7;
  if(fv){const hx=FIN[0],hz=FIN[2];SIGN1.g.position.set(hx-6.6,1.6+1.5,hz-.5);SIGN2.g.position.set(hx+6.6,1.6+1.5,hz-.5);
   const p0=Math.min(1.06,pop((t-T(96)+.3)/.3));const pk=(x:number)=>1+.14*Math.sin(clamp(x/.5)*Math.PI);
   const e1=Math.max(t>=T(97)?t-T(97):99,t>=T(106)?t-T(106):99),e2=Math.max(t>=T(99)?t-T(99):99,t>=T(108)?t-T(108):99);
   const l1=Math.min(t>=T(97)?t-T(97):99,t>=T(106)?t-T(106):99),l2=Math.min(t>=T(99)?t-T(99):99,t>=T(108)?t-T(108):99);void e1;void e2;
   const lastOn=(a:number,b:number)=>t>=b?t-b:t>=a?t-a:99;const d1=lastOn(T(97),T(106)),d2=lastOn(T(99),T(108));void l1;void l2;
   SIGN1.g.scale.setScalar(p0*pk(d1));SIGN2.g.scale.setScalar(p0*pk(d2));
   (SIGN1.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*Math.exp(-d1*1.5)*(d1<90?1:0)+(d1<90?.3:0));(SIGN2.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*Math.exp(-d2*1.5)*(d2<90?1:0)+(d2<90?.3:0));}}
 QM.visible=win(t,T(35),13.05);{const p=popS(t,T(35),1.12,.35);QM.scale.setScalar(.95*p);QM.position.set(0,5.9+.12*Math.sin(t*5),15.5);}
 // ---- cast
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 if(win(t,11.9,13.05)){put(ENG1,true,1.5,15.5,.2);put(ENG2,true,-1.7,15.2,-.25);}
 if(win(t,23.9,27.35)){put(HOST,true,DEMO[0],DEMO[2],0);
  if(t<TSNAP){CLIP.g.updateMatrixWorld(true);HOST.grip[0]=CLIP.end(0);HOST.grip[1]=CLIP.end(1);}}
 if(t>=29.7)put(HOST,true,FIN[0],FIN[2],0);
}
// ---- brand probe (host shirt, plate, banner)
function probe(f:number){const res:any[]=[];const cp=camera.position;
 const test=(id:string,o:THREE.Object3D,w:number,h:number)=>{let vis=true;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis||!o.visible)return;o.updateWorldMatrix(true,false);
  const cs=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>V(a*w/2,b*h/2,0).applyMatrix4(o.matrixWorld));const n=V(0,0,1).transformDirection(o.matrixWorld);const c=cs[0].clone().add(cs[2]).multiplyScalar(.5);
  const facing=n.dot(cp.clone().sub(c))>0;const pr=cs.map(p=>p.clone().project(camera));if(pr.some(p=>p.z>1))return;
  const xs=pr.map(p=>(p.x+1)/2*W),ys=pr.map(p=>(1-p.y)/2*H);const x0=Math.max(0,Math.min(...xs)),x1=Math.min(W,Math.max(...xs)),y0=Math.max(0,Math.min(...ys)),y1=Math.min(H,Math.max(...ys));
  const full=(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys));const ar=Math.max(0,x1-x0)*Math.max(0,y1-y0);
  res.push({id,facing,frac:full>0?+(ar/full).toFixed(2):0,wpx:+(x1-x0).toFixed(0),cx:+((x0+x1)/2/W).toFixed(2),cy:+((y0+y1)/2/H).toFixed(2)});};
 brandSigns.forEach((p,i)=>{const m=p.children[0] as THREE.Mesh;test('sign'+i,m,(m.geometry as THREE.PlaneGeometry).parameters.width*.84,(m.geometry as THREE.PlaneGeometry).parameters.height*.66);});
 if(HOST.root.visible){const c=HOST.torso.localToWorld(V(0,.84*1.08,.3));const pr=c.clone().project(camera);const fw=V(0,0,1).transformDirection(HOST.root.matrixWorld);
  const p2=HOST.torso.localToWorld(V(.2,.84*1.08,.3)).project(camera);const wpx=Math.abs(p2.x-pr.x)*W/2*2;
  if(pr.z<1)res.push({id:'shirt',facing:fw.dot(cp.clone().sub(c))>0,frac:Math.abs(pr.x)<1&&Math.abs(pr.y)<1?1:0,wpx:+wpx.toFixed(0),cx:+((pr.x+1)/2).toFixed(2),cy:+((1-pr.y)/2).toFixed(2)});}
 // clearance: nearest bean / prop to the camera
 let clr=1e9,who='';
 for(const b of BEANS)if(b.root.visible){const p=b.root.position,d=Math.hypot(p.x-cp.x,p.y+1.7-cp.y,p.z-cp.z)-.9;if(d<clr){clr=d;who=b.root.name;}}
 const objs:[string,THREE.Object3D][]=[['JA',JA.g],['JB',JB.g],['JR',JRN.g],['H0',HJS[0].g],['H1',HJS[1].g],['H2',HJS[2].g],['H3',HJS[3].g],['TANK',TANK.g],['SEC',SEC.g],['PUMP',PUMP.g],['PAN1',PAN1.g],['PAN2',PAN2.g],['CAL',CAL.g],['CNT',CNT.g],['FLT',FLT.g],['CLIP',CLIP.g],['BENDB',BENDB.g],['SIGN1',SIGN1.g],['SIGN2',SIGN2.g],['BANNER',BANNER],['TAG1',TAG1.g],['WTANK',WTANK.g],['PLATE',PLATE],['GRD0',GRD[0].g],['LBL',LBL.g]];
 for(const [nm,o] of objs){let v=true;o.traverseAncestors(a=>{if(!a.visible)v=false;});if(!v||!o.visible)continue;bb.setFromObject(o);const d=bb.distanceToPoint(cp);if(d<clr){clr=d;who=nm;}}
 (window as any).contactDiagnostics={brand:res,clear:+clr.toFixed(2),who};}
(window as any).dbg={scene,camera,BEANS,HOST,PN2,PAN1,PAN2,SEC,JA,renderer,place,composer,water,THREE};
function renderWorld(f:number,draw=true){const t=f/30;
 const rise=kv(t,[[0,0],[1.199,0],[1.2,1],[10.699,1],[10.7,0],[99,0]]);
 const dusk=t>=22.45&&t<27.3?1:0;
 if(dusk>.001)look(L_DAY,L_DUSK,dusk);else look(L_DAY,L_RISE,rise);
 (rise>.5||dusk>.5?skyRise:skyDay).apply();
 const bgc=new THREE.Color();
 if(dusk>.5){(scene.fog as THREE.Fog).color.set('#e8a07a');(scene.fog as THREE.Fog).near=140;(scene.fog as THREE.Fog).far=520;scene.environmentIntensity=.55;}
 else if(rise>.5){(scene.fog as THREE.Fog).color.set('#f2c4a0');(scene.fog as THREE.Fog).near=140;(scene.fog as THREE.Fog).far=640;scene.environmentIntensity=.65;}
 else{(scene.fog as THREE.Fog).color.set('#dcecf4');(scene.fog as THREE.Fog).near=160;(scene.fog as THREE.Fog).far=820;scene.environmentIntensity=.8;}
 void bgc;
 water.mat.uniforms.uNear.value.copy(nearDay).lerp(nearRise,rise);water.mat.uniforms.uFar.value.copy(farDay).lerp(farRise,rise);water.mat.uniforms.uHaze.value.copy(hazeDay).lerp(hazeRise,rise);
 place(f);scene.updateMatrixWorld(true);
 let c=journey(MOVES,f,0);c=shake(c,f,[[F(TB1),.22,8],[F(TB2),.18,8],[F(TBURST),.25,9],[F(TSNAP),.12,6]]);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,10).addScaledVector(r,-7).add(V(0,18,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==26){Object.assign(shc,{left:-26,right:26,top:26,bottom:-26,far:140});shc.updateProjectionMatrix();}
 faceCam(QM);water.update(f,camera.position);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 FXs.update(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);probe(f);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
const PRE=Q.get('pre')!=='0';
if(PRE){for(let f=0;f<END;f+=1)renderWorld(f,false);}
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
await librarySettled();warmLibrary(renderer,scene,camera);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
