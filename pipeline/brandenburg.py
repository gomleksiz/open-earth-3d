# The Brandenburg Gate: shape from its floor plan and published sizes, carvings and stone from one photo
# ("Brandenburger Tor-Berlin.jpg" by Tobi 87, Wikimedia Commons, CC BY 3.0), horses from quadriga.py, paving from the older model.
# brandenburg.py PHOTO OLD.glb OUT.glb      metres, y up, x to the right and z towards the viewer on Pariser Platz (east)
import sys,json,struct,numpy as np,cv2,quadriga
PH=cv2.imread(sys.argv[1]);rng=np.random.default_rng(3);sin,cos,pi=np.sin,np.cos,np.pi
def cut(q,w,h):return cv2.warpPerspective(PH,cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_CUBIC)
# ---- pictures
AT=np.full((1024,2048,3),150,'uint8');R={}
def put(n,im,x,y):h,w=im.shape[:2];AT[y:y+h,x:x+w]=im;R[n]=((x+1.5)/2048,(y+1.5)/1024,(x+w-1.5)/2048,(y+h-1.5)/1024)
def warm(im,k=1.22,t=(.94,1.,1.045)):return np.clip(im.astype('f4')*k*np.array(t),0,255).astype('uint8')
put('ent',warm(cut([(446,942),(2475,1106),(2475,1240),(446,1117)],2048,180)),0,0)
put('cor',cut([(400,874),(2549,1040),(2543,1088),(412,923)],2048,72),0,184);AT[184:256]=warm(AT[184:256])
put('block',warm(cut([(1266,757),(1829,798),(1829,955),(1266,909)],1100,330)),0,262)
def lift(im):return np.clip(im.astype('f4')*1.65+10,0,255).astype('uint8')
put('pan0',lift(cut([(990,1560),(1157,1532),(1158,1661),(991,1685)],400,290)),1110,262);put('pan1',lift(cut([(1490,1562),(1602,1545),(1603,1669),(1492,1682)],400,290)),1520,262)
put('med0',lift(cut([(1025,1298),(1107,1290),(1107,1466),(1025,1470)],240,300)),1110,560);put('med1',lift(cut([(1498,1314),(1584,1308),(1584,1481),(1498,1484)],240,300)),1360,560)
put('hent',warm(cut([(0,1330),(681,1361),(681,1467),(0,1453)],1000,170)),0,600);put('hmed',warm(cut([(118,1167),(223,1167),(223,1288),(118,1288)],240,240)),1610,560)
put('win',np.full((40,40,3),(48,44,40),'uint8'),1900,560);put('dark',np.full((40,40,3),(62,78,92),'uint8'),1950,560)
# a wall of real sandstone blocks: each block is a piece of the photo
src=[cut([(470,1065),(1780,1165),(1780,1200),(470,1105)],1500,52),cut([(1290,885),(1800,925),(1800,950),(1290,905)],640,40),cut([(420,745),(1180,785),(1180,812),(420,790)],900,40)]
def wall(N,M,course,wmin,wmax,joint,tone=None):   # N pixels = M metres
    s=N/M;o=np.zeros((N,N,3),'f4');nc=round(M/course);ys=np.round(np.linspace(0,N,nc+1)).astype(int)
    for a,b in zip(ys[:-1],ys[1:]):
        xs=[0]
        while xs[-1]<N:xs.append(xs[-1]+int(rng.uniform(wmin,wmax)*s))
        xs[-1]=N
        if len(xs)>2 and xs[-1]-xs[-2]<wmin*s*.6:xs.pop(-2)
        off=int(rng.uniform(0,N))
        for x0,x1 in zip(xs[:-1],xs[1:]):
            S=src[rng.integers(3)];h=S.shape[0];w=min(S.shape[1]-2,max(12,int(h*(x1-x0)/(b-a))));k=rng.integers(0,S.shape[1]-w);p=cv2.resize(S[:,k:k+w],(x1-x0,b-a),interpolation=cv2.INTER_CUBIC).astype('f4');m=p.mean((0,1))
            g=(p-m).mean(2,keepdims=True);w=rng.uniform();p=g*.75+(np.array([158,176,186.])*(1-w)+np.array([134,164,186.])*w)*rng.uniform(.9,1.06)
            if tone is not None:p=(p-p.mean((0,1)))*.35+np.array(tone)*rng.uniform(.965,1.03)
            p[:joint]*=.86;p[:,:joint]*=.88;o[a:b,(np.arange(x0,x1)+off)%N]=p
    g=cv2.resize(rng.normal(0,1,(N//2,N//2)).astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC);f=rng.normal(0,1,(N,N));return np.clip(o*(1+.022*g+.018*f)[...,None],0,255).astype('uint8')
STONE=wall(1024,8,.57,.8,1.9,1);ASH=wall(512,6,.6,1.1,1.6,2,(150,192,214))
PLA=np.clip(np.array([138,176,203.])*(1+.018*cv2.resize(rng.normal(0,1,(64,64)),(256,256),interpolation=cv2.INTER_CUBIC)+.012*rng.normal(0,1,(256,256)))[...,None],0,255).astype('uint8')
CU=np.zeros((256,256,3),'f4')+np.array([120,134,98.]);CU*=(1+.09*cv2.resize(rng.normal(0,1,(16,40)),(256,256),interpolation=cv2.INTER_CUBIC)+.02*rng.normal(0,1,(256,256)))[...,None]
for x in range(0,256,32):CU[:,x:x+3]*=1.22;CU[:,x+3:x+5]*=.7
CU=np.clip(CU,0,255).astype('uint8')
# a column: the photo's bands and stains rolled round, without its flutes (those are cut in the shape)
c=cut([(1722,1300),(1822,1300),(1836,2035),(1730,2035)],200,1024).astype('f4');u=np.linspace(0,1,256,endpoint=False);xs=(.5+.44*sin((u-.5)*pi))*199;c=cv2.remap(c,np.tile(xs.astype('f4'),(1024,1)),np.tile(np.arange(1024,dtype='f4')[:,None],(1,256)),cv2.INTER_LINEAR);c=c/np.maximum(cv2.GaussianBlur(c.mean(0,keepdims=True),(0,0),9)/c.mean((0,1)),.4);b=cv2.GaussianBlur(np.hstack([c[:,::-1],c,c[:,::-1]]),(0,0),sigmaX=9,sigmaY=1.1)[:,256:512];COL=np.hstack([b,b[:,::-1]]);g=COL.mean(2,keepdims=True);COL=g+(COL-g)*.5;COL=np.clip((COL-COL.mean((0,1)))*.85+np.array([148,164,172.])+rng.normal(0,3,COL.shape),0,255).astype('uint8')
# ---- shapes
P={k:[[],[],[]] for k in('stone','facade','plaster','copper','column','ashlar')};SZ={'stone':8,'ashlar':6,'plaster':4,'copper':4}
def tri(m,p,uv,n=None):
    p=np.array(p,float);nn=np.cross(p[1]-p[0],p[2]-p[0]);l=np.linalg.norm(nn)
    if l<1e-9:return
    P[m][0].append(p);P[m][1].append(np.array(uv,float));P[m][2].append(np.tile(nn/l,(3,1)) if n is None else np.array(n,float))
def quad(m,a,b,c,d,uv=None):   # corners against the clock, seen from outside
    p=np.array([a,b,c,d],float)
    if uv is None:
        n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n)+1e-12;s=SZ[m];ax=np.abs(n).argmax()
        if m=='copper' and ax==1:t=np.c_[p[:,0],p[:,2]]
        else:t=np.c_[p[:,2],-p[:,1]] if ax==0 else np.c_[p[:,0],p[:,2]] if ax==1 else np.c_[p[:,0],-p[:,1]]
        uv=t/s
    tri(m,p[[0,1,2]],np.array(uv)[[0,1,2]]);tri(m,p[[0,2,3]],np.array(uv)[[0,2,3]])
def region(n,u0=0,u1=1):a,b,c,d=R[n];return[(a+(c-a)*u0,d),(a+(c-a)*u1,d),(a+(c-a)*u1,b),(a+(c-a)*u0,b)]
def box(m,x0,x1,y0,y1,z0,z1,skip='',front=None,side=None,top=None):
    f='facade'
    for k,q in dict(f=((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),b=((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)),r=((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)),l=((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)),t=((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)),d=((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1))).items():
        if k in skip:continue
        r=front if k in'fb' else side if k in'lr' else None
        if r:quad(f,*q,uv=r)
        else:quad(top if k=='t' and top else m,*q)
def lathe(m,cx,cz,prof,n,fl=0,uv=None):   # prof: (radius, height)
    a=np.linspace(0,2*pi,n+1);H=prof[-1][1]-prof[0][1];rr=lambda r,i,F:r*(1-(.045*(.5-.5*cos(a[i]*fl)) if F else 0))
    for (r0,y0,*f0),(r1,y1,*f1) in zip(prof[:-1],prof[1:]):
        F=bool(f0 and f0[0]) and fl;sl=(r0-r1)/max(1e-6,np.hypot(y1-y0,r0-r1));cy=(y1-y0)/max(1e-6,np.hypot(y1-y0,r0-r1))
        for i in range(n):
            A,B=rr(r0,i,F),rr(r0,i+1,F);C,D=rr(r1,i+1,F),rr(r1,i,F);p=[(cx+A*sin(a[i]),y0,cz+A*cos(a[i])),(cx+B*sin(a[i+1]),y0,cz+B*cos(a[i+1])),(cx+C*sin(a[i+1]),y1,cz+C*cos(a[i+1])),(cx+D*sin(a[i]),y1,cz+D*cos(a[i]))]
            def nn(i):
                t=a[i]-(np.arctan(-.045*.5*fl*sin(a[i]*fl)) if F else 0)*-1;return(sin(t)*cy,sl,cos(t)*cy)
            v0,v1=(y0-prof[0][1])/H,(y1-prof[0][1])/H;t=[(a[i]/2/pi,1-v0),(a[i+1]/2/pi,1-v0),(a[i+1]/2/pi,1-v1),(a[i]/2/pi,1-v1)] if m=='column' else [(a[k]*r0/SZ[m],-y/SZ[m]) for k,y in((i,y0),(i+1,y0),(i+1,y1),(i,y1))]
            N=[nn(i),nn(i+1),nn(i+1),nn(i)];tri(m,[p[0],p[1],p[2]],[t[0],t[1],t[2]],[N[0],N[1],N[2]]);tri(m,[p[0],p[2],p[3]],[t[0],t[2],t[3]],[N[0],N[2],N[3]])
def column(x,z,H,r,y=0,base=True):
    s=r/.875;b=.42*s if base else 0;cap=.85*s
    if base:box('stone',x-r*1.25,x+r*1.25,y,y+.16*s,z-r*1.25,z+r*1.25,'d');lathe('stone',x,z,[(r*1.22,y+.16*s),(r*1.24,y+.23*s),(r*1.15,y+.31*s),(r*1.06,y+.34*s),(r*1.1,y+.39*s),(r*1.02,y+b)],40)
    q=np.linspace(0,1,7);lathe('column',x,z,[(r*(1-.17*t**1.35),y+b+(H-b-cap)*t,1) for t in q],80,20)
    e=y+H-cap;lathe('stone',x,z,[(r*.83,e),(r*.84,e+.2*s),(r*.9,e+.24*s),(r*.88,e+.27*s),(r*1.0,e+.4*s),(r*1.1,e+.5*s),(r*1.12,e+.56*s)],40);w=r*1.2;box('stone',x-w,x+w,e+.56*s,y+H,z-w,z+w)
def cornice(x0,x1,z0,z1,y,prof,m='stone',tex=None,top='copper'):   # a moulding all round: prof (outwards, up)
    ring=lambda o,h:[(x0-o,h,z1+o),(x1+o,h,z1+o),(x1+o,h,z0-o),(x0-o,h,z0-o)];n=len(prof)-1
    for k,((o0,h0),(o1,h1)) in enumerate(zip(prof[:-1],prof[1:])):
        A,B=ring(o0,y+h0),ring(o1,y+h1)
        for i in range(4):
            j=(i+1)%4
            if tex:a,b,c_,d=R[tex];v0,v1=d+(b-d)*k/n,d+(b-d)*(k+1)/n;w=1 if i%2==0 else (z1-z0)/(x1-x0);u=a+(c_-a)*w;quad('facade',A[i],A[j],B[j],B[i],uv=[(a,v0),(u,v0),(u,v1),(a,v1)])
            else:quad(m,A[i],A[j],B[j],B[i])
    T=ring(*[prof[-1][0],y+prof[-1][1]]);quad(top,*T)
XC=[-14.5,-9.1,-3.7,3.7,9.1,14.5];ZC=4.55;HC=13.5
box('stone',-16.1,16.1,-.4,.14,-6.1,6.1,'d')
for x in XC:
    for z in(-ZC,ZC):column(x,z,HC-.14,.875,.14)
# walls of the passages: pale plaster, an oval picture above a carved panel, blind doors below
def oval(x,s,y,z,w,h,n):
    a=np.linspace(0,2*pi,41);u0,v0,u1,v1=R[n];X=x+s*.07
    for i in range(40):
        p=lambda t,k=1,X=X:(X,y+h/2*k*cos(t),z+s*-1*w/2*k*sin(t));t=lambda q:((u0+u1)/2+(u1-u0)/2*sin(q),(v0+v1)/2-(v1-v0)/2*cos(q));T=[(X,y,z),p(a[i+1]),p(a[i])];U=[((u0+u1)/2,(v0+v1)/2),t(a[i+1]),t(a[i])]
        if np.cross(np.subtract(T[1],T[0]),np.subtract(T[2],T[0]))[0]*s<0:T=[T[0],T[2],T[1]];U=[U[0],U[2],U[1]]
        tri('facade',T,U);A,B,C_,D=p(a[i],1,x),p(a[i+1],1,x),p(a[i+1]),p(a[i]);quad('stone',*((A,B,C_,D) if s*0==0 and np.dot(np.cross(np.subtract(B,A),np.subtract(C_,A)),(0,cos(a[i]),-s*sin(a[i])))>0 else (B,A,D,C_)))
k=0
for i,x in enumerate(XC):
    t=.72;L=3.25;box('plaster',x-t,x+t,.14,HC,-L,L,'dtlr')
    for z in(-1,1):box('plaster',x-t-.1,x+t+.1,.14,HC,min(z*L,z*(L-.62)),max(z*L,z*(L-.62)),'dt')
    for s in(-1,1):
        X=x+s*t;fc=lambda y0,y1,z0,z1,m='plaster',uv=None,d=0:quad(m,*(((X-s*d,y0,z1),(X-s*d,y0,z0),(X-s*d,y1,z0),(X-s*d,y1,z1)) if s>0 else ((X-s*d,y0,z0),(X-s*d,y0,z1),(X-s*d,y1,z1),(X-s*d,y1,z0))),uv=uv)
        if (i==0 and s<0) or (i==5 and s>0):fc(.14,HC,-L,L,'stone');continue
        fc(5.7,HC,-L,L);fc(.14,5.7,-L,-2.25);fc(.14,5.7,-.22,.22);fc(.14,5.7,2.25,L)
        for a,b in((-2.25,-.22),(.22,2.25)):
            fc(.14,5.7,a,b,d=.16);D=X-s*.16
            for q in[((X,.14,a),(D,.14,a),(D,5.7,a),(X,5.7,a)),((D,.14,b),(X,.14,b),(X,5.7,b),(D,5.7,b)),((D,5.7,a),(D,5.7,b),(X,5.7,b),(X,5.7,a))]:quad('plaster',*(q if s>0 else q[::-1]))
        n=str(k%2);k+=1;fc(6.55,8.55,-1.55,1.55,'facade',region('pan'+n),d=-.05);oval(X,s,10.75,0,1.75,2.25,'med'+n)
# beams and ceiling
box('stone',-15.45,15.45,HC-.02,HC+.5,-5.35,5.35,'fblrt')
for x in XC:box('stone',x-.8,x+.8,HC-.45,HC,-3.4,3.4,'t')
# architrave and frieze with the fighting horsemen, from the photo
sd=[region('ent',0,10.7/30.9)]*1;box('stone',-15.45,15.45,HC,16.25,-5.35,5.35,'dt',front=region('ent'),side=sd[0])
cornice(-15.45,15.45,-5.35,5.35,14.62,[(0,0),(.09,.0),(.09,.1),(0,.1)],top='stone')
for f in(1,-1):
    for i in range(17):x=-15.05+i*30.1/16;box('stone',x-.5,x+.5,16.2,16.36,min(f*5.35,f*6.2),max(f*5.35,f*6.2),'t')
for i in range(6):
    z=-4.95+i*9.9/5
    for s in(1,-1):box('stone',min(s*15.45,s*16.3),max(s*15.45,s*16.3),16.2,16.36,z-.5,z+.5,'t')
cornice(-15.45,15.45,-5.35,5.35,16.25,[(0,.04),(.95,.1),(.95,.5),(1.02,.55),(1.12,.72),(1.32,.9),(1.42,1.08)],tex='cor')
# steps up to the middle block, the wall behind them, and its own small cornice with brackets
for f in(1,-1):
    for s in(1,-1):
        for i in range(8):
            y=17.33+i*.33;a,b=s*4.4,s*(14.9-i*1.12) if i else s*15.1;z=5.35-i*.2;box('stone',min(a,b),max(a,b),y,y+.33,min(f*2,f*z),max(f*2,f*z),'d',top='copper')
box('stone',-14.3,14.3,17.3,20.05,-3.1,3.1,'dt')
def brackets(x0,x1,n,y,z,f,o=.42,w=.3):
    for i in range(n):
        x=x0+(x1-x0)*i/(n-1)
        for d in(-.2,.2):box('stone',x+d-w*.42,x+d+w*.42,y-.22,y,min(f*z,f*(z+o)),max(f*z,f*(z+o)),'t')
for f in(1,-1):brackets(-13.7,-5.6,6,20.05,3.1,f);brackets(5.6,13.7,6,20.05,3.1,f)
for s in(1,-1):
    for i in range(4):z=-2.6+i*5.2/3;box('stone',min(s*14.3,s*14.72),max(s*14.3,s*14.72),19.83,20.05,z-.3,z+.3,'t')
cornice(-14.3,14.3,-3.1,3.1,20.05,[(0,0),(.55,.03),(.55,.2),(.72,.36)])
box('stone',-4.4,4.4,17.3,20.75,-5.05,5.05,'dt',front=region('block'))
for f in(1,-1):brackets(-3.95,3.95,7,20.75,5.05,f,.45)
for s in(1,-1):
    for i in range(7):z=-4.5+i*1.5;box('stone',min(s*4.4,s*4.85),max(s*4.4,s*4.85),20.53,20.75,z-.3,z+.3,'t')
cornice(-4.4,4.4,-5.05,5.05,20.75,[(0,0),(.6,.03),(.6,.24),(.75,.4)],top='stone');box('stone',-4.45,4.45,21.15,21.75,-4.9,4.9,'d')
# the two gate houses in front, like small temples, and the open halls that join them to the gate
def windows(x0,z0,ax,s,y0,y1,w):   # a dark window with bars and a frame on a wall that looks along ax
    pos=lambda a,b,d:(x0+a,b,z0+s*d) if ax=='z' else (x0+s*d,b,z0+a)
    def slab(a0,a1,b0,b1,d,m,uv=None):
        q=[pos(a0,b0,d),pos(a1,b0,d),pos(a1,b1,d),pos(a0,b1,d)];n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));o=n[2]*s if ax=='z' else n[0]*s;quad(m,*(q if o>0 else [q[1],q[0],q[3],q[2]]),uv=uv)
    slab(-w/2-.14,w/2+.14,y0-.14,y1+.2,.03,'stone');slab(-w/2,w/2,y0,y1,.05,'facade',region('win'))
    for t in(-w/6,w/6):slab(t-.025,t+.025,y0,y1,.065,'ashlar')
    for t in np.linspace(y0,y1,5)[1:-1]:slab(-w/2,w/2,t-.025,t+.025,.065,'ashlar')
def house(s):
    x0,x1=(19.6,30.0) if s>0 else (-30.0,-19.6);z0,z1=7.6,22.9;h=7.0;c=(x0+x1)/2;box('stone',x0-.3,x1+.3,-.4,.25,z0-.3,z1+.3,'d');a,b=(x0+2.3,x1-.5) if s>0 else (x0+.5,x1-2.3)
    box('ashlar',a,b,.25,h+.25,z0+.5,z1-2.4,'dt');inn=a if s>0 else b
    for i in range(4):column(x0+.75+i*(x1-x0-1.5)/3,z1-.75,h,.52,.25)
    for i in range(1,5):column(x0+.75 if s>0 else x1-.75,z1-.75-i*(z1-z0-1.5)/4,h,.52,.25)
    for t in(-2.1,2.1):windows((a+b)/2+t,z1-2.4,'z',1,4.6,6.3,1.15);windows((a+b)/2+t,z1-2.4,'z',1,1.2,3.1,1.15)
    for z in(10.2,13.6,17,):windows(inn,z,'x',-s,4.6,6.3,1.15);windows(inn,z,'x',-s,.6 if z==13.6 else 1.2,3.1,1.15)
    y=h+.25;box('stone',x0,x1,y,y+1.55,z0,z1,'t',front=region('hent'),side=region('hent'));cornice(x0,x1,z0,z1,y+1.55,[(0,0),(.4,.05),(.4,.28),(.5,.36)],top='stone');y+=1.91;H=2.35;e=.5
    for z,f in((z1,1),(z0,-1)):
        T=[(x0-.1,y,z),(x1+.1,y,z),(c,y+H-.12,z)];T=T if f>0 else [T[1],T[0],T[2]];tri('stone',T,[(p[0]/8,-p[1]/8) for p in T])
        for q in((x0-e,x0-e+.0),(x1+e,x1+e)):pass
        # sloping mouldings
        for g in(1,-1):
            A,B=(c+g*((x1-x0)/2+e),y),(c,y+H);d=.34;o0,o1=(z+f*e,z-f*.02);n=np.array([-(B[1]-A[1]),B[0]-A[0]]);n=n/np.linalg.norm(n)*d*(1 if (B[0]-A[0])>0 else -1);A2,B2=(A[0]-n[0]*0,A[1]-d*0),(B[0],B[1])
            q=[(A[0],A[1],o0),(B[0],B[1],o0),(B[0],B[1]-d*1.15,o0),(A[0]-g*d*2.2,A[1],o0)];nn=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));quad('stone',*(q if nn[2]*f>0 else q[::-1]));q=[(A[0]-g*d*2.2,A[1],o0),(B[0],B[1]-d*1.15,o0),(B[0],B[1]-d*1.15,o1),(A[0]-g*d*2.2,A[1],o1)];nn=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));quad('stone',*(q if nn[1]<0 else q[::-1]))
        a_=np.linspace(0,2*pi,33);u0,v0,u1,v1=R['hmed'];r=.72;m=y+.98
        for i in range(32):
            p=lambda t:(c+f*r*sin(t),m+r*cos(t),z+f*.05);t=lambda q:((u0+u1)/2+(u1-u0)/2*sin(q),(v0+v1)/2-(v1-v0)/2*cos(q));tri('facade',[(c,m,z+f*.05),p(a_[i+1]),p(a_[i])],[((u0+u1)/2,(v0+v1)/2),t(a_[i+1]),t(a_[i])])
    for g in(1,-1):
        X=c+g*((x1-x0)/2+e);q=[(X,y,z1+e),(X,y,z0-e),(c,y+H,z0-e),(c,y+H,z1+e)];q=q if g>0 else q[::-1];L=np.hypot(X-c,H);uv=[(p[2]/4,(0 if p[0]==c else L)/4) for p in q];quad('copper',*q,uv=uv)
    # the hall
    x0,x1=(16.6,30.0) if s>0 else (-30.0,-16.6);z0,z1=-3.3,3.3;h=6.2;box('stone',x0-.2,x1+.2,-.4,.2,z0-.2,z1+.2,'d')
    for i in range(5):
        for z in(z0+.6,z1-.6):column(x0+.6+i*(x1-x0-1.2)/4,z,h,.46,.2)
    box('stone',x0,x1,h+.2,h+1.55,z0,z1,'t',front=region('hent'),side=region('hent',0,.5));cornice(x0,x1,z0,z1,h+1.55,[(0,0),(.35,.05),(.35,.25),(.45,.33)]);y=h+1.88;v=[(x0-.45,y,z1+.45),(x1+.45,y,z1+.45),(x1+.45,y,z0-.45),(x0-.45,y,z0-.45)];p,q=(x0+3,y+1.2,0),(x1-3,y+1.2,0);quad('copper',v[0],v[1],q,p);quad('copper',v[2],v[3],p,q);tri('copper',[v[1],v[2],q],[(a[2]/4,a[1]/4) for a in(v[1],v[2],q)]);tri('copper',[v[3],v[0],p],[(a[2]/4,a[1]/4) for a in(v[3],v[0],p)])
