import * as THREE from 'three';
import {stage,V,ready,clamp,smooth} from '../../engine/kit';
import {Bean,REST,v5,type CastOptions} from '../../engine/character';
import {POSES,act} from '../../engine/poses';
import {journey,ease,applyCam,type Move,type Cam,type P} from '../../engine/camera';
import {flash,dust,debris,sparks,fxSet} from '../../engine/fx';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import {preloadLibrary,librarySettled,loadModel,libraryMaterial,libraryEnv,warmLibrary} from '../../templates/library/library';
import {box,cyl,lathe,col,std,paint,rnd} from '../../engine/world';
import * as SP from '../../engine/sunprops';
import words0 from './audio/words.json';
// "Kapil Dev's 175* nobody saw" Doodle Story Tales short (English).
// Facts (Cricinfo scorecard + The Cricket Monthly, "The World Cup classic no one saw"): 18 Jun 1983, Tunbridge Wells, India v Zimbabwe, World Cup.
// 9 for 4, then 17 for 5; 106 for 7 at lunch; Kapil 175* off 138 balls (16 fours, 6 sixes); 126 for the 9th wicket with Kirmani; India 266/8, won by 31 runs.
// No video exists: the BBC covered Australia v West Indies at Lord's instead. We do NOT say "strike" (disputed).
// Every value below is a pure function of the frame number f. Cues are keyed to word times T(i).
const F=(s:number)=>Math.round(s*30);
const END=F(31.5);
const ENDS:Record<number,string>={4:'.',6:',',7:'.',10:'.',19:'.',21:',',29:'.',32:'.',37:'.',40:',',48:'.',55:',',63:'.',68:'.',74:'.',79:',',84:'.',87:'?',90:',',92:'.'};
const words=(words0 as any[]).map((w,i)=>({text:w.text+(ENDS[i]||''),start:w.start,end:w.end}));
const T=(i:number)=>(words0 as any)[i].start as number;
const NOCAPS=new URLSearchParams(location.search).get('nocaps')==='1';
const LX=300;// the "other ground" diorama (Lord's) lives far to the side
const SD=V(-.45,.62,.55).normalize();
async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.035,.14,.31,.58,.83,.95,1],sat:[1.14,1.22,1.1],tintS:[.014,-.004],tintM:[.006,.004],tintH:[-.006,.012],vig:[.07,.55]},bloom:.5});
scene.fog=new THREE.Fog('#dfe9f2',110,300);
const L0={h:['#fff6e4','#b8c8a8'] as [string,string],hi:1.1,k:'#fff0cc',ki:2.8,kp:[-14,24,18,0,-4] as number[],r:'#d8ecff',ri:.6,env:.62,bg:'#8fc8ff',lit:'#fff4dc',shade:'#bcc8ea',rimc:'#e4f0ff',dir:[.45,.62,.64]};
const LL={...L0,kp:[LX-14,24,18,LX,-4]};
const MODELS=['citysub.building-type-a','citysub.building-type-c','citysub.building-type-d','citysub.building-type-h','nature.tree_oak','nature.tree_default','nature.tree_detailed','nature.plant_bushLarge','nature.plant_bush','nature.tent_detailedOpen','nature.tent_smallOpen','furn.bench','nature.flower_redA','nature.flower_yellowA'];
await preloadLibrary([...MODELS,'kloofendal_43d_clear_puresky','Concrete034','Planks037B','Ground054']);
const sky=await libraryEnv(scene,renderer,'kloofendal_43d_clear_puresky',{background:false,envIntensity:.62,rotation:1.4});
const M=(n:string,o:any={})=>loadModel(n,{look:'stylised',sat:1.2,bright:1.12,ink:'pass',...o});
const dome=SP.skyDome(SD);scene.add(dome.mesh,dome.sun);
// ---------------- cast
const bean=(o:Partial<CastOptions>&{name:string,suit:string})=>{const b=new Bean(v5(o as CastOptions));scene.add(b.root);return b;};
const HSUIT='#2f6fe0';
const HERO=bean({name:'kapil',suit:HSUIT,paint:brandShirt(undefined,HSUIT,{scale:1.2}),hair:'crop',hairColor:'#1a1210',seed:3});
const KIR=bean({name:'kirmani',suit:'#2a58b8',headwear:'cap',hwColor:'#f4f1ea',hwBrim:'#d8d0c0',seed:6,hairColor:'#2a1a12'});
const MATES=[0,1,2,3].map(i=>bean({name:'mate'+i,suit:['#2a58b8','#3a7ae0','#2a58b8','#4a8aea'][i],hair:(['slick','crop','bun-small','crop'] as any[])[i],hairColor:['#2a1a12','#1a1210','#3a2418','#1a1a1a'][i],seed:30+i}));
const ZIM=[0,1,2,3,4,5].map(i=>bean({name:'z'+i,suit:'#f1e6c8',headwear:'cap',hwColor:['#1f8a4a','#f2b01e','#1f8a4a','#e8432f','#1f8a4a','#f2b01e'][i],hwBrim:'#c8c0a8',seed:50+i,hairColor:['#2a1a12','#5a3a22','#1a1a1a','#8a5a2a'][i%4]}));
const CROWDCOL=['#e8432f','#18a07a','#f2b01e','#8a4bd8','#e86aa6','#1fa8d8','#f07a1a','#4aa83a','#d8328a','#2a58b8','#ffd23f','#7a2f58'];
const CROWD=CROWDCOL.map((c,i)=>{const o:any={name:'c'+i,suit:c,seed:70+i,hairColor:['#2a1a12','#5a3a22','#1a1a1a','#8a5a2a'][i%4]};if(i%3===0){o.headwear=['beanie','cap','flatcap'][i%3===0?(i/3)%3:0];o.hwColor=CROWDCOL[(i+5)%12];o.hwBrim='#2a2a2a';}else o.hair=(['crop','slick','bun-small','ponytail-slim'] as any[])[i%4];if(i%4===1)o.dress=true;return bean(o);});
const CAMMAN=bean({name:'cam',suit:'#6a4bd8',headwear:'cap',hwColor:'#222',hwBrim:'#111',seed:90,hairColor:'#2a1a12'});
const BEANS=[HERO,KIR,...MATES,...ZIM,...CROWD,CAMMAN];
BEANS.forEach(b=>{b.noBlinkUntil=END;});
// ================= WORLD: the ground =================
const GR=new THREE.Group();scene.add(GR);
const grassTex=paint(512,512,c=>{for(let i=0;i<16;i++){c.fillStyle=i%2?'#58a83a':'#4c9a32';c.fillRect(0,i*32,512,32);}for(let i=0;i<900;i++){c.fillStyle=`rgba(${20+rnd(i)*40|0},${90+rnd(i+3)*60|0},40,.16)`;c.fillRect(rnd(i*7)*512,rnd(i*13)*512,2+rnd(i)*4,2);}},10,10);
const grass=new THREE.Mesh(new THREE.PlaneGeometry(420,420),std({map:grassTex,roughness:.95,envMapIntensity:.35}));grass.rotation.x=-Math.PI/2;grass.position.set(0,0,0);grass.receiveShadow=true;grass.layers.set(3);GR.add(grass);
const pitch=new THREE.Mesh(new THREE.PlaneGeometry(3.4,28),std({color:'#d6bd86',roughness:.95}));pitch.rotation.x=-Math.PI/2;pitch.position.set(0,.02,7);pitch.receiveShadow=true;pitch.layers.set(3);GR.add(pitch);
for(const z of[-.9,14.9]){box(GR,0,.04,z,3.2,.02,.12,col('#ffffff',.8));}
const stumps=(z:number)=>{const g=new THREE.Group();g.position.set(0,0,z);GR.add(g);const wood=col('#f2dca0',.5);const st=[-.22,0,.22].map(x=>cyl(g,x,.85,0,.045,1.7,wood));const b1=box(g,-.11,1.72,0,.24,.05,.06,col('#c8321e',.5)),b2=box(g,.11,1.72,0,.24,.05,.06,col('#c8321e',.5));return {g,st,b:[b1,b2]};};
const STR=stumps(-1.5);const BOW=stumps(15.5);
// boundary rope + ad board ring behind the striker
const rope=new THREE.Mesh(new THREE.TorusGeometry(40,.14,8,160,Math.PI*1.3),std({color:'#ffffff',roughness:.6}));rope.rotation.x=-Math.PI/2;rope.rotation.z=Math.PI*.85;rope.position.set(0,.16,7);rope.castShadow=true;GR.add(rope);
const ads=[['#ffd23f',-24],['#e8432f',-12],['#18a07a',12],['#8a4bd8',24]] as [string,number][];
for(const [c,x] of ads){const a=SP.board(8,1.7,{frame:'#222'});a.draw((cx,w,h)=>{cx.fillStyle=c;cx.fillRect(0,0,w,h);SP.bigText(cx,x<0?'TUNBRIDGE WELLS':'NEVILL GROUND',w/2,h/2,h*.55,'#ffffff','#20142a');});a.g.position.set(x,.95,-33);GR.add(a.g);}
const rb=brandSign({w:9,h:2.5,style:'banner',bg:'#ffd23f',glow:1.05});rb.position.set(0,1.45,-32.6);GR.add(rb);
// pink rhododendrons (the thickets the cameraman remembered), trees, tents, pavilion
for(let i=0;i<22;i++){const x=-60+i*5.6+((i*7)%3)*.8;M('nature.plant_bushLarge',{height:3.6+((i*5)%3)*.5,at:[x,0,-39-((i*3)%3)],parent:GR,hue:i%2?'#e8579e':'#d63f8a',hueMix:.78,ry:i});}
for(let i=0;i<10;i++)M('nature.tree_oak',{height:15+(i%3)*2,at:[-62+i*14,0,-58],parent:GR,ry:i});
for(const [x,hu] of [[-30,'#ffffff'],[-16,'#fff4d0'],[10,'#ffffff'],[26,'#ffe8e8']] as any[])M('nature.tent_detailedOpen',{height:8.5,at:[x,0,-46],parent:GR,hue:hu,hueMix:.55,ry:0});
M('citysub.building-type-a',{height:14,at:[-36,0,-30],parent:GR,ry:.25,hue:'#f4e8d0',hueMix:.5});
M('citysub.building-type-d',{height:11,at:[-52,0,-24],parent:GR,ry:.5,hue:'#e8d8b8',hueMix:.5});
// scoreboard (board 1, by the crease) and the far duplicate on a frame
const SB=SP.board(8.4,4.6,{frame:'#2a1a12',posts:4.4});SB.g.position.set(7.2,6.6,-8);SB.g.rotation.y=-.3;GR.add(SB.g);
const flick=(f:number,t0:number)=>smooth(clamp((f/30-t0)/.18));
function drawSB(f:number){const t=f/30;SB.draw((c,w,h)=>{
 c.fillStyle='#0f2a1c';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.025;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);
 let top='INDIA',a='',b='',sub='',subc='#ffd23f',aCol='#ffffff';
 if(t<4.0){a='17';b='5';sub='ZIMBABWE';}
 else if(t<7.8){a='9';b='4';sub='KAPIL WALKS IN';}
 else if(t<10.55){a='106';b='7';sub='LUNCH';subc='#ff8a5a';}
 else if(t<13.3){top='KAPIL';a=String(Math.round(60+rnd(Math.floor(t*3))*0))||'';a='';b='';sub='';}
 else if(t<17.05){top='9TH WICKET';const k=smooth(clamp((t-T(43)+.3)/1.2));a=String(Math.round(126*k));b='';sub='KAPIL + KIRMANI';}
 else if(t<21.5){top='KAPIL';const k=1-Math.pow(1-clamp((t-T(52)+.1)/1.4),3);a=Math.round(175*k)+'*';b='';sub='138 BALLS';}
 else if(t<25){top='INDIA';a='266';b='8';sub='60 OVERS';}
 else if(t<28.25){top='INDIA WON';a='BY 31';b='';sub='RUNS';aCol='#ffd23f';}
 else {top='GREATEST EVER?';a='YES / NO';b='';sub='COMMENT BELOW';aCol='#ffd23f';}
 SP.bigText(c,top,w*.5,h*.15,h*.15,'#ffd23f','#06140c');
 if(t>=10.55&&t<13.3){SP.bigText(c,'SIXES!',w*.5,h*.58,h*.42,'#ff6a1a','#06140c');}
 else if(b){SP.bigText(c,a+' / '+b,w*.5,h*.54,h*.42,aCol,'#06140c');}
 else{SP.bigText(c,a,w*.5,h*.54,h*.44,aCol,'#06140c');}
 if(sub)SP.bigText(c,sub,w*.5,h*.86,h*.13,subc,'#06140c');
});}
// year / world cup board that rises in shot 2
const yb=SP.board(7.4,3.2,{frame:'#222a44',posts:3.6});yb.g.position.set(-5,4.4,-5);yb.g.rotation.y=.25;GR.add(yb.g);
yb.draw((c,w,h)=>{c.fillStyle='#1d3a8a';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.025;c.strokeRect(h*.04,h*.04,w-h*.08,h-h*.08);SP.bigText(c,'WORLD CUP',w*.5,h*.3,h*.2,'#ffd23f','#0a1840');SP.bigText(c,'1983',w*.5,h*.7,h*.45,'#ffffff','#0a1840');});
// bat and ball
const bat=new THREE.Group();{const wood=col('#e8c88a',.55);box(bat,0,-.78,0,.46,1.46,.12,wood);cyl(bat,0,.22,0,.055,.7,col('#2a2a38',.6));box(bat,0,.58,0,.1,.12,.1,col('#c8321e',.5));}bat.visible=false;GR.add(bat);
const ball=new THREE.Mesh(new THREE.SphereGeometry(.16,16,12),std({color:'#c8281e',roughness:.4,emissive:new THREE.Color('#701008'),emissiveIntensity:.3}));ball.castShadow=true;ball.visible=false;GR.add(ball);
const sixBoard=SP.board(3.2,1.6,{frame:'#7a1010'});sixBoard.draw((c,w,h)=>{c.fillStyle='#ff6a1a';c.fillRect(0,0,w,h);SP.bigText(c,'SIX!',w/2,h/2,h*.8,'#ffffff','#3a0a00');});sixBoard.g.visible=false;GR.add(sixBoard.g);
// no-footage station (press platform) + the other ground
const PRESS=new THREE.Group();PRESS.position.set(-14,0,18);GR.add(PRESS);
box(PRESS,0,.8,0,7,1.6,5,libraryMaterial('Planks037B',3,2,{look:'stylised',hue:'#a86a38',hueMix:.5,bright:1.2}));
const tripod=(g:THREE.Object3D,x:number,y:number,z:number,s=1,live=false)=>{const t=new THREE.Group();t.position.set(x,y,z);t.scale.setScalar(s);g.add(t);const m=col('#2a2a36',.5);for(const a of[0,2.1,4.2])cyl(t,Math.cos(a)*.55,.8,Math.sin(a)*.55,.05,1.7,m).rotation.set(Math.sin(a)*.3,0,-Math.cos(a)*.3);box(t,0,1.75,0,.9,.7,1.5,col('#4a4a5a',.45));const lens2=cyl(t,0,1.75,.95,.3,.7,col('#111',.3));lens2.rotation.x=Math.PI/2;const led=new THREE.Mesh(new THREE.SphereGeometry(.09,10,8),new THREE.MeshBasicMaterial({color:live?'#ff2a2a':'#333'}));led.position.set(.3,2.0,.4);t.add(led);return {t,led};};
const TRI=tripod(PRESS,-1.6,1.6,0,1.3,false);
const noFoot=SP.board(3.6,2.3,{frame:'#111'});noFoot.g.position.set(1.7,3.9,-1.0);PRESS.add(noFoot.g);
function drawNoFootage(f:number){const t=f/30,on=smooth(clamp((t-T(64)+.05)/.25));noFoot.draw((c,w,h)=>{c.fillStyle='#10131c';c.fillRect(0,0,w,h);for(let i=0;i<260;i++){c.fillStyle=`rgba(${180+rnd(i+f)*70|0},${180+rnd(i+f*3)*70|0},${190+rnd(i+f*7)*60|0},${.25+.5*rnd(i*5+f)})`;c.fillRect(rnd(i*9+f*2)*w,rnd(i*11+f*5)*h,w*.08*rnd(i+1),h*.012);}c.globalAlpha=on;c.fillStyle='rgba(0,0,0,.6)';c.fillRect(0,h*.28,w,h*.44);SP.bigText(c,'NO VIDEO',w/2,h*.5,h*.28,'#ff4a3a','#10131c');c.globalAlpha=1;});}
const LORD=new THREE.Group();LORD.position.set(LX,0,0);scene.add(LORD);
{const g=new THREE.Mesh(new THREE.CircleGeometry(26,48),std({map:grassTex,roughness:.95}));g.rotation.x=-Math.PI/2;g.receiveShadow=true;g.layers.set(3);LORD.add(g);
 const gr=new THREE.Mesh(new THREE.PlaneGeometry(500,500),std({color:'#58a83a',roughness:.95}));gr.rotation.x=-Math.PI/2;gr.position.y=-.01;gr.receiveShadow=true;gr.layers.set(3);LORD.add(gr);
 M('citysub.building-type-c',{height:16,at:[-12,0,-26],parent:LORD,ry:.1,hue:'#e8d0a0',hueMix:.45});M('citysub.building-type-h',{height:14,at:[10,0,-27],parent:LORD,ry:-.1,hue:'#d8c0e0',hueMix:.45});
 M('nature.tree_oak',{height:16,at:[-22,0,-12],parent:LORD});M('nature.tree_default',{height:14,at:[24,0,-14],parent:LORD});}
