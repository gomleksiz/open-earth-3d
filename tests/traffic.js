// does the traffic drive, and does it keep apart? traffic.js root W H
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,root,W,H]=process.argv;const mt={html:'text/html',js:'text/javascript',json:'application/json',jpg:'image/jpeg'};
http.createServer((q,r)=>{const f=path.join(root,q.url=='/'?'index.html':q.url);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[f.split('.').pop()]||'x/y'});r.end(fs.readFileSync(f))}).listen(0,async function(){
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+W,height:+H}});p.on('pageerror',e=>{console.log('ERR',e.stack);process.exit(1)});
await p.goto('http://localhost:'+this.address().port);await p.waitForFunction('window.READY',null,{timeout:45000});

const pos=()=>p.evaluate(()=>{const r={};for(const m of VIEW.traffic.children){if(r[m.name])continue;const a=m.instanceMatrix.array;r[m.name]=[];for(let i=0;i<m.count;i++)r[m.name].push([a[i*16+12],a[i*16+13],a[i*16+14],a[i*16+8],a[i*16+9],Math.hypot(a[i*16+8],a[i*16+9],a[i*16+10])])}return r});
await p.evaluate(()=>VIEW.at({x:-5190,y:3480,z:38,d:140,a:-.5,p:1.2}));await p.waitForFunction('VIEW.traffic.children.length>45&&VIEW.props.children.length>1',null,{timeout:40000});await p.waitForTimeout(4000);
let worst=1e9;const LEN={police:[-2.4,2.4],van:[-2.6,3.2],ambulance:[-2.9,3.2],fire:[-3.9,5.2],tow:[-3.2,4.4],pickup:[-2.4,3.3],moto:[-1,1.1],truck:[-16,3],car:[-2.5,2.5],mixer:[-4.4,5.5],bus:[-6.1,6.4],school:[-5.5,5.6]};
const check=P=>{const all=Object.entries(P).flatMap(([k,v])=>v.filter(q=>q[5]>.99).map(q=>[k,...q]));for(const a of all)for(const b of all){if(a===b)continue;const dx=b[1]-a[1],dy=b[2]-a[2];if(a[4]*b[4]+a[5]*b[5]<0){if(Math.hypot(dx,dy)<2.5)worst=-1;continue}const l=dx*a[4]+dy*a[5],s=Math.abs(dx*a[5]-dy*a[4]);if(l>0&&s<2.6)worst=Math.min(worst,l+LEN[b[0]][0]-LEN[a[0]][1])}};
const a=await pos(),t0=Date.now();check(a);await p.waitForTimeout(1500);const c=await pos(),dt=(Date.now()-t0)/1000;check(c);
for(const k in a){let ok=0,n=0,sp=[];a[k].forEach((v,i)=>{const w=c[k][i];if(v[5]<.99||w[5]<.99)return;const x=w[0]-v[0],y=w[1]-v[1],m=Math.hypot(x,y);if(m>400)return;n++;sp.push(m);if(x*v[3]+y*v[4]>.95*m&&m>5)ok++});console.log(k,'total',a[k].length,'checked',n,'moving nose first',ok,'moved m',Math.min(...sp).toFixed(1),'-',Math.max(...sp).toFixed(1),'in',dt.toFixed(1),'s')}
console.log('smallest gap in a lane, m',worst.toFixed(1));
await b.close();process.exit()});
