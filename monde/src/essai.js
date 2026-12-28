import {Monde} from './monde.js';import {Joueur} from './joueur.js';import {LIB} from './fig.js';import {S,load} from './save.js';import {U} from './gfx.js';import * as THREE from 'three';
load();S.d.pw={bond:1,course:1,main:1,onde:1,oubli:1,echo:1};const M=new Monde(document.getElementById('cv'));window.__M=M;window.__U=U;window.__T=THREE;window.__LIB=LIB;M.pris=()=>{};
M.lotsPlus=['essai'];(async()=>{await M.prepare(()=>{});M.P=new Joueur(M,0,40,150,0);M.gfx.auto=false;M.gfx.setQ(2);M.gfx.size(innerWidth,innerHeight);M.pret=true;})().catch(e=>{console.error(e.stack||e);window.__ko=1;});
window.go=(n,inp,dt=1/60)=>{const d={m:0,a:0,x:0,y:0};for(let k=0;k<n;k++)M.maj(dt,{...d,...(typeof inp==='function'?inp(k):inp)});};window.shot=()=>{M.gfx.force2=1;M.gfx.render(.016);};