const lordsSign=SP.board(8,2.6,{frame:'#2a1a12',posts:3.6});lordsSign.g.position.set(0,5.8,-12);LORD.add(lordsSign.g);
lordsSign.draw((c,w,h)=>{c.fillStyle='#1d5a43';c.fillRect(0,0,w,h);c.strokeStyle='#ffd23f';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h-h*.1);SP.bigText(c,"LORD'S",w*.5,h*.38,h*.38,'#fffbea','#0e2a20');SP.bigText(c,'LIVE ON TV',w*.5,h*.78,h*.24,'#ffd23f','#0e2a20');});
const LTRI=tripod(LORD,-1.2,0,6,1.5,true);LTRI.t.rotation.y=.4;
const lordBrand=brandSign({w:5.6,h:1.6,style:'sticker',bg:'#ffd23f',glow:1});lordBrand.position.set(-9.5,3.2,-10);LORD.add(lordBrand);
// trophy
const trophy=new THREE.Group();{const gold=std({color:'#ffcf3a',metalness:.85,roughness:.28,envMapIntensity:1.1,emissive:new THREE.Color('#7a5200'),emissiveIntensity:.25});
 lathe(trophy,0,0,0,[[.001,0],[.34,0],[.36,.1],[.14,.22],[.12,.5],[.2,.62],[.46,.9],[.5,1.25],[.42,1.3],[.001,1.3]],gold,36);
 for(const s of[-1,1]){const h=new THREE.Mesh(new THREE.TorusGeometry(.3,.05,8,18,Math.PI),gold);h.position.set(s*.46,.95,0);h.rotation.set(0,0,s>0?-Math.PI/2:Math.PI/2);h.castShadow=true;trophy.add(h);}}
