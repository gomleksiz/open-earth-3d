# real hill heights under the aerial photo around the tiles -> site/relief.json
import numpy as np,json
from scipy import ndimage as nd
from pyproj import Transformer
P=np.load('tiles/relief.npy'); r=5.; H=1300; N=int(2*H/r); k=((H-P[:,1])/r).astype(int).clip(0,N-1)*N+((P[:,0]+H)/r).astype(int).clip(0,N-1)
c=np.bincount(k,minlength=N*N); z=np.bincount(k,P[:,2],N*N)/np.maximum(c,1); z=np.where(c>0,z,np.nan).reshape(N,N); z=z[tuple(nd.distance_transform_edt(np.isnan(z),return_distances=False,return_indices=True))]
z=nd.gaussian_filter(nd.median_filter(z,5),1.5)-19.303
n=165; cx,cy=551210,4181480; X,Y=np.meshgrid(np.linspace(cx-1230,cx+1230,n),np.linspace(cy+1230,cy-1230,n)); lo,la=Transformer.from_crs(32610,4326,always_xy=True).transform(X,Y)
R=6371000.; e=np.radians(lo+122.4184)*R*np.cos(np.radians(la)); q=np.radians(la-37.7793)*R
g=nd.map_coordinates(z,[(H-q)/r-.5,(e+H)/r-.5],order=1,mode='nearest')
t=np.radians(-9.); x=e*np.cos(t)-q*np.sin(t); y=e*np.sin(t)+q*np.cos(t); inn=np.maximum(abs(x),abs(y))
edge=1230-np.maximum(abs(X-cx),abs(Y-cy)); f=np.clip(edge/330,0,1); f=f*f*(3-2*f); v=g*f-np.where(inn<672,2.5,0)      # flat again at the rim; hidden just under the tiles
json.dump(dict(n=n,z=np.round(g*f*10).astype(int).ravel().tolist(),p=np.round(np.c_[e.ravel(),q.ravel(),v.ravel()]*10).astype(int).ravel().tolist()),open('site/relief.json','w'),separators=(',',':'))
print('hill heights m',g.min().round(1),g.max().round(1),'at rim',np.abs(g[0]).max().round())
