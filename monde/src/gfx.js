// Rendu : lumière du ciel en temps réel + lampes précalculées, deux cartes d'ombre, brume, particules
import * as THREE from 'three';
import {clamp,lerp} from './u.js';
export const V3=THREE.Vector3;
const v3=(x=0,y=0,z=0)=>({value:new V3(x,y,z)});
const white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
export const U={uTime:{value:0},uExp:{value:1},uSun:v3(.4,.8,.3),uSunC:v3(1,1,1),uSkyT:v3(.3,.5,.7),uSkyB:v3(.3,.3,.25),uFogC:v3(.5,.6,.65),uFogS:v3(1,.7,.4),uFog:{value:new THREE.Vector4(.0016,.035,-10,0)},
  uNight:{value:0},uWet:{value:0},uCam:v3(),uP:v3(),uRes:{value:new THREE.Vector2(1,1)},uAlarm:{value:0},uEcho:{value:0},uWind:{value:new THREE.Vector4(.8,.6,1,0)},uCloud:{value:.4},
  uSh:{value:white},uShM:{value:new THREE.Matrix4()},uSh2:{value:white},uShM2:{value:new THREE.Matrix4()},uShOn:{value:0},
  uDL:{value:[0,1,2,3].map(()=>new THREE.Vector4(0,0,0,1))},uDC:{value:[0,1,2,3].map(()=>new V3())},uDet:{value:null},uNz:{value:white},uSat:{value:1.06}};
