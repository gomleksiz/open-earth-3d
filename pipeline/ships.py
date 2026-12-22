# vessels_fleet.glb -> five ships with their waterline at y=0 and bow to +z, some detail added.  usage: ships.py fleet.glb out.glb out.json
import sys,json,struct,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from packglb import pack
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3}[a['type']]; t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]; return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
T=[];N=[];M=[]
def nrm(t): q=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-12; return np.repeat(q[:,None],3,1)
for p in j['meshes'][0]['primitives']:
    P=acc(p['attributes']['POSITION']); I=acc(p['indices']).reshape(-1,3) if 'indices' in p else np.arange(len(P)).reshape(-1,3); T.append(P[I]); N.append(acc(p['attributes']['NORMAL'])[I] if 'NORMAL' in p['attributes'] else nrm(P[I])); M+=[p['material']]*len(I)
T=np.concatenate(T).astype('f8'); N=np.concatenate(N).astype('f8'); M=np.array(M); C=T.mean(1)
MAT=[(m['name'],m['pbrMetallicRoughness']['baseColorFactor'][:3]) for m in j['materials']]+[('Lifeboat orange',[.85,.16,.02]),('Teak deck',[.36,.2,.09])]; K={a:i for i,(a,_) in enumerate(MAT)}
class Ship:
    def __init__(s,sel,z,dy=0): s.t=T[sel]-[0,-dy,z]; s.n=N[sel].copy(); s.m=M[sel].copy()
    def add(s,t,m,n=None): t=np.asarray(t,'f8'); s.t=np.r_[s.t,t]; s.n=np.r_[s.n,nrm(t) if n is None else n]; s.m=np.r_[s.m,np.full(len(t),K[m])]
    def box(s,x0,x1,y0,y1,z0,z1,m):
        v=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]); s.add(v[[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]],m)
    def egg(s,c,r,m,a=8,h=5):
        f=lambda i,k:np.array([np.sin(np.pi*i/h)*np.cos(2*np.pi*k/a),np.cos(np.pi*i/h),np.sin(np.pi*i/h)*np.sin(2*np.pi*k/a)]); q=[]
        for i in range(h):
            for k in range(a): A,B_,D,E=f(i,k),f(i,k+1),f(i+1,k),f(i+1,k+1); i<h-1 and q.append([A,E,D]); i>0 and q.append([A,B_,E])
        q=np.array(q); s.add(q*r+c,m,q/np.linalg.norm(q,axis=2,keepdims=True))
S={}
c=Ship(C[:,2]<75,0); hull=c.t[(c.m==K['Hull White'])&(np.abs(c.t[:,:,1]).max(1)<14)].copy()
def side(y,z):      # half width of the hull: edges of its triangles crossing this height
    P=np.concatenate([hull[:,[0,1]],hull[:,[1,2]],hull[:,[2,0]]]); u=(P[:,0,1]-y)*(P[:,1,1]-y)<0; P=P[u]; f=((y-P[:,0,1])/(P[:,1,1]-P[:,0,1]))[:,None]; Q=P[:,0]+(P[:,1]-P[:,0])*f; Q=Q[Q[:,0]>0]; o=np.argsort(Q[:,2]); return np.interp(z,Q[o,2],Q[o,0])
g=c.t[c.m==K['Glass']]; strips=sorted({(round(t[:,1].min(),1),round(t[:,1].max(),1),round(np.abs(t[:,0]).max(),1)) for t in g if np.ptp(t[:,0])<.1})
for y0,y1,x in strips:
    q=g[(abs(np.abs(g[:,:,0]).max(1)-x)<.1)&(g[:,:,1].min(1)>y0-.1)&(g[:,:,1].max(1)<y1+.1)]; a,e=q[:,:,2].min(),q[:,:,2].max()
    for X in(-1,1):
        for z in np.arange(a+3,e-1,3.2): c.box(min(X*x,X*(x+.35)),max(X*x,X*(x+.35)),y0-.1,y1+.1,z-.12,z+.12,'Hull White')      # balcony walls
        c.box(min(X*(x+.3),X*(x+.4)),max(X*(x+.3),X*(x+.4)),y0-.1,y0+.75,a,e,'Steel')      # rails
