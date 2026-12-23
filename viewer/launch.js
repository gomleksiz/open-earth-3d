// A rocket flight from the pad to orbit, second by second: lift-off, boosters, stage and nose-cone separation, the booster's way back, orbit.
// It runs on the planned lift-off time and the typical flight of each rocket family. It is NOT telemetry from the real rocket.
import{builder,paint}from'./models.js';
const{PI,cos,sin,atan2,asin,max,min,hypot,abs,exp}=Math,D=PI/180,RE=6371000,W=0xe9ebee,GR=0x9aa2ab,DK=0x2a2d31;
// shape: core profile [height, radius, colour] for a rocket one unit tall; c = where the first stage ends, f = where the nose cone starts; s = side boosters [x, y, profile]
const ring=(n,r,p,o=.78)=>Array.from({length:n},(_,i)=>[cos(i*2*PI/n+o)*r,sin(i*2*PI/n+o)*r,p]);
const F9=[[0,.019,DK],[.015,.027,W],[.58,.027,W],[.58,.027,0x1c1f23],[.66,.027,0x1c1f23],[.66,.027,W],[.8,.027,W],[.82,.038,W],[.93,.038,W],[.98,.022,W],[1,.001,W]];
const L1=[[0,.028,0x3a3d41],[.01,.034,W],[.3,.034,W],[.3,.034,0x24589a],[.33,.034,0x24589a],[.33,.034,W],[.8,.034,W],[.82,.04,W],[.92,.04,W],[.98,.018,W],[1,.001,W]];
const SP={
 f9:{H:70,p:F9,c:.66,f:.8,legs:1,t:{sep:150,hs:65,xs:75,fair:200,seco:520,ho:200,land:505,xl:630}},
 fh:{H:70,p:F9,c:.66,f:.8,legs:1,s:[[0,.056],[0,-.056]].map(q=>[...q,[[0,.019,DK],[.015,.027,W],[.58,.027,W],[.58,.027,0x1c1f23],[.62,.026,0x1c1f23],[.68,.002,W]]]),t:{side:153,sep:238,hs:95,xs:230,fair:250,seco:520,ho:200}},
 ss:{H:122,p:[[0,.034,0x3a3d41],[0,.037,0xb4b9be],[.57,.037,0xb4b9be],[.57,.036,0x50555a],[.6,.036,0x50555a],[.6,.037,0xc3c8cc],[.9,.037,0xc3c8cc],[.96,.024,0xc3c8cc],[1,.001,0xc3c8cc]],c:.6,flaps:1,t:{sep:160,hs:66,xs:60,seco:510,ho:180,land:415,xl:.4,tower:1}},
 el:{H:18,p:[[0,.025,0x33373c],[.01,.033,0x17191c],[.66,.033,0x17191c],[.66,.033,W],[.68,.033,0x17191c],[.88,.033,0x17191c],[.96,.018,0x17191c],[1,.001,0x17191c]],c:.68,f:.86,t:{sep:155,hs:72,xs:90,fair:190,seco:560,ho:250}},
 so:{H:46,p:[[0,.022,0x4a4f4a],[.4,.034,0x8b9484],[.56,.029,0x8b9484],[.56,.029,0xd8a13a],[.6,.029,0xd8a13a],[.6,.03,W],[.72,.03,W],[.74,.042,W],[.9,.042,W],[.97,.02,W],[1,.001,W]],c:.6,f:.74,s:ring(4,.05,[[0,.03,0x4a4f4a],[.05,.031,0x8b9484],[.4,.008,0x8b9484]]),t:{side:118,sep:287,hs:150,xs:420,fair:210,seco:560,ho:200}},
 l1:{H:50,p:L1,c:.6,f:.82,fins:1,t:{sep:165,hs:75,xs:110,fair:235,seco:600,ho:300}},
 lm:{H:55,p:L1,c:.52,f:.82,fins:1,s:ring(4,.056,[[0,.018,0x3a3d41],[.01,.021,W],[.3,.021,W],[.36,.001,0xc03a2f]]),t:{side:140,sep:172,hs:80,xs:130,fair:235,seco:640,ho:300}},
 at:{H:58,p:[[0,.028,0x3a3d41],[.01,.033,0xa7653a],[.54,.033,0xa7653a],[.55,.033,W],[.74,.028,W],[.76,.04,W],[.92,.04,W],[1,.001,W]],c:.55,f:.76,s:ring(2,.046,[[0,.012,0x3a3d41],[.01,.014,W],[.28,.014,W],[.33,.002,W]],0),t:{side:110,sep:255,hs:112,xs:300,fair:285,seco:720,ho:200}},
 ar:{H:60,p:[[0,.03,0x3a3d41],[.01,.045,0xd98b45],[.5,.045,0xd98b45],[.52,.045,W],[.86,.045,W],[.95,.026,W],[1,.001,W]],c:.6,f:.72,s:ring(2,.07,[[0,.02,0x3a3d41],[.01,.024,W],[.36,.024,W],[.43,.002,W]],PI/2),t:{side:135,sep:440,hs:160,xs:1300,fair:200,seco:960,ho:400}}};
