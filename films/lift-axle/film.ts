import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,CEL,type CastOptions} from '../../engine/character';
import {POSES,sitOn} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,debris,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryEnv,warmLibrary,libraryMaterial} from '../../templates/library/library';
import * as PR from '../../engine/tprops';
import * as TK from './truck';
import words0 from './audio/words.json';
// "Why Trucks Raise Their Wheels Off the Road" (lift axle): Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(41.6);
const PUNCT:Record<number,string>={8:'?',12:'.',16:'.',21:',',26:',',35:'.',41:',',43:',',47:'.',54:'?',60:',',66:'.',69:',',75:'.',78:',',89:'.',93:',',100:'.',103:',',108:'.',112:',',114:',',117:'.',119:':',121:'.',125:'.',129:':',134:',',141:'?'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const lerp=PR.lerp,out3=PR.out3;
/** smooth piecewise value: pts=[[t,v],...] eased (smootherstep) between neighbours */
const kv=(t:number,pts:number[][])=>{if(t<=pts[0][0])return pts[0][1];for(let i=1;i<pts.length;i++){if(t<pts[i][0]){const a=pts[i-1],b=pts[i];return a[1]+(b[1]-a[1])*smooth((t-a[0])/(b[0]-a[0]));}}return pts[pts.length-1][1];};
// ---- stations along one highway (x): S0 hook/label, ABX drive demo, WX weigh station + crane, SPX split and ending. DASH = cab set beside the road.
const OX0=11.5;                       // tractor origin when the trailer's middle axle (A2) sits at x=0
const S0=0,WX=200,SPX=300,ABX=90;
const DASH_AT=[60,0,34];
const TOL=6.5;const DS_K=.72;                        // lane offset for the two-truck scenes
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.5]},bloom:.4});
camera.far=1600;camera.updateProjectionMatrix();
const L_DAY={h:['#cfe6ff','#a8b890'] as [string,string],hi:1.2,k:'#fff1d2',ki:3.0,kp:[-6,16,9,0,0] as number[],r:'#ffe0b0',ri:.5,env:.8,bg:'#9cc8f0',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.45,.62,.64]};
const L_DUSK={h:['#ffb890','#6a4a78'] as [string,string],hi:.95,k:'#ff9a58',ki:2.7,kp:[-6,9,9,0,0] as number[],r:'#ff7a4a',ri:.8,env:.55,bg:'#e0805a',lit:'#ffe2c0',shade:'#7a4a98',rimc:'#ff8a5a',dir:[.7,.3,.5]};
const MODELS=['nature.tree_default','nature.tree_oak','nature.tree_cone','nature.tree_detailed','nature.rock_largeD','nature.rock_largeB','nature.rock_tallA','nature.plant_bushLarge','cityind.shipping-container-a','cityind.shipping-container-b','cityind.shipping-container-c','cityind.building-c','cityind.building-h','cityind.building-l','factory.cone','cityind.detail-tank-large'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','Asphalt010','Gravel022','Concrete034','Ground054']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:true,envIntensity:.6,rotation:1.3});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const {std,bx,sph,cyl,cv,tex}=PR;
scene.fog=new THREE.Fog('#dcecf4',160,820);
// ================= GROUND, ROAD, HILLS =================
const WORLD=new THREE.Group();scene.add(WORLD);
const grass=cv(512,512,(x,w,h)=>{x.fillStyle='#6fae48';x.fillRect(0,0,w,h);for(let i=0;i<500;i++){x.fillStyle=['#5f9c3c','#82bf56','#74b04a','#8cc660'][i%4];x.globalAlpha=.4;x.beginPath();x.ellipse(rnd(i)*w,rnd(i+9)*h,6+rnd(i+3)*26,4+rnd(i+5)*14,rnd(i)*3,0,7);x.fill();}x.globalAlpha=1;});
{const gp=new THREE.Mesh(new THREE.PlaneGeometry(1500,760),new THREE.MeshStandardMaterial({map:tex(grass,[75,38]),roughness:1}));gp.rotation.x=-Math.PI/2;gp.position.set(110,-.08,0);gp.receiveShadow=true;gp.userData.noInk=true;WORLD.add(gp);
 const rm=libraryMaterial('Asphalt010',90,3,{look:'stylised',tint:'#b9bcc8',bright:1.1});const rd=new THREE.Mesh(new THREE.PlaneGeometry(720,22),rm);rd.rotation.x=-Math.PI/2;rd.position.set(100,0,0);rd.receiveShadow=true;rd.userData.noInk=true;WORLD.add(rd);
 const lines=cv(1024,128,(x,w,h)=>{x.clearRect(0,0,w,h);x.fillStyle='#fff6d8';for(const zz of[-3.6,3.6]){const y=(1-(zz+11)/22)*h;for(let i=0;i<8;i++)x.fillRect(i*128+10,y-3,70,6);}x.fillStyle='#f4f0e4';x.fillRect(0,2,w,5);x.fillRect(0,h-7,w,5);});
 const lt=tex(lines,[720/64,1]);const lp=new THREE.Mesh(new THREE.PlaneGeometry(720,22),new THREE.MeshBasicMaterial({map:lt,transparent:true,toneMapped:false,depthWrite:false}));lp.rotation.x=-Math.PI/2;lp.position.set(100,.02,0);lp.userData.noInk=true;WORLD.add(lp);
 const gv=libraryMaterial('Gravel022',100,2,{look:'stylised',tint:'#c8b898',bright:1.2});for(const s of[-1,1]){const g=new THREE.Mesh(new THREE.PlaneGeometry(720,6),gv);g.rotation.x=-Math.PI/2;g.position.set(100,-.02,s*14);g.receiveShadow=true;g.userData.noInk=true;WORLD.add(g);}
 // weigh pad (hazard border) and apron
 const pad=cv(512,128,(x,w,h)=>{x.fillStyle='#8a909c';x.fillRect(0,0,w,h);x.fillStyle='#ffd23f';for(let i=-4;i<40;i++){x.beginPath();x.moveTo(i*28,0);x.lineTo(i*28+14,0);x.lineTo(i*28+14-20,20);x.lineTo(i*28-20,20);x.fill();x.beginPath();x.moveTo(i*28,h);x.lineTo(i*28+14,h);x.lineTo(i*28+14+20,h-20);x.lineTo(i*28+20,h-20);x.fill();}x.fillStyle='#6b717e';x.fillRect(0,20,w,h-40);for(let i=1;i<8;i++){x.fillStyle='rgba(0,0,0,.18)';x.fillRect(i*64,20,3,h-40);}});
 const pd=new THREE.Mesh(new THREE.PlaneGeometry(30,9),new THREE.MeshBasicMaterial({map:tex(pad,[1,1]),toneMapped:false}));pd.rotation.x=-Math.PI/2;pd.position.set(WX,.015,0);pd.userData.noInk=true;pd.receiveShadow=true;WORLD.add(pd);
 const ap=new THREE.Mesh(new THREE.PlaneGeometry(90,30),libraryMaterial('Concrete034',20,6,{look:'stylised',tint:'#d0d0d8',bright:1.1}));ap.rotation.x=-Math.PI/2;ap.position.set(WX-15,-.01,-26);ap.receiveShadow=true;ap.userData.noInk=true;WORLD.add(ap);}
{const hc=['#4f8f48','#5fa052','#3f7f4c','#6aa95a','#487f58'];
 for(let i=0;i<30;i++){const x=-300+i*40+rnd(i)*20,z=-200-rnd(i+3)*180,r=60+rnd(i+7)*60;const h=new THREE.Mesh(new THREE.SphereGeometry(r,24,14),new THREE.MeshStandardMaterial({color:hc[i%5],roughness:1}));h.scale.set(1.5,.5+rnd(i+1)*.3,1);h.position.set(x,-r*.25,z);h.userData.noInk=true;WORLD.add(h);}
 for(let i=0;i<10;i++){const x=-200+i*80+rnd(i+30)*30,z=170+rnd(i+31)*120,r=60+rnd(i+32)*50;const h=new THREE.Mesh(new THREE.SphereGeometry(r,24,14),new THREE.MeshStandardMaterial({color:hc[(i+2)%5],roughness:1}));h.scale.set(1.5,.45,1);h.position.set(x,-r*.25,z);h.userData.noInk=true;WORLD.add(h);}
 const mt=new THREE.Mesh(new THREE.ConeGeometry(240,330,28),new THREE.MeshStandardMaterial({color:'#8fa4c4',roughness:.9}));mt.position.set(260,150,-560);mt.userData.noInk=true;WORLD.add(mt);
 const cap=new THREE.Mesh(new THREE.ConeGeometry(100,140,28),new THREE.MeshStandardMaterial({color:'#f6f9ff',roughness:.8}));cap.position.set(260,250,-560);cap.userData.noInk=true;WORLD.add(cap);}
// trees, rocks, depot clutter (kept clear of the camera lanes at each station)
{const trees:[string,number,number,number,string][]=[];const keep=(x:number,z:number)=>{if(Math.abs(x-DASH_AT[0])<28&&z>14)return false;if(Math.abs(z)<18)return false;if(z>14&&(z<30||Math.abs(x-SPX)<40)&&(Math.abs(x-S0)<30||Math.abs(x-WX)<34||Math.abs(x-SPX)<34||Math.abs(x-100)<26))return false;if(z<-12&&z>-40&&Math.abs(x-WX)<45)return false;return true;};
 let n=0;for(let i=0;i<120&&n<46;i++){const x=-230+rnd(i+50)*700,sz=rnd(i+60)>.45?-1:1,z=sz*(20+rnd(i+70)*50);if(!keep(x,z))continue;n++;
  trees.push([['nature.tree_default','nature.tree_oak','nature.tree_cone','nature.tree_detailed'][i%4],x,z,9+rnd(i+80)*8,['#6a9c44','#4f8a3c','#5b9a4c','#78a64a'][i%4]]);}
 for(const [nm,x,z,h,c] of trees)M(nm,{height:h,at:[x,0,z],ry:rnd(x)*6,parent:WORLD,hue:c,hueMix:.7});
 for(const [nm,x,z,h] of[['nature.rock_largeD',-30,24,3.2],['nature.rock_largeB',170,26,3],['nature.rock_tallA',250,-24,4.5],['nature.rock_largeD',335,24,3.4]] as any[])M(nm,{height:h,at:[x,0,z],ry:rnd(x)*6,parent:WORLD,hue:'#9a8a78',hueMix:.5});
 // containers, buildings, tanks behind the road
 const cs=['cityind.shipping-container-a','cityind.shipping-container-b','cityind.shipping-container-c'];
 [[-8,-24],[8,-26],[-2,-26.5],[128,-30],[140,-27],[WX-42,-25],[WX-28,-24],[WX+40,-27],[SPX-24,-26],[SPX+22,-25],[SPX+34,-25]].forEach(([x,z],i)=>{M(cs[i%3],{length:11,at:[x,0,z],ry:(i%2?.1:-.06),parent:WORLD});if(i%2===0)M(cs[(i+1)%3],{length:11,at:[x+.4,5.2,z],ry:(i%2?.1:-.06)+.04,parent:WORLD});});
 M('cityind.building-c',{height:11,at:[WX-14,0,-20],ry:0,parent:WORLD});M('cityind.building-h',{height:9,at:[SPX+4,0,-34],ry:0,parent:WORLD});M('cityind.building-l',{height:13,at:[-34,0,-34],ry:0,parent:WORLD});M('cityind.building-c',{height:10,at:[100,0,-38],ry:0,parent:WORLD});
 M('cityind.detail-tank-large',{height:9,at:[WX+26,0,-22],ry:0,parent:WORLD});
 for(let i=0;i<8;i++){M('factory.cone',{height:1.8,at:[WX+17-i*2.2,0,-8.2],parent:WORLD});}}
// ================= TRUCKS, CRATES, CRANE, SLAB =================
const HERO=TK.makeTruck('#e5432a','#ffd23f'),TR2=TK.makeTruck('#2f6fe0','#ffffff');scene.add(HERO.g,TR2.g);
const mkCrates=(n:number,base:number[])=>Array.from({length:n},(_,i)=>{const c=TK.makeCrate(i%2?'10 T':'12 T');c.position.set(TK.CRATE_X[i%3],base[i],0);return c;});
const HC=mkCrates(6,[0,0,0,TK.CRATE_H,TK.CRATE_H,TK.CRATE_H]);HC.forEach(c=>HERO.cargo.add(c));
const TC=mkCrates(3,[0,0,0]);TC.forEach(c=>TR2.cargo.add(c));
const GAN=TK.makeGantry(WX-9,WX+13,25);scene.add(GAN.g);
const SLAB=TK.makeSlab(WX,1.95);scene.add(SLAB.g);
// ================= BOARDS =================
const lab=(txt:string,bg:string,w=5.4,h=1.8,fg='#ffffff',ink='#20142a',legH=0)=>{const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,'#ffd23f')(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.88,H_*.64,fg,ink,900,.09);},{frame:'#2a1a12',legH});b.g.visible=false;scene.add(b.g);return b;};
const LIFTB=lab('LIFT AXLE','#1c4f8a',5.8,2.4,'#ffffff','#08203a',4.6);
const LARROW=PR.arrow3(1.6,'#ffd23f',.13);LARROW.rotation.z=Math.PI;LARROW.visible=false;scene.add(LARROW);
const EMPT=lab('EMPTY','#7a2a8a',4.6,1.7,'#ffd23f','#200a30',5.3);
const T6=lab('6 TYRES','#1c4f8a',4.8,1.6),T4=lab('4 TYRES','#7a2a14',4.8,1.6);
const LDRAG=lab('LESS DRAG','#0a7a9a',6.4,1.8),LWEAR=lab('LESS WEAR','#7a2a8a',6.4,1.8),LFUEL=lab('LESS FUEL','#1c7a3e',6.4,1.7);
const LIMITB=lab('AXLE LIMIT','#c0392b',6.6,2.2,'#ffffff','#2a0a00',2.2);
const UPTO=lab('UP TO','#7a2a8a',3.6,1.2,'#ffd23f','#200a30');
const X16=PR.board(5.2,3,()=>{},{frame:'#2a1a12',legH:1.2});X16.g.visible=false;scene.add(X16.g);let x16k='';
const CHEATB=lab('CHEATER AXLE','#c0392b',7.6,1.7,'#ffffff','#2a0a00');
const UPEMP=lab('UP = EMPTY','#7a2a8a',7.2,1.9,'#ffd23f','#200a30'),DNLOAD=lab('DOWN = LOADED','#1c4f8a',8.0,1.9,'#ffffff','#08203a');
const AXUP=lab('AXLE UP','#b8620a',3.8,1.0,'#fff2c0','#3a1800');
const FINED=PR.board(9,3.8,(c,w,h)=>{c.fillStyle='#fff6e8';c.fillRect(0,0,w,h);c.save();c.translate(w/2,h/2);c.rotate(-.1);c.strokeStyle='#d8261e';c.lineWidth=h*.06;c.strokeRect(-w*.44,-h*.32,w*.88,h*.64);PR.fitText(c,'FINED',0,0,w*.78,h*.5,'#d8261e','#fff6e8',900,.05);c.restore();},{frame:'#7a1010'});FINED.g.visible=false;scene.add(FINED.g);
const SIGN1=PR.board(6.6,3.2,(c,w,h)=>{PR.frameDraw('#1c7a3e','#ffe9b0')(c,w,h);PR.fitText(c,'1',w*.13,h*.5,w*.2,h*.8,'#ffffff','#082a14',900,.08);PR.fitText(c,'SAVE FUEL',w*.58,h*.5,w*.66,h*.38,'#ffffff','#082a14',900,.1);},{frame:'#2a1a12',legH:1.6});
const SIGN2=PR.board(6.6,3.2,(c,w,h)=>{PR.frameDraw('#c0392b','#ffe9b0')(c,w,h);PR.fitText(c,'2',w*.13,h*.5,w*.2,h*.8,'#ffffff','#2a0a00',900,.08);PR.fitText(c,'STAY SAFE',w*.58,h*.5,w*.66,h*.38,'#ffffff','#2a0a00',900,.1);},{frame:'#2a1a12',legH:1.6});
for(const s of[SIGN1,SIGN2]){s.g.visible=false;scene.add(s.g);}
const DRG=[0,1,2].map(()=>{const a=PR.arrow3(2.6,'#4ad8ff',.15);a.rotation.z=Math.PI/2;a.visible=false;scene.add(a);return a;}),DRH=[0,1,2].map(()=>{const a=PR.arrow3(2.6,'#4ad8ff',.15);a.rotation.z=Math.PI/2;a.visible=false;scene.add(a);return a;});
const QM=TK.glyph('?');QM.visible=false;scene.add(QM);
// tread gauge stand (two bars), tower display (axle bars / big counter), traffic light
const TREAD=PR.board(7.4,4.4,()=>{},{frame:'#20142a',legH:1.2});TREAD.g.visible=false;scene.add(TREAD.g);let treadK='';
const TOWER=new THREE.Group();TOWER.position.set(WX,0,-3.8);scene.add(TOWER);
for(const s of[-1,1])bx(.55,16,.55,std('#3a3f4c',.6,.3),s*4.6,8,0,TOWER);
const DISP=PR.board(9.6,4.6,()=>{},{frame:'#20142a'});DISP.g.position.set(0,14.6,0);TOWER.add(DISP.g);let dispK='';
const BRANDS=brandSign({w:8.4,h:2.5,style:'poster',bg:'#ffd23f',glow:1.1});BRANDS.position.set(0,9.9,.3);TOWER.add(BRANDS);bx(8.9,3.0,.3,std('#20142a',.6),0,9.9,.1,TOWER);
const TL=new THREE.Group();TL.position.set(8,0,0);TOWER.add(TL);bx(.4,12,.4,std('#3a3f4c',.6,.3),0,6,0,TL);bx(1.5,4.1,1.1,std('#20242e',.6),0,13.8,0,TL);
const lamps=['#ff2a1a','#ffb020','#2aff6a'].map((c,i)=>{const m=new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(.15),toneMapped:false});const s=new THREE.Mesh(new THREE.SphereGeometry(.46,16,12),m);s.position.set(0,14.9-i*1.3,.62);s.userData.noInk=true;TL.add(s);return {m,c:new THREE.Color(c)};});
const BANNER=new THREE.Group();BANNER.position.set(SPX,0,2);scene.add(BANNER);BANNER.visible=false;
{const p=brandSign({w:19,h:5.4,style:'banner',bg:'#ffd23f',glow:1.08});p.position.set(0,14.8,0);BANNER.add(p);bx(19.4,5.8,.4,std('#20142a',.6),0,14.8,-.25,BANNER);for(const s of[-1,1])cyl(.3,.3,14,std('#6a4020',.7),s*9.2,7,-.3,BANNER);}
const brandSigns:THREE.Object3D[]=[BRANDS,BANNER.children[0]];
// ================= DASH SET =================
const DASH=TK.makeDash();DASH.g.position.set(DASH_AT[0],DASH_AT[1],DASH_AT[2]);DASH.g.scale.setScalar(DS_K);scene.add(DASH.g);
// ================= CAST =================
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HOSTSUIT='#2f63e6';
const HOST=bean({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.25,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3});HOST.head.add(PR.hardHat('#ffd23f'));
const DRIVER=bean({name:'driver',suit:'#ff8a2a',pants:'#3a4a6a',headwear:'cap',hwColor:'#1c4f8a',hwBrim:'#14386a',seed:9,stache:true,stacheColor:'#5a3a22'});
const CHEAT=bean({name:'cheat',suit:'#22303a',pants:'#1c2230',headwear:'cap',hwColor:'#22303a',hwBrim:'#12181e',glasses:true,seed:21,hairColor:'#1a1a1a'});
const INSP=bean({name:'insp',suit:'#ffd23f',pants:'#2a3a52',headwear:'flatcap',hwColor:'#2a3a52',seed:17,glasses:true,stache:'neat',stacheColor:'#3a3a3a'});
const BEANS=[HOST,DRIVER,CHEAT,INSP];BEANS.forEach(b=>{b.noBlinkUntil=0;});
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const ST=POSES.stand.pose;
// host
K(HOST,0,'neutral',{...ST});K(HOST,2.3,'alert',{...POSES.point.pose,twist:-.3,hy:.4},6);K(HOST,3.6,'beam',{...POSES.point.pose,twist:-.3,hy:.35,rh:[1.0,1.1,.5]},8);K(HOST,4.5,'content',{...ST},8);
K(HOST,13.5,'unimpressed',{...POSES.armsCrossed.pose,hy:.3},6);K(HOST,13.8,'sheepish',{...POSES.shrug.pose},6);
for(let t=14.0,k=0;t<15.2;t+=.2,k++)K(HOST,t,'glare',{...ST,rh:[.45+(k%2?.3:-.1),1.05,.5],lh:[-.3,-.28,.06],hy:.35},3);
K(HOST,37.6,'beam',{...ST,rh:[.9,.95,.4],lh:[-.35,-.28,.06]},5);K(HOST,T(127)-.02,'idea',{...ST,lh:[-1.0,.95,.4],rh:[.36,-.28,.06],twist:.15},6);K(HOST,T(129)-.02,'idea',{...ST,rh:[1.0,.95,.4],lh:[-.36,-.28,.06],twist:-.15},6);K(HOST,40.2,'smug',{...POSES.proud.pose},10);
// driver and cheater at the dash (seated; the camera sees them from the right-rear)
const SEAT=sitOn(.8,'content',DRIVER);
K(DRIVER,5.8,'content',{...SEAT.pose,hy:-.7,hp:0},0);K(DRIVER,6.2,'alert',{...SEAT.pose,hy:-.9,lh:[-.4,.35,.55],lean:.1},6);K(DRIVER,6.9,'smug',{...SEAT.pose,hy:-1.3,lean:0},8);
K(DRIVER,12.5,'content',{...SEAT.pose,hy:-1.1,lh:[-.5,.2,.4],rh:[.5,.2,.4]},0);K(DRIVER,13.0,'beam',{...SEAT.pose,hy:-1.2},8);
K(CHEAT,29.1,'deadpan',{...SEAT.pose,hy:-1.5,hp:.05},0);K(CHEAT,29.7,'smug',{...SEAT.pose,hy:-1.6,hp:-.05},8);K(CHEAT,30.6,'wink',{...SEAT.pose,hy:-1.6,lean:.1},6);
// inspector
K(INSP,0,'deadpan',{...POSES.armsCrossed.pose});K(INSP,T(110)-.2,'glare',{...POSES.armsCrossed.pose,hy:.2},8);K(INSP,33.55,'glare',{...ST,rh:[.5,1.5,.2],lh:[-.3,-.28,.06],lean:-.1},6);K(INSP,T(116)+.0,'glare',{...ST,rh:[.6,.5,.75],lh:[-.3,-.28,.06],lean:.35,hp:-.1},3);K(INSP,T(116)+.5,'smug',{...POSES.armsCrossed.pose},8);
// ================= CAMERA =================
const heroOx=(t:number)=>{if(t<2.4){const u=t/2.4;return OX0-16.8*(1-u)*(1-u);}if(t<9.45)return OX0;if(t<13.5)return ABX+11.5+8*(t-9.45);if(t<15.2)return OX0;if(t<34.85)return WX+11.5;return SPX-6+11.5;};
const cam=(pos:P,look:P,fov=62,dof=2,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const DS=DASH_AT;
type Spec={pos:[P,P],look:[P,P],fov:[number,number],dof?:number,rel?:'hero',e?:(x:number)=>number};
const SHOTS:Spec[]=[
 /*0 hook: low, hard push at the lifted bogie*/ {pos:[[1.5,1.0,15],[1.5,1.2,9.6]],look:[[1.5,1.9,0],[3,2.3,0]],fov:[66,62],rel:'hero',e:ease.out},
 /*1 wheels in the air*/ {pos:[[4.6,.7,7.6],[5.6,.9,5.8]],look:[[3,2.5,0],[3,2.6,0]],fov:[68,64],rel:'hero'},
 /*2 board + host*/ {pos:[[12,2,20],[9,2.4,17]],look:[[4.5,3.9,2],[4,3.8,2]],fov:[56,50]},
 /*3 lift axle macro*/ {pos:[[-1,1.4,11],[2,1.8,9.5]],look:[[3,3.4,1],[3,3.2,1]],fov:[56,48]},
 /*4 empty flatbed*/ {pos:[[23,3,17],[15,4.2,14]],look:[[4.4,3.6,0],[4.4,4.6,0]],fov:[58,52]},
 /*5 dash: finger on the switch*/ {pos:[[66,3.4,35],[65,3.6,35.6]],look:[[59.7,2.6,33.2],[59.6,2.7,33.2]],fov:[40,36]},
 /*6 x-ray: air bags inflate*/ {pos:[[-3,1.8,8.8],[0,2.0,7.0]],look:[[4.5,2.7,0],[4.8,2.7,0]],fov:[52,46]},
 /*7 axle rises off the road*/ {pos:[[11,1.0,10],[8,.8,8]],look:[[1,2.5,0],[2,2.6,0]],fov:[60,56]},
 /*8 two trucks rolling*/ {pos:[[-2,10,28],[0,8,25]],look:[[4,2,0],[4,2,0]],fov:[58,56],rel:'hero'},
 /*9 less drag*/ {pos:[[2,1.8,17],[3,2.0,13.5]],look:[[-4,2.2,1],[-4,2.4,0]],fov:[62,58],rel:'hero'},
 /*10 less wear gauge*/ {pos:[[ABX+12,2.6,26],[ABX+13.5,2.8,22]],look:[[ABX+19,3.8,12.5],[ABX+19,3.8,12.5]],fov:[54,48]},
 /*11 less fuel: dash dial*/ {pos:[[53,6.2,37.4],[54,5.8,36.6]],look:[[58.2,2.4,33.2],[58.1,2.4,33.1]],fov:[42,36]},
 /*12 doubter*/ {pos:[[3,3.2,17],[5,3.2,15.5]],look:[[9,3.0,4.6],[9,3.2,4.6]],fov:[48,44]},
 /*13 look at the lifted wheel*/ {pos:[[12,1.5,10],[8,1.2,8]],look:[[4,2.6,2],[3.5,2.4,1.5]],fov:[60,56]},
 /*14 crane lowers crates*/ {pos:[[WX+14,1.2,15],[WX+10,2.0,12]],look:[[WX+2,8,0],[WX+2,5.5,0]],fov:[66,60]},
 /*15 trailer squats*/ {pos:[[WX-8,1.0,10],[WX-5,1.2,8]],look:[[WX-2,2.8,0],[WX-2,2.8,0]],fov:[60,56]},
 /*16 per-axle readouts*/ {pos:[[WX-1,1.5,17],[WX,2,14]],look:[[WX,10,-3],[WX,10.5,-3]],fov:[62,55]},
 /*17 AXLE LIMIT sign*/ {pos:[[WX+1,2.0,20],[WX-3,2.2,17.5]],look:[[WX-8.5,3.3,5.5],[WX-8.5,3.3,5.5]],fov:[52,46]},
 /*18 counter climbs*/ {pos:[[WX+1,1.6,16],[WX,2.4,13]],look:[[WX,9,-3],[WX,9.5,-3]],fov:[62,58]},
 /*19 20,000 LB*/ {pos:[[WX+3,2.4,14],[WX+.5,3,10.5]],look:[[WX,11,-3],[WX,12.5,-3]],fov:[56,48]},
 /*20 double the load*/ {pos:[[WX+9,1.5,15],[WX+6,2.5,12]],look:[[WX,6,0],[WX,8,0]],fov:[62,60]},
 /*21 slab under the wheel*/ {pos:[[WX-7,2.4,15],[WX-4.5,2.0,13.5]],look:[[WX+3,1.8,4],[WX+3,1.8,4]],fov:[56,50]},
 /*22 cracks grow*/ {pos:[[WX-4.5,2.0,13.5],[WX-2,1.6,12]],look:[[WX+3,1.6,3.6],[WX+3,1.5,3.4]],fov:[50,46]},
 /*23 x16, the slab breaks*/ {pos:[[WX-2,1.4,12],[WX+.5,2.8,14.5]],look:[[WX+3,1.6,3.4],[WX+3,2.2,3.4]],fov:[46,54]},
 /*24 loaded truck, wide*/ {pos:[[WX-18,4,26],[WX-12,3,22]],look:[[WX-2,4,0],[WX-2,4,0]],fov:[62,60]},
 /*25 x-ray: axle drops*/ {pos:[[WX-3,2.0,11],[WX,2.2,9.5]],look:[[WX+4.5,2.6,0],[WX+4.8,2.6,0]],fov:[54,48]},
 /*26 bars even and green*/ {pos:[[WX+2,1.6,17],[WX,3.6,14]],look:[[WX,9,-3],[WX,9.2,-3]],fov:[64,58]},
 /*27 cheater at the dash*/ {pos:[[66,3.4,35],[65,3.6,35.6]],look:[[59.7,2.6,33.2],[59.6,2.7,33.2]],fov:[40,36]},
 /*28 the loaded axle rises*/ {pos:[[WX+20,3.5,22],[WX+14,2.5,16]],look:[[WX,3.5,0],[WX,3.5,0]],fov:[62,54]},
 /*29 light turns red*/ {pos:[[WX+8,2.0,16],[WX+4,3.5,13]],look:[[WX+2,10,-3],[WX+2,10.5,-3]],fov:[64,56]},
 /*30 the neighbour axle bends*/ {pos:[[WX-13,1.5,3],[WX-9.5,1.3,1.5]],look:[[WX-3,1.6,0],[WX-3,1.7,0]],fov:[50,44]},
 /*31 FINED*/ {pos:[[WX-6,2,16],[WX-4,3,13]],look:[[WX-1,11,-1],[WX-1,12.5,-1]],fov:[64,56]},
 /*32 UP = EMPTY*/ {pos:[[SPX-16,11,30],[SPX-12,10,27]],look:[[SPX-6,2.5,6],[SPX-5,2.6,5]],fov:[54,48]},
 /*33 DOWN = LOADED*/ {pos:[[SPX-8,11,30],[SPX+2,11,28]],look:[[SPX+4,3,-2],[SPX+6,3.5,-5]],fov:[54,50]},
 /*34 comment: pull back*/ {pos:[[SPX,3.2,13.5],[SPX+2,13,46]],look:[[SPX,3.3,8],[SPX,8,-2]],fov:[44,62],e:(x:number)=>ease.inOut(clamp((x-.42)/.58))},
];
const CUT=[0,1.2,2.3,3.58,4.7,5.8,7.25,8.35,9.45,10.75,11.55,12.5,13.5,14.4,15.2,16.2,16.9,17.7,18.5,20.0,21.9,22.85,24.0,25.05,26.0,27.2,28.2,29.1,30.7,31.6,32.9,33.95,34.85,36.3,37.6];
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const t=f/30,k=(s.e||ease.drift)(clamp((f-F(a))/(F(b)-F(a))));const p=lerp3(s.pos[0],s.pos[1],k),l=lerp3(s.look[0],s.look[1],k);
 if(s.rel==='hero'){const dx=heroOx(t)-11.5;p[0]+=dx;l[0]+=dx;}return cam(p,l,s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??2,0);}};});
