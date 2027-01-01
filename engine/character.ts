import * as THREE from 'three';
// Original cast. Real 3D bean bodies and heads; the face is painted onto the curved head so it turns with the volume.
// All acting is authored in absolute frames (see Track), never as a fraction of shot length.
export const NOINK=3;
const INK='#20142a';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const clamp=(x:number,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=(x:number)=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10);};
const L=(a:number,b:number,t:number)=>a+(b-a)*t;
const hash=(n:number)=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);};

// ---------- expressions ----------
export type Face={wink:number,open:number,lid:number,ring:number,arc:number,gx:number,gy:number,brow:number,browTilt:number,browAsym:number,shape:number,mw:number,mOpen:number,mCurve:number,wave:number,mTilt:number,mx:number,sweat:number,blush:number};
// Mouth shapes: 0 line, 1 open smile with a teeth band and tongue, 2 clenched teeth with a few broad teeth, 3 round O.
const BASE:Face={wink:0,open:1,lid:.42,ring:0,arc:0,gx:0,gy:0,brow:0,browTilt:0,browAsym:0,shape:0,mw:.08,mOpen:0,mCurve:.012,wave:0,mTilt:0,mx:0,sweat:0,blush:0};
export const FACES:Record<string,Partial<Face>>={
 neutral:{lid:.5,mw:.05,mCurve:.004},
 deadpan:{lid:.64,mw:.045,mCurve:0,brow:-.12},
 smug:{lid:.58,brow:-.08,browAsym:.55,mw:.07,mCurve:.024,mTilt:.2,mx:.03},
 smile:{lid:.26,brow:.1,mw:.08,mCurve:.03},
 content:{arc:1,mw:.08,mCurve:.032,brow:.14},
 chew:{arc:1,shape:3,mw:.036,mOpen:.022,brow:.14},
 proud:{arc:1,mw:.09,mCurve:.036,brow:.2,blush:.35},
 grin:{arc:1,shape:1,mw:.13,mOpen:.11,mCurve:.02,brow:.22,blush:.25},
 beam:{lid:.1,brow:.3,shape:1,mw:.125,mOpen:.1,mCurve:.02},
 alert:{lid:.18,brow:.34,mw:.036,mCurve:0},
 shock:{lid:0,ring:1,brow:.7,shape:3,mw:.055,mOpen:.085},
 panic:{lid:0,ring:1,brow:.6,browTilt:.5,shape:2,mw:.115,mOpen:.044,mCurve:-.014,sweat:1},
 worry:{lid:.14,ring:.5,brow:.46,browTilt:.55,mw:.06,wave:1,mCurve:-.008,sweat:1},
 sheepish:{lid:.36,brow:.26,browTilt:.5,shape:2,mw:.085,mOpen:.03,mCurve:.016,sweat:.8,blush:.7,gy:.03},
 shame:{lid:.72,brow:.16,browTilt:.65,mw:.04,mCurve:-.016,gy:.05,blush:.9},
 think:{lid:.34,brow:.2,browAsym:.85,mw:.04,mCurve:.006,mTilt:-.2,mx:.04,gx:.05,gy:-.05},
 idea:{lid:0,ring:.7,brow:.7,shape:1,mw:.12,mOpen:.1,mCurve:.02},
 strain:{lid:.5,brow:.26,browTilt:.7,shape:2,mw:.105,mOpen:.038,mCurve:-.02,sweat:1},
 wink:{lid:.34,wink:1,brow:.08,browAsym:.6,mw:.08,mCurve:.03,mTilt:.18,mx:.03},
 cry:{arc:1,shape:3,mw:.07,mOpen:.075,brow:.3,browTilt:.6},
 glare:{lid:.5,brow:-.5,browTilt:-.6,shape:2,mw:.1,mOpen:.034,mCurve:-.016},
 grief:{lid:.62,brow:.3,browTilt:.8,mw:.05,mCurve:-.022,wave:.5,gy:.05},
 unimpressed:{lid:.7,brow:-.2,browAsym:.32,mw:.042,mCurve:-.005,mTilt:.12},
};