const ROC=[[/Falcon Heavy/i,'fh'],[/Falcon/i,'f9'],[/Starship/i,'ss'],[/Electron|KAIROS|Alpha|Kuaizhou|Ceres|Kinetica|Hyperbola/i,'el'],[/Soyuz|Angara/i,'so'],[/Long March (12|8|6|4|2C|2D)|Dragon|Zhuque|Tianlong|Neutron/i,'l1'],[/Long March|GSLV|LVM|PSLV/i,'lm'],[/Atlas|Delta/i,'at'],[/Ariane|Vulcan|New Glenn|H3|H-|Vega|Spectrum/i,'ar']];
export const kindOf=n=>ROC.find(r=>r[0].test(n))?.[1]||'l1';export const tallOf=k=>SP[k].H;
const cut=(P,a,b)=>{const at=z=>{for(let i=1;i<P.length;i++)if(P[i][0]>=z&&P[i][0]>P[i-1][0]){const f=(z-P[i-1][0])/(P[i][0]-P[i-1][0]);return[z,P[i-1][1]+(P[i][1]-P[i-1][1])*f,P[i-1][2]]}return P.at(-1)};return[at(a),...P.filter(q=>q[0]>a&&q[0]<b),at(b)]};
// a round body, whole or half
const lathe=(b,x,y,z0,P,N=16,a0=0,a1=2*PI)=>{const v=([z,r],j)=>{const a=a0+(a1-a0)*j/N;return[x+r*cos(a),y+r*sin(a),z-z0]};for(let i=1;i<P.length;i++)for(let j=0;j<N;j++)b.quad(v(P[i-1],j),v(P[i-1],j+1),v(P[i],j+1),v(P[i],j),P[i-1][2])};
const parts={first(T,q){const b=builder(T);lathe(b,0,0,0,cut(q.p,0,q.c));for(const[x,y]of ring(q.legs?8:4,q.p[0][1]*.62))lathe(b,x,y,0,[[-.014,.007,0x15181c],[.004,.004,0x15181c]],8);if(q.fins)for(let i=0;i<4;i++){const a=i*PI/2;b.box(cos(a)*.045,sin(a)*.045,.04,i%2?.006:.03,i%2?.03:.006,.07,0x24589a)}if(q.legs)for(let i=0;i<4;i++){const a=i*PI/2;b.box(cos(a)*.034,sin(a)*.034,q.c-.035,.02,.02,.004,DK)}if(q.flaps)for(const e of[-1,1])b.box(0,e*.044,q.c-.03,.02,.02,.004,DK);return b.done()},
 legs(T){const b=builder(T);for(let i=0;i<4;i++){const a=i*PI/2+.78;b.quad([cos(a)*.027,sin(a)*.027,.12],[cos(a+.18)*.03,sin(a+.18)*.03,.03],[cos(a)*.13,sin(a)*.13,-.02],[cos(a-.18)*.03,sin(a-.18)*.03,.03],0x1c1f23)}return b.done()},
 second(T,q){const b=builder(T);lathe(b,0,0,0,cut(q.p,q.c,q.f||1));const r=q.p[2][1];lathe(b,0,0,0,[[q.c-.035,r*.7,0x33373c],[q.c,r*.25,0x33373c]],14);if(q.f){lathe(b,0,0,0,[[q.f,r*.9,GR],[q.f+.01,r*.4,GR]],12);b.box(0,0,q.f+.05,r*1.1,r*1.1,.08,0xc9a24a);b.box(0,0,q.f+.05,r*1.5,.004,.07,0x1c3f7c)}if(q.flaps)for(const e of[-1,1]){b.box(0,e*.048,.64,.008,.03,.07,DK);b.box(0,e*.042,.91,.008,.024,.045,DK)}return b.done()},
 half(T,q){const b=builder(T);lathe(b,0,0,0,cut(q.p,q.f,1),10,-PI/2,PI/2);return b.done()},
 side(T,p){const b=builder(T);lathe(b,0,0,0,p,12);return b.done()},
 full(T,q){const b=builder(T);lathe(b,0,0,0,q.p);for(const[x,y,p]of q.s||[])lathe(b,x,y,0,p,10);if(q.fins)for(let i=0;i<4;i++){const a=i*PI/2;b.box(cos(a)*.045,sin(a)*.045,.04,i%2?.006:.03,i%2?.03:.006,.07,0x24589a)}if(q.flaps)for(const e of[-1,1]){b.box(0,e*.048,.64,.008,.03,.07,DK);b.box(0,e*.042,.91,.008,.024,.045,DK)}return b.done()}};
