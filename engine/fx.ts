// Sticky Tales v4 FX kit: deterministic, instanced particle effects for the cel/ink renderer.
//
// RULES
//  - Everything is a PURE FUNCTION OF THE FRAME: update(f) can be called in any order (the renderer jumps around,
//    dissolves render two times at once). No accumulated state, no Math.random: per-particle randomness comes from
//    hash(seed, i). Time t is (f - at)/30 seconds; ballistics use closed-form drag + gravity, landings are found by
//    bisection, so a frame never depends on the previous one.
//  - One InstancedMesh per particle type; hidden particles get a zero-scale matrix. frustumCulled=false.
//  - Lights (fire/flash) are created up front and dimmed to 0 when idle, so no shader recompiles mid-render.
//  - Ink: solid stylised things (splinters, debris, smoke, splash crown) stay on layer 0 and get the InkPass outline
//    like the reference. Glowing things (fire, sparks, flash) and tiny droplets sit on layer NO=3 (no outline).
//    Each effect takes opts.ink to override.
//  - Glow: the Bloom pass only picks up luminance > 2.1, so glowing materials use colour values > 1 (HDR).
//  - ramp (splinters/debris/smoke): custom 3-step cel ramp [shadow,mid,lit] 0-255 via rampOf(); lighter ramps + ink:false give
//    pale splinters and soft smoke clusters on bright sunny sets (pirate-v2). splinters.lift = emissive lift; smoke.detail = puff mesh subdivisions.
//
// Every factory returns {group, update(f)}; add group to the scene and call update(f) every frame.
// Common opts: at (emit/impact frame), origin (P), seed (vary two copies of the same effect).
import * as THREE from 'three';
export type P=[number,number,number];
export const NO=3;
const FPS=30;
const hash=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};
const R=(seed:number,i:number,k:number)=>hash(seed*1013+i*37.7+k*7.31);
const lerp=(a:number,b:number,t:number)=>a+(b-a)*t;
const range=(r:number|[number,number],u:number)=>typeof r==='number'?r:lerp(r[0],r[1],u);
const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
const V=(p:P|THREE.Vector3)=>Array.isArray(p)?new THREE.Vector3(...p):p.clone();
const Z=new THREE.Matrix4().makeScale(0,0,0);
const _m=new THREE.Matrix4(),_q=new THREE.Quaternion(),_s=new THREE.Vector3(),_p=new THREE.Vector3(),_v=new THREE.Vector3(),_a=new THREE.Vector3(),_e=new THREE.Euler();
const ZAX=new THREE.Vector3(0,0,1),YAX=new THREE.Vector3(0,1,0);

// ---------- shared materials ----------
let _grad:THREE.DataTexture|null=null;
/** 3-step toon ramp (dark / mid / lit), nearest-filtered: the cel look for FX that receive light. */
export function toonRamp(){if(_grad)return _grad;const d=new Uint8Array([90,90,90,255,175,175,175,255,255,255,255,255]);_grad=new THREE.DataTexture(d,3,1,THREE.RGBAFormat);_grad.minFilter=_grad.magFilter=THREE.NearestFilter;_grad.needsUpdate=true;return _grad;}
export const toon=(color='#ffffff',emissive=0,o:THREE.MeshToonMaterialParameters={})=>new THREE.MeshToonMaterial({color,gradientMap:toonRamp(),emissive:new THREE.Color(color).multiplyScalar(emissive),...o});
/** A 3-step toon ramp with custom levels (0-255: shadow, mid, lit), cached. Lighter levels = softer cel shading (pale splinters, soft smoke). */
const _ramps=new Map<string,THREE.DataTexture>();
export function rampOf(l?:[number,number,number]){if(!l)return toonRamp();const k=l.join(',');let t=_ramps.get(k);if(!t){const d=new Uint8Array([l[0],l[0],l[0],255,l[1],l[1],l[1],255,l[2],l[2],l[2],255]);t=new THREE.DataTexture(d,3,1,THREE.RGBAFormat);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;_ramps.set(k,t);}return t;}
/** Unlit HDR colour: r,g,b may exceed 1 so Bloom catches it. */
export const hot=(r:number,g:number,b:number)=>{const m=new THREE.MeshBasicMaterial({toneMapped:true});m.color.setRGB(r,g,b);return m;};
/** Cel flame shader: facing-ratio bands (white-yellow core, orange, red rim) + height fade. Instancing-aware. */
export function flameMaterial(o:{core?:[number,number,number],mid?:[number,number,number],rim?:[number,number,number]}={}){
 return new THREE.ShaderMaterial({uniforms:{uCore:{value:new THREE.Vector3(...(o.core??[3.4,2.5,.7]))},uMid:{value:new THREE.Vector3(...(o.mid??[2.1,.62,.05]))},uRim:{value:new THREE.Vector3(...(o.rim??[.95,.12,.03]))}},
  vertexShader:`varying vec3 vN;varying vec3 vV;varying float vY;void main(){vec4 p=vec4(position,1.0);vec3 n=normal;
   #ifdef USE_INSTANCING
   p=instanceMatrix*p;n=mat3(instanceMatrix)*n;
   #endif
   vec4 mv=modelViewMatrix*p;vN=normalize(normalMatrix*n);vV=-mv.xyz;vY=position.y;gl_Position=projectionMatrix*mv;}`,
  fragmentShader:`uniform vec3 uCore;uniform vec3 uMid;uniform vec3 uRim;varying vec3 vN;varying vec3 vV;varying float vY;void main(){
   float d=abs(dot(normalize(vN),normalize(vV)));float h=clamp(vY,0.0,1.0);
   vec3 c=d>0.5+0.65*h?uCore:(d>0.22+0.3*h?uMid:uRim);gl_FragColor=vec4(c,1.0);}`});}
