import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,CEL,type CastOptions} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,smoke,splash,debris,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryEnv,warmLibrary,libraryMaterial} from '../../templates/library/library';
import {toonWater} from '../../engine/water';
import * as PR from '../../engine/tprops';
import words0 from './audio/words.json';
// "Tacoma Narrows / Galloping Gertie": Doodle Story Tales short. Every value is a pure function of the frame number f.
const F=(s:number)=>Math.round(s*30);
const END=F(67.362);
const PUNCT:Record<number,string>={6:'.',8:'.',10:'.',29:'.',40:'.',45:'.',52:'.',57:'.',59:'.',63:'.',65:'.',71:'.',77:',',88:'.',97:'.',98:'.',104:'.',111:'.',120:'.',123:'.',128:',',137:'.',143:'.',146:'.',153:'.',161:',',170:'.',175:'.',177:',',189:'.',202:'.',206:'.',210:':',218:'?'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(PUNCT[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const lerp=PR.lerp,out3=PR.out3;
const DY=14;                         // deck / bluff height
const SX=-140,SZ=20,SY=14.5;         // A/B section stand
const LABX=-205;                     // lab and wind tunnel
const DGX=125;                       // east diagram stage
const TB=T(182)-.02;                 // collapse start
const G=5.8;                         // fall acceleration
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.5]},bloom:.4});
camera.far=1600;camera.updateProjectionMatrix();
const L_DAY={h:['#cfe6ff','#a8b890'] as [string,string],hi:1.2,k:'#fff1d2',ki:3.0,kp:[-6,16,9,0,0] as number[],r:'#ffe0b0',ri:.5,env:.8,bg:'#9cc8f0',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.45,.62,.64]};
const L_STORM={h:['#c4ccd8','#7d8896'] as [string,string],hi:1.15,k:'#e8eef8',ki:1.9,kp:[-6,16,9,0,0] as number[],r:'#c8d4e4',ri:.4,env:.62,bg:'#9ca7b4',lit:'#f2f4f8',shade:'#8f98c0',rimc:'#c6d4f0',dir:[.45,.62,.64]};
const MODELS=['nature.tree_default','nature.tree_oak','nature.tree_cone','nature.tree_detailed','nature.rock_largeD','nature.rock_largeB','nature.rock_tallA','nature.plant_bushLarge'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','PavingStones092','Ground054']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:true,envIntensity:.6,rotation:1.3});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const {std,bx,sph,cyl,cv,tex}=PR;
scene.fog=new THREE.Fog('#dcecf4',160,820);
// ================= SEA, LAND, HILLS =================
const WORLD=new THREE.Group();scene.add(WORLD);
const water=toonWater({near:'#16a2c8',far:'#4cc0d2',deep:'#1388b8',haze:'#c4e8ee',foam:[[55,0,6,14],[-55,0,6,14],[-100,0,2,60],[100,0,2,60]]});water.mesh.scale.setScalar(2.6);water.mesh.position.y=0;WORLD.add(water.mesh);
const grass=cv(512,512,(x,w,h)=>{x.fillStyle='#6fae48';x.fillRect(0,0,w,h);for(let i=0;i<500;i++){x.fillStyle=['#5f9c3c','#82bf56','#74b04a','#8cc660'][i%4];x.globalAlpha=.4;x.beginPath();x.ellipse(rnd(i)*w,rnd(i+9)*h,6+rnd(i+3)*26,4+rnd(i+5)*14,rnd(i)*3,0,7);x.fill();}x.globalAlpha=1;});
const cliff=cv(256,256,(x,w,h)=>{x.fillStyle='#9a7650';x.fillRect(0,0,w,h);for(let i=0;i<10;i++){x.fillStyle=i%2?'#8a6644':'#aa8660';x.fillRect(0,i*26,w,12);}for(let i=0;i<120;i++){x.fillStyle='rgba(60,40,24,.25)';x.fillRect(rnd(i)*w,rnd(i+5)*h,4+rnd(i+2)*12,3);}});
function land(x0:number,x1:number,z0:number,z1:number){const w=x1-x0,d=z1-z0;const sd=new THREE.MeshStandardMaterial({map:tex(cliff,[w/16,1]),roughness:.95}),sd2=new THREE.MeshStandardMaterial({map:tex(cliff,[d/16,1]),roughness:.95});
 const top=new THREE.MeshStandardMaterial({map:tex(grass,[w/18,d/18]),roughness:1});const m=new THREE.Mesh(new THREE.BoxGeometry(w,28,d),[sd2,sd2,top,sd,sd,sd]);m.position.set((x0+x1)/2,DY-14,(z0+z1)/2);m.castShadow=m.receiveShadow=true;WORLD.add(m);return m;}
land(-300,-100,-90,52);land(100,300,-90,52);
{ // road on land + paving
 const rd=cv(1024,128,(x,w,h)=>{x.fillStyle='#4a4f5c';x.fillRect(0,0,w,h);x.fillStyle='#ffd23f';for(let i=0;i<16;i++)x.fillRect(i*64+8,h/2-3,34,6);x.fillStyle='#d8d2c4';x.fillRect(0,0,w,6);x.fillRect(0,h-6,w,6);});
 for(const [x0,x1] of[[-300,-100],[100,300]]){const p=new THREE.Mesh(new THREE.PlaneGeometry(x1-x0,11),new THREE.MeshStandardMaterial({map:tex(rd,[(x1-x0)/32,1]),roughness:.8}));p.rotation.x=-Math.PI/2;p.position.set((x0+x1)/2,DY+.03,0);p.receiveShadow=true;p.userData.noInk=true;WORLD.add(p);}
 const pav=libraryMaterial('PavingStones092',10,5,{look:'stylised',hue:'#e8d4a8',hueMix:.45,sat:1.05,bright:1.25});const pl=new THREE.Mesh(new THREE.PlaneGeometry(150,36),pav);pl.rotation.x=-Math.PI/2;pl.position.set(-175,DY+.04,29);pl.receiveShadow=true;pl.userData.noInk=true;WORLD.add(pl);
 const pl2=new THREE.Mesh(new THREE.PlaneGeometry(60,36),pav);pl2.rotation.x=-Math.PI/2;pl2.position.set(DGX,DY+.04,24);pl2.receiveShadow=true;pl2.userData.noInk=true;WORLD.add(pl2);}
// far hills and a snowy cone on the horizon (generic, no map/logo)
{const hc=['#4f8f48','#5fa052','#3f7f4c','#6aa95a','#487f58'];
 for(let i=0;i<22;i++){const x=-620+i*60+rnd(i)*20,z=-250-rnd(i+3)*220,r=70+rnd(i+7)*70;const h=new THREE.Mesh(new THREE.SphereGeometry(r,24,14),new THREE.MeshStandardMaterial({color:hc[i%5],roughness:1}));h.scale.set(1.4,.5+rnd(i+1)*.3,1);h.position.set(x,-r*.2,z);h.userData.noInk=true;WORLD.add(h);}
 const mt=new THREE.Mesh(new THREE.ConeGeometry(240,330,28),new THREE.MeshStandardMaterial({color:'#8fa4c4',roughness:.9}));mt.position.set(120,150,-720);mt.userData.noInk=true;WORLD.add(mt);
 const cap=new THREE.Mesh(new THREE.ConeGeometry(100,140,28),new THREE.MeshStandardMaterial({color:'#f6f9ff',roughness:.8}));cap.position.set(120,250,-720);cap.userData.noInk=true;WORLD.add(cap);
 for(const [x,z,r] of[[-200,-150,58],[210,-140,66],[-60,-180,80],[60,-210,70]]){const h=new THREE.Mesh(new THREE.SphereGeometry(r,26,14),new THREE.MeshStandardMaterial({color:'#5f9f52',roughness:1}));h.scale.set(1.3,.42,1);h.position.set(x,DY-r*.2,z);h.userData.noInk=true;WORLD.add(h);}}
// trees and rocks on the bluffs
{const trees:[string,number,number,number,string][]=[];
 for(let i=0;i<30;i++){const west=i%2===0;const x=(west?-1:1)*(115+rnd(i)*120),z=-80+rnd(i+4)*120;if(west&&x>-260&&x<-100&&z>-34&&z<52)continue;if(!west&&x<200&&x>100&&z>-34&&z<52)continue;if(Math.abs(z)<8)continue;
  trees.push([['nature.tree_default','nature.tree_oak','nature.tree_cone','nature.tree_detailed'][i%4],x,z,9+rnd(i+8)*7,['#6a9c44','#4f8a3c','#5b9a4c','#78a64a'][i%4]]);}
 for(const [n,x,z,h,c] of trees)M(n,{height:h,at:[x,DY,z],ry:rnd(x)*6,parent:WORLD,hue:c,hueMix:.7});
 for(const [n,x,z,h] of[['nature.rock_largeD',-104,44,3.2],['nature.rock_largeB',104,40,3],['nature.rock_tallA',-110,-22,4.5],['nature.rock_largeD',112,-20,3.4]] as any[])M(n,{height:h,at:[x,DY,z],ry:rnd(x)*6,parent:WORLD,hue:'#9a8a78',hueMix:.5});}
// ================= THE BRIDGE =================
const BR=new THREE.Group();scene.add(BR);
const steel=std('#e4e8ee',.4,.3),steelD=std('#9aa8b8',.5,.3),concrete=std('#cfc9bb',.85);
const TWR=[-55,55];
for(const tx of TWR){
 bx(8,8,22,concrete,tx,-1.5,0,BR);                                            // pier in the water
 for(const s of[-1,1]){bx(2.2,38,2.4,steel,tx,22,s*8.4,BR);bx(2.8,.6,3,steelD,tx,41.2,s*8.4,BR);const l=sph(.45,std('#ff3a2a',.3,0,1.2),tx,42.2,s*8.4,[1,1,1],BR);l.userData.noInk=true;}
 for(const y of[22,29,36]){bx(1.6,1.1,14.4,steel,tx,y,0,BR);}
 bx(3.4,.8,15,steelD,tx,9.6,0,BR);                                            // service platform under the deck
 for(const y0 of[22,29]){for(const s of[-1,1]){PR.strut(V(tx,y0,s*8.4-0),V(tx,y0+7,-s*8.4),.28,steelD,BR);}}
 for(const s of[-1,1]){bx(.9,.5,.9,steelD,tx,6,s*8.4,BR);}
}
// main cables
const cabY=(x:number)=>{const ax=Math.abs(x);if(ax<=55)return 17.5+(41-17.5)*(x/55)**2;const u=(ax-55)/49;return 41-25*u-4*Math.sin(Math.PI*u);};
{const cm=std('#2a2f3a',.5,.3);for(const s of[-1,1]){const pts:THREE.Vector3[]=[];for(let x=-104;x<=104;x+=2)pts.push(V(x,cabY(x),s*7.2));
 const tube=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),180,.34,8,false),cm);tube.castShadow=true;BR.add(tube);}}
