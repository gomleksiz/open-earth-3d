// A real town, 2 x 2 km: mapped building outlines, heights and trees (spot/<id>.bin, spot/<id>.jpg). See the licence file for the sources.
const LOOK={ // wall colours, roof colours, share of [round trees, conifers, palms], flat roof colours
 canada:{w:['#d9d4c7','#a9b4b8','#8c6f55','#c7b08c','#6f7f86','#e6e2d8'],r:['#4a4c50','#5d5a55','#3d4a45','#6b4a3c'],t:[.3,.7,0]},
 usa:{w:['#e8e4da','#b8c7cf','#d7c49c','#c9d2c2','#9fb0ba','#efe9dc'],r:['#5a5854','#6e665c','#48494d','#7a7268'],t:[.55,.45,0]},
 alaska:{w:['#c9ccc8','#7f929c','#a8503f','#d8cfae','#5e7a72','#e5e2da'],r:['#44494d','#3a5a4c','#6b3b34','#5a5d60'],t:[.12,.88,0]},
 florida:{w:['#f3efe4','#f0dfb8','#bfe0dc','#f2c9b8','#d6e4ee','#f7f4ec'],r:['#c9cbca','#a9aeb0','#8f8a82','#dcdcd8'],t:[.55,0,.45]},
 bahamas:{w:['#f6d9c2','#f4e6a8','#bfe3d3','#f1b8b0','#cfe0f0','#faf6ec'],r:['#d8d8d4','#7d6a5c','#a8604a','#8e9698'],t:[.5,0,.5]},
 cuba:{w:['#e9c46a','#8ecae6','#f4a6a0','#a8d5ba','#f1ede2','#e0a267'],r:['#9a6248','#8f5842','#a56f55','#7f4f3e'],t:[.7,0,.3]},
 mexico:{w:['#f0e3c4','#e8a87c','#c9dfd6','#f3c969','#f6f2e8','#d98c7a'],r:['#c7c2b8','#b5aea2','#d8d3c8'],t:[.85,0,.15]},
 peru:{w:['#c4a37c','#b58a62','#d8c6a4','#a47a58','#e4dac4','#9d8468'],r:['#8d5a45','#97664e','#7b4d3c','#8f9190','#855744'],t:[1,0,0]},
 japan:{w:['#6b5644','#8a7560','#e6e0d2','#54463a','#b9ab93'],r:['#6d6248','#5c5340','#7a6d50','#4c4a48'],t:[.35,.65,0]}};