const inst=(geo:THREE.BufferGeometry,mat:THREE.Material,n:number,ink:boolean,shadow=false)=>{const m=new THREE.InstancedMesh(geo,mat,n);m.frustumCulled=false;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);m.castShadow=shadow;m.receiveShadow=false;if(!ink)m.layers.set(NO);for(let i=0;i<n;i++)m.setMatrixAt(i,Z);return m;};
const tint=(m:THREE.InstancedMesh,colors:string[],seed:number,jit=.12)=>{const c=new THREE.Color();for(let i=0;i<m.count;i++){c.set(colors[Math.floor(R(seed,i,91)*colors.length)]);const l=1+(R(seed,i,92)-.5)*jit*2;c.multiplyScalar(l);m.setColorAt(i,c);}if(m.instanceColor)m.instanceColor.needsUpdate=true;};

// ---------- ballistics (closed form, linear drag k, gravity g) ----------
function fly(out:THREE.Vector3,p0:THREE.Vector3,v:THREE.Vector3,t:number,g:number,k:number){
 if(k<=1e-4){out.set(p0.x+v.x*t,p0.y+v.y*t-.5*g*t*t,p0.z+v.z*t);return out;}
 const e=(1-Math.exp(-k*t))/k;out.set(p0.x+v.x*e,p0.y+(v.y+g/k)*e-g*t/k,p0.z+v.z*e);return out;}
function vel(out:THREE.Vector3,v:THREE.Vector3,t:number,g:number,k:number){const d=Math.exp(-k*t);out.set(v.x*d,k<=1e-4?v.y-g*t:(v.y+g/k)*d-g/k,v.z*d);return out;}
/** first time in [0,t] where y crosses floor (or -1). */
function landTime(p0:THREE.Vector3,v:THREE.Vector3,t:number,g:number,k:number,floor:number){if(fly(_a,p0,v,t,g,k).y>=floor)return -1;
 // y may rise first; bisection on the descending part: find apex then bisect apex..t
 let lo=0,hi=t;const vy0=v.y;if(vy0>0){const ta=k<=1e-4?vy0/g:Math.log(1+k*vy0/g)/k;lo=Math.min(ta,t);}
 for(let i=0;i<14;i++){const m=(lo+hi)/2;if(fly(_a,p0,v,m,g,k).y>=floor)lo=m;else hi=m;}return hi;}
/** direction inside a cone around `axis` with half-angle `spread`, biased to the centre by `focus` (1 = uniform). */
function coneDir(out:THREE.Vector3,axis:THREE.Vector3,spread:number,u1:number,u2:number,focus=1){const th=spread*Math.pow(u1,focus),ph=u2*Math.PI*2;
 const t=Math.abs(axis.y)<.95?YAX:ZAX;const a=new THREE.Vector3().crossVectors(axis,t).normalize(),b=new THREE.Vector3().crossVectors(axis,a);
 return out.copy(axis).multiplyScalar(Math.cos(th)).addScaledVector(a,Math.sin(th)*Math.cos(ph)).addScaledVector(b,Math.sin(th)*Math.sin(ph)).normalize();}

// ---------- geometry ----------
/** Needle shard: triangular cross-section, thick near one end, sharp tips; length 1 along +z. Flat-shaded facets. */
export function needleGeometry(){const r=[[0,1],[.866,-.5],[-.866,-.5]];const tipA=[0,0,.5],tipB=[0,0,-.5],mz=-.12;const pos:number[]=[];
 for(let k=0;k<3;k++){const a=r[k],b=r[(k+1)%3];const A=[a[0]*.5,a[1]*.5,mz],B=[b[0]*.5,b[1]*.5,mz];pos.push(...tipA,...A,...B,...tipB,...B,...A);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.computeVertexNormals();return g;}
/** Teardrop flame tongue, base at y=0, tip at y=1, radius ~.5; the tip curls sideways by `bend`. */
export function flameGeometry(bend=.22){const pts:THREE.Vector2[]=[];for(let i=0;i<=14;i++){const y=i/14;const r=y<.25?Math.sqrt(y/.25)*.5:.5*Math.pow(1-(y-.25)/.75,1.4);pts.push(new THREE.Vector2(Math.max(r,.0001),y));}const g=new THREE.LatheGeometry(pts,14);const p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setX(i,p.getX(i)+bend*Math.pow(y,2.2));}g.computeVertexNormals();return g;}
/** Spiky star ball (cartoon flash / impact star). */
export function starGeometry(spikes=1.9){const g=new THREE.IcosahedronGeometry(1,1);const p=g.attributes.position;const seen=new Map<string,number>();let n=0;
 for(let i=0;i<p.count;i++){const key=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>v.toFixed(3)).join();if(!seen.has(key))seen.set(key,n++);const id=seen.get(key)!;const s=id%3===0?spikes:.62;p.setXYZ(i,p.getX(i)*s,p.getY(i)*s,p.getZ(i)*s);}g.computeVertexNormals();return g;}

