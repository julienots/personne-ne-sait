// Ciel, heure, météo : une table de couleurs selon l'heure, soleil puis lune, nuages, étoiles, pluie, neige
import * as THREE from 'three';
import {U,V3,COM} from './gfx.js';
import {clamp,lerp,sm,TAU,rng} from './u.js';
// heure : haut du ciel, horizon, soleil, ambiance haut, ambiance bas, brume, halo, densité, exposition
const K=[
 [0,  [.006,.014,.028],[.014,.036,.05],[.155,.225,.275],[.046,.078,.104],[.019,.027,.032],[.012,.03,.042],[.02,.035,.045],1.0,1.75],
 [4.8,[.007,.017,.032],[.018,.044,.06],[.135,.205,.255],[.045,.08,.108],[.019,.028,.033],[.015,.036,.05],[.02,.035,.045],1.5,1.7],
 [6.0,[.05,.10,.17],[.42,.27,.20],[.55,.22,.10],[.11,.14,.19],[.055,.05,.05],[.24,.19,.18],[.65,.26,.10],2.4,1.35],
 [7.0,[.11,.22,.34],[.72,.50,.34],[2.0,1.08,.55],[.22,.27,.33],[.12,.10,.085],[.46,.40,.36],[.85,.42,.16],2.2,1.12],
 [9.0,[.13,.31,.50],[.55,.66,.68],[2.7,2.15,1.6],[.32,.42,.50],[.17,.16,.13],[.50,.60,.63],[.35,.26,.14],1.15,1.0],
 [13, [.12,.32,.55],[.52,.68,.74],[2.9,2.55,2.1],[.35,.47,.56],[.19,.18,.15],[.50,.63,.68],[.18,.16,.12],.85,.96],
 [17.2,[.14,.30,.46],[.70,.62,.50],[2.9,2.05,1.25],[.32,.38,.44],[.18,.15,.12],[.56,.55,.50],[.55,.34,.15],1.1,1.0],
 [19.2,[.13,.17,.29],[.95,.46,.20],[2.2,.92,.34],[.25,.24,.30],[.13,.09,.075],[.52,.32,.22],[1.1,.45,.13],1.7,1.14],
 [20.3,[.045,.07,.14],[.48,.20,.13],[.42,.13,.06],[.10,.11,.17],[.045,.036,.042],[.19,.12,.13],[.5,.17,.07],1.8,1.4],
 [21.3,[.010,.021,.042],[.035,.055,.075],[.12,.17,.22],[.05,.08,.112],[.021,.028,.035],[.022,.042,.058],[.03,.04,.05],1.3,1.7],
 [24, [.006,.014,.028],[.014,.036,.05],[.155,.225,.275],[.046,.078,.104],[.019,.027,.032],[.012,.03,.042],[.02,.035,.045],1.0,1.75]];
export function bruit(n=256){const d=new Uint8Array(n*n*4),R=rng(7),G=[];for(let o=0;o<6;o++){const s=4<<o,g=new Float32Array(s*s);for(let i=0;i<s*s;i++)g[i]=R();G.push([s,g]);}
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){let v=0,w=0,a=1;for(const[s,g]of G){const u=x/n*s,q=y/n*s,i=u|0,j=q|0,fu=u-i,fv=q-j,a1=fu*fu*(3-2*fu),b1=fv*fv*(3-2*fv),I=(i+1)%s,J=(j+1)%s;v+=a*lerp(lerp(g[j*s+i],g[j*s+I],a1),lerp(g[J*s+i],g[J*s+I],a1),b1);w+=a;a*=.55;}const k=(y*n+x)*4;d[k]=clamp((v/w-.5)*1.7+.5)*255;d[k+1]=R()*255;d[k+2]=G[4][1][(y>>2)*64+(x>>2)]*255;d[k+3]=255;}
  const t=new THREE.DataTexture(d,n,n);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;}
