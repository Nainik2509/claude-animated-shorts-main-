// Sticky Tales v4 camera grammar. Every shot travels (no held frames); cut on the word at the next shot's start.
// Shot = [startFrame, posFrom, lookFrom, posTo, lookTo, fov, dof, roll?]. Build with the helpers, play with travel().
//
// DEFAULT GRAMMAR (2026-11-09, from the pirate reference study): LOW + WIDE + MOVING THROUGH THE ACTION.
//  - Vertical 9:16 frame: vertical FOV 62 => horizontal FOV ~37 deg. Visible height at distance d = 2*d*tan(fov/2).
//  - Characters are ~3.2 tall (head 2.6-3.0). Recommended framings:
//      full body, 80% frame height ......... fov 62, dist ~3.3, cam height 1.0-1.4 (hip), look at y ~1.6
//      waist-up / action medium ............ fov 58, dist ~2.0, cam height 1.2-1.6, look at y ~2.2
//      low hero / knee height ............... fov 66, dist 2.5-4, cam height 0.5-0.8, look at y ~2.0 (slight up-angle)
//      "through the storm" truck ............ fov 64-70, cam height 0.9-1.3, 1-3 units from the nearest character
//  - Keep the floor visible in the bottom 30% (planks rushing away = perspective) and the horizon in the top third.
//  - Move continuously: chain Moves with journey() (blends, no cuts); use a hard cut at most every ~30 s.
//  - Old helpers (wide/push/ecu/...) still work but are eye-level/36 deg: prefer the low-wide helpers below.
//
// APPLYING A CAMERA STATE (roll + shake): use applyCam(camera, c) instead of position/lookAt by hand;
//   it does position, lookAt, then rotateZ(roll), fov and updateProjectionMatrix/updateMatrixWorld.
//   Films that still do it by hand must add `camera.rotateZ(c.roll)` right after `camera.lookAt(c.look)`.
import * as THREE from 'three';
export type P=[number,number,number];
export type Shot=[number,P,P,P,P,number,number,(number|[number,number])?];
export type Cam={pos:THREE.Vector3,look:THREE.Vector3,fov:number,dof:number,roll:number};
const clamp=(x:number)=>Math.max(0,Math.min(1,x));
const add=(a:P,b:P):P=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
const around=(t:P,dist:number,h:number,yaw:number):P=>[t[0]+Math.sin(yaw)*dist,t[1]+h,t[2]+Math.cos(yaw)*dist];
const V=(a:P|THREE.Vector3)=>Array.isArray(a)?new THREE.Vector3(...a):a.clone();
const rollAt=(r:Shot[7],k:number)=>r===undefined?0:typeof r==='number'?r:r[0]+(r[1]-r[0])*k;
export function travel(L:Shot[],f:number,end:number):Cam{let i=0;for(let k=0;k<L.length;k++)if(f>=L[k][0])i=k;const s=L[i],e=L[i+1]?L[i+1][0]:end;
 const x=clamp((f-s[0])/Math.max(1,e-s[0]));const k=.35*x*x*(3-2*x)+.65*x;const v=(a:P)=>new THREE.Vector3(...a);
 return {pos:v(s[1]).lerp(v(s[3]),k),look:v(s[2]).lerp(v(s[4]),k),fov:s[5],dof:s[6],roll:rollAt(s[7],k)};}
