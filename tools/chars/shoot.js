// node shoot.js spec.json out.png   (CHARS_WEB = folder with node_modules/three)
// spec: {cols, w, h, shots:[{id, clip, t, yaw, pitch, dist, ty, fov, extra:[{id,clip,t,pos,ry}], prop:{file,bone}}]}
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const WEB=process.env.CHARS_WEB||'/tmp/claude-0/s/695267905587/scratchpad/chars/web';const ROOT=path.resolve(__dirname,'../../game/assets/chars');
const spec=JSON.parse(fs.readFileSync(process.argv[2]));
const html=`<!doctype html><body style="margin:0"><canvas id=c></canvas><script type=importmap>{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><script type=module src=/page.js></script>`;
const page=`
import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import * as SU from 'three/addons/utils/SkeletonUtils.js';
const S=await (await fetch('/spec')).json();const cols=S.cols||4,w=S.w||256,h=S.h||320,rows=Math.ceil(S.shots.length/cols);
const r=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,preserveDrawingBuffer:true});r.setSize(cols*w,rows*h);r.outputColorSpace='srgb';r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;
const L=new GLTFLoader(),cache={};const load=async f=>cache[f]||(cache[f]=await L.loadAsync('/a/'+f));
let anims={};try{const a=await load('anims.glb');for(const c of a.animations)anims[c.name]=c;}catch(e){}
let CH={};try{CH=await (await fetch('/a/chars.json')).json()}catch(e){}
r.setScissorTest(true);
async function actor(sc,o){const g=await load(o.id+'.glb');const m=SU.clone(g.scene);m.traverse(q=>{if(q.isMesh){q.castShadow=q.receiveShadow=true;q.frustumCulled=false;if(S.wire)q.material=new THREE.MeshBasicMaterial({wireframe:true});if(S.normals)q.material=new THREE.MeshNormalMaterial()}});
 sc.add(m);if(o.pos)m.position.set(...o.pos);if(o.ry)m.rotation.y=o.ry*Math.PI/180;
 if(o.clip){const c0=anims[o.clip];if(!c0)throw new Error('no clip '+o.clip);const ls=(CH[o.id]||{}).legScale||1;const c=c0.clone();for(const t of c.tracks)if(t.name.endsWith('.position'))t.values=t.values.map(v=>v*ls);
  const mx=new THREE.AnimationMixer(m);const a=mx.clipAction(c);a.setLoop(THREE.LoopOnce);a.clampWhenFinished=true;a.play();mx.setTime(o.f!==undefined?o.f*c.duration:(o.t||0));}
 m.updateMatrixWorld(true);
 for(const p of (o.props||[])){const pg=await load(p.file);const q=pg.scene.clone();let b;m.traverse(x=>{if(x.name===p.bone)b=x});b.add(q);if(p.pos)q.position.set(...p.pos);if(p.rot)q.rotation.set(...p.rot);}
 return m}
let i=0;for(const s of S.shots){const x=(i%cols)*w,y=(rows-1-Math.floor(i/cols))*h;i++;
 const sc=new THREE.Scene();sc.background=new THREE.Color(S.bg||'#20383c');
 sc.add(new THREE.HemisphereLight('#c4dcdc','#6a5442',2.0));const k=new THREE.DirectionalLight('#ffdcb0',2.6);k.position.set(1.6,3.6,2.6);k.castShadow=true;k.shadow.mapSize.set(1024,1024);k.shadow.bias=-.0006;k.shadow.normalBias=.012;Object.assign(k.shadow.camera,{left:-2,right:2,top:2.6,bottom:-1.5});sc.add(k);
 const rim=new THREE.DirectionalLight('#6fd8c4',1.1);rim.position.set(-2,2.4,-2.6);sc.add(rim);
 if(!s.nofloor){const f=new THREE.Mesh(new THREE.CircleGeometry(4,48),new THREE.MeshStandardMaterial({color:'#4c6063'}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;sc.add(f);
  if(S.grid){const gr=new THREE.GridHelper(4,16,'#889','#667');gr.position.y=.002;sc.add(gr)}}
 if(s.bar){const b=new THREE.Mesh(new THREE.CylinderGeometry(.018,.018,2),new THREE.MeshStandardMaterial({color:'#aaa'}));b.rotation.z=Math.PI/2;b.position.set(0,s.bar,s.barz||0);sc.add(b)}
 if(s.table){const b=new THREE.Mesh(new THREE.CylinderGeometry(.46,.46,.04,32),new THREE.MeshStandardMaterial({color:'#886'}));b.position.set(...s.table);sc.add(b)}
 if(s.wall){const b=new THREE.Mesh(new THREE.BoxGeometry(2,3,.02),new THREE.MeshStandardMaterial({color:'#677'}));b.position.set(0,1.5,s.wall);sc.add(b)}
 if(s.wallx){const b=new THREE.Mesh(new THREE.BoxGeometry(.02,3,3),new THREE.MeshStandardMaterial({color:'#677',transparent:true,opacity:.45}));b.position.set(s.wallx,1.5,0);sc.add(b)}
 if(s.box){const [x,y,z,X,Y,Z]=s.box;const b=new THREE.Mesh(new THREE.BoxGeometry(X-x,Y-y,Z-z),new THREE.MeshStandardMaterial({color:'#677'}));b.position.set((x+X)/2,(y+Y)/2,(z+Z)/2);b.receiveShadow=true;sc.add(b)}
 if(s.id)await actor(sc,s);for(const e of (s.extra||[]))await actor(sc,e);
 if(s.prop){const g=await load(s.prop);sc.add(g.scene.clone())}
 const c=new THREE.PerspectiveCamera(s.fov||30,w/h,.02,60);const a=(s.yaw||0)*Math.PI/180,p=(s.pitch||0)*Math.PI/180,d=s.dist||4.2,ty=s.ty===undefined?.95:s.ty;
 let cx=s.tx||0,cz=s.tz||0;c.position.set(cx+Math.sin(a)*Math.cos(p)*d,ty+Math.sin(p)*d,cz+Math.cos(a)*Math.cos(p)*d);c.lookAt(cx,ty,cz);
 r.setViewport(x,y,w,h);r.setScissor(x,y,w,h);r.render(sc,c);}
window.done=1;`;
const srv=http.createServer((q,s)=>{const u=decodeURIComponent(q.url.split('?')[0]);const send=(b,t)=>{s.writeHead(200,{'Content-Type':t});s.end(b)};
 if(u==='/')return send(html,'text/html');if(u==='/page.js')return send(page,'text/javascript');if(u==='/spec')return send(JSON.stringify(spec),'application/json');
 let f=u.startsWith('/three/')?path.join(WEB,'node_modules',u):path.join(ROOT,u.slice(3));
 if(!fs.existsSync(f)){s.writeHead(404);return s.end()}send(fs.readFileSync(f),f.endsWith('.js')?'text/javascript':f.endsWith('.json')?'application/json':'application/octet-stream')}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const pg=await b.newPage();const cols=spec.cols||4,rows=Math.ceil(spec.shots.length/cols);await pg.setViewportSize({width:cols*(spec.w||256),height:rows*(spec.h||320)});
 pg.on('console',m=>{const t=m.text();if(!/GPU stall|favicon|Failed to load resource|GL Driver/.test(t))console.log(m.type(),t.slice(0,300))});pg.on('pageerror',e=>{console.log('ERR',String(e).slice(0,400));process.exit(1)});
 await pg.goto('http://localhost:'+srv.address().port+'/');await pg.waitForFunction('window.done',{timeout:600000});
 await pg.screenshot({path:process.argv[3]});await b.close();srv.close();});
