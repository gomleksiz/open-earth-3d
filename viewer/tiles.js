// Reads Overture Maps tiles (PMTiles v3, vector tiles) straight from the public archive: only the few pieces that are needed.
const OVT='https://overturemaps-extras-us-west-2.s3.us-west-2.amazonaws.com/';
let rel;   // only the last two monthly releases are kept there, so ask which one is newest
export const release=()=>rel??=get(OVT+'?list-type=2&delimiter=/&prefix=tiles/').then(r=>r.text()).then(x=>[...x.matchAll(/<Prefix>(tiles\/\d{4}-[^<]+)<\/Prefix>/g)].map(a=>a[1]).sort().pop()||Promise.reject(Error('No building map found'))).catch(e=>{rel=null;throw e});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
export async function get(u,o={},tries=3){for(let i=0;;i++){try{const r=await fetch(u,o);if(r.ok)return r;if(r.status<500&&r.status!=429)throw Object.assign(Error(u.split('?')[0]+' '+r.status),{stop:1})}catch(e){if(e.stop||i>=tries-1)throw e}if(i>=tries-1)throw Error('No answer from '+new URL(u).host);await wait(400*2**i)}}
export const range=(u,a,n)=>get(u,{headers:{Range:`bytes=${a}-${a+n-1}`}}).then(r=>r.arrayBuffer());
export const inflate=(b,k='gzip')=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream(k))).arrayBuffer();
function varint(b,p){let v=0,m=1,x;do{x=b[p.i++];v+=(x&127)*m;m*=128}while(x>127);return v}
function dir(buf){const b=new Uint8Array(buf),p={i:0},n=varint(b,p),E=[];let id=0;for(let i=0;i<n;i++)E.push([id+=varint(b,p)]);for(let k=1;k<3;k++)for(const e of E)e[k]=varint(b,p);for(let i=0;i<n;i++){const v=varint(b,p);E[i][3]=v?v-1:E[i-1][3]+E[i-1][2]}return E}   // first tile, run, bytes, offset
function hilbert(z,x,y){let s=0;for(let k=0;k<z;k++)s+=4**k;for(let n=2**(z-1);n>=1;n/=2){const rx=(x&n)>0?1:0,ry=(y&n)>0?1:0;s+=n*n*((3*rx)^ry);if(!ry){if(rx){x=n-1-(x&(n-1));y=n-1-(y&(n-1))}else{x&=n-1;y&=n-1}[x,y]=[y,x]}else{x&=n-1;y&=n-1}}return s}
export class Archive{constructor(name){this.name=name;this.dirs=new Map}
 head(){return this.h??=release().then(d=>range(this.u=OVT+d+this.name,0,16384)).then(async b=>{const v=new DataView(b),q=i=>Number(v.getBigUint64(i,true));return{leaf:q(40),data:q(56),root:dir(await inflate(b.slice(q(8),q(8)+q(16))))}}).catch(e=>{this.h=null;throw e})}
 async tile(z,x,y){const h=await this.head(),id=hilbert(z,x,y);let d=h.root;for(let k=0;k<4;k++){let a=0,b=d.length-1;while(a<b){const m=(a+b+1)>>1;d[m][0]<=id?a=m:b=m-1}const e=d[a];if(!e||e[0]>id)return null;if(e[1]){return id<e[0]+e[1]?layers(await inflate(await range(this.u,h.data+e[3],e[2]))):null}
   const key=e[3];if(!this.dirs.has(key))this.dirs.set(key,range(this.u,h.leaf+e[3],e[2]).then(inflate_).then(dir).catch(x=>{this.dirs.delete(key);throw x}));d=await this.dirs.get(key)}return null}}
const inflate_=b=>inflate(b);
// vector tile -> {layer:{extent,f:[{t:type,p:{tags},g:[[x,y,x,y...],...]}]}}
const TD=new TextDecoder;
function layers(buf){const b=new Uint8Array(buf),dv=new DataView(buf),out={},each=(p,end,f)=>{while(p.i<end){const k=varint(b,p),w=k&7,n=k>>3;if(w==2){const l=varint(b,p),a=p.i;f(n,a,a+l);p.i=a+l}else if(w==0)f(n,varint(b,p));else if(w==5){f(n,p.i);p.i+=4}else{f(n,p.i);p.i+=8}}};
 each({i:0},b.length,(n,a,e)=>{if(n!=3)return;const L={extent:4096,f:[]},keys=[],vals=[],F=[];let name;each({i:a},e,(n,a,e)=>{if(n==1)name=TD.decode(b.subarray(a,e));else if(n==5)L.extent=a;else if(n==3)keys.push(TD.decode(b.subarray(a,e)));else if(n==2)F.push([a,e]);
   else if(n==4)each({i:a},e,(n,a,e)=>vals.push(n==1?TD.decode(b.subarray(a,e)):n==2?dv.getFloat32(a,true):n==3?dv.getFloat64(a,true):n==6?(a%2?-(a+1)/2:a/2):n==7?!!a:a))});
  for(const[a,e]of F){const o={t:0,p:{},g:[]};each({i:a},e,(n,a,e)=>{if(n==3)o.t=a;else if(n==2){const p={i:a};while(p.i<e){const k=varint(b,p);o.p[keys[k]]=vals[varint(b,p)]}}else if(n==4){const p={i:a};let x=0,y=0,c;while(p.i<e){const k=varint(b,p),cmd=k&7;if(cmd==7)continue;for(let j=k>>3;j--;){let u=varint(b,p),v=varint(b,p);x+=u%2?-(u+1)/2:u/2;y+=v%2?-(v+1)/2:v/2;if(cmd==1)o.g.push(c=[]);c.push(x,y)}}}});L.f.push(o)}out[name]=L});return out}
