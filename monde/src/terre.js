// Relief, eau, herbe, végétation instanciée et lots construits
import * as THREE from 'three';
import {U,V3,HEAD,COM,matStat,halos} from './gfx.js';
import {clamp,lerp,rng} from './u.js';
const attr=(buf,o,n,stride,ext)=>{ // tampon entrelacé partagé, sans copie
  const f=new THREE.InterleavedBuffer(new Float32Array(buf,o,n*stride/4),stride/4),A={};A.position=new THREE.InterleavedBufferAttribute(f,3,0);
  const i8=new THREE.InterleavedBuffer(new Int8Array(buf,o,n*stride),stride);A.normal=new THREE.InterleavedBufferAttribute(i8,4,12,true);const u8=new THREE.InterleavedBuffer(new Uint8Array(buf,o,n*stride),stride);A.color=new THREE.InterleavedBufferAttribute(u8,4,16,true);
  const i16=new THREE.InterleavedBuffer(new Int16Array(buf,o,n*stride/2),stride/2);A.uv=new THREE.InterleavedBufferAttribute(i16,2,10);
  if(ext==='uv1')A.uv1=new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Uint16Array(buf,o,n*stride/2),stride/2),2,12,true);else A.light=new THREE.InterleavedBufferAttribute(u8,4,24,true);return A;};
const TERR=`uniform sampler2DArray uDet;uniform sampler2D uMsk;
 vec3 sol(vec3 w,vec3 n,out float ht,out vec3 mk){vec2 q=(w.xz+512.)/1024.;mk=texture(uMsk,q).rgb;float nz=texture(uNz,w.xz*.013).r,n2=texture(uNz,w.xz*.09).r;vec2 u=w.xz*.33;
  float roc=smoothstep(.80,.66,n.y+(n2-.5)*.16),ne=smoothstep(.45,.62,mk.b+(n2-.5)*.4)*smoothstep(.45,.75,n.y),ch=smoothstep(.35,.62,mk.g+(n2-.5)*.25);
  vec4 h=texture(uDet,vec3(u,10.)),t=texture(uDet,vec3(u*.9,12.));vec3 r2=abs(n);vec2 ru=r2.x>r2.z?w.zy:w.xy;vec4 r=mix(texture(uDet,vec3(ru*.17,11.)),texture(uDet,vec3(w.xz*.17,11.)),smoothstep(.55,.8,n.y));
  vec3 ch0=h.rgb*h.rgb*2.*mix(vec3(.085,.125,.045),vec3(.19,.185,.065),smoothstep(.3,.75,nz));ch0=mix(ch0,vec3(.05,.095,.055)*h.rgb*h.rgb*2.,smoothstep(.55,.2,nz)*.6);
  vec3 te=t.rgb*t.rgb*2.*mix(vec3(.155,.115,.075),vec3(.12,.10,.08),n2);vec3 c=mix(te,ch0,smoothstep(.25,.55,mk.r+(h.a-.5)*.5));ht=mix(t.a,h.a,mk.r);
  vec3 rc=r.rgb*r.rgb*2.*mix(vec3(.17,.165,.15),vec3(.25,.225,.185),nz)*(.82+.26*texture(uNz,vec2(w.y*.017+nz*.09,(w.x+w.z)*.0011)).r);c=mix(c,rc,roc);ht=mix(ht,r.a,roc);
  if(ch>.01){vec4 g=texture(uDet,vec3(u*.8,17.));c=mix(c,g.rgb*g.rgb*2.*vec3(.20,.185,.16),ch*(1.-roc*.6));ht=mix(ht,g.a,ch);}
  if(ne>.01){vec4 g=texture(uDet,vec3(u*.6,16.));c=mix(c,g.rgb*g.rgb*2.*vec3(.62,.68,.72),ne);}
  float bord=smoothstep(-22.6,-24.2,w.y);c*=1.-.5*bord;return c;}`;
