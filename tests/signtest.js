// are the lights and stop signs there, and do the lights change properly? signtest.js root W H
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,root,W,H]=process.argv;const mt={html:'text/html',js:'text/javascript',json:'application/json',jpg:'image/jpeg'};
http.createServer((q,r)=>{const f=path.join(root,q.url=='/'?'index.html':q.url);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[f.split('.').pop()]||'x/y'});r.end(fs.readFileSync(f))}).listen(0,async function(){
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:+W,height:+H}});p.on('pageerror',e=>{console.log('ERR',e.stack);process.exit(1)});
await p.goto('http://localhost:'+this.address().port);await p.waitForFunction('window.READY',null,{timeout:45000});
console.log('phases over 30 s ok:',await p.evaluate(()=>{let bad=0;for(let g=0;g<40;g+=2)for(let t=0;t<30;t++){const a=VIEW.phase(g,t),b=VIEW.phase(g+1,t);if(a&&b)bad++}return bad==0}));
const L=(await p.evaluate(async()=>(await(await fetch('signs.json')).json()).light)),c=L.filter(v=>Math.hypot(v[0],v[1])<170);const v=c[Math.floor(c.length/2)];console.log('looking at',v);const h=v[3]*Math.PI/180;
await p.evaluate(o=>VIEW.at(o),{x:v[0],y:v[1],z:v[2]+3,d:70,a:0,p:1.2});await p.waitForFunction("VIEW.signs.children.some(o=>o.name=='light'&&o.count>0)&&[...VIEW.tiles].some(t=>t.i==0&&t.j==0&&t.g)",null,{timeout:45000});await p.waitForTimeout(5000);
console.log('shown',await p.evaluate(()=>VIEW.signs.children.map(o=>o.name+':'+o.count).join(' ')));
for(const [k,o] of Object.entries({s1:{d:45,p:1.35},s2:{d:190,p:.75},s3:{d:120,p:.25}})){for(const a of k=='s1'?[0,1.57,3.14,4.71]:[.4]){await p.evaluate(o=>VIEW.at(o),{...o,a});await p.waitForTimeout(1300);await p.screenshot({path:`shots/${k}${k=='s1'?'_'+Math.round(a):''}.png`})}}
await b.close();process.exit()});