// =================================================================================================
// SPLINTERS: hundreds of needles bursting from an impact, tumbling or streaking, some passing the lens,
// then lying on the floor. Default 450.
//  dir: main travel direction (normalised for you). spread: cone half-angle (rad). toward: a point (usually where
//  the camera will be ~10-20 frames after impact); towardFrac of the shards fly at it and past the lens.
//  crown: N shards that stay stuck around the impact, radiating outward (starburst around the hole), crownSize = radius.
// Example: splinters({at:HIT,origin:[1,1.1,-5.9],dir:[.4,.15,1],toward:[3.5,1.3,0],count:500,crown:40})
export function splinters(o:{at:number,origin:P,dir:P,count?:number,spread?:number,focus?:number,speed?:[number,number],toward?:P,towardFrac?:number,len?:[number,number],width?:[number,number],
 gravity?:number,drag?:number,floorY?:number,burst?:number,streak?:number,colors?:string[],ink?:boolean,shadow?:boolean,seed?:number,life?:number,fade?:number,crown?:number,crownSize?:number,ramp?:[number,number,number],lift?:number}){
 const n=o.count??450,seed=o.seed??1,sp=o.spread??.85,g=o.gravity??9,k=o.drag??.9,floor=o.floorY??0,burst=o.burst??4,streak=o.streak??.55,life=o.life??1e9,fade=o.fade??20;
 const geo=needleGeometry(),mat=toon('#ffffff',o.lift??.08,{side:THREE.DoubleSide,gradientMap:rampOf(o.ramp)});const mesh=inst(geo,mat,n,o.ink??true,o.shadow??true);
 tint(mesh,o.colors??['#f2c98e','#e0a868','#c8864a','#a86a36','#f8e2b8'],seed,.1);
 const group=new THREE.Group();group.add(mesh);const O=V(o.origin),D=V(o.dir).normalize(),T=o.toward?V(o.toward):null;
 const P0:THREE.Vector3[]=[],V0:THREE.Vector3[]=[],L:THREE.Vector3[]=[],B:number[]=[],SPN:THREE.Vector3[]=[],ST:boolean[]=[];
 for(let i=0;i<n;i++){const r=(q:number)=>R(seed,i,q);const len=range(o.len??[.22,.85],Math.pow(r(1),1.6)),w=range(o.width??[.05,.11],r(2));L.push(new THREE.Vector3(w,w*.6,len));
  P0.push(O.clone().add(new THREE.Vector3((r(3)-.5)*.6,(r(4)-.5)*.6,(r(5)-.5)*.3)));
  const d=new THREE.Vector3();const isT=T&&r(6)<(o.towardFrac??.12);if(isT){d.copy(T!).sub(P0[i]).normalize();coneDir(d,d.clone(),.16,r(7),r(8));}else coneDir(d,D,sp,r(7),r(8),o.focus??.7);
  const s=range(o.speed??[5,22],isT?.6+.4*r(9):Math.pow(r(9),.8));V0.push(d.multiplyScalar(s));B.push(Math.floor(r(10)*burst));
  SPN.push(new THREE.Vector3(r(11)-.5,r(12)-.5,r(13)-.5).normalize().multiplyScalar(8+r(14)*22));ST.push(isT||r(15)<streak);}
 // crown: shards left stuck around the impact, pointing outward in the plane facing `dir` (the reference's "starburst" hole).
 const nc=o.crown??0,cs=o.crownSize??1;let cm:THREE.InstancedMesh|null=null;if(nc>0){cm=inst(geo,mat,nc,o.ink??true,false);tint(cm,o.colors??['#f2c98e','#e0a868','#c8864a','#a86a36'],seed+5,.1);group.add(cm);
  const t=Math.abs(D.y)<.95?YAX:ZAX,a=new THREE.Vector3().crossVectors(D,t).normalize(),b=new THREE.Vector3().crossVectors(D,a);
  for(let i=0;i<nc;i++){const ang=i/nc*Math.PI*2+R(seed,i,40)*.4,len=cs*(.35+R(seed,i,41)*.75),w=.05+R(seed,i,42)*.07;const out=a.clone().multiplyScalar(Math.cos(ang)).addScaledVector(b,Math.sin(ang)).addScaledVector(D,(R(seed,i,43)-.3)*.9).normalize();
   _q.setFromUnitVectors(ZAX,out);_p.copy(O).addScaledVector(out,len*.45+cs*.12);_m.compose(_p,_q,_s.set(w,w*.6,len));cm.setMatrixAt(i,_m);}cm.userData.on=false;}
 function update(f:number){const d0=f-o.at;if(cm){cm.visible=d0>=0;const k=Math.min(1,Math.max(0,(d0+1)/3));cm.scale.setScalar(k);cm.position.copy(O).multiplyScalar(1-k);}
  for(let i=0;i<n;i++){const t=(d0-B[i])/FPS;if(t<0||d0-B[i]>life+fade){mesh.setMatrixAt(i,Z);continue;}
   const tl=landTime(P0[i],V0[i],t,g,k,floor);let sc=1;if(d0-B[i]>life)sc=1-(d0-B[i]-life)/fade;
   if(tl<0){fly(_p,P0[i],V0[i],t,g,k);
    if(ST[i]){vel(_v,V0[i],t,g,k).normalize();_q.setFromUnitVectors(ZAX,_v);_e.set(0,0,t*SPN[i].x);_q.multiply(new THREE.Quaternion().setFromEuler(_e));}
    else{_a.copy(SPN[i]);const ang=_a.length()*(1-Math.exp(-k*t))/Math.max(k,.01);_q.setFromAxisAngle(_a.normalize(),ang+R(seed,i,20)*6);}
    _s.copy(L[i]).multiplyScalar(sc);}
   else{fly(_p,P0[i],V0[i],tl,g,k);// slide a little after landing, then lie flat
    vel(_v,V0[i],tl,g,k);const sl=Math.min(t-tl,.25);_p.x+=_v.x*sl*.25;_p.z+=_v.z*sl*.25;_p.y=floor+L[i].x*.35;
    _e.set(Math.PI/2*.0+(R(seed,i,21)-.5)*.25,Math.atan2(_v.x,_v.z)+(R(seed,i,22)-.5)*1.2,R(seed,i,23)*3);_q.setFromEuler(_e);_s.copy(L[i]).multiplyScalar(sc);}
   _m.compose(_p,_q,_s);mesh.setMatrixAt(i,_m);}
  mesh.instanceMatrix.needsUpdate=true;}
 return {group,update,mesh};}