house(1);house(-1)
# ---- the horses and the paving from the older model
b=open(sys.argv[2],'rb').read();n=struct.unpack('<I',b[12:16])[0];O=json.loads(b[20:20+n]);B=b[28+n:];DT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};MX={5120:127,5121:255,5122:32767,5123:65535}
def acc(i):
    a=O['accessors'][i];v=O['bufferViews'][a['bufferView']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];d=np.dtype(DT[a['componentType']]);st=v.get('byteStride') or d.itemsize*w;o=v.get('byteOffset',0)+a.get('byteOffset',0);r=np.frombuffer(B[o:o+st*a['count']].ljust(st*a['count'],b'\0'),'u1').reshape(-1,st)[:,:d.itemsize*w].copy().view(d).reshape(-1,w)
    return r.astype('f8')/MX[a['componentType']] if a.get('normalized') else r
def img(i):v=O['bufferViews'][O['images'][O['textures'][i]['source'] if 'source' in O['textures'][i] else list(O['textures'][i]['extensions'].values())[0]['source']]['bufferView']];return bytes(B[v['byteOffset']:v['byteOffset']+v['byteLength']]),O['images'][i].get('mimeType')
OLD={}
for nd in O['nodes']:
    if nd['name']!='Paving':continue
    p=O['meshes'][nd['mesh']]['primitives'][0];at=p['attributes'];X=acc(at['POSITION'])*np.array(nd['scale'])+np.array(nd['translation']);OLD[nd['name']]=(X,acc(at['NORMAL']),acc(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else np.zeros((len(X),2)),acc(p['indices']).ravel().astype('u4'),O['materials'][p['material']]);print(nd['name'],X.min(0).round(2),X.max(0).round(2))
# ---- writing
J={'asset':{'version':'2.0','generator':'open-earth-3d pipeline/brandenburg.py','copyright':'Carvings and stone from a photo by Tobi 87, CC BY 3.0'},'extensionsUsed':['KHR_mesh_quantization','EXT_texture_webp'],'extensionsRequired':['KHR_mesh_quantization','EXT_texture_webp'],'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'textures':[],'images':[],'samplers':[{'magFilter':9729,'minFilter':9987}],'accessors':[],'bufferViews':[],'buffers':[{}]};BUF=bytearray()
def view(d,**k):
    BUF.extend(b'\0'*(-len(BUF)%4));J['bufferViews'].append({'buffer':0,'byteOffset':len(BUF),'byteLength':len(d),**k});BUF.extend(d);return len(J['bufferViews'])-1
def picture(d,mime='image/webp'):
    J['images'].append({'bufferView':view(d),'mimeType':mime});i=len(J['images'])-1;J['textures'].append({'sampler':0,**({'extensions':{'EXT_texture_webp':{'source':i}}} if 'webp' in mime else {'source':i})});return len(J['textures'])-1
webp=lambda im,q=84:cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()
def mesh(name,X,N,UV,I,mat):
    c=(X.min(0)+X.max(0))/2;s=np.abs(X-c).max();q=np.round((X-c)/s*32767).astype('<i2');n=np.round(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)*127).astype('i1');A=J['accessors'];k=len(A);z=len(q);J['materials'].append({'name':name,**mat})
    A.append({'bufferView':view(np.c_[q,np.zeros(z,'<i2')].astype('<i2').tobytes(),byteStride=8,target=34962),'componentType':5122,'normalized':True,'count':z,'type':'VEC3','min':q.min(0).tolist(),'max':q.max(0).tolist()});A.append({'bufferView':view(np.c_[n,np.zeros(z,'i1')].astype('i1').tobytes(),byteStride=4,target=34962),'componentType':5120,'normalized':True,'count':z,'type':'VEC3'});A.append({'bufferView':view(UV.astype('<f4').tobytes(),byteStride=8,target=34962),'componentType':5126,'count':z,'type':'VEC2'});A.append({'bufferView':view(I.astype('<u4').tobytes(),target=34963),'componentType':5125,'count':len(I),'type':'SCALAR'})
    J['meshes'].append({'name':name,'primitives':[{'attributes':{'POSITION':k,'NORMAL':k+1,'TEXCOORD_0':k+2},'indices':k+3,'material':len(J['materials'])-1}]});J['nodes'].append({'name':name,'mesh':len(J['meshes'])-1,'translation':c.tolist(),'scale':[float(s)]*3});J['scenes'][0]['nodes'].append(len(J['nodes'])-1);print(name,z,'corners',len(I)//3,'triangles')
IM=dict(stone=STONE,facade=AT,plaster=PLA,copper=CU,column=COL,ashlar=ASH);NM=dict(stone='Elbe sandstone',facade='Carved sandstone',plaster='Plaster',copper='Copper roof',column='Columns',ashlar='Ashlar')
for k,(p,t,n) in P.items():
    X,T,N=np.concatenate(p),np.concatenate(t),np.concatenate(n);u,i=np.unique(np.c_[X.round(4),T.round(5),N.round(3)],axis=0,return_inverse=True);i=i.ravel();f=i.reshape(-1,3);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])].ravel();_,fi=np.unique(f,return_index=True);o=f[np.sort(fi)];r=np.empty(len(u),int);r[o]=np.arange(len(o));u=u[o];mesh(NM[k],u[:,:3],u[:,5:],u[:,3:5],r[f],{'pbrMetallicRoughness':{'baseColorTexture':{'index':picture(webp(IM[k]))},'metallicFactor':0,'roughnessFactor':.62 if k=='copper' else .9}})