// Subject t = the point to frame (usually head height). yaw 0 = camera on +z looking back at the subject.
// Establishing: subject small (25-35% of frame height) in a rich wide set, slow push.
export const wide=(f:number,t:P,yaw=.25,dist=13,h=2.4):Shot=>[f,around(t,dist,h,yaw),add(t,[0,-.6,0]),around(t,dist*.86,h*.95,yaw*.9),add(t,[0,-.5,0]),36,1.2];
// Medium push-in: the default dialogue/beat shot.
export const push=(f:number,t:P,yaw=.12,dist=7.5,h=.6):Shot=>[f,around(t,dist,h,yaw),t,around(t,dist*.84,h*.9,yaw),t,36,2.5];
// Extreme close-up on an object or face with shallow focus (background melts).
export const ecu=(f:number,t:P,yaw=0,dist=1.5,h=.25):Shot=>[f,around(t,dist,h,yaw),t,around(t,dist*.86,h,yaw+.06),t,30,9];
// Low hero: camera near the floor looking up; put a prop between camera and subject for foreground depth.
export const lowHero=(f:number,t:P,yaw=.2,dist=5.5):Shot=>{const g:P=[t[0],0,t[2]];return [f,around(g,dist,.5,yaw),add(t,[0,.2,0]),around(g,dist*.9,.7,yaw+.05),add(t,[0,.3,0]),44,3];};
// Top-down: straight above, slow rotate/drop — great for maps, tables, crowds, reveals.
export const topDown=(f:number,t:P,h=10):Shot=>[f,[t[0]+.05,t[1]+h,t[2]+.6],[t[0],0,t[2]],[t[0]+.05,t[1]+h*.82,t[2]+.4],[t[0],0,t[2]],46,1];
// Over-the-shoulder: camera behind a foreground character/object (fg), aimed at the subject; fg blurs.
// side: how far the camera sits beside the foreground head, so it only frames the shoulder at the edge.
export const ots=(f:number,fg:P,t:P,back=1.4,h=.3,side=.95):Shot=>{const dx=fg[0]-t[0],dz=fg[2]-t[2];const n=Math.hypot(dx,dz)||1;const ux=dx/n,uz=dz/n;const p:P=[fg[0]+ux*back-uz*side,fg[1]+h,fg[2]+uz*back+ux*side];const q:P=[p[0]-ux*.35,p[1],p[2]-uz*.35];return [f,p,t,q,t,34,6];};
// Orbit: slow arc around the subject (product/hero moments).
export const orbit=(f:number,t:P,dist=4.5,h=.4,from=-.6,to=.5):Shot=>[f,around(t,dist,h,from),t,around(t,dist,h,to),t,36,3];
// Crane reveal: start close/low, rise and pull back to reveal scale (armies, factories, landfills).
export const crane=(f:number,t:P,yaw=.15):Shot=>[f,around(t,4.5,.2,yaw),t,around(t,20,12,yaw),add(t,[0,-2,-6]),40,1];
// Dutch angle: add a roll (radians, + = the horizon tilts clockwise on screen) to any Shot, optionally animated from r0 to r1.
// Keep it subtle (0.05-0.15) for unease/impact; it only shows if the film applies roll (applyCam).
export const dutch=(s:Shot,r0:number,r1=r0):Shot=>{const o=s.slice() as Shot;o[7]=[r0,r1];return o;};

// ===================================================================================================
// MOVES: continuous camera paths, each a pure function of the frame. Chain them with journey().
// A Move covers [a,b); at(f) must also answer for f outside [a,b) (hold/extrapolate) so journey can blend.
export type Move={a:number,b:number,at:(f:number)=>Cam,blend?:number};
export type Ease=(x:number)=>number;
export const ease={linear:(x:number)=>x,inOut:(x:number)=>x*x*(3-2*x),out:(x:number)=>1-(1-x)*(1-x),in:(x:number)=>x*x,
 // travel()'s default: mostly linear with a soft start/end (never a dead stop).
 drift:(x:number)=>.35*x*x*(3-2*x)+.65*x};
const cam=(pos:THREE.Vector3,look:THREE.Vector3,fov:number,dof:number,roll=0):Cam=>({pos,look,fov,dof,roll});
// Low-wide truck: lateral move THROUGH the action at hip height with a wide lens.
//  from/to: camera positions (their y is the camera height; 0.9-1.4 recommended). target: what to look at
//  (a P, or [lookFrom,lookTo] to pan while trucking). o.fov: number or [from,to] (zoom while trucking). o.parallax (0-1) lets the look point travel with the
//  camera so the move reads as a truck instead of a pan (0.3 default). o.roll: number or [from,to].
// Example: lowWideTruck(60,[4.5,1.1,.5],[-3,1,1.5],[0,1.4,-4],{dur:70,fov:66})
export function lowWideTruck(f:number,from:P,to:P,target:P|[P,P],o:{dur?:number,fov?:number|[number,number],dof?:number,parallax?:number,roll?:number|[number,number],ease?:Ease,blend?:number}={}):Move{
 const dur=o.dur??60,fv=o.fov??64,dof=o.dof??1.8,par=o.parallax??.3,e=o.ease??ease.drift;const tg=(Array.isArray(target[0])?target:[target,target]) as [P,P];
 const A=V(from),B=V(to),T0=V(tg[0]),T1=V(tg[1]);
 return {a:f,b:f+dur,blend:o.blend,at(ff){const k=e(clamp((ff-f)/dur));const pos=A.clone().lerp(B,k);const look=T0.clone().lerp(T1,k).add(B.clone().sub(A).multiplyScalar((k-.5)*par));
  const r=o.roll===undefined?0:typeof o.roll==='number'?o.roll:o.roll[0]+(o.roll[1]-o.roll[0])*k;const fov=typeof fv==='number'?fv:fv[0]+(fv[1]-fv[0])*k;return cam(pos,look,fov,dof,r);}};}
