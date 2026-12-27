// Rendu : matériaux maison (lumière précalculée + lumières dynamiques), ombres, particules, effets au sol
import * as THREE from 'three';
export const V3=THREE.Vector3;
export const BG=new THREE.Color('#050d10');
const white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
export const U={
  uTime:{value:0},uExp:{value:1.5},uSat:{value:1.08},uTint:{value:new V3(1,1,1)},uDim:{value:1},uAlarm:{value:0},uEcho:{value:0},
  uP:{value:new V3()},uCam:{value:new V3()},uRes:{value:new THREE.Vector2(1,1)},uPS:{value:new THREE.Vector3(.5,.5,.25)},
  uSh:{value:white},uShM:{value:new THREE.Matrix4()},uShOn:{value:0},uShT:{value:1/1024},
  uDL:{value:[0,1,2,3].map(()=>new THREE.Vector4(0,0,0,1))},uDC:{value:[0,1,2,3].map(()=>new V3())},uDet:{value:null},
};
const COM=`
uniform float uTime,uExp,uSat,uDim,uAlarm,uEcho;uniform vec3 uTint;uniform vec4 uDL[4];uniform vec3 uDC[4];
vec3 dynL(vec3 p,vec3 n){vec3 s=vec3(0.);for(int i=0;i<4;i++){vec3 d=uDL[i].xyz-p;float r=length(d);float a=max(0.,1.-r/uDL[i].w);s+=uDC[i]*a*a*(.3+.7*max(0.,dot(n,d/max(r,.001))));}return s;}
vec3 fin(vec3 c){c*=uExp*uTint;float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uSat);
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));
 float g=dot(c,vec3(.33));c=mix(c,vec3(.05,.2,.19)+g*vec3(.42,.95,.86),uEcho*.72);return c;}
float dith(vec2 q){return fract(52.9829189*fract(dot(floor(q),vec2(.06711056,.00583715))));}
`;
const CUT=`
uniform vec3 uP,uPS,uCam;uniform vec2 uRes;
void cutaway(vec3 w){ if(w.y>.9){ vec2 q=(gl_FragCoord.xy/uRes-uPS.xy)*vec2(uRes.x/uRes.y,1.);float d=length(q);
  vec3 v=normalize(uCam-uP);float f=dot(w-uP-vec3(0.,.9,0.),v);
  float k=smoothstep(uPS.z,uPS.z*.6,d)*smoothstep(.5,1.1,f)*smoothstep(.9,1.5,w.y);
  if(k>.02&&dith(gl_FragCoord.xy)<k*.97)discard;}}
`;
const SHA=`
uniform sampler2D uSh;uniform mat4 uShM;uniform float uShOn,uShT;
float shad(vec3 w){ if(uShOn<.5)return 1.;vec4 q=uShM*vec4(w,1.);vec3 s=q.xyz*.5+.5;if(s.x<0.||s.x>1.||s.y<0.||s.y>1.)return 1.;
 float z=s.z-.0035,a=0.;vec2 t=vec2(uShT);
 float r=dith(gl_FragCoord.xy)*6.283;vec2 e=vec2(cos(r),sin(r))*t*1.5,f=vec2(-e.y,e.x);
 a+=step(z,texture(uSh,s.xy+e).r)+step(z,texture(uSh,s.xy-e).r)+step(z,texture(uSh,s.xy+f).r)+step(z,texture(uSh,s.xy-f).r)+step(z,texture(uSh,s.xy).r);return a*.2;}
`;
const HEAD='precision highp float;precision highp sampler2DArray;\n';
function stat(kind,extra){
  const lm=kind==='s';
  return new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,uniforms:{...U,...extra},
  vertexShader:HEAD+`in vec4 position;in vec4 normal;in vec4 color;in vec2 uv;${lm?'in vec2 uv1;':'in vec4 light;'}
  uniform mat4 viewMatrix,projectionMatrix;uniform float uS;out vec3 vW,vN,vC;out float vE;out vec2 vU;flat out float vLay;${lm?'out vec2 vL;':'out vec3 vL;'}
  void main(){vW=position.xyz*uS;vN=normal.xyz;vC=color.rgb*color.rgb;vE=color.a;vU=uv/256.;vLay=position.w;${lm?'vL=vec2(uv1.x,1.-uv1.y);':'vL=light.rgb;'}
  gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
  fragmentShader:HEAD+COM+CUT+SHA+`in vec3 vW,vN,vC;in float vE;in vec2 vU;flat in float vLay;${lm?'in vec2 vL;uniform sampler2D uLM;':'in vec3 vL;'}uniform sampler2DArray uDet;out vec4 o;
  void main(){cutaway(vW);vec4 t=texture(uDet,vec3(vU,vLay));vec3 dt=mix(vec3(1.),t.rgb*t.rgb*2.,.72);vec3 a=vC*dt;vec3 n=normalize(vN);
  ${lm?'vec3 q=texture(uLM,vL).rgb;':'vec3 q=vL;'}vec3 L=(q*q*4.+vec3(.022,.036,.04))*uDim;
  float s=shad(vW+n*.04);s=mix(.36,1.,s);
  vec3 D=dynL(vW,normalize(n+vec3(dFdx(t.a),0.,dFdy(t.a))*1.5));
  vec3 h=normalize(uCam-vW);float sp=pow(max(0.,dot(n,normalize(h+vec3(.15,1.,-.35)))),24.)*(1.-t.a)*(vLay>0.5&&vLay<3.5||vLay>4.5&&vLay<6.5?.55:.12);
  vec3 c=a*(L*s+D)+L*s*sp*.35;
  c+=a*vec3(.9,.06,.05)*uAlarm*(.5+.5*sin(uTime*5.+vW.x*.12));
  c=mix(c,vC*vC*4.+vC*1.4,vE*(.25+.75*uDim));
  ${lm?'':''}o=vec4(fin(c),1.);}`});
}
export const structMat=lm=>stat('s',{uS:{value:1},uLM:{value:lm}});
export const propMat=()=>stat('p',{uS:{value:1}});
// objets mobiles
export function dynMat(o={}){
  return new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,transparent:!!o.transparent,side:o.double?THREE.DoubleSide:THREE.FrontSide,
  uniforms:{...U,uL:{value:new V3(.4,.4,.4)},uK:{value:new V3(0,1,0)},uHi:{value:new THREE.Vector4(0,0,0,0)},uBend:{value:0},uSway:{value:o.sway||0},uCr:{value:0}},
  vertexShader:HEAD+`in vec4 position;in vec4 normal;in vec4 color;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float uBend,uSway,uTime;out vec3 vW,vN,vC;out float vE;out vec2 vU;flat out float vLay;
  void main(){vec4 q=vec4(position.xyz,1.);float m=1./2000.;
   if(uBend>0.){float x=q.x*m,y=q.y*m;float g=exp(-pow((y-1.05)/.55,2.))*exp(-pow(x/.55,2.));q.x+=sign(x+.001)*g*.34*uBend/m;q.z+=g*.12*uBend/m;}
   vec4 w=modelMatrix*q;if(uSway>0.){float h=clamp((2.2-q.y*m)/2.,0.,1.);w.xyz+=normalize(mat3(modelMatrix)*vec3(0.,0.,1.))*(sin(uTime*1.3+w.x*1.7)*.05+sin(uTime*2.1+w.x*3.1)*.03)*h*uSway;}
   vW=w.xyz;vN=mat3(modelMatrix)*normal.xyz;vC=color.rgb*color.rgb;vE=color.a;vU=uv/256.;vLay=position.w;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:HEAD+COM+CUT+SHA+`in vec3 vW,vN,vC;in float vE;in vec2 vU;flat in float vLay;uniform sampler2DArray uDet;uniform vec3 uL,uK;uniform vec4 uHi;uniform float uCr;out vec4 o;
  void main(){cutaway(vW);vec4 t=texture(uDet,vec3(vU,vLay));vec3 a=vC*t.rgb*t.rgb*2.;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;
  vec3 v=normalize(uCam-vW);float k=max(0.,dot(n,uK)*.6+.4);vec3 L=uL*uDim*(.42+.9*k+.25*n.y);
  float r=pow(1.-max(0.,dot(n,v)),3.);
  vec3 c=a*(L+dynL(vW,n))+uL*uDim*pow(max(0.,dot(n,normalize(v+uK))),30.)*.25;
  c+=a*vec3(.9,.06,.05)*uAlarm*(.5+.5*sin(uTime*5.));
  c=mix(c,vC*vC*4.+vC*1.4,vE);c+=uHi.rgb*uHi.a*(.12+r*1.6);o=vec4(fin(c),1.);}`});
}
// personnages
export function charMat(map,o={}){
  return new THREE.ShaderMaterial({uniforms:{...U,map:{value:map},uL:{value:new V3(.4,.4,.4)},uK:{value:new V3(0,1,0)},uHi:{value:new THREE.Vector4(0,0,0,0)},uFade:{value:1},uVar:{value:new V3(1,1,1)}},
  vertexShader:`#include <common>
  #include <skinning_pars_vertex>
  varying vec3 vW,vN;varying vec2 vT;
  void main(){
  #include <skinbase_vertex>
  #include <beginnormal_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.);vW=w.xyz;vN=mat3(modelMatrix)*objectNormal;vT=uv;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:COM+`uniform sampler2D map;uniform vec3 uL,uK,uCam,uVar;uniform vec4 uHi;uniform float uFade;varying vec3 vW,vN;varying vec2 vT;
  void main(){if(uFade<1.&&dith(gl_FragCoord.xy)>uFade)discard;vec3 a=texture2D(map,vT).rgb*uVar;vec3 n=normalize(vN),v=normalize(uCam-vW);
  float d=dot(n,uK);float k=smoothstep(-.35,.95,d);vec3 L=uL*uDim;vec3 warm=mix(vec3(.55,.8,.95),vec3(1.12,1.,.88),k);
  vec3 c=a*(L*(.34+1.25*k)*warm+L*.22*max(0.,n.y)+vec3(.012,.02,.022)+dynL(vW,n)*1.1);
  float f=1.-max(0.,dot(n,v));float r=pow(f,2.6);
  c+=(L*vec3(.8,1.,1.05)*.55+.012)*r*smoothstep(-.4,.7,n.y+.2-n.z);
  c+=L*pow(max(0.,dot(n,normalize(v+uK))),26.)*.16;
  c+=a*vec3(.9,.06,.05)*uAlarm*(.4+.4*sin(uTime*5.));
  c+=uHi.rgb*uHi.a*(.06+r*1.5);gl_FragColor=vec4(fin(c),1.);}`});
}
export const xrayMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,blending:THREE.AdditiveBlending,uniforms:{uEcho:U.uEcho,uTime:U.uTime,uCam:U.uCam,uC:{value:new V3(.35,1,.8)}},
  vertexShader:`#include <common>
  #include <skinning_pars_vertex>
  varying vec3 vW,vN;void main(){
  #include <skinbase_vertex>
  #include <beginnormal_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.);vW=w.xyz;vN=mat3(modelMatrix)*objectNormal;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform float uEcho,uTime;uniform vec3 uCam,uC;varying vec3 vW,vN;void main(){float f=1.-abs(dot(normalize(vN),normalize(uCam-vW)));float l=.6+.4*sin(vW.y*40.-uTime*6.);gl_FragColor=vec4(uC*(pow(f,1.6)*1.1+.1)*l*uEcho,1.);}`});
export function xrayStatic(){return new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,blending:THREE.AdditiveBlending,uniforms:{uEcho:U.uEcho,uTime:U.uTime,uCam:U.uCam},
  vertexShader:`varying vec3 vW,vN;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform float uEcho,uTime;uniform vec3 uCam;varying vec3 vW,vN;void main(){float f=1.-abs(dot(normalize(vN),normalize(uCam-vW)));gl_FragColor=vec4(vec3(1.,.72,.3)*(pow(f,1.4)+.18)*(.7+.3*sin(uTime*5.))*uEcho,1.);}`});}

// ---------- effets au sol : pastilles d'ombre, anneaux, flèches, arcs d'attaque
const GN=160;
export class Ground{
  constructor(){const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,0,-1,1,0,-1,1,0,1,-1,0,1]),3));g.setIndex([0,2,1,0,3,2]);
    this.a=new THREE.InstancedBufferAttribute(new Float32Array(GN*4),4);this.b=new THREE.InstancedBufferAttribute(new Float32Array(GN*4),4);this.c=new THREE.InstancedBufferAttribute(new Float32Array(GN*4),4);
    for(const[k,v]of[['ia',this.a],['ib',this.b],['ic',this.c]]){v.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,v);}
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,uniforms:{uTime:U.uTime},
    vertexShader:`attribute vec4 ia,ib,ic;varying vec2 q;varying vec4 vb,vc;void main(){q=position.xz;vb=ib;vc=ic;float c=cos(ib.x),s=sin(ib.x);vec2 p=vec2(q.x*ia.w,q.y*ia.w*(ib.y==2.?ib.w:1.));p=vec2(c*p.x+s*p.y,-s*p.x+c*p.y);gl_Position=projectionMatrix*viewMatrix*vec4(ia.x+p.x,ia.y,ia.z+p.y,1.);}`,
    fragmentShader:`uniform float uTime;varying vec2 q;varying vec4 vb,vc;void main(){float r=length(q),a=0.;int t=int(vb.y+.5);
     if(t==0){a=smoothstep(1.,.1,r);a*=a*vc.a;gl_FragColor=vec4(0.,0.,0.,a);return;}
     if(t==1){float w=.09;a=smoothstep(w,0.,abs(r-.88))+smoothstep(1.,0.,r)*.16;}
     if(t==2){float y=q.y*.5+.5;a=smoothstep(1.,.75,abs(q.x))*(.25+.75*smoothstep(.12,0.,abs(fract(y*vb.w*1.4-uTime*1.6)-.5)-.2))*smoothstep(0.,.12,y)*.8;}
     if(t==3){float g=abs(atan(q.x,q.y));if(r>1.||g>vb.w)discard;float e=smoothstep(.05,0.,abs(r-vb.z));a=.22+e*.9+step(r,vb.z)*.28;a*=smoothstep(1.,.96,r);}
     if(t==4){float g=atan(q.x,-q.y)/6.2831+.5;a=smoothstep(.1,.02,abs(r-.86))*(g<vb.z?1.:.22);}
     if(t==5){a=smoothstep(.06,0.,abs(r-vb.z))*(1.-vb.z)*1.4;}
     if(t==6){float s=abs(sin(r*22.-uTime*7.));a=smoothstep(1.,.2,r)*(.18+.35*s*s);}
     a*=vc.a;gl_FragColor=vec4(vc.rgb*a,a*vb.w*0.);}`});
    this.mesh=new THREE.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.renderOrder=3;this.n=0;this.g=g;}
  begin(){this.n=0;}
  // type 0 ombre, 1 anneau, 2 flèche, 3 arc d'attaque, 4 jauge, 5 onde, 6 vibration
  add(t,x,z,s,c,a=1,rot=0,p=0,w=1,y=.02){if(this.n>=GN)return;const i=this.n++*4;this.a.array.set([x,y,z,s],i);this.b.array.set([rot,t,p,w],i);this.c.array.set([c[0],c[1],c[2],a],i);}
  end(){this.g.instanceCount=this.n;this.a.needsUpdate=this.b.needsUpdate=this.c.needsUpdate=true;this.mesh.visible=this.n>0;}
}
// ---------- cônes de vision
const CR=26,CN=14;
export class Cones{
  constructor(){const nv=CN*(CR+2);this.p=new THREE.BufferAttribute(new Float32Array(nv*3),3);this.c=new THREE.BufferAttribute(new Float32Array(nv*4),4);const ix=[];
    for(let k=0;k<CN;k++)for(let i=0;i<CR;i++)ix.push(k*(CR+2),k*(CR+2)+i+2,k*(CR+2)+i+1);
    const g=this.g=new THREE.BufferGeometry();g.setAttribute('position',this.p);g.setAttribute('col',this.c);g.setIndex(ix);this.p.setUsage(THREE.DynamicDrawUsage);this.c.setUsage(THREE.DynamicDrawUsage);
    this.mesh=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{uTime:U.uTime},
     vertexShader:`attribute vec4 col;varying vec4 c;varying vec3 w;void main(){c=col;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
     fragmentShader:`uniform float uTime;varying vec4 c;varying vec3 w;void main(){float d=c.a;float s=smoothstep(.42,.5,abs(fract(d*5.-uTime*.35)-.5));float e=smoothstep(.93,.99,d)*.5;gl_FragColor=vec4(c.rgb*((1.-d*.7)*.62+s*.09+e*.5),1.);}`}));
    this.mesh.frustumCulled=false;this.mesh.renderOrder=2;this.k=0;}
  begin(){this.k=0;}
  add(w,x,z,h,fov,R,c,low){if(this.k>=CN)return;let v=this.k++*(CR+2);const P=this.p.array,C=this.c.array;P.set([x,.05,z],v*3);C.set([c[0],c[1],c[2],0],v*4);
    for(let i=0;i<=CR;i++){v++;const a=h-fov+2*fov*i/CR,dx=Math.sin(a),dz=Math.cos(a),t=w.ray(x,z,x+dx*R,z+dz*R,low);P.set([x+dx*R*t,.05,z+dz*R*t],v*3);C.set([c[0],c[1],c[2],t],v*4);}}
  end(){this.g.setDrawRange(0,this.k*CR*3);this.p.needsUpdate=this.c.needsUpdate=true;this.mesh.visible=this.k>0;}
}
// ---------- particules
const PN=420;
export class Parts{
  constructor(){const g=this.g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);
    this.a=new THREE.InstancedBufferAttribute(new Float32Array(PN*4),4);this.b=new THREE.InstancedBufferAttribute(new Float32Array(PN*4),4);this.c=new THREE.InstancedBufferAttribute(new Float32Array(PN*2),2);
    for(const[k,v]of[['ia',this.a],['ib',this.b],['ic',this.c]]){v.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,v);}
    this.mesh=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,
     vertexShader:`attribute vec4 ia,ib;attribute vec2 ic;varying vec2 q;varying vec4 c;varying float t;void main(){q=position.xy;c=ib;t=ic.y;float s=sin(ic.x),k=cos(ic.x);vec2 p=vec2(k*q.x-s*q.y,s*q.x+k*q.y)*ia.w;vec4 v=viewMatrix*vec4(ia.xyz,1.);v.xy+=p;gl_Position=projectionMatrix*v;}`,
     fragmentShader:`varying vec2 q;varying vec4 c;varying float t;void main(){float r=length(q);float a;if(t<.5){a=smoothstep(1.,0.,r);a*=a;gl_FragColor=vec4(c.rgb*a*c.a,0.);}
      else if(t<1.5){float n=.75+.25*sin(q.x*5.+q.y*3.)*sin(q.y*6.-q.x*2.);a=smoothstep(1.,.1,r)*n*c.a;gl_FragColor=vec4(c.rgb*a,a);}
      else if(t<2.5){a=step(max(abs(q.x)*1.2+abs(q.y)*.5,abs(q.y)),.8)*c.a;gl_FragColor=vec4(c.rgb*a*(.75+.35*q.y),a);}
      else{a=smoothstep(.16,0.,abs(q.x))*smoothstep(1.,.2,abs(q.y));gl_FragColor=vec4(c.rgb*a*c.a*1.4,0.);}}`}));
    this.mesh.frustumCulled=false;this.mesh.renderOrder=6;this.L=[];}
  // o:{x,y,z,vx,vy,vz,s,s1,c,a,t(vie),k(type),g(gravité),d(frein),r,vr}
  add(o){if(this.L.length>=PN)this.L.shift();o.T=o.t;this.L.push(o);}
  burst(n,f){for(let i=0;i<n;i++)this.add(f(i));}
  update(dt){const A=this.a.array,B=this.b.array,C=this.c.array;let n=0;const L=this.L;
    for(let i=0;i<L.length;i++){const o=L[i];o.t-=dt;if(o.t<=0)continue;const d=Math.exp(-(o.d||0)*dt);o.vx*=d;o.vy*=d;o.vz*=d;o.vy-=(o.g||0)*dt;o.x+=o.vx*dt;o.y+=o.vy*dt;o.z+=o.vz*dt;if(o.g&&o.y<.04){o.y=.04;o.vy*=-.35;o.vx*=.6;o.vz*=.6;o.vr=0;}o.r=(o.r||0)+(o.vr||0)*dt;
      const k=1-o.t/o.T,s=o.s+((o.s1??o.s)-o.s)*k,al=(o.a??1)*(k<.12&&o.k===1?k/.12:1-k*k);L[n]=o;A.set([o.x,o.y,o.z,s],n*4);B.set([o.c[0],o.c[1],o.c[2],al],n*4);C.set([o.r,o.k||0],n*2);n++;}
    L.length=n;this.g.instanceCount=n;this.mesh.visible=n>0;this.a.needsUpdate=this.b.needsUpdate=this.c.needsUpdate=true;}
}
// ---------- halos des lampes + poussière
export function halos(lights){
  const L=lights.filter(l=>l[1]<4),n=L.length,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);
  const a=new Float32Array(n*4),c=new Float32Array(n*3),q=new THREE.Color();L.forEach((l,i)=>{a.set([l[0],l[1],l[2],Math.min(1.5,.5+l[3]/110)],i*4);q.set(l[4]);c.set([q.r,q.g,q.b],i*3);});
  g.setAttribute('ia',new THREE.InstancedBufferAttribute(a,4));g.setAttribute('ib',new THREE.InstancedBufferAttribute(c,3));g.instanceCount=n;
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,uniforms:{uTime:U.uTime,uDim:U.uDim},
   vertexShader:`attribute vec4 ia;attribute vec3 ib;varying vec2 q;varying vec3 c;uniform float uTime;void main(){q=position.xy;c=ib*(.94+.06*sin(uTime*9.+ia.x*7.)*sin(uTime*2.3+ia.z));vec4 v=viewMatrix*vec4(ia.xyz,1.);v.xy+=q*ia.w;v.z+=.5;gl_Position=projectionMatrix*v;}`,
   fragmentShader:`varying vec2 q;varying vec3 c;uniform float uDim;void main(){float r=length(q);float a=pow(max(0.,1.-r),2.4)*.42+pow(max(0.,1.-r*3.2),2.)*.5;gl_FragColor=vec4(c*a*uDim,1.);}`}));
  m.frustumCulled=false;m.renderOrder=5;return m;
}
export function dust(){const n=170,p=new Float32Array(n*3);for(let i=0;i<n*3;i++)p[i]=Math.random();const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));
  const m=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uTime:U.uTime,uP:U.uP,uRes:U.uRes,uDim:U.uDim},
  vertexShader:`uniform float uTime,uDim;uniform vec3 uP;uniform vec2 uRes;varying float a;void main(){vec3 s=vec3(20.,3.,16.);vec3 w=position*s+vec3(uTime*.12+sin(uTime*.3+position.y*20.)*.3,uTime*.04,sin(uTime*.21+position.x*30.)*.4);vec3 o=vec3(uP.x,0.,uP.z)-vec3(s.x*.5,0.,s.z*.5);w=o+mod(w-o,s);a=(.25+.75*position.x)*uDim;vec4 v=viewMatrix*vec4(w,1.);gl_Position=projectionMatrix*v;gl_PointSize=uRes.y*.045/-v.z*(.5+position.z);}`,
  fragmentShader:`varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.86,.66)*smoothstep(1.,0.,r)*.2*a,1.);}`}));m.frustumCulled=false;m.renderOrder=7;return m;}

// ---------- moteur
export class Gfx{
  constructor(cv){
    const r=this.r=new THREE.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance',alpha:false,stencil:false});r.outputColorSpace=THREE.LinearSRGBColorSpace;r.toneMapping=THREE.NoToneMapping;r.setClearColor(BG);r.autoClear=true;r.info.autoReset=false;
    this.scene=new THREE.Scene();this.cam=new THREE.PerspectiveCamera(36,2,.5,80);this.q=2;this.shake=0;this.off=new V3();
    this.sh=new THREE.WebGLRenderTarget(1024,1024,{depthBuffer:true,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});this.sh.depthTexture=new THREE.DepthTexture(1024,1024,THREE.UnsignedIntType);U.uSh.value=this.sh.depthTexture;
    this.sc=new THREE.OrthographicCamera(-13,13,13,-13,.5,34);this.sc.layers.set(1);this.shm=new THREE.MeshBasicMaterial({colorWrite:false,side:THREE.DoubleSide});this.ld=new V3(-.42,1,.34).normalize();
    this.ground=new Ground();this.cones=new Cones();this.parts=new Parts();this.dust=dust();this.fx=new THREE.Group();this.fx.add(this.ground.mesh,this.cones.mesh,this.parts.mesh,this.dust);this.scene.add(this.fx);
    this._v=new V3();this.dl=[];this.scale=1;this.ms=16;this.auto=true;this.lt=0;
    this.beamMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{uTime:U.uTime},vertexShader:`varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`uniform float uTime;varying vec2 q;void main(){float y=abs(q.y-.5)*2.;float a=pow(1.-y,2.)*.9+smoothstep(.22,0.,y)*1.3;gl_FragColor=vec4(vec3(1.,.13,.1)*a*(.85+.15*sin(uTime*30.+q.x*20.)),1.);}`});
  }
  size(w,h){this.w=w;this.h=h;const dpr=Math.min(window.devicePixelRatio||1,[1,1.4,1.8,2.2][this.q]);this.r.setPixelRatio(dpr*this.scale);this.r.setSize(w,h,false);this.cam.aspect=w/h;this.cam.fov=w/h<1.6?40:36;this.cam.updateProjectionMatrix();U.uRes.value.set(this.r.domElement.width,this.r.domElement.height);U.uShOn.value=this.q>0?1:0;this.dust.visible=this.q>0;}
  setQ(q){this.q=q;this.scale=1;if(this.w)this.size(this.w,this.h);}
  // qualité automatique : moyenne glissante du temps d'image
  adapt(ms){this.ms+=(ms-this.ms)*.04;this.lt+=ms;if(!this.auto||this.lt<2500)return;if(this.ms>21&&this.scale>.6){this.scale=Math.max(.6,this.scale-.1);this.lt=0;this.size(this.w,this.h);}else if(this.ms>24&&this.scale<=.6&&this.q>0){this.q--;this.scale=.85;this.lt=0;this.size(this.w,this.h);}else if(this.ms<14.5&&this.scale<1){this.scale=Math.min(1,this.scale+.05);this.lt=0;this.size(this.w,this.h);}else this.lt=1500;}
  light(x,y,z,r,c,i,t=0){this.dl.push({x,y,z,r,c,i,t,T:t});}
  render(dt){
    U.uTime.value+=dt;const P=U.uP.value;U.uCam.value.copy(this.cam.position);
    // lumières dynamiques : les 4 plus fortes près de la vue
    const D=this.dl.map(l=>{const f=l.T?l.t/l.T:1;return[l,l.i*f*f/(1+.02*((l.x-P.x)**2+(l.z-P.z)**2))];}).sort((a,b)=>b[1]-a[1]);
    for(let i=0;i<4;i++){const e=D[i];if(e){const l=e[0],f=l.T?l.t/l.T:1;U.uDL.value[i].set(l.x,l.y,l.z,l.r);U.uDC.value[i].set(l.c[0],l.c[1],l.c[2]).multiplyScalar(l.i*f*f);}else U.uDC.value[i].set(0,0,0);}
    this.dl=this.dl.filter(l=>l.T&&(l.t-=dt)>0);
    this.r.info.reset();
    if(U.uShOn.value){const s=this.sc,tx=26/1024,cx=Math.round(P.x/tx)*tx,cz=Math.round((P.z-1.5)/tx)*tx;s.position.set(cx,0,cz).addScaledVector(this.ld,16);s.lookAt(cx,0,cz);s.updateMatrixWorld();U.uShM.value.multiplyMatrices(s.projectionMatrix,s.matrixWorldInverse);
      this.scene.overrideMaterial=this.shm;this.r.setRenderTarget(this.sh);this.r.clear();this.r.render(this.scene,s);this.r.setRenderTarget(null);this.scene.overrideMaterial=null;}
    const v=this._v||(this._v=new V3());v.set(P.x,P.y+.9,P.z).project(this.cam);U.uPS.value.set(v.x*.5+.5,v.y*.5+.5,.27);
    this.r.render(this.scene,this.cam);
  }
  project(x,y,z,o){const v=this._v;v.set(x,y,z).project(this.cam);o.x=(v.x*.5+.5)*this.w;o.y=(.5-v.y*.5)*this.h;o.on=v.z<1&&Math.abs(v.x)<1.08&&Math.abs(v.y)<1.1;return o;}
}