// the deck (three pieces so the middle can fall) + suspenders
const XS:number[]=[];for(let x=-104;x<=104;x+=2)XS.push(x);const NS=XS.length,IA=46,IB=59;
const dmat=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,metalness:.1,side:THREE.DoubleSide});
const deckL=new PR.Deck(XS.slice(0,IA+1),{mat:dmat}),deckM=new PR.Deck(XS.slice(IA,IB+1),{mat:dmat}),deckR=new PR.Deck(XS.slice(IB),{mat:dmat});BR.add(deckL.mesh,deckM.mesh,deckR.mesh);
const Y=new Float32Array(NS),TH=new Float32Array(NS),Y0=new Float32Array(NS),TH0=new Float32Array(NS);
const sm2=(a:number,b:number,t:number)=>smooth((t-a)/(b-a));
const bounceAmp=(t:number)=>.22+1.35*(sm2(11.4,13.2,t)-sm2(20.7,23.4,t)*.55)+(t>=31.86?.4:0)-sm2(24,26,t)*(t<31.86?.12:0);
const gallopAmp=(t:number)=>1.0*(sm2(12.0,14.0,t)-sm2(20.7,22.5,t));
const pretzelAmp=(t:number)=>1.0*(1-sm2(1.6,3.0,t));
const lull=(t:number)=>1-.6*(sm2(43.0,45.0,t)-sm2(47.6,49.0,t));
const twistAmp=(t:number)=>{const a=.3*sm2(35.4,37.95,t)+.485*sm2(37.95,39.99,t);return (a-.06*sm2(40.5,43,t))*lull(t);};
function computeDeck(t:number,Yo:Float32Array,Tho:Float32Array){
 const A1=bounceAmp(t),Ag=gallopAmp(t),Ap=pretzelAmp(t),At=twistAmp(t);
 for(let i=0;i<NS;i++){const x=XS[i],ax=Math.abs(x);const env=ax<=55?Math.sin(Math.PI*(x+55)/110):.3*Math.sin(Math.PI*(ax-55)/49);
  const env2=ax<70?1:Math.max(0,1-(ax-70)/30);
  Yo[i]=DY+env*(A1*Math.sin(t*2*Math.PI/4.2)*.8+A1*.35*Math.sin(2*Math.PI*x/110)*Math.sin(t*2*Math.PI/2.7+1))+env*Ag*.8*Math.sin(2*Math.PI*(t/1.9-x/55))+Ap*.9*env*Math.sin(t*5);
  const tw=ax<=55?Math.sin(2*Math.PI*x/110):0;
  Tho[i]=At*tw*Math.cos(2*Math.PI*(t-39.99)/4.4)+Ap*1.0*env2*Math.sin(2*Math.PI*x/36+2.2*t)+.012*env*Math.sin(t*3+x*.1);}}
computeDeck(TB,Y0,TH0);
const IMID=(IA+IB)/2;
function deckAt(t:number){computeDeck(t,Y,TH);
 if(t>=TB){for(let i=IA;i<=IB;i++){const tau=Math.max(0,t-TB-.05*Math.abs(i-IMID)/3);Y[i]=Math.max(-3.2,Y0[i]-.5*G*tau*tau);TH[i]=TH0[i]+.35*tau*Math.sign(TH0[i]||1);}
  const dec=1-.6*smooth((t-TB)/2);for(let i=0;i<NS;i++)if(i<IA||i>IB)TH[i]*=dec;}
 deckL.update(Y.subarray(0,IA+1),TH.subarray(0,IA+1));deckM.update(Y.subarray(IA,IB+1),TH.subarray(IA,IB+1));deckR.update(Y.subarray(IB),TH.subarray(IB));}
