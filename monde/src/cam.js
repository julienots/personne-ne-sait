// Caméra : épaule, inertie, recul avec la vitesse, collisions, recentrage doux
import {clamp,lerp,damp,dampA,angd,sm} from './u.js';
import {V3} from './gfx.js';
export class Cam{
  constructor(M){this.M=M;this.yaw=0;this.pit=.18;this.d=4.4;this.dz=4.4;this.fov=62;this.p=new V3();this.t=new V3();this.shk=0;this.libre=0;this.sx=.5;this.sens=1;this.inv=1;this.k=0;this.fix=null;}
  tourne(dx,dy){this.yaw-=dx*.0052*this.sens;this.pit=clamp(this.pit+dy*.0042*this.sens*this.inv,-1.15,1.25);this.libre=1.4;}
  coup(s){this.shk=Math.min(1.2,Math.max(this.shk,s));}
  saute(){this.t.set(NaN,0,0);}
  maj(dt,P){const M=this.M,c=M.gfx.cam;const v=Math.hypot(P.vx,P.vz),V=Math.hypot(v,P.vy||0);
    if(this.fix){const f=this.fix;f.t+=dt;const k=Math.min(1,f.t/(f.d||4)),e=k*k*(3-2*k);c.position.set(lerp(f.a[0],f.b[0],e),lerp(f.a[1],f.b[1],e),lerp(f.a[2],f.b[2],e));this.p.set(lerp(f.la[0],f.lb[0],e),lerp(f.la[1],f.lb[1],e),lerp(f.la[2],f.lb[2],e));c.up.set(0,1,0);c.lookAt(this.p);c.fov=damp(c.fov,f.fov||45,6,dt);c.updateProjectionMatrix();c.updateMatrixWorld();return;}
    this.libre-=dt;const st=P.st,air=!P.sol&&st!=='grimpe'&&st!=='nage',jeep=st==='jeep',ds=M.dedans;
    // recentrage : suit la direction du déplacement si le doigt ne tient pas la caméra
    if(this.libre<=0&&v>1.5&&st!=='grimpe'){const cible=Math.atan2(P.vx,P.vz)+Math.PI,e=angd(this.yaw,cible);if(Math.abs(e)<2.5)this.yaw+=e*Math.min(1,dt*(jeep?1.9:.35+Math.min(1,v/14)*1.1));this.pit=damp(this.pit,jeep?.16:st==='plane'?.3:air&&P.vy<-14?.42:air&&P.vy>10?.08:.2,.8,dt);}
    if(st==='grimpe'&&this.libre<=0&&P.nx!==undefined){const e=angd(this.yaw,Math.atan2(P.nx,P.nz));this.yaw+=e*Math.min(1,dt*1.3);this.pit=damp(this.pit,.02,.8,dt);}
    const loin=ds?2.7:jeep?7.2:st==='grimpe'?4.6:4.3+Math.min(3.4,Math.max(0,V-9)*.14)+(st==='plane'?1.6:0)+(P.charge>0?-.7*P.charge:0);this.d=damp(this.d,M.tk?Math.max(3.4,loin):loin,air?2.4:3.6,dt);
    const h=(jeep?1.7:P.bas?1.05:ds?1.5:1.52)+(P.st==='nage'?-.5:0);const tx=P.x,ty=P.y+h,tz=P.z;
    if(!(this.t.x===this.t.x)||Math.hypot(this.t.x-tx,this.t.y-ty,this.t.z-tz)>30)this.t.set(tx,ty,tz);const kh=lerp(16,26,clamp(v/20));this.t.x=damp(this.t.x,tx,kh,dt);this.t.z=damp(this.t.z,tz,kh,dt);this.t.y=damp(this.t.y,ty,air?lerp(9,24,clamp(Math.abs(P.vy)/25)):11,dt);
    const cp=Math.cos(this.pit),sp=Math.sin(this.pit),sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);const dx=sy*cp,dy=sp,dz=cy*cp;
    const off=(ds?.34:jeep?0:.46)*(st==='grimpe'?.3:1);this.sx=damp(this.sx,M.cadre||off,5,dt);let ex=cy*this.sx,ez=-sy*this.sx;const ph=M.ph;
    const rs=ph.ray(this.t.x,this.t.y,this.t.z,Math.sign(this.sx)*cy,0,-Math.sign(this.sx)*sy,Math.abs(this.sx)+.25,2);if(rs){const k=Math.max(0,rs.t-.25)/Math.abs(this.sx||1);ex*=k;ez*=k;}
    const ox=this.t.x+ex,oy=this.t.y,oz=this.t.z+ez;let m=this.d;for(const[a,b]of[[0,0],[.22,0],[-.22,0],[0,.2],[0,-.2]]){const r=ph.ray(ox+cy*a,oy+b,oz-sy*a,dx,dy,dz,this.d+.3,2);if(r)m=Math.min(m,Math.max(.35,r.t-.28));}
    this.dz=m<this.dz?damp(this.dz,m,28,dt):damp(this.dz,m,4,dt);if(this.dz>m+.6)this.dz=m+.6;const q=this.dz;let X=ox+dx*q,Y=oy+dy*q,Z=oz+dz*q;if(!ph.sans(X,Z)&&!P.under){const g=ph.terr(X,Z)+.3;if(Y<g)Y=g;}
    if(!P.under&&Y<ph.eau+.35&&P.y>ph.eau-2.6&&!ph.sans(P.x,P.z))Y=ph.eau+.35;
    this.shk=Math.max(0,this.shk-dt*2.2);const s=this.shk*this.shk*(M.S.d.set.shake===false?0:1),T=performance.now()*.001;X+=Math.sin(T*47)*.09*s;Y+=Math.sin(T*59+2)*.11*s;const vib=v>14&&P.sol?Math.min(1,(v-14)/12)*.012:0;Y+=Math.sin(T*38)*vib;
    c.position.set(X,Y,Z);this.p.set(ox-dx*6,oy-dy*6+Math.sin(T*53)*.05*s,oz-dz*6);c.up.set(0,1,0);c.lookAt(this.p);const f=(ds?66:60)+sm(9,26,V)*17+(st==='plane'?6:0);this.fov=damp(this.fov,f,3.5,dt);if(Math.abs(c.fov-this.fov)>.02){c.fov=this.fov;}c.updateProjectionMatrix();c.updateMatrixWorld();P.f.u.uFade.value=damp(P.f.u.uFade.value,q<.75?.12:q<1.2?.45:P.fant||1,14,dt);}
}