trophy.visible=false;GR.add(trophy);
// ================= effects =================
const HITZ=-.9,HITT=T(32)-.55;
const fxStump=fxSet(
 debris({at:F(.28),origin:[0,1.1,-1.5],dir:[.2,.5,-1],count:26,spread:.9,speed:[3,8],size:[.07,.16],gravity:14,colors:['#f2dca0','#c8321e'],seed:3}),
 dust({at:F(.28),origin:[0,.4,-1.5],count:14,size:[.3,.7],radius:1.5,seed:5,ink:false}),
 flash({at:F(.28),origin:[0,1.2,-1.5],size:.9,light:12,frames:5}));GR.add(fxStump.group);
const fxHit=fxSet(
 sparks({at:F(HITT),origin:[.2,1.7,.4],dir:[.4,.4,-1],count:34,spread:1.1,speed:[3,9],gravity:9,seed:4}),
 flash({at:F(HITT),origin:[.2,1.7,.3],size:.8,light:16,frames:5}));GR.add(fxHit.group);
const CONF=['#ffd23f','#e8432f','#2f6fe0','#18a07a','#ffffff','#e86aa6'];
const fxWin=fxSet(debris({at:F(T(80)-.1),origin:[0,5.5,1],dir:[0,1,0],count:140,spread:1.5,speed:[6,13],size:[.1,.2],gravity:7,colors:CONF,ink:false,seed:8,floorY:.1}),
 debris({at:F(T(83)+.2),origin:[-3,5,2],dir:[.2,1,0],count:90,spread:1.4,speed:[5,11],size:[.1,.2],gravity:7,colors:CONF,ink:false,seed:9,floorY:.1}));GR.add(fxWin.group);
