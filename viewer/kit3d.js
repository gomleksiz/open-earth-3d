// Small building kit for places drawn by code: metres, z up, pieces collected by material and joined at the end.
const cache={};
export const picture=(T,f)=>cache[f]??=new T.TextureLoader().loadAsync(f).then(t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}).catch(()=>{delete cache[f];return null});
export function kit(T,merge,low){
 const S={},{PI}=Math,V=(m,g)=>((S[m]??=[]).push(g.index?g.toNonIndexed():g),g);
 const box=(m,x0,x1,y0,y1,z0,z1)=>V(m,new T.BoxGeometry(x1-x0,y1-y0,z1-z0).translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));
 const cyl=(m,r0,r1,z0,z1,n=24,x=0,y=0,turn=0,open=false,a=0,b=2*PI)=>V(m,new T.CylinderGeometry(r1,r0,z1-z0,n,1,open,a,b).rotateX(PI/2).rotateZ(turn).translate(x,y,(z0+z1)/2));
 const lathe=(m,P,n,x=0,y=0,turn=0)=>V(m,new T.LatheGeometry(P.map(p=>new T.Vector2(...p)),n).rotateX(PI/2).rotateZ(turn).translate(x,y,0));
 const tri=(m,L)=>{const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(L.flat(2),3));g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(L.length*6),2));g.computeVertexNormals();return V(m,g)},quad=(m,a,b,c,d)=>tri(m,[[a,b,c],[a,c,d]]);
 const at=(x,y,z=0,a=0)=>new T.Matrix4().makeTranslation(x,y,z).multiply(new T.Matrix4().makeRotationZ(a));
 // everything made in f is moved by the matrix
 const put=(M,f)=>{const n=Object.fromEntries(Object.entries(S).map(([k,v])=>[k,v.length]));f();for(const k in S)for(const g of S[k].slice(n[k]||0))g.applyMatrix4(M)};
 // a wall that looks towards -y with openings: [middle, width, bottom, height of the straight part, 1 = round top]
 const wall=(m,O,d,y,out)=>{const s=new T.Shape(out.map(p=>new T.Vector2(...p)));for(const[c,w,b,h,r=1]of O){const p=new T.Path;p.moveTo(c-w/2,b);p.lineTo(c+w/2,b);p.lineTo(c+w/2,b+h);if(r)p.absarc(c,b+h,w/2,0,PI,false);else p.lineTo(c-w/2,b+h);p.lineTo(c-w/2,b);s.holes.push(p)}return V(m,new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:false,curveSegments:low?6:12}).rotateX(PI/2).translate(0,y+d,0))};
 // C: colour, glow in the shade, picture, metres per picture, how much taller than wide; 'own' keeps the shape's own picture coordinates
 const done=async(C,name)=>{const G=new T.Group;G.name=name;let n=0;for(const k in S){const c=C[k],t=c[2]?.isTexture?c[2]:c[2]&&await picture(T,c[2]);const g=merge(S[k].map(g=>{if(!t)g.deleteAttribute('uv');return g}));
  if(t&&c[5]=='own'){const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*c[3],uv.getY(i)*c[4])}else if(t){const p=g.attributes.position,q=g.attributes.normal,uv=g.attributes.uv,s=c[3]||3;for(let i=0;i<p.count;i++){const x=q.getX(i),y=q.getY(i),z=q.getZ(i),l=Math.hypot(x,y);if(l>.35){uv.setXY(i,(y*p.getX(i)-x*p.getY(i))/l/s,p.getZ(i)/(s*(c[4]||1)))}else uv.setXY(i,p.getX(i)/s,p.getY(i)/s)}}
  n+=g.attributes.position.count/3;const o={color:c[0],map:t||null,side:T.DoubleSide},m=new T.Mesh(g,c[6]?new T.MeshBasicMaterial(o):new T.MeshLambertMaterial({...o,emissive:c[1]||0}));m.name=k;m.castShadow=m.receiveShadow=!c[6];G.add(m)}G.userData.n=n;return G};
 return{S,V,box,cyl,lathe,tri,quad,at,put,wall,done}}