const CAMQ=Q.get('cam');if(CAMQ){const c=CAMQ.split(',').map(Number);MOVES.length=0;MOVES.push({a:0,b:END,blend:0,at(){return cam([c[0],c[1],c[2]],[c[3],c[4],c[5]],c[6]||50,2);}});}
const cutFrames=CUT.map(F);
// ================= FX =================
const FX_LIST:any[]=[];
for(const [t,k] of[[16.0,0],[16.12,1],[16.24,2]] as number[][])FX_LIST.push(dust({at:F(t),origin:[WX+6.5-k*4,TK.DECKT+.1,0],count:6,size:[.12,.3],radius:.9,seed:20+k,ink:false,colors:['#e8e4dc','#d0ccc4']}));
for(const [t,k] of[[22.5,0],[22.62,1],[22.74,2]] as number[][])FX_LIST.push(dust({at:F(t),origin:[WX+6.5-k*4,TK.DECKT+TK.CRATE_H+.1,0],count:6,size:[.12,.3],radius:.9,seed:30+k,ink:false,colors:['#e8e4dc','#d0ccc4']}));
FX_LIST.push(dust({at:F(25.1),origin:[WX,.3,1.95],count:10,size:[.18,.45],radius:1.6,seed:41,ink:false,colors:['#d8d0c4','#b8aea0','#e8e0d4']}));
FX_LIST.push(debris({at:F(25.1),origin:[WX,.4,1.95],dir:[0,.9,.5],count:30,speed:[2,6],size:[.15,.5],gravity:12,floorY:0,colors:['#4a4f5c','#6b717e','#2a2d36'],seed:7}));
FX_LIST.push(flash({at:F(25.1),origin:[WX,.8,2.6],size:1.2,light:10,frames:5}));
FX_LIST.push(debris({at:F(33.1),origin:[WX-.5,1.6,0],dir:[0,.6,1],count:16,speed:[1.5,4],size:[.1,.3],gravity:9,floorY:0,colors:['#ff7a2a','#ffd23f','#4a4f5c'],seed:9}));
const FXs=fxSet(...FX_LIST);scene.add(FXs.group);
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const qx=(a:number)=>new THREE.Quaternion().setFromAxisAngle(V(1,0,0),a),qy=(a:number)=>new THREE.Quaternion().setFromAxisAngle(V(0,1,0),a);
const put=(b:Bean,vis:boolean,x:number,z:number,ry:number,y=0)=>{b.root.visible=vis;if(vis){b.root.position.set(x,y,z);b.root.quaternion.copy(qy(ry));}};
const bb=new THREE.Box3();
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const liftOf=(t:number)=>kv(t,[[0,1],[7.25,1],[7.26,0],[8.0,0],[8.95,1],[27.5,1],[28.4,0],[30.75,0],[31.6,1],[99,1]]);
const infOf=(t:number)=>kv(t,[[0,1],[7.25,1],[7.26,0],[7.45,0],[8.0,1],[27.45,1],[27.9,0],[30.7,0],[31.1,1],[99,1]]);
const glowOf=(t:number)=>{const b=(a:number,c:number)=>t>a&&t<c?Math.sin(Math.PI*(t-a)/(c-a)):0;return Math.max(b(7.3,9.0),b(27.4,28.5),b(30.7,31.7));};
const squatOf=(t:number)=>.25*smooth((t-16.0)/.35)+.2*smooth((t-22.55)/.35)+.04*Math.sin(Math.max(0,t-16.3)*10)*Math.exp(-Math.max(0,t-16.3)*3)*(t>16.3?1:0);
const bendOf=(t:number,i:number)=>(i>0?.3:0)*smooth((t-32.9)/.9);
const barsOf=(t:number)=>{const sh=kv(t,[[0,0],[28.3,0],[28.9,1],[30.7,1],[31.6,0],[99,0]]);const heavy=t<22.7?13.5:t<22.9?13.5+13.5*smooth((t-22.7)/.2):27;const e=heavy*(1-sh)+18*sh;return [18*sh,e,e];};
const drawBars=(v:number[])=>(c:CanvasRenderingContext2D,w:number,h:number)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.025;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);
 PR.fitText(c,'AXLE LOAD',w/2,h*.1,w*.5,h*.13,'#ffd23f','#050a18',900,.08);
 const x0=w*.1,bw=w*.2,gap=w*.06,base=h*.9,top=h*.2,lim=20/34;
 v.forEach((val,i)=>{const x=x0+i*(bw+gap)+w*.03;const hh=(base-top)*Math.min(1,val/34);const over=val>20.01;c.fillStyle='#1c2236';c.fillRect(x,top,bw,base-top);if(val>.05){c.fillStyle=over?'#ff3a2a':'#38e07a';c.fillRect(x,base-hh,bw,hh);}
  PR.fitText(c,'A'+(i+1),x+bw/2,base+h*.045,bw*.7,h*.08,'#ffffff','#050a18',900,.08);
  if(val>.05)PR.fitText(c,Math.round(val*1000).toLocaleString('en-US'),x+bw/2,Math.max(top+h*.06,base-hh-h*.06),bw*1.1,h*.085,over?'#ffb0a0':'#c8ffd8','#050a18',900,.1);});
 const ly=base-(base-top)*lim;c.strokeStyle='#ffffff';c.lineWidth=h*.014;c.setLineDash([h*.04,h*.03]);c.beginPath();c.moveTo(x0-w*.02,ly);c.lineTo(x0+3*(bw+gap),ly);c.stroke();c.setLineDash([]);
 c.fillStyle='#ffd23f';c.fillRect(w*.8,ly-h*.05,w*.17,h*.1);PR.fitText(c,'LIMIT',w*.885,ly,w*.15,h*.08,'#20142a','#ffd23f',900,.02);};