// =================================================================================================
// DEBRIS: chunky rubble / plank pieces, ballistic with one bounce, then resting. Default 60.
//  shape 'chunk' (faceted rocks/wood lumps) or 'plank' (short broken boards).
// Example: debris({at:HIT,origin:[1,1,-5.9],dir:[.3,.4,1],count:50,colors:['#a8482a','#8a3a1e']})
export function debris(o:{at:number,origin:P,dir:P,count?:number,spread?:number,speed?:[number,number],size?:[number,number],shape?:'chunk'|'plank',gravity?:number,drag?:number,
 floorY?:number,bounce?:number,colors?:string[],ink?:boolean,seed?:number,burst?:number,ramp?:[number,number,number]}){
 const n=o.count??60,seed=o.seed??2,g=o.gravity??11,k=o.drag??.35,floor=o.floorY??0,bo=o.bounce??.35,burst=o.burst??3;
 const geo=o.shape==='plank'?new THREE.BoxGeometry(1,.22,.08):new THREE.DodecahedronGeometry(.5,0);const mesh=inst(geo,toon('#ffffff',.05,{gradientMap:rampOf(o.ramp)}),n,o.ink??true,true);
 tint(mesh,o.colors??['#a8482a','#8a3a1e','#c88a4a','#6a2a14'],seed,.12);const group=new THREE.Group();group.add(mesh);
 const O=V(o.origin),D=V(o.dir).normalize();const P0:THREE.Vector3[]=[],V0:THREE.Vector3[]=[],S:THREE.Vector3[]=[],AX:THREE.Vector3[]=[],B:number[]=[];
 for(let i=0;i<n;i++){const r=(q:number)=>R(seed,i,q);const s=range(o.size??[.12,.4],Math.pow(r(1),1.8));S.push(o.shape==='plank'?new THREE.Vector3(s*3,s*1.4,s*1.4):new THREE.Vector3(s*(.7+r(2)*.6),s*(.6+r(3)*.5),s*(.7+r(4)*.6)));
  P0.push(O.clone().add(new THREE.Vector3((r(5)-.5)*.5,(r(6)-.5)*.5,(r(7)-.5)*.3)));const d=coneDir(new THREE.Vector3(),D,o.spread??.75,r(8),r(9),.8);V0.push(d.multiplyScalar(range(o.speed??[3,11],r(10))));
  AX.push(new THREE.Vector3(r(11)-.5,r(12)-.5,r(13)-.5).normalize());B.push(Math.floor(r(14)*burst));}
 function update(f:number){for(let i=0;i<n;i++){const t=(f-o.at-B[i])/FPS;if(t<0){mesh.setMatrixAt(i,Z);continue;}
  let air=t;const t1=landTime(P0[i],V0[i],t,g,k,floor);
  if(t1<0)fly(_p,P0[i],V0[i],t,g,k);
  else{fly(_p,P0[i],V0[i],t1,g,k);_p.y=floor+1e-4;vel(_v,V0[i],t1,g,k);const vb=new THREE.Vector3(_v.x*.45,Math.abs(_v.y)*bo,_v.z*.45);const p1=_p.clone();const tb=t-t1;
   const t2=landTime(p1,vb,tb,g,k*2,floor);if(t2<0){fly(_p,p1,vb,tb,g,k*2);air=t1+tb*.6;}else{fly(_p,p1,vb,t2,g,k*2);air=t1+t2*.6;}
   if(t2>=0||vb.y<.4)_p.y=Math.max(_p.y,floor+S[i].y*.3);}
  _q.setFromAxisAngle(AX[i],air*(9+R(seed,i,15)*9));_m.compose(_p,_q,_s.copy(S[i]));mesh.setMatrixAt(i,_m);}
  mesh.instanceMatrix.needsUpdate=true;}
 return {group,update,mesh};}

// =================================================================================================
// SMOKE: cartoon puff balls (toon-shaded, ink-outlined) that pop out, grow, drift, and shrink away (no alpha:
// cartoon smoke disappears by shrinking, which keeps the ink lines clean). Default 28 puffs.
//  dark: sooty variant. glow: emissive lift (0-.5) so fire-lit smoke stays grey instead of brown. out: initial burst speed along dir (decelerates). rise: upward speed. wind: drift P/s.
//  stagger: births spread over N frames. loop: true = continuous emitter (each puff respawns every `life` frames
//  from `at` until `until`), e.g. a chimney or a fire's smoke column.
// Example: smoke({at:HIT,origin:[1,1.2,-5.6],dir:[0,.3,1],count:30,size:[.6,1.4]})
//          smoke({at:FIRE,origin:[-7,2,-4.5],loop:true,dark:true,rise:2.2,count:20,life:50})
export type SmokeOpts={at:number,origin:P,dir?:P,count?:number,size?:[number,number],spread?:P,out?:[number,number],rise?:number,wind?:P,life?:[number,number]|number,stagger?:number,
 dark?:boolean,colors?:string[],loop?:boolean,until?:number,ink?:boolean,seed?:number,grow?:number,coneSpread?:number,swell?:number,glow?:number,ramp?:[number,number,number],detail?:number,
 mass?:boolean,camera?:THREE.Camera,merge?:number,edge?:number,lit?:string,shade?:string,rim?:string,light?:P,core?:number};
// MASS mode (opts.mass:true) — one soft billowing cloud instead of a cluster of balls (cannon / impact clouds):
//  - massMaterial(): every puff is shaded with a SHARED normal (puff normal blended toward the direction from the
//    whole cloud's centre, `merge` 0..1), so lighting is continuous across puffs and the seams between lobes vanish;
//    only the scalloped silhouette remains. White lit top, soft blue-grey underside (`shade`), one soft ramp.
//  - edges: view-facing alpha falloff (`edge` 0..1) + rim tint toward the sky (`rim`), so the outline blends into
//    the sky; no ink (ink defaults to false in mass mode).
//  - puffs fade out (per-instance alpha) instead of shrinking away, ~30 % are big "core" puffs (`core`), and the
//    default sizes are larger so neighbours overlap; instances are depth-sorted back-to-front when `camera` is
//    given (or call .sort(cameraPosition) yourself before rendering).
// Example: smoke({at:SHOT,origin:MUZ,dir:[1,.1,.2],mass:true,camera,count:40,size:[1,2.4],spread:[3,.5,.6],out:[.6,2]})

