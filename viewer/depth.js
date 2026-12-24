// Turns one photo into a 3D scene in the visitor's own browser (worker). Depth: Depth Anything V2 Small (Apache 2.0), made smaller.
// Answer: how near every point is (0 = sky), the lens, the tilt, and the scale in metres found from the ground in the lower part of the photo.
const{max,min,round,abs}=Math,EYE=1.6;
let net;const model=()=>net??=(async()=>{const o=await import('./ort.wasm.min.mjs');o.env.wasm.wasmPaths=new URL('./',import.meta.url).href;o.env.wasm.numThreads=1;const r=await fetch(new URL('./depth.onnx',import.meta.url));if(!r.ok)throw Error('The 3D tool could not be loaded.');
 const n=+r.headers.get('content-length')||28638366,R=r.body.getReader(),L=[];let got=0,said=-1;for(;;){const{done,value}=await R.read();if(done)break;L.push(value);got+=value.length;const p=min(100,round(got/n*100));if(p>=said+5)postMessage({say:'Getting the 3D tool, 29 MB, only the first time: '+(said=p)+'%'})}
 return{o,s:await o.InferenceSession.create(new Uint8Array(await new Blob(L).arrayBuffer()),{executionProviders:['wasm']})}})().catch(e=>{net=null;throw e});
// ground: the farthest thing in each row under the horizon is the ground, and 1/distance grows evenly from the horizon down
export function scale(d,w,h,f){const R=[];for(let y=round(h*.62);y<h;y++){const r=Array.from(d.subarray(y*w,y*w+w)).sort((a,b)=>a-b);R.push([(y+.5-h/2)/f,r[round(w*.25)]])}
 const sl=[];for(let i=0;i<R.length;i+=2)for(let j=i+8;j<R.length;j+=3)sl.push((R[j][1]-R[i][1])/(R[j][0]-R[i][0]));sl.sort((a,b)=>a-b);const k=sl[sl.length>>1]||0,q=R.map(r=>r[0]-r[1]/k).sort((a,b)=>a-b);let v0=q[q.length>>1],ok=k>0&&abs(v0)<.36;
 if(!ok){v0=0;const c=R.map(r=>r[1]/max(.05,r[0])).sort((a,b)=>a-b);return{v0,k:(c[c.length>>1]||1)*EYE,ok}}return{v0,k:k*EYE*Math.hypot(1,v0),ok}}
globalThis.onmessage=async({data:{blob,long,id}})=>{try{const{o,s}=await model();postMessage({say:'Making it 3D'});const i=await createImageBitmap(blob),k=392/max(i.width,i.height),w=max(8,round(i.width*k/14))*14,h=max(8,round(i.height*k/14))*14,c=new OffscreenCanvas(w,h),g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(i,0,0,w,h);
  const p=g.getImageData(0,0,w,h).data,x=new Float32Array(w*h*3),M=[.485,.456,.406],S=[.229,.224,.225];for(let j=0;j<w*h;j++)for(let q=0;q<3;q++)x[q*w*h+j]=(p[j*4+q]/255-M[q])/S[q];
  const out=await s.run({[s.inputNames[0]]:new o.Tensor('float32',x,[1,3,h,w])}),d=out[s.outputNames[0]].data,f=(long||26)/36*max(w,h),q=scale(d,w,h,f);let top=0;for(const v of d)top=max(top,v);const z=new Uint16Array(w*h);for(let j=0;j<z.length;j++)z[j]=round(max(0,d[j])/top*65535);
  postMessage({id,deep:{w,h,z,f,top,...q}},[z.buffer])}catch(e){postMessage({id,bad:e?.message||'3D failed'})}};