const drawCount=(lb:number)=>(c:CanvasRenderingContext2D,w:number,h:number)=>{const over=lb>20000;c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle=over?'#ff5a3a':'#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);
 PR.fitText(c,Math.round(lb).toLocaleString('en-US')+' LB',w/2,h*.4,w*.88,h*.5,over?'#ff6a4a':lb>=19900?'#7affb0':'#ffffff','#050a18',900,.08);
 const bx0=w*.08,bw=w*.84,by=h*.78,bh=h*.1;c.fillStyle='#1c2236';c.fillRect(bx0,by,bw,bh);c.fillStyle=over?'#ff3a2a':'#38e07a';c.fillRect(bx0,by,bw*Math.min(1,lb/40000),bh);c.fillStyle='#ffffff';c.fillRect(bx0+bw*.5-3,by-h*.04,6,bh+h*.08);PR.fitText(c,'LIMIT',bx0+bw*.5,by-h*.09,w*.2,h*.08,'#ffd23f','#050a18',900,.1);};
const mkTxt=(c:CanvasRenderingContext2D,w:number,h:number,s:string,sz:number,y:number,fg='#fff',ink='#0a0618')=>PR.fitText(c,s,w/2,y*h,w*.88,sz*h,fg,ink,900,.08);
const dialAng=(v:number)=>1.26-2.52*v;
const faceCam=(o:THREE.Object3D)=>{o.quaternion.copy(camera.quaternion);};
function truckState(T:typeof HERO,t:number,which:'hero'|'t2'){
 const ox=which==='hero'?heroOx(t):SPX+11.5,oz=which==='hero'?(t>=9.45&&t<13.5?TOL:t>=34.85&&t<37.6?TOL:t>=37.6?-1.5:0):(t>=34.85?-TOL:-TOL);
 let x=ox,z=oz;if(which==='t2'){x=t<20?ABX+11.5+8*(t-9.45):SPX+6+11.5;}
 T.g.position.set(x,0,z);
 const spin=x/TK.WR;
 if(which==='hero')T.update({spin,lift:liftOf(t),inf:infOf(t),squat:squatOf(t),bend:[0,bendOf(t,1),bendOf(t,2)],glow:glowOf(t),xray:(win(t,7.25,8.35)||win(t,27.2,28.2))?1:0,stress:t>=32.9?smooth((t-32.9)/.8)*(1-smooth((t-34.4)/.5)):0});
 else T.update({spin,lift:0,inf:0,squat:t>=34.85?.3:0,bend:[0,0,0],glow:0,xray:0,stress:0});
}
function place(f:number){const t=f/30;
 // ---- light turn at the twist (58% = 24.1 s): the day goes amber while the road breaks
 // ---- trucks
 truckState(HERO,t,'hero');truckState(TR2,t,'t2');
 TR2.g.visible=win(t,9.45,13.5)||win(t,34.85,37.6);
 // crates: layer 1 and 2 hang from the gantry hoists until they land
 const land=[[15.95,16.1,16.25],[22.55,22.65,22.75]];
 HC.forEach((c,i)=>{const layer=i<3?0:1,k=i%3,t0=layer?21.9:15.2,tl=land[layer][k];const u=clamp((t-t0)/(tl-t0));const yo=9*(1-smooth(u));const base=layer?TK.CRATE_H:0;
  c.visible=t>=t0-.05&&t<34.85;c.position.set(TK.CRATE_X[k],base+yo,0);});
 TC.forEach(c=>{c.visible=t>=34.85&&t<37.6;});
 // gantry hoists follow the crates, then rise
 GAN.hoists.forEach((h,k)=>{const x=WX+6.5-k*4;const layer=t>=21.5?1:0;const c=HC[k+layer*3],t0=layer?21.9:15.2,tl=land[layer][k];const top=GAN.yb-2.6;
  const base=(layer?TK.CRATE_H:0)+TK.DECKT;const crateTop=()=>base-squatOf(t)+c.position.y+TK.CRATE_H;
  const car=t>=t0-.05&&t<tl+.05;let hy=top;
  if(car)hy=Math.min(top,crateTop()+2.0);else if(t>=tl+.05&&t<tl+1.2){hy=lerp(base-squatOf(t)+TK.CRATE_H+2.0,top,smooth((t-tl-.1)/1.0));}
  h.t.position.set(x,GAN.yb+.5,0);h.hook.position.set(x,hy,0);h.cab.set(V(x,GAN.yb+.5,0),V(x,hy+.35,0));
  const tY=base-squatOf(t)+c.position.y+TK.CRATE_H;h.s1.mesh.visible=h.s2.mesh.visible=car;h.s1.set(V(x,hy-.3,0),V(x-1.3,tY,0));h.s2.set(V(x,hy-.3,0),V(x+1.3,tY,0));});
 // ---- slab (cracks from 23.4, breaks at 25.1 "sixteen")
 SLAB.update(kv(t,[[0,0],[22.9,0],[24.9,.55],[25.05,.7],[25.12,1],[99,1]]));
 // ---- boards
 {LIFTB.g.visible=win(t,T(10)-.05,4.7);LIFTB.g.position.set(3,4.6+1.2,4.2);LIFTB.g.scale.setScalar(popS(t,T(10)));LARROW.visible=LIFTB.g.visible;LARROW.position.set(3,4.4+Math.sin(t*6)*.12,3.6);
  EMPT.g.visible=win(t,T(21)-.05,5.8);EMPT.g.position.set(4.4,5.3+.85,4.6);EMPT.g.scale.setScalar(popS(t,T(21)));
  const abD=win(t,9.45,13.5),hx=heroOx(t)-11.5;
  T6.g.visible=abD&&t>=T(37)-.1&&t<10.75;T4.g.visible=T6.g.visible;
  T6.g.position.set(hx+7,7.8,-TOL);T4.g.position.set(hx-1,7.8,TOL);T6.g.scale.setScalar(popS(t,T(37)));T4.g.scale.setScalar(popS(t,T(37)+.12));
  LDRAG.g.visible=win(t,T(40)-.05,T(42));LDRAG.g.position.set(hx-6.5,7.6,0);LDRAG.g.scale.setScalar(popS(t,T(40)));
  {const on=win(t,T(40)-.05,T(42)+.1);DRG.forEach((a,i)=>{a.visible=on;a.position.set(hx-4.4-.5-.5*Math.sin(t*10+i*2),.9+i*1.0,-TOL);a.scale.setScalar(1.7*popS(t,T(40)));});DRH.forEach((a,i)=>{a.visible=on;a.position.set(hx-4.4-.5-.3*Math.sin(t*10+i*2),1.2+i*.8,TOL);a.scale.setScalar(.55*popS(t,T(40)));});}
  LWEAR.g.visible=win(t,Math.max(T(42)-.05,11.58),T(44)+.1);LWEAR.g.position.set(ABX+19,8.8,12.5);LWEAR.g.scale.setScalar(popS(t,T(42)));
  TREAD.g.visible=win(t,11.58,T(44)+.2);TREAD.g.scale.setScalar(popS(t,11.58));TREAD.g.position.set(ABX+19,1.2+2.2+.6,12.5);{const a=smooth((t-T(42))/1.1),k='g'+Math.round(a*20);if(k!==treadK){treadK=k;TREAD.redraw((c,w,h)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.03,h*.03,w-h*.06,h-h*.06);PR.fitText(c,'TREAD LEFT',w/2,h*.1,w*.6,h*.12,'#ffd23f','#050a18',900,.08);
    [['6 TYRES',1-.45*a,'#ff6a3a'],['4 TYRES',1-.2*a,'#38e07a']].forEach(([n,v,col]:any,i)=>{const x=w*(.14+i*.45),bw=w*.32,base=h*.84,top=h*.22;c.fillStyle='#1c2236';c.fillRect(x,top,bw,base-top);c.fillStyle=col;c.fillRect(x,base-(base-top)*v,bw,(base-top)*v);PR.fitText(c,n,x+bw/2,base+h*.06,bw*1.05,h*.09,'#ffffff','#050a18',900,.08);PR.fitText(c,Math.round(v*100)+'%',x+bw/2,base-(base-top)*v-h*.06,bw,h*.09,'#ffffff','#050a18',900,.1);});});}}
  LFUEL.g.visible=win(t,T(45)-.05,T(48)+.4);LFUEL.g.position.set(DS[0]-.2,DS[1]+7.3,DS[2]-2.6);LFUEL.g.scale.setScalar(popS(t,T(45))*.62);
  AXUP.g.visible=t>=6.62&&t<7.25;AXUP.g.position.set(DS[0]+.8,DS[1]+6.6,DS[2]-2.4);AXUP.g.scale.setScalar(popS(t,6.65)*.7);
  LIMITB.g.visible=win(t,T(62)-.1,T(69)+.2);LIMITB.g.position.set(WX-8.5,2.2+1.1,5.5);LIMITB.g.scale.setScalar(popS(t,T(62)));
  UPTO.g.visible=win(t,T(85)-.1,Math.min(T(89)+1.2,26.0));UPTO.g.position.set(WX+2.4,5.6,5.2);UPTO.g.scale.setScalar(.6*popS(t,T(85)));
  X16.g.visible=win(t,T(83)+.3,Math.min(T(89)+1.8,26.0));X16.g.position.set(WX+2.4,3.5,5.2);X16.g.userData.k=.55;
  if(X16.g.visible){const v=Math.round(1+15*smooth((t-24.1)/(25.2-24.1)));const k='x'+v;if(k!==x16k){x16k=k;X16.redraw((c,w,h)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);c.strokeStyle=v>=16?'#ff5a3a':'#ffd23f';c.lineWidth=h*.04;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,'x'+v,w/2,h*.52,w*.86,h*.72,v>=16?'#ff6a4a':'#ffffff','#050a18',900,.08);});}X16.g.scale.setScalar(.55*popS(t,T(83)+.3));}
  CHEATB.g.visible=win(t,30.65,31.6);CHEATB.g.position.set(WX+3,8.8,2.8);CHEATB.g.scale.setScalar(popS(t,30.7));
  UPEMP.g.visible=win(t,T(119)-.1,36.3);UPEMP.g.position.set(SPX-5,7.4,TOL);UPEMP.g.scale.setScalar(popS(t,T(119)));
  DNLOAD.g.visible=win(t,T(123)-.1,37.6);DNLOAD.g.position.set(SPX+7,11.2,-TOL);DNLOAD.g.scale.setScalar(popS(t,T(123)));
  QM.visible=win(t,T(49),15.2);{const p=popS(t,T(49),1.12,.35);QM.scale.setScalar(1.4*p);QM.position.set(9,6.4+.15*Math.sin(t*5),4.6);faceCam(QM);}
  FINED.g.visible=win(t,T(116)-.02,35.4);{const u=clamp((t-T(116))/.14);FINED.g.scale.setScalar(.45+.55*(1-(1-u)**2)+(t>T(116)+.14?.05*Math.exp(-(t-T(116)-.14)*14):0));FINED.g.position.set(WX-.5,13.4,-2.4+2.5*(1-u));}
  // tower display + traffic light
  let draw:any=null,k='';TOWER.visible=t>=16.8&&t<34.95;
  if(win(t,16.8,18.5)||win(t,26,34.95)){const v=barsOf(t).map(x=>Math.round(x*10)/10);k='B'+v.join('|');draw=drawBars(v);}
  else if(win(t,18.5,22.85)){const lb=t<21.95?20000*smooth((t-18.55)/(20.75-18.55)):20000+20000*smooth((t-21.95)/.65);const q=Math.round(lb/200)*200;k='C'+q;draw=drawCount(q);}
  if(draw&&k!==dispK){dispK=k;DISP.redraw(draw);}
  DISP.g.visible=!!draw;
  const red=win(t,31.6,34.95),grn=win(t,28.5,30.7);const fl=red?(Math.floor(t*5)%2?1:.35):1;lamps.forEach((l,i)=>{const on=i===0?red:i===2?grn:(!red&&!grn);l.m.color.copy(l.c).multiplyScalar(on?2.2*fl:.12);});
  TOWER.scale.setScalar(1);
  const towerP=popS(t,16.9,1.04,.3);if(win(t,16.8,17.3))DISP.g.scale.setScalar(towerP);else DISP.g.scale.setScalar(1);
  BRANDS.visible=true;
  SIGN1.g.visible=SIGN2.g.visible=t>=T(126)-.2;BANNER.visible=t>=T(126)-.2;
  if(SIGN1.g.visible){const p1=t>=T(127)?smooth((t-T(127))/.15):0,p2=t>=T(129)?smooth((t-T(129))/.15):0;const pk=(x:number)=>1+.14*Math.sin(clamp(x/.5)*Math.PI);
   SIGN1.g.position.set(SPX-5.2,3.4+0,8.2);SIGN2.g.position.set(SPX+5.2,3.4,8.2);
   SIGN1.g.scale.setScalar(Math.min(1.06,pop((t-T(126)+.2)/.3))*pk(t-T(127)));SIGN2.g.scale.setScalar(Math.min(1.06,pop((t-T(126)+.2)/.3))*pk(t-T(129)));
   (SIGN1.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*p1*Math.exp(-(t-T(127))*1.5)+(t>T(127)?.3:0));(SIGN2.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*p2*Math.exp(-(t-T(129))*1.5)+(t>T(129)?.3:0));}}
 // ---- dash set: switch, lamp, fuel needle
 {const flip=smooth((t-6.6)/.12)-smooth((t-30.55)/.1)*0;const up=t<20?smooth((t-6.62)/.1):smooth((t-30.62)/.1);
  DASH.sw.rotation.x=lerp(.6,-.6,up);((DASH.lamp.material) as THREE.MeshStandardMaterial).emissive.set(up>.5?'#ffb020':'#20ff6a');(DASH.lamp.material as THREE.MeshStandardMaterial).color.set(up>.5?'#ffb020':'#20ff6a');void flip;
  DASH.fuelNeedle.rotation.z=dialAng(.32+.4*smooth((t-12.5)/.9));}
 // ---- cast
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 if(win(t,2.3,4.7)||win(t,13.5,15.2))put(HOST,true,9,4.6,.35);
 if(t>=37.6)put(HOST,true,SPX,8.8,0);
 // seated at the dash
 const seatPos=V(DS[0]-.3*DS_K,DS[1],DS[2]+.5*DS_K);
 const dsit=(b:Bean,vis:boolean)=>{if(vis){put(b,true,seatPos.x,seatPos.z,Math.PI,0);}};
 dsit(DRIVER,win(t,5.8,7.25)||win(t,12.5,13.5));dsit(CHEAT,win(t,29.1,30.7));
 {DASH.g.updateMatrixWorld(true);const tip=DASH.sw.localToWorld(V(0,0,.95));
  if(win(t,5.8,7.25)){DRIVER.grip[0]=tip.clone().add(V(0,.25*(1-smooth((t-6.2)/.3)),0));}
  if(win(t,29.1,30.7)&&t>=30.2)CHEAT.grip[0]=tip.clone().add(V(0,.25*(1-smooth((t-30.25)/.3)),0));}
 if(win(t,15.2,34.85))put(INSP,true,WX+8.5,5.8,-.35);
 if(win(t,33.9,34.85)){put(INSP,true,WX-2.6,5.4,.05);}
}
// ---- brand probe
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
 for(const [nm,o] of[['HERO',HERO.g],['TR2',TR2.g],['TOWER',TOWER],['GAN',GAN.g],['DASH',DASH.g],['LIFTB',LIFTB.g],['LIMITB',LIMITB.g],['X16',X16.g],['SLAB',SLAB.g],['SIGN1',SIGN1.g],['SIGN2',SIGN2.g],['BANNER',BANNER]] as [string,THREE.Object3D][]){let v=true;o.traverseAncestors(a=>{if(!a.visible)v=false;});if(!v||!o.visible)continue;bb.setFromObject(o);const d=bb.distanceToPoint(cp);if(d<clr){clr=d;who=nm;}}
 (window as any).contactDiagnostics={brand:res,clear:+clr.toFixed(2),who};}
(window as any).dbg={scene,camera,BEANS,HERO,DASH,renderer,place,composer};
function renderWorld(f:number,draw=true){const t=f/30;
 const dusk=Math.min(smooth((t-23.2)/.8),1-smooth((t-26.2)/.7));
 look(L_DAY,L_DUSK,dusk);sky.apply();
 if(dusk>.5){scene.background=new THREE.Color('#e0805a').lerp(new THREE.Color('#9cc8f0'),1-dusk*1.0);(scene.fog as THREE.Fog).color.set('#e8a07a');(scene.fog as THREE.Fog).near=140;(scene.fog as THREE.Fog).far=520;scene.environmentIntensity=.6;}
 else{(scene.fog as THREE.Fog).color.set('#dcecf4');(scene.fog as THREE.Fog).near=160;(scene.fog as THREE.Fog).far=820;scene.environmentIntensity=.8;}
 place(f);const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,10).addScaledVector(r,-7).add(V(0,18,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==26){Object.assign(shc,{left:-26,right:26,top:26,bottom:-26,far:140});shc.updateProjectionMatrix();}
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
