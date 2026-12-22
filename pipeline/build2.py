import sys; sys.path.insert(0,'../../code'); from area import D as AR; TM=AR.get('maxtree',32)
import numpy as np, fast_simplification as fs, trimesh, json
from scipy import ndimage as nd
from skimage.segmentation import watershed
from skimage.feature import peak_local_max
g=np.load('sf/g.npz'); dsm,dtm,bld,veg=g['dsm'],g['dtm'],g['bld'],g['veg']; H=float(g['H']);R=float(g['R']);N=len(dsm)
c=(np.arange(N)+.5)*R-H; X,Y=np.meshgrid(c,-c)
def tri(use):
    i,j=np.nonzero(use); a=i*N+j; b=a+1; e=a+N; f=e+1
    return np.r_[np.c_[a,e,b],np.c_[b,e,f]]
def mesh(Z,use,target):
    F=tri(use); u,inv=np.unique(F,return_inverse=True)
    V=np.c_[X.ravel()[u],Y.ravel()[u],Z.ravel()[u]].astype('f4'); F=inv.reshape(-1,3).astype('i4')
    n=len(F); V,F=fs.simplify(V,F,target_reduction=1-target/n,agg=4); print(n,'->',len(F)); return V,F
# --- trees: one crown per canopy maximum; leaves sit on measured points
h=np.where(veg,dsm-dtm,0); hs=nd.gaussian_filter(h,3)
pk=peak_local_max(hs,min_distance=7,threshold_abs=1.6,labels=veg.astype(int),exclude_border=False)
mk=np.zeros((N,N),int); mk[tuple(pk.T)]=np.arange(1,len(pk)+1); L=watershed(-hs,mk,mask=veg)
gd,mf=g['gd'],g['mf']; dist=nd.distance_transform_edt(~bld)*R; bad=np.zeros(len(pk)+1,bool); up=np.zeros_like(bad)
for t,sl in enumerate(nd.find_objects(L),1):
    if sl is None: continue
    q=L[sl]==t; n=q.sum(); hh=h[sl][q]; i,j=np.nonzero(q); w=np.linalg.eigvalsh(np.cov(np.c_[i,j].T)+1e-6*np.eye(2))**.5*R if n>3 else [0,0]
    D=dist[sl][q]; G=gd[sl][q]; top=np.percentile(hh,95)
    face=np.median(D)<3 and (np.mean(G<.05)>.6 or (w[0]<.75 and top>6)) or (top>13 and np.mean(D<1.5)>.12 and np.mean(G)<.12); thin=(w[0]<.45 and top>5) or top>11*max(w[1],.1)*1.6 or top>TM or (top>17 and D.min()<1 and n*R*R<90)
    if face: bad[t]=up[t]=True
    elif thin or n<20: bad[t]=True
print('rejected as facade',up.sum(),'as poles/scaffold',(bad&~up).sum())
bld=bld|up[L]&(h>3); bld=nd.binary_opening(nd.binary_closing(bld,iterations=2)&(dsm-dtm>1.5),iterations=2); L[bad[L]]=0; h=np.where(L>0,h,0)
# --- buildings: light edge-preserving denoise, then quadric simplification
d=nd.grey_closing(dsm,size=5)
med=nd.median_filter(d,5); flat=abs(d-med)<.12; d=np.where(flat,med,nd.median_filter(d,3))
d=np.where(flat,nd.uniform_filter(np.where(flat,d,med),3)*.5+d*.5,d)
# laser hits part-way up a wall make ragged slopes: push near-vertical cells to the roof or to the level below
for _ in range(2):
    e=nd.median_filter(np.where(bld,d,dtm),5); hi,lo=nd.maximum_filter(e,7),nd.minimum_filter(e,7); w=(hi-lo>3.2)&(nd.uniform_filter((nd.maximum_filter(e,3)-nd.minimum_filter(e,3)<.6).astype('f4'),17)>.5)   # only between flat levels, not on domes
    d=np.where(w&bld,np.where(e-lo>.45*(hi-lo),hi,lo),d)
