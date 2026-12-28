const K='pns2.save',KB='pns2.save.bak',VER=2;
const def=()=>({v:VER,j:1,h:21.6,pos:null,cap:false,sus:12,tk:0,ec:0,ecl:{},pw:{bond:1,course:1,main:1,onde:1,oubli:1,echo:1},rel:{},carn:{},q:{},crs:{},rep:{},obj:{},heard:{},tuto:{},vu:{},ends:{},achats:{},trq:{},voss:false,oeil:false,bris:{},mir:null,intro:false,
  st:{temps:0,dist:0,haut:0,bonds:0,ko:0,oublis:0,pris:0,jeeps:0,cameras:0,bras:0,tractions:0,circuits:0,fosse:0,vol:0},
  set:{diff:'normal',mus:.8,sfx:.9,voc:1,q:'auto',vib:true,sub:1,left:false,shake:true,sens:1,inv:false,comp:true}});
const merge=(a,b)=>{for(const k in b){if(k==='__proto__')continue;if(b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k]&&typeof a[k]==='object')merge(a[k],b[k]);else if(b[k]!==undefined)a[k]=b[k];}return a;};
const read=k=>{try{const o=JSON.parse(localStorage.getItem(k));if(o&&typeof o==='object'&&o.v>=1&&typeof o.h==='number'&&o.set&&o.pw)return o;}catch(e){}return null;};
export const S={d:def(),had:false};
export function load(){const o=read(K)||read(KB);S.had=!!(o&&o.intro);S.d=merge(def(),o||{});S.d.v=VER;return S.d;}
export function save(){try{const cur=localStorage.getItem(K);if(cur&&read(K))localStorage.setItem(KB,cur);localStorage.setItem(K,JSON.stringify(S.d));}catch(e){}}
export function reset(){const set=S.d.set,ends=S.d.ends;S.d=def();S.d.set=set;S.d.ends=ends;save();}
