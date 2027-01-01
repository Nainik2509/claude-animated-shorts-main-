import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from '../../engine/kit';
import {Bean,v5,type CastOptions,CEL} from '../../engine/character';
import {POSES} from '../../engine/poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from '../../engine/camera';
import {makeType,headBoxes} from '../../engine/type';
import {brandShirt,brandSign} from '../../engine/brand';
import * as PR from '../../engine/tprops';
import * as P3 from './props3';
import {sparks} from '../../engine/fx';
import words0 from './audio/words-tight.json';
// "Every Indian Note Is Issued by the RBI. Except One" Doodle Story Tales short. Every value is a pure function of the frame number f.
// ORIGINAL generic cartoon notes, coin, bank building, press, scale and wallet. No emblem, portrait, rupee-note design, RBI logo or Ashoka emblem:
// words on boards only. Each location is its own set at x = 0, 100, ... 700 (A hand/fan, B signatures, C bank, D coinage, E 1917, F press, G scale, H wallet).
const F=(s:number)=>Math.round(s*30);
const PUNCT:Record<number,string>={7:'.',9:'.',14:'.',19:'.',24:',',31:'.',42:'.',53:'.',59:',',64:',',67:'.',73:',',77:',',85:'.',91:'.',103:'.',110:'.',123:'.',134:'.'};
// spoken years/prices become digits in the captions (the narration says them in words): [words merged, caption text]
const MERGE:Record<number,[number,string]>={58:[2,'1917'],71:[3,'1926'],76:[2,'1940'],88:[2,'2015'],100:[3,'1.14'],108:[2,'78']};
const words:{text:string,start:number,end:number}[]=[];{const w0=words0 as any[];for(let i=0;i<w0.length;i++){const m=MERGE[i];const last=i+(m?m[0]:1)-1;words.push({text:(m?m[1]:w0[i].text)+(PUNCT[last]||''),start:w0[i].start,end:w0[last].end});i=last;}}
const T=(i:number)=>Math.round(((words0 as any)[i].start as number)*30)/30;   // frame-exact, so scene switches land with the cuts
const TE=(i:number)=>Math.round(((words0 as any)[i].end as number)*30)/30;
const END=F(TE(134)+1.05);
const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1',COVER=Q.get('cover')==='1';
const win=(t:number,a:number,b:number)=>t>=a&&t<b;
const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
const lerp=(a:number,b:number,k:number)=>a+(b-a)*k;
const lerp3=(a:P,b:P,k:number):P=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const {std,bx,noInk,flat,rbx,label,label2,redrawLabel}=P3;
// ---- line / beat times (word index in words-tight.json)
const T_EXC=T(8),L2=T(10),L2B=T(15),NOGOV=T(17),SIGW=T(19),L3=T(20),L3B=T(26),GOVT=T(27),L4=T(32),RBI4=T(36),L4B=T(37),SOLE=T(38),ISSUE=T(41),L5=T(43),AS=T(51),COIN=T(53),
 L6=T(54),Y17=T(58),L6B=T(60),WWI=T(62),SAVEM=T(66),L7=T(68),STP1=T(69),Y26=T(71),L7B=T(74),Y40=T(76),L7C=T(78),STP2=T(79),Y90=T(83),L8=T(86),Y15=T(89),
 L9=T(92),RTI=T(93),COSTW=T(97),ONER=T(100),L9B=T(104),SEV=T(108),L10=T(111),L11=T(124),NAMEW=T(129);
const OX={A:0,B:100,C:200,D:300,E:400,F:500,G:600,H:700};
const HOSTSUIT='#2f63e6';

