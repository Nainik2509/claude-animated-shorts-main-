import * as THREE from 'three';
// Toon water (pirate-v2): bright turquoise sea, cartoon wave dashes that drift with time, and foam rings around
// hulls and islands. Unlit (painted look), deterministic: uTime is set from the frame number every frame.
// Foam sources are ellipses on the water plane: [x, z, rx, rz] (up to 24).
export type Foam=[number,number,number,number];
export function toonWater(o:{foam?:Foam[],near?:string,far?:string,haze?:string,deep?:string}={}){
 const foam=(o.foam??[]).slice(0,24);while(foam.length<24)foam.push([1e5,1e5,1,1]);
 const lin=(c:string)=>new THREE.Color(c);
 const mat=new THREE.ShaderMaterial({
  uniforms:{uTime:{value:0},uFoam:{value:foam.map(f=>new THREE.Vector4(...f))},uNear:{value:lin(o.near??'#18a8cc')},uFar:{value:lin(o.far??'#3ccad6')},
   uDeep:{value:lin(o.deep??'#1290be')},uHaze:{value:lin(o.haze??'#a8e6f0')},uDash:{value:lin('#a8f4f4')},uCam:{value:new THREE.Vector3()}},
  vertexShader:`varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.0);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform float uTime;uniform vec4 uFoam[24];uniform vec3 uNear;uniform vec3 uFar;uniform vec3 uDeep;uniform vec3 uHaze;uniform vec3 uCam;uniform vec3 uDash;varying vec3 vW;
   float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
   float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
   // one layer of cartoon wave dashes: short crescent strokes on a jittered grid
   float dashes(vec2 p,float t,float sc){p*=sc;p.x+=t*.35;vec2 c=floor(p),f=fract(p)-.5;float r=h(c);if(r<.45)return 0.0;
    vec2 o=vec2(h(c+3.1)-.5,h(c+7.7)-.5)*.5;vec2 q=f-o;q.y+=q.x*q.x*1.6-.05;float len=.22+.18*h(c+1.3);
    float w=.035;float d=max(abs(q.y)-w,abs(q.x)-len);float aa=fwidth(d)*1.2;float bob=.5+.5*sin(t*1.7+r*40.0);return (1.0-smoothstep(-aa,aa,d))*smoothstep(.15,.6,bob);}
   void main(){float dist=length(vW.xz-uCam.xz);
    float k=smoothstep(6.0,120.0,dist);vec3 col=mix(uNear,uFar,k);
    float sw=n2(vW.xz*.08+vec2(uTime*.05,0.0));col=mix(col,uDeep,smoothstep(.55,.85,sw)*.45*(1.0-k*.6));
    // soft lighter swell bands
    float band=sin(vW.z*.55+n2(vW.xz*.15)*4.0+uTime*.9);col=mix(col,col*1.12+.02,smoothstep(.75,.95,band)*.6*(1.0-k));
    float d1=dashes(vW.xz*vec2(1.0,2.2),uTime,.55)*(1.0-smoothstep(25.0,90.0,dist));
    float d2=dashes(vW.xz*vec2(1.0,2.4)+vec2(13.7,5.1),uTime*1.3,1.4)*(1.0-smoothstep(4.0,30.0,dist));
    col=mix(col,uDash,max(d1*.85,d2*.8));
    // foam: a solid ring hugging each shape plus a broken outer ring
    float fo=0.0;for(int i=0;i<24;i++){vec4 F=uFoam[i];vec2 q=(vW.xz-F.xy)/F.zw;float r=length(q);float e=(r-1.0)*min(F.z,F.w);
     float wob=n2(vW.xz*1.3+uTime*.6)*.5+n2(vW.xz*3.1-uTime*.4)*.35;
     float inner=1.0-smoothstep(.35+wob*.5,.55+wob*.5,e);float outer=smoothstep(.9,1.05,e)*(1.0-smoothstep(1.25,1.45,e+wob*.3))*step(.5,n2(vW.xz*.9+uTime*.3));
     fo=max(fo,max(inner*step(-.3,e),outer));}
    col=mix(col,vec3(1.0),fo*.92);
    col=mix(col,uHaze,smoothstep(90.0,230.0,dist));
    gl_FragColor=vec4(col,1.0);}`,
 });
 mat.extensions={derivatives:true} as any;
 const mesh=new THREE.Mesh(new THREE.CircleGeometry(260,96),mat);mesh.rotation.x=-Math.PI/2;mesh.position.y=-.6;mesh.receiveShadow=false;
 return {mesh,mat,update(f:number,cam:THREE.Vector3){mat.uniforms.uTime.value=f/30;mat.uniforms.uCam.value.copy(cam);}};
}
