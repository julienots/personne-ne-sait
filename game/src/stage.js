// Une nuit (ou la rotonde de jour) : entités, règles des témoins, objectifs, caméra
import * as THREE from 'three';
import {U,halos,xrayStatic,dynMat} from './gfx.js';
import {Fig,Player,Guard,Ally,Cam,Drone,LIB,C,dyn,lit,clamp,lerp,rnd,pick,dist,hd,angd,turn,TAU} from './actors.js';
import {Powers} from './powers.js';
import {makeBoss} from './bosses.js';
import * as A from './audio.js';
import {S,save} from './save.js';
import {NIGHTS,DIFF,TUTO,POW,PK,QUESTS,ORDER} from './data.js';
const D2R=Math.PI/180,hdg=a=>a*D2R+Math.PI/2;
const STEP={hub:'step_tile',n1:'step_concrete',n2:'step_tile',n3:'step_tile',n4:'step_metal',n5:'step_concrete',n6:'step_tile',n7:'step_concrete',n8:'step_soft',n9:'step_concrete',n10:'step_metal'};
export class Stage{
  constructor(app,w){
    this.app=app;this.gfx=app.gfx;this.hud=app.hud;this.w=w;this.J=w.J;this.J.floorSfx=STEP[w.J.name];const G=this;this.id=w.J.name;this.night=!w.J.day;this.def=NIGHTS[this.id];this.free=!!w.J.free;this.diff=DIFF[S.d.set.diff]||DIFF.normal;
    this.group=new THREE.Group();this.group.add(w.group);this.gfx.scene.add(this.group);this.camT=new THREE.Vector3();this.zoom=1;this.zt=1;this.camA=0;
    for(const k of['guards','cams','drones','doors','items','shards','objs','hides','sws','steams','fans','sheets','trigs','checks','npcs','allies','waves','mirrors','debris','beams','pulses'])this[k]=[];
    this.exits=[];this.flags=new Set();this.exposed=0;this.slowT=0;this.echoT=0;this.lum=1;this.danger=0;this.barkT=0;this.tokens=0;this.frozen=false;this.over=false;this.t=0;this.sh=0;this.stats={hurt:0,ko:0,wit:0,alerts:0,time:0,downs:0,shards:0,sus0:S.d.sus};this.inter=null;
    U.uAlarm.value=0;U.uDim.value=1;U.uEcho.value=0;U.uExp.value=({hub:1.05,n5:1.7,n6:1.05,n7:2.75,n3:1.75,n9:2,n10:1.75}[this.id]||2.1);U.uSat.value=1.08;U.uTint.value.set(1,1,1);
    this.group.add(halos(w.J.lights));for(const e of this.J.ent)this.spawn(e);
    if(!this.P)this.P=new Player(this,0,0,0);
    this.powers=new Powers(this);if(this.bossE)this.boss=makeBoss(this,this.bossE);
    this.safe=this.id==='n1';this.cp={x:this.P.x,z:this.P.z,h:this.P.h};this.camT.set(this.P.x,0,this.P.z);this.oi=0;this.ck();
  }
  static async load(app,id){const B='assets/levels/';const[J,b,lm]=await Promise.all([fetch(B+id+'.json').then(r=>r.json()),fetch(B+id+'.bin').then(r=>r.arrayBuffer()),app.tex(B+id+'_lm.webp')]);const{World}=await import('./world.js');return new Stage(app,new World(J,b,lm));}
  dispose(){this.gfx.scene.remove(this.group);this.group.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.dispose();if(o.material&&!o.material.isShared&&o.material.dispose&&o.isMesh)o.material.dispose();});this.w.dispose();this.gfx.parts.L.length=0;this.gfx.dl.length=0;A.stopAll();A.slow(0);U.uAlarm.value=0;U.uDim.value=1;U.uEcho.value=0;}
  prop(n){const p=LIB.props?.[n];if(!p)return null;const o=p.clone();const m=dynPropMat(this);o.traverse(q=>{if(q.isMesh){q.material=m(q.material);q.layers.enable(1);}});return o;}
  // ------ création
  spawn(e){const G=this,g=this.group,w=this.w;const add=(o,x,y,z,h=0)=>{o.position.set(x,y,z);o.rotation.y=h;g.add(o);if(o.u)lit(w,o.u,x,z);return o;};
    switch(e.k){
    case'spawn':this.P=new Player(this,e.x,e.z,hdg(e.a||0));break;
    case'guard':this.guards.push(new Guard(this,e));break;
    case'camera':this.cams.push(new Cam(this,e));break;
    case'drone':this.drones.push(new Drone(this,e));break;
    case'door':this.doors.push(new Door(this,e));break;
    case'boss':this.bossE=e;break;
    case'ally':this.allies.push(new Ally(this,e));break;
    case'item':{if(e.kind==='photos'&&S.d.items[e.id])break;const o=add(dyn(e.kind==='badge'?'badge':e.kind==='dossier'?'dossier':'photos'),e.x,1,e.z);this.items.push({...e,o});break;}
    case'shard':{const id=this.id+'_'+this.shards.length;const got=!!S.d.ecl[id];const o=add(dyn('eclat',{shadow:false}),e.x,.9,e.z);if(got)o.visible=false;this.shards.push({...e,o,id,got});break;}
    case'hide':{const o=add(dyn('casier_dyn'),e.x,0,e.z,e.a*D2R);w.circles.push({x:e.x,z:e.z,r:.3});const a=e.a*D2R;this.hides.push({...e,o,fx:e.x+Math.sin(a)*.72,fz:e.z+Math.cos(a)*.72,h:a});break;}
    case'obj':{const k=e.kind,o=add(dyn(k),e.x,0,e.z,(e.a||rnd(20))*D2R);const c={x:e.x,z:e.z,r:k==='enceinte_dyn'?.42:k==='chariot_dyn'?.42:.38};w.circles.push(c);this.objs.push({k,o,c,x:e.x,y:0,z:e.z,h:o.rotation.y,fixed:e.fixed,st:'idle',hp:1,a:e.a});break;}
    case'switch':{const s={...e,h:(e.a||0)*D2R,done:false};if(e.kind==='levier'){s.o=add(dyn('levier_socle'),e.x,0,e.z,s.h);s.m=dyn('levier_manche');s.m.position.set(0,1.1,.13);s.m.rotation.x=-.7;s.o.add(s.m);}
      if(e.kind==='vanne'){s.o=add(dyn('vanne_pied'),e.x,0,e.z,s.h);s.m=dyn('vanne');s.m.position.set(0,1.05,.16);s.o.add(s.m);}
      if(e.kind==='terminal')s.o=add(dyn('terminal'),e.x,0,e.z,s.h);if(s.m)lit(w,s.m.u,e.x,e.z);if(e.kind!=='zone')w.circles.push({x:e.x,z:e.z,r:e.kind==='terminal'?.42:.25});this.sws.push(s);break;}
    case'steam':this.steams.push({...e,h:hdg(e.a),t:-(e.ph||0),id:'st'+this.steams.length});break;
    case'fan':{const o=add(dyn('pales',{double:true}),e.x,1.3,e.z,e.a*D2R+Math.PI*0);this.fans.push({...e,o,h:e.a*D2R,id:'fan'+this.fans.length});break;}
    case'sheets':{const n=e.n,L=(e.x1-e.x0)/n;for(let i=0;i<n;i++){const x=e.x0+L*(i+.5),o=add(dyn('drap',{sway:1,double:true}),x,.38,e.z,0);o.scale.x=Math.min(1.1,L/1.9);o.scale.y=1.05;w.addSeg(x-.86*o.scale.x,e.z,x+.86*o.scale.x,e.z,4);this.sheets.push({o,x,z:e.z});}
      const cg=new THREE.CylinderGeometry(.012,.012,e.x1-e.x0+.6,5);cg.rotateZ(Math.PI/2);const c=new THREE.Mesh(cg,new THREE.MeshBasicMaterial({color:'#2a3433'}));c.position.set((e.x0+e.x1)/2,2.2,e.z);g.add(c);break;}
    case'trig':this.trigs.push({...e});break;
    case'check':this.checks.push({...e});break;
    case'exit':{const x={...e};if(e.kind!=='zone'){x.o=add(dyn(e.kind==='trappe'?'trappe':'ascenseur'),e.x,.01,e.z);x.o.m.layers.disable(1);}this.exits.push(x);break;}
    case'npc':{const f=new Fig(e.char,{noShadow:!!e.crowd,var:/^detenu/.test(e.char)?pick([[1,1,1],[.93,.97,1.02],[1.04,.97,.92],[.88,.92,.95]]):null});f.x=e.x;f.z=e.z;f.h=hdg(e.a||0);f.play(e.anim||'idle',{or:'idle'});f.mix.update(rnd(2));if(e.crowd)f.lod=1+this.npcs.length%3;g.add(f.root);const n={...e,f,h:f.h,crowd:e.crowd};this.npcs.push(n);if(!e.crowd)w.circles.push({x:e.x,z:e.z,r:e.seat?.3:.34});break;}
    case'wave':this.waves.push({...e,st:0});break;
    case'mirror':{const o=add(dyn('miroir_dyn',{double:true}),e.x,0,e.z,e.a*D2R);w.circles.push({x:e.x,z:e.z,r:.55});this.mirrors.push({...e,o,h:e.a*D2R,n:this.mirrors.length});break;}
    case'tank':this.tank=makeTank(this,e);break;
    case'bed':case'pullup':case'armwrestle':case'atelier':this.spots=(this.spots||[]).concat({...e});break;
    }}
  ck(){this.cp={x:this.P.x,z:this.P.z,h:this.P.h};}
  flag(f){if(this.flags.has(f))return;this.flags.add(f);this.nextObj();}
  // ------ objectifs
  objDone(k){if(k==='exit'||k==='boss')return false;const[t,v]=k.split(':');return v.split('|').every(x=>this.flags.has(t+':'+x));}
  nextObj(){if(!this.def)return;let ch=false;while(this.oi<this.def.obj.length&&this.objDone(this.def.obj[this.oi][1])){this.oi++;ch=true;}if(ch||!this.oset){this.oset=1;const o=this.def.obj[this.oi];if(o){this.hud.objective(o[0],ch);}}else this.hud.objective(this.def.obj[this.oi]?.[0]);}
  objTarget(){const o=this.def?.obj[this.oi];if(!o)return null;const k=o[1];if(k==='exit')return this.exits[0];if(k==='boss')return this.boss&&this.boss.alive?this.boss:null;const[t,v]=k.split(':');for(const x of v.split('|')){if(this.flags.has(t+':'+x))continue;if(t==='door'||t==='pass')return this.doors.find(d=>d.id===x);if(t==='item')return this.items.find(d=>d.id===x);if(t==='sw')return this.sws.find(d=>d.id===x);if(t==='wave')return this.waves.find(d=>String(d.id)===x);}return null;}
  // ------ signaux
  noise(x,z,R,kind){for(const g of this.guards)g.hear(x,z,R,kind);if(this.boss?.hear)this.boss.hear(x,z,R,kind);}
  pulse(x,z,R,c=[.9,.85,.7],a=.35){this.pulses.push({x,z,R,c,a,t:0});}
  shake(a){if(S.d.set.shake)this.sh=Math.max(this.sh,a);}
  spark(x,y,z,n,c){this.gfx.parts.burst(n,()=>{const a=rnd(TAU),v=rnd(1.5,5);return{x,y,z,vx:Math.cos(a)*v,vy:rnd(0,3.5),vz:Math.sin(a)*v,s:rnd(.03,.07),s1:.01,c,a:1,t:rnd(.2,.55),k:0,g:9};});}
  puff(x,y,z,n,c=[.5,.48,.44],sp=1.5,s=.4){this.gfx.parts.burst(n,()=>{const a=rnd(TAU);return{x:x+rnd(-.2,.2),y:y+rnd(-.2,.4),z:z+rnd(-.2,.2),vx:Math.cos(a)*rnd(sp),vy:rnd(.2,.9),vz:Math.sin(a)*rnd(sp),s:s*rnd(.5,1),s1:s*2.1,c,a:.4,t:rnd(.7,1.5),k:1,d:2.2,vr:rnd(-1,1),r:rnd(6)};});}
  beam(x0,y0,z0,x1,y1,z1,c){const L=Math.hypot(x1-x0,y1-y0,z1-z0);for(let i=0;i<14;i++){const t=i/13;this.gfx.parts.add({x:lerp(x0,x1,t),y:lerp(y0,y1,t),z:lerp(z0,z1,t),vx:rnd(-.3,.3),vy:rnd(-.3,.3),vz:rnd(-.3,.3),s:.16,s1:.02,c,a:1,t:.25,k:0});}this.gfx.light(x1,y1,z1,3,c,2.5,.25);}
  susp(n,why){if(this.over||!this.night)return;if(n>0)n*=this.diff.sus;S.d.sus=clamp(S.d.sus+n,0,100);this.hud.susp(S.d.sus,n,why);}
  alerted(g){this.stats.alerts++;if(this.free)return;if(this.t-(this.lastAl??-99)>8){this.susp(3,'Repéré');this.lastAl=this.t;}this.alT=10;}
  witnessed(g){if(!S.d.heard.n1_temoin&&!this.boss){S.d.heard.n1_temoin=1;this.app.line('n1_temoin');}this.stats.seen=(this.stats.seen||0)+1;A.sfx('s_seen',{v:.9});A.buzz([30,40,30]);this.hud.witness();this.wcam=1;if(!S.d.tuto.temoin)this.tuto('temoin');}
  report(g){this.stats.wit++;S.d.st.temoins++;A.sfx('radio_click',{v:.8});this.susp(12,'Un témoin a parlé');this.alarm(this.P.x,this.P.z,40);this.hud.toast('Le témoin a parlé','alert');}
  alarm(x,z,R,who){this.alT=14;A.sfx('laser_alarm',{v:.5});for(const g of this.guards)if(g.alive&&!g.day&&Math.hypot(g.x-x,g.z-z)<R&&g.st!=='wit'&&g.st!=='daze'){if(g.type==='savant')continue;if(g.st!=='alert'&&g.st!=='atk'){g.go('sus',.3);g.ix=x+rnd(-1.5,1.5);g.iz=z+rnd(-1.5,1.5);g.phase=0;g.aw=Math.max(g.aw,.6);}}}
  expose(){this.exposed=this.free?0:.55;for(const g of this.guards)if(g.type==='traqueur'&&g.alive&&!this.free&&dist(g,this.P)<9&&g.st!=='daze'){A.sfx('tracker_detect',{x:g.x,z:g.z,v:.9});this.pulse(g.x,g.z,2,C.alert,.9);g.alert();}}
  pullOut(g){const P=this.P;if(P.st!=='hidden')return;const h=this.hideIn;this.leaveHide();P.hurt(12,g);this.hud.toast('Il t\'a vu entrer','alert');}
  enterHide(h){const P=this.P;P.x=h.x;P.z=h.z;P.vx=P.vz=0;P.set('hidden',0);this.hideIn=h;A.sfx('door_metal_slam',{v:.3,p:1.3});h.o.scale.set(1.04,.98,1.04);if(!S.d.tuto.hide)this.tuto('hide');A.loop('hb','heartbeat',{v:.5});}
  leaveHide(){const P=this.P,h=this.hideIn;if(!h)return;P.x=h.fx;P.z=h.fz;P.h=h.h;P.set('free');this.hideIn=null;h.o.scale.set(1,1,1);A.sfx('door_open',{v:.35});A.stop('hb');}
  down(){const P=this.P;if(this.over)return;if(this.powers.held)this.powers.drop();P.set('down',99);P.f.play('death',{re:true,fade:.1});this.stats.downs++;this.over=true;A.sfx('s_fail');this.slowT=0;setTimeout(()=>this.app.caught(),1500);}
  respawn(){const P=this.P;this.over=false;P.hp=P.maxhp;P.en=100;P.x=this.cp.x;P.z=this.cp.z;P.h=this.cp.h;P.vx=P.vz=0;P.set('free');P.inv=1.5;P.f.play('get_up',{re:true,once:true});P.set('act',1.1);this.tokens=0;for(const g of this.guards)if(g.alive&&!g.day){g.go('patrol');g.aw=0;g.wt=0;g.t=0;g.done=false;if(!g.wave){g.x=g.path[0][0];g.z=g.path[0][1];}else g.alert();g.route=null;}for(const c of[...this.cams,...this.drones]){c.wt=0;c.aw=0;}this.alT=0;this.exposed=0;this.camT.set(P.x,0,P.z);this.boss?.reset?.();}
  tuto(k,force){if(S.d.tuto[k]&&!force)return;const T=TUTO[k];if(!T)return;S.d.tuto[k]=1;this.hud.tuto(T[0],T[1],k);}
  scene(id,end){this.app.playScene(id,end);}
  // ------ interactions
  findInter(){const P=this.P;if(P.st==='hidden')return{l:'Sortir',i:'out',f:()=>this.leaveHide()};if(P.busy||this.frozen)return null;let b=null,bs=9;const c=(d,pr,l,i,f,o)=>{const s=d-pr;if(s<bs){bs=s;b={l,i,f,...o};}};const fr=o=>Math.abs(angd(P.h,hd(P,o)));
    if(this.night){for(const g of this.guards){if(!g.alive||g.day)continue;const d=dist(g,P);if(d>1.55)continue;const back=Math.abs(angd(g.h,hd(g,P)))>1.75;if(g.st==='wit')c(d,3,'Assommer','fist',()=>this.punch(g));else if((back||g.st==='daze')&&g.st!=='alert'&&g.st!=='atk'&&g.type!=='garde_lourd')c(d,3.2,'Endormir','choke',()=>this.choke(g));else if(back&&g.type==='garde_lourd'&&g.st!=='alert'&&g.st!=='atk')c(d,3.2,'Endormir','choke',()=>this.choke(g));}
      const near=this.guards.some(g=>(g.st==='alert'||g.st==='atk')&&dist(g,P)<2.6);if(near||this.boss?.fight)c(1,1.2,'Cogner','fist',()=>this.punch());}
    for(const d of this.doors){const q=d.inter(P);if(q)c(q.d,q.pr||1,q.l,q.i,q.f,q.o);}
    for(const s of this.sws){if(s.done||s.remote)continue;const d=dist(s,P);if(d>(s.r||1.35))continue;c(d,.8,s.label||(s.kind==='vanne'?'Fermer la vanne':s.kind==='terminal'?'Pirater':'Actionner'),s.kind==='zone'?'read':'hand',()=>this.useSwitch(s));}
    for(const h of this.hides){const d=Math.hypot(h.fx-P.x,h.fz-P.z);if(d<.85)c(d,.4,'Se cacher','hide',()=>this.enterHide(h));}
    for(const e of this.exits){if(e.auto)continue;const d=dist(e,P);if(d<1.5&&this.exitOk(e))c(d,2,e.kind==='trappe'?'Descendre':'Partir','exit',()=>this.finish());}
    for(const n of this.npcs){if(!n.id||this.night)continue;const d=dist(n,P);if(d<(n.pr||1.7))c(d,1,'Parler',  'talk',()=>this.app.talk(n));}
    for(const s of this.spots||[]){const d=dist(s,P);if(d<s.r)c(d,1.1,{bed:'Attendre la nuit',pullup:'Tractions',armwrestle:'Bras de fer',atelier:'Atelier'}[s.k],{bed:'bed',pullup:'bar',armwrestle:'arm',atelier:'tool'}[s.k],()=>this.app.spot(s));}
    if(!b&&this.night)b={l:'Coup',i:'fist',f:()=>this.punch(),weak:1};return b;}
  exitOk(e){if(!e.need)return true;if(e.need==='valves')return['v1','v2','v3'].every(v=>this.flags.has('sw:'+v));if(e.need==='docs')return['doc1','doc2','doc3'].every(v=>this.flags.has('item:'+v));return this.flags.has('sw:'+e.need)||this.flags.has('item:'+e.need);}
  useSwitch(s){const P=this.P;if(s.done)return;P.lock={a:hd(P,s),t:.4};A.sfx('ui_tick',{v:0});P.T0=0;P.act(s.kind==='zone'?'interact':'interact',s.kind==='vanne'?1.5:.95,{at:s.kind==='vanne'?1.3:.6,speed:1.5,fn:()=>this.fireSwitch(s)});}
  fireSwitch(s){if(s.done)return;s.done=true;s.an=0;A.sfx(s.kind==='vanne'?'valve':s.kind==='levier'?'lever':s.kind==='terminal'?'lock_beep_ok':'paper',{x:s.x,z:s.z});this.gfx.light(s.x,1.4,s.z,3,C.don,1.6,.6);
    if(s.opens)for(const id of s.opens)this.doors.find(d=>d.id===id)?.unlock();const F=()=>{this.flag('sw:'+s.id);for(const d of this.doors)d.check();if(s.kind==='vanne')this.steams.forEach(q=>{});};if(s.scene)this.scene(s.scene,F);else F();}
  // ------ gestes
  punch(tg){const P=this.P;if(P.st!=='free')return;P.crouch=false;P.combo=P.ct>0?(P.combo+1)%4:0;P.ct=.75;let t=tg||null;if(!t){let b=2.3;for(const g of this.guards){if(!g.alive||g.day)continue;const d=dist(g,P),a=Math.abs(angd(P.h,hd(P,g)));if(d<b&&a<1.7){b=d;t=g;}}if(this.boss?.alive&&dist(this.boss,P)<2.9)t=this.boss;}
    if(t){P.lock={a:hd(P,t),t:.4};P.h=turn(P.h,hd(P,t),1.6);const d=dist(t,P);if(d>1.1){const a=hd(P,t);P.vx=Math.sin(a)*(d-1)*7;P.vz=Math.cos(a)*(d-1)*7;}}
    const cl=['jab','cross','hook','cross'][P.combo],big=P.combo===3;P.T0=0;P.act(cl,big?.46:.34,{speed:1.45,at:.13,fade:.06,fn:()=>{A.sfx('punch_swing',{v:.5});let hit=false;for(const g of this.guards){if(!g.alive||g.day)continue;const d=dist(g,P);if(d<1.6&&Math.abs(angd(P.h,hd(P,g)))<.95){if(g.hit(big?2:1,P,{pierce:Math.abs(angd(g.h,hd(g,P)))>1.4})!==false)hit=true;}}
      if(this.boss?.alive&&dist(this.boss,P)<2.3&&Math.abs(angd(P.h,hd(P,this.boss)))<1.1){if(this.boss.hit(big?2:1,'poing')!==false)hit=true;}
      if(hit){A.sfx(big?'punch_heavy':'punch_hit',{v:.8});this.shake(big?.18:.1);A.buzz(12);this.hs=big?.07:.04;}else for(const o of this.objs)if(o.st==='idle'&&!o.fixed&&dist(o,P)<1.1&&Math.abs(angd(P.h,hd(P,o)))<.7){A.sfx('metal_clang',{v:.5});this.noise(o.x,o.z,6,'bruit');this.pulse(o.x,o.z,6);break;}}});}
  choke(g){const P=this.P;if(P.st!=='free'||!g.alive)return;g.go('choked');g.vx=g.vz=0;g.aw=0;const a=g.h;P.h=a;P.x=g.x-Math.sin(a)*.5;P.z=g.z-Math.cos(a)*.5;P.lock={a,t:2};const T=1.45;g.f.play('choke_victim',{re:true,or:'death',fade:.12});P.T0=0;A.sfx('choke',{v:.7});P.act('choke_attacker',T,{or:'interact',at:T-.1,fn:()=>{if(g.st!=='choked')return;g.st='alive';g.ko(P,{choke:1,silent:1});}});this.stats.choke=(this.stats.choke||0)+1;}
  finish(){if(this.over||this.done)return;this.done=true;this.over=true;this.P.set('scene',99);this.P.vx=this.P.vz=0;A.sfx('elevator',{v:.8});this.leaving=0;this.app.nightDone();}
  // ------ boucle
  update(rdt,inp){
    if(this.hs>0){this.hs-=rdt;rdt*=.12;}
    const dt=Math.min(rdt,.05);this.t+=dt;const P=this.P,w=this.w,gfx=this.gfx;let wd=dt;if(this.slowT>0){this.slowT-=dt;wd*=.2;if(this.slowT<=0){A.sfx('souffle_out');A.stop('sl');A.slow(0);}}
    this.wd=wd;if(!this.frozen&&!this.over)this.stats.time+=dt;this.pathBudget=3;this.barkT-=dt;this.exposed-=dt;this.alT-=dt;
    gfx.ground.begin();gfx.cones.begin();
    if(!this.frozen||this.hubFreeze){for(const g of this.guards)g.update(wd,dt);for(const c of this.cams)c.update(wd);for(const d of this.drones)d.update(wd);for(const a of this.allies)a.update(wd);this.boss?.update(wd,dt);}
    P.update(this.frozen?dt:dt,this.frozen||this.over?{x:0,y:0}:inp);w.light(P.x,P.z,lit.t);this.lum=lit.t[0]*.3+lit.t[1]*.59+lit.t[2]*.11;A.ear(P.x,P.z);
    this.powers.update(dt,wd);if(!this.frozen)this.ents(dt,wd);
    // animations
    for(const g of this.guards)g.f.update(wd,w,this);for(const a of this.allies)a.f.update(wd,w,this);for(const n of this.npcs){n.f.update(wd,w,this);}this.boss?.f?.update(wd,w,this);P.f.update(dt,w,this);if(this.tank)this.tank.update(wd,this);
    // sol
    const gr=gfx.ground;const bl=(o,s=.42)=>gr.add(0,o.x,o.z,s,[0,0,0],.62,0,0,1,.015);if(P.st!=='hidden')bl(P);for(const L of[this.guards,this.allies,this.npcs])for(const o of L)if(Math.abs(o.x-this.camT.x)<13&&Math.abs(o.z-this.camT.z)<10)bl(o,o.type==='garde_lourd'?.55:.42);if(this.boss?.alive)bl(this.boss,.6);for(const o of this.objs)if(o.st!=='gone')gr.add(0,o.x,o.z,.62,[0,0,0],.5*clamp(1-o.y*.4),0,0,1,.012);for(const d of this.drones)gr.add(0,d.x,d.z,.5,[0,0,0],.35);
    if(this.night&&!this.app.cine){const near=o=>Math.abs(o.x-P.x)<15&&Math.abs(o.z-P.z)<11;for(const g of this.guards)if(near(g))g.cone();for(const c of this.cams)if(near(c))c.cone();for(const d of this.drones)if(near(d))d.cone();
      for(const g of this.guards)if(g.type==='traqueur'&&g.alive&&!this.free&&near(g)){gr.add(6,g.x,g.z,9,[.9,.55,.16],.32*(this.powers.warn?1.7:1));if(dist(g,P)<12)A.loop('tr'+this.guards.indexOf(g),'tracker_hum',{x:g.x,z:g.z,r:11,v:.5});else A.stop('tr'+this.guards.indexOf(g));}}
    this.pulses=this.pulses.filter(p=>{p.t+=dt*1.9;if(p.t>=1)return false;gr.add(5,p.x,p.z,p.R,p.c,p.a,0,p.t);return true;});
    gr.end();gfx.cones.end();gfx.parts.update(wd*.6+dt*.4);
    // ambiance
    const al=this.guards.some(g=>g.alive&&(g.st==='alert'||g.st==='atk'||g.st==='wit')),su=al||this.alT>0||this.guards.some(g=>g.st==='sus');this.danger=lerp(this.danger,al?1:su?.5:0,dt*2);if(this.J.music==='night'){const m=al?2:su?1:0;if(m!==this.mm){this.mm=m;A.mix(...[[1,0,0],[.75,.9,0],[.35,.6,1]][m]);}}
    U.uAlarm.value=lerp(U.uAlarm.value,this.alT>0&&!this.free?.055:0,dt*3);U.uEcho.value=lerp(U.uEcho.value,this.echoT>0?1:0,dt*5);if(this.echoT>0){this.echoT-=dt;}const xr=U.uEcho.value>.03;if(xr!==this.xr){this.xr=xr;for(const g of this.guards)g.f.xray(xr&&g.alive);for(const d of this.doors)d.xr&&(d.xr.visible=xr);}
    U.uSat.value=lerp(U.uSat.value,this.slowT>0?.35:1.08,dt*7);const tt=this.slowT>0?[1.06,1.03,.92]:[1,1,1];U.uTint.value.set(lerp(U.uTint.value.x,tt[0],dt*5),lerp(U.uTint.value.y,tt[1],dt*5),lerp(U.uTint.value.z,tt[2],dt*5));
    this.camera(rdt);this.hud.update(this,dt);
  }
  camera(dt){const P=this.P,c=this.gfx.cam,cine=this.app.cine;let tx=P.x+P.vx*.28,tz=P.z+P.vz*.2,ty=.5;this.zt=1;if(this.boss?.alive&&this.boss.fight){const k=this.boss.camK??.32;tx=lerp(P.x,this.boss.x,k);tz=lerp(P.z,this.boss.z,k);tx=P.x+Math.max(-4.5,Math.min(4.5,tx-P.x));tz=P.z+Math.max(-3,Math.min(2.4,tz-P.z));this.zt=this.boss.lid!==undefined?1.34:1.15;}else if(this.danger>.6)this.zt=1.06;if(P.st==='hidden')this.zt=.85;if(P.crouch)this.zt*=.95;
    if(cine){this.zt=cine.z||.55;if(cine.at){tx=cine.at.x;tz=cine.at.z;}else{tx=P.x;tz=P.z;}ty=cine.y??1;}const k=1-Math.exp(-dt*(cine?3.2:5));this.camT.x+=(tx-this.camT.x)*k;this.camT.z+=(tz-this.camT.z)*k;this.camT.y+=(ty-this.camT.y)*k;this.zoom+=(this.zt-this.zoom)*(1-Math.exp(-dt*2.6));
    const pt=lerp(53,cine?.p||38,this.pk=lerp(this.pk||0,cine?1:0,k))*D2R,d=13.6*this.zoom*(this.app.wide||1);this.sh=Math.max(0,this.sh-dt*.9);const s=this.sh*this.sh*2.2,q=this.t*47;c.position.set(this.camT.x+Math.sin(q)*s*.5+Math.sin(this.camA)*d*Math.cos(pt),this.camT.y+Math.sin(pt)*d+Math.sin(q*1.3)*s*.5,this.camT.z+Math.cos(this.camA)*Math.cos(pt)*d+.35);c.lookAt(this.camT.x+Math.sin(q*1.1)*s*.3,this.camT.y,this.camT.z);U.uP.value.set(P.x,0,P.z);c.updateMatrixWorld();}
  ents(dt,wd){const P=this.P,w=this.w,gfx=this.gfx,gr=gfx.ground;
    for(const d of this.doors)d.update(dt,wd);
    const tgt=this.objTarget();
    for(const i of this.items){if(i.got)continue;i.o.rotation.y+=dt*1.5;i.o.position.y=1+Math.sin(this.t*2+i.x)*.07;gr.add(1,i.x,i.z,.5+.04*Math.sin(this.t*4),[1,.75,.35],.75);if(dist(i,P)<.95&&P.st!=='hidden'){i.got=true;i.o.visible=false;A.sfx(i.kind==='badge'?'badge':i.kind==='dossier'?'paper':'pickup');this.gfx.parts.burst(14,()=>({x:i.x,y:1,z:i.z,vx:rnd(-1.5,1.5),vy:rnd(.5,2.4),vz:rnd(-1.5,1.5),s:.06,s1:.01,c:[1,.75,.35],a:1,t:rnd(.3,.8),k:0,g:3}));
        if(i.kind==='photos'){S.d.items[i.id]=1;this.hud.toast(i.id==='photos'?'Des photos. Une femme, un gamin roux.':'Une paire de baskets, taille 41.','item');save();}else this.hud.toast(i.kind==='badge'?'Badge de service récupéré':'Dossier récupéré','item');this.flag('item:'+i.id);for(const d of this.doors)d.check();if(i.scene)this.scene(i.scene);}}
    for(const s of this.shards){if(s.got)continue;s.o.rotation.y+=dt*1.2;s.o.position.y=.85+Math.sin(this.t*1.8+s.x)*.1;gr.add(1,s.x,s.z,.42,C.don,.6);if(Math.random()<dt*5)gfx.parts.add({x:s.x+rnd(-.3,.3),y:.6,z:s.z+rnd(-.3,.3),vx:0,vy:rnd(.3,.8),vz:0,s:.05,s1:.01,c:C.don,a:.9,t:1,k:0});if(dist(s,P)<1&&P.st!=='hidden'){s.got=true;s.o.visible=false;S.d.ecl[s.id]=1;S.d.ec++;this.stats.shards++;A.sfx('s_shard');P.glow=1.4;P.en=100;this.gfx.light(s.x,1,s.z,5,C.don,3,.8);gfx.parts.burst(26,()=>{const a=rnd(TAU);return{x:s.x,y:.9,z:s.z,vx:Math.cos(a)*rnd(3),vy:rnd(3),vz:Math.sin(a)*rnd(3),s:.08,s1:.01,c:C.don,a:1,t:rnd(.4,1),k:0,d:2};});this.hud.toast('Éclat de don','don');save();}}
    for(const s of this.sws){if(s.done&&s.m){s.an=Math.min(1,(s.an||0)+dt*(s.kind==='vanne'?.9:3.5));if(s.kind==='vanne')s.m.rotation.z=s.an*7;else s.m.rotation.x=lerp(-.7,.9,s.an);}if(!s.done&&!s.remote)gr.add(1,s.x+(s.kind==='zone'?0:Math.sin(s.h)*.7),s.z+(s.kind==='zone'?0:Math.cos(s.h)*.7),s.kind==='zone'?.8:.5,s===tgt?[1,.75,.35]:C.don,.55+.2*Math.sin(this.t*3));}
    for(const e of this.exits){const ok=this.exitOk(e);if(e.o){e.o.u.uHi.value.set(...C.don,ok?.5+.3*Math.sin(this.t*3):0);if(ok)gr.add(1,e.x,e.z,1.25+.06*Math.sin(this.t*3),C.don,.8);}if(e.auto&&ok&&dist(e,P)<8&&!this.app.cine&&!this.done)this.finish();}
    for(const t of this.trigs){if(t.done||dist(t,P)>t.r||P.st==='hidden')continue;if(t.cond&&!t.cond())continue;t.done=true;if(t.bossstart){this.boss?.start?.();continue;}const T=t.tuto&&!(t.tuto==='temoin')?()=>this.tuto(t.tuto):null;if(t.scene&&!S.d.heard[this.id+t.scene]){S.d.heard[this.id+t.scene]=1;this.scene(t.scene,T);}else T&&T();}
    for(const c of this.checks)if(!c.done&&dist(c,P)<c.r){c.done=true;this.ck();this.hud.toast('Point de reprise','check');}
    // vapeur
    for(const s of this.steams){if(s.off0)continue;s.t+=wd;const T=s.on+s.off,p=((s.t%T)+T)%T,on=p<s.on,warn=p>T-.45;const dx=Math.sin(s.h),dz=Math.cos(s.h);if(on){if(Math.random()<wd*46)gfx.parts.add({x:s.x+dx*.1,y:rnd(.6,1.1),z:s.z+dz*.1,vx:dx*rnd(4.5,6.5)+rnd(-.5,.5),vy:rnd(-.1,.8),vz:dz*rnd(4.5,6.5)+rnd(-.5,.5),s:.16,s1:.75,c:[.72,.7,.66],a:.34,t:s.len/5.4,k:1,d:.6,r:rnd(6),vr:rnd(-2,2)});if(!s.p){s.p=true;A.sfx('steam_jet',{x:s.x,z:s.z,r:9,v:.5});}
        const qx=P.x-s.x,qz=P.z-s.z,al=qx*dx+qz*dz,si=Math.abs(-qx*dz+qz*dx);if(al>-.2&&al<s.len&&si<.5)P.hurt(13,{x:P.x+P.vx,z:P.z+P.vz});}else{s.p=false;if(warn&&Math.random()<wd*14)gfx.parts.add({x:s.x+dx*.1,y:.8,z:s.z+dz*.1,vx:dx*1.4,vy:.3,vz:dz*1.4,s:.08,s1:.24,c:[.7,.68,.64],a:.3,t:.4,k:1});}
      gr.add(2,s.x+dx*s.len*.5,s.z+dz*s.len*.5,.42,on?[1,.3,.15]:[1,.6,.25],on?.5:warn?.4:.13,s.h+Math.PI,0,s.len/.84);}
    // pales
    for(const f of this.fans){const sl=this.slowT>0;f.o.m.rotation.z+=wd*15;lit(w,f.o.u,f.x,f.z);const d=dist(f,P);if(d<10)A.loop(f.id,'fan_loop',{x:f.x,z:f.z,r:9,v:.6});else A.stop(f.id);const nx=Math.sin(f.h),nz=Math.cos(f.h),q=(P.x-f.x)*nx+(P.z-f.z)*nz,si=Math.abs((P.x-f.x)*nz-(P.z-f.z)*nx);if(si<f.w/2&&Math.abs(q)<.42&&!sl&&P.st!=='dash'){const g=f.side||Math.sign(q)||1;P.x+=nx*(.45*g-q);P.z+=nz*(.45*g-q);if(P.hurt(22,{x:f.x-nx*g,z:f.z-nz*g})){this.spark(P.x,1.2,P.z,10,[1,.7,.4]);}P.vx=nx*g*5;P.vz=nz*g*5;}else if(Math.abs(q)>.45)f.side=Math.sign(q);}
    for(const s of this.sheets)s.o.m.material.uniforms.uSway.value=lerp(s.o.m.material.uniforms.uSway.value,Math.hypot(s.x-P.x,s.z-P.z)<1.3?3:1,dt*3);
    // vagues de l'émeute
    for(const v of this.waves){if(v.st===0&&dist(v,P)<v.r){v.st=1;v.gs=v.list.map((t,i)=>{const p=v.pts[i%v.pts.length];const g=new Guard(this,{type:t,x:p[0],z:p[1],path:[p]});g.wave=1;this.guards.push(g);g.alert();return g;});A.sfx('riot_shout');A.sfx('whistle',{v:.6});this.hud.toast('Ils chargent','alert');this.ck();}
      else if(v.st===1&&v.gs.every(g=>!g.alive)){v.st=2;A.sfx('crowd_cheer');P.hp=P.maxhp;if(v.opens)this.doors.find(d=>d.id===v.opens)?.unlock();this.flag('wave:'+v.id);for(const d of this.doors)d.check();}}
    // débris
    this.debris=this.debris.filter(d=>{d.t-=wd;d.vy-=11*wd;d.o.position.x+=d.vx*wd;d.o.position.y+=d.vy*wd;d.o.position.z+=d.vz*wd;if(d.o.position.y<.1){d.o.position.y=.1;d.vy*=-.3;d.vx*=.55;d.vz*=.55;d.rv*=.4;}d.o.rotation.x+=d.rv*wd;d.o.rotation.z+=d.rv*.7*wd;if(d.t<.4)d.o.scale.setScalar(Math.max(.01,d.t/.4));if(d.t<=0){this.group.remove(d.o);return false;}return true;});
  }
  crumble(x,y,z,n,name,h=0,sp=3){for(let i=0;i<n;i++){const o=dyn(name);o.position.set(x+rnd(-.4,.4),y+rnd(-.5,.7),z+rnd(-.4,.4));o.rotation.set(rnd(6),rnd(6),rnd(6));lit(this.w,o.u,x,z);this.group.add(o);const a=h+rnd(-.9,.9);this.debris.push({o,vx:Math.sin(a)*rnd(sp*.4,sp*1.5),vy:rnd(1,4),vz:Math.cos(a)*rnd(sp*.4,sp*1.5),rv:rnd(-9,9),t:rnd(2.5,5)});}}
}
// matériau simple pour accessoires tenus
function dynPropMat(G){return src=>{const c=src.color||{r:.3,g:.3,b:.3};const m=new THREE.MeshBasicMaterial({color:new THREE.Color(Math.sqrt(c.r)*.55,Math.sqrt(c.g)*.55,Math.sqrt(c.b)*.55),vertexColors:!!src.vertexColors,map:src.map||null});return m;};}
// ---------- portes, grilles, lasers, murs fissurés
class Door{
  constructor(G,e){Object.assign(this,{id:e.id,x:e.x,z:e.z,w:e.w,lock:e.lock,kind:e.kind,period:e.period});this.G=G;const a=e.a*D2R;this.a=a;const dx=Math.cos(a)*e.w/2,dz=-Math.sin(a)*e.w/2;this.nx=Math.sin(a);this.nz=Math.cos(a);this.open=0;this.want=0;this.hp=4;const g=this.g=new THREE.Group();g.position.set(e.x,0,e.z);g.rotation.y=a;G.group.add(g);this.lk=[];
    const L=(n,o)=>{const q=dyn(n,o);g.add(q);lit(G.w,q.u,e.x,e.z);return q;};
    if(e.kind==='porte'){this.leaf=L('porte');this.leaf.scale.x=e.w/1.5;this.seg=G.w.addSeg(e.x-dx,e.z-dz,e.x+dx,e.z+dz,0);}
    else if(e.kind==='grille'){this.leaf=L('grille');this.leaf.scale.x=e.w/2;this.leaf.m.material.side=2;this.seg=G.w.addSeg(e.x-dx,e.z-dz,e.x+dx,e.z+dz,3);this.seg.bars=1;}
    else if(e.kind==='mur'){this.leaf=L('mur_fissure');this.leaf.scale.x=e.w/2;this.leaf.scale.y=G.w.J.wallH/2.6;this.seg=G.w.addSeg(e.x-dx,e.z-dz,e.x+dx,e.z+dz,0);if(e.lock==='hidden'){this.xr=new THREE.Mesh(new THREE.BoxGeometry(e.w,G.w.J.wallH,.5),xrayStatic());this.xr.position.y=G.w.J.wallH/2;this.xr.visible=false;this.xr.renderOrder=9;g.add(this.xr);}}
    else if(e.kind==='laser'){for(const s of[-1,1]){const p=L('laser_poteau');p.position.x=s*(e.w/2-.05);}this.bm=[];for(let i=0;i<4;i++){const b=new THREE.Mesh(new THREE.PlaneGeometry(e.w-.2,.13),G.gfx.beamMat);b.position.y=.35+i*.5;b.renderOrder=5;b.rotation.x=-.5;g.add(b);this.bm.push(b);}this.seg=G.w.addSeg(e.x-dx,e.z-dz,e.x+dx,e.z+dz,3);this.seg.on=false;this.seg.laser=1;this.ph=rnd(2);}
    this.seg.door=this;this.ends=[e.x-dx,e.z-dz,e.x+dx,e.z+dz];this.locked=!!e.lock&&e.lock!=='open';if(e.lock==='open'){this.open=1;this.want=1;}
    if(e.kind==='porte'&&e.lock&&e.lock!=='shut'){for(const s of[-1,1])for(const n of['porte_verrou','porte_ouverte']){const q=L(n);q.position.set(e.w/2+.14,1.15,s*.36);q.rotation.y=s<0?Math.PI:0;this.lk.push(q);}}
    this.passed=0;this.sync();this.navb();}
  navb(){const b=this.locked||this.kind==='laser';this.G.w.blockSeg(...this.ends,b?1:0);}
  sync(){for(let i=0;i<this.lk.length;i++)this.lk[i].visible=(i%2===1)!==this.locked;}
  check(){const G=this.G,f=G.flags;if(!this.locked)return;const k=this.lock;if(k==='badge'&&f.has('item:badge')){this.badge=1;}if(k==='two'&&f.has('sw:s1')&&f.has('sw:s2'))this.unlock();if(k==='valves'&&['v1','v2','v3'].every(v=>f.has('sw:'+v)))this.unlock();if(k==='docs'&&['doc1','doc2','doc3'].every(v=>f.has('item:'+v)))this.unlock();if(k==='wave'&&this.id==='milo')0;}
  unlock(q){if(!this.locked)return;this.locked=false;this.lock=null;this.navb();this.sync();if(this.kind==='grille')this.want=1;if(!q){A.sfx('lock_beep_ok',{x:this.x,z:this.z,r:30});this.G.flag('door:'+this.id);}}
  inter(P){const d=Math.hypot(P.x-this.x,P.z-this.z);if(d>1.75||!this.locked)return null;const k=this.lock,G=this.G;
    if(k==='bend')return{d,pr:2,l:'Écarter les barreaux',i:'bars',f:()=>{P.lock={a:hd(P,this),t:1.6};P.T0=0;P.act('push',1.5,{at:1.35,or:'interact',fn:()=>{this.locked=false;this.navb();this.want=0;this.seg.on=false;this.bent=1;G.safe=false;G.flag('door:'+this.id);G.tuto('mur');}});P.armor=1;A.sfx('metal_clang',{p:.5,v:.6});this.bending=1;G.exposed=G.free?0:.2;G.expose();}};
    if(k==='badge')return{d,pr:1.6,l:this.badge?'Passer le badge':'Il faut un badge',i:this.badge?'card':'lock',f:()=>{if(this.badge){P.lock={a:hd(P,this),t:.6};P.T0=0;P.act('interact',.7,{speed:1.8,at:.4,fn:()=>{A.sfx('badge');this.unlock();}});}else{A.sfx('lock_beep_no');G.hud.toast('Il faut un badge','lock');}}};
    if(k==='smash')return{d,pr:2,l:'Enfoncer',i:'fist',f:()=>{P.lock={a:hd(P,this),t:.5};P.T0=0;P.act('smash',.55,{or:'cross',at:.25,speed:1.3,fn:()=>this.bash()});}};
    if(k==='weak')return S.d.night>=0&&d<1.5?{d,pr:-.5,l:'Trop bruyant au poing',i:'lock',f:()=>{A.sfx('punch_hit',{v:.4});G.hud.toast('Utilise Frappe','lock');}}:null;
    if(['two','valves','docs','lever','wave'].includes(k)&&d<1.4)return{d,pr:-.2,l:'Verrouillée',i:'lock',f:()=>{A.sfx('door_locked');G.hud.toast({two:'Deux commandes à activer ailleurs',valves:'La pression bloque la porte : trois vannes à fermer',docs:'Il manque des dossiers',lever:'Commandée à distance par un levier',wave:'Débarrasse-toi d\'abord des gardes'}[k],'lock');}};
    return null;}
  bash(){const G=this.G;this.hp--;A.sfx('frappe',{v:.8});G.shake(.3);this.dent=(this.dent||0)+.12;G.spark(this.x,1.2,this.z,14,[1,.8,.5]);if(this.hp<=0){this.break(G.P);}}
  break(from){const G=this.G;if(this.broken)return;this.broken=true;this.locked=false;this.seg.on=false;this.navb();this.leaf.visible=false;if(this.xr)this.xr.visible=false;const a=hd(from,this);A.sfx(this.kind==='mur'?'wall_break':'door_metal_slam');G.shake(.55);A.buzz(70);
    if(this.kind==='mur'){for(let i=-1;i<2;i++)G.crumble(this.x+Math.cos(this.a)*i*.5,1.1,this.z-Math.sin(this.a)*i*.5,5,'mur_bloc',a,3.2);G.puff(this.x,1,this.z,26,[.42,.4,.36],2.6,.6);}else{G.crumble(this.x,1.1,this.z,7,'casse_debris',a,4);G.puff(this.x,1,this.z,14);}G.noise(this.x,this.z,9.5,'fracas');G.pulse(this.x,this.z,9.5);G.flag('door:'+this.id);}
  update(dt,wd){const G=this.G,P=G.P;
    if(this.kind==='porte'&&!this.broken){if(!this.locked){let n=Math.hypot(P.x-this.x,P.z-this.z)<1.7&&P.st!=='hidden';if(!n)for(const g of G.guards)if(g.alive&&Math.hypot(g.x-this.x,g.z-this.z)<1.35){n=true;break;}if(!n)for(const g of G.allies)if(Math.hypot(g.x-this.x,g.z-this.z)<1.5){n=true;break;}if(n!==!!this.want){this.want=n?1:0;A.sfx(n?'door_open':'door_close',{x:this.x,z:this.z,v:.5});}}
      this.open+=clamp(this.want-this.open,-dt*4.5,dt*4.5);this.leaf.position.x=-this.open*this.w*.93;this.seg.on=this.open<.45;if(this.dent)this.leaf.rotation.x=Math.sin(G.t*60)*.0+this.dent*.3;}
    if(this.kind==='grille'){if(this.want!==this.open){this.open+=clamp(this.want-this.open,-dt*1.6,dt*1.6);if(!this.sn){this.sn=1;A.sfx('door_metal_slam',{x:this.x,z:this.z});}}this.leaf.position.x=-this.open*this.w*.94;if(!this.bent)this.seg.on=this.open<.6;if(this.bending&&this.bend!==1){this.bend=Math.min(1,(this.bend||0)+dt*.75);this.leaf.u.uBend.value=this.bend;if(Math.random()<dt*10)G.spark(this.x,1.1,this.z,2,[1,.8,.5]);}}
    if(this.kind==='laser'){this.ph+=wd;let on=true;if(this.period){const q=this.ph%this.period/this.period;on=q<.62;this.warn=q>.54&&q<.62;}if(G.flags.has('cut:'+this.id))on=false;this.on=on;for(const b of this.bm){b.visible=on;b.scale.y=this.warn?.45:1;}const d=Math.hypot(P.x-this.x,P.z-this.z);if(d<9&&on)A.loop('lz'+this.id,'laser_hum',{x:this.x,z:this.z,r:7,v:.4});else A.stop('lz'+this.id);
      const lx=(P.x-this.x)*Math.cos(this.a)-(P.z-this.z)*Math.sin(this.a),q=(P.x-this.x)*this.nx+(P.z-this.z)*this.nz;if(on&&Math.abs(lx)<this.w/2+.1&&P.st!=='dash'&&P.st!=='hidden'&&!G.over){if(Math.abs(q)<.32&&this.side){const s=this.side;P.x+=this.nx*(.5*s-q);P.z+=this.nz*(.5*s-q);if(P.hurt(16,{x:this.x-this.nx*s,z:this.z-this.nz*s})){G.alarm(P.x,P.z,12);G.susp(2,'Laser coupé');}}}if(Math.abs(q)>.34&&d<4){const s=Math.sign(q);if(this.side&&s!==this.side&&Math.abs(lx)<this.w/2+.3)G.flag('pass:'+this.id);this.side=s;}}
    else if(this.lock==='bars'){const q=(P.x-this.x)*this.nx+(P.z-this.z)*this.nz,d=Math.hypot(P.x-this.x,P.z-this.z);if(Math.abs(q)>.3&&d<5){const s=Math.sign(q);if(this.side&&s!==this.side&&d<5)G.flag('pass:'+this.id);this.side=s;}}
    if(this.lock==='hidden'&&!this.broken){const near=G.echoT>0&&Math.hypot(P.x-this.x,P.z-this.z)<16;if(near)this.known=1;}
  }
}
// ---------- cuve
function makeTank(G,e){const f=new Fig(e.char||'soline');f.x=e.x;f.z=e.z;f.h=0;f.play('float_idle',{or:'jump_loop'});G.group.add(f.root);const g=new THREE.Group();g.position.set(e.x,0,e.z);G.group.add(g);
  const gl=new THREE.Mesh(new THREE.CylinderGeometry(.9,.9,2.5,32,1,true),new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{uTime:U.uTime,uCam:U.uCam},vertexShader:'varying vec3 n,w;void main(){n=mat3(modelMatrix)*normal;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',fragmentShader:'uniform float uTime;uniform vec3 uCam;varying vec3 n,w;void main(){float f=1.-abs(dot(normalize(n),normalize(uCam-w)));float c=.5+.5*sin(w.y*7.+sin(w.x*6.+uTime)*1.3+uTime*1.2);gl_FragColor=vec4(vec3(.16,.85,.68)*(pow(f,2.)*.75+.12+c*.05),1.);}'}));gl.position.y=1.45;gl.renderOrder=5;g.add(gl);
  const m=dynMat();m.dispose();for(const[y,r,h]of[[.1,1.08,.22],[2.75,1.05,.2]]){const c=new THREE.Mesh(new THREE.CylinderGeometry(r,r*1.04,h,36),new THREE.MeshBasicMaterial({color:'#1b3134'}));c.position.y=y;c.layers.enable(1);g.add(c);const t=new THREE.Mesh(new THREE.TorusGeometry(r*.96,.03,8,40),new THREE.MeshBasicMaterial({color:'#7dffe0'}));t.rotation.x=Math.PI/2;t.position.y=y+(y<1?h/2:-h/2);g.add(t);}
  return{x:e.x,z:e.z,f,t:0,update(dt,G){this.t+=dt;f.y=.55+Math.sin(this.t*.8)*.07;f.u.uHi.value.set(.2,.9,.7,.7);f.update(dt,G.w,G);if(Math.random()<dt*9)G.gfx.parts.add({x:e.x+rnd(-.6,.6),y:.4,z:e.z+rnd(-.4,.6),vx:0,vy:rnd(.6,1.1),vz:0,s:.035,s1:.05,c:[.5,1,.85],a:.7,t:2,k:0});G.gfx.light(e.x,1.6,e.z+.8,6.5,[.2,.95,.75],1.5+.2*Math.sin(this.t*1.7));}};}