/** point on the deck: station interpolation, lateral z, height above the road surface */
function deckPt(x:number,z:number,yl=.25,out=V()){const f=(x+104)/2,i=clamp(Math.floor(f),0,NS-2),k=f-i;const yc=Y[i]*(1-k)+Y[i+1]*k,th=TH[i]*(1-k)+TH[i+1]*k;const c=Math.cos(th),s=Math.sin(th);return out.set(x,yc+yl*c+z*s,z*c-yl*s);}
const thAt=(x:number)=>{const f=(x+104)/2,i=clamp(Math.floor(f),0,NS-2),k=f-i;return TH[i]*(1-k)+TH[i+1]*k;};
// suspenders
const SUSP:{x:number,s:number,l:ReturnType<typeof PR.link>}[]=[];
{const sm=std('#2a2f3a',.5);for(let x=-100;x<=100;x+=6){if(Math.abs(Math.abs(x)-55)<5)continue;for(const s of[-1,1])SUSP.push({x,s,l:PR.link(.1,sm,BR)});}}
// tie-down cables (appear at 20.75, one snaps at 22.39) and anchor blocks in the water
const TIES:{x:number,s:number,l:ReturnType<typeof PR.link>,blk:THREE.Mesh}[]=[];
{const tm=std('#1f2430',.5,.3);[[-46,1],[-38,1],[-30,1],[-46,-1],[-38,-1],[-30,-1]].forEach(([x,s])=>{const blk=bx(2.6,2.4,2.6,std('#bdb6a6',.9),x,.6,s*13,BR);TIES.push({x,s,l:PR.link(.16,tm,BR),blk});});}
const SNAPX=-38,SNAPS=1;
// hydraulic dampers (tower leg to deck edge)
const DAMP:{tx:number,s:number,barrel:ReturnType<typeof PR.link>,rod:ReturnType<typeof PR.link>}[]=[];
{const bm=std('#2f7ad0',.35,.3),rm=std('#e6e9ee',.25,.9);for(const tx of TWR)for(const s of[-1,1])DAMP.push({tx,s,barrel:PR.link(.34,bm,BR),rod:PR.link(.16,rm,BR)});}
// ================= WIND (streaks) =================
const WINDW=PR.streaks(90,{x0:-70,x1:70,y0:5,y1:34,z0:-30,z1:32},[0,0,-1],3.4,.07,'#ffffff',3);BR.add(WINDW.im);
const WINDL=PR.streaks(40,{x0:-215,x1:-190,y0:DY+.8,y1:DY+6.4,z0:4.6,z1:13.4},[1,0,0],3.2,.06,'#ffffff',5);scene.add(WINDL.im);
// ================= PLAZA SET =================
const SET=new THREE.Group();scene.add(SET);
// info board at the bridge entrance (TACOMA / 1940 / $6.4 MILLION / PEOPLE LOST)
const INFO=PR.board(10.4,5.0,()=>{},{frame:'#3a2a1c',legH:1.4});INFO.g.position.set(-113,DY+1.4+2.5,12);INFO.g.rotation.y=.28;SET.add(INFO.g);
let infoKey='';
const infoDraw=(txt:string,sub:string,bg:string,edge:string,fg='#ffffff')=>(c:CanvasRenderingContext2D,w:number,h:number)=>{PR.frameDraw(bg,edge)(c,w,h);PR.fitText(c,txt,w/2,sub?h*.42:h*.5,w*.86,h*.46,fg,'#0a0618',900,.09);if(sub)PR.fitText(c,sub,w/2,h*.8,w*.74,h*.2,edge,'#0a0618',900,.1);};
// section stand: platform, deep truss, thin girder, dimension arrows
const STAND=new THREE.Group();STAND.position.set(SX,DY,SZ);SET.add(STAND);
bx(54,.6,12,std('#c9c3b4',.85),0,.3,0,STAND);
const TRUSS=PR.trussSlice(9,12);STAND.add(TRUSS);TRUSS.position.set(-8,.6,0);
const GIRD=PR.girderSlice(9,3.8);STAND.add(GIRD);GIRD.position.set(34,.6,0);
const D25=PR.dimArrow(12);D25.position.set(-6.4,.6+6,3.2);STAND.add(D25);const D8=PR.dimArrow(3.8);D8.position.set(21,.6+1.9+.25,3.2);STAND.add(D8);
const L25=PR.board(4.6,2.2,(c,w,h)=>{PR.frameDraw('#7a2a14','#ffd23f')(c,w,h);PR.fitText(c,'25 FT',w/2,h/2,w*.84,h*.62,'#ffffff','#2a0a00',900,.1);},{frame:'#2a1a12'});STAND.add(L25.g);
const L8=PR.board(4.6,2.2,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'8 FT',w/2,h/2,w*.84,h*.62,'#ffffff','#08203a',900,.1);},{frame:'#2a1a12'});STAND.add(L8.g);
const LTR=PR.board(6.2,1.5,(c,w,h)=>{PR.frameDraw('#7a2a14','#ffd23f')(c,w,h);PR.fitText(c,'OPEN TRUSS',w/2,h/2,w*.9,h*.6,'#ffffff','#2a0a00',900,.1);},{frame:'#2a1a12'});LTR.g.visible=false;STAND.add(LTR.g);
const LGI=PR.board(6.2,1.5,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'SOLID GIRDER',w/2,h/2,w*.9,h*.6,'#ffffff','#08203a',900,.1);},{frame:'#2a1a12'});LGI.g.visible=false;STAND.add(LGI.g);
// coins and briefcase
const COINS:THREE.Mesh[]=[];for(let i=0;i<8;i++){const c=PR.coin();c.visible=false;scene.add(c);COINS.push(c);}
const CASE=new THREE.Group();scene.add(CASE);bx(1.5,1.0,.4,std('#6a3a1c',.6),0,0,0,CASE);bx(.5,.12,.2,std('#e0b040',.3,.8),0,.56,0,CASE);
{const tg=PR.board(1.2,.5,(c,w,h)=>{c.fillStyle='#fff6d8';c.fillRect(0,0,w,h);PR.fitText(c,'NEW YORK',w/2,h/2,w*.9,h*.6,'#8a1a1a','#fff6d8',900,.02);},{frame:'#3a2a1c',px:512});tg.g.position.set(0,0,.24);tg.g.scale.setScalar(.8);CASE.add(tg.g);}
// lab, wind tunnel, model bridges
const LAB=new THREE.Group();LAB.position.set(LABX,DY,-8);SET.add(LAB);
bx(40,13,10,std('#dfe6ee',.8),0,6.5,0,LAB);bx(41,.9,11,std('#7a8696',.7),0,13.4,0,LAB);
for(let i=-3;i<=3;i++){if(i===0)continue;bx(3,3.2,.3,std('#7fb8e8',.2,.2,.1),i*5.2,6,5.05,LAB);}
bx(4,6,.3,std('#6a3a1c',.7),0,3,5.05,LAB);
const LABSIGN=brandSign({w:10.4,h:6.4,style:'poster',bg:'#ffd23f',glow:1.08});LABSIGN.position.set(0,10.2,5.25);LAB.add(LABSIGN);
const TUN=PR.tunnel(24,10,7);TUN.g.position.set(LABX,DY+.5,9);SET.add(TUN.g);
const MODEL=new PR.Deck(Array.from({length:19},(_,i)=>-4.5+i*.5),{hw:1.7,D:.5,rail:false});const MG=new THREE.Group();MG.position.set(LABX+3,DY+.5+3.5,9);MG.rotation.y=Math.PI/2;MG.add(MODEL.mesh);SET.add(MG);
{for(const s of[-1,1])bx(.4,3.2,.4,std('#8a93a0',.5,.4),LABX+3,DY+.5+1.6,9+s*4.7,SET);}
const MODEL2=new PR.Deck(Array.from({length:19},(_,i)=>-4.5+i*.5),{hw:1.7,D:.5,rail:false});const TABLE=new THREE.Group();TABLE.position.set(-182,DY,21);SET.add(TABLE);
bx(11,1.5,4.4,std('#8a5a32',.7),0,.75,0,TABLE);const MG2=new THREE.Group();MG2.position.set(0,1.5+1.2,0);MG2.add(MODEL2.mesh);TABLE.add(MG2);
for(const s of[-1,1]){bx(.3,2.4,.3,std('#e4e8ee',.4,.3),s*4.4,1.5+1.2,0,TABLE);}
{const ys=new Float32Array(19),ts=new Float32Array(19);MODEL2.update(ys,ts);}
const BAGS:THREE.Group[]=[];for(let i=0;i<3;i++){const b=PR.moneyBag();b.scale.setScalar(.7);b.visible=false;scene.add(b);BAGS.push(b);}
const FED=PR.board(7,1.7,(c,w,h)=>{PR.frameDraw('#1c5a2a','#ffd23f')(c,w,h);PR.fitText(c,'FEDERAL $',w/2,h/2,w*.9,h*.62,'#ffffff','#08200e',900,.1);},{frame:'#2a1a12',legH:1.6});FED.g.visible=false;scene.add(FED.g);
// contract desk and snail
const DESK=new THREE.Group();DESK.position.set(-170,DY,18);SET.add(DESK);
bx(7,1.5,3.2,std('#8a5a32',.7),0,.75,0,DESK);bx(7.4,.2,3.6,std('#a8743e',.6),0,1.55,0,DESK);
const SCROLL=new THREE.Group();SCROLL.position.set(0,1.75,.2);DESK.add(SCROLL);cyl(.3,.3,2.2,std('#f4ecd6',.8),-1.2,.0,0,SCROLL,16).rotation.z=Math.PI/2;const SCR2=bx(1,.04,1.6,std('#f4ecd6',.8),0,-.2,0,SCROLL);
const SNAIL=PR.snail();SNAIL.position.set(-2.5,1.65,1.1);DESK.add(SNAIL);
const CONTRACT=PR.board(6.4,2.2,(c,w,h)=>{PR.frameDraw('#f4ecd6','#5a3418')(c,w,h);PR.fitText(c,'CONTRACT',w/2,h*.5,w*.86,h*.55,'#3a2a1c','#f4ecd6',900,.04);},{frame:'#3a2a1c',legH:1.6});CONTRACT.g.position.set(0,1.5+1.6+1.1+.2,-1.6);DESK.add(CONTRACT.g);
// pretzel on a plinth
const PLINTH=new THREE.Group();PLINTH.position.set(-193,DY,24);SET.add(PLINTH);cyl(1.9,1.7,3.0,std('#e8e0cf',.6),0,1.5,0,PLINTH,32);cyl(2.1,2.1,.3,std('#c9a063',.5),0,3.15,0,PLINTH,32);
const PRETZEL=PR.pretzel();PRETZEL.position.set(0,3.3+1.45,0);PRETZEL.scale.setScalar(1.15);PLINTH.add(PRETZEL);
// final signs and banner
const SIGN1=PR.board(6.6,3.2,(c,w,h)=>{PR.frameDraw('#c0392b','#ffe9b0')(c,w,h);PR.fitText(c,'1',w*.14,h*.5,w*.2,h*.8,'#ffffff','#2a0a00',900,.08);PR.fitText(c,'DESIGN FLAW',w*.58,h*.5,w*.66,h*.4,'#ffffff','#2a0a00',900,.1);},{frame:'#2a1a12',legH:1.6});
const SIGN2=PR.board(6.6,3.2,(c,w,h)=>{PR.frameDraw('#1c6aa8','#ffe9b0')(c,w,h);PR.fitText(c,'2',w*.14,h*.5,w*.2,h*.8,'#ffffff','#08203a',900,.08);PR.fitText(c,'BAD LUCK',w*.58,h*.5,w*.66,h*.4,'#ffffff','#08203a',900,.1);},{frame:'#2a1a12',legH:1.6});
for(const [s,x] of[[SIGN1,LABX-9.5],[SIGN2,LABX+9.5]] as any[]){s.g.position.set(x,DY+1.6+1.6+.25,25);s.g.visible=false;scene.add(s.g);}
const BANNER=new THREE.Group();BANNER.position.set(LABX,DY,29);scene.add(BANNER);BANNER.visible=false;
{const p=brandSign({w:19,h:5.4,style:'banner',bg:'#ffd23f',glow:1.08});p.position.set(0,13.5,0);BANNER.add(p);PR.bx(19.4,5.8,.4,std('#20142a',.6),0,13.5,-.25,BANNER);for(const s of[-1,1])PR.cyl(.3,.3,13,std('#6a4020',.7),s*9.2,6.5,-.3,BANNER);}
const brandSigns:THREE.Object3D[]=[LABSIGN,BANNER.children[0]];
// hung tower board (GALLOPING GERTIE / clocks)
const HANG=PR.board(13,5.6,()=>{},{frame:'#20142a'});HANG.g.position.set(-55,31,10.4);SET.add(HANG.g);
let hangKey='';
// NO EFFECT stamp board
const NOEFF=PR.board(11,5,(c,w,h)=>{c.fillStyle='#fff6e8';c.fillRect(0,0,w,h);c.save();c.translate(w/2,h/2);c.rotate(-.12);c.strokeStyle='#d8261e';c.lineWidth=h*.06;c.strokeRect(-w*.44,-h*.3,w*.88,h*.6);PR.fitText(c,'NO EFFECT',0,0,w*.8,h*.4,'#d8261e','#fff6e8',900,.05);c.restore();},{frame:'#7a1010'});NOEFF.g.position.set(-47,21.5,11);NOEFF.g.visible=false;SET.add(NOEFF.g);
const BJACK=PR.board(7.4,1.7,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'HYDRAULIC JACK',w/2,h/2,w*.92,h*.6,'#ffffff','#08203a',900,.08);},{frame:'#2a1a12'});BJACK.g.position.set(-47,11.8,12);BJACK.g.visible=false;SET.add(BJACK.g);
const GERT=PR.board(13,3.2,(c,w,h)=>{PR.frameDraw('#6a2a8a','#ffd23f')(c,w,h);PR.fitText(c,'GALLOPING GERTIE',w/2,h/2,w*.92,h*.6,'#ffd23f','#200a30',900,.08);},{frame:'#20142a'});GERT.g.visible=false;SET.add(GERT.g);
// calendar, wind gauge, tilt gauge, 600 FT, 195 FT, clocks
const CAL=PR.board(6,6,()=>{},{frame:'#2a1a12',legH:1.4});CAL.g.position.set(-104,DY+1.4+3,36);CAL.g.rotation.y=.3;SET.add(CAL.g);let calKey='';
const WG=PR.board(6.4,3.2,()=>{},{frame:'#20142a',legH:1.4});WG.g.position.set(-115,DY+1.4+1.6,38);WG.g.rotation.y=.35;SET.add(WG.g);let wgKey='';
const ANEM=PR.anemometer();ANEM.g.position.set(-107,DY,41);ANEM.g.scale.setScalar(1.7);SET.add(ANEM.g);
const TG=PR.board(7,5.2,()=>{},{frame:'#20142a'});TG.g.position.set(-55,23.6,10.4);SET.add(TG.g);let tgKey='';
const B600=PR.board(9,3.4,(c,w,h)=>{PR.frameDraw('#1c4f8a','#ffd23f')(c,w,h);PR.fitText(c,'600 FT',w/2,h/2,w*.86,h*.62,'#ffffff','#08203a',900,.1);},{frame:'#2a1a12'});B600.g.position.set(1,29,9);B600.g.visible=false;SET.add(B600.g);
const BR600=PR.dimArrow(26,'#ffd23f');BR600.rotation.z=Math.PI/2;BR600.position.set(1,24.2,8);BR600.visible=false;SET.add(BR600);
const B195=PR.board(7.6,3.6,()=>{},{frame:'#2a1a12'});B195.g.position.set(30,9,8);B195.g.visible=false;SET.add(B195.g);let b195='';
const D195=PR.dimArrow(14,'#ff7a3a');D195.position.set(21,7,8);D195.visible=false;SET.add(D195);
// info text drawing is cached by key
// ================= EAST DIAGRAM STAGE =================
const DG=new THREE.Group();DG.position.set(DGX,DY,-14);SET.add(DG);
bx(44,15,.6,std('#f4ecd6',.9,0,.55),0,7.5,-7,DG);bx(44,.4,12,std('#c9c3b4',.9),0,.2,-2,DG);
const PIV=new THREE.Group();PIV.position.set(0,7.2,0);DG.add(PIV);
const PLATE=bx(8,.9,2.0,std('#4a7fb8',.45,.25),0,0,0,PIV);bx(7.7,.14,1.8,std('#d8d2c4',.8),0,.5,0,PIV);
const WING=new THREE.Group();PIV.add(WING);
{const sh=new THREE.Shape();sh.moveTo(-5.2,0);sh.bezierCurveTo(-5.2,2.2,-1.5,2.7,1.5,1.8);sh.bezierCurveTo(3.6,1.2,5.2,.4,6.2,0);sh.bezierCurveTo(5.2,-.35,3,-.9,1,-1.0);sh.bezierCurveTo(-2,-1.3,-5.2,-1.2,-5.2,0);
 const geo=new THREE.ExtrudeGeometry(sh,{depth:2.2,bevelEnabled:false});geo.translate(0,0,-1.1);const wm=new THREE.MeshBasicMaterial({color:new THREE.Color('#ffd23f').multiplyScalar(1.4),transparent:true,opacity:.0,toneMapped:false,depthWrite:false});const w=new THREE.Mesh(geo,wm);w.layers.set(PR.NOINK);WING.add(w);(WING as any).wm=wm;}
