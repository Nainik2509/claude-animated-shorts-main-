// Sticky Tales v4 pose library: bold, readable full-body poses for the Bean rig (character.ts).
// Values are tuned for v4 proportions ({limb:.5-.62, headScale:1.16-1.18, torso:.84-.86}).
// v5 (character.ts V5 / legLen, armLen): the rig remaps these v4-unit poses (hipY and foot heights x legLen, hands re-based on the shoulder x armLen),
// so every pose here works unchanged; only seats need sitOn(h,face,bean).
// Hands (lh/rh) are torso-local (they move with lean/twist); feet (lf/rf) are root-local (ground = y .08).
// lh sits on -x (screen left when the character faces camera), rh on +x.
// Use a pose directly in say(): bean.say({f,d,face:POSES.cheer.face,pose:POSES.cheer.pose}) or via act().
import {Bean,REST,type Pose,type Key} from './character';

// yaw: suggested extra root yaw (radians) so the silhouette reads, e.g. runs/pushes/falls read best near profile.
export type PoseDef={pose:Partial<Pose>,face?:string,note?:string,yaw?:number};
const P=(pose:Partial<Pose>,face?:string,note?:string,yaw?:number):PoseDef=>({pose,face,note,yaw});
const G=.08;// foot-on-ground height

// Sit with the pelvis on a seat of height h (barrel ~1.1-1.3, crate ~.9, floor ~.3). Place root under the seat.
// v5: pass the bean (or its legLen) as k so the pelvis lands exactly on the seat with longer legs (the rig scales hipY and foot heights by legLen).
export function sitOn(h:number,face='content',k:number|{legK:number}=1):PoseDef{
 const lk=typeof k==='number'?k:k.legK;
 if(lk!==1){const hang=Math.max(G,h-.9*lk),fy=(y:number)=>G+(y-G)/lk;
  return P({hipY:(h+.05)/lk,lean:-.06,hp:-.04,lf:[-.2,fy(hang),.55],rf:[.2,fy(hang+.04),.5],lh:[-.5,.12,.3],rh:[.5,.12,.3]},face,'pelvis on the seat, knees forward, hands on the seat edge',h<.6?.7:0);}
 const hang=Math.max(G,h-.9);// feet dangle when the seat is higher than the shins can reach
 return P({hipY:h+.05,lean:-.06,hp:-.04,lf:[-.2,hang,.55],rf:[.2,hang+.04,.5],lh:[-.5,.12,.3],rh:[.5,.12,.3]},face,'pelvis on the seat, knees forward, hands on the seat edge',h<.6?.7:0);
}