export const HEAD='precision highp float;precision highp sampler2DArray;\n';
export const COM=`
uniform float uTime,uExp,uNight,uWet,uAlarm,uEcho,uShOn,uCloud,uSat;uniform vec3 uSun,uSunC,uSkyT,uSkyB,uFogC,uFogS,uCam;uniform vec4 uFog,uDL[4];uniform vec3 uDC[4];uniform vec2 uRes;
uniform sampler2D uSh,uSh2,uNz;uniform mat4 uShM,uShM2;
float dith(vec2 q){return fract(52.9829189*fract(dot(floor(q),vec2(.06711056,.00583715))));}
vec3 dynL(vec3 p,vec3 n){vec3 s=vec3(0.);for(int i=0;i<4;i++){vec3 d=uDL[i].xyz-p;float r=length(d);float a=max(0.,1.-r/uDL[i].w);s+=uDC[i]*a*a*(.3+.7*max(0.,dot(n,d/max(r,.001))));}return s;}
float shad(vec3 w,vec3 n){if(uShOn<.5)return 1.;
 vec4 q=uShM*vec4(w+n*.05,1.);vec3 s=q.xyz*.5+.5;vec2 e=abs(q.xy);float a=1.,m=max(e.x,e.y);
 if(m<.97&&s.z<1.){float z=s.z-.0012;float r=dith(gl_FragCoord.xy)*6.283;vec2 k=vec2(cos(r),sin(r))*(1.5/2048.),f=vec2(-k.y,k.x);
  a=(step(z,texture(uSh,s.xy+k).r)+step(z,texture(uSh,s.xy-k).r)+step(z,texture(uSh,s.xy+f*1.6).r)+step(z,texture(uSh,s.xy-f*1.6).r))*.25;if(m<.85)return a;}
 vec4 q2=uShM2*vec4(w+n*.35,1.);vec3 s2=q2.xyz*.5+.5;float b=1.;if(max(abs(q2.x),abs(q2.y))<.98&&s2.z<1.){float z=s2.z-.0022;vec2 t=vec2(.7/1024.);b=(step(z,texture(uSh2,s2.xy+t).r)+step(z,texture(uSh2,s2.xy-t).r)+step(z,texture(uSh2,s2.xy+vec2(t.x,-t.y)).r)+step(z,texture(uSh2,s2.xy+vec2(-t.x,t.y)).r))*.25;}
 return m<.97?mix(a,b,smoothstep(.85,.97,m)):b;}
float nuage(vec3 w){vec2 p=w.xz*.0021+vec2(uTime*.0024,uTime*.0011);return mix(1.,smoothstep(.62,.38,texture(uNz,p).r*.75+texture(uNz,p*3.1).r*.25),uCloud*.75);}
vec3 fog(vec3 c,vec3 w){vec3 d=w-uCam;float L=length(d);d/=max(L,.01);float h=uFog.y;float f=uFog.x*exp(-max(0.,uCam.y-uFog.z)*h)*(abs(d.y)>.001?(1.-exp(-L*d.y*h))/(d.y*h):L);f=1.-exp(-f);
 float s=max(0.,dot(d,uSun));return mix(c,uFogC+uFogS*(s*s*s*s*.75+pow(s,32.)*.9),clamp(f,0.,1.));}
vec3 fin(vec3 c){c*=uExp;float l=dot(c,vec3(.3,.59,.11));c=max(vec3(0.),mix(vec3(l),c,uSat));c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));
 float g=dot(c,vec3(.33));c=mix(c,vec3(.05,.2,.19)+g*vec3(.42,.95,.86),uEcho*.7);return c+(dith(gl_FragCoord.xy)-.5)/255.;}
// ciel + soleil sur une surface ; v = visibilité du ciel, s = ombre
vec3 jour(vec3 n,float v,float s){float d=max(0.,dot(n,uSun));vec3 a=mix(uSkyB,uSkyT,n.y*.5+.5);return a*v*(.35+.65*v)+uSunC*d*s;}
`;
const DET=`uniform sampler2DArray uDet;`;
// structures et décors fixes : lm = carte de lumière, sinon lumière par sommet
function stat(lm,ext,tex){
  return new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,uniforms:{...U,uLM:{value:tex||white},uK:{value:ext?1:0}},
  vertexShader:HEAD+`in vec3 position;in vec4 normal;in vec4 color;in vec2 uv;${lm?'in vec2 uv1;out vec2 vL;':'in vec4 light;out vec4 vL;'}uniform mat4 viewMatrix,projectionMatrix;out vec3 vW,vN,vC;out float vE;out vec2 vU;flat out float vLay;
  void main(){vW=position;vN=normal.xyz;vC=color.rgb*color.rgb;vE=color.a;vU=uv/256.;vLay=floor(normal.w*127.+.5);vL=${lm?'uv1':'light'};gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
  fragmentShader:HEAD+COM+DET+`in vec3 vW,vN,vC;in float vE;in vec2 vU;flat in float vLay;in ${lm?'vec2':'vec4'} vL;uniform float uK;${lm?'uniform sampler2D uLM;':''}out vec4 o;
  void main(){vec4 t=texture(uDet,vec3(vU,vLay));vec3 a=vC*mix(vec3(1.),t.rgb*t.rgb*2.,.78);vec3 n=normalize(vN);vec4 l=${lm?'texture(uLM,vL)':'vL'};
  vec3 T=abs(n.y)>.7?vec3(1.,0.,0.):normalize(vec3(n.z,0.,-n.x)),B=cross(n,T);vec2 g=vec2(dFdx(t.a),dFdy(t.a));g*=min(1.,.32/max(length(g),1e-4));vec3 nb=normalize(n+(T*g.x+B*g.y)*1.1);
  vec3 lamp=l.rgb*l.rgb*4.*mix(1.,.12+.88*uNight,uK);float s=l.a>.02?shad(vW,n):0.;s*=uK>.5?nuage(vW):1.;
  float up=smoothstep(.55,.95,n.y)*l.a;float wet=uWet*up;a*=1.-.38*wet;
  vec3 L=lamp+jour(nb,l.a,s)+vec3(.007,.011,.013);vec3 v=normalize(uCam-vW);
  float gl=(1.-t.a)*(vLay>4.5&&vLay<6.5||vLay>.5&&vLay<3.5?.6:.14)+wet*.8;float sp=pow(max(0.,dot(nb,normalize(v+uSun))),mix(22.,90.,wet));
  vec3 c=a*(L+dynL(vW,nb))+uSunC*s*sp*gl*.5+lamp*gl*pow(1.-max(0.,dot(nb,v)),3.)*.35+uSkyT*l.a*gl*pow(1.-max(0.,dot(nb,v)),4.)*.5;
  c+=a*vec3(.9,.06,.05)*uAlarm*(.4+.4*sin(uTime*5.+vW.x*.12))*(1.-uK*.6);
  float em=vE*mix(1.,.15+.85*uNight,uK);c=mix(c,vC*vC*4.5+vC*1.5,em);o=vec4(fin(fog(c,vW)),1.);}`});
}
export const matStat=(lot,lm)=>stat(lot==='ext'||lot==='int',lot==='ext'||lot==='gros',lm);
// vitres : reflet du ciel qui monte aux angles rasants, lueur intérieure la nuit
export const matVerre=()=>new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{...U},
  vertexShader:HEAD+`in vec3 position;in vec4 normal;in vec4 light;uniform mat4 viewMatrix,projectionMatrix;out vec3 vW,vN;out vec4 vL;void main(){vW=position;vN=normal.xyz;vL=light;gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`,
  fragmentShader:HEAD+COM+`in vec3 vW,vN;in vec4 vL;out vec4 o;void main(){vec3 n=normalize(vN);vec3 v=normalize(uCam-vW);if(dot(n,v)<0.)n=-n;float f=pow(1.-max(0.,dot(n,v)),4.);vec3 r=reflect(-v,n+vec3(sin(vW.y*2.1+vW.x)*.012,cos(vW.x*1.7+vW.z*1.3)*.012,0.));
  vec3 c=mix(uSkyB,uSkyT,smoothstep(-.1,.5,r.y))*vL.a;float s=vL.a>.02?shad(vW,n):0.;float g=pow(max(0.,dot(r,uSun)),180.)*s;c+=uSunC*g*2.;o=vec4(fin(fog(c,vW)),clamp(.10+.62*f*vL.a+g,0.,.9));}`});
// objets mobiles (géométrie quantifiée 1/2000)
export function dynMat(o={}){
  return new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,transparent:!!o.transparent,side:o.double?THREE.DoubleSide:THREE.FrontSide,uniforms:{...U,uL:v3(.1,.1,.1),uV:{value:1},uHi:{value:new THREE.Vector4()},uDark:{value:0}},
  vertexShader:HEAD+`in vec4 position;in vec4 normal;in vec4 color;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;out vec3 vW,vN,vC;out float vE;out vec2 vU;flat out float vLay;
  void main(){vec4 w=modelMatrix*vec4(position.xyz,1.);vW=w.xyz;vN=mat3(modelMatrix)*normal.xyz;vC=color.rgb*color.rgb;vE=color.a;vU=uv/256.;vLay=position.w;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:HEAD+COM+DET+`in vec3 vW,vN,vC;in float vE;in vec2 vU;flat in float vLay;uniform vec3 uL;uniform vec4 uHi;uniform float uV,uDark;out vec4 o;
  void main(){vec4 t=texture(uDet,vec3(vU,vLay));vec3 a=vC*t.rgb*t.rgb*2.;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;vec3 v=normalize(uCam-vW);float s=uV>.02?shad(vW,n):0.;
  vec3 c=a*(uL*(.75+.35*n.y)+jour(n,uV,s)+dynL(vW,n)+.01);float r=pow(1.-max(0.,dot(n,v)),3.);c+=(uSunC*s*pow(max(0.,dot(n,normalize(v+uSun))),34.)+uL*.2*r+uSkyT*uV*r*.35)*.4;
  c=mix(c,vC*vC*4.+vC*1.4,vE*(1.-uDark));c+=uHi.rgb*uHi.a*(.12+r*1.6);o=vec4(fin(fog(c,vW)),1.);}`});
}
const SKV=`#include <common>
  #include <skinning_pars_vertex>
  varying vec3 vW,vN;varying vec2 vT;void main(){
  #include <skinbase_vertex>
  #include <beginnormal_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.);vW=w.xyz;vN=mat3(modelMatrix)*objectNormal;vT=uv;gl_Position=projectionMatrix*viewMatrix*w;}`;
