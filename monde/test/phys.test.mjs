import {Phys} from '../src/phys.js';import assert from 'assert';
const p=new Phys();p.terrain({n:3,pas:10,x0:-10,z0:-10,eau:-5},new Float32Array([0,0,0,0,0,0,0,0,0]));
p.add(0,5,0,1,2,0,3,30);p.add(1,-5,0,1,1,0,2);p.add(2,0,6,1,2,0,2,0);
let r=p.ray(0,1,0,1,0,0,20);assert(r&&r.t>3.3&&r.t<4.2,'boite '+r?.t);r=p.ray(0,1,0,-1,0,0,20);assert(Math.abs(r.t-4)<1e-6);r=p.ray(0,5,0,0,-1,0,20);assert(Math.abs(r.t-5)<.01&&r.terr);
r=p.ray(0,1,0,0,0,1,20);assert(Math.abs(r.t-6)<.01,'rampe '+r.t);r=p.ray(0,5,6,0,-1,0,20);assert(Math.abs(r.t-4)<.01,'rampe haut '+r.t);
const b={x:4.6,y:0,z:0};p.push(b,.35,1.8);assert(p.mv.hit);const L=Math.hypot(b.x-5,b.z);assert(L>1.2);assert(Math.abs(p.ground(0,6,1,.1).y-1)<1e-6);assert.equal(p.ground(5,0,3,.1).y,3);assert.equal(p.ground(5,0,0,.1).y,0);
let t=performance.now(),n=0;for(let i=0;i<20000;i++)n+=p.ray(Math.random()*8-4,1,Math.random()*8-4,.6,.1,.79,60)?1:0;console.log('phys ok, 20000 rayons',(performance.now()-t).toFixed(0)+'ms');