const ARRS:THREE.Group[]=[];for(let i=0;i<8;i++){const a=PR.arrow3(3.2,'#4ad8ff',.16);a.rotation.z=-Math.PI/2;a.visible=false;DG.add(a);ARRS.push(a);}
const LIFT=PR.arrow3(4.4,'#ffd23f',.22);LIFT.position.set(0,7.2,1.6);LIFT.visible=false;DG.add(LIFT);
const RING=PR.ringArrows(7.2,4,'#ffd23f');RING.g.position.set(0,7.2,.2);RING.g.visible=false;DG.add(RING.g);
const mkLabel=(txt:string,bg:string,fg='#fff',ink='#20142a')=>{const b=PR.board(5.4,1.8,(c,w,h)=>{PR.frameDraw(bg,'#ffd23f')(c,w,h);PR.fitText(c,txt,w/2,h/2,w*.88,h*.64,fg,ink,900,.09);},{frame:'#2a1a12'});b.g.visible=false;DG.add(b.g);return b;};
const LB_WING=mkLabel('WING','#1c4f8a'),LB_TWIST=mkLabel('TWIST','#7a2a8a'),LB_WIND=mkLabel('WIND','#0a7a9a');
const LB_NB=PR.board(7.6,2.4,(c,w,h)=>{PR.frameDraw('#fff6e8','#d8261e')(c,w,h);PR.fitText(c,'NO BRAKES',w/2,h/2,w*.84,h*.6,'#d8261e','#fff6e8',900,.04);c.strokeStyle='#d8261e';c.lineWidth=h*.07;c.beginPath();c.moveTo(w*.05,h*.1);c.lineTo(w*.95,h*.9);c.moveTo(w*.95,h*.1);c.lineTo(w*.05,h*.9);c.stroke();},{frame:'#7a1010'});LB_NB.g.visible=false;DG.add(LB_NB.g);
for(const [b,x,y] of[[LB_WING,0,15.6],[LB_TWIST,0,15.6],[LB_WIND,0,15.6]] as any[])b.g.position.set(x,y,.5);LB_NB.g.position.set(0,15.8,.5);
// ================= CAR, TUBBY, HORSE =================
const CAR=PR.coupe('#c0392b');scene.add(CAR);
{// open the cabin: remove the solid block built by coupe() so the dog's head shows (rebuild as a frame)
 CAR.children.slice().forEach(ch=>{const m=ch as THREE.Mesh;if(m.geometry&&m.position.y===2&&m.position.x===-.4&&Math.abs((m.geometry as any).parameters.height-1.2)<.01)CAR.remove(m);});
 const mm=std('#c0392b',.38,.2);bx(.16,1.1,2.2,mm,-1.55,2.1,0,CAR);for(const sx of[-1.5,.55])for(const sz of[-1.04,1.04])bx(.14,1.1,.14,mm,sx,2.1,sz,CAR);bx(.6,.55,1.7,std('#e0c890',.8),-1.05,1.7,0,CAR);bx(.2,.6,2.0,std('#8a2a1e',.6),.4,1.8,0,CAR);}
