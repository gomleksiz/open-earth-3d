// The church of Isodia Theotokou (Panagitsa) at the harbour of Aegina, Greece, built by hand in 3D.
// Outline: OpenStreetMap. Shape and colours after CC0 photos by Jebulon (Wikimedia Commons).
// x runs from the front (west) to the round end (east), y to the north, z up, metres.
import{kit}from'./kit3d.js';
export async function aegina(T,merge,low){const K=kit(T,merge,low),{box,cyl,lathe,tri,quad,at,put,wall,V,done}=K,{PI,cos,sin}=Math,N=low?8:16;
 const H=11.6,band=(x0,x1,y0,y1)=>{for(const z of[3.3,5.9,8.2]){const d=z==5.9?.16:.07;box(z==5.9?'trim':'red',x0-d,x1+d,y0-d,y1+d,z,z+(z==5.9?.28:.13))}for(const z of[4.6,7.1,9.4])box('line',x0-.02,x1+.02,y0-.02,y1+.02,z,z+.05);box('base',x0-.06,x1+.06,y0-.06,y1+.06,-3,1)};
 // tall narrow window: white stone plate with round holes, red brick arch
 const slot=(x,z,w,h,red=1)=>{V('white',new T.PlaneGeometry(w,h).rotateX(PI/2).translate(x,-.05,z+h/2));V('white',new T.CircleGeometry(w/2,N,0,PI).rotateX(PI/2).translate(x,-.05,z+h));const n=Math.max(2,Math.floor(h/.42));if(!low)for(let i=0;i<=n;i++)V('dark',new T.CircleGeometry(w*.24,8).rotateX(PI/2).translate(x,-.08,z+.25+i*(h-.1)/n));else box('dark',x-w*.15,x+w*.15,-.08,0,z+.2,z+h);
  if(red)V('red',new T.RingGeometry(w/2+.3,w/2+.52,N,1,0,PI).rotateX(PI/2).translate(x,-.06,z+h));V('trim',new T.RingGeometry(w/2,w/2+.16,N,1,0,PI).rotateX(PI/2).translate(x,-.1,z+h));for(const s of[-1,1])box('trim',x+s*(w/2+.08)-.08,x+s*(w/2+.08)+.08,-.1,0,z,z+h);box('trim',x-w/2-.25,x+w/2+.25,-.2,0,z-.18,z)};
 const triple=(z,k=1)=>{for(const[x,h]of[[-1.15,2.7],[0,4],[1.15,2.7]])slot(x*k,z,.72*k,h*k,0);box('white',-1.9*k,1.9*k,-.24,0,z-.25,z);V('red',new T.RingGeometry(2.35*k,2.6*k,N*2,1,0,PI).rotateX(PI/2).translate(0,-.07,z+2.6*k));for(const s of[-1,1])box('red',s*2.48*k-.12+(s>0?0:-1.2),s*2.48*k+.12+(s>0?1.2:0),-.07,0,z+2.5*k,z+2.6*k+.03)};
 // a front with a pointed top, looking towards -y
 const gable=(w,d,top=H+2.3,O=[])=>{const h=w/2;wall('stone',O,d,0,[[-h,-3],[h,-3],[h,H],[0,top],[-h,H]]);for(const s of[-1,1]){const l=Math.hypot(h+.3,top-H);V('trim',new T.BoxGeometry(l,.75,.3).rotateY(s*Math.atan2(top-H,h+.3)).translate(s*(h+.3)/2,.15,(H+top)/2+.16))}for(let i=1;i<(low?0:16);i++){const x=-h+w*i/16,z=H+(top-H)*(1-Math.abs(x)/h)-.75;box('trim',x-.11,x+.11,-.1,0,z,z+.42)}box('red',-.06,.06,-.02,.1,top+.2,top+1.4);box('red',-.35,.35,-.02,.1,top+.85,top+.98)};
 // ---- body with a roof in the shape of a cross
 const X0=-12.4,X1=10.6,Y=8.2;box('stone',X0,X1,-Y,Y,-3,H-1.5);band(X0,X1,-Y,Y);box('trim',X0-.2,X1+.2,-Y-.2,Y+.2,H-1.5,H-1.25);
 for(const s of[-1,1])quad('tile',[X0-.3,s*(Y+.3),H-1.25],[X1+.3,s*(Y+.3),H-1.25],[X1+.3,s*3,H+.4],[X0-.3,s*3,H+.4]);box('stone',X0,X1,-3.4,3.4,H-1.6,H);
 for(const s of[-1,1])quad('tile',[X0-.5,s*3.7,H],[X1+.2,s*3.7,H],[X1+.2,0,H+2.1],[X0-.5,0,H+2.1]);tri('stone',[[[X1,-3.4,H],[X1,3.4,H],[X1,0,H+2]]]);
 // arms to the sides
 for(const s of[-1,1])put(at(-1.2,s*(Y+.8),0,s<0?0:PI),()=>{gable(7.6,1.2);triple(6.4,.9);box('trim',-3.86,3.86,-.12,.05,5.9,6.18);box('red',-3.82,-2.9,-.05,.02,8.2,8.33);box('red',2.9,3.82,-.05,.02,8.2,8.33);box('base',-3.86,3.86,-.06,.1,-3,1);if(s<0){box('wood',-.8,.8,-.06,.05,1,3.6);box('red',-1.3,1.3,-.9,0,3.9,4.05)}else{slot(-1.8,1.9,.55,1.7);slot(1.8,1.9,.55,1.7)}for(const u of[-1,1])quad('tile',[u*4,-.1,H],[u*4,8,H],[0,8,H+2.2],[0,-.1,H+2.2])});
 // windows along the sides
 for(const s of[-1,1])put(at(0,s*Y,0,s<0?0:PI),()=>{for(const x of[-7.2,-9.6,5.2,8.6])for(const z of[1.9,6.3])slot(s<0?x:-x,z,.55,1.75)});
 // ---- front: porch with three arches in the middle
 put(at(X0-1,-.75,0,-PI/2),()=>{const O=[[-2.35,1.95,1.1,2.7],[0,1.95,1.1,2.7],[2.35,1.95,1.1,2.7]];gable(7.7,.5,H+2.3,O);triple(6.45);box('trim',-3.9,3.9,-.14,.05,5.75,6.05);for(const u of[-1,1])box('red',u*3.4-.5,u*3.4+.5,-.05,.02,8.85,8.98);box('porch',-3.6,3.6,.86,.95,1,5.6);box('porch',-3.7,-3.55,.4,.95,1,5.6);box('porch',3.55,3.7,.4,.95,1,5.6);
  for(const x of[-3.5,-1.18,1.18,3.5]){cyl('white',.24,.2,1.2,3.45,N,x,.25);cyl('white',.24,.4,3.45,3.85,N,x,.25);box('white',x-.33,x+.33,-.05,.55,1.05,1.22)}for(const O_ of O)V('trim',new T.RingGeometry(.98,1.26,N,1,0,PI).rotateX(PI/2).translate(O_[0],-.06,3.8));box('trim',-.85,.85,.8,.9,1,3.95);box('wood',-.62,.62,.74,.82,1,3.6);box('wood',-3,-2,.76,.84,1,3.2);
  for(let i=0;i<6;i++)box('white',-3.7,3.7,-.35*(6-i)-.1,.5,-3,.18*i+.1);box('white',-3.85,3.85,0,1.7,-3,1.02);for(const u of[-1,1])box('rail',u*3.8-.03,u*3.8+.03,-2.2,0,1.05,1.1)});
 box('stone',X0-1,X0+.2,-4.55,-4.3,-3,H);box('stone',X0-1,X0+.2,2.8,3.05,-3,H);
 // right of the porch
 put(at(X0,-6.4,0,-PI/2),()=>{slot(0,1.9,.6,1.9);slot(0,6.4,.6,1.9)});
 // ---- clock tower at the north-west corner
 put(at(X0+1.75,Y-2,0),()=>{const w=2.35;box('stone',-w,w,-w,w,-3,18.3);band(-w,w,-w,w);for(const z of[H-.3,14.9])box('trim',-w-.16,w+.16,-w-.16,w+.16,z,z+.3);
  for(let i=0;i<4;i++)put(at(0,0,0,i*PI/2),()=>{for(const s of[-1,1])box('trim',s*(w-.3)-.32,s*(w-.3)+.32,-w-.1,-w+.1,15.2,18.3);V('dark',new T.PlaneGeometry(2.1,2.1).rotateX(PI/2).translate(0,-w-.03,16.25));V('trim',new T.CircleGeometry(1.05,N,0,PI).rotateX(PI/2).translate(0,-w-.03,17.3));for(const x of[-.52,.52])V('dark',new T.CircleGeometry(.42,N,0,PI).rotateX(PI/2).translate(x,-w-.06,17.2));for(const x of[-1.05,0,1.05])cyl('white',.13,.13,15.2,17.2,8,x,-w-.08);V('red',new T.RingGeometry(1.08,1.24,N,1,0,PI).rotateX(PI/2).translate(0,-w-.06,17.3));
   V('red',new T.CircleGeometry(.98,N*2).rotateX(PI/2).translate(0,-w-.05,13.4));V('white',new T.CircleGeometry(.72,N*2).rotateX(PI/2).translate(0,-w-.08,13.4));for(let h=0;h<12;h++)V('dark',new T.BoxGeometry(.07,.02,.16).translate(0,0,.6).rotateY(h*PI/6).translate(0,-w-.1,13.4));V('dark',new T.BoxGeometry(.08,.02,.5).translate(0,0,.22).rotateY(-2.05).translate(0,-w-.11,13.4));V('dark',new T.BoxGeometry(.06,.02,.62).translate(0,0,.28).rotateY(.35).translate(0,-w-.11,13.4));
   if(i!=1&&i!=2||1)for(const z of[1.9,6.3])if(i==3||i==2)put(at(0,-w),()=>slot(0,z,.55,1.75));
   for(let j=0;j<(low?0:9);j++)box('trim',-w+.25+j*.55-.1,-w+.25+j*.55+.1,-w-.2,-w,18.3,18.6);box('rail',-w,w,-w+.1,-w+.16,20.1,20.16);for(let j=0;j<(low?0:18);j++)box('rail',-w+.7+j*.19,-w+.73+j*.19,-w+.1,-w+.14,19.1,20.1)});
  box('trim',-w-.45,w+.45,-w-.45,w+.45,18.6,19);for(const x of[-1,1])for(const y of[-1,1]){box('stone',x*w-.45,x*w+.45,y*w-.45,y*w+.45,19,20.6);box('trim',x*w-.58,x*w+.58,y*w-.58,y*w+.58,20.6,20.85)}cyl('rail',.04,.03,19,24.5,5)});
 // ---- big dome on eight sides
 put(at(-1.2,0),()=>{const R=5.55,t=PI/8;cyl('stone',R+.1,R+.1,H-1.2,H+1.7,8,0,0,t);cyl('trim',R+.2,R+.2,H+1.6,H+1.85,8,0,0,t);cyl('stone',R-.1,R-.1,H+1.8,H+5.2,8,0,0,t);cyl('trim',R+.05,R+.45,H+4.9,H+5.4,8,0,0,t);
  const ap=(R-.1)*cos(PI/8);for(let i=0;i<8;i++)put(at(0,0,0,i*PI/4),()=>put(at(0,-ap),()=>slot(0,H+2.3,.72,1.6)));
  const P=[];for(let i=0;i<=(low?7:13);i++){const a=i/(low?7:13)*PI/2;P.push([Math.max(.01,(i?5.55:6.15)*cos(a)),H+5.35+5.2*sin(a)])}const n=low?32:96,g=lathe('dome',P,n),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),r=Math.hypot(x,y);if(r>.5){const k=Math.round(Math.atan2(y,x)/(2*PI)*n)%2?1+.12/r:1-.05/r;p.setXY(i,x*k,y*k)}}g.computeVertexNormals();
  cyl('trim',.35,.2,H+10.4,H+11,8);box('metal',-.09,.09,-.09,.09,H+11,H+13);box('metal',-.09,.09,-.6,.6,H+12.1,H+12.3)});
 // ---- round end with small domes
 cyl('stone',2.9,2.9,-3,H-2.6,low?12:24,X1,2.1-2.1,0,false);lathe('dome',[[3.2,H-2.7],[2.3,H-1.6],[.02,H-.6]],low?12:24,X1,0);for(const z of[3.3,8.2])cyl('red',2.98,2.98,z,z+.13,low?12:24,X1,0);for(const a of[-.75,0,.75])put(at(X1,0,0,PI/2+a),()=>put(at(0,-2.9),()=>slot(0,4.6,.6,2.4)));
 for(const s of[-1,1]){cyl('stone',1.3,1.3,-3,H-3.6,12,X1,s*6);lathe('dome',[[1.5,H-3.6],[1,H-3],[.02,H-2.5]],12,X1,s*6);put(at(8,s*5.6),()=>{cyl('stone',1.75,1.75,H-1.8,H+1.4,8,0,0,PI/8);cyl('trim',1.8,2,H+1.2,H+1.5,8,0,0,PI/8);lathe('dome',[[2.1,H+1.5],[1.85,H+2.2],[1.3,H+2.9],[.6,H+3.25],[.01,H+3.35]],low?12:24);for(let i=0;i<4;i++)put(at(0,0,0,i*PI/2),()=>V('dark',new T.CircleGeometry(.3,10).rotateX(PI/2).translate(0,-1.66,H+.4)));box('metal',-.05,.05,-.05,.05,H+3.3,H+4.3);box('metal',-.05,.05,-.3,.3,H+3.85,H+3.95)})}
 return done({stone:[0xf0d9b8,0x1f1a13,'tx/ashlar.jpg',4,1],trim:[0xe9dcc4,0x221d15],line:[0xa9987c],red:[0xa04a38,0x140504],base:[0x7c2f2c,0x0c0202],white:[0xf3f0e8,0x26241f],dark:[0x24221f],tile:[0xd0683e,0x180802,'tx/clay.jpg',2.2,.75],dome:[0xd0683e,0x180802,'tx/clay.jpg',9,4,'own'],porch:[0x8e2a2a,0x100202],wood:[0xa8743a],rail:[0x2f5a4c],metal:[0x4a4038]},'Aegina church')}
