// street view checks: walk.js root W H
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,root,W,H]=process.argv;const mt={html:'text/html',js:'text/javascript',json:'application/json',jpg:'image/jpeg'};
http.createServer((q,r)=>{const f=path.join(root,q.url=='/'?'index.html':q.url);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[f.split('.').pop()]||'x/y'});r.end(fs.readFileSync(f))}).listen(0,async function(){
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+W,height:+H}});p.on('pageerror',e=>{console.log('ERR',e.stack);process.exit(1)});await p.emulateMedia({reducedMotion:'reduce'});
await p.goto('http://localhost:'+this.address().port);await p.waitForFunction('window.READY&&window.PICK',null,{timeout:45000});
const st=()=>p.evaluate('VIEW.st&&JSON.stringify([VIEW.st.x,VIEW.st.y,VIEW.st.z,VIEW.st.yaw,VIEW.ways.length].map(v=>+v.toFixed(1)))');
await p.evaluate(()=>PICK('brandenburg'));await p.waitForFunction('window.SITE=="brandenburg"',null,{timeout:150000}).catch(()=>console.log('no landmark'));await p.click('#stb');await p.waitForFunction('VIEW.st',null,{timeout:20000});await p.waitForTimeout(1200);console.log('landmark',await st());await p.screenshot({path:'shots/w4.png'});await p.click('#views button:has-text("Civic Center")',{timeout:800}).catch(()=>console.log('views hidden ok'));
await b.close();process.exit()});
