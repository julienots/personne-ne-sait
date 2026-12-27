// Personnages : squelette + animations, joueur, gardiens, savants, alliés, caméras, drones
import * as THREE from 'three';
import {clone as skClone} from 'three/addons/utils/SkeletonUtils.js';
import {charMat,xrayMat,dynMat} from './gfx.js';
import {splitBuf} from './world.js';
import * as A from './audio.js';
import {S} from './save.js';
export const LIB={chars:{},clips:{},info:{},dyn:null,barks:null,scaled:new Map()};
export const TAU=Math.PI*2,clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[(Math.random()*a.length)|0];
export const angd=(a,b)=>{let d=(b-a)%TAU;if(d>Math.PI)d-=TAU;if(d<-Math.PI)d+=TAU;return d;};
export const turn=(a,b,m)=>{const d=angd(a,b);return Math.abs(d)<m?b:a+Math.sign(d)*m;};
export const dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
export const hd=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z);
// ---------- objets mobiles
export function initDyn(J,buf){const L={};for(const k in J.items){const I=J.items[k],A=splitBuf(buf,I.v,I.n,J.stride),g=new THREE.BufferGeometry();for(const a in A)g.setAttribute(a,A[a]);g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf.slice(I.i,I.i+I.ni*4)),1));const lo=new THREE.Vector3(...I.lo),hi=new THREE.Vector3(...I.hi);g.boundingSphere=new THREE.Sphere(lo.clone().add(hi).multiplyScalar(.5*J.scale),lo.distanceTo(hi)*.5*J.scale);L[k]=g;}LIB.dyn=L;}
export function dyn(name,o={}){const g=new THREE.Group(),m=new THREE.Mesh(LIB.dyn[name],o.mat||dynMat(o));m.scale.setScalar(1/2000);if(o.shadow!==false)m.layers.enable(1);g.add(m);g.m=m;g.u=m.material.uniforms;return g;}
export function lit(w,u,x,z,k=1){const t=lit.t;w.light(x,z,t);u.uL.value.set(lerp(u.uL.value.x,t[0],k),lerp(u.uL.value.y,t[1],k),lerp(u.uL.value.z,t[2],k));if(k===1||Math.random()<.08)w.key(x,z,u.uK.value);}lit.t=[0,0,0];
// ---------- figurine animée
export class Fig{
  constructor(id,o={}){const src=LIB.chars[id]||LIB.chars.garde||LIB.chars.ilan;this.id=id;this.root=new THREE.Group();const s=this.o=skClone(src.scene);this.root.add(s);this.bones={};
    s.traverse(n=>{if(n.isBone)this.bones[n.name]=n;if(n.isSkinnedMesh){this.mesh=n;n.material=charMat(n.material.map);n.frustumCulled=false;if(!o.noShadow)n.layers.enable(1);}});this.u=this.mesh.material.uniforms;if(o.var)this.u.uVar.value.set(...o.var);
    this.info=LIB.info[id]||{legScale:1,height:1.8};this.mix=new THREE.AnimationMixer(s);this.act={};this.cur=null;this.name='';this.x=this.z=0;this.y=0;this.h=0;this.vis=true;this.k0=0;}
  clip(n){const ls=this.info.legScale||1,k=n+'|'+ls.toFixed(3);let c=LIB.scaled.get(k);if(!c){const b=LIB.clips[n]||LIB.clips.idle;c=b.clone();c.tracks=c.tracks.map(t=>{if(/pelvis\.position/.test(t.name)&&Math.abs(ls-1)>.001){t=t.clone();for(let i=0;i<t.values.length;i++)t.values[i]*=ls;}return t;});LIB.scaled.set(k,c);}return c;}
  has(n){return!!LIB.clips[n];}
  play(n,o={}){if(this.name===n&&!o.re){if(o.speed)this.cur.timeScale=o.speed;return this.cur;}if(!LIB.clips[n]&&!o.q)n=o.or||'idle';let a=this.act[n];if(!a){a=this.act[n]=this.mix.clipAction(this.clip(n));}
    const once=o.once??!(LIB.anim[n]?.loop??true);a.reset();a.enabled=true;a.setLoop(once?THREE.LoopOnce:THREE.LoopRepeat,Infinity);a.clampWhenFinished=true;a.timeScale=o.speed||1;a.setEffectiveWeight(1);if(o.at)a.time=o.at;a.play();
    const f=o.fade??.16;if(this.cur&&this.cur!==a){if(f>0)this.cur.crossFadeTo(a,f,false);else this.cur.stop();}this.cur=a;this.name=n;return a;}
  dur(n){return LIB.anim[n]?.duration||1;}
  attach(bone,obj){this.bones[bone]?.add(obj);}
  update(dt,w,G){const r=this.root;r.position.set(this.x,this.y,this.z);r.rotation.y=this.h;const P=G.P;const d=P?Math.abs(this.x-G.camT.x)+Math.abs(this.z-G.camT.z)*1.2:0;const v=this.vis&&d<(G.viewR||20);r.visible=v;if(!v)return;
    if(this.lod){this.k0=(this.k0+1)%3;this.acc=(this.acc||0)+dt;if(this.k0!==this.lod%3){return;}dt=this.acc;this.acc=0;}
    this.mix.update(dt);lit(w,this.u,this.x,this.z,this.lit?.12:1);this.lit=1;}
  xray(on){if(on&&!this.xm){this.xm=new THREE.SkinnedMesh(this.mesh.geometry,xrayMat);this.xm.bind(this.mesh.skeleton,this.mesh.bindMatrix);this.xm.frustumCulled=false;this.xm.renderOrder=9;this.mesh.parent.add(this.xm);}if(this.xm)this.xm.visible=!!on;}
  hi(c,a){this.u.uHi.value.set(c[0],c[1],c[2],a);}
  dispose(){this.mix.stopAllAction();this.mesh.material.dispose();this.mesh.skeleton.dispose?.();}
}
export const C={seen:[1,.86,.5],calm:[.95,.8,.55],sus:[1,.55,.12],alert:[1,.12,.1],wit:[1,.12,.12],don:[.2,.95,.72],cold:[.4,.8,1]};
// ---------- joueur
export class Player{
  constructor(G,x,z,h){this.G=G;this.f=new Fig('ilan');this.x=x;this.z=z;this.h=h;this.vx=this.vz=0;this.r=.32;this.maxhp=100+(S.d.inv.bandages?28:0);this.hp=this.maxhp;this.en=100;this.st='free';this.t=0;this.crouch=false;this.step=0;this.inv=0;this.unseen=0;this.last=0;this.combo=0;this.ct=0;this.cd={};this.hold=null;G.group.add(this.f.root);this.fr=null;}
  get busy(){return this.st!=='free';}
  set(st,t=0){this.st=st;this.t=t;}
  act(clip,t,o={}){this.set('act',t);this.f.play(clip,{once:true,fade:.1,re:true,speed:o.speed,...o});this.fn=o.fn;this.ft=o.at??-1;this.end=o.end;}
  hurt(d,from,o={}){const G=this.G;if(this.inv>0||this.st==='roll'||this.st==='dash'||this.st==='down'||this.st==='hidden'||G.frozen||G.over)return false;d*=G.diff.dmg;this.hp-=d;this.last=0;G.stats.hurt+=d;this.inv=.45;A.sfx('pain_m',{v:.8});A.sfx('punch_heavy',{v:.8});A.buzz(40);G.hud.flash('hurt');G.shake(.28);if(from){const a=hd(from,this);this.vx=Math.sin(a)*4;this.vz=Math.cos(a)*4;}
    if(this.hold&&d>10)G.powers.drop();if(this.hp<=0){this.hp=0;G.down();}else if(this.st!=='act'||!this.armor){this.set('hurt',.32);this.f.play(Math.random()<.5?'hit_chest':'hit_head',{re:true,fade:.06});}return true;}
  update(dt,inp){const G=this.G,w=G.w,f=this.f;this.inv-=dt;this.unseen-=dt;this.last+=dt;this.ct-=dt;for(const k in this.cd)this.cd[k]-=dt;
    this.en=Math.min(100,this.en+dt*(8.5+(S.d.inv.thermos?3.5:0))*(this.hold?.25:1)*(G.free?2:1));if(this.last>5&&this.hp<this.maxhp&&this.hp>0)this.hp=Math.min(this.maxhp,this.hp+dt*9);
    let mx=inp.x,mz=inp.y,m=Math.hypot(mx,mz);if(G.frozen){mx=mz=m=0;}
    let sp=0;const st=this.st;
    if(st==='free'){
      if(m>.12){const run=m>.62&&!this.crouch;sp=this.crouch?1.75:run?4.5:1.75;if(this.hold)sp*=.72;if(this.slowed>0)sp*=.6;const a=Math.atan2(mx,mz);this.h=turn(this.h,a,dt*(this.crouch?9:12));const k=1-Math.exp(-dt*(run?11:14));this.vx+=(mx/m*sp-this.vx)*k;this.vz+=(mz/m*sp-this.vz)*k;}
      else{const k=Math.exp(-dt*13);this.vx*=k;this.vz*=k;}
      const v=Math.hypot(this.vx,this.vz);if(this.lock&&this.lock.t>0){this.lock.t-=dt;this.h=turn(this.h,this.lock.a,dt*14);}
      if(this.crouch)f.play(v>.35?'crouch_walk':'crouch_idle',{speed:v>.35?clamp(v/LIB.fs('crouch_walk'),.5,2.2):1,fade:.2});
      else if(v>3)f.play('jog',{speed:clamp(v/LIB.fs('jog'),.55,1.5),fade:.18});else if(v>.35)f.play('walk',{speed:clamp(v/LIB.fs('walk'),.6,2),fade:.2});else f.play(this.hold?'spell_idle':G.danger>.6&&f.has('punch_enter')?'idle':'idle',{fade:.25});
      this.step+=v*dt;if(this.step>(this.crouch?.9:v>3?1.25:.8)){this.step=0;if(this.crouch)A.sfx('step_soft',{v:.25});else{const s=G.J.floorSfx||'step_concrete';A.sfx(s,{v:v>3?.5:.22});if(G.night){const R=(v>3?5.2:1.9)*(S.d.inv.semelles?.5:1);G.noise(this.x,this.z,R,'pas');if(v>3)G.pulse(this.x,this.z,R);}}}
    }else{this.t-=dt;
      if(st==='roll'){const k=clamp(this.t/.55);const v=2.2+4.8*k;this.vx=this.rd[0]*v;this.vz=this.rd[1]*v;}
      else if(st==='act'){this.vx*=Math.exp(-dt*12);this.vz*=Math.exp(-dt*12);if(this.lock){this.h=turn(this.h,this.lock.a,dt*14);}const el=(this.T0??0);this.T0=el+dt;if(this.fn&&this.T0>=this.ft){const q=this.fn;this.fn=null;q();}}
      else if(st==='hurt'){this.vx*=Math.exp(-dt*7);this.vz*=Math.exp(-dt*7);}
      else if(st==='dash'){this.dash.t+=dt/.13;const k=clamp(this.dash.t);this.x=lerp(this.dash.x0,this.dash.x1,k);this.z=lerp(this.dash.z0,this.dash.z1,k);}
      if(this.t<=0&&st!=='hidden'&&st!=='down'&&st!=='scene'){const e=this.end;this.end=null;this.T0=0;this.st='free';this.lock=null;if(this.fn){const q=this.fn;this.fn=null;q();}e&&e();}}
    if(this.st!=='dash'&&this.st!=='hidden'&&this.st!=='scene'){const n=Math.ceil(Math.hypot(this.vx,this.vz)*dt/.16)||1;for(let i=0;i<n;i++){this.x+=this.vx*dt/n;this.z+=this.vz*dt/n;w.move(this,this.r);}}
    f.x=this.x;f.z=this.z;f.h=this.h;f.vis=this.st!=='hidden'&&!(this.st==='dash');f.hi(C.don,this.glow>0?this.glow:0);if(this.glow>0)this.glow-=dt*1.6;f.u.uFade.value=this.unseen>0?.35:1;}
  startAct(){this.T0=0;}
  roll(ix,iz){if(this.st!=='free'&&this.st!=='hurt'||this.cd.roll>0||this.G.frozen)return;let a=Math.hypot(ix,iz)>.2?Math.atan2(ix,iz):this.h;this.h=a;this.rd=[Math.sin(a),Math.cos(a)];this.crouch=false;this.set('roll',.55);this.cd.roll=.85;this.f.play('roll',{re:true,fade:.06,speed:this.f.dur('roll')/.72});A.sfx('step_soft',{v:.6});A.sfx('grunt_m',{v:.3});}
}
LIB.fs=n=>LIB.anim[n]?.foot_speed_mps||({walk:1.05,jog:4.2,sprint:5.3,crouch_walk:.9}[n]||1);
// ---------- gardien
const GT={garde:{hp:4,run:3.55,see:8.6,fig:'garde',dmg:19,cd:1.5},garde_lourd:{hp:8,run:2.75,see:8,fig:'garde_lourd',dmg:26,cd:1.9},traqueur:{hp:6,run:3.8,see:8.2,fig:'traqueur',dmg:21,cd:1.25},savant:{hp:1,run:3.2,see:8,fig:'emeri',dmg:0,cd:9}};
export class Guard{
  constructor(G,e,o={}){this.G=G;this.type=e.type||'garde';const T=this.T=GT[this.type];this.f=new Fig(T.fig,{var:this.type==='garde'?pick([[1,1,1],[.97,.97,1],[1,.96,.93]]):null});this.x=e.x;this.z=e.z;this.e=e;this.path=e.path||[[e.x,e.z]];this.h=e.look!==undefined?e.look*Math.PI/180+Math.PI/2:this.path[1]?Math.atan2(this.path[1][0]-e.x,this.path[1][1]-e.z):rnd(TAU);this.h0=this.h1=this.h;
    this.i=0;this.dir=1;this.st='patrol';this.t=rnd(1);this.aw=0;this.hp=T.hp;this.route=null;this.wt=0;this.cool=1;this.day=e.day;this.voice=(Math.random()*3)|0;this.bk=rnd(4,18);this.stag=0;this.r=.34;this.vx=this.vz=0;this.id=e.id;this.st0=0;this.rep=0;G.group.add(this.f.root);
    if(this.type==='garde'){const b=G.prop('flashlight');if(b){this.f.attach('hand_l',b);this.fl=b;}const c=G.prop('baton');if(c){this.f.attach('hand_r',c);this.bat=c;c.visible=false;}}
    if(this.type==='garde_lourd'){const b=G.prop('shield');if(b){this.f.attach('hand_l',b);this.sh=b;}const c=G.prop('baton');if(c)this.f.attach('hand_r',c);}
    if(this.type==='traqueur'){const b=G.prop('tuning_fork');if(b)this.f.attach('hand_r',b);}
    this.f.play('idle');}
  get alive(){return this.st!=='ko'&&this.st!=='gone';}
  bark(c,p=1){if(Math.random()>p)return;const G=this.G;if(G.barkT>0)return;G.barkT=2.2;const L=LIB.barks[c];const i=(Math.random()*L.length)|0;A.voice(c==='scientist'?'bark_scientist_'+i+'_0':'bark_'+c+'_'+i+'_'+this.voice,{x:this.x,z:this.z,v:.95});G.hud.say(this,L[i]);}
  go(st,t=0){if(this.st===st)return;this.st=st;this.t=t;this.route=null;this.st0=0;if(this.bat)this.bat.visible=st==='alert'||st==='atk';}
  // visibilité du joueur : 0 = invisible, sinon proximité 0..1
  sees(bonus=1){const G=this.G,P=G.P;if(P.st==='hidden'||P.unseen>0||P.st==='down'||this.day||this.blind>0||G.safe)return 0;const dx=P.x-this.x,dz=P.z-this.z,d=Math.hypot(dx,dz);let R=this.T.see*bonus;const al=this.st==='alert'||this.st==='atk';if(al)R*=1.45;else{R*=G.lum<.1?.62:G.lum<.2?.8:1;if(P.crouch)R*=.86;}if(G.slowT>0&&S.d.pw.souffle>2)R*=.25;
    if(d>R)return 0;const a=Math.abs(angd(this.h,Math.atan2(dx,dz)));const fov=al?1.25:d<2.2?1.15:.62;if(a>fov*(bonus>1?1.25:1))return 0;if(!G.w.los(this.x,this.z,P.x,P.z,P.crouch))return 0;return 1-d/R*.75;}
  walkTo(x,z,sp,dt,stopd=.25){const G=this.G,w=G.w;if(!this.route||this.rt<=0&&Math.hypot(x-this.rx,z-this.rz)>.7){if(G.pathBudget<=0&&this.route)return false;G.pathBudget--;this.route=w.path(this.x,this.z,x,z)||[];this.rx=x;this.rz=z;this.rt=.45;this.stuck=0;}this.rt-=dt;
    let p=this.route[0];while(p&&Math.hypot(p[0]-this.x,p[1]-this.z)<(this.route.length>1?.3:stopd)){this.route.shift();p=this.route[0];}
    if(!p){this.vx*=.8;this.vz*=.8;return Math.hypot(x-this.x,z-this.z)<Math.max(.6,stopd+.3)||!this.route.length;}
    const a=Math.atan2(p[0]-this.x,p[1]-this.z);this.h=turn(this.h,a,dt*(sp>2.5?9:5));const k=Math.max(.15,Math.cos(angd(this.h,a)));const vx=Math.sin(a)*sp*k,vz=Math.cos(a)*sp*k,q=1-Math.exp(-dt*8);this.vx+=(vx-this.vx)*q;this.vz+=(vz-this.vz)*q;return false;}
  hear(x,z,R,kind){if(!this.alive||this.day||this.st==='alert'||this.st==='atk'||this.st==='wit'||this.st==='daze'||this.st==='held')return;const d=Math.hypot(x-this.x,z-this.z);if(d>R)return;const muf=this.G.w.los(this.x,this.z,x,z)?1:.62;if(d>R*muf)return;
    if(kind==='pas'){this.aw=Math.min(.95,this.aw+.16);if(this.st==='patrol'&&this.aw>.3)this.look(x,z);}else{this.look(x,z);this.aw=Math.max(this.aw,.35);}}
  look(x,z){if(this.st!=='sus'){this.go('sus',.55);this.bark('suspect',.7);A.sfx('s_seen',{v:.0});}else if(this.t<=0&&this.phase===2)this.phase=1;this.ix=x;this.iz=z;this.phase=this.st0===0?0:this.phase;if(this.st0>1){this.phase=1;this.route=null;}}
  alert(why){if(!this.alive||this.day)return;if(this.type==='savant'){if(this.st!=='flee'){this.go('flee');this.bark('scientist');this.G.alerted(this);}return;}if(this.st==='alert'||this.st==='atk')return;const was=this.st;this.go('alert');this.lost=0;this.lx=this.G.P.x;this.lz=this.G.P.z;this.cool=rnd(.4,1);if(was!=='alert'){this.G.alerted(this);this.bark('alert',.85);A.sfx('s_alert',{x:this.x,z:this.z,r:22,v:.55});}}
  witness(){if(!this.alive||this.st==='wit'||this.day)return;this.go('wit');this.wt=this.wT=(6+(S.d.inv.brouilleur?2:0))*this.G.diff.wit;this.G.witnessed(this);this.bark('witness');this.h=hd(this,this.G.P);this.f.play('hands_up',{or:'hit_chest',re:true});}
  forget(){this.go('daze',2.8);this.aw=0;this.wt=0;this.blind=4.2;this.f.play('idle_no',{re:true});this.bark('forget',.9);}
  hit(n,from,o={}){if(!this.alive)return;const G=this.G;const front=from&&Math.abs(angd(this.h,hd(this,from)))<1.05;
    if(this.type==='garde_lourd'&&front&&!o.pierce&&this.st!=='wit'&&this.stag<=0){A.sfx('metal_clang',{x:this.x,z:this.z});G.spark(this.x+Math.sin(this.h)*.5,1.2,this.z+Math.cos(this.h)*.5,8,[1,.8,.4]);if(o.push){this.stag=1.1;this.go('alert');this.f.play('shield_break',{re:true,or:'hit_chest'});this.vx=-Math.sin(this.h)*4;this.vz=-Math.cos(this.h)*4;}else this.f.play('shield_idle',{or:'idle'});return false;}
    this.hp-=n;if(this.st==='wit')this.hp=0;G.spark(this.x,1.35,this.z,6,[1,.85,.6]);
    if(this.hp<=0){this.ko(from,o);return true;}
    this.stag=this.type==='garde_lourd'?.25:.42;if(this.st==='atk'&&this.type!=='garde_lourd'){this.st='alert';}this.f.play(Math.random()<.5?'hit_head':'hit_chest',{re:true,fade:.05});if(from){const a=hd(from,this);this.vx=Math.sin(a)*2.6;this.vz=Math.cos(a)*2.6;}if(this.st!=='alert'&&this.st!=='atk')this.alert();return true;}
  ko(from,o={}){const G=this.G;if(!this.alive)return;const was=this.st;this.go('ko');this.aw=0;this.koT=0;this.wt=0;this.found=false;S.d.st.ko++;G.stats.ko++;if(this.fl)this.fl.visible=false;
    if(!o.choke){this.f.play(o.big?'knockback':'death',{re:true,fade:.07,once:true,speed:o.big?1:1.5});this.koN=o.big?1:0;const a=from?hd(from,this):this.h+Math.PI;const k=o.big?9:2.5;this.vx=Math.sin(a)*k;this.vz=Math.cos(a)*k;if(o.big)this.h=a+Math.PI;}
    setTimeout(()=>A.sfx('body_fall',{x:this.x,z:this.z,v:.7}),o.choke?10:380);if(!o.silent)G.noise(this.x,this.z,3.2,'chute');G.onKO&&G.onKO(this,was);}
  wake(){this.st='patrol';this.hp=this.T.hp;this.go('daze',1.8);this.f.play('get_up',{re:true,fade:.25});if(this.fl)this.fl.visible=true;}
  update(dt,rdt){const G=this.G,P=G.P,w=G.w,f=this.f;this.st0+=dt;if(this.blind>0)this.blind-=dt;const st=this.st;let sp=0,clip=null;
    if(st==='ko'){this.vx*=Math.exp(-dt*5);this.vz*=Math.exp(-dt*5);this.koT+=dt;if(this.koN===1&&this.koT>.62){this.koN=2;f.play('death',{re:true,fade:.2,at:1.2});}this.integrate(dt);f.x=this.x;f.z=this.z;f.h=this.h;return;}
    if(st==='held'){this.vx=this.vz=0;f.play('float_idle',{or:'jump_loop'});return;}
    if(st==='choked'){f.x=this.x;f.z=this.z;f.h=this.h;return;}
    // perception
    if(!this.day&&!G.over&&!G.frozen){const s=(st==='daze')?0:this.sees();this.sv=s;
      if(s>0&&st!=='alert'&&st!=='atk'&&st!=='wit'&&st!=='flee'){const r=(s*s*2.4+.32)*G.diff.see*(this.type==='savant'?.7:1);this.aw+=dt*r;if(this.aw>.42&&st==='patrol'){this.look(P.x,P.z);}if(this.aw>=1){this.aw=1;this.alert();}}
      else if(st!=='alert'&&st!=='atk')this.aw=Math.max(0,this.aw-dt*(st==='sus'?.12:.3));
      if(G.exposed>0&&st!=='wit'&&st!=='daze'&&!G.free&&this.sees(1.3)>0){this.witness();}
      // corps découverts
      if((st==='patrol'||st==='sus')&&(this.bc=(this.bc||0)-dt)<=0){this.bc=.35;for(const b of G.guards)if(b.st==='ko'&&!b.found&&!b.hiddenBody&&dist(b,this)<6&&Math.abs(angd(this.h,hd(this,b)))<.8&&w.los(this.x,this.z,b.x,b.z)){b.found=true;this.go('sus',.4);this.ix=b.x;this.iz=b.z;this.phase=0;this.wakeB=b;this.bark('body');this.aw=Math.max(this.aw,.5);G.susp(3,'Un corps a été trouvé');break;}}}
    if(this.stag>0){this.stag-=dt;this.vx*=Math.exp(-dt*6);this.vz*=Math.exp(-dt*6);this.integrate(dt);f.x=this.x;f.z=this.z;f.h=this.h;return;}
    if(st==='patrol'){const p=this.path[this.i];if(this.t>0){this.t-=dt;this.vx=this.vz=0;if(this.path.length===1)this.h=turn(this.h,this.h0+Math.sin(this.st0*.5+this.voice)*.35,dt*1.6);else if(this.e.wait>1.5)this.h=turn(this.h,this.h1+Math.sin(this.st0*1.1)*.75,dt*1.8);clip=this.e.anim||(this.type==='garde_lourd'?'shield_idle':this.type==='garde'&&this.fl?'idle_torch':'idle');if(this.t<=0&&this.path.length>1)this.route=null;}
      else if(this.path.length>1||Math.hypot(p[0]-this.x,p[1]-this.z)>.5){sp=this.day?1.05:1.3;if(this.walkTo(p[0],p[1],sp,dt)){this.h1=this.h;this.t=(this.e.wait??1)*rnd(.8,1.2)+.01;this.st0=0;if(this.e.loop)this.i=(this.i+1)%this.path.length;else if(this.path.length>1){if(this.i+this.dir<0||this.i+this.dir>=this.path.length)this.dir*=-1;this.i+=this.dir;}else{this.t=1e9;}}}
      else this.t=1e9;
      if(!this.day&&(this.bk-=dt)<0){this.bk=rnd(16,40);if(dist(this,P)<11)this.bark('idle',.8);}}
    else if(st==='sus'){this.t-=dt;if(this.phase===0){this.vx*=.85;this.vz*=.85;this.h=turn(this.h,Math.atan2(this.ix-this.x,this.iz-this.z),dt*5);clip='idle';if(this.t<=0){this.phase=1;this.route=null;}}
      else if(this.phase===1){sp=1.75;if(this.walkTo(this.ix,this.iz,sp,dt,.7)||this.st0>14){this.phase=2;this.t=2.8;this.h1=this.h;if(this.wakeB){const b=this.wakeB;this.wakeB=null;if(b.st==='ko'&&dist(b,this)<2){b.wake();this.t=3.4;this.f.play('interact',{re:true});this.noclip=1.4;}}}}
      else{this.vx=this.vz=0;this.h=turn(this.h,this.h1+Math.sin((2.8-this.t)*2.4)*1.3,dt*3.4);clip=(this.noclip-=dt)>0?null:f.has('look_around')?'look_around':'idle_torch';if(this.t<=0){this.go('patrol');this.t=0;this.bark('lost',.35);}}}
    else if(st==='alert'){const s=this.sv,d=dist(this,P);if(s>0||d<1.6&&P.st!=='hidden'&&P.unseen<=0){this.lost=0;this.lx=P.x;this.lz=P.z;}else this.lost+=dt;this.cool-=dt;
      if(P.st==='hidden'&&this.lost<.6&&d<7&&!this.sawHide){this.sawHide=true;}
      if(this.lost>5||(P.st==='down')){this.sawHide=false;this.go('sus');this.ix=this.lx;this.iz=this.lz;this.phase=1;this.aw=.5;this.bark('lost',.8);}
      else if(P.st==='hidden'&&this.sawHide&&d<1.9){G.pullOut(this);this.sawHide=false;}
      else{const T=this.T;if(d<1.55&&this.lost<.5){this.vx*=.7;this.vz*=.7;this.h=turn(this.h,hd(this,P),dt*8);clip=this.type==='garde_lourd'?'shield_idle':'idle';if(this.cool<=0&&G.tokens<2&&Math.abs(angd(this.h,hd(this,P)))<.5){this.go('atk');this.t=this.T.wind=this.type==='traqueur'?.46:.6;G.tokens++;f.play(this.type==='garde_lourd'?'shield_bash':this.type==='traqueur'?'melee_hook':pick(['sword_a','sword_b']),{re:true,fade:.1,speed:.8,or:'hook'});}}
        else{let tx=this.lx,tz=this.lz;sp=T.run*(G.tokens>=2&&d<3.2?.35:1);if(this.lost<.4&&d>1.3){const a=hd(P,this)+((this.voice-1)*.35);tx=P.x+Math.sin(a)*1.1;tz=P.z+Math.cos(a)*1.1;if(!w.free(tx,tz)){tx=P.x;tz=P.z;}}if(this.walkTo(tx,tz,sp,dt,.35)&&this.lost>.4){this.h+=dt*3;clip='idle_torch';}}}}
    else if(st==='atk'){this.t-=dt;this.vx*=.8;this.vz*=.8;if(this.t>.2)this.h=turn(this.h,hd(this,P),dt*3);const k=1-this.t/.6;if(this.t>0)G.gfx.ground.add(3,this.x,this.z,this.type==='garde_lourd'?2.1:1.9,C.alert,.9,this.h,clamp(k),.8,.03);
      if(this.t<=0&&!this.done){this.done=true;A.sfx('punch_swing',{x:this.x,z:this.z});const d=dist(this,P);if(d<(this.type==='garde_lourd'?2.1:1.9)&&Math.abs(angd(this.h,hd(this,P)))<.85&&P.y!==9)P.hurt(this.T.dmg,this);}
      if(this.t<-.45){this.done=false;G.tokens=Math.max(0,G.tokens-1);this.go('alert');this.cool=this.T.cd*rnd(.8,1.3);}f.x=this.x;f.z=this.z;f.h=this.h;this.integrate(dt);return;}
    else if(st==='wit'){this.wt-=dt;const e=this.wT-this.wt;if(e<1.1){clip='hands_up';this.vx=this.vz=0;this.h=turn(this.h,hd(this,P),dt*6);}else{const d=dist(this,P);if(d<5&&e<this.wT*.7&&!this.fled){const a=hd(P,this);this.fx=this.x+Math.sin(a)*4;this.fz=this.z+Math.cos(a)*4;this.fled=true;}if(this.fx!==undefined&&!this.walkTo(this.fx,this.fz,1.5,dt,.5)&&e<4){sp=1.5;}else{this.fx=undefined;this.vx=this.vz=0;clip='guard_radio';this.h=turn(this.h,hd(this,P),dt*4);}}
      if(this.wt<=0){this.fled=false;this.fx=undefined;G.report(this);this.go('alert');this.lost=0;this.lx=P.x;this.lz=P.z;}}
    else if(st==='daze'){this.vx*=.8;this.vz*=.8;this.t-=dt;if(this.t<=0){this.fled=false;this.fx=undefined;this.go('patrol');this.t=.4;}}
    else if(st==='flee'){if(!this.fl0){let b=null,bd=1e9;for(const g of G.guards)if(g.alive&&g.type!=='savant'){const d=dist(g,this);if(d<bd){bd=d;b=g;}}this.fl0=b||this;}sp=this.T.run;const g=this.fl0;if(this.walkTo(g.x,g.z,sp,dt,1.2)||this.st0>12){if(g.alive)g.alert();this.go('sus',.5);this.phase=2;this.t=3;this.h1=this.h;this.fl0=null;f.play('cower');clip='cower';}}
    this.integrate(dt);const v=Math.hypot(this.vx,this.vz);
    if(st!=='daze'&&!(st==='sus'&&this.noclip>0)){if(v>2.2)f.play('jog',{speed:clamp(v/LIB.fs('jog'),.6,1.5),fade:.2});else if(v>.25)f.play(this.crouched?'crouch_walk':this.day?'walk_formal':'walk',{speed:clamp(v/LIB.fs('walk'),.6,2),fade:.25});else if(clip)f.play(clip,{fade:.25,or:'idle'});else if(f.name==='jog'||f.name==='walk'||f.name==='walk_formal')f.play('idle',{fade:.25});}
    this.sd=(this.sd||0)+v*dt;if(this.sd>(v>2.2?1.3:.82)){this.sd=0;A.sfx('step_boot',{x:this.x,z:this.z,r:10,v:v>2.2?.6:.34});}
    f.x=this.x;f.z=this.z;f.h=this.h;}
  integrate(dt){this.x+=this.vx*dt;this.z+=this.vz*dt;const G=this.G;for(const g of G.guards){if(g===this||!g.alive||!this.alive)continue;const dx=this.x-g.x,dz=this.z-g.z,d=dx*dx+dz*dz;if(d<.5&&d>0){const q=Math.sqrt(d);this.x+=dx/q*(.707-q)*.3;this.z+=dz/q*(.707-q)*.3;}}
    const P=G.P;if(this.alive&&P&&P.st!=='dash'&&P.st!=='hidden'){const dx=this.x-P.x,dz=this.z-P.z,d=Math.hypot(dx,dz);if(d<.66&&d>0){this.x+=dx/d*(.66-d);this.z+=dz/d*(.66-d);}}G.w.move(this,this.r-.04);}
  cone(){const st=this.st,G=this.G;if(!this.alive||this.day||st==='daze'||st==='held'||st==='choked'||st==='flee'||st==='wit')return;let R=this.T.see;const al=st==='alert'||st==='atk';if(al)R*=1.1;const c=al?C.alert:this.aw>.02||st==='sus'?C.sus:C.calm;const k=(al?(this.wave?.16:.42):.5+this.aw*.5)*({n2:.42,n3:.45,n6:.45}[G.id]||1);G.gfx.cones.add(G.w,this.x,this.z,this.h,al?.8:.62,R,[c[0]*k,c[1]*k,c[2]*k],G.P.crouch);}
}
// ---------- allié (émeute)
export class Ally{
  constructor(G,e){this.G=G;this.f=new Fig(e.char);this.x=e.x;this.z=e.z;this.h=Math.PI;this.vx=this.vz=0;this.r=.34;this.cool=rnd(1);this.off=rnd(TAU);this.f.play('idle',{fade:0});G.group.add(this.f.root);this.walkTo=Guard.prototype.walkTo;}
  update(dt){const G=this.G,P=G.P,f=this.f;let t=null,bd=9;for(const g of G.guards)if(g.alive){const d=dist(g,this);if(d<bd){bd=d;t=g;}}this.cool-=dt;let v=0;
    if(this.hitT>0){this.hitT-=dt;if(this.hitT<=0&&this.tg&&this.tg.alive&&dist(this.tg,this)<1.9){this.tg.hit(f.id==='louis'?2:1,this,{pierce:f.id==='louis',ally:1});A.sfx('punch_hit',{x:this.x,z:this.z,v:.6});}this.vx*=.7;this.vz*=.7;}
    else if(t){if(bd<1.45){this.vx*=.7;this.vz*=.7;this.h=turn(this.h,hd(this,t),dt*9);if(this.cool<=0){this.cool=rnd(1.2,2);this.tg=t;this.hitT=.32;f.play(pick(['jab','cross','hook']),{re:true,fade:.08});}else if(this.cool<.7)f.play('idle');}else this.walkTo(t.x,t.z,3.6,dt,1.2);}
    else{const x=P.x+Math.cos(this.off)*1.9,z=P.z+Math.sin(this.off)*1.9+.6;const d=Math.hypot(x-this.x,z-this.z);if(d>1.4)this.walkTo(x,z,d>4?4.2:2,dt,.6);else{this.vx*=.8;this.vz*=.8;}}
    this.x+=this.vx*dt;this.z+=this.vz*dt;for(const g of[...G.allies,P]){if(g===this)continue;const dx=this.x-g.x,dz=this.z-g.z,d=Math.hypot(dx,dz);if(d<.7&&d>0){this.x+=dx/d*(.7-d)*.4;this.z+=dz/d*(.7-d)*.4;}}G.w.move(this,.32);v=Math.hypot(this.vx,this.vz);
    if(!(this.hitT>0)){if(v>2.2)f.play('jog',{speed:clamp(v/LIB.fs('jog'),.6,1.5)});else if(v>.3)f.play('walk',{speed:clamp(v/LIB.fs('walk'),.6,2)});else if(f.name==='jog'||f.name==='walk')f.play('idle');}f.x=this.x;f.z=this.z;f.h=this.h;}
}
// ---------- caméra murale
export class Cam{
  constructor(G,e){this.G=G;this.x=e.x;this.z=e.z;this.h0=e.a*Math.PI/180+Math.PI/2;this.sw=(e.sweep||0)*Math.PI/180;this.h=this.h0;this.t=rnd(6);this.aw=0;this.alive=true;this.g=dyn('camera_tete');this.p=dyn('camera_pied');this.g.position.set(e.x,2.3,e.z);this.p.position.set(e.x,2.3,e.z);this.p.rotation.y=this.h0;G.group.add(this.g,this.p);lit(G.w,this.g.u,e.x,e.z);lit(G.w,this.p.u,e.x,e.z);this.R=8;this.wt=0;}
  update(dt){const G=this.G,P=G.P;if(!this.alive){this.g.rotation.x=lerp(this.g.rotation.x,1.0,dt*6);if(Math.random()<dt*1.5)G.spark(this.x,2.2,this.z,3,[1,.8,.4]);return;}this.t+=dt;const s=this.sees();
    if(this.wt>0){this.wt-=dt;if(this.wt<=0){G.report(this);}}else if(!s)this.h=this.h0+Math.sin(this.t*.55)*this.sw;else this.h=turn(this.h,hd(this,P),dt*.8);this.g.rotation.set(.5,this.h,0,'YXZ');
    if(s&&!G.over&&!G.frozen){this.aw+=dt*(s*1.5+.35)*G.diff.see;if(G.exposed>0&&!this.wt&&!G.free){this.wt=this.wT=(6+(S.d.inv.brouilleur?2:0))*G.diff.wit;G.witnessed(this);}if(this.aw>=1){this.aw=0;G.alarm(P.x,P.z,16,'Caméra');G.susp(4,'Une caméra t\'a filmé');}}else this.aw=Math.max(0,this.aw-dt*.4);}
  sees(){const P=this.G.P;if(this.G.safe||P.st==='hidden'||P.unseen>0||P.st==='down')return 0;const d=dist(this,P);if(d>this.R||Math.abs(angd(this.h,hd(this,P)))>.52)return 0;return this.G.w.los(this.x+Math.sin(this.h0)*.35,this.z+Math.cos(this.h0)*.35,P.x,P.z)?1-d/this.R*.7:0;}
  cone(){if(!this.alive)return;const c=this.wt>0?C.alert:this.aw>.02?C.sus:C.cold;this.G.gfx.cones.add(this.G.w,this.x+Math.sin(this.h0)*.35,this.z+Math.cos(this.h0)*.35,this.h,.5,this.R,[c[0]*.55,c[1]*.55,c[2]*.55]);}
  break(){if(!this.alive)return;this.alive=false;this.wt=0;this.aw=0;S.d.st.cameras++;const G=this.G;G.spark(this.x,2.2,this.z,22,[1,.85,.5]);A.sfx('camera_break',{x:this.x,z:this.z});G.noise(this.x,this.z,4.5,'bris');}
}
// ---------- drone rond
export class Drone{
  constructor(G,e){this.G=G;this.x=e.x;this.z=e.z;this.path=e.path;this.loop=e.loop;this.i=0;this.dir=1;this.h=0;this.aw=0;this.alive=true;this.t=rnd(5);this.g=dyn('drone');this.hel=[];for(const[a,b]of[[1,1],[1,-1],[-1,1],[-1,-1]]){const q=dyn('drone_helice',{shadow:false});q.position.set(a*.33,.09,b*.33);this.g.add(q);this.hel.push(q);}G.group.add(this.g);this.cool=0;this.R=6;this.y=1.75;this.id='d'+Math.random();}
  update(dt){const G=this.G,P=G.P;this.t+=dt;if(!this.alive){if(this.y>.2){this.vy=(this.vy||0)-9*dt;this.y+=this.vy*dt;this.g.rotation.z+=dt*5;}else this.y=.2;this.g.position.y=this.y;return;}
    const s=this.sees();const p=this.path[this.i];if(this.aw>.45){this.h=turn(this.h,hd(this,P),dt*2.4);if(dist(this,P)>3&&s){this.x+=Math.sin(this.h)*dt*1.4;this.z+=Math.cos(this.h)*dt*1.4;}}else{const a=Math.atan2(p[0]-this.x,p[1]-this.z);this.h=turn(this.h,a,dt*1.8);const v=1.5*Math.max(0,Math.cos(angd(this.h,a)));this.x+=Math.sin(this.h)*v*dt;this.z+=Math.cos(this.h)*v*dt;if(Math.hypot(p[0]-this.x,p[1]-this.z)<.5){if(this.loop)this.i=(this.i+1)%this.path.length;else{if(this.i+this.dir<0||this.i+this.dir>=this.path.length)this.dir*=-1;this.i+=this.dir;}}}
    if(s&&!G.over&&!G.frozen){this.aw=Math.min(1,this.aw+dt*(s*1.5+.3)*G.diff.see);if(G.exposed>0&&!this.wt){this.wt=this.wT=(6+(S.d.inv.brouilleur?2:0))*G.diff.wit;G.witnessed(this);}if(this.aw>=1){this.cool-=dt;if(!this.al){this.al=1;G.alarm(P.x,P.z,15,'Drone');G.susp(3,'Un drone t\'a repéré');}if(this.cool<=0){this.cool=1.5;A.sfx('drone_zap',{x:this.x,z:this.z});G.beam(this.x,this.y,this.z,P.x,1.1,P.z,[.5,.85,1]);P.hurt(11,this);}}}else{this.aw=Math.max(0,this.aw-dt*.25);if(this.aw<.1)this.al=0;}
    if(this.wt>0){this.wt-=dt;if(this.wt<=0)G.report(this);}
    this.g.position.set(this.x,this.y+Math.sin(this.t*2.2)*.07,this.z);this.g.rotation.set(.1,this.h,Math.sin(this.t*1.7)*.06,'YXZ');for(const h of this.hel)h.rotation.y+=dt*38;lit(G.w,this.g.u,this.x,this.z,.2);for(const h of this.hel)h.u.uL.value.copy(this.g.u.uL.value);if(dist(this,P)<11)A.loop(this.id,'drone_hum',{x:this.x,z:this.z,r:9,v:.5});else A.stop(this.id);}
  sees(){const P=this.G.P;if(this.G.safe||P.st==='hidden'||P.unseen>0||P.st==='down')return 0;const d=dist(this,P);if(d>this.R||Math.abs(angd(this.h,hd(this,P)))>.6)return 0;return this.G.w.los(this.x,this.z,P.x,P.z)?1-d/this.R*.7:0;}
  cone(){if(!this.alive)return;const c=this.wt>0||this.aw>=1?C.alert:this.aw>.02?C.sus:C.cold;this.G.gfx.cones.add(this.G.w,this.x,this.z,this.h,.6,this.R,[c[0]*.55,c[1]*.55,c[2]*.55]);}
  break(){if(!this.alive)return;this.alive=false;this.wt=0;this.aw=0;A.stop(this.id);const G=this.G;G.spark(this.x,this.y,this.z,24,[.6,.9,1]);A.sfx('camera_break',{x:this.x,z:this.z});G.noise(this.x,this.z,5,'bris');S.d.st.cameras++;}
}
