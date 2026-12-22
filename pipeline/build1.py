# one tile in the shared street grid: rasterise, segment -> sf/g.npz, sf/seg.png. Run inside tiles/<i>_<j>.
import sys,os; sys.path.insert(0,'../../code'); from area import D as AR; import numpy as np
from scipy import ndimage as nd
from PIL import Image
R=.25; H=250; N=int(2*H/R); ang=-9.   # 20 m overlap on every side; build3 trims to 230
P=np.load('sf/p.npy'); P=P[(P[:,2]>-3)]
for e,n,az,l,w,zz in AR.get('skip',[]):      # a separate landmark model stands here: leave out its laser points (centre E N, bearing, half length, half width, above z)
    ti,tj=map(int,os.path.basename(os.getcwd()).split('_')); t=np.radians(ang); X=P[:,0]+460*ti; Y=P[:,1]+460*tj; E=X*np.cos(t)+Y*np.sin(t)-e; Q=-X*np.sin(t)+Y*np.cos(t)-n; a=np.radians(az); u=E*np.sin(a)+Q*np.cos(a); v=E*np.cos(a)-Q*np.sin(a)
    q=(abs(u)<l)&(abs(v)<w)&(P[:,2]>zz)&(P[:,3]!=2); print('landmark points left out',q.sum()); P=P[~q]
x,y,z=P[:,0],P[:,1],P[:,2]; g=np.isin(P[:,3],(2,9)); TM=AR.get('maxtree',32); nr=P[:,5]
i=((H-y)/R).astype(int).clip(0,N-1); j=((x+H)/R).astype(int).clip(0,N-1); k=i*N+j
def fill(a): return a[tuple(nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True))]
d=np.full(N*N,-np.inf,'f4'); np.maximum.at(d,k,z); d[~np.isfinite(d)]=np.nan; dsm=fill(d.reshape(N,N))
gc=np.bincount(k[g],minlength=N*N).reshape(N,N).astype(float); gz=np.bincount(k[g],z[g],N*N).reshape(N,N)
w=nd.gaussian_filter(gc,1.3); dt=np.where(w>1e-3,nd.gaussian_filter(gz,1.3)/np.maximum(w,1e-9),np.nan); dtm=nd.gaussian_filter(fill(dt),1).astype('f4')
water=np.zeros((N,N),bool); deck=water
if os.path.exists('../../sf/water.npy'):      # coast: flat sea where the scan says water, or where it has nothing and the photo shows water
    c=(np.arange(N)+.5)*R-H; X,Y=np.meshgrid(c,-c); ti,tj=map(int,os.path.basename(os.getcwd()).split('_')); t=np.radians(ang); X=X+460*ti; Y=Y+460*tj; E=X*np.cos(t)+Y*np.sin(t); Q=-X*np.sin(t)+Y*np.cos(t)
    from area import en2utm; WM=np.load('../../sf/water.npy'); px=2*AR['half']/len(WM); u,v=en2utm(E,Q); wm=WM[((AR['cy']+AR['half']-v)/px).astype(int).clip(0,len(WM)-1),((u-AR['cx']+AR['half'])/px).astype(int).clip(0,len(WM)-1)]
    c9=nd.gaussian_filter(np.bincount(k[P[:,3]==9],minlength=N*N).reshape(N,N).astype(float),4); c2=nd.gaussian_filter(np.bincount(k[P[:,3]==2],minlength=N*N).reshape(N,N).astype(float),4)
    water=((c9>c2)&(c9>1e-3)|wm&((c9+c2<2e-2)|(dtm<1.3)))&(dtm<3); water=nd.binary_opening(water,iterations=3); print('water',water.mean())
    f=nd.gaussian_filter(water.astype('f4'),2); dtm=np.where(water,-.2,dtm*(1-f)-.2*f).astype('f4'); dsm=np.where(water,dtm,np.maximum(dsm,dtm))
    s=P[:,3]==17; cd=np.bincount(k[s],minlength=N*N).reshape(N,N).astype(float); cz=np.bincount(k[s],z[s],N*N).reshape(N,N)      # bridge decks and viaducts, without the cars
    if s.sum()>2000:
        deck=nd.binary_closing(nd.gaussian_filter(cd,1.5)>.15,iterations=8); dk=fill(np.where(cd>0,cz/np.maximum(cd,1),np.nan)); dk=nd.gaussian_filter(nd.median_filter(dk,7),2); deck&=dk-dtm>1.5; dsm=np.where(deck,dk,dsm); print('deck',deck.mean())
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
    elif mf[s2][m].mean()>.22 and hh<TM-2: veg[s2]|=m
wall=veg&nd.binary_dilation(bld,iterations=14)&(gd<.08)&(mf<.5)&(h>3); veg&=~wall; bld|=wall
thin=veg&~nd.binary_opening(veg,iterations=3)&nd.binary_dilation(bld,iterations=8); veg&=~thin; bld|=thin&(h>4)
bld=nd.binary_fill_holes(nd.binary_closing(bld,iterations=2)&ob) & ob
lab,n=nd.label(bld); sz=np.bincount(lab.ravel()); bld&=(sz>240)[lab]; veg&=~bld; veg=nd.binary_opening(veg,iterations=1); lab,n=nd.label(veg); sz=np.bincount(lab.ravel()); veg&=(sz>40)[lab]
if AR.get('vegclass'):      # older, thinner scans: trust their tree labels (class 4)
    up=(P[:,3]==1)&(z-dtm[i,j]>2); c4=nd.gaussian_filter(np.bincount(k[P[:,3]==4],minlength=N*N).reshape(N,N).astype(float),3); c1=nd.gaussian_filter(np.bincount(k[up],minlength=N*N).reshape(N,N).astype(float),3)
    v=(c4>1.2*c1)&(c4>1e-3)&(h>2)&~water; bld&=~v; bld=nd.binary_opening(bld,iterations=4); veg=(veg|v)&~bld
bld|=deck; veg&=~deck; bld&=~water; veg&=~water
print('bld',bld.mean(),'veg',veg.mean())
np.savez('sf/g.npz',dsm=dsm,dtm=dtm,bld=bld,veg=veg,I=I,gd=gd,water=water,deck=deck,mf=mf,ang=ang,H=H,R=R)
np.save('sf/pr.npy',np.c_[x,y,z,P[:,3],nr][~g].astype('f4'))
gy,gx=np.gradient(dsm,R); sh=np.clip((gx*.5+gy*.5+.7)/np.sqrt(gx**2+gy**2+1),0,1)*.8+.2
c=np.where(bld[...,None],[1,.7,.45],np.where(veg[...,None],[.4,1,.4],[.7,.75,.9]))
Image.fromarray((c*sh[...,None]*255).astype('u1')).resize((1200,1200),3).save('sf/seg.png')
