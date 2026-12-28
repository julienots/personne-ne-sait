// Corbeaux qui picorent et s'envolent, balises qui dansent sur le lac.
import {objet,LIB} from './fig.js';
import * as A from './audio.js';
const N=6,TAU=Math.PI*2,rnd=(a,b)=>a+Math.random()*(b-a);
export class Faune{
  constructor(M){this.M=M;this.t=0;this.att=2;this.c=[];this.b=[];const D=LIB.dyn;
    if(D.corbeau&&D.corbeau_vol)for(let k=0;k<N;k++){const p=objet('corbeau'),v=objet('corbeau_vol');p.visible=v.visible=false;p.scale.setScalar(1.25);v.scale.setScalar(1.25);M.gfx.scene.add(p,v);this.c.push({p,v,e:0,t:0,x:0,y:0,z:0,h:0});}
    if(D.balise)for(const[x,z]of[[-210,120],[-250,40],[-190,-40],[-300,-20]]){if(M.ph.terr(x,z)>M.ph.eau-2)continue;const m=objet('balise');m.position.set(x,M.ph.eau,z);M.gfx.scene.add(m);this.b.push(m);}}
  pose(){const M=this.M,P=M.P,ph=M.ph,cy=M.cam.yaw;if(P.x*P.x+P.z*P.z<130*130&&Math.random()<.5)return false;
    for(let n=0;n<14;n++){const a=cy+Math.PI+rnd(-1.1,1.1),r=rnd(26,46),x=P.x+Math.sin(a)*r,z=P.z+Math.cos(a)*r;const g=ph.ground(x,z,P.y+5,.3,null,5);if(g.y<ph.eau+.4||Math.abs(g.y-P.y)>9||g.n[1]<.86)continue;
      let q=0;for(const o of this.c){const X=x+rnd(-2.6,2.6),Z=z+rnd(-2.6,2.6),y=ph.ground(X,Z,g.y+.8,.1).y;if(Math.abs(y-g.y)>.8||q>3+Math.random()*3){o.e=0;continue;}Object.assign(o,{x:X,y,z:Z,h:rnd(0,TAU),e:1,t:rnd(0,3),pi:0});q++;}return q>0;}return false;}
  fuite(o,x,z){if(o.e!==1)return;const a=Math.atan2(o.x-x,o.z-z)+rnd(-.7,.7);o.e=2;o.t=-rnd(0,.22);o.h=a;o.vx=Math.sin(a)*rnd(6,9);o.vz=Math.cos(a)*rnd(6,9);o.vy=rnd(3.5,5.5);o.bt=rnd(0,6);if(Math.random()<.45)A.sfx('crow',{x:o.x,y:o.y,z:o.z,r:60,v:.7});}
  maj(dt){this.t+=dt;const M=this.M,P=M.P,t=this.t;for(const[i,m]of this.b.entries()){const w=t*.9+i*2;m.position.y=M.ph.eau+Math.sin(w)*.12;m.rotation.set(Math.sin(w*.8)*.13,0,Math.cos(w*.67)*.13);m.visible=Math.hypot(m.position.x-P.x,m.position.z-P.z)<260;}
    if(!this.c.length)return;let vif=0,parti=false;const nuit=M.ciel.h<5.5||M.ciel.h>21.5;
    for(const o of this.c){const d=o.e?Math.hypot(o.x-P.x,o.z-P.z):0;if(o.e===1){vif++;o.t+=dt;if(d<(P.v>7?13:P.bas?4:8)&&Math.abs(o.y-P.y)<8){parti=true;}if(d>75)o.e=0;
        const c=o.t%2.6;const pic=c<.9?Math.sin(c/.9*Math.PI*3)**2:0;if(c>2.3&&!o.sa){o.sa=1;o.h+=rnd(-1.2,1.2);}if(c<1)o.sa=0;const s=c>2.3?Math.sin((c-2.3)/.3*Math.PI)*.07:0;o.p.position.set(o.x,o.y+s,o.z);o.p.rotation.set(pic*.62,o.h,0,'YXZ');}
      else if(o.e===2){vif++;o.t+=dt;if(o.t>0){o.vy=Math.max(.6,o.vy-dt*1.1);o.x+=o.vx*dt;o.y+=o.vy*dt;o.z+=o.vz*dt;const g=M.ph.ground(o.x,o.z,o.y+3,.1,null,3).y;if(o.y<g+1.5)o.y+=dt*6;o.bt+=dt*(o.vy>2?17:11);o.v.position.set(o.x,o.y+.12,o.z);o.v.rotation.set(-Math.min(.5,o.vy*.09),Math.atan2(o.vx,o.vz),Math.sin(o.t*1.3)*.18,'YXZ');o.v.scale.y=1.25*(.25+.95*Math.sin(o.bt));}if(o.t>9||d>110)o.e=0;}
      o.p.visible=o.e===1||o.e===2&&o.t<=0;o.v.visible=o.e===2&&o.t>0;}
    if(parti)for(const o of this.c)this.fuite(o,P.x,P.z);
    if(!vif&&(this.att-=dt)<0){this.att=nuit||M.dedans||P.under||P.st==='nage'?6:this.pose()?rnd(14,30):2.5;}}
}