const multi=(g,mt,n)=>{const m=new THREE.Mesh(g,mt);m.frustumCulled=false;m.matrixAutoUpdate=false;m.isBatchedMesh=true;m._multiDrawInstances=null;m._matricesTexture=m._indirectTexture=m._colorsTexture=null;m._multiDrawStarts=new Int32Array(n);m._multiDrawCounts=new Int32Array(n);m._multiDrawCount=0;return m;};
export class Terre{
  constructor(gfx,phys){this.gfx=gfx;this.ph=phys;this.g=new THREE.Group();gfx.scene.add(this.g);this.msh=[];this.lampes=[];this.zones=[];this.ents=[];this.uMsk={value:null};this.q=2;}
  relief(J,buf,msk){const n=J.n,R=new Uint16Array(buf),H=new Float32Array(n*n);for(let i=0;i<n*n;i++)H[i]=J.hmin+R[i]/65535*(J.hmax-J.hmin);this.ph.terrain(J,H);this.H=H;this.J=J;
    const t=new THREE.Texture(msk);t.flipY=false;t.colorSpace=THREE.NoColorSpace;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.needsUpdate=true;this.uMsk.value=t;
    const c=document.createElement('canvas');c.width=c.height=1024;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(msk,0,0,1024,1024);this.mk=x.getImageData(0,0,1024,1024).data;
    const hf=new Uint16Array(n*n);for(let i=0;i<n*n;i++)hf[i]=THREE.DataUtils.toHalfFloat(H[i]);const ht=new THREE.DataTexture(hf,n,n,THREE.RedFormat,THREE.HalfFloatType);ht.minFilter=ht.magFilter=THREE.LinearFilter;ht.needsUpdate=true;this.uH={value:ht};
    const N=new Int8Array(n*n*4),q=[0,0,0];for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x0=J.x0+i*J.pas,z0=J.z0+j*J.pas;this.ph.norm(x0,z0,q);const k=(j*n+i)*4;N[k]=q[0]*127;N[k+1]=q[1]*127;N[k+2]=q[2]*127;}
    // occlusion large du relief (creux plus sombres)
    const B=16,m=Math.ceil(n/B)+1,avg=new Float32Array(m*m);for(let j=0;j<m;j++)for(let i=0;i<m;i++){let s=0,c=0;for(let b=-12;b<=12;b+=4)for(let a=-12;a<=12;a+=4){const I=clamp(i*B+a,0,n-1),K=clamp(j*B+b,0,n-1);s+=H[K*n+I];c++;}avg[j*m+i]=s/c;}
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){const u=i/B,v=j/B,a=u|0,b=v|0,fu=u-a,fv=v-b;const A=lerp(lerp(avg[b*m+a],avg[b*m+a+1],fu),lerp(avg[(b+1)*m+a],avg[(b+1)*m+a+1],fu),fv);N[(j*n+i)*4+3]=clamp(1-(A-H[j*n+i])/26,.35,1)*127;}
    const C=32,nc=(n-1)/C;this.idx=[1,2,4,8].map(s=>{const I=[],w=C+1;for(let j=0;j<C;j+=s)for(let i=0;i<C;i+=s){const a=j*w+i,b=a+s,c=a+s*w,d=c+s;I.push(a,c,b,b,c,d);}
      const base=w*w,sk=(f,e)=>{for(let i=0;i<C;i+=s){const a=f(i),b=f(i+s),A=base+e*w+i,Bb=base+e*w+i+s;if(e===0||e===3)I.push(a,b,A,b,Bb,A);else I.push(a,A,b,b,A,Bb);}};sk(i=>i,0);sk(i=>C*w+i,1);sk(i=>i*w,2);sk(i=>i*w+C,3);return I;});
    this.tm=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,uniforms:{...U,uMsk:this.uMsk},vertexShader:HEAD+`in vec3 position;in vec4 normal;uniform mat4 viewMatrix,projectionMatrix;out vec3 vW,vN;out float vA;void main(){vW=position;vN=normal.xyz;vA=normal.w;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
     fragmentShader:HEAD+COM+TERR+`in vec3 vW,vN;in float vA;out vec4 o;void main(){vec3 n=normalize(vN);float h;vec3 mk;vec3 a=sol(vW,n,h,mk);vec2 g=vec2(dFdx(h),dFdy(h));vec3 T=normalize(vec3(n.y,-n.x,0.)),B=cross(n,T);float L=length(uCam-vW);n=normalize(n+(T*g.x+B*g.y)*1.6*smoothstep(60.,10.,L));
      float wet=uWet*smoothstep(.6,.95,n.y);a*=1.-.35*wet;float s=shad(vW,n)*nuage(vW);vec3 v=normalize(uCam-vW);vec3 c=a*(jour(n,vA*(.75+.25*h),s)+dynL(vW,n)+.004);
      c+=uSunC*s*pow(max(0.,dot(n,normalize(v+uSun))),30.)*(.04+wet*.4+mk.b*.18)+uSkyT*wet*pow(1.-max(0.,dot(n,v)),4.)*.5;float tr=pow(max(0.,dot(-v,uSun)),4.)*mk.r*(1.-mk.g);c+=a*uSunC*s*tr*.5;o=vec4(fin(fog(c,vW)),1.);}`});
    this.ch=[];for(let cj=0;cj<nc;cj++)for(let ci=0;ci<nc;ci++){const w=C+1,P=new Float32Array((w*w+4*w)*3),Q=new Int8Array((w*w+4*w)*4);let lo=1e9,hi=-1e9;const put=(k,i,j,dy)=>{const G=(cj*C+j)*n+ci*C+i,h=H[G]+dy;P.set([J.x0+(ci*C+i)*J.pas,h,J.z0+(cj*C+j)*J.pas],k*3);Q.set(N.subarray(G*4,G*4+4),k*4);if(!dy){lo=Math.min(lo,h);hi=Math.max(hi,h);}};
       for(let j=0;j<w;j++)for(let i=0;i<w;i++)put(j*w+i,i,j,0);for(let i=0;i<w;i++){put(w*w+i,i,0,-7);put(w*w+w+i,i,C,-7);put(w*w+2*w+i,0,i,-7);put(w*w+3*w+i,C,i,-7);}
       const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(Q,4,true));const cx=J.x0+(ci+.5)*C*J.pas,cz=J.z0+(cj+.5)*C*J.pas;
       // cellules supprimées : trous et intérieur de l'enceinte
       const cut=this.idx.map((I,l)=>{const O=[];const inR=(i,j)=>{const x=J.x0+(ci*C+i)*J.pas,z=J.z0+(cj*C+j)*J.pas;return x*x+z*z<(this.ph.rIn-2.2)**2;};const T=this.ph.trou;let any=false;for(let q=0;q<I.length;q+=3){const f=k=>k<w*w?[k%w,(k/w)|0]:null;const a=f(I[q]),b=f(I[q+1]),c=f(I[q+2]);if(a&&b&&c){if(inR(...a)&&inR(...b)&&inR(...c)){any=true;continue;}if(l===0&&T.size){const i=Math.min(a[0],b[0],c[0]),j=Math.min(a[1],b[1],c[1]);if(T.has((cj*C+j)*n+ci*C+i)){any=true;continue;}}}else if(this.ph.rIn){const p=I[q]*3,x=P[p],z=P[p+2];if(x*x+z*z<this.ph.rIn**2){any=true;continue;}}O.push(I[q],I[q+1],I[q+2]);}return any?new THREE.BufferAttribute(new Uint16Array(O),1):null;});
       this.ch.push({P,Q,cx,cz,cy:(lo+hi)/2,R:Math.hypot(C*J.pas*.7072,(hi-lo)/2+4),cut,l:-1,trou:!!cut[0]});}
    this.fusionne();}
  // tout le relief dans un seul tampon : un appel de dessin, chaque dalle garde son niveau de détail
  fusionne(){const L=this.ch,nv=L[0].P.length/3,P=new Float32Array(L.length*nv*3),Q=new Int8Array(L.length*nv*4);let ni=0;for(const c of L)for(let l=0;l<4;l++)ni+=(c.cut[l]?c.cut[l].array:this.idx[l]).length;const I=new Uint32Array(ni);let o=0;
    L.forEach((c,k)=>{P.set(c.P,k*nv*3);Q.set(c.Q,k*nv*4);c.p=[];for(let l=0;l<4;l++){const A=c.cut[l]?c.cut[l].array:this.idx[l];for(let q=0;q<A.length;q++)I[o+q]=A[q]+k*nv;c.p.push([o,A.length]);o+=A.length;}c.P=c.Q=c.cut=null;});
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(Q,4,true));g.setIndex(new THREE.BufferAttribute(I,1));g.boundingSphere=new THREE.Sphere(new V3(),1e5);
    const m=this.sol=multi(g,this.tm,L.length);m.layers.enable(4);m.onBeforeRender=(r,s,cam)=>{const fr=this.cadre(cam),sp=this.sp2,S=m._multiDrawStarts,N=m._multiDrawCounts;let n=0;for(const c of L){sp.center.set(c.cx,c.cy,c.cz);sp.radius=c.R;if(!fr.intersectsSphere(sp))continue;const q=c.p[c.l];if(!q[1])continue;S[n]=q[0]*4;N[n++]=q[1];}m._multiDrawCount=n;};this.g.add(m);}
  cadre(cam){const fr=this.f2||(this.f2=new THREE.Frustum()),pm=this.p2m||(this.p2m=new THREE.Matrix4());this.sp2||(this.sp2=new THREE.Sphere());pm.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);return fr.setFromProjectionMatrix(pm);}
  mask(x,z,k){const i=clamp(((x+512)|0),0,1023),j=clamp(((z+512)|0),0,1023);return this.mk[(j*1024+i)*4+k]/255;}
  matiere(x,z){const n=this.ph.norm(x,z,[0,0,0]);if(this.mask(x,z,2)>.5)return'neige';if(n[1]<.74)return'roche';if(this.mask(x,z,1)>.45)return'gravier';return this.mask(x,z,0)>.4?'herbe':'terre';}
  // ----- eau
  eau(y){const g=new THREE.PlaneGeometry(560,620,1,1);g.rotateX(-Math.PI/2);g.translate(-300,y,20);this.wm=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,transparent:true,uniforms:{...U,uH:this.uH,uEau:{value:y}},vertexShader:HEAD+`in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vW;void main(){vW=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
    fragmentShader:HEAD+COM+`in vec3 vW;uniform sampler2D uH;uniform float uEau;out vec4 o;void main(){vec2 q=(vW.xz+512.)/1024.*(512./513.)+.5/513.;float d=uEau-texture(uH,q).r;vec2 p=vW.xz;float t=uTime;
     vec2 a=texture(uNz,p*.021+t*vec2(.011,.006)).rb,b=texture(uNz,p*.057-t*vec2(.013,-.009)).rb,c=texture(uNz,p*.19+t*vec2(.02,.03)).rb;float L=length(uCam-vW);vec2 g=((a-.5)*.5+(b-.5)*.35+(c-.5)*.22*smoothstep(90.,8.,L))*(.35+uWet*.35);vec3 n=normalize(vec3(g.x,1.,g.y));vec3 v=normalize(uCam-vW);float f=.03+.8*pow(1.-max(0.,dot(n,v)),5.);
     vec3 r=reflect(-v,n);vec3 sk=mix(uFogC*.8,uSkyT*1.15,smoothstep(0.,.35,r.y));vec3 deep=mix(vec3(.05,.13,.12),vec3(.006,.022,.026),smoothstep(.3,7.,d))*(uSkyT*1.6+uSunC*.35);float s=shad(vW,vec3(0.,1.,0.));
     vec3 C=mix(deep,sk,f)+uSunC*s*pow(max(0.,dot(r,uSun)),240.)*3.+uSunC*s*pow(max(0.,dot(r,uSun)),24.)*.12;float fo=smoothstep(.75,.0,d+(a.x-.5)*.9+sin(t*.9+a.x*9.)*.12)*smoothstep(.35,.6,b.x+c.x*.5);C=mix(C,(uSkyT+uSunC*s*.6)*.75,fo*.55);C+=dynL(vW,n)*.12;
     o=vec4(fin(fog(C,vW)),clamp(d*1.4+f*.5,.0,1.)*smoothstep(-.02,.12,d));}`});const m=new THREE.Mesh(g,this.wm);m.renderOrder=1;m.matrixAutoUpdate=false;this.g.add(m);this.ym=m;}
  // ----- herbe : touffes qui suivent le joueur
  herbe(N=9000){const R=rng(5),pos=[],ix=[];for(let b=0;b<4;b++){const a=R()*6.28,ox=(R()-.5)*.42,oz=(R()-.5)*.42,h=.55+R()*.5,l=(R()-.5)*.5,w=.028+R()*.014,c=Math.cos(a),s=Math.sin(a),k=pos.length/4;for(const[y,ww]of[[0,1],[.55,.75],[1,0]]){const be=l*y*y;if(ww){pos.push(ox+c*w*ww+s*be,y*h,oz+s*w*ww-c*be,y,ox-c*w*ww+s*be,y*h,oz-s*w*ww-c*be,y);}else pos.push(ox+s*be,y*h,oz-c*be,1);}ix.push(k,k+1,k+2,k+1,k+3,k+2,k+2,k+3,k+4);}
    const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(pos),4));g.setIndex(ix);const s=new Float32Array(N*4);for(let i=0;i<N;i++)s.set([R(),R(),R(),R()],i*4);g.setAttribute('ia',new THREE.InstancedBufferAttribute(s,4));g.instanceCount=N;this.gN=N;
    this.gm=new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,uniforms:{...U,uMsk:this.uMsk,uH:this.uH,uR:{value:34},uIn:{value:this.ph.rIn}},
     vertexShader:HEAD+`in vec4 position,ia;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uMsk,uH,uNz;uniform float uR,uTime,uIn;uniform vec3 uCam,uP;uniform vec4 uWind;out vec3 vW,vN;out float vY,vR;
      float H(vec2 p){return texture(uH,(p+512.)/1024.*(512./513.)+.5/513.).r;}
      void main(){vec2 c=uCam.xz;vec2 o=c-uR;vec2 q=o+mod(ia.xy*uR*2.-o,uR*2.);float d=length(q-c)/uR;vec3 mk=texture(uMsk,(q+512.)/1024.).rgb;float h=H(q),e=.8;vec3 n=normalize(vec3(H(q-vec2(e,0.))-H(q+vec2(e,0.)),2.*e,H(q-vec2(0.,e))-H(q+vec2(0.,e))));
       float k=smoothstep(.35,.6,mk.r+(ia.z-.5)*.35)*(1.-smoothstep(.2,.4,mk.g))*(1.-smoothstep(.2,.5,mk.b))*smoothstep(.74,.82,n.y)*smoothstep(1.,.72,d)*step(uIn,length(q))*step(-23.6,h);
       if(k<.05){gl_Position=vec4(2.,2.,2.,1.);return;}float hh=(.3+.62*ia.w*texture(uNz,q*.02).r*1.7)*k;float a=ia.z*6.28;mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));vec2 b=r*position.xz*(.8+.5*ia.w);
       float g=texture(uNz,q*.012-uTime*uWind.xy*.035).r;float w=(g-.35)*1.1*uWind.z+sin(uTime*3.1+q.x*.8+ia.z*6.)*.07;vec2 lean=uWind.xy*w;vec2 pp=q-uP.xz;float pd=length(pp);float fr=smoothstep(1.1,.2,pd)*step(abs(h-uP.y),1.);lean+=pp/max(pd,.05)*fr*1.1;float y=position.y*hh*(1.-fr*.55);
       vec3 P=vec3(q.x+b.x,h,q.y+b.y)+vec3(lean.x,0.,lean.y)*position.w*position.w*hh;P.y+=y;vW=P;vN=n;vY=position.w;vR=ia.w;gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
     fragmentShader:HEAD+COM+TERR+`in vec3 vW,vN;in float vY,vR;out vec4 o;void main(){float h;vec3 mk;vec3 n=normalize(vN);vec3 a=sol(vW,vec3(0.,1.,0.),h,mk);a=mix(a*.72,a*1.5+vec3(.018,.022,.0),vY*vY*(.6+.6*vR));float s=shad(vW,n)*nuage(vW);vec3 v=normalize(uCam-vW);float tr=pow(max(0.,dot(-v,uSun)),3.);
      vec3 c=a*(jour(n,.45+.55*vY,s)+uSunC*s*tr*.9*vY+dynL(vW,n)+.004);o=vec4(fin(fog(c,vW)),1.);}`});
    const m=this.gmesh=new THREE.Mesh(g,this.gm);m.frustumCulled=false;this.g.add(m);}
  // ----- végétation
  nature(J,buf){this.esp=[];const mat=(imp)=>new THREE.RawShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,uniforms:{...U},vertexShader:HEAD+`in vec3 position;in vec4 normal;in vec4 color;in vec2 uv;in vec4 light;in mat4 instanceMatrix;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uWind;uniform sampler2D uNz;out vec3 vW,vN,vC;out vec2 vU;out float vA,vF;flat out float vLay;
      void main(){vec4 w=instanceMatrix*vec4(position,1.);vec3 b=instanceMatrix[3].xyz;float g=textureLod(uNz,b.xz*.009-uTime*uWind.xy*.03,0.).r;float k=light.r;w.xz+=uWind.xy*k*uWind.z*((g-.3)*1.3+sin(uTime*1.7+b.x+w.y*.35)*.16);w.xyz+=normal.xyz*sin(uTime*5.+w.x*2.+w.z*1.7)*.022*k*uWind.z;vF=k;
       vW=w.xyz;vN=mat3(instanceMatrix)*normal.xyz;vC=color.rgb*color.rgb*(.86+.28*fract(b.x*3.17+b.z*1.31));vA=light.a;vU=uv/256.;vLay=floor(normal.w*127.+.5);gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader:HEAD+COM+`uniform sampler2DArray uDet;in vec3 vW,vN,vC;in vec2 vU;in float vA,vF;flat in float vLay;out vec4 o;void main(){float dc=length(uCam-vW);if(dc<4.6&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>smoothstep(2.6,4.4,dc))discard;vec4 t=texture(uDet,vec3(vU,vLay));vec3 a=vC*mix(vec3(1.),t.rgb*t.rgb*2.,.8);vec3 n=normalize(vN);float f=step(.04,vF);if(!gl_FrontFacing&&f<.5)n=-n;float s=shad(vW,n)*nuage(vW);vec3 v=normalize(uCam-vW);
       vec3 L=jour(n,vA,s);float tr=pow(max(0.,dot(-v,uSun)),2.5);L+=f*uSunC*s*vA*(.22*max(0.,.6-dot(n,uSun)*.5)+tr*.75);L=mix(L,L*(1.-.3*uWet),1.);vec3 c=a*(L+dynL(vW,n)+.004);o=vec4(fin(fog(c,vW)),1.);}`});
    const M=mat();const per=J.especes.map(()=>[]);const P=new Float32Array(buf,J.placements.o??J.placements.v,J.placements.n*6);for(let i=0;i<J.placements.n;i++){const e=P[i*6+5]|0;per[e].push(P.subarray(i*6,i*6+6));}
    J.especes.forEach((E,e)=>{const geos=E.lods.map(l=>{const A=attr(buf,l.v,l.n,28),g=new THREE.BufferGeometry();for(const a in A)g.setAttribute(a,A[a]);g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf.slice(l.i,l.i+l.ni*4)),1));return g;});
      const L=per[e],mm=new THREE.Matrix4(),q=new THREE.Quaternion(),up=new V3(0,1,0),ms=L.map(p=>{q.setFromAxisAngle(up,p[3]);return new THREE.Matrix4().compose(new V3(p[0],p[1],p[2]),q,new V3(p[4],p[4],p[4]));});
      const im=geos.map((g,k)=>{const n=Math.min(L.length,[260,900,L.length][k]||L.length);const m=new THREE.InstancedMesh(g,M,Math.max(1,n));m.frustumCulled=false;m.count=0;m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);if(k===0)m.layers.enable(1);if(k===(geos.length>2?1:0)&&E.h>2)m.layers.enable(2);this.g.add(m);return m;});
      this.esp.push({E,L,ms,im,grand:E.h>2.2,cap:im.map(m=>m.instanceMatrix.count)});
      if(E.r>0)for(const p of L)this.ph.add(1,p[0],p[2],E.r*p[4],E.r*p[4],p[1]-1,p[1]+(E.hc||E.h*.8)*p[4],0,E.climb?0:4);});this.nt=0;this.lp=new V3(1e9,0,0);}
  trierNature(cam,dir){if(!this.esp)return;const x=cam.x,z=cam.z,k=[.55,.75,1,1.2][this.q],fr=this.fr||(this.fr=new THREE.Frustum()),pm=this.pm||(this.pm=new THREE.Matrix4()),sp=this.sp||(this.sp=new THREE.Sphere());pm.multiplyMatrices(this.gfx.cam.projectionMatrix,this.gfx.cam.matrixWorldInverse);fr.setFromProjectionMatrix(pm);
    for(const e of this.esp){const d0=(e.grand?30:16)*k,d1=(e.grand?110:46)*k,d2=(e.grand?900:0)*k,n=e.im.length;const c=[0,0,0];const vis=e.grand?d2:e.E.h>1?90*k:55*k;
      for(let i=0;i<e.L.length;i++){const p=e.L[i],dx=p[0]-x,dz=p[2]-z,d=Math.hypot(dx,dz);if(d>vis)continue;const r=e.E.h*p[4];sp.center.set(p[0],p[1]+r*.5,p[2]);sp.radius=r*.75+(d<45?7:1);if(!fr.intersectsSphere(sp))continue;let l=d<d0?0:d<d1||n<3?1:2;if(l>=n)l=n-1;if(c[l]>=e.cap[l]){l=Math.min(n-1,l+1);if(c[l]>=e.cap[l])continue;}e.ms[i].toArray(e.im[l].instanceMatrix.array,c[l]++*16);}
      e.im.forEach((m,l)=>{if(c[l]||m.count){m.count=c[l];m.instanceMatrix.clearUpdateRanges?.();m.instanceMatrix.addUpdateRange?.(0,c[l]*16);m.instanceMatrix.needsUpdate=true;}m.visible=c[l]>0;});}}
  // ----- lots construits (prison, hameau...)
  lot(J,buf,lm,nom){this.ph.pack(J.col);let tex=null;if(lm){tex=new THREE.Texture(lm);tex.flipY=false;tex.colorSpace=THREE.NoColorSpace;tex.premultiplyAlpha=false;tex.generateMipmaps=true;tex.minFilter=THREE.LinearMipmapLinearFilter;tex.needsUpdate=true;}
    for(const l of['ext','int','gros','petit']){const S=J.lots[l];if(!S)continue;const A=attr(buf,S.v,S.n,28,l==='ext'||l==='int'?'uv1':0),ix=new THREE.BufferAttribute(new Uint32Array(buf,S.i,S.ni),1),mt=matStat(l,tex);
      const g=new THREE.BufferGeometry();for(const a in A)g.setAttribute(a,A[a]);g.setIndex(ix);g.boundingSphere=new THREE.Sphere(new V3(),1e5);
      const ch=[...S.chunks].sort((a,b)=>a[0]-b[0]),n=ch.length,m=multi(g,mt,n);m.layers.enable(3);if(l==='ext'||l==='gros')m.layers.enable(4);let R=0,cx=0,cz=0,cy=0;for(const c of ch){cx+=c[2]/n;cy+=c[3]/n;cz+=c[4]/n;}for(const c of ch)R=Math.max(R,Math.hypot(c[2]-cx,c[3]-cy,c[4]-cz)+c[5]);
      const o={m,ch,k:l,nom,cx,cy,cz,R,sous:/sous_sol/.test(nom)};m.onBeforeRender=(r,s,cam)=>this.trierLot(o,cam);this.g.add(m);this.msh.push(o);}
    this.zones.push(...J.zones.map(z=>({...z,lot:nom})));this.lampes.push(...J.lamp);this.ents.push(...J.ent.map(e=>({...e,lot:nom})));}
  fini(){this.hal=halos(this.lampes);this.g.add(this.hal);this.zones.sort((a,b)=>(a.x1-a.x0)*(a.z1-a.z0)-(b.x1-b.x0)*(b.z1-b.z0));}
  zone(x,y,z){for(const q of this.zones)if(x>q.x0&&x<q.x1&&z>q.z0&&z<q.z1&&y>q.y0-.5&&y<q.y1)return q;return null;}
  // lumière d'ambiance en un point : lampes proches + ciel visible (pour personnages et objets)
  sonde(x,y,z,o){let r=0,g=0,b=0;const n=U.uNight.value,q=this._c||(this._c=new THREE.Color());for(const l of this.lampes){const dx=l[0]-x,dz=l[2]-z,dy=l[1]-y,d=dx*dx+dy*dy+dz*dz;if(d>200)continue;const k=l[5]?n:1;if(k<.02)continue;const D=Math.sqrt(d);if(this.ph.ray(x,y,z,dx/D,dy/D,dz/D,D-.35,2,false))continue;q.set(l[4]);const e=l[3]*.0135/(.55+d)*k;r+=q.r*e;g+=q.g*e;b+=q.b*e;}
    let v=0;const D=[[0,1,0,.4],[.6,.8,0,.15],[-.6,.8,0,.15],[0,.8,.6,.15],[0,.8,-.6,.15]];for(const d of D)if(!this.ph.ray(x,y,z,d[0],d[1],d[2],26,3,false))v+=d[3];o[0]=r;o[1]=g;o[2]=b;o[3]=v;return o;}
  qualite(q){this.q=q;if(this.gmesh){this.gmesh.visible=q>0;this.gmesh.geometry.instanceCount=(this.gN*[0,.45,.8,1][q])|0;}}
  maj(dt,cam,dedans){const x=cam.position.x,z=cam.position.z,y=cam.position.y,k=[.7,.85,1,1.2][this.q];
    if(this.ch)for(const c of this.ch){const d=Math.hypot(c.cx-x,c.cz-z);let l=c.trou?0:d<90*k?0:d<200*k?1:d<380*k?2:3;c.l=l;}
    const rc=Math.hypot(x,z),sous=this.sous=rc<116&&y<-3.4;this.ds=dedans;this.cx=x;this.cy=y;this.cz=z;this.kq=k;for(const c of this.msh){const d=Math.hypot(c.cx-x,c.cz-z)-c.R;c.d=c.k==='int'?(dedans?46*Math.max(.8,k):19):c.k==='petit'?(dedans?30:50)*k:c.k==='gros'?300*k:3000;if(c.sous&&!sous)c.d=y<1.5?16:7;else if(sous&&!c.sous)c.d=c.nom==='prison_tour'?20:9;c.m.visible=d<c.d;}
    if(this.sol)this.sol.visible=!sous;if(this.esp)for(const e of this.esp)if(sous)for(const m of e.im)m.visible=false;
    if(this.gm)this.gmesh.visible=this.q>0&&!dedans;if(!sous)this.trierNature(cam.position);}
  /** choisit les morceaux visibles pour la caméra qui dessine (vue ou ombre) et les groupe en un seul appel */
  trierLot(o,cam){const m=o.m,S=m._multiDrawStarts,C=m._multiDrawCounts,fr=this.cadre(cam),sp=this.sp2;const om=cam.isOrthographicCamera,D=om?(o.k==='petit'?Math.min(o.d,this.ds?9:22):o.k==='int'?this.ds?Math.min(o.d,20):6:o.d):o.d;let n=0,e=-1;
    for(const c of o.ch){if(Math.hypot(c[2]-this.cx,c[3]-this.cy,c[4]-this.cz)-c[5]>D)continue;sp.center.set(c[2],c[3],c[4]);sp.radius=c[5]+.1;if(!fr.intersectsSphere(sp))continue;if(e===c[0])C[n-1]+=c[1];else{S[n]=c[0]*4;C[n++]=c[1];}e=c[0]+c[1];}m._multiDrawCount=n;}
}
