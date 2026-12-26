// Crupet Castle in Belgium, built by hand in 3D. Outline: OpenStreetMap. Shape and colours after a CC0 photo by DimiTalen (Wikimedia Commons); its stone is cut from that photo.
// x runs along the long side to the bridge (the model is turned in photo3d.json), y to the back, z up from the water, metres.
import{kit}from'./kit3d.js';
export async function crupet(T,merge,low){const K=kit(T,merge,low),{box,cyl,tri,quad,at,put,lathe,V,done,wall}=K,{PI}=Math,N=low?18:36,X=7.4,Y=5.6;
 // dark windows with a pale stone frame; the wall looks towards -y
 const win=(x,z,w,h,cx=1,cz=0)=>{box('glass',x-w/2,x+w/2,-.05,.1,z,z+h);box('trim',x-w/2-.2,x+w/2+.2,-.07,.02,z+h,z+h+.32);box('trim',x-w/2-.2,x+w/2+.2,-.16,.02,z-.24,z);for(const s of[-1,1])box('trim',x+s*(w/2+.09)-.11,x+s*(w/2+.09)+.11,-.09,.02,z,z+h);if(cx)box('trim',x-.07,x+.07,-.1,.05,z,z+h);if(cz)box('trim',x-w/2,x+w/2,-.1,.05,z+h*.55,z+h*.55+.13)},slit=(x,z,h=.8)=>box('glass',x-.12,x+.12,-.04,.1,z,z+h);
 box('stone',-X,X,-Y,Y,-5,11);
 // upper floor: wooden frame with pale plaster, standing out over the stone
 const o=.62,a=11.15,b=13.7;box('beam',-X-o-.05,X+o+.05,-Y-o-.05,Y+o+.05,10.95,11.25);box('plaster',-X-o,X+o,-Y-o,Y+o,a,b);
 const side=(l,W)=>{const n=Math.round(2*l/1.12);for(let i=0;i<=n;i++){const x=-l+2*l*i/n;box('beam',x-.1,x+.1,-.06,.05,a,b)}for(const z of[a+.05,a+1.05,b-.22])box('beam',-l,l,-.05,.05,z,z+.15);for(const x of W){box('glass',x-.42,x+.42,-.09,.06,a+1.2,b-.25);for(const s of[-1,0,1])box('beam',x+s*.42-.05,x+s*.42+.05,-.12,.05,a+1.15,b-.2)}
  for(let i=0;i<=n;i++){const x=-l+2*l*i/n;box('beam',x-.12,x+.12,-.02,o+.05,a-.5,a-.18)}};
 put(at(0,-Y-o),()=>side(X+o,[-6.9,-5.3,-3.4,-.4,1.2]));put(at(X+o,0,0,PI/2),()=>side(Y+o,[-1.9,-.3,1.8,3.8]));put(at(0,Y+o,0,PI),()=>side(X+o,[-5.5,-2,1.6,5.4]));put(at(-X-o,0,0,-PI/2),()=>side(Y+o,[-3.6,0,3.6]));
 // windows in the stone
 put(at(0,-Y),()=>{win(-.4,7.3,1.5,1.35);win(1.1,2.9,1.6,2.1,1,1);slit(-4.6,1.1);slit(2,.9);win(-5.6,3,.01,.01,0);
  box('stone',-6.6,-4.6,-.95,0,6.1,9.4);quad('stone',[-6.75,-1.05,9.3],[-4.45,-1.05,9.3],[-4.65,0,10.5],[-6.55,0,10.5]);for(const x of[-6.5,-4.95])box('trim',x-.02,x+.3,-.8,0,5.55,6.1);box('glass',-5.72,-5.52,-1,-.9,7.6,8.3)});
 put(at(X,0,0,PI/2),()=>{win(-.2,7.6,1,1.5);win(3.6,7.9,1.1,1.6);win(2.9,2.9,1,1.5);V('wood',new T.PlaneGeometry(1.15,1.7).rotateX(PI/2).translate(-1.5,-.06,3.5));V('wood',new T.CircleGeometry(.575,12,0,PI).rotateX(PI/2).translate(-1.5,-.06,4.35));V('trim',new T.RingGeometry(.58,.86,12,1,0,PI).rotateX(PI/2).translate(-1.5,-.08,4.35));for(const s of[-1,1])box('trim',-1.5+s*.72-.14,-1.5+s*.72+.14,-.1,0,2.65,4.35)});
 put(at(0,Y,0,PI),()=>{win(-4,7.4,1.2,1.4);win(1,7.4,1.2,1.4);win(4.6,3.2,1.2,1.6,1,1);slit(-1.6,1.4)});put(at(-X,0,0,-PI/2),()=>{win(-2.4,7.4,1.1,1.4);win(2.4,3,1.2,1.7,1,1);slit(0,1.2)});
 // big slate roof
 const E=X+o+.55,F=Y+o+.55,z0=13.35,z1=22,r=2.7;for(const s of[-1,1]){quad('slate',[-s*E,-s*F,z0],[s*E,-s*F,z0],[s*r,0,z1],[-s*r,0,z1]);tri('slate',[[[s*E,-s*F,z0],[s*E,s*F,z0],[s*r,0,z1]]])}box('beam',-E+.12,E-.12,-F+.12,F-.12,z0-.05,z0+.02);box('lead',-r-.1,r+.1,-.13,.13,z1-.1,z1+.14);for(const x of[-r,r]){cyl('lead',.06,.02,z1,z1+1.5,6,x,0);V('lead',new T.SphereGeometry(.16,8,6).translate(x,0,z1+.5))}
 const roof=(d,h=F)=>z0+(z1-z0)*d/h,dormer=(x,d,w=1.1)=>{const y=-F+d,z=roof(d);box('slate',x-w/2,x+w/2,y,y+1.7,z-.1,z+1.05);box('glass',x-w/2+.16,x+w/2-.16,y-.04,y+.1,z+.18,z+.95);quad('slate',[x-w/2-.2,y-.35,z+1],[x+w/2+.2,y-.35,z+1],[x+w/2+.2,y+2.2,z+1.75],[x-w/2-.2,y+2.2,z+1.75])};
 dormer(-2.2,1.9);put(at(0,0,0,PI),()=>{dormer(-3,1.9);dormer(3,1.9)});
 // the narrow sides are steeper
 for(const s of[0,PI])put(at(0,0,0,s),()=>{for(const y of[-.6,2.6]){const d=1.5,z=z0+(z1-z0)*d/(E-r),x=E-d;box('slate',x-1.5,x,y-.55,y+.55,z-.1,z+1);box('glass',x-.05,x+.04,y-.4,y+.4,z+.15,z+.9);quad('slate',[x+.35,y-.75,z+.95],[x+.35,y+.75,z+.95],[x-1.9,y+.75,z+1.7],[x-1.9,y-.75,z+1.7])}});
 const chim=(x,y,z,h,w=.5,d=.4)=>{box('plaster',x-w,x+w,y-d,y+d,z,z+h);box('trim',x-w-.12,x+w+.12,y-d-.12,y+d+.12,z+h-.25,z+h);box('beam',x-w*.6,x+w*.6,y-d*.5,y+d*.5,z+h-.02,z+h+.06)};chim(2.1,-3.1,16,5.4,.62,.5);chim(-4.6,2.4,16.5,3.6,.62,.45);
 // round stair tower on the corner
 put(at(5.5,-6.35),()=>{const R=2.55;cyl('stone',R+.08,R+.02,-5,2.55,N);cyl('trim',R+.12,R+.12,2.5,2.72,N);cyl('stone',R,R,2.7,16.3,N);cyl('trim',R+.05,R+.16,16.05,16.35,N);lathe('cone',[[R+.75,16.1],[R+.1,17],[1.75,18.8],[.7,21.5],[.05,23.2]],N);cyl('lead',.05,.02,23,25,6);V('lead',new T.SphereGeometry(.2,8,6).translate(0,0,23.5));V('lead',new T.PlaneGeometry(.7,.4).rotateX(PI/2).translate(.4,0,24.5));
  for(const[t,z,w,h]of[[.75,14,.95,1.9],[.8,10.6,.35,.9],[.85,6.8,.35,.85],[.85,2.9,.32,.6],[-.75,5.2,.42,.5],[-.7,1.5,.2,.6]])put(at(0,0,0,t),()=>put(at(0,-R+.02),()=>{box('glass',-w/2,w/2,-.05,.2,z,z+h);box('trim',-w/2-.14,w/2+.14,-.08,.15,z+h,z+h+.16);box('trim',-w/2-.14,w/2+.14,-.08,.15,z-.14,z);if(w>.8){box('trim',-.05,.05,-.08,.1,z,z+h);box('trim',-w/2,w/2,-.08,.1,z+h*.5,z+h*.5+.1)}}));
  chim(-1.1,-1.35,17.2,3.1,.36,.34)});
 // stone bridge with three arches, a little downhill to the bank
 const L=12.4,sl=-.15;put(at(X,-1.5),()=>{for(const s of[-1,1])put(at(0,s*1.55+(s>0?0:-.42)),()=>wall('bridge',[[2.4,3.3,-1.5,1.7],[6.7,2.8,-1.5,1.5],[10.6,2.3,-1.5,1.2]],.42,0,[[-.1,-5],[L,-5],[L,3.55+sl*L],[-.1,3.55]]));
  quad('path',[-.1,-1.6,2.62],[L,-1.6,2.62+sl*L],[L,1.6,2.62+sl*L],[-.1,1.6,2.62]);quad('bridge',[-.1,-1.6,1.9],[L,-1.6,1.9+sl*L],[L,1.6,1.9+sl*L],[-.1,1.6,1.9]);for(const s of[-1,1])V('cap',new T.BoxGeometry(L,.56,.14).rotateY(-Math.atan(sl)).translate(L/2,s*1.76,3.6+sl*L/2));for(const x of[4.6,8.75])box('bridge',x-.45,x+.45,-2.3,2.3,-5,1)});
 return done({stone:[0xffffff,0x1c1b19,'tx/stone.jpg',2.6,1.35],bridge:[0xb9b2a4,0x12110f,'tx/stone.jpg',2.6,1.35],trim:[0xdcd8cc,0x1c1b18],glass:[0x1d242c],plaster:[0xcfc7b5,0x1a1814],beam:[0x35291f],slate:[0x6d7386,0x07080a,'tx/slate.jpg',2,.8],cone:[0x6d7386,0x07080a,'tx/slate.jpg',8,5,'own'],lead:[0x3a3e46],wood:[0x5b4029],path:[0x9c9486,0x0c0b0a],cap:[0x9a5c44]},'Crupet')}
