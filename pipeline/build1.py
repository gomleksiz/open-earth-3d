# rotate to street grid, rasterise, segment -> sf/g.npz, sf/seg.png
import numpy as np
from scipy import ndimage as nd
from PIL import Image
r=np.load('sf/r.npz'); R=.25
h=r['dsm']-r['dtm']; gy,gx=np.gradient(nd.median_filter(r['dsm'],3)); mag=np.hypot(gx,gy)
m=nd.binary_opening(h>6,iterations=4); e_=m&~nd.binary_erosion(m); yy,xx=np.nonzero(e_); xx=xx-xx.mean(); yy=yy-yy.mean()
def sc(a):
    t=np.radians(a); u=xx*np.cos(t)+yy*np.sin(t); v=-xx*np.sin(t)+yy*np.cos(t)
    return sum((np.bincount(((q-q.min())/2).astype(int)).astype(float)**2).sum() for q in(u,v))
A=np.arange(-44,45,.25); A=A[abs(A)>.6]; ang=A[np.argmax([sc(a) for a in A])]
print('street-grid angle (image frame)',ang)
P=np.load('sf/p.npy',mmap_mode='r'); H=230; N=int(2*H/R)
P=np.asarray(P); P=P[(P[:,3]!=7)&(P[:,3]!=18)&(P[:,2]>5)]
t=np.radians(ang); ct,st=np.cos(t),np.sin(t)   # image y is down => rotate world by +ang
x=P[:,0]*ct-P[:,1]*st; y=P[:,0]*st+P[:,1]*ct
M=(abs(x)<H)&(abs(y)<H); x,y,P=x[M],y[M],P[M]; z=P[:,2]; g=P[:,3]==2; nr=P[:,5]
i=((H-y)/R).astype(int).clip(0,N-1); j=((x+H)/R).astype(int).clip(0,N-1); k=i*N+j
def fill(a): return a[tuple(nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True))]
d=np.full(N*N,-np.inf,'f4'); np.maximum.at(d,k,z); d[~np.isfinite(d)]=np.nan; dsm=fill(d.reshape(N,N))
gc=np.bincount(k[g],minlength=N*N).reshape(N,N).astype(float); gz=np.bincount(k[g],z[g],N*N).reshape(N,N)
w=nd.gaussian_filter(gc,1.3); dt=np.where(w>1e-3,nd.gaussian_filter(gz,1.3)/np.maximum(w,1e-9),np.nan); dtm=nd.gaussian_filter(fill(dt),1).astype('f4')
cnt=np.bincount(k,minlength=N*N).reshape(N,N).astype(float); mu=np.bincount(k,nr>1,N*N).reshape(N,N)
I=(np.bincount(k,P[:,6],N*N).reshape(N,N)/np.maximum(cnt,1)); I=np.where(cnt>0,I,np.nan); I=fill(I)
h=dsm-dtm; mf=nd.uniform_filter(mu,7)/np.maximum(nd.uniform_filter(cnt,7),1e-6)
rough=np.sqrt(np.maximum(nd.uniform_filter(dsm.astype(float)**2,5)-nd.uniform_filter(dsm.astype(float),5)**2,0))
lap=nd.uniform_filter(abs(dsm-nd.median_filter(dsm,5)),7)
gd=nd.uniform_filter(gc,9)       # ground returns seen beneath => porous => tree
ob=h>2
smooth=(lap<.12)&ob
bld=nd.binary_opening(smooth&(mf<.55),iterations=4); lab,n=nd.label(bld); sz=np.bincount(lab.ravel())
bld=(sz>400)[lab]&bld                                  # >25 m2 of planar roof
bld=nd.binary_dilation(bld,iterations=8,mask=ob&~((gd>.15)&(mf>.35)&(lap>.12)))
rest=ob&~bld
lab,n=nd.label(rest); ring=np.zeros(n+1)
sl=nd.find_objects(lab)
veg=np.zeros_like(ob)
for q,s in enumerate(sl,1):
    s2=tuple(slice(max(a.start-2,0),a.stop+2) for a in s); m=lab[s2]==q; A=m.sum()
    if A<16: continue
    out=nd.binary_dilation(m,iterations=2)&~m; enc=bld[s2][out].mean()
    G=(gd[s2][m]>.05).mean(); hh=np.median(h[s2][m])
    if enc>.6 or (G<.25 and enc>.25) or G<.08: bld[s2]|=m
    elif mf[s2][m].mean()>.22 and hh<30: veg[s2]|=m
wall=veg&nd.binary_dilation(bld,iterations=14)&(gd<.08)&(mf<.5)&(h>3); veg&=~wall; bld|=wall
thin=veg&~nd.binary_opening(veg,iterations=3)&nd.binary_dilation(bld,iterations=8); veg&=~thin; bld|=thin&(h>4)
bld=nd.binary_fill_holes(nd.binary_closing(bld,iterations=2)&ob) & ob
lab,n=nd.label(bld); sz=np.bincount(lab.ravel()); bld&=(sz>240)[lab]; veg&=~bld; veg=nd.binary_opening(veg,iterations=1); lab,n=nd.label(veg); sz=np.bincount(lab.ravel()); veg&=(sz>40)[lab]
print('bld',bld.mean(),'veg',veg.mean())
np.savez('sf/g.npz',dsm=dsm,dtm=dtm,bld=bld,veg=veg,I=I,gd=gd,mf=mf,ang=ang,H=H,R=R)
np.save('sf/pr.npy',np.c_[x,y,z,P[:,3],nr][(P[:,3]!=2)].astype('f4'))
gy,gx=np.gradient(dsm,R); sh=np.clip((gx*.5+gy*.5+.7)/np.sqrt(gx**2+gy**2+1),0,1)*.8+.2
c=np.where(bld[...,None],[1,.7,.45],np.where(veg[...,None],[.4,1,.4],[.7,.75,.9]))
Image.fromarray((c*sh[...,None]*255).astype('u1')).resize((1200,1200),3).save('sf/seg.png')