const un=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
export async function town({T,id,tex,bytes,coarse,say,skin,RE}){
 const[buf,map,far]=await Promise.all([bytes(`spot/${id}.bin`,n=>say(n)),tex(`spot/${id}.jpg`),tex(`spot/${id}_w.jpg`)]);const J=JSON.parse(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
 const G=new T.Group,H=J.h,n=101,L=LOOK[id],C=a=>a.map(c=>new T.Color(c)),W=C(L.w),R=C(L.r),drop=(x,y)=>-(x*x+y*y)/2/RE;
 const ground=(x,y)=>{const u=(x+H)/20,v=(H-y)/20,j=Math.max(0,Math.min(n-2,Math.floor(u))),i=Math.max(0,Math.min(n-2,Math.floor(v))),a=Math.max(0,Math.min(1,u-j)),b=Math.max(0,Math.min(1,v-i)),z=(i,j)=>J.z[i*n+j];return((z(i,j)*(1-a)+z(i,j+1)*a)*(1-b)+(z(i+1,j)*(1-a)+z(i+1,j+1)*a)*b)/10};
 const sheet=(n,S,z,m)=>{const p=[],uv=[],ix=[];for(let i=0;i<n;i++)for(let j=0;j<n;j++){const x=-S+2*S*j/(n-1),y=S-2*S*i/(n-1);p.push(x,y,z(i*n+j)+drop(x,y));uv.push(j/(n-1),1-i/(n-1));if(i<n-1&&j<n-1){const a=i*n+j,b=a+n;ix.push(a,b,a+1,a+1,b,b+1)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();const o=new T.Mesh(g,m);o.frustumCulled=false;G.add(o);return o};
 // land around the town, then the town's own ground
 const fm=new T.MeshLambertMaterial({map:far,transparent:true});fm.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\nvec2 fe=min(vMapUv,1.-vMapUv);diffuseColor.a*=smoothstep(0.,.12,min(fe.x,fe.y));')};sheet(161,12000,k=>J.w[k],fm).renderOrder=-6;
 const gm=sheet(n,H,k=>J.z[k]/10,new T.MeshLambertMaterial({map}));gm.receiveShadow=true;
 // buildings
 const p=[],c=[],q=[],ix=[],K=new T.Color,V=(x,y,z,k,u,v,l,h)=>{p.push(x,y,z);c.push(k.r,k.g,k.b);q.push(u,v,l,h);return p.length/3-1},tri=(a,b,d)=>ix.push(a,b,d);
 for(const e of J.b){const z0=e[0]/10,ht=e[1]/10,rf=e[2]/10,sd=e[3],P=[];let x=0,y=0;for(let i=5;i<e.length;i+=2){x+=e[i];y+=e[i+1];P.push([x/10,y/10])}const m=P.length,flat=!rf,cw=K.copy(W[sd%W.length]).offsetHSL(0,0,((sd*7)%13-6)/160).clone(),cr=flat?K.copy(id=='mexico'?R[sd%R.length]:new T.Color('#b9b6ae')).offsetHSL(0,0,((sd*3)%11-5)/90).clone():R[(sd>>2)%R.length].clone().offsetHSL(0,0,((sd*5)%9-4)/110),dz=drop(P[0][0],P[0][1]),b=z0+dz,ev=b+ht-Math.abs(rf),top=b+ht;
  for(let i=0;i<m;i++){const A=P[i],B=P[(i+1)%m],l=Math.hypot(B[0]-A[0],B[1]-A[1]),h=ev-b,a=V(...A,b,cw,0,0,l,h),d=V(...B,b,cw,l,0,l,h),f=V(...B,ev,cw,l,h,l,h),g=V(...A,ev,cw,0,h,l,h);tri(a,d,f);tri(a,f,g)}
  if(rf>0&&m==4){const mid=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2],o=.45,[A,B,D,E]=P,r1=mid(E,A),r2=mid(B,D),ax=[(B[0]-A[0]),(B[1]-A[1])],l=Math.hypot(...ax)||1,ux=ax[0]/l*o,uy=ax[1]/l*o,nx=(A[0]-E[0]),ny=(A[1]-E[1]),w=Math.hypot(nx,ny)||1,vx=nx/w*o,vy=ny/w*o,lo=ev-o*rf/(w/2);
   for(const[a,d,sx]of[[A,B,1],[D,E,-1]]){const s=sx>0?-1:1,i1=V(a[0]+ux*s+vx*sx,a[1]+uy*s+vy*sx,lo,cr,0,0,0,0),i2=V(d[0]-ux*s+vx*sx,d[1]-uy*s+vy*sx,lo,cr,0,0,0,0),t=sx>0?[r2,r1]:[r1,r2],i3=V(t[0][0]-ux*s,t[0][1]-uy*s,top,cr,0,0,0,0),i4=V(t[1][0]+ux*s,t[1][1]+uy*s,top,cr,0,0,0,0);tri(i1,i2,i3);tri(i1,i3,i4)}
   for(const[a,d,t]of[[B,D,r2],[E,A,r1]]){const u=V(...a,ev,cw,0,0,0,0),v=V(...d,ev,cw,0,0,0,0),s=V(...t,top,cw,0,0,0,0);tri(u,v,s)}}
  else if(rf<0){const M=P.reduce((s,a)=>[s[0]+a[0]/m,s[1]+a[1]/m],[0,0]);for(const f of T.ShapeUtils.triangulateShape(P.map(a=>new T.Vector2(...a)),[])){const I=P.map?f.map(i=>V(P[i][0]+(M[0]-P[i][0])*.55,P[i][1]+(M[1]-P[i][1])*.55,top,cr,0,0,0,0)):0;tri(...I)}
   for(let i=0;i<m;i++){const A=P[i],B=P[(i+1)%m],s=(a)=>[a[0]+(M[0]-a[0])*.55,a[1]+(M[1]-a[1])*.55],a=V(...A,ev,cr,0,0,0,0),d=V(...B,ev,cr,0,0,0,0),f=V(...s(B),top,cr,0,0,0,0),g=V(...s(A),top,cr,0,0,0,0);tri(a,d,f);tri(a,f,g)}}
  else for(const f of T.ShapeUtils.triangulateShape(P.map(a=>new T.Vector2(...a)),[]))tri(...f.map(i=>V(...P[i],top-(ht>4.5?.35:0),cr,0,0,0,0)))}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setAttribute('wq',new T.Float32BufferAttribute(q,4));g.setIndex(ix);g.computeVertexNormals();
 const bm=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});bm.onBeforeCompile=s=>{s.vertexShader='attribute vec4 wq;varying vec4 vQ;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvQ=wq;');
  s.fragmentShader='varying vec4 vQ;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
  if(vQ.z>2.2&&vQ.w>2.){float nw=max(1.,floor(vQ.z/3.1)),cw=vQ.z/nw,nf=max(1.,floor(vQ.w/3.)),fh=vQ.w/nf,i=floor(vQ.x/cw),f=floor(min(vQ.y,vQ.w-.01)/fh);vec2 q=vec2(vQ.x-(i+.5)*cw,vQ.y-f*fh),aa=vec2(fwidth(vQ.x),fwidth(vQ.y));float fd=1.-smoothstep(.35,1.1,max(aa.x,aa.y));bool dr=f<.5&&i==floor(nw*.5)&&vQ.z>5.;
   vec2 c=dr?vec2(0.,1.05):vec2(0.,1.65),h=dr?vec2(.5,1.05):vec2(.55,.62);vec2 e=abs(q-c)-h;vec2 m=1.-smoothstep(-aa,aa,e),o=1.-smoothstep(-aa,aa,e-.12);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.85,.82),o.x*o.y*fd*.8);diffuseColor.rgb=mix(diffuseColor.rgb,dr?vec3(.2,.13,.09):vec3(.07,.1,.13),m.x*m.y*fd);
   diffuseColor.rgb*=.82+.18*smoothstep(0.,1.2,vQ.y);}`)};
 const B=new T.Mesh(g,bm);B.castShadow=B.receiveShadow=true;B.name='Buildings';G.add(B);
 // trees
 let r=11;const rnd=()=>(r=r*16807%2147483647)/2147483647,N=J.t.length/5,kinds=[[],[],[]],[a0,a1]=L.t;for(let i=0;i<N;i++){const v=rnd(),h=J.t[i*5+3]/10;let k=v<a0?0:v<a0+a1?1:2;if(k==2&&h<4.5)k=0;if(!coarse||i%2)kinds[k].push(i)}
 const mesh=parts=>{const p=[],c=[];for(const[g,f]of parts){const h=g.index?g.toNonIndexed():g,a=h.attributes.position;for(let i=0;i<a.count;i++){p.push(a.getX(i),a.getY(i),a.getZ(i));c.push(...f(a.getZ(i),Math.hypot(a.getX(i),a.getY(i))))}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();return g};
 const bark=()=>[.34,.26,.2],cyl=(a,b,h,s=5)=>{const g=new T.CylinderGeometry(a,b,h,s,1,true);g.rotateX(Math.PI/2);g.translate(0,0,h/2);return g};
 const blob=(x,y,z,s,f)=>{const g=new T.IcosahedronGeometry(1,1),a=g.attributes.position;for(let i=0;i<a.count;i++){const X=a.getX(i),Y=a.getY(i),Z=a.getZ(i),k=1+.17*Math.sin(X*7+Y*5+f)*Math.cos(Z*6+Y*4+f);a.setXYZ(i,X*k*s+x,Y*k*s+y,Z*k*s*f+z)}return g};
 const leaf=(z,q)=>{const k=.62+.55*Math.max(0,(z-.3)/.7);return[.115*k,.205*k,.06*k]},fir=z=>{const k=.55+.5*z;return[.07*k,.15*k,.08*k]};
 const cone=(z,h,w)=>{const g=new T.ConeGeometry(w,h,7,1,true);g.rotateX(Math.PI/2);g.translate(0,0,z+h/2);return g};
 const frond=[];for(let i=0;i<9;i++){const a=i/9*6.283,u=Math.cos(a),v=Math.sin(a),w=.13,P=[[0,.97],[.55,1.02],[1,.8]],t=[];for(let j=0;j<2;j++){const[A,B]=[P[j],P[j+1]],wa=j?w:.03,wb=j?.02:w,q=(d,z,s)=>[u*d-v*s,v*d+u*s,z];t.push(...q(A[0],A[1],-wa),...q(B[0],B[1],-wb),...q(B[0],B[1],wb),...q(A[0],A[1],-wa),...q(B[0],B[1],wb),...q(A[0],A[1],wa))}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(t,3));frond.push([g,()=>[.24,.38,.13]])}
 const shape=[mesh([[cyl(.05,.09,.5),bark],[blob(0,0,.64,.86,.42),leaf]]),mesh([[cyl(.05,.08,.3),bark],[cone(.12,.45,1),fir],[cone(.36,.4,.74),fir],[cone(.62,.38,.45),fir]]),mesh([[cyl(.035,.06,.98),bark],...frond])];
 const M=new T.Matrix4,Q=new T.Quaternion,Z=new T.Vector3(0,0,1),A=new T.Vector3,S=new T.Vector3,trees=new T.Group;trees.name='Trees';kinds.forEach((k,t)=>{if(!k.length)return;const m=new T.InstancedMesh(shape[t],new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}),k.length);k.forEach((i,j)=>{const[x,y,z,h,w]=[0,1,2,3,4].map(q=>J.t[i*5+q]/10),R=t==2?Math.min(3.2,Math.max(2,w)):t==1?w*.72:w;m.setMatrixAt(j,M.compose(A.set(x,y,z+drop(x,y)-.1),Q.setFromAxisAngle(Z,rnd()*6.283),S.set(R,R,h)));const v=.82+rnd()*.42;m.setColorAt(j,K.setRGB(v*(.9+rnd()*.25),v,v*(.85+rnd()*.2)))});m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false;trees.add(m)});G.add(trees);
 const cl=un(J.cl),rd=un(J.rd);
 return{G,ground,buildings:J.b.length,trees:N,cell:(x,y)=>{const j=Math.floor((x+H)/4),i=Math.floor((H-y)/4);if(i<0||j<0||i>499||j>499)return null;const k=i*500+j;return{c:cl[k]/4,z:ground(x,y)+drop(x,y),r:rd[k]?1:0}}}}
