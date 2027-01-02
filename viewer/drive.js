// Cars that drive from street to street: they turn at crossings, keep their distance, queue, and obey traffic lights and stop signs.
// The street map, and most lights and signs, are real (OpenStreetMap). Where a crossing of four streets has none mapped, a likely one is made up:
// lights where two big streets cross, stop signs on the smaller street, or on all four when they are alike. The cars and their turns are made up too.
const{min,max,abs,hypot,sqrt,sin,cos,atan2,PI,floor,round}=Math;
const RANK={motorway:6,trunk:5,motorway_link:3.5,trunk_link:3.4,primary:4,secondary:3,tertiary:2},rank=l=>RANK[l.c]??(l.c?1:l.w>=12?4:l.w>=9?3:l.w>=8?2:1);
const NOT=/service|driveway|parking|track|path|foot|cycle|steps|pedestrian|bridle/,key=(x,y)=>round(x*2)+','+round(y*2);
const turn=(a,b)=>atan2(sin(b-a),cos(b-a));   // + is to the right: headings run clockwise from north
export const SIGNAL=0,STOP=1,YIELD=2,FREE=3;
const pathOf=Q=>{const S=[0];for(let i=1;i<Q.length;i++)S.push(S[i-1]+hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1]));return S};
function cut(P,S,a,b){const at=s=>{let k=1;while(k<S.length-1&&S[k]<s)k++;const f=(s-S[k-1])/(S[k]-S[k-1]||1);return[P[k-1][0]+(P[k][0]-P[k-1][0])*f,P[k-1][1]+(P[k][1]-P[k-1][1])*f]},o=[at(a)];for(let i=0;i<P.length;i++)if(S[i]>a+.3&&S[i]<b-.3)o.push(P[i]);o.push(at(b));return o}
const shift=(P,d)=>P.map((p,i)=>{const a=P[max(0,i-1)],b=P[min(P.length-1,i+1)],u=hypot(p[0]-a[0],p[1]-a[1])||1,v=hypot(b[0]-p[0],b[1]-p[1])||1;let x=(i?(p[0]-a[0])/u:0)+(i<P.length-1?(b[0]-p[0])/v:0),y=(i?(p[1]-a[1])/u:0)+(i<P.length-1?(b[1]-p[1])/v:0);const l=hypot(x,y)||1;return[p[0]+y/l*d,p[1]-x/l*d]});
const spotAt=(L,s)=>{const S=L.S;let k=1;while(k<S.length-1&&S[k]<s)k++;const f=(s-S[k-1])/(S[k]-S[k-1]||1),a=L.Q[k-1],b=L.Q[k];return[a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f]};

// the map cuts one street into pieces where its name or surface changes: put them back together
function join(R){const at=new Map,L=R.map(r=>({...r})),add=(p,r,f)=>{const k=key(...p),a=at.get(k);a?a.push([r,f]):at.set(k,[[r,f]])},long=r=>pathOf(r.P).at(-1);for(const r of L){r.P.forEach((p,i)=>add(p,r,i==0?1:i==r.P.length-1?2:0))}
 for(const[q,a]of at){if(a.length!=2||!a[0][1]||!a[1][1])continue;const top=r=>{while(r.to)r=r.to;return r},A=top(a[0][0]),B=top(a[1][0]);if(A==B||abs(A.w-B.w)>3.2||!A.one!=!B.one)continue;
  const flip=r=>{r.P=r.P.slice().reverse();r.one=-r.one||0},near=(r,q)=>key(...r.P.at(-1))==q?2:key(...r.P[0])==q?1:0;let u=near(A,q),v=near(B,q);if(!u||!v)continue;if(u==1)flip(A);if(v==2)flip(B);if(A.one&&A.one!=B.one)continue;if(long(B)>long(A)){A.w=B.w;A.c=B.c;A.v=B.v}A.hw||=B.hw;A.gate||=B.gate;A.P=A.P.concat(B.P.slice(1));B.to=A}
 return L.filter(r=>!r.to)}
