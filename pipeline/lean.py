import sys; sys.path.insert(0,'code'); from grade import *
m=np.load('sf/m.npz'); h=np.where(m['bld'],m['d']-G['dtm'],0); s=3
img=np.asarray(A).astype('f4').mean(2); gy,gx=np.gradient(nd.gaussian_filter(img,.8)); E1=np.hypot(gx,gy); E1=np.minimum(E1,np.percentile(E1,97)); E1-=E1.mean()
d=np.where(m['bld'],m['d'],G['dtm']); ee=(nd.maximum_filter(d,5)-nd.minimum_filter(d,5)>2)&m['bld']&(h>6); ee&=nd.binary_dilation(~m['bld'],iterations=7)|True
yy,xx=np.nonzero(ee); pick=np.random.default_rng(0).choice(len(yy),min(60000,len(yy)),replace=False); yy,xx=yy[pick],xx[pick]; hh=nd.maximum_filter(h,5)[yy,xx]
def sc(kx,ky):
    a,b=kx*hh,ky*hh; X_,Y_=X[yy,xx]+a,Y[yy,xx]+b; e=X_*np.cos(t)+Y_*np.sin(t); q=-X_*np.sin(t)+Y_*np.cos(t)
    u=(e0+(e*np.cos(conv)-q*np.sin(conv))*.9996-lo0)/.6-.5; v=(la0+720-n0-(e*np.sin(conv)+q*np.cos(conv))*.9996)/.6-.5; return float(nd.map_coordinates(E1,[v,u],order=1).mean())
r=[(sc(a,b),a,b) for a in np.arange(-.4,.41,.05) for b in np.arange(-.4,.41,.05)]; _,a0,b0=max(r); r2=[(sc(a,b),a,b) for a in np.arange(a0-.05,a0+.051,.01) for b in np.arange(b0-.05,b0+.051,.01)]
print('best',max(r2),'zero',sc(0,0),'check X rot',abs(E[5,9]-(X[5,9]*np.cos(t)+Y[5,9]*np.sin(t)))); k=max(r2); np.save('sf/lean.npy',k)