async function main(){
await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.2,1.1],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.4]},bloom:.45});
camera.far=300;camera.updateProjectionMatrix();
const LB={h:['#fff1dc','#7a8ad0'] as [string,string],hi:1.1,k:'#ffe6bf',ki:2.5,kp:[-6,12,12,0,0] as number[],r:'#a9d0ff',ri:.7,env:.8,bg:'#0b1d44',lit:'#fff6e8',shade:'#9f96d8',rimc:'#ffd9b0',dir:[.3,.6,.7]};
const SETS={
 A:P3.mkSet({sky:['#06143a','#12408a','#18a6b8'],floor:'#0f2a5a',floor2:'rgba(255,210,63,.28)',stripe:'#7fd8ff',noFloor:true}),
 B:P3.mkSet({sky:['#0a3a46','#0f7a80','#ffae45'],floor:'#10545c',floor2:'rgba(255,210,63,.25)',stripe:'#ffffff'}),
 C:P3.mkSet({sky:['#142a6b','#3a7fd0','#ffbf72'],floor:'#f0d9aa',floor2:'rgba(180,120,40,.35)',stripe:'#ffffff'}),
 D:P3.mkSet({sky:['#1a1550','#2a4fb0','#22c0c4'],floor:'#1b2a6a',floor2:'rgba(255,210,63,.3)',stripe:'#9ad0ff'}),
 E:P3.mkSet({sky:['#3a1f10','#b8601a','#ffd27a'],floor:'#34527e',floor2:'rgba(255,230,160,.28)',stripe:'#fff0c0'}),
 F:P3.mkSet({sky:['#0a3550','#14869a','#f7a53a'],floor:'#d4661a',floor2:'rgba(255,240,200,.28)',stripe:'#ffffff'}),
 G:P3.mkSet({sky:['#10163f','#243a99','#46bfd8'],floor:'#182a6a',floor2:'rgba(255,210,63,.3)',stripe:'#9ad0ff'}),
 H:P3.mkSet({sky:['#8a3a12','#ff8a3a','#ffd9a0'],floor:'#2b4fb8',floor2:'rgba(255,255,255,.25)',stripe:'#fff0c0'}),
};
const SC=scene;
(Object.keys(SETS) as (keyof typeof SETS)[]).forEach(k=>{SETS[k].g.position.x=OX[k];SC.add(SETS[k].g);});
const at=(k:keyof typeof OX,x:number,y:number,z:number):P=>[OX[k]+x,y,z];
// ================= A: the hand and the fan =================
const FAN=new THREE.Group();FAN.position.set(OX.A,2.2,0);SC.add(FAN);
const HAND=P3.mitten();HAND.scale.setScalar(.78);HAND.position.set(0,-.35,0);FAN.add(HAND);
const FNOTES=[
 {o:{bg:['#ff9a3c','#d9621c'] as [string,string],acc:'#ffe27a',num:'500',top:'RBI',word:'FIVE HUNDRED',sig:'GOVERNOR',seed:11},a:-.78,z:.02},
 {o:{bg:['#ffd23f','#e0a000'] as [string,string],acc:'#7a4a00',num:'200',top:'RBI',word:'TWO HUNDRED',sig:'GOVERNOR',seed:12},a:-.39,z:.07},
 {o:{bg:['#8f8aff','#5a55d0'] as [string,string],acc:'#ffe27a',num:'100',top:'RBI',word:'ONE HUNDRED',sig:'GOVERNOR',seed:13},a:.39,z:.07},
 {o:{bg:['#2fc4c0','#1a8c90'] as [string,string],acc:'#ffe27a',num:'50',top:'RBI',word:'FIFTY',sig:'GOVERNOR',seed:14},a:.78,z:.02},
].map(d=>{const n=P3.mkNote({...d.o,glow:1.05});const piv=new THREE.Group();n.g.position.y=P3.NH/2+.15;piv.add(n.g);piv.rotation.z=-d.a;piv.position.z=d.z;FAN.add(piv);return {piv,n,a:d.a};});
const GLOWNOTE=P3.mkNote({bg:['#fff0a0','#ffbe1a'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'FIN. SECRETARY',seed:21,glow:1.18});
{const gl=GLOWNOTE.g;gl.scale.setScalar(1);SC.add(gl);}
const HALO=P3.halo(7.5,5.6,'#ffc83a',3.2);SC.add(HALO);
// signature highlight frame on the glowing note (A2/A3)
const SIGFR=new THREE.Group();{const w=1.3,h=.4;const m=P3.flat('#ff2a1a',2.2);for(const [x,y,ww,hh] of [[0,h/2,w,.045],[0,-h/2,w,.045],[-w/2,0,.045,h],[w/2,0,.045,h]] as number[][]){const p=noInk(new THREE.Mesh(new THREE.PlaneGeometry(ww,hh),m));p.position.set(x,y,0);SIGFR.add(p);}SC.add(SIGFR);}
const NOGOVB=label('NO GOVERNOR','#c0392b',3.5,.8);SC.add(NOGOVB.g);
const GOVQ=label('GOVERNOR?','#a86a00',3.2,.75);SC.add(GOVQ.g);
// ================= B: two signatures compared =================
const NOTEG=P3.mkNote({bg:['#8f8aff','#5a55d0'],acc:'#ffe27a',num:'100',top:'RBI',word:'ONE HUNDRED',sig:'GOVERNOR',seed:13,glow:1.1});
const NOTEF=P3.mkNote({bg:['#fff0a0','#ffbe1a'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'FIN. SECRETARY',seed:21,glow:1.18});
SC.add(NOTEG.g,NOTEF.g);
const HALOB=P3.halo(5.4,4.2,'#ffc83a',3.0);SC.add(HALOB);
const LB_GOV=label('GOVERNOR','#1c4f8a',2.3,.55);SC.add(LB_GOV.g);
const LB_FS=label('FINANCE SECRETARY','#a84a00',2.9,.55);SC.add(LB_FS.g);
const STAMP=label2('GOVERNMENT','OF INDIA','#b8000c',3.0,1.1,'#ffffff','#ffe27a');SC.add(STAMP.g);
const RING=noInk(new THREE.Mesh(new THREE.RingGeometry(1.0,1.22,40),P3.flat('#ffe27a',2.0)));SC.add(RING);
// ================= C: the generic bank =================
const BANK=P3.mkBank();BANK.g.position.set(OX.C,0,0);SC.add(BANK.g);
const SOLEB=label2('SOLE RIGHT','TO ISSUE NOTES','#0e2a52',4.2,1.5,'#ffd23f','#ffffff');SC.add(SOLEB.g);
const FLY=Array.from({length:9},(_,i)=>{const n=P3.mkNote({bg:i%2?['#ff9a3c','#d9621c']:['#2fc4c0','#1a8c90'],acc:'#ffe27a',num:i%2?'500':'50',top:'RBI',word:i%2?'FIVE HUNDRED':'FIFTY',sig:null,glow:1.05});n.g.scale.setScalar(.5);n.g.visible=false;SC.add(n.g);return n.g;});
// ================= D: Coinage Act, note to coin =================
const BOOK=P3.mkBook();BOOK.position.set(OX.D-1.7,2.7,0);BOOK.rotation.y=.25;SC.add(BOOK);
const PED=new THREE.Group();SC.add(PED);P3.cyl(1.6,2.0,.9,std('#e8dcc4',.6),OX.D-1.7,.45,0,PED,32);
const DNOTE=P3.mkNote({bg:['#fff0a0','#ffbe1a'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'',seed:21,glow:1.18});SC.add(DNOTE.g);
const DCOIN=P3.mkCoin(1.5,'1');SC.add(DCOIN);
const HALOD=P3.halo(6,6,'#ffc83a',3.0);SC.add(HALOD);
const ACTB=label('COINAGE ACT','#1c4f8a',3.6,.7);SC.add(ACTB.g);const COINB=label('= A COIN','#c0392b',2.7,.8);SC.add(COINB.g);
const FLASHD=noInk(new THREE.Mesh(new THREE.RingGeometry(.9,1.15,48),P3.flat('#fff3b0',2.4)));SC.add(FLASHD);
// ================= E: 1917 =================
const YR17=P3.label2('1917','WORLD WAR I','#7a3a10',3.6,1.7,'#ffd23f','#ffffff');SC.add(YR17.g);
const SAVEMB=label('SAVE METAL','#1c4f8a',3.5,.75);SC.add(SAVEMB.g);
const INGOTS=[0,1,2,3].map(i=>{const g=P3.mkIngot();g.position.set(OX.E-1.6+(i%2)*1.5,(i>>1)*.8+.05,0.3);g.scale.setScalar(.9);SC.add(g);return g;});
const COINS=[0,1,2].map(i=>{const c=P3.mkCoin(.7,'1');c.position.set(OX.E+1.9,.3+i*.2,.8);c.rotation.x=0;c.rotation.x=-Math.PI/2+.2;SC.add(c);return c;});
const ENOTE=P3.mkNote({bg:['#fff0a0','#ffbe1a'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'',seed:21,glow:1.15});SC.add(ENOTE.g);
const TIMEL=new THREE.Group();SC.add(TIMEL);{const bar=rbx(34,.3,1.4,.1,std('#fff0c0',.6),OX.E,.15,2.6,TIMEL);void bar;for(let i=-6;i<=6;i++)rbx(.2,.9,.5,.05,std(i===0?'#ff8a1f':'#ffe9b0',.6),OX.E+i*2.6,.55,2.6,TIMEL);}
const WWIB=label('WWI','#c0392b',2.0,.8);SC.add(WWIB.g);
// ================= F: the printing press =================
const PRESS=P3.mkPress();PRESS.g.position.set(OX.F-.4,0,0);PRESS.g.rotation.y=-Math.PI/2;SC.add(PRESS.g);
const BRAND_P=brandSign({w:7.6,h:1.45,style:'banner',bg:'#ffd23f',glow:1.05});BRAND_P.position.set(OX.F,11.4,-6.0);SC.add(BRAND_P);
for(const s of [-1,1])rbx(.3,11.0,.3,.08,std('#394466',.5),OX.F+s*3.9,5.5,-6.1,SC);
const YB=label2('1926','STOPPED','#c0392b',3.2,1.4);SC.add(YB.g);let ybState='';
const CONF=Array.from({length:70},(_,i)=>{const m=noInk(new THREE.Mesh(new THREE.PlaneGeometry(.22,.34),P3.flat(['#ffd23f','#ff8a1f','#2fc4c0','#ffffff','#8f8aff'][i%5],1.2)));m.visible=false;SC.add(m);return m;});
// ================= G: the scale =================
const SCALE=P3.mkScale();SCALE.g.position.set(OX.G,0,0);SC.add(SCALE.g);
const COSTBLK=new THREE.Group();SC.add(COSTBLK);rbx(1.7,1.2,1.2,.2,std('#c0392b',.5,0,.15),0,.6,0,COSTBLK);
const VNOTE=P3.mkNote({bg:['#fff0a0','#ffbe1a'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'',seed:21,w:1.9,h:1.3,glow:1.15});VNOTE.g.rotation.x=-Math.PI/2+.15;SC.add(VNOTE.g);
const GL=label('COST 1.14','#c0392b',2.5,.8);SC.add(GL.g);const GR=label('VALUE 1.00','#1c7a3e',2.5,.8);SC.add(GR.g);
const RTIB=label2('RTI REPLY','2015','#1c4f8a',3.1,1.2);SC.add(RTIB.g);const LATB=label2('A LATER','REPLY','#1c7a3e',2.8,1.2);SC.add(LATB.g);
// ================= H: host, wallet, poster =================
const HOST=new Bean(v5({name:'host',suit:HOSTSUIT,paint:brandShirt(undefined,HOSTSUIT,{scale:1.35,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3} as CastOptions));SC.add(HOST.root);HOST.noBlinkUntil=0;
const OP=new Bean(v5({name:'op',suit:'#ff8a1f',hair:'crop',hairColor:'#1a1010',headwear:'cap',seed:9} as CastOptions));SC.add(OP.root);OP.noBlinkUntil=0;
const WALLET=P3.mkWallet();SC.add(WALLET);
const HNOTE=P3.mkNote({bg:['#fff0a0','#ffbe1a'],acc:'#b8000c',num:'1',top:'GOVT',word:'ONE RUPEE',sig:'FIN. SECRETARY',seed:21,glow:1.18});SC.add(HNOTE.g);
const HALOH=P3.halo(5.2,4.0,'#ffc83a',3.0);SC.add(HALOH);
const BRAND_H=brandSign({w:5.4,h:1.15,style:'banner',bg:'#ffd23f',glow:1.05});BRAND_H.position.set(OX.H+.2,7.4,-2.6);SC.add(BRAND_H);
const SAVEB=label('SAVE','#1c7a3e',2.4,.85);SC.add(SAVEB.g);const SIGNB=label('GOVT SIGNS IT','#c0392b',3.3,.75);SC.add(SIGNB.g);const WHOB=label('WHOSE NAME?','#1c4f8a',3.4,.75);SC.add(WHOB.g);
// ---- beans' keys
const ST=POSES.stand.pose;
{const K=(b:Bean,t:number,face:string,pose:Partial<import('../../engine/character').Pose>,d=0)=>{b.say({f:F(t),d:d||undefined,snap:d===0,face,pose} as any);};
 K(HOST,0,'smug',{...ST});
 K(HOST,L3,'smile',{...ST,rh:[.9,1.0,.5],hy:-.25},0);K(HOST,L3B,'beam',{...ST,rh:[.5,.7,.4],lh:[-.5,.5,.4]},8);
 K(HOST,L10,'smug',{...ST,rh:[.5,1.35,.35],hy:-.15},0);K(HOST,SAVEM+1.5,'smug',{...ST,rh:[.5,1.35,.35]},0);
 K(HOST,L11,'smile',{...ST,lh:[-.6,.5,.6],hy:.15},0);K(HOST,L11+.5,'smile',{...ST,lh:[-.55,.55,.72],hy:.15,lean:.1},8);K(HOST,L11+1.4,'beam',{...ST,lh:[-.5,1.3,.45],hy:0},10);
 K(OP,0,'worry',{...ST});K(OP,L7,'shock',{...ST,lh:[-.8,1.2,.4],rh:[.8,1.2,.4]},0);K(OP,STP1+.2,'panic',{...POSES.flinchCover.pose,hipY:1.3},6);
 K(OP,L7B,'idea',{...ST,rh:[.7,.9,.6]},0);K(OP,Y40,'beam',{...POSES.cheer.pose},8);
 K(OP,STP2,'shame',{...POSES.facepalm.pose},6);K(OP,Y90+.2,'grief',{...POSES.shrug.pose},8);
 K(OP,L8,'beam',{...POSES.cheer.pose},8);K(OP,Y15,'grin',{...POSES.jump.pose},5);K(OP,Y15+.5,'beam',{...POSES.cheer.pose},8);
}
const H2HAND=new THREE.Vector3();
{HOST.root.position.set(OX.H+1.0,0,.4);HOST.root.rotation.set(0,-.2,0);HOST.root.scale.setScalar(1.15);HOST.root.visible=true;SC.updateMatrixWorld(true);HOST.setFrame(F(L11+.7));SC.updateMatrixWorld(true);HOST.hands[0].getWorldPosition(H2HAND);}
// ================= CAMERA =================
const cam=(pos:P,lk:P,fov:number,dof=1.5):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
type Spec={a:number,sc:keyof typeof OX,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,e?:(x:number)=>number};
const SHOTS:Spec[]=[
 {a:0,sc:'A',pos:[[.3,3.2,11.4],[0,3.4,9.6]],look:[[0,2.9,0],[0,3.0,0]],fov:[46,44],e:ease.out},                    // hook: hand fans the notes, one glows
 {a:L2,sc:'A',pos:[[0,4.0,11.0],[0,4.0,9.4]],look:[[0,4.1,1.5],[0,4.1,1.5]],fov:[46,44]},                          // pull one out
 {a:L2B,sc:'A',pos:[[.8,3.5,9.2],[.8,3.3,7.2]],look:[[.8,3.55,1.6],[.8,3.4,1.6]],fov:[38,32]},                   // the signature strip
 {a:L3,sc:'B',pos:[[0,3.1,11.6],[0,3.2,10.2]],look:[[0,2.7,0],[0,2.8,0]],fov:[46,44]},                            // two signatures
 {a:L3B,sc:'B',pos:[[1.0,4.5,8.8],[1.0,4.7,6.9]],look:[[1.0,4.6,0],[1.0,4.7,0]],fov:[44,42]},                     // stamp: Government of India
 {a:L4,sc:'C',pos:[[3,1.8,24],[1,4.5,19.5]],look:[[0,5.2,0],[0,6.4,0]],fov:[48,46],e:ease.inOut},                    // the generic bank, crane up
 {a:L4B,sc:'C',pos:[[5.0,3.4,21],[3.0,3.8,18]],look:[[0,4.8,1.8],[0,4.6,1.8]],fov:[48,46]},                     // sole right board
 {a:L5,sc:'D',pos:[[-6.5,3.6,12.5],[-3.6,3.8,11.2]],look:[[-1.7,3.2,0],[-1.2,3.2,0]],fov:[46,44]},                // coinage act book
 {a:AS,sc:'D',pos:[[0,3.2,8.6],[0,3.3,7.3]],look:[[.3,3.2,.5],[.3,3.2,.5]],fov:[44,42]},                           // note turns into a coin
 {a:L6,sc:'E',pos:[[-5.5,3.4,12.5],[-3,3.4,11.0]],look:[[-3.0,2.8,2],[-1.2,2.8,2]],fov:[46,44]},                        // 1917 timeline
 {a:L6B,sc:'E',pos:[[-.6,3.8,12.8],[.5,3.6,11.4]],look:[[-.2,2.0,.5],[.5,2.0,.5]],fov:[46,44]},                      // WWI, save metal
 {a:L7,sc:'F',pos:[[-6.0,5.2,17.0],[-4.8,5.2,15.6]],look:[[0,5.4,-1],[0,5.2,-.5]],fov:[52,50]},                          // press: stops, 1926
 {a:L7B,sc:'F',pos:[[-10.0,5.0,17.5],[-8.4,4.8,15.8]],look:[[0,3.4,1.0],[0,3.3,1.4]],fov:[50,48]},                   // press runs, 1940
 {a:L7C,sc:'F',pos:[[8.5,4.2,15.0],[6.8,4.0,13.2]],look:[[0,3.4,.8],[0,3.2,1.2]],fov:[50,48]},                      // stops again, the 90s
 {a:L8,sc:'F',pos:[[0,3.2,21],[0,6.2,18]],look:[[0,4.6,0],[0,6.0,-.5]],fov:[52,50],e:ease.inOut},               // 2015, back
 {a:L9,sc:'G',pos:[[-1.5,5.2,21.5],[-.8,5.4,19.5]],look:[[0,5.6,0],[0,5.7,0]],fov:[50,48]},                        // scale tips to the cost
 {a:L9B,sc:'G',pos:[[2.4,5.2,21],[1.0,5.4,19.5]],look:[[0,5.6,0],[0,5.7,0]],fov:[50,48]},                         // later reply: tips back
 {a:L10,sc:'H',pos:[[-.4,3.5,12.6],[0,3.6,11.2]],look:[[.2,3.3,0],[.2,3.4,0]],fov:[46,44]},                           // the government signs it itself
 {a:L11,sc:'H',pos:[[2.0,3.2,11.0],[1.0,3.4,9.8]],look:[[.3,2.7,.6],[.3,2.9,.6]],fov:[46,44]},                     // wallet, pull it out, save
];
const CUT=SHOTS.map(s=>s.a);
const MOVES:Move[]=SHOTS.map((s,i)=>{const a=CUT[i],b=i<SHOTS.length-1?CUT[i+1]:END/30;const o=OX[s.sc];const sh=(p:P):P=>[p[0]+o,p[1],p[2]];
 return {a:F(a),b:F(b),blend:0,at(f){const k=(s.e||ease.drift)(clamp((f/30-a)/(b-a)));return cam(lerp3(sh(s.pos[0]),sh(s.pos[1]),k),lerp3(sh(s.look[0]),sh(s.look[1]),k),s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??1.3);}};});
const cutFrames=CUT.map(F);
const sceneAt=(t:number)=>{let i=0;for(let k=0;k<SHOTS.length;k++)if(t>=SHOTS[k].a-1e-6)i=k;return SHOTS[i].sc;};
const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
const FXL:any[]=[];
FXL.push(sparks({at:F(COIN+.02),origin:[OX.D+.3,3.2,1],dir:[0,1,.4],count:90,spread:1.6,speed:[3,10],life:[10,22],color:[6,4,1],gravity:5,seed:5}));
FXL.push(sparks({at:F(GOVT+.05),origin:[OX.B+1.3,4.6,.8],dir:[0,1,.6],count:60,spread:1.4,speed:[3,9],life:[8,18],color:[6,3,.8],gravity:6,seed:8}));
FXL.push(sparks({at:F(Y15),origin:[OX.F+3.5,3.2,2],dir:[0,1,.4],count:80,spread:1.5,speed:[4,11],life:[10,24],color:[6,4,1],gravity:5,seed:11}));
FXL.forEach(f=>SC.add(f.group));
// ================= per-frame world =================
const face=(o:THREE.Object3D)=>o.quaternion.copy(camera.quaternion);
const show=(b:{g:THREE.Group},v:boolean,t:number,t0:number,x:number,y:number,z:number,k=1)=>{b.g.visible=v;if(v){b.g.position.set(x,y,z);b.g.scale.setScalar(k*popS(t,t0));face(b.g);}};
const hp=new THREE.Vector3();
const runSegs:[number,number][]=[[0,STP1],[L7B,STP2],[L8,99]];
const runTime=(t:number)=>runSegs.reduce((a,[s,e])=>a+Math.max(0,Math.min(t,e)-s),0);
const isRun=(t:number)=>runSegs.some(([s,e])=>t>=s&&t<e);
function place(f:number){const t=f/30;const sc=sceneAt(t);
 for(const k of Object.keys(SETS) as (keyof typeof SETS)[])SETS[k].g.visible=k===sc;
 // floating coins drift
 for(const k of Object.keys(SETS) as (keyof typeof SETS)[]){if(k!==sc)continue;SETS[k].floaters.forEach((c,i)=>{c.position.y+=0;c.rotation.y=t*(.6+.2*(i%3))+c.userData.b;c.rotation.x=Math.PI/2+.3*Math.sin(t+c.userData.b);});}
 const vis=(g:THREE.Object3D,k:string)=>{g.visible=sc===k;};[NOGOVB,GOVQ,LB_GOV,LB_FS,SOLEB,ACTB,COINB,YR17,SAVEMB,WWIB,YB,RTIB,LATB,GL,GR,SAVEB,SIGNB,WHOB].forEach(b=>{b.g.visible=false;});
 // ---- A
 vis(FAN,'A');vis(GLOWNOTE.g,'A');vis(HALO,'A');vis(SIGFR,'A');
 if(sc==='A'){
  const sway=.02*Math.sin(t*2.4);FAN.rotation.z=sway;FAN.position.y=2.2-9*smooth((t-L2+.05)/.5);FAN.visible=t<L2;
  FNOTES.forEach((n,i)=>{n.piv.rotation.z=-n.a*(1+.03*Math.sin(t*3+i));});
  const u=smooth((t-T_EXC)/.65);const base:P=[0,2.2+.15+NH_/2+.2,.2],top:P=[0,4.1,1.5];
  const p=lerp3([OX.A+base[0],base[1],base[2]],[OX.A+top[0],top[1],top[2]],u);GLOWNOTE.g.position.set(...p);GLOWNOTE.g.scale.setScalar(lerp(.88,1.45,u));GLOWNOTE.g.rotation.set(0,0,lerp(0,0,u)+.02*Math.sin(t*2));
  HALO.position.set(p[0],p[1]-.1,p[2]-.25);HALO.scale.setScalar(lerp(1,1.35,u)*(1+.05*Math.sin(t*6)));face(HALO);
  show(NOGOVB,win(t,NOGOV,L3),t,NOGOV,OX.A+.8,4.62,1.7,.5);
  const sv=win(t,SIGW,L3)||win(t,L2B+.25,L3);SIGFR.visible=sv;if(sv){SIGFR.position.set(OX.A+.77,4.1-.83,1.58);SIGFR.scale.setScalar(1.45*(1+.04*Math.sin(t*10))*popS(t,Math.min(SIGW,L2B+.25),1.0,.25));face(SIGFR);}
 }
 // ---- B
 vis(NOTEG.g,'B');vis(NOTEF.g,'B');vis(HALOB,'B');vis(STAMP.g,'B');vis(RING,'B');
 if(sc==='B'){
  const close=t>=L3B;const bob=.05*Math.sin(t*2.5);
  NOTEG.g.position.set(OX.B-1.2,4.75+bob,0);NOTEG.g.scale.setScalar(.76);NOTEG.g.rotation.set(0,.08,.06);
  const ff=close?1:1;NOTEF.g.position.set(OX.B+1.2,close?4.8:4.75,0);NOTEF.g.scale.setScalar(close?1.0:.76*ff);NOTEF.g.rotation.set(0,close?0:-.08,close?0:-.05);
  HALOB.position.set(NOTEF.g.position.x,NOTEF.g.position.y,-.3);HALOB.scale.setScalar(close?1.3:.9);face(HALOB);
  show(LB_GOV,!close&&t>=L3+.1,t,L3+.1,OX.B-1.2,5.95,.2,.82);show(LB_FS,!close&&t>=T(21),t,T(21),OX.B+1.2,5.95,.2,.82);
  // stamp slams onto the note at "Government"
  const sk=t>=GOVT-.05&&t<L4;STAMP.g.visible=sk;if(sk){const d=t-GOVT;const sc2=d<0?1.6:d<.14?lerp(1.7,1,smooth(d/.14)):1+.02*Math.sin(d*12);STAMP.g.position.set(OX.B+1.0,4.0,.4);STAMP.g.scale.setScalar(.62*sc2*(d<.14?1:1));STAMP.g.rotation.set(0,0,-.12);}
  RING.visible=sk&&t>=GOVT+.12;RING.position.set(OX.B+1.0,4.0,.45);RING.rotation.set(0,0,0);RING.scale.setScalar(1.0+smooth((t-GOVT-.1)/.5)*1.2);(RING.material as THREE.MeshBasicMaterial).opacity=1;
 }
 // ---- C
 vis(BANK.g,'C');FLY.forEach(n=>{if(sc!=='C')n.visible=false;});
 if(sc==='C'){
  const pl=1+.9*Math.max(0,Math.sin((t-RBI4)*8))*(win(t,RBI4,RBI4+.6)?1:0);BANK.plaque.g.scale.setScalar(pl);
  show(SOLEB,t>=SOLE-.05,t,SOLE,OX.C,5.6,3.4,.95);
  FLY.forEach((n,i)=>{const s=t-(ISSUE+.05*i+(i%3)*.08);const v=s>=0&&s<1.5;n.visible=v;if(!v)return;const d=(i%2?1:-1)*(.8+.3*(i%3)),sp=3.0+(i%4)*.6;n.position.set(OX.C+d*s*sp*.7,3.6+4.2*s-3.2*s*s,1.4+s*sp*.9);n.rotation.set(s*3+i,s*4,s*2+i);n.scale.setScalar(.5);});
 }
 // ---- D
 vis(BOOK,'D');vis(PED,'D');vis(DNOTE.g,'D');vis(DCOIN,'D');vis(HALOD,'D');vis(FLASHD,'D');
 if(sc==='D'){
  const nk=smooth((t-T(49)+.2)/.6);DNOTE.g.visible=t<COIN+.05;DCOIN.visible=t>=COIN-.02;
  DNOTE.g.position.set(OX.D+lerp(-.3,.1,nk),lerp(4.0,3.2,nk)+.1*Math.sin(t*3),lerp(.5,1.0,nk));DNOTE.g.scale.setScalar(1.0);
  const sq=1-smooth((t-(AS-.02))/(COIN-AS+.02));DNOTE.g.scale.x=Math.max(.001,sq);DNOTE.g.rotation.y=(1-sq)*Math.PI*.5;
  const cu=popS(t,COIN,1.0,.35);DCOIN.position.set(OX.D+.3,3.2,1.0);DCOIN.scale.setScalar(cu*1.0);DCOIN.rotation.set(0,t*3.5,0);
  HALOD.position.set(OX.D+.3,3.2,.5);face(HALOD);HALOD.scale.setScalar(t>=COIN?1+.08*Math.sin(t*9):.7);
  show(ACTB,t>=L5+.05&&t<AS,t,L5+.05,OX.D-1.5,5.6,.8,.95);show(COINB,t>=COIN+.05,t,COIN+.05,OX.D+.3,5.3,1.2,.95);
  FLASHD.visible=t>=COIN&&t<COIN+.5;FLASHD.position.set(OX.D+.3,3.2,1.2);face(FLASHD);FLASHD.scale.setScalar(1+smooth((t-COIN)/.5)*3);
 }
 // ---- E
 INGOTS.forEach(g=>vis(g,'E'));COINS.forEach(g=>vis(g,'E'));vis(ENOTE.g,'E');vis(TIMEL,'E');
 if(sc==='E'){
  const ne=smooth((t-(L6+.35))/.5);ENOTE.g.visible=ne>0;const mv=smooth((t-SAVEM)/.6);
  ENOTE.g.position.set(t<L6B?OX.E-4.2+ne*2.0:lerp(OX.E-.1,OX.E+1.8,mv),2.5+.12*Math.sin(t*3),t<L6B?2.2:1.7);ENOTE.g.rotation.set(0,.1,0);ENOTE.g.scale.setScalar(Math.max(.001,ne)*1.05);
  show(YR17,t>=Y17-.05&&t<L6B,t,Y17,OX.E-1.9,5.0,1.6,.9);
  show(WWIB,t>=WWI,t,WWI,OX.E-.6,4.7,1.2,.8);show(SAVEMB,t>=SAVEM-.05,t,SAVEM,OX.E+1.3,4.7,1.6,.78);
  INGOTS.forEach((g,i)=>{g.visible=t>=L6B-.1;g.scale.setScalar(.9*popS(t,L6B+i*.1,1.0,.25));g.rotation.y=.3*Math.sin(t*2+i);});
  const cs=1-smooth((t-SAVEM)/.45);COINS.forEach((c,i)=>{c.visible=t>=L6B&&cs>.01;c.scale.setScalar(Math.max(.001,cs));});
 }
 // ---- F
 vis(PRESS.g,'F');vis(BRAND_P,'F');CONF.forEach(c=>{if(sc!=='F')c.visible=false;});
 if(sc==='F'){
  const run=isRun(t),rt=runTime(t);PRESS.rolls.forEach((r,i)=>{r.rotation.y=(i?-1:1)*rt*7;});
  (PRESS.lampMat.color as THREE.Color).set(run?'#22d65a':'#ff2a1a').multiplyScalar(2.4);
  PRESS.lever.rotation.z=run?-.5:.4;
  PRESS.bn.forEach((n,i)=>{const ph=((rt*.55+i/PRESS.bn.length)%1+1)%1;const x=P3.BELT_X0+.3+ph*(P3.BELT_X1-P3.BELT_X0-.6);n.position.set(x,1.82,0);n.visible=true;n.scale.setScalar(Math.min(1,ph*8));});
  const want=win(t,Y26,L7B)?'26':win(t,Y40,L7C)?'40':win(t,Y90,L8)?'90':t>=Y15?'15':'';
  if(want&&want!==ybState){ybState=want;const d={'26':['1926','STOPPED','#c0392b'],'40':['1940','RESUMED','#1c7a3e'],'90':['THE 90s','TOO COSTLY','#c0392b'],'15':['2015','BACK!','#1c7a3e']}[want]!;
   YB.redraw((c,W_,H_)=>{PR.frameDraw(d[2],'#ffd23f')(c,W_,H_);PR.fitText(c,d[0],W_/2,H_*.33,W_*.88,H_*.38,'#ffffff','#14101c',900,.09);PR.fitText(c,d[1],W_/2,H_*.72,W_*.88,H_*.34,'#ffd23f','#14101c',900,.09);});}
  show(YB,!!want,t,win(t,Y26,L7B)?Y26:win(t,Y40,L7C)?Y40:win(t,Y90,L8)?Y90:Y15,OX.F+.3,8.0,1.4,1.0);
  // confetti
  CONF.forEach((c,i)=>{const s=t-(Y15-.4+rnd(i)*.4);const v=s>=0&&s<2.2;c.visible=v;if(!v)return;const vx=(rnd(i+3)-.5)*9,vy=6+rnd(i+5)*6;c.position.set(OX.F+1.0+vx*s*.6,5.0+vy*s-6.5*s*s,1+rnd(i+7)*3);c.rotation.set(s*5+i,s*4+i,s*6);});
  // operator
  OP.root.visible=true;OP.root.position.set(OX.F+3.4,0,3.2);OP.root.rotation.set(0,-.25,0);
 }else OP.root.visible=false;
 // ---- G
 vis(SCALE.g,'G');vis(COSTBLK,'G');vis(VNOTE.g,'G');
 if(sc==='G'){
  const t1=t-(ONER+.1),t2=t-(SEV-.15);
  const damp=(s:number)=>s<0?0:1-Math.exp(-4.2*s)*Math.cos(s*7.5);
  let ang=.0;
  if(t<COSTW)ang=0;else if(t<SEV-.15){ang=.0+.30*damp(t-COSTW);}else{ang=lerp(.30,-.17,damp(t2));}
  SCALE.beam.rotation.z=ang;const bl=V(OX.G-2.9*Math.cos(ang),6.1-2.9*Math.sin(ang),0),br=V(OX.G+2.9*Math.cos(ang),6.1+2.9*Math.sin(ang),0);
  const pl=V(bl.x,bl.y-2.4,0),pr=V(br.x,br.y-2.4,0);SCALE.panL.position.set(pl.x-OX.G,pl.y,0);SCALE.panR.position.set(pr.x-OX.G,pr.y,0);
  {const lc=(a:THREE.Vector3,b:THREE.Vector3)=>[a.clone().sub(V(OX.G,0,0)),b.clone().sub(V(OX.G,0,0))];const ch=(i:number,a:THREE.Vector3,b:THREE.Vector3)=>{const [x,y]=lc(a,b);SCALE.chains[i].set(x,y);};ch(0,bl,pl.clone().add(V(-1.1,.1,0)));ch(1,bl,pl.clone().add(V(1.1,.1,0)));ch(2,br,pr.clone().add(V(-1.1,.1,0)));ch(3,br,pr.clone().add(V(1.1,.1,0)));}
  const drop=smooth((t-COSTW)/.35);COSTBLK.visible=t>=COSTW-.4;const bs=t<SEV-.15?1:lerp(1,.55,smooth(t2/.4));COSTBLK.scale.setScalar(bs);COSTBLK.position.set(pl.x,pl.y+.12+(1-drop)*3.5,0);
  VNOTE.g.visible=true;VNOTE.g.position.set(pr.x,pr.y+.3,0);
  show(RTIB,win(t,RTI,L9B),t,RTI,OX.G+.1,11.8,1.0,.95);show(LATB,t>=L9B,t,L9B+.02,OX.G+.1,11.8,1.0,.95);
  const wantL=t<SEV-.1?'COST 1.14':'COST 0.78';if((GL as any)._t!==wantL){(GL as any)._t=wantL;redrawLabel(GL,wantL,t<SEV-.1?'#c0392b':'#1c7a3e');}
  show(GL,t>=ONER-.05,t,t<SEV-.1?ONER:SEV-.1,OX.G-2.45,9.1,.6,1.3);show(GR,t>=ONER+.35,t,ONER+.35,OX.G+2.45,9.1,.6,1.3);
 }
 // ---- H
 vis(WALLET,'H');vis(HNOTE.g,'H');vis(HALOH,'H');BRAND_H.visible=sc==='H'&&t<L11;
 const hv=(sc==='B'&&t<L3B)||sc==='H';HOST.root.visible=hv;
 if(sc==='B'){HOST.root.position.set(OX.B,0,1.2);HOST.root.rotation.set(0,-.05,0);HOST.root.scale.setScalar(1.15);}
 if(sc==='H'){const wk=t>=L11;HOST.root.position.set(wk?OX.H+1.0:OX.H+.5,0,wk?.4:0);HOST.root.rotation.set(0,wk?-.2:-.12,0);HOST.root.scale.setScalar(1.15);}
 if(sc==='H'){
  const wk=t>=L11;WALLET.visible=true;if(wk){WALLET.position.set(H2HAND.x-.35,H2HAND.y-.7,H2HAND.z-.1);WALLET.rotation.set(-.1,.25,.03);WALLET.scale.setScalar(.42);}else{WALLET.position.set(OX.H-2.0,.85,.2);WALLET.rotation.set(-.1,.45,.06);WALLET.scale.setScalar(.5);}
  HNOTE.g.visible=true;
 }
}
function post(f:number){const t=f/30;const sc=sceneAt(t);
 // host + note placement that follows the hand (after setFrame)
 if(sc==='H'){
  HOST.setFrame(f);HOST.root.updateMatrixWorld(true);
  const wk=t>=L11;
  if(!wk){HOST.hands[1].getWorldPosition(hp);HNOTE.g.position.set(hp.x+.05,hp.y+.8,hp.z+.35);HNOTE.g.scale.setScalar(.8);HNOTE.g.rotation.set(0,-.1,.05);HALOH.position.set(hp.x,hp.y+.95,hp.z-.9);face(HALOH);HALOH.scale.setScalar(.8);HALOH.visible=true;
   show(SIGNB,t>=T(121)-.05,t,T(121),OX.H-.9,4.3,.8,.5);}
  else{HOST.hands[0].getWorldPosition(hp);const k=smooth((t-(L11+.35))/.6);const slot=V(WALLET.position.x+.05,WALLET.position.y+1.05,WALLET.position.z+.35);const hand=hp.clone().add(V(-.5,.55,.2));
   const pos=slot.clone().lerp(hand,k);
   HNOTE.g.position.copy(pos);HNOTE.g.scale.setScalar(lerp(.3,.75,k));HNOTE.g.rotation.set(0,-.1,.05*k);HALOH.position.set(pos.x,pos.y,pos.z-.9);HALOH.visible=k>.15;face(HALOH);HALOH.scale.setScalar(.85*k);
   SIGNB.g.visible=false;}
  show(SAVEB,t>=L11+.55,t,L11+.55,OX.H+.6,5.9,0.4,.9);show(WHOB,t>=NAMEW-.05,t,NAMEW,OX.H+.6,5.9,.6,.8);
  if(!wk){WHOB.g.visible=false;SAVEB.g.visible=false;}
 }else if(HOST.root.visible)HOST.setFrame(f);
 if(OP.root.visible)OP.setFrame(f);
}
function probe(){const res:any[]=[];const cp=camera.position;
 const test=(id:string,o:THREE.Object3D)=>{let vis=o.visible;o.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const box=new THREE.Box3().setFromObject(o);const c=box.getCenter(V());const q=c.clone().project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id,cx:+((q.x+1)/2).toFixed(2),cy:+((1-q.y)/2).toFixed(2),dist:+c.distanceTo(cp).toFixed(1)});};
 test('sign-press',BRAND_P);test('sign-poster',BRAND_H);if(HOST.root.visible)test('shirt',HOST.torso);
 (window as any).contactDiagnostics={brand:res};}
function renderWorld(f:number,draw=true){const t=f/30;
 look({...LB,bg:'#0b1d44'});
 let c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);
 place(f);scene.updateMatrixWorld(true);post(f);FXL.forEach(x=>x.update(f));scene.updateMatrixWorld(true);
 const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
 const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==16){Object.assign(shc,{left:-16,right:16,top:16,bottom:-16,far:80});shc.updateProjectionMatrix();}
 void t;
 Ty.heads[f]=headBoxes([HOST,OP].filter(b=>b.root.visible),camera,W,H,V);probe();if(draw)composer.render(1/30);}
for(let f=0;f<END;f++)Ty.heads[f]=[];
if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
function renderFrame(f:number,format='jpeg'){renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);
 if(!COVER)Ty.tag(out,f,{t0:-12,t1:F(3.4),kicker:'THE ONE EXCEPTION',title:'NOT FROM THE RBI'});
 return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);}
ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
const NH_=P3.NH;
main().catch(e=>console.error(e&&e.stack||e));