// v5.2 opt-ins (all default off = identical paint): stache 'neat' (full gentleman's mustache drawn over the mouth, colour stacheColor),
// browThick/browColor, eyeScale [-x eye, +x eye] (magnified-eye gags), and mouth shape 4 = speech (Bean.mouth drives it).
export type FaceOpt={lips?:string,stache?:boolean|'neat',stacheColor?:string,glasses?:boolean,beard?:string,sparkle?:boolean,lashes?:boolean,freckles?:boolean,nose?:string,browY?:number,browRange?:number,browThick?:number,browColor?:string,eyeScale?:[number,number]};
export function paintFace(c:CanvasRenderingContext2D,f:Face,skin:string,opt:FaceOpt){
 const S=512,W=470,cx=S/2,cy=S/2-4;const X=(x:number)=>cx+x*W,Y=(y:number)=>cy+y*W;
 c.fillStyle=skin;c.fillRect(0,0,S,S);
 const g=c.createRadialGradient(cx-30,cy-60,120,cx,cy,300);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(1,'rgba(150,120,170,.20)');c.fillStyle=g;c.fillRect(0,0,S,S);const hs=c.createLinearGradient(0,0,0,150);hs.addColorStop(0,'rgba(120,90,170,.34)');hs.addColorStop(1,'rgba(120,90,170,0)');c.fillStyle=hs;c.fillRect(0,0,S,150);
 if(f.blush>0){c.fillStyle=`rgba(232,84,84,${.42*f.blush})`;for(const s of[-1,1]){c.beginPath();c.ellipse(X(s*.2+f.gx*.5),Y(.075),.075*W,.04*W,0,0,7);c.fill();}}
 c.lineCap='round';c.lineJoin='round';c.strokeStyle=INK;c.fillStyle=INK;
 const slide=f.gx*.75;
 for(const s of[-1,1]){
  const ex=s*.135+slide,ey=f.gy*.6;
  const shut=1-f.open;
  // eyeScale: the whole eye (lids, pupils, sparkle) scales about its own centre; the brow lifts clear of it.
  const es=opt.eyeScale?opt.eyeScale[s<0?0:1]:1;if(es!==1){c.save();c.translate(X(ex),Y(ey));c.scale(es,es);c.translate(-X(ex),-Y(ey));}
  if(f.arc>.5||(f.wink>.5&&s<0)){c.lineWidth=.026*W;c.beginPath();c.moveTo(X(ex-.075),Y(ey+.015));c.quadraticCurveTo(X(ex),Y(ey-.075),X(ex+.075),Y(ey+.015));c.stroke();}
  else if(shut>.8){c.lineWidth=.024*W;c.beginPath();c.moveTo(X(ex-.08),Y(ey));c.quadraticCurveTo(X(ex),Y(ey+.02),X(ex+.08),Y(ey));c.stroke();}
  else if(f.ring>.25){
   const r=L(.06,.102,f.ring);c.fillStyle='#fffdf8';c.lineWidth=.02*W;c.beginPath();c.ellipse(X(ex),Y(ey),r*W,r*W*f.open,0,0,7);c.fill();c.stroke();
   c.fillStyle=INK;c.beginPath();c.ellipse(X(ex+f.gx*.5),Y(ey+f.gy*.5),.034*W,.034*W*f.open,0,0,7);c.fill();
   if(opt.sparkle&&f.open>.4){c.fillStyle='#fff';c.beginPath();c.arc(X(ex+f.gx*.5+.012),Y(ey+f.gy*.5-.014),.011*W,0,7);c.fill();}
  }else{
   const rx=.056,ry=.07*f.open,top=ey-ry+2*ry*f.lid*.8;
   c.save();c.beginPath();c.rect(X(ex-.15),Y(top),.3*W,.3*W);c.clip();c.fillStyle=INK;c.beginPath();c.ellipse(X(ex+f.gx*.2),Y(ey+f.gy*.3),rx*W,ry*W,0,0,7);c.fill();if(opt.sparkle&&f.open>.4){c.fillStyle='#fff';c.beginPath();c.arc(X(ex+f.gx*.2+.018),Y(ey+f.gy*.3-.026),.017*W,0,7);c.fill();c.beginPath();c.arc(X(ex+f.gx*.2-.016),Y(ey+f.gy*.3+.024),.007*W,0,7);c.fill();}c.restore();
   if(opt.lashes&&f.open>.3&&f.arc<.5){c.strokeStyle=INK;c.lineWidth=.014*W;for(const k of[0,1]){c.beginPath();c.moveTo(X(ex+s*(.045+k*.018)),Y(top+.012+k*.014));c.lineTo(X(ex+s*(.085+k*.022)),Y(top-.02+k*.016));c.stroke();}}
   if(f.lid>.12){c.lineWidth=.021*W;c.beginPath();c.moveTo(X(ex-.09),Y(top+s*.004));c.lineTo(X(ex+.09),Y(top-s*.004));c.stroke();}
  }
  if(es!==1)c.restore();
  if(opt.freckles&&s>0){c.fillStyle='rgba(176,96,70,.55)';for(const sd of[-1,1])for(const [dx,dy] of [[0,0],[.035,.018],[-.03,.022],[.012,.045]]){c.beginPath();c.arc(X(sd*.215+dx+slide*.5),Y(.08+dy),.009*W,0,7);c.fill();}}
  let by=-.185+(opt.browY||0)+ey-f.brow*.075*(opt.browRange??1)+s*f.browAsym*.035;const tilt=-s*f.browTilt*.05;if(es!==1)by-=(es-1)*.06;
  // Tapered brow: thick in the middle, fine at both ends. browThick thickens it (and widens it a little).
  if(opt.browThick===undefined||opt.browThick===1){c.fillStyle=opt.browColor||INK;c.beginPath();c.moveTo(X(ex-.078),Y(by+tilt+.008));c.quadraticCurveTo(X(ex),Y(by-.052),X(ex+.078),Y(by-tilt+.008));c.quadraticCurveTo(X(ex),Y(by+.004),X(ex-.078),Y(by+tilt+.008));c.fill();}
  else{const bt=opt.browThick,bw=.078*(1+(bt-1)*.28);c.fillStyle=opt.browColor||INK;c.beginPath();c.moveTo(X(ex-bw),Y(by+tilt+.008));c.quadraticCurveTo(X(ex),Y(by-.052*bt),X(ex+bw),Y(by-tilt+.008));c.quadraticCurveTo(X(ex),Y(by+.004+.012*(bt-1)),X(ex-bw),Y(by+tilt+.008));c.fill();}
 }
 if(opt.glasses){c.strokeStyle=INK;c.lineWidth=.017*W;for(const s of[-1,1]){c.beginPath();c.arc(X(s*.135+slide),Y(f.gy*.6),.128*W,0,7);c.stroke();}c.beginPath();c.moveTo(X(slide-.012),Y(f.gy*.6-.01));c.lineTo(X(slide+.012),Y(f.gy*.6-.01));c.stroke();}
 if(opt.nose==='line'){c.strokeStyle=INK;c.lineWidth=.018*W;c.beginPath();c.moveTo(X(slide*.8+.012),Y(.06));c.quadraticCurveTo(X(slide*.8+.045),Y(.115),X(slide*.8-.01),Y(.12));c.stroke();}
 const mx=f.mx+slide,my=.205+f.gy*.5,w=f.mw,t=f.mTilt,cv=f.mCurve,o=f.mOpen,shape=Math.round(f.shape);
 if(opt.beard){c.fillStyle=opt.beard;c.beginPath();c.moveTo(X(-.42),Y(.02));c.quadraticCurveTo(X(-.3),Y(.13),X(mx-.12),Y(my-.09));c.quadraticCurveTo(X(mx),Y(my-.04),X(mx+.12),Y(my-.09));c.quadraticCurveTo(X(.3),Y(.13),X(.42),Y(.02));c.lineTo(X(.46),Y(.56));c.lineTo(X(-.46),Y(.56));c.closePath();c.fill();c.strokeStyle='rgba(20,10,10,.3)';c.lineWidth=.008*W;for(let i=-9;i<=9;i++){c.beginPath();c.moveTo(X(i*.045),Y(.3));c.lineTo(X(i*.05),Y(.48));c.stroke();}c.fillStyle='#ffeee0';c.beginPath();c.ellipse(X(mx),Y(my+.02),(w+.05)*W,.055*W,0,0,7);c.fill();}
 if(opt.stache&&opt.stache!=='neat'){c.fillStyle=INK;c.beginPath();c.moveTo(X(mx),Y(my-.085));c.quadraticCurveTo(X(mx-.09),Y(my-.1),X(mx-.145),Y(my-.045));c.quadraticCurveTo(X(mx-.07),Y(my-.065),X(mx),Y(my-.058));c.quadraticCurveTo(X(mx+.07),Y(my-.065),X(mx+.145),Y(my-.045));c.quadraticCurveTo(X(mx+.09),Y(my-.1),X(mx),Y(my-.085));c.fill();}
 c.strokeStyle=INK;c.lineCap='round';c.lineJoin='round';
 const inside='#5c222b',tooth='#fffdf8';
 if(shape===1){
  // Open smile: corners lifted, flat-ish top, deep round bottom. One clean teeth band, tongue below.
  const lx=mx-w,rx=mx+w,cy2=my-cv,ly=cy2+t*-w,ry=cy2+t*w,sag=.012;
  const path=()=>{c.beginPath();c.moveTo(X(lx),Y(ly));c.quadraticCurveTo(X(mx),Y(my+sag),X(rx),Y(ry));c.bezierCurveTo(X(rx-.01),Y(my+o*1.05),X(lx+.01),Y(my+o*1.05),X(lx),Y(ly));c.closePath();};
  c.fillStyle=inside;path();c.fill();
  c.save();path();c.clip();
  c.fillStyle='#e0566a';c.beginPath();c.ellipse(X(mx),Y(my+o*.96),w*.62*W,o*.46*W,0,0,7);c.fill();
  c.fillStyle=tooth;c.beginPath();c.moveTo(X(lx-.02),Y(ly-.03));c.lineTo(X(rx+.02),Y(ry-.03));c.lineTo(X(rx+.02),Y(ry+o*.3));c.quadraticCurveTo(X(mx),Y(my+o*.5),X(lx-.02),Y(ly+o*.3));c.closePath();c.fill();
  c.restore();c.lineWidth=.024*W;path();c.stroke();
  for(const[s,y] of [[-1,ly],[1,ry]]){c.lineWidth=.018*W;c.beginPath();c.arc(X(mx+s*(w+.012)),Y(y-.004),.022*W,s>0?-1.1:Math.PI-.9,s>0?.9:Math.PI+1.1);c.stroke();}
 }else if(shape===2){
  // Clenched teeth: a rounded bar of a few broad teeth, never a comb.
  const h=o,n=w>.15?5:4,bend=(x:number)=>-cv*(1-(x/w)**2)*-1;
  const path=()=>{c.beginPath();const steps=12;c.moveTo(X(mx-w),Y(my-h*.6-cv+t*-w));for(let i=0;i<=steps;i++){const x=-w+2*w*i/steps;c.lineTo(X(mx+x),Y(my-h-bend(x)*-1-cv*.2+t*x-.012*Math.sin(Math.PI*i/steps)));}c.quadraticCurveTo(X(mx+w+.02),Y(my+t*w-cv),X(mx+w),Y(my+h*.6-cv+t*w));for(let i=steps;i>=0;i--){const x=-w+2*w*i/steps;c.lineTo(X(mx+x),Y(my+h-bend(x)*-1-cv*.2+t*x+.012*Math.sin(Math.PI*i/steps)));}c.quadraticCurveTo(X(mx-w-.02),Y(my+t*-w-cv),X(mx-w),Y(my-h*.6-cv+t*-w));c.closePath();};
  c.fillStyle=tooth;path();c.fill();c.save();path();c.clip();c.lineWidth=.014*W;
  for(let i=1;i<n;i++){const x=-w+2*w*i/n;c.beginPath();c.moveTo(X(mx+x),Y(my-.2));c.lineTo(X(mx+x),Y(my+.2));c.stroke();}
  c.beginPath();c.moveTo(X(mx-w-.03),Y(my-cv*.4+t*-w));c.quadraticCurveTo(X(mx),Y(my+cv*.5),X(mx+w+.03),Y(my-cv*.4+t*w));c.stroke();c.restore();
  c.lineWidth=.024*W;path();c.stroke();
 }else if(shape===3){
  c.fillStyle=inside;c.beginPath();c.ellipse(X(mx),Y(my+o*.35),w*W,o*W*.82,0,0,7);c.fill();
  c.save();c.clip();c.fillStyle='#e0566a';c.beginPath();c.ellipse(X(mx),Y(my+o*1.1),w*.8*W,o*.6*W,0,0,7);c.fill();c.restore();
  c.lineWidth=.024*W;c.beginPath();c.ellipse(X(mx),Y(my+o*.35),w*W,o*W*.82,0,0,7);c.stroke();
 }else if(shape===4){
  // Speech (v5.2): the closed-mouth line is the upper lip; the jaw drops by o with a rounded lower lip. Upper teeth band + tongue.
  const N=16,up=(u:number)=>my+t*(w*u)-cv*(u*u)+cv*.45,lo=(u:number)=>up(u)+o*Math.pow(Math.max(0,1-u*u),.62);
  const path=()=>{c.beginPath();for(let i=0;i<=N;i++){const u=-1+2*i/N;i?c.lineTo(X(mx+w*u),Y(up(u))):c.moveTo(X(mx+w*u),Y(up(u)));}for(let i=N;i>=0;i--){const u=-1+2*i/N;c.lineTo(X(mx+w*u),Y(lo(u)));}c.closePath();};
  c.fillStyle=inside;path();c.fill();c.save();path();c.clip();
  c.fillStyle='#d9586a';c.beginPath();c.ellipse(X(mx),Y(up(0)+o*1.05),w*.62*W,o*.52*W,0,0,7);c.fill();
  c.fillStyle=tooth;c.beginPath();for(let i=0;i<=N;i++){const u=-1+2*i/N;i?c.lineTo(X(mx+w*u*1.05),Y(up(u)-.01)):c.moveTo(X(mx+w*u*1.05),Y(up(u)-.01));}
  for(let i=N;i>=0;i--){const u=-1+2*i/N;c.lineTo(X(mx+w*u),Y(up(u)+Math.min(.017,o*.34)*(1-.4*u*u)));}c.closePath();c.fill();c.restore();
  c.strokeStyle=opt.lips||INK;c.lineWidth=.024*W;path();c.stroke();
 }else{
  // Closed mouth: corners lift for a smile, with small cheek ticks once it is a real smile.
  c.strokeStyle=opt.lips||INK;c.lineWidth=.026*W;c.beginPath();
  for(let i=-12;i<=12;i++){const u=i/12,x=w*u,y=my+t*x-cv*(u*u)+cv*.45+f.wave*.018*Math.sin(i*1.05);i===-12?c.moveTo(X(mx+x),Y(y)):c.lineTo(X(mx+x),Y(y));}c.stroke();
  if(false){c.strokeStyle=INK;c.lineWidth=.016*W;for(const s of[-1,1]){const y=my+t*s*w-cv*.55;c.beginPath();c.arc(X(mx+s*(w+.014)),Y(y),.022*W,s>0?-1.2:Math.PI-.9,s>0?.9:Math.PI+1.2);c.stroke();}}
 }
 if(opt.stache==='neat'){
  // Full, neatly trimmed gentleman's mustache over the upper lip: it follows the mouth tilt/offset, covers the top of a speech mouth,
  // soft rounded tips with a slight droop, a philtrum notch, fine light strands (salt and pepper) and a thin ink edge.
  const mt=(x:number)=>my+t*x,P2=(x:number,y:number)=>[X(mx+x),Y(mt(x)+y)] as [number,number];
  const q=(a:[number,number],b:[number,number])=>c.quadraticCurveTo(a[0],a[1],b[0],b[1]);
  // the lower edge stays ~.02 above the lip line so the closed mouth (and its expression) still reads under it
  const path=()=>{c.beginPath();c.moveTo(...P2(0,-.09));
   q(P2(-.082,-.12),P2(-.152,-.074));q(P2(-.2,-.05),P2(-.198,-.006));q(P2(-.122,-.02),P2(-.024,-.03));// left: full top edge, round drooping tip, lower edge
   q(P2(0,-.041),P2(.024,-.03));// philtrum notch
   q(P2(.122,-.02),P2(.198,-.006));q(P2(.2,-.05),P2(.152,-.074));q(P2(.082,-.12),P2(0,-.09));c.closePath();};
  c.fillStyle=opt.stacheColor||'#2a2224';path();c.fill();
  c.save();path();c.clip();c.lineCap='round';c.strokeStyle='rgba(255,255,255,.17)';c.lineWidth=.0055*W;
  for(let i=-11;i<=11;i++){const x=i*.0172;c.beginPath();c.moveTo(...P2(x*.55,-.092));c.quadraticCurveTo(...P2(x*.85,-.06),...P2(x*1.1,-.008));c.stroke();}
  c.strokeStyle='rgba(0,0,0,.22)';c.lineWidth=.012*W;c.beginPath();c.moveTo(...P2(-.15,-.024));c.quadraticCurveTo(...P2(0,-.046),...P2(.15,-.024));c.stroke();c.restore();
  c.strokeStyle=INK;c.lineWidth=.011*W;c.lineJoin='round';path();c.stroke();
 }
}

// ---------- geometry helpers ----------
const ramp=(()=>{const d=new Uint8Array([168,168,168,255,214,214,214,255,246,246,246,255,255,255,255,255]);const t=new THREE.DataTexture(d,4,1);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return t;})();
const ZERO=new THREE.Vector2();
export const CEL={uL:{value:new THREE.Vector3(.56,.66,.5).normalize()},uLit:{value:new THREE.Color('#fff3e4')},uShade:{value:new THREE.Color('#b3a2e8')},uEdge:{value:-.08},uRim:{value:new THREE.Color('#7f9cff')}};
const WHITE=(()=>{const t=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);t.needsUpdate=true;return t;})();
export function cel(o:{map?:THREE.Texture,color?:string,bend?:THREE.Vector2,soft?:number}){return new THREE.ShaderMaterial({uniforms:{...CEL,tMap:{value:o.map||WHITE},uCol:{value:new THREE.Color(o.color||'#ffffff')},uB:{value:o.bend||ZERO},uSoft:{value:o.soft??.035}},
 vertexShader:'uniform vec2 uB;varying vec2 vUv;varying vec3 vN;varying vec3 vV;void main(){vec3 p=position;float bq=clamp(p.y/1.1,-.2,1.3);p.x+=uB.x*bq*bq;p.z+=uB.y*bq*bq;vUv=uv;vec4 w=modelMatrix*vec4(p,1.);vN=normalize(mat3(modelMatrix)*normal);vV=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
 fragmentShader:'uniform sampler2D tMap;uniform vec3 uCol;uniform vec3 uL;uniform vec3 uLit;uniform vec3 uShade;uniform vec3 uRim;uniform float uEdge;uniform float uSoft;varying vec2 vUv;varying vec3 vN;varying vec3 vV;void main(){vec3 n=normalize(vN);vec3 t=texture2D(tMap,vUv).rgb*uCol;float s=smoothstep(uEdge-uSoft,uEdge+uSoft,dot(n,uL));vec3 c=t*mix(uShade,uLit,s);float r=pow(1.-max(dot(n,normalize(vV)),0.),3.);c+=t*uRim*r*(1.-s)*.55;gl_FragColor=vec4(c,1.);}'});}
