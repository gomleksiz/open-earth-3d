// Snow: white mountains everywhere (an estimate from height, latitude and season), and white towns on a snowy day.
// The snow line in metres by latitude: the yearly middle, and how far it moves between summer and winter.
const MID=[[0,4800],[15,5100],[30,4700],[40,3400],[50,2200],[60,1100],[70,500],[80,100],[90,0]],SWING=[[0,0],[15,100],[30,900],[40,1200],[50,1100],[60,700],[70,400],[90,300]];
const pick=(A,x)=>{let i=1;while(i<A.length-1&&A[i][0]<x)i++;const[a,b]=A[i-1],[c,d]=A[i];return b+(d-b)*Math.min(1,Math.max(0,(x-a)/(c-a)))};
export const snowline=(la,ms=Date.now())=>{const d=(ms-Date.UTC(new Date(ms).getUTCFullYear(),0,1))/864e5,cold=Math.cos((d-32)/365.25*6.28318)*(la<0?-1:1),a=Math.abs(la);return Math.max(600,pick(MID,a)-pick(SWING,a)*cold)};   // lowest around the start of February in the north
export function snow({T,wake,base}){const U={son:{value:0},sln:{value:null},shg:{value:null}},V={sM:{value:0},sL:{value:9e3},sF:{value:0},sR:{value:0}};let busy=0;
 function table(){const a=new Uint8Array(181*4);for(let i=0;i<181;i++)a[i*4]=Math.round(snowline(i-90)/6000*255);const t=new T.DataTexture(a,181,1,T.RGBAFormat);t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;U.sln.value=t}
 // the globe's and the country maps' part: hm is the height of a map's own points, the globe reads heights.png
 const GLSL=`uniform sampler2D sln,shg;uniform float son;varying float hv;float sh1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float sn1(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sh1(i),sh1(i+vec2(1,0)),f.x),mix(sh1(i+vec2(0,1)),sh1(i+vec2(1,1)),f.x),f.y);}
 vec3 snowy(vec3 c,vec2 w){float h=hv>-9000.?hv:texture2D(shg,w).r*7140.+300.,L=texture2D(sln,vec2((w.y*180.+.5)/181.,.5)).r*6000.;vec2 q=vec2(w.x*2.,w.y);float n=sn1(q*4500.)*.6+sn1(q*14000.)*.4,k=smoothstep(-200.,500.,h-L+(n-.5)*700.)*son,l=dot(c,vec3(.3,.55,.15));return mix(c,vec3(.8,.86,.94)*(.62+.9*sqrt(l)),k*.92);}`;
 function set(on){U.son.value=0;if(!on)return wake();if(!U.sln.value)table();if(U.shg.value){U.son.value=1;return wake()}if(busy)return;busy=1;new T.TextureLoader().load(new URL('heights.png',base).href,t=>{t.wrapS=T.RepeatWrapping;t.colorSpace=T.NoColorSpace;t.anisotropy=4;U.shg.value=t;busy=0;U.son.value=api.on?1:0;wake()},undefined,()=>{busy=0;console.warn('snow heights')})}
 // a town's part: every surface that looks up turns white, trees all over. Materials are changed the first time snow is needed.
 const done=new WeakSet;function coat(o,tree){for(const m of[].concat(o.material)){if(!m||done.has(m)||!(m.isMeshLambertMaterial||m.isMeshStandardMaterial||m.isMeshPhongMaterial))continue;done.add(m);const old=m.onBeforeCompile,key=m.customProgramCacheKey.call(m);
  m.onBeforeCompile=function(s,r){old.call(this,s,r);Object.assign(s.uniforms,V);s.vertexShader='varying vec3 sP,sN;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   {mat4 q=modelMatrix;
   #ifdef USE_INSTANCING
   q=q*instanceMatrix;
   #endif
   sP=(q*vec4(position,1.)).xyz;sN=mat3(q)*vec3(normal);}`);
   s.fragmentShader='varying vec3 sP,sN;uniform float sM,sL,sF,sR;float sh1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float sn1(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sh1(i),sh1(i+vec2(1,0)),f.x),mix(sh1(i+vec2(0,1)),sh1(i+vec2(1,1)),f.x),f.y);}\n'+s.fragmentShader.replace('#include <alphamap_fragment>',`if(sR>0.)diffuseColor.rgb*=1.-.3*sR*smoothstep(.3,.9,normalize(sN).z);
   if(sF>0.||sM>0.){float n=sn1(sP.xy*.5)*.6+sn1(sP.xy*2.3+sP.z)*.4,up=normalize(sN).z,far=sn1(sP.xy*.004)*.6+sn1(sP.xy*.02)*.4,k=max(sF,sM*smoothstep(-120.,260.,sP.z-sL+(far-.5)*400.)),l=dot(diffuseColor.rgb,vec3(.3,.55,.15));
   k*=${tree?'smoothstep(-1.15,-.1,up+(n-.5)*.7)':'smoothstep(.2,.62,up+(n-.5)*.25)'};${m.map&&!tree?'k*=1.-.8*smoothstep(1.02,1.25,diffuseColor.b/max(diffuseColor.r,.002))*(1.-smoothstep(.05,.14,l));':''}
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.96,1.)*(.9+.14*n),k*${tree?'.9':'.95'});}
   #include <alphamap_fragment>`)};m.customProgramCacheKey=()=>key+(tree?'|snowtree':m.map?'|snowmap':'|snow');m.needsUpdate=true}}
 let last=0,seen=null;
 const api={on:false,U,GLSL,V,set(v){api.on=v;set(v)},
  // each frame with a town in view: fresh = snow lying there (0 to 1), wet = rain
  town(w,la,fresh,wet,t){V.sF.value=fresh;V.sR.value=wet;V.sM.value=api.on?1:0;if(!w||!(fresh||wet||api.on))return;V.sL.value=snowline(la)-(w.z0||0);if(w!==seen||t-last>1200){seen=w;last=t;const walk=(o,tree)=>{tree||=o.name=='Trees';if(o.isMesh)coat(o,tree);for(const c of o.children)walk(c,tree)};walk(w.G,false)}}};return api}
