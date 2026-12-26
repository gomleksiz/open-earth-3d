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
    const r=await fetch(`ph/${e.id}${coarse?'_s':''}.glb`);if(!r.ok)throw Error(r.status);const g=await new GLTF().parseAsync(await r.arrayBuffer(),''),h=new T.Group;if(!still())return;g.scene.rotation.x=Math.PI/2;h.add(g.scene);h.position.set(x,y,w.gz(x,y)+.16);h.name='Photo';
    g.scene.traverse(o=>{if(!o.isMesh)return;const m=o.material;m.userData.gain=g.parser.json.extras.gain;m.map.anisotropy=8;m.side=T.DoubleSide;m.transparent=true;m.depthWrite=true;m.forceSinglePass=true;m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-4;col(m);lit.add(m);m.addEventListener('dispose',()=>lit.delete(m))});
    w.G.add(h);api.now.push(e);wake();api.shown?.(e)}catch(x){console.warn('photo building',e.id,x.message)}}};
 api.credit=()=>{const a=api.now;return[a.some(e=>!e.src)&&'3D from photos: '+api.src,...a.map(e=>e.src)].filter(Boolean).join(' | ')};
 return api}
