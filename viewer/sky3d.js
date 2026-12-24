// 3D weather: clouds, rain and snow drawn where the NOAA forecast has them, and what they do to the town below.
// weather.js reads the forecast; this file only draws it.
const R0=14000;
export function sky3d({T,RE,wx,earth,scene,S,cam,vec,coarse,calm,wake,lift}){
 const api={on:false,force:'',now:null},U={t:{value:0},drift:{value:new T.Vector2},wrap:{value:0},o:{value:1},day:{value:1},eye:{value:new T.Vector3},sun:{value:1}};
 // ---------- clouds: soft puffs that always face the viewer
 const sheet=n=>{const g=new T.InstancedBufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute([-.5,-.5,0,.5,-.5,0,.5,.5,0,-.5,.5,0],3));g.setIndex([0,1,2,0,2,3]);g.setAttribute('at',new T.InstancedBufferAttribute(new Float32Array(n*3),3));g.setAttribute('k',new T.InstancedBufferAttribute(new Float32Array(n*4),4));g.instanceCount=0;return g};
 // k: width, height, darkness, kind (0 or 1 a puff, 2 rain below it, 3 snow below it)
 const mat=()=>new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:U,vertexShader:`attribute vec3 at;attribute vec4 k;uniform vec2 drift;uniform float wrap;uniform vec3 eye;varying vec2 u;varying vec4 q;varying float a;void main(){u=position.xy+.5;q=k;vec3 c=at;a=1.;
  if(wrap>0.){c.xy=mod(c.xy-eye.xy+drift+wrap,2.*wrap)-wrap;a=1.-smoothstep(wrap*.7,wrap*.98,length(c.xy));c.xy+=eye.xy;c.z-=dot(c.xy,c.xy)/2./6371000.;}
  vec4 m=modelViewMatrix*vec4(c,1.);if(k.w>1.5){vec3 up=normalize(normalMatrix*(wrap>0.?vec3(0.,0.,1.):normalize(at+vec3(0.,0.,6371000.))));vec3 sd=normalize(cross(up,-m.xyz));m.xyz+=sd*position.x*k.x+up*(position.y-.5)*k.y;}else m.xy+=position.xy*k.xy;
  if(wrap>0.)a*=smoothstep(250.,1300.,-m.z);gl_Position=projectionMatrix*m;}`,
  fragmentShader:`uniform float t,o,day;varying vec2 u;varying vec4 q;varying float a;float h(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*43758.5);}
  float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float fb(vec2 p){return ns(p)*.5+ns(p*2.1+5.)*.28+ns(p*4.4+9.)*.15+ns(p*9.+2.)*.07;}
  void main(){if(q.w<1.5){vec2 p=(u-.5)*2.;p.y*=p.y<0.?1.35:1.;float n=fb(u*vec2(3.2,2.4)+q.w*37.),d=length(p),al=smoothstep(.02,.62,1.-d+(n-.55)*1.15)*smoothstep(1.,.72,d)*.86*a*o;if(al<.004)discard;float li=clamp(.62+.34*p.y+(n-.5)*.9,0.,1.);
   gl_FragColor=vec4(mix(mix(vec3(.66,.71,.79),vec3(1.),li),mix(vec3(.3,.34,.4),vec3(.66,.7,.75),li),q.z)*day,al);}
  else{float e=smoothstep(0.,.22,u.x)*smoothstep(1.,.78,u.x)*smoothstep(0.,.1,u.y)*smoothstep(1.,.7,u.y),f=0.;vec3 col;
   if(q.w<2.5){vec2 p=vec2(u.x*42.,u.y*3.+t*2.2);float n=h(vec2(floor(p.x),1.));p.y+=n*9.;f=.16+.5*smoothstep(.55,1.,fract(p.y))*step(.35,n);col=vec3(.5,.62,.76);}
   else{f=.14;for(int i=0;i<2;i++){float s=22.+float(i)*13.;vec2 p=vec2(u.x*s+sin(t*.5+u.y*9.)*.25,u.y*s*1.2+t*(1.3+float(i)*.4));vec2 g=floor(p);vec2 d=fract(p)-vec2(.25+.5*h(g),.25+.5*h(g+7.));f+=.75*smoothstep(.2,.06,length(d))*step(.35,h(g+3.));}col=vec3(.95,.97,1.);}
   f=mix(f,q.w<2.5?.3:.34,smoothstep(.25,.8,fwidth(u.x)*42.));gl_FragColor=vec4(col*day,e*f*q.z*a*o);}
    }`});
 let near=null,far=null,drops=null,flakes=null;const P={T:{value:0},V:{value:new T.Vector3},B:{value:45},C:{value:new T.Vector3},n:{value:0},px:{value:900},o:{value:1}};
 function make(){near=new T.Mesh(sheet(coarse?160:330),mat());near.material.uniforms={...U,wrap:{value:R0}};far=new T.Mesh(sheet(coarse?1800:3600),mat());far.material.uniforms={...U,o:{value:.8}};for(const m of[near,far]){m.frustumCulled=false;m.renderOrder=8}scene.add(near);earth.add(far);
  // ---------- rain and snow around the viewer: a box of drops that moves along, endless in every direction
  const N=coarse?2600:9000,p=new Float32Array(N*6),e=new Float32Array(N*4),fp=new Float32Array(N*3),fe=new Float32Array(N*2);for(let i=0;i<N;i++){const v=[Math.random(),Math.random(),Math.random()],w=Math.random(),far_=i%5>1?1:0;p.set([...v,...v],i*6);e.set([w,far_,w,far_+10],i*4);fp.set(v,i*3);fe.set([w,far_],i*2)}
  const place=`uniform vec3 V,C;uniform float T,B,n;vec3 put(vec3 p,float w,float fr,float wob){float b=B*(fr>.5?4.:1.);vec3 q=p*b+V*T*(.8+.4*w)+vec3(sin(T*1.7+w*40.),cos(T*1.3+w*50.),0.)*wob;return mod(q-C+b*.5,b)-b*.5+C;}\n`;
  const g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('e',new T.BufferAttribute(e,2));
  drops=new T.LineSegments(g,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:P,vertexShader:place+`attribute vec2 e;varying float a;void main(){float end=step(5.,e.y),fr=e.y-end*10.;vec3 q=put(position,e.x,fr,0.);q+=normalize(V)*end*(fr>.5?2.6:.75);vec4 m=modelViewMatrix*vec4(q,1.);a=step(fract(e.x*7.31),n)*(.25+.45*end)*(1.-smoothstep(.3,.5,length(q-C)/(B*(fr>.5?4.:1.))));gl_Position=a>0.?projectionMatrix*m:vec4(2.,2.,2.,1.);}`,fragmentShader:'uniform float o;varying float a;void main(){gl_FragColor=vec4(.8,.87,.95,a*o);}'}));
  const f=new T.BufferGeometry;f.setAttribute('position',new T.BufferAttribute(fp,3));f.setAttribute('e',new T.BufferAttribute(fe,2));
  flakes=new T.Points(f,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:P,vertexShader:place+`uniform float px;attribute vec2 e;varying float a;void main(){vec3 q=put(position,e.x,e.y,1.1);vec4 m=modelViewMatrix*vec4(q,1.);a=step(fract(e.x*7.31),n)*(1.-smoothstep(.32,.5,length(q-C)/(B*(e.y>.5?4.:1.))));gl_PointSize=clamp((.045+.04*e.x)*(e.y>.5?2.6:1.)*px/-m.z,1.6,11.);gl_Position=a>0.?projectionMatrix*m:vec4(2.,2.,2.,1.);}`,fragmentShader:'uniform float o;varying float a;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(.97,.98,1.,a*o*.95*smoothstep(.5,.2,d));}'}));
  for(const m of[drops,flakes]){m.frustumCulled=false;m.renderOrder=9;scene.add(m)}}
 // ---------- the weather at one place, real or pretended
 const PRE={rain:{cloud:96,mm:5,snow:0,c:9,u:4,v:1.5,depth:0},snow:{cloud:98,mm:2.2,snow:1,c:-4,u:2,v:-1,depth:.15},storm:{cloud:100,mm:14,snow:0,c:14,u:10,v:4,depth:0}};
 const real=(la,lo)=>{const g=n=>wx.at(n,la,lo)||0;return{cloud:g('cloud'),mm:g('rain')*3600,snow:g('snow')>.5?1:0,c:g('temp')-273.15,u:g('u'),v:g('v'),depth:g('depth')}};
 api.at=(la,lo)=>PRE[api.force]||(wx.data?real(la,lo):null);
 api.falls=w=>w&&w.mm>.1?w.snow?'snow':'rain':'';
 const rnd=(a,b,c)=>{const x=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return x-Math.floor(x)};
 let nk='';function nearClouds(w,z){const k=[Math.round(w.cloud/8),Math.round(Math.min(w.mm,9)*2),z>>6].join();if(k==nk)return;nk=k;const g=near.geometry,A=g.attributes.at,K=g.attributes.k,n=A.count;let i=0;const dark=Math.min(1,w.mm*.18+Math.max(0,w.cloud-75)/60),cells=Math.round((n/6)*Math.min(1,w.cloud/85));
  for(let c=0;c<cells;c++){const x=(rnd(c,1,2)*2-1)*R0,y=(rnd(c,3,4)*2-1)*R0,s=1300+rnd(c,5,6)*1500,h=z+950+rnd(c,7,8)*500;for(let j=0;j<6&&i<n;j++,i++){const a=j*1.05+c,q=j?s*.42:0;A.setXYZ(i,x+Math.cos(a)*q,y+Math.sin(a)*q,h+(j?rnd(c,j,9)*s*.12:s*.14));K.setXYZW(i,s*(1.+rnd(c,j,1)*.6),s*(.6+rnd(c,j,2)*.25),dark,rnd(c,j,3))}}
  g.instanceCount=i;A.needsUpdate=K.needsUpdate=true}
 let fk='';function farClouds(la,lo,box){const rad=Math.min(16,Math.max(.7,S.d/RE*57.3*.62)),st=2**Math.round(Math.log2(rad/(coarse?7:11))),kl=Math.max(.2,Math.cos(la*Math.PI/180)),so=st/kl>st*1.5?st*2**Math.round(Math.log2(1/kl)):st,k=[st,Math.round(la/st/2),Math.round(lo/so/2),wx.data?.t0,Math.floor(Date.now()/6e5),api.force,box?.id,box?.h?lift(box,la,lo)>0:0].join();if(k==fk)return;fk=k;
  const g=far.geometry,A=g.attributes.at,K=g.attributes.k,max=A.count,m=111e3*st,La=Math.round(la/st/2)*2,Lo=Math.round(lo/so/2)*2,ni=Math.ceil(rad/st)+1,nj=Math.ceil(rad/kl/so)+1;let i=0;const put=(v,h,a,b,c,d)=>{if(i>=max)return;A.setXYZ(i,v.x*(RE+h),v.y*(RE+h),v.z*(RE+h)-RE);K.setXYZW(i,a,b,c,d);i++};
  for(let p=-ni;p<=ni;p++)for(let q=-nj;q<=nj;q++){if(Math.hypot(p/ni,q/nj)>1)continue;const I=La+p,J=Lo+q,a=(I+rnd(I,J,1)*.8-.4)*st,o=(J+rnd(I,J,2)*.8-.4)*so;if(Math.abs(a)>85)continue;const w=api.at(a,((o+540)%360+360)%360-180);if(!w||w.cloud<18||rnd(I,J,3)*105>w.cloud+12)continue;
   const s=m*(.75+.55*w.cloud/100),dark=Math.min(1,w.mm*.28+Math.max(0,w.cloud-85)/45),base=Math.max(lift(box,a,o),0)+Math.max(m*.42,2500),v=vec(a,o)[2],h=base+m*.1*rnd(I,J,4);
   if(w.mm>.1)put(v,h,s*.8,h-Math.max(0,lift(box,a,o)),Math.min(1,.4+w.mm*.15),w.snow?3:2);
   for(let e=0;e<3;e++)put(vec(a+(e?(rnd(I,J,e+5)-.5)*st*.7:0),o+(e?(rnd(I,J,e+8)-.5)*so*.7:0))[2],h+(e?0:m*.12),s*(e?1.15:1.7),s*(e?.62:.85),dark,rnd(I,J,e+11))}
  g.instanceCount=i;A.needsUpdate=K.needsUpdate=true}
 let lt=0,wet=0;
 // each frame. here: [latitude, longitude] in the middle; mode 'town' (or street view), 'land' or '' ; gives back true while something moves
 api.frame=(t,[la,lo],mode,z,box,night)=>{const dt=Math.min(.2,Math.max(0,(t-lt)/1000));lt=t;const w=api.now=api.on?api.at(la,lo):null;if(!w||!mode){for(const m of[near,far,drops,flakes])if(m)m.visible=false;return false}if(!near)make();
  if(!calm){U.t.value=(U.t.value+dt)%1e4;P.T.value=(P.T.value+dt)%600}U.day.value=1-.7*(night||0);const f=api.falls(w),T_=mode=='town';
  near.visible=T_&&w.cloud>10&&S.d<9e3;far.visible=mode=='land'&&S.d<2.6e6;U.o.value=1;
  if(near.visible){U.drift.value.x=(U.drift.value.x+w.u*dt*3)%(2*R0);U.drift.value.y=(U.drift.value.y+w.v*dt*3)%(2*R0);U.eye.value.copy(cam.position);nearClouds(w,z);near.material.uniforms.o.value=1}
  if(far.visible)farClouds(la,lo,box);
  drops.visible=T_&&f=='rain'&&S.d<6e3;flakes.visible=T_&&f=='snow'&&S.d<6e3;if(drops.visible||flakes.visible){P.C.value.copy(cam.position);P.B.value=S.d<40?26:Math.max(45,S.d*.09);const q=P.B.value/45,sp=Math.max(1,q);P.V.value.set(w.u*.8,w.v*.8,f=='rain'?-11:-1.5).multiplyScalar(sp);P.n.value=Math.min(1,.3+w.mm*(f=='rain'?.14:.35));P.px.value=innerHeight/2/Math.tan(cam.fov*Math.PI/360)*Math.max(1,q)*devicePixelRatio;P.o.value=1-.5*(night||0)}
  return!calm&&(near.visible||far.visible||drops.visible||flakes.visible)};
 api.grey=()=>{const w=api.now;return w?Math.min(1,Math.max(0,(w.cloud-35)/65)*.75+Math.min(.25,w.mm*.08)):0};
 api.words=w=>{if(!w)return'Loading the forecast…';const f=api.falls(w),how=w.mm<1?'light ':w.mm>6?'heavy ':'';return(f?`${how}${f} is falling`:w.cloud<20?'clear sky':w.cloud<60?'some clouds':'cloudy')+`, ${Math.round(w.c)} °C`+(w.depth>.02?`, ${Math.round(w.depth*100)} cm of snow on the ground`:'')};
 return api}
