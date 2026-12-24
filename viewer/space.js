// Live satellites (orbits from CelesTrak, worked out here every second) and upcoming rocket launches (Launch Library 2, The Space Devs). Models are drawn by code.
import{dots}from'./dots.js';
import{json2satrec,propagate,gstime,eciToGeodetic}from'./orbit.js';import{builder,herd,placer}from'./models.js';import{flight,kindOf,tallOf,whole,END}from'./launch.js';
const{PI,cos,sin,atan2,max,min,hypot}=Math,D=PI/180,GOLD=0xc9a24a,W=0xe9ebee,GR=0x9aa2ab;
const SAT={
 iss(T){const b=builder(T);b.box(0,0,.03,.03,1,.035,0xb9c0c8);for(const y of[-.46,-.33,.33,.46])for(const x of[-.17,.17])b.panel(x,y,.03,.28,.085,8,2,0x7a5a24,0xc7a765);for(const y of[-.17,.17])b.panel(-.13,y,.02,.18,.09,4,3,0xf1f3f5,0xd5d9dd);b.tube('x',[0,0,-.02],[[-.26,.012,GR],[-.25,.03,W],[-.12,.03,W],[-.11,.024,GR],[-.09,.034,W],[.05,.034,W],[.06,.026,GR],[.08,.034,W],[.17,.034,W],[.19,.012,GR]]);b.tube('y',[.13,0,-.02],[[-.12,.026,W],[-.03,.03,W],[.03,.03,W],[.15,.03,W]]);b.panel(-.2,.11,-.02,.05,.12,2,5);b.panel(-.2,-.11,-.02,.05,.12,2,5);return b.done()},
 css(T){const b=builder(T);b.tube('x',[0,0,0],[[-.3,.02,GR],[-.28,.045,W],[.05,.045,W],[.08,.03,W],[.2,.03,W],[.23,.02,GR]]);b.tube('y',[.17,0,0],[[-.42,.02,GR],[-.4,.042,W],[-.03,.042,W],[.03,.042,W],[.4,.042,W],[.42,.02,GR]]);for(const e of[-1,1]){b.panel(.17,e*.46,.0,.75,.075,16,2,0x23406e,0xb9a36b);b.panel(-.22,e*.17,0,.1,.24,3,8,0x23406e,0xb9a36b)}return b.done()},
 hst(T){const b=builder(T);b.tube('x',[0,0,0],[[-.42,.01,GR],[-.42,.15,GR],[-.12,.15,0xd4d8dc],[-.12,.11,0xd4d8dc],[.42,.11,0xe6e8ea],[.42,.1,0x15181c],[.1,.01,0x15181c]],18);b.quad([.42,-.1,.11],[.42,.1,.11],[.55,.1,.27],[.55,-.1,.27],0xd4d8dc);for(const e of[-1,1]){b.box(0,e*.17,0,.02,.12,.02,GR);b.panel(0,e*.36,0,.5,.25,7,4)}return b.done()},
 gps(T){const b=builder(T);b.box(0,0,0,.22,.2,.24,GOLD);b.box(0,0,-.14,.2,.18,.03,W);for(const[x,y]of[[-.05,-.05],[.05,-.05],[-.05,.05],[.05,.05],[0,0]])b.tube('z',[x,y,-.24],[[0,.012,GR],[.09,.02,GR]],6);for(const e of[-1,1]){b.box(0,e*.14,0,.015,.1,.015,GR);b.panel(0,e*.34,0,.18,.3,3,5)}return b.done()},
 sat(T){const b=builder(T);b.box(0,0,0,.34,.17,.19,GOLD);b.box(.18,0,0,.02,.14,.16,W);b.box(-.05,-.12,.0,.012,.1,.012,GR);b.panel(-.05,-.42,0,.17,.52,3,9);b.tube('z',[.08,0,-.24],[[0,.12,W],[.03,.07,W],[.06,.01,GR],[.14,.01,GR]],14);b.tube('x',[.19,0,.02],[[0,.05,0x23272d],[.07,.06,0x23272d]],12);return b.done()},
 rb(T){const b=builder(T);b.tube('x',[0,0,0],[[-.36,.1,GR],[-.24,.03,0x4a4f55],[-.24,.1,0xc5cacf],[-.18,.11,0xdfe2e5],[.22,.11,0xdfe2e5],[.22,.11,0x3c5f8a],[.27,.11,0x3c5f8a],[.36,.06,GR],[.36,.01,GR]],16);return b.done()}};
