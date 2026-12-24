# photos taken a few metres apart may have been matched the wrong way round: try each nearby photo on each camera and keep what fits the colours best
import sys,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as TP
from scipy.optimize import linear_sum_assignment as lsa
from cam import Cams
R=sys.argv[1];z=dict(np.load(R+'/pose.npz'))
if z['named']:print('names known');sys.exit()
c=Cams(R,1);V=np.load(R+'/mesh.npz')['V'];rng=np.random.default_rng(0);Q=V[rng.choice(len(V),60000,replace=False)];S=float(c.S);W=640;sc=W/c.w0;n=c.n
IM=list(TP(6).map(lambda i:cv2.cvtColor(cv2.GaussianBlur(c.img(i,W),(0,0),1.5),cv2.COLOR_BGR2LAB).astype('f4'),range(n)));h=IM[0].shape[0]
def vis(i):
    x,y,d=c.proj(i,V,sc);ok=(d>0)&(x>=0)&(x<W)&(y>=0)&(y<h);D=np.full((h,W),1e6,'f4');np.minimum.at(D,(y[ok].astype(int),x[ok].astype(int)),d[ok].astype('f4'));D=cv2.erode(D,np.ones((3,3)))
    x,y,d=c.proj(i,Q,sc);ok=(d>0)&(x>=0)&(x<W)&(y>=0)&(y<h);k=np.nonzero(ok)[0];xi,yi=x[k].astype(int),y[k].astype(int);g=d[k]<D[yi,xi]+.25/S;return k[g],xi[g],yi[g]
VS=list(TP(4).map(vis,range(n)));near=np.linalg.norm(z['EP'][:,None]-z['EG'][None],axis=2);as_=np.arange(n);gr=lambda a:a-np.median(a,0)
for it in range(4):
    CO=np.full((n,len(Q),3),np.nan,'f4')
    for i in range(n):k,x,y=VS[i];CO[i,k]=gr(IM[as_[i]][y,x])
    import warnings;warnings.simplefilter('ignore');md=np.nanmedian(CO,0);cost=np.full((n,n),1e3)
    for i in range(n):
        k,x,y=VS[i]
        for f in np.nonzero(near[i]<max(6,np.sort(near[i])[3]))[0]:cost[i,f]=np.nanmean(np.minimum(np.abs(gr(IM[f][y,x])-md[k]).sum(1),60))
    new=lsa(cost)[1];ch=(new!=as_).sum();print('round',it,'changed',ch,'mean misfit',cost[np.arange(n),new].mean().round(2));as_=new
    if not ch:break
f=cost[np.arange(n),as_];ok=f<min(100,np.median(f)*2.2);z['files']=z['files'][as_]
for k in('C','RW','files','EP','EG'):z[k]=z[k][ok]
np.savez(R+'/pose.npz',**z);print('kept',ok.sum(),'of',n);print('swapped in all',(as_!=np.arange(n)).sum(),'worst',np.sort(f)[-4:].round(1))
