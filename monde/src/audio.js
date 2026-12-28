import {S} from './save.js';
const B='assets/audio/';let ctx,M={},V={},gM,gS,gV,gA,duckN;const buf=new Map(),pend=new Map();
export const A={ready:false,muted:false,cur:null,loops:new Map(),layers:null,mix:[1,0,0],slow:0};
const AL={tk_grab:'main_grab',tk_loop:'main_hold',tk_throw:'main_throw',onde:'shockwave',echo:'echo_ping',drone_break:'camera_break',metal_hit:'metal_clang',taser_charge:'taser',shard:'s_shard',shard_hum:'souffle_loop',cell_door:'door_metal_slam',door_slide:'door_open',cell_bend:'metal_clang',jeep_crash:'crash',jeep_loop:'jeep_drive',jeep_door:'door_close',crate_hit:'crate_break',explosion:'eye_blast',s_quest:'s_success',pa_chime:'bell',s_power:'relay_down',glass_crack:'glass_break',alert_lost:'heat_lost',alarm_hit:'s_alert',baton_hit:'punch_hit',punch_light:'punch_hit',whoosh:'punch_swing',shield_hit:'metal_clang',fosse_bell:'bell',tuning_fork:'tracker_detect',drone_loop:'drone_hum',eye_hum:'relay_hum',chest:'crate_break',m_pit:'m_boss1',m_boss_eye:'m_boss3',m_poursuite_1:'m_poursuite',m_poursuite_2:'m_poursuite'};
const vrai=n=>M[n]?n:AL[n]&&M[AL[n]]?AL[n]:n;
export const manque=()=>Object.keys(AL).filter(k=>!M[vrai(k)]);
const file=n=>{const m=M[n];if(!m)return null;const v=m.variants;if(v&&v.length){const p=v[(Math.random()*v.length)|0];return typeof p==='string'?p:p.file;}return m.file;};
async function get(f,sr){if(buf.has(f))return buf.get(f);if(pend.has(f))return pend.get(f);const p=(async()=>{try{const r=await fetch(B+f);const a=await r.arrayBuffer();const c=sr?new OfflineAudioContext(2,1,sr):ctx;const b=await c.decodeAudioData(a);buf.set(f,b);return b;}catch(e){return null;}finally{pend.delete(f);}})();pend.set(f,p);return p;}
export async function init(){try{const r=await fetch(B+'audio.json');const j=await r.json();V=j.voices||{};M=j.sounds||j;}catch(e){M={};}
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;ctx=new AC({latencyHint:'interactive'});A.ctx=ctx;
  const c=ctx.createDynamicsCompressor();c.threshold.value=-10;c.ratio.value=5;c.connect(ctx.destination);A.out=c;
  duckN=ctx.createGain();duckN.connect(c);gM=ctx.createGain();gM.connect(duckN);A.lp=ctx.createBiquadFilter();A.lp.type='lowpass';A.lp.frequency.value=20000;A.lp.connect(c);gS=ctx.createGain();gS.connect(A.lp);gA=ctx.createGain();gA.connect(A.lp);gV=ctx.createGain();gV.connect(c);vols();A.ready=true;}
export function vols(){if(!ctx)return;const s=S.d.set,m=A.muted?0:1;gM.gain.value=s.mus*1.7*m;gA.gain.value=s.sfx*1.1*m;gS.gain.value=s.sfx*m;gV.gain.value=s.voc*1.15*m;}
export function unlock(){if(ctx&&ctx.state!=='running'&&!A.hold)ctx.resume().catch(()=>{});}
export function pause(p){A.hold=p;if(!ctx)return;if(p)ctx.suspend().catch(()=>{});else ctx.resume().catch(()=>{});}
export function preload(f){const L=[];for(const n in M){if(/^(m_|a_)/.test(n)||n==='voices')continue;const m=M[n];const v=m.variants&&m.variants.length?m.variants.map(p=>p.file||p):[m.file];L.push(...v);}
  let k=0;const go=async()=>{while(k<L.length){const x=L[k++];if(x)await get(x);f&&f(k/L.length);}};return Promise.all([go(),go(),go(),go()]);}
