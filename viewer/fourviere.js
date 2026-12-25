// The basilica of Notre-Dame de Fourvière in Lyon and the old chapel beside it, built by hand in 3D.
// Outline and heights measured from the laser map of IGN (LiDAR HD); the decoration is a simplified drawing, made without copying a model or photo.
// x runs from the front (west) to the round end (east), y to the north, z up, metres; 0,0,0 is the middle of the church at the height of the square.
export function fourviere(T,merge,low){
 const S={},{PI,cos,sin}=Math,V=(m,g)=>((S[m]??=[]).push(g.index?g.toNonIndexed():g),g);
 const box=(m,x0,x1,y0,y1,z0,z1)=>V(m,new T.BoxGeometry(x1-x0,y1-y0,z1-z0).translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));
 const cyl=(m,r0,r1,z0,z1,n=24,x=0,y=0,turn=0,open=false,a=0,b=2*PI)=>V(m,new T.CylinderGeometry(r1,r0,z1-z0,n,1,open,a,b).rotateX(PI/2).rotateZ(turn).translate(x,y,(z0+z1)/2));
 const lathe=(m,P,n,x=0,y=0)=>V(m,new T.LatheGeometry(P.map(p=>new T.Vector2(...p)),n).rotateX(PI/2).translate(x,y,0));
 const tri=(m,L)=>{const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(L.flat(2),3));g.computeVertexNormals();return V(m,g)},quad=(m,a,b,c,d)=>tri(m,[[a,b,c],[a,c,d]]);
 // everything made in f is moved by the matrix
 const put=(M,f)=>{const n=Object.fromEntries(Object.entries(S).map(([k,v])=>[k,v.length]));f();for(const k in S)for(const g of S[k].slice(n[k]||0))g.applyMatrix4(M)},at=(x,y,z=0,a=0)=>new T.Matrix4().makeTranslation(x,y,z).multiply(new T.Matrix4().makeRotationZ(a));
 // a wall that looks towards -y, with round-topped openings [middle, width, bottom, height of the straight part]
 const pierced=(m,x0,x1,z0,z1,O,d,y=0)=>{const s=new T.Shape([[x0,z0],[x1,z0],[x1,z1],[x0,z1]].map(p=>new T.Vector2(...p)));for(const[c,w,b,h]of O){const p=new T.Path;p.moveTo(c-w/2,b);p.lineTo(c+w/2,b);p.lineTo(c+w/2,b+h);p.absarc(c,b+h,w/2,0,PI,false);p.lineTo(c-w/2,b);s.holes.push(p)}return V(m,new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:false,curveSegments:low?6:12}).rotateX(PI/2).translate(0,y+d,0))};
 // a window with a stone frame, dark glass and bars
 const win=(x,z,w,h,bars=1)=>{V('glass',new T.PlaneGeometry(w,h).rotateX(PI/2).translate(x,-.04,z+h/2));V('glass',new T.CircleGeometry(w/2,low?8:16,0,PI).rotateX(PI/2).translate(x,-.04,z+h));V('trim',new T.RingGeometry(w/2,w/2+.35,low?8:16,1,0,PI).rotateX(PI/2).translate(x,-.16,z+h));for(const s of[-1,1])box('trim',x+s*(w/2+.17)-.17,x+s*(w/2+.17)+.17,-.2,0,z,z+h);box('trim',x-w/2-.5,x+w/2+.5,-.34,0,z-.35,z);for(let i=1;i<=bars;i++){const q=x-w/2+w*i/(bars+1);box('trim',q-.09,q+.09,-.14,0,z,z+h+w*.36)}};
 const merlons=(x0,x1,y0,y1,z,step=1.5)=>{const l=Math.hypot(x1-x0,y1-y0),n=Math.max(1,Math.round(l/step)),a=Math.atan2(y1-y0,x1-x0);for(let i=0;i<n;i++){const t=(i+.5)/n;V('stone',new T.BoxGeometry(l/n*.56,.45,1.15).rotateZ(a).translate(x0+(x1-x0)*t,y0+(y1-y0)*t,z+.57))}};
 const column=(m,x,y,z0,h,r)=>{const n=low?8:14;box('trim',x-r*1.5,x+r*1.5,y-r*1.5,y+r*1.5,z0,z0+r*.5);cyl('trim',r*1.35,r*1.1,z0+r*.5,z0+r,n,x,y);cyl(m,r,r*.88,z0+r,z0+h-r*1.7,n,x,y);cyl('trim',r*.9,r*1.45,z0+h-r*1.7,z0+h-r*.5,n,x,y);box('trim',x-r*1.55,x+r*1.55,y-r*1.55,y+r*1.55,z0+h-r*.5,z0+h)};
 const figure=(m,x,y,z,k)=>lathe(m,[[.62,0],[.55,.6],[.45,1.5],[.52,2.1],[.6,2.5],[.4,2.85],[.17,3],[.24,3.2],[.26,3.4],[.18,3.6],[0,3.68]].map(p=>[p[0]*k,z+p[1]*k]),low?7:12,x,y);
 const cross=(m,x,y,z,h,t=.13)=>{box(m,x-t,x+t,y-t,y+t,z,z+h);box(m,x-t,x+t,y-h*.28,y+h*.28,z+h*.62,z+h*.62+2*t)};
 // ---- the long church
 box('stone',-27,26,-10.7,10.7,-14,30.4);box('trim',-27.2,26.2,-11,11,-14,.9);box('trim',-27.2,26.2,-10.95,10.95,11.4,12);box('trim',-27.3,26.3,-11.15,11.15,29.2,30);box('trim',-27.1,26.1,-10.9,10.9,30,31);
 for(const s of[-1,1]){merlons(-26,25.5,s*10.75,s*10.75,31);quad('slate',[-26.6,s*10.3,31.1],[25.8,s*10.3,31.1],[25.8,0,36.4],[-26.6,0,36.4]);
  put(at(0,s*10.7,0,s<0?0:PI),()=>{for(const u of[-16.5,-1,13.8])for(const x of[u-2.5,u,u+2.5]){const X=s<0?x:-x;win(X,14.6,1.75,x==u?10:8.4,1);if(s>0||u<-9)win(X,4,1.2,3.2,0)}});
  for(const u of[-8.7,6.4,21]){const y0=s*10.6,y1=s*13.3,a=Math.min(y0,y1),b=Math.max(y0,y1);box('stone',u-2.2,u+2.2,a,b,-14,30.6);for(const z of[11.4,20.5,29.4])box('trim',u-2.45,u+2.45,a-(s<0?.25:0),b+(s>0?.25:0),z,z+.7);box('trim',u-2.5,u+2.5,a-(s<0?.3:0),b+(s>0?.3:0),30.6,31.2);merlons(u-2.3,u+2.3,s*13.1,s*13.1,31.2,1.2);quad('trim',[u-2.3,y0,32.4],[u+2.3,y0,32.4],[u+2.3,y1,31.2],[u-2.3,y1,31.2]);put(at(u,y1,0,s<0?0:PI),()=>{win(0,15,1.3,3.4,0);win(0,23.5,1.3,3.4,0);box('trim',-1,1,-.16,0,3.5,8.6)})}}
 box('trim',-26.7,25.9,-.16,.16,36.25,36.75);
 for(const[x,z]of[[25.9,37.4],[-26.9,37.2]]){tri('stone',[[[x,-10.9,31],[x,10.9,31],[x,0,z]]]);for(const s of[-1,1]){const l=Math.hypot(10.9,z-31);V('trim',new T.BoxGeometry(.9,l,.6).rotateX(-s*Math.atan2(z-31,10.9)).translate(x,s*5.45,(31+z)/2+.1))}}
 // ---- four towers with eight sides
 const oct=(m,r0,r1,z0,z1,x=0,y=0)=>cyl(m,r0,r1,z0,z1,8,x,y,PI/8);
 for(const[x,y]of[[-28.8,13.2],[-28.8,-13.2],[28.8,13.2],[28.8,-13.2]])put(at(x,y),()=>{const R=5.05,ap=R*cos(PI/8),side=2*R*sin(PI/8);
  oct('stone',R+.35,R+.25,-18,1.2);oct('stone',R,R,1.2,31);for(const z of[10.6,20,30.4])oct('trim',R+.12,R+.4,z,z+.8);
  oct('dark',3.5,3.5,31,40.4);
  for(let i=0;i<8;i++)put(at(0,0,0,i*PI/4),()=>{put(at(0,-ap),()=>{win(0,3.4,.95,4,0);win(0,13,1.05,4.6,0);win(0,22.6,1.05,5,0);pierced('stone',-side/2,side/2,31.2,40.6,[[-.86,1.3,32.6,5.2],[.86,1.3,32.6,5.2]],.7);box('trim',-side/2,side/2,-.15,.1,32.2,32.6);column('granite',0,-.12,32.6,5.4,.2)});V('trim',new T.CylinderGeometry(.42,.42,39.6,low?6:8).rotateX(PI/2).translate(R*cos(PI/8*3),-R*sin(PI/8*3),20.8))});
  // the crown: it leans outwards, with teeth all around
  oct('trim',R+.05,R+.75,40.4,42);oct('stone',R+.75,R+.95,42,44.4);oct('trim',R+1.05,R+1.05,44.4,44.8);
  for(let i=0;i<8;i++)put(at(0,0,0,i*PI/4),()=>{const q=(R+.75)*cos(PI/8),w=q*Math.tan(PI/8);merlons(-w,w,-q,-q,44.8,1.35);for(let k=-1;k<2;k++)box('dark',k*1.25-.28,k*1.25+.28,-q-.24,-q+.1,42.7,43.8)});
  oct('trim',4.7,1.3,44.7,46.6);oct('stone',1.3,1.15,46.6,50);oct('trim',1.6,1.6,50,50.4);oct('trim',1.4,.12,50.4,53.2);cross('metal',0,0,53,4)});
 // ---- the front: steps, porch with granite columns, a gallery carried by angels, and the gable
 put(at(-27,0,0,-PI/2),()=>{const w=8.2,d=-4.6;for(let i=0;i<7;i++)box('trim',-w-1.4-(6-i)*.05,w+1.4,d-1.2-(7-i)*.5,0,-1,.16*(i+1));
  box('dark',-w,w,-.6,-.2,1.1,12);for(const c of[-5.3,0,5.3]){box('wood',c-1.5,c+1.5,-.75,-.55,1.1,6.2);V('gold',new T.CircleGeometry(1.7,low?10:20,0,PI).rotateX(PI/2).translate(c,-.7,6.7));box('trim',c-1.9,c+1.9,-.9,-.5,6.2,6.7)}
  for(const c of[-7.9,-2.65,2.65,7.9])column('granite',c,d+.7,1.1,7.4,.62);pierced('stone',-w-.6,w+.6,8.5,13.2,[[-5.28,4.1,8.4,.2],[0,4.1,8.4,.2],[5.28,4.1,8.4,.2]],1.4,d);for(const s of[-1,1])box('stone',s*w-.6,s*w+.6,d+1.2,0,8.5,13.2);
  box('trim',-w-1,w+1,d-.5,0,13.2,14.1);for(let x=-w;x<=w;x+=.75)box('trim',x-.16,x+.16,d-.62,d-.3,12.7,13.2);
  box('dark',-w,w,-1.4,-.3,14.1,24.4);for(let i=0;i<8;i++){const x=-7.6+i*15.2/7;box('trim',x-.6,x+.6,d,d+1.3,14.1,15.5);figure('trim',x,d+.65,15.5,1.55);for(const s of[-1,1])tri('trim',[[[x+s*.3,d+1,19.6],[x+s*1,d+1.2,20.6],[x+s*.5,d+1.1,17.2]]]);box('trim',x-.62,x+.62,d,d+1.3,21.1,22)}
  for(const x of[-5.4,0,5.4])win(x,15.6,2,5.4,1);
  box('stone',-w-.6,w+.6,d-.1,0,22,25);box('trim',-w-1,w+1,d-.5,0,25,25.7);for(let i=0;i<17;i++)figure('trim',-7.6+i*.95,d-.12,22.35,.62);
  tri('stone',[[[-w-.6,d,25.7],[w+.6,d,25.7],[0,d,32.2]]]);for(const s of[-1,1]){quad('slate',[s*(w+1),d-.4,25.8],[0,d-.4,32.6],[0,0,32.6],[s*(w+1),0,25.8]);const l=Math.hypot(w+1,6.8);V('trim',new T.BoxGeometry(l,.8,.6).rotateY(s*Math.atan2(6.8,w+1)).translate(s*(w+1)/2,d-.35,29.25))}
  figure('trim',0,d-.25,26.2,1.15);for(const[x,k]of[[1.7,.9],[3.2,.72],[4.6,.52]])for(const s of[-1,1])figure('trim',s*x,d-.2,26.1,k);figure('trim',0,d+.4,32.6,.85)});
 // ---- the round end, high above the city
 const X=37.2;box('stone',25,X,-7.9,7.9,-20,30.4);box('trim',25,X,-8.2,8.2,30.4,31.2);for(const s of[-1,1])quad('slate',[25.9,s*8,31.2],[X,s*8,31.2],[X,0,33.4],[25.9,0,33.4]);
 cyl('stone',12.4,12.1,-22,3,12,X,0,PI/12);cyl('trim',12.6,12.6,3,3.7,12,X,0,PI/12);cyl('slate',12.2,8.2,3.7,5.6,12,X,0,PI/12);cyl('stone',8.1,8.1,-10,31.4,low?20:36,X,0);
 for(const z of[8.2,21.8,30.6])cyl('trim',8.35,8.55,z,z+.8,low?20:36,X,0);
 for(let i=-4;i<=4;i++)put(at(X,0,0,PI/2+i*PI/9),()=>{put(at(0,-8.08),()=>{win(0,10.2,1.6,8.6,0);for(const x of[-.72,.72])win(x,23.3,.85,4.4,0)});V('trim',new T.CylinderGeometry(.34,.4,21,low?6:8).rotateX(PI/2).translate(8.2*sin(PI/18),-8.2*cos(PI/18),19.6))});
 for(let i=-3;i<=3;i++)put(at(X,0,0,PI/2+i*PI/6),()=>{box('stone',2.75,3.75,-13.4,-11.4,-22,3.8);box('trim',2.6,3.9,-13.6,-11.4,3.8,4.4);tri('trim',[[[2.6,-13.6,4.4],[3.9,-13.6,4.4],[3.25,-12.5,6.6]],[[3.9,-13.6,4.4],[3.9,-11.4,4.4],[3.25,-12.5,6.6]],[[2.6,-11.4,4.4],[2.6,-13.6,4.4],[3.25,-12.5,6.6]]]);put(at(0,-11.95),()=>{win(-1.2,-5.5,1.2,5.2,0);win(1.2,-5.5,1.2,5.2,0)})});
 for(let i=0;i<(low?14:28);i++){const a=-PI*.62+i*PI*1.24/(low?13:27);V('stone',new T.BoxGeometry(.45,.95,1.1).rotateZ(a).translate(X+8.2*cos(a),8.2*sin(a),31.9))}
 cyl('copper',7.7,.7,31.6,37.4,low?20:36,X,0);for(let i=0;i<20;i++){const a=i*PI/10,l=Math.hypot(7,5.8);V('rib',new T.BoxGeometry(.16,.16,l).rotateY(-Math.atan2(7,5.8)).translate(4.25,0,34.6).rotateZ(a).translate(X,0,0))}
 cyl('copper',1,.8,37.2,38,10,X,0);figure('rib',X,0,38,.95);for(const s of[-1,1])tri('rib',[[[X,s*.35,40.6],[X-.3,s*1.6,41.4],[X,s*.6,39.1]]]);
 // the little half-round chapel on the south side
 cyl('stone',5.4,5.4,-4,9,low?12:20,-.3,-11.6);cyl('trim',5.7,5.7,9,9.6,low?12:20,-.3,-11.6);cyl('copper',5.5,.5,9.6,15.6,low?12:20,-.3,-11.6);for(let i=0;i<11;i++){const a=PI+i*PI/10;V('rib',new T.BoxGeometry(.14,.14,7.8).rotateY(-Math.atan2(5,6)).translate(3,0,12.68).rotateZ(a).translate(-.3,-11.6,0))}
 // ---- the old chapel and its bell tower with the golden Mary
 box('plaster',6,32,-36.6,-24.5,-14,9);box('plaster',-4,24,-24.5,-15.5,-14,8.8);box('trim',5.8,32.2,-36.8,-24.3,8.7,9.1);quad('tile',[5.8,-37,9.1],[32.4,-37,9.1],[28,-30.5,12.6],[5.8,-30.5,12.6]);quad('tile',[5.8,-30.5,12.6],[28,-30.5,12.6],[32.4,-24.2,9.1],[5.8,-24.2,9.1]);tri('tile',[[[32.4,-37,9.1],[32.4,-24.2,9.1],[28,-30.5,12.6]]]);box('lead',-4.2,24.2,-24.3,-15.3,8.8,9.2);
 put(at(0,-36.6),()=>{for(let x=10;x<31;x+=4.6)win(x,2.2,1.4,3.6,1)});
 put(at(3.1,-31.6),()=>{box('trim',-3.5,3.5,-3.5,3.5,-14,1);box('plaster',-3.2,3.2,-3.2,3.2,1,17.4);for(const z of[8.4,17.2])box('trim',-3.6,3.6,-3.6,3.6,z,z+.7);box('dark',-2.2,2.2,-2.2,2.2,17.9,26);
  for(let i=0;i<4;i++)put(at(0,0,0,i*PI/2),()=>{pierced('trim',-3.1,3.1,17.9,26,[[0,2.6,19,4]],.8,-3.1);for(const x of[-2.2,2.2])column('trim',x,-3.2,17.9,7.6,.3);put(at(0,-3.2),()=>{win(0,10.8,1.3,3.6,0);win(0,3,1.2,3,0)})});
  box('trim',-3.8,3.8,-3.8,3.8,26,26.9);for(const x of[-3.3,3.3])for(const y of[-3.3,3.3]){box('trim',x-.35,x+.35,y-.35,y+.35,26.9,28);cyl('trim',.35,.05,28,29.2,8,x,y)}
  oct('trim',2.9,2.7,26.9,30.8);for(let i=0;i<8;i++)put(at(0,0,0,i*PI/4),()=>put(at(0,-2.62),()=>win(0,27.8,.8,1.6,0)));oct('trim',3.1,3.1,30.8,31.3);lathe('lead',[[2.8,31.3],[2.65,32.6],[2.1,33.9],[1.35,34.8],[1.1,35.2]],low?12:20);cyl('trim',1.25,1.1,35.2,36.6,12);cyl('trim',1.4,1.4,36.6,36.9,12);
  figure('gold',0,0,36.9,1.5);for(const s of[-1,1])V('gold',new T.CylinderGeometry(.17,.22,2,7).rotateZ(s*.7).translate(s*1,0,0).rotateX(PI/2).translate(0,-.25,39.9));V('gold',new T.TorusGeometry(.5,.07,6,14).translate(0,0,42.4))});
 const C={stone:[0xeee8dc,0x2a2824],trim:[0xf8f4ea,0x2e2c28],dark:[0x3b3a3a],glass:[0x2b3542],slate:[0x46505c],copper:[0x86bda6,0x101a16],rib:[0x6aa38d],granite:[0x8c7f7c],wood:[0x5a3d28],metal:[0x55585a],plaster:[0xdccfb4,0x201d17],tile:[0xa8704f],lead:[0x838a8e],gold:[0xf0bd3c,0x4a3208]},G=new T.Group;G.name='Fourvière';let n=0;
 for(const k in S){const g=merge(S[k].map(g=>{g.deleteAttribute('uv');return g}));n+=g.attributes.position.count/3;const m=new T.Mesh(g,new T.MeshLambertMaterial({color:C[k][0],emissive:C[k][1]||0,side:T.DoubleSide}));m.name=k;m.castShadow=m.receiveShadow=true;G.add(m)}G.userData.n=n;return G}
