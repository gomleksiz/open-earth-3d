import json,re,sys,glob,os,numpy as np
from PIL import Image
from scipy.optimize import linear_sum_assignment as lsa
R=sys.argv[1]
s=json.load(open(R+'/2_sfm/sfm.json'))
C=np.array([[float(x) for x in p['pose']['transform']['center']] for p in s['poses']])
M=np.array([[float(x) for x in p['pose']['transform']['rotation']] for p in s['poses']]).reshape(-1,3,3)  # row i of file
fs=sorted(glob.glob(R+'/1_uav_images/*'));G=[];ang=[]
for f in fs:
    x=open(f,'rb').read(60000).decode('latin1')
    g=lambda k:float(re.search(r'drone-dji:%s="([^"]+)"'%k,x)[1])
    e=Image.open(f).getexif().get_ifd(0x8825);d=lambda v:float(v[0])+float(v[1])/60+float(v[2])/3600
    G.append([d(e[4])*(-1 if e[3]=='W' else 1),d(e[2])*(-1 if e[1]=='S' else 1),g('RelativeAltitude')]);ang.append([g('GimbalYawDegree'),g('GimbalPitchDegree')])
G=np.array(G);ang=np.radians(ang);o=G.mean(0)
E=np.c_[(G[:,0]-o[0])*111320*np.cos(np.radians(o[1])),(G[:,1]-o[1])*110574,G[:,2]-o[2]]
look=np.c_[np.sin(ang[:,0])*np.cos(ang[:,1]),np.cos(ang[:,0])*np.cos(ang[:,1]),np.sin(ang[:,1])]
print('gps span',np.ptp(E,0).round(1),'poses',np.ptp(C,0).round(2),len(fs),len(C))
P=C-C.mean(0);from scipy.spatial.transform import Rotation as Ro
def fit(A,B,w=None):
    ma,mb=np.median(A,0) if 0 else A.mean(0),B.mean(0);U,D,Vt=np.linalg.svd((B-mb).T@(A-ma));F=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]);Z=U@F@Vt
    S=(D*np.diag(F)).sum()/((A-ma)**2).sum();return S,Z,mb-S*Z@ma
if 'views' in s:   # the file names are known: no guessing
    nm={v['poseId']:re.split(r'[\\/]',v['path'])[-1] for v in s['views']};ix={os.path.basename(f):k for k,f in enumerate(fs)};j=np.array([ix[nm[p['poseId']]] for p in s['poses']]);S,Z,T=fit(P,E[j])
    for _ in range(12):e=np.linalg.norm(S*P@Z.T+T-E[j],axis=1);k=e<=np.quantile(e,.75);S,Z,T=fit(P[k],E[j][k])
    e=np.linalg.norm(S*P@Z.T+T-E[j],axis=1);res=[(np.median(e),e.max(),S,Z,T,j)];print('named',res[0][:2])
else:
    Ue,De,Ve=np.linalg.svd(E,full_matrices=False);Up,Dp,Vp=np.linalg.svd(P,full_matrices=False);res=[]
    for sg in np.ndindex(2,2,2):
        Z=Ve.T@np.diag([1-2*q for q in sg])@Vp
        if np.linalg.det(Z)<0:continue
        S=(De/Dp).mean();T=np.zeros(3);j=None
        for it in range(60):
            X=S*P@Z.T+T;_,j2=lsa(((X[:,None]-E[None])**2).sum(2))
            if j is not None and(j2==j).all():break
            j=j2;S,Z,T=fit(P,E[j])
        e=np.linalg.norm(S*P@Z.T+T-E[j],axis=1);res.append((np.median(e),e.max(),S,Z,T,j))
    res.sort(key=lambda r:r[0]);print([(r[0].round(2),r[1].round(2)) for r in res])
_,_,S,Z,T,j=res[0];conv=0;fw=M[:,:,2];X=S*P@Z.T+T
right=M[:,:,0]@Z.T;print('camera right tilt (deg) max',np.degrees(np.arcsin(np.abs(right[:,2]))).max().round(2),'| cameras looking down (deg) median',np.degrees(np.arcsin(-(fw@Z.T)[:,2])).round(0)[:12])
look=fw@Z.T
r=np.linalg.norm(X-E[j],axis=1);a=np.degrees(np.arccos(np.clip(((fw@Z.T)*look[j]).sum(1),-1,1)))
print('scale',S,'position miss m: median',np.median(r).round(2),'max',r.max().round(2),'| look miss deg: median',np.median(a).round(2),'max',a.max().round(2))
I=s['intrinsics'][0]
np.savez(R+'/pose.npz',named='views' in s,EP=S*P@Z.T+T,EG=E[j],C=C,RW=(M.transpose(0,2,1) if conv==0 else M),files=np.array([os.path.basename(fs[k]) for k in j]),S=S,Z=Z,T=T-S*Z@C.mean(0),o=o,wh=np.array([int(I['width']),int(I['height'])]),f=float(I['pxFocalLength']),pp=np.array([float(v) for v in I['principalPoint']]),k=np.array([float(v) for v in I['distortionParams']]))
