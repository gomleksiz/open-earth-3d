// Live weather for the globe: NOAA GFS forecast (public domain), read straight from NOAA's open bucket. No key, no server.
const BASE='https://noaa-gfs-bdp-pds.s3.amazonaws.com';
// ---------- GRIB2 reader: regular lat/lon grid, simple or complex packing with spatial differencing
export function grib(buf){const d=new DataView(buf),b=new Uint8Array(buf);let p=16,nx,ny,la1,lo1,di,scan,D,n,bm=null,val;
 const s16=o=>{const v=d.getUint16(o);return v&0x8000?-(v&0x7fff):v},sN=(o,k)=>{let v=b[o]&127;for(let i=1;i<k;i++)v=v*256+b[o+i];return b[o]&128?-v:v};
 while(p<b.length-4){const L=d.getUint32(p),s=b[p+4];
  if(s==3){nx=d.getUint32(p+30);ny=d.getUint32(p+34);la1=sN(p+46,4)/1e6;lo1=sN(p+50,4)/1e6;di=d.getUint32(p+63)/1e6;scan=b[p+71]}
  else if(s==5){n=d.getUint32(p+5);D={t:d.getUint16(p+9),R:d.getFloat32(p+11),E:s16(p+15),D:s16(p+17),nb:b[p+19]};if(D.t==2||D.t==3)Object.assign(D,{miss:b[p+22],ng:d.getUint32(p+31),wr:b[p+35],wb:b[p+36],lr:d.getUint32(p+37),li:b[p+41],ll:d.getUint32(p+42),lb:b[p+46],od:D.t==3?b[p+47]:0,ob:D.t==3?b[p+48]:0})}
  else if(s==6){if(b[p+5]==0)bm=b.subarray(p+6,p+L)}
  else if(s==7)val=unpack(p+5,p+L);
  p+=L}
 function unpack(o,end){const out=new Float64Array(n),f=2**D.E,g=10**-D.D;let bit=o*8;const rd=k=>{let v=0;while(k>0){const a=bit&7,t=Math.min(k,8-a);v=v*2**t+((b[bit>>3]>>(8-a-t))&((1<<t)-1));bit+=t;k-=t}return v},pad=()=>bit=(bit+7)&~7;
  if(D.t==0){for(let i=0;i<n;i++)out[i]=(D.R+rd(D.nb)*f)*g;return out}
  if(D.t!=2&&D.t!=3)throw Error('weather packing '+D.t);
  const h=[];let mn=0;if(D.od){for(let i=0;i<D.od;i++){h.push(sN(o,D.ob));o+=D.ob}mn=sN(o,D.ob);o+=D.ob;bit=o*8}
  const R=[],W=[],Ln=[];for(let i=0;i<D.ng;i++)R.push(rd(D.nb));pad();for(let i=0;i<D.ng;i++)W.push(D.wr+rd(D.wb));pad();for(let i=0;i<D.ng;i++)Ln.push(D.lr+rd(D.lb)*D.li);pad();Ln[D.ng-1]=D.ll;
  const ok=new Uint8Array(n).fill(1);let k=0;for(let i=0;i<D.ng;i++){const w=W[i],m=D.miss?(w?2**w-1:2**D.nb-1):-1;for(let j=0;j<Ln[i];j++,k++){const v=w?rd(w):0;if(D.miss&&(w?v==m:R[i]==m)){ok[k]=0;out[k]=NaN}else out[k]=v+R[i]}}
  if(k!=n)throw Error('weather groups '+k+' of '+n);
  if(D.od){let a=0,c=0,q=0;for(let i=0;i<n;i++)if(ok[i]){if(q<D.od)out[i]=h[q];else out[i]+=mn+(D.od==1?c:2*c-a);a=c;c=out[i];q++}}
  for(let i=0;i<n;i++)out[i]=(D.R+out[i]*f)*g;return out}
 const v=new Float32Array(nx*ny);if(bm){let k=0;for(let i=0;i<v.length;i++)v[i]=bm[i>>3]>>(7-(i&7))&1?val[k++]:NaN}else v.set(val);
 if(la1<0&&scan&64||scan&0xb0&&!(scan&64))throw Error('weather grid order');return{nx,ny,la1,lo1,di,v}}
