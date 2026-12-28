// Un habitant : corps, perception, réactions, combat
import {Fig,duree,frappeT,LIB} from './fig.js';
import * as A from './audio.js';
import {clamp,lerp,damp,dampA,angd,rnd,pick,TAU,hd} from './u.js';
const G=24;
export const TYPES={garde:{hp:34,v:5.4,d:11,p:1},taser:{hp:34,v:5.0,d:10,p:9},lourd:{hp:90,v:4.0,d:20,p:1.4},traqueur:{hp:110,v:7.6,d:16,p:1.3},detenu:{hp:26,v:4.8,d:8,p:1},village:{hp:20,v:5.2,d:0,p:0}};
let UID=1;
export class Pnj{
  constructor(V,o){this.V=V;this.M=V.M;this.uid=UID++;Object.assign(this,{fig:'garde',type:'garde',role:'garde',voix:pick(['a','b','c']),x:0,y:0,z:0,h:0,st:'vie',t:0,v:0,vx:0,vz:0,vy:0,aw:0,hp:0,var:null,nom:null,f:null,sol:true,vt:Math.random()*.2,lum:[.1,.1,.1,1],lt:0,bk:rnd(4,20)},o);this.T=TYPES[this.type];this.hpM=this.hp=o.hp||this.T.hp;this.ch=null;this.r=.32;}
  get actif(){return!!this.f;}
  get hs(){return this.st==='ko'||this.st==='vol'||this.st==='tenu'||this.st==='terre';}
  incarne(){if(this.f)return;const f=this.f=this.V.prend(this.fig,this.var);f.root.visible=true;this.accu=0;const s=this.V.S;if(this.role==='garde'){if(this.type==='lourd')this.arme('shield','hand_l');else if(this.type==='traqueur')this.arme('tuning_fork','hand_r');else this.arme('baton','hand_r');}
    this.act&&this.st==='vie'?f.play(this.act,{fade:0,at:Math.random()*2}):f.libre(0);this.M.terre.sonde(this.x,this.y+1.2,this.z,this.lum);f.lum(this.lum,1);if(!this.assis)this.pose0();}
  pose0(){const p=this.M.ph;const g=p.ground(this.x,this.z,this.y+.4,.2);if(Math.abs(g.y-this.y)<1.4)this.y=g.y;}
  arme(n,os){const f=this.f;if(!LIB.props[n])return;const k='_'+n;if(!f[k]){f[k]=LIB.props[n].clone();f.attache(os,f[k]);this.V.habille(f[k],f);}for(const q of['shield','baton','tuning_fork','flashlight'])if(f['_'+q])f['_'+q].visible=q===n;}
  desincarne(){if(!this.f)return;this.V.rend(this.f);this.f=null;if(this.ch){this.ch.mort=true;this.ch=null;}this.pts=null;}
  dit(cat,p=1,r=22){if(!this.f||Math.random()>p||this.V.tc[cat]>0)return;this.V.tc[cat]=cat==='repos'?9:2.2;this.V.cri(this,cat,r);}
  // ---- marche
  tourneVers(a,dt,k=9){this.h=dampA(this.h,a,k,dt);}
  avance(dt,a,v){const ac=v>this.v?12:22;this.v=v>this.v?Math.min(v,this.v+ac*dt):Math.max(v,this.v-ac*dt);if(a!==null)this.h+=clamp(angd(this.h,a),-(this.v>3?6:8)*dt,(this.v>3?6:8)*dt);const vx=Math.sin(this.h)*this.v,vz=Math.cos(this.h)*this.v;this.x+=vx*dt;this.z+=vz*dt;}
  corps(dt){ // séparation, murs, sol
    const L=this.V.pres;for(const q of L){if(q===this||q.hs||q.assis)continue;const dx=this.x-q.x,dz=this.z-q.z,d=dx*dx+dz*dz;if(d<.42&&d>1e-5&&Math.abs(q.y-this.y)<1.2){const l=Math.sqrt(d),k=(.65-l)*.5;this.x+=dx/l*k;this.z+=dz/l*k;}}
    const P=this.M.P;if(P.st!=='jeep'&&Math.abs(P.y-this.y)<1.3){const dx=this.x-P.x,dz=this.z-P.z,d=Math.hypot(dx,dz);if(d<.62&&d>.01){this.x+=dx/d*(.62-d);this.z+=dz/d*(.62-d);}}
    const ph=this.M.ph;this.mur=ph.push(this,this.r,1.7).hit;const g=ph.ground(this.x,this.z,this.y,.18,this);if(g.y>this.y-.6&&this.vy<=0){this.y=damp(this.y,g.y,18,dt);this.vy=0;this.sol=true;}else{this.vy-=G*dt;this.y+=this.vy*dt;this.sol=false;if(this.y<=g.y){this.y=g.y;if(this.vy<-13&&this.st!=='vol')this.blesse(8,null,{});this.vy=0;this.sol=true;}}}
  /** rejoint un point ; vrai si arrivé */
  va(dt,b,v,prox=.6){const dx=b.x-this.x,dz=b.z-this.z,d=Math.hypot(dx,dz);if(d<prox&&Math.abs((b.y??this.y)-this.y)<1.4){this.v=damp(this.v,0,12,dt);this.pts=null;return true;}
    const bg=!this.bu||Math.hypot(this.bu.x-b.x,this.bu.z-b.z)>(d>12?3:1.2)||Math.abs((this.bu.y??0)-(b.y??0))>1.5;this.rt=(this.rt||0)-dt;
    if(bg&&this.rt<=0||(!this.pts&&!this.ch&&this.rt<=0)){this.bu={x:b.x,y:b.y??this.y,z:b.z};this.rt=d>25?1.6:.7;if(this.ch)this.ch.mort=true;const me=this;this.ch=this.V.nav.va(this,this.bu,p=>{me.ch=null;if(p&&p.length){me.pts=p;me.ip=0;me.ko_=0;}else{me.pts=null;me.ko_=(me.ko_||0)+1;me.rt=1+me.ko_;}},v>3?9000:16000);}
    let c=null;if(this.pts){while(this.ip<this.pts.length-1&&Math.hypot(this.pts[this.ip].x-this.x,this.pts[this.ip].z-this.z)<.55)this.ip++;c=this.pts[this.ip];if(this.ip===this.pts.length-1&&Math.hypot(c.x-this.x,c.z-this.z)<.5)this.pts=null;}
    if(!c){if(this.ch||this.ko_>1&&d>4){this.v=damp(this.v,0,8,dt);if(this.ch&&d<9)c=b;else return false;}else c=b;}
    this.avance(dt,Math.atan2(c.x-this.x,c.z-this.z),v*(d<1.4?.6:1));if(this.mur&&(this.bl=(this.bl||0)+dt)>1.2){this.bl=0;this.pts=null;this.rt=0;this.bu=null;}else if(!this.mur)this.bl=0;return false;}
  // ---- perception
  voit(o,ho=1.3){const M=this.M,dx=o.x-this.x,dz=o.z-this.z,d=Math.hypot(dx,dz);const n=M.ciel.nuit,P=M.P;let R=lerp(34,17,n);if(o===P){if(P.bas)R*=.55;const l=P.lum;R*=clamp(.65+(l[0]+l[1]+l[2])*.35*n+(1-n)*.4,.6,1.5);if(P.v>9)R*=1.35;if(this.st!=='vie')R*=1.5;}if(M.ciel.brume>.4)R*=1-.45*M.ciel.brume;if(d>R)return 0;const dy=(o.y||0)-this.y;if(Math.abs(dy)>d*1.2+2.5)return 0;const e=Math.abs(angd(this.h,Math.atan2(dx,dz)));if(e>(this.st==='vie'?1.05:1.5)&&d>1.6)return 0;if(!M.ph.vue({x:this.x,y:this.y,z:this.z},1.62,o,ho))return 0;return clamp(1.25-d/R)*(d<5?2.4:1);}
  // ---- coups reçus
  blesse(d,de,o={}){if(this.st==='ko')return false;const V=this.V,f=this.f;if(this.type==='lourd'&&de&&!o.fort&&!this.hs&&this.st!=='sonne'){const e=Math.abs(angd(this.h,hd(this,de)));if(e<1.1){A.sfx('shield_hit',{x:this.x,y:this.y,z:this.z,v:.8});f?.play('shield_bash',{once:true,re:true});this.M.etincelles(this.x+Math.sin(this.h)*.6,this.y+1.2,this.z+Math.cos(this.h)*.6,6);return false;}}
    this.hp-=d;this.aw=1;const a=de?hd(de,this):this.h;V.choc?.(this,de);if(o.lance){this.lance(Math.sin(a)*o.lance,o.vy||4,Math.cos(a)*o.lance);}else if(this.hp<=0){this.lance(Math.sin(a)*3.5,2.6,Math.cos(a)*3.5);}else{this.etat('sonne',o.sonne||.45);f?.play(pick(['hit_chest','hit_head']),{once:true,re:true,fade:.05});this.px=Math.sin(a)*(o.pousse||2.2);this.pz=Math.cos(a)*(o.pousse||2.2);if(de)this.h=Math.atan2(de.x-this.x,de.z-this.z);}
    if(this.f&&Math.random()<.6)A.sfx('pain_m',{x:this.x,y:this.y,z:this.z,v:.6,p:rnd(.9,1.1)});return true;}
  lance(vx,vy,vz){if(this.st==='assis')this.assis=false;this.assis=false;this.etat('vol',9);this.vx=vx;this.vy=vy;this.vz=vz;this.sol=false;this.h=Math.atan2(-vx,-vz);this.f?.play('launched',{fade:.08,re:true,once:false});}
  etat(s,t=0){if(this.jeton&&s!=='combat')this.V.lacheJeton(this);this.st=s;this.t=t;this.el=0;if(s!=='vie'){this.assis=false;this.act=null;}}
  oublie(){this.aw=0;this.temoin=0;this.fan=0;if(this.hs)return;this.etat('hagard',rnd(3.5,5.5));this.f?.play('stun',{fade:.2});this.f?.hi([.35,.95,.78],1);this.hT=1;this.dit('oubli',.9);}
  ko(){const V=this.V;this.etat('ko',this.role==='garde'?38:26);V.auKO(this);}
  // ---- mise à jour proche
  maj(dt,dj){const V=this.V,M=this.M,f=this.f,s=this.st;this.t-=dt;this.el=(this.el||0)+dt;
    if(s==='vol'){this.x+=this.vx*dt;this.z+=this.vz*dt;const v0=Math.hypot(this.vx,this.vz);this.vy-=G*dt;const m=M.ph.push(this,.35,.9,.1);if(m.hit&&v0>5){const D=(v0-4)*2.2;this.hp-=D;A.sfx('punch_heavy',{x:this.x,y:this.y,z:this.z});M.poussiere(this.x,this.y+.6,this.z,5,.7);const k=this.vx*m.nx+this.vz*m.nz;this.vx-=1.35*k*m.nx;this.vz-=1.35*k*m.nz;this.vx*=.45;this.vz*=.45;}if(v0>8)V.quilles(this,v0);this.y+=this.vy*dt;const g=M.ph.ground(this.x,this.z,this.y+.2,.2,this);if(this.y<=g.y&&this.vy<=0){this.y=g.y;const V0=-this.vy;if(V0>9)this.hp-=(V0-8)*2;if(V0>6&&this.reb!==1){this.reb=1;this.vy=V0*.22;this.vx*=.6;this.vz*=.6;A.sfx('body_fall',{x:this.x,y:this.y,z:this.z});}else{this.reb=0;this.vy=0;this.etat('terre',1.1);f.play('land_back',{once:true,fade:.1,re:true});A.sfx('body_fall',{x:this.x,y:this.y,z:this.z,v:.7});}}if(this.y<M.ph.eau-1&&!M.ph.sans(this.x,this.z)){M.gerbe(this.x,M.ph.eau,this.z,2);A.sfx('splash_big',{x:this.x,y:this.y,z:this.z});this.y=M.ph.eau-1.2;V.repeche(this);return;}}
    else if(s==='terre'){this.glisse(dt);if(this.t<=0){if(this.hp<=0)this.ko();else{this.etat('leve',.9);f.play('get_up',{once:true,re:true,fade:.2,speed:duree('get_up')/.95});}}}
    else if(s==='leve'){if(this.t<=0){f.libre(.2);this.apresCoup();}}
    else if(s==='ko'){if(this.t<=0){this.hp=this.hpM*.7;this.etat('leve',1);f.play('get_up',{once:true,re:true,fade:.25});this.aw=0;}}
    else if(s==='sonne'){this.glisse(dt);if(this.t<=0){f.libre(.15);this.apresCoup();}}
    else if(s==='hagard'){this.v=damp(this.v,0,10,dt);if(this.t<=0){f.libre(.3);this.etat('vie');}}
    else if(s==='tenu'){f.play('grabbed_air',{fade:.12});}
    else if(s==='vie')V.vieDe(this,dt,dj);
    else V.cerveau(this,dt,dj);
    if(!this.f)return;if(this.st!=='vol'&&this.st!=='tenu'&&!this.assis)this.corps(dt);this.dessin(dt);}
  glisse(dt){const k=Math.exp(-dt*7);this.x+=(this.px||0)*dt;this.z+=(this.pz||0)*dt;this.px=(this.px||0)*k;this.pz=(this.pz||0)*k;this.v=0;}
  apresCoup(){if(this.role==='garde'){this.etat('chasse');}else if(this.role==='detenu'&&this.rixe)this.etat('rixe');else{this.etat('peur',6);}}
  dessin(dt){const f=this.f,V=this.V,d=this.d;this.accu+=dt;const vu=f.root.visible=d<9||V.dansCadre(this.x,this.y+1,this.z,d<16?3:1.4);const pas=vu?d<18?0:d<34?.03:.066:.2;if(this.accu<pas)return;const D=this.accu;this.accu=0;f.lod(d>15?1:0);const set=this.type==='lourd'?'lourd':this.st==='peur'?'peur':this.st==='combat'||this.st==='rixe'?'garde':this.role==='garde'&&this.st==='vie'?'gardien':'normal';f.allure(this.hs||this.assis?0:this.v,D,set);f.anim(D);
    f.roll=damp(f.roll,clamp(-angd(this.h0??this.h,this.h)/D*this.v*.006,-.25,.25),6,D);this.h0=this.h;f.pitch=damp(f.pitch,this.st==='vol'?0:Math.min(.12,this.v*.012),6,D);f.ik=d<14&&this.sol&&this.v<4&&!this.hs&&!this.assis?1:0;
    let lk=0;const P=this.M.P;if(!this.hs&&d<7&&(this.st==='vie'||this.st==='sus'||this.st==='hagard')&&this.act!=='sleep'){lk=clamp(angd(this.h,hd(this,P)),-1.1,1.1);if(Math.abs(angd(this.h,hd(this,P)))>1.7)lk=0;}f.look=damp(f.look,lk*.8,4,D);f.pose(D,this.x,this.y,this.z,this.h,d<14?this.M.ph:null);
    this.lt-=D;if(this.lt<=0){this.lt=.3+Math.random()*.2;this.M.terre.sonde(this.x,this.y+1.2,this.z,this.lum);}f.lum(this.lum,Math.min(1,D*5));if(this.hT>0){this.hT-=D*.8;f.hi([.35,.95,.78],Math.max(0,this.hT));}}
}