const bendMat=<T extends THREE.Material>(m:T,b:THREE.Vector2)=>{m.onBeforeCompile=sh=>{sh.uniforms.uBend={value:b};sh.vertexShader='uniform vec2 uBend;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfloat bq=clamp(transformed.y/1.1,-.2,1.3);transformed.x+=uBend.x*bq*bq;transformed.z+=uBend.y*bq*bq;');};return m;};
const inkUniforms={px:{value:.0024}};
function inkShell(world=.022,bend=ZERO){return new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:{w:{value:world},px:inkUniforms.px,b:{value:bend}},
 // Line weight varies: heavier on the lower, shadow side of every form.
 vertexShader:'uniform float w;uniform float px;uniform vec2 b;void main(){vec3 p=position;float bq=clamp(p.y/1.1,-.2,1.3);p.x+=b.x*bq*bq;p.z+=b.y*bq*bq;vec4 m=modelViewMatrix*vec4(p,1.);vec3 n=normalize(normalMatrix*normal);float e=smoothstep(.02,.3,length(n.xy));n.z=0.;n=normalize(n+1e-5);float th=(1.+.6*dot(n.xy,vec2(.45,-.89)))*e;m.xyz+=n*max(w,px*-m.z)*th;gl_Position=projectionMatrix*m;}',
 fragmentShader:`void main(){gl_FragColor=vec4(${new THREE.Color(INK).toArray().map(v=>v.toFixed(4)).join(',')},1.);}`});}
export function outlined(mesh:THREE.Mesh,w=.022,bend=ZERO){const s=new THREE.Mesh(mesh.geometry,inkShell(w,bend));s.frustumCulled=false;mesh.add(s);return mesh;}
export function halves(points:THREE.Vector2[],zs:number,frame:[number,number,number,number],front:THREE.Material,back:THREE.Material,parent:THREE.Object3D,w=.022,bend=ZERO){
 // Two half lathes so the painted front never smears round to the back.
 const [x0,x1,y0,y1]=frame;
 for(const [i,mat] of [front,back].entries()){
  const g=new THREE.LatheGeometry(points,28,i?Math.PI/2:-Math.PI/2,Math.PI);g.scale(1,1,zs);
  const p=g.getAttribute('position'),uv=g.getAttribute('uv');for(let k=0;k<p.count;k++)uv.setXY(k,(p.getX(k)-x0)/(x1-x0),(p.getY(k)-y0)/(y1-y0));
  g.computeVertexNormals();
  const m=new THREE.Mesh(g,mat);m.castShadow=true;m.receiveShadow=true;parent.add(m);outlined(m,w,bend);
 }
}
export function ball(parent:THREE.Object3D,r:number,mat:THREE.Material,s=[1,1,1],pos=[0,0,0],w=0){const m=new THREE.Mesh(new THREE.SphereGeometry(r,24,18),mat);m.scale.set(s[0],s[1],s[2]);m.position.set(pos[0],pos[1],pos[2]);m.castShadow=true;parent.add(m);if(w)outlined(m,w/Math.max(s[0],s[1],s[2]));return m;}
export function tube(mesh:THREE.Mesh,a:THREE.Vector3,e:THREE.Vector3,b:THREE.Vector3,r:number){
 // A single soft curve through the joint: noodle limbs with no hard elbow or knee.
 const curve=new THREE.CatmullRomCurve3([a,a.clone().lerp(e,.62),e,e.clone().lerp(b,.38),b],false,'centripetal');
 mesh.geometry.dispose();mesh.geometry=new THREE.TubeGeometry(curve,18,r,10,false);mesh.children.forEach(k=>{(k as THREE.Mesh).geometry=mesh.geometry;});
}
function solve(a:THREE.Vector3,t:THREE.Vector3,u:number,l:number,pole:THREE.Vector3){
 const d0=t.clone().sub(a),dist=d0.length(),d=clamp(dist,Math.abs(u-l)+.001,u+l-.002),dir=d0.divideScalar(Math.max(dist,1e-4));
 const p=pole.clone().addScaledVector(dir,-pole.dot(dir)).normalize(),along=(u*u-l*l+d*d)/(2*d),h=Math.sqrt(Math.max(0,u*u-along*along));
 return {joint:a.clone().addScaledVector(dir,along).addScaledVector(p,h),end:a.clone().addScaledVector(dir,d),err:Math.abs(dist-d)};
}

// ---------- acting tracks ----------
// air: lifts the whole rig (hips AND feet targets) off the ground for jumps; never below 0. Rises ease-out, falls ease-in (ballistic).
// sq: squash (-1) / stretch (+1) of torso+head with volume preservation; squash also drops the hips so knees absorb.
export type Pose={bx:number,bz:number,lean:number,twist:number,tilt:number,hy:number,hp:number,hr:number,hipY:number,lh:number[],rh:number[],lf:number[],rf:number[],air:number,sq:number};
export const REST:Pose={bx:0,bz:0,lean:0,twist:0,tilt:0,hy:0,hp:0,hr:0,hipY:1.42,lh:[-.37,.03,.07],rh:[.37,.03,.07],lf:[-.15,.08,0],rf:[.15,.08,0],air:0,sq:0};
// fast: exact duration max(2,d) instead of the default >=9-frame smoothed move (hits, flinches, anticipation).
export type Key={f:number,d?:number,face?:string,pose?:Partial<Pose>,snap?:boolean,fast?:boolean};
const LAG:Record<string,number>={bx:3,bz:3,hy:0,hp:0,hr:0,lean:2,twist:2,tilt:2,hipY:2,lh:1,rh:2,lf:0,rf:0,air:0,sq:0};
const lerpArr=(a:number[],b:number[],t:number)=>a.map((v,i)=>L(v,b[i],t));
// Snappy pose-to-pose: a small wind-up before the beat, a fast arrival, a slight overshoot, then a settle.
const backOut=(t:number,o:number)=>{t=clamp(t);const u=t-1;return 1+(o+1)*u*u*u+o*u*u;};
function channel(keys:Key[],name:keyof Pose,f:number){
 const lag=LAG[name]||0,big=name==='lh'||name==='rh'||name==='hy'||name==='hp'||name==='hr',A=5,over=big?.12:.06;let val:any=REST[name];
 const direct=name==='air'||name==='sq';
 for(const k of keys){const v=k.pose?.[name];if(v===undefined)continue;
  // air/sq start exactly on their key and take exactly d frames: air is ballistic, sq is a quick smooth hit.
  if(direct){if(f<k.f)break;const t=k.snap?1:clamp((f-k.f)/Math.max(1,k.d??(name==='air'?8:3)));const e=name==='air'?((v as number)>=val?1-(1-t)*(1-t):t*t):smooth(t);val=L(val,v as number,e);continue;}
  const d=k.snap?1:k.fast?Math.max(2,k.d??4):Math.max(9,Math.round((k.d??6)*1.7)),s=k.f+(k.snap?0:lag-Math.round(d*.3));
  if(f<s-A)break;
  if(f<s){if(k.snap)break;const w=-.03*Math.sin(Math.PI*(f-s+A)/A);val=Array.isArray(v)?(val as number[]).map((x,i)=>x+((v as number[])[i]-x)*w):val+((v as number)-val)*w;break;}
  const t=k.snap?1:backOut((f-s)/d,over);
  if(Array.isArray(v)){const raw=clamp((f-s)/d);const m=lerpArr(val,v as number[],t);if(!k.snap&&raw<1&&(name==='lh'||name==='rh')){const bulge=Math.sin(Math.PI*raw)*.08;m[2]+=bulge;m[0]+=(name==='lh'?-1:1)*bulge*.5;}val=m;}else val=L(val,v as number,t);}
 return val;
}
function faceAt(keys:Key[],f:number):{face:Face,swap:number}{
 let cur:Face={...BASE},swap=-999;
 for(const k of keys){if(!k.face)continue;if(f<k.f)break;const next={...BASE,...FACES[k.face]};const t=k.snap?1:smooth((f-k.f+2)/5);const m={} as Face;for(const n of Object.keys(BASE) as (keyof Face)[])m[n]=L(cur[n],next[n],t);cur=m;swap=k.snap?-999:k.f;}
 return {face:cur,swap};
}
// Blink gaps are .5 to 2.3 s, four frames shaped half / shut / shut / half, plus one over every expression swap.
function blinkAt(f:number,seed:number,swap:number){
 let d=f-swap+1;if(d>=0&&d<4)return [.55,1,1,.55][d];
 let t=hash(seed)*40;for(let i=0;t<f+4&&i<500;i++){d=Math.floor(f-t);if(d>=0&&d<4)return [.55,1,1,.55][d];t+=15+hash(seed+i*1.7)*54;}
 return 0;
}

function hairTex(base:string){const v=document.createElement('canvas');v.width=v.height=256;const c=v.getContext('2d')!;c.fillStyle=base;c.fillRect(0,0,256,256);const l=new THREE.Color(base).lerp(new THREE.Color('#ffffff'),.09).getStyle();c.strokeStyle=l;c.lineWidth=2;c.lineCap='round';for(let i=0;i<22;i++){const x=hash(i)*256;c.beginPath();c.moveTo(x,0);c.bezierCurveTo(x+30,70,x-24,160,x+14,256);c.stroke();}const t=new THREE.CanvasTexture(v);t.colorSpace=THREE.SRGBColorSpace;return t;}
function strawTex(){const v=document.createElement('canvas');v.width=v.height=256;const c=v.getContext('2d')!;c.fillStyle='#e6c56c';c.fillRect(0,0,256,256);for(let y=0;y<256;y+=8)for(let x=0;x<256;x+=16){c.fillStyle=((x/16+y/8)%2)?'#d4ad52':'#f2d88a';c.fillRect(x,y,14,6);}c.strokeStyle='rgba(120,80,20,.5)';c.lineWidth=1;for(let y=0;y<256;y+=8){c.beginPath();c.moveTo(0,y);c.lineTo(256,y);c.stroke();}const t=new THREE.CanvasTexture(v);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(3,3);return t;}
// ---------- v5 slim hair & headwear ----------
// Everything here hugs the actual head surface (same profile as the head lathe), so silhouettes stay round and clean.
// th = polar angle from the crown (0 top, PI/2 eye level), ph = azimuth (0 = face front, +x = screen right when facing camera).
const HZ=.9;// head lathe depth scale
function headPt(th:number,ph:number,off:number){
 const ct=Math.cos(th),r=.53*Math.pow(Math.max(1e-4,Math.sin(th)),.88)*(1+.055*ct),p=V(r*Math.sin(ph),.5*ct,r*Math.cos(ph)*HZ);
 const n=V(p.x/(.53*.53),p.y/(.5*.5),p.z/(.477*.477));if(n.lengthSq()<1e-8)n.set(0,1,0);return p.addScaledVector(n.normalize(),off);}
const sstep=(a:number,b:number,x:number)=>smooth((x-a)/(b-a));
/** Hairline / hem: polar angle at azimuth ph. front = over the brow, side = at the ear, back = nape. */
function edgeFn(front:number,side:number,back:number,peak=0){return (ph:number)=>{const a=Math.abs(((ph+Math.PI)%(Math.PI*2)+Math.PI*2)%(Math.PI*2)-Math.PI);
 return L(L(front,side,sstep(.5,1.45,a)),back,sstep(1.6,2.9,a))-peak*Math.exp(-(a*a)/.03);};}