for y in(3.2,5.6):
    for z in np.arange(-52,52,2.6):
        w=side(y,np.array([z-.35,z+.35])); h=side(y+.8,np.array([z-.35,z+.35]))
        for X in(-1,1): p=[[X*(w[0]+.05),y,z-.35],[X*(w[1]+.05),y,z+.35],[X*(h[1]+.05),y+.8,z+.35],[X*(h[0]+.05),y+.8,z-.35]]; p=p if X<0 else p[::-1]; c.add([[p[0],p[1],p[2]],[p[0],p[2],p[3]]],'Glass')
low=strips[0]; 
for z in np.arange(-30,34,9.):
    for X in(-1,1): c.egg([X*(low[2]+1.3),low[0]-1.1,z],[1.25,1.1,3.6],'Lifeboat orange'); c.box(X*(low[2]+1.3)-.08,X*(low[2]+1.3)+.08,low[0]-.6,low[0]+1.6,z-2.2,z-2.,'Steel'); c.box(X*(low[2]+1.3)-.08,X*(low[2]+1.3)+.08,low[0]-.6,low[0]+1.6,z+2.,z+2.2,'Steel')
S['cruise']=c
r=Ship((C[:,2]>75)&(C[:,2]<130)&(C[:,1]>-3),100); r.t=r.t[r.t[:,:,1].max(1)>-9]; r.box(-3.4,3.4,2.5,2.56,-8.8,-2.2,'Teak deck'); S['research']=r
for X in(-3.55,3.5): r.box(X,X+.05,3.4,3.46,-8.8,8.8,'Steel'); [r.box(X,X+.05,2.5,3.4,z,z+.05,'Steel') for z in np.arange(-8.8,8.9,2.2)]
S['survey']=Ship((C[:,2]>130)&(C[:,2]<165),150,.4)
f=(C[:,2]>165)&(C[:,1]>-1.6)&(C[:,2]<190); S['fisher']=Ship(f,180,.4)
sub=(C[:,2]>165)&~f; q=Ship(sub,215,10); sail=(q.t[:,:,2].min(1)>-3)&(q.t[:,:,2].max(1)<6)&(q.t[:,:,1].min(1)>2.5); q.t[sail,:,1]-=2.2; hx=q.m==K['Hull Dark']
q.box(-.35,.35,1.9,2.05,-22,20,'Dark Grey'); q.box(-2.6,2.6,3.6,3.8,1.2,3.6,'Hull Dark'); S['sub']=q
def save(path,L):
    bin_=b'';G=dict(asset=dict(version='2.0',generator='open-earth-3d ships.py'),scene=0,scenes=[dict(nodes=list(range(len(L))))],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[dict(name=a,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[*c_,1],metallicFactor=.1,roughnessFactor=.5)) for a,c_ in MAT])
    def put(a,ty,ct,**k):
        nonlocal bin_; bin_+=b'\0'*(-len(bin_)%4); G['bufferViews'].append(dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes)); bin_+=a.tobytes(); G['accessors'].append(dict(bufferView=len(G['bufferViews'])-1,componentType=ct,count=len(a),type=ty,**k)); return len(G['accessors'])-1
    for i,(k,s) in enumerate(L.items()):
        pr=[]
        for m in np.unique(s.m):
            u=s.m==m; X=np.c_[s.t[u].reshape(-1,3).round(3),s.n[u].reshape(-1,3).round(2)].astype('f4'); V,I=np.unique(X,axis=0,return_inverse=True); I=I.ravel().astype('u4'); p=np.ascontiguousarray(V[:,:3]); pr.append(dict(attributes=dict(POSITION=put(p,'VEC3',5126,min=p.min(0).tolist(),max=p.max(0).tolist()),NORMAL=put(np.ascontiguousarray(V[:,3:]),'VEC3',5126)),indices=put(I,'SCALAR',5125),material=int(m)))
        G['meshes'].append(dict(name=k,primitives=pr)); G['nodes'].append(dict(name=k,mesh=i)); print(k,len(s.t),'triangles',s.t.reshape(-1,3).min(0).round(1),s.t.reshape(-1,3).max(0).round(1))
    bin_+=b'\0'*(-len(bin_)%4); G['buffers']=[dict(byteLength=len(bin_))]; h=json.dumps(G,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(path,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(h)+len(bin_),len(h),0x4E4F534A)+h+struct.pack('<II',len(bin_),0x4E4942)+bin_)
save(sys.argv[2],S); open(sys.argv[3],'w').write(pack(sys.argv[2]))