// ================= helpers: placement over time =================
type K=[number,number,number,number,number?];// t, x, z, ry, walking amount (default 0)
const trackAt=(b:Bean,t:number,ks:K[],scale=1)=>{let i=0;for(let k=0;k<ks.length;k++)if(t>=ks[k][0])i=k;const a=ks[i],c=ks[Math.min(i+1,ks.length-1)];const k=c[0]>a[0]?smooth(clamp((t-a[0])/(c[0]-a[0]))):0;
 const lin=c[0]>a[0]?clamp((t-a[0])/(c[0]-a[0])):0;const x=a[1]+(c[1]-a[1])*(a[4]?lin:k),z=a[2]+(c[2]-a[2])*(a[4]?lin:k);let dr=c[3]-a[3];while(dr>Math.PI)dr-=2*Math.PI;while(dr<-Math.PI)dr+=2*Math.PI;
 b.root.visible=true;b.root.position.set(x,0,z);b.root.rotation.y=a[3]+dr*k;b.root.scale.setScalar(scale);
 if(a[4]&&c[0]>a[0]){const dist=Math.hypot(c[1]-a[1],c[2]-a[2])*lin;b.setWalk(dist,1);}else b.setWalk(0,0);};
const hide=(...bs:Bean[])=>bs.forEach(b=>{b.root.visible=false;});
const wp=(b:Bean,p:P)=>{b.root.updateMatrixWorld(true);return b.root.localToWorld(V(...p));};
// ================= acting =================
const stand={...POSES.stand.pose};
HERO.say({f:0,snap:true,face:'worry',pose:{...POSES.scared.pose}});
HERO.say({f:F(5.25),snap:true,face:'deadpan',pose:{...stand,hp:.04}});
HERO.say({f:F(8.0),snap:true,face:'glare',pose:{...POSES.armsCrossed.pose}});
HERO.say({f:F(10.55),snap:true,face:'grin',pose:{...stand,lean:.2,twist:.2}});
HERO.say({f:F(13.4),d:10,face:'proud',pose:{...stand,lean:-.06}});
HERO.say({f:F(17.1),d:12,face:'beam',pose:{...POSES.cheer.pose}});
HERO.say({f:F(21.3),d:10,face:'alert',pose:{...stand}});
HERO.say({f:F(22.2),d:8,face:'shock',pose:{...POSES.shrug.pose}});
HERO.say({f:F(25.0),d:8,face:'beam',pose:{...POSES.cheer.pose}});
HERO.say({f:F(28.3),d:10,face:'smug',pose:{...POSES.point.pose,hy:-.1}});
KIR.say({f:0,snap:true,face:'worry',pose:{...stand}});KIR.say({f:F(13.4),d:8,face:'proud',pose:{...POSES.proud.pose}});KIR.say({f:F(25.0),d:8,face:'beam',pose:{...POSES.cheer.pose}});
MATES.forEach((m,i)=>{m.say({f:0,snap:true,face:'worry',pose:{...POSES.scared.pose}});m.say({f:F(7.9),snap:true,face:'panic',pose:{...POSES.cower.pose}});m.say({f:F(25.0),d:8,face:'beam',pose:{...POSES.cheer.pose}});});
ZIM.forEach((z,i)=>{z.say({f:0,snap:true,face:'grin',pose:{...stand}});z.say({f:F(3.9),d:6,face:'beam',pose:{...POSES.cheer.pose}});z.say({f:F(10.55),d:10,face:'shock',pose:{...POSES.recoilBack.pose}});z.say({f:F(13.4),d:10,face:'worry',pose:{...stand}});});
CROWD.forEach((c,i)=>{c.say({f:0,snap:true,face:['content','smile','neutral','proud'][i%4],pose:{...stand}});c.say({f:F(12.0)+i%4*2,d:8,face:'beam',pose:{...POSES.cheer.pose}});c.say({f:F(19.0),d:10,face:'beam',pose:{...POSES.cheer.pose}});c.say({f:F(21.6),d:8,face:'shock',pose:{...stand}});c.say({f:F(25.0),d:8,face:'beam',pose:{...POSES.cheer.pose}});});
CAMMAN.say({f:0,snap:true,face:'content',pose:{...stand}});CAMMAN.say({f:F(24.0),d:10,face:'smug',pose:{...POSES.proud.pose}});
// ================= cameras =================
const cam=(pos:P,look:P,fov=62,dof=1.8,roll=0):Cam=>({pos:V(...pos),look:V(...look),fov,dof,roll});
const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
const lerpArc=(pts:P[],k:number):P=>{const n=pts.length-1,x=clamp(k)*n,i=Math.min(n-1,Math.floor(x));return lerp3(pts[i],pts[i+1],smooth(x-i));};
const shot=(a:number,b:number,pos:P[],lk:P[],fov:[number,number],o:{dof?:number,e?:(x:number)=>number}={}):Move=>({a,b,blend:0,at(f){const k=(o.e||ease.drift)(clamp((f-a)/(b-a)));return cam(lerpArc(pos,k),lerpArc(lk,k),fov[0]+(fov[1]-fov[0])*k,o.dof??1.8,0);}});
const S=(s:number)=>F(s);
const CUTS=[0,2.0,3.95,5.25,7.8,10.55,11.75,13.35,17.05,21.55,25.0,28.25];
// sixes: ball flight (pure function of t)
const BALL0=V(.25,1.6,.2),BALL1=V(17,2.6,-33.5);
const ballAt=(t:number)=>{const k=clamp((t-HITT)/1.55);const p=BALL0.clone().lerp(BALL1,k);p.y+=Math.sin(k*Math.PI)*17;return p;};
const MOVES:Move[]=[
 shot(S(0),S(2.0),[[1.2,1.3,6.2],[3.4,2.2,3.6],[5.8,3.4,1.2]],[[.2,1.2,-1.5],[5.2,4.2,-6],[7.2,5.8,-8]],[68,58],{dof:1.5,e:ease.inOut}),
 shot(S(2.0),S(3.95),[[-4,.9,6],[-4.6,5.2,.6]],[[-5,3.6,-5],[-5,4.6,-5]],[66,58],{dof:1.8,e:ease.inOut}),
 shot(S(3.95),S(5.25),[[-8,1.6,22],[-3,1.9,19]],[[0,2.4,7.5],[0,2.4,7.5]],[64,60],{dof:1.6}),
 {a:S(5.25),b:S(7.8),blend:0,at(f){const k=clamp((f-S(5.25))/(S(7.8)-S(5.25))),x=-23.5+22.6*k,z=-12+10.8*k;return cam([x+5.5,1.5+.4*k,z+8.5-2*k],[x,2.3,z],66-4*k,1.8,0);}},
 shot(S(7.8),S(10.55),[[-14.5,1.7,-4],[-18.8,1.9,-6.6]],[[-22,2.4,-12],[-22.5,2.6,-12]],[64,56],{dof:1.8}),
 shot(S(10.55),S(11.75),[[-3.4,1.3,3.0],[-2.4,1.6,2.4]],[[.6,2.2,-.4],[.6,2.3,-.5]],[60,50],{dof:1.4}),
 shot(S(11.75),S(13.35),[[-8,3.2,2],[2,6.5,-14]],[[2,6,-18],[10,5,-30]],[64,58],{dof:2.2,e:ease.inOut}),
 shot(S(13.35),S(17.05),[[-7,1.6,10.5],[-3.6,2.0,11]],[[0,2.4,6],[0,2.5,5.6]],[62,56],{dof:1.8}),
 shot(S(17.05),S(21.55),[[3.2,1.5,5.5],[6.6,3.8,1.5],[8.8,5.2,-.6]],[[0,2.8,-.8],[6.6,5.2,-8],[7.2,5.6,-8]],[64,60],{dof:2,e:ease.inOut}),
 shot(S(21.55),S(25.0),[[-12,2.4,25],[-12.4,3.2,23]],[[-14,2.4,18],[-13.4,3.2,18]],[62,56],{dof:2}),
 shot(S(25.0),S(28.25),[[-3.4,1.3,8],[-.8,2.1,6.4]],[[0,3.6,1.5],[0,4.2,1.4]],[66,58],{dof:2.2}),
 shot(S(28.25),S(31.5),[[.4,1.7,6.2],[.2,2.1,7.6]],[[0,2.8,-1.2],[0,2.9,-1.2]],[60,56],{dof:2.4}),
];
// shot 9 splits across the two grounds: 21.55-23.3 press platform, 23.3-25 the other ground
const OTHER=T(69)-.25;
const cutFrames=[...CUTS.map(S)];
// ================= captions =================
const shots=[{id:1,a:0,b:END,words}];
const Ty=makeType(W,H,shots);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
// ================= place =================
const locOf=(f:number)=>(f>=S(OTHER)&&f<S(25.0))?1:0;
const crowdSpot=(i:number):[number,number]=>[-31+i*5.6+((i*7)%3)*.6,-35.2-(i%2)*1.1];
function worldFrame(f:number){
 const t=f/30,loc=locOf(f);GR.visible=loc===0;LORD.visible=loc===1;
 for(const b of BEANS){b.root.visible=false;b.grip[0]=b.grip[1]=null;b.setWalk(0,0);}
 drawSB(f);drawNoFootage(f);yb.g.visible=t<3.95;
 if(loc===1){
  place(CAMMAN,LX-3.2,6,.4+Math.PI/2*0);CAMMAN.root.scale.setScalar(1.3);lordsSign.g.visible=true;trophy.visible=false;bat.visible=false;ball.visible=false;sixBoard.g.visible=false;
  return;}
 // --- ground bean placement
 // stumps: knocked over in shot 1
 const hit0=t>=.28;STR.st.forEach((s,i)=>{s.visible=!hit0||false;});STR.b.forEach(b=>{b.visible=!hit0;});
 if(hit0){const k=smooth(clamp((t-.28)/.5));STR.st.forEach((s,i)=>{s.visible=true;s.position.set((i-1)*.22+(i-1)*.9*k,.85-.7*k,(i-1)*.35*k-.3*k);s.rotation.set(.3*k,(i-1)*.8*k,(i-1)*1.2*k+(i==1?1.5*k:0));});STR.b.forEach((b,i)=>{b.visible=t<.5;});}
 // hero
 const sw=clamp((t-(T(32)-.9))/.9);// swing progress 0..1 (hit at sw about .62)
 if(t<5.25){place(HERO,2.4,-5.4,Math.PI*.9);HERO.setWalk(0,0);}
 else if(t<7.8){trackAt(HERO,t,[[5.25,-23.5,-12,1.0,1],[7.8,-.9,-1.2,Math.PI*0,1]]);}
 else if(t<10.55){trackAt(HERO,t,[[7.8,-21,-12,.1],[10.55,-21,-12,.1]]);HERO.root.position.set(-21,0,-12);}
 else if(t<21.55){place(HERO,0,-.9,0);}
 else if(t<25.0)place(HERO,-9.5,18.5,Math.PI*.4);
 else place(HERO,0,-.9,0);
 // kirmani
 if(t>=11.0&&t<21.5){trackAt(KIR,t,[[11.0,1.9,15.2,Math.PI,0],[13.5,1.9,13.5,Math.PI,0]]);if(t>=13.4)KIR.root.position.set(1.4+.0,0,13.5+0);}
 if(t>=13.35&&t<17.05){const k=smooth(clamp((t-13.4)/1.4));HERO.root.position.set(-.5,0,-.9+k*5.6);HERO.root.rotation.y=0;KIR.root.position.set(.5,0,14.2-k*6.4);KIR.root.rotation.y=Math.PI;HERO.setWalk(k*5.6,k>0&&k<1?1:0);KIR.setWalk(k*6.4,k>0&&k<1?1:0);KIR.root.visible=true;}
 if(t>=17.05&&t<21.5){HERO.root.position.set(0,0,-.9);KIR.root.visible=true;KIR.root.position.set(1.0,0,12.5);KIR.root.rotation.y=Math.PI;}
 if(t>=25.0&&t<31.5){KIR.root.visible=true;KIR.root.position.set(-3.2,0,1.2);KIR.root.rotation.y=.4;}
 // zim: keeper + bowler + a ring of fielders; celebrate near the bowler end in shot 3
 const zspots:[number,number,number][]=[[-4,2.4,-4.2],[0,0,14.4],[-4.2,0,10.4],[4.6,0,10.8],[-8.6,0,3.4],[8.4,0,4.6]];
 const cluster:[number,number,number][]=[[-2.4,0,6.8],[-.6,0,7.8],[1.6,0,6.9],[3.2,0,8.4],[-4,0,8.8],[0,0,9.6]];
 ZIM.forEach((z,i)=>{const at=(t>=3.95&&t<5.25)?cluster[i]:zspots[i];if(t<21.55||t>=25.0)place(z,at[0],at[2],t<5.25?Math.PI-.3*(i-2):Math.PI*.1*(i%3-1));if(t>=3.95&&t<5.25){z.root.position.y=.5*Math.abs(Math.sin((t-3.95)*7+i));}});
 ZIM.forEach(z=>{if(t>=7.8&&t<10.55)z.root.visible=false;});
 // teammates: pavilion bench at lunch, scattering from Kapil
 if(t>=7.8&&t<10.55){MATES.forEach((m,i)=>{const fl=smooth(clamp((t-8.1-i*.12)/1.4));const x=-24.5+i*1.7-fl*(5+i*3)*(i<2?1:-1)*0,z=-12.4+(i%2)*.7;trackAt(m,t,[[7.8,-24.5+i*1.9,z,-.1],[10.55,-24.5+i*1.9-(i<2?1:-1)*(4+i)*.6,z-.4*i,-.1+(i<2?-.8:.8)]]);m.setWalk((t-8.1)*1.2,t>8.4?1:0);});}
 else{MATES.forEach(m=>{m.root.visible=false;});}
 if(t>=5.25&&t<7.8&&false){}
 if(t>=25.0&&t<31.5){MATES.forEach((m,i)=>{place(m,-5.2+i*3.1,-2.4+(i%2)*1.1,.12*(i-1.5)*.5);m.root.position.y=.45*Math.abs(Math.sin((t-25)*6+i*1.3));});}
 else if(t<5.25){MATES.forEach((m,i)=>{place(m,-22.5+i*1.9,-9.6,.2);});}
 // crowd behind the rope (visible during the sixes + finale)
 CROWD.forEach((c,i)=>{const [x,z]=crowdSpot(i);place(c,x,z,(i%3-1)*.12);if((t>=12.0&&t<14)||(t>=19&&t<21)||t>=25){c.root.position.y=.5*Math.abs(Math.sin(t*6+i*1.7));}});
 // bat: only while hero is batting at the crease
 const batting=(t>=7.8&&t<8.0)||(t>=10.2&&t<21.5)||(t>=0&&t<0.1);
 bat.visible=(t>=10.0&&t<13.35)||(t>=13.35&&t<21.5);
 if(bat.visible){const sw2=smooth(clamp((t-(T(32)-.85))/.85));const hand=wp(HERO,[.12,1.6,.7]);bat.position.copy(hand);
  const back=-.45-.4*smooth(clamp((t-(T(32)-1.4))/.5));bat.rotation.order='YXZ';
  if(t<T(32)+.3){bat.rotation.set(back*(1-sw2)+(-1.4)*sw2,-.2+1.7*sw2,0);}else{const rest=smooth(clamp((t-T(32)-.3)/.8));bat.rotation.set(-1.4*(1-rest)-.15*rest,1.5*(1-rest)+.1*rest,0);}
  const g0=bat.localToWorld(V(0,.5,0)),g1=bat.localToWorld(V(0,.25,0));HERO.grip[0]=g1;HERO.grip[1]=g0;}
 // ball, SIX board
 const inFlight=t>=HITT&&t<HITT+1.6;ball.visible=inFlight;if(inFlight)ball.position.copy(ballAt(t));
 sixBoard.g.visible=t>=HITT+1.35&&t<13.35;if(sixBoard.g.visible){const k=smooth(clamp((t-HITT-1.35)/.18));sixBoard.g.position.set(14,9+.5*Math.sin(f*.3),-30);sixBoard.g.scale.setScalar(.6+.6*k);sixBoard.g.rotation.y=-.3;}
 // trophy for the finale
 trophy.visible=t>=T(80)-.2&&t<31.5;if(trophy.visible){const k=smooth(clamp((t-T(81)+.15)/.8));trophy.position.set(.5,0,0);const h=wp(HERO,[.2,2.35+.7*k,.55]);trophy.position.copy(h).add(V(0,-.9,0));trophy.rotation.y=f*.03;if(t>=T(80)-.2){HERO.grip[0]=h.clone().add(V(-.35,0,0));HERO.grip[1]=h.clone().add(V(.35,0,0));}}
 // camera tripod at the press platform: red LED never on
 (TRI.led.material as THREE.MeshBasicMaterial).color.set('#333');
}
function place(b:Bean,x:number,z:number,ry:number,s=1){b.root.visible=true;b.root.position.set(x,0,z);b.root.rotation.y=ry;b.root.scale.setScalar(s);}
// ================= frame =================
function renderWorld(f:number,draw=true){
 const loc=locOf(f);look(loc===1?LL:L0);sky.apply();scene.background=null;
 const sh=(key.shadow.camera as THREE.OrthographicCamera);const big=loc===1?24:34;if(sh.right!==big){Object.assign(sh,{left:-big,right:big,top:big,bottom:-big});sh.updateProjectionMatrix();}
 key.target.position.set(loc===1?LX:0,0,loc===1?0:-4);
 worldFrame(f);
 let c:Cam;
 if(f>=S(OTHER)&&f<S(25.0)){const a=S(OTHER),b=S(25.0),k=ease.drift(clamp((f-a)/(b-a)));c=cam(lerp3([LX-8,2.2,14],[LX-3,2.8,11.5],k),lerp3([LX-1.2,2.4,6],[LX-.4,3.4,2.5],k),64-4*k,1.8);}
 else c=journey(MOVES,f,0);
 applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;
 dome.mesh.position.copy(camera.position);dome.sun.position.copy(camera.position).addScaledVector(SD,215);
 fxStump.update(f);fxHit.update(f);fxWin.update(f);
 for(const b of BEANS)if(b.root.visible)b.setFrame(f);
 scene.updateMatrixWorld(true);Ty.heads[f]=headBoxes(BEANS.filter(b=>b.root.visible),camera,W,H,V);if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
for(let f=0;f<END;f+=1)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
await librarySettled();warmLibrary(renderer,scene,camera);
const cutAll=[...cutFrames.slice(0,10),S(OTHER),...cutFrames.slice(10)].sort((a,b)=>a-b);
ready({fps:30,totalFrames:END,duration:END/30,shots:cutAll.map((a,i)=>({id:i+1,a,b:cutAll[i+1]??END,words:[]})),cutFrames:cutAll,dissolveAt:[],width:W,height:H},renderFrame);
}
main().catch(e=>console.error(e&&e.stack||e));