const NAME={iss:'space station',css:'space station',hst:'telescope',gps:'GPS satellite',sat:'satellite',rb:'used rocket stage'};
const RK={ tower(T){const b=builder(T),k=0xa8452f;for(const x of[-.03,.03])for(const y of[-.03,.03])b.box(-.13+x,y,.5,.007,.007,1,k);for(let i=1;i<12;i++){b.box(-.13,.0,i/12,.066,.066,.006,k)}b.box(-.07,0,.86,.09,.012,.012,k);b.box(-.07,0,.55,.09,.012,.012,k);b.box(0,0,-.004,.3,.24,.012,0x8d9095);return b}};
const near=(a,b)=>Math.abs(a-b)<4e-4;
export function space({T,RE,vec,scene,earth,S,cam,coarse,calm,keep,now=()=>Date.now()}){const G=new T.Group;G.name='Space';earth.add(G);const at=placer(T,RE,vec),F={},M=new T.Matrix4,P=new T.Vector3,REAL={iss:109,css:55,hst:13.2,gps:19,sat:10,rb:10},WID={},DT=dots(T,G,700,0xffd76a),api={G,real:false,on:true,roc:true,sats:[],launches:[],follow:null,state:'off',rstate:'off',src:'',changed(){},n:0};
 const wid=k=>WID[k]??=(()=>{const g=SAT[k](T);g.computeBoundingBox();const b=g.boundingBox,w=Math.max(b.max.x-b.min.x,b.max.y-b.min.y,b.max.z-b.min.z);g.dispose();return w})();
 const herdOf=k=>F[k]??=herd(T,SAT[k](T),k=='iss'||k=='css'||k=='hst'?2:400,G);
 // ---- satellites
 const csv=t=>{const L=t.trim().split(/\r?\n/),h=L[0].split(',');if(h[0]!='OBJECT_NAME')throw Error('no orbit data');return L.slice(1).map(l=>{const v=l.split(','),o={};h.forEach((k,i)=>o[k]=i<3||k=='CLASSIFICATION_TYPE'?v[i]:+v[i]);return o})};
 const take=J=>{let nr=0;const seen=new Set,out=[];for(const[g,rows]of J){const I=rows.find(o=>/^ISS \(ZARYA/.test(o.OBJECT_NAME)),C=rows.find(o=>/^CSS \(TIANHE/.test(o.OBJECT_NAME));for(const o of rows){if(seen.has(o.NORAD_CAT_ID))continue;seen.add(o.NORAD_CAT_ID);const n=o.OBJECT_NAME,k=/^ISS \(ZARYA/.test(n)?'iss':/^CSS \(TIANHE/.test(n)?'css':n=='HST'?'hst':/ R\/B| DEB/.test(n)?'rb':g=='gps-ops'?'gps':'sat';
   if(g=='stations'&&k=='sat'&&[I,C].some(q=>q&&near(q.MEAN_MOTION,o.MEAN_MOTION)&&Math.abs(q.INCLINATION-o.INCLINATION)<.05))continue;   // docked: part of the station already
   try{const rec=json2satrec(o);if(!rec.error&&(k!='rb'||(nr=(nr||0)+1)<=14))out.push({n:{iss:'Space Station (ISS)',css:'Tiangong space station',hst:'Hubble telescope'}[k]||n,k,rec,id:o.NORAD_CAT_ID})}catch{}}}return out};
 const RANK=['iss','css','hst'];let busy=0,due=0;
 async function load(){busy=1;let c;try{c=JSON.parse(keep('orbits')||'null')}catch{}
  // CelesTrak renews its data every 2 hours and asks not to fetch it more often
  if(c&&now()-c.t<72e5){api.sats=take(c.J);api.state='live';due=c.t+72e5}
  else{api.state='wait';api.changed();try{const J=[];for(const g of['stations','visual','gps-ops','weather','science']){const r=await fetch(`https://celestrak.org/NORAD/elements/gp.php?GROUP=${g}&FORMAT=csv`,{signal:AbortSignal.timeout?.(2e4)});if(!r.ok)throw Error('orbits '+r.status);J.push([g,csv(await r.text())])}api.sats=take(J);api.state='live';due=now()+72e5;keep('orbits',JSON.stringify({t:now(),J}))}
   catch(e){console.warn('satellites',e.message);due=now()+72e5;if(c&&now()-c.t<6048e5){api.sats=take(c.J);api.state='live'}else api.state='fail'}}
  api.sats.sort((a,b)=>(RANK.indexOf(a.k)+4)%4-(RANK.indexOf(b.k)+4)%4);const f=api.follow;if(f)api.follow=api.sats.find(s=>s.id==f.id)||null;busy=0;api.changed()}
 const where=(s,d)=>{const r=propagate(s.rec,d),p=r?.position;if(!p||!isFinite(p.x))return null;const g=eciToGeodetic(p,gstime(d));return[g.latitude/D,g.longitude/D,g.height*1e3]};
 const step=(s,d)=>{if(s.sim)return void fl.spot(max(0,fl.time(+d)),s);const a=where(s,d);if(!a||a[2]<8e4){s.la=null;return}const b=where(s,new Date(+d+4e3));s.la=a[0];s.lo=a[1];s.h=a[2];if(b)s.tr=atan2(((b[1]-a[1]+540)%360-180)*cos(a[0]*D),b[0]-a[0])/D};
 api.find=n=>api.sats.find(s=>s.id==n);api.where=s=>{step(s,new Date(now()));return s};
 // ---- rockets
 let rb=0,rd=0;async function rockets(){rb=1;let c;try{c=JSON.parse(keep('launches')||'null')}catch{}
  const hot=c?.L.some(e=>Math.abs(e.t-now())<9e5);if(!(c&&now()-c.t<(hot?36e4:36e5))){api.rstate='wait';api.changed();try{const r=await fetch('https://ll.thespacedevs.com/2.3.0/launches/upcoming/?limit=25&mode=normal',{signal:AbortSignal.timeout?.(2e4)});if(!r.ok)throw Error('launches '+r.status);const J=await r.json();c={t:now(),L:J.results.map(e=>({n:e.name,t:+new Date(e.net),p:e.net_precision?.name||'',s:e.status?.abbrev||'',la:+e.pad.latitude,lo:+e.pad.longitude,w:e.pad.location?.name||'',r:e.rocket?.configuration?.full_name||e.name})).filter(e=>isFinite(e.la)&&isFinite(e.lo))};keep('launches',JSON.stringify(c))}catch(e){console.warn('rockets',e.message);if(!c||now()-c.t>6048e5)c=null}}
  rd=now()+(c?.L.some(e=>Math.abs(e.t-now())<12e5)?36e4:6e5);api.launches=(c?.L||[]).filter(e=>e.t>now()-12e5||!/Second|Minute|Hour/.test(e.p));api.rstate=c?'live':'fail';rb=0;api.changed()}
 const R={},TW=herd(T,RK.tower(T).done(),20,G),fl=api.flight=flight({T,scene,earth,vec,coarse});fl.radius(RE);
 // a launch that is happening right now, by the published time and status
 api.liveNow=l=>/Second|Minute/.test(l.p)&&/Go|Flight|Success|Deployed/i.test(l.s)&&now()>l.t-3e3&&now()<l.t+END(kindOf(l.r))*1e3;
 api.soon=()=>api.launches.find(l=>/Second|Minute/.test(l.p)&&/Go|Flight|Success/i.test(l.s)&&now()>l.t-6e5&&now()<l.t+END(kindOf(l.r))*1e3);
 let last=0;
 api.tick=(t,town,off)=>{G.visible=!off&&(api.on||api.roc);api.src='';api.n=0;if(!G.visible)return false;const ms=now(),globe=S.d>4e6||api.follow;let act=false;for(const k in F)F[k].start();for(const k in R)R[k].start();TW.start();DT.start();
  if(api.on&&globe&&!api.follow?.sim){if(!busy&&ms>due)load();const all=ms-last>900;if(all)last=ms;const d=new Date(ms);for(const s of api.sats){if(all||s==api.follow||s.la===undefined)step(s,d);if(s.la==null)continue;const[, ,u]=vec(s.la,s.lo);P.copy(u).multiplyScalar(RE+s.h);P.z-=RE;const c=earth.localToWorld(P).distanceTo(cam.position),big=s.k=='iss'||s.k=='css'||s.k=='hst',sc=api.real?REAL[s.k]/wid(s.k):s==api.follow?max(4e4,c*.05):min(big?1.1e6:5.5e5,c*(big?.05:.021));if(api.real&&c>3e4)DT.put(P);herdOf(s.k).put(at(s.la,s.lo,s.h,s.tr||0,sc));api.n++}
   if(api.n)api.src='Satellites: CelesTrak';if(api.follow&&!calm)act=true}
  if(api.roc){if(!rb&&ms>rd)rockets();const seen=[];api.pads=0;if(town)for(const l of api.launches){if(seen.some(q=>hypot(q.la-l.la,q.lo-l.lo)<(globe?3:.004)))continue;seen.push(l);const gr=town?.(l.la,l.lo);let sc,h;const k=kindOf(l.r),H=tallOf(k);if(gr){sc=H;h=gr.z;api.pads=1}else continue;const h2=R[k]??=herd(T,whole(T,k),20,G);
    TW.put(at(l.la,l.lo,h,90,sc,0,sc*.94));if(fl.l?.n!=l.n)h2.put(at(l.la,l.lo,h,90,sc))}
   if(town&&seen.length&&api.pads)api.src+=(api.src?' | ':'')+'Launches: The Space Devs'}
  for(const k in F)F[k].end();for(const k in R)R[k].end();TW.end();DT.end();return act&&!calm};
 return api}
export const about=k=>NAME[k];
