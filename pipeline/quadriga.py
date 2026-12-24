# The four horses, chariot, goddess and eagle on the Brandenburg Gate, sculpted as smooth distance shapes (own work).
# build() -> corners, normals, uv, triangles.  uv: x = patina noise, y = how sheltered the spot is (sheltered = dark). Metres, y up, z forward.
import numpy as np,cv2,fast_simplification
from skimage.measure import marching_cubes
A=lambda *v:np.array(v,'f4')
def cap(P,a,b,ra,rb):a,b=A(*a),A(*b);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def ell(P,c,r):r=A(*r);q=(P-A(*c));k=np.linalg.norm(q/r,axis=-1);return(k-1)*r.min()
def box(P,c,r,e=.02):q=np.abs(P-A(*c))-A(*r)+e;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-e
def sm(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def join(L,k):
    d=L[0]
    for e in L[1:]:d=sm(d,e,k)
    return d
def chain(P,pts,k=.06):return join([cap(P,p[:3],q[:3],p[3],q[3]) for p,q in zip(pts[:-1],pts[1:])],k)
def solid(f,lo,hi,h,tris):
    ax=[np.arange(a,b+h,h,dtype='f4') for a,b in zip(lo,hi)];d=np.stack([f(np.stack(np.meshgrid(x,ax[1],ax[2],indexing='ij'),-1)) for x in np.array_split(ax[0],max(1,len(ax[0])//12)) for x in[x]],0) if False else np.concatenate([f(np.stack(np.meshgrid(x,ax[1],ax[2],indexing='ij'),-1)) for x in np.array_split(ax[0],max(1,len(ax[0])//12))])
    v,t,_,_=marching_cubes(d,0,spacing=(h,)*3,gradient_direction='ascent');v=(v+A(*lo)).astype('f4');t=t.astype('i4')
    if len(t)>tris:v,t=fast_simplification.simplify(v,t,1-tris/len(t));v=v.astype('f4')
    e=.012;n=np.stack([f(v+e*A(*o))-f(v-e*A(*o)) for o in np.eye(3)],-1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6);ao=np.mean([np.clip(f(v+n*r)/r,0,1) for r in(.06,.14,.3)],0)
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    if (fn*n[t[:,0]]).sum()<0:t=t[:,::-1]
    return v,n,ao,t
def horse(P,s=1,turn=0):   # s: which front leg is up; turn: how far the head looks aside
    x,y,z=P[...,0],P[...,1],P[...,2];h=lambda *p:(p[0]*s,)+p[1:]
    body=join([ell(P,(0,2.0,-.05),(.46,.5,1.0)),ell(P,(0,2.05,.72),(.42,.52,.46)),ell(P,(0,2.12,-.88),(.46,.5,.52)),ell(P,(.2,1.98,.95),(.2,.27,.2)),ell(P,(-.2,1.98,.95),(.2,.27,.2)),ell(P,(.24,2.1,-.95),(.26,.4,.42)),ell(P,(-.24,2.1,-.95),(.26,.4,.42))],.12)
    N=lambda t:turn*t;neck=chain(P,[(0,2.2,.7,.4),(N(.05),2.62,1.0,.3),(N(.2),2.98,1.16,.225),(N(.32),3.22,1.24,.18)],.12);H=(N(.34),3.22,1.26)
    head=join([cap(P,H,(N(.5),3.0,1.5),.185,.135),cap(P,(N(.5),3.0,1.5),(N(.64),2.72,1.7),.125,.1),ell(P,(N(.42),3.05,1.32),(.13,.2,.17)),ell(P,(N(.65),2.7,1.71),(.105,.09,.1))],.06)
    for q in(-1,1):head=sm(head,ell(P,(N(.45)+q*.125,3.15,1.43),(.045,.045,.055)),.02);head=np.maximum(head,-ell(P,(N(.66)+q*.06,2.71,1.8),(.022,.03,.03)));head=sm(head,cap(P,(N(.33)+q*.1,3.35,1.2),(N(.33)+q*.13,3.56,1.22),.055,.012),.03)
    head=np.maximum(head,-box(P,(N(.63),2.635,1.76),(.2,.008,.1),.002))
    front=join([chain(P,[h(.24,1.95,.8,.23),h(.27,1.5,1.22,.135),h(.27,1.42,1.3,.115)]),chain(P,[h(.27,1.42,1.3,.115),h(.27,1.05,1.12,.07),h(.27,.92,1.06,.08),h(.27,.78,1.1,.065)],.04),chain(P,[h(-.24,1.95,.74,.24),h(-.25,1.42,.78,.14),h(-.25,1.05,.8,.11),h(-.25,.92,.8,.1),h(-.25,.5,.78,.068),h(-.25,.28,.77,.085),h(-.25,.14,.84,.075)],.05)],.05)
    hind=join([chain(P,[h(o,2.0,-.95,.3),h(o,1.5,-.82+g*.5,.2),h(o,1.2,-1.0+g*.9,.13),h(o,.93,-1.2+g,.1),h(o,.86,-1.2+g,.085),h(o,.42,-1.1+g,.068),h(o,.26,-1.07+g,.085),h(o,.14,-1.0+g,.075)],.06) for o,g in((.26,-.12),(-.26,.2))],.05)
    hoof=np.minimum.reduce([cap(P,h(-.25,.13,.86),h(-.25,.04,.9),.09,.115),cap(P,h(.26,.13,-1.1),h(.26,.04,-1.06),.09,.115),cap(P,h(-.26,.13,-.78),h(-.26,.04,-.74),.09,.115),cap(P,h(.27,.76,1.11),h(.27,.66,1.17),.08,.105)])
    d=sm(sm(body,neck,.14),front,.07);d=sm(d,hind,.09);d=sm(d,head,.05);d=np.minimum(d,hoof)
    # hair: a combed mane on the back of the neck, a forelock and a long tail
    c=np.sin(y*46+z*30+3*np.sin(y*5))*.018+np.sin(y*19-z*14)*.012;mane=chain(P,[(N(.33),3.44,1.18,.07),(N(.27),3.28,1.0,.1),(N(.12),2.95,.8,.12),(0,2.62,.55,.11),(0,2.45,.35,.05)],.05)+c;d=sm(d,mane,.025);d=sm(d,cap(P,(N(.36),3.4,1.3),(N(.45),3.2,1.48),.05,.03)+c*.6,.02)
    tail=chain(P,[(0,2.4,-1.28,.08),(0,2.42,-1.5,.12),(0,2.05,-1.72,.16),(0,1.45,-1.78,.15),(0,.85,-1.68,.05)],.08)+np.sin(x*70+np.sin(y*6)*2)*.014+np.sin(x*31+y*4)*.014;d=sm(d,tail,.03)
    # straps
    for pl in((z-.42+.15*(y-2)),(y-2.02-.12*(z-.4)+np.where(z>.2,0,9))):d=np.minimum(d,np.maximum(np.maximum(sm(body,neck,.14)-.035,-body-.06),np.abs(pl)-.055))
    return np.minimum(d,np.maximum(neck-.05,np.abs((y-2.35)+(z-.85)*1.1)-.07))
def lady(P):   # the goddess of victory, in a long robe
    x,y,z=P[...,0],P[...,1],P[...,2];a=np.arctan2(x,z);f=np.clip((2.95-y)/1.6,0,1)
    d=join([cap(P,(0,1.25,0),(0,2.45,0),.44,.23),ell(P,(0,2.75,.02),(.28,.34,.2)),ell(P,(0,3.08,0),(.33,.15,.17)),ell(P,(.12,2.95,.15),(.12,.12,.1)),ell(P,(-.12,2.95,.15),(.12,.12,.1))],.1)+(np.sin(a*13+y*1.6+np.sin(y*3))*.026+np.sin(a*29-y*2)*.01)*f;d=np.minimum(d,np.maximum(ell(P,(0,2.52,0),(.29,.12,.23)),np.abs(y-2.5)-.035))
    d=sm(d,cap(P,(0,3.12,0),(0,3.4,.04),.095,.085),.05);head=join([ell(P,(0,3.58,.06),(.135,.185,.16)),ell(P,(0,3.5,.13),(.085,.1,.1)),ell(P,(0,3.55,.225),(.022,.045,.03))],.03);hair=join([ell(P,(0,3.66,.0),(.17,.15,.18)),ell(P,(0,3.6,-.18),(.1,.1,.1))],.04)+np.sin(x*60+y*34)*.008+np.sin(z*50)*.006;d=np.minimum(sm(d,head,.03),hair)
    arm=chain(P,[(.3,3.08,0,.115),(.55,2.85,.18,.095),(.62,3.2,.42,.075),(.62,3.3,.45,.07)],.05);arm2=chain(P,[(-.3,3.08,0,.115),(-.47,2.62,.08,.095),(-.38,2.35,.45,.075),(-.34,2.33,.52,.07)],.05);d=sm(d,np.minimum(arm,arm2),.05)
    return sm(d,chain(P,[(-.35,3.1,-.12,.09),(-.5,2.4,-.3,.13),(-.45,1.6,-.38,.1)],.05)+np.sin(x*40+z*30)*.018,.04)
def wings(P):
    d=np.full(P.shape[:-1],9.,'f4')
    for s in(-1,1):
        L=[cap(P,(s*.12,2.95,-.22),(s*.62,3.42,-.5),.1,.09),cap(P,(s*.62,3.42,-.5),(s*.95,3.3,-.62),.09,.05)]
        for i in range(11):
            t=i/10;r=(s*(.18+.78*t),3.0+.42*min(1,t*1.5)-.1*max(0,t-.66),-.27-.35*t);e=(s*(.3+1.15*t),1.75+.75*t**1.5,-.55-.42*t);q=A(*e)-A(*r);k=np.clip(((P-A(*r))@q)/(q@q),0,1);w=P-A(*r)-k[...,None]*q;n=np.cross(q,A(0,0,1));n/=np.linalg.norm(n);o=np.cross(n,q);o/=np.linalg.norm(o);L.append(np.maximum(np.abs(w@n)-.085*np.sqrt(np.clip(1.02-k**3,0,1)),np.abs(w@o+(i%2)*.018)-.022))
        d=np.minimum(d,join(L,.012))
    return d
def cart(P):
    x,y,z=P[...,0],P[...,1],P[...,2];r=np.hypot(x,z);q=np.hypot(x/.82,(z+.0)/.72);w=(np.abs(q-1)-.045)*.75;top=1.15+.75*np.clip((z+.6)/1.3,0,1);d=np.maximum(np.maximum(w,y-top),np.maximum(.72-y,-(z+.62)));d=np.minimum(d,np.maximum(w-.03,np.abs(y-top+.04)-.045));d=np.minimum(d,np.maximum(np.maximum((q-1)*.75,np.abs(y-.75)-.06),-(z+.62)))
    d=np.minimum(d,np.maximum(w-.035,np.abs(np.hypot(x-.42*np.sign(x),y-1.32)-.17)-.025)+np.where(z>0,0,9));d=np.minimum(d,cap(P,(-1.15,.72,-.1),(1.15,.72,-.1),.07,.07));d=np.minimum(d,cap(P,(0,.75,.6),(0,1.45,3.3),.07,.06))
    for s in(-1,1):
        X=np.abs(x-s*1.05);R=np.hypot(y-.72,z+.1);a=np.arctan2(y-.72,z+.1);d=np.minimum(d,np.maximum(np.abs(R-.65)-.07,X-.055));d=np.minimum(d,np.maximum(R-.14,X-.12));g=np.abs((a/(np.pi/4)+.5)%1-.5)*(np.pi/4)*R;d=np.minimum(d,np.maximum(np.maximum(g-.045,X-.04),R-.65))
    return d
def eagle(P):   # wreath, cross and crowned eagle on the staff; middle of the wreath at the origin
    x,y,z=P[...,0],P[...,1],P[...,2];R=np.hypot(x,y);a=np.arctan2(y,x);d=np.hypot(R-.52,z)-.085-.022*np.sin(a*36)*np.cos(z*30)
    for u,v in((x,y),(y,x)):d=np.minimum(d,np.maximum(np.abs(v)-(.05+.42*np.abs(u)**1.5),np.maximum(np.abs(u)-.3,np.abs(z)-.04)))
    b=join([ell(P,(0,.98,0),(.17,.3,.15)),cap(P,(0,1.2,.02),(0,1.42,.05),.1,.075),cap(P,(.0,1.44,.06),(-.13,1.42,.1),.07,.02),cap(P,(0,.75,-.03),(0,.58,-.05),.1,.13),cap(P,(.09,.75,0),(.1,.6,.02),.05,.04),cap(P,(-.09,.75,0),(-.1,.6,.02),.05,.04)],.05);d=np.minimum(d,b);d=np.minimum(d,np.maximum(np.hypot(x,z-.05)-.075,np.abs(y-1.56)-.05))
    for s in(-1,1):
        for i in range(8):t=i/7;d=np.minimum(d,cap(P,(s*(.12+.62*t),1.1+.42*t,-.02),(s*(.3+.72*t),.78+.72*t**.8,-.05-.02*(i%2)),.055,.022))
        d=sm(d,cap(P,(s*.1,1.12,0),(s*.76,1.56,-.02),.075,.05),.03)
    return d
def build():
    out=[];put=lambda m,p,a=0,k=1.:out.append((lambda c,s:(m[0]@np.array([[c,0,-s],[0,1,0],[s,0,c]])*k+A(*p),m[1]@np.array([[c,0,-s],[0,1,0],[s,0,c]]),m[2],m[3]))(np.cos(a),np.sin(a)))
    lo,hi=(-.8,-.12,-2.0),(.8,3.65,2.0);H=[solid(lambda P,s=s,t=t:horse(P,s,t),lo,hi,.026,17000) for s,t in((1,-.8),(-1,.25))];M=lambda m:(m[0]*A(-1,1,1),m[1]*A(-1,1,1),m[2],m[3][:,::-1])
    put(H[0],(-3.15,0,1.25),-.2);put(H[1],(-1.1,0,1.6),-.05);put(M(H[1]),(1.1,0,1.6),.05);put(M(H[0]),(3.15,0,1.25),.2)
    put(solid(cart,(-1.3,-.03,-.95),(1.3,2.05,3.45),.028,16000),(0,0,-2.6));put(solid(lady,(-.85,.85,-.65),(.85,3.95,.75),.017,16000),(0,0,-2.65));put(solid(wings,(-1.65,1.6,-1.15),(1.65,3.65,.05),.017,15000),(0,0,-2.65))
    put(solid(eagle,(-1.15,-.7,-.25),(1.15,1.7,.25),.0125,13000),(.62,5.0,-2.2));put(solid(lambda P:np.minimum(cap(P,(0,1.9,0),(0,4.45,0),.045,.035),ell(P,(0,4.42,0),(.075,.06,.075))),(-.15,1.8,-.15),(.15,4.55,.15),.02,900),(.62,0,-2.2))
    for a,b in(((-3.0,1.95),(-.35,-2.1)),((-1.1,2.0),(-.3,-2.1)),((1.1,2.0),(-.3,-2.1)),((3.0,1.95),(-.35,-2.1))):   # reins
        m=[(a[0]+(b[0]-a[0])*t,2.55+(2.35-2.55)*t-.35*np.sin(np.pi*t),a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,9)];V=[];T=[]
        for i,p in enumerate(m):V+=[(p[0]+.022*np.cos(q),p[1]+.022*np.sin(q),p[2]) for q in(0,2.1,4.2)]
        for i in range(8):
            for j in range(3):u=i*3+j;v=i*3+(j+1)%3;T+=[(u,v,v+3),(u,v+3,u+3)]
        V=A(*V);c=np.repeat(np.array(m,'f4'),3,0);out.append((V,(V-c)/.022,np.full(len(V),.75),np.array(T)[:,::-1]))
    X=np.concatenate([o[0] for o in out]);N=np.concatenate([o[1] for o in out]);S=np.concatenate([o[2] for o in out]);b=np.cumsum([0]+[len(o[0]) for o in out]);I=np.concatenate([o[3]+k for o,k in zip(out,b)]).ravel();return X,N,np.c_[(X[:,0]*.21+X[:,2]*.17+X[:,1]*.06),1-np.clip(S*.92+.05+N[:,1]*.06,.02,.98)],I
def patina():
    r=np.random.default_rng(5);y=np.linspace(1,0,256)[:,None,None];lo,md,hi=np.array([26,34,24.]),np.array([106,124,74.]),np.array([172,192,142.]);c=np.where(y<.55,lo+(md-lo)*(y/.55),md+(hi-md)*((y-.55)/.45));n=cv2.resize(r.normal(0,1,(24,128)),(1024,256),interpolation=cv2.INTER_CUBIC)[...,None]*.09+r.normal(0,1,(256,1024,1))*.03;return np.clip(c*(1+n),0,255).astype('uint8')
