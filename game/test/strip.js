// bande d'images rapprochées d'une action
const L=require('./lib');(async()=>{const t=await L.start({w:320,h:300});const S='/tmp/claude-0/s/695267905587/scratchpad/';const A={
run:['n9',"G.waves.length=0;const P=G.P;P.x=-6;P.z=-10;G.each=i=>{a.scn?.kill();};a._oi??=a.hud.input;a.hud.input=()=>({x:1,y:0});",8,3],
choke:['n1',"const g=G.guards[1],P=G.P;P.x=2.2;P.z=-1.6;g.x=3.1;g.z=-1.6;g.h=1.57;g.path=[[g.x,g.z]];G.safe=1;G.each=i=>{a.scn?.kill();if(i==3){const n=G.findInter();n&&n.f();}};",4,7],
punch:['n1',"const g=G.guards[1],P=G.P;P.x=2.2;P.z=-1.6;g.x=3.3;g.z=-1.6;g.h=-1.57;G.each=i=>{a.scn?.kill();if(i%9==4)G.punch(g);};",4,4],
roll:['n9',"G.waves.length=0;a.hud.input=()=>({x:0,y:0});G.P.x=-3;G.P.z=-10;G.each=i=>{a.scn?.kill();if(i==2)G.P.roll(1,0);};",4,3],
shield:['n9',"G.each=i=>{a.scn?.kill();G.P.hp=100;const g=G.guards.find(g=>/lourd/.test(g.type));if(g){G.frozen=1;G.camT.set(g.x,.9,g.z);G._f=g;}};G.P.z=15",50,4]};
for(const k of(process.argv[2]||Object.keys(A).join()).split(',')){const[id,fn,s,step]=A[k];await L.lvl(t.p,id,'document.querySelector("#hud").style.display="none";'+fn,s);for(let i=0;i<8;i++){await t.p.evaluate(n=>{const a=__app,G=a.stage;for(let j=0;j<n;j++){a.step(1/30);G.each?.(100+j);}const F=G._f||G.P;const c=a.gfx.cam;const ox=F.x+(F===G.P?.4:0);a.gfx.render(.001);c.position.set(ox+1.2,1.9,F.z+4.2);c.lookAt(ox,.95,F.z);c.fov=32;c.updateProjectionMatrix();c.updateMatrixWorld();a.gfx.r.render(a.gfx.scene,c);},step);await t.p.screenshot({path:S+`f_${k}_${i}.png`});await t.p.evaluate(()=>{const c=__app.gfx.cam;__app.gfx.size(320,300);});}}
console.log([...new Set(t.err)].filter(x=>!/404/.test(x)).slice(0,4).join('\n'));await t.end();})();