// ---------- find the newest forecast around this moment and fetch only the needed parts of it
const F={cloud:['TCDC','entire atmosphere'],rain:['PRATE','surface'],snow:['CSNOW','surface'],temp:['TMP','2 m above ground'],u:['UGRD','10 m above ground'],v:['VGRD','10 m above ground'],depth:['SNOD','surface']},H=36e5,two=n=>String(n).padStart(2,'0');
export async function forecast(now=Date.now(),res='0p50',get=fetch){let run=Math.floor((now-3*H)/(6*H))*6*H,err;
 for(let k=0;k<5;k++,run-=6*H){const h0=Math.floor((now-run)/(3*H))*3,t=new Date(run),hh=two(t.getUTCHours()),u=h=>`${BASE}/gfs.${t.getUTCFullYear()}${two(t.getUTCMonth()+1)}${two(t.getUTCDate())}/${hh}/atmos/gfs.t${hh}z.pgrb2.${res}.f${String(h).padStart(3,'0')}`;
  try{const ix=await Promise.all([h0+3,h0].map(async h=>{const r=await get(u(h)+'.idx');if(!r.ok)throw Error('not ready');return{h,l:(await r.text()).trim().split('\n').map(s=>s.split(':'))}}));
   const fr=await Promise.all(ix.reverse().map(async({h,l})=>{const o={};await Promise.all(Object.entries(F).map(async([n,[a,b]])=>{const i=l.findIndex(e=>e[3]==a&&e[4]==b&&e[5]==h+' hour fcst');if(i<0)throw Error('no '+a);const s=+l[i][1];let j=i;while(l[j]&&+l[j][1]==s)j++;const r=await get(u(h),{headers:{Range:`bytes=${s}-${l[j]?+l[j][1]-1:''}`}});if(r.status!=206)throw Error('no ranges');o[n]=grib(await r.arrayBuffer())}));return o}));
   return{run,t0:run+h0*H,t1:run+(h0+3)*H,fr}}catch(e){err=e;if(!/not ready|Failed to fetch|no /.test(e.message))throw e}}
 throw err}
// ---------- air quality: fine dust and smoke (PM2.5, micrograms per cubic metre) from NOAA's GEFS-Aerosols forecast
const AIR='https://noaa-gefs-pds.s3.amazonaws.com';
export async function airquality(now=Date.now(),get=fetch){let run=Math.floor((now-5*H)/(6*H))*6*H,err;
 for(let k=0;k<6;k++,run-=6*H){const h0=Math.floor((now-run)/(3*H))*3,t=new Date(run),hh=two(t.getUTCHours()),u=h=>`${AIR}/gefs.${t.getUTCFullYear()}${two(t.getUTCMonth()+1)}${two(t.getUTCDate())}/${hh}/chem/pgrb2ap25/gefs.chem.t${hh}z.a2d_0p25.f${String(h).padStart(3,'0')}.grib2`;
  try{const fr=await Promise.all([h0,h0+3].map(async h=>{const q=await get(u(h)+'.idx');if(!q.ok)throw Error('not ready');const l=(await q.text()).trim().split('\n').map(s=>s.split(':')),i=l.findIndex(e=>e[3]=='PMTF'&&e[4]=='surface'&&/Total aerosol/.test(e.join(':')));if(i<0)throw Error('no PMTF');const s=+l[i][1];let j=i;while(l[j]&&+l[j][1]==s)j++;const r=await get(u(h),{headers:{Range:`bytes=${s}-${l[j]?+l[j][1]-1:''}`}});if(r.status!=206)throw Error('no ranges');return{pm:grib(await r.arrayBuffer())}}));
   return{run,t0:run+h0*H,t1:run+(h0+3)*H,fr}}catch(e){err=e;if(!/not ready|Failed to fetch|no /.test(e.message))throw e}}
 throw err}