export function charMat(map){
  return new THREE.ShaderMaterial({uniforms:{...U,map:{value:map},uL:v3(.1,.1,.1),uV:{value:1},uHi:{value:new THREE.Vector4()},uFade:{value:1},uVar:v3(1,1,1)},vertexShader:SKV,
  fragmentShader:COM+`uniform sampler2D map;uniform vec3 uL,uVar;uniform vec4 uHi;uniform float uFade,uV;varying vec3 vW,vN;varying vec2 vT;
  void main(){if(uFade<1.&&dith(gl_FragCoord.xy)>uFade)discard;vec3 a=texture2D(map,vT).rgb*uVar;vec3 n=normalize(vN),v=normalize(uCam-vW);float s=uV>.02?shad(vW,n):0.;
  float d=dot(n,uSun);float k=smoothstep(-.18,.9,d);vec3 amb=mix(uSkyB,uSkyT,n.y*.5+.5)*uV;
  vec3 c=a*(uL*(.7+.45*n.y)+amb*(.4+.6*uV)+uSunC*k*mix(s,1.,.06*uV)*vec3(1.04,1.,.96)+uSunC*uV*s*.07*vec3(1.,.4,.25)*(1.-k)+dynL(vW,n)*1.1+.012);
  float f=pow(1.-max(0.,dot(n,v)),2.6);float back=pow(max(0.,dot(-v,uSun)),2.);c+=(amb*.55+uSunC*uV*(.08+back*.9*s)+uL*.5+.006)*f*smoothstep(-.5,.6,n.y+.3);
  c+=(uSunC*s*.14+uL*.08)*pow(max(0.,dot(n,normalize(v+uSun))),24.);c+=a*vec3(.9,.06,.05)*uAlarm*(.3+.3*sin(uTime*5.))*(1.-uV);
  c+=uHi.rgb*uHi.a*(.05+f*1.5);gl_FragColor=vec4(fin(fog(c,vW)),1.);}`});
}
export const xrayMat=c=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:false,blending:THREE.AdditiveBlending,uniforms:{uEcho:U.uEcho,uTime:U.uTime,uC:v3(...c)},vertexShader:SKV,
  fragmentShader:`uniform float uEcho,uTime;uniform vec3 uC;varying vec3 vW,vN;varying vec2 vT;void main(){float f=1.-abs(dot(normalize(vN),normalize(cameraPosition-vW)));float l=.6+.4*sin(vW.y*40.-uTime*6.);gl_FragColor=vec4(uC*(pow(f,1.6)*1.1+.12)*l*uEcho,1.);}`});