for k,(X,N,T,I,mat) in OLD.items():
    mat=json.loads(json.dumps({a:v for a,v in mat.items() if a!='name'}))
    for q in(mat['pbrMetallicRoughness']['baseColorTexture'],mat['normalTexture']):q['index']=picture(*img(q['index']))
    X=X*np.array([.86,1,1])+np.array([0,0,6.])
    mesh(k,X,N,T,I,mat)
import os,hashlib;h=hashlib.md5(open(quadriga.__file__,'rb').read()).hexdigest()[:8];f=f'{sys.argv[3]}.{h}.npz'   # the sculptures take a while: kept until quadriga.py changes
if not os.path.exists(f):np.savez(f,**dict(zip('XNTI',quadriga.build())))
X,N,T,I=[np.load(f)[k] for k in'XNTI'];mesh('Green copper',X+np.array([0,21.78,1.]),N,T,I,{'pbrMetallicRoughness':{'baseColorTexture':{'index':picture(webp(quadriga.patina(),88))},'metallicFactor':.15,'roughnessFactor':.6}})
J['buffers'][0]['byteLength']=len(BUF);BUF.extend(b'\0'*(-len(BUF)%4));j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(sys.argv[3],'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(BUF))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(BUF),0x004E4942)+BUF);print(len(BUF)//1024,'KB')
if len(sys.argv)>4:cv2.imwrite(sys.argv[4],np.vstack([AT,np.hstack([cv2.resize(STONE,(512,512)),ASH,cv2.resize(COL,(512,512)),cv2.resize(CU,(512,512))])]))
