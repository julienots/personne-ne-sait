const L=require('./lib');(async()=>{const S=process.argv[2];const t=await L.start({w:844,h:390});await L.lvl(t.p,'n1','G.P.x+=7;G.P.z-=4',60);const R=f=>t.p.evaluate(f=>{new Function(f)();__app.gfx.render(.01);},f);
await R('');await t.p.waitForTimeout(500);await t.p.screenshot({path:S+'a0.png'});await R('__app.gfx.q=0;__app.gfx.size(844,390)');await t.p.screenshot({path:S+'a1.png'});
await L.lvl(t.p,'hub','',40);await R('__app.gfx.q=0;__app.gfx.size(844,390)');await t.p.screenshot({path:S+'a2.png'});await t.end();})();
