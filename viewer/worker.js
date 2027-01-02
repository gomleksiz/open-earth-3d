// Building workers, drawn from scratch by code: smooth body, hi-vis jacket, hard hat, boots and gloves, with knees and elbows that bend.
// They dig, walk and check a clipboard on real construction sites (OpenStreetMap). The people themselves are made up. Metres, y up, front towards +z.
const{PI,sin,cos,min,max,abs,hypot,sign,sqrt,round}=Math;
const HIP=.93,KNEE=.44,ANK=.49,SHO=1.43,UP=.285,LOW=.27,cl=(v,a=0,b=1)=>max(a,min(b,v)),sm=v=>v*v*(3-2*v);
// ---------- shapes
function shapes(T,low){const N=low?14:28,C=new T.Color,out={},put=(part,mat,g,c)=>{g=g.index?g.toNonIndexed():g;if(c!=null&&!g.attributes.color){C.set(c);const n=g.attributes.position.count,k=new Float32Array(n*3);for(let i=0;i<n;i++)k.set([C.r,C.g,C.b],i*3);g.setAttribute('color',new T.Float32BufferAttribute(k,3))}(out[part+'|'+mat]??=[]).push(g);return g};
 // skin over rings [y, half width, half depth, z of the middle, squareness, colour from here on]
 const loft=(R,{n=N,cap=3,x=0}={})=>{const p=[],uv=[],ix=[],k=[],L=[];for(const r of R){if(r[5]!=null&&L.length&&r[5]!==L.at(-1)[5]){L.push([...r.slice(0,5),L.at(-1)[5]])}L.push([...r.slice(0,5),r[5]??L.at(-1)?.[5]])}
  const y0=L[0][0],y1=L.at(-1)[0];L.forEach(([y,w,d,z=0,q=2,c],i)=>{for(let j=0;j<=n;j++){const a=-PI/2+j/n*2*PI,u=cos(a),v=sin(a),e=2/q;p.push(x+sign(u)*abs(u)**e*w,y,z+sign(v)*abs(v)**e*d);uv.push(1-j/n,(y-y0)/(y1-y0));C.set(c??0xffffff);k.push(C.r,C.g,C.b)}if(i)for(let j=0;j<n;j++){const a=(i-1)*(n+1)+j,b=a+n+1,f=y1>y0;f?ix.push(a,b,a+1,a+1,b,b+1):ix.push(a,a+1,b,a+1,b+1,b)}});
  const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(k,3));g.setIndex(ix);g.computeVertexNormals();const q=g.attributes.normal;
  // no visible seam, neither at the back nor where the colour changes
  const join=(a,b)=>{const v=new T.Vector3(q.getX(a)+q.getX(b),q.getY(a)+q.getY(b),q.getZ(a)+q.getZ(b)).normalize();q.setXYZ(a,v.x,v.y,v.z);q.setXYZ(b,v.x,v.y,v.z)};for(let i=1;i<L.length;i++)if(L[i][0]==L[i-1][0]&&L[i][1]==L[i-1][1])for(let j=0;j<=n;j++)join(i*(n+1)+j,(i-1)*(n+1)+j);for(let i=0;i<L.length;i++)join(i*(n+1),i*(n+1)+n);return g};
 const ball=(r,x,y,z,sx=1,sy=1,sz=1,a=low?8:16)=>new T.SphereGeometry(r,a,max(5,a*.7|0)).scale(sx,sy,sz).translate(x,y,z),
  rod=(r0,r1,a,b,n=low?6:12)=>{const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),l=d.length();return new T.CylinderGeometry(r1,r0,l,n).applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),d.normalize())).translate((A.x+B.x)/2,(A.y+B.y)/2,(A.z+B.z)/2)},
  block=(x0,x1,y0,y1,z0,z1)=>new T.BoxGeometry(x1-x0,y1-y0,z1-z0).translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);
 const NAVY=0x26324c,KN=0x141a28,REF=0xdfe3e6,LIME=0xd8e63a,OR=0xf26a1b,BOOT=0x8a5a2e,SOLE=0x1c1a19,GL=0x3a3f45;
 // ---- chest: starts at the waist (0 = hip joint)
 put('chest','jacket',loft([[.0,.168,.118,-.005,2.5],[.03,.182,.13,-.003,2.5],[.12,.178,.128,.004,2.5],[.22,.18,.126,.006,2.5],[.32,.187,.132,.004,2.5],[.40,.192,.13,-.004,2.5],[.45,.19,.118,-.012,2.3],[.495,.168,.098,-.018,2.15],[.535,.118,.08,-.018,2],[.565,.076,.07,-.012,2]]));
 put('chest','hue',loft([[.004,.1755,.1245,-.004,2.5,OR],[-.022,.177,.126,-.004,2.5,OR]].reverse()),OR);
 // collar
 put('chest','hue',loft([[.545,.08,.075,-.012,2,OR],[.6,.072,.07,-.004,2,OR],[.6,.064,.062,-.004,2,0xb94e12],[.56,.06,.058,-.004,2,0xb94e12]]));
 // ---- head, middle of the neck at 0
 put('head','skin',loft([[-.06,.056,.056,-.008],[.03,.052,.054,-.002],[.05,.055,.062,.006]]));
 put('head','skin',loft([[.035,.022,.03,.05],[.042,.038,.05,.036],[.056,.05,.072,.024],[.08,.06,.086,.014],[.11,.067,.092,.008],[.14,.071,.094,.004],[.175,.074,.097,.001],[.21,.073,.096,-.002],[.245,.064,.086,-.004],[.27,.045,.062,-.004],[.285,.012,.018,-.004]]));
 // nose, ears, lips, eyes, brows
 put('head','skin',loft([[.118,.006,.004,.103],[.126,.016,.016,.1],[.136,.0145,.019,.1],[.152,.009,.013,.097],[.176,.0065,.007,.094]],{n:10}));for(const s of[-1,1]){put('head','skin',ball(.011,s*.011,.126,.1,1,.8,1,8));put('head','skin',ball(.02,s*.075,.155,-.004,.42,1.25,.8,10));
  put('head','face',ball(.0125,s*.028,.17,.0865,1.15,.72,.6,12),0xf3f1ec);put('head','face',ball(.0062,s*.028,.1697,.0925,1,1,.55,10),0x3b2a1c);put('head','face',ball(.0032,s*.028,.1697,.0957,1,1,.4,8),0x080808);put('head','skin',ball(.0138,s*.028,.1765,.0855,1.15,.5,.66,10));put('head','hair',new T.BoxGeometry(.03,.006,.008).rotateZ(-s*.1).translate(s*.029,.188,.091))}
 put('head','face',ball(.016,0,.0955,.0935,1.35,.28,.42,12),0xa85f52);put('head','face',ball(.016,0,.0905,.0925,1.1,.26,.42,12),0xb36a5c);
 // hair under the hat and a short beard
 put('head','hair',loft([[.12,.05,.02,-.083],[.15,.076,.07,-.03],[.2,.078,.088,-.014],[.235,.074,.09,-.012]]));
 put('head','beard',loft([[.031,.022,.03,.052],[.04,.041,.052,.037],[.056,.053,.074,.0255],[.078,.0615,.0875,.0155]]));
 // ---- hard hat with ridges, brim and headband
 put('head','hat',loft([[.2,.098,.118,-.004,2],[.215,.1,.122,-.004,2],[.25,.094,.116,-.005,2],[.285,.077,.096,-.007,2],[.31,.05,.064,-.009,2],[.322,.02,.026,-.01,2],[.3235,.001,.001,-.01,2]]));
 put('head','hat',(g=>{const p=g.attributes.position;for(let i=0;i<p.count;i++){const z=p.getZ(i);if(z>.02){const f=(z-.02)/.12;p.setZ(i,z+f*.035);p.setY(i,p.getY(i)-f*.008)}}g.computeVertexNormals();return g})(loft([[.197,.097,.117,-.004,2],[.198,.109,.13,-.002,2],[.203,.111,.132,-.002,2],[.209,.1,.121,-.003,2]])));
 for(const x of[-.032,0,.032]){const pts=[];for(let i=0;i<=8;i++){const a=.35+i/8*(PI-.7);pts.push(new T.Vector3(x,.214+.109*sin(a)*(1-abs(x)*.9),-.006+.108*cos(a)))}put('head','hat',new T.TubeGeometry(new T.CatmullRomCurve3(pts),low?6:14,.0075,6))}
 put('head','face',block(-.014,.014,.222,.244,.111,.119),0xffffff);
 // ---- hips and belt
 put('hips','cloth',loft([[-.13,.11,.09,0,2.3,NAVY],[-.1,.158,.116,-.004,2.5,NAVY],[-.03,.17,.122,-.006,2.5,NAVY],[.02,.165,.116,-.005,2.5,NAVY],[.06,.16,.112,-.004,2.5,NAVY]]));
 // ---- legs: seam down the side, knee pad, reflective band, boots
 for(const s of[1,-1]){const S=s>0?'L':'R';put('thigh'+S,'cloth',loft([[-KNEE-.03,.058,.06,.004,2,NAVY],[-KNEE+.03,.062,.066,.006,2,NAVY],[-.28,.071,.078,.004,2.1,NAVY],[-.14,.082,.092,0,2.2,NAVY],[-.03,.088,.104,-.004,2.3,NAVY],[.04,.078,.095,-.004,2.3,NAVY]]));
  put('thigh'+S,'cloth',block(s*.08-.012,s*.08+.012,-.33,-.18,-.045,.05),0x1f2a40);
  put('shin'+S,'cloth',loft([[-.36,.066,.07,-.004,2,NAVY],[-.3,.064,.069,-.006,2,NAVY],[-.255,.064,.07,-.008,2,LIME],[-.243,.064,.07,-.008,2,REF],[-.19,.0645,.071,-.008,2,LIME],[-.178,.065,.071,-.008,2,NAVY],[-.1,.062,.07,-.006,2,NAVY],[.0,.06,.063,.003,2,NAVY],[.03,.055,.058,.002,2,NAVY]]));
  put('shin'+S,'cloth',ball(.05,0,-.01,.036,.95,1.5,.62),KN);
  // boot
  put('shin'+S,'boot',loft([[-.445,.045,.056,-.004,2,BOOT],[-.41,.05,.057,-.006,2,BOOT],[-.36,.054,.06,-.006,2,BOOT],[-.335,.059,.064,-.006,2,0x6e4522],[-.322,.057,.062,-.006,2,0x6e4522]]));
  put('shin'+S,'boot',(g=>{const p=g.attributes.position;for(let i=0;i<p.count;i++){const z=p.getZ(i),y=p.getY(i);if(z>.05)p.setY(i,y-(y+.47)*cl((z-.05)/.16)*.42)}g.computeVertexNormals();return g})(loft([[-.475,.05,.138,.05,2.5,BOOT],[-.455,.0515,.14,.05,2.5,BOOT],[-.43,.049,.134,.047,2.4,BOOT],[-.405,.043,.1,.022,2.2,BOOT],[-.385,.036,.06,0,2,BOOT]],{n:low?16:30})));
  put('shin'+S,'boot',loft([[-.49,.052,.142,.05,2.6,SOLE],[-.472,.055,.145,.05,2.6,SOLE],[-.468,.052,.141,.05,2.6,SOLE]],{n:low?16:30}));put('shin'+S,'boot',loft([[-.49,.0,.0,.05,2.6,SOLE],[-.4899,.052,.142,.05,2.6,SOLE]].reverse(),{n:low?16:30}));if(!low)for(let i=0;i<4;i++)put('shin'+S,'boot',rod(.0035,.0035,[-.022,-.345-i*.018,.052+i*.006],[.022,-.35-i*.018,.053+i*.006],5),0xe0c9a0);
  // ---- arms: sleeve with two bands, glove with fingers that hold something
  put('arm'+S,'hue',loft([[-UP-.02,.044,.046,0,2,OR],[-.2,.05,.052,0,2,LIME],[-.19,.0505,.0525,0,2,REF],[-.145,.0525,.054,0,2,LIME],[-.135,.053,.0545,0,2,OR],[-.06,.055,.06,0,2,OR],[-.01,.0555,.063,-.002,2,OR],[.018,.049,.057,-.004,2,OR],[.036,.034,.04,-.006,2,OR],[.046,.002,.002,-.006,2,OR]]));
  put('fore'+S,'hue',loft([[-.215,.033,.037,0,2,OR],[-.19,.036,.04,0,2,LIME],[-.18,.037,.041,0,2,REF],[-.14,.0395,.043,0,2,LIME],[-.13,.04,.0435,0,2,OR],[-.05,.045,.048,0,2,OR],[.01,.046,.048,0,2,OR],[.035,.034,.036,0,2,OR],[.045,.002,.002,0,2,OR]]));
  put('fore'+S,'cloth',loft([[-.3,.018,.04,.004,2.6,GL],[-.285,.021,.045,.004,2.6,GL],[-.25,.021,.043,.002,2.5,GL],[-.225,.025,.032,0,2.2,GL],[-.205,.035,.038,0,2,GL],[-.198,.0355,.0385,0,2,0xf0a020],[-.19,.035,.038,0,2,0xf0a020]]));
  for(let i=0;i<4;i++){const z=-.03+i*.021,x=-s*.004;put('fore'+S,'cloth',rod(.0108,.0105,[x+s*.006,-.29,z],[x-s*.004,-.325,z+.001],7),0xf0a020);put('fore'+S,'cloth',rod(.0105,.0098,[x-s*.004,-.325,z+.001],[x-s*.034,-.332,z+.002],7),GL);put('fore'+S,'cloth',ball(.0107,x-s*.004,-.326,z+.001,1,1,1,7),0xf0a020);put('fore'+S,'cloth',ball(.01,x-s*.035,-.331,z+.002,1,1,1,7),GL)}put('fore'+S,'cloth',rod(.0125,.011,[-s*.006,-.245,.036],[-s*.03,-.285,.05],7),GL);put('fore'+S,'cloth',ball(.0112,-s*.031,-.287,.05,1,1,1,7),GL)}
 // ---- tools: a shovel (handle at 0, blade at -1.2) and a clipboard
 put('shovel','tool',rod(.016,.016,[0,-.02,0],[0,-.95,0]),0xb78a55);put('shovel','tool',rod(.014,.014,[-.055,0,0],[.055,0,0]),0x2a2c30);for(const s of[-1,1])put('shovel','tool',rod(.008,.012,[s*.05,0,0],[0,-.08,0]),0x2a2c30);put('shovel','tool',rod(.02,.018,[0,-.88,0],[0,-.99,0]),0x6d747b);put('shovel','tool',loft([[-1.22,.01,.004,.02,2.4,0xa9b0b6],[-1.19,.06,.006,.014,2.4,0x9aa1a8],[-1.13,.095,.008,.004,3,0x8a9199],[-1.0,.105,.01,0,3,0x8a9199],[-.965,.095,.01,0,3,0x6d747b]],{n:12}));
 put('board','tool',block(-.12,.12,-.008,0,-.165,.165),0x7a5230);put('board','tool',block(-.105,.105,0,.003,-.15,.13),0xffffff);put('board','tool',block(-.05,.05,0,.014,.128,.16),0xa9b0b6);if(!low)for(let i=0;i<7;i++)put('board','tool',block(-.085,.05+.03*(i%3),.003,.004,.09-i*.032,.097-i*.032),0x6a7480);
 // things on a site
 put('cone','tool',loft([[.03,.15,.15,0,2,0xee5a14],[.03,.13,.13,0,2,0xee5a14],[.25,.083,.083,0,2,0xf4f4f0],[.38,.056,.056,0,2,0xee5a14],[.56,.02,.02,0,2,0xee5a14],[.565,.001,.001,0,2,0xee5a14]],{n:low?10:20}));put('cone','tool',block(-.18,.18,0,.035,-.18,.18),0xd44c0e);
 put('heap','tool',(g=>{const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),f=1+.13*sin(x*9+z*5)+.1*sin(z*13-x*7);p.setXYZ(i,x*f,y*f,z*f)}g.computeVertexNormals();return g})(loft([[-.05,.75,.6,0,2,0x6e5238],[.08,.62,.5,0,2,0x7a5c3f],[.26,.38,.32,.02,2,0x856647],[.38,.16,.14,.03,2,0x8b6b4b],[.42,.002,.002,.03,2,0x8b6b4b]],{n:low?12:24})));
 return out}
