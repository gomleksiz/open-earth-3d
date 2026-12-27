# fromobj.py UNDIR NAME DB GEO OUT : painted mesh (.obj, 3 pages) -> one atlas + metres, for glb.py
import sys,struct,sqlite3,numpy as np,cv2
U,N,DB,GEO,OUT=sys.argv[1:6]
# where on Earth: each photo has its GPS place, and its place in the model
f=open(GEO+'/images.bin','rb');n=struct.unpack('<Q',f.read(8))[0];cam={}
for _ in range(n):
    d=struct.unpack('<idddddddi',f.read(64));nm=b''
    while (c:=f.read(1))!=b'\0':nm+=c
    k=struct.unpack('<Q',f.read(8))[0];f.seek(k*24,1);w,x,y,z=d[1:5]
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);cam[nm.decode()]=-R.T@np.array(d[5:8])
q=sqlite3.connect(f'file:{DB}?mode=ro',uri=True);cols=[r[1] for r in q.execute('pragma table_info(pose_priors)')];key='corr_data_id' if 'corr_data_id' in cols else 'image_id'
g={a:np.frombuffer(b,float) for a,b in q.execute(f'select i.name,p.position from pose_priors p join images i on i.image_id=p.{key}')}
k=[a for a in cam if a in g];C=np.array([cam[a] for a in k]);G=np.array([g[a] for a in k]);la=np.radians(G[0,0]);e2=.00669438;s=1-e2*np.sin(la)**2;mx=np.radians(1)*6378137/np.sqrt(s)*np.cos(la);my=np.radians(1)*6378137*(1-e2)/s**1.5
o=np.array([np.median(G[:,1]-C[:,0]/mx),np.median(G[:,0]-C[:,1]/my)]);err=np.hypot((G[:,1]-o[0])*mx-C[:,0],(G[:,0]-o[1])*my-C[:,1]);print('photos',len(k),'origin',o,'gps misfit m median',np.median(err).round(2),'max',err.max().round(2))
V=[];T=[];F=[];pg=0;P=[]
for l in open(f'{U}/{N}.obj'):
    if l.startswith('v '):V.append(l.split()[1:4])
    elif l.startswith('vt '):T.append(l.split()[1:3])
    elif l.startswith('usemtl'):pg=int(l.split('_')[-1])
    elif l.startswith('f '):F.append([a.split('/')[:2] for a in l.split()[1:4]]);P.append(pg)
V=np.array(V,float);T=np.array(T,float);F=np.array(F,int)-1;P=np.array(P);im=[cv2.imread(f'{U}/{N}_material_0{i}_map_Kd.jpg') for i in range(P.max()+1)];S=4096
orange=[(np.abs(i.astype(int)-[39,127,255]).max(2)<14).astype('uint8') for i in im]
uv=T[F[:,:,1]];px=np.clip((uv.mean(1)*[1,-1]+[0,1])*S,0,S-1).astype(int);bad=np.ptp(uv,axis=1).max(1)*S<.01;col=np.array([im[p][y,x] for p,(x,y) in zip(P,px)])
z=V[F[:,:,0]].mean(1);low=z[:,2]<np.percentile(V[:,2],5)+2.5;grey=np.median(col[low&~bad],0);print('faces',len(F),'unpainted',bad.sum(),'ground colour',grey)
A=np.zeros((2*S,2*S,3),'uint8');A[:]=grey.astype('uint8')
for i,m in enumerate(im):
    orange[i][-90:,:160]=1;k=1-cv2.dilate(orange[i],np.ones((3,3),'uint8'));m=m*k[...,None];a=m.astype('f4');w=k.astype('f4');out=a.copy();h=w>0   # spread the paint past the edge of each piece, so no orange shows at the seams
    for r in (3,7,17,41):
        b=cv2.blur(a,(r,r));c=cv2.blur(w,(r,r));t=(~h)&(c>1e-3);out[t]=b[t]/c[t][:,None];h|=t
    out[~h]=grey;A[(i//2)*S:(i//2+1)*S,(i%2)*S:(i%2+1)*S]=out.clip(0,255)
off=np.c_[P%2,P//2];uv=(np.stack([uv[...,0],1-uv[...,1]],-1)+off[:,None])/2;uv[bad]=[.9,.9]
key=np.c_[F[:,:,0].ravel(),np.round(uv.reshape(-1,2)*65535).astype(int)];u,inv=np.unique(key,axis=0,return_inverse=True);X=V[u[:,0]]
np.savez(OUT+'.npz',X=X,UV=u[:,1:]/65535,G=np.ones((len(X),3)),F=inv.reshape(-1,3).astype('u4'),o=o);cv2.imwrite(OUT+'.png',cv2.resize(A,(4096,4096),interpolation=cv2.INTER_AREA));print('corners',len(X),X.min(0).round(1),X.max(0).round(1))
