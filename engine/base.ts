import * as THREE from 'three';
import {stage,V,ready,clamp,smooth,pop,rnd} from './kit';
import {Bean,v5,CEL,type CastOptions} from './character';
import {POSES} from './poses';
import {journey,applyCam,ease,type Move,type Cam,type P} from './camera';
import {makeType,headBoxes} from './type';
import {brandShirt,brandSign} from './brand';
import * as PR from './tprops';
// Shared player for the 6 Dec why-films: stage, cameras, captions, host, signs. Every value is a pure function of the frame number.
export {THREE,V,clamp,smooth,pop,rnd,ease,PR,brandSign,POSES};
export const std=PR.std,bx=PR.bx,cyl=PR.cyl;
export const flat=(color:string,opacity=1,k=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(color).multiplyScalar(k),transparent:opacity<1,opacity,depthWrite:opacity>=1,toneMapped:false,side:THREE.DoubleSide});
export const noInk=<O extends THREE.Object3D>(o:O)=>{o.traverse(x=>{x.userData.noInk=true;x.layers.set(3);});return o;};
export const win=(t:number,a:number,b:number)=>t>=a&&t<b;
export const popS=(t:number,t0:number,mx=1.05,d=.3)=>Math.max(.001,Math.min(mx,pop((t-t0+.05)/d)));
export type Spec={a:number,pos:[P,P],look:[P,P],fov:[number,number],dof?:number,bg?:string};
export type Label={g:THREE.Group};
export function label(txt:string,bg:string,w:number,h:number,fg='#ffffff'):Label{const b=PR.board(w,h,(c,W_,H_)=>{PR.frameDraw(bg,'#ffd23f')(c,W_,H_);PR.fitText(c,txt,W_/2,H_/2,W_*.86,H_*.6,fg,'#14101c',900,.09);},{frame:'#2a1a12'});b.g.visible=false;return b;}
export function counter(w:number,h:number,title:string){const draw=(v:string)=>(c:CanvasRenderingContext2D,W_:number,H_:number)=>{c.fillStyle='#10131c';c.fillRect(0,0,W_,H_);c.strokeStyle='#ffd23f';c.lineWidth=H_*.035;c.strokeRect(H_*.04,H_*.04,W_-H_*.08,H_-H_*.08);PR.fitText(c,title,W_/2,H_*.22,W_*.8,H_*.2,'#ffd23f','#050a18',900,.08);PR.fitText(c,v,W_/2,H_*.65,W_*.86,H_*.46,'#ffffff','#050a18',900,.08);};
 const b=PR.board(w,h,draw('0'),{frame:'#2a1a12'});b.g.visible=false;let last='';return {g:b.g,set(v:string){if(v!==last){last=v;b.redraw(draw(v));}}};}
export type Ctx={scene:THREE.Scene,camera:THREE.PerspectiveCamera,face:(o:THREE.Object3D)=>void,host:Bean,say:(t:number,face:string,pose:any,d?:number)=>void,
 show:(b:{g:THREE.Group},v:boolean,t:number,t0:number,x:number,y:number,z:number,k?:number)=>void,putHost:(v:boolean,x?:number,z?:number,ry?:number)=>void};