export const whole=(T,k)=>parts.full(T,SP[k]);
// ---- the flight: kilometres up and along the ground at t seconds after lift-off
const main=(q,t)=>{if(t<=0)return[0,0];if(t<=q.sep)return[q.hs*(t/q.sep)**2.4,q.xs*(t/q.sep)**3.6];const v0=3.6*q.xs/q.sep,vh=2.4*q.hs/q.sep,L=q.seco-q.sep,u=min(1,(t-q.sep)/L),n=max(1.05,vh*L/(q.ho-q.hs)),e=min(t,q.seco)-q.sep;return[q.hs+(q.ho-q.hs)*(1-(1-u)**n),q.xs+v0*e+(7.5-v0)/L*e*e/2+max(0,t-q.seco)*7.5]};
const back=(q,t)=>{const s=t-q.sep,vh=2.4*q.hs/q.sep,v0=3.6*q.xs/q.sep,g=.0046,fall=vh+hypot(vh,Math.sqrt(4*g*max(0,q.hs-45))),s45=fall/2/g;let h=q.hs+vh*s-g*s*s,x=q.xs+v0*s;if(q.land){const L=q.land-q.sep,w=min(1,s/L*1.07),r=L-s45;if(s>s45){const f=min(1,(s-s45)/r),v=2*g*s45-vh;h=45*(1-f)**min(2.1,max(1.6,v*r/45))}x=q.xs*(2*w**3-3*w*w+1)+v0*L*(w**3-2*w*w+w)+q.xl*(3*w*w-2*w**3)}return[max(0,h),x]};
// which way it flies: from the launch site's usual directions
export const way=(la,lo)=>lo<-118&&la>30&&la<36?188:la>60?55:la>25&&la<32&&lo<-79&&lo>-83?52:la<-35?120:100;
const EV=(k,q)=>[[-3,'Engines start'],[0,'Lift-off'],[12,'Turning towards orbit'],[68,'Strongest air pressure'],q.side&&[q.side,'Side boosters drop off'],[q.sep,'First stage separates'],[q.sep+7,'Second stage engine burning'],q.fair&&[q.fair,'Nose cone opens and falls away'],q.land&&[q.sep+15,'First stage turns round to come back'],q.land&&[q.land-28,'First stage: landing burn'],q.land&&[q.land,q.tower?'First stage back at the launch site':'First stage landed on its ship at sea'],[q.seco,'Engine off: in orbit']].filter(Boolean).sort((a,b)=>a[0]-b[0]);
export const END=k=>SP[k].t.seco+90;
export function flight({T,scene,earth,vec,coarse}){const api={on:false,l:null,t:0,who:0,mode:'town'};let R=null,k,q,t0,rate,az,line=null,trailAt=0;
 const add=new T.MeshBasicMaterial({vertexColors:true,transparent:true,opacity:.9,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide}),puff=new T.MeshBasicMaterial({color:0xe9ebed,transparent:true,opacity:.42,depthWrite:false});
 const fg=(()=>{const b=builder(T);lathe(b,0,0,0,[[-1,.004,0xc83a08],[-.55,.09,0xff7a1c],[-.15,.1,0xffc060],[0,.07,0xffffff]],14);return b.done()})(),sg=new T.IcosahedronGeometry(1,2);
 api.start=(l,at,speed)=>{api.stop();k=kindOf(l.r);q=SP[k];az=way(l.la,l.lo)*D;t0=at;rate=speed;const m=paint(T),G=new T.Group,mk=(g,mt=m)=>{const o=new T.Mesh(g,mt);o.frustumCulled=false;o.raycast=()=>{};G.add(o);return o};G.name='Launch';scene.add(G);
  R={G,one:mk(parts.first(T,q)),two:mk(parts.second(T,q)),h1:q.f&&mk(parts.half(T,q)),h2:q.f&&mk(parts.half(T,q)),legs:q.legs&&q.t.land&&mk(parts.legs(T)),side:(q.s||[]).map(([x,y,p])=>Object.assign(mk(parts.side(T,p)),{at:[x,y]})),f1:mk(fg,add),f2:mk(fg,add),fs:(q.s||[]).map(()=>mk(fg,add)),sm:Array.from({length:coarse?14:30},()=>mk(sg,puff)),ship:null};
  if(q.t.land&&!q.t.tower){const b=builder(T);b.box(0,0,-2,92,50,4,0x5a5f64);b.box(0,0,.05,86,44,.1,0x2f3337);for(let i=0;i<24;i++){const a=i/24*2*PI,c=(i+1)/24*2*PI;b.quad([11*cos(a),11*sin(a),.15],[13*cos(a),13*sin(a),.15],[13*cos(c),13*sin(c),.15],[11*cos(c),11*sin(c),.15],0xf2f2ee)}for(const x of[-42,42])b.box(x,0,3,6,40,6,0x6f757b);b.tube('z',[0,0,-3],[[0,.1,0x1c4662],[.01,2e4,0x1c4662]],40);R.ship=mk(b.done())}
  api.on=true;api.l=l;api.k=k;api.who=0;api.real=speed==1;api.has=!!q.t.land;api.sep=q.t.sep;return api};
 api.stop=()=>{if(R){scene.remove(R.G);R.G.children.forEach(o=>{if(o.geometry!=fg&&o.geometry!=sg)o.geometry.dispose()});R=null}if(line){earth.remove(line);line.geometry.dispose();line.material.dispose();line=null}api.on=false;api.l=null};
 api.time=now=>(now-t0)/1e3*rate;api.end=()=>END(k);
 const geo=(km)=>{const d=km*1e3/RE,a=api.l.la*D,o=api.l.lo*D,la=asin(sin(a)*cos(d)+cos(a)*sin(d)*cos(az)),lo=o+atan2(sin(az)*sin(d)*cos(a),cos(d)-sin(a)*sin(la));return[la/D,((lo/D+540)%360)-180]};
 // where the watched part is: used as the point the camera follows
 api.spot=(t,s={})=>{const p=api.who&&t>q.t.sep?back(q.t,t):main(q.t,t),[a,o]=geo(p[1]);s.la=a;s.lo=o;s.h=p[0]*1e3;s.x=p[1]*1e3;return s};
 api.speed=t=>{const f=api.who&&t>q.t.sep?back:main,a=f(q.t,t),b=f(q.t,t+.5);return t<0?0:hypot(b[0]-a[0],b[1]-a[1])*7200};
 api.says=t=>{const E=EV(k,q.t);let e='';for(const[a,s]of E)if(t>=a)e=s;const n=E.find(a=>a[0]>t);return[t<-3?'Waiting for lift-off':e,n&&t>0?n:null]};
 // O: place of the watched part in the scene, dir: compass direction as seen in the scene
 const X=new T.Vector3,Q=new T.Quaternion,U=new T.Vector3(0,0,1),A=new T.Vector3;
 api.draw=(t,O,dist,clock)=>{if(!R)return;const H=q.H,big=max(1,dist*.16/H),s=H*big,e=[sin(az),cos(az)],T_=q.t,f=api.spot(t),M=main(T_,t),B=t>T_.sep?back(T_,t):M;A.set(cos(az),-sin(az),0);
  const lean=(fn,t)=>{const a=fn(T_,max(0,t-.6)),b=fn(T_,t+.6);return t<4?0:atan2(b[1]-a[1],max(1e-6,b[0]-a[0]))*min(1,(t-4)/14)},th=lean(main,t),flick=.85+.2*sin(clock*47)+.12*sin(clock*83);
  // tip of the head: rotate from straight up towards the way it flies
  const place=(o,p,tilt,ox=0,oy=0,oz=0)=>{Q.setFromAxisAngle(A,tilt);X.set(ox*s,oy*s,oz*s).applyQuaternion(Q);o.position.set(O[0]+e[0]*(p[1]*1e3-f.x)+X.x,O[1]+e[1]*(p[1]*1e3-f.x)+X.y,O[2]+p[0]*1e3-f.h+X.z);o.quaternion.copy(Q);o.scale.setScalar(s);o.visible=true},
  fire=(o,p,tilt,ox,oy,oz,w,len)=>{place(o,p,tilt,ox,oy,oz);o.scale.set(s*w,s*w,s*len*flick)},air=exp(-M[0]/14),wide=1+1.1*(1-air),sep=t-T_.sep,off=(v,w=v)=>sep>0?v*sep+w*sep*sep*.05:0;
  // second stage and what sits on it is always on the main path
  place(R.two,M,th);R.f2.visible=false;if(sep>7&&t<T_.seco)fire(R.f2,M,th,0,0,q.c-.035,.35*wide,.32);
  for(const[o,g]of[[R.h1,1],[R.h2,-1]])if(o){const d=t-T_.fair;if(d<0){place(o,M,th);if(g<0)o.quaternion.multiply(new T.Quaternion().setFromAxisAngle(U,PI))}else if(d<40){place(o,M,th+g*d*.12,g*(.03+d*.05),0,-d*d*.004);if(g<0)o.quaternion.multiply(new T.Quaternion().setFromAxisAngle(U,PI))}else o.visible=false}
  if(sep<=0)place(R.one,M,th);else if(sep<12)place(R.one,M,th,0,0,-off(.02));else{const w=min(1,(sep-12)/30),p=T_.land?B:B;R.one.visible=B[0]>0||!!T_.land;if(R.one.visible)place(R.one,p,T_.land?th*(1-w)*.6+.25*sin(PI*min(1,sep/200))*(t<T_.land-30?1:0):th+sep*.05,0,0,-off(.02)*(1-w))}
  R.f1.visible=false;if(t>-3&&sep<0)fire(R.f1,M,th,0,0,-.012,.42*wide,.34+.12*(1-air));else if(T_.land&&sep>12&&t<T_.land&&(t>T_.land-28||(sep>18&&sep<40&&T_.tower)||abs(t-(T_.land-115))<11))fire(R.f1,B,0,0,0,-.012,.22,.26);
  if(R.legs){R.legs.visible=t>T_.land-9;if(R.legs.visible){place(R.legs,B,0);const g=min(1,(t-T_.land+9)/3);R.legs.scale.set(s*g,s*g,s)}}
  if(R.ship){R.ship.visible=sep>0&&api.who==1;R.ship.position.set(O[0]+e[0]*(T_.xl*1e3-f.x),O[1]+e[1]*(T_.xl*1e3-f.x),O[2]-f.h-.02*H);if(!R.ship.visible)R.ship.position.z=-1e5}
  R.side.forEach((o,i)=>{const d=t-T_.side,[x,y]=o.at,F=R.fs[i];F.visible=false;if(d<0){place(o,M,th,x,y);if(t>-3)fire(F,M,th,x,y,-.004,.26*wide,.3)}else if(d<45){place(o,M,th+d*.1*(i%2?1:-1),x*(1+d*.9),y*(1+d*.9),-d*.03-d*d*.012)}else o.visible=false});
  // smoke: rolls out over the pad, then stays behind as a trail in the lower air
  R.sm.forEach((o,i)=>{const n=R.sm.length,pad=i<n*.55;if(pad){const g=max(0,min(1,(t+3)/11-i*.018)),a=i*2.4,r=H*(.08+1.3*g)*(.4+.6*(i%5)/4),z=H*(.05+.32*g)*(1-.3*(i%3)/3),fade=max(0,1-max(0,t-22)/28);o.visible=g>0&&fade>0;o.position.set(O[0]-e[0]*f.x+cos(a)*r,O[1]-e[1]*f.x+sin(a)*r,O[2]-f.h+z*.35);o.scale.setScalar(max(.01,z*fade))}
   else{const j=i-n*.55,b=t-(j+.3+(clock*rate%1.0))*.28;o.visible=b>0&&M[0]<30&&sep<0;if(!o.visible)return;const p=main(T_,b);place(o,p,0,0,0,-.05-.16);o.scale.setScalar(H*(.045+.03*j*.7)*big)}});
  api.parts=R};
 // the line it has flown, seen from far away
 api.trail=(t,on)=>{if(!on||t<20){if(line)line.visible=false;return}if(!line){line=new T.Line(new T.BufferGeometry,new T.LineBasicMaterial({color:0xffc46b,transparent:true,opacity:.75}));line.frustumCulled=false;line.raycast=()=>{};line.geometry.setAttribute('position',new T.BufferAttribute(new Float32Array(480),3));earth.add(line)}line.visible=true;const now=performance.now();if(now-trailAt<250)return;trailAt=now;const P=line.geometry.attributes.position,fn=api.who&&t>q.t.sep?u=>u>q.t.sep?back(q.t,u):main(q.t,u):u=>main(q.t,u);for(let i=0;i<160;i++){const p=fn(t*i/160*.998),[a,o]=geo(p[1]),v=vec(a,o)[2].clone().multiplyScalar(RE_+p[0]*1e3);P.setXYZ(i,v.x,v.y,v.z-RE_)}P.needsUpdate=true};let RE_=RE;api.radius=r=>{RE_=r};return api}