export const POSES:Record<string,PoseDef>={
 stand:P({...REST,lh:[-.3,-.28,.06],rh:[.3,-.28,.06]},'neutral','REST with arms hanging straight (REST itself reads as hands-on-hips with v4 arms)'),
 deadpan:P({lean:0,hp:.05,hy:0,lh:[-.3,-.3,.04],rh:[.3,-.3,.04],lf:[-.15,G,0],rf:[.15,G,0]},'deadpan','arms dead at the sides'),
 // --- airborne ---
 jump:P({air:.95,hipY:1.42,lean:-.1,hp:-.18,lh:[-.82,1.5,.15],rh:[.82,1.5,.15],lf:[-.46,.6,-.28],rf:[.32,1.0,.3]},'grin','mid-air: one leg kicked out and back, one knee tucked high, both arms flung up'),
 jumpTuck:P({air:1.05,hipY:1.42,lean:.12,hp:-.1,lh:[-.8,1.35,.3],rh:[.8,1.35,.3],lf:[-.3,.95,.32],rf:[.3,.95,.32]},'beam','both knees up'),
 crouchPrep:P({hipY:.98,lean:.42,hp:-.12,lh:[-.42,.2,-.5],rh:[.42,.2,-.5],lf:[-.2,G,.06],rf:[.2,G,.06]},undefined,'jump wind-up: low, arms swung back'),
 landCrouch:P({hipY:.98,lean:.36,hp:.05,lh:[-.8,.55,.3],rh:[.8,.55,.3],lf:[-.24,G,.1],rf:[.24,G,-.04]},undefined,'absorb after landing'),
 // --- fear / impact ---
 flinchCover:P({hipY:1.16,lean:.38,hp:.32,tilt:.06,lh:[-.6,1.5,.35],rh:[.6,1.5,.35],lf:[-.24,G,.1],rf:[.22,G,-.06]},'panic','ducking, both forearms up around the head'),
 shieldFace:P({hipY:1.32,lean:-.3,hp:-.2,hy:.5,twist:.3,lh:[.16,.98,.78],rh:[-.14,.9,.8],lf:[-.15,G,.12],rf:[.22,G,-.3]},'shock','turning away, forearms crossed in front of the chest/chin, weight on the back foot'),
 recoilBack:P({hipY:1.38,lean:-.36,hp:-.28,tilt:.08,lh:[-.78,1.05,.3],rh:[.78,1.15,.25],lf:[-.16,G,-.08],rf:[.2,.6,.5]},'shock','lean back, one knee up, arms out'),
 fallBack:P({hipY:.45,lean:-.78,hp:-.32,hr:.1,lh:[-.85,1.0,-.15],rh:[.85,1.2,-.05],lf:[-.26,1.25,.7],rf:[.2,1.0,.92]},'panic','on the backside, legs flung in the air',.9),
 cower:P({hipY:.8,lean:.52,hp:.3,lh:[-.42,1.28,.42],rh:[.42,1.22,.42],lf:[-.14,G,.24],rf:[.14,G,.22]},'panic','low crouch, hands around the head'),
 scared:P({hipY:1.3,lean:.1,hp:.12,hy:.1,lh:[-.1,.95,.62],rh:[.1,.92,.64],lf:[-.05,G,.1],rf:[.07,G,-.02]},'worry','knees together, hands at the mouth'),
 slipStumble:P({hipY:1.22,lean:-.36,tilt:.24,hp:-.22,hr:.24,lh:[-.88,1.3,0],rh:[.82,.9,-.25],lf:[-.2,.8,.72],rf:[.2,G,-.22]},'shock','one foot shot forward, arms windmilling',.8),
 // --- triumph / attitude ---
 cheer:P({hipY:1.46,lean:-.12,hp:-.22,lh:[-.86,1.5,.18],rh:[.86,1.5,.18]},'beam','both arms up in a V'),
 proud:P({hipY:1.45,lean:-.2,hp:-.24,lh:[-.44,.3,-.04],rh:[.44,.3,-.04],lf:[-.22,G,0],rf:[.22,G,0]},'proud','hands on hips, chest out, chin up'),
 point:P({twist:-.22,lean:.1,hy:.28,lh:[-.36,.15,.08],rh:[1.05,.88,.52],lf:[-.17,G,-.08],rf:[.2,G,.16]},'alert','one arm fully extended'),
 shrug:P({hipY:1.4,lean:-.06,hr:.2,hp:-.04,tilt:.06,lh:[-.72,.72,.38],rh:[.72,.72,.38]},'sheepish','palms up, elbows out, head tilted'),
 facepalm:P({lean:.16,hp:.36,hr:.14,lh:[-.3,.5,.45],rh:[.28,1.25,.62]},'shame','hand to the forehead (rig keeps it at the temple)'),
 thinkChin:P({hy:-.24,hp:-.16,hr:-.1,lh:[-.08,.45,.45],rh:[.12,.66,.64]},'think','hand under the chin, arm across'),
 laughBend:P({hipY:1.3,lean:.6,hp:-.3,tilt:.1,lh:[-.22,.3,.46],rh:[.24,.34,.46],lf:[-.2,G,.06],rf:[.2,G,.06]},'grin','bent forward holding the belly, face to camera'),
 peekOver:P({hipY:1.02,lean:.12,hp:.08,hy:.15,lh:[-.38,.95,.62],rh:[.38,.95,.62],lf:[-.2,G,-.04],rf:[.2,G,-.04]},'worry','crouched behind a wall, fingers on the top edge'),
 armsCrossed:P({lean:-.06,hp:-.06,lh:[.2,.46,.42],rh:[-.2,.5,.44]},'unimpressed'),
 // --- physical work ---
 runA:P({air:.08,hipY:1.32,lean:.34,hp:-.18,twist:.12,lh:[-.32,.95,.62],rh:[.42,.28,-.52],lf:[-.13,.42,.5],rf:[.13,.55,-.6]},'panic','big arm swing; alternate with runB every 5-7 frames',1.1),
 runB:P({air:.08,hipY:1.32,lean:.34,hp:-.18,twist:-.12,lh:[-.42,.28,-.52],rh:[.32,.95,.62],lf:[-.13,.55,-.6],rf:[.13,.42,.5]},'panic',undefined,1.1),
 climbA:P({hipY:1.36,lean:.12,hp:-.34,lh:[-.62,1.45,.42],rh:[.42,1.0,.48],lf:[-.15,.62,.36],rf:[.15,G,.16]},'strain','left hand high, left knee up'),
 climbB:P({hipY:1.36,lean:.12,hp:-.34,lh:[-.42,1.0,.48],rh:[.62,1.45,.42],lf:[-.15,G,.16],rf:[.15,.62,.36]},'strain'),
 carryHeavy:P({hipY:1.24,lean:-.22,hp:.06,lh:[-.4,.55,.55],rh:[.4,.55,.55],lf:[-.28,G,.05],rf:[.28,G,-.06]},'strain','knees bent, leaning back against the load',.5),
 pushHeavy:P({hipY:1.24,lean:.7,hp:-.4,lh:[-.3,.95,.86],rh:[.3,.9,.86],lf:[-.15,G,.32],rf:[.15,.12,-.68]},'strain','diagonal body, back leg driving',1.0),
 throwWind:P({twist:.62,lean:-.2,hy:-.32,rh:[.62,1.1,-.6],lh:[-.66,.55,.6],lf:[-.18,G,.3],rf:[.2,G,-.26]},'glare','cocked back',.6),
 throwRelease:P({twist:-.52,lean:.36,hy:.05,rh:[-.1,.72,1.0],lh:[-.58,.3,-.32],lf:[-.15,G,.36],rf:[.2,.38,-.5]},'grin','follow-through, back leg up',.6),
 sitOnBarrel:sitOn(1.12),
 sitOnFloor:sitOn(.32,'neutral'),
};

