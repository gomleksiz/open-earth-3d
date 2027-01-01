// Photo fronts for the drawn buildings: 17 repeating pictures of real walls with their windows, and 5 wall surfaces (tx/fronts.webp),
// with the glass in a second picture (tx/glass.webp), and 2 drawn here by code: a dark blue glass tower (22) with white floor bands on its other two sides (23). Sources, all CC0 or public domain: see LICENSE.md. Made by pipeline/fronts.py.
const N=512,LAYERS=24,PICS=22,load=u=>new Promise((ok,no)=>{const i=new Image;i.onload=()=>ok(i);i.onerror=no;i.src=new URL(u,import.meta.url)});let P;
// the blue tower, 16 panes by 8 floors, no photo used: every pane its own shade, thin light floor lines, thin bars, a stronger bar every 4 panes
const blue=side=>{const D=new Uint8Array(N*N*4),W=32,F=64,h=(a,b)=>{const v=Math.sin(a*127.1+b*311.7+side*74.7)*43758.5453;return v-Math.floor(v)};
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=Math.floor(x/W),j=Math.floor(y/F),u=x%W,v=y%F,t=.8+.3*h(i,j)+.12*h(Math.floor(i/4),j+40),o=(y*N+x)*4;let c=[25*t,40*t,66*t],g=255;   // v runs down from the top of the floor
  if(v>40&&v<58)c=c.map(a=>a*.62);if(v>38&&v<41)c=c.map(a=>a*.5);if(h(i,j+90)>.8&&v>5&&v<5+30*h(i+9,j))c=[62*t,74*t,88*t];
  if(u<2){c=[74,86,102];g=0}if(i%4==0&&u<4){c=[118,128,140];g=0}if(v<4){c=[142,152,164];g=0}
  if(side&&v>=34){const k=v<37?1.08:v>60?.62:1;c=[196*k,201*k,206*k].map(a=>Math.min(255,a*(.96+.06*h(Math.floor(i/4),j))));if(x%128<2)c=c.map(a=>a*.8);g=0}
  D[o]=c[0];D[o+1]=c[1];D[o+2]=c[2];D[o+3]=g}return D};
export const fronts=T=>P??=(async()=>{try{const[a,b]=await Promise.all([load('tx/fronts.webp'),load('tx/glass.webp')]),c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d',{willReadFrequently:true}),D=new Uint8Array(N*N*4*LAYERS),h=b.width;
 for(let l=0;l<PICS;l++){x.drawImage(b,0,l*h,h,h,0,0,N,N);const m=x.getImageData(0,0,N,N).data.slice();x.drawImage(a,0,l*N,N,N,0,0,N,N);const p=x.getImageData(0,0,N,N).data;for(let i=0;i<p.length;i+=4)p[i+3]=m[i];D.set(p,l*N*N*4)}for(const k of[0,1])D.set(blue(k),(PICS+k)*N*N*4);
 const t=new T.DataArrayTexture(D,N,N,LAYERS);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=8;t.needsUpdate=true;return t}catch(e){console.warn('wall pictures',e);return null}})();
// per picture: windows across, floors, metres per window
export const FRONT=`uniform highp sampler2DArray facs;uniform float ft;flat varying mat3 vA;
const vec3 FT[19]=vec3[19](vec3(6.,6.,2.9),vec3(6.,6.,2.9),vec3(6.,6.,2.9),vec3(16.,12.,1.7),vec3(12.,12.,2.6),vec3(8.,8.,3.2),vec3(8.,12.,3.4),vec3(12.,12.,2.6),vec3(14.,8.,1.5),vec3(16.,10.,1.6),vec3(7.,3.,2.8),vec3(4.,2.,2.4),vec3(2.,2.,3.4),vec3(3.,2.,3.0),vec3(3.,2.,3.6),vec3(4.,1.,2.3),vec3(2.,2.,3.4),vec3(16.,8.,1.5),vec3(16.,8.,1.5));
vec3 mirror(vec3 p,vec3 VP){vec3 X=dFdx(p),Y=dFdy(p),N=normalize(cross(X,Y)),V=normalize(VP);mat3 A=transpose(vA);V=normalize(A*V);if(dot(N,V)<0.)N=-N;vec3 R=reflect(-V,N);float a=atan(R.y,R.x)*7.,h=.06+.2*h1(vec2(floor(a),3.)),f=.12+.75*pow(1.-max(dot(N,V),0.),3.);
 vec3 s=mix(vec3(.62,.70,.76),vec3(.20,.38,.62),smoothstep(0.,.7,R.z));s=mix(vec3(.16,.17,.18),s,smoothstep(h-.02,h+.02,R.z));return s*f*1.5;}\n`;
