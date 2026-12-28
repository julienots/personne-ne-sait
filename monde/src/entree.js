// Commandes : pouce gauche, glissé caméra à droite (y compris en partant d'un bouton), boutons, clavier et souris
import {$} from './dom.js';
import * as A from './audio.js';
import {clamp} from './u.js';
export class Entree{
  constructor(hud){this.hud=hud;this.x=0;this.y=0;this.K={};this.o={m:0,a:0,x:0,y:0,course:false,saut:false,sautT:false,sautD:0,esq:false,bas:false,frappe:false};this.ed={};this.ten={};this.dx=this.dy=0;this.crs=false;this.cv=[];this.kb();}
  bouton(b,k,o={}){let id=null,px,py;b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();A.unlock();if(id!==null)return;id=e.pointerId;px=e.clientX;py=e.clientY;try{b.setPointerCapture(id);}catch(_){}b.classList.add('dn');this.ten[k]=performance.now();this.ed[k]=1;o.dn?.();});
    b.addEventListener('pointermove',e=>{if(e.pointerId!==id)return;this.dx+=e.clientX-px;this.dy+=e.clientY-py;px=e.clientX;py=e.clientY;});
    const u=e=>{if(e.pointerId!==id)return;id=null;b.classList.remove('dn');this.ten[k]=0;o.up?.();};b.addEventListener('pointerup',u);b.addEventListener('pointercancel',u);b.addEventListener('lostpointercapture',u);b._rel=()=>{id=null;b.classList.remove('dn');this.ten[k]=0;};this.cv.push(b);}
  camera(p){const T=new Map();p.addEventListener('pointerdown',e=>{e.preventDefault();A.unlock();T.set(e.pointerId,[e.clientX,e.clientY]);try{p.setPointerCapture(e.pointerId);}catch(_){}});p.addEventListener('pointermove',e=>{const q=T.get(e.pointerId);if(!q)return;this.dx+=e.clientX-q[0];this.dy+=e.clientY-q[1];q[0]=e.clientX;q[1]=e.clientY;});const u=e=>T.delete(e.pointerId);p.addEventListener('pointerup',u);p.addEventListener('pointercancel',u);this.relCam=()=>T.clear();}
  pouce(p,j){const k=$('i',j);let id=null,ox,oy;const R=()=>j.offsetWidth*.5;const rest=()=>{j.classList.remove('on','bl');j.style.left='';j.style.top='';k.style.transform='';};this.repos=rest;rest();
    const mv=e=>{if(e.pointerId!==id)return;let x=e.clientX-ox,y=e.clientY-oy;const r=R()*.8,d=Math.hypot(x,y);if(d>r){if(d>r*1.25){ox+=(x/d)*(d-r*1.25);oy+=(y/d)*(d-r*1.25);j.style.left=ox+'px';j.style.top=oy+'px';}x*=r/d;y*=r/d;}k.style.transform=`translate(${x}px,${y}px)`;this.x=x/r;this.y=y/r;};
    p.addEventListener('pointerdown',e=>{if(id!==null)return;e.preventDefault();A.unlock();id=e.pointerId;try{p.setPointerCapture(id);}catch(_){}const r=R();ox=Math.max(r*.9,e.clientX);oy=clamp(e.clientY,r*.9,innerHeight-r*.8);j.style.left=ox+'px';j.style.top=oy+'px';j.classList.add('on');mv(e);});
    p.addEventListener('pointermove',mv);const up=e=>{if(e.pointerId!==id)return;id=null;this.x=this.y=0;rest();};p.addEventListener('pointerup',up);p.addEventListener('pointercancel',up);this.relPad=()=>{id=null;this.x=this.y=0;rest();};}
  kb(){const K=this.K,ED={Space:'saut',KeyJ:'frappe',KeyK:'esq',KeyC:'bas',KeyE:'act',Enter:'act',KeyH:'cap',Digit1:'main',Digit2:'onde',Digit3:'oubli',Digit4:'echo'};addEventListener('keydown',e=>{if(e.repeat)return;K[e.code]=1;const k=ED[e.code];if(k){this.ed[k]=1;this.ten[k]=performance.now();}if(e.code==='Escape')this.hud.app.back();if(e.code==='KeyM')this.hud.app.ouvreCarte?.();});addEventListener('keyup',e=>{K[e.code]=0;const k=ED[e.code];if(k)this.ten[k]=0;});addEventListener('blur',()=>this.lache());
    const cv=$('#cv');cv.addEventListener('mousedown',()=>{if(this.hud.app.joue&&matchMedia('(pointer:fine)').matches)cv.requestPointerLock?.();});document.addEventListener('mousemove',e=>{if(document.pointerLockElement===cv){this.dx+=e.movementX*.6;this.dy+=e.movementY*.6;}});}
  lache(){this.relPad?.();this.relCam?.();for(const b of this.cv)b._rel?.();for(const k in this.K)this.K[k]=0;this.ten={};this.ed={};this.crs=false;this.dx=this.dy=0;}
  /** une image : regroupe tout dans l'objet d'entrée, angle selon la caméra */
  lis(yaw){const K=this.K,o=this.o;let x=(K.ArrowRight||K.KeyD?1:0)-(K.ArrowLeft||K.KeyA||K.KeyQ?1:0),y=(K.ArrowDown||K.KeyS?1:0)-(K.ArrowUp||K.KeyW||K.KeyZ?1:0);const cl=x||y;if(!cl){x=this.x;y=this.y;}const m=Math.min(1,Math.hypot(x,y));o.x=x;o.y=-y;o.m=m<.12?0:m;
    // x écran -> droite caméra, -y écran -> avant caméra
    const wx=x*Math.cos(yaw)+y*Math.sin(yaw),wz=-x*Math.sin(yaw)+y*Math.cos(yaw);if(m>.05)o.a=Math.atan2(wx,wz);
    if(this.ed.course)this.crs=!this.crs;if(o.m<.3){this.lc=(this.lc||0)+1;if(this.lc>14&&!this.ten.course)this.crs=false;}else this.lc=0;o.course=this.crs||!!K.ShiftLeft||!!(this.ten.course&&performance.now()-this.ten.course>260);
    o.saut=!!this.ed.saut;o.sautT=!!this.ten.saut;o.sautD=o.sautT?(performance.now()-this.ten.saut)/1000:0;for(const k of['esq','bas','frappe','act','cap','main','onde','oubli','echo','lib'])o[k]=!!this.ed[k];o.ten=this.ten;this.ed={};o.dx=this.dx;o.dy=this.dy;this.dx=this.dy=0;return o;}
}
