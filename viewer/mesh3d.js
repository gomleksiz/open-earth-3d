// Whole cities made from aerial photos (photogrammetry), streamed as 3D Tiles or I3S scene layers from the city's own open server while you look at them.
// mesh3d.json lists them. In such a city the drawn town is swapped for the photo mesh, also in street view, where you walk on the photo ground.
export function photoCity({T,GLTF,coarse,wake,merge}){const D=Math.PI/180,A=6378137,E2=6.69437999014e-3,M=new T.Group,Q=new T.Quaternion,V=new T.Vector3,F=new T.Frustum,X=new T.Matrix4,SP=new T.Sphere,ld=new GLTF;M.name='Photo city';M.visible=false;
 // some cities pack their pieces with Draco: the unpacker is only fetched there
 let dr;const draco=()=>dr??=(async()=>{const[t,b]=await Promise.all([fetch('draco.js').then(r=>r.text()),fetch('draco.wasm').then(r=>r.arrayBuffer())]);return{d:await Function(t+';return DracoDecoderModule')()({wasmBinary:b})}})().catch(e=>{dr=null;throw e});
 ld.setDRACOLoader({preload(){draco().catch(()=>{})},decodeDracoFile(buf,ok,ids,types,space,no){draco().then(({d})=>{const q=new d.DecoderBuffer,de=new d.Decoder,me=new d.Mesh,g=new T.BufferGeometry;try{q.Init(new Int8Array(buf),buf.byteLength);const s=de.DecodeBufferToMesh(q,me);if(!s.ok())throw Error(s.error_msg());for(const k of['position','uv']){if(ids[k]==null)continue;const a=de.GetAttributeByUniqueId(me,ids[k]),c=a.num_components(),n=me.num_points()*c,p=d._malloc(n*4);de.GetAttributeDataArrayForAllPoints(me,a,d.DT_FLOAT32,n*4,p);g.setAttribute(k,new T.BufferAttribute(new Float32Array(d.HEAPF32.buffer,p,n).slice(),c));d._free(p)}const n=me.num_faces()*3,p=d._malloc(n*4);de.GetTrianglesUInt32Array(me,n*4,p);g.setIndex(new T.BufferAttribute(new Uint32Array(d.HEAPF32.buffer,p,n).slice(),1));d._free(p);ok(g)}finally{d.destroy(q);d.destroy(me);d.destroy(de)}}).catch(e=>no?.(e))}});
 const api={on:true,list:[],now:null,M,busy:0,shown:0,ready:0,bad:0},MAX=coarse?130:420,PX=coarse?3.2:1.7,NET=coarse?5:10;let city=null,root=null,O=null,R=null,key='',dark=0,tick=0,want=[],drawn=[],kept=new Set;
 api.load=fetch('mesh3d.json').then(r=>r.json()).then(j=>api.list=j.cities).catch(()=>[]);
 const ecef=(la,lo,h)=>{la*=D;lo*=D;const s=Math.sin(la),c=Math.cos(la),N=A/Math.sqrt(1-E2*s*s);return[(N+h)*c*Math.cos(lo),(N+h)*c*Math.sin(lo),(N*(1-E2)+h)*s]};
 // rows: east, north, up at the middle of the town
 const frame=(la,lo)=>{la*=D;lo*=D;const s=Math.sin(la),c=Math.cos(la),S=Math.sin(lo),C=Math.cos(lo);return[[-S,C,0],[-s*C,-s*S,c],[c*C,c*S,s]]},loc=p=>{const x=p[0]-O[0],y=p[1]-O[1],z=p[2]-O[2];return R.map(r=>r[0]*x+r[1]*y+r[2]*z)};
 const at=(la,lo)=>api.list.find(c=>c.boxes.some(b=>lo>b[0]&&lo<b[2]&&la>b[1]&&la<b[3]));api.at=at;
 // The photos come out pale and flat, so they are graded: deeper shadows, less glare, more colour. Where a city has copper roofs (tone 1), their washed-out mint goes back to teal.
 const tone={value:0},wb={value:new T.Vector3(1,1,1)},HID=new T.Matrix4().makeTranslation(0,0,-1e6),cuts=[];
 const mat=map=>{const m=new T.MeshBasicMaterial({map,toneMapped:false,side:T.DoubleSide});m.userData.cut={value:HID};m.color.setScalar(1-.88*dark);m.customProgramCacheKey=()=>'photo city';m.onBeforeCompile=s=>{s.uniforms.tone=tone;s.uniforms.wb=wb;s.uniforms.cut=m.userData.cut;
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform mat4 cut;varying vec3 vCut;').replace('#include <begin_vertex>','#include <begin_vertex>\nvCut=(cut*vec4(position,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform float tone;uniform vec3 wb;varying vec3 vCut;
vec3 grade(vec3 c){c=pow(max(c,0.),vec3(1./2.2))*wb;float l=dot(c,vec3(.3,.59,.11));
 float mx=max(c.g,c.b),mint=smoothstep(.066,.112,(mx-c.r)/max(mx,.01))*smoothstep(-.05,-.01,c.g-c.b)*smoothstep(.3,-.02,c.g-c.b-.35*(c.g-c.r)-.02)*smoothstep(.26,.42,l)*smoothstep(.93,.84,l)*step(c.r,c.b+.004);
 c=mix(vec3(l),c,1.3);c=mix(c,smoothstep(0.,1.,c),.26);c-=.11*c*c;
 c=mix(c,l*vec3(.56,.97,.86),mint*tone*.85);return pow(max(c,0.),vec3(2.2));}`).replace('#include <map_fragment>',`vec2 ab=abs(vCut.xy);if(vCut.z>-.75&&(ab.x<13.8&&ab.y<31.9||ab.y<13.8&&ab.x<31.9||max(ab.x,ab.y)<17.8))discard;
#include <map_fragment>
diffuseColor.rgb=grade(diffuseColor.rgb);`)};return m};
 // a short copy of a city's index, kept here because the real one is 21 MB (region in degrees)
 const whole=t=>({boundingVolume:{region:t.b.map((v,i)=>i<4?v*D:v)},geometricError:t.e,content:t.u&&{uri:t.u},children:(t.k||[]).map(whole)});
 const node=(j,base,up,o=[0,0,0])=>{const w=j.transform;if(w)o=[o[0]+w[12],o[1]+w[13],o[2]+w[14]];const b=j.boundingVolume,q=b.box,g=b.region,s=g?[...ecef((g[1]+g[3])/2/D,(g[0]+g[2])/2/D,(g[4]+g[5])/2),Math.hypot((g[2]-g[0])*Math.cos(g[1]),g[3]-g[1],(g[5]-g[4])/A)*A/2]:b.sphere||[q[0],q[1],q[2],Math.sqrt(q.slice(3).reduce((a,v)=>a+v*v,0))];return{o3:o,c:s.slice(0,3).map((v,i)=>v+o[i]),r:s[3],e:(j.geometricError??0)*(city?.es||1),u:j.content&&(j.content.uri||j.content.url).replace(/\\/g,'/'),base,k:(j.children||[]).filter(q=>q.boundingVolume.sphere||q.boundingVolume.box||q.boundingVolume.region).map(q=>node(q,base,up+1,o)),st:0,use:0,lv:up}};
 // map grids: Mercator, and transverse Mercator (UTM and New Zealand) -> longitude, latitude in degrees
 const tm=(l0,k0,x0,y0)=>{const f=1/298.257222101,n=f/(2-f),B=A/(1+n)*(1+n*n/4+n**4/64),b=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480],d=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15];return(x,y)=>{const X=(y-y0)/(k0*B),Y=(x-x0)/(k0*B);let u=X,v=Y;b.forEach((c,i)=>{const m=2*i+2;u-=c*Math.sin(m*X)*Math.cosh(m*Y);v-=c*Math.cos(m*X)*Math.sinh(m*Y)});const q=Math.asin(Math.sin(u)/Math.cosh(v));let la=q;d.forEach((c,i)=>la+=c*Math.sin((2*i+2)*q));return[l0+Math.atan2(Math.sinh(v),Math.cos(u))/D,la/D]}};
 const GRID={4326:(x,y)=>[x,y],3857:(x,y)=>[x/A/D,(2*Math.atan(Math.exp(y/A))-Math.PI/2)/D],2193:tm(173,.9996,16e5,1e7),7856:tm(153,.9996,5e5,1e7)};api.grid=GRID;
 // how one step in the grid moves you east and north, in metres
 const steps=(G,x,y,e)=>{const[o,a]=G(x,y),s=Math.sin(a*D),w=Math.sqrt(1-E2*s*s),ew=A/w*Math.cos(a*D)*D/e,ns=A*(1-E2)/w**3*D/e,p=G(x+e,y),q=G(x,y+e);return[(p[0]-o)*ew,(q[0]-o)*ew,(p[1]-a)*ns,(q[1]-a)*ns]};
 // I3S: the tree comes in pages of 64 pieces
 const piece=(L,i,up,from)=>{const P=L.pages[i>>6],n=P?.[i&63];if(!n)return{c:from.c,r:from.r,e:1e9,u:'/nodepages/'+(i>>6),L,i,k:[],st:0,use:0,lv:up};const c=n.obb.center,G=GRID[L.g],P2=G(c[0],c[1]),J=steps(G,c[0],c[1],L.g==4326?1e-4:10),r=Math.hypot(...n.obb.halfSize)*(L.g==3857?Math.cos(P2[1]*D):1),q={J,c:ecef(P2[1],P2[0],c[2]+L.z),r,e:n.mesh?r*(L.es||1)*2.8/Math.sqrt(Math.max(1,n.lodThreshold||1)):1e9,u:n.mesh&&'/nodes/'+n.mesh.geometry.resource,L,m:n.mesh,st:0,use:0,lv:up,k:[]};q.kids=n.children;return q};
 // older I3S (1.5 and before) has one small description file per piece instead of pages
 const old=(L,id,m,up)=>({c:ecef(m[1],m[0],m[2]+L.z),r:m[3],e:1e9,u:'/nodes/'+id,L,id,old:1,k:[],st:0,use:0,lv:up});
 async function older(n){const j=await(await fetch(n.L.url+n.u)).json(),L=n.L,m=j.mbs,t=+j.lodSelection?.[0]?.maxError||0;n.k=(j.children||[]).map(q=>old(L,q.id,q.mbs,n.lv+1));n.old=0;if(!j.geometryData){n.u=null;n.st=0;return}n.J=steps(GRID[4326],m[0],m[1],1e-4);n.e=t?m[3]*2.8/t:1e9;n.m={at:1,tex:j.textureData?.[0]&&n.u+'/textures/0_0'};n.st=0}
 const grow=n=>{if(n.kids){n.k=n.kids.map(i=>piece(n.L,i,n.lv+1,n));n.kids=null}};
 async function i3s(n,me){const L=n.L;if(n.old)return older(n);if(!n.m){const p=n.i>>6;L.pages[p]??=(L.get??={})[p]??=null;L.get??={};if(!L.pages[p])L.pages[p]=(await(L.get[p]??=fetch(L.url+n.u).then(r=>r.json()))).nodes;const q=piece(L,n.i,n.lv,n);Object.assign(n,q,{key:''});return}
  const[b,t]=await Promise.all([fetch(L.url+n.u+'/geometries/0').then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}),!n.m.tex&&n.m.material?.resource==null?null:new Promise((ok,no)=>{const i=new Image;i.crossOrigin='anonymous';i.onload=()=>ok(i);i.onerror=()=>no(Error('picture'));i.src=L.url+(n.m.tex||'/nodes/'+n.m.material.resource+'/textures/0')})]);if(me!==city)return;
  const N=new DataView(b).getUint32(0,true),p=new Float32Array(b.slice(8,8+N*12)),u0=8+N*(L.bare?12:24),uv=new Float32Array(b.slice(u0,u0+N*8)),[a,c,d,e]=n.J;for(let i=0;i<3*N;i+=3){const x=p[i],y=p[i+1];p[i]=a*x+c*y;p[i+1]=d*x+e*y}
  const g=new T.Group,q=new T.BufferGeometry;q.setAttribute('position',new T.BufferAttribute(p,3));q.setAttribute('uv',new T.BufferAttribute(uv,2));let x=null;if(t){x=new T.Texture(t);x.flipY=false;x.colorSpace=T.SRGBColorSpace;x.anisotropy=4;x.needsUpdate=true}const m=new T.Mesh(q,mat(x));g.add(m);n.o={g,rtc:n.c,flat:1};n.st=2;kept.add(n);put(n);g.visible=false;M.add(g)}
 const put=n=>{const p=loc(n.o.rtc);n.o.g.position.set(...p);n.o.flat?n.o.g.quaternion.identity():n.o.g.quaternion.copy(Q);
  const c=cuts.find(c=>Math.hypot(p[0]-c.at[0],p[1]-c.at[1],p[2]-c.at[2])<n.r+60);n.o.g.updateMatrix();n.o.g.traverse(o=>{if(!o.isMesh)return;let u=o.material.userData.cut;if(!c){u.value=HID;return}const m=new T.Matrix4;for(let q=o;q;q=q==n.o.g?null:q.parent){if(q.matrixAutoUpdate)q.updateMatrix();m.premultiply(q.matrix)}u.value=m.premultiply(c.inv)})};
 // buildings made by hand in 3D that stand in for their melted photo copy: the photo mesh is cut away where they are
 async function models(c){for(const e of c.models||[]){try{e.f??=import('./'+e.js);const f=(await e.f)[e.fn];if(c!==city)return;const mg=await merge();if(c!==city)return;const g=e.g??=f(T,mg,coarse);if(!cuts.some(q=>q.e==e)){cuts.push({e,g,at:[0,0,0],inv:new T.Matrix4});M.add(g)}seat();wake()}catch(x){console.warn('model',e.js,x.message)}}}
 const seat=()=>{if(!O)return;for(const c of cuts){c.at=loc(ecef(c.e.y,c.e.x,c.e.h));c.g.position.set(...c.at);c.g.rotation.z=c.e.up*D;c.g.updateMatrix();c.inv=c.g.matrix.clone().invert()}for(const n of kept)put(n)};
 // Living things on the photo mesh: cars, people, boats and street lamps of the drawn town move over, and stand on the photo ground instead of the drawn one.
 // The photo ground is read from a picture of the heights seen from straight above; trees and parked cars are taken out of it.
 const LV=new T.Group,CELL=2.5;LV.name='Living things';let hm=null,home=null,last=0,sig='';
 const HMAT=new T.ShaderMaterial({side:T.DoubleSide,vertexShader:'varying float z;void main(){vec4 p=modelViewMatrix*vec4(position,1.);z=-p.z;gl_Position=projectionMatrix*p;}',fragmentShader:'varying float z;void main(){float v=clamp(z/800.,0.,.9999)*255.;gl_FragColor=vec4(floor(v)/255.,fract(v),0.,1.);}'});
 const slide=(A,n,r,f)=>{const B=new Float32Array(A.length),C=new Float32Array(A.length);for(let i=0;i<n;i++)for(let j=0;j<n;j++){let v=A[i*n+j];for(let k=Math.max(0,j-r),e=Math.min(n-1,j+r);k<=e;k++){const q=A[i*n+k];if(q===q&&(v!==v||f*q>f*v))v=q}B[i*n+j]=v}for(let i=0;i<n;i++)for(let j=0;j<n;j++){let v=B[i*n+j];for(let k=Math.max(0,i-r),e=Math.min(n-1,i+r);k<=e;k++){const q=B[k*n+j];if(q===q&&(v!==v||f*q>f*v))v=q}C[i*n+j]=v}return C};
 function heights(w,gl){const H=w.H,n=Math.round(2*H/CELL);if(!hm||hm.w!==w)hm={w,n,raw:new Float32Array(n*n).fill(NaN),z:null};
  const rt=new T.WebGLRenderTarget(n,n,{minFilter:T.NearestFilter,magFilter:T.NearestFilter,generateMipmaps:false}),c=new T.OrthographicCamera(-H,H,H,-H,0,800),S=new T.Scene,px=new Uint8Array(n*n*4),old=gl.getRenderTarget(),cc=new T.Color,ca=gl.getClearAlpha();gl.getClearColor(cc);
  c.matrixAutoUpdate=c.matrixWorldAutoUpdate=false;c.matrixWorld.copy(M.matrixWorld).multiply(X.makeTranslation(0,0,500));c.matrixWorldInverse.copy(c.matrixWorld).invert();S.matrixWorldAutoUpdate=false;S.overrideMaterial=HMAT;S.children=drawn.map(n=>n.o.g);const sh=gl.shadowMap.autoUpdate;gl.shadowMap.autoUpdate=false;
  try{gl.setRenderTarget(rt);gl.setClearColor(0,0);gl.clear();gl.render(S,c);gl.readRenderTargetPixels(rt,0,0,n,n,px)}finally{S.children=[];gl.setRenderTarget(old);gl.setClearColor(cc,ca);gl.shadowMap.autoUpdate=sh;rt.dispose()}
  const A=hm.raw;for(let i=0;i<n*n;i++)if(px[i*4+3]>250)A[i]=500-(px[i*4]+px[i*4+1]/255)/255*800;
  const open=slide(slide(A,n,5,-1),n,5,1),Z=new Float32Array(n*n).fill(NaN);for(let i=1;i<n-1;i++)for(let j=1;j<n-1;j++){const q=i*n+j,v=A[q];if(v!==v)continue;let a=v,b=v;for(const k of[-1,1,-n,n,-n-1,-n+1,n-1,n+1]){const u=A[q+k];if(u<a)a=u;if(u>b)b=u}Z[q]=b-a<.5?v:open[q]}
  hm.z=Z;for(let i=1;i<n-1;i++)for(let j=1;j<n-1;j++){const q=i*n+j;let s=0,m=0;for(const k of[0,-1,1,-n,n]){const u=Z[q+k];if(u===u&&Math.abs(u-Z[q])<1.2){s+=u;m++}}A.t??=0;(hm.y??=new Float32Array(n*n).fill(NaN))[q]=m?s/m:NaN}[hm.z,hm.y]=[hm.y,hm.z];hm.n=n;
  hm.at=(x,y)=>{const u=(x+H)/CELL-.5,v=(y+H)/CELL-.5,j=Math.floor(u),i=Math.floor(v);if(j<0||i<0||j>n-2||i>n-2)return NaN;const a=u-j,b=v-i,q=i*n+j,z=hm.z,p=z[q],r=z[q+1],s=z[q+n],t=z[q+n+1],o=(p+(r-p)*a)*(1-b)+(s+(t-s)*a)*b;return o===o?o:p===p?p:r===r?r:s===s?s:t}}
 // puts lamps and boats on the photo ground, or back
 const stand=(w,on)=>{const l=w.lamps;if(l?.isInstancedMesh){const a=l.instanceMatrix.array;l.userData.z??=Float32Array.from({length:l.count},(_,i)=>a[i*16+14]);for(let i=0;i<l.count;i++){const z=on?hm.at(a[i*16+12],a[i*16+13]):0;a[i*16+14]=on?(z===z?z:-90):l.userData.z[i]}l.instanceMatrix.needsUpdate=true;l.computeBoundingSphere?.()}
  for(const b of w.sea||[])if(b.x!=null&&w.G)b.z=w.gz(b.x,b.y)+(b.k?.05:.35)};
 const back=()=>{if(!home)return;const w=home;home=null;api.live=0;for(const o of[...LV.children])w.G.add(o);LV.removeFromParent();if(w.gz0){w.gz=w.gz0;w.gz0=null}stand(w,0)};
 const live=(w,G,gl)=>{const t=performance.now(),k=drawn.length+'|'+drawn.reduce((s,n)=>s+(n.o?.g.id||0),0);if((!hm||hm.w!==w||k!==sig&&!api.busy&&!api.left)&&t-last>1500){last=t;sig=k;heights(w,gl);if(home===w)stand(w,1)}if(!hm||hm.w!==w)return;
  if(home!==w){back();home=w;api.live=1;w.gz0=w.gz;w.gz=(x,y)=>{const z=hm?.w===w?hm.at(x,y):NaN;return z===z?z:-90};G.add(LV);LV.position.copy(w.G.position);LV.quaternion.copy(w.G.quaternion);stand(w,1)}
  for(const o of[w.carG,w.lamps])if(o&&o.parent===w.G)LV.add(o)};
 // share of the pieces needed for the first full view that are here (for the loading bar)
 api.part=()=>{const h=kept.size,n=h+api.busy+(api.left||0);return n<12?.1:h/n};
 api.solid=()=>({key:'photo'+key+'|'+sig,objs:[...drawn.filter(n=>n.o).map(n=>n.o.g),...cuts.map(c=>c.g)]});
 api.height=(x,y)=>hm?.at(x,y);
 const drop=n=>{n.o?.g.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.map?.dispose();o.material.dispose()}});n.o?.g.removeFromParent();n.o=null;n.st=0;kept.delete(n)};
 const clear=()=>{back();hm=null;for(const c of cuts)c.g.removeFromParent();cuts.length=0;for(const n of[...kept])drop(n);root=null;city=null;key='';drawn=[];api.now=null;api.ready=0;M.visible=false;M.removeFromParent()};
 // glTF 1.0, the first version of the format (Lyon): one buffer with points, texture places and JPEG pictures
 async function first(b,o,ft){const v=new DataView(b),n=v.getUint32(o+12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(b,o+20,n))),B=o+20+n,g=new T.Group,bv=k=>j.bufferViews[k],arr=(k,F,m)=>{const a=j.accessors[k],s=B+(bv(a.bufferView).byteOffset||0)+(a.byteOffset||0);return new F(b.slice(s,s+a.count*m*F.BYTES_PER_ELEMENT))};ft.RTC_CENTER=j.extensions?.CESIUM_RTC?.center||ft.RTC_CENTER;
  const walk=async(id,up)=>{const q=j.nodes[id],h=new T.Group;if(q.matrix){h.matrix.fromArray(q.matrix);h.matrixAutoUpdate=false}up.add(h);for(const m of q.meshes||[])for(const p of j.meshes[m].primitives){const e=new T.BufferGeometry;e.setAttribute('position',new T.BufferAttribute(arr(p.attributes.POSITION,Float32Array,3),3));if(p.attributes.TEXCOORD_0)e.setAttribute('uv',new T.BufferAttribute(arr(p.attributes.TEXCOORD_0,Float32Array,2),2));if(p.indices)e.setIndex(new T.BufferAttribute(arr(p.indices,j.accessors[p.indices].componentType==5125?Uint32Array:Uint16Array,1),1));
    let x=null;const t=j.textures?.[j.materials[p.material]?.values?.diffuse],w=t&&j.images[t.source]?.extensions?.KHR_binary_glTF;if(w){const s=B+(bv(w.bufferView).byteOffset||0);const l=URL.createObjectURL(new Blob([new Uint8Array(b,s,bv(w.bufferView).byteLength)],{type:w.mimeType}));try{x=await new T.TextureLoader().loadAsync(l)}finally{URL.revokeObjectURL(l)}x.flipY=false;x.colorSpace=T.SRGBColorSpace;x.needsUpdate=true}h.add(new T.Mesh(e,new T.MeshBasicMaterial({map:x})))}
   for(const c of q.children||[])await walk(c,h)};for(const r of j.scenes[j.scene].nodes)await walk(r,g);return g}
 async function get(n){const me=city;n.st=1;api.busy++;try{if(n.L)return await i3s(n,me);const r=await fetch(city.url+n.base+n.u);if(!r.ok)throw Error(r.status);
   if(/\.json$/.test(n.u)){const j=await r.json();if(me!==city)return;const b=(n.base+n.u).replace(/[^/]*$/,''),q=node(j.root,b,n.lv,n.o3);Object.assign(n,{o3:q.o3,u:q.u,base:b,k:q.k,e:q.e,st:0});return}
   const b=await r.arrayBuffer(),v=new DataView(b),bare=v.getUint32(0,true)==0x46546c67,[a,c,d,e]=[12,16,20,24].map(i=>v.getUint32(i,true)),ft=bare||!a?{}:JSON.parse(new TextDecoder().decode(new Uint8Array(b,28,a))),at0=bare?0:28+a+c+d+e,g=v.getUint32(at0+4,true)==1?await first(b,at0,ft):(await ld.parseAsync(bare?b:b.slice(at0),'')).scene;if(me!==city)return;
   g.traverse(o=>{if(o.isMesh){const m=o.material;o.material=mat(m.map);m.dispose();if(m.map)m.map.anisotropy=4;o.matrixAutoUpdate=false;o.castShadow=o.receiveShadow=false}});
   n.o={g,rtc:(ft.RTC_CENTER||[0,0,0]).map((v,i)=>v+n.o3[i])};n.st=2;kept.add(n);put(n);g.visible=false;M.add(g)}catch(x){n.st=3;n.t=performance.now();api.bad++;api.err=n.u+' '+x.message}finally{api.busy--;wake()}}
 // which pieces to show: a piece is split when its rough edges would be bigger than PX pixels
 let cx,K;const near=n=>{const p=n.p;return Math.max(1,Math.hypot(p[0]-cx.x,p[1]-cx.y,p[2]-cx.z)-n.r)},seen=n=>{SP.center.set(...n.p).applyMatrix4(M.matrixWorld);SP.radius=n.r;return F.intersectsSphere(SP)};
 function pick(n,out){n.use=tick;if(n.kids)grow(n);if(n.key!==key){n.key=key;n.p=loc(n.c)}const d=near(n),err=n.e*K/d,fine=err<=PX||!n.k.length&&n.st==2;
  if(n.u&&n.st==0)want.push([/json$|pages/.test(n.u)&&!city.tree||n.old?1e9:err*(n.lv<6?50:1),n]);
  if(n.st==3&&performance.now()-n.t>8e3)n.st=0;
  if(!fine&&n.k.length){const L=[];let ok=true;for(const k of n.k){if(k.key!==key){k.key=key;k.p=loc(k.c)}if(!seen(k)){continue}if(!pick(k,L))ok=false}if(ok||n.st!=2){out.push(...L);return ok}}
  if(!n.u&&!n.k.length)return true;   // an empty branch
  if(n.st==2){out.push(n);return true}return n.st==3&&!n.k.length}
 api.light=v=>{v=Math.max(0,Math.min(1,v));if(Math.abs(v-dark)<.004)return;dark=v;for(const n of kept)n.o.g.traverse(o=>o.isMesh&&o.material.color.setScalar(1-.88*v))};
 api.frame=(s,G,cam,h,street,gl)=>{const c=api.on&&s?.live&&s.town&&G?at(s.y,s.x):null;if(!c){if(city)clear();if(s?.town)s.town.G.visible=true;return}
  if(c!==city){clear();city=c;tone.value=c.copper?1:0;wb.value.set(...(c.wb||[1,1,1]));models(c);const me=c;if(c.i3s)root={c:ecef(s.y,s.x,0),r:1e6,e:1e9,k:c.i3s.map(u=>{const L={url:u,pages:[],z:c.geoid+(c.lift||0),g:c.grid||4326,bare:c.bare,es:c.es};return c.old?old(L,'root',[s.x,s.y,0,1e6],0):piece(L,0,0,{c:ecef(s.y,s.x,0),r:1e6})}),st:0,use:0,lv:0};else fetch(c.tree||c.url+'tileset.json').then(r=>r.json()).then(j=>{if(me===city){root=node(c.tree?whole(j):j.root,'',0);wake()}}).catch(()=>{api.bad++})}
  const k=s.id+s.y+','+s.x;if(M.parent!==G)G.add(M);if(k!==key){key=k;O=ecef(s.y,s.x,c.geoid+s.town.z0);R=frame(s.y,s.x);X.set(...R[0],0,...R[1],0,...R[2],0,0,0,0,1);Q.setFromRotationMatrix(X);X.makeRotationX(Math.PI/2);Q.multiply(new T.Quaternion().setFromRotationMatrix(X));seat()}
  const show=api.ready;M.visible=!!show;s.town.G.visible=!show;api.now=show?c:null;if(!show)back();if(!root)return;
  tick++;M.updateWorldMatrix(true,false);cx=M.worldToLocal(V.copy(cam.position));K=h/2/Math.tan(cam.fov*D/2);cam.updateMatrixWorld();F.setFromProjectionMatrix(X.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));want=[];const L=[],ok=pick(root,L);
  for(const n of drawn)n.o&&(n.o.g.visible=false);for(const n of L)n.o.g.visible=true;drawn=L;api.shown=L.length;
  if(!api.ready&&ok&&L.length>3&&Math.min(...L.map(n=>n.e))<=2){api.ready=1;wake()}
  if(show&&gl)live(s.town,G,gl);
  want.sort((a,b)=>b[0]-a[0]);for(const[,n]of want){if(api.busy>=NET)break;get(n)}
  api.left=want.length;if(kept.size>MAX)for(const n of[...kept].sort((a,b)=>a.use-b.use).slice(0,kept.size-MAX))if(n.use<tick&&!L.includes(n))drop(n)};
 // how far the photo ground lies above the drawn ground, in the middle of what is shown (used by the tests)
 api.gap=w=>{const r=new T.Raycaster,o=[];for(let i=-4;i<5;i++)for(let j=-4;j<5;j++){const x=i*22,y=j*22;r.set(new T.Vector3(x,y,900).applyMatrix4(M.matrixWorld),new T.Vector3(0,0,-1).transformDirection(M.matrixWorld));const h=r.intersectObjects(drawn.map(n=>n.o.g),true)[0];if(h)o.push(M.worldToLocal(h.point.clone()).z-w.gz(x,y))}o.sort((a,b)=>a-b);return[o.length,...[.05,.2,.5].map(q=>+o[Math.floor(q*o.length)]?.toFixed(1))]};
 return api}
