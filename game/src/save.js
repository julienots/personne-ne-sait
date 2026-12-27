const K='pns.save',KB='pns.save.bak',VER=1;
const def=()=>({v:VER,day:0,night:0,done:{},sus:18,tk:0,ec:0,ecl:{},ch:{},pw:{frappe:1,oubli:1,main:1,ombre:1,souffle:1,echo:1},inv:{},items:{},q:{},st:{circuits:0,bras:0,propres:0,tractions:0,cameras:0,oublis:0,ko:0,temoins:0,time:0},act:{},heard:{},tuto:{},ends:{},best:{},intro:false,phase:'night',
  set:{diff:'normal',mus:.8,sfx:.9,voc:1,q:'auto',vib:true,sub:1,left:false,shake:true}});
const merge=(a,b)=>{for(const k in b){if(b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k]&&typeof a[k]==='object')merge(a[k],b[k]);else if(b[k]!==undefined)a[k]=b[k];}return a;};
const read=k=>{try{const o=JSON.parse(localStorage.getItem(k));if(o&&typeof o==='object'&&o.v>=1&&typeof o.night==='number'&&o.set)return o;}catch(e){}return null;};
export const S={d:def(),had:false};
export function load(){const o=read(K)||read(KB);S.had=!!o;S.d=merge(def(),o||{});S.d.v=VER;return S.d;}
export function save(){try{const cur=localStorage.getItem(K);if(cur&&read(K))localStorage.setItem(KB,cur);localStorage.setItem(K,JSON.stringify(S.d));}catch(e){}}
export function reset(){const set=S.d.set;S.d=def();S.d.set=set;save();}
