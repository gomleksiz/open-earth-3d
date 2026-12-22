# real hill heights under the aerial photo of an area -> site/relief.json (or the name given). Run in the area's work folder.
import sys; sys.path.insert(0,'code'); import numpy as np,json,glob
from scipy import ndimage as nd
from pyproj import Transformer
from area import D
out=sys.argv[1] if len(sys.argv)>1 else 'site/relief.json'; F=glob.glob('tiles/relief_[0-9].npy'); P=np.concatenate([(lambda q:q[np.isin(q[:,3],(2,9))][:,:3])(np.load(f)) for f in F]) if F else np.load('tiles/relief.npy')
R=6371000.; h=D['half']; T=Transformer.from_crs(4326,32610,always_xy=True); x,y=T.transform(-122.4184+np.degrees(P[:,0]/(R*np.cos(np.radians(37.7793)))),37.7793+np.degrees(P[:,1]/R))
r=5.; N=int(2*h/r); i=np.floor((D['cy']+h-y)/r).astype(int); j=np.floor((x-D['cx']+h)/r).astype(int); ok=(i>=0)&(j>=0)&(i<N)&(j<N); k=i[ok]*N+j[ok]
c=np.bincount(k,minlength=N*N); z=np.bincount(k,P[ok,2],N*N)/np.maximum(c,1); z=np.where(c>0,z,np.nan).reshape(N,N); z=z[tuple(nd.distance_transform_edt(np.isnan(z),return_distances=False,return_indices=True))]
z=nd.gaussian_filter(nd.median_filter(z,5),1.2)-19.303
n=int(round(2*h/15))+1; X,Y=np.meshgrid(np.linspace(D['cx']-h,D['cx']+h,n),np.linspace(D['cy']+h,D['cy']-h,n)); lo,la=T.transform(X,Y,direction='INVERSE')
e=np.radians(lo+122.4184)*R*np.cos(np.radians(la)); q=np.radians(la-37.7793)*R
g=nd.map_coordinates(z,[(D['cy']+h-Y)/r-.5,(X-D['cx']+h)/r-.5],order=1,mode='nearest')
t=np.radians(-9.); a=e*np.cos(t)-q*np.sin(t); b=e*np.sin(t)+q*np.cos(t); own={tuple(map(int,d.split('/')[1].split('_'))) for d in glob.glob('tiles/*_*/')}
def inside(dx,dy): u,v=np.round((a+dx)/460).astype(int),np.round((b+dy)/460).astype(int); return np.array([(i,j) in own for i,j in zip(u.ravel(),v.ravel())]).reshape(a.shape)
inn=np.all([inside(dx,dy) for dx in(-18,18) for dy in(-18,18)],0)      # hidden just under the tiles
edge=h-np.maximum(abs(X-D['cx']),abs(Y-D['cy'])); f=np.clip(edge/330,0,1); f=f*f*(3-2*f); w=g*f-(e*e+q*q)/(2*R)      # flat again at the rim; follows the curve of the Earth
json.dump(dict(n=n,z=np.round(w*10).astype(int).ravel().tolist(),p=np.round(np.c_[e.ravel(),q.ravel(),(w-np.where(inn,2.5,0)).ravel()]*10).astype(int).ravel().tolist()),open(out,'w'),separators=(',',':'))
print(out,'hill heights m',g.min().round(1),g.max().round(1),'grid',n)