export function massMaterial(o:{merge?:number,edge?:number,lit?:string,shade?:string,rim?:string,light?:P,dark?:boolean}={}){
 const c=(x:string)=>new THREE.Color(x);
 return new THREE.ShaderMaterial({transparent:true,depthWrite:true,fog:true,
  uniforms:THREE.UniformsUtils.merge([THREE.UniformsLib.fog,{uCentre:{value:new THREE.Vector3()},uExt:{value:new THREE.Vector3(1,1,1)},uMerge:{value:o.merge??.5},uEdge:{value:o.edge??.65},
   uLit:{value:c(o.lit??(o.dark?'#8a8692':'#ffffff'))},uShade:{value:c(o.shade??(o.dark?'#4a4652':'#9eaecb'))},uRim:{value:c(o.rim??(o.dark?'#7a7884':'#d8e8f6'))},
   uL:{value:new THREE.Vector3(...(o.light??[.45,.62,.64])).normalize()}}]),
  vertexShader:`attribute float aFade;varying vec3 vW;varying vec3 vN;varying vec3 vC;varying float vA;
   #include <fog_pars_vertex>
   void main(){vec4 p=vec4(position,1.0);vec3 n=normal;vC=vec3(1.0);vA=1.0;
    #ifdef USE_INSTANCING
    p=instanceMatrix*p;n=mat3(instanceMatrix)*n;vA=aFade;
    #endif
    #ifdef USE_INSTANCING_COLOR
    vC=instanceColor;
    #endif
    vec4 w=modelMatrix*p;vW=w.xyz;vN=normalize(mat3(modelMatrix)*n);vec4 mvPosition=viewMatrix*w;gl_Position=projectionMatrix*mvPosition;
    #include <fog_vertex>
   }`,
  fragmentShader:`uniform vec3 uCentre;uniform vec3 uExt;uniform float uMerge;uniform float uEdge;uniform vec3 uLit;uniform vec3 uShade;uniform vec3 uRim;uniform vec3 uL;
   varying vec3 vW;varying vec3 vN;varying vec3 vC;varying float vA;
   #include <fog_pars_fragment>
   void main(){vec3 n=normalize(vN);vec3 rel=(vW-uCentre)/uExt;vec3 Nm=normalize(mix(n,normalize(rel+vec3(0.0,.0001,0.0)),uMerge));
    float hgt=clamp(rel.y*1.5,-1.0,1.0);float l=dot(Nm,uL)*.55+hgt*.6+.08;
    float k=smoothstep(-.22,.3,l);vec3 c=mix(uShade,uLit,k);
    // lobe creases: where a puff's own normal turns away from the shared one (puff meets puff inside the mass) -> soft blue-grey fold
    c=mix(mix(c,uShade,.55),c,smoothstep(.35,.85,dot(n,Nm)));c=mix(c,uLit*1.06,smoothstep(.55,.85,l)*.5);
    vec3 V=normalize(cameraPosition-vW);float fr=1.0-abs(dot(normalize(mix(n,Nm,.75)),V));// rim from the merged normal: soft OUTER outline, no inner puff rings
    c=mix(c,uRim,smoothstep(.45,1.0,fr)*.45);
    float a=(1.0-uEdge*smoothstep(.5,.98,fr))*vA;
    gl_FragColor=vec4(c*vC*1.18,a);
    #include <fog_fragment>
   }`});}