let P={x:0,z:0};export const ear=(x,z,yaw=0,y=0)=>{P.x=x;P.z=z;P.yaw=yaw;P.y=y;};
function pos(o,g){let v=1,pan=0;if(o.x!==undefined){const dx=o.x-P.x,dz=o.z-P.z,d=Math.hypot(dx,dz,o.y!==undefined?(o.y-P.y)*1.3:0),R=o.r||18;v=Math.max(0,1-d/R);v*=v;pan=Math.max(-.8,Math.min(.8,(dx*Math.cos(P.yaw||0)-dz*Math.sin(P.yaw||0))/12));}g.pan.pan.value=pan;return v;}
const node=dst=>{const g=ctx.createGain(),pan=ctx.createStereoPanner?ctx.createStereoPanner():{pan:{value:0},connect(){}};if(ctx.createStereoPanner){g.connect(pan);pan.connect(dst);}else g.connect(dst);return{g,pan};};
export const absents=new Set();
export function sfx(n,o={}){n=vrai(n);if(A.ready&&!M[n])absents.add(n);if(!A.ready||A.muted||ctx.state!=='running')return;const f=file(n);if(!f)return;const b=buf.get(f);if(!b){get(f);return;}const k=node(gS),v=pos(o,k)*(o.v??1)*(M[n].gain??1);if(v<.004)return;const s=ctx.createBufferSource();s.buffer=b;s.playbackRate.value=(o.p||1)*(o.var===0?1:.96+Math.random()*.08);s.connect(k.g);k.g.gain.value=v;s.start();return s;}
export async function loop(id,n,o={}){if(!A.ready)return;n=vrai(n);if(!M[n])absents.add(n);const e=A.loops.get(id);if(e){e.o=o;if(e.k&&ctx.currentTime-(e.lt||0)>.05){e.lt=ctx.currentTime;if(o.p)e.s.playbackRate.setTargetAtTime(o.p,ctx.currentTime,.1);e.k.g.gain.setTargetAtTime(pos(o,e.k)*(o.v??1)*(M[n]?.gain??1),ctx.currentTime,.12);}return;}
  const E={o,n};A.loops.set(id,E);const f=file(n);if(!f)return;const b=await get(f);if(!b||A.loops.get(id)!==E)return;const k=node(o.amb?gA:gS),s=ctx.createBufferSource();s.buffer=b;s.loop=true;s.connect(k.g);k.g.gain.value=0;k.g.gain.setTargetAtTime(pos(E.o,k)*(E.o.v??1)*(M[n].gain??1),ctx.currentTime,o.fade||.2);s.start(0,Math.random()*b.duration);E.k=k;E.s=s;}
export function stop(id,t=.25){const e=A.loops.get(id);if(!e)return;A.loops.delete(id);if(e.s){e.k.g.gain.setTargetAtTime(0,ctx.currentTime,t/3);e.s.stop(ctx.currentTime+t*1.6);}}
export function stopAll(){for(const k of[...A.loops.keys()])stop(k,.5);}
function kill(m,t){m.forEach(l=>{l.g.gain.setTargetAtTime(0,ctx.currentTime,t/3);l.s.stop(ctx.currentTime+t*1.7);});}
export async function music(n,t=1.4){if(!A.ready)return;n=n&&vrai(n);if(A.cur===n)return;A.cur=n;if(A.mus){kill(A.mus,t);A.mus=null;A.layers=null;}if(!n)return;
  const names=n==='night'?['m_night_calm','m_night_suspect','m_night_alert']:[n];const bs=await Promise.all(names.map(x=>M[x]?get(M[x].file,32000):null));
  for(const f of[...buf.keys()])if(/m_/.test(f)&&!names.some(x=>M[x]&&M[x].file===f))buf.delete(f);
  {const on=new Set([...A.loops.values()].map(e=>e.n));for(const f of[...buf.keys()])if(f.startsWith('a_')&&![...on].some(k=>M[k]&&M[k].file===f))buf.delete(f);}
  if(A.cur!==n||bs.some(b=>!b))return;const T=ctx.currentTime+.06;A.mus=bs.map((b,i)=>{const s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=b;s.loop=n!=='m_end';s.connect(g);g.connect(gM);g.gain.value=0;g.gain.setTargetAtTime((n==='night'?A.mix[i]:1)*(M[names[i]].gain??1),T,t/2.5);s.start(T);return{s,g,k:M[names[i]].gain??1};});if(n==='night')A.layers=A.mus;}
export function mix(a,b,c){A.mix=[a,b,c];if(A.layers)A.layers.forEach((l,i)=>l.g.gain.setTargetAtTime(A.mix[i]*l.k,ctx.currentTime,.7));}
export function duck(v){if(ctx)duckN.gain.setTargetAtTime(v,ctx.currentTime,.18);}
export function slow(k){if(ctx)A.lp.frequency.setTargetAtTime(k?700:20000,ctx.currentTime,.12);}
let vs=null;
export async function voice(id,o={}){if(!A.ready)return 0;const e=V[id];if(!e)return 0;const b=await get(e.file||('v/'+id+'.ogg'));if(!b)return 0;if(o.main){hush();}const k=node(gV),s=ctx.createBufferSource();s.buffer=b;s.connect(k.g);k.g.gain.value=pos({...o,r:o.r||16},k)*(o.v??1);s.start();if(o.main){vs=s;duck(.42);}{const f=[...buf.keys()].filter(x=>x.startsWith('v/'));while(f.length>18)buf.delete(f.shift());}return b.duration;}
export function hush(){if(vs){try{vs.stop();}catch(e){}vs=null;duck(1);}}
export const vdur=id=>V[id]?.dur||0;
export function buzz(p){if(S.d.set.vib)try{if(window.Natif){Natif.vibre(Array.isArray(p)?p.reduce((a,b)=>a+b,0):p);return;}if(navigator.vibrate)navigator.vibrate(p);}catch(e){}}