// Follow a projectile along `curve` (any THREE.Curve, or a list of points -> CatmullRom) between frames f0..f1.
//  The subject is at curve.getPoint(subjectEase((f-f0)/(f1-f0))) — use the SAME mapping for the projectile
//  itself (followPath(...).subject(f) returns it). Camera = behind the subject (back), above (up), beside (side),
//  looking lookAhead (curve fraction) in front. After f1 it "settles": keeps creeping forward (settle units over
//  settleFrames, ease-out) while the look locks onto the impact point (the curve's end, or o.impact).
// Example: const chase=followPath(10,50,new THREE.QuadraticBezierCurve3(muzzle,apex,impact),.12,{back:3,up:.6,side:1.2});
//          ball.position.copy(chase.subject(f)!);   // null outside [f0,f1]
export function followPath(f0:number,f1:number,curve:THREE.Curve<THREE.Vector3>|P[],lookAhead=.1,o:{back?:number,up?:number,side?:number,fov?:number,fovEnd?:number,dof?:number,roll?:number|[number,number],subjectEase?:Ease,settle?:number,settleFrames?:number,impact?:P,blend?:number}={}){
 const C=Array.isArray(curve)?new THREE.CatmullRomCurve3(curve.map(p=>V(p)),false,'centripetal'):curve;
 const back=o.back??3,up=o.up??.6,side=o.side??0,fov=o.fov??62,fovEnd=o.fovEnd??fov,dof=o.dof??1.2,se=o.subjectEase??ease.linear,settle=o.settle??1.5,sf=o.settleFrames??14;
 const impact=o.impact?V(o.impact):C.getPoint(1);const Y=new THREE.Vector3(0,1,0);
 const rig=(u:number)=>{const p=C.getPoint(u),t=C.getTangent(Math.min(u,.999)).normalize();const s=new THREE.Vector3().crossVectors(t,Y).normalize();
  return p.clone().addScaledVector(t,-back).addScaledVector(Y,up).addScaledVector(s,side);};
 const subject=(f:number)=>f<f0||f>f1?null:C.getPoint(se(clamp((f-f0)/Math.max(1,f1-f0))));
 const at=(f:number):Cam=>{const x=clamp((f-f0)/Math.max(1,f1-f0)),u=se(x);const r=o.roll===undefined?0:typeof o.roll==='number'?o.roll:o.roll[0]+(o.roll[1]-o.roll[0])*x;
  if(f<=f1)return cam(rig(u),C.getPoint(Math.min(1,u+lookAhead)),fov+(fovEnd-fov)*x,dof,r);
  const s=ease.out(clamp((f-f1)/sf)),t=C.getTangent(.999).normalize();return cam(rig(1).addScaledVector(t,settle*s),impact.clone(),fovEnd,dof,r);};
 return {a:f0,b:f1,blend:o.blend,at,subject,curve:C} as Move&{subject:(f:number)=>THREE.Vector3|null,curve:THREE.Curve<THREE.Vector3>};}
