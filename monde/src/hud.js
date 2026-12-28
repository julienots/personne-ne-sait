// Affichage en jeu : jauges, compas, boutons, repères au-dessus des têtes
import {I} from './icons.js';
import {$,el} from './dom.js';
import {S} from './save.js';
import * as A from './audio.js';
import {Entree} from './entree.js';
import {COUT} from './dons.js';
import {RELAIS,LIEUX} from './donnees.js';
import {clamp,angd,TAU} from './u.js';
export class Hud{
  constructor(app){this.app=app;const r=this.r=$('#hud');r.innerHTML=`<div id="look"></div><div id="pad"></div><div id="joy"><i></i></div>
   <div id="bars"><div id="eye"><svg class="g" viewBox="0 0 40 40"><circle cx="20" cy="20" r="17.500" fill="none" stroke="#1d4448" stroke-width="4"/><circle id="sg" cx="20" cy="20" r="17.500" fill="none" stroke="#F08A3C" stroke-width="4" stroke-linecap="round" stroke-dasharray="110" stroke-dashoffset="110"/></svg><div class="ic"></div><b>0</b></div><div><div id="hp"><i></i></div><div id="en"><i></i></div><div id="al">${'<i></i>'.repeat(5)}</div></div></div>
   <div id="cmp"><canvas></canvas><span id="hr"></span></div><div id="tr"><button class="bt n rd" id="mp" aria-label="Carte">${I.carte}</button><button class="bt n rd" id="ps" aria-label="Menu">${I.pause}</button></div>
   <div id="toast"></div><div id="ttl"><h2></h2><p></p></div><div id="chr"><b></b><span></span></div><div id="bossb"><h3></h3><div><i></i></div></div><div id="vis"></div><div id="act"></div><div id="mks"></div>`;
    for(const k of['joy','eye','sg','hp','en','al','act','mks','bossb','ttl','chr','vis','cmp','hr'])this[k]=$('#'+k,r);$('#ps',r).onclick=()=>{A.sfx('ui_tap');app.pause();};$('#mp',r).onclick=()=>{A.sfx('map_open');app.ouvreCarte();};
    this.cv=$('canvas',this.cmp);this.cx=this.cv.getContext('2d');this.e=new Entree(this);this.e.camera($('#look',r));this.e.pouce($('#pad',r),this.joy);this.boutons();this.mk=[];this.says=[];this.c={};this.dg=[];}
  boutons(){const a=this.act;a.innerHTML='';this.b={};const mk=(k,c,x,y,ic,lab)=>{const b=el('div','ab '+c,I[ic]+'<div class="cd"></div>');b.style.right=`calc(var(--r) + ${x}rem)`;b.style.bottom=`calc(var(--b) + ${y}rem)`;b.setAttribute('aria-label',lab);a.append(b);this.b[k]=b;this.e.bouton(b,k);return b;};
    mk('saut','main',3,3,'saut','Saut');mk('frappe','md',8.3,2.5,'fist','Frappe');mk('esq','sm',7.3,6.9,'roll','Esquive');mk('course','sm',2.4,8.1,'course','Course');
    mk('main','pw',12.6,2.1,'main','Main invisible');mk('onde','pw',11.6,6.1,'onde','Onde de choc');mk('oubli','pw',9.3,10.6,'oubli','Oubli');mk('echo','pw',5.2,11.4,'echo','Écho');
    this.bi=el('div','ab inter','<span></span><div class="ico"></div>');this.bi.style.right='calc(var(--r) + 17.6rem)';this.bi.style.bottom='calc(var(--b) + 5.4rem)';a.append(this.bi);this.e.bouton(this.bi,'act');
    const g=el('div','','');g.id='gch';this.r.append(g);for(const[k,ic,l]of[['cap','capuche','Capuche'],['bas','crouch','S\'accroupir']]){const b=el('div','ab sm2',I[ic]);b.setAttribute('aria-label',l);g.append(b);this.b[k]=b;this.e.bouton(b,k);}}
  mode(m){const j=m==='jeep';this.r.classList.toggle('jeep',j);for(const[k,a,b,l,q]of[['saut','frein','saut','Frein à main','Saut'],['frappe','klaxon','fist','Klaxon','Frappe']]){const s=this.b[k].querySelector('svg');if(s)s.outerHTML=I[j?a:b];this.b[k].setAttribute('aria-label',j?l:q);}}
  show(v){this.r.classList.toggle('off',!v);if(!v)this.e.lache();}
  flash(){const f=$('#fxhurt');f.style.transition='none';f.style.opacity=.95;void f.offsetWidth;f.style.transition='';f.style.opacity=0;}
  toast(t,k='check'){const b=$('#toast',this.r);if([...b.children].some(c=>c.dataset.t===t&&!c.classList.contains('bye')))return;while(b.children.length>2)b.firstChild.remove();const e=el('div','tst '+k,`${I[k]||I.check}<span></span>`);e.lastChild.textContent=t;e.dataset.t=t;b.append(e);setTimeout(()=>e.classList.add('bye'),2500);setTimeout(()=>e.remove(),2850);}
  titre(t,s,pt){const e=this.ttl;e.children[0].textContent=t;e.children[1].textContent=s||'';e.classList.remove('on','pt');void e.offsetWidth;e.classList.add('on');if(pt)e.classList.add('pt');}
  tuto(t,p){$('#tuto')?.remove();const e=el('div','','<h3></h3><p></p>');e.id='tuto';e.children[0].textContent=t;e.children[1].textContent=p;this.r.append(e);A.sfx('paper',{v:.5});const x=()=>e.remove();e.addEventListener('pointerdown',x);setTimeout(x,8000);}
  vide(k){const e=k?this.b[k]:this.en;e.classList.remove('no2');void e.offsetWidth;e.classList.add('no2');}
  soupcon(v,n,why){this.sg.style.strokeDashoffset=110-110*v/100;this.sg.style.stroke=v>70?'#E23D3D':v>40?'#F08A3C':'#cbbd9d';this.nb=Math.round(v);if(!S.d.cap)$('b',this.eye).textContent=this.nb;this.eye.classList.toggle('hot',v>70);if(n&&why)this.toast(`${why}  ${n>0?'+':'−'}${Math.abs(Math.round(n))} soupçon`,n>0?'alert':'don');}
  alerte(n){[...this.al.children].forEach((e,i)=>e.classList.toggle('y',i<n));this.al.classList.toggle('on',n>0);this.r.classList.toggle('chasse',n>0);}
  capuche(on){this.b.cap.classList.toggle('on',on);$('.ic',this.eye).innerHTML=on?I.capuche:S.d.sus>40?I.eye:I.shut;$('b',this.eye).textContent=on?'?':Math.round(S.d.sus);this.eye.classList.toggle('cap',on);}
  regarde(k){this.vk=k;}
  chrono(t,s){this.chr.classList.toggle('on',t!=='');this.r.classList.toggle('cr',t!=='');this.chr.children[0].textContent=t;this.chr.children[1].textContent=s||'';}
  boss(n,k){const on=n!==null&&n!==undefined;this.bossb.classList.toggle('on',on);this.r.classList.toggle('bs',on);if(n){this.bossb.firstChild.textContent=n;}if(k!==undefined)$('i',this.bossb).style.transform=`scaleX(${k})`;}
  dit(a,t){const o=this.says.find(s=>s.a===a);if(o){o.e.textContent=t;o.t=2.6;return;}if(this.says.length>4)return;const e=el('div','say');e.textContent=t;this.mks.append(e);this.says.push({a,e,t:2.6});}
  danger(r,te){this.dg.push({r,t:te,T:te});}
  mark(i,c,ic){let m=this.mk[i];if(!m){m=this.mk[i]={e:el('div','mk')};this.mks.append(m.e);}if(m.c!==c+ic){m.c=c+ic;m.e.className='mk '+c;m.e.innerHTML=I[ic]||'';m.p=null;}if(m.h!==0){m.h=0;m.e.style.display='';}return m;}
  // boussole : cap, lieux découverts, relais, repère posé
  compas(M){const P=M.P,c=this.cx,w=this.cv.clientWidth,h=this.cv.clientHeight,d=Math.min(2,devicePixelRatio||1);if(this.cv.width!==Math.round(w*d)){this.cv.width=Math.round(w*d);this.cv.height=Math.round(h*d);}c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,w,h);const y=M.cam.yaw+Math.PI,F=2.1;const X=a=>w/2-angd(y,a)/F*w*.5*1.0;const vis=a=>Math.abs(angd(y,a))<F*.98;const al=a=>clamp(1.25-Math.abs(angd(y,a))/F*1.2);
    c.textAlign='center';c.textBaseline='middle';for(let k=0;k<24;k++){const a=k/24*TAU;if(!vis(a))continue;const x=X(a);c.globalAlpha=al(a)*.55;c.fillStyle='#F4E8D0';c.beginPath();c.arc(x,h*.5,k%6===0?0:1.3,0,7);c.fill();}c.font='800 '+h*.5+'px Bric';for(const[l,a]of[['N',Math.PI],['E',Math.PI/2],['S',0],['O',-Math.PI/2]])if(vis(a)){c.globalAlpha=al(a);c.fillText(l,X(a),h*.52);}
    const pt=(x,z,col,f)=>{const a=Math.atan2(x-P.x,z-P.z);let q=clamp(X(a),8,w-8);if(!vis(a))q=angd(y,a)>0?8:w-8;c.globalAlpha=1;c.fillStyle=col;f(q);};
    if(S.d.set.comp!==false){for(const r of M.jeu?.relais||[])if(!r.ko&&(S.d.vu['l_rel_'+r.id]||Math.hypot(r.x-P.x,r.z-P.z)<260)){S.d.vu['l_rel_'+r.id]=1;pt(r.x,r.z,'#F08A3C',q=>{c.beginPath();c.arc(q,h*.5,h*.15,0,7);c.fill();});}
      for(const o of M.jeu?.obj||[])if(S.d.q[o.q]==='d'&&!S.d.obj[o.id]&&Math.hypot(o.x-P.x,o.z-P.z)<140)pt(o.x,o.z,'#ffcf96',q=>{c.beginPath();c.ellipse(q,h*.5,h*.09,h*.2,0,0,7);c.fill();});}
    if(S.d.mir)pt(S.d.mir[0],S.d.mir[1],'#58F5C6',q=>{c.beginPath();c.moveTo(q,h*.2);c.quadraticCurveTo(q+h*.3,h*.5,q,h*.86);c.quadraticCurveTo(q-h*.3,h*.5,q,h*.2);c.fill();});c.globalAlpha=1;const H=Math.floor(M.ciel.h),m=Math.floor((M.ciel.h%1)*6)*10,t=H+' h '+String(m).padStart(2,'0');if(this.c.t!==t){this.c.t=t;this.hr.textContent=t;}}
  update(M,dt){const P=M.P,V=M.vie,g=M.gfx,o={};let n=0;const cine=this.app.cine;const set=(m,x,y)=>{m.e.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;},pr=(m,v)=>{v=Math.round(v*50)*2;if(m.p!==v){m.p=v;m.e.style.setProperty('--p',v+'%');}};
    if(!cine){for(const r of V.pres){if(r.hs||r.d>55)continue;const te=r.st==='temoin',al=r.st==='chasse'||r.st==='combat',su=r.role==='garde'&&(r.aw>.08||r.st==='sus'),hg=r.st==='hagard';if(!te&&!al&&!su&&!hg||r.lutte)continue;if(al&&(r.d<5||r.d>38))continue;g.project(r.x,r.y+2.25,r.z,o);if(!o.on&&!te)continue;if(te){o.x=clamp(o.x,34,g.w-34);o.y=clamp(o.y,60,g.h-60);}const m=this.mark(n++,te?'wit':al?'al':hg?'daze':'sus',te?'radio':al?'alert':hg?'oubli':'sus');set(m,o.x,o.y);if(te||su)pr(m,te?r.temoin:r.aw);}
      if(!V.niv&&!M.fige)for(const r of V.pres)if(r.nom&&r.d<14&&M.jeu?.marqueNom){const k=M.jeu.marqueNom(r.nom);if(k){g.project(r.x,r.y+2.15,r.z,o);if(o.on){const m=this.mark(n++,k==='p'?'daze':'sus',k==='p'?'check':'talk');set(m,o.x,o.y);pr(m,1);}}}
      for(const c of M.jeu?.crs||[]){const p=c.pts[0],d=Math.hypot(p[0]-P.x,p[2]-P.z);if(d<34&&!M.jeu.course){g.project(p[0],p[1]+2,p[2],o);if(o.on){const m=this.mark(n++,'co','course');set(m,o.x,o.y);}}}
      if(M.dons.tenu){const t=M.dons.viseur;if(t)g.project(t.x,t.y,t.z,o);else{o.x=g.w/2;o.y=g.h/2;}this.vis.style.transform=`translate(${o.x}px,${o.y}px)`;}}
    this.vis.classList.toggle('on',!!M.dons.tenu&&!cine);this.vis.classList.toggle('loc',!!M.dons.viseur);
    this.dg=this.dg.filter(d=>{d.t-=dt;if(d.t<=0||!d.r.f||d.r.hs)return false;g.project(d.r.x,d.r.y+1.9,d.r.z,o);const m=this.mark(n++,'dgr','alert');if(o.on)set(m,o.x,o.y);else{const a=angd(M.cam.yaw+Math.PI,Math.atan2(d.r.x-P.x,d.r.z-P.z));set(m,g.w/2-Math.sin(a)*g.w*.3,g.h*.55+(-Math.cos(a))*g.h*.3);}return true;});
    for(;n<this.mk.length;n++)if(this.mk[n].h!==1){this.mk[n].h=1;this.mk[n].e.style.display='none';}
    this.says=this.says.filter(s=>{s.t-=dt;if(s.t<=0||cine||!s.a.f){s.e.remove();return false;}g.project(s.a.x,s.a.y+2.35,s.a.z,o);s.e.style.transform=`translate(${o.x.toFixed(1)}px,${o.y.toFixed(1)}px) translate(-50%,-120%)`;s.e.style.opacity=o.on&&s.a.d<24?Math.min(1,s.t*3):0;return true;});
    const c=this.c,hp=P.hp/P.hpM,en=P.en/100;if(Math.abs((c.hp??-1)-hp)>.004){c.hp=hp;this.hp.firstChild.style.transform=`scaleX(${hp.toFixed(3)})`;this.hp.classList.toggle('low',hp<.35);$('#vig').classList.toggle('low',hp<.35);}if(Math.abs((c.en??-1)-en)>.004){c.en=en;this.en.firstChild.style.transform=`scaleX(${en.toFixed(3)})`;}
    this.vk=Math.max(0,(this.vk||0)-dt*2);const dk=this.vk>.02?this.vk:M.voile>0?-M.voile:0;if(Math.abs((c.dk||0)-dk)>.03||dk===0&&c.dk){c.dk=dk;const s=$('#fxdark').style;s.opacity=Math.min(1,Math.abs(dk));if(dk)s.background=dk>0?'radial-gradient(ellipse 62% 74% at 50% 50%,transparent 58%,rgba(240,138,60,.34) 84%,rgba(240,138,60,.85) 125%)':'radial-gradient(ellipse 66% 78% at 50% 50%,transparent 55%,rgba(88,245,198,.5) 125%)';}
    const i=M.jeu?.inter,key=i?i.i+i.l:'';if(c.i!==key){c.i=key;this.bi.classList.toggle('on',!!i);if(i){this.bi.children[0].textContent=i.l;this.bi.children[1].innerHTML=I[i.i]||I.hand;}}
    for(const k of['main','onde','oubli','echo']){const b=this.b[k],cd=clamp((P.cd[k]||0)/(k==='oubli'||k==='echo'?1.3:.8)),no=P.en<M.dons.cout(k),ho=k==='main'&&!!M.dons.tenu,rd=k==='oubli'&&V.pres.some(r=>r.st==='temoin');const q=Math.round(cd*16)+(no?'n':'')+(ho?'h':'')+(rd?'r':'');if(b._q!==q){b._q=q;b.lastChild.style.setProperty('--p',cd*100+'%');b.classList.toggle('no',no&&!ho);b.classList.toggle('hold',ho);b.classList.toggle('rdy',rd);if(k==='main'&&b._h!==ho){b._h=ho;b.firstChild.outerHTML=ho?I.throw:I.main;}}}
    if(c.crs!==this.e.crs){c.crs=this.e.crs;this.b.course.classList.toggle('on',!!c.crs);}if(c.bas!==P.bas){c.bas=P.bas;this.b.bas.classList.toggle('on',P.bas);}const ch=P.charge>.05?P.charge:0;if(Math.abs((c.ch||0)-ch)>.02){c.ch=ch;this.b.saut.lastChild.style.setProperty('--p',ch*100+'%');}
    this.ct=(this.ct||0)-dt;if(this.ct<=0){this.ct=.05;this.compas(M);}}
}