// ---------- marques au sol (ombres douces lointaines, anneaux, ondes)
const GN=96;
export class Ground{
  constructor(){const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,0,-1,1,0,-1,1,0,1,-1,0,1]),3));g.setIndex([0,2,1,0,3,2]);
    this.a=new THREE.InstancedBufferAttribute(new Float32Array(GN*4),4);this.b=new THREE.InstancedBufferAttribute(new Float32Array(GN*4),4);this.c=new THREE.InstancedBufferAttribute(new Float32Array(GN*4),4);this.d=new THREE.InstancedBufferAttribute(new Float32Array(GN*3),3);
    for(const[k,v]of[['ia',this.a],['ib',this.b],['ic',this.c],['id',this.d]]){v.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,v);}
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6,uniforms:{uTime:U.uTime},
    vertexShader:`attribute vec4 ia,ib,ic;attribute vec3 id;varying vec2 q;varying vec4 vb,vc;void main(){q=position.xz;vb=ib;vc=ic;float c=cos(ib.x),s=sin(ib.x);vec2 p=q*ia.w;p=vec2(c*p.x+s*p.y,-s*p.x+c*p.y);float y=-(id.x*p.x+id.z*p.y)/max(id.y,.2);vec4 v=viewMatrix*vec4(ia.x+p.x,ia.y+y,ia.z+p.y,1.);v.z+=.04-v.z*.004;gl_Position=projectionMatrix*v;}`,
    fragmentShader:`uniform float uTime;varying vec2 q;varying vec4 vb,vc;void main(){float r=length(q),a=0.;int t=int(vb.y+.5);
     if(t==0){a=smoothstep(1.,.1,r);a*=a*vc.a;gl_FragColor=vec4(0.,0.,0.,a);return;}
     if(t==1){a=smoothstep(.09,0.,abs(r-.88))+smoothstep(1.,0.,r)*.12;}
     if(t==4){float g=atan(q.x,-q.y)/6.2831+.5;a=smoothstep(.1,.02,abs(r-.86))*(g<vb.z?1.:.2);}
     if(t==5){a=smoothstep(.09,0.,abs(r-vb.z))*(1.-vb.z)*1.5+smoothstep(vb.z,vb.z-.5,r)*step(r,vb.z)*.25*(1.-vb.z);}
     if(t==6){float g=atan(q.x,q.y);float w=r+.07*sin(g*5.+vb.x*9.)+.05*sin(g*11.+1.3+vb.x*4.);if(w>1.){gl_FragColor=vec4(0.);return;}
      vec2 u=q*mix(5.2,2.6,smoothstep(0.,1.,r))+vb.x*7.;vec2 ip=floor(u),fp=fract(u);float f1=9.,f2=9.;float id=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 o=vec2(float(i),float(j));vec2 s=ip+o;vec2 h=fract(sin(vec2(dot(s,vec2(127.1,311.7)),dot(s,vec2(269.5,183.3))))*43758.5);float d=length(o+h-fp);if(d<f1){f2=f1;f1=d;id=h.x;}else if(d<f2)f2=d;}
      float e=f2-f1;float lw=mix(.13,.015,smoothstep(.05,1.,w));float cr=smoothstep(lw,lw*.3,e)*smoothstep(1.,.55,w+id*.3);float cre=smoothstep(.36,.0,w);float pl=(id-.5)*.22*smoothstep(.75,.2,w);
      float k=clamp(cr*.8+cre*.42+max(pl,0.)+smoothstep(1.,.2,w)*.1,0.,.9)*vc.a;float lu=(smoothstep(lw*2.2,lw,e)*(1.-cr)*smoothstep(.8,.3,w)*.12+max(-pl,0.)*.35)*vc.a;gl_FragColor=vec4(vec3(.62,.58,.5)*lu,k);return;}
     a*=vc.a;gl_FragColor=vec4(vc.rgb*a,0.);}`});
    this.mesh=new THREE.Mesh(g,m);this.mesh.frustumCulled=false;this.mesh.renderOrder=3;this.n=0;this.g=g;}
  begin(){this.n=0;}
  // 0 ombre, 1 anneau, 4 jauge, 5 onde, 6 impact fissuré
  add(t,x,y,z,s,c,a=1,p=0,n=null,rot=0){if(this.n>=GN)return;const i=this.n++;this.a.array.set([x,y,z,s],i*4);this.b.array.set([rot,t,p,1],i*4);this.c.array.set([c[0],c[1],c[2],a],i*4);this.d.array.set(n||[0,1,0],i*3);}
  end(){this.g.instanceCount=this.n;this.a.needsUpdate=this.b.needsUpdate=this.c.needsUpdate=this.d.needsUpdate=true;this.mesh.visible=this.n>0;}
}
// ---------- particules
const PN=520;
export class Parts{
  constructor(){const g=this.g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);
    this.a=new THREE.InstancedBufferAttribute(new Float32Array(PN*4),4);this.b=new THREE.InstancedBufferAttribute(new Float32Array(PN*4),4);this.c=new THREE.InstancedBufferAttribute(new Float32Array(PN*4),4);
    for(const[k,v]of[['ia',this.a],['ib',this.b],['ic',this.c]]){v.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,v);}
    this.mesh=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,uniforms:{uExp:U.uExp,uSunC:U.uSunC,uSkyT:U.uSkyT},
     vertexShader:`attribute vec4 ia,ib,ic;varying vec2 q;varying vec4 c;varying float t;void main(){q=position.xy;c=ib;t=ic.y;vec4 v=viewMatrix*vec4(ia.xyz,1.);
       if(t>2.5){vec3 d=(viewMatrix*vec4(ic.x,ic.z,ic.w,0.)).xyz;float l=length(d);d=l>.01?d/l:vec3(0.,1.,0.);vec3 s=normalize(cross(d,vec3(0.,0.,1.))+1e-4);v.xyz+=d*q.y*ia.w*min(6.,1.+l*.12)+s*q.x*ia.w*.35;}
       else{float s=sin(ic.x),k=cos(ic.x);v.xy+=vec2(k*q.x-s*q.y,s*q.x+k*q.y)*ia.w;}gl_Position=projectionMatrix*v;}`,
     fragmentShader:`varying vec2 q;varying vec4 c;varying float t;uniform float uExp;uniform vec3 uSunC,uSkyT;void main(){float r=length(q);float a;if(t<.5){a=smoothstep(1.,0.,r);a*=a;gl_FragColor=vec4(c.rgb*a*c.a,0.);}
      else if(t<1.5){float n=.75+.25*sin(q.x*5.+q.y*3.)*sin(q.y*6.-q.x*2.);a=smoothstep(1.,.1,r)*n*c.a;vec3 l=c.rgb*(uSkyT*1.1+uSunC*.45+.03)*uExp;l=pow(l/(l+.6),vec3(1./2.2))*1.05;gl_FragColor=vec4(l*a,a);}
      else if(t<2.5){a=step(max(abs(q.x)*1.2+abs(q.y)*.5,abs(q.y)),.8)*c.a;vec3 l=c.rgb*(uSkyT+uSunC*.6+.04)*uExp;gl_FragColor=vec4(pow(l/(l+.6),vec3(1./2.2))*a*(.8+.3*q.y),a);}
      else{a=smoothstep(1.,0.,abs(q.x))*smoothstep(1.,.2,abs(q.y));gl_FragColor=vec4(c.rgb*a*c.a*1.4,0.);}}`}));
    this.mesh.frustumCulled=false;this.mesh.renderOrder=6;this.L=[];}
  // k : 0 lueur, 1 fumée, 2 éclat, 3 trait orienté par la vitesse
  add(o){if(this.L.length>=PN)this.L.shift();o.T=o.t;this.L.push(o);}
  burst(n,f){for(let i=0;i<n;i++)this.add(f(i));}
  update(dt,sol){const A=this.a.array,B=this.b.array,C=this.c.array;let n=0;const L=this.L;
    for(let i=0;i<L.length;i++){const o=L[i];o.t-=dt;if(o.t<=0)continue;const d=Math.exp(-(o.d||0)*dt);o.vx*=d;o.vy*=d;o.vz*=d;o.vy-=(o.g||0)*dt;o.x+=o.vx*dt;o.y+=o.vy*dt;o.z+=o.vz*dt;if(o.g&&o.sol!==undefined&&o.y<o.sol+.04){o.y=o.sol+.04;o.vy*=-.35;o.vx*=.6;o.vz*=.6;o.vr=0;}o.r=(o.r||0)+(o.vr||0)*dt;
      const k=1-o.t/o.T,s=o.s+((o.s1??o.s)-o.s)*k,al=(o.a??1)*(k<.12&&o.k===1?k/.12:1-k*k);L[n]=o;A.set([o.x,o.y,o.z,s],n*4);B.set([o.c[0],o.c[1],o.c[2],al],n*4);if(o.k===3)C.set([o.vx,3,o.vy,o.vz],n*4);else C.set([o.r,o.k||0,0,0],n*4);n++;}
    L.length=n;this.g.instanceCount=n;this.mesh.visible=n>0;this.a.needsUpdate=this.b.needsUpdate=this.c.needsUpdate=true;}
}
// ---------- halos des lampes
export function halos(L){const n=L.length,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);
  const a=new Float32Array(n*4),c=new Float32Array(n*4),q=new THREE.Color();L.forEach((l,i)=>{a.set([l[0],l[1],l[2],Math.min(2.2,.55+l[3]/140)],i*4);q.set(l[4]);c.set([q.r,q.g,q.b,l[5]?1:0],i*4);});g.setAttribute('ia',new THREE.InstancedBufferAttribute(a,4));g.setAttribute('ib',new THREE.InstancedBufferAttribute(c,4));g.instanceCount=n;
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{uTime:U.uTime,uNight:U.uNight,uCam:U.uCam},
   vertexShader:`attribute vec4 ia,ib;varying vec2 q;varying vec3 c;uniform float uTime,uNight;uniform vec3 uCam;void main(){q=position.xy;float d=length(uCam-ia.xyz);float k=mix(1.,uNight,ib.w);c=ib.rgb*k*(.95+.05*sin(uTime*9.+ia.x*7.))*(1.-smoothstep(60.,ib.w>.5?420.:90.,d));vec4 v=viewMatrix*vec4(ia.xyz,1.);v.xy+=q*(ia.w+d*.006);v.z+=.35;gl_Position=dot(c,c)<.0004?vec4(2.,2.,2.,1.):projectionMatrix*v;}`,
   fragmentShader:`varying vec2 q;varying vec3 c;void main(){float r=length(q);float a=pow(max(0.,1.-r),2.6)*.36+pow(max(0.,1.-r*3.2),2.)*.5;gl_FragColor=vec4(c*a,1.);}`}));
  m.frustumCulled=false;m.renderOrder=5;return m;}
