// Small helper for models drawn by code: coloured boxes, tubes and panels with light baked in. x forward, y left, z up.
const{PI,cos,sin,hypot,max}=Math;
export function builder(T){const p=[],c=[],K=new T.Color;const tri=(a,b,d,k)=>{const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[d[0]-a[0],d[1]-a[1],d[2]-a[2]],n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=hypot(...n)||1,s=.62+.3*max(0,n[2]/l)+.16*(n[0]*.6-n[1]*.8)/l;K.set(k);p.push(...a,...b,...d);for(let i=0;i<3;i++)c.push(K.r*s,K.g*s,K.b*s)},quad=(a,b,d,e,k)=>{tri(a,b,d,k);tri(a,d,e,k)};
 const B={tri,quad,
  box(x,y,z,a,b,h,k){const P=(i,j,m)=>[x+i*a/2,y+j*b/2,z+m*h/2];quad(P(1,-1,-1),P(1,1,-1),P(1,1,1),P(1,-1,1),k);quad(P(-1,1,-1),P(-1,-1,-1),P(-1,-1,1),P(-1,1,1),k);quad(P(1,1,-1),P(-1,1,-1),P(-1,1,1),P(1,1,1),k);quad(P(-1,-1,-1),P(1,-1,-1),P(1,-1,1),P(-1,-1,1),k);quad(P(-1,-1,1),P(1,-1,1),P(1,1,1),P(-1,1,1),k);quad(P(-1,1,-1),P(1,1,-1),P(1,-1,-1),P(-1,-1,-1),k);return B},
  // round body along an axis ('x','y','z') through points [place, radius, colour]
  tube(ax,o,P,N=12){const f=(t,r,j)=>{const a=j/N*2*PI,u=r*cos(a),v=r*sin(a);return ax=='x'?[o[0]+t,o[1]+u,o[2]+v]:ax=='y'?[o[0]+v,o[1]+t,o[2]+u]:[o[0]+u,o[1]+v,o[2]+t]};for(let i=1;i<P.length;i++)for(let j=0;j<N;j++)quad(f(P[i-1][0],P[i-1][1],j),f(P[i-1][0],P[i-1][1],j+1),f(P[i][0],P[i][1],j+1),f(P[i][0],P[i][1],j),P[i][2]??P[i-1][2]);return B},
  // solar panel: cells on a flat sheet
  panel(x,y,z,a,b,n,m,k=0x1c3f7c,e=0x8fa3b8){B.box(x,y,z,a,b,.012,e);for(let i=0;i<n;i++)for(let j=0;j<m;j++)for(const q of[.013,-.013]){const u=a/n,v=b/m,X=x-a/2+u*(i+.5),Y=y-b/2+v*(j+.5),w=u*.44,h=v*.44;quad([X-w,Y-h,z+q],[X+w,Y-h,z+q],[X+w,Y+h,z+q],[X-w,Y+h,z+q],k)}return B},
  done(){const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));return g}};return B}
let MAT;export const paint=T=>MAT??=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide});
// many copies of one model
export function herd(T,g,n,G,m){const o=new T.InstancedMesh(g,m||paint(T),n);o.frustumCulled=false;o.count=0;G.add(o);return{o,start(){o.count=0},put(M,c){if(o.count>=n)return;if(c)o.setColorAt(o.count,c);o.setMatrixAt(o.count++,M)},end(){o.instanceMatrix.needsUpdate=true;if(o.instanceColor)o.instanceColor.needsUpdate=true;o.visible=o.count>0}}}
// stands a model on the globe: latitude, longitude, metres up, heading in degrees, size
export function placer(T,RE,vec){const M=new T.Matrix4,X=new T.Vector3,Y=new T.Vector3,Z=new T.Vector3,P=new T.Vector3;return(la,lo,h,tr,sc,pit=0,sz=sc)=>{const[e,n,u]=vec(la,lo),a=tr*PI/180;X.copy(n).multiplyScalar(cos(a)).addScaledVector(e,sin(a));if(pit)X.multiplyScalar(cos(pit)).addScaledVector(u,sin(pit));Y.crossVectors(u,X).normalize();Z.crossVectors(X,Y);P.copy(u).multiplyScalar(RE+h);P.z-=RE;return M.makeBasis(X.multiplyScalar(sc),Y.multiplyScalar(sc),Z.multiplyScalar(sz)).setPosition(P)}}