/** A shell over the head from the crown down to edge(ph), offset off(th,ph,v) along the normal. uv = (azimuth, crown->edge). */
function shellGeo(edge:(ph:number)=>number,off:(th:number,ph:number,v:number)=>number,v0=0,nu=72,nv=22){
 const pos:number[]=[],uv:number[]=[],idx:number[]=[];
 for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const u=i/nu,ph=(u-.5)*Math.PI*2,v=L(v0,1,j/nv),th=Math.max(.002,v*edge(ph));const p=headPt(th,ph,off(th,ph,v));pos.push(p.x,p.y,p.z);uv.push(u,1-v);}
 for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c2=a+nu+1,d=c2+1;idx.push(a,c2,b,b,c2,d);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g;}
/** Closed ink/colour cord along the edge of a shell (hairline, hem, brim edge). */
function edgeCord(parent:THREE.Object3D,pt:(ph:number)=>THREE.Vector3,r:number,mat:THREE.Material,n=96){const pts:THREE.Vector3[]=[];for(let i=0;i<n;i++)pts.push(pt((i/n-.5)*Math.PI*2));const m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts,true,'centripetal'),n*2,r,6,true),mat);m.castShadow=true;parent.add(m);return m;}
function shellMesh(parent:THREE.Object3D,g:THREE.BufferGeometry,mat:THREE.Material,w=.024){const m=new THREE.Mesh(g,mat);m.castShadow=true;m.receiveShadow=true;parent.add(m);outlined(m,w);return m;}
/** Tapered teardrop (tails, ponytail) from a to b, max radius r. */
function teardrop(parent:THREE.Object3D,a:THREE.Vector3,b:THREE.Vector3,r:number,mat:THREE.Material,flat=1,w=.018){const len=a.distanceTo(b),pr:THREE.Vector2[]=[];for(let i=0;i<=16;i++){const t=i/16;pr.push(new THREE.Vector2(Math.max(.002,r*Math.pow(Math.sin(Math.PI*Math.min(1,t*1.15)),.6)*(1-.55*t)),-t*len));}
 const g=new THREE.LatheGeometry(pr,16);g.scale(1,1,flat);const m=new THREE.Mesh(g,mat);m.position.copy(a);m.quaternion.setFromUnitVectors(V(0,-1,0),b.clone().sub(a).normalize());m.castShadow=true;parent.add(m);outlined(m,w);return m;}