// streets [{P,w,c,v,one}] and mapped signs -> one-way pieces between crossings, lanes, and who has to wait where
export function network(R,sg,H,left,lanesOf,zebras=[]){const N=new Map,cars=join(R.filter(r=>r.P.length>1&&!NOT.test(r.c||''))),deg=new Map;
 for(const r of cars)r.P.forEach((p,i)=>{const k=key(...p);deg.set(k,(deg.get(k)||0)+(i==0||i==r.P.length-1?1:2))});
 const node=p=>{const k=key(...p);let n=N.get(k);if(!n)N.set(k,n={x:p[0],y:p[1],in:[],out:[],id:N.size});return n},E=[],seen=new Set;
 for(const r of cars){let a=0;for(let i=1;i<r.P.length;i++){if(i<r.P.length-1&&deg.get(key(...r.P[i]))<3)continue;const P=r.P.slice(a,i+1),S=pathOf(P),len=S.at(-1);a=i;if(len<.5)continue;const A=node(P[0]),B=node(P.at(-1)),id=[min(A.id,B.id),max(A.id,B.id),round(len)].join();if(A==B||seen.has(id))continue;seen.add(id);
  const l={P,S,w:r.w,c:r.c,v:r.v,one:r.one,hw:r.hw,gate:r.gate,len};l.n=lanesOf(l);l.r=rank(l);
  for(const d of r.one?[r.one]:[1,-1]){const Q=d>0?P:P.slice().reverse(),e={l,d,A:d>0?A:B,B:d>0?B:A,P0:Q,S0:pathOf(Q),len0:len,ctl:FREE,mid:[],g:0},h=(p,q)=>atan2(q[0]-p[0],q[1]-p[1]);const at=s=>cut(Q,e.S0,0,max(.4,min(len,s))).at(-1);e.h0=h(Q[0],at(12));e.h1=h(at(len-12<0?0:len-12),Q.at(-1));E.push(e);e.A.out.push(e);e.B.in.push(e)}}}
 const legs=n=>{const L=new Map;for(const e of n.in)L.set(e.l,{l:e.l,h:e.h1+PI,e});for(const e of n.out)if(!L.has(e.l))L.set(e.l,{l:e.l,h:e.h0});return[...L.values()]};
 for(const n of N.values()){n.legs=legs(n);n.up=n}
 // mapped signs belong to the piece of street they stand on
 const C=new Map;for(const e of E)for(let i=1;i<e.P0.length;i++){const[a,b]=[e.P0[i-1],e.P0[i]],m=max(1,Math.ceil((e.S0[i]-e.S0[i-1])/25));for(let j=0;j<=m;j++){const k=floor((a[0]+(b[0]-a[0])*j/m)/30)+','+floor((a[1]+(b[1]-a[1])*j/m)/30);let s=C.get(k);if(!s)C.set(k,s=new Set);s.add(e)}}
 const loose=[];for(const s of sg||[]){const[x,y,k,a]=s;let b=[7];const T=new Set;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(const e of C.get((floor(x/30)+i)+','+(floor(y/30)+j))||[])T.add(e);
  for(const e of T)for(let i=1;i<e.P0.length;i++){const[u,v]=e.P0[i-1],[c,q]=e.P0[i],l=(c-u)**2+(q-v)**2||1;if(cos(atan2(c-u,q-v)-a)<.6)continue;const h=max(0,min(1,((x-u)*(c-u)+(y-v)*(q-v))/l)),d=hypot(u+(c-u)*h-x,v+(q-v)*h-y);if(d<b[0])b=[d,e,e.S0[i-1]+h*sqrt(l)]}
  if(!b[1]){loose.push(s);continue}const e=b[1],d=e.len0-b[2];if(d<45&&e.B.legs.length>2){if(e.map==null||k<e.map)e.map=k;if(!k)e.B.sig=1}else if(!k){if(!e.mid.some(m=>abs(m.s-b[2])<12))e.mid.push({s:b[2],g:s[5]})}else loose.push(s)}
 // crossings with no room for a car between them, and the two carriageways of a wide street, work as one
 const room=(n,l,h)=>{let t=0;if(n.legs.length>2)for(const o of n.legs)if(o.l!=l&&abs(sin(o.h-h))>.35)t=max(t,o.l.w/2+3.6);return min(t,15)};
 const top=n=>{while(n.up!=n)n=n.up;return n};for(const e of E)if(e.A.legs.length>2&&e.B.legs.length>2&&(e.len0<room(e.A,e.l,e.h0)+room(e.B,e.l,e.h1)+6.5||e.len0<36&&e.A.sig&&e.B.sig)&&e.l.r<6)top(e.A).up=top(e.B);
 const J=new Map;for(const n of N.values())if(n.legs.length>2){const t=top(n);let j=J.get(t);if(!j)J.set(t,j={N:[],in:[],id:J.size,con:new Map});j.N.push(n);n.j=j}
 const signs=loose.map(s=>s.slice());
 for(const j of J.values()){const has=new Set(j.N),out=[];for(const n of j.N){for(const e of n.in){e.j=j;e.inner=has.has(e.A);if(!e.inner)j.in.push(e)}for(const L of n.legs){const e=L.e||n.out.find(o=>o.l==L.l);if(!(has.has(e.A)&&has.has(e.B)))out.push(L)}}
  let I=j.in.slice().sort((a,b)=>b.l.r-a.l.r||b.l.w-a.l.w);if(!I.length)continue;const base=I[0].h1,lim=I.some(e=>abs(cos(e.h1-base))<.8)?.8:.95,ax=e=>abs(cos(e.h1-base))>lim?0:1,id=abs(round(j.N[0].x/60)*31+round(j.N[0].y/60)*17),pair=out.length>=4;j.legs=out.length;
  const cross=max(0,...I.filter(e=>ax(e)).map(e=>e.l.r)),r0=I[0].l.r,anyMap=I.some(e=>e.map==STOP||e.map==YIELD);
  if(j.N.some(n=>n.sig)||r0<6&&pair&&!anyMap&&cross>=3)j.kind=SIGNAL;else j.kind=-1;
  if(j.kind==SIGNAL){j.made=!j.N.some(n=>n.sig);for(const e of I){e.ctl=SIGNAL;e.g=id*2+ax(e);e.sign=1}for(const L of out)L.g=id*2+(abs(cos(L.h-base))>lim?0:1)}
  else if(anyMap){for(const e of I)if(e.map!=null){e.ctl=e.map;e.sign=1}}
  else if(pair&&r0<6&&cross&&!I.some(e=>e.l.gate)){j.made=1;const same=r0<3&&cross==r0;for(const e of I)if(same||ax(e)){e.ctl=STOP;e.sign=1}}
  else if(I.length>1){let b=[-9];for(const a of out)for(const c of out)if(a!=c){const v=min(a.l.r,c.l.r)*1.5-cos(a.h-c.h);if(v>b[0])b=[v,a.l,c.l]}for(const e of I)if(e.l!=b[1]&&e.l!=b[2])e.ctl=YIELD}}
 // where cars wait: before the crossing street and the zebra
 const ZC=new Map;for(const[x,y]of zebras){const k=floor(x/30)+','+floor(y/30);ZC.has(k)?ZC.get(k).push([x,y]):ZC.set(k,[[x,y]])}
 const stop=(n,l,h)=>{let t=room(n,l,h);if(n.legs.length>2){const r=t,was=l.at??={},s=sin(h),c=cos(h);for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(const[x,y]of ZC.get((floor(n.x/30)+i)+','+(floor(n.y/30)+j))||[]){const u=(x-n.x)*s+(y-n.y)*c,v=(x-n.x)*c-(y-n.y)*s;if(u>1&&u<r+6&&abs(v)<2.5){t=max(t,u+3.1);was[n.id]=u}}if(was[n.id]==null&&l.r<5&&l.w<17)t+=1.8}return t};   // h: away from the crossing
 for(const e of E){let a=stop(e.A,e.l,e.h0),b=stop(e.B,e.l,e.h1+PI);const f=min(1,(e.len0-.6)/(a+b+.01));a*=f;b*=f;e.a=a;e.b=b;const Q=cut(e.P0,e.S0,a,e.len0-b);e.L=[];const n=e.l.n;for(let i=0;i<n;i++){const side=e.l.one?(i-(n-1)/2)*e.l.w/n:(left?-1:1)*(i+.5)*e.l.w/2/n,q=shift(Q,side);e.L.push({e,i,side,Q:q,S:pathOf(q)})}for(const L of e.L){L.len=L.S.at(-1);L.slow=[];for(let i=1;i<L.Q.length-1;i++){const[p,q,r]=[L.Q[i-1],L.Q[i],L.Q[i+1]],t=abs(turn(atan2(q[0]-p[0],q[1]-p[1]),atan2(r[0]-q[0],r[1]-q[1]))),m=min(hypot(q[0]-p[0],q[1]-p[1]),hypot(r[0]-q[0],r[1]-q[1]),14);if(t>.15){const v=max(3.5,sqrt(2.4*m/t));if(v<25)L.slow.push([L.S[i],v])}}}
  const R=max(...e.L.map(l=>l.side)),Lf=min(...e.L.map(l=>l.side));for(const L of e.L){L.r=L.side==R;L.l=L.side==Lf}e.mid=e.mid.map(m=>({...m,s:m.s-a})).filter(m=>m.s>2&&m.s<e.L[0].len-2);
  const mk=(s,k,g,ahead)=>{const p=cut(e.P0,e.S0,0,max(.3,min(e.len0,s))),q=p.at(-1),o=p.at(-2);signs.push([q[0],q[1],k,atan2(q[0]-o[0],q[1]-o[1]),e.l.w,g,ahead,e.l.one?1:0,e.l.n])};if(e.sign)mk(e.len0-b,e.ctl,e.g,b);for(const m of e.mid)mk(m.s+a,SIGNAL,m.g,0)}
 // where people walk: every end of a street has its two kerbs, and most have a place to cross
 for(const n of N.values())for(const L of n.legs){const l=L.l,end=hypot(n.x-l.P[0][0],n.y-l.P[0][1])<1?0:1,t=room(n,l,L.h),ed=n.in.find(e=>e.l==l)||n.out.find(e=>e.l==l),line=ed?ed.B==n&&n.in.includes(ed)?ed.b:ed.a:t,z=l.at?.[n.id],half=l.len*.46;(l.X??=[])[end]={l,end,n,h:L.h,at:max(.4,min(half,z??max(0,line-3))),corner:max(.3,min(half,t-2.5)),zebra:z!=null,sig:n.j?.kind==SIGNAL,g:L.g,j:n.j,cross:!!n.j&&n.legs.length>2&&l.r<5&&!/^motorway|_link$/.test(l.c||'')&&l.w<17&&line>(z??t-1.4)+2.4,on:0,ask:0}}
 for(const e of E)if(e.inner)for(const x of e.l.X||[])if(x)x.cross=false;
 const edge=n=>abs(n.x)>H-60||abs(n.y)>H-60;for(const n of N.values()){n.edge=edge(n);n.dead=n.legs.length<2}
 return{E,N:[...N.values()],J:[...J.values()],signs}}