// Fly through a spline of camera points (into an opening, a cross-section, over a rail, down a barrel).
//  o.look: fixed target P | list of look points (spline, same timing) | omitted = look along the path (lookAhead).
//  o.fov: number or [from,to] (widen as you enter tight spaces). Uses arc-length so speed is even, then o.ease.
// Example: flyThrough(54,[[0,1.8,-9],[3,2.8,-7],[4.6,2.2,-4],[4.6,1.2,-1]],{dur:16,look:[1,1.1,-6],fov:[60,66],ease:ease.out})
export function flyThrough(f:number,points:P[],o:{dur?:number,look?:P|P[],lookAhead?:number,fov?:number|[number,number],dof?:number,roll?:number|[number,number],ease?:Ease,blend?:number}={}):Move{
 const dur=o.dur??45,e=o.ease??ease.inOut,la=o.lookAhead??.08,dof=o.dof??1.6;const C=new THREE.CatmullRomCurve3(points.map(p=>V(p)),false,'centripetal');
 const L=o.look&&Array.isArray(o.look[0])?new THREE.CatmullRomCurve3((o.look as P[]).map(p=>V(p)),false,'centripetal'):null;const LF=o.look&&!L?V(o.look as P):null;
 return {a:f,b:f+dur,blend:o.blend,at(ff){const x=clamp((ff-f)/dur),k=e(x);const pos=C.getPointAt(k);
  let look:THREE.Vector3;if(L)look=L.getPointAt(k);else if(LF)look=LF.clone();else look=k+la<=1?C.getPointAt(k+la):pos.clone().add(C.getTangentAt(1).multiplyScalar(4));
  const fv=o.fov===undefined?62:typeof o.fov==='number'?o.fov:o.fov[0]+(o.fov[1]-o.fov[0])*k;const r=o.roll===undefined?0:typeof o.roll==='number'?o.roll:o.roll[0]+(o.roll[1]-o.roll[0])*k;
  return cam(pos,look,fv,dof,r);}};}
// Wrap a classic Shot as a Move (so old helpers can sit in a journey).
export const shotMove=(s:Shot,b:number):Move=>({a:s[0],b,at:(f)=>travel([s],f,b)});
// Play a list of Moves back to back. Each Move starts at its own `a`; the previous one keeps running into it and
// the two camera states are cross-blended over `blend` frames (default 8, 0 = hard cut). Pure function of f.
export function journey(moves:Move[],f:number,blend=8):Cam{let i=0;for(let k=0;k<moves.length;k++)if(f>=moves[k].a)i=k;const cur=moves[i].at(f);
 const bl=moves[i].blend??blend;if(i===0||bl<=0||f>=moves[i].a+bl)return cur;const prev=moves[i-1].at(f);const t=clamp((f-moves[i].a)/bl),k=t*t*(3-2*t);
 return cam(prev.pos.lerp(cur.pos,k),prev.look.lerp(cur.look,k),prev.fov+(cur.fov-prev.fov)*k,prev.dof+(cur.dof-prev.dof)*k,prev.roll+(cur.roll-prev.roll)*k);}
// Impact shake: a short, FRAME-ALTERNATING kick (+,-,+,- with decay), not a float wobble.
//  hits: [frame, strength (world units at ~5 m; .15 small, .35 big), frames (default 8), roll kick (rad, default strength*.25)]
//  Returns offsets; shake(c,f,hits) applies them to a Cam (moves look + pos sideways/up, adds roll).
// Example: c=shake(journey(M,f),f,[[HIT,.3],[FIRE,.15,6]]);
export function impactShake(f:number,hits:[number,number,number?,number?][]){let x=0,y=0,r=0;
 for(const [a,s,n=8,rk=s*.25] of hits){const d=f-a;if(d<0||d>=n)continue;const sign=d%2?-1:1,decay=(1-d/n)**1.5;
  const h=Math.sin(a*12.9898+d*78.233)*43758.5453,j=h-Math.floor(h);// deterministic per-frame direction jitter
  x+=sign*s*decay*(.4+.6*j);y+=sign*s*decay*(.8-.4*j);r+=-sign*rk*decay;}
 return {x,y,roll:r};}
export function shake(c:Cam,f:number,hits:[number,number,number?,number?][]):Cam{const k=impactShake(f,hits);if(!k.x&&!k.y&&!k.roll)return c;
 const fwd=c.look.clone().sub(c.pos).normalize(),right=new THREE.Vector3().crossVectors(fwd,new THREE.Vector3(0,1,0)).normalize(),upv=new THREE.Vector3().crossVectors(right,fwd);
 const off=right.multiplyScalar(k.x*.35).addScaledVector(upv,k.y*.35);// the camera body moves a little, the aim moves more
 return {...c,pos:c.pos.clone().add(off),look:c.look.clone().add(off.clone().multiplyScalar(3)),roll:c.roll+k.roll};}
// Apply a Cam to a THREE.PerspectiveCamera, including roll. Returns the camera.
export function applyCam(camera:THREE.PerspectiveCamera,c:Cam){camera.position.copy(c.pos);camera.up.set(0,1,0);camera.lookAt(c.look);if(c.roll)camera.rotateZ(c.roll);
 if(camera.fov!==c.fov){camera.fov=c.fov;camera.updateProjectionMatrix();}camera.updateMatrixWorld(true);return camera;}
