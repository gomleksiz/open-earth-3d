// Real buildings made from many drone photos (photogrammetry). Each one is a small GLB in ph/, listed in photo3d.json with its place and outline.
// The town builder leaves the drawn building out where one of these stands (live.js), and levels the ground under it.
export function photoPlaces({T,GLTF,coarse,wake,model}){const api={on:true,list:[],now:[],n:0},D=Math.PI/180,lit=new Set;let dark=0;
 api.ready=fetch('photo3d.json').then(r=>r.json()).then(j=>{api.list=j.places;api.src=j.src;return j.places}).catch(()=>[]);
 api.near=s=>api.on?api.list.filter(e=>Math.hypot((e.y-s.y)*111e3,(((e.x-s.x+540)%360)-180)*111e3*Math.cos(s.y*D))<1500):[];
 const col=m=>m.color.setScalar(m.userData.gain*(1-.9*dark));
 // the photos already hold daylight, so the model is not lit again: at night and in storms it only gets darker
 api.light=v=>{v=Math.max(0,Math.min(1,v));if(Math.abs(v-dark)<.004)return;dark=v;for(const m of lit)col(m)};
 // puts the models that belong here into a finished town
 api.fill=async(w,s,still,RE)=>{api.now=[];for(const e of api.near(s)){const x=(e.x-s.x)*D*RE*Math.cos(s.y*D),y=(e.y-s.y)*D*RE;if(Math.max(Math.abs(x),Math.abs(y))>w.H-45)continue;
   try{if(e.js){const[f,{mergeGeometries:g}]=await Promise.all([import(`./${e.mod||e.id}.js`),import('./BufferGeometryUtils.js')]);if(!still())return;const m=await f[e.mod||e.id](T,g,coarse,e,(X,Y)=>w.gz(x+X,y+Y)-w.gz(x,y));if(!still())return;m.position.set(x,y,w.gz(x,y)+(e.z??.05));m.rotation.z=-e.up*D;m.name='Landmark';w.G.add(m);api.now.push(e);wake();api.shown?.(e);continue}   // drawn by code
    if(e.lm){const m=await model(e.lm,e.hide);if(!still())return;m.position.set(x,y,w.gz(x,y)+.1);m.rotation.z=-e.up*D;m.name='Landmark';w.G.add(m);api.now.push(e);wake();api.shown?.(e);continue}   // built by hand, lit by the sun like the rest of the town
    const r=await fetch(`ph/${e.id}${coarse&&!e.one?'_s':''}.glb`);if(!r.ok)throw Error(r.status);const g=await new GLTF().parseAsync(await r.arrayBuffer(),''),h=new T.Group;if(!still())return;g.scene.rotation.x=Math.PI/2;h.add(g.scene);h.position.set(x,y,w.gz(x,y)+.16);h.name='Photo';
    g.scene.traverse(o=>{if(!o.isMesh)return;const m=o.material;m.userData.gain=g.parser.json.extras.gain;m.map.anisotropy=8;m.side=T.DoubleSide;m.transparent=true;m.depthWrite=true;m.forceSinglePass=true;m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-4;col(m);lit.add(m);m.addEventListener('dispose',()=>lit.delete(m))});
    w.G.add(h);if(e.walk)walk(w,h,x,y);if(e.at)w.at=[x+e.at[0],y+e.at[1]];api.now.push(e);wake();api.shown?.(e)}catch(x){console.warn('photo building',e.id,x.message)}}};
 api.credit=()=>{const a=api.now;return[a.some(e=>!e.src)&&'3D from photos: '+api.src,...a.map(e=>e.src)].filter(Boolean).join(' | ')};
 return api}
// people walk on the photo ground, not on the drawn ground under it: the lowest surface in every 1.5 m square, and how far each square is from a wall or a drop
function walk(w,h,x0,y0){h.updateMatrixWorld(true);const Q=1.5,inv=h.matrixWorld.clone().invert();let o=null;h.traverse(m=>{if(m.isMesh)o=m});if(!o)return;const M=inv.multiply(o.matrixWorld),P=o.geometry.attributes.position,I=o.geometry.index.array,n=P.count,X=new Float32Array(n*3),v=o.position.clone();let r=0;
 for(let i=0;i<n;i++){v.fromBufferAttribute(P,i).applyMatrix4(M);X[i*3]=v.x;X[i*3+1]=v.y;X[i*3+2]=v.z;r=Math.max(r,Math.abs(v.x),Math.abs(v.y))}
 const N=2*Math.ceil(r/Q)+3,c0=(N-1)/2,z=new Float32Array(N*N).fill(1e9),c=new Float32Array(N*N).fill(9),put=(x,y,h)=>{const k=Math.round(y/Q+c0)*N+Math.round(x/Q+c0);if(h<z[k])z[k]=h};for(let i=0;i<n;i++)put(X[i*3],X[i*3+1],X[i*3+2]);
 for(let t=0;t<I.length;t+=3){const a=I[t]*3,b=I[t+1]*3,d=I[t+2]*3,m=Math.ceil(Math.max(Math.abs(X[a]-X[b]),Math.abs(X[a+1]-X[b+1]),Math.abs(X[a]-X[d]),Math.abs(X[a+1]-X[d+1]),Math.abs(X[b]-X[d]),Math.abs(X[b+1]-X[d+1]))/Q*1.5);if(m<2)continue;for(let i=0;i<=m;i++)for(let j=0;j<=m-i;j++){const u=i/m,s=j/m,q=1-u-s;put(X[a]*q+X[b]*u+X[d]*s,X[a+1]*q+X[b+1]*u+X[d+1]*s,X[a+2]*q+X[b+2]*u+X[d+2]*s)}}
 for(let i=1;i<N-1;i++)for(let j=1;j<N-1;j++){const k=i*N+j;if(z[k]>1e8)continue;for(const d of[1,-1,N,-N])if(z[k+d]<1e8&&Math.abs(z[k+d]-z[k])>1.6)c[k]=0}
 for(const s of[1,-1])for(let q=0;q<N*N;q++){const k=s>0?q:N*N-1-q,j=k%N,i=(k-j)/N;if(i<1||j<1||i>N-2||j>N-2)continue;c[k]=Math.min(c[k],c[k-s]+Q,c[k-s*N]+Q,c[k-s*N-s]+Q*1.4,c[k-s*N+s]+Q*1.4)}
 const low=(a,s)=>{const o=a.slice();for(let i=0;i<N;i++)for(let j=0;j<N;j++)for(let d=-8;d<=8;d++){const q=(s==1?j:i)+d;if(q>=0&&q<N)o[i*N+j]=Math.min(o[i*N+j],a[i*N+j+d*s])}return o},lo=low(low(z,1),N);   // to tell roofs and wall tops from the ground
 const zb=h.position.z,at=(x,y)=>{const i=Math.round((y-y0)/Q+c0),j=Math.round((x-x0)/Q+c0),k=i*N+j;return i<0||j<0||i>=N||j>=N||z[k]>1e8?-1:k},g=w.ground,ce=w.cell;
 w.ground=(x,y)=>{const k=at(x,y);return k<0?g(x,y):Math.max(g(x,y),z[k]+zb)};w.cell=(x,y)=>{const e=ce(x,y),k=at(x,y);return k<0||!e?e:{...e,p:z[k]-lo[k]>3.5?2:1,c:e.c?c[k]:0,z:Math.max(e.z,z[k]+zb)}}}
