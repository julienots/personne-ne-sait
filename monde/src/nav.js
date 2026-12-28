// Chemins des habitants : grille à plusieurs étages déduite des collisions, calculée à la demande et mise en cache.
// Les recherches sont étalées sur plusieurs images pour ne jamais bloquer le jeu.
import {clamp} from './u.js';
const C=.75,R=.3,H=1.75,MX=8192;
const D8=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];
export class Nav{
  constructor(ph){this.ph=ph;this.N=new Map();this.file=[];this.cur=null;}
  key(i,j,y){return((i+700)*1500+(j+700))*400+clamp(Math.round((y+48)*1.2),0,399);}
  sol(x,z,y){const o=this.ph.ground(x,z,y,.12,null,.5);return o.y;}
  libre(x,z,y){let ok=true;this.ph.near(x,z,R,c=>{if(!ok||c.porte||c.mobile||c.y1<=y+.5||c.y0>=y+H)return;if(c.t===2){const t=this.ph.top(c,x,z,0);if(t<=y+.55)return;}if(this.ph.top(c,x,z,R)>-1e9)ok=false;});return ok;}
  noeud(i,j,y){const k=this.key(i,j,y);let n=this.N.get(k);if(n)return n;n={i,j,x:i*C,z:j*C,y,k,v:null,g:0,f:0,p:null,s:0};this.N.set(k,n);return n;}
  voisins(n){if(n.v)return n.v;const v=n.v=[];const ok=[0,0,0,0];for(let q=0;q<8;q++){const d=D8[q];if(q>3){const a=d[0]>0?0:1,b=d[1]>0?2:3;if(!ok[a]||!ok[b])continue;}const x=n.x+d[0]*C,z=n.z+d[1]*C,m=this.sol(n.x+d[0]*C*.5,n.z+d[1]*C*.5,n.y);if(Math.abs(m-n.y)>.62)continue;const y=this.sol(x,z,m);if(Math.abs(y-m)>.62||y<-1000)continue;if(y<this.ph.eau-.6&&!this.ph.sans(x,z))continue;if(!this.libre(x,z,y))continue;if(q<4)ok[q]=1;v.push(this.noeud(n.i+d[0],n.j+d[1],y),d[2]*C*(1+Math.abs(y-n.y)*.6));}return v;}
  proche(x,y,z){let b=null,bd=1e9;const i0=Math.round(x/C),j0=Math.round(z/C);for(let r=0;r<4&&!b;r++)for(let i=-r;i<=r;i++)for(let j=-r;j<=r;j++){if(Math.max(Math.abs(i),Math.abs(j))!==r)continue;const X=(i0+i)*C,Z=(j0+j)*C,g=this.sol(X,Z,y+.3);if(Math.abs(g-y)>1.3||!this.libre(X,Z,g))continue;const d=(X-x)**2+(Z-z)**2+(g-y)**2*2;if(d<bd){bd=d;b=[i0+i,j0+j,g];}}return b?this.noeud(...b):null;}
  /** demande un chemin ; cb(points|null) */
  va(a,b,cb,max=14000){const q={a:{x:a.x,y:a.y,z:a.z},b:{x:b.x,y:b.y,z:b.z},cb,max,mort:false};this.file.push(q);return q;}
  maj(ms=1.7){if(!this.cur&&!this.file.length)return;const T0=performance.now();let t=1e9,tour=0;while((++tour&15)||performance.now()-T0<ms){if(!this.cur){let q;do{q=this.file.shift();}while(q&&q.mort);if(!q)return;const s=this.proche(q.a.x,q.a.y,q.a.z),e=this.proche(q.b.x,q.b.y,q.b.z);t-=40;if(!s||!e){q.cb(null);continue;}this.sr=(this.sr||0)+1;this.cur=q;q.e=e;q.n=0;s.g=0;s.p=null;s.s=this.sr;s.c=0;this.tas=[];s.f=this.h(s,e);this.push(s);q.best=s;}
      const q=this.cur;if(q.mort){this.cur=null;continue;}const n=this.pop();if(!n||q.n>q.max){this.cur=null;q.cb(n?this.lisse(q.best,q):null,false);continue;}if(n.c===this.sr)continue;n.c=this.sr;q.n++;t--;if(n===q.e){this.cur=null;q.cb(this.lisse(n,q),true);continue;}if(this.h(n,q.e)<this.h(q.best,q.e))q.best=n;
      const v=this.voisins(n);if(!n.fait){n.fait=1;t-=3;}for(let i=0;i<v.length;i+=2){const m=v[i];if(m.c===this.sr)continue;const g=n.g+v[i+1];if(m.s!==this.sr||g<m.g){m.s=this.sr;m.g=g;m.p=n;m.f=g+this.h(m,q.e)*1.25;this.push(m);}}}}
  h(a,b){const x=Math.abs(a.x-b.x),z=Math.abs(a.z-b.z);return Math.max(x,z)+.414*Math.min(x,z)+Math.abs(a.y-b.y)*1.6;}
  push(n){const T=this.tas;let i=T.length;T.push({n,f:n.f});const e=T[i];while(i>0){const p=(i-1)>>1;if(T[p].f<=e.f)break;T[i]=T[p];i=p;}T[i]=e;}
  pop(){const T=this.tas;if(!T.length)return null;const r=T[0],e=T.pop();if(T.length){let i=0;for(;;){let c=i*2+1;if(c>=T.length)break;if(c+1<T.length&&T[c+1].f<T[c].f)c++;if(T[c].f>=e.f)break;T[i]=T[c];i=c;}T[i]=e;}return r.n;}
  droit(a,b){const dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz);if(l>14)return false;const n=Math.ceil(l/.4);let y=a.y;for(let k=1;k<=n;k++){const x=a.x+dx*k/n,z=a.z+dz*k/n,g=this.sol(x,z,y);if(Math.abs(g-y)>.5||!this.libre(x,z,g))return false;y=g;}return Math.abs(y-b.y)<.6;}
  lisse(n,q){const P=[];for(;n;n=n.p)P.push({x:n.x,y:n.y,z:n.z});P.reverse();const O=[P[0]];let i=0;while(i<P.length-1){let j=Math.min(P.length-1,i+16);while(j>i+1&&!this.droit(P[i],P[j]))j=j-i>6?j-3:j-1;O.push(P[j]);i=j;}if(O.length>1)O.shift();return O;}
}
