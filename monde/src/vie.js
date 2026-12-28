// La vie : population et horaires, témoins, soupçon, alerte du Fantôme, renforts, combat des habitants
import {Fig,duree,frappeT,LIB,objet} from './fig.js';
import {dynMat} from './gfx.js';
import {Pnj,TYPES} from './pnj.js';
import {Nav} from './nav.js';
import {Drone,Helico} from './engins.js';
import {S} from './save.js';
import * as A from './audio.js';
import {clamp,lerp,damp,dampA,angd,rnd,pick,TAU,hd,dist3} from './u.js';
const PEAUX=[[1,1,1],[.86,.8,.76],[1.06,1,.94],[.72,.64,.6],[.94,.9,.86]];
const h2=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
// emploi du temps des détenus : heure de début -> activité
const EDT=[[0,'lit'],[6.8,'cellule'],[8,'table'],[9,'travail'],[12,'table'],[13.4,'cour'],[17,'libre'],[19,'table'],[20.2,'cellule'],[21.5,'lit']];
export const activite=h=>{let a='lit';for(const e of EDT)if(h>=e[0])a=e[1];return a;};
const GESTES={lit:['sleep'],cellule:['sit_idle','idle_fold','lean_wall','push_up'],table:['sit_idle','eat','sit_talk','eat'],travail:['fix_kneel','hammer','sweep','push'],cour:['push_up','cards','idle_talk','lift_weight','idle_fold','basket_shoot','argue','idle_talk'],libre:['idle_talk','idle_fold','sit_ground','cards','lean_wall']};
export class Vie{
  dansCadre(x,y,z,r){const T=this.M.terre;if(!T.fr)return true;const s=this.sc_||(this.sc_=new T.sp2.constructor());s.center.set(x,y,z);s.radius=r;return T.fr.intersectsSphere(s);}
  constructor(M){this.M=M;this.S=S;this.nav=new Nav(M.ph);this.R=[];this.pres=[];this.pool={};this.tc={};this.al=0;this.niv=0;this.vuT=99;this.zone=null;this.jetons=[];this.drones=[];this.helico=null;this.tr=0;this.cris=[];this.tpr=0;this.tabs=0;this.mk=[];this.spots={};this.patr=[];this.extra=0;this.nk=0;}
  // ---- mise en place
  peuple(ents,terrain){const by=this.spots;for(const e of ents){if(e.k==='spot'){(by[e.type]||(by[e.type]=[])).push(e);}else if(e.k==='patrouille')this.patr.push(e);}
    const lits=by.lit||[],tb=by.table||[],tv=by.travail||[],co=by.cour||[];const nd=Math.min(38,Math.max(0,lits.length-1)),autres=lits.filter(l=>!/417/.test(l.id||'')&&!/417/.test(l.cellule||''));
    // plus de monde que de places : le suivant se tient à côté du premier, tourné vers lui
    const pl=(L,i)=>{const n=L.length;if(!n)return;const s=L[i%n];if(i<n)return s;for(let k=0;k<12;k++){const a=(i*2.4+k*.52),d=1.25+(k>5?.5:0)+((i/n|0)-1)*.6,x=s.x+Math.sin(a)*d,z=s.z+Math.cos(a)*d,y=this.M.ph.ground(x,z,s.y+.3,.25,null,.4).y;if(Math.abs(y-s.y)<.25&&this.M.ph.libre(x,z,y+.1,.32,1.7))return{...s,id:s.id+'_'+i,type:'debout',geste:null,assis:0,x,y,z,yaw:(a/Math.PI*180+180)%360};}return null;};
    for(let i=0;i<nd;i++){const l=autres[i%autres.length];const fig=pick(['detenu_a','detenu_b','detenu_c']);const r=new Pnj(this,{fig,type:'detenu',role:'detenu',var:PEAUX[i%5],voix:i%2?'louis':'milo',lieux:{lit:l,cellule:l,table:tb[i%Math.max(1,tb.length)],travail:pl(tv,i)||pl(co,i)||l,cour:pl(co,i)||l},gi:i,x:l.x,y:l.y,z:l.z,h:(l.yaw||0)*Math.PI/180});this.R.push(r);}
    const per=(id,fig,L,o={})=>{const s=L.lit||L.jour;if(!s)return;const r=new Pnj(this,{nom:id,fig,type:'detenu',role:'detenu',voix:id,lieux:L,gi:90,x:s.x,y:s.y,z:s.z,h:(s.yaw||0)*Math.PI/180,...o});this.R.push(r);return r;};const sp=(t,i=0)=>(by[t]||[])[i];
    per('basile','basile',{jour:sp('basile'),lit:autres[nd%autres.length],table:tb[tb.length-1]},{geste:'sit_idle'});per('nour','nour',{jour:sp('boutique'),table:tb[tb.length-2]},{geste:'fix_kneel',nuitAussi:1});
    per('louis','louis',{jour:sp('bras_de_fer'),lit:autres[(nd+1)%autres.length],table:tb[tb.length-3]},{geste:'sit_idle',hp:200});per('milo','milo',{jour:co[2]||sp('cour'),lit:autres[(nd+2)%autres.length],table:tb[tb.length-4]},{geste:'idle_fold'});per('emeri','emeri',{jour:sp('infirmerie')},{geste:'idle_phone',role:'medecin',nuitAussi:1});
    // gardiens : postes et rondes
    const pris=this.patr.filter(p=>p.pts&&p.pts.length>1),post=by.garde||[];pris.forEach((p,i)=>{const a=p.pts[0];const n=p.duo||i%4===0?2:1;for(let k=0;k<n;k++)this.R.push(new Pnj(this,{role:'garde',type:i%5===3?'taser':'garde',ronde:p,ir:0,sens:1,dec:k,var:PEAUX[(i+k)%5],x:a[0]+k*.8,y:a[1],z:a[2]+k*.5}));});
    post.forEach((p,i)=>this.R.push(new Pnj(this,{role:'garde',type:i%6===5?'taser':'garde',poste:p,var:PEAUX[(i*2)%5],x:p.x,y:p.y,z:p.z,h:(p.yaw||0)*Math.PI/180})));
    (by.villageois||[]).forEach((p,i)=>this.R.push(new Pnj(this,{fig:LIB.chars.villageois_a?(i%2?'villageois_b':'villageois_a'):pick(['nour','emeri']),type:'village',role:'village',poste:p,voix:i%2?'nour':'basile',var:PEAUX[i%5],x:p.x,y:p.y,z:p.z,h:(p.yaw||0)*Math.PI/180})));
    for(const r of this.R)this.place(r);}
  // place directement un habitant virtuel là où son horaire le veut
  place(r){const q=this.voulu(r);if(q){r.x=q.x;r.y=q.y;r.z=q.z;r.h=(q.yaw||0)*Math.PI/180;r.la=1;}}
  voulu(r){const h=this.M.ciel.h;if(r.role==='garde'){if(r.poste)return r.poste;return null;}if(r.role==='village')return h>7&&h<21.5?r.poste:null;const a=this.confine?'cellule':activite(h);r.acti=a;if(!r.lieux)return r.poste||null;if(r.nuitAussi)return r.lieux.jour;const L=r.lieux;if(a==='table')return L.table||L.jour||L.lit;if(a==='lit'||a==='cellule')return L.lit||L.jour;if(r.nom)return L.jour||L.cour||L.lit;if(a==='travail')return L.travail||L.cour;return L.cour||L.lit;}
  prend(id,v){const P=this.pool[id]||(this.pool[id]=[]);let f=P.pop();if(!f){f=new Fig(id,{});this.M.gfx.scene.add(f.root);}f.u.uVar.value.set(...(v||[1,1,1]));f.u.uFade.value=1;f.hi([0,0,0],0);f.ov=null;for(const e of f.ovs)e.a.setEffectiveWeight(0),e.a.stop();f.ovs=[];f.w={};f.haut(null);f.uw=0;f.xray(null);return f;}
  rend(f){f.root.visible=false;f.xray(null);(this.pool[f.id]||(this.pool[f.id]=[])).push(f);const P=this.pool[f.id];if(P.length>7){P.shift().dispose();}}
  habille(o,f){o.traverse(n=>{if(n.isMesh){n.material=f.mesh.material.clone();n.material.uniforms={...f.mesh.material.uniforms,map:{value:n.material.uniforms?.map?.value}};}});}
  // ---- voix
  cri(r,cat,rad=22){const B=this.M.dial?.barks?.[cat];if(!B)return;const v=B[r.voix]?r.voix:Object.keys(B)[0];const L=B[v];if(!L)return;const i=(Math.random()*L.length)|0;this.M.hud.dit(r,L[i]);A.voice(`wb_${cat}_${v}_${i}`,{x:r.x,y:r.y,z:r.z,r:rad,v:.9});}
  // ---- légalité de la présence de 417
  interdit(P){if(this.M.jeu?.libre)return 0;if(P.cap)return 2;if(this.M.t<(this.grace||0))return 0;if(S.d.sus>=100)return 2;if(this.M.jeu?.libre)return 0;const h=this.M.ciel.h,z=this.M.zoneP,r=Math.hypot(P.x,P.z);const uni=P.f.id==='garde';if(r>112)return uni?0:2;if(uni)return 0;const nuit=h>=21.5||h<6.8;if(z&&/admin|bureau|archiv|labo|infirm|mitard|tour|mirador|arsenal/i.test((z.id||'')+(z.nom||'')))return /infirm/i.test(z.id+z.nom)?1:2;if(P.y>3.2&&!(z&&z.int))return 1;if(nuit)return z&&/417/.test(z.id||'')?0:1;return 0;}
  // ---- événements
  /** un don est utilisé : f = ampleur 0..1 */
  don(P,f,id){if(this.M.fige)return;let vu=0;for(const r of this.pres){if(r.hs||r.st==='hagard'||r.d>46)continue;const s=r.voit(P);if(!s)continue;if(r.role==='garde'){vu++;if(P.cap)this.repere(r,f*.6);else{r.temoin=Math.max(r.temoin||0,.01);r.tn=id;if(r.st==='vie'||r.st==='sus'){r.etat('temoin',4.6);r.f.play('guard_radio',{fade:.15,once:false});r.dit('temoin');this.M.jeu?.tuto('oubli');}}}else if(r.role==='village'){if(P.cap){this.monte(.25*f,P);r.etat('peur',7);}else{r.temoin=.01;r.etat('temoin',6);r.f.play('idle_phone',{fade:.2,once:false});}}else if(!r.nom){r.fan=1;if(r.st==='vie'&&Math.random()<.6){r.dit('detenu_fan',.7);if(!r.assis&&!r.act)r.f.play('cheer',{once:true,fade:.2});}if(!P.cap&&Math.random()<.25)this.soup(1.5,'Un détenu t\'a vu');}}
    for(const c of this.M.jeu?.cams||[])if(!c.ko&&c.voit(P)){vu++;if(P.cap)this.repere(c,f*.5);else this.soup(8*f+2,'Filmé');}
    if(id==='onde'||f>.6)this.bruit(P.x,P.y,P.z,24*f+8);return vu;}
  bruit(x,y,z,r){for(const q of this.pres){if(q.role!=='garde'||q.st!=='vie')continue;const d=Math.hypot(q.x-x,(q.y-y)*1.6,q.z-z);if(d<r&&d>1&&r>4){const P=this.M.P;if(r<11&&!this.interdit(P))continue;q.sx={x:x+rnd(-1,1),y,z:z+rnd(-1,1)};q.etat('sus',9);q.dit('suspect',.7);}}}
  soup(n,why){if(this.M.jeu?.libre)return;n*=n>0?{facile:.6,normal:1,dur:1.5}[S.d.set.diff]:1;const a=S.d.sus;S.d.sus=clamp(a+n,0,100);this.M.hud.soupcon(S.d.sus,S.d.sus-a,why);if(S.d.sus>=100&&a<100){this.M.hud.toast('Carrel sait que c\'est toi','alert');this.monte(2,this.M.P);}}
  monte(k,o){const a=this.niv;this.al=clamp(this.al+k*{facile:.7,normal:1,dur:1.35}[S.d.set.diff],0,5);this.vuT=0;const P=o||this.M.P;this.zone={x:P.x,y:P.y,z:P.z,r:this.zone?this.zone.r:18};const n=Math.min(5,Math.ceil(this.al));if(n>a){this.niv=n;this.M.hud.alerte(n);A.sfx(n>=3?'alarm_hit':'whistle',{v:.7});if(a===0){this.M.jeu?.evt('alerte');}if(n===5)this.M.hud.toast('Hélicoptère en approche','alert');}}
  repere(r,k){this.monte(this.niv?k*.18:k,this.M.P);if(r.st&&!r.hs&&r.st!=='combat')r.etat('chasse');if(r.dit)r.dit(this.M.P.cap?'alerte':'evade');for(const q of this.pres)if(q.role==='garde'&&q!==r&&(q.st==='vie'||q.st==='sus')&&h2(q,r)<24)q.etat('chasse');}
  calme(){for(const q of this.pres)if(q.role==='garde'&&!q.hs&&q.st!=='vie'){q.etat('vie');q.f?.libre(.3);}for(const r of this.R)if(r.renfort&&!r.f)r.mort=1;this.R=this.R.filter(r=>!r.mort);for(const d of this.drones)if(d.renfort)d.part=1;if(this.helico)this.helico.part=1;this.al=0;this.niv=0;this.zone=null;this.M.hud.alerte(0);}
  auKO(r){S.d.st.ko++;const P=this.M.P;if(P.cap)this.monte(.12,r);else if(this.niv)this.monte(.1,r);}
  choc(r,de){if(de!==this.M.P)return;const P=this.M.P;if(r.role==='village'){this.monte(.5,P);}if(r.role==='garde'){if(!this.niv)this.monte(P.cap?.7:1,P);for(const q of this.pres)if(q!==r&&q.role==='garde'&&!q.hs&&q.st!=='combat'&&h2(q,r)<18&&q.voit(r,1))q.etat('chasse');if(!P.cap)this.soup(6,'Tu as frappé un gardien');}else if(r.role==='detenu'){for(const q of this.pres)if(q.role==='garde'&&(q.st==='vie')&&q.voit(r)){q.sx={x:P.x,y:P.y,z:P.z};q.etat('sus',6);q.dit('rentre');}}}
  quilles(r,v){for(const q of this.pres){if(q===r||q.hs||Math.abs(q.y-r.y)>1.4)continue;if(h2(q,r)<.9)q.blesse(v*1.2,r,{lance:v*.45,vy:3,fort:1});}}
  /** explosion ou onde : repousse tout dans un rayon */
  souffle(x,y,z,r,f,o={}){let n=0;for(const q of this.pres){if(q.st==='tenu'||q.st==='vol')continue;const d=Math.hypot(q.x-x,(q.y-y)*1.3,q.z-z);if(d>r||q.nom&&q.role!=='garde')continue;const k=clamp(1.15-d/r);if(o.dir!==undefined&&d>2.2&&Math.abs(angd(o.dir,Math.atan2(q.x-x,q.z-z)))>(o.ouv||.8))continue;const fr=q.type==='lourd'?.55:q.type==='traqueur'?.6:1;q.blesse((o.d||14)*k*f,{x,y,z},{lance:(5+11*k)*f*fr,vy:(4+4*k)*Math.min(1.3,f)*fr,fort:1});n++;}
    for(const d of this.drones)if(Math.hypot(d.x-x,d.y-y,d.z-z)<r+1)d.blesse(30*f);if(this.helico&&Math.hypot(this.helico.x-x,this.helico.y-y,this.helico.z-z)<r+3)this.helico.blesse(30*f);return n;}
  repeche(r){r.hp=0;r.etat('ko',30);r.desincarne();r.dehors=1;this.place(r);}
  jeton(r){if(this.jetons.includes(r))return true;if(this.jetons.length>=({facile:1,normal:2,dur:3}[S.d.set.diff]))return false;this.jetons.push(r);r.jeton=1;return true;}
  lacheJeton(r){r.jeton=0;const i=this.jetons.indexOf(r);if(i>=0)this.jetons.splice(i,1);}
  // ---- vie quotidienne d'un habitant présent
  vieDe(r,dt,dj){const M=this.M,P=M.P,h=M.ciel.h;r.bk-=dt;
    if(r.role==='garde'){this.veille(r,dt);if(r.st!=='vie')return;if(r.ronde){const p=r.ronde.pts,q=p[r.ir];if(r.ar>0){r.ar-=dt;r.v=damp(r.v,0,10,dt);if(r.ar<=0)r.f.libre(.3);}else if(r.va(dt,{x:q[0]+(r.dec||0)*.9,y:q[1],z:q[2]+(r.dec||0)*.6},1.35,.9)){r.ir+=r.sens;const b=Math.hypot(p[0][0]-p[p.length-1][0],p[0][2]-p[p.length-1][2])<3;if(r.ir>=p.length){if(b)r.ir=0;else{r.ir=p.length-2;r.sens=-1;}}if(r.ir<0){r.ir=1;r.sens=1;}r.ir=clamp(r.ir,0,p.length-1);if(Math.random()<.4){r.ar=rnd(2.5,6);r.f.play(pick(['look_around','idle_fold','guard_radio']),{fade:.3,once:false});}}}
      else if(r.poste){if(r.la||r.va(dt,r.poste,1.4,.5)){if(!r.la)r.la=1;if(h2(r,r.poste)>1.2){r.la=0;r.f.libre(.2);return;}r.v=0;r.tourneVers((r.poste.yaw||0)*Math.PI/180+Math.sin(M.t*.25+r.uid)*.5,dt,2);r.f.play(['idle_fold','look_around','idle','smoke_break'][r.uid%4],{fade:.4,once:false});}}
      if(r.bk<0){r.bk=rnd(16,40);if(this.niv===0&&r.d<16)r.dit('repos',.6);}return;}
    // détenus, village, personnages
    if(r.temoin)r.temoin=0;const q=this.voulu(r);if(!q){if(r.role==='village'){r.mort_=1;}return;}
    if(r.ql!==q){r.ql=q;if(r.assis){r.assis=false;}r.la=0;r.act=null;r.f.libre(.3);}
    if(r.la||r.va(dt,q,r.role==='village'?1.2:1.5,.5)){if(!r.la||!r.act){r.la=1;const a=r.nom&&q===r.lieux.jour?r.geste:r.role==='village'?pick(['idle_talk','sweep','idle_fold','sit_idle']):null;const L=a?[a]:GESTES[r.acti||'libre'];let g=L[((r.gi||0)+((r.acti||'').length))%L.length]||'idle_fold';if(q.type==='debout')g=pick(['idle_talk','idle_fold','argue','idle_talk','smoke_break']);if(q.assis||/table/.test(q.type))g=pick(['sit_idle','eat','sit_talk']);if(q.type==='lit'&&r.acti!=='lit')g='sit_idle';if(q.type==='cour'&&q.geste)g=q.geste;r.act=g;r.f.play(g,{fade:.35,at:Math.random(),once:false});r.x=q.x;r.y=q.y;r.z=q.z;r.h=(q.yaw||0)*Math.PI/180;r.assis=/sit|eat|sleep|cards|push_up|lift/.test(g);}r.v=0;}
    if(r.bk<0){r.bk=rnd(12,34);if(r.d<11&&r.acti!=='lit'){if(!r.assis||/sit/.test(r.act))r.dit(r.role==='village'?'village':'detenu',.55,14);}}
    if(r.role==='detenu'&&r.fan&&P.cap&&this.niv&&r.d<14&&!r.assis){r.tourneVers(hd(r,P),dt);}
    if(r.role==='village'&&P.cap&&r.d<11&&r.voit(P)){r.etat('peur',8);r.dit('village',.8);this.monte(.4,P);}}
  // un gardien au repos regarde autour de lui
  veille(r,dt){const M=this.M,P=M.P;r.vt-=dt;if(r.vt>0)return;const D=.16;r.vt=D;const lv=this.interdit(P);if(P.st==='jeep'&&!P.cap&&Math.hypot(P.x,P.z)>112){if(r.voit(P)>.4&&r.d<14)r.aw+=D*.5;}
    const s=lv&&!M.fige?r.voit(P):0;if(!s){r.aw=Math.max(0,r.aw-D*.35);return;}r.aw+=s*D*(lv===2?1.5:.8)*{facile:.65,normal:1,dur:1.5}[S.d.set.diff]*(this.niv?2.5:1);
    if(r.aw>.35&&r.aw<1&&r.d>4)r.tourneVers(hd(r,P),.3,5);
    if(r.aw>=1){r.aw=1;if(lv===2){if(P.cap||Math.hypot(P.x,P.z)>112){this.repere(r,P.cap?.8:1.1);if(!P.cap)this.soup(14,'Vu hors les murs');}else{r.dit('rentre');this.soup(9,'Vu en zone interdite');r.etat('escorte',14);}}else{r.dit('rentre');this.soup(4,'Vu hors de ta cellule');r.etat('escorte',12);}}
    else if(r.aw>.55&&r.d>9&&Math.random()<.12){r.sx={x:P.x,y:P.y,z:P.z};r.etat('sus',7);r.dit('suspect',.8);}}
  // ---- états actifs
  cerveau(r,dt){const M=this.M,P=M.P,s=r.st,T=r.T;const vu=(r.vt-=dt)<=0?(r.vt=.14,r.vP=M.fige?0:r.voit(P)):r.vP;
    if(s==='sus'){if(this.interdit(P)&&vu){r.aw+=dt*vu*1.8;if(r.aw>=1){r.st='vie';r.vt=0;this.veille(r,0);return;}}const a=r.sx||r;if(r.va(dt,a,2.1,1.1)){r.f.play('look_around',{fade:.25,once:false});if(r.el>9||r.t<-2){r.f.libre(.3);r.aw=0;r.etat('vie');}}else{r.f.libre(.25);if(r.el>16)r.etat('vie');}return;}
    if(s==='temoin'){r.v=damp(r.v,0,10,dt);r.tourneVers(hd(r,P),dt,6);r.temoin=1-clamp(r.t/4.6);if(r.t<=0){r.temoin=0;r.f.libre(.2);this.soup({bond:14,course:8,main:18,onde:22,echo:3}[r.tn]||12,'Un témoin a parlé');r.etat(r.role==='garde'?'escorte':'vie',10);}return;}
    if(s==='escorte'){ // il raccompagne : on peut l'ignorer, il insiste puis appelle
      const lv=this.interdit(P);if(!lv||r.d>28||!vu&&r.el>6){r.f.libre(.2);r.aw=0;r.etat('vie');return;}if(P.cap){this.repere(r,1);return;}r.va(dt,P,r.d>6?4.2:2.4,1.7);if(r.d<2.1){r.v=0;r.tourneVers(hd(r,P),dt);r.f.play('argue',{fade:.2,once:false});}else r.f.libre(.2);if(P.v>7&&vu)r.el+=dt*2;if(r.t<=0&&vu){this.soup(6,'Tu n\'as pas obéi');this.monte(.6,P);r.etat('chasse');}return;}
    if(s==='peur'){const a=Math.atan2(r.x-P.x,r.z-P.z);if(r.role==='detenu'&&Math.hypot(r.x,r.z)<112&&r.el>2.4||r.el>7&&r.d>16||r.t<-6){r.f.libre(.3);r.etat('vie');r.la=0;r.ql=null;return;}if(r.d>13&&r.el>1.5){r.v=damp(r.v,0,8,dt);r.f.play('cower',{fade:.3,once:false});}else{r.f.libre(.15);r.avance(dt,a+Math.sin(r.uid+r.el)*.5,5.2);}return;}
    if(s==='rixe'){const o=r.rixe;if(!o||o.hs||r.hp<8){r.rixe=null;r.f.libre(.2);r.etat('peur',3);return;}const d=h2(r,o);if(d>1.15)r.va(dt,o,2.4,1);else{r.v=0;r.tourneVers(hd(r,o),dt);r.at=(r.at||rnd(.5,1.2))-dt;if(r.at<=0){r.at=rnd(.9,1.7);r.f.play(pick(['jab','cross','heavy_punch']),{once:true,re:true,fade:.08});setTimeout(()=>{if(o.f&&r.st==='rixe'&&h2(r,o)<1.6){o.blesse(2.5,r,{});o.rixe=r;A.sfx('punch_light',{x:o.x,y:o.y,z:o.z});if(o.st==='sonne'){}}},260);}}return;}
    if(s==='fige_')return;
    // poursuite et combat
    if(vu){this.vuT=0;if(this.zone){this.zone.x=P.x;this.zone.y=P.y;this.zone.z=P.z;}r.lv={x:P.x,y:P.y,z:P.z};r.pv=0;}else r.pv=(r.pv||0)+dt;
    if(this.niv===0){r.f.libre(.2);r.aw=0;r.etat('vie');return;}const dy=P.y-r.y,d=r.d;
    if(s==='chasse'||s==='combat'){
      if(P.st==='mort'||M.fige){r.v=damp(r.v,0,8,dt);return;}
      const port=r.type==='taser'?9:r.type==='lourd'?1.9:1.65;const cible=vu?P:(r.pv<1.2?P:r.lv||this.zone);
      if(!vu&&r.pv>1.2){const z=this.zone;if(!r.ch_||r.va(dt,r.ch_,r.T.v*.72,1.3)){const a=rnd(0,TAU),q=rnd(2,Math.min(26,z.r));r.ch_={x:z.x+Math.sin(a)*q,y:z.y,z:z.z+Math.cos(a)*q};if(Math.random()<.35)r.dit('perdu',.5);}r.f.libre(.2);if(s==='combat')r.etat('chasse');return;}r.ch_=null;
      // traqueur : bondit vers toi quand tu es en hauteur
      if(r.type==='traqueur'){this.sourd=d<13?1:this.sourd;r.bd=(r.bd||2)-dt;if(r.bd<0&&vu&&(dy>2||d>9)&&d<34){r.bd=rnd(2.6,4.2);const T=clamp(d/17,.55,1.25);r.etat('elan',T+.1);r.vx=(P.x-r.x)/T*.92;r.vz=(P.z-r.z)/T*.92;r.vy=(dy+.5*24*T*T)/T;r.sol=false;r.h=hd(r,P);r.f.play('super_up',{once:true,re:true,fade:.08});A.sfx('super_jump',{x:r.x,y:r.y,z:r.z,v:.5,p:.8});return;}}
      if(Math.abs(dy)>2.4&&d<14&&r.type!=='taser'){r.v=damp(r.v,0,8,dt);r.tourneVers(hd(r,P),dt);if(!(r.bk>0)){r.bk=rnd(4,8);r.dit(pick(['perdu','renfort']),.5);}r.f.play('look_around',{fade:.3,once:false});if(dy>2.4&&r.el>3&&d>3)r.va(dt,P,r.T.v*.8,1.4);return;}
      if(d<port&&vu){if(s!=='combat'){if(!this.jeton(r)){r.tourneVers(hd(r,P),dt);const a=hd(P,r)+Math.sin(r.uid)*.012;const cx=P.x+Math.sin(a)*3.4,cz=P.z+Math.cos(a)*3.4;if(d<2.7){r.v=0;r.x+=(cx-r.x)*dt*1.4;r.z+=(cz-r.z)*dt*1.4;}r.f.play('fight_idle',{fade:.2,once:false});return;}r.etat('combat');r.at=rnd(.15,.5);r.f.libre(.1);}}
      else if(s==='combat'&&!r.frap){this.lacheJeton(r);r.etat('chasse');}
      if(r.st==='combat'){r.v=damp(r.v,0,12,dt);if(!r.frap)r.tourneVers(hd(r,P),dt,10);r.at-=dt;if(r.at<=0&&!r.frap)this.attaque(r);if(r.frap){r.frap.t-=dt;if(r.frap.t<=0){const q=r.frap;r.frap=null;q.f();}}return;}
      r.f.libre(.15);if(r.type==='lourd'&&d<6)r.va(dt,cible,2.6,port*.8);else r.va(dt,cible,T.v*(d>16?1.15:1),port*.8);return;}
    if(s==='elan'){r.x+=r.vx*dt;r.z+=r.vz*dt;r.vy-=24*dt;const g=M.ph.ground(r.x,r.z,r.y,.2,r,.3);if(r.vy<0&&r.y<=g.y+.1){r.y=g.y;r.vy=0;M.onde(r.x,r.y,r.z,1.8,0,0);A.sfx('land_hard',{x:r.x,y:r.y,z:r.z,v:.6});r.f.play('land_soft',{once:true,re:true,fade:.06});r.etat('chasse');r.v=0;}return;}
    r.etat('vie');}
  attaque(r){const M=this.M,P=M.P,f=r.f,F=S.d.set.diff==='facile'?1.25:S.d.set.diff==='dur'?.85:1;
    if(r.type==='taser'&&r.d>2.2){f.play('aim_taser',{fade:.15,once:false});A.sfx('taser_charge',{x:r.x,y:r.y,z:r.z,v:.6});r.vise=1;r.frap={t:.95*F,f:()=>{r.vise=0;r.at=rnd(1.6,2.8);f.play('shoot_taser',{once:true,re:true,fade:.06});A.sfx('taser',{x:r.x,y:r.y,z:r.z});const ok=r.d<11&&M.ph.vue({x:r.x,y:r.y,z:r.z},1.4,P,1)&&!(P.inv>0)&&Math.abs(angd(r.h,hd(r,P)))<.35;const e=ok?P:{x:r.x+Math.sin(r.h)*9,y:r.y,z:r.z+Math.cos(r.h)*9};for(let k=0;k<14;k++){const q=k/14;M.gfx.parts.add({x:lerp(r.x,e.x,q)+rnd(-.05,.05),y:lerp(r.y+1.35,(e.y||r.y)+1.1,q)+rnd(-.08,.08),z:lerp(r.z,e.z,q)+rnd(-.05,.05),vx:0,vy:0,vz:0,s:.07,s1:.02,c:[.6,.85,1],a:1,t:.22,k:3});}if(ok)P.blesse(r.T.d,r,{son:'taser',sonne:.75});setTimeout(()=>r.f&&r.st==='combat'&&f.libre(.2),350);}};return;}
    const cl=r.type==='lourd'?'shield_bash':r.type==='traqueur'?pick(['cross','heavy_punch','spin_kick']):pick(['melee_hook','melee_hook','cross']);const te=(r.type==='lourd'?.7:r.type==='traqueur'?.38:.52)*F;const h=Math.max(.12,frappeT(cl));f.play(cl,{once:true,re:true,fade:.08,speed:clamp(h/te,.35,1.6)});r.arme_=te;M.hud.danger?.(r,te);A.sfx('whoosh',{x:r.x,y:r.y,z:r.z,v:.5});
    r.frap={t:te,f:()=>{r.at=r.type==='traqueur'?rnd(.45,1):rnd(.9,1.9);const ok=r.d<(r.type==='lourd'?2.5:2.15)&&Math.abs(P.y-r.y)<1.5&&Math.abs(angd(r.h,hd(r,P)))<1;if(ok){if(P.inv>0&&P.st==='roule'&&P.el<.3)M.parfait?.(r);else P.blesse(r.T.d,r,{pousse:r.type==='lourd'?8:4,son:r.type==='garde'?'baton_hit':'punch_heavy'});}setTimeout(()=>{if(r.f&&!r.hs)r.f.libre(.2);},260);if(Math.random()<.35)this.lacheJeton(r),r.etat('chasse');}};}
  // ---- renforts
  renforts(dt){this.tr-=dt;if(this.tr>0||!this.niv)return;const n=this.niv,P=this.M.P;this.tr=[0,9,7,5.5,4.5,4][n];const act=this.pres.filter(r=>r.role==='garde'&&!r.hs&&r.st!=='vie').length,veut=[0,2,4,5,6,7][n];
    const L=this.pres.filter(r=>r.type==='lourd').length,Tq=this.pres.filter(r=>r.type==='traqueur').length;if(n>=3&&this.drones.filter(d=>d.renfort).length<(n>=4?3:2)){this.drones.push(new Drone(this.M,this,this.cache(P,30)||{x:P.x+25,y:P.y,z:P.z},1));}
    if(n>=5&&!this.helico&&!(this.hx>0)){this.helico=new Helico(this.M,this);}
    if(act>=veut||P.y-this.M.ph.ground(P.x,P.z,P.y,.2,P).y>12)return;const q=this.cache(P,34);if(!q)return;const type=n>=4&&Tq<(n>4?2:1)&&Math.random()<.5?'traqueur':n>=3&&L<2&&Math.random()<.4?'lourd':n>=2&&Math.random()<.4?'taser':'garde';this.fait(type,q);if(n>1&&type!=='traqueur')this.fait('garde',{x:q.x+.9,y:q.y,z:q.z+.4});}
  fait(type,q,o={}){const r=new Pnj(this,{role:'garde',type,fig:type==='lourd'?'garde_lourd':type==='traqueur'?'traqueur':'garde',var:pick(PEAUX),x:q.x,y:q.y,z:q.z,renfort:1,poste:{x:q.x,y:q.y,z:q.z,yaw:0},...o});this.R.push(r);r.d=h2(r,this.M.P);r.incarne();this.pres.push(r);if(!o.calme){r.etat('chasse');r.lv={x:this.M.P.x,y:this.M.P.y,z:this.M.P.z};}return r;}
  /** un point praticable hors de vue autour de P */
  cache(P,R){const ph=this.M.ph,cy=this.M.cam.yaw;for(let k=0;k<22;k++){const a=k<14?cy+rnd(-1.4,1.4):rnd(0,TAU),r=R*rnd(.65,1.25),x=P.x+Math.sin(a)*r,z=P.z+Math.cos(a)*r;const g=ph.ground(x,z,P.y+2.2,.3);if(Math.abs(g.y-P.y)>9||g.y<ph.eau+.2&&!ph.sans(x,z)||g.n[1]<.7)continue;const y=g.y;if(!this.nav.libre(x,z,y))continue;if(ph.vue({x,y,z},1.5,this.M.gfx.cam.position,0)&&k<18)continue;return{x,y,z};}return null;}
  // ---- boucle
  maj(dt,i){const M=this.M,P=M.P;for(const k in this.tc)this.tc[k]-=dt;if(M.vieOff)return;this.vuT+=dt;this.sourd=0;
    // présence : les plus proches ont un corps
    this.tpr-=dt;if(this.tpr<=0){this.tpr=.25;const max=[12,16,21,26][M.gfx.q]??20,c=M.gfx.cam.position;for(const r of this.R){r.d3=Math.hypot(r.x-P.x,(r.y-P.y)*1.6,r.z-P.z);r.d4=r.d3-(r.f?6:0)-(r.role==='detenu'?9:0)+(r.y<-3!==P.y<-3&&!r.renfort?45:0);}
      for(const r of this.R)if(!r.f)this.virtuel(r,.25);const L=[...this.R].sort((a,b)=>a.d4-b.d4);let n=0;for(const r of L){const R=r.f?72:62;const vaut=r.d3<R&&r.d4<R&&n<max&&!(r.role==='village'&&!this.voulu(r))&&!r.exclu;if(vaut){n++;if(!r.f){if(this.incT>0&&r.d3>10)continue;this.incT=2;r.incarne();}}else if(r.f&&r.st!=='tenu'){r.desincarne();if(r.st!=='ko'){if(r.renfort){r.mort=1;}r.st='vie';}}}this.R=this.R.filter(r=>!r.mort);this.pres=this.R.filter(r=>r.f);}
    this.incT=(this.incT||0)-1;
    for(const r of this.pres){r.d=Math.hypot(r.x-P.x,r.z-P.z);if(Math.abs(r.y-P.y)>6)r.d=Math.max(r.d,Math.abs(r.y-P.y));}
    this.nav.maj(M.gfx.q>1?1.8:1.1);const dj=M.ciel.h;for(const r of[...this.pres]){if(!r.f)continue;const loin=r.d>34&&r.st==='vie';if(loin){r.ac=(r.ac||0)+dt;if(r.ac<.066)continue;const D=r.ac;r.ac=0;r.maj(D,dj);}else r.maj(dt,dj);}
    // alerte
    if(this.niv){const z=this.zone;this.al=Math.max(0,this.al);if(this.vuT<1.5){this.al=Math.min(5,this.al+dt*.012);z.r=damp(z.r,16+this.niv*5,.8,dt);}else{z.r=Math.min(90,z.r+dt*1.6);const hors=Math.hypot(P.x-z.x,P.z-z.z)>z.r;const cache=P.bas&&this.vuT>5||P.st==='cache';if(this.vuT>4+this.niv*1.2||hors||cache)this.al-=dt*(hors?.42:cache?.2:.07)*(1+.2*(5-this.niv));}
      if(this.al<=0){this.calme();M.hud.toast('Ils ont perdu ta trace','don');A.sfx('alert_lost',{v:.7});M.jeu?.evt('seme');}else{const n=Math.ceil(this.al);if(n<this.niv&&this.al<this.niv-1.02){this.niv=n;M.hud.alerte(n);}this.renforts(dt);}}
    for(let k=this.drones.length-1;k>=0;k--){const d=this.drones[k];d.maj(dt);if(d.fini){this.drones.splice(k,1);d.retire();}}if(this.helico){this.helico.maj(dt);if(this.helico.fini){this.helico.retire();this.helico=null;this.hx=70;}}else if(this.hx>0)this.hx-=dt;
    this.nk=this.pres.filter(r=>r.role==='garde'&&(r.st==='chasse'||r.st==='combat')).length;}
  // habitant sans corps : avance à vol d'oiseau, la nuit rentre chez lui
  /** l'heure a sauté (sommeil, voyage) : tout le monde est déjà à sa place */
  saut(){for(const r of this.R)if(!r.f&&!r.ronde&&r.st==='vie'){const q=this.voulu(r);if(q){r.ql=q;r.act=null;r.vt_=0;this.place(r);}}this.tpr=0;}
  virtuel(r,dt){if(r.st==='ko'){r.t-=dt;if(r.t<=0){r.st='vie';r.hp=r.hpM;}return;}if(r.ronde){const p=r.ronde.pts,q=p[r.ir],d=Math.hypot(q[0]-r.x,q[2]-r.z),v=1.3*dt;if(d<v+.3){r.x=q[0];r.y=q[1];r.z=q[2];r.ir+=r.sens;if(r.ir>=p.length||r.ir<0){r.sens*=-1;r.ir=clamp(r.ir+2*r.sens,0,p.length-1);}}else{r.h=Math.atan2(q[0]-r.x,q[2]-r.z);r.x+=(q[0]-r.x)/d*v;r.y+=(q[1]-r.y)/d*v;r.z+=(q[2]-r.z)/d*v;}return;}
    const q=this.voulu(r);if(!q)return;if(r.ql!==q){const d=h2(r,q);r.la=0;if(d>1){r.vt_=(r.vt_||0)+dt*2.2;if(r.vt_>=d||r.vt_>50){r.vt_=0;r.ql=q;r.act=null;this.place(r);}}else{r.ql=q;r.act=null;this.place(r);}}else if(!r.la)this.place(r);}
}