// the US air quality index for an amount of fine dust, with the 2024 limits
const AQ=[[0,0],[9,50],[35.4,100],[55.4,150],[125.4,200],[225.4,300],[325.4,500]],AW=['good','moderate','unhealthy for sensitive people','unhealthy','very unhealthy','hazardous'];
export const aqi=c=>{for(let i=1;i<AQ.length;i++)if(c<=AQ[i][0])return Math.round(AQ[i-1][1]+(AQ[i][1]-AQ[i-1][1])*(c-AQ[i-1][0])/(AQ[i][0]-AQ[i-1][0]));return 500};
export const airword=q=>AW[[50,100,150,200,300].filter(v=>q>v).length];
// ---------- drawing
export function weather({T,RE,LA,LO,enu,earth,NT,SN,S,here,wake,coarse,calm,$}){const on={clouds:false,temp:false,air:false,wind:false},ca=Math.cos(LA),sa=Math.sin(LA);let W=null,Q=null,qb=null,qe='',busy=null,shell=null,lines=null,lk=null,err='';
 const mixT=(w=W)=>w?T.MathUtils.clamp((Date.now()-w.t0)/(w.t1-w.t0),0,1):0;
 function at(n,la,lo,w=W){if(!w)return null;const m=mixT(w),f=w.fr.map(q=>{const g=q[n],x=((lo-g.lo1)%360+360)%360/g.di,y=(90-la)/g.di,i=Math.min(g.ny-2,Math.floor(y)),j=Math.floor(x)%g.nx,a=x-Math.floor(x),b=y-i,k=(j+1)%g.nx,V=g.v;return(V[i*g.nx+j]*(1-a)+V[i*g.nx+k]*a)*(1-b)+(V[(i+1)*g.nx+j]*(1-a)+V[(i+1)*g.nx+k]*a)*b});return f[0]*(1-m)+f[1]*m}
 const toTex=q=>{const g=q.cloud,n=g.nx*g.ny,a=new Uint8Array(n*4),c=v=>Math.max(0,Math.min(255,Math.round(v)))||0;for(let i=0;i<n;i++){a[i*4]=c(q.cloud.v[i]*2.55);a[i*4+1]=c(Math.sqrt(Math.max(0,q.rain.v[i]*3600)/30)*255);a[i*4+2]=c((q.temp.v[i]-273.15+60)/120*255);a[i*4+3]=c(q.snow.v[i]*255)}
  const t=new T.DataTexture(a,g.nx,g.ny,T.RGBAFormat);t.wrapS=T.RepeatWrapping;t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;return t};
 const pmTex=g=>{const n=g.nx*g.ny,a=new Uint8Array(n*4);for(let i=0;i<n;i++)a[i*4]=Math.max(0,Math.min(255,Math.round(aqi(g.v[i]||0)/2)));const t=new T.DataTexture(a,g.nx,g.ny,T.RGBAFormat);t.wrapS=T.RepeatWrapping;t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;return t};
 const U={qa:{value:null},qb:{value:null},qm:{value:0},M:{value:new T.Vector2(1440,721)},sq:{value:0},a:{value:null},b:{value:null},m:{value:0},N:{value:new T.Vector2(720,361)},sc:{value:0},st:{value:0},sn:SN,nt:NT};
 function build(){const n=90,m=180,p=[],nn=[],ix=[];for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){const v=enu(Math.PI/2-i/n*Math.PI,j/m*2*Math.PI)[2],r=RE*1.0012;p.push(v.x*r,v.y*r,v.z*r-RE);nn.push(v.x,v.y,v.z);if(i<n&&j<m){const a=i*(m+1)+j,b=a+m+1;ix.push(a,b,a+1,a+1,b,b+1)}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(nn,3));g.setIndex(ix);
  shell=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:U,vertexShader:'varying vec3 n;varying float r;void main(){n=normal;vec4 p=modelViewMatrix*vec4(position,1.);r=dot(normalize(normalMatrix*normal),normalize(-p.xyz));gl_Position=projectionMatrix*p;}',
  fragmentShader:`uniform sampler2D a,b,qa,qb;uniform float m,sc,st,nt,sq,qm;uniform vec2 N,M;uniform vec3 sn;varying vec3 n;varying float r;
  float h(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float fb(vec3 p){return ns(p)*.5+ns(p*2.1+3.)*.27+ns(p*4.3+7.)*.15+ns(p*8.9+1.)*.08;}
  vec4 one(sampler2D t,vec2 w){vec2 q=w*N-.5,f=fract(q);q=floor(q)+f*f*(3.-2.*f)+.5;return mix(texture2D(t,q/N),texture2D(t,w),.4);}
  vec3 heat(float c){vec3 k=vec3(.42,.2,.62);k=mix(k,vec3(.17,.3,.8),smoothstep(-40.,-20.,c));k=mix(k,vec3(.25,.7,.92),smoothstep(-20.,-2.,c));k=mix(k,vec3(.35,.78,.5),smoothstep(-2.,10.,c));k=mix(k,vec3(.96,.86,.32),smoothstep(10.,21.,c));k=mix(k,vec3(.95,.5,.16),smoothstep(21.,30.,c));return mix(k,vec3(.78,.12,.14),smoothstep(30.,40.,c));}
  vec3 bad(float q){vec3 k=mix(vec3(.25,.68,.35),vec3(.94,.83,.24),smoothstep(30.,75.,q));k=mix(k,vec3(.94,.57,.22),smoothstep(85.,125.,q));k=mix(k,vec3(.87,.22,.2),smoothstep(135.,175.,q));k=mix(k,vec3(.56,.29,.62),smoothstep(185.,250.,q));return mix(k,vec3(.42,.08,.16),smoothstep(270.,380.,q));}
  void main(){vec3 e=normalize(n);float s=${ca.toFixed(7)}*e.y+${sa.toFixed(7)}*e.z,q=${ca.toFixed(7)}*e.z-${sa.toFixed(7)}*e.y;vec2 w=vec2((atan(e.x,q)+${LO.toFixed(7)})/6.2831853*N.x+.5,(90.-degrees(asin(clamp(s,-1.,1.))))/180.*(N.y-1.)+.5)/N;
  vec4 v=mix(one(a,w),one(b,w),m);vec4 c=vec4(0.);
  if(sq>0.){vec2 z=vec2((w.x*N.x-.5)/N.x*M.x+.5,(w.y*N.y-.5)/(N.y-1.)*(M.y-1.)+.5)/M;float q=mix(texture2D(qa,z).r,texture2D(qb,z).r,qm)*510.;c=vec4(bad(q),mix(.3,.72,smoothstep(20.,110.,q))*sq);}
  if(st>0.)c=vec4(heat(v.b*120.-60.),.62*st);
  if(sc>0.){float x=fb(e*22.),y=fb(e*70.+x*2.),cl=smoothstep(.18,.95,v.r+(x-.5)*.55+(y-.5)*.4)*smoothstep(.04,.3,v.r),k=cl*.88*sc;vec3 col=mix(vec3(1.),vec3(.72,.76,.82),smoothstep(.75,1.,v.r)*y);
   float mm=v.g*v.g*30.,rk=smoothstep(.12,.45,mm*(.75+.5*y));vec3 rc=mix(vec3(.25,.62,.95),vec3(.15,.75,.35),smoothstep(.8,2.5,mm));rc=mix(rc,vec3(.98,.85,.2),smoothstep(2.5,6.,mm));rc=mix(rc,vec3(.92,.25,.18),smoothstep(6.,14.,mm));rc=mix(rc,vec3(.86,.6,.98),smoothstep(.4,.6,v.a));
   float ng=nt*(1.-smoothstep(-.16,.1,dot(e,sn)));col*=1.-.86*ng;rc*=1.-.35*ng;float al=k+c.a*(1.-k);c=vec4(mix(c.rgb*c.a*(1.-k)+col*k,vec3(0.),0.)/max(al,.001),al);float ra=rk*.8;float a2=ra+c.a*(1.-ra);c=vec4((rc*ra+c.rgb*c.a*(1.-ra))/max(a2,.001),a2);}
  c.a*=smoothstep(0.,.12,r);gl_FragColor=c;}`}));shell.renderOrder=5;shell.frustumCulled=false;earth.add(shell)}
 // wind: each line follows the wind through the forecast; a bright dash runs along it
 const LU={t:{value:0},o:{value:1}};
 function flow(){const[la,lo]=here(),rad=Math.min(88,Math.max(1.2,S.d/RE*57.3*.55)),k={la,lo,rad};if(lk&&Math.hypot(la-lk.la,((lo-lk.lo+540)%360-180)*Math.cos(la*Math.PI/180))<lk.rad*.3&&rad<lk.rad*1.5&&rad>lk.rad*.6)return;lk=k;
  const N=coarse?900:2600,K=16,p=[],q=[];const c=enu(la*Math.PI/180,lo*Math.PI/180-LO),v=new T.Vector3;let rs=9;const R=()=>(rs=rs*16807%2147483647)/2147483647,step=rad*.0045;
  for(let i=0;i<N;i++){const an=R()*6.2832,di=rad>60?Math.acos(1-R()*(1-Math.cos(rad*Math.PI/180))):Math.sqrt(R())*rad*Math.PI/180;v.copy(c[2]).multiplyScalar(Math.cos(di)).addScaledVector(c[0],Math.sin(di)*Math.cos(an)).addScaledVector(c[1],Math.sin(di)*Math.sin(an));
   let a=Math.asin(T.MathUtils.clamp(ca*v.y+sa*v.z,-1,1))*57.29578,o=(Math.atan2(v.x,ca*v.z-sa*v.y)+LO)*57.29578;if(Math.abs(a)>86)continue;const ph=R();let pr=null;
   for(let j=0;j<=K;j++){const u=at('u',a,o),w=at('v',a,o),e=enu(a*Math.PI/180,o*Math.PI/180-LO)[2],P=[e.x*RE*1.0016,e.y*RE*1.0016,e.z*RE*1.0016-RE],sp=Math.hypot(u,w);if(pr){p.push(...pr.P,...P);q.push((j-1)/K,ph,pr.sp,j/K,ph,sp)}pr={P,sp};a+=w*step/6;o+=u*step/6/Math.max(.1,Math.cos(a*Math.PI/180));if(Math.abs(a)>88)break}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('w',new T.Float32BufferAttribute(q,3));
  if(!lines){lines=new T.LineSegments(g,new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,uniforms:LU,vertexShader:'attribute vec3 w;varying vec3 z;varying float r;void main(){z=w;vec4 p=modelViewMatrix*vec4(position,1.);r=dot(normalize(normalMatrix*(position+vec3(0.,0.,6371000.))),normalize(-p.xyz));gl_Position=projectionMatrix*p;}',
   fragmentShader:'uniform float t,o;varying vec3 z;varying float r;void main(){float k=fract(z.x*.7-t*(.12+z.z*.012)+z.y),e=smoothstep(.35,1.,k)*smoothstep(0.,.15,z.x)*smoothstep(1.,.85,z.x);vec3 c=mix(vec3(.75,.9,1.),vec3(1.,.85,.3),smoothstep(7.,16.,z.z));c=mix(c,vec3(1.,.35,.25),smoothstep(17.,28.,z.z));gl_FragColor=vec4(c,(.12+e)*o*smoothstep(.02,.2,r));}'}));lines.renderOrder=6;lines.frustumCulled=false;earth.add(lines)}else{lines.geometry.dispose();lines.geometry=g}}
 async function load(){if(busy)return busy;err='';return busy=(async()=>{try{say();const w=await forecast(Date.now(),coarse?'1p00':'0p50');for(const k of'ab')U[k].value?.dispose();W=w;U.a.value=toTex(w.fr[0]);U.b.value=toTex(w.fr[1]);U.N.value.set(w.fr[0].cloud.nx,w.fr[0].cloud.ny);if(!shell)build();lk=null}catch(e){err='Could not load the weather. Check your connection and try again.';console.warn('weather',e.message)}busy=null;said='';say();wake()})()}
 function loadAir(){if(qb)return qb;qe='';said='';return qb=(async()=>{try{const w=await airquality();for(const k of['qa','qb'])U[k].value?.dispose();Q=w;U.qa.value=pmTex(w.fr[0].pm);U.qb.value=pmTex(w.fr[1].pm);U.M.value.set(w.fr[0].pm.nx,w.fr[0].pm.ny);if(!shell)build()}catch(e){qe='Could not load the air quality. Try again in a moment.';console.warn('air',e.message)}qb=null;said='';say();wake()})()}
 let extra=false;const any=()=>extra||on.clouds||on.temp||on.wind||on.air||!$('wx').hidden;
 // words for the place in the middle of the view
 const sky=(c,r,s)=>{const mm=r*3600;if(mm>.1)return(mm<1?'light ':mm>6?'heavy ':'')+(s>.5?'snow':'rain');return c<20?'clear sky':c<60?'some clouds':c<88?'mostly cloudy':'cloudy'};
 let said='';function say(){const el=$('wxsay');if(!W){el.textContent=err||(busy?'Loading the forecast':'');return}const[la,lo]=here(),k=[la.toFixed(1),lo.toFixed(1),Math.floor(Date.now()/6e4),on.air,!!Q,!!qb,qe].join();if(k==said)return;said=k;const t=at('temp',la,lo)-273.15,u=at('u',la,lo),v=at('v',la,lo),w=Math.hypot(u,v)*3.6,dir=['north','north-east','east','south-east','south','south-west','west','north-west'][Math.round(((Math.atan2(-u,-v)*57.29578)+360)%360/45)%8];
  const L=[`Middle of the view: ${Math.round(t)} °C (${Math.round(t*1.8+32)} °F), ${sky(at('cloud',la,lo),at('rain',la,lo),at('snow',la,lo))}, wind ${Math.round(w)} km/h from the ${dir}.`,`NOAA forecast for ${new Date().toLocaleString([],{weekday:'short',hour:'2-digit',minute:'2-digit'})}, made ${Math.round((Date.now()-W.run)/36e5)} hours ago.`];if(on.air){if(Q){const c=at('pm',la,lo,Q),q=aqi(c);L.splice(1,0,`Air: ${airword(q)}, index ${q} of 500 (fine dust and smoke ${c<10?c.toFixed(1):Math.round(c)} µg/m³). A computer forecast, not a street sensor.`)}else L.splice(1,0,qe||'Loading the air quality')}el.replaceChildren(...L.map(x=>{const d=document.createElement('div');d.textContent=x;return d}))}
 for(const k in on){const i=$('wx-'+k);i.onchange=async()=>{on[k]=i.checked;const o={air:'temp',temp:'air'}[k];if(o&&on[k]&&on[o])$('wx-'+o).click();if(k=='air'&&on.air&&on.clouds)$('wx-clouds').click();said='';if(k=='air'&&on.air&&!Q)loadAir();if(on[k]&&!W)await load();wake()}}
 setInterval(()=>{if(document.hidden||!any()||!W)return;if(Date.now()>W.t1||Date.now()-W.run>10*H&&Date.now()-(W.chk||0)>H){W.chk=Date.now();load()}if(on.air&&Q&&(Date.now()>Q.t1||Date.now()-Q.run>14*H&&Date.now()-(Q.chk||0)>H)){Q.chk=Date.now();loadAir()}wake()},6e4);
 return{on,at,load,keep(v){extra=v},get fail(){return err},get data(){return W},get air(){return Q},open(){const first=!W;if(first)load();said='';say();wake()},
  frame(t,flat){const vis=!!W&&S.d>6e4&&!flat;if(shell){const f=T.MathUtils.smoothstep(S.d,2e5,3e6);U.sc.value=on.clouds||extra&&S.d>2.6e6?.45+.55*f:0;U.st.value=on.temp?1:0;U.m.value=mixT();U.sq.value=on.air&&Q?1:0;U.qm.value=mixT(Q);shell.visible=vis&&(on.clouds||extra&&S.d>2.6e6||on.temp||on.air&&!!Q)}
   const w=vis&&on.wind;if(w)flow();if(lines)lines.visible=w;if(!$('wx').hidden)say();if(w&&!calm){LU.t.value=t/1000%1e4;return true}LU.t.value=1;return false}}}