export async function run(o:{words:any[],punct:Record<number,string>,end:number,build:(c:Ctx)=>{shots:Spec[],place:(t:number)=>void,signs:THREE.Object3D[]}}){
 await new FontFace('Montserrat','url(../assets/Montserrat.ttf)',{weight:'100 900'}).load().then(x=>(document as any).fonts.add(x));
 const F=(s:number)=>Math.round(s*30),END=F(o.end);
 const Q=new URLSearchParams(location.search);const NOCAPS=Q.get('nocaps')==='1';
 const words=o.words.map((w,i)=>({text:w.text+(o.punct[i]||''),start:w.start,end:w.end}));
 const {W,H,scene,camera,composer,lens,look,renderer,key}=stage({grade:{ky:[.03,.13,.3,.57,.82,.95,1],sat:[1.14,1.22,1.12],tintS:[.012,-.004],tintM:[.006,.004],tintH:[-.002,.006],vig:[.06,.4]},bloom:.4});
 camera.far=400;camera.updateProjectionMatrix();
 const L={h:['#fff4e4','#8a8098'] as [string,string],hi:1.1,k:'#fff1d2',ki:2.4,kp:[-6,12,12,0,0] as number[],r:'#bcd8ff',ri:.6,env:.7,bg:'#16264f',lit:'#fff6e8',shade:'#a99ad6',rimc:'#ffd9b0',dir:[.3,.6,.7]};
 const SUIT='#2f63e6';
 const host=new Bean(v5({name:'host',suit:SUIT,paint:brandShirt(undefined,SUIT,{scale:1.3,y:.84}),hair:'slick',hairColor:'#3a2418',seed:3} as CastOptions));scene.add(host.root);host.noBlinkUntil=0;host.root.visible=false;
 const face=(x:THREE.Object3D)=>{x.quaternion.copy(camera.quaternion);};
 const ctx:Ctx={scene,camera,face,host,
  say:(t,f,pose,d=0)=>{host.say({f:F(t),d:d||undefined,snap:d===0,face:f,pose} as any);},
  show:(b,v,t,t0,x,y,z,k=1)=>{b.g.visible=v;if(v){b.g.position.set(x,y,z);b.g.scale.setScalar(k*popS(t,t0));face(b.g);}},
  putHost:(v,x=0,z=0,ry=0)=>{host.root.visible=v;if(v){host.root.position.set(x,0,z);host.root.rotation.set(0,ry,0);}}};
 const film=o.build(ctx);
 const CUT=film.shots.map(s=>s.a);
 const lerp3=(a:P,b:P,k:number):P=>[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];
 const cam=(pos:P,lk:P,fov:number,dof:number):Cam=>({pos:V(...pos),look:V(...lk),fov,dof,roll:0});
 const MOVES:Move[]=film.shots.map((s,i)=>{const a=CUT[i],b=i<film.shots.length-1?CUT[i+1]:END/30;return {a:F(a),b:F(b),blend:0,at(f){const k=ease.drift(clamp((f/30-a)/(b-a)));return cam(lerp3(s.pos[0],s.pos[1],k),lerp3(s.look[0],s.look[1],k),s.fov[0]+(s.fov[1]-s.fov[0])*k,s.dof??1.2);}};});
 const cutFrames=CUT.map(F);
 const Ty=makeType(W,H,[{id:1,a:0,b:END,words}]);
 const output=document.createElement('canvas');output.width=W;output.height=H;document.body.append(output);const out=output.getContext('2d')!;
 function probe(){const res:any[]=[];film.signs.forEach((s,i)=>{let vis=s.visible;s.traverseAncestors(a=>{if(!a.visible)vis=false;});if(!vis)return;const c=new THREE.Box3().setFromObject(s).getCenter(V());const q=c.project(camera);if(q.z<1&&Math.abs(q.x)<1&&Math.abs(q.y)<1)res.push({id:'sign'+i});});
  if(host.root.visible)res.push({id:'shirt'});(window as any).contactDiagnostics={brand:res};}
 function renderWorld(f:number,draw=true){const t=f/30;let i=0;for(let k=0;k<CUT.length;k++)if(f>=cutFrames[k])i=k;
  look({...L,bg:film.shots[i].bg??L.bg});
  const c=journey(MOVES,f,0);applyCam(camera,c);camera.fov=c.fov;camera.updateProjectionMatrix();lens.focus=c.pos.distanceTo(c.look);lens.cInf=c.dof;camera.updateMatrixWorld(true);
  film.place(t);scene.updateMatrixWorld(true);
  const h=V(c.pos.x-c.look.x,0,c.pos.z-c.look.z).normalize(),r=V(-h.z,0,h.x);key.position.copy(c.look).addScaledVector(h,9).addScaledVector(r,-5).add(V(0,12,0));key.target.position.set(c.look.x,0,c.look.z);CEL.uL.value.copy(key.position).sub(c.look).normalize();
  const shc=key.shadow.camera as THREE.OrthographicCamera;if(shc.right!==18){Object.assign(shc,{left:-18,right:18,top:18,bottom:-18,far:90});shc.updateProjectionMatrix();}
  if(host.root.visible)host.setFrame(f);scene.updateMatrixWorld(true);
  Ty.heads[f]=headBoxes(host.root.visible?[host]:[],camera,W,H,V);probe();if(draw)composer.render(1/30);}
 for(let f=0;f<END;f++)Ty.heads[f]=[];
 if(Q.get('pre')!=='0')for(let f=0;f<END;f++)renderWorld(f,false);
 const renderFrame=(f:number,format='jpeg')=>{renderWorld(f);out.drawImage(renderer.domElement,0,0);if(!NOCAPS)Ty.drawCaptions(out,f);return output.toDataURL(format==='png'?'image/png':'image/jpeg',.95);};
 ready({fps:30,totalFrames:END,duration:END/30,shots:cutFrames.map((a,i)=>({id:i+1,a,b:cutFrames[i+1]??END,words:[]})),cutFrames,dissolveAt:[],width:W,height:H},renderFrame);
}