export class Ciel{
  constructor(gfx){this.gfx=gfx;U.uNz.value=bruit();this.h=21;this.pluie=0;this.brume=0;this.couv=.35;this.t={pluie:0,brume:0,couv:.35};this.eclair=0;this.next=90;this.top=new V3();this.hor=new V3();
    const g=new THREE.SphereGeometry(1,32,20);this.m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,depthTest:true,uniforms:{...U,uTop:{value:this.top},uHor:{value:this.hor},uSol:{value:new V3()},uJ:{value:0},uEc:{value:0}},
     vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
     fragmentShader:COM+`varying vec3 d;uniform vec3 uTop,uHor,uSol;uniform float uJ,uEc;void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(uHor,uTop,1.-pow(1.-y,3.2));float s=max(0.,dot(v,uSol));
      c+=uFogS*(pow(s,5.)*.5+pow(s,40.)*.9)*(1.-y*.6)*(1.-uCloud*.5);
      if(uNight>.02){vec2 q=v.xz/(v.y+.35)*2.3;float n=texture2D(uNz,q*1.7).g;vec2 cc=fract(q*1.7*256.)-.5;float st=smoothstep(.985,1.,n)*smoothstep(.42,.05,length(cc))*(.55+.45*sin(uTime*2.+n*900.));c+=vec3(.75,.88,1.)*st*uNight*smoothstep(.02,.25,v.y)*(1.-uCloud);float mw=texture2D(uNz,q*.12+.3).r*smoothstep(.55,.0,abs(q.x*.35+q.y*.2));c+=vec3(.02,.035,.045)*mw*uNight*(1.-uCloud);}
      float cl=0.;if(v.y>.015){vec2 p=v.xz/(v.y+.12)*.16+uTime*vec2(.0011,.0006);float n=texture2D(uNz,p).r*.62+texture2D(uNz,p*2.7+.2).r*.26+texture2D(uNz,p*7.).r*.12;float e=mix(.66,.34,uCloud);cl=smoothstep(e,e+.2,n)*smoothstep(.015,.2,v.y);float l=smoothstep(e+.34,e,n);vec3 k=mix(uHor*.75+uTop*.35,uSunC*.34+uHor*.55,l*.75+.2*s);k*=mix(1.,.5,uCloud*uCloud*.9);c=mix(c,k,cl*.92);}
      float disc=smoothstep(.99965,.9998,s)*uJ;c+=vec3(9.,6.,3.4)*disc*(1.-cl);
      float mo=dot(v,uSun);if(uJ<.5){float m=smoothstep(.99955,.99972,mo);float cr=texture2D(uNz,v.xy*7.).r;c=mix(c,vec3(.62,.72,.74)*(.65+.6*cr),m*(1.-cl));c+=vec3(.05,.08,.09)*pow(max(0.,mo),300.);}
      c+=vec3(.6,.75,.9)*uEc*(.4+cl);c=mix(c,uFogC+uFogS*pow(s,4.)*.75,smoothstep(.10+uFog.w,-.02,v.y));gl_FragColor=vec4(fin(c),1.);}`});
    this.mesh=new THREE.Mesh(g,this.m);this.mesh.frustumCulled=false;this.mesh.renderOrder=-5;gfx.scene.add(this.mesh);
    // pluie et neige : traits autour de la caméra
    const N=900,p=new Float32Array(N*2*4);const R=rng(3);for(let i=0;i<N;i++){const a=[R(),R(),R(),R()];p.set([...a.slice(0,3),0],i*8);p.set([...a.slice(0,3),1],i*8+4);}const rg=new THREE.BufferGeometry();rg.setAttribute('position',new THREE.BufferAttribute(p,4));
    this.rm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uTime:U.uTime,uCam:U.uCam,uSkyT:U.uSkyT,uExp:U.uExp,uA:{value:0},uSn:{value:0},uAb:{value:0}},
     vertexShader:`uniform float uTime,uSn,uAb;uniform vec3 uCam;attribute vec4 position4;varying float a;void main(){vec3 B=vec3(26.,18.,26.);float sp=mix(26.,2.2,uSn);vec3 q=position.xyz*B;q.y-=uTime*sp*(.8+.4*position.x);q.x+=uSn*sin(uTime+position.z*30.)*.8+uTime*2.;vec3 o=uCam-B*.5;q=o+mod(q-o,B);q.y+=position4.w*mix(.75,.05,uSn);q.x-=position4.w*.05*(1.-uSn);a=mix(.35,1.,position.z);gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);gl_PointSize=4.;if(uAb>0.&&distance(q.xz,uCam.xz)<uAb)a=0.;}`,
     fragmentShader:`uniform vec3 uSkyT;uniform float uA,uExp;varying float a;void main(){vec3 c=(uSkyT*1.4+.05)*uExp;gl_FragColor=vec4(c*a*uA*.5,1.);}`});
    rg.setAttribute('position4',rg.getAttribute('position'));this.rain=new THREE.LineSegments(rg,this.rm);this.rain.frustumCulled=false;this.rain.renderOrder=8;this.rain.visible=false;gfx.scene.add(this.rain);this.set(this.h,0);}
  temps(n){this.t=({clair:{pluie:0,brume:0,couv:.12},voile:{pluie:0,brume:.15,couv:.5},brouillard:{pluie:0,brume:1,couv:.55},pluie:{pluie:.6,brume:.35,couv:.85},orage:{pluie:1,brume:.4,couv:1}})[n]||this.t;this.nom=n;}
  set(h,dt=0){this.h=h=((h%24)+24)%24;let i=0;while(K[i+1][0]<h)i++;const A=K[i],B=K[i+1],k=(h-A[0])/(B[0]-A[0]);const c=(j,o)=>o.set(lerp(A[j][0],B[j][0],k),lerp(A[j][1],B[j][1],k),lerp(A[j][2],B[j][2],k));
    for(const q of['pluie','brume','couv'])this[q]=dt?this[q]+(this.t[q]-this[q])*(1-Math.exp(-dt*.12)):this.t[q];
    const g=this.couv,p=this.pluie;c(1,this.top);c(2,this.hor);c(3,U.uSunC.value);c(4,U.uSkyT.value);c(5,U.uSkyB.value);c(6,U.uFogC.value);c(7,U.uFogS.value);
    const dark=1-.45*p*sm(.6,1,g);U.uSunC.value.multiplyScalar(1-.86*sm(.55,1,g));U.uSkyT.value.multiplyScalar((1+.12*g)*dark);U.uSkyB.value.multiplyScalar(dark);this.top.multiplyScalar(dark);this.hor.multiplyScalar(dark);U.uFogC.value.multiplyScalar(dark);U.uFogS.value.multiplyScalar(1-g*.8);
    const gr=(o,a)=>{const l=(o.x+o.y+o.z)/3;o.set(lerp(o.x,l,a),lerp(o.y,l*1.03,a),lerp(o.z,l*1.06,a));};gr(this.top,g*g*.7);gr(this.hor,g*g*.6);gr(U.uFogC.value,g*g*.5);
    U.uExp.value=lerp(A[9],B[9],k)*(this.adapt||1);U.uCloud.value=g;U.uFog.value.set(lerp(A[8],B[8],k)*.0011+this.brume*.011+p*.002,.018,-24,this.brume*.35);
    // soleil : lever 6 h est, coucher 20 h 30 ouest
    const a=(h-6)/14.6*Math.PI,s=this.m.uniforms.uSol.value;s.set(Math.cos(a)*.95,Math.sin(a)*.86,.42).normalize();const jour=h>5.7&&h<20.9;this.m.uniforms.uJ.value=jour?1:0;
    const L=U.uSun.value;if(jour){L.copy(s);if(L.y<.05){L.y=.05;L.normalize();}}else{const m=((h+24-20.9)%24)/8.8*Math.PI;L.set(Math.cos(m)*.7,.35+Math.sin(m)*.6,-.5).normalize();}
    const fin=h<12?clamp(Math.abs(h-5.7)*3):clamp(Math.abs(h-20.9)*3);U.uSunC.value.multiplyScalar(fin);
    U.uNight.value=Math.max(sm(19.4,20.8,h),1-sm(5.6,6.8,h),sm(.7,1,g)*p*.6);this.nuit=U.uNight.value;U.uWet.value+=(clamp(p*1.6)-U.uWet.value)*Math.min(1,dt*.15);
    if(this.eclair>0)this.eclair-=dt*3;if(p>.8&&dt&&(this.te=(this.te??6)-dt)<0){this.te=6+Math.random()*14;this.eclair=1;this.ton?.();}const e=Math.max(0,this.eclair);const ec=e*(.5+.5*Math.sin(e*40));this.m.uniforms.uEc.value=ec*.5;if(ec>0)U.uSkyT.value.addScalar(ec*.5);
    this.rain.visible=p>.05;this.rm.uniforms.uA.value=p;this.rm.uniforms.uSn.value=this.neige||0;}
}
