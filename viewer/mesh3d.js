// Whole cities made from aerial photos (photogrammetry), streamed as 3D Tiles or I3S scene layers from the city's own open server while you look at them.
// mesh3d.json lists them. In such a city the drawn town is swapped for the photo mesh; street view keeps the drawn town, since these meshes look melted up close.
export function photoCity({T,GLTF,coarse,wake}){const D=Math.PI/180,A=6378137,E2=6.69437999014e-3,M=new T.Group,Q=new T.Quaternion,V=new T.Vector3,F=new T.Frustum,X=new T.Matrix4,SP=new T.Sphere,ld=new GLTF;M.name='Photo city';M.visible=false;
 const api={on:true,list:[],now:null,M,busy:0,shown:0,ready:0,bad:0},MAX=coarse?130:420,PX=coarse?3.2:1.7,NET=coarse?5:10;let city=null,root=null,O=null,R=null,key='',dark=0,tick=0,want=[],drawn=[],kept=new Set;
 api.load=fetch('mesh3d.json').then(r=>r.json()).then(j=>api.list=j.cities).catch(()=>[]);
 const ecef=(la,lo,h)=>{la*=D;lo*=D;const s=Math.sin(la),c=Math.cos(la),N=A/Math.sqrt(1-E2*s*s);return[(N+h)*c*Math.cos(lo),(N+h)*c*Math.sin(lo),(N*(1-E2)+h)*s]};
 // rows: east, north, up at the middle of the town
 const frame=(la,lo)=>{la*=D;lo*=D;const s=Math.sin(la),c=Math.cos(la),S=Math.sin(lo),C=Math.cos(lo);return[[-S,C,0],[-s*C,-s*S,c],[c*C,c*S,s]]},loc=p=>{const x=p[0]-O[0],y=p[1]-O[1],z=p[2]-O[2];return R.map(r=>r[0]*x+r[1]*y+r[2]*z)};
 const at=(la,lo)=>api.list.find(c=>c.boxes.some(b=>lo>b[0]&&lo<b[2]&&la>b[1]&&la<b[3]));api.at=at;
 const node=(j,base,up)=>{const b=j.boundingVolume,s=b.sphere;return{c:s.slice(0,3),r:s[3],e:j.geometricError??0,u:j.content&&(j.content.uri||j.content.url).replace(/\\/g,'/'),base,k:(j.children||[]).filter(q=>q.boundingVolume.sphere).map(q=>node(q,base,up+1)),st:0,use:0,lv:up}};
 // map grids: Mercator, and transverse Mercator (UTM and New Zealand) -> longitude, latitude in degrees
 const tm=(l0,k0,x0,y0)=>{const f=1/298.257222101,n=f/(2-f),B=A/(1+n)*(1+n*n/4+n**4/64),b=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480],d=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15];return(x,y)=>{const X=(y-y0)/(k0*B),Y=(x-x0)/(k0*B);let u=X,v=Y;b.forEach((c,i)=>{const m=2*i+2;u-=c*Math.sin(m*X)*Math.cosh(m*Y);v-=c*Math.cos(m*X)*Math.sinh(m*Y)});const q=Math.asin(Math.sin(u)/Math.cosh(v));let la=q;d.forEach((c,i)=>la+=c*Math.sin((2*i+2)*q));return[l0+Math.atan2(Math.sinh(v),Math.cos(u))/D,la/D]}};
 const GRID={4326:(x,y)=>[x,y],3857:(x,y)=>[x/A/D,(2*Math.atan(Math.exp(y/A))-Math.PI/2)/D],2193:tm(173,.9996,16e5,1e7),7856:tm(153,.9996,5e5,1e7)};api.grid=GRID;
 // how one step in the grid moves you east and north, in metres
 const steps=(G,x,y,e)=>{const[o,a]=G(x,y),s=Math.sin(a*D),w=Math.sqrt(1-E2*s*s),ew=A/w*Math.cos(a*D)*D/e,ns=A*(1-E2)/w**3*D/e,p=G(x+e,y),q=G(x,y+e);return[(p[0]-o)*ew,(q[0]-o)*ew,(p[1]-a)*ns,(q[1]-a)*ns]};
 // I3S: the tree comes in pages of 64 pieces
 const piece=(L,i,up,from)=>{const P=L.pages[i>>6],n=P?.[i&63];if(!n)return{c:from.c,r:from.r,e:1e9,u:'/nodepages/'+(i>>6),L,i,k:[],st:0,use:0,lv:up};const c=n.obb.center,G=GRID[L.g],P2=G(c[0],c[1]),J=steps(G,c[0],c[1],L.g==4326?1e-4:10),r=Math.hypot(...n.obb.halfSize)*(L.g==3857?Math.cos(P2[1]*D):1),q={J,c:ecef(P2[1],P2[0],c[2]+L.z),r,e:n.mesh?r*2.8/Math.sqrt(Math.max(1,n.lodThreshold||1)):1e9,u:n.mesh&&'/nodes/'+n.mesh.geometry.resource,L,m:n.mesh,st:0,use:0,lv:up,k:[]};q.kids=n.children;return q};
 const grow=n=>{if(n.kids){n.k=n.kids.map(i=>piece(n.L,i,n.lv+1,n));n.kids=null}};
 async function i3s(n,me){const L=n.L;if(!n.m){const p=n.i>>6;L.pages[p]??=(L.get??={})[p]??=null;L.get??={};if(!L.pages[p])L.pages[p]=(await(L.get[p]??=fetch(L.url+n.u).then(r=>r.json()))).nodes;const q=piece(L,n.i,n.lv,n);Object.assign(n,q,{key:''});return}
  const[b,t]=await Promise.all([fetch(L.url+n.u+'/geometries/0').then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}),n.m.material?.resource==null?null:new Promise((ok,no)=>{const i=new Image;i.crossOrigin='anonymous';i.onload=()=>ok(i);i.onerror=()=>no(Error('picture'));i.src=L.url+'/nodes/'+n.m.material.resource+'/textures/0'})]);if(me!==city)return;
  const N=new DataView(b).getUint32(0,true),p=new Float32Array(b.slice(8,8+N*12)),u0=8+N*(L.bare?12:24),uv=new Float32Array(b.slice(u0,u0+N*8)),[a,c,d,e]=n.J;for(let i=0;i<3*N;i+=3){const x=p[i],y=p[i+1];p[i]=a*x+c*y;p[i+1]=d*x+e*y}
  const g=new T.Group,q=new T.BufferGeometry;q.setAttribute('position',new T.BufferAttribute(p,3));q.setAttribute('uv',new T.BufferAttribute(uv,2));let x=null;if(t){x=new T.Texture(t);x.flipY=false;x.colorSpace=T.SRGBColorSpace;x.anisotropy=4;x.needsUpdate=true}const m=new T.Mesh(q,new T.MeshBasicMaterial({map:x,toneMapped:false,side:T.DoubleSide}));m.material.color.setScalar(1-.88*dark);g.add(m);n.o={g,rtc:n.c,flat:1};n.st=2;kept.add(n);put(n);g.visible=false;M.add(g)}
 const put=n=>{const p=loc(n.o.rtc);n.o.g.position.set(...p);n.o.flat?n.o.g.quaternion.identity():n.o.g.quaternion.copy(Q)};
 const drop=n=>{n.o?.g.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.map?.dispose();o.material.dispose()}});n.o?.g.removeFromParent();n.o=null;n.st=0;kept.delete(n)};
 const clear=()=>{for(const n of[...kept])drop(n);root=null;city=null;key='';drawn=[];api.now=null;api.ready=0;M.visible=false;M.removeFromParent()};
 async function get(n){const me=city;n.st=1;api.busy++;try{if(n.L)return await i3s(n,me);const r=await fetch(city.url+n.base+n.u);if(!r.ok)throw Error(r.status);
   if(/\.json$/.test(n.u)){const j=await r.json();if(me!==city)return;const b=(n.base+n.u).replace(/[^/]*$/,''),q=node(j.root,b,n.lv);Object.assign(n,{u:q.u,base:b,k:q.k,e:q.e,st:0});return}
   const b=await r.arrayBuffer(),v=new DataView(b),[a,c,d,e]=[12,16,20,24].map(i=>v.getUint32(i,true)),ft=JSON.parse(new TextDecoder().decode(new Uint8Array(b,28,a))),g=(await ld.parseAsync(b.slice(28+a+c+d+e),'')).scene;if(me!==city)return;
   g.traverse(o=>{if(o.isMesh){const m=o.material;o.material=new T.MeshBasicMaterial({map:m.map,toneMapped:false});o.material.color.setScalar(1-.88*dark);m.dispose();if(m.map)m.map.anisotropy=4;o.matrixAutoUpdate=false;o.castShadow=o.receiveShadow=false}});
   n.o={g,rtc:ft.RTC_CENTER||[0,0,0]};n.st=2;kept.add(n);put(n);g.visible=false;M.add(g)}catch(x){n.st=3;n.t=performance.now();api.bad++;api.err=n.u+' '+x.message}finally{api.busy--;wake()}}
 // which pieces to show: a piece is split when its rough edges would be bigger than PX pixels
 let cx,K;const near=n=>{const p=n.p;return Math.max(1,Math.hypot(p[0]-cx.x,p[1]-cx.y,p[2]-cx.z)-n.r)},seen=n=>{SP.center.set(...n.p).applyMatrix4(M.matrixWorld);SP.radius=n.r;return F.intersectsSphere(SP)};
 function pick(n,out){n.use=tick;if(n.kids)grow(n);if(n.key!==key){n.key=key;n.p=loc(n.c)}const d=near(n),err=n.e*K/d,fine=err<=PX||!n.k.length&&n.st==2;
  if(n.u&&n.st==0)want.push([/json$|pages/.test(n.u)?1e9:err*(n.lv<6?50:1),n]);
  if(n.st==3&&performance.now()-n.t>8e3)n.st=0;
  if(!fine&&n.k.length){const L=[];let ok=true;for(const k of n.k){if(k.key!==key){k.key=key;k.p=loc(k.c)}if(!seen(k)){continue}if(!pick(k,L))ok=false}if(ok||n.st!=2){out.push(...L);return ok}}
  if(!n.u&&!n.k.length)return true;   // an empty branch
  if(n.st==2){out.push(n);return true}return n.st==3&&!n.k.length}
 api.light=v=>{v=Math.max(0,Math.min(1,v));if(Math.abs(v-dark)<.004)return;dark=v;for(const n of kept)n.o.g.traverse(o=>o.isMesh&&o.material.color.setScalar(1-.88*v))};
 api.frame=(s,G,cam,h,street)=>{const c=api.on&&s?.live&&s.town&&G?at(s.y,s.x):null;if(!c){if(city)clear();if(s?.town)s.town.G.visible=true;return}
  if(c!==city){clear();city=c;const me=c;if(c.i3s)root={c:ecef(s.y,s.x,0),r:1e6,e:1e9,k:c.i3s.map(u=>piece({url:u,pages:[],z:c.geoid,g:c.grid||4326,bare:c.bare},0,0,{c:ecef(s.y,s.x,0),r:1e6})),st:0,use:0,lv:0};else fetch(c.url+'tileset.json').then(r=>r.json()).then(j=>{if(me===city){root=node(j.root,'',0);wake()}}).catch(()=>{api.bad++})}
  const k=s.id+s.y+','+s.x;if(M.parent!==G)G.add(M);if(k!==key){key=k;O=ecef(s.y,s.x,c.geoid+s.town.z0);R=frame(s.y,s.x);X.set(...R[0],0,...R[1],0,...R[2],0,0,0,0,1);Q.setFromRotationMatrix(X);X.makeRotationX(Math.PI/2);Q.multiply(new T.Quaternion().setFromRotationMatrix(X));for(const n of kept)put(n)}
  const show=!street&&api.ready;M.visible=!!show;s.town.G.visible=!show;api.now=show?c:null;if(!root||street)return;
  tick++;M.updateWorldMatrix(true,false);cx=M.worldToLocal(V.copy(cam.position));K=h/2/Math.tan(cam.fov*D/2);cam.updateMatrixWorld();F.setFromProjectionMatrix(X.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));want=[];const L=[],ok=pick(root,L);
  for(const n of drawn)n.o&&(n.o.g.visible=false);for(const n of L)n.o.g.visible=true;drawn=L;api.shown=L.length;
  if(!api.ready&&ok&&L.length>3&&Math.min(...L.map(n=>n.e))<=2){api.ready=1;wake()}
  want.sort((a,b)=>b[0]-a[0]);for(const[,n]of want){if(api.busy>=NET)break;get(n)}
  api.left=want.length;if(kept.size>MAX)for(const n of[...kept].sort((a,b)=>a.use-b.use).slice(0,kept.size-MAX))if(n.use<tick&&!L.includes(n))drop(n)};
 // how far the photo ground lies above the drawn ground, in the middle of what is shown (used by the tests)
 api.gap=w=>{const r=new T.Raycaster,o=[];for(let i=-4;i<5;i++)for(let j=-4;j<5;j++){const x=i*22,y=j*22;r.set(new T.Vector3(x,y,900).applyMatrix4(M.matrixWorld),new T.Vector3(0,0,-1).transformDirection(M.matrixWorld));const h=r.intersectObjects(drawn.map(n=>n.o.g),true)[0];if(h)o.push(M.worldToLocal(h.point.clone()).z-w.gz(x,y))}o.sort((a,b)=>a-b);return[o.length,...[.05,.2,.5].map(q=>+o[Math.floor(q*o.length)]?.toFixed(1))]};
 return api}
