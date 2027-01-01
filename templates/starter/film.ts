import {run,THREE,std,bx,label,POSES,brandSign} from '../../engine/base';

// Starter film: a 5 second scene using the whole shared pipeline (stage, host, camera, signs, captions).
// Copy this folder to films/<name>/, then grow this file. Every value is a pure function of time t (seconds).
//
//   node engine/render.mjs templates/starter --stills --frames 30,120
//
// A finished film also needs audio/mix.wav before a full render.

// Word timings normally come from audio/words.json (see engine/gen_voice.py).
const words=['Why','does','every','story','start','with','a','question?']
  .map((text,i)=>({text,start:.3+i*.5,end:.75+i*.5}));

run({words,punct:{},end:5,build:({scene,show,putHost,say})=>{
  const ground=bx(30,.4,20,std('#8a7860',.9),0,-.22,0,scene);
  ground.receiveShadow=true;

  // Originality mark: the host's shirt plus one in-world sign.
  const sign=brandSign({w:4.4,h:.95,style:'banner',bg:'#ffd23f',glow:1.05});
  sign.position.set(0,5.4,-1);
  scene.add(sign);

  const why=label('WHY?','#c0392b',2.4,.9);
  scene.add(why.g);

  say(0,'neutral',{...POSES.stand.pose});
  say(2,'smug',{...POSES.stand.pose,rh:[.8,.9,.4]});

  return {
    shots:[{a:0,pos:[[0,3.2,14],[0,3,11.5]],look:[[0,2.8,0],[0,2.6,0]],fov:[46,44]}],
    place:(t:number)=>{
      putHost(true,-.4,0,.15);
      show(why,t>=2.5,t,2.5,1.4,3.6,.6);
    },
    signs:[sign as THREE.Object3D],
  };
}});