// the way across a crossing from one lane to another
const cons=new WeakMap;
function link(L,M){let m=cons.get(L);if(!m)cons.set(L,m=new Map);let c=m.get(M);if(c)return c;const a=L.Q.at(-1),b=M.Q[0],p=L.Q.at(-2),q=M.Q[1],u=hypot(a[0]-p[0],a[1]-p[1])||1,v=hypot(q[0]-b[0],q[1]-b[1])||1,d=hypot(b[0]-a[0],b[1]-a[1]),t=turn(L.e.h1,M.e.h0),back=abs(t)>2.6,h=back?max(5,d*1.2):d*(.34+.1*min(1,abs(t))),U=[(a[0]-p[0])/u*h,(a[1]-p[1])/u*h],V=[(q[0]-b[0])/v*h,(q[1]-b[1])/v*h],Q=[];const n=d<1?1:10;for(let i=0;i<=n;i++){const f=i/n,g=1-f;Q.push([0,1].map(k=>g*g*g*a[k]+3*g*g*f*(a[k]+U[k])+3*g*f*f*(b[k]-V[k])+f*f*f*b[k]))}
 const S=pathOf(Q);c={from:L,to:M,Q,S,len:max(.05,S.at(-1)),t,slow:[],v:abs(t)<.3?99:back?2.8:abs(t)<.9?8:max(4.2,sqrt(2.3*d/1.42)),con:1,x:new Map};m.set(M,c);return c}