const TUB=new PR.Tubby();TUB.root.scale.setScalar(.75);TUB.root.position.set(-.3,1.7,.55);CAR.add(TUB.root);
const TAG=PR.board(2.6,.9,(c,w,h)=>{c.fillStyle='#fff6d8';c.fillRect(0,0,w,h);PR.fitText(c,'TUBBY',w/2,h/2,w*.9,h*.7,'#8a1a1a','#fff6d8',900,.02);},{frame:'#3a2a1c',px:512});TAG.g.position.set(.4,4.0,1.4);TAG.g.visible=false;CAR.add(TAG.g);
const CHOMP=PR.board(5.4,2.2,(c,w,h)=>{c.fillStyle='#ffd23f';c.fillRect(0,0,w,h);c.strokeStyle='#d8261e';c.lineWidth=h*.06;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);PR.fitText(c,'CHOMP!',w/2,h/2,w*.86,h*.62,'#d8261e','#fff6d8',900,.08);},{frame:'#2a1a12'});CHOMP.g.visible=false;SET.add(CHOMP.g);
const HORSE=PR.horse();HORSE.g.scale.setScalar(1.9);scene.add(HORSE.g);
const LEMON=PR.lemon();scene.add(LEMON);
const JACKS:ReturnType<typeof PR.jack>[]=[];
// ================= CAST =================
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HOSTSUIT='#2f63e6';
const HOST=bean({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.25,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3});HOST.head.add(PR.hardHat('#ffd23f'));
const EXPERT=bean({name:'expert',suit:'#34343e',pants:'#26262e',headwear:'tophat',hwColor:'#1c1c24',stache:'neat',stacheColor:'#2a2a2a',glasses:true,seed:9});
const HI='#ff8a2a';
const mkW=(n:string,seed:number,o:any={})=>{const b=bean({name:n,suit:HI,pants:'#3a4a6a',seed,...o});b.head.add(PR.hardHat(['#ffd23f','#ffffff','#ffd23f','#ff5a3a'][seed%4]));return b;};
const W1=mkW('w1',11,{hairColor:'#4a3020'}),W1G=mkW('w1g',11,{skin:'#b8e28a',handColor:'#b8e28a',hairColor:'#4a3020'}),W2=mkW('w2',12,{stache:true,stacheColor:'#5a3a22'}),W3=mkW('w3',13,{freckles:true}),W4=mkW('w4',14,{glasses:true});
const PROF=bean({name:'prof',suit:'#f4f6fa',pants:'#7a8496',hair:'crop',hairColor:'#c8c8d4',glasses:true,seed:17,stache:'neat',stacheColor:'#b8b8c4'});
const CLERK=bean({name:'clerk',suit:'#6a4aa8',pants:'#3a3048',hair:'slick',hairColor:'#2a2a2a',seed:21,glasses:true});
const BEANS=[HOST,EXPERT,W1,W1G,W2,W3,W4,PROF,CLERK];
BEANS.forEach(b=>{b.noBlinkUntil=0;});
// ================= ACTING KEYS =================
const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
const ST=POSES.stand.pose;
const WAVE=(b:Bean,t0:number,t1:number,face:string,hi:'cheer'|'hammer')=>{for(let t=t0,k=0;t<t1;t+=.34,k++){if(hi==='cheer')K(b,t,face,{...POSES.cheer.pose,lean:-.12+(k%2)*.1},5);else K(b,t,face,{...(k%2?POSES.throwRelease.pose:POSES.throwWind.pose),twist:(k%2?-.4:.5)},4);}};
// host
K(HOST,0,'neutral',{...ST});K(HOST,4.6,'beam',{...POSES.point.pose,rh:[1.0,1.3,.4],hy:-.2});K(HOST,T(10)+.4,'grin',{...POSES.cheer.pose},6);K(HOST,6.5,'smug',{...POSES.proud.pose});
K(HOST,8.2,'content',{...ST,lh:[-.3,-.28,.06],rh:[.3,-.28,.06]});K(HOST,T(27)-.1,'idea',{...POSES.point.pose,twist:.3,hy:.3},6);K(HOST,11.3,'content',{...ST});
K(HOST,22.9,'beam',{...POSES.point.pose,twist:.25,hy:-.3},6);K(HOST,25,'alert',{...ST,lean:.1});K(HOST,T(83),'shock',{...POSES.recoilBack.pose},5);K(HOST,29.2,'worry',{...ST,lean:.05});
K(HOST,40.9,'beam',{...POSES.cheer.pose,lh:[-.5,.5,.3]},8);K(HOST,41.6,'grin',{...ST,lh:[-.3,-.28,.06],rh:[.8,.9,.4]},6);
K(HOST,59.8,'smug',{...POSES.armsCrossed.pose});K(HOST,T(203),'beam',{...POSES.point.pose,twist:.25},6);K(HOST,T(205),'grin',{...ST,rh:[.5,1.3,.45]},6);K(HOST,64.3,'beam',{...POSES.cheer.pose},8);
K(HOST,T(208)-.05,'idea',{...ST,lh:[-1.0,.95,.4],rh:[.36,-.28,.06],twist:.12},6);K(HOST,T(210)-.05,'idea',{...ST,rh:[1.0,.95,.4],lh:[-.36,-.28,.06],twist:-.12},6);K(HOST,66.2,'beam',{...POSES.cheer.pose},8);
// expert
K(EXPERT,0,'proud',{...POSES.proud.pose});K(EXPERT,6.64,'grin',{...ST,lean:-.2,lh:[-.5,.4,.3],rh:[.5,.4,.3]},6);K(EXPERT,T(15),'smug',{...POSES.proud.pose,hp:-.3},6);K(EXPERT,T(18)+.3,'grin',{...ST,rh:[.5,.9,.4],lh:[-.4,.5,.3]},6);K(EXPERT,10.9,'proud',{...POSES.proud.pose,twist:.1},8);
// workers
for(const w of[W1,W2,W3,W4]){K(w,0,'neutral',{...ST});}
WAVE(W1,4.7,6.6,'beam','cheer');WAVE(W2,4.9,6.6,'grin','cheer');WAVE(W3,5.1,6.6,'beam','cheer');
WAVE(W1,12.8,14.0,'strain','hammer');WAVE(W2,12.9,14.0,'strain','hammer');WAVE(W3,13.0,14.0,'strain','hammer');
K(W1,15.7,'chew',{...ST,rh:[.35,1.2,.5],lh:[-.3,-.28,.06]},5);K(W1,16.5,'strain',{...ST,rh:[.3,1.28,.52],lean:.06},6);K(W1,T(48)+.2,'strain',{...ST,rh:[.28,1.3,.52],lean:.1},5);
K(W1G,T(52)-.1,'worry',{...ST,lean:.18,hp:.12,rh:[.3,.7,.4]},4);K(W1G,17.35,'grief',{...ST,lean:.3,hp:.2,hipY:1.28,rh:[.35,.6,.5]},8);
K(W2,17.7,'strain',{...ST,lean:.4,lh:[-.3,.9,.7],rh:[.3,.9,.7]},4);K(W3,17.7,'strain',{...ST,lean:.4,lh:[-.3,.9,.7],rh:[.3,.9,.7]},4);
for(let t=17.9;t<20;t+=.4){K(W2,t,'strain',{...ST,lean:.5,lh:[-.3,.8,.8],rh:[.3,.8,.8]},4);K(W2,t+.2,'strain',{...ST,lean:.35,lh:[-.3,.9,.7],rh:[.3,.9,.7]},4);}
for(const w of[W2,W3,W4]){for(let t=20.8;t<22.2;t+=.38){K(w,t,'strain',{...POSES.pushHeavy.pose,lean:.3},4);K(w,t+.19,'strain',{...POSES.carryHeavy.pose},4);}K(w,22.39,'shock',{...POSES.recoilBack.pose},3);K(w,22.8,'worry',{...ST,lean:-.1},6);}
K(W1,40.9,'beam',{...POSES.cheer.pose},8);K(W3,40.9,'beam',{...POSES.cheer.pose},8);K(W4,41.0,'beam',{...POSES.cheer.pose},8);
// professor and clerk
K(PROF,0,'neutral',{...ST});K(PROF,22.9,'grin',{...ST,rh:[.5,.5,.4]},6);K(PROF,T(70),'proud',{...POSES.proud.pose},6);K(PROF,T(74),'alert',{...ST,lean:.1},6);K(PROF,T(83),'shock',{...POSES.recoilBack.pose},5);K(PROF,28.6,'panic',{...POSES.shieldFace.pose},6);
K(PROF,40.9,'beam',{...POSES.cheer.pose},8);K(PROF,45.1,'panic',{...POSES.runA.pose},4);
K(CLERK,0,'neutral',{...ST});K(CLERK,29.3,'think',{...ST,lean:.25,hp:.15,rh:[.4,.9,.5],lh:[-.2,.3,.3]},6);
for(let t=29.5;t<31.8;t+=.55){K(CLERK,t,'think',{...ST,lean:.28,hp:.2,rh:[.35,.8,.55],lh:[-.2,.3,.3]},8);K(CLERK,t+.27,'neutral',{...ST,lean:.22,hp:.16,rh:[.45,.95,.5],lh:[-.2,.3,.3]},8);}
// ================= CAMERA =================
const cam=(pos:P,look:P,fov=62,dof=2,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],lk:P[],fov:[number,number],o:{dof?:number,roll?:number,ride?:number,e?:(x:number)=>number}={}):Move=>({a:F(a),b:F(b),blend:0,at(f){const k=(o.e||ease.drift)(clamp((f-F(a))/(F(b)-F(a))));const p=lerpArc(pos,k),l=lerpArc(lk,k);if(o.ride!==undefined){const dy=deckPt(o.ride,0,0).y-DY;p[1]+=dy;l[1]+=dy;}return cam(p,l,fov[0]+(fov[1]-fov[0])*k,o.dof??2,o.roll??0);}});
const CUT=[0,1.90,3.70,4.60,6.64,7.53,8.26,9.68,10.44,11.48,12.74,14.04,15.76,17.66,20.00,20.75,22.23,23.00,24.97,27.24,29.29,31.86,33.63,35.81,37.87,39.40,41.09,42.04,45.08,46.69,47.55,49.27,51.14,52.94,54.17,55.16,56.63,57.75,59.75,62.00,63.38,64.43];
const SHOTS:{pos:P[],look:P[],fov:[number,number],dof?:number,ride?:number,e?:(x:number)=>number}[]=[
 /*0 pretzel hook*/ {pos:[[-52,4,44],[-27,4.8,25]],look:[[-4,16,0],[-3,15.5,0]],fov:[66,62],e:ease.drift},
 /*1 Tacoma*/ {pos:[[-70,20,66],[-92,20,44]],look:[[-108,17,10],[-112,18,12]],fov:[62,54]},
 /*2 1940*/ {pos:[[-92,16.8,28],[-100,17.4,25]],look:[[-113,18.4,12],[-114,18.4,12]],fov:[62,58]},
 /*3 $6.4M*/ {pos:[[-97,15.8,34],[-101,16,32]],look:[[-116.5,17.4,14],[-116.5,17.6,14]],fov:[58,56]},
 /*4 save money*/ {pos:[[SX+7,15.8,SZ+13],[SX+9.5,16.2,SZ+12]],look:[[SX+12,15.4,SZ+6],[SX+12.3,15.8,SZ+6]],fov:[44,38]},
 /*5 NY expert*/ {pos:[[SX+10,16.2,SZ+17],[SX+13,16.6,SZ+16]],look:[[SX+18,17,SZ+6],[SX+17,17.4,SZ+6]],fov:[52,46]},
 /*6 truss slides*/ {pos:[[SX-6,16,SZ+30],[SX+6,17,SZ+28]],look:[[SX-12,19,SZ],[SX-14,19,SZ]],fov:[58,58]},
 /*7 girder slides*/ {pos:[[SX+2,16,SZ+26],[SX+6,16.4,SZ+24]],look:[[SX+17,17,SZ],[SX+13,17,SZ]],fov:[52,50]},
 /*8 8 FT*/ {pos:[[SX+8,16.2,SZ+24],[SX+9,17.6,SZ+23]],look:[[SX+10.5,17.6,SZ+2],[SX+10.5,18.2,SZ+2]],fov:[52,46]},
 /*9 bounce*/ {pos:[[-44,4.5,34],[-60,6.5,32]],look:[[-8,15,0],[-14,15.6,0]],fov:[64,62]},
 /*10 workers*/ {pos:[[-4,16.8,14],[-16,17,12]],look:[[-24,16,0],[-26,16,0]],fov:[60,58]},
 /*11 Gertie*/ {pos:[[-60,12,30],[-34,14,28]],look:[[-46,22,6],[-40,19,3]],fov:[66,64]},
 /*12 lemon*/ {pos:[[-4,16.6,17],[-10,16.4,13]],look:[[-24,17,2],[-24,17.4,2]],fov:[44,34]},
 /*13 dampers*/ {pos:[[-38,12,34],[-44,12.5,30]],look:[[-53,13.5,2],[-54,13,2]],fov:[60,58]},
 /*14 NO EFFECT*/ {pos:[[-38,18,30],[-42,19,26]],look:[[-47,21,11],[-47,21.4,11]],fov:[54,44]},
 /*15 tie-downs*/ {pos:[[-40,2.5,40],[-52,5,36]],look:[[-38,12,0],[-36,12,0]],fov:[66,62]},
 /*16 snap*/ {pos:[[-30,5,22],[-33,7,19]],look:[[-38,11,7],[-38,12,7]],fov:[44,36]},
 /*17 prof hired*/ {pos:[[-203,15.4,32],[-203.5,15.6,30.6]],look:[[-202.6,19.2,10],[-202.6,19.6,10]],fov:[54,52]},
 /*18 tunnel*/ {pos:[[-188,16.5,26],[-196,16.8,22]],look:[[-205,18,9],[-204,18.4,9]],fov:[56,50]},
 /*19 twist model*/ {pos:[[-192,17.8,18],[-199,18,16]],look:[[-202,18,9],[-202,18.2,9]],fov:[46,38]},
 /*20 desk*/ {pos:[[-160,16.6,28],[-166,16.4,25]],look:[[-170,16.4,18],[-170.5,16.4,18]],fov:[52,46]},
 /*21 NOV 7*/ {pos:[[-84,18,50],[-92,20,52]],look:[[-104,18,36],[-104,18,36]],fov:[56,52]},
 /*22 42 MPH*/ {pos:[[-98,17.6,54],[-106,18,56]],look:[[-112,16.5,38],[-113,16.8,38]],fov:[56,52]},
 /*23 10:03*/ {pos:[[-92,14,48],[-72,16,48]],look:[[-50,24,2],[-42,22,0]],fov:[64,58]},
 /*24 10:07*/ {pos:[[-72,17.6,1],[-66,17.8,1]],look:[[-20,15,0],[-10,15,0]],fov:[58,54]},
 /*25 45 deg*/ {pos:[[-86,15,40],[-72,18,34]],look:[[-52,23,4],[-42,19,0]],fov:[64,58]},
 /*26 no people died*/ {pos:[[-103,16.4,34],[-108,16.8,32]],look:[[-113,16.6,17],[-113,16.8,17]],fov:[58,54]},
 /*27 Tubby*/ {pos:[[-4.4,16.7,5.3],[-26,20,32]],look:[[-11.0,17.3,3.7],[-11,15.5,2]],fov:[38,58],ride:-11},
 /*28 prof runs*/ {pos:[[-38,17.4,.4],[-22,17.4,.4]],look:[[-28,16.9,4.4],[-13,16.9,4.0]],fov:[48,44],ride:-22},
 /*29 bite*/ {pos:[[-2,17.4,7.4],[-3,17.4,7.0]],look:[[-11.6,17.4,4.0],[-11.6,17.4,4.0]],fov:[38,32],ride:-11},
 /*30 wing*/ {pos:[[DGX-8,22.5,34],[DGX+4,22.5,30]],look:[[DGX,21.4,-14],[DGX,21.2,-14]],fov:[44,40]},
 /*31 twist1*/ {pos:[[DGX+6,22,34],[DGX-4,22,33]],look:[[DGX,21.4,-14],[DGX,21.4,-14]],fov:[42,42]},
 /*32 twist2*/ {pos:[[DGX-4,22,33],[DGX,22,28]],look:[[DGX,21.4,-14],[DGX,21.4,-14]],fov:[42,38]},
 /*33 loop*/ {pos:[[DGX,22,30],[DGX,22,24]],look:[[DGX,21.6,-14],[DGX,21.6,-14]],fov:[40,34]},
 /*34 11:02*/ {pos:[[-76,12,56],[-64,14,52]],look:[[-50,26,0],[-46,25,0]],fov:[56,56]},
 /*35 600 ft*/ {pos:[[-14,24,54],[14,25,50]],look:[[1,25,6],[1,24,6]],fov:[50,50]},
 /*36 break*/ {pos:[[30,6,60],[22,9,56]],look:[[2,15,0],[2,12,0]],fov:[56,56]},
 /*37 plunge*/ {pos:[[-4,22,70],[0,26,76]],look:[[2,8,0],[2,6,0]],fov:[50,54]},
 /*38 today*/ {pos:[[-190,16.8,40],[-181,17.2,38]],look:[[-178,17,21],[-177,17.4,21]],fov:[60,56]},
 /*39 tunnel+model*/ {pos:[[-190,16.6,26],[-198,17,22]],look:[[-203,18,9],[-204,18.4,9]],fov:[56,50]},
 /*40 pretzel*/ {pos:[[-186,15.6,35],[-190,17.6,32]],look:[[-193,18.2,24],[-193,18.6,24]],fov:[50,44]},
 /*41 end*/ {pos:[[-205,17,40],[-205,25,70]],look:[[-205,17.4,22],[-205,16,6]],fov:[56,60]},
];
const MOVES:Move[]=SHOTS.map((s,i)=>shot(CUT[i],i<SHOTS.length-1?CUT[i+1]:END/30,s.pos,s.look,s.fov,{dof:s.dof,e:s.e,ride:s.ride}));
const CAMQ=Q.get('cam');if(CAMQ){const c=CAMQ.split(',').map(Number);MOVES.length=0;MOVES.push({a:0,b:END,blend:0,at(){return cam([c[0],c[1],c[2]],[c[3],c[4],c[5]],c[6]||50,2);}});}
const cutFrames=CUT.map(F);
// ================= FX =================
const FX_LIST:any[]=[];
FX_LIST.push(dust({at:F(T(65)),origin:[-38,DY-1,8],count:14,size:[.4,.9],radius:2,seed:11,ink:false,colors:['#e8e4dc','#d0ccc4']}));
FX_LIST.push(flash({at:F(T(65)),origin:[-38,DY,7],size:1.2,light:14,frames:5}));
FX_LIST.push(flash({at:F(46.95),origin:[-10.4,17.6,3],size:.8,light:6,frames:5,color:[7,6,3]}));
for(const [dx,dz,sd] of[[0,0,3],[6,0,4],[-6,0,5],[12,-1,6]])FX_LIST.push(dust({at:F(TB+.05),origin:[dx+1,DY-1,dz],count:16,size:[.8,1.8],radius:5,seed:sd,ink:false,colors:['#e8e4dc','#c8c4bc','#f4f0ea']}));
for(const [dx,dz,sd] of[[-10,0,13],[14,0,14]])FX_LIST.push(debris({at:F(TB),origin:[dx,DY,dz],dir:[0,.4,.2],count:20,speed:[2,6],size:[.2,.6],gravity:12,floorY:0,colors:['#6f93b3','#4a4f5c','#d8d2c4'],seed:sd}));
const HIT=TB+Math.sqrt(2*(DY-1.2)/G)+.1;
FX_LIST.push(splash({at:F(HIT),origin:[2,.2,0],size:5.5,drops:90,seed:3,life:46}));FX_LIST.push(splash({at:F(HIT)+4,origin:[-5,.2,3],size:3,drops:50,seed:5,life:40}));FX_LIST.push(splash({at:F(HIT)+3,origin:[9,.2,-3],size:3.4,drops:50,seed:6,life:40}));
for(let k=0;k<4;k++)FX_LIST.push(smoke({at:F(HIT)+k*3,origin:[2+(k-1.5)*4,1.5,0],dir:[0,1,0],count:10,size:[2,4],spread:[3,.5,2],out:[1,4],rise:2,life:[40,70],stagger:6,colors:['#f4f0ea','#d8d4d0','#e8e4e0'],seed:50+k,ink:false}));
const FXs=fxSet(...FX_LIST);scene.add(FXs.group);
const RIPS:THREE.Mesh[]=[];for(let i=0;i<3;i++){const r=new THREE.Mesh(new THREE.TorusGeometry(1,.16,6,48),new THREE.MeshBasicMaterial({color:'#ffffff',transparent:true,opacity:.7,toneMapped:false}));r.rotation.x=Math.PI/2;r.position.set(2,.4,0);r.layers.set(PR.NOINK);r.visible=false;scene.add(r);RIPS.push(r);}
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= per-frame world =================
const qx=(a:number)=>new THREE.Quaternion().setFromAxisAngle(V(1,0,0),a),qy=(a:number)=>new THREE.Quaternion().setFromAxisAngle(V(0,1,0),a);
/** stand a bean on the ground */
const put=(b:Bean,vis:boolean,x:number,z:number,ry:number,y=DY)=>{b.root.visible=vis;if(vis){b.root.position.set(x,y,z);b.root.quaternion.copy(qy(ry));}};
/** stand a bean on the deck (rides the tilt) */
const onDeck=(b:Bean,x:number,z:number,ry:number,lift=0)=>{b.root.visible=true;const p=deckPt(x,z,.25+lift);b.root.position.copy(p);b.root.quaternion.copy(qx(-thAt(x))).multiply(qy(ry));};
const mkTxt=(c:CanvasRenderingContext2D,w:number,h:number,s:string,sz:number,y:number,fg='#fff',ink='#0a0618')=>PR.fitText(c,s,w/2,y*h,w*.88,sz*h,fg,ink,900,.08);
const bb=new THREE.Box3();
function place(f:number){const t=f/30;
 // ---- scene look
 const stormy=t>=T(98)&&t<T(190);
 // ---- bridge
 deckAt(t);
 for(const s of SUSP){const top=V(s.x,cabY(s.x),s.s*7.2);const i=Math.round((s.x+104)/2);const bot=deckPt(s.x,s.s*6.7,.8);let vis=true;
  if(t>=TB&&i>=IA&&i<=IB){const u=smooth((t-TB)/.25);bot.lerp(top,u);vis=(t-TB)<.5;}
  s.l.mesh.visible=vis;s.l.set(top,bot);}
 TIES.forEach(k=>{const on=t>=T(61)-.1;k.l.mesh.visible=on;k.blk.visible=on;if(!on)return;const ap=V(k.x,2.0,k.s*13),dp=deckPt(k.x,k.s*6.8,.2);
  const isSnap=k.x===SNAPX&&k.s===SNAPS;if(isSnap&&t>=T(65)){const u=smooth((t-T(65))/.18);const rec=V(k.x+Math.sin(t*9)*.3*Math.exp(-(t-T(65))*3),2.0+5*u,k.s*13-4*u);k.l.set(ap,dp.lerp(rec,u));}else k.l.set(ap,dp);});
 DAMP.forEach((d,i)=>{const on=t>=T(53)-.3;d.barrel.mesh.visible=d.rod.mesh.visible=on;if(!on)return;const tp=V(d.tx,17.2,d.s*7.4),dp=deckPt(d.tx+(d.tx<0?5.5:-5.5),d.s*6.8,-.6);const k=.52+.1*Math.sin(t*7+i);const mid=tp.clone().lerp(dp,k);d.barrel.set(tp,mid);d.rod.set(mid,dp);});
 WINDW.update(t,14,stormy||win(t,11.5,22)?1:0);WINDL.update(t,16,win(t,T(73),T(89))?1:0);
 // ---- info board
 {let k='',draw:any=null;
  if(t<3.7){k='T';draw=infoDraw('TACOMA, WASH.','','#1c5a8a','#ffd23f');}
  else if(t<T(10)){const y=Math.round(1900+40*out3((t-3.72)/.55));k='Y'+y;draw=infoDraw(String(y),'','#8a2a1a','#ffd23f');}
  else if(t<7){const v=6.4*out3((t-T(10))/.7);const s='$'+v.toFixed(1)+'M';k='M'+s;draw=infoDraw(s,'MILLION','#1c7a4e','#ffd23f');}
  else if(win(t,T(121)-.1,T(124)+.3)){k='P';draw=infoDraw('0','PEOPLE LOST','#1c4f8a','#ffd23f');}
  if(k!==infoKey&&draw){infoKey=k;INFO.redraw(draw);}
  INFO.g.visible=t<7||win(t,T(121)-.1,T(124)+.3);
  const base=t<3.7?T(7)-.2:t<T(10)?3.7:t<7?T(10)-.1:T(121)-.1;INFO.g.scale.setScalar(INFO.g.visible?Math.min(1.04,pop((t-base+.2)/.3)):1);if(INFO.g.visible&&t>3.7&&t<3.72)INFO.g.scale.setScalar(1);}
 // ---- stand
 {const stand=t>=6.2&&t<11.6;STAND.visible=stand;
  const sl=smooth((t-T(18))/1.1),gi=smooth((t-T(24)+.1)/.8);TRUSS.position.set(lerp(-8,-22,sl),.6,0);const gx=lerp(34,8,gi);GIRD.position.set(gx,.6,0);GIRD.visible=t>=T(23)+.4;
  D25.position.x=TRUSS.position.x-5.6;D8.position.x=gx+5.4;D25.visible=t>=T(18);D8.visible=t>=T(27)-.05;
  L25.g.position.set(TRUSS.position.x-9,.6+9,3);L25.g.visible=t>=T(18)+.2;L8.g.position.set(gx+9.2,.6+4.5,3);L8.g.visible=t>=T(27)-.05;L8.g.scale.setScalar(Math.min(1.05,pop((t-T(27)+.05)/.25)));
  LTR.g.position.set(TRUSS.position.x,.6+14.6,3);LTR.g.visible=t>=T(20)+.3&&t<T(24);LGI.g.position.set(gx,.6+6.2,3);LGI.g.visible=t>=T(24)+.5&&t<T(27);}
 if(Q.get('cover')==='c'){STAND.visible=true;TRUSS.position.x=-4.8;GIRD.position.x=6.6;GIRD.visible=true;D25.position.x=-10.2;D8.position.x=11.8;D25.visible=D8.visible=true;L25.g.position.set(-4.8,7.2,6.2);L8.g.position.set(6.6,4.6,6.2);L25.g.visible=L8.g.visible=true;L8.g.scale.setScalar(1);LTR.g.visible=LGI.g.visible=false;}
 // coins
 {const on=t>=4.7&&t<T(15);const stackN=t<T(11)?8:Math.round(8-4*smooth((t-T(11))/.5));
  COINS.forEach((c,i)=>{const fly=t>=T(12)&&i>=stackN;c.visible=on&&(i<stackN||(fly&&t<T(15)));
   if(c.visible&&i<stackN)c.position.set(SX+12,SY+.1+i*.16,SZ+6);
   if(c.visible&&i>=stackN){const u=clamp((t-T(12)-(i-stackN)*.08)/.35);c.position.set(lerp(SX+12,SX+18.4,u),SY+.4+Math.sin(u*Math.PI)*1.6,SZ+6);c.visible=u<1;}});
  CASE.visible=t>=4.7&&t<11.6;CASE.position.set(SX+19.6,SY+1.0,SZ+6.4);CASE.rotation.y=-.3;}
 // ---- lab / tunnel set (static; tunnel fan and model animate)
 {TUN.fan.rotation.x=t*(win(t,T(73),T(89))||win(t,61.5,66)?22:win(t,T(66),T(73))?4:win(t,T(190),61.5)?12:2);
  const tw=win(t,T(78),T(88))?smooth((t-T(78))/1.2):0;const hold=t>=T(190)&&t<66?.5*smooth((t-T(198))/.8):0;const A=Math.max(tw*.9,hold*.2);
  const ys=new Float32Array(19),ts=new Float32Array(19);for(let i=0;i<19;i++){const u=(i-9)/9;ts[i]=A*(Math.sin(u*Math.PI*1.6+t*7)*.9+.1*Math.sin(t*3));ys[i]=A*.35*Math.sin(t*9+u*3);}
  MODEL.update(ys,ts);
  // pretzel: the model twists into a pretzel shape at "Thanks to a pretzel"
 }
 // ---- hung tower board
 {let k='',draw:any=null;
  if(win(t,T(44),T(46)+.4)){GERT.g.visible=true;GERT.g.position.set(-55,31,10.4);GERT.g.scale.setScalar(Math.min(1.05,pop((t-T(44)+.1)/.3)));}else GERT.g.visible=false;
  const clk=(s:string,sub:string,bg:string)=>(c:CanvasRenderingContext2D,w:number,h:number)=>PR.clockFace(c,w,h,s,sub,bg);
  if(win(t,T(106)-.1,T(113)-.05)){k='c1003';draw=clk('10:03','AM','#16213a');}
  else if(win(t,T(113)-.05,T(176)-.2)){k='c1007';draw=clk('10:07','AM','#3a1620');}
  else if(win(t,T(176)-.2,T(182)+.3)){k='c1102';draw=clk('11:02','AM','#3a1010');}
  HANG.g.visible=!!draw;if(draw&&k!==hangKey){hangKey=k;HANG.redraw(draw);}
  if(HANG.g.visible){const a=win(t,T(106)-.1,T(113)-.05)?T(106)-.1:win(t,T(113)-.05,T(176)-.2)?T(113)-.05:T(176)-.2;HANG.g.scale.setScalar(Math.min(1.04,pop((t-a+.1)/.25)));}}
 // stamp and jack label
 NOEFF.g.visible=t>=T(58)&&t<T(60)+.3;if(NOEFF.g.visible){const u=clamp((t-T(58))/.14);NOEFF.g.scale.setScalar((.5+.5*(1-(1-u)**2))*Math.min(1.06,pop((t-T(58))/.25)));NOEFF.g.position.z=11+2*(1-u);}
 BJACK.g.visible=t>=T(55)&&t<T(58);
 // ---- calendar, wind and tilt gauges
 {CAL.g.visible=win(t,T(98)-.2,T(99)+.6);if(CAL.g.visible){const k='cal';if(calKey!==k){calKey=k;CAL.redraw((c,w,h)=>{c.fillStyle='#f6efe0';c.fillRect(0,0,w,h);c.fillStyle='#c0392b';c.fillRect(0,0,w,h*.28);mkTxt(c,w,h,'NOV',.2,.14,'#ffffff','#5a0a0a');mkTxt(c,w,h,'7',.5,.58,'#20142a','#f6efe0');mkTxt(c,w,h,'1940',.16,.9,'#20142a','#f6efe0');});}
   CAL.g.scale.setScalar(Math.min(1.05,pop((t-T(98)+.3)/.3)));}
  WG.g.visible=win(t,T(99)-.2,T(105)+.6);ANEM.g.visible=win(t,T(98),T(106));ANEM.rot.rotation.y=t*(t>T(99)?14:3);
  if(WG.g.visible){const mph=Math.round(42*out3((t-T(99)-.2)/(T(102)+.35-T(99)-.2)));const k='w'+mph;if(k!==wgKey){wgKey=k;WG.redraw((c,w,h)=>{PR.frameDraw('#16213a','#ffd23f')(c,w,h);PR.fitText(c,mph+' MPH',w/2,h*.5,w*.86,h*.56,mph>=42?'#7affb0':'#ffffff','#050a18',900,.08);});}WG.g.scale.setScalar(Math.min(1.05,pop((t-T(99)+.2)/.3)));}
  TG.g.visible=win(t,T(116)-.1,T(121)+.2);if(TG.g.visible){const deg=Math.round(Math.abs(twistAmp(t)*Math.cos(2*Math.PI*(t-39.99)/4.4))*180/Math.PI);const d=t>=T(120)?45:Math.min(45,Math.round(deg*(t<T(119)?1:1)));const k='t'+d;
   if(k!==tgKey){tgKey=k;const ang=d*Math.PI/180;TG.redraw((c,w,h)=>{c.fillStyle='#16213a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);
     c.save();c.translate(w/2,h*.74);c.lineWidth=h*.025;c.strokeStyle='#ffffff';c.beginPath();c.arc(0,0,h*.5,Math.PI,2*Math.PI);c.stroke();for(let a=0;a<=90;a+=15){const r=a*Math.PI/180;c.beginPath();c.moveTo(Math.cos(Math.PI+r)*h*.46,Math.sin(Math.PI+r)*h*.46);c.lineTo(Math.cos(Math.PI+r)*h*.52,Math.sin(Math.PI+r)*h*.52);c.stroke();}
     c.lineWidth=h*.05;c.strokeStyle='#ff5a3a';c.lineCap='round';c.beginPath();c.moveTo(0,0);c.lineTo(-Math.cos(ang)*h*.46,-Math.sin(ang)*h*.46);c.stroke();c.restore();PR.fitText(c,d+'°',w/2,h*.88,w*.5,h*.2,d>=45?'#7affb0':'#ffffff','#050a18',900,.08);});}
   TG.g.scale.setScalar(Math.min(1.05,pop((t-T(116)+.1)/.3)));}}
 // ---- collapse boards
 B600.g.visible=win(t,T(179)-.1,T(182)+.2);BR600.visible=B600.g.visible;if(B600.g.visible){B600.g.scale.setScalar(Math.min(1.05,pop((t-T(179)+.1)/.3)));B600.g.position.set(1,29,9);BR600.position.set(1,24.2,8);}
 B195.g.visible=win(t,T(185)-.1,T(190)+.2);D195.visible=B195.g.visible;if(B195.g.visible){const v=Math.round(195*out3((t-T(185))/(T(186)-T(185)+1.0)));const k='b'+v;if(k!==b195){b195=k;B195.redraw((c,w,h)=>{PR.frameDraw('#2a1a12','#ffd23f')(c,w,h);PR.fitText(c,v+' FT',w/2,h/2,w*.86,h*.62,v>=195?'#7affb0':'#ffffff','#050a18',900,.08);});}B195.g.scale.setScalar(Math.min(1.05,pop((t-T(185)+.1)/.3)));}
 RIPS.forEach((r,i)=>{const a=(t-HIT-i*.25);r.visible=a>0&&a<2.2;if(r.visible){const s=2+a*9;r.scale.set(s,s,1);(r.material as THREE.MeshBasicMaterial).opacity=.7*(1-a/2.2);}});
 // ---- diagram stage
 {const a0=T(147)-.1,on=t>=a0&&t<T(176)-.3;DG.visible=true;
  for(const o of[PIV,WING,LIFT,RING.g,LB_WING.g,LB_TWIST.g,LB_WIND.g,LB_NB.g])o.visible=on;ARRS.forEach(a=>a.visible=on);
  if(on){const u1=smooth((t-T(147))/1.2),u2=smooth((t-T(154))/1.6),u3=smooth((t-T(162))/1.8);const th=.08+.35*u2+.4*u3+(t>T(171)?.12*Math.sin((t-T(171))*5):0);PIV.rotation.z=-th*0+th*.0-th;
   (WING as any).wm.opacity=.3*u1*(1-.55*u3)*(t<T(176)?1:0);LIFT.visible=t>=T(147)&&t<T(154);LIFT.scale.y=.4+.6*u1;LIFT.position.set(0,7.2+2,1.8);
   ARRS.forEach((a,i)=>{const lane=i%4,ph=(t*(6+3*u3)+i*1.7)%12;const x=-14+ph;a.position.set(x,7.2-3.6+lane*2.4+(i>3?1.0:0),1.6);a.rotation.z=-Math.PI/2+(-th)*.5*u2;a.scale.setScalar(Math.max(.01,(1+.7*u3)*Math.sin(Math.PI*clamp(ph/12))));});
   RING.g.visible=on&&t>=T(162);RING.set(-t*(2.2+2*u3));RING.g.scale.setScalar(.6+.4*smooth((t-T(162))/.8));
   LB_WING.g.visible=t<T(154);LB_TWIST.g.visible=t>=T(154)&&t<T(162);LB_WIND.g.visible=t>=T(162)&&t<T(171);LB_NB.g.visible=t>=T(171);
   for(const b of[LB_WING,LB_TWIST,LB_WIND,LB_NB]){if(b.g.visible){const a=b===LB_WING?T(147):b===LB_TWIST?T(154):b===LB_WIND?T(162):T(171);b.g.scale.setScalar(Math.min(1.05,pop((t-a+.1)/.3)));}}}}
 // ---- horse
 {const on=win(t,T(42)+.1,T(46)+.6);HORSE.g.visible=on;if(on){const x=lerp(-50,-14,smooth((t-T(42)-.1)/(T(46)-T(42)+.5)));HORSE.gallop(t);const p=deckPt(x,-1.2,.25);HORSE.g.position.set(x,p.y,p.z);HORSE.g.quaternion.copy(qx(-thAt(x))).multiply(qy(0));HORSE.g.rotation.y=0;}}
 // ---- car + Tubby (parked on the span from 41 s on; hidden at the collapse)
 {const cx=-11,show=t>=T(121)-.2&&t<TB-.2;CAR.visible=show;
  if(show){const p=deckPt(cx,2.6,.25);CAR.position.copy(p);CAR.quaternion.copy(qx(-thAt(cx)));
   const ap=win(t,T(144)-.5,T(146)+.2);const snap=t>=T(145)-.04&&t<T(145)+.2?Math.sin((t-T(145)+.04)/.24*Math.PI):0;
   const lk=win(t,T(139),T(146))?.7:.25*Math.sin(t*1.3);TUB.set({look:lk,open:snap>0?snap:(t>=T(145)+.2&&t<T(146)+.8?0:.04),lean:snap>0?.18*snap:0,bob:.03*Math.sin(t*5),ear:.1+.1*Math.sin(t*6)});void ap;
   TAG.g.visible=win(t,T(126),T(131));TAG.g.scale.setScalar(.6*Math.min(1.05,pop((t-T(126))/.3)));}
  CHOMP.g.visible=win(t,T(145)-.02,T(146)+.5);if(CHOMP.g.visible){const p=V(-9.4,19.8,4.4);CHOMP.g.position.copy(p);CHOMP.g.scale.setScalar(Math.min(.32,pop((t-T(145))/.2)*.32));CHOMP.g.rotation.y=.2;}}
 // ---- lemon
 LEMON.visible=false;
 // ---- cast
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 // host at the info board (4.6 - 6.64) and stand
 if(win(t,4.6,6.64)){put(HOST,true,-121.8,15,.35);put(W1,true,-125,16.5,.25);put(W3,true,-128.4,15.6,.4);}
 if(win(t,6.64,11.48)){
  put(HOST,true,SX+22,SZ+7,-.35,SY);
  if(t<T(15)){put(EXPERT,true,SX+17,SZ+6.4,-.15,SY);}
  else if(t<T(18)){const k=smooth((t-T(15))/.75);put(EXPERT,true,lerp(SX+25,SX+16,k),SZ+6.4,lerp(-1.4,-.2,k),SY);EXPERT.setWalk(k*6,Math.sin(Math.PI*clamp(k))*.9);}
  else put(EXPERT,true,SX+16,SZ+6.4,-.2,SY);
  if(t>=T(27)-.1){put(W2,true,SX+14.8,SZ+5,-.1,SY);}}
 // workers on the deck (12.74 - 14.04) hammering; they ride the bounce
 if(win(t,T(36)-.4,T(41))){onDeck(W1,-30,1.2,Math.PI*.5+.2);onDeck(W2,-26,-1.0,Math.PI*.5-.2);onDeck(W3,-22,1.0,Math.PI*.5+.3);}
 // lemon eater, then green
 if(win(t,T(46)+.2,T(53))){const g=t>=T(52)-.05;const w=g?W1G:W1;onDeck(w,-24,3.1,.2+(g?Math.sin(t*3)*.1:0));const w2=g?W1:W1G;w2.root.visible=false;
  LEMON.visible=!g||true;LEMON.visible=t<T(52)+.2;{const lp=deckPt(-23.5,3.95,2.6);LEMON.position.copy(lp);}}
 // engineers and workers at the tower platform (17.66 - 20.75) and ties
 if(win(t,T(53),T(60)+.3)){put(W2,true,-54.4,3.6,Math.PI*.5+.4,10.0);put(W3,true,-54.4,-3.2,Math.PI*.5-.3,10.0);}
 if(win(t,T(60),T(66))){onDeck(W2,-48,5.2,Math.PI*.5+.4);onDeck(W3,-44,5.6,Math.PI*.5);onDeck(W4,-40,5.0,Math.PI*.5-.4);}
 // professor, host at the lab
 if(win(t,T(66)-.2,T(89))){
  if(t<T(72)){const walk=smooth((t-T(66)+.1)/1.5);put(HOST,true,LABX+3.2,22.6,0);put(PROF,true,lerp(LABX-9,LABX-.6,walk),lerp(27,23.4,walk),lerp(1.1,-.05,walk));PROF.setWalk(walk*6,Math.sin(Math.PI*clamp(walk))*.9);}
  else{put(HOST,true,LABX+15.5,19,-.4);put(PROF,true,LABX+8,18.5,.1);}}
 if(win(t,T(89),T(97)+.4)){put(CLERK,true,-170,16.9,0);}
 // shore group (41 - 42)
 if(win(t,T(121)-.1,T(124)+.3)){put(HOST,true,-105.6,15,-.15);put(W1,true,-120.8,15.5,.2);put(W3,true,-124,16.2,.25);put(W4,true,-102.6,16.4,-.3);put(PROF,true,-127,16.6,.3);}
 // professor runs to the car and gets bitten
 if(win(t,T(138)-.1,T(147)+.6)){
  const run=smooth((t-T(138))/(T(142)-T(138)));const x=lerp(-28,-12.4,run);
  if(t<T(142)+.2){onDeck(PROF,x,4.6,Math.PI*.5);PROF.setWalk(run*12,Math.sin(Math.PI*clamp(run))*.95+.05);}
  else{onDeck(PROF,-12.4,4.7,Math.PI-.35);
   const tp=TUB.jaw.localToWorld(V(0,0,.3));const snap=t>=T(145)-.02&&t<T(145)+.25;
   const appr=smooth((t-T(142))/(T(145)-T(142)));const hand=tp.clone().add(V(0,.5*(1-appr)-.05,1.6*(1-appr)+.35));
   if(snap)hand.add(V(0,.05,-.1));
   if(t>=T(145)+.2){const u=smooth((t-T(145)-.2)/.15);hand.copy(tp).lerp(V(-12.4,deckPt(-12.4,4.7).y+3.9+Math.sin(t*24)*.4,6.4),u);}
   PROF.grip[1]=hand;}}
 // pretzel scene, money
 {const pret=t>=T(203)-.1;PLINTH.visible=pret;PRETZEL.rotation.y=t*.7;PRETZEL.scale.setScalar(1.15*Math.min(1.08,pop((t-T(203)+.1)/.4)));
  const money=win(t,T(190),T(198)+.2);TABLE.visible=money;BAGS.forEach((b,i)=>{b.visible=money;b.position.set(-186.5+i*1.5-1,DY,25.5+(i%2)*.6);b.scale.setScalar(.7*Math.min(1.05,pop((t-T(190)-i*.25)/.3)));});FED.g.visible=money;FED.g.position.set(-169.5,DY+1.6+.85+.2,24.5);}
 if(win(t,T(190),T(203))){put(HOST,true,-176.6,25.5,-.35);HOST.root.visible=true;}
 if(win(t,T(203)-.1,T(207)))put(HOST,true,-188.5,26.5,.4);
 if(t>=T(207)-.3){put(HOST,true,LABX,22.5,0);BANNER.visible=true;SIGN1.g.visible=SIGN2.g.visible=true;
  const p1=t>=T(208)?smooth((t-T(208))/.15):0,p2=t>=T(210)?smooth((t-T(210))/.15):0;const pk=(x:number)=>1+.14*Math.sin(clamp(x/.5)*Math.PI);
  SIGN1.g.scale.setScalar(Math.min(1.06,pop((t-T(207)+.3)/.3))*pk(t-T(208)));SIGN2.g.scale.setScalar(Math.min(1.06,pop((t-T(207)+.3)/.3))*pk(t-T(210)));
  (SIGN1.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*p1*Math.exp(-(t-T(208))*1.5)+(t>T(208)?.3:0));(SIGN2.face.material as THREE.MeshBasicMaterial).color.setScalar(1.1+1.0*p2*Math.exp(-(t-T(210))*1.5)+(t>T(210)?.3:0));}
 else{BANNER.visible=false;SIGN1.g.visible=SIGN2.g.visible=false;}
 // static set pieces that only exist in some shots stay visible; the stand is hidden when not used
 if((window as any).HOSTAT){const h=(window as any).HOSTAT as number[];put(HOST,true,h[0],h[1],h[2]);}
 SNAIL.position.x=-3+6*smooth((t-T(89))/(T(97)-T(89)+.6));SNAIL.rotation.y=0;SCR2.scale.set(1,1,.2+clamp((t-T(91))/3)*1.8);
}
if(Q.get('hostat')){const hv=Q.get('hostat')!.split(',').map(Number);HOST.say({f:F(60.8),d:4,face:'beam',pose:{...POSES.stand.pose,lean:.05,hy:0,twist:0,rh:[.32,1.3,1.1],lh:[-.3,-.28,.06]}} as any);(window as any).HOSTAT=hv;}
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
 // clearance: nearest bean / ground prop to the camera
 let clr=1e9,who='';
 for(const b of BEANS)if(b.root.visible){const p=b.root.position,d=Math.hypot(p.x-cp.x,p.y+1.7-cp.y,p.z-cp.z)-.9;if(d<clr){clr=d;who=b.root.name;}}
 for(const [nm,o] of[['INFO',INFO.g],['STAND',STAND],['CAL',CAL.g],['WG',WG.g],['TG',TG.g],['LAB',LAB],['TUN',TUN.g],['DESK',DESK],['PLINTH',PLINTH],['HANG',HANG.g],['NOEFF',NOEFF.g],['DG',DG]] as [string,THREE.Object3D][]){let v=true;o.traverseAncestors(a=>{if(!a.visible)v=false;});if(!v||!o.visible)continue;bb.setFromObject(o);const d=bb.distanceToPoint(cp);if(d<clr){clr=d;who=nm;}}
 (window as any).contactDiagnostics={brand:res,clear:+clr.toFixed(2),who};}
(window as any).dbg={scene,camera,BEANS,HOST,CAR,TUB,deckPt,computeDeck,renderer,place,composer,water};
function renderWorld(f:number,draw=true){const t=f/30;
 const storm=t>=T(98)&&t<T(190);look(storm?L_STORM:L_DAY);sky.apply();
 if(storm){scene.background=new THREE.Color('#a9b3be');(scene.fog as THREE.Fog).color.set('#a9b3be');(scene.fog as THREE.Fog).near=120;(scene.fog as THREE.Fog).far=520;scene.environmentIntensity=.62;}
 else{(scene.fog as THREE.Fog).color.set('#dcecf4');(scene.fog as THREE.Fog).near=160;(scene.fog as THREE.Fog).far=820;scene.environmentIntensity=.8;}
 place(f);const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,10).addScaledVector(r,-7).add(V(0,18,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==26){Object.assign(shc,{left:-26,right:26,top:26,bottom:-26,far:140});shc.updateProjectionMatrix();}
 water.update(f,camera.position);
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
