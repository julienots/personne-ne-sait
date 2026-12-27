// Niveau chargé : géométrie précalculée, collisions, lignes de vue, navigation, lumière
import * as THREE from 'three';
import {structMat,propMat} from './gfx.js';
const b64=s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;};
export function splitBuf(buf,o,n,stride,ext){ // tampon entrelacé -> attributs séparés
  const d=new DataView(buf,o,n*stride),p=new Int16Array(n*4),q=new Int8Array(n*4),c=new Uint8Array(n*4),u=new Int16Array(n*2),e=ext==='s'?new Uint16Array(n*2):ext==='p'?new Uint8Array(n*4):null;
  for(let i=0,k=0;i<n;i++,k+=stride){for(let j=0;j<4;j++){p[i*4+j]=d.getInt16(k+j*2,true);q[i*4+j]=d.getInt8(k+8+j);c[i*4+j]=d.getUint8(k+12+j);}u[i*2]=d.getInt16(k+16,true);u[i*2+1]=d.getInt16(k+18,true);
    if(ext==='s'){e[i*2]=d.getUint16(k+20,true);e[i*2+1]=d.getUint16(k+22,true);}else if(ext==='p')for(let j=0;j<4;j++)e[i*4+j]=d.getUint8(k+20+j);}
  const A={position:new THREE.BufferAttribute(p,4),normal:new THREE.BufferAttribute(q,4,true),color:new THREE.BufferAttribute(c,4,true),uv:new THREE.BufferAttribute(u,2)};
  if(ext==='s')A.uv1=new THREE.BufferAttribute(e,2,true);if(ext==='p')A.light=new THREE.BufferAttribute(e,4,true);return A;
}
export class World{
  constructor(J,buf,lm){
    this.J=J;this.group=new THREE.Group();this.geos=[];this.lm=lm;const s=1/J.scale;this.mats=[structMat(lm),propMat()];this.mats.forEach(m=>m.uniforms.uS.value=s);
    [J.struct,J.props].forEach((S,k)=>{const A=splitBuf(buf,S.v,S.n,S.stride,k?'p':'s'),ix=new THREE.BufferAttribute(new Uint32Array(buf.slice(S.i,S.i+S.ni*4)),1);
      if(k){const I=ix.array,Y=A.position.array,a=2.7*J.scale,b=2.88*J.scale,f=q=>{const y=Y[I[q]*4+1];return y>a&&y<b;};for(let q=0;q<I.length;q+=3)if(f(q)&&f(q+1)&&f(q+2))I[q+1]=I[q+2]=I[q];}// néons de plafond : invisibles vus de dessus
      for(const c of S.chunks){const g=new THREE.BufferGeometry();for(const a in A)g.setAttribute(a,A[a]);g.setIndex(ix);g.setDrawRange(c[0],c[1]);g.boundingSphere=new THREE.Sphere(new THREE.Vector3(c[2],c[3],c[4]),c[5]+.1);
        const m=new THREE.Mesh(g,this.mats[k]);m.matrixAutoUpdate=false;this.group.add(m);this.geos.push(g);}});
    const G=J.grid;this.gd=b64(G.d);this.g=G;const N=J.nav;this.nb=b64(N.d);this.n=N;this.nw=N.w;this.nh=N.h;this.block=new Uint8Array(N.w*N.h);
    this.cs=1.5;this.bx=J.bounds[0]-2;this.bz=J.bounds[1]-2;this.cw=Math.ceil((J.bounds[2]-this.bx+2)/this.cs)+1;this.ch=Math.ceil((J.bounds[3]-this.bz+2)/this.cs)+1;
    this.S=[];this.cells=Array.from({length:this.cw*this.ch},()=>[]);for(let i=0;i<J.segs.length;i+=5)this.addSeg(J.segs[i],J.segs[i+1],J.segs[i+2],J.segs[i+3],J.segs[i+4]);
    this.circles=[];this._tag=0;this.lights=J.lights;
    this.gs=new Float32Array(N.w*N.h);this.from=new Int32Array(N.w*N.h);this.st=new Uint32Array(N.w*N.h);this.run=0;
  }
  dispose(){this.geos.forEach(g=>g.dispose());this.mats.forEach(m=>m.dispose());this.lm.dispose();this.lm.image?.close?.();}
  // type 0 mur, 1 haut, 2 bas, 3 bloque le passage seulement (barreaux), 4 bloque la vue seulement (draps)
  addSeg(x1,z1,x2,z2,t,o){const s={x1,z1,x2,z2,t,on:true,o,tag:0};this.S.push(s);const n=Math.ceil(Math.hypot(x2-x1,z2-z1)/.5)+1;let last=-1;for(let i=0;i<=n;i++){const c=this.cell(x1+(x2-x1)*i/n,z1+(z2-z1)*i/n);if(c>=0&&c!==last&&!this.cells[c].includes(s))this.cells[c].push(s);last=c;}return s;}
  cell(x,z){const i=Math.floor((x-this.bx)/this.cs),j=Math.floor((z-this.bz)/this.cs);return i<0||j<0||i>=this.cw||j>=this.ch?-1:j*this.cw+i;}
  move(p,r,skip){ // repousse un cercle hors des murs
    for(let it=0;it<3;it++){let hit=false;const T=++this._tag;
      for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){const c=this.cell(p.x+a*this.cs*.6,p.z+b*this.cs*.6);if(c<0)continue;for(const s of this.cells[c]){if(!s.on||s.t===4||s.tag===T)continue;s.tag=T;
        const dx=s.x2-s.x1,dz=s.z2-s.z1,l=dx*dx+dz*dz;let t=l?((p.x-s.x1)*dx+(p.z-s.z1)*dz)/l:0;t=t<0?0:t>1?1:t;const ex=p.x-s.x1-dx*t,ez=p.z-s.z1-dz*t,d=ex*ex+ez*ez;if(d<r*r){const q=Math.sqrt(d)||1e-4;p.x+=ex/q*(r-q);p.z+=ez/q*(r-q);hit=true;p.wall=s;}}}
      for(const c of this.circles){if(c===skip||c.off)continue;const ex=p.x-c.x,ez=p.z-c.z,d=Math.hypot(ex,ez)||1e-4,m=r+c.r;if(d<m){p.x+=ex/d*(m-d);p.z+=ez/d*(m-d);hit=true;}}
      if(!hit)break;}
    return p;}
  ray(x0,z0,x1,z1,low){let best=1;const dx=x1-x0,dz=z1-z0,L=Math.hypot(dx,dz),n=Math.ceil(L/(this.cs*.5))+1,T=++this._tag;let last=-1;
    for(let i=0;i<=n;i++){const t0=i/n;if(t0>best+.2)break;const c=this.cell(x0+dx*t0,z0+dz*t0);if(c<0||c===last)continue;last=c;for(const s of this.cells[c]){if(s.tag===T||!s.on||s.t===3||(s.t===2&&!low))continue;s.tag=T;
      const ex=s.x2-s.x1,ez=s.z2-s.z1,d=dx*ez-dz*ex;if(Math.abs(d)<1e-9)continue;const fx=s.x1-x0,fz=s.z1-z0,t=(fx*ez-fz*ex)/d,u=(fx*dz-fz*dx)/d;if(t>=0&&t<best&&u>=-.001&&u<=1.001){best=t;this.hit=s;}}}
    return best;}
  los(ax,az,bx,bz,low){return this.ray(ax,az,bx,bz,low)>=1;}
  // passage physique dégagé (murs + barreaux) ; pass : fonction disant si un segment est franchissable
  clear(x0,z0,x1,z1,pass){const dx=x1-x0,dz=z1-z0;let best=1;const L=Math.hypot(dx,dz),n=Math.ceil(L/.5)+1,T=++this._tag;for(let i=0;i<=n;i++){const c=this.cell(x0+dx*i/n,z0+dz*i/n);if(c<0)continue;for(const s of this.cells[c]){if(s.tag===T||!s.on||s.t===4||(pass&&pass(s)))continue;s.tag=T;const ex=s.x2-s.x1,ez=s.z2-s.z1,d=dx*ez-dz*ex;if(Math.abs(d)<1e-9)continue;const fx=s.x1-x0,fz=s.z1-z0,t=(fx*ez-fz*ex)/d,u=(fx*dz-fz*dx)/d;if(t>=0&&t<best&&u>=0&&u<=1)best=t;}}return best;}
  light(x,z,o){const G=this.g,fx=Math.max(0,Math.min(G.w-1.001,(x-G.x)/G.s)),fz=Math.max(0,Math.min(G.h-1.001,(G.z-z)/G.s)),i=fx|0,j=fz|0,a=fx-i,b=fz-j,D=this.gd;for(let k=0;k<3;k++){const q=(u,v)=>{const t=D[(v*G.w+u)*3+k]/255;return t*t*4;};o[k]=(q(i,j)*(1-a)+q(i+1,j)*a)*(1-b)+(q(i,j+1)*(1-a)+q(i+1,j+1)*a)*b;}return o;}
  key(x,z,o){let b=0,B=null;for(const l of this.lights){const d=(l[0]-x)**2+(l[2]-z)**2+l[1]**2,w=l[3]/(d+1);if(w>b){b=w;B=l;}}if(B)o.set(B[0]-x,Math.max(1.2,B[1]-.6),B[2]-z).normalize();else o.set(-.3,.9,.4).normalize();return o;}
  // navigation
  ni(x,z){const N=this.n,i=Math.round((x-N.x)/N.s),j=Math.round((N.z-z)/N.s);return i<0||j<0||i>=N.w||j>=N.h?-1:j*N.w+i;}
  bit(k){return k>=0&&(this.nb[k>>3]>>(7-(k&7))&1)===1;}
  free(x,z){const k=this.ni(x,z);return k>=0&&this.bit(k);}
  open(k){return this.bit(k)&&!this.block[k];}
  near(x,z,R=10){const k=this.ni(x,z),w=this.nw;if(k>=0&&this.open(k))return k;const i0=k<0?0:k%w,j0=k<0?0:(k/w)|0;let b=-1,bd=1e9;for(let r=1;r<=R&&b<0;r++)for(let a=-r;a<=r;a++)for(let c=-r;c<=r;c++){if(Math.max(Math.abs(a),Math.abs(c))!==r)continue;const i=i0+a,j=j0+c;if(i<0||j<0||i>=w||j>=this.nh)continue;const q=j*w+i;if(this.open(q)&&a*a+c*c<bd){bd=a*a+c*c;b=q;}}return b;}
  pos(k){const N=this.n;return[N.x+(k%N.w)*N.s,N.z-((k/N.w)|0)*N.s];}
  path(x0,z0,x1,z1){const a=this.near(x0,z0),b=this.near(x1,z1);if(a<0||b<0)return null;if(a===b)return[[x1,z1]];const w=this.nw,run=++this.run,H=[],F=[],bi=b%w,bj=(b/w)|0;
    const h=k=>{const dx=Math.abs(k%w-bi),dz=Math.abs(((k/w)|0)-bj);return(dx+dz)-.586*Math.min(dx,dz);};
    const push=(k,f)=>{let i=H.length;H.push(k);F.push(f);while(i){const p=(i-1)>>1;if(F[p]<=f)break;H[i]=H[p];F[i]=F[p];i=p;}H[i]=k;F[i]=f;};
    const pop=()=>{const r=H[0],k=H.pop(),f=F.pop();if(H.length){let i=0;for(;;){let c=2*i+1;if(c>=H.length)break;if(c+1<H.length&&F[c+1]<F[c])c++;if(F[c]>=f)break;H[i]=H[c];F[i]=F[c];i=c;}H[i]=k;F[i]=f;}return r;};
    this.gs[a]=0;this.st[a]=run;this.from[a]=-1;push(a,h(a));let it=0,ok=false;
    while(H.length&&it++<60000){const k=pop();if(k===b){ok=true;break;}const g=this.gs[k];for(let q=0;q<8;q++){const dx=[1,-1,0,0,1,1,-1,-1][q],dz=[0,0,1,-1,1,-1,1,-1][q],i=k%w+dx;if(i<0||i>=w)continue;const m=k+dx+dz*w;if(m<0||m>=w*this.nh||!this.open(m))continue;if(q>3&&(!this.open(k+dx)||!this.open(k+dz*w)))continue;const c=g+(q>3?1.414:1);if(this.st[m]===run&&this.gs[m]<=c+.01)continue;this.st[m]=run;this.gs[m]=c;this.from[m]=k;push(m,c+h(m)*1.001);}}
    if(!ok)return null;const P=[];for(let k=b;k>=0;k=this.from[k])P.push(k);P.reverse();
    // lissage
    const O=[];let i=0;while(i<P.length-1){let j=Math.min(P.length-1,i+40);while(j>i+1&&!this.line(P[i],P[j]))j--;O.push(this.pos(P[j]));i=j;}
    if(this.open(this.ni(x1,z1)))O[O.length-1]=[x1,z1];return O;}
  line(a,b){const w=this.nw,x0=a%w,y0=(a/w)|0,x1=b%w,y1=(b/w)|0,n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0))*2;for(let i=1;i<n;i++){const x=x0+(x1-x0)*i/n,y=y0+(y1-y0)*i/n;if(!this.open(Math.round(y)*w+Math.round(x)))return false;}return true;}
  blockSeg(x1,z1,x2,z2,v,r=.3){const n=Math.ceil(Math.hypot(x2-x1,z2-z1)/.12);for(let i=0;i<=n;i++)for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){const k=this.ni(x1+(x2-x1)*i/n+a*r*.8,z1+(z2-z1)*i/n+b*r*.8);if(k>=0)this.block[k]=v;}}
}
