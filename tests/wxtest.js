// open the viewer and photograph country maps: landshot.js outprefix id[:la,lo,d,a,p[,tall]] ...
const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),R=process.env.SITE||'site',M={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg'};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(R,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':M[path.extname(f)]||'application/octet-stream'});r.end(b||'')})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:+process.env.VW||1000,height:+process.env.VH||640}});p.on('pageerror',e=>console.log('PAGE ERROR',e.message));p.on('console',m=>m.type()=='error'&&console.log('console',m.text().slice(0,200)));
const cp=require('child_process'),X=require('util').promisify(cp.execFile);let nr=0,down=false;await p.route('**/*amazonaws.com/**',async r=>{const id=++nr;if(down)return r.abort();const h=await r.request().allHeaders(),f='wx/r'+process.pid+'_'+id,a=['-s','-m','30','-w','%{http_code}','-o',f];if(h.range)a.push('-H','Range: '+h.range);a.push(r.request().url());try{const c=+(await X('curl',a)).stdout;await r.fulfill({status:c,headers:{'access-control-allow-origin':'*'},body:fs.readFileSync(f)})}catch(e){console.log('relay',String(e.message).slice(0,200));await r.abort().catch(()=>{})}fs.rmSync(f,{force:true})});
await p.goto(`http://localhost:${s.address().port}/`);await p.waitForFunction(()=>window.LAND&&window.VIEW&&document.querySelector('#lands button'),{timeout:50000});
const ck=(n,ok,x='')=>console.log(ok?'ok  ':'FAIL',n,x),H=()=>p.evaluate(()=>({s:window.SITE,h:VIEW.here().map(v=>+v.toFixed(2)),d:Math.round(VIEW.S.d),z:Math.round(VIEW.S.z),m:document.getElementById('msg').textContent})),W=ms=>p.waitForTimeout(ms),near=(h,a,o,t=.3)=>Math.hypot(h[0]-a,h[1]-o)<t;
const type=async t=>{await p.fill('#q',t);await W(500);await p.press('#q','Enter')};let r;

const shot=n=>p.screenshot({path:`shots/w_${n}.png`}),say=()=>p.textContent('#wxsay');
if(process.env.PART=='1'){
ck('nothing fetched before asking',nr==0);await p.evaluate(()=>{const c=document.getElementById('l-auto-rotate-the-globe');c.checked&&c.click()});
await p.click('#wxb');await p.waitForFunction(()=>VIEW.wx.data,null,{timeout:40000});await W(1500);ck('weather loads',true,nr+' requests | '+await say());await shot(0);
await p.click('#wx-clouds');await p.click('#wx-temp');await W(1200);await shot(1);await p.click('#wx-temp');await p.click('#wx-wind');await W(2500);await shot(2);
await p.click('#wx-clouds');await p.evaluate(()=>LAND('usa'));await p.waitForFunction(()=>window.SITE=='usa',null,{timeout:30000});await W(4500);ck('USA',true,await say());await shot(3);
const n0=nr;await W(1000);ck('no repeat downloads',nr==n0);
}else{await p.evaluate(()=>LAND('japan'));await p.waitForFunction(()=>window.SITE=='japan',null,{timeout:30000});await W(4500);down=true;await p.click('#wxb');await W(2500);ck('says so when offline',/Could not load/.test(await say()),await say());down=false;await p.click('#wx-clouds');await p.click('#wx-clouds');await p.waitForFunction(()=>VIEW.wx.data,null,{timeout:40000});await W(1500);ck('recovers',/Middle/.test(await say()),await say());await shot(4);
r=await p.evaluate(()=>[[35.7,139.7],[-33.9,151.2],[64.1,-21.9],[24.5,54.4]].map(([a,o])=>[Math.round(VIEW.wx.at('temp',a,o)-273.15),Math.round(VIEW.wx.at('cloud',a,o))]));ck('Tokyo, Sydney, Reykjavik, Abu Dhabi: temperature and cloud',true,JSON.stringify(r));
await type('Mexico City');await p.waitForFunction(()=>window.SITE=='mexico',null,{timeout:30000});await W(4500);ck('Mexico City',true,await say());await shot(5);
await p.click('nav button:text-is("San Francisco")');await W(6000);ck('San Francisco close up',/Middle/.test(await say()),await say());await p.click('#wxb');ck('panel closes',!(await p.isVisible('#wx')));await shot(6)}
await b.close();s.close()})()
