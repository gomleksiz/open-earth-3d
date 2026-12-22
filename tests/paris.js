// Paris: the tower stands in the town, the landmark entry opens it, bridges carry you over the river. paris.js part(1|2)
const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),R=process.env.SITE||'site',M={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg'};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(R,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':M[path.extname(f)]||'application/octet-stream'});r.end(b||'')})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:+process.env.VW||1000,height:+process.env.VH||640}});p.on('pageerror',e=>console.log('PAGE ERROR',e.message));p.on('console',m=>/error|warn/.test(m.type())&&!/GPU stall/.test(m.text())&&console.log(m.type(),m.text().slice(0,200)));
await p.goto(`http://localhost:${s.address().port}/`);await p.waitForFunction(()=>window.LAND&&window.TOWN&&window.VIEW&&document.querySelector('#towns button'),{timeout:50000});
const ok=(t,n,x='')=>console.log(t?'ok  ':'FAIL',n,x),part=process.argv[2]||'1',lm=()=>VIEW.site?.town?.G.getObjectByName('Landmark'),shot=async(n,v)=>{await p.evaluate(v=>VIEW.at({x:v[0],y:v[1],z:v[5]??VIEW.ground(v[0],v[1]),d:v[2],a:v[3],p:v[4]}),v);await p.waitForTimeout(1500);await p.screenshot({path:`shots/paris_${n}.png`})};
if(part=='1'){await p.fill('#q','Eiffel Tower');await p.waitForTimeout(500);await p.keyboard.press('Enter');}else await p.evaluate(()=>TOWN('france'));
await p.waitForFunction(()=>window.SITE=='france',null,{timeout:40000});await p.waitForFunction(()=>VIEW.site?.town?.G.getObjectByName('Landmark'),null,{timeout:30000});await p.waitForTimeout(4000);
ok(true,part=='1'?'searching for the Eiffel Tower opens Paris':'the tower loads in Paris');
if(part=='1'){await shot('a',[0,0,1100,.5,1.12]);await shot('b',[0,0,560,2.5,1.45,130]);await shot('c',[-60,60,300,2.36,1.5,20])}
else{const g=await p.evaluate(()=>[[-176,162],[533,560],[-508,-296],[0,-900]].map(([x,y])=>+VIEW.ground(x,y).toFixed(1)));ok(g.slice(0,3).every(v=>v>-2&&v<4),'bridge decks are above the water',JSON.stringify(g));
 const r=await p.evaluate(()=>VIEW.ground(-300,120));ok(r<-5,'the river lies below them',r.toFixed(1));await shot('d',[-500,-330,260,.9,1.3]);await shot('e',[533,560,240,1.2,1.25]);await shot('f',[-300,-600,170,.2,1.25])}
await b.close();s.close()})()
