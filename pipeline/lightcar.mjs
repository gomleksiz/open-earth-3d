// makes a light copy of a vehicle for traffic: lightcar.mjs in.glb out.glb name keep error
import {NodeIO} from '@gltf-transform/core';import {weld,simplify,prune,dedup} from '@gltf-transform/functions';import {MeshoptSimplifier} from 'meshoptimizer';
const [,,a,b,name,r,e]=process.argv,d=await new NodeIO().read(a);const n=()=>d.getRoot().listMeshes().flatMap(m=>m.listPrimitives()).map(p=>[p.getMaterial().getName(),(p.getIndices()||p.getAttribute('POSITION')).getCount()/3]);
console.log('before',JSON.stringify(n()));for(const p of d.getRoot().listMeshes().flatMap(m=>m.listPrimitives()))for(const s of p.listSemantics())if(!['POSITION','NORMAL'].includes(s))p.setAttribute(s,null);
await d.transform(weld(),simplify({simplifier:MeshoptSimplifier,ratio:+r,error:+e,lockBorder:false}),dedup(),prune());for(const x of d.getRoot().listNodes())x.setName(name);for(const x of d.getRoot().listMeshes())x.setName(name);
console.log('after',JSON.stringify(n()),n().reduce((s,x)=>s+x[1],0));await new NodeIO().write(b,d);