const arr=a=>`float[${a.length}](${a.map(v=>v+'.').join()})[int(cq*${a.length}.)]`;
// which picture a building gets, from its height, its country and its own number
export const CHOOSE=(L,look)=>{const eu=/^(euro|east|lux|med|france|north)/.test(look||''),brick=L.ws==5,low=brick?[10,12,14,12]:eu?[11,13,15,16,13,16]:L.ws==1?[16]:L.ws==0?[12,0]:null,mid=brick?[10,0,2,1,14,10]:eu?[11,13,15,14,16,13]:L.ws==2||L.ws==3?null:[0,1,2,6,8,16],hi=[3,4,5,7,8,9,6,1,9,5],lim=eu||brick?6.5:9;
 return`if(ft>.5&&win>.5&&hu<1.){float cp=h1(vec2(hu*71.,5.5)),cq=min(h1(vec2(hu*43.,9.7)),.9999);if(WH>34.){if(cp<.85)pf=int(${arr(hi)});if(WH>70.&&h1(vec2(hu*29.,6.3))<.22){vec3 n=cross(dFdx(vW),dFdy(vW));pf=abs(n.x)>abs(n.y)?23:22;}}${mid?`else if(WH>15.){if(cp<.88)pf=int(${arr(mid)});}`:''}${low?`else if(WH>${lim.toFixed(1)}){if(cp<${eu||brick?'.85':'.55'})pf=int(${arr(low)});}`:''}}`};
// close up: real brick, plaster, concrete, boards or cut stone in the wall's own colour
export const GRAIN=L=>{const g={0:[20,1.8],1:[18,3],4:[21,4],5:[17,2.6]}[L.ws];return g?`if(ft>.5&&pf<0){float S=WH>17.?5.:${g[1].toFixed(1)};vec3 m=textureGrad(facs,vec3(vQ.x/S+hu*7.,-vQ.y/S,WH>17.?19.:${g[0]}.),gX/S*vec2(1,-1),gY/S*vec2(1,-1)).rgb/.2159;k=k0;wc*=mix(vec3(1.),m,.85);}`:''};
export const front=`if(pf>=0){bool bl=pf>21;vec3 t=FT[bl?pf-5:pf];float nb=max(1.,floor(WL/t.z+.4)),fh=WH/max(1.,floor(WH/(pf>9&&!bl?3.6:3.4)+.5));vec2 S=vec2(WL<t.z*.45?1./t.z:nb/WL,1./fh)/t.xy,p=vec2(WL<t.z*.45?(vQ.x-WL*.5)*S.x:vQ.x*S.x+floor(hu*37.)/t.x,vQ.y*S.y);
 vec4 q=textureGrad(facs,vec3(p.x,-p.y,float(pf)),gX*S*vec2(1,-1),gY*S*vec2(1,-1));vec3 tn=clamp(wc/max(.04,dot(wc,vec3(.3,.59,.11))),.6,1.5);float r=h1(floor(vec2(p.x*t.x+.001,p.y*t.y+.001))+floor(hu*99.));
 vec3 w=q.rgb*mix(vec3(1.),tn,bl?.06:pf>9?.55:.3)*(.86+.34*h1(vec2(hu*17.,2.2)));w=mix(w,q.rgb*(.95+.5*r)+mirror(vW,vViewPosition),q.a);diffuseColor.rgb=w*(.8+.2*smoothstep(0.,1.3,vQ.y));float on=step(pf==8||pf==9?.8:.68,r);lit=q.a*on*(.22+.6*fract(r*57.))*(.55+.45*fract(p.y*t.y))*smoothstep(.02,.1,dot(q.rgb,vec3(.33)));}`;
