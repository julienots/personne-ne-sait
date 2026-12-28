import * as A from './audio.js';
export const $=(s,r=document)=>r.querySelector(s);
export const el=(t,c,h)=>{const e=document.createElement(t);if(c)e.className=c;if(h!==undefined)e.innerHTML=h;return e;};
export const wait=t=>new Promise(r=>setTimeout(r,t));
export const btn=(c,h,f)=>{const b=el('button','bt '+c,h);b.addEventListener('click',()=>{A.unlock();A.sfx(/\bback\b/.test(c)?'ui_back':'ui_tap');A.buzz(8);f&&f(b);});return b;};
