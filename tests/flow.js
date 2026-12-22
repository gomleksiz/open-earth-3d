const {chromium,devices}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const mt={html:'text/html',js:'text/javascript',json:'application/json',jpg:'image/jpeg'};
http.createServer((q,r)=>{const f=path.join('site',q.url=='/'?'index.html':q.url);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[f.split('.').pop()]||'x/y'});r.end(fs.readFileSync(f))}).listen(0,async function(){
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:390,height:780}});p.on('pageerror',e=>console.log('ERR',e.message));await p.emulateMedia({reducedMotion:'reduce'});
await p.goto('http://localhost:'+this.address().port);await p.waitForFunction('window.READY&&window.PICK',null,{timeout:40000});
const s=async n=>{await p.waitForTimeout(1500);await p.screenshot({path:`shots/f${n}.png`});console.log(n,await p.textContent('#msg'),await p.evaluate('VIEW.S.d'),await p.evaluate('document.documentElement.scrollWidth'))};
await p.click('#lmb');await s(1);await p.click('#marks button:has-text("Colosseum")');await p.waitForFunction('window.SITE=="colosseum"',null,{timeout:30000});await s(2);
await p.click('#views button:has-text("Civic Center")');await s(3);await p.fill('#q','golden');await p.keyboard.press('Enter');await p.waitForFunction('window.SITE=="goldengate"',null,{timeout:30000});await p.fill('#q','paris');await p.keyboard.press('Enter');await s(4);
await b.close();process.exit()});