d=np.where(w,nd.median_filter(d,5),d); bld&=d-dtm>1.8; bld=nd.binary_opening(bld,iterations=2)
Z=np.where(bld,d,dtm-.6); q=bld|np.roll(bld,-1,1); q=(q|np.roll(q,-1,0))[:N-1,:N-1]
# --- terrain, 1 m
s=2; c0=int((H-230)/R)-2; X_,Y_,D_=[a[c0:N-c0+1,c0:N-c0+1] for a in(X,Y,nd.uniform_filter(dtm,2))]; T=D_[::s,::s]; n=len(T); ix=np.arange(n*n).reshape(n,n); a,b,e,f=ix[:-1,:-1].ravel(),ix[:-1,1:].ravel(),ix[1:,:-1].ravel(),ix[1:,1:].ravel()
tv=np.c_[X_[::s,::s].ravel(),Y_[::s,::s].ravel(),T.ravel()].astype('f4'); tf=np.r_[np.c_[a,e,b],np.c_[b,e,f]]
tv,tf=fs.simplify(tv,tf.astype('i4'),target_count=90000)
P=np.load('sf/pr.npy'); i=((H-P[:,1])/R).astype(int).clip(0,N-1); j=((P[:,0]+H)/R).astype(int).clip(0,N-1)
l=L[i,j]; hg=P[:,2]-dtm[i,j]; m=(l>0)&(hg>1.2)&(hg<h[i,j]+.3); P,l,hg=P[m],l[m],hg[m]
o=np.argsort(l,kind='stable'); P,l,hg=P[o],l[o],hg[o]; st=np.searchsorted(l,np.arange(1,len(pk)+2))
rng=np.random.default_rng(1); trees=[];C=[];drop=[]
for t in range(len(pk)):
    p=P[st[t]:st[t+1],:3]; q=hg[st[t]:st[t+1]]
    if len(p)<12 or np.percentile(q,10)>9: continue
    echo=(P[st[t]:st[t+1],4]>1).mean(); w=np.percentile(np.hypot(*(p[:,:2]-np.median(p[:,:2],0)).T),92); tp=np.percentile(q,99)   # solid objects return one echo, foliage several
    if not AR.get('vegclass') and (echo<.3 or (tp<5 and echo<.5) or (tp<4.6 and w>2.4)): drop.append((round(float(np.median(p[:,0]))),round(float(np.median(p[:,1]))),round(float(tp),1))); continue
    top=np.percentile(q,99); base=np.percentile(q,8); lo=q>max(1.2,base*.8); p=p[lo]
    vs=(.34 if top<5 else .6 if top<12 else .75)*(1.5 if AR.get('vegclass') else 1)      # thin scan: larger leaf clusters, so crowns stay closed
    k=np.floor(p/vs).astype(int); _,inv,ct=np.unique(k,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
    cc=np.stack([np.bincount(inv,p[:,a])/ct for a in range(3)],1); 
    if len(cc)<5: continue
    x,y=np.median(cc[:,0]),np.median(cc[:,1]); ii=int(np.clip((H-y)/R,0,N-1)); jj=int(np.clip((x+H)/R,0,N-1)); gz=float(dtm[ii,jj])
    r=np.percentile(np.hypot(cc[:,0]-x,cc[:,1]-y),92)
    if max(abs(x),abs(y))>=230: continue
    trees.append([x,y,gz,top,max(base,1.),r]); C.append(np.c_[cc,np.full(len(cc),vs*.95),np.full(len(cc),len(trees)-1)])
trees=np.array(trees); C=np.concatenate(C);
LIM=280000
if len(C)>LIM:      # dense forest: fewer, larger clusters
    f=LIM/len(C); print('thinned from',len(C)); C=C[np.sort(rng.permutation(len(C))[:LIM])]; C[:,3]*=f**-.42
print('trees',len(trees),'leaf clusters',len(C),'heights',np.percentile(trees[:,3],[5,50,95]))
np.savez('sf/m.npz',bld=bld,d=d.astype('f4'),tv=tv,tf=tf,trees=trees,C=C.astype('f4'))

print('removed as not foliage',len(drop),drop)
