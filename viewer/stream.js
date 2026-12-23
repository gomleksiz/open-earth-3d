// Stream Open Earth 3D models into your own three.js scene, straight from the site. 1 unit = 1 metre, y is up.
//   import * as THREE from 'three';
//   import {list,town,country,anywhere} from 'https://gomleksiz.github.io/open-earth-3d/viewer/stream.js';
//   scene.add((await town(THREE,'france')).group);            // buildings, trees and streets, 2 x 2 km
//   scene.add((await anywhere(THREE,-23.5505,-46.6333)).group); // every mapped building around any point on Earth
//   scene.add((await country(THREE,'nepal',{tall:3})).group);  // a whole country, heights drawn 3 times taller
// town() also returns ground(x,z) and update(camera): call update when the camera moves, so trees near it get detailed leaves, and on every frame where fountains and planes should move.
// Credit the sources: https://github.com/gomleksiz/open-earth-3d/blob/main/LICENSE.md
const BASE=new URL('.',import.meta.url).href,RE=6371000,json=async f=>{const r=await fetch(BASE+f);if(!r.ok)throw Error(f+' '+r.status);return r.json()};
const bytes=async f=>{const r=await fetch(BASE+f);if(!r.ok)throw Error(f+' '+r.status);return new Uint8Array(await r.arrayBuffer())};
const texture=T=>(f,color=true)=>new T.TextureLoader().setCrossOrigin('anonymous').loadAsync(BASE+f).then(t=>{if(color)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t});
export const list=async()=>{const[c,t]=await Promise.all([json('lands.json'),json('towns.json')]);return{countries:c.map(l=>({id:l.id,name:l.n,lat:l.y,lon:l.x})),towns:t.map(l=>({id:l.id,name:l.n,lat:l.y,lon:l.x,sources:l.src}))}};
export async function town(T,id){const t=(await json('towns.json')).find(t=>t.id==id);if(!t)throw Error('No town called '+id);
 const w=await(await import('./spot.js')).town({T,id,st:t.st,lh:t.lh,tex:texture(T),bytes,coarse:false,say(){},RE}),g=new T.Group;g.add(w.G);g.rotation.x=-Math.PI/2;g.name=t.n;w.near(0,0,900);
 return{group:g,name:t.n,lat:t.y,lon:t.x,sources:t.src,buildings:w.buildings,trees:w.trees,ground:(x,z)=>w.ground(x,-z),update:c=>{const p=c.position;w.near(p.x,-p.z,Math.max(30,p.y-w.ground(p.x,-p.z)));const t=performance.now()/1000;w.own?.tick(t);w.air?.tick(t,{x:p.x,y:-p.z,d:Math.max(30,p.y-w.ground(p.x,-p.z))},true)}}}
// any place on Earth: every mapped building within 1 km, made on the spot from open data
export async function anywhere(T,lat,lon,{look,onsharp}={}){const[{place},{town:make},K]=await Promise.all([import('./live.js'),import('./spot.js'),json('looks.json')]);let k=K[look];if(!k){let b=1e9;for(const t of await json('towns.json')){const d=Math.hypot(t.y-lat,t.x-lon);if(K[t.id]&&d<b){b=d;k=K[t.id]}}}
 let w,late,real,out;const src=()=>(real?real.src+', ':'')+'Overture Maps (ODbL), OpenStreetMap contributors, Terrarium tiles, '+(R.air||'Contains modified Copernicus Sentinel data '+(R.date||'').slice(0,4)),R=await place({la:lat,lo:lon,k},{onsharp:g=>{w?w.repaint(g):late=g;onsharp?.()},onreal:m=>{real=m;w?.real(m);if(out)out.sources=src()}});w=await make({T,id:'live',st:k.st,lh:k.lh,coarse:false,RE,data:R});if(late)w.repaint(late);if(real)w.real(real);const g=new T.Group;g.add(w.G);g.rotation.x=-Math.PI/2;g.name=lat+', '+lon;w.near(0,0,900);
 return out={group:g,lat,lon,sources:src(),buildings:w.buildings,trees:w.trees,ground:(x,z)=>w.ground(x,-z),update:c=>{const p=c.position;w.near(p.x,-p.z,Math.max(30,p.y-w.ground(p.x,-p.z)));const t=performance.now()/1000;w.own?.tick(t);w.air?.tick(t,{x:p.x,y:-p.z,d:Math.max(30,p.y-w.ground(p.x,-p.z))},true)}}}
export async function country(T,id,{tall=3,scale=1}={}){const l=(await json('lands.json')).find(l=>l.id==id);if(!l)throw Error('No country called '+id);
 const[t,b]=await Promise.all([texture(T)(`land/${id}.jpg`),bytes(`land/${id}.bin`)]),u=new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),{nx,ny}=l,n=nx*ny,h=new Float32Array(n);
 for(let i=0,k=0;i<ny;i++)for(let j=0,v=0;j<nx;j++,k++){v=v+(u[k]|u[k+n]<<8)<<16>>16;h[k]=v}
 const[x0,y0,x1,y1]=l.box,M=Math.PI/180*RE*scale,c=Math.cos((y0+y1)/2*Math.PI/180),W=(x1-x0)*M*c,D=(y1-y0)*M,p=new Float32Array(n*3),uv=new Float32Array(n*2),ix=new Uint32Array((nx-1)*(ny-1)*6);
 for(let i=0,k=0,q=0;i<ny;i++)for(let j=0;j<nx;j++,k++){p.set([(j/(nx-1)-.5)*W,h[k]*tall*scale,(i/(ny-1)-.5)*D],k*3);uv.set([j/(nx-1),1-i/(ny-1)],k*2);if(i<ny-1&&j<nx-1){ix.set([k,k+nx,k+1,k+1,k+nx,k+nx+1],q);q+=6}}
 const g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(new T.BufferAttribute(ix,1));g.computeVertexNormals();const m=new T.Mesh(g,new T.MeshLambertMaterial({map:t}));m.name=l.n;const group=new T.Group;group.add(m);
 return{group,name:l.n,lat:l.y,lon:l.x,width:W,depth:D,height:(la,lo)=>{const j=Math.round((lo-x0)/(x1-x0)*(nx-1)),i=Math.round((y1-la)/(y1-y0)*(ny-1));return i<0||j<0||i>=ny||j>=nx?null:h[i*nx+j]}}}
