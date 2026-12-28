// Collisions du monde : relief + boîtes tournées, cylindres et rampes, rangés dans une grille. Aucun moteur externe.
import {clamp} from './u.js';
const CS=4,KEY=(i,j)=>(i+4096)*8192+(j+4096);
export const VOIR=1,CAM=2,LISSE=4; // drapeaux : on voit au travers, la caméra ignore, pas d'escalade
export const STEP=.48;
export class Phys{
  constructor(){this.C=[];this.g=new Map();this.tag=0;this.T=null;this.trou=new Set();this.rIn=0;this.eau=-999;this.o={y:0,n:[0,1,0],c:null,t:0};this.mv={hit:0,nx:0,nz:0,c:null};}
  // ----- relief
  terrain(J,H){this.T={n:J.n,s:J.pas,x0:J.x0,z0:J.z0,H};this.eau=J.eau;for(const[i,j]of J.trous||[])this.trou.add(j*J.n+i);}
  terr(x,z){const T=this.T;if(!T)return-1e4;let u=(x-T.x0)/T.s,v=(z-T.z0)/T.s;const m=T.n-1.001;u=u<0?0:u>m?m:u;v=v<0?0:v>m?m:v;const i=u|0,j=v|0;u-=i;v-=j;const k=j*T.n+i,H=T.H;const a=H[k],b=H[k+1],c=H[k+T.n],d=H[k+T.n+1];return u+v<=1?a+(b-a)*u+(c-a)*v:d+(c-d)*(1-u)+(b-d)*(1-v);}
  norm(x,z,o){const e=1.1,a=this.terr(x-e,z)-this.terr(x+e,z),b=this.terr(x,z-e)-this.terr(x,z+e),l=Math.hypot(a,2*e,b);o[0]=a/l;o[1]=2*e/l;o[2]=b/l;return o;}
  // pas de relief dans l'enceinte ni au-dessus d'un débouché de tunnel
  sans(x,z){if(x*x+z*z<this.rIn*this.rIn)return true;if(!this.trou.size)return false;const T=this.T,i=Math.floor((x-T.x0)/T.s),j=Math.floor((z-T.z0)/T.s);return this.trou.has(j*T.n+i);}
  // ----- volumes
  add(t,x,z,hx,hz,y0,y1,yaw=0,fl=0){const a=yaw*Math.PI/180,c={t,x,z,hx,hz,y0,y1,c:Math.cos(a),s:Math.sin(a),fl,tag:0,on:true};const r=t===1?hx:0,ex=r||Math.abs(c.c)*hx+Math.abs(c.s)*hz,ez=r||Math.abs(c.s)*hx+Math.abs(c.c)*hz;c.R=t===1?hx:Math.hypot(hx,hz);c.b=[x-ex,z-ez,x+ex,z+ez];this.C.push(c);this.ins(c);return c;}
  ins(c){const b=c.b;for(let i=Math.floor(b[0]/CS);i<=Math.floor(b[2]/CS);i++)for(let j=Math.floor(b[1]/CS);j<=Math.floor(b[3]/CS);j++){const k=KEY(i,j);let L=this.g.get(k);if(!L)this.g.set(k,L=[]);L.push(c);}}
  del(c){c.on=false;const b=c.b;for(let i=Math.floor(b[0]/CS);i<=Math.floor(b[2]/CS);i++)for(let j=Math.floor(b[1]/CS);j<=Math.floor(b[3]/CS);j++){const L=this.g.get(KEY(i,j));if(L){const q=L.indexOf(c);if(q>=0)L.splice(q,1);}}}
  pack(col){for(const b of col.box)this.add(0,b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7]);for(const b of col.cyl)this.add(1,b[0],b[1],b[2],b[2],b[3],b[4],0,b[5]);for(const b of col.ramp)this.add(2,b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7]);}
  near(x,z,r,f){const T=++this.tag,g=this.g;for(let i=Math.floor((x-r)/CS);i<=Math.floor((x+r)/CS);i++)for(let j=Math.floor((z-r)/CS);j<=Math.floor((z+r)/CS);j++){const L=g.get(KEY(i,j));if(L)for(let k=0;k<L.length;k++){const c=L[k];if(c.tag===T||!c.on)continue;c.tag=T;f(c);}}}
  // hauteur du dessus d'un volume sous (x,z) ; -Infinity si dehors
  top(c,x,z,r=0){const dx=x-c.x,dz=z-c.z;if(c.t===1){const m=c.hx+r;return dx*dx+dz*dz<=m*m?c.y1:-Infinity;}const lx=dx*c.c-dz*c.s,lz=dx*c.s+dz*c.c;if(Math.abs(lx)>c.hx+r||Math.abs(lz)>c.hz+r)return-Infinity;if(c.t===0)return c.y1;return c.y0+(c.y1-c.y0)*clamp((lz+c.hz)/(2*c.hz));}
  /** sol sous un corps dont les pieds sont à y : cherche au plus haut y+step. b.under = sous le relief */
  ground(x,z,y,r=.2,b=null,step=STEP){const o=this.o;let best=-1e4,C=null,ty=0;this.near(x,z,r,c=>{if(c.y0>y+step)return;const t=this.top(c,x,z,r);if(t>best&&t<=y+step){best=t;C=c;}});
    if(!this.sans(x,z)){const h=this.terr(x,z);if(b&&b.under){if(y>=h-.3)b.under=false;}if(!(b&&b.under)&&(b||h<y+step+1.6||best<y-6)){if(h>best){best=h;C=null;ty=1;}}}else if(b)b.under=y<this.terr(x,z)-1.2;
    o.y=best;o.c=C;o.t=ty;const n=o.n;if(ty)this.norm(x,z,n);else if(C&&C.t===2){const k=(C.y1-C.y0)/(2*C.hz),l=Math.hypot(1,k);n[0]=-k*C.s/l;n[1]=1/l;n[2]=-k*C.c/l;}else{n[0]=n[2]=0;n[1]=1;}return o;}
  ceil(x,z,y,r=.2){let b=1e4;this.near(x,z,r,c=>{if(c.y0<y||c.y0>b)return;if(this.top(c,x,z,r)>-1e9)b=c.y0;});return b;}
  /** pousse un cylindre (rayon r, de y+step à y+h) hors des volumes */
  push(b,r,h,step=STEP){const m=this.mv;m.hit=0;m.c=null;m.nx=m.nz=0;for(let it=0;it<3;it++){let any=false;this.near(b.x,b.z,r+.05,c=>{const lo=b.y+step,hi=b.y+h;if(c.y1<=lo||c.y0>=hi)return;let dx=b.x-c.x,dz=b.z-c.z;
        if(c.t===1){const d=Math.hypot(dx,dz)||1e-4,q=r+c.hx-d;if(q>0){b.x+=dx/d*q;b.z+=dz/d*q;m.hit=1;m.c=c;m.nx=dx/d;m.nz=dz/d;any=true;}return;}
        let lx=dx*c.c-dz*c.s,lz=dx*c.s+dz*c.c;if(Math.abs(lx)>c.hx+r||Math.abs(lz)>c.hz+r)return;
        if(c.t===2){const t=c.y0+(c.y1-c.y0)*clamp((lz+c.hz)/(2*c.hz));if(t<=lo)return;}
        const qx=clamp(lx,-c.hx,c.hx),qz=clamp(lz,-c.hz,c.hz);let ex=lx-qx,ez=lz-qz,d=Math.hypot(ex,ez),nx,nz,q;
        if(d>1e-5){if(d>=r)return;nx=ex/d;nz=ez/d;q=r-d;}else{const a=c.hx-Math.abs(lx),e=c.hz-Math.abs(lz);if(a<e){nx=Math.sign(lx)||1;nz=0;q=a+r;}else{nx=0;nz=Math.sign(lz)||1;q=e+r;}if(q>1.6&&c.y1-b.y<1.2)return;}
        const wx=nx*c.c+nz*c.s,wz=-nx*c.s+nz*c.c;b.x+=wx*q;b.z+=wz*q;m.hit=1;m.c=c;m.nx=wx;m.nz=wz;any=true;});if(!any)break;}return m;}
  libre(x,z,y,r,h){let ok=true;this.near(x,z,r,c=>{if(!ok||c.y1<=y+.05||c.y0>=y+h)return;const t=this.top(c,x,z,r*.9);if(t>y+.05)ok=false;});return ok;}
  /** rayon ; f = drapeaux ignorés ; rend {t (distance), n, c, terr} ou null */
  ray(ox,oy,oz,dx,dy,dz,max,ign=0,rel=true){let best=max,H=null,nx=0,ny=0,nz=0,ter=false;const T=++this.tag;
    const hl=Math.hypot(dx,dz);let i=Math.floor(ox/CS),j=Math.floor(oz/CS);const si=dx>0?1:-1,sj=dz>0?1:-1,ti=hl&&dx?CS/Math.abs(dx):1e9,tj=hl&&dz?CS/Math.abs(dz):1e9;let mi=dx?((dx>0?(i+1)*CS:i*CS)-ox)/dx:1e9,mj=dz?((dz>0?(j+1)*CS:j*CS)-oz)/dz:1e9,t0=0;
    for(let it=0;it<400;it++){const L=this.g.get(KEY(i,j));if(L)for(let k=0;k<L.length;k++){const c=L[k];if(c.tag===T||!c.on||(c.fl&ign))continue;c.tag=T;const px=ox-c.x,pz=oz-c.z;
          if(c.t===1){const a=dx*dx+dz*dz,b=px*dx+pz*dz,q=px*px+pz*pz-c.hx*c.hx;if(a>1e-9){const D=b*b-a*q;if(D>0){const t=(-b-Math.sqrt(D))/a,y=oy+dy*t;if(t>=0&&t<best&&y>c.y0&&y<c.y1){best=t;H=c;nx=(px+dx*t)/c.hx;nz=(pz+dz*t)/c.hx;ny=0;}}}
            if(dy){const yy=dy<0?c.y1:c.y0,t=(yy-oy)/dy;if(t>=0&&t<best){const ex=px+dx*t,ez=pz+dz*t;if(ex*ex+ez*ez<c.hx*c.hx){best=t;H=c;nx=nz=0;ny=dy<0?1:-1;}}}continue;}
          const lx=px*c.c-pz*c.s,lz=px*c.s+pz*c.c,ax=dx*c.c-dz*c.s,az=dx*c.s+dz*c.c;let a=-1e9,b=1e9,ux=0,uy=0,uz=0;
          let ko=false;for(let q=0;q<3;q++){const o=q===0?lx:q===1?oy:lz,d=q===0?ax:q===1?dy:az,lo=q===0?-c.hx:q===1?c.y0:-c.hz,hi=q===0?c.hx:q===1?c.y1:c.hz;if(Math.abs(d)<1e-9){if(o<lo||o>hi){ko=true;break;}continue;}let u=(lo-o)/d,v=(hi-o)/d,s=-1;if(u>v){const w=u;u=v;v=w;s=1;}if(u>a){a=u;ux=uy=uz=0;if(q===0)ux=s;else if(q===1)uy=s;else uz=s;}if(v<b)b=v;}
          if(ko||a>b||b<0)continue;
          if(c.t===2){const k=(c.y1-c.y0)/(2*c.hz),e=Math.max(a,0),f=t=>oy+dy*t-(c.y0+k*(lz+az*t+c.hz)),fe=f(e);if(fe>0){const fd=dy-k*az;if(fd>=0)continue;const t=e-fe/fd;if(t>b||t>=best)continue;const l=Math.hypot(1,k);best=t;H=c;nx=-k*c.s/l;ny=1/l;nz=-k*c.c/l;continue;}}
          if(a<0||a>=best)continue;best=a;H=c;nx=ux*c.c+uz*c.s;nz=-ux*c.s+uz*c.c;ny=uy;}
      if(!hl)break;if(mi<mj){t0=mi;mi+=ti;i+=si;}else{t0=mj;mj+=tj;j+=sj;}if(t0>best)break;}
    if(rel&&this.T){let p=0,py=oy-this.terr(ox,oz);if(py>-.3)for(let t=.4;t<best+.4;){const tt=Math.min(t,best),x=ox+dx*tt,z=oz+dz*tt,e=oy+dy*tt-this.terr(x,z);if(e<0&&!this.sans(x,z)){const q=p+(tt-p)*py/(py-e||1);if(q<best){best=q;H=null;ter=true;const n=this.norm(ox+dx*q,oz+dz*q,[0,0,0]);nx=n[0];ny=n[1];nz=n[2];}break;}p=tt;py=e;t+=Math.max(.5,Math.min(12,e*.7));if(tt>=best)break;}}
    return best<max||H||ter?{t:best,nx,ny,nz,c:H,terr:ter}:null;}
  vue(a,ah,b,bh){const dx=b.x-a.x,dy=(b.y||0)+bh-(a.y||0)-ah,dz=b.z-a.z,l=Math.hypot(dx,dy,dz);if(l<.01)return true;return!this.ray(a.x,(a.y||0)+ah,a.z,dx/l,dy/l,dz/l,l-.05,VOIR);}
}
