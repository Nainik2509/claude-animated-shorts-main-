import * as THREE from 'three';
// STICKY TALES ORIGINALITY MARK (mandatory on every short since 2026-11-15; owner request: re-uploaders must not be able
// to pass our shorts off as theirs). The channel name appears INSIDE the 3D world, at least twice, so it cannot be cropped
// or blurred away like a corner watermark:
//   1. brandShirt(): the wordmark printed on a main character's chest (wrap their torso painter).
//   2. brandSign() : the wordmark on an in-world prop (poster, shop sign, truck side, phone case, banner, crate...).
// Rules (README "Originality mark"): >= 2 appearances, at least one in the middle third of the film, each readable at
// phone size for >= 1.5 s, never under a caption or a face. List the frames in the film's review notes.
// Fonts: Montserrat must be loaded (FontFace) before the Bean/sign is built, as every film already does.

export const BRAND='DOODLE STORY TALES';
type Painter=(c:CanvasRenderingContext2D,W:number,H:number)=>void;
const lum=(hex:string)=>{const c=new THREE.Color(hex);return .2126*c.r+.7152*c.g+.0722*c.b;};

/** Draw the two-line wordmark centred at (cx,cy), fitting width w. ink = outline colour, fill = letters. */
export function drawMark(c:CanvasRenderingContext2D,cx:number,cy:number,w:number,fill='#ffffff',ink='#20142a',lines=['DOODLE','STORY','TALES']){
  c.save();c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';
  let size=w*.36;const fit=()=>{c.font=`900 ${size}px Montserrat`;return Math.max(...lines.map(l=>c.measureText(l).width));};
  while(fit()>w&&size>6)size-=1;
  const lh=size*1.02,y0=cy-lh*(lines.length-1)/2;
  lines.forEach((l,i)=>{c.lineWidth=size*.22;c.strokeStyle=ink;c.strokeText(l,cx,y0+i*lh);c.fillStyle=fill;c.fillText(l,cx,y0+i*lh);});
  c.restore();
}

/** Wrap a Bean torso painter so the chest carries the wordmark (front centre of the body canvas, chest height).
 *  suit = the shirt base colour (picks a contrasting letter colour automatically unless fill is given). */
export function brandShirt(base:Painter|undefined,suit:string,opts:{fill?:string,ink?:string,scale?:number,y?:number}={}):Painter{
  return (c,W,H)=>{
    base?.(c,W,H);
    const fill=opts.fill||(lum(suit)>.6?'#20142a':'#ffffff'),ink=opts.ink||(fill==='#ffffff'?'#20142a':'#ffffff');
    // chest band: front centre is x=W/2; v ~ .80 of the body height (same mapping as paintFrank)
    const v=opts.y??.8,y=H*(1-(v+.02)/1.12);
    // a soft badge behind the letters keeps them readable on stripes/dots
    const bw=W*.38*(opts.scale??1),bh=bw*.62;
    c.save();c.fillStyle=lum(suit)>.6?'rgba(255,255,255,.0)':'rgba(32,20,42,.38)';
    c.beginPath();(c as any).roundRect?.(W/2-bw/2,y-bh/2,bw,bh,bh*.22);c.fill();c.restore();
    drawMark(c,W/2,y,bw*.92,fill,ink);
  };
}

/** An in-world sign/poster/sticker with the wordmark. Returns a Group (plane + optional frame) sized w x h units. */
export function brandSign(opts:{w?:number,h?:number,bg?:string,fill?:string,ink?:string,frame?:string,glow?:number,doubleSided?:boolean,style?:'poster'|'sticker'|'banner'}={}){
  const w=opts.w??1.2,h=opts.h??(opts.style==='banner'?w*.28:w*.62);
  const cv=document.createElement('canvas');cv.width=1024;cv.height=Math.round(1024*h/w);const c=cv.getContext('2d')!;
  const bg=opts.bg??'#ffd23f';
  if(opts.style==='sticker'){c.fillStyle='#ffffff';c.beginPath();(c as any).roundRect(6,6,cv.width-12,cv.height-12,cv.height*.3);c.fill();c.fillStyle=bg;c.beginPath();(c as any).roundRect(26,26,cv.width-52,cv.height-52,cv.height*.26);c.fill();}
  else{c.fillStyle=bg;c.fillRect(0,0,cv.width,cv.height);c.strokeStyle=opts.frame??'#20142a';c.lineWidth=cv.height*.05;c.strokeRect(0,0,cv.width,cv.height);}
  const lines=opts.style==='banner'?['DOODLE STORY TALES']:['DOODLE','STORY TALES'];
  drawMark(c,cv.width/2,cv.height/2,cv.width*.8,opts.fill??'#ffffff',opts.ink??'#20142a',lines);
  const tex=new THREE.CanvasTexture(cv);tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=8;
  const k=opts.glow??1;const mat=new THREE.MeshBasicMaterial({map:tex,transparent:opts.style==='sticker',side:opts.doubleSided?THREE.DoubleSide:THREE.FrontSide,toneMapped:false});
  mat.color.setScalar(k);// >1 pushes it over the bloom threshold for a lit sign
  const g=new THREE.Group();const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.userData.noInk=true;g.add(m);g.userData.brand=true;return g;
}