// jacket front and back: the picture goes round the chest, its middle is the front
function jacket(T,low){const c=document.createElement('canvas'),W=c.width=low?512:1024,H=c.height=low?256:512;const g=c.getContext('2d');g.scale(W/1024,H/512);g.fillStyle='#f26a1b';g.fillRect(0,0,1024,512);
 let q=7;const R=()=>(q=q*16807%2147483647)/2147483647;for(let i=0;i<70;i++){const x=R()*1024,y=R()*512,l=30+R()*90;const k=g.createLinearGradient(x,0,x+26,0);k.addColorStop(0,'rgba(120,40,0,0)');k.addColorStop(.5,'rgba(120,40,0,.13)');k.addColorStop(1,'rgba(120,40,0,0)');g.fillStyle=k;g.fillRect(x,y,26,l)}
 const Y=v=>512-v/.565*512,band=(x,y,w,h)=>{g.fillStyle='#d8e63a';g.fillRect(x,y,w,h);const s=w>h;g.fillStyle='#e3e7ea';s?g.fillRect(x,y+h*.22,w,h*.56):g.fillRect(x+w*.22,y,w*.56,h);g.fillStyle='rgba(90,100,110,.16)';if(s)for(let i=0;i<w;i+=7)g.fillRect(x+i,y+h*.22,1.5,h*.56);else for(let i=0;i<h;i+=7)g.fillRect(x+w*.22,y+i,w*.56,1.5)};
 for(const m of[512,0,1024])for(const s of[-1,1])band(m+s*108-22,0,44,Y(.23));band(0,Y(.27),1024,42);band(0,Y(.13),1024,42);
 // zip, pockets, badge
 g.fillStyle='#8c3406';g.fillRect(507,0,10,512);g.fillStyle='#c9ced2';for(let y=0;y<512;y+=9)g.fillRect(509.5,y,5,4.5);g.strokeStyle='rgba(110,36,0,.75)';g.lineWidth=3;for(const s of[-1,1]){g.strokeRect(512+s*130-62,Y(.09),124,70);g.beginPath();g.moveTo(512+s*130-62,Y(.06));g.lineTo(512+s*130+62,Y(.06));g.stroke()}g.fillStyle='#f6f7f7';g.fillRect(360,Y(.345),44,58);g.fillStyle='#2a5b9c';g.fillRect(360,Y(.345),44,14);g.fillStyle='#8a929a';g.fillRect(368,Y(.345)+20,28,20);g.fillRect(368,Y(.345)+45,28,4);
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
const SKIN=[0xc98d6a,0x8a5a3c,0xe0ac88,0x5e3b28,0xb87b55,0xd49d78],HAIR=[0x2a1b12,0x15100d,0x6b4a2a,0x100d0c,0x3a2416,0x8c8a86],HAT=[0xf5b81a,0xf5b81a,0xffffff,0xf5b81a,0x2f6fc0,0xf07a1c];
const mats=(T,low)=>{const m=(o,n)=>{const q=new T.MeshStandardMaterial({metalness:0,roughness:.85,...o});q.name=n;return q};return{jacket:m({map:jacket(T,low)},'jacket'),hue:m({vertexColors:true},'hue'),cloth:m({vertexColors:true},'cloth'),boot:m({vertexColors:true,roughness:.6},'boot'),face:m({vertexColors:true,roughness:.4},'face'),tool:m({vertexColors:true,roughness:.7},'tool'),skin:m({roughness:.6},'skin'),hair:m({},'hair'),beard:m({},'beard'),hat:m({roughness:.32},'hat')}};
const TINT={skin:SKIN,hair:HAIR,hat:HAT};const tint=(k,i)=>k=='beard'?(i%2?SKIN[i%6]:HAIR[i%6]):TINT[k]?.[i%6];
const join=(T,L)=>{let n=0;const A=['position','normal','color','uv'].filter(a=>L.every(g=>g.attributes[a]));for(const g of L)n+=g.attributes.position.count;const o=new T.BufferGeometry;for(const a of A){const s=L[0].attributes[a].itemSize,d=new Float32Array(n*s);let i=0;for(const g of L){d.set(g.attributes[a].array,i);i+=g.attributes[a].array.length}o.setAttribute(a,new T.BufferAttribute(d,s))}return o};
let made=null;const kit=(T,low)=>made??=(()=>{const S=shapes(T,low),M=mats(T,low);return Object.entries(S).map(([k,L])=>{const[part,mat]=k.split('|');return{part,mat,g:join(T,L),m:M[mat]}})})();

// ---------- where every part is, for one worker at one moment
export function pose(T,job,t,ph=0,amp=1){const P={},M4=T.Matrix4,V=T.Vector3,loc=(p,x,y,z,rx=0,ry=0,rz=0)=>{const m=new M4().makeRotationFromEuler(new T.Euler(rx,ry,rz,'YXZ')).setPosition(x,y,z);return p?p.clone().multiply(m):m},at=(m,x,y,z)=>new V(x,y,z).applyMatrix4(m);
 // arm or leg from a to b with the joint bent towards the hint
 const reach=(a,b,l1,l2,hint)=>{const d=b.clone().sub(a),L=min(d.length(),(l1+l2)*.995);d.normalize();const c=cl((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1),h=hint.clone().addScaledVector(d,-hint.dot(d)).normalize(),j=a.clone().addScaledVector(d,l1*c).addScaledVector(h,l1*sqrt(1-c*c)),e=a.clone().addScaledVector(d,L);return[j,e]},
  bone=(a,b,z)=>{const y=a.clone().sub(b).normalize(),x=new V().crossVectors(y,z).normalize(),q=new V().crossVectors(x,y);return new M4().makeBasis(x,y,q).setPosition(a)};
 const arm=(S,s,ch,hand,hint,palm)=>{const a=at(ch,s*.186,.463,-.012),[j,e]=reach(a,hand,UP,LOW+.03,hint);P['arm'+S]=bone(a,j,palm);P['fore'+S]=bone(j,e,palm)},leg=(S,s,hp,foot,toe)=>{const a=at(hp,s*.088,-.02,0),f=new V(...foot),[j,e]=reach(a,f,KNEE,ANK,toe);P['thigh'+S]=bone(a,j,toe);P['shin'+S]=bone(j,e,toe)};
 const F=new V(0,0,1);
 if(job=='dig'){const u=(t*.3+ph)%1,k=u<.22?0:u<.5?sm((u-.22)/.28):u<.66?1:sm(1-(u-.66)/.34),push=u<.22?sin(u/.22*PI):0,tw=.35*k,lean=.62-.2*k+.1*push,hp=loc(null,0,HIP-.1+.05*k,-.1,lean*.45,tw*.4);P.hips=hp;const ch=loc(hp,0,.03,0,lean*.6,tw*.6);P.chest=ch;P.head=loc(ch,0,.575,-.012,-.15-.25*k,-tw*.3);
  leg('L',1,hp,[.16,0,.2],new V(.1,0,1));leg('R',-1,hp,[-.17,0,-.22],new V(-.18,0,1));const Q=new V(-.2+.06*k,1.0+.02*k-.05*push,.14),B=new V(.02+.62*k,.0+.62*k-.07*push,.86+.02*k),d=B.clone().sub(Q).normalize(),face=new V(0,1,.2+.0*k);P.shovel=bone(Q,Q.clone().add(d),face.addScaledVector(d,-face.dot(d)).normalize());arm('R',-1,ch,Q,new V(-1,-.1,-.5),F);arm('L',1,ch,Q.clone().addScaledVector(d,.42),new V(1,-.6,-.1),F)}
 else if(job=='walk'){const s=sin(ph)*amp,hp=loc(null,0,HIP-.012+abs(cos(ph))*.02,0,.03,s*.07,cos(ph)*.015);P.hips=hp;const ch=loc(hp,0,.03,0,.03,-s*.16);P.chest=ch;P.head=loc(ch,0,.575,-.012,-.05,s*.09);for(const[S,x,q]of[['L',1,ph],['R',-1,ph+PI]]){const a=(-sin(q)*.46-.04)*amp,k=max(.05,(.85*max(0,cos(q))**1.3+.1*(sin(q)>0?1:0))*amp),th=loc(hp,x*.088,-.02,0,a);P['thigh'+S]=th;P['shin'+S]=loc(th,0,-KNEE,0,k);const sw=sin(q)*.5*amp,ar=loc(ch,x*.186,.463,-.012,sw+.05,0,x*.14);P['arm'+S]=ar;P['fore'+S]=loc(ar,0,-UP,0,-.3-max(0,-sw)*.5)}}
 else{const b=sin(t*1.3+ph*7),n=sm(cl(sin(t*.35+ph*5)*3)),hp=loc(null,.015,HIP-.008,0,0,.05,.015);P.hips=hp;const ch=loc(hp,0,.03,0,.02+.006*b,-.08);P.chest=ch;P.head=loc(ch,0,.575,-.012,.1+.28*(1-n),-.05+.5*n*sin(t*.5+ph));leg('L',1,hp,[.12,0,.05],new V(.25,0,1));leg('R',-1,hp,[-.12,0,-.04],new V(-.25,0,1));const c=at(ch,.1,.2,.33);arm('L',1,ch,at(ch,.17,.165,.27),new V(.5,-1,-.3),new V(-.2,1,.1));P.board=loc(null,c.x,c.y,c.z,.5,-.1);arm('R',-1,ch,at(ch,-.02+.03*(1-n)*sin(t*5+ph),.265,.3-.0*n),new V(-.7,-1,-.2),new V(.3,.5,1))}
 // boots stay on the ground
 let y=9;for(const S of['L','R'])for(const z of[-.08,.18])y=min(y,at(P['shin'+S],0,-.49,z).y);const up=new M4().makeTranslation(0,-y,0);for(const k in P)if(P[k])P[k].premultiply(up);return P}
// one worker that stands still, for a room or a file
export function worker(T,{job='board',t=1,ph=0,i=0,low=false}={}){const P=pose(T,job,t,ph),G=new T.Group;G.name='worker';for(const{part,mat,g,m}of kit(T,low)){if(!P[part])continue;let q=m;const c=tint(mat,i);if(c!=null){q=m.clone();q.color.set(c)}const o=new T.Mesh(g,q);o.name=part+'_'+mat;o.matrixAutoUpdate=false;o.matrix.copy(P[part]);o.castShadow=o.receiveShadow=true;G.add(o)}return G}

// ---------- the crews on the building sites of a town: w.sites = [[x, y, x2, y2], ...], real sites, made-up people
export function crews({T,coarse,env,wake}){const api={on:true,n:0},MAX=coarse?8:16;let w=null,G=null,I=null,L=[],at=null,C=new T.Color;
 const clear=()=>{if(G){G.parent?.remove(G);for(const o of G.children)o.dispose()}G=I=null;L=[];at=null;api.n=0};
 api.frame=(town,S,st,t,calm)=>{const x=st?st.x:S.x,y=st?st.y:S.y,near=api.on&&town?.sites?.length&&(st||S.d<520);if(town!==w){clear();w=town}if(!near){if(G)G.visible=false;return false}
  if(!at||hypot(x-at[0],y-at[1])>25){at=[x,y];L=town.sites.map((s,i)=>({s,i,d:hypot(s[0]-x,s[1]-y)})).filter(o=>o.d<260).sort((a,b)=>a.d-b.d).slice(0,MAX);
   if(L.length&&!G){G=new T.Group;G.name='Workers';I=kit(T,coarse).map(({part,mat,g,m})=>{const q=m.clone();q.envMap=env();q.envMapIntensity=.4;const o=new T.InstancedMesh(g,q,part=='cone'?MAX*2:MAX);o.part=part;o.mat=mat;o.frustumCulled=false;o.castShadow=o.receiveShadow=true;G.add(o);return o});town.G.add(G)}
   if(G){for(const o of I)if(tint(o.mat,0)!=null){L.forEach((e,i)=>o.setColorAt(i,C.set(tint(o.mat,e.i))));if(o.instanceColor)o.instanceColor.needsUpdate=true}}api.n=L.length}
  if(!G)return false;G.visible=!!L.length;if(!L.length)return false;const num={},B=new T.Matrix4,Q=new T.Matrix4,X=new T.Vector3,Z=new T.Vector3(0,0,1),F=new T.Vector3,put=(part,m)=>{const i=num[part]=(num[part]??-1)+1;for(const o of I)if(o.part==part)o.setMatrixAt(i,m);return i},stand=(px,py,h)=>{F.set(sin(h),cos(h),0);X.crossVectors(Z,F);return B.makeBasis(X,Z,F).setPosition(px,py,town.gz(px,py)+.02)},T0=calm?2:t;
  L.forEach((e,i)=>{const[a,b,c,d]=e.s,l=hypot(c-a,d-b),k=e.i%3,job=k==1&&l>3?'walk':k==2?'board':'dig';let px=a,py=b,h=e.i*2.4,P;if(job=='walk'){const D=l/1.15,R=1.3,u=(T0+e.i*3)%(2*(D+R)),back=u>=D+R,q=back?u-D-R:u,g=min(1,q/D),f=back?1-g:g,turn=sm(cl((q-D)/R));px=a+(c-a)*f;py=b+(d-b)*f;h=Math.atan2(c-a,d-b)+(back?PI:0)+PI*turn;const n=2*max(1,round(l*.75/2)),amp=min(1,q/.4,max(0,(D-q)/.4));P=pose(T,job,T0,q<D?g*n*PI:0,amp)}else P=pose(T,job,T0+e.i*1.7,(e.i*.37)%1);
   stand(px,py,h);e.at=[px,py,h,job];for(const o of I){if(['cone','heap'].includes(o.part))continue;const m=P[o.part];if(m)o.setMatrixAt(i,Q.multiplyMatrices(B,m));else o.setMatrixAt(i,Q.makeScale(0,0,0))}
   if(job=='dig'){const hx=px+sin(h+.62)*1.5,hy=py+cos(h+.62)*1.5;put('heap',stand(hx,hy,h*3))}const q=h+2.2;for(const s of[0,1]){const u=a+sin(e.i*2.4+2+s)*1.7,v=b+cos(e.i*2.4+2+s)*1.7;put('cone',stand(u,v,q))}});
  for(const o of I){o.count=['cone','heap'].includes(o.part)?(num[o.part]??-1)+1:L.length;o.instanceMatrix.needsUpdate=true}return !calm};
 api.list=()=>L;return api}