function texCanvas(base:string,draw:(c:CanvasRenderingContext2D,S:number)=>void,S=512){const v=document.createElement('canvas');v.width=v.height=S;const c=v.getContext('2d')!;c.fillStyle=base;c.fillRect(0,0,S,S);draw(c,S);const t=new THREE.CanvasTexture(v);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.wrapS=THREE.RepeatWrapping;return t;}
const shade=(col:string,k:number)=>{const a=new THREE.Color(col);return (k>0?a.lerp(new THREE.Color('#ffffff'),k):a.lerp(new THREE.Color('#000000'),-k)).getStyle();};
// Hair texture: fine strands running crown -> hairline, combed away from a parting (u of the parting, or -1), one soft sheen band.
function slimHairTex(base:string,part:number,stipple=false){return texCanvas(base,(c,S)=>{
 const hi=shade(base,.16),lo=shade(base,-.28);
 c.fillStyle=shade(base,.07);c.fillRect(0,S*.28,S,S*.12);
 if(stipple){for(let i=0;i<1600;i++){c.fillStyle=i%2?hi:lo;c.globalAlpha=.35;c.fillRect(hash(i)*S,hash(i+.5)*S,2,2);}c.globalAlpha=1;}
 else{c.lineCap='round';for(let i=0;i<70;i++){const u=hash(i*3.1),x=u*S;let dir=part<0?0:(u<part?-1:1);c.strokeStyle=i%3?hi:lo;c.globalAlpha=.55;c.lineWidth=1.6;c.beginPath();c.moveTo(x,0);c.bezierCurveTo(x+dir*18,S*.35,x+dir*30,S*.7,x+dir*34,S);c.stroke();}c.globalAlpha=1;}
 if(part>=0){c.strokeStyle=lo;c.lineWidth=5;c.beginPath();c.moveTo(part*S,S*.2);c.lineTo(part*S,S);c.stroke();c.strokeStyle=hi;c.lineWidth=2;c.beginPath();c.moveTo(part*S+5,S*.24);c.lineTo(part*S+5,S);c.stroke();}
});}
// Hair: a thin cap painted onto the skull. The hairline sits above the raised brows (y > .33 at the front) so faces never clip.
function slimHair(head:THREE.Group,o:CastOptions,_hm:THREE.Material){
 const st=o.hair as SlimHair,hc=o.hairColor||'#2b1a1c',covered=!!(o.headwear||o.hat);
 const part=st==='slick'?.585:st==='crop'?-1:.5;
 const mat=cel({map:slimHairTex(hc,part,st==='crop'),soft:.06});
 const edge=st==='crop'?edgeFn(.74,1.5,2.0,.07):st==='slick'?edgeFn(.8,1.5,2.05):edgeFn(.8,1.45,1.95);
 // slick: a little lift on the side away from the parting at the front; crop: even and tight.
 const off=(th:number,ph:number,v:number)=>{const base=st==='crop'?.026:.02;let e=base*(.35+.65*Math.min(1,(1-v)*6+.2));
  if(st==='slick'){const side=Math.max(0,-Math.sin(ph-.15))*Math.max(0,Math.cos(ph*.9));e+=.05*side*Math.sin(Math.PI*Math.min(1,v*1.05))*(1-v*.4);}
  if(st==='bun-small'||st==='ponytail-slim')e*=.9;return e;};
 shellMesh(head,shellGeo(edge,off),mat,.024);
 if(st==='bun-small'&&!covered){ball(head,.15,mat,[1,.92,.95],[0,.38,-.4],.02);const bd=new THREE.Mesh(new THREE.TorusGeometry(.1,.025,8,20),cel({color:o.earring||'#ff5a8c',soft:.1}));bd.position.set(0,.31,-.33);bd.rotation.x=-.75;head.add(bd);}
 if(st==='ponytail-slim'){const tie=V(0,covered?-.02:.12,-.5);const bd=new THREE.Mesh(new THREE.TorusGeometry(.06,.024,8,18),cel({color:o.earring||'#ff5a8c',soft:.1}));bd.position.copy(tie).add(V(0,0,-.02));bd.rotation.x=-.2;head.add(bd);
  teardrop(head,tie.clone().add(V(0,0,-.04)),tie.clone().add(V(0,-.62,-.22)),.1,mat,.8);}
}
// Headwear: close-fitting shells over the skull plus a few rounded details. Returned group is the bean's hatGroup.
function slimHeadwear(head:THREE.Group,o:CastOptions){
 const hw=o.headwear as SlimHeadwear,col=o.hwColor||'#d8283a',trim=o.hwTrim||'#ffd23f',t=new THREE.Group();head.add(t);if(o.hwScale)t.scale.setScalar(o.hwScale);
 const inkM=new THREE.MeshBasicMaterial({color:INK});
 if(hw==='bandana'){
  const pat=o.hwPattern||'#fff6e6';
  const tex=texCanvas(col,(c,S)=>{if(pat==='none')return;c.fillStyle=pat;for(let j=0;j<9;j++)for(let i=0;i<16;i++){const x=(i+(j%2)*.5)/16*S,y=(j+.6)/9*S;c.beginPath();c.ellipse(x,y,5.5,4.5+j*.5,0,0,7);c.fill();}});tex.repeat.set(2,1);
  const hem=o.hwHem??1.08,m=cel({map:tex,soft:.06}),edge=edgeFn(hem,1.42+(hem-1.08)*.5,1.85+(hem-1.08)*.3);
  // Snug knotted scarf: very thin over the crown, a soft rolled hem.
  shellMesh(t,shellGeo(edge,(th,ph,v)=>.03+.012*v+.035*Math.pow(1-v,2)),m,.026);
  edgeCord(t,ph=>headPt(edge(ph)-.02,ph,.042),.03,cel({color:shade(col,-.12),soft:.06}));
  // knot at the back, a touch to the right, with two short tails
  const kp=headPt(1.62,Math.PI*.86,.06);ball(t,.085,m,[1.1,.9,.8],[kp.x,kp.y,kp.z],.018);
  teardrop(t,kp.clone().add(V(.02,-.02,-.02)),kp.clone().add(V(.16,-.36,-.12)),.075,m,.45,.016);
  teardrop(t,kp.clone().add(V(-.01,-.03,-.02)),kp.clone().add(V(-.05,-.42,-.18)),.07,m,.45,.016);
 }
 if(hw==='beanie'){
  const tex=texCanvas(col,(c,S)=>{c.strokeStyle=shade(col,-.14);c.lineWidth=5;for(let i=0;i<48;i++){c.beginPath();c.moveTo(i/48*S,0);c.lineTo(i/48*S,S);c.stroke();}});tex.repeat.set(2,1);
  const m=cel({map:tex,soft:.06}),edge=edgeFn(1.03,1.38,1.6);
  // watch cap: a soft dome a little above the skull, then a turned-up cuff
  shellMesh(t,shellGeo(edge,(th,ph,v)=>.045+.09*Math.pow(1-v,2)),m,.026);
  const cm=cel({map:tex,color:'#f2f2f2',soft:.06});
  shellMesh(t,shellGeo(edge,(th,ph,v)=>.08,.74,72,4),cm,.022);
  if(o.hwPattern&&o.hwPattern!=='none')ball(t,.13,cel({color:o.hwPattern,soft:.1}),[1,.9,1],[0,.66,-.02],.02);
 }
 if(hw==='cap'||hw==='flatcap'){
  const flat=hw==='flatcap';
  const tex=texCanvas(col,(c,S)=>{if(flat){c.strokeStyle=shade(col,-.1);c.lineWidth=2;for(let i=0;i<64;i++){c.beginPath();c.moveTo(0,i*8);c.lineTo(S,i*8+(i%2?4:-4));c.stroke();}return;}c.strokeStyle=shade(col,-.22);c.lineWidth=3;for(let i=0;i<6;i++){c.beginPath();c.moveTo((i+.5)/6*S,0);c.lineTo((i+.5)/6*S,S);c.stroke();}});
  const m=cel({map:tex,soft:.06}),edge=flat?edgeFn(.98,1.26,1.42):edgeFn(1.02,1.3,1.5);
  // flat cap: crown pulled forward and down over the brim; baseball: a round dome
  shellMesh(t,shellGeo(edge,(th,ph,v)=>flat?.04+.07*Math.max(0,Math.cos(ph))*Math.sin(Math.PI*v)-.02*(1-v):.045+.03*(1-v)),m,.026);
  edgeCord(t,ph=>headPt(edge(ph)-.01,ph,.05),.02,cel({color:shade(col,-.15),soft:.06}));
  if(!flat)ball(t,.045,m,[1,.6,1],[0,.555,-.01],.012);
  // brim: a curved visor hugging the hem at the front
  const bm=cel({color:o.hwBrim||(flat?col:shade(col,-.12)),soft:.06}),pos:number[]=[],idx:number[]=[],N=24,span=flat?1.0:1.12,depth=flat?.2:.36;
  for(let i=0;i<=N;i++){const ph=(i/N-.5)*span*2,e=edge(ph),a=headPt(e-.02,ph,.03),out=V(Math.sin(ph),0,Math.cos(ph)*HZ).normalize();const k=Math.cos((i/N-.5)*Math.PI);const tip=a.clone().addScaledVector(out,depth*Math.pow(k,.6)).add(V(0,-(flat?.08:.13)*k,0));
   for(const p of [a,tip,tip.clone().add(V(0,-.03,0)),a.clone().add(V(0,-.03,0))])pos.push(p.x,p.y,p.z);}
  for(let i=0;i<N;i++)for(let k=0;k<4;k++){const a=i*4+k,b=i*4+(k+1)%4,c2=a+4,d=b+4;idx.push(a,b,c2,b,d,c2);}
  for(const [a,b,c2] of [[0,1,2],[0,2,3]]){idx.push(a,c2,b);const e2=N*4;idx.push(e2+a,e2+b,e2+c2);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();shellMesh(t,g,bm,.02);
 }
 if(hw==='tricorn-fit'){
  // Fitted tricorn: a crown that hugs the skull and a brim cocked up into three walls, points at the front and back-sides.
  const m=cel({color:col,soft:.06}),edge=edgeFn(1.0,1.12,1.2);
  shellMesh(t,shellGeo(edge,(th,ph,v)=>.05+.1*Math.pow(1-v,1.5)),m,.026);
  const ring=(ph:number,k:number)=>{const e=edge(ph),a=headPt(e-.03,ph,.04),out=V(Math.sin(ph),0,Math.cos(ph)*HZ).normalize(),c3=Math.cos(3*ph),corner=Math.pow(Math.max(0,c3),3);
   // walls between the points stand up; the points reach out a bit further and lower
   return a.addScaledVector(out,k*(.1+.16*corner)).add(V(0,k*(.24*(1-corner)+.06),0));};
  const N=120,pos:number[]=[],idx:number[]=[];
  for(let i=0;i<N;i++){const ph=(i/N-.5)*Math.PI*2,a=ring(ph,0),b=ring(ph,1),n=b.clone().sub(a).cross(V(Math.cos(ph),0,-Math.sin(ph))).normalize().multiplyScalar(.035);
   for(const p of [a,b,b.clone().add(n),a.clone().add(n)])pos.push(p.x,p.y,p.z);}
  for(let i=0;i<N;i++){const j=(i+1)%N;for(let k=0;k<4;k++){const a=i*4+k,b=i*4+(k+1)%4,c2=j*4+k,d=j*4+(k+1)%4;idx.push(a,c2,b,b,c2,d);}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();
  const brim=new THREE.Mesh(g,m);brim.castShadow=true;t.add(brim);outlined(brim,.022);(m as any).side=THREE.DoubleSide;
  edgeCord(t,ph=>ring(ph,1).add(V(0,.01,0)),.022,cel({color:trim,soft:.05}),N);
 }
 void inkM;t.traverse(x=>x.layers.set(NOINK));return t;
}
export type CastOptions={limb?:number,sleeve?:string,pants?:string,boots?:string,handColor?:string,beard?:string,straw?:boolean,hood?:string,pack?:string,broad?:number,name:string,suit:string,skin?:string,hair?:string,hairColor?:string,hat?:string,dress?:boolean,paint?:(c:CanvasRenderingContext2D,W:number,H:number)=>void,lips?:string,stache?:boolean|'neat',glasses?:boolean,
 // v5.2 face opt-ins (default off): stacheColor (for stache 'neat'), browThick (1 = v5), browColor.
 stacheColor?:string,browThick?:number,browColor?:string,band?:string,seed?:number,height?:number,sparkle?:boolean,lashes?:boolean,freckles?:boolean,nose?:'round'|'line'|'button',ears?:boolean,torso?:number,headScale?:number,collar?:string,hoodDown?:string,sneaker?:string,earring?:string,ruff?:string,ruffSize?:number,headwear?:'tophat'|'capotain'|'tricorn'|'bicorne'|'shako'|'crown'|'turban'|'morion'|SlimHeadwear,hwColor?:string,hwTrim?:string,hwScale?:number,epaulette?:string,
 // v5 proportion system (all optional; omitted = the v4 rig exactly). Poses stay authored in v4 units and are remapped:
 // legLen scales both leg segments, hipY, foot heights above the ground and foot z; armLen scales both arm segments and hand offsets from the shoulder.
 legLen?:number,armLen?:number,hipW?:number,footScale?:number,handScale?:number,
 // v5 slim headwear: hwPattern = bandana dot colour (or 'none'); hwBrim = cap brim colour.
 hwPattern?:string,hwBrim?:string,
 // v5.1 bandana coverage: hwHem = front hem polar angle (radians from the crown; default 1.08 ~ 26% of the head; 1.3 ~ 37%).
 // browY lowers the brows (face units, + = down; .05-.07 pairs with hwHem 1.25-1.32) and browRange scales how far they lift, so a low hem never hides them.
 hwHem?:number,browY?:number,browRange?:number};
export type SlimHair='slick'|'crop'|'bun-small'|'ponytail-slim';
export type SlimHeadwear='bandana'|'beanie'|'cap'|'flatcap'|'tricorn-fit';
export const SLIM_HAIR:SlimHair[]=['slick','crop','bun-small','ponytail-slim'];
export const SLIM_HEADWEAR:SlimHeadwear[]=['bandana','beanie','cap','flatcap','tricorn-fit'];
export class Bean{
 root=new THREE.Group();hips=new THREE.Group();torso=new THREE.Group();head=new THREE.Group();keys:Key[]=[];
 private faceCanvas=document.createElement('canvas');private faceCtx:CanvasRenderingContext2D;private faceTex:THREE.CanvasTexture;private faceSig='';
 private arms:THREE.Mesh[]=[];private legs:THREE.Mesh[]=[];hands:THREE.Group[]=[];feet:THREE.Group[]=[];private sweat:THREE.Group;
 headU:any[]=[];noBlinkUntil=0;stance=.13;hatGroup:THREE.Group|null=null;bend=new THREE.Vector2();private walk={d:0,w:0,step:.55};grip:(THREE.Vector3|null)[]=[null,null];private o:CastOptions;private seed:number;maxErr=0;steady=[false,false];private tl=1;private pk=false;
 /** Leg length factor (1 = v4). Use with sitOn(h,face,bean) so seats stay exact. */
 get legK(){return this.o.legLen||1;}
 /** v5.2 lip-sync (default null = off): talk(f) -> open 0..1, or [open 0..1, wide -1..1] (e.g. from an RMS/spectral envelope of the voice).
  *  While open > .04 the mouth becomes the speech shape (4): the jaw drops with open and the width follows wide (narrower as it opens). */
 talk:null|((f:number)=>number|[number,number])=null;
 /** v5.2 magnified-eye gag: painted eye scale per side [-x eye, +x eye] (1 = normal). Set it per frame before setFrame(f). */
 eyeScale:[number,number]=[1,1];
 /** v5.2 elbow pole blend per arm [lh, rh], 0 = stock (elbow out and back) .. 1 = elbow hangs down and in (relaxed holds at chest height). */
 elbowDrop:[number,number]=[0,0];
 // Automatic stretch while airborne and a damped squash on landing, driven by the air channel only (films that never key air are unchanged).
 autoSquash=true;
 constructor(o:CastOptions){
  this.o=o;this.seed=o.seed??1;this.pk=o.legLen!==undefined||o.armLen!==undefined;const skin=o.skin||'#fff8ee';
  this.root.name=o.name;this.root.add(this.hips);this.hips.add(this.torso);
  const ink=new THREE.MeshBasicMaterial({color:INK});
  // Body: one smooth saturated bean, wider low, details painted so the silhouette stays simple.
  const prof:THREE.Vector2[]=[];const low=o.dress?-.86:-.02,H=1.1;
  const TL=o.torso||1;this.tl=TL;
  for(let i=0;i<=26;i++){const t=i/26,y=L(low,H,t);let r;
   if(o.dress){const u=(y+.86)/(H+.86);r=L(.44,.215,Math.pow(clamp(u/.62),.8))+.05*Math.sin(clamp((u-.55)/.45)*Math.PI);if(u>.86)r*=Math.sqrt(Math.max(0,1-((u-.86)/.14)**2));if(i===0)r=.40;}
   else{const n=t*2-1;r=.405*(o.broad||1)*Math.pow(Math.max(0,1-Math.pow(Math.abs(n),2.5)),.5)*(1-.34*t);}
   prof.push(new THREE.Vector2(Math.max(.001,r),y*(y>0?TL:1)));}
  const cv=document.createElement('canvas');cv.width=512;cv.height=o.dress?1024:768;const bc=cv.getContext('2d')!;bc.fillStyle=o.suit;bc.fillRect(0,0,cv.width,cv.height);o.paint?.(bc,cv.width,cv.height);
  const bt=new THREE.CanvasTexture(cv);bt.colorSpace=THREE.SRGBColorSpace;bt.anisotropy=8;
  const front=cel({map:bt,bend:this.bend,soft:.2}),back=cel({color:o.suit,bend:this.bend,soft:.2});
  halves(prof,.76,[-.46,.46,low,H*TL],front,back,this.torso,.03,this.bend);
  // Head: tapered bean with volume. Painted face on the front half only.
  this.head.position.set(0,1.46*TL,.06);this.torso.add(this.head);if(o.headScale)this.head.scale.setScalar(o.headScale);
  this.faceCanvas.width=this.faceCanvas.height=512;this.faceCtx=this.faceCanvas.getContext('2d')!;
  this.faceTex=new THREE.CanvasTexture(this.faceCanvas);this.faceTex.colorSpace=THREE.SRGBColorSpace;this.faceTex.anisotropy=8;
  const hp:THREE.Vector2[]=[];for(let i=0;i<=30;i++){const a=i/30*Math.PI,y=-Math.cos(a);hp.push(new THREE.Vector2(Math.max(.001,.53*Math.pow(Math.sin(a),.88)*(1+.055*y)),y*.5));}
  const fm=cel({map:this.faceTex}),bm=cel({color:skin});
  // v4: heads take a lighter, softer shade than the scene so faces stay clean (no muddy band).
  this.headU=[fm,bm].map(m=>{const u=(m as any).uniforms;u.uShade={value:new THREE.Color()};u.uSoft={value:.16};return u.uShade;});
  halves(hp,.9,[-.545,.545,-.545,.545],fm,bm,this.head,.032);
  const hc=o.hairColor||'#2b1a1c',hm=cel({map:hairTex(hc),soft:.06});{const u=(hm as any).uniforms;u.uShade={value:new THREE.Color()};this.headU.push(u.uShade);}
  const cap=(rot:number,sc:number[],len=.56)=>{const g=new THREE.SphereGeometry(.545,32,20,0,Math.PI*2,0,Math.PI*len);const m=new THREE.Mesh(g,hm);m.scale.set(sc[0],sc[1],sc[2]);m.rotation.x=rot;m.castShadow=true;this.head.add(m);outlined(m,.03);return m;};
  // Rounded hair with a soft bumpy edge that wraps the skull, never a straight cut.
  if(o.hair&&!o.hood&&!['curly','spiky','ponytail','bun','long','buzz','afro','swoop','bob'].includes(o.hair)&&!(SLIM_HAIR as string[]).includes(o.hair)){const low=(o.hat||o.headwear)?.3:.44;cap(-.58,[1.03,1.01,1],low+.06);const n=(o.hat||o.headwear)?0:4;for(let i=-n;i<=n;i++){const a=i*.31,y=.33-.1*Math.abs(i)/n;ball(this.head,.135+.022*Math.sin(i*2.1),hm,[1.15,.72,.8],[Math.sin(a)*.47,y,Math.cos(a)*.37],.026);}
   for(const s of[-1,1]){ball(this.head,.15,hm,[.72,1.1,1],[s*.49,.12,-.1],.026);}
   if(o.hair==='waves')ball(this.head,.2,hm,[1,.95,1],[0,.56,-.16],.03);}

  const NEWH=['curly','spiky','ponytail','bun','long','buzz','afro','swoop','bob'];
  if(o.hair&&!o.hood&&NEWH.includes(o.hair)){const st=o.hair,H2=this.head,hat=!!(o.hat||o.headwear);
   const onHead=(x:number,y:number,z:number,r:number,sc=[1,1,1],w=.022)=>ball(H2,r,hm,sc,[x,y,z],w);
   const sph=(th:number,ph:number,R=.53)=>[R*Math.sin(th)*Math.sin(ph),R*Math.cos(th),R*.92*Math.sin(th)*Math.cos(ph)];
   if(st==='buzz'){cap(-.62,[1.012,1.0,1],.48);}
   else cap(-.58,[1.03,1.01,1],st==='long'||st==='bob'?.58:.5);
   if(st==='curly'||st==='afro'){const R=st==='afro'?.62:.54,n=st==='afro'?70:46;if(st==='afro')onHead(0,.32,-.14,.62,[1.12,.98,1],.03);
    for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,th=Math.acos(y),ph=i*2.39996;const p=sph(th,ph,R);const fy=st==='afro'?p[1]+.3:p[1],fz=st==='afro'?p[2]-.14:p[2];
     if(fz>.18&&fy<.36)continue;if(fy<(st==='afro'?-.05:.02)&&fz>-.25)continue;if(fy<-.3)continue;onHead(p[0]*(st==='afro'?1.12:1),fy,fz,st==='afro'?.17:.125+.02*Math.sin(i*1.7),[1,1,1],.02);}}
   if(st==='spiky'){for(let i=0;i<11;i++){const ph=(i/10-.5)*2.6,th=.35+.25*((i%3)/2);const p=sph(th,ph,.5);const cn=new THREE.Mesh(new THREE.ConeGeometry(.11,.36,10),hm);cn.position.set(p[0],p[1]+.02,p[2]-.12);cn.quaternion.setFromUnitVectors(V(0,1,0),V(p[0],p[1]+.2,p[2]-.25).normalize());cn.castShadow=true;H2.add(cn);outlined(cn,.02);}
    for(let i=-3;i<=3;i++)onHead(Math.sin(i*.3)*.46,.3-.05*Math.abs(i)/3,Math.cos(i*.3)*.34,.11,[1.1,.7,.8]);}
   if(st==='swoop'){const fr=onHead(.1,.4,.27,.3,[1.55,.52,.8],.026);fr.rotation.set(.35,0,-.32);onHead(-.3,.36,.24,.16,[1.1,.6,.8]);for(const s2 of[-1,1])onHead(s2*.49,.12,-.1,.15,[.72,1.1,1]);}
   if(st==='bun'||st==='ponytail'){for(let i=-3;i<=3;i++)onHead(Math.sin(i*.3)*.47,.34-.06*Math.abs(i)/3,Math.cos(i*.3)*.36,.12,[1.2,.62,.8]);for(const s2 of[-1,1])onHead(s2*.49,.1,-.1,.14,[.7,1.1,1]);}
   if(st==='bun'&&!hat){onHead(0,.66,-.14,.22,[1,.92,1],.026);const bd=new THREE.Mesh(new THREE.TorusGeometry(.13,.035,8,20),cel({color:o.earring||'#ff5a8c',soft:.1}));bd.position.set(0,.52,-.12);bd.rotation.x=Math.PI/2+.3;H2.add(bd);}
   if(st==='ponytail'){onHead(0,.22,-.5,.1,[1,1,1],.016);const tail=new THREE.Mesh(new THREE.CapsuleGeometry(.13,.42,6,12),hm);tail.position.set(0,-.08,-.62);tail.rotation.x=-.42;tail.scale.set(1,1,.85);tail.castShadow=true;H2.add(tail);outlined(tail,.022);const bd=new THREE.Mesh(new THREE.TorusGeometry(.085,.03,8,18),cel({color:o.earring||'#ff5a8c',soft:.1}));bd.position.set(0,.19,-.55);bd.rotation.x=-.4;H2.add(bd);}
   if(st==='long'||st==='bob'){const L2=st==='long';for(let i=-3;i<=3;i++)onHead(Math.sin(i*.3)*.47,.34-.06*Math.abs(i)/3,Math.cos(i*.3)*.36,.12,[1.2,.62,.8]);
    for(const s2 of[-1,1]){const d=new THREE.Mesh(new THREE.CapsuleGeometry(.15,L2?.62:.26,6,12),hm);d.position.set(s2*.47,L2?-.22:-.04,-.06);d.rotation.z=s2*.1;d.scale.set(.8,1,1.1);d.castShadow=true;H2.add(d);outlined(d,.022);}
    onHead(0,L2?-.16:.0,-.3,.5,[1.02,L2?1.25:.95,.55],.026);}
  }
  if(o.hair&&!o.hood&&(SLIM_HAIR as string[]).includes(o.hair))slimHair(this.head,o,hm);
  if(o.ears){const em=cel({color:skin,soft:.1});for(const s2 of[-1,1]){const e=ball(this.head,.1,em,[.42,1,.78],[s2*.535,-.03,-.02],.02);e.rotation.z=s2*-.15;}}
  if(o.earring){for(const s2 of[-1,1])ball(this.head,.035,cel({color:o.earring,soft:.05}),[1,1,1],[s2*.55,-.15,0],.01);}
  if(o.nose&&o.nose!=='line'){const nm=cel({color:new THREE.Color(skin).lerp(new THREE.Color('#e89a8a'),.25).getStyle(),soft:.08});ball(this.head,o.nose==='button'?.05:.07,nm,o.nose==='button'?[1,.85,.7]:[1,.82,.8],[0,-.07,.47],.014);}
  if(o.collar){const cm=cel({color:o.collar,soft:.08});for(const s2 of[-1,1]){const fl=ball(this.torso,.15,cm,[1,.38,.8],[s2*.12,1.0*(o.torso||1)+.02,.13],.018);fl.rotation.set(-.5,0,s2*-.5);}}
  if(o.hoodDown){const hm3=cel({color:o.hoodDown,soft:.08});const hd=ball(this.torso,.3,hm3,[1.25,.6,.75],[0,1.0*(o.torso||1),-.2],.026);hd.rotation.x=.4;}
  if(o.hat){const m=cel({color:o.straw?undefined:o.hat,map:o.straw?strawTex():undefined,soft:.05}),t=new THREE.Group();t.position.set(.015,.31,-.02);t.rotation.set(-.08,0,-.075);this.head.add(t);this.hatGroup=t;
   let brim:THREE.Mesh;if(o.straw){const sh=new THREE.Shape();for(let i=0;i<=72;i++){const a=i/72*Math.PI*2,r=.84+.03*hash(i)+(i%3===0?-.045*hash(i*3):0);i?sh.lineTo(Math.cos(a)*r,Math.sin(a)*r):sh.moveTo(Math.cos(a)*r,Math.sin(a)*r);}const g=new THREE.ExtrudeGeometry(sh,{depth:.035,bevelEnabled:false});g.rotateX(Math.PI/2);brim=new THREE.Mesh(g,m);}else brim=new THREE.Mesh(new THREE.CylinderGeometry(.7,.73,.04,48),m);brim.scale.z=.92;brim.castShadow=true;t.add(brim);outlined(brim,.024);
   const crown=new THREE.Mesh(new THREE.LatheGeometry([[.5,0],[.5,.05],[.46,.27],[.39,.38],[.2,.425],[.0,.43]].map(p=>new THREE.Vector2(p[0],p[1])),40),m);crown.scale.z=.85;crown.castShadow=true;t.add(crown);outlined(crown,.024);
   const band=new THREE.Mesh(new THREE.CylinderGeometry(.487,.505,.12,40,1,true),cel({color:o.band||'#20142a',soft:.05}));band.position.y=.08;band.scale.z=.86;t.add(band);}
  if(o.hood){const m=cel({color:o.hood,soft:.06});const hg=new THREE.SphereGeometry(.64,36,24,0,Math.PI*2,0,Math.PI*.62);const hd=new THREE.Mesh(hg,m);hd.rotation.x=-.92;hd.position.set(0,.02,-.04);hd.scale.set(1,1.02,.98);hd.castShadow=true;this.head.add(hd);outlined(hd,.03);const rim=new THREE.Mesh(new THREE.TorusGeometry(.56,.032,10,40,Math.PI*1.25),m);rim.rotation.set(-.14,0,-Math.PI*.125);rim.position.set(0,.02,.3);this.head.add(rim);outlined(rim,.02);}
  if(o.pack){const m=cel({color:o.pack,soft:.1}),d=cel({color:'#7a4a22',soft:.1}),p=new THREE.Group();p.position.set(0,.5,-.34);this.torso.add(p);const b=ball(p,.42,m,[.86,1.08,.56],[0,0,0],.03);const t2=ball(p,.28,d,[1.05,.44,.8],[0,.46,0],.024);const roll=new THREE.Mesh(new THREE.CapsuleGeometry(.12,.64,6,12),cel({color:'#3a6a4a',soft:.1}));roll.rotation.z=Math.PI/2;roll.position.y=.68;p.add(roll);outlined(roll,.02);}
  // Period costume pieces: each is a few simple rounded volumes with ink shells, so they read at phone size.
  if(o.ruff){const rm=cel({color:o.ruff,soft:.14}),R=o.ruffSize||1,g=new THREE.Group();g.position.set(0,1.0*TL+.03,.04);this.torso.add(g);const n=Math.round(20*R);for(let i=0;i<n;i++){const a=i/n*Math.PI*2;const b=ball(g,.1*R,rm,[.85,.8,1.8],[Math.sin(a)*.25*R,(i%2)*.025,Math.cos(a)*.25*R],.014);b.rotation.y=a;}}
  if(o.epaulette){const em2=cel({color:o.epaulette,soft:.06});for(const s2 of[-1,1]){ball(this.torso,.11,em2,[1.35,.5,1.15],[s2*.27*(o.broad||1),.84*TL,.04],.016);for(let k=0;k<4;k++)ball(this.torso,.03,em2,[1,1.6,1],[s2*(.21+k*.05)*(o.broad||1),.76*TL,.12],.0);}}
  if(o.headwear&&(SLIM_HEADWEAR as string[]).includes(o.headwear))this.hatGroup=slimHeadwear(this.head,o);
  else if(o.headwear){const hw=o.headwear,m=cel({color:o.hwColor||'#1a1420',soft:.06}),tr=cel({color:o.hwTrim||'#ffd23f',soft:.05}),t=new THREE.Group();t.position.set(0,.34,-.02);t.rotation.set(-.1,0,-.04);this.head.add(t);this.hatGroup=t;if(o.hwScale)t.scale.setScalar(o.hwScale);
   const ms=(g:THREE.BufferGeometry,mat:THREE.Material,p:number[],r:number[]=[0,0,0],sc:number[]=[1,1,1],w=.022)=>{const x=new THREE.Mesh(g,mat);x.position.set(p[0],p[1],p[2]);x.rotation.set(r[0],r[1],r[2]);x.scale.set(sc[0],sc[1],sc[2]);x.castShadow=true;t.add(x);if(w)outlined(x,w/Math.max(...sc));return x;};
   if(hw==='tophat'){ms(new THREE.CylinderGeometry(.64,.66,.05,40),m,[0,.0,0],[0,0,0],[1,1,.9]);ms(new THREE.CylinderGeometry(.42,.38,.8,36),m,[0,.42,0],[0,0,0],[1,1,.9]);ms(new THREE.CylinderGeometry(.385,.385,.14,36,1,true),tr,[0,.1,0],[0,0,0],[1.02,1,.92],0);}
   if(hw==='capotain'){ms(new THREE.CylinderGeometry(.62,.64,.05,40),m,[0,0,0],[0,0,0],[1,1,.9]);ms(new THREE.CylinderGeometry(.31,.39,.66,36),m,[0,.35,0],[0,0,0],[1,1,.9]);ms(new THREE.CylinderGeometry(.385,.39,.12,36,1,true),tr,[0,.08,0],[0,0,0],[1.02,1,.92],0);ms(new THREE.BoxGeometry(.13,.11,.04),cel({color:'#ffd23f',soft:.05}),[0,.09,.36],[0,0,0],[1,1,1],.01);}
   if(hw==='tricorn'){ms(new THREE.SphereGeometry(.42,28,14,0,Math.PI*2,0,Math.PI/2),m,[0,-.02,0],[0,0,0],[1,.72,1],.022);
    for(const th of[Math.PI,Math.PI/3,-Math.PI/3]){const w2=new THREE.Group();w2.rotation.y=th;t.add(w2);const wall=new THREE.Mesh(new THREE.CapsuleGeometry(.12,.82,4,14),m);wall.position.set(0,.06,.36);wall.rotation.set(.32,0,Math.PI/2);wall.scale.set(1,1,.42);wall.castShadow=true;w2.add(wall);outlined(wall,.05);const trim=new THREE.Mesh(new THREE.CapsuleGeometry(.022,.9,3,8),tr);trim.position.set(0,.17,.4);trim.rotation.set(.32,0,Math.PI/2);w2.add(trim);}}
   if(hw==='bicorne'){ms(new THREE.SphereGeometry(.76,36,14,0,Math.PI*2,0,Math.PI/2),m,[0,-.04,0],[0,0,0],[1,.64,.36],.024);ms(new THREE.TorusGeometry(.75,.028,6,40,Math.PI),tr,[0,-.03,0],[0,0,0],[1,.64,1],0);ms(new THREE.SphereGeometry(.1,14,10),cel({color:o.hwTrim||'#ffd23f',soft:.05}),[.42,.2,.2],[0,0,0],[1,1,.5],.012);}
   if(hw==='shako'){ms(new THREE.CylinderGeometry(.42,.37,.6,32),m,[0,.28,0],[0,0,0],[1,1,.92]);ms(new THREE.CylinderGeometry(.44,.44,.03,24,1,false,-Math.PI/2,Math.PI),m,[0,.01,.06],[.25,0,0],[1,1,.9],.012);ms(new THREE.BoxGeometry(.2,.2,.04),tr,[0,.3,.4],[-.06,0,0],[1,1,1],.012);ms(new THREE.SphereGeometry(.1,14,10),cel({color:'#ffffff',soft:.1}),[0,.66,.25],[0,0,0],[1,1.4,1],.012);}
   if(hw==='crown'){const g=cel({color:o.hwTrim||'#ffd23f',soft:.04});t.position.y=.47;ms(new THREE.CylinderGeometry(.27,.25,.14,32,1,true),g,[0,0,0],[0,0,0],[1,1,.92],.012);ms(new THREE.SphereGeometry(.25,20,10,0,Math.PI*2,0,Math.PI/2),m,[0,.02,0],[0,0,0],[1,.9,.92],0);
    for(let i=0;i<8;i++){const a=i/8*Math.PI*2;ms(new THREE.ConeGeometry(.05,.15,8),g,[Math.sin(a)*.26,.13,Math.cos(a)*.24],[0,0,0],[1,1,1],0);ball(t,.03,g,[1,1,1],[Math.sin(a)*.26,.21,Math.cos(a)*.24],0);if(i%2===0)ball(t,.04,cel({color:i%4?'#2f62d8':'#e0283a',soft:.04}),[1,1,.6],[Math.sin(a)*.275,0,Math.cos(a)*.255],0);}ball(t,.06,g,[1,1,1],[0,.32,0],.01);}
   if(hw==='turban'){t.position.y=.33;t.rotation.x=-.16;ms(new THREE.SphereGeometry(.58,32,16,0,Math.PI*2,0,Math.PI*.5),m,[0,-.06,0],[0,0,0],[1,.86,.96],.024);for(const [y,r,tl] of[[.0,.55,.16],[.15,.49,-.2],[.29,.38,.12]] as number[][])ms(new THREE.TorusGeometry(r,.09,10,32),m,[0,y,0],[Math.PI/2+tl*.4,0,tl],[1,.96,1],.016);ball(t,.07,cel({color:o.hwTrim||'#ffd23f',soft:.05}),[1,1.3,.6],[0,.2,.5],.01);}
   if(hw==='morion'){ms(new THREE.SphereGeometry(.47,28,14,0,Math.PI*2,0,Math.PI/2),m,[0,-.02,0],[0,0,0],[1,.92,1.02],.022);ms(new THREE.TorusGeometry(.5,.05,8,36),m,[0,-.02,0],[Math.PI/2,0,0],[1.08,1.12,1],.014);ms(new THREE.CylinderGeometry(.5,.5,.06,24,1,false,0,Math.PI),m,[0,.36,0],[0,0,Math.PI/2],[.5,1,.92],.014);}
  }
  // Sweat bead, shown only by expression.
  this.sweat=new THREE.Group();this.sweat.position.set(.43,.3,.26);const sm=new THREE.MeshStandardMaterial({color:'#62c6f5',roughness:.25,emissive:'#2a8fd0',emissiveIntensity:.25});ball(this.sweat,.075,sm,[1,1.25,.7],[0,0,0],.016);const tip=new THREE.Mesh(new THREE.ConeGeometry(.058,.1,14),sm);tip.position.y=.11;this.sweat.add(tip);this.head.add(this.sweat);
  // Stick limbs: thin ink noodles, small mitt hands, short shoes.
  for(const s of[-1,1]){
   const a=new THREE.Mesh(new THREE.BufferGeometry(),o.sleeve?cel({color:o.sleeve,soft:.1}):ink),l=new THREE.Mesh(new THREE.BufferGeometry(),o.pants?cel({color:o.pants,soft:.1}):ink);a.frustumCulled=l.frustumCulled=false;a.castShadow=l.castShadow=true;this.root.add(a,l);if(o.sleeve){const sh=new THREE.Mesh(a.geometry,inkShell(.018));sh.frustumCulled=false;a.add(sh);}if(o.pants){const sh=new THREE.Mesh(l.geometry,inkShell(.018));sh.frustumCulled=false;l.add(sh);}this.arms.push(a);this.legs.push(l);
   const hm2=o.handColor?cel({color:o.handColor,soft:.1}):ink;const h=new THREE.Group();ball(h,.066,hm2,[1,1,1],[0,0,0],o.handColor?.016:0);ball(h,.028,hm2,[1,1.3,1],[s*-.058,.03,.018],o.handColor?.012:0);this.root.add(h);this.hands.push(h);if((o.limb||1)<1)h.scale.setScalar(.88);if(o.handScale)h.scale.setScalar(o.handScale);
   const ft=new THREE.Group();if(o.sneaker){const up=cel({color:o.sneaker,soft:.1}),so=cel({color:'#ffffff',soft:.1});ball(ft,.112,so,[.95,.42,1.7],[0,-.045,.1],.016);ball(ft,.105,up,[.9,.72,1.5],[0,.0,.07],.018);ball(ft,.04,so,[1,1,1],[0,.03,.25],.0);}else if(o.boots){const bm3=cel({color:o.boots,soft:.1});ball(ft,.115,bm3,[.92,.74,1.62],[0,-.015,.1],.018);ball(ft,.095,bm3,[1,1.1,1],[0,.08,-.01],.018);}else ball(ft,.085,ink,[.82,.68,1.75],[0,-.02,.085]);if(o.footScale)ft.scale.setScalar(o.footScale);this.root.add(ft);this.feet.push(ft);
  }
  this.root.traverse(x=>x.layers.set(NOINK));
  this.setFrame(0);
 }
 say(...k:Key[]){this.keys.push(...k);this.keys.sort((a,b)=>a.f-b.f);return this;}
 setWalk(d:number,w:number,step=.55){this.walk={d,w,step};}
 // Channel values at frame f (before walk/breath/follow-through), e.g. to key an anticipation against the current pose.
 poseAt(f:number):Pose{const o:any={};for(const n of Object.keys(REST) as (keyof Pose)[])o[n]=channel(this.keys,n,f);return o as Pose;}
 private autoSq(f:number){const K=this.keys;if(!K.some(k=>k.pose?.air!==undefined))return 0;const A=(t:number)=>Math.max(0,channel(K,'air',t) as number);
  const a0=A(f);let s=a0>.01?Math.min(.42,Math.abs(a0-A(f-1))*2.6):0;
  for(let k=0;k<11;k++){const x0=A(f-k),x1=A(f-k-1);if(x0<=.001&&x1>.001){const hit=Math.min(.8,.25+x1*3);s-=hit*Math.cos(k*.55)*Math.exp(-k*.3);break;}}
  return s;}
 setFrame(f:number){
  const K=this.keys,c=<N extends keyof Pose>(n:N)=>channel(K,n,f) as Pose[N];
  const {face,swap}=faceAt(K,f);
  const w=this.walk.w,step=this.walk.step,cyc=step*2,ph=this.walk.d/cyc,phi=ph*Math.PI*2;
  const breathe=.009*Math.sin(f*.11+this.seed);const sw=Math.sin(f*.043+this.seed),sw2=Math.sin(f*.031+this.seed*2.3);
  const lk=this.o.legLen||1,ak=this.o.armLen||1,PK=this.pk;
  const bob=-.1*w*lk*(.5+.5*Math.cos(phi*2));
  const air=Math.max(0,c('air')),sq=clamp(c('sq')+(this.autoSquash?this.autoSq(f):0),-.9,.9);
  this.hips.position.set(.03*w*Math.sin(phi)+.014*sw*(1-w),c('hipY')*lk+bob+air+Math.min(0,sq)*.36*lk,0);
  const lean=channel(K,'lean',f) as number,tilt=channel(K,'tilt',f) as number,leanP=channel(K,'lean',f-3) as number,tiltP=channel(K,'tilt',f-3) as number;
  // Follow-through: the body bends against a move and the head arrives last.
  const bx=c('bx')+(tiltP-tilt)*.45+w*.05*Math.sin(phi),bz=c('bz')+(lean-leanP)*-.7+w*.09;this.bend.set(bx,bz);
  this.head.position.set(bx*1.69,1.46*this.tl,.06+bz*1.69);
  this.torso.rotation.set(c('lean')+w*(.07+.05*Math.cos(phi*2))+.008*sw2,c('twist')+w*.16*Math.sin(phi),c('tilt')-w*.035*Math.sin(phi)-.016*sw*(1-w));
  // Squash/stretch with volume preservation; the head takes about half so the face stays readable.
  const sy=1+.36*sq,sxz=1/Math.sqrt(sy),hs=this.o.headScale||1;
  this.torso.scale.set(sxz*(1-breathe),sy*(1+breathe),sxz*(1-breathe));
  this.head.scale.set(hs*Math.pow(sxz,-.45),hs*Math.pow(sy,-.45),hs*Math.pow(sxz,-.45));
  this.head.rotation.set(c('hp')+(leanP-lean)*.9-w*.05*Math.cos(phi*2)+.012*sw2,c('hy')-w*.1*Math.sin(phi)+.025*Math.sin(f*.027+this.seed*3),c('hr')+w*.03*Math.sin(phi)+.02*sw);
  this.root.updateMatrixWorld(true);const toRoot=(p:THREE.Vector3)=>this.root.worldToLocal(this.torso.localToWorld(p));
  this.maxErr=0;
  for(let i=0;i<2;i++){
   const s=i?1:-1,q=((ph+i*.5)%1+1)%1,v=clamp((q-.5)*2);
   const fz=q<.5?step/2-2*step*q:-step/2+step*(-v+2*smooth(v)),lift=w*.26*lk*Math.sin(Math.PI*v)**2;
   const foot0=c(i?'rf':'lf'),foot=PK?[foot0[0],.08+(foot0[1]-.08)*lk,foot0[2]*lk]:foot0;const target=V(L(foot[0],s*this.stance,w),foot[1]+lift+air,foot[2]*(1-w)+fz*w);
   const hip=this.root.worldToLocal(this.hips.localToWorld(V(s*.12*(this.o.hipW||1),0,0)));
   const seated=hip.y-air<1.2*lk;const leg=solve(hip,target,.72*lk,.72*lk,seated?V(s*.1,.7,1):V(s*.05,0,1));tube(this.legs[i],hip,leg.joint,leg.end,(this.o.pants?.058:.031)*(this.o.limb||1));
   const roll=q<.12?.45*(1-q/.12):q<.36?0:q<.5?-.65*(q-.36)/.14:L(-.65,.45,smooth(v));
   this.feet[i].position.copy(leg.end);this.feet[i].rotation.x=w*roll+(seated?-.1:0);
   const sh=toRoot(V(s*.19*(this.o.broad||1)+bx*.5,.76*this.tl,.2+bz*.5));let wrist:THREE.Vector3;const hand0=c(i?'rh':'lh');
   // v5: poses are authored for the v4 shoulder (broad .9, torso .84); re-base on this shoulder and stretch by armLen.
   // Above the shoulder, offsets also follow the longer neck/torso so hand-to-face poses still reach the face.
   // (v4 chin sits at shoulder height; here it is higher, so hands near/above the shoulder are lifted by the chin offset.)
   const dy=hand0[1]-.6384,chin=Math.max(0,.7*this.tl-.5*(this.o.headScale||1)+.002)*smooth((dy+.15)/.3),hand=PK?[s*.19*(this.o.broad||1)+(hand0[0]-s*.171)*ak,.76*this.tl+dy*ak+chin,.2+(hand0[2]-.2)*ak]:hand0;
   if(this.grip[i])wrist=this.root.worldToLocal(this.grip[i]!.clone());
   else{const hq=clamp(hand[1]/1.1,0,1.3)**2;wrist=toRoot(V(hand[0]+bx*hq,hand[1],hand[2]+bz*hq));if(!this.steady[i]){wrist.z+=w*.32*Math.sin(phi+(i?Math.PI:0)-.5);wrist.y+=.05*w*Math.abs(Math.sin(phi));}}
   // v4: hands never enter the head. Push the wrist out of the head sphere and swing the elbow wide when the hand is high.
   {const hc=toRoot(V(bx*1.69,1.46*this.tl,.06+bz*1.69));const R=.56*(this.o.headScale||1)+.16;const d=wrist.clone().sub(hc);const n=d.length();if(n<R){if(n<1e-4)d.set(s,0,.3);wrist.copy(hc).addScaledVector(d.normalize(),R);}
    // Above eye level and in front of the face: slide the hand out to its own side so the face stays visible.
    if(wrist.y>hc.y-.12&&wrist.z>hc.z&&Math.abs(wrist.x-hc.x)<R*.95)wrist.x=hc.x+s*R*.95;}
   const hi=clamp((wrist.y-toRoot(V(0,.76*this.tl,0)).y)/.6);
   const pole=V(s*(.8+hi*.9),-.35+hi*.2,-.45+hi*.25);if(this.elbowDrop[i])pole.lerp(V(s*.28,-1,-.18),this.elbowDrop[i]);
   const arm=solve(sh,wrist,.53*ak,.52*ak,pole);tube(this.arms[i],sh,arm.joint,arm.end,(this.o.sleeve?.05:.028)*(this.o.limb||1));
   this.hands[i].position.copy(arm.end);this.maxErr=Math.max(this.maxErr,arm.err);
  }
  for(const u of this.headU)u.value.copy(CEL.uShade.value).lerp(CEL.uLit.value,.6);
  const blink=f<this.noBlinkUntil?0:blinkAt(f,this.seed,swap);const lookF:Face={...face,open:face.open*(1-blink)};
  if(this.talk){const r=this.talk(f),mo=clamp(Array.isArray(r)?r[0]:r),wd=Array.isArray(r)?clamp(r[1],-1,1):0;
   if(mo>.04){lookF.shape=4;lookF.mOpen=.082*mo;lookF.mw=Math.max(face.mw,.064)*(1+.16*wd)*(1-.13*mo);}}
  this.sweat.visible=face.sweat>.02;this.sweat.scale.setScalar(Math.max(.02,face.sweat));this.sweat.position.y=.3-.1*((f*.04)%1)*face.sweat;
  const big=this.eyeScale[0]!==1||this.eyeScale[1]!==1;
  const sig=Object.values(lookF).map(v=>v.toFixed(3)).join()+(big?'|e'+this.eyeScale.map(v=>v.toFixed(3)).join():'');
  if(sig!==this.faceSig){this.faceSig=sig;paintFace(this.faceCtx,lookF,this.o.skin||'#fff8ee',{lips:this.o.lips,stache:this.o.stache,glasses:this.o.glasses,beard:this.o.beard,sparkle:this.o.sparkle,lashes:this.o.lashes,freckles:this.o.freckles,nose:this.o.nose,browY:this.o.browY,browRange:this.o.browRange,
   stacheColor:this.o.stacheColor,browThick:this.o.browThick,browColor:this.o.browColor,eyeScale:big?[this.eyeScale[0],this.eyeScale[1]]:undefined});this.faceTex.needsUpdate=true;}
 }
}

// ---------- v5 standard adult ----------
// About 3.5 head-heights: round head (headScale 1), longer narrow bean torso, long thin legs, slightly longer arms, small hands/feet.
// Poses from poses.ts work unchanged (they are remapped); for seats use sitOn(h,face,bean).
export const V5={headScale:1.02,torso:1.08,broad:.84,limb:.5,legLen:1.08,armLen:1.1,hipW:.85,footScale:.82,handScale:.78} as const;
/** v5 cast member: V5 proportions, fitted clothes (sleeves = suit, dark trousers, small boots), slim hair by default. */
export function v5(o:CastOptions):CastOptions{return {sleeve:o.suit,pants:'#2a2a3a',boots:'#1a1414',skin:'#fffaf4',handColor:o.skin||'#fffaf4',nose:'button',sparkle:true,...V5,...(o.hair||o.headwear||o.hood||o.hat?{}:{hair:'crop'}),...o};}

// ---------- costumes ----------
const lapels=(c:CanvasRenderingContext2D,W:number,H:number,shirt:string,tie:string,edge:string)=>{
 const cx=W/2,y=(v:number)=>H*(1-(v+.02)/1.12);
 c.fillStyle=shirt;c.beginPath();c.moveTo(cx-68,y(1.1));c.lineTo(cx+68,y(1.1));c.lineTo(cx,y(.42));c.closePath();c.fill();
 c.fillStyle=tie;c.beginPath();c.moveTo(cx-19,y(.97));c.lineTo(cx+19,y(.97));c.lineTo(cx+25,y(.6));c.lineTo(cx,y(.47));c.lineTo(cx-25,y(.6));c.closePath();c.fill();
 c.strokeStyle=edge;c.lineWidth=7;c.lineJoin='round';c.beginPath();c.moveTo(cx-78,y(1.08));c.lineTo(cx-4,y(.4));c.lineTo(cx+78,y(1.08));c.stroke();
 c.lineWidth=5;c.beginPath();c.moveTo(cx,y(.4));c.lineTo(cx,y(0));c.stroke();
};
export const paintFrank=(c:CanvasRenderingContext2D,W:number,H:number)=>{const cx=W/2,y=(v:number)=>H*(1-(v+.02)/1.12);c.fillStyle='#fffaf0';c.beginPath();c.moveTo(cx-54,y(1.1));c.lineTo(cx+54,y(1.1));c.lineTo(cx,y(.62));c.closePath();c.fill();c.fillStyle='#e23a2e';c.beginPath();c.moveTo(cx-15,y(1));c.lineTo(cx+15,y(1));c.lineTo(cx+20,y(.72));c.lineTo(cx,y(.6));c.lineTo(cx-20,y(.72));c.closePath();c.fill();};
export const paintWaiter=(c:CanvasRenderingContext2D,W:number,H:number)=>{
 lapels(c,W,H,'#f4e9d6','#20142a','#c9b596');
 c.fillStyle='#20142a';const y=H*.135;c.beginPath();c.moveTo(W/2,y);c.lineTo(W/2-46,y-20);c.lineTo(W/2-46,y+20);c.closePath();c.moveTo(W/2,y);c.lineTo(W/2+46,y-20);c.lineTo(W/2+46,y+20);c.closePath();c.fill();
 c.fillStyle='#20142a';c.fillRect(0,H*.82,W,H*.18);
};
export const paintWife=(c:CanvasRenderingContext2D,W:number,H:number)=>{c.fillStyle='#f4c64e';c.fillRect(0,H*.56,W,H*.05);};
export const paintKerchief=(c:CanvasRenderingContext2D,W:number,H:number)=>{const cx=W/2;c.fillStyle='#d8283a';c.beginPath();c.moveTo(cx-120,H*.1);c.lineTo(cx+120,H*.1);c.lineTo(cx,H*.34);c.closePath();c.fill();};
export const paintPlain=(accent:string)=>(c:CanvasRenderingContext2D,W:number,H:number)=>{c.fillStyle=accent;c.fillRect(W*.44,H*.06,W*.12,H*.42);};
export const paintDoctor=(c:CanvasRenderingContext2D,W:number,H:number)=>{
 lapels(c,W,H,'#bfe6ee','#d8324a','#b8bcc4');
 c.strokeStyle='#20142a';c.lineWidth=9;c.lineCap='round';c.beginPath();c.moveTo(W*.34,H*.08);c.quadraticCurveTo(W*.3,H*.4,W*.42,H*.5);c.moveTo(W*.66,H*.08);c.quadraticCurveTo(W*.7,H*.38,W*.6,H*.46);c.stroke();
 c.fillStyle='#b8bcc4';c.beginPath();c.arc(W*.42,H*.52,17,0,7);c.fill();
 c.fillStyle='#e0e2e6';c.fillRect(W*.62,H*.58,W*.17,H*.13);c.strokeStyle='#8a8e98';c.lineWidth=4;c.strokeRect(W*.62,H*.58,W*.17,H*.13);c.fillStyle='#1747d4';c.fillRect(W*.66,H*.53,8,H*.07);c.fillStyle='#d8324a';c.fillRect(W*.71,H*.53,8,H*.07);
};
export const paintGown=(a:string)=>(c:CanvasRenderingContext2D,W:number,H:number)=>{
 c.fillStyle='rgba(255,255,255,.3)';for(let y=20;y<H;y+=46)for(let x=(y/46%2)*23;x<W;x+=46){c.beginPath();c.arc(x,y,5,0,7);c.fill();}
 c.fillStyle='#fff6e7';c.beginPath();c.moveTo(W/2-58,H*.04);c.lineTo(W/2+58,H*.04);c.lineTo(W/2,H*.2);c.closePath();c.fill();
 c.strokeStyle=a;c.lineWidth=10;c.beginPath();c.moveTo(W/2-62,H*.05);c.lineTo(W/2,H*.22);c.lineTo(W/2+62,H*.05);c.stroke();c.fillStyle=a;c.fillRect(W*.2,H*.5,W*.6,10);
};
