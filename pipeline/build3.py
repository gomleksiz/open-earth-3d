import sys
# buildings: roof sections -> straightened outlines -> roofs + vertical walls
import numpy as np, shapely, time
from shapely.ops import linemerge, polygonize, unary_union
from shapely.geometry import LineString
from rasterio import features
from rasterio.transform import from_origin
from scipy import ndimage as nd
from scipy.spatial import Delaunay
from skimage.segmentation import watershed
g=np.load('sf/g.npz'); m=np.load('sf/m.npz'); H,R=float(g['H']),float(g['R']); dtm=g['dtm']; bld=m['bld']; d=m['d']; N=len(d); t0=time.time()
import os; ti,tj=map(int,os.path.basename(os.getcwd()).split('_')); rim=lambda a,b:not os.path.isdir(f'../{ti+a}_{tj+b}'); HC=230.; CL=shapely.box(-HC,-HC,HC,HC)
cut=lambda q:(q[:,0]>HC-.01)&rim(1,0)|(q[:,0]<.01-HC)&rim(-1,0)|(q[:,1]>HC-.01)&rim(0,1)|(q[:,1]<.01-HC)&rim(0,-1)   # outer rim: no tile next door
d=np.where(bld,d,dtm); rg=nd.maximum_filter(d,3)-nd.minimum_filter(d,3); edge=(rg>1.1)
wide=nd.binary_opening(edge&bld,iterations=3); free=nd.binary_closing(wide,iterations=8)&bld            # steep curved shapes: domes, spires
lf,n=nd.label(free); sz=np.bincount(lf.ravel()); free=(sz>400)[lf]&free
core=bld&~edge&~free; lab,n=nd.label(core); sz=np.bincount(lab.ravel()); keep=sz>36; keep[0]=False; lab=np.where(keep[lab],lab,0)
lf,nf=nd.label(free); mk=np.where(free,lf+n,lab)
L=watershed(rg,mk,mask=bld); L=np.where(bld&(L==0),0,L)
# majority smoothing of section outlines
def smooth(L):
    best=np.zeros(L.shape,'f4'); out=L.copy()
    for q,s in enumerate(nd.find_objects(L),1):
        if s is None: continue
        s=tuple(slice(max(a.start-4,0),a.stop+4) for a in s); f=nd.gaussian_filter((L[s]==q).astype('f4'),1.3); b=f>best[s]; best[s][b]=f[b]; out[s][b]=q
    f=nd.gaussian_filter((L==0).astype('f4'),1.3); out[f>best]=0; return out
L=smooth(L).astype('int32')
tr=from_origin(-H,H,R,R)
bnd=[shapely.geometry.shape(p).boundary for p,v in features.shapes(L,connectivity=4,transform=tr)]
if not (L>0).any():      # wild land: no buildings here
    np.savez('sf/b.npz',rv=np.zeros((0,3),'f4'),rf=np.zeros((0,3),'i4'),W=np.zeros((0,14),'f4')); print('no buildings'); sys.exit()
u_=unary_union(bnd); arcs=linemerge(u_) if hasattr(u_,'geoms') else u_; arcs=list(arcs.geoms) if hasattr(arcs,'geoms') else [arcs]
def simp(a,t=.6):
    if a.is_ring and len(a.coords)>6:                      # start rings at a real corner
        c=np.array(a.coords[:-1]); k=np.argmax(((c-c.mean(0))**2).sum(1)); c=np.roll(c,-k,0); h=np.argmax(((c-c[0])**2).sum(1)); c=np.r_[c,c[:1]]
        return LineString(np.r_[np.array(LineString(c[:h+1]).simplify(t).coords),np.array(LineString(c[h:]).simplify(t).coords)[1:]])
    return a.simplify(t)
polys=[p for p in polygonize(unary_union([simp(a) for a in arcs])) if p.area>1]
ij=lambda x,y:(np.clip(((H-y)/R).astype(int),0,N-1),np.clip(((x+H)/R).astype(int),0,N-1))
own=[]; 
for p in polys:
    c=features.rasterize([p],out_shape=(N,N),transform=tr) if p.area<0 else None
    x0,y0,x1,y1=p.bounds; X,Y=np.meshgrid(np.arange(x0+R/2,x1,R),np.arange(y0+R/2,y1,R)); k=shapely.contains_xy(p,X,Y); v=L[ij(X[k],Y[k])] if k.any() else np.array([0]); own.append(np.bincount(v).argmax())
S=[(p,o) for p,o in zip(polys,own) if o>0]; print('sections',len(S),round(time.time()-t0))
idx=features.rasterize([(p,i+1) for i,(p,o) in enumerate(S)],out_shape=(N,N),transform=tr,dtype='int32')
is_free=np.zeros(L.max()+2,bool); is_free[np.unique(L[free])]=True; is_free[0]=False
# per-section height function: plane if flat enough else local surface with uncontaminated rims
F=[]
for i,(p,o) in enumerate(S):
    x0,y0,x1,y1=p.bounds; a=max(int((H-y1)/R)-4,0); b=min(int((H-y0)/R)+5,N); c=max(int((x0+H)/R)-4,0); e=min(int((x1+H)/R)+5,N)
    k=idx[a:b,c:e]==i+1; z=d[a:b,c:e]; q=nd.binary_erosion(k,iterations=2); 
    if q.sum()<12: q=k if k.any() else np.ones_like(k)
    yy,xx=np.nonzero(q); X=np.c_[c+xx,a+yy,np.ones(len(xx))]*1.; Z=z[q]; w=np.ones(len(Z),bool)
    for _ in range(4):
        co=np.linalg.lstsq(X[w],Z[w],rcond=None)[0] if w.sum()>12 else np.array([0,0,np.median(Z)]); r=abs(X@co-Z); w=r<max(.12,1.5*np.median(r))
    fr=bool(is_free[o]); steep=np.hypot(co[0],co[1])/R>1.6
    if not fr and not steep and (r<.18).mean()>.93: F.append(('p',co,fr))
    else:
        z=z.copy(); src=k if fr else q; z=z[tuple(nd.distance_transform_edt(~src,return_distances=False,return_indices=True))]; F.append(('s',(z,a,c),fr))
