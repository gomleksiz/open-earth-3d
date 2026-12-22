import numpy as np
from scipy import ndimage as nd
from PIL import Image
P=np.load('sf/p.npy',mmap_mode='r'); H=320; R=0.25; N=int(2*H/R)
x,y,z,c=[np.asarray(P[:,i]) for i in range(4)]; rn=np.asarray(P[:,4]); nr=np.asarray(P[:,5]); I=np.asarray(P[:,6])
M=(abs(x)<H)&(abs(y)<H)&(c!=7)&(c!=18)&(z>5)
x,y,z,c,rn,nr,I=[a[M] for a in(x,y,z,c,rn,nr,I)]
i=((H-y)/R).astype(int).clip(0,N-1);j=((x+H)/R).astype(int).clip(0,N-1);k=i*N+j
def fill(a):
    idx=nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True);return a[tuple(idx)]
g=c==2
def mx(k,z,f=np.maximum,init=-np.inf):
    a=np.full(N*N,init,'f4'); f.at(a,k,z); a[~np.isfinite(a)]=np.nan; return a.reshape(N,N)
dsm0=mx(k,z); 
s=np.bincount(k[g],z[g],N*N);n=np.bincount(k[g],minlength=N*N)
with np.errstate(all='ignore'): dtm=(s/n).reshape(N,N).astype('f4')
print('empty dsm',np.isnan(dsm0).mean(),'dtm',np.isnan(dtm).mean())
dtm=nd.gaussian_filter(fill(dtm),4); dsm=fill(dsm0)
cnt=np.bincount(k,minlength=N*N).reshape(N,N)
mult=np.bincount(k,(nr>1),N*N).reshape(N,N)
low=mx(k,z,np.minimum,np.inf)
inten=np.bincount(k,I,N*N).reshape(N,N)/np.maximum(cnt,1)
np.savez('sf/r.npz',dsm=dsm,dtm=dtm,cnt=cnt,mult=mult,low=low,inten=inten)
def shade(a):
    gy,gx=np.gradient(a,R); nz=1/np.sqrt(gx**2+gy**2+1); return np.clip((-gx*-.5+gy*.5*1+.7)*nz,0,1)
Image.fromarray((shade(dsm)*255).astype('u1')).resize((1280,1280)).save('sf/shade.png')
m=nd.uniform_filter(mult.astype(float),5)/np.maximum(nd.uniform_filter(cnt.astype(float),5),1e-3)
h=dsm-dtm
rgb=np.dstack([np.clip(h/60,0,1),np.clip(m,0,1)*(h>2),np.clip(inten/np.nanpercentile(inten,98),0,1)])
Image.fromarray((rgb*255).astype('u1')).resize((1280,1280)).save('sf/feat.png')
print('nDSM pct',np.percentile(h,[1,50,90,99,100]),'terrain',dtm.min(),dtm.max())