export function smoke(o:SmokeOpts){
 const mass=!!o.mass;
 const n=o.count??28,seed=o.seed??3,stag=o.stagger??8,rise=o.rise??1.1,grow=o.grow??(mass?.15:.22);const lifeR=o.life??[28,55];
 const colors=o.colors??(o.dark?['#6a6672','#7a7682','#5a5662']:mass?['#ffffff','#fbfcff','#f4f7fc']:['#ffffff','#f4f0ec','#e8e4f0']);
 let mat:THREE.Material;if(mass){mat=massMaterial({merge:o.merge,edge:o.edge,lit:o.lit,shade:o.shade,rim:o.rim,light:o.light,dark:o.dark});}
 else mat=toon('#ffffff',o.glow??(o.dark?0:.18),{gradientMap:rampOf(o.ramp)});
 const geo=new THREE.IcosahedronGeometry(1,o.detail??(mass?4:3));
 const mesh=inst(geo,mat,n,o.ink??!mass,false);tint(mesh,colors,seed,.04);
 const fade=mass?new THREE.InstancedBufferAttribute(new Float32Array(n).fill(1),1):null;if(fade){fade.setUsage(THREE.DynamicDrawUsage);mesh.geometry=geo.clone();mesh.geometry.setAttribute('aFade',fade);mesh.renderOrder=1;}
 const group=new THREE.Group();group.add(mesh);const O=V(o.origin),D=o.dir?V(o.dir).normalize():new THREE.Vector3(0,1,0),W=o.wind?V(o.wind):new THREE.Vector3();
 const sp=o.spread??[.4,.3,.4];const OFF:THREE.Vector3[]=[],DIR:THREE.Vector3[]=[],SPD:number[]=[],SZ:number[]=[],LF:number[]=[],BT:number[]=[];
 const coreF=mass?(o.core??.3):0;
 for(let i=0;i<n;i++){const r=(q:number)=>R(seed,i,q);const core=r(15)<coreF;OFF.push(new THREE.Vector3((r(1)-.5)*2*sp[0],(r(2)-.5)*2*sp[1]*(core?.4:1),(r(3)-.5)*2*sp[2]*(core?.5:1)));DIR.push(coneDir(new THREE.Vector3(),D,o.coneSpread??.7,r(4),r(5)));
  SPD.push(range(o.out??[1.5,5],r(6))*(core?.75:1));SZ.push(range(o.size??(mass?[.8,1.8]:[.45,1.1]),r(7))*(core?1.2:1));LF.push(Math.round(range(lifeR,r(8))*(core?1.12:1)));BT.push(o.loop?r(9)*LF[i]:Math.pow(r(9),1.5)*stag);}
 const POS:THREE.Vector3[]=Array.from({length:n},()=>new THREE.Vector3()),SC:number[]=new Array(n).fill(0),order=Array.from({length:n},(_,i)=>i),M:THREE.Matrix4[]=Array.from({length:n},()=>new THREE.Matrix4()),FA:number[]=new Array(n).fill(0);
 const cen=new THREE.Vector3(),ext=new THREE.Vector3();
 function write(cam?:THREE.Vector3){
  if(cam)order.sort((a,b)=>(SC[b]>0?POS[b].distanceToSquared(cam):-1)-(SC[a]>0?POS[a].distanceToSquared(cam):-1)||a-b);
  for(let k=0;k<n;k++){const i=order[k];if(SC[i]<=0)mesh.setMatrixAt(k,Z);else mesh.setMatrixAt(k,M[i]);if(fade)fade.setX(k,FA[i]);
   if(mass)mesh.setColorAt(k,_col.set(colors[Math.floor(R(seed,i,91)*colors.length)]).multiplyScalar(1+(R(seed,i,92)-.5)*.08));}
  mesh.instanceMatrix.needsUpdate=true;if(fade)fade.needsUpdate=true;if(mass&&mesh.instanceColor)mesh.instanceColor.needsUpdate=true;}
 function update(f:number){let wsum=0;cen.set(0,0,0);
  for(let i=0;i<n;i++){SC[i]=0;let age=f-o.at-BT[i];
  if(o.loop){if(age<0)continue;age=age%LF[i];if(o.until!==undefined&&f-age>o.until)continue;}
  if(age<0||age>=LF[i])continue;
  const x=age/LF[i],t=age/FPS,dec=(1-Math.exp(-3*t))/3;
  _p.copy(O).add(OFF[i]).addScaledVector(DIR[i],SPD[i]*dec).add(_a.set(W.x*t,rise*t+W.y*t,W.z*t));
  let s:number;
  if(mass){s=SZ[i]*(x<grow?1-Math.pow(1-x/grow,3):1)*((1-(o.swell??.5)/2)+(o.swell??.5)*x)*(x>.75?1-.25*(x-.75)/.25:1);FA[i]=x>.55?1-Math.pow((x-.55)/.45,1.4):1;}
  else s=SZ[i]*(x<grow?1-Math.pow(1-x/grow,3):1)*(x>.6?1-Math.pow((x-.6)/.4,1.6):1)*((1-(o.swell??.3)/2)+(o.swell??.3)*x);// pop in, swell, shrink away
  if(s<=1e-4)continue;
  _q.setFromEuler(_e.set(R(seed,i,10)*6,R(seed,i,11)*6+t*.5,0));M[i].compose(_p,_q,_s.set(s*(.85+.3*R(seed,i,12)),s*(.75+.25*R(seed,i,13)),s*(.85+.3*R(seed,i,14))));
  POS[i].copy(_p);SC[i]=s;const wgt=s*s*s*(FA[i]||1);cen.addScaledVector(_p,wgt);wsum+=wgt;}
  if(mass&&wsum>0){cen.multiplyScalar(1/wsum);ext.set(0,0,0);let ms=0;for(let i=0;i<n;i++)if(SC[i]>0){const wgt=SC[i]*SC[i]*SC[i];ext.x+=wgt*(POS[i].x-cen.x)**2;ext.y+=wgt*(POS[i].y-cen.y)**2;ext.z+=wgt*(POS[i].z-cen.z)**2;ms+=wgt*SC[i];}
   ext.multiplyScalar(1/wsum);ms/=wsum;ext.set(Math.sqrt(ext.x)*1.5+ms,Math.sqrt(ext.y)*1.5+ms,Math.sqrt(ext.z)*1.5+ms);
   const u=(mat as THREE.ShaderMaterial).uniforms;u.uCentre.value.copy(cen);u.uExt.value.copy(ext);}
  write(o.camera?o.camera.getWorldPosition(_cp):undefined);}
 return {group,update,mesh,sort:(cam:THREE.Vector3)=>write(cam)};}
const _col=new THREE.Color(),_cp=new THREE.Vector3();
// DUST: low landing/footstep puffs that spread along the ground. Example: dust({at:LAND,origin:[0,.05,0],count:12})
export function dust(o:{at:number,origin:P,count?:number,size?:[number,number],radius?:number,colors?:string[],seed?:number,ink?:boolean}){
 return smoke({at:o.at,origin:o.origin,dir:[0,.12,0],coneSpread:1.5,count:o.count??14,size:o.size??[.18,.42],spread:[.15,.02,.15],out:[(o.radius??1.2)*1.6,(o.radius??1.2)*3],rise:.25,life:[16,30],stagger:3,
  colors:o.colors??['#e8d8b8','#d8c49c','#f0e4cc'],seed:o.seed??4,ink:o.ink,grow:.3});}

