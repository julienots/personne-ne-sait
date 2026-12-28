// Ilan : le corps. États : sol, air, grimpe, plane, piqué, impact, nage, geste, roulade, rétablissement, jeep, sonné
import * as THREE from 'three';
import {Fig,duree,frappeT,LIB,racine} from './fig.js';
import {U} from './gfx.js';
import {STEP} from './phys.js';
import * as A from './audio.js';
import {clamp,lerp,damp,dampA,angd,turn,rnd,pick,TAU,dist3,hd} from './u.js';
const G=26,VMARCHE=1.75,VCOURSE=6,VSPRINT=11,R=.34,HT=1.75;
const RC=[0,0,0],sm2=k=>k*k*(3-2*k);
const C_DON=[.2,.95,.72];
export class Joueur{
  constructor(M,x,y,z,h=0){this.M=M;this.x=x;this.y=y;this.z=z;this.h=h;this.vx=this.vy=this.vz=0;this.dir=h;this.v=0;this.st='sol';this.t=0;this.sol=true;this.coy=0;this.jb=0;this.sauts=1;this.charge=0;this.spr=0;this.boost=0;this.bas=false;this.under=false;this.cap=false;this.hpM=100;this.hp=100;this.en=100;this.last=9;this.inv=0;this.combo=0;this.ct=0;this.cd={};this.pas=0;this.lum=[.1,.1,.1,1];this.lt=0;this.vmaxY=0;this.tomb=0;this.figs={};this.tenue('ilan');this.tr=[];this.fant=1;}
  tenue(id){if(this.f&&this.f.id===id)return;const o=this.f;if(!this.figs[id]){this.figs[id]=new Fig(LIB.chars[id]?id:'ilan');this.M.gfx.scene.add(this.figs[id].root);}this.f=this.figs[id];if(o&&o!==this.f)o.root.visible=false;this.f.root.visible=true;}
  capuche(on){if(this.cap===on)return;this.cap=on;this.f.haut('hood_up',{speed:1.6});A.sfx('hood',{v:.7});setTimeout(()=>this.tenue(on&&LIB.chars.ilan_capuche?'ilan_capuche':'ilan'),180);}
  get niv(){return this.M.S.d.pw;}
  pos(x,y,z,h){this.x=x;this.y=y;this.z=z;this.vx=this.vy=this.vz=0;this.v=0;if(h!==undefined){this.h=this.dir=h;}this.under=false;this.under=y<this.M.ph.terr(x,z)-1.5&&!this.M.ph.sans(x,z);this.set('sol');this.sol=true;this.f.libre(0);}
  set(s,t=0){this.st=s;this.t=t;this.el=0;}
  geste(clip,t,o={}){this.set('geste',t);this.f.play(clip,{once:true,re:true,fade:o.fade??.08,speed:o.speed||1,at:o.at0});this.fn=o.fn;this.ft=o.at??-1;this.fin=o.fin;this.glis=o.glis||0;this.dg=o.dg;this.armure=o.armure;}
  // --- vitesse voulue selon le pouce et le bouton de course
  voulue(i){const m=i.m;if(m<.1)return 0;if(this.bas)return m<.6?1.1:2.4;let v=m<.55?lerp(.9,VMARCHE+.4,m/.55):lerp(2.4,VCOURSE,clamp((m-.55)/.35));if(this.M.tk)v=Math.min(v,VCOURSE);if(i.course&&m>.3){v=VSPRINT;if(!this.M.dedans||this.boost>.2)v=lerp(VSPRINT,[20,24,29][this.niv.course-1],this.boost);}return v;}
  sauter(vy,clip='jump_up'){this.vy=vy;this.sol=false;this.coy=0;this.jb=0;this.set('air');this.hs=this.y;this.f.play(clip,{once:true,re:true,fade:.06});this.f.ik=0;}
  bond(k){const M=this.M,h=[20,30,42][this.niv.bond-1],V=lerp(12,Math.sqrt(2*G*h),k);if(k<.12){this.sauter(9.1);A.sfx('jump',{v:.5});return;}
    this.sauter(V,'super_up');const c=Math.cos(this.dir),s=Math.sin(this.dir),i=this.ip;if(i&&i.m>.2){const a=i.a,b=6+10*k;const pv=this.vx*Math.sin(a)+this.vz*Math.cos(a);const d=Math.max(0,b-pv);this.vx+=Math.sin(a)*d;this.vz+=Math.cos(a)*d;this.dir=a;}
    this.bondT=.35;M.onde(this.x,this.y,this.z,1.6+3.2*k,k*.6,1);A.sfx('super_jump',{v:.35+.65*k});A.buzz(20+40*k);M.cam.coup(.25+.45*k);M.don(this,.4+k*.6,'bond');this.hi=.8;}
  // --- mise à jour
  maj(dt,i){const M=this.M,ph=M.ph,f=this.f;this.ip=i;this.el=(this.el||0)+dt;this.inv-=dt;this.last+=dt;this.ct-=dt;for(const k in this.cd)this.cd[k]-=dt;
    this.en=Math.min(100,this.en+dt*(14+4*this.niv.ondeR||14));if(this.last>4&&this.hp>0)this.hp=Math.min(this.hpM,this.hp+dt*14);if(this.vy<-1)this.vmaxY=Math.min(this.vmaxY,this.vy);
    if(i.saut)this.jb=.15;else this.jb-=dt;const s=this.st;
    if(s==='sol')this.mSol(dt,i);else if(s==='air')this.mAir(dt,i);else if(s==='grimpe')this.mGrimpe(dt,i);else if(s==='plane')this.mPlane(dt,i);else if(s==='nage')this.mNage(dt,i);else if(s==='impact')this.mImpact(dt,i);else if(s==='jeep'){}else this.mGeste(dt,i);
    // eau
    if(this.st!=='jeep'&&this.st!=='nage'&&!this.under&&this.y<ph.eau-1.05&&!ph.sans(this.x,this.z)&&ph.ground(this.x,this.z,this.y,.2,this).y<ph.eau-1){const v=this.vy;this.set('nage');this.sol=false;f.libre(.2);if(v<-6){A.sfx('splash_big',{v:clamp(-v/25,.4,1)});M.gerbe(this.x,ph.eau,this.z,clamp(-v/10,1,4));}this.vy=Math.max(-7,v*.25);}
    if(this.y<-70&&this.st!=='jeep'){const g=ph.terr(this.x,this.z);this.pos(this.x,Math.max(g,0)+1,this.z);}
    // limites de la carte : la brume ramène
    const B=486;if(Math.abs(this.x)>B||Math.abs(this.z)>B){this.x=clamp(this.x,-B,B);this.z=clamp(this.z,-B,B);this.vx*=.5;this.vz*=.5;M.bord=.6;}
    this.v=Math.hypot(this.vx,this.vz);this.posture(dt,i);}
  integre(dt){const ph=this.M.ph;const n=Math.max(1,Math.ceil(Math.hypot(this.vx,this.vz)*dt/.22));this.mur=null;for(let k=0;k<n;k++){this.x+=this.vx*dt/n;this.z+=this.vz*dt/n;const m=ph.push(this,R,HT,this.sol?STEP:.25);if(m.hit)this.mur={nx:m.nx,nz:m.nz,c:m.c};}
    if(this.mur){const m=this.mur,d=this.vx*m.nx+this.vz*m.nz;if(d<0){this.vx-=m.nx*d;this.vz-=m.nz*d;}}}
  mSol(dt,i){const M=this.M,ph=M.ph,f=this.f;const vv=this.voulue(i);let v=Math.hypot(this.vx,this.vz);
    // élan surhumain
    if(i.course&&i.m>.6&&v>VSPRINT*.7&&!this.bas&&!M.tk){this.spr+=dt;if(this.spr>.9){if(this.boost===0){A.sfx('boost_start',{v:.8});M.don(this,.7,'course');M.onde(this.x,this.y,this.z,2.4,.1,1);this.hi=.6;M.cam.coup(.2);}this.boost=Math.min(1,this.boost+dt*.75);}}else{this.spr=0;this.boost=Math.max(0,this.boost-dt*(i.m>.1?1.6:4));}
    if(vv>0){const e=angd(this.dir,i.a);
      if(Math.abs(e)>2.2&&v>4.5&&!this.dt_){this.dt_=.34;this.h0=this.h;this.sg=Math.sign(e)||1;f.play('turn_180',{once:true,re:true,fade:.07,speed:duree('turn_180')/.34});A.sfx('slide',{v:.4});M.poussiere(this.x,this.y,this.z,6,1);}
      if(this.dt_>0){this.dt_-=dt;const k=Math.exp(-dt*13);this.vx*=k;this.vz*=k;const q=racine('turn_180',1-this.dt_/.34,RC);this.h=this.h0+(q?q[2]/Math.PI:sm2(1-this.dt_/.34))*Math.abs(angd(this.h0,i.a))*this.sg;if(this.dt_<=0){this.dt_=0;this.dir=i.a;this.h=i.a;this.vx=Math.sin(i.a)*4.4;this.vz=Math.cos(i.a)*4.4;f.libre(.12);}}
      else{const rt=v<2.5?22:lerp(15,3.6,clamp((v-3)/19));const da=clamp(e,-rt*dt,rt*dt);this.dir+=da;this.vir=damp(this.vir||0,da/dt,9,dt);const pn=ph.o;let pente=1;{const g=ph.ground(this.x+Math.sin(this.dir)*.5,this.z+Math.cos(this.dir)*.5,this.y,.12,null);const dy=g.y-this.y;if(dy>0&&dy<.6)pente=1-clamp(dy*.55,0,.32);else if(dy<0&&dy>-.6)pente=1+clamp(-dy*.12,0,.08);}
        const T=vv*pente,ac=v<2?34:v<6?26:v<11?13:8;v=v<T?Math.min(T,v+ac*dt):Math.max(T,v-26*dt);this.vx=Math.sin(this.dir)*v;this.vz=Math.cos(this.dir)*v;}}
    else{this.dt_=0;this.vir=damp(this.vir||0,0,10,dt);if(v>7&&!this.fr){this.fr=.3;f.play('run_stop',{once:true,re:true,fade:.08,speed:duree('run_stop')/.45});M.poussiere(this.x,this.y,this.z,v>14?14:6,1);A.sfx('slide',{v:clamp(v/20,.25,.8)});}
      const nv=Math.max(0,v-(v>14?46:34)*dt)*Math.exp(-dt*3);if(v>0){this.vx*=nv/v;this.vz*=nv/v;}if(this.fr>0){this.fr-=dt;if(this.fr<=0){this.fr=0;f.libre(.15);}}}
    if(vv>0&&this.fr){this.fr=0;f.libre(.1);}
    if(!(this.dt_>0))this.h=dampA(this.h,this.dir,v<1?18:22,dt);this.integre(dt);
    // sol et marches
    const g=ph.ground(this.x,this.z,this.y,.18,this);if(g.y>this.y-(.55+v*dt*1.2)&&(g.t===0||g.n[1]>.42||g.y<=this.y+.05)){const d=g.y-this.y;this.y=Math.abs(d)<.02?g.y:damp(this.y,g.y,d>0?24:30,dt);if(this.y<g.y-.3)this.y=g.y-.3;this.n=[g.n[0],g.n[1],g.n[2]];this.vy=0;this.sol=true;this.coy=.12;this.sauts=1;this.surf=g.t?1:0;this.gc=g.c;}
    else{this.coy-=dt;this.vy-=G*dt;this.y+=this.vy*dt;if(this.coy<=0){this.sol=false;this.set('air');this.hs=this.y;f.play('air_down',{fade:.25});return;}}
    // paroi raide ou mur : on grimpe si on pousse dessus
    if(i.m>.45&&!this.bas){const px=Math.sin(i.a),pz=Math.cos(i.a);let ok=false;if(this.mur&&!(this.mur.c.fl&4)){const m=this.mur;ok=-(px*m.nx+pz*m.nz)>.62;}else if(g.t===1&&g.n[1]<.6&&px*g.n[0]+pz*g.n[2]<-.1)ok=true;
      if(ok){this.pt=(this.pt||0)+dt;const H=this.hautMur(px,pz);if(H!==null&&H<1.45){if(this.pt>.02&&H>STEP){this.retablir(H,px,pz,v>5);return;}}else if(H===null||H>=1.45){if(this.pt>(i.course?.03:.16)){this.accroche(px,pz,i.course);if(this.st==='grimpe')return;}}}else this.pt=0;}else this.pt=0;
    // saut / charge
    if(this.jb>0&&!this.ch){if(i.course&&v>8){this.jb=0;this.sauter(9.4+this.boost*4.2,'jump_up');A.sfx('jump',{v:.6});return;}this.ch=1;this.charge=0;this.jb=0;}
    if(this.ch){if(i.sautT){this.charge=clamp((this.charge+dt/([1.0,.85,.7][this.niv.bond-1])));if(this.charge>.2){if(v<3)f.play('charge',{fade:.12});M.charge(this,this.charge);}}else{const k=this.charge;this.ch=0;this.charge=0;M.charge(this,0);this.bond(k<.2?0:k);return;}}
    if(i.esq&&!(this.cd.esq>0)){this.roulade(i);return;}
    if(i.bas){this.bas=!this.bas;A.sfx('cloth_move',{v:.4});}if(this.bas&&i.course)this.bas=false;
    if(i.frappe)M.combat.frappe(this,i);
    this.sonPas(v,dt);if(this.boost>.3&&Math.random()<dt*40*this.boost)M.trainee(this);}
  hautMur(px,pz){const ph=this.M.ph;for(let h=.5;h<=1.5;h+=.1)if(!ph.ray(this.x,this.y+h,this.z,px,0,pz,.95)){const g=ph.ground(this.x+px*.75,this.z+pz*.75,this.y+h,.1,null,.02);const y=g.y-this.y;return y>.2&&y<=h+.02?y:h>1.3?null:99;}return null;}
  roulade(i){const a=i.m>.2?i.a:this.dir;this.dir=this.h=a;const v=Math.max(8.2,Math.min(13,this.v+2));this.set('roule',.52);this.rv=v;this.bas=false;this.cd.esq=.62;this.inv=.34;this.f.play('roll',{once:true,re:true,fade:.05,speed:duree('roll')/.62});A.sfx('cloth_move',{v:.7});A.sfx('step_soft',{v:.5});}
  /** bloqué sous une avancée : cherche un bord libre autour, s'élance dans le vide et retombe dessus */
  surplomb(){const ph=this.M.ph,n=[this.nx,this.nz],D=[0,1.57,-1.57,.78,-.78,2.36,-2.36,3.14].map(q=>[n[0]*Math.cos(q)+n[1]*Math.sin(q),n[1]*Math.cos(q)-n[0]*Math.sin(q)]);for(const[a,b]of D)for(let d=.9;d<=2.9;d+=.25){const X=this.x+a*d,Z=this.z+b*d;if(ph.ceil(X,Z,this.y+1.2,.34)<this.y+8.5)continue;const w=ph.ray(this.x+n[0]*.1,this.y+1,this.z+n[1]*.1,a,0,b,d+.4,4);if(w)break;
      const x=X-a*.85,z=Z-b*.85,g=ph.ground(x,z,this.y+HT+4.8,.15,null,.02),H=g.y-this.y;if(H<HT-.4||H>HT+4.8||g.n[1]<.6||ph.ceil(x,z,g.y+.4,.3)<g.y+HT+.15)continue;
      const t=.42+H*.07;this.set('monte',t);this.mo={x0:this.x,y0:this.y,z0:this.z,x1:x-a*.25,y1:g.y,z1:z-b*.25,cx:X+a*.95,cy:this.y+H*1.25+.5,cz:Z+b*.95,d:t,v:3,px:-a,pz:-b,mt:1,sur:1};this.h=this.dir=Math.atan2(-a,-b);this.f.play('double_jump',{once:true,re:true,fade:.08,speed:duree('double_jump')/t});A.sfx('jump',{v:.7});this.M.don(this,.3,'bond');this.co=0;this.f.ik=0;return true;}return false;}
  retablir(H,px,pz,vite){const d=H<1.15&&vite?.32:.42;this.set('monte',d);this.mo={x0:this.x,y0:this.y,z0:this.z,x1:this.x+px*.95,y1:this.y+H,z1:this.z+pz*.95,d,v:vite?this.v:2,px,pz,mt:H>=1.15};this.h=this.dir=Math.atan2(px,pz);this.f.play(H<1.15?'vault':'mantle',{once:true,re:true,fade:.07,speed:duree(H<1.15?'vault':'mantle')/d});A.sfx('climb_grab',{v:.6});this.f.ik=0;}
  mAir(dt,i){const M=this.M,ph=M.ph,f=this.f;
    if(this.coy>0&&this.jb>0){this.sauter(9.1);A.sfx('jump',{v:.5});}
    const up=this.vy>0;if(this.bondT>0)this.bondT-=dt;let g=up?G:G*1.35;if(up&&!i.sautT&&this.vy>4&&!(this.bondT>0)&&this.vy<11)g*=1.9;if(Math.abs(this.vy)<2.5)g*=.62;
    this.vy=Math.max(-58,this.vy-g*dt);const vt=i.m>.15?Math.max(6.5*i.m,Math.min(this.v,this.v)):0;if(i.m>.15){const ax=Math.sin(i.a),az=Math.cos(i.a);const k=26*dt;let nx=this.vx+ax*k,nz=this.vz+az*k;const n=Math.hypot(nx,nz),lim=Math.max(vt,Math.max(7.5,this.v));if(n>lim){nx*=lim/n;nz*=lim/n;}this.vx=nx;this.vz=nz;this.dir=dampA(this.dir,i.a,7,dt);}else{const k=Math.exp(-dt*.7);this.vx*=k;this.vz*=k;}
    this.h=dampA(this.h,this.dir,9,dt);this.integre(dt);const y0=this.y;this.y+=this.vy*dt;
    if(this.vy>0){const c=ph.ceil(this.x,this.z,y0+1.2,R*.7);if(this.y+HT>c){this.y=c-HT;this.vy=0;}}
    if(this.vy<=0){const g=ph.ground(this.x,this.z,Math.max(y0,this.y),.2,this,.3);if(this.y<=g.y+.02&&(g.t===0||g.n[1]>.42)){this.y=g.y;this.n=[g.n[0],g.n[1],g.n[2]];this.surf=g.t?1:0;this.gc=g.c;this.atterrit(i);return;}else if(this.y<g.y&&g.t===1){this.y=g.y;const a=Math.atan2(g.n[0],g.n[2]);this.vx+=Math.sin(a)*16*dt;this.vz+=Math.cos(a)*16*dt;this.vy=Math.max(this.vy,-14);if(i.m>.4){this.accroche(Math.sin(i.a),Math.cos(i.a));if(this.st==='grimpe')return;}}}
    // parois et rebords
    if(this.mur&&!(this.mur.c.fl&4)&&i.m>.3){const px=-this.mur.nx,pz=-this.mur.nz;if(Math.sin(i.a)*px+Math.cos(i.a)*pz>.45){const H=this.hautMur(px,pz);if(H!==null&&H<1.5&&H>.1&&this.vy<9){this.retablir(H,px,pz,false);return;}if(this.vy<11||i.course){this.accroche(px,pz,i.course);if(this.st==='grimpe')return;}}}
    if(this.jb>0&&this.sauts>0){this.sauts--;this.jb=0;this.vy=Math.max(this.vy,0)+10.5;if(i.m>.2){const b=Math.max(7,this.v);this.vx=Math.sin(i.a)*b;this.vz=Math.cos(i.a)*b;this.dir=i.a;}f.play('double_jump',{once:true,re:true,fade:.06,speed:duree('double_jump')/.5});this.dj=.5;A.sfx('double_jump',{v:.7});M.onde(this.x,this.y,this.z,1.6,0,0);M.don(this,.25,'bond');return;}
    if(i.sautT&&this.vy<3&&this.el>.22&&i.sautD>.2){this.set('plane');this.vp=Math.max(9,this.v);f.play('glide',{fade:.22});A.sfx('cloth_move',{v:.8});return;}
    if(i.frappe&&this.haut()>2.2){this.set('impact',0);this.vy=Math.min(this.vy,-10);this.hi0=this.y;f.play('slam_fall',{fade:.08});A.sfx('charge_loop',{v:.3});return;}
    if(i.esq&&!(this.cd.esq>0)){this.cd.esq=.8;const a=i.m>.2?i.a:this.dir,b=Math.max(17,this.v);this.vx=Math.sin(a)*b;this.vz=Math.cos(a)*b;this.vy=Math.max(this.vy,1.5);this.dir=a;this.inv=.25;A.sfx('ombre',{v:.6});this.hi=.7;M.don(this,.3,'course');M.trainee(this,10);}
    this.dj=(this.dj||0)-dt;if(!(this.dj>0)){if(this.vy>14)f.play('super_up',{fade:.15});else if(this.vy>1.5){if(this.el>.3)f.play('air_up',{fade:.2});}else if(this.vy>-24)f.play('air_down',{fade:.3});else f.play('dive',{fade:.5});}}
  haut(){return this.y-this.M.ph.ground(this.x,this.z,this.y,.2,this).y;}
  atterrit(i){const M=this.M,f=this.f,v=-this.vy;this.sol=true;this.vy=0;this.set('sol');this.sauts=1;this.coy=.12;this.f.drop=0;const fort=v>27;
    if(v>15){M.onde(this.x,this.y,this.z,clamp(v/9,1.5,5),fort?.35:0,fort?1:0);A.sfx(v>22?'land_hard':'land_soft',{v:clamp(v/34,.4,1)});M.cam.coup(clamp(v/60,.1,.6));A.buzz(clamp(v,10,45));}else A.sfx('land_soft',{v:clamp(v/14,.15,.6)});
    this.tass=clamp(v/40,.05,.32);if(i.m>.35){if(fort){this.dir=i.a;this.rv=Math.max(9,Math.min(this.v,16));this.set('roule',.5);f.play('roll',{once:true,re:true,fade:.05,speed:duree('roll')/.6});}else{f.play('land_run',{once:true,re:true,fade:.05,speed:duree('land_run')/.3});this.lr=.2;}if(this.v>VSPRINT*1.15&&i.course){this.spr=2;this.boost=clamp((this.v-VSPRINT)/12);}}
    else if(fort){M.don(this,.6,'bond');this.vx=this.vz=0;this.geste('land_hard',.55,{speed:duree('land_hard')/.8});}else{f.play('land_soft',{once:true,re:true,fade:.05,speed:duree('land_soft')/.32});this.lr=.26;}
    M.apres?.(v);}
  // --- parois
  accroche(px,pz,vite){const ph=this.M.ph;const r=ph.ray(this.x,this.y+1.1,this.z,px,0,pz,1.1,4);if(!r||Math.abs(r.ny)>.86)return;const l=Math.hypot(r.nx,r.nz)||1;this.nx=r.nx/l;this.nz=r.nz/l;this.set('grimpe');this.sol=false;this.vx=this.vz=0;this.gv=vite?1:0;this.vy=0;this.h=this.dir=Math.atan2(-this.nx,-this.nz);this.f.play(vite?'wall_run_up':'climb_idle',{fade:.12});A.sfx('climb_grab',{v:.6});this.mc=0;this.f.ik=0;this.sauts=1;this.coy=0;}
  mGrimpe(dt,i){const M=this.M,ph=M.ph,f=this.f;const nx=this.nx,nz=this.nz,tx=nz,tz=-nx;
    // haut du pouce = monter, quelle que soit la caméra ; côté = selon la caméra
    const fw=-(Math.sin(i.a)*nx+Math.cos(i.a)*nz)*i.m;let up=Math.abs(i.y)>Math.abs(fw)?i.y:fw;if(i.m<.2)up=0;const sd=i.m>.2?(Math.sin(i.a)*tx+Math.cos(i.a)*tz)*i.m:0;const vit=i.course?1:0;this.gv=damp(this.gv||0,vit*(i.m>.3?1:0),6,dt);const V=lerp(3.4,14,this.gv);
    if(i.course&&i.m>.3&&this.gv>.6&&!this.gvd){this.gvd=1;M.don(this,.4,'course');}if(!i.course)this.gvd=0;
    const vy=up*V,vs=sd*V*.85;this.vy=vy;let ny=this.y+vy*dt;
    if(vy>0){const c=ph.ceil(this.x+nx*.1,this.z+nz*.1,this.y+1.2,.15);if(ny+HT>c)ny=Math.max(this.y,c-HT);}
    const coince=vy>.5&&ny-this.y<.002;this.co=coince?(this.co||0)+dt:0;if(this.co>.1&&up>.45&&this.surplomb())return;
    this.y=ny;this.x+=tx*vs*dt;this.z+=tz*vs*dt;
    // recolle à la paroi
    const cast=(h,ox=0,oz=0,dx=-nx,dz=-nz)=>ph.ray(this.x+nx*.45+ox,this.y+h,this.z+nz*.45+oz,dx,0,dz,1.7,4);let r=cast(1.15)||null;const bas=cast(.25);
    if(r&&Math.abs(r.ny)<.9){this.x+=-nx*(r.t-.45-.36);this.z+=-nz*(r.t-.45-.36);const l=Math.hypot(r.nx,r.nz)||1;const a=dampA(Math.atan2(nx,nz),Math.atan2(r.nx/l,r.nz/l),14,dt);this.nx=Math.sin(a);this.nz=Math.cos(a);this.perd=0;}
    else if(!r&&bas&&up>-.3){const g=ph.ground(this.x-nx*.55,this.z-nz*.55,this.y+1.75,.12,null,.02);if(g.y>this.y-.1){this.retablir(clamp(g.y-this.y,.05,1.9),-nx,-nz,this.gv>.5);if(this.gv>.5){this.mo.saut=V;}return;}}
    else if(!r){ // coin sortant : on contourne
      const s=Math.sign(vs)||1,k=ph.ray(this.x-nx*.55+tx*s*.35,this.y+1.1,this.z-nz*.55+tz*s*.35,-tx*s,0,-tz*s,1.2,4);if(k&&Math.abs(vs)>.2&&Math.abs(k.ny)<.5){this.x+=-nx*.75+tx*s*.42;this.z+=-nz*.75+tz*s*.42;this.nx=k.nx;this.nz=k.nz;}else{this.perd=(this.perd||0)+dt;if(this.perd>.08){this.tombe(0,0);return;}}}
    {const b={x:this.x,y:this.y,z:this.z};ph.push(b,.3,HT,.3);this.x=b.x;this.z=b.z;}
    if(r&&r.terr&&r.ny>.62){this.set('sol');this.sol=true;this.y=ph.terr(this.x,this.z);f.libre(.15);return;}
    const g=ph.ground(this.x,this.z,this.y+.2,.1,this,.3);if(up<-.1&&this.y<=g.y+.04||this.co>.35&&this.y<g.y+.45){this.co=0;this.y=g.y;this.set('sol');this.sol=true;f.libre(.18);return;}if(this.y<g.y&&g.t===1)this.y=Math.max(this.y,g.y-.2);
    this.h=dampA(this.h,Math.atan2(-this.nx,-this.nz),14,dt);this.dir=this.h;const m=Math.hypot(vy,vs);
    if(this.gv>.45&&Math.abs(vy)>=Math.abs(vs))f.play('wall_run_up',{fade:.14,speed:clamp(m/9,.7,1.6)});else if(this.gv>.45)f.play(vs*1>0?'wall_run_r':'wall_run_l',{fade:.14,speed:clamp(m/9,.7,1.6)});else if(m<.25)f.play('climb_idle',{fade:.2});else if(Math.abs(vy)>=Math.abs(vs))f.play(vy>0?'climb_up':'climb_down',{fade:.16,speed:clamp(m/1.7,.6,2.4)});else f.play(vs>0?'climb_r':'climb_l',{fade:.16,speed:clamp(m/1.6,.6,2.4)});
    this.mc+=m*dt;if(this.mc>(this.gv>.45?1.6:.8)){this.mc=0;A.sfx(this.gv>.45?'step_concrete':'climb_grab',{v:this.gv>.45?.5:.28});if(this.gv>.45)M.poussiere(this.x-nx*.3,this.y+.2,this.z-nz*.3,2,.4);}
    if(this.jb>0){this.jb=0;if(up>.2&&i.m>.3&&fw>.2||i.m<.2){this.vy=0;const c=ph.ceil(this.x,this.z,this.y+1.2,.2);this.gj=1;this.set('elan',.34);const H=Math.min(4.6,c-HT-this.y);this.mo={x0:this.x,y0:this.y,z0:this.z,x1:this.x,y1:this.y+Math.max(0,H),z1:this.z,d:.34,re:1};f.play('climb_jump',{once:true,re:true,fade:.05,speed:duree('climb_jump')/.4});A.sfx('jump',{v:.6});}
      else{this.tombe(9,9);this.sauts=1;A.sfx('jump',{v:.6});}return;}
    if(i.esq||i.bas){this.tombe(2,0);}}
  tombe(h,v){this.vx=this.nx*h;this.vz=this.nz*h;this.vy=v;if(h>4){this.dir=this.h=Math.atan2(this.nx,this.nz);}this.set('air');this.sol=false;this.hs=this.y;this.f.play(v>2?'jump_up':'air_down',{fade:.12,re:true});this.x+=this.nx*.12;this.z+=this.nz*.12;}
  // --- planer, piquer
  mPlane(dt,i){const M=this.M,ph=M.ph,f=this.f;if(!i.sautT){this.set('air');this.el=1;return;}
    const pq=i.course;if(i.m>.15){const e=angd(this.dir,i.a);const r=clamp(e*3,-1.9,1.9);this.dir+=r*dt;this.vir=damp(this.vir||0,r*1.5,5,dt);}else this.vir=damp(this.vir||0,0,5,dt);
    const lim=pq?46:22;if(pq){this.vp=Math.min(lim,this.vp+17*dt);this.vy=damp(this.vy,-27,1.8,dt);}else{const ex=Math.max(0,this.vp-15);this.vp=damp(this.vp,i.m>.15?15:9,.32,dt);this.vy=damp(this.vy,ex>4&&this.vy<-3?ex*.62:-2.7,ex>4?2.6:2.2,dt);}
    this.vx=Math.sin(this.dir)*this.vp;this.vz=Math.cos(this.dir)*this.vp;this.h=dampA(this.h,this.dir,8,dt);this.integre(dt);const y0=this.y;this.y+=this.vy*dt;if(this.vy>0){const c=ph.ceil(this.x,this.z,y0+1.2,.25);if(this.y+HT>c){this.y=c-HT;this.vy=0;}}
    f.play(pq?'dive':'glide',{fade:.3});const g=ph.ground(this.x,this.z,Math.max(y0,this.y),.2,this,.3);if(this.y<=g.y+.05){this.y=g.y;if(g.t&&g.n[1]<.42){this.set('air');return;}this.n=[g.n[0],g.n[1],g.n[2]];this.surf=g.t?1:0;this.gc=g.c;this.atterrit(i);return;}
    if(this.mur&&!(this.mur.c.fl&4)){this.accroche(-this.mur.nx,-this.mur.nz,false);if(this.st==='grimpe')return;}
    if(i.frappe){this.set('impact',0);this.hi0=this.y;this.vy=-16;f.play('slam_fall',{fade:.08});}if(Math.random()<dt*16)M.vent(this);}
  mImpact(dt,i){const M=this.M,ph=M.ph;this.vy=Math.max(-64,this.vy-120*dt);const k=Math.exp(-dt*2.5);this.vx*=k;this.vz*=k;if(i.m>.2){this.vx+=Math.sin(i.a)*30*dt;this.vz+=Math.cos(i.a)*30*dt;}this.integre(dt);const y0=this.y;this.y+=this.vy*dt;const g=ph.ground(this.x,this.z,Math.max(y0,this.y),.2,this,.3);if(Math.random()<dt*60)M.trainee(this);
    if(this.y<=g.y+.05){this.y=g.y;this.n=[g.n[0],g.n[1],g.n[2]];const H=Math.max(2,this.hi0-this.y),r=clamp(3+H*.28,3.5,13)*[1,1.2,1.4][this.niv.onde-1];this.sol=true;this.vx=this.vz=this.vy=0;this.geste('slam_hit',.5,{speed:duree('slam_hit')/.8,armure:1});M.impact(this.x,this.y,this.z,r,clamp(H/14,.4,1.5));}}
  mNage(dt,i){const M=this.M,ph=M.ph,f=this.f,v=i.m>.12?(i.course?lerp(6,15,this.boost):2.6)*i.m:0;if(i.course&&i.m>.6)this.boost=Math.min(1,this.boost+dt*.6);else this.boost=0;if(i.m>.12){this.dir=dampA(this.dir,i.a,5,dt);}const k=1-Math.exp(-dt*(v?4:2.2));this.vx+=(Math.sin(this.dir)*v-this.vx)*k;this.vz+=(Math.cos(this.dir)*v-this.vz)*k;this.h=dampA(this.h,this.dir,7,dt);this.sol=true;this.integre(dt);this.sol=false;const ty=ph.eau-1.32+.3*clamp((this.v-.4)/1.6)+Math.sin(this.el*1.8)*.05;this.vy=damp(this.vy,(ty-this.y)*4,5,dt);this.y+=this.vy*dt;
    f.play(this.v>.7?'swim':'swim_idle',{fade:.3,speed:this.v>.7?clamp(this.v/2.4,.7,2.4):1});this.pas+=this.v*dt;if(this.pas>2){this.pas=0;A.sfx('swim_stroke',{v:.4});M.gerbe(this.x+Math.sin(this.h)*.6,ph.eau,this.z+Math.cos(this.h)*.6,this.v>6?1:.35);}
    const g=ph.ground(this.x,this.z,this.y+.5,.2,this);if(g.y>ph.eau-1.12){this.y=Math.max(this.y,g.y);this.set('sol');this.sol=true;f.libre(.25);return;}
    if(this.jb>0){this.y=ph.eau-.8;this.sauter(11);M.gerbe(this.x,ph.eau,this.z,1.6);A.sfx('splash_big',{v:.4});return;}if(this.mur&&i.m>.4){this.accroche(-this.mur.nx,-this.mur.nz);}}
  mGeste(dt,i){const M=this.M,ph=M.ph,s=this.st;this.t-=dt;
    if(s==='monte'||s==='elan'){const m=this.mo,k=clamp(1-this.t/m.d),e=k*k*(3-2*k);if(s==='elan'){this.y=lerp(m.y0,m.y1,1-(1-k)**2);if(k>=1){this.set('grimpe');this.f.play('climb_idle',{fade:.12});}return;}
      let ky=sm2(clamp(k*1.55)),kx=clamp((k-.35)/.65);const q=m.mt&&racine('mantle',k,RC);if(q){ky=q[0];kx=q[1];}this.y=lerp(m.y0,m.y1,ky);this.x=lerp(m.x0,m.x1,kx);this.z=lerp(m.z0,m.z1,kx);if(m.sur){const u=1-k,B=(p,c,q)=>u*u*p+2*u*k*c+k*k*q;this.x=B(m.x0,m.cx,m.x1);this.y=B(m.y0,m.cy,m.y1);this.z=B(m.z0,m.cz,m.z1);}if(k>=1){const b=m.saut?4:Math.max(1.5,m.v*.8);this.vx=m.px*b;this.vz=m.pz*b;const r={x:this.x,y:this.y,z:this.z};ph.push(r,R*.8,1.2,.5);this.x=r.x;this.z=r.z;if(m.saut){this.sauter(clamp(m.saut*.75,5,10));}else{this.set('sol');this.sol=true;this.f.libre(.14);}}return;}
    if(s==='roule'){const k=clamp(this.t/.52);const v=lerp(4.5,this.rv,k);this.vx=Math.sin(this.dir)*v;this.vz=Math.cos(this.dir)*v;this.h=this.dir;}
    else if(s==='geste'){if(this.dg){const a=this.dg;this.vx=a[0];this.vz=a[1];a[2]-=dt;if(a[2]<=0)this.dg=null;}else{const k=Math.exp(-dt*12);this.vx*=k;this.vz*=k;}if(this.fn&&this.el>=this.ft){const q=this.fn;this.fn=null;q();}if(i.frappe)this.fb=.3;this.fb=(this.fb||0)-dt;}
    else{const k=Math.exp(-dt*(s==='sonne'?3.5:6));this.vx*=k;this.vz*=k;}
    if(s!=='cine'){const as=this.sol;this.integre(dt);const g=ph.ground(this.x,this.z,this.y,.2,this);if(this.y>g.y+.05){this.vy-=G*dt;this.y=Math.max(g.y,this.y+this.vy*dt);this.sol=this.y<=g.y+.05;}else{this.y=damp(this.y,g.y,24,dt);this.vy=0;this.sol=true;}}
    if(this.t<=0&&s!=='mort'&&s!=='cine'){const e=this.fin;this.fin=null;this.armure=0;if(this.fn){const q=this.fn;this.fn=null;q();}if(this.st!==s||this.t>0)return;this.set('sol');this.f.libre(.16);e&&e();if(this.fb>0){this.fb=0;M.combat.frappe(this,i);}}
    else if(s==='geste'&&this.t<.2&&i.esq&&!(this.cd.esq>0)){this.fn=null;this.fin=null;this.roulade(i);}}
  blesse(d,de,o={}){const M=this.M;if(this.inv>0||this.st==='mort'||this.st==='cine'||this.st==='jeep'&&!o.jeep||M.fige)return false;d*=M.diff.dmg;this.hp-=d;this.last=0;this.inv=o.inv||.45;A.sfx('pain_m',{v:.8});A.sfx(o.son||'punch_heavy',{v:.7});A.buzz(40);M.hud.flash('hurt');M.cam.coup(.4);this.charge=0;this.ch=0;M.charge(this,0);
    if(de){const a=hd(de,this),k=o.pousse||4;this.vx=Math.sin(a)*k;this.vz=Math.cos(a)*k;}if(this.hp<=0){this.hp=0;M.pris();return true;}if(o.sonne){this.set('sonne',o.sonne);this.f.play('taser_hit',{fade:.05,re:true,once:false});}else if(this.sol&&!this.armure&&this.st!=='grimpe'){this.set('sonne',.3);this.f.play(Math.random()<.5?'hit_chest':'hit_head',{re:true,once:true,fade:.05});}return true;}
  sonPas(v,dt){if(v<.4)return;this.pas+=v*dt;const L=this.bas?.95:v<3?.78:v<8?1.45:v<14?2.1:3.1;if(this.pas<L)return;this.pas=0;const M=this.M;let s='step_concrete';if(this.surf){const m=M.terre.matiere(this.x,this.z);s={herbe:'step_grass',terre:'step_grass',gravier:'step_gravel',neige:'step_snow',roche:'step_concrete'}[m];}else if(M.zoneP?.int)s=M.zoneP.sol||'step_tile';A.sfx(s,{v:this.bas?.12:clamp(.16+v*.035,.16,.8)});const b=this.bas?1.2:v<3?3:v<8?9:20;M.bruit(this.x,this.y,this.z,b);if(v>9)M.poussiere(this.x,this.y,this.z,v>16?3:1,.6);}
  // --- pose finale
  posture(dt,i){const f=this.f,s=this.st,v=this.v,M=this.M;this.lr=(this.lr||0)-dt;if(s==='sol'&&!(this.fr>0)&&!(this.dt_>0)&&!(this.lr>0)&&!(this.ch&&this.charge>.2&&v<3))f.libre(.16);
    const set=this.bas?'bas':M.combat?.tension>0&&v<4?'garde':'normal';f.allure(s==='sol'?v:0,dt,set);f.anim(dt);
    // inclinaisons : virage, accélération, vol
    const ax=this.vir||0;let roll=0,pit=0;if(s==='sol'){roll=clamp(-ax*v*.0075,-.42,.42);const a=(v-(this.v0||0))/Math.max(dt,.001);pit=clamp(a*.006,-.16,.14)+Math.min(.2,v*.006)*(this.boost>.1?1:.35);}else if(s==='plane'){roll=clamp(-ax*.42,-.85,.85);pit=clamp(-this.vy*.02-.05,-.35,.5);}else if(s==='air'){pit=clamp(this.vy*.004,-.12,.12)+Math.min(.18,v*.008);}this.v0=v;
    f.roll=damp(f.roll,roll,8,dt);f.pitch=damp(f.pitch,pit,s==='plane'?4:7,dt);f.ik=damp(f.ik,s==='sol'&&v<5.5?1:0,s==='sol'?9:20,dt);
    this.tass=damp(this.tass||0,this.ch&&this.charge>.2?.1:0,9,dt);f.dy=-this.tass;
    // regard : vers la cible, sinon vers la caméra
    let lk=0,lp=0;if(s==='sol'&&v<8||s==='grimpe'){const t=M.regard;let a,p=0;if(t){a=Math.atan2(t.x-this.x,t.z-this.z);p=-Math.atan2((t.y||0)+1.5-this.y-1.6,Math.hypot(t.x-this.x,t.z-this.z));}else a=M.cam.yaw+Math.PI;lk=angd(this.h,a);if(Math.abs(lk)>1.9)lk=0;lk=clamp(lk,-1.05,1.05);lp=t?clamp(p,-.5,.5):clamp((M.cam.pit-.2)*.7,-.5,.4);}f.look=damp(f.look,lk,6,dt);f.lookP=damp(f.lookP,lp,6,dt);
    let X=this.x,Y=this.y,Z=this.z;f.pose(dt,X,Y,Z,this.h,M.ph);
    this.lt-=dt;if(this.lt<=0){this.lt=.12;M.terre.sonde(this.x,this.y+1.2,this.z,this.lum);}f.lum(this.lum,Math.min(1,dt*8));this.hi=Math.max(0,(this.hi||0)-dt*1.6);f.hi(C_DON,Math.max(this.hi,this.charge*.9,this.boost*.35));}
}