// do two ways across touch?
function clash(a,b){if(a==b||a.from==b.from)return false;let v=a.x.get(b);if(v!=null)return v;v=a.to==b.to;if(!v)for(const p of a.Q){for(const q of b.Q)if(hypot(p[0]-q[0],p[1]-q[1])<2.1){v=true;break}if(v)break}a.x.set(b,v);b.x.set(a,v);return v}

// the traffic itself. more: room for the cars that stand at lights, where the load comes from moving cars only. load(e) -> {k: cars per metre on this side of the street, v: usual speed}; kind(l, rnd) -> vehicle with front, back; phase as for the drawn lights
export function traffic({net,left,load,kind,phase,cap,more=1.5,rnd=Math.random}){const V=[],api={V,net,more,N:0,R:0,born:0,turned:0,left:0};let T=0,on=new Map,wait=0,cx=0,cy=0;
 const mid=e=>e.m??=spotAt(e.L[0],e.L[0].len/2),far=e=>hypot(mid(e)[0]-cx,mid(e)[1]-cy);
 // returns how much busier or quieter it got (0 to 1) on the counted streets, or else on all
 api.load=()=>{const D=[0,0,0,0];for(const e of net.E){const f=load(e),k=max(0,f.k)*e.L[0].len,i=f.tr?0:2;D[i]+=abs(k-(e.k||0));D[i+1]+=max(k,e.k||0);e.f=f;e.k=k;e.v=f.v}api.view(cx,cy);return max(D[1]?D[0]/D[1]:0,D[3]?D[2]/D[3]:0)};
 // how far from the viewer cars are kept: as many as the device can show
 api.view=(x,y)=>{cx=x;cy=y;const L=net.E.map(e=>[far(e),e]).sort((a,b)=>a[0]-b[0]);let n=0,r=0;for(const[d,e]of L){if(n>cap*.9&&d>200)break;n+=e.k*api.more;r=d}api.R=max(250,r);let len=0;for(const[d,e]of L){if(d>api.R)break;len+=e.len0}api.N=min(cap,max(round(n),round(min(24,len/300))))};
 const pickFrom=(L,w)=>{let s=0;for(const e of L)s+=w(e);if(!(s>0))return L[floor(rnd()*L.length)];let u=rnd()*s;for(const e of L)if((u-=w(e))<=0)return e;return L.at(-1)};
 // the next street: mostly straight on, and rather to the busier streets
 const plan=c=>{const L=c.L,e=L.e,O=e.B.out.filter(o=>o.l!=e.l&&abs(turn(e.h1,o.h0))<2.7);let F=O.filter(o=>{const t=turn(e.h1,o.h0);return abs(t)<.6||(t>0?L.r:L.l)});if(!F.length)F=O;if(!F.length)F=e.B.edge?[]:e.B.out.filter(o=>o.l==e.l);if(!F.length){c.C=null;return}
  const o=pickFrom(F,o=>{const t=abs(turn(e.h1,o.h0));return(.15+o.f.k*o.f.v*40+o.l.r*.25)*(t<.6?3.2:1)*(o.L[0].len<9?.6:1)}),t=turn(e.h1,o.h0),n=o.L.length,by=o.L.slice().sort((a,b)=>a.side-b.side),my=e.L.slice().sort((a,b)=>a.side-b.side).indexOf(L);
  c.C=link(L,abs(t)<.6?by[n==e.L.length?my:min(n-1,round(my*(n-1)/max(1,e.L.length-1)))]:t>0?by[n-1]:by[0])};
 const put=(e,s,v)=>{const L=e.L[floor(rnd()*e.L.length)],a=on.get(L);const K=kind(e.l,rnd);if(a?.some(o=>o.s>s-1?o.s-s<size(o)+4:s-o.s<K.front+K.back+6))return null;const p=spotAt(L,s),q=spotAt(L,max(0,s-4)),c={K,L,W:L,s,v,x:p[0],y:p[1],rx:0,ry:0,age:0,hold:0,fade:.001,q:.88+rnd()*.26,h:floor(rnd()*9973),since:0},l=hypot(p[0]-q[0],p[1]-q[1]);const h=l>.1?[(p[0]-q[0])/l,(p[1]-q[1])/l]:[sin(e.h0),cos(e.h0)],w=K.front+K.back;c.rx=p[0]-h[0]*w;c.ry=p[1]-h[1]*w;plan(c);V.push(c);if(!a)on.set(L,[c]);else{a.push(c);a.sort((a,b)=>b.s-a.s)}return c};
 const index=()=>{on=new Map;for(const c of V){const a=on.get(c.W);a?a.push(c):on.set(c.W,[c])}for(const a of on.values())a.sort((a,b)=>b.s-a.s)};
 api.fill=()=>{V.length=0;on=new Map;const L=net.E.filter(e=>far(e)<=api.R&&e.L[0].len>8);if(!L.length)return;for(let i=0;i<api.N*4&&V.length<api.N;i++){const e=pickFrom(L,e=>e.k),c=put(e,2+rnd()*(e.L[0].len-4),e.v*.7);if(c)c.age=9}};
 const tails=new Map,tail=(W,a)=>{const b=tails.get(W);return b&&(!a||b.s-size(b)<a.s-size(a))?b:a},last=W=>tail(W,on.get(W)?.at(-1)),size=c=>c.K.front+c.K.back+2.1;
 const quiet=new Map;   // cars now on a crossing
 const take=(c,C,j)=>{if(!j)return;const a=quiet.get(j);a?a.push([c,C]):quiet.set(j,[[c,C]])};
 const ends=(e,far)=>e.l.X?.[(e.d>0)==far?1:0];
 const may=(c,t,d)=>{const L=c.L,e=L.e,C=c.C,j=e.j,to=last(C.to);
  // people on the crossing go first, here and around the corner; where there is no light, also those who wait to cross
  if(j)for(const X of[!e.inner&&ends(e,true),ends(C.to.e,false)])if(X&&(X.on||X.ask&&!X.sig&&c.hold<9&&d>c.v*c.v/5))return false;
  if(j&&!e.inner&&to&&to.s-size(to)<size(c)*.6&&to.v<1.5)return false;      // never stop on the crossing
  if(!j)return true;const light=e.ctl==SIGNAL&&!e.inner,p=light?phase(e.g,t):2;
  if(light){if(p==0)return false;if(p==1&&!(c.go&&d<2)&&!(d<3.5&&c.v<2&&c.C.t*(left?1:-1)>.6)&&d>c.v*c.v/6)return false}
  if(e.ctl==STOP&&!e.inner){if(d<3.6&&c.v<.3&&!c.stop)c.stop=T;if(!c.stop||T-c.stop<.9)return false}
  if(c.hold>20)return true;                                                  // after half a minute somebody waves you through
  for(const o of quiet.get(j)||[])if(o[0]!=c&&clash(C,o[1]))return false;
  const across=C.t*(left?1:-1)>.5;
  for(const o of j.in){if(o==e)continue;for(const M of o.L){const b=on.get(M)?.[0];if(!b?.C||!clash(C,b.C))continue;const bd=M.len-b.s;
   if(light){if(across&&phase(o.g,t)==2&&b.C.t*(left?1:-1)<.5&&cos(o.h1-e.h1)<-.5&&bd<max(6,b.v*4.2)&&b.hold<12)return false;continue}
   if(e.ctl==STOP&&o.ctl==STOP){if(b.stop&&b.stop<c.stop)return false;continue}
   const first=o.ctl==FREE&&(e.ctl!=FREE||across&&b.C.t*(left?1:-1)<.5);if(first&&bd<max(7,b.v*4.2)&&b.hold<8)return false;if(e.ctl==YIELD&&o.ctl==YIELD&&b.go&&bd<6)return false}}
  return true};
 // may somebody step onto the crossing now? no car on it, and none so close that it cannot stop
 api.clear=X=>{for(const[,C]of quiet.get(X.j)||[])if(C.from.e.l==X.l||C.to.e.l==X.l)return false;for(const e of X.n.in)if(e.l==X.l)for(const L of e.L){const c=on.get(L)?.[0];if(c&&(c.v>.8&&L.len-c.s<c.v*c.v/3.4+1||c.go&&L.len-c.s<c.v*c.v/3.4+6))return false}for(const e of X.n.out)if(e.l==X.l)for(const L of e.L){const c=last(L);if(c&&c.s-size(c)<.8)return false}return true};
 const gapTo=(c,d)=>{const C=c.C;let a=last(C);if(a)return[d+a.s-size(a),a.v];a=last(C.to);if(a)return[d+C.len+a.s-size(a),a.v];return[1e9,0]};
 function tick(dt,t){T+=dt;index();quiet.clear();tails.clear();for(const c of V)if(c.trail){let d=c.s;const z=size(c);for(const W of c.trail){if(d>=z)break;d+=W.len;const b=tails.get(W);if(!b||d-z<b.s-size(b))tails.set(W,{s:d,v:c.v,K:c.K})}}for(const c of V){if(c.W.con)take(c,c.W,c.W.from.e.j);else if(c.go&&c.C&&c.W.len-c.s<5)take(c,c.C,c.W.e.j);else if(!c.W.con&&c.came&&c.s<c.K.back+2)take(c,c.came,c.came.from.e.j)}
  for(const a of on.values())a.forEach((c,i)=>{const W=c.W;let v0=(W.con?min((W.from.e.v+W.to.e.v)/2,W.v):W.e.v)*c.q,gap=1e9,lv=0,s0=1.6;const near=(s,v)=>{if(s>=0&&s<90)v0=min(v0,sqrt(v*v+3.4*s))};for(const[s,v]of W.slow)near(s-c.s,v);
   if(i){const b=a[i-1];gap=b.s-size(b)-c.s;lv=b.v}else{const b=tails.get(W);if(b){gap=b.s-size(b)-c.s;lv=b.v}}
   if(W.con){if(!i){const b=last(W.to);if(b&&W.len-c.s+b.s-size(b)<gap){gap=W.len-c.s+b.s-size(b);lv=b.v}}}
   else{const d=W.len-c.s;if(c.C)near(d,c.C.v);for(const m of W.e.mid){const g=m.s-c.s;const p=m.toll?(c.paid==m?2:0):m.red?(m.red()&&(g>c.v*c.v/7)?0:2):g>-.5&&g<70?phase(m.g,t):2;if(g>-.5&&g<70&&p!=2&&(p==0||g>c.v*c.v/6)&&g-1.2<gap){gap=g-1.2;lv=0;s0=.5;if(m.toll&&g<3&&c.v<.4&&(c.pay=(c.pay||0)+dt)>2.2){c.paid=m;c.pay=0;m.up[c.L.i]=performance.now()+3600}}}
    if(!i&&c.C){if(d<max(14,c.v*c.v/3+c.v+6)){c.go=may(c,t,d);if(c.go&&d<5)take(c,c.C,W.e.j);if(!c.go){if(d-1.1<gap){gap=d-1.1;lv=0;s0=.5}if(c.v<.5&&!(W.e.ctl==SIGNAL&&phase(W.e.g,t)!=2))c.hold+=dt}else{const[g,v]=gapTo(c,d);if(g<gap){gap=g;lv=v}}}}}
   gap=max(.05,gap);const want=s0+max(0,c.v*1.15+c.v*(c.v-lv)/3.9),f=c.v/max(.5,v0);c.acc=max(-7,min(1.9,1.9*(1-f*f*f*f-(want/gap)**2)));if(gap<.3&&c.v<1)c.acc=-7});
  for(let i=V.length-1;i>=0;i--){const c=V[i],v=c.v;c.v=max(0,c.v+c.acc*dt);c.s+=(v+c.v)/2*dt;c.age+=dt;c.still=c.v<.2?(c.still||0)+dt:0;
   while(c.s>=c.W.len){const was=c.W;if(!c.W.con){if(!c.C||c.W.e.j&&!c.go){c.s=c.W.len;if(!c.C){c.end=c.end||T;c.v=min(c.v,3)}else c.v=0;break}c.s-=c.W.len;c.W=c.C;c.hold=0;c.stop=0;c.go=0}else{c.s-=c.W.len;if(abs(c.W.t)>.6)api.turned++;c.came=c.W;c.L=c.W=c.W.to;plan(c)}(c.trail??=[]).unshift(was);c.trail.length=min(c.trail.length,5)}
   const p=spotAt(c.W,max(0,min(c.W.len,c.s))),w=c.K.front+c.K.back;c.x=p[0];c.y=p[1];let dx=p[0]-c.rx,dy=p[1]-c.ry,l=hypot(dx,dy);if(l<.01){dx=c.hx||0;dy=c.hy||1;l=1}c.hx=dx/l;c.hy=dy/l;c.rx=p[0]-c.hx*w;c.ry=p[1]-c.hy*w;   // the back wheels follow the front wheels
   c.fade=max(.001,min(1,c.age*1.4,c.end?1-(T-c.end)/.7:1));if(c.end&&T-c.end>.7||c.still>150||hypot(c.x-cx,c.y-cy)>api.R+260){V.splice(i,1);api.left++}}}
 // new cars come in at the edge of the map or far from the viewer
 const birth=()=>{if(V.length>=api.N)return;const far_=max(160,min(api.R*.7,900));let L=net.E.filter(e=>e.L[0].len>10&&far(e)<api.R+120&&(e.A.edge||far(e)>far_));if(!L.length)L=net.E.filter(e=>e.L[0].len>10&&(e.A.edge||e.A.dead));if(!L.length)L=net.E.filter(e=>e.L[0].len>30);if(!L.length)return;for(let i=0;i<8&&V.length<api.N;i++){const e=pickFrom(L,e=>e.k+.02),c=put(e,e.A.edge?1:2+rnd()*(e.L[0].len-4),e.v*.6);if(c)api.born++}};
 api.step=(dt,t)=>{if(!(dt>0))return;const n=max(1,Math.ceil(dt/.1));for(let i=0;i<n;i++)tick(dt/n,t);wait+=dt;if(wait>.4){wait=0;index();birth()}};
 return api}