// =================================================================================================
// FIRE: stylised flame tongues (cel flame shader, HDR core -> bloom), flicker, embers, optional point light that
// lights the surroundings. Tongues cycle (grow, lift off, shrink) at different rates — a pure function of f.
//  area: [width, depth] of the burning footprint. height: flame height at full size. grow: frames to reach full size.
//  until/out: fire dies over `out` frames after `until`. light: point-light power (0 = none).
// Example: const F=fire({at:150,origin:[-7.5,1.2,-4.6],area:[1,1],height:2.2,light:60}); scene.add(F.group);
export function fire(o:{at:number,origin:P,area?:[number,number],height?:number,count?:number,grow?:number,until?:number,out?:number,light?:number,lightRange?:number,lightColor?:string,
 embers?:number,wind?:P,seed?:number,ink?:boolean,core?:[number,number,number],mid?:[number,number,number],rim?:[number,number,number]}){
 const n=o.count??26,seed=o.seed??5,H=o.height??1.8,grow=o.grow??18,ar=o.area??[.8,.8],ne=o.embers??40,W=o.wind?V(o.wind):new THREE.Vector3(.15,0,0);
 const group=new THREE.Group();const mesh=inst(flameGeometry(),flameMaterial(o),n,o.ink??false);mesh.renderOrder=2;group.add(mesh);
 const em=inst(new THREE.OctahedronGeometry(.05,0),hot(6,2.6,.5),ne,false);group.add(em);
 const O=V(o.origin);const light=new THREE.PointLight(o.lightColor??'#ff8a30',0,o.lightRange??14,1.4);light.position.copy(O).add(new THREE.Vector3(0,H*.5,0));if(o.light)group.add(light);
 const BX:number[]=[],BZ:number[]=[],PER:number[]=[],PH:number[]=[],WD:number[]=[],HT:number[]=[];
 for(let i=0;i<n;i++){const r=(q:number)=>R(seed,i,q);const cen=i<Math.ceil(n*.3);// central tall tongues + ring of smaller ones
  BX.push((r(1)-.5)*ar[0]*(cen?.4:1));BZ.push((r(2)-.5)*ar[1]*(cen?.4:1));PER.push(10+r(3)*10);PH.push(r(4));WD.push((cen?.55:.32)+r(5)*.22);HT.push(cen?.8+r(6)*.4:.3+r(6)*.45);}
 const level=(f:number)=>{const a=f-o.at;if(a<0)return 0;let s=1-Math.pow(1-clamp(a/grow),2);if(o.until!==undefined&&f>o.until)s*=1-clamp((f-o.until)/(o.out??20));return s;};
 function update(f:number){const L=level(f);const tt=(f-o.at)/FPS;
  for(let i=0;i<n;i++){if(L<=0){mesh.setMatrixAt(i,Z);continue;}const c=((f/PER[i]+PH[i])%1);// cycle 0..1
   const h=H*HT[i]*L*(.75+.45*Math.sin(Math.PI*c)),w=H*.55*WD[i]*L*(1-.55*c)*(.85+.15*Math.sin(f*.9+i));
   const lift=c>.55?Math.pow((c-.55)/.45,1.5)*H*.55*L:0;// tongue tears off and rises
   _p.set(O.x+BX[i]*(1-.3*c)+W.x*c*h,O.y+lift,O.z+BZ[i]*(1-.3*c)+W.z*c*h);
   _q.setFromEuler(_e.set(Math.sin(f*.37+i*2.1)*.12+W.z*.4,R(seed,i,8)*6,-Math.sin(f*.41+i*1.7)*.12-W.x*.4));
   const sh=c>.55?1-(c-.55)/.45*.85:1;_m.compose(_p,_q,_s.set(w*sh,h*sh,w*sh));mesh.setMatrixAt(i,_m);}
  mesh.instanceMatrix.needsUpdate=true;
  for(let i=0;i<ne;i++){const per=24+R(seed,i,30)*30;if(L<=0){em.setMatrixAt(i,Z);continue;}const a=(f+R(seed,i,31)*per)%per/per;
   _p.set(O.x+(R(seed,i,32)-.5)*ar[0]+Math.sin(f*.2+i)*.3*a+W.x*a*3,O.y+H*.3+a*H*2.2,O.z+(R(seed,i,33)-.5)*ar[1]+W.z*a*3);
   const s=L*(1-a)*(.6+R(seed,i,34)*.8);_m.compose(_p,_q.setFromEuler(_e.set(f*.3+i,f*.2,0)),_s.set(s,s*2.2,s));em.setMatrixAt(i,_m);}
  em.instanceMatrix.needsUpdate=true;
  light.intensity=(o.light??0)*L*(.82+.12*Math.sin(f*1.7)+.08*Math.sin(f*3.1+1.3));void tt;}
 return {group,update,light,level};}

// =================================================================================================
// SPARKS: short-lived HDR streaks (stretched along velocity), gravity, bloom. Default 80.
// Example: sparks({at:HIT,origin:[1,1.1,-5.9],dir:[0,.6,1],count:90})
export function sparks(o:{at:number,origin:P,dir?:P,count?:number,spread?:number,speed?:[number,number],life?:[number,number],color?:[number,number,number],gravity?:number,seed?:number,stretch?:number}){
 const n=o.count??80,seed=o.seed??6,g=o.gravity??7,k=1.2,str=o.stretch??.05;const c=o.color??[7,3.6,.9];
 const mesh=inst(new THREE.BoxGeometry(1,1,1),hot(c[0],c[1],c[2]),n,false);const group=new THREE.Group();group.add(mesh);
 const O=V(o.origin),D=o.dir?V(o.dir).normalize():new THREE.Vector3(0,1,0);const V0:THREE.Vector3[]=[],LF:number[]=[];
 for(let i=0;i<n;i++){V0.push(coneDir(new THREE.Vector3(),D,o.spread??1.1,R(seed,i,1),R(seed,i,2),.8).multiplyScalar(range(o.speed??[4,14],R(seed,i,3))));LF.push(range(o.life??[8,22],R(seed,i,4)));}
 function update(f:number){const a=f-o.at;for(let i=0;i<n;i++){if(a<0||a>LF[i]){mesh.setMatrixAt(i,Z);continue;}const t=a/FPS;fly(_p,O,V0[i],t,g,k);vel(_v,V0[i],t,g,k);
  const sp=_v.length();_q.setFromUnitVectors(ZAX,_v.normalize());const th=.035*(1-a/LF[i])+.008;_m.compose(_p,_q,_s.set(th,th,Math.max(.06,sp*str)));mesh.setMatrixAt(i,_m);}
  mesh.instanceMatrix.needsUpdate=true;}
 return {group,update,mesh};}