def zat(i,x,y):
    k,o,_=F[i]; u=(np.asarray(x)+H)/R-.5; v=(H-np.asarray(y))/R-.5
    if k=='p': return o[0]*u+o[1]*v+o[2]
    z,a,c=o; return nd.map_coordinates(z,[v-a,u-c],order=1,mode='nearest')
RV=[];RF=[];W=[];nv=0;flat=0
gmin=nd.minimum_filter(dtm,9); DK=np.load('sf/g.npz'); DK=nd.binary_dilation(DK['deck'],iterations=3) if 'deck' in DK and DK['deck'].any() else np.zeros(dtm.shape,bool)      # viaducts have no windows
def dens(c,s):
    o=[]
    for a,b in zip(c[:-1],c[1:]): n=max(1,int(np.ceil(np.hypot(*(b-a))/s))); o.append(a+(b-a)*np.arange(n)[:,None]/n)
    return np.concatenate(o+[c[-1:]])
E=[(i,q) for i,(p,o) in enumerate(S) for q in getattr(p.intersection(CL),'geoms',[p.intersection(CL)]) if q.geom_type=='Polygon' and q.area>.05]
for i,p in E:
    kind,_,fr=F[i]; step=.25 if fr else .5; rings=[p.exterior,*p.interiors]
    if kind=='p':
        flat+=1; tt=shapely.constrained_delaunay_triangles(p); V=np.concatenate([np.array(t.exterior.coords)[:3] for t in tt.geoms]); T=np.arange(len(V)).reshape(-1,3)
    else:
        B=np.concatenate([dens(np.array(r.coords),step)[:-1] for r in rings]); x0,y0,x1,y1=p.bounds
        X,Y=np.meshgrid(np.arange(x0+step/2,x1,step),np.arange(y0+step/2,y1,step)); inn=p.buffer(-step*.45); k=shapely.contains_xy(inn,X,Y)
        Z=zat(i,X.ravel(),Y.ravel()).reshape(X.shape); w=5; dev=abs(Z-nd.uniform_filter(Z,3,mode='nearest'))   # keep points only where the roof bends
        im,jm=np.indices(X.shape); sig=nd.maximum_filter(dev,2)>(.05 if fr else .07); k&=sig|((im%6==0)&(jm%6==0)); V=np.r_[B,np.c_[X[k],Y[k]]]
        T=Delaunay(V).simplices; ce=V[T].mean(1); T=T[shapely.contains_xy(p,ce[:,0],ce[:,1])]
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; cr=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); T=T[abs(cr)>1e-6]; cr=cr[abs(cr)>1e-6]; T[cr<0]=T[cr<0][:,::-1]
    V=np.c_[V,zat(i,V[:,0],V[:,1])]; RV.append(V); RF.append(T+nv); nv+=len(V)
    for r in rings:
        C=np.array(r.coords); ccw=shapely.is_ccw(r); 
        if ccw!=(r is rings[0]): C=C[::-1]                  # interior on the left
        for a,b in zip(C[:-1],C[1:]):
            ln=np.hypot(*(b-a)); 
            if ln<1e-6: continue
            q=dens(np.array([a,b]),4 if kind=='p' else step); u=np.hypot(*(q-a).T); nx,ny=(b-a)[1]/ln,-(b-a)[0]/ln
            mid=(q[:-1]+q[1:])/2; k=idx[ij(mid[:,0]+nx*.3,mid[:,1]+ny*.3)]-1; k=np.where(cut(mid),-1,k); zt=zat(i,q[:,0],q[:,1]); gr=gmin[ij((a+b)[0:1]/2,(a+b)[1:2]/2)][0]
            ed=cut(mid)
            for s in range(len(mid)):
                kk=k[s]
                if kk==i: continue
                lo=np.array([gmin[ij(q[s+e:s+e+1,0]+nx,q[s+e:s+e+1,1]+ny)][0]-.5 for e in(0,1)]) if kk<0 else np.array([zat(kk,q[s+e:s+e+1,0],q[s+e:s+e+1,1])[0]-.25 for e in(0,1)])
                if (zt[s:s+2]-lo).max()<.3: continue
                lo=np.minimum(lo,zt[s:s+2]); W.append([*q[s],lo[0],zt[s],*q[s+1],lo[1],zt[s+1],u[s],u[s+1],0 if ed[s] or (fr and ln<7) or DK[ij(mid[s:s+1,0]-nx*.4,mid[s:s+1,1]-ny*.4)][0] else ln,gr,nx,ny])
if not RV: RV,RF=[np.zeros((0,3),'f4')],[np.zeros((0,3),'i4')]      # outline but no usable roof
RV=np.concatenate(RV); RF=np.concatenate(RF); W=np.array(W,'f4').reshape(-1,14)
print('planar',flat,'roof tris',len(RF),'wall quads',len(W),round(time.time()-t0,1),'s'); np.savez('sf/b.npz',rv=RV.astype('f4'),rf=RF.astype('i4'),W=W)
