// country maps and search: landtest.js [1|2] for one half
const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),R=process.env.SITE||'site',M={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg'};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(R,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':M[path.extname(f)]||'application/octet-stream'});r.end(b||'')})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:+process.env.VW||1000,height:+process.env.VH||640}});p.on('pageerror',e=>console.log('PAGE ERROR',e.message));p.on('console',m=>m.type()=='error'&&console.log('console',m.text().slice(0,200)));
await p.goto(`http://localhost:${s.address().port}/`);await p.waitForFunction(()=>window.LAND&&window.VIEW&&window.TOWN,{timeout:50000});
const ck=(n,ok,x='')=>console.log(ok?'ok  ':'FAIL',n,x),H=()=>p.evaluate(()=>({s:window.SITE,h:VIEW.here().map(v=>+v.toFixed(2)),d:Math.round(VIEW.S.d),z:Math.round(VIEW.S.z),m:document.getElementById('msg').textContent})),W=ms=>p.waitForTimeout(ms),near=(h,a,o,t=.3)=>Math.hypot(h[0]-a,h[1]-o)<t;
const type=async t=>{await p.fill('#q',t);await W(500);await p.press('#q','Enter')};let r;
const half=process.argv[2];if(half!='2'){
ck('no bar along the bottom',!(await p.$('nav'))&&!(await p.$('#lands')));
await type('Japan');await p.waitForFunction(()=>window.SITE=='japan',null,{timeout:30000});await W(4500);r=await H();ck('Japan from the search',near(r.h,37.2,137.5),JSON.stringify(r));
await type('Kyoto');await W(4500);r=await H();ck('Kyoto search',r.s=='japan'&&near(r.h,35.01,135.75),JSON.stringify(r));
const c=await p.evaluate(()=>{const r=document.querySelector('canvas').getBoundingClientRect();return[r.width/2,r.height/2]});await p.mouse.move(...c);await p.mouse.down({button:'right'});await p.mouse.move(c[0]-120,c[1],{steps:4});await p.mouse.up({button:'right'});await W(400);let q=await H();ck('drag left goes east',q.h[1]>r.h[1]+.1&&Math.abs(q.h[0]-r.h[0])<.1,JSON.stringify(q.h));
await p.mouse.move(...c);await p.mouse.down({button:'right'});await p.mouse.move(c[0],c[1]+100,{steps:4});await p.mouse.up({button:'right'});await W(400);r=await H();ck('drag down goes north',r.h[0]>q.h[0]+.05,JSON.stringify(r.h));
for(let i=0;i<60&&(await H()).d>25000;i++)await p.mouse.wheel(0,-300);await W(500);r=await H();ck('the country map goes down to 25 km',r.d==25000,r.d);for(let i=0;i<60;i++)await p.mouse.wheel(0,300);await W(500);r=await H();ck('zoom out to the globe',r.d==3e7,r.d);await p.screenshot({path:'shots/lt_globe.png'});}
if(half!='1'){
await type('52.9, 172.9');await p.waitForFunction(()=>window.SITE=='live',null,{timeout:30000});await W(4500);r=await H();ck('Attu, across the date line',near(r.h,52.9,172.9)&&await p.evaluate(()=>VIEW.site.land.id=='alaska'),JSON.stringify(r));await p.screenshot({path:'shots/lt_attu.png'});
await type('Denver');await p.waitForFunction(()=>window.SITE=='usa',null,{timeout:30000});await W(4500);r=await H();ck('Denver',near(r.h,39.74,-104.98),JSON.stringify(r));
await p.click('summary');await p.click('#l-taller-mountains-3-times-countries-');await W(900);q=await H();ck('real height toggle',Math.abs(q.z*3-r.z)<9&&q.z>1300&&q.z<1900,JSON.stringify(q));await p.click('#l-taller-mountains-3-times-countries-');await p.click('summary');
await type('Eiffel');await W(9000);r=await H();ck('Eiffel Tower after a country opens Paris',/Paris/.test(r.m),JSON.stringify(r));await p.screenshot({path:'shots/lt_eiffel.png'});
await type('Peru');await p.waitForFunction(()=>window.SITE=='peru',null,{timeout:30000});await W(4000);await type('San Francisco');await W(7000);r=await H();ck('back to San Francisco',r.d<30000&&near(r.h,37.78,-122.42),JSON.stringify(r));await p.screenshot({path:'shots/lt_sf.png'});}
await b.close();s.close()})()
