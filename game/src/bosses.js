// Brack (la Fosse), Voss (le diapason), l'Œil (la Pupille)
import {U} from './gfx.js';
import {Fig,Guard,dyn,lit,LIB,C,clamp,lerp,rnd,pick,dist,hd,angd,turn,TAU} from './actors.js';
import * as A from './audio.js';
import {S} from './save.js';
import {POW} from './data.js';
const loco=(f,v,idle='idle')=>{if(v>2.4)f.play('jog',{speed:clamp(v/LIB.fs('jog'),.55,1.5),fade:.18});else if(v>.3)f.play('walk',{speed:clamp(v/LIB.fs('walk'),.6,2.2),fade:.2});else f.play(idle,{fade:.25,or:'idle'});};
class Base{
  constructor(G,e){this.G=G;this.x=e.x;this.z=e.z;this.h=(e.a||0)*Math.PI/180+Math.PI/2;this.vx=this.vz=0;this.r=.45;this.alive=true;this.fight=false;this.st='wait';this.t=0;this.n=0;this.hs0=[e.x,e.z];this.walkTo=Guard.prototype.walkTo;}
  go(s,t=0){this.st=s;this.t=t;this.T=t;this.done=false;this.route=null;}
  mv(dt){this.x+=this.vx*dt;this.z+=this.vz*dt;const G=this.G,P=G.P;if(P.st!=='dash'){const dx=P.x-this.x,dz=P.z-this.z,d=Math.hypot(dx,dz),m=this.r+.3;if(d<m&&d>0){P.x+=dx/d*(m-d);P.z+=dz/d*(m-d);G.w.move(P,P.r);}}const p={x:this.x,z:this.z};G.w.move(p,this.r,this.circ);this.bump=Math.hypot(p.x-this.x,p.z-this.z)>.03;this.x=p.x;this.z=p.z;}
  pose(){this.f.x=this.x;this.f.z=this.z;this.f.h=this.h;}
  damage(n){this.hp-=n;this.G.hud.boss(this.name,Math.max(0,this.hp/this.max));this.G.spark(this.x,1.5,this.z,n>4?22:7,[1,.85,.6]);if(this.hp<=0)this.die();}
  die(){if(!this.alive)return;this.alive=false;this.hp=0;const G=this.G;G.hs=.35;G.shake(.7);A.buzz(120);A.sfx('s_success');G.hud.boss(null);G.tokens=0;G.over=true;for(const g of G.guards)if(g.alive)g.ko(G.P,{silent:1});}
}
// ===== BRACK =====
class Brack extends Base{
  constructor(G,e){super(G,e);this.f=new Fig('brack');G.group.add(this.f.root);this.pose();this.name='Chef Brack';this.hp=this.max=78;this.dark=0;this.dt0=15;this.cool=1.6;this.camK=.42;this.crowd=G.npcs.filter(n=>n.crowd);}
  start(){this.fight=true;this.G.hud.boss(this.name,1);this.go('duel');A.sfx('crowd_cheer');this.G.tuto('brack');}
  reset(){this.hp=Math.min(this.max,this.hp+14);this.G.hud.boss(this.name,this.hp/this.max);[this.x,this.z]=this.hs0;this.go('duel');this.cool=2;this.dark=0;this.dt0=11;}
  power(k){const G=this.G;if(this.dark>0||!POW[k].seen||!this.fight)return;A.sfx('crowd_gasp');G.susp(9,'La foule t\'a vu');G.hud.toast('Tout le monde regarde. Attends le noir.','alert');G.shake(.2);}
  hit(n,kind){const G=this.G;if(!this.fight)return false;if(kind==='poing'){if(this.st==='hook'||this.st==='slam'){A.sfx('punch_hit',{v:.5});this.damage(n*.5);return true;}this.damage(n*(this.st==='stun'?1.6:1));if(this.st==='duel'&&Math.random()<.3){this.f.play('hit_head',{re:true,fade:.06});this.flinch=.25;}return true;}
    const d=this.dark>0;this.damage(d?(kind==='frappe'?13:9):kind==='frappe'?4:3);const a=hd(G.P,this);this.vx=Math.sin(a)*(d?9:4);this.vz=Math.cos(a)*(d?9:4);this.go('stun',d?1.9:.7);this.f.play(d?'knockback':'hit_chest',{re:true,fade:.06});return true;}
  update(dt,rdt){const G=this.G,P=G.P,f=this.f;
    if(!this.alive){this.vx*=.9;this.vz*=.9;this.mv(dt);this.pose();return;}
    if(!this.fight){loco(f,0,'idle_fold');this.pose();if(!this.sc&&G.t>.6){this.sc=1;G.scene('n5_start',()=>this.start());}return;}
    // coupures de courant
    if(this.dark>0){this.dark-=rdt;U.uDim.value=lerp(U.uDim.value,.07,rdt*14);if(this.dark<=0){A.sfx('lights_on');this.dt0=(this.hp<this.max*.5?9:11.5);G.hud.toast('La lumière revient','alert');}}
    else{U.uDim.value=lerp(U.uDim.value,this.dt0<1.3?.55+.45*Math.sin(G.t*37)*Math.sin(G.t*23):1,rdt*12);this.dt0-=rdt;if(this.dt0<=0){this.dark=4.6;A.sfx('lights_out');G.shake(.15);if(!S.d.heard.n5_mid){S.d.heard.n5_mid=1;G.app.line('n5_mid');}G.hud.toast('Noir complet : frappe','don');P.en=Math.max(P.en,72);}}
    G.hud.dark(this.dark>0?this.dark/4.6:0);this.cool-=dt;this.flinch-=dt;const d=dist(P,this),rage=this.hp<this.max*.5;
    if(this.st==='duel'){const a=hd(this,P);this.h=turn(this.h,a,dt*5);let v=0;if(d>1.75){v=rage?3.1:2.5;this.vx=Math.sin(this.h)*v;this.vz=Math.cos(this.h)*v;}else{this.vx*=.7;this.vz*=.7;}loco(f,this.flinch>0?0:v,'punch_enter');
      if(this.cool<=0&&!(this.dark>0&&Math.random()<.02)){if(d<2.2){this.n=(this.n+1)%(rage?4:3);if(this.n===0||this.n===3&&rage)this.go(rage&&Math.random()<.5?'slam':'hook',rage?.72:.85);else this.go('jab',.42);}else if(d>3.6){this.go('aim',.8);A.sfx('grunt_m',{x:this.x,z:this.z,p:.75});}}}
    else if(this.st==='jab'){this.t-=dt;this.vx*=.7;this.vz*=.7;if(!this.a0){this.a0=1;f.play(this.n%2?'jab':'cross',{re:true,fade:.08,speed:.75});}if(this.t>.15)this.h=turn(this.h,hd(this,P),dt*4);G.gfx.ground.add(3,this.x,this.z,2.1,C.alert,.7,this.h,clamp(1-this.t/.42),.55);if(this.t<=0){this.a0=0;A.sfx('punch_swing',{v:.8});if(d<2.1&&Math.abs(angd(this.h,hd(this,P)))<.62)P.hurt(13,this);this.go('duel');this.cool=this.n===2||rage&&this.n<3?.22:.35;}}
    else if(this.st==='hook'){this.t-=dt;this.vx*=.7;this.vz*=.7;if(!this.a0){this.a0=1;f.play('melee_hook',{re:true,fade:.15,speed:.42});}if(this.t>.25)this.h=turn(this.h,hd(this,P),dt*2.4);G.gfx.ground.add(3,this.x,this.z,2.7,C.alert,1,this.h,clamp(1-this.t/this.T),1.35);if(this.t<=0){this.a0=0;A.sfx('punch_heavy');G.shake(.3);if(d<2.7&&Math.abs(angd(this.h,hd(this,P)))<1.4)P.hurt(27,this);this.go('stun',rage?.8:1.15);f.play('idle_no',{fade:.3});}}
    else if(this.st==='slam'){this.t-=dt;this.vx=this.vz=0;if(!this.a0){this.a0=1;f.play('smash',{re:true,fade:.15,speed:.5});}G.gfx.ground.add(1,this.x,this.z,3.6,C.alert,.9);G.gfx.ground.add(5,this.x,this.z,3.6,C.alert,1,0,clamp(1-this.t/this.T)*.95);if(this.t<=0){this.a0=0;A.sfx('frappe',{p:.8,v:.8});G.shake(.6);G.puff(this.x,.2,this.z,26,[.55,.42,.3],5,.5);G.pulse(this.x,this.z,3.8,C.alert,1);if(d<3.6)P.hurt(24,this);this.go('stun',1);f.play('idle_no',{fade:.3});}}
    else if(this.st==='aim'){this.t-=dt;this.vx*=.6;this.vz*=.6;this.h=turn(this.h,hd(this,P),dt*(this.t>.3?5:.8));loco(f,0,'punch_enter');G.gfx.ground.add(2,this.x+Math.sin(this.h)*3.5,this.z+Math.cos(this.h)*3.5,.6,C.alert,.9,this.h+Math.PI,0,5.8);if(this.t<=0){this.go('charge',.95);A.sfx('riot_shout',{v:.5});}}
    else if(this.st==='charge'){this.t-=dt;const v=9.2;this.vx=Math.sin(this.h)*v;this.vz=Math.cos(this.h)*v;f.play('sprint',{speed:1.05,fade:.08});if(Math.random()<dt*30)G.puff(this.x,.1,this.z,1,[.5,.4,.3],.5,.3);if(!this.done&&d<1.15&&P.st!=='roll'){this.done=true;P.hurt(24,this);}if(this.bump){A.sfx('wall_break',{v:.5});G.shake(.4);G.puff(this.x,1,this.z,10);this.damage(4);if(this.alive){this.go('stun',2);f.play('knockback',{re:true,fade:.08});}}else if(this.t<=0){this.go('duel');this.cool=.8;}}
    else if(this.st==='stun'){this.t-=dt;this.vx*=Math.exp(-dt*5);this.vz*=Math.exp(-dt*5);if(this.t<=0){this.go('duel');this.cool=rnd(.3,.7);}else if(this.T-this.t>.9)f.play('idle_no',{fade:.3});}
    if(this.dark>0){f.hi(C.don,.35);}else f.hi([0,0,0],0);
    this.mv(dt);this.pose();if(Math.random()<dt*.12)A.sfx('crowd_cheer',{v:.4});}
  die(){super.die();const G=this.G;U.uDim.value=1;G.hud.dark(0);this.f.play('death',{re:true,fade:.08,once:true});const a=hd(G.P,this);this.vx=Math.sin(a)*8;this.vz=Math.cos(a)*8;A.sfx('body_fall');setTimeout(()=>{U.uDim.value=1;for(const n of this.crowd)n.f.play(pick(['idle_yes','dance','idle_talk']),{fade:.3});A.sfx('crowd_cheer');G.over=false;G.app.playScene('n5_end',()=>G.finish());},2200);}
}
// ===== VOSS =====
class Voss extends Base{
  constructor(G,e){super(G,e);this.f=new Fig('voss');const b=G.prop('tuning_fork');b&&this.f.attach('hand_r',b);G.group.add(this.f.root);this.pose();this.name='Voss';this.hp=this.max=70;this.cool=2;this.camK=.4;this.waves=[];this.sp=G.objs.filter(o=>o.k==='enceinte_dyn');}
  start(){this.fight=true;this.G.hud.boss(this.name,1);this.go('stalk');this.G.tuto('voss');A.loop('vh','tracker_hum',{v:.35});}
  reset(){this.hp=Math.min(this.max,this.hp+12);this.G.hud.boss(this.name,this.hp/this.max);[this.x,this.z]=this.hs0;this.waves=[];this.go('stalk');this.cool=2;}
  left(){return this.sp.filter(o=>o.st!=='gone').length;}
  power(k){if(!this.fight||this.st==='deaf'||!this.alive)return;const G=this.G;this.heard=.9;A.sfx('tracker_detect',{v:.7});G.pulse(this.x,this.z,2.4,[.95,.65,.2],1);if(this.left()>0&&this.st==='stalk')this.cool=Math.min(this.cool,.35);}
  smashed(o){if(o.k!=='enceinte_dyn'||!this.fight||!this.alive)return;const G=this.G,d=dist(o,this);G.pulse(o.x,o.z,5,[1,.7,.25],1);G.shake(.5);if(d<3.9){this.go('deaf',5.6);this.f.play('hit_head',{re:true});A.sfx('tracker_deaf');A.slow(1);setTimeout(()=>G.slowT>0||A.slow(0),900);G.hud.toast('Voss n\'entend plus rien : frappe','don');G.P.en=Math.max(G.P.en,60);if(!S.d.heard.n8_mid){S.d.heard.n8_mid=1;G.app.line('n8_mid');}}else G.hud.toast('Il était trop loin de l\'enceinte','alert');if(this.left()===0)this.worn=true;}
  hit(n,kind){const G=this.G;if(!this.fight)return false;const open=this.st==='deaf'||this.worn&&this.st!=='wave';if(open){this.damage(kind==='poing'?n*1.5:kind==='frappe'?12:8);if(this.alive&&kind!=='poing'){const a=hd(G.P,this);this.vx=Math.sin(a)*5;this.vz=Math.cos(a)*5;this.f.play('hit_chest',{re:true,fade:.05});}return true;}
    A.sfx('metal_clang',{p:1.5,v:.8});G.spark(this.x+Math.sin(this.h)*.5,1.4,this.z+Math.cos(this.h)*.5,12,[1,.75,.3]);this.damage(.5);if(this.st==='stalk'&&this.alive){this.go('cut',.4);}return false;}
  update(dt,rdt){const G=this.G,P=G.P,f=this.f;if(!this.alive){this.vx*=.9;this.vz*=.9;this.mv(dt);this.pose();return;}
    if(!this.fight){loco(f,0,'idle');this.pose();if(!this.sc&&G.t>.6){this.sc=1;G.scene('n8_start',()=>this.start());}return;}
    this.cool-=dt;this.heard-=dt;const d=dist(P,this),low=this.hp<this.max*.5;
    if(this.st==='stalk'){this.h=turn(this.h,hd(this,P),dt*4);const v=d>1.9?(low?3:2.45):0;if(v){this.walkTo(P.x,P.z,v,dt,1.4);}else{this.vx*=.7;this.vz*=.7;}loco(f,v);if(this.cool<=0){if(d<2.4)this.go('cut',.55);else if(d<8){this.go('wave',.95);A.sfx('eye_charge',{v:.5,p:1.4});}else this.cool=.4;}}
    else if(this.st==='cut'){this.t-=dt;this.vx*=.6;this.vz*=.6;if(!this.a0){this.a0=1;f.play(pick(['sword_a','sword_b']),{re:true,or:'hook',speed:.8,fade:.1});}if(this.t>.15)this.h=turn(this.h,hd(this,P),dt*4);G.gfx.ground.add(3,this.x,this.z,2.6,[1,.65,.2],.9,this.h,clamp(1-this.t/this.T),.9);if(this.t<=0){this.a0=0;A.sfx('punch_swing');if(d<2.6&&Math.abs(angd(this.h,hd(this,P)))<.95)P.hurt(20,this);if(low&&!this.two){this.two=1;this.go('cut',.42);}else{this.two=0;this.go('stalk');this.cool=rnd(1.2,1.9);}}}
    else if(this.st==='wave'){this.t-=dt;this.vx=this.vz=0;f.play('power_burst',{or:'spell_idle',fade:.15});this.h=turn(this.h,hd(this,P),dt*5);G.gfx.ground.add(6,this.x,this.z,1.6,[1,.65,.2],1);if(this.t<=0){const n=low?2:1;for(let i=0;i<n;i++)this.waves.push({x:this.x,z:this.z,r:.4-i*2.6});A.sfx('mirror_ring',{v:.8,p:.75});G.shake(.2);this.go('stalk');this.cool=rnd(2.4,3.4);}}
    else if(this.st==='deaf'){this.t-=dt;this.vx*=Math.exp(-dt*5);this.vz*=Math.exp(-dt*5);f.play('cower',{fade:.3,or:'idle_no'});f.hi(C.don,.5+.3*Math.sin(G.t*8));G.gfx.ground.add(4,this.x,this.z,1.1,C.don,1,0,this.t/5.6);if(this.t<=0){f.hi([0,0,0],0);this.go('wave',.8);}}
    this.waves=this.waves.filter(w=>{w.r+=dt*5.4;if(w.r>10)return false;if(w.r>.2){G.gfx.ground.add(1,w.x,w.z,w.r/.88,[1,.65,.2],clamp(1.4-w.r/9));const q=Math.hypot(P.x-w.x,P.z-w.z);if(!w.h&&Math.abs(q-w.r)<.28&&G.w.los(w.x,w.z,P.x,P.z)){if(P.st==='roll'||P.st==='dash'||P.inv>0){}else{w.h=1;P.hurt(16,{x:w.x,z:w.z});P.slowed=1.5;}}}return true;});P.slowed=(P.slowed||0)-dt;
    // l'enceinte utile s'illumine quand Voss est assez près
    for(const o of this.sp)if(o.st!=='gone'){const n=dist(o,this)<3.6;o.o.u.uHi.value.set(...(n?C.don:[1,.65,.2]),n?.9:.18);G.gfx.ground.add(1,o.x,o.z,3.7,n?C.don:[1,.65,.2],n?.7:.14);}
    this.mv(dt);this.pose();}
  die(){super.die();const G=this.G;A.stop('vh');A.slow(0);this.f.hi([0,0,0],0);this.f.play('fix_kneel',{fade:.3,or:'death'});setTimeout(()=>{G.over=false;G.app.playScene('n8_end',()=>G.finish());},1800);}
}
// ===== L'ŒIL =====
class Eye extends Base{
  constructor(G,e){super(G,e);this.name='L\'Œil';this.hp=this.max=72;this.r=1.9;this.y=3.75;const g=this.g=dyn('oeil_corps');g.position.set(e.x,this.y,e.z);G.group.add(g);this.ir=dyn('oeil_iris');this.ir.position.z=1.28;g.add(this.ir);this.l1=dyn('paupiere');this.l2=dyn('paupiere');this.l2.scale.y=-1;this.l2.m.material.side=2;this.l1.m.material.side=2;g.add(this.l1,this.l2);this.all=[g,this.ir,this.l1,this.l2];for(const q of this.all)lit(G.w,q.u,e.x,e.z+3);this.h=0;this.lid=0;this.lw=0;this.camK=.45;this.mir=null;this.ch=0;this.blasts=[];this.pat=0;this.f=null;}
  start(){if(this.fight||this.sc)return;this.sc=1;const G=this.G;G.ck();G.scene('n10_boss',()=>{this.fight=true;G.hud.boss(this.name,1);A.music('m_boss3');this.go('scan',0);this.warm=2;this.h=hd(this,G.P)+1.6;G.tuto('oeil');for(const g of G.guards)if(g.alive&&Math.hypot(g.x-this.x,g.z-this.z)>9.7)g.go('ko');});}
  reset(){this.hp=Math.min(this.max,this.hp+12);if(this.fight){this.G.hud.boss(this.name,this.hp/this.max);this.go('scan');this.warm=2;this.h=hd(this,this.G.P)+1.6;}this.blasts=[];this.ch=0;}
  hit(n,kind){const G=this.G;if(!this.fight||this.st!=='stun'){A.sfx('metal_clang',{v:.4,p:.7});return false;}this.damage(kind==='poing'?n*1.3:kind==='frappe'?12:7);this.wob=1;A.sfx('eye_blast',{v:.4,p:.7});return true;}
  power(k){if(this.fight&&this.st==='scan'&&POW[k].seen)this.sp=1.6;}
  update(dt,rdt){const G=this.G,P=G.P,gr=G.gfx.ground,x=this.x,z=this.z;const low=this.hp<this.max*.5;let open=1;
    if(!this.alive){this.lw=1;this.lid=lerp(this.lid,1,dt*2);this.pose2(dt);return;}
    if(!this.fight){this.h=turn(this.h,hd(this,P),dt*1.2);this.lid=lerp(this.lid,.35+.1*Math.sin(G.t*2),dt*2);this.pose2(dt);return;}
    if(this.st==='scan'){const ta=hd(this,P);this.sp=Math.max(1,(this.sp||0)-dt*.35);this.rest=Math.max(0,(this.rest||0)-dt);this.warm=Math.max(0,(this.warm||0)-dt);const lin=(low?3.9:3.1)*this.sp*(this.rest>0?.25:1);this.h=turn(this.h,ta,dt*Math.min(1.1,lin/Math.max(2.5,dist(this,P))));const L=9.4;let len=L,mir=null;for(const m of G.mirrors){const am=hd(this,m),dm=Math.hypot(m.x-x,m.z-z);if(Math.abs(angd(this.h,am))<.75/dm&&(!mir||dm<mir.d)){mir={m,d:dm};len=dm;}}
      A.loop('eb','eye_beam',{v:.4});const w=this.warm>0?.16:.5;for(let i=0;i<4;i++){const q=Math.random();G.gfx.parts.add({x:lerp(x+Math.sin(this.h)*1.3,x+Math.sin(this.h)*len,q),y:lerp(3.3,.5,q),z:lerp(z+Math.cos(this.h)*1.3,z+Math.cos(this.h)*len,q),vx:0,vy:.2,vz:0,s:this.warm>0?.07:.2,s1:.02,c:[1,.82,.35],a:.9,t:.22,k:0});}gr.add(2,x+Math.sin(this.h)*(len/2+.8),z+Math.cos(this.h)*(len/2+.8),w,[1,.84,.35],1,this.h+Math.PI,0,Math.max(.1,(len-1.6))/2/w);G.gfx.light(x+Math.sin(this.h)*len*.7,1.2,z+Math.cos(this.h)*len*.7,5.5,[1,.8,.35],2.4);G.gfx.light(x+Math.sin(this.h)*2.6,2,z+Math.cos(this.h)*2.6,4,[1,.8,.35],2.6);
      const px=P.x-x,pz=P.z-z,al=px*Math.sin(this.h)+pz*Math.cos(this.h),si=Math.abs(-px*Math.cos(this.h)+pz*Math.sin(this.h));
      if(this.warm<=0&&al>0&&al<len&&si<w+.2){if(P.hurt(12,this)){this.rest=1.5;G.hud.flash('hurt');}}
      const cover=mir&&al>mir.d-.2&&si<1.05&&al<mir.d+2;this.mir=mir?.m;if(cover||mir&&this.ch>0&&Math.abs(angd(this.h,hd(this,mir.m)))<.09){this.ch+=dt/(1.25);mir.m.o.u.uHi.value.set(1,.85,.4,this.ch*1.4);gr.add(4,mir.m.x,mir.m.z,1.2,[1,.85,.4],1,0,clamp(this.ch));if(this.ch>=1){this.ch=0;A.sfx('mirror_ring');A.sfx('eye_blast',{v:.8});G.shake(.5);G.beam(mir.m.x,1.2,mir.m.z,x+Math.sin(this.h)*1.3,3.4,z+Math.cos(this.h)*1.3,[1,.9,.5]);G.beam(mir.m.x,1.4,mir.m.z,x,3.5,z,[1,.9,.5]);this.go('stun',6);A.stop('eb');G.hud.toast('Il s\'est vu : frappe','don');P.en=Math.max(P.en,60);G.flag('mir');}}else this.ch=Math.max(0,this.ch-dt*1.5);
      for(const m of G.mirrors)if(m!==mir?.m||!cover){const v=m.o.u.uHi.value;v.set(.35,1,.8,.12+.1*Math.sin(G.t*2+m.n));}
      this.pat-=dt;if(this.pat<=0){this.pat=low?3.1:4.6;const n=low?3:1;for(let i=0;i<n;i++)this.blasts.push({x:P.x+(i?rnd(-2.4,2.4):0),z:P.z+(i?rnd(-2.4,2.4):0),t:1.15+i*.25,T:1.15+i*.25});A.sfx('eye_charge',{v:.6});}
      if(low&&!this.call){this.call=1;if(!S.d.heard.n10_mid){S.d.heard.n10_mid=1;G.app.line('n10_mid');}for(const a of[1.2,-1.2]){const g=new Guard(G,{type:'garde',x:x+Math.sin(a)*7.4,z:z+Math.cos(a)*7.4,path:[[x+Math.sin(a)*7.4,z+Math.cos(a)*7.4]]});g.wave=1;G.guards.push(g);g.alert();}}
      open=0;this.lid=lerp(this.lid,.12+(Math.sin(G.t*.9)>.985?.8:0),dt*9);}
    else if(this.st==='stun'){this.t-=dt;A.stop('eb');this.lid=lerp(this.lid,.62+.12*Math.sin(G.t*15),dt*6);this.h+=Math.sin(G.t*9)*dt*.6;gr.add(4,x,z,3.2,C.don,.9,0,this.t/6);for(const q of this.all)q.u.uHi.value.set(...C.don,.35+.25*Math.sin(G.t*8));if(this.t<=0){for(const q of this.all)q.u.uHi.value.w=0;this.go('scan');this.warm=1.2;this.pat=1.4;}}
    this.blasts=this.blasts.filter(b=>{b.t-=dt;gr.add(1,b.x,b.z,1.35,C.alert,.9);gr.add(5,b.x,b.z,1.35,C.alert,1,0,clamp(1-b.t/b.T)*.95);if(b.t<=0){A.sfx('eye_blast',{x:b.x,z:b.z,v:.7});G.shake(.25);G.beam(b.x,5,b.z,b.x,.1,b.z,[1,.8,.35]);G.puff(b.x,.2,b.z,8,[.5,.45,.35],2);G.gfx.light(b.x,1,b.z,4,[1,.7,.3],4,.3);if(Math.hypot(P.x-b.x,P.z-b.z)<1.35)P.hurt(20,b);return false;}return true;});
    this.pose2(dt);}
  pose2(dt){this.wob=(this.wob||0)*Math.exp(-dt*4);const s=1+Math.sin(this.G.t*40)*.05*this.wob;this.g.scale.setScalar(s);this.g.position.y=this.y+Math.sin(this.G.t*1.1)*.08;this.g.rotation.set(.42,this.h,0,'YXZ');this.l1.rotation.x=lerp(-1.25,.02,this.lid);this.l2.rotation.x=lerp(1.25,-.02,this.lid);this.ir.rotation.z+=dt*.5;const k=.9+.1*Math.sin(this.G.t*2.3);this.ir.scale.set(k,k,1);}
  die(){super.die();A.stop('eb');const G=this.G;for(const q of this.all)q.u.uHi.value.w=0;this.blasts=[];for(let i=0;i<8;i++)setTimeout(()=>{G.puff(this.x+rnd(-1.4,1.4),rnd(1,3),this.z+rnd(-1.4,1.4),6,[.5,.45,.4],1.5,.5);G.spark(this.x+rnd(-1,1),rnd(1,3),this.z+rnd(-1,1),14,[1,.8,.4]);A.sfx('glass_break',{v:.5});G.shake(.3);},i*230);setTimeout(()=>{G.over=false;G.app.playScene('n10_end',()=>G.app.choice());},2800);}
}
export function makeBoss(G,e){const b=G.J.boss;return b==='brack'?new Brack(G,e):b==='voss'?new Voss(G,e):new Eye(G,e);}