// =================================================================================================
// SPLASH: water crown (ink-outlined toon sheet that rises and collapses), a central jet, foam ring and droplets.
// Example: splash({at:SPL,origin:[-6,-.6,-20],size:1.5})
export function splash(o:{at:number,origin:P,size?:number,drops?:number,color?:string,seed?:number,ink?:boolean,life?:number}){
 const S=o.size??1,n=o.drops??70,seed=o.seed??7,life=o.life??40,col=o.color??'#e8f8ff';const group=new THREE.Group();const O=V(o.origin);group.position.copy(O);
 const prof:THREE.Vector2[]=[];for(let i=0;i<=8;i++){const y=i/8;prof.push(new THREE.Vector2(.55+.45*Math.pow(y,1.6),y));}
 const crownGeo=new THREE.LatheGeometry(prof,28);{const p=crownGeo.attributes.position;for(let i=0;i<p.count;i++){if(p.getY(i)>.99){const a=Math.atan2(p.getZ(i),p.getX(i));p.setY(i,1+.35*Math.max(0,Math.sin(a*7)));}}crownGeo.computeVertexNormals();}
 const mat=toon(col,.25,{side:THREE.DoubleSide});const crown=new THREE.Mesh(crownGeo,mat);const jet=new THREE.Mesh(flameGeometry(),mat);const foam=new THREE.Mesh(new THREE.TorusGeometry(1,.18,8,32),toon('#ffffff',.3));foam.rotation.x=Math.PI/2;
 for(const m of[crown,jet,foam]){if(o.ink===false)m.layers.set(NO);group.add(m);}
 const drops=inst(new THREE.IcosahedronGeometry(.5,1),toon(col,.3),n,false);group.add(drops);const V0:THREE.Vector3[]=[];
 for(let i=0;i<n;i++){const a=R(seed,i,1)*Math.PI*2,up=range([4,9],R(seed,i,2))*Math.sqrt(S),out=range([1,4],R(seed,i,3))*Math.sqrt(S);V0.push(new THREE.Vector3(Math.cos(a)*out,up,Math.sin(a)*out));}
 function update(f:number){const a=f-o.at,x=a/life;const on=a>=0&&a<life;crown.visible=jet.visible=foam.visible=on;
  if(on){const h=S*1.6*Math.sin(Math.PI*Math.min(1,x*1.6))*(x<.62?1:0),r=S*(.5+1.1*Math.pow(x,.5));crown.scale.set(r,Math.max(.001,h),r);crown.visible=h>.01;
   const jx=clamp((x-.25)/.6);const jh=S*2.4*Math.sin(Math.PI*jx);jet.scale.set(S*.35*(1-jx*.5),Math.max(.001,jh),S*.35*(1-jx*.5));jet.visible=jh>.02;
   const fr=S*(.6+1.6*Math.pow(x,.6));foam.scale.set(fr,fr,Math.max(.01,1-x)*S);}
  for(let i=0;i<n;i++){const t=(a-R(seed,i,5)*4)/FPS;if(t<0){drops.setMatrixAt(i,Z);continue;}fly(_p,_a.set(0,.1,0),V0[i],t,9.8,.3);if(_p.y<-.2){drops.setMatrixAt(i,Z);continue;}
   vel(_v,V0[i],t,9.8,.3);const s=S*.13*(.5+R(seed,i,6));_q.setFromUnitVectors(YAX,_v.clone().normalize());_m.compose(_p,_q,_s.set(s,s*(1+_v.length()*.12),s));drops.setMatrixAt(i,_m);}
  drops.instanceMatrix.needsUpdate=true;}
 return {group,update};}

// =================================================================================================
// TRAIL: smoke puffs left behind a moving object. path(f) gives the object's position at frame f (or null when it
// does not exist; it is also called with fractional frames). Puffs are emitted every `every` frames (fractions OK:
// .33 = three per frame, so fast shots leave a continuous streak, not beads) at the path position of that frame (they stay in the
// world, swell and shrink), so the trail is a pure function of f. Optional hot core puffs for a burning shot.
// Example: trail({path:f=>chase.subject(f),count:26,size:.32})
export function trail(o:{path:(f:number)=>THREE.Vector3|null,count?:number,every?:number,size?:number,life?:number,colors?:string[],drift?:P,ink?:boolean,seed?:number}){
 const n=o.count??24,ev=o.every??1,life=o.life??n*ev,sz=o.size??.3,seed=o.seed??8,D=o.drift?V(o.drift):new THREE.Vector3(0,.4,0);
 const mesh=inst(new THREE.IcosahedronGeometry(1,2),toon('#ffffff',.18),n,o.ink??true);tint(mesh,o.colors??['#ffffff','#eeeae6'],seed,.04);const group=new THREE.Group();group.add(mesh);
 function update(f:number){const base=Math.floor(f/ev)*ev;for(let i=0;i<n;i++){const e=base-i*ev,age=f-e;const p=age<life?o.path(e):null;if(!p){mesh.setMatrixAt(i,Z);continue;}
  const x=age/life;const s=sz*(.7+.8*Math.pow(x,.5))*(x>.7?1-(x-.7)/.3:1);_p.copy(p).addScaledVector(D,age/FPS).add(_a.set((R(seed,e,1)-.5)*.15,(R(seed,e,2)-.5)*.15,0));
  _m.compose(_p,_q.setFromEuler(_e.set(e,e*.7,0)),_s.setScalar(Math.max(s,1e-4)));mesh.setMatrixAt(i,_m);}
  mesh.instanceMatrix.needsUpdate=true;}
 return {group,update,mesh};}

// =================================================================================================
// FLASH: cartoon impact/muzzle star (spiky HDR ball that pops and shrinks) + a point light burst.
// Example: flash({at:HIT,origin:[1,1.1,-5.9],size:1.6,light:120})
export function flash(o:{at:number,origin:P,size?:number,frames?:number,light?:number,color?:[number,number,number],seed?:number}){
 const S=o.size??1,N=o.frames??6,c=o.color??[8,5.5,2.2];const group=new THREE.Group();group.position.copy(V(o.origin));
 const star=new THREE.Mesh(starGeometry(),hot(c[0],c[1],c[2]));star.layers.set(NO);const core=new THREE.Mesh(new THREE.IcosahedronGeometry(.6,2),hot(12,11,9));core.layers.set(NO);group.add(star,core);
 const light=new THREE.PointLight('#ffc070',0,16,1.5);if(o.light)group.add(light);
 function update(f:number){const a=f-o.at,on=a>=0&&a<N;star.visible=core.visible=on;light.intensity=0;if(!on)return;const x=a/N;const s=S*(a<1?.7:1.15-x*.9);star.scale.setScalar(s);core.scale.setScalar(s*.75*(1-x));
  star.rotation.set(o.at+a*.3,(o.seed??0)+a*.5,0);light.intensity=(o.light??0)*(1-x);}
 return {group,update,light};}

// Convenience: bundle effects so a film adds/updates them together.
export function fxSet(...items:{group:THREE.Object3D,update:(f:number)=>void}[]){const group=new THREE.Group();for(const it of items)group.add(it.group);return {group,update:(f:number)=>{for(const it of items)it.update(f);},items};}