const SCALARS=['lean','twist','tilt','hy','hp','hr'] as const;
export type ActExtra={face?:string,pose?:Partial<Pose>,anticipate?:number,fast?:boolean,height?:number,after?:string|PoseDef,apply?:boolean};
const def=(n:string|PoseDef)=>typeof n==='string'?(POSES[n]||(()=>{throw Error('Unknown pose '+n);})()):n;

// Key a named pose at frame f (arriving ~f+d) with an automatic anticipation: a small opposite move that starts ~6 frames before.
// 'jump' expands to a full hop: crouch, ballistic air (rise d frames, fall d frames), landing squash, recovery.
// Author keys in time order: the anticipation reads the bean's current keyed pose via poseAt().
export function act(bean:Bean,f:number,name:string|PoseDef,d=6,extra:ActExtra={}):Key[]{
 if(name==='jump'||name==='jumpTuck')return hop(bean,f,name,d===6?8:d,extra);
 const p=def(name),pose={...p.pose,...extra.pose},face=extra.face??p.face,k=extra.anticipate??.18,keys:Key[]=[];
 if(k>0){const cur=bean.poseAt(f-6),a:Partial<Pose>={};
  for(const n of SCALARS)if(pose[n]!==undefined)a[n]=cur[n]-(pose[n]!-cur[n])*k;
  for(const n of ['lh','rh'] as const)if(pose[n])a[n]=cur[n].map((v,i)=>v-(pose[n]![i]-v)*k*.6);
  if(pose.hipY!==undefined){const up=pose.hipY>cur.hipY+.02,down=pose.hipY<cur.hipY-.02;if(up){a.hipY=cur.hipY-.1;a.sq=-.22;}else if(down){a.hipY=cur.hipY+.04;a.sq=.12;}}
  if(Object.keys(a).length)keys.push({f:f-6,d:4,fast:true,pose:a});
  if(a.sq!==undefined&&pose.sq===undefined)pose.sq=0;}
 keys.push({f,d,face,pose,fast:extra.fast});
 if(extra.apply!==false)bean.say(...keys);
 return keys;
}