// ---------- moteur
export class Gfx{
  constructor(cv){const r=this.r=new THREE.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance',alpha:false,stencil:false});r.outputColorSpace=THREE.LinearSRGBColorSpace;r.toneMapping=THREE.NoToneMapping;r.setClearColor(0x050d10);r.info.autoReset=false;r.sortObjects=true;
    this.scene=new THREE.Scene();this.scene.matrixWorldAutoUpdate=true;this.cam=new THREE.PerspectiveCamera(62,2,.12,2400);this.q=2;
    const T=(n)=>{const t=new THREE.WebGLRenderTarget(n,n,{depthBuffer:true,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});t.depthTexture=new THREE.DepthTexture(n,n,THREE.UnsignedIntType);return t;};
    this.s1=T(2048);this.s2=T(1024);U.uSh.value=this.s1.depthTexture;U.uSh2.value=this.s2.depthTexture;this.c1=new THREE.OrthographicCamera(-30,30,30,-30,1,220);this.c1.layers.set(1);this.c2=new THREE.OrthographicCamera(-190,190,190,-190,1,700);this.c2.layers.set(2);this.shm=new THREE.MeshBasicMaterial({colorWrite:false,side:THREE.DoubleSide});this.shs=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,colorWrite:false,side:THREE.DoubleSide,vertexShader:'in vec3 position;uniform mat4 viewMatrix,projectionMatrix;void main(){gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',fragmentShader:'precision mediump float;out vec4 o;void main(){o=vec4(1.);}'});this.t2=0;this.p2=new V3(1e9,0,0);
    this.ground=new Ground();this.parts=new Parts();this.scene.add(this.ground.mesh,this.parts.mesh);this.dl=[];this.scale=1;this.ms=16;this.auto=true;this.lt=0;this._v=new V3();this._d=new V3();}
  size(w,h){this.w=w;this.h=h;const dpr=Math.min(window.devicePixelRatio||1,[1,1.25,1.6,2.2][this.q]);this.r.setPixelRatio(dpr*this.scale);this.r.setSize(w,h,false);this.cam.aspect=w/h;this.cam.updateProjectionMatrix();U.uRes.value.set(this.r.domElement.width,this.r.domElement.height);U.uShOn.value=this.q>0?1:0;}
  setQ(q){this.q=q;this.scale=1;this.onq?.(q);if(this.w)this.size(this.w,this.h);}
  adapt(ms){if(ms>200)return;this.ms+=(ms-this.ms)*.04;this.lt+=ms;if(!this.auto||this.lt<2500)return;if(this.ms>21&&this.scale>.6){this.scale=Math.max(.6,this.scale-.1);this.lt=0;this.size(this.w,this.h);}else if(this.ms>24&&this.scale<=.6&&this.q>0){this.setQ(this.q-1);this.scale=.85;this.lt=0;this.size(this.w,this.h);}else if(this.ms<14.5&&this.scale<1){this.scale=Math.min(1,this.scale+.05);this.lt=0;this.size(this.w,this.h);}else this.lt=1500;}
  light(x,y,z,r,c,i,t=0){this.dl.push({x,y,z,r,c,i,t,T:t});}
  ombre(cam,half,cx,cy,cz,far,rt,M){const s=cam,tx=half*2/rt.width,d=U.uSun.value;s.position.set(0,0,0);s.up.set(0,1,0);if(Math.abs(d.y)>.99)s.up.set(0,0,1);s.lookAt(-d.x,-d.y,-d.z);s.updateMatrixWorld();const v=this._v.set(cx,cy,cz).applyMatrix4(s.matrixWorldInverse);v.x=Math.round(v.x/tx)*tx;v.y=Math.round(v.y/tx)*tx;v.applyMatrix4(s.matrixWorld);s.position.copy(v).addScaledVector(d,far*.5);s.updateMatrixWorld();M.value.multiplyMatrices(s.projectionMatrix,s.matrixWorldInverse);
    const r=this.r;this.scene.overrideMaterial=this.shm;r.setRenderTarget(rt);r.clear();r.render(this.scene,s);const L=s.layers.mask;s.layers.set(L===2?3:4);this.scene.overrideMaterial=this.shs;r.autoClear=false;r.render(this.scene,s);r.autoClear=true;s.layers.mask=L;r.setRenderTarget(null);this.scene.overrideMaterial=null;}
  render(dt){U.uTime.value+=dt;const P=U.uP.value;U.uCam.value.copy(this.cam.position);
    const D=this.dl.map(l=>{const f=l.T?l.t/l.T:1;return[l,l.i*f*f/(1+.02*((l.x-P.x)**2+(l.z-P.z)**2))];}).sort((a,b)=>b[1]-a[1]);
    for(let i=0;i<4;i++){const e=D[i];if(e){const l=e[0],f=l.T?l.t/l.T:1;U.uDL.value[i].set(l.x,l.y,l.z,l.r);U.uDC.value[i].set(l.c[0],l.c[1],l.c[2]).multiplyScalar(l.i*f*f);}else U.uDC.value[i].set(0,0,0);}
    this.dl=this.dl.filter(l=>l.T&&(l.t-=dt)>0);this.r.info.reset();
    if(U.uShOn.value){const c=this.cam;c.getWorldDirection(this._d);this._d.y=0;this._d.normalize();const cx=P.x+this._d.x*14,cz=P.z+this._d.z*14;this.ombre(this.c1,30,cx,P.y,cz,220,this.s1,U.uShM);
      this.t2-=dt;if(this.t2<=0||Math.hypot(this.p2.x-P.x,this.p2.z-P.z)>28||this.force2){this.force2=0;this.t2=this.q>1?1:3;this.p2.copy(P);this.ombre(this.c2,190,P.x+this._d.x*60,P.y*.5,P.z+this._d.z*60,700,this.s2,U.uShM2);}}
    this.r.render(this.scene,this.cam);}
  project(x,y,z,o){const v=this._v;v.set(x,y,z).applyMatrix4(this.cam.matrixWorldInverse);const front=v.z<0;v.applyMatrix4(this.cam.projectionMatrix);o.x=(v.x*.5+.5)*this.w;o.y=(.5-v.y*.5)*this.h;o.f=front;o.on=front&&Math.abs(v.x)<1.04&&Math.abs(v.y)<1.04;return o;}
}
