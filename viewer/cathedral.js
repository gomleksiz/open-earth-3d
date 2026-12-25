// Helsinki Cathedral, built by hand in 3D to stand inside the photo mesh (mesh3d.js), where the photos melt its columns together.
// Measured from the city's own photo mesh. x across, y north, z up, metres; 0,0,0 is the middle of the floor under the big dome.
export function cathedral(T,merge,low){
 const S={},V=(m,g)=>((S[m]??=[]).push(g.index?g.toNonIndexed():g),g),M4=(...a)=>new T.Matrix4().makeTranslation(...a),box=(m,x0,x1,y0,y1,z0,z1)=>V(m,new T.BoxGeometry(x1-x0,y1-y0,z1-z0).translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)),cyl=(m,r0,r1,z0,z1,n=32,x=0,y=0,open=false)=>V(m,new T.CylinderGeometry(r1,r0,z1-z0,n,1,open).rotateX(Math.PI/2).translate(x,y,(z0+z1)/2)),lathe=(m,P,n,x=0,y=0)=>V(m,new T.LatheGeometry(P.map(p=>new T.Vector2(...p)),n).rotateX(Math.PI/2).translate(x,y,0));
 const tri=(m,L)=>{const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(L.flat(2),3));g.setAttribute('uv',new T.Float32BufferAttribute(new Array(L.length*6).fill(0),2));g.computeVertexNormals();return V(m,g)},quad=(m,a,b,c,d)=>tri(m,[[a,b,c],[a,c,d]]);
 const turn=(f,n=4)=>{const old=Object.fromEntries(Object.entries(S).map(([k,v])=>[k,v.length]));f();for(const k in S){const mine=S[k].slice(old[k]||0);for(let i=1;i<n;i++)for(const g of mine)S[k].push(g.clone().rotateZ(i*2*Math.PI/n))}};
 // a Corinthian column: base, fluted shaft that gets thinner, leafy capital
 const column=(x,y,z0,h,r)=>{const n=low?10:20,cap=r*2.3,P=[];lathe('wall',[[r*1.42,0],[r*1.42,r*.3],[r*1.3,r*.42],[r*1.12,r*.6],[r*1.2,r*.75],[r*1.02,r*.9]].map(p=>[p[0],p[1]+z0]),low?10:18,x,y);box('wall',x-r*1.5,x+r*1.5,y-r*1.5,y+r*1.5,z0-r*.35,z0);
  const zs=[z0+r*.9,z0+h*.35,z0+h-cap],rs=[r,r*.98,r*.84],ring=k=>Array.from({length:n*2},(_,i)=>{const a=i*Math.PI/n,q=rs[k]*(i%2?.9:1);return[x+Math.cos(a)*q,y+Math.sin(a)*q,zs[k]]});for(let k=0;k<2;k++){const A=ring(k),B=ring(k+1);A.forEach((_,i)=>{const j=(i+1)%A.length;P.push([A[i],A[j],B[j]],[A[i],B[j],B[i]])})}tri('wall',P);
  const c=z0+h-cap;lathe('wall',[[r*.84,0],[r*.98,cap*.06],[r*.86,cap*.12],[r*1.12,cap*.36],[r*.92,cap*.42],[r*1.25,cap*.68],[r*1,cap*.72],[r*1.42,cap*.9]].map(p=>[p[0],p[1]+c]),low?8:16,x,y);box('wall',x-r*1.4,x+r*1.4,y-r*1.4,y+r*1.4,c+cap*.88,z0+h)};
 // window in a wall that looks towards -y: frame, dark glass, white bars, round top if arch
 const win=(x,y,z,w,h,arch,at)=>{const G=[],add=(m,a,b,c,d,e,f)=>G.push(box(m,a,b,c,d,e,f));add('wall',x-w/2-.28,x+w/2+.28,y-.16,y,z-.3,z);add('wall',x-w/2-.28,x-w/2,y-.13,y,z,z+h);add('wall',x+w/2,x+w/2+.28,y-.13,y,z,z+h);add('glass',x-w/2,x+w/2,y-.05,y,z,z+h);for(let i=1;i<3;i++)add('wall',x-w/2+w*i/3-.035,x-w/2+w*i/3+.035,y-.09,y,z,z+h);for(let k=1;k<h/.95;k++)add('wall',x-w/2,x+w/2,y-.09,y,z+k*.95-.03,z+k*.95+.03);
  if(arch){G.push(V('glass',new T.CircleGeometry(w/2,low?8:16,0,Math.PI).rotateX(Math.PI/2).translate(x,y-.05,z+h)),V('wall',new T.RingGeometry(w/2,w/2+.28,low?8:16,1,0,Math.PI).rotateX(Math.PI/2).translate(x,y-.13,z+h)))}else add('wall',x-w/2-.45,x+w/2+.45,y-.32,y,z+h,z+h+.28);if(at)G.forEach(g=>g.applyMatrix4(at));return G};
 const statue=(x,y,z)=>{box('wall',x-.75,x+.75,y-.75,y+.75,z,z+1.1);lathe('zinc',[[.62,0],[.56,.5],[.5,1.2],[.55,1.75],[.62,2.1],[.42,2.42],[.17,2.55],[.2,2.62],[.25,2.8],[.2,3],[0,3.08]].map(p=>[p[0],p[1]+z+1.1]),low?7:12,x,y);V('zinc',new T.CylinderGeometry(.13,.16,1.1,6).rotateZ(.9).translate(x+.45,y-.25,z+2.85))};
 // one arm of the cross, looking south; the other three are the same
 turn(()=>{
  box('wall',-10.6,10.6,-24.2,-11,0,12.3);
  for(let k=0;k<6;k++)column(-9.9+k*3.96,-28.2,.35,11.9,.66);for(const s of[-1,1]){box('wall',s*9.9-.7,s*9.9+.7,-24.9,-24,0,12.3);for(const y of[-22.6,-17.2,-15.9])box('wall',s*10.6-.22,s*10.6+.22,y-.6,y+.6,0,12.3)}
  for(let k=1;k<5;k++)box('wall',-9.9+k*3.96-.55,-9.9+k*3.96+.55,-24.45,-24.1,0,12.3);
  // beams, cornice and the little blocks under it
  box('wall',-11,11,-29.1,-11,12.25,13.1);box('wall',-11.15,11.15,-29.25,-11,13.1,14.35);box('wall',-11.9,11.9,-30,-11,14.75,15.2);box('roof',-12,12,-30.1,-11,15.2,15.3);
  for(let x=-11.4;x<11.5;x+=low?1.2:.6)box('wall',x-.16,x+.16,-29.75,-29.2,14.35,14.75);for(const s of[-1,1])for(let y=-29.4;y<-16.4;y+=low?1.2:.6)box('wall',s*11.4-.28,s*11.4+.28,y-.16,y+.16,14.35,14.75);
  // the gable
  tri('wall',[[[-11.4,-29.2,15.2],[11.4,-29.2,15.2],[0,-29.2,19.7]]]);for(const s of[-1,1]){const a=Math.atan2(4.9,11.9),l=Math.hypot(4.9,11.9);const b=new T.BoxGeometry(l,1,.5).rotateY(-s*-a).translate(s*5.95,-29.55,17.75);V('wall',b)}
  quad('roof',[-12.1,-30.1,15.35],[0,-30.1,20.42],[0,-24,20.42],[-12.1,-24,15.35]);quad('roof',[0,-30.1,20.42],[12.1,-30.1,15.35],[12.1,-24,15.35],[0,-24,20.42]);
  // higher wall and roof behind it
  box('wall',-10.9,10.9,-24,-11,15.2,16.9);box('wall',-11.2,11.2,-24.3,-11,16.9,17.2);const e=17.22,R=21.3;quad('roof',[-11.3,-24.4,e],[0,-17.5,R],[0,-11,R],[-11.3,-11,e]);quad('roof',[0,-17.5,R],[11.3,-24.4,e],[11.3,-11,e],[0,-11,R]);tri('roof',[[[-11.3,-24.4,e],[11.3,-24.4,e],[0,-17.5,R]]]);
  for(let i=1;i<14&&!low;i++){const x=i*.8;for(const s of[-1,1]){const z=R-(R-e)*x/11.3+.05,y=-17.5-6.9*x/11.3;V('seam',new T.BoxGeometry(.07,-11-y,.08).translate(s*x,(y-11)/2,z));const q=20.42-(5.07)*x/12.1+.04;V('seam',new T.BoxGeometry(.07,6,.08).translate(s*x,-27.05,q))}}
  // half-round window house on the roof
  V('wall',new T.CylinderGeometry(3.2,3.2,4,24,1,false,Math.PI/2,Math.PI).rotateX(Math.PI/2).rotateZ(Math.PI).translate(0,-11.2,20.6));cyl('roof',3.55,3.55,22.6,22.85,28,0,-11.2);cyl('roof',3.5,.2,22.85,23.6,28,0,-11.2);
  for(let i=-3;i<=3;i++)win(0,-3.21,20.8,.8,1.3,0,M4(0,-11.2,0).multiply(new T.Matrix4().makeRotationZ(i*.42)));
  // door and windows under the porch, windows on the sides
  box('wood',-1.35,1.35,-24.32,-24.15,0,4.6);box('wall',-1.8,1.8,-24.5,-24.15,4.6,5.1);box('wood',-.04,.04,-24.36,-24.2,0,4.6);win(0,-24.2,7.2,2.1,2.6);for(const k of[-2,-1,1,2]){win(k*3.96,-24.2,1.3,1.6,3.4);win(k*3.96,-24.2,7.2,1.6,2.6)}
  for(const s of[-1,1])for(const y of[-19.9,-13.8].slice(0,1)){const m=M4(s*10.6,y,0).multiply(new T.Matrix4().makeRotationZ(s*Math.PI/2));win(0,0,1.4,2,3.8,0,m);win(0,0,7.3,2,2.4,1,m)}
  // steps
  for(let k=0;k<5;k++)box('stone',-11.8-k*.42,11.8+k*.42,-30-k*.42,-11,-k*.34-(k==4?1.6:.34),-k*.34);
  statue(0,-29.4,20.35);statue(-11.1,-29.4,15.25);statue(11.1,-29.4,15.25);
  // corner tower
  const X=12.9,Y=-12.9,h=3.05;box('wall',X-h,X+h,Y-h,Y+h,-1.5,27);for(const a of[-1,1])for(const b of[-1,1])box('wall',X+a*(h-.3)-.55,X+a*(h-.3)+.55,Y+b*(h-.3)-.55,Y+b*(h-.3)+.55,-1.5,26.4);
  for(const z of[14.4,17,26.4])box('wall',X-h-.45,X+h+.45,Y-h-.45,Y+h+.45,z,z+.4);box('wall',X-h-.7,X+h+.7,Y-h-.7,Y+h+.7,27,27.4);for(const[a,m]of[[0,M4(X,Y-h,0)],[1,M4(X+h,Y,0).multiply(new T.Matrix4().makeRotationZ(Math.PI/2))],[2,M4(X,Y+h,0).multiply(new T.Matrix4().makeRotationZ(Math.PI))],[3,M4(X-h,Y,0).multiply(new T.Matrix4().makeRotationZ(-Math.PI/2))]]){win(0,0,19.2,1.7,3.8,1,m);if(a<2){win(0,0,1.6,1.4,3.2,0,m);win(0,0,8,1.4,2.8,0,m)}}
  cyl('wall',3,3,27.4,28.5,8,X,Y);lathe('roof',[[3.35,28.45],[3.3,28.7],[3.05,29.5],[2.55,30.5],[1.75,31.4],[.8,32],[.35,32.3],[.3,32.7]],low?12:24,X,Y);for(let i=0;i<8&&!low;i++){const a=i*Math.PI/4;[[3.18,29.1,.35],[2.82,30,.62],[2.15,31,.95]].forEach(([r,z,t])=>V('gold',new T.BoxGeometry(.1,.1,1.15).rotateY(-t).rotateZ(a).translate(X+Math.cos(a)*r,Y+Math.sin(a)*r,z)))}
  V('gold',new T.SphereGeometry(.38,10,8).translate(X,Y,33));cyl('gold',.09,.04,33.2,34.9,6,X,Y);box('gold',X-.45,X+.45,Y-.05,Y+.05,34.1,34.25)});
 box('stone',-18.2,18.2,-18.2,18.2,-3,-.72);
 // the middle: tall square, then the round tower with columns, then the dome
 box('wall',-11.2,11.2,-11.2,11.2,0,26.4);box('wall',-11.6,11.6,-11.6,11.6,26.1,26.6);box('wall',-12,12,-12,12,26.6,27);{const q=12.1,z=27.02,r=5.8,Z=29.2;for(let i=0;i<4;i++){const c=(x,y)=>i==0?[x,y]:i==1?[-y,x]:i==2?[-x,-y]:[y,-x];quad('roof',[...c(-q,-q),z],[...c(q,-q),z],[...c(r,-r),Z],[...c(-r,-r),Z])}}
 cyl('wall',8.3,8.3,27.6,29.6,48);cyl('wall',8.6,8.6,29.6,29.95,48);cyl('wall',7.75,7.75,29.95,31,48);cyl('wall',6.25,6.25,31,42,48);
 turn(()=>{column(7.05*Math.cos(.2618),7.05*Math.sin(.2618),31.1,10.7,.46);win(0,-6.24,32.3,1.45,4.6,1);const m=[V('glass',new T.CircleGeometry(.72,low?10:20).rotateX(Math.PI/2).translate(0,-6.33,39.9)),V('wall',new T.TorusGeometry(.8,.14,6,low?10:20).rotateX(Math.PI/2).translate(0,-6.33,39.9))]},12);
 cyl('wall',7.55,7.55,41.8,42.8,48);cyl('wall',7.7,7.7,42.8,43.7,48);cyl('wall',8.25,8.25,43.7,44.15,48);for(let i=0;i<(low?36:72);i++){const a=i*2*Math.PI/(low?36:72);V('wall',new T.BoxGeometry(.4,.24,.3).rotateZ(a).translate(Math.cos(a)*7.85,Math.sin(a)*7.85,43.5))}cyl('wall',7.2,7.2,44.15,45.6,48);cyl('roof',7.35,7.35,45.55,45.8,48);
 const dome=Array.from({length:15},(_,i)=>{const a=i/14*1.37;return[6.95*Math.cos(a),45.8+8.1*Math.sin(a)]});lathe('roof',dome,low?24:48);for(let i=0;i<(low?0:24);i++){const a=i*Math.PI/12;for(let k=0;k<14;k++){const[r0,z0]=dome[k],[r1,z1]=dome[k+1],l=Math.hypot(r1-r0,z1-z0);V('seam',new T.BoxGeometry(.12,.12,l).rotateY(Math.atan2(r1-r0,z1-z0)).translate((r0+r1)/2,0,(z0+z1)/2).rotateZ(a))}}
 cyl('wall',1.75,1.75,53.5,54,16);cyl('wall',1.25,1.25,54,56.3,12);for(let i=0;i<8;i++){const a=i*Math.PI/4;cyl('wall',.13,.13,54,56.3,6,1.42*Math.cos(a),1.42*Math.sin(a))}cyl('wall',1.75,1.75,56.3,56.6,16);lathe('roof',[[1.7,56.6],[1.5,57.2],[.9,57.8],[.25,58.1],[.2,58.4]],16);V('gold',new T.SphereGeometry(.5,12,10).translate(0,0,58.8));box('gold',-.09,.09,-.09,.09,59.2,62);box('gold',-.75,.75,-.09,.09,60.7,60.9);
 const C={wall:[0xffffff,0x3a4048],roof:[0x66ad9f,0x0c1615],seam:[0x4d8f80],stone:[0xa79b8d],glass:[0x27323a],wood:[0x9a6a35],zinc:[0xc3cac5],gold:[0xe3b341]},G=new T.Group;G.name='Helsinki Cathedral';let n=0;for(const k in S){const g=merge(S[k].map(g=>{g.deleteAttribute('uv');return g}));n+=g.attributes.position.count/3;const m=new T.Mesh(g,new T.MeshLambertMaterial({color:C[k][0],emissive:C[k][1]||0,side:T.DoubleSide}));m.name=k;m.castShadow=m.receiveShadow=true;G.add(m)}G.userData.n=n;return G}