function hop(bean:Bean,f:number,name:string,rise:number,extra:ActExtra):Key[]{
 const H=extra.height??(name==='jumpTuck'?1.05:.95),air=def(name).pose,face=extra.face??def(name).face,land=f+2*rise;
 const {air:_a,...body}=air;const after=def(extra.after??'stand');
 const keys:Key[]=[
  {f:f-9,d:6,fast:true,pose:{...POSES.crouchPrep.pose}},{f:f-7,d:5,pose:{sq:-.38}},
  {f:f,d:2,pose:{sq:0}},{f:f,d:rise,pose:{air:H}},{f:f-1,d:4,fast:true,face,pose:{...body,...extra.pose}},
  {f:f+rise,d:rise,pose:{air:0}},
  {f:land-5,d:3,fast:true,pose:{hipY:1.42,lf:[-.24,G,.12],rf:[.24,G,-.04]}},// legs extend down for the deck
  {f:land-2,d:2,fast:true,pose:{...POSES.landCrouch.pose}},// compress on contact (auto squash peaks here too)
  {f:land+10,d:8,face:after.face,pose:{...after.pose,air:undefined as any}},
 ];
 for(const k of keys)if(k.pose)for(const n of Object.keys(k.pose))if((k.pose as any)[n]===undefined)delete (k.pose as any)[n];
 if(extra.apply!==false)bean.say(...keys);
 return keys;
}

// Hit reaction at frame f: instant squash, whiplash lean away from the hit, arms flung, damped wobble, then recover to the pre-hit pose.
// dir 1 = hit from the front (recoil back), -1 = from behind (pitch forward).
export function impact(bean:Bean,f:number,o:{dir?:number,strength?:number,face?:string,recover?:number|false,apply?:boolean}={}):Key[]{
 const s=o.strength??1,dir=o.dir??1,prev=bean.poseAt(f-1),rec=o.recover===undefined?20:o.recover;
 const keys:Key[]=[
  {f,snap:true,face:o.face??'shock'},
  {f,d:2,pose:{sq:-.6*s}},{f:f+2,d:3,pose:{sq:.24*s}},{f:f+5,d:3,pose:{sq:-.1*s}},{f:f+8,d:4,pose:{sq:0}},
  {f,d:3,fast:true,pose:{lean:prev.lean-.34*dir*s,hp:prev.hp-.3*dir*s,hipY:prev.hipY-.12*s,lh:[-.8,1.2,.2],rh:[.8,1.28,.15],rf:[.2,.35*s+G,.35*dir]}},
  {f:f+6,d:5,fast:true,pose:{rf:prev.rf}},
 ];
 if(rec!==false)keys.push({f:f+rec,d:10,face:'worry',pose:{lean:prev.lean,hp:prev.hp,hipY:prev.hipY,lh:prev.lh,rh:prev.rh}});
 if(o.apply!==false)bean.say(...keys);
 return keys;
}
