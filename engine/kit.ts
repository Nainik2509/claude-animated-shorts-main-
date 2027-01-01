import * as THREE from 'three';
import {EffectComposer,RenderPass,EffectPass,ToneMappingEffect,ToneMappingMode,BloomEffect} from 'postprocessing';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {LensBlur} from './lensblur';
import {GradeEffect} from './grade';
import {InkPass} from './ink';
import {CEL} from './character';
import {paint} from './world';
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
export const smooth=(x:number)=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10);};
export const rnd=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
export const pop=(t:number)=>{t=clamp(t);return t<.6?t/.6*1.14:1.14-.14*(t-.6)/.4;};
export const NO=3;
export type StageOpts={grade?:any,bloom?:number,ink?:any};
export function stage(so:StageOpts={}){
 const q=new URLSearchParams(location.search),W=Number(q.get('w')||540),H=Math.round(W*16/9);
 const renderer=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 renderer.setSize(W,H);renderer.setPixelRatio(1);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(36,W/H,.15,320);
 const pm=new THREE.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.04).texture;
 const hemi=new THREE.HemisphereLight('#fff','#888',1);scene.add(hemi);
 const key=new THREE.DirectionalLight('#fff',1);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:60});key.shadow.camera.layers.enable(NO);key.shadow.bias=-.0003;key.shadow.normalBias=.015;key.shadow.radius=5;scene.add(key,key.target);
 const rim=new THREE.DirectionalLight('#fff',.5);rim.position.set(-4,5,-10);scene.add(rim);
 const composer=new EffectComposer(renderer,{multisampling:4,frameBufferType:THREE.HalfFloatType});composer.addPass(new RenderPass(scene,camera));
 composer.addPass(new InkPass(scene,camera,{color:'#17101f',widthNear:5.2,widthFar:3,distNear:6,distFar:36,creaseScale:.75,...so.ink}));
 const lens=new LensBlur({maxCoC:24,nearScale:1.2});composer.addPass(new EffectPass(camera,lens.pre));composer.addPass(new EffectPass(camera,lens.main));
 composer.addPass(new EffectPass(camera,new BloomEffect({intensity:so.bloom??.6,luminanceThreshold:2.1,luminanceSmoothing:.2,mipmapBlur:true,levels:6,radius:.6}),new ToneMappingEffect({mode:ToneMappingMode.NEUTRAL}),new GradeEffect(so.grade??{ky:[.07,.125,.25,.52,.8,.93,1],sat:[.82,.92,.95],tintS:[.024,.034],tintM:[.006,0],tintH:[.012,0],vig:[.16,.44]},1)));composer.setSize(W,H);
 const c1=new THREE.Color(),c2=new THREE.Color();
 const look=(a:any,b=a,t=0)=>{const mix=(x:string,y:string,o:THREE.Color)=>o.copy(c1.set(x)).lerp(c2.set(y),t);mix(a.h[0],b.h[0],hemi.color);mix(a.h[1],b.h[1],hemi.groundColor);hemi.intensity=a.hi+(b.hi-a.hi)*t;mix(a.k,b.k,key.color);key.intensity=a.ki+(b.ki-a.ki)*t;key.position.set(a.kp[0],a.kp[1],a.kp[2]);key.target.position.set(a.kp[3]||0,0,a.kp[4]||0);mix(a.r,b.r,rim.color);rim.intensity=a.ri+(b.ri-a.ri)*t;scene.environmentIntensity=a.env+(b.env-a.env)*t;scene.background=new THREE.Color(a.bg);
  mix(a.lit,b.lit,CEL.uLit.value);mix(a.shade,b.shade,CEL.uShade.value);mix(a.rimc,b.rimc,CEL.uRim.value);CEL.uL.value.set(...(a.dir as [number,number,number])).normalize();};
 return {q,W,H,renderer,scene,camera,composer,lens,hemi,key,rim,look};
}
export type K=[number,number[],number[],number,number,number];
export const glide=(ks:K[],f:number,push=.006)=>{const a=ks[0];const pos=V(...a[1] as [number,number,number]),lk=V(...a[2] as [number,number,number]);let fov=a[3],dof=a[4];for(const k of ks){if(f<k[0])break;const t=smooth((f-k[0])/k[5]);pos.lerp(V(...k[1] as [number,number,number]),t);lk.lerp(V(...k[2] as [number,number,number]),t);fov+=(k[3]-fov)*t;dof+=(k[4]-dof)*t;}pos.addScaledVector(lk.clone().sub(pos).normalize(),(f-a[0])*push);return {pos,look:lk,fov,dof,roll:0};};
export const kick=(c:any,f:number,hits:number[][])=>{for(const [a,s] of hits){const d=f-a;if(d>=0&&d<7)c.look.y+=(d%2?-1:1)*s*(1-d/7);}return c;};
export function halos(group:THREE.Object3D){const tex=paint(256,256,c=>{const d=c.createImageData(256,256);for(let y=0;y<256;y++)for(let x=0;x<256;x++){const r=Math.hypot(x-128,y-128)/128,a=Math.exp(-Math.pow(r/.5,2));const i=(y*256+x)*4;d.data[i]=d.data[i+1]=d.data[i+2]=255;d.data[i+3]=r<1?a*255:0;}c.putImageData(d,0,0);});
 return (x:number,y:number,z:number,r:number,color:string,o=.38,sx=1)=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,color,transparent:true,opacity:o,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));s.scale.set(r*2*sx,r*2,1);s.position.set(x,y,z);s.layers.set(NO);group.add(s);return s;};}
// Subtitles: Montserrat Bold, 1-3 words, centred at 70.5% height, hard swap on the word.
export function makeCaptions(shots:any[]){const W:{t:string,a:number,e:number}[]=shots.flatMap(s=>s.words.map((w:any)=>({t:w.text,a:Math.round(w.start*30),e:Math.round(w.end*30)})));const out:{t:string,a:number,e:number}[]=[];let cur:typeof W=[];const push=()=>{if(cur.length)out.push({t:cur.map(x=>x.t).join(' '),a:cur[0].a,e:cur[cur.length-1].e});cur=[];};
 for(const w of W){if(cur.length){const txt=cur.map(x=>x.t).join(' '),p=cur[cur.length-1].t;if(/[.,?!]$/.test(p)||cur.length>=3||txt.length+1+w.t.length>13||(p.length>3&&w.t.length>3))push();}cur.push(w);}push();return out;}
export function drawCaption(c:CanvasRenderingContext2D,caps:any[],f:number,W:number,H:number){let cur=null,i=0;for(const k of caps){if(k.a<=f){cur=k;i++;}else break;}if(!cur)return;const next=caps[i];if(f>cur.e+(next?Math.min(14,next.a-cur.e):10))return;const em=W*.0629;c.save();c.font=`700 ${em}px Montserrat`;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.miterLimit=2;const x=W/2,y=H*.705;c.shadowColor='rgba(0,0,0,.65)';c.shadowBlur=em*.2;c.shadowOffsetY=em*.05;c.strokeStyle='#000';c.lineWidth=em*.19;c.strokeText(cur.t,x,y);c.shadowColor='transparent';c.fillStyle='#fff';c.fillText(cur.t,x,y);c.restore();}
export const ready=(info:any,renderFrame:any)=>{(window as any).renderFrame=renderFrame;(window as any).filmInfo=info;new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>{(document as any).fonts.add(x);(window as any).ready=true;});};
