# even water colour: photo seams, glare, waves and landmark pictures on the sea are replaced; keeps the original as sf/n_raw.png. Water comes from the lidar classes.
import sys,os,glob; sys.path.insert(0,'code'); import numpy as np; from PIL import Image; from scipy import ndimage as nd; from pyproj import Transformer; from area import D
Image.MAX_IMAGE_PIXELS=None
if not os.path.exists('sf/n_raw.png'): os.rename('sf/n_big.png','sf/n_raw.png')
a=np.asarray(Image.open('sf/n_raw.png')).astype('f4'); n=len(a); C=3.; m=int(2*D['half']/C); W=np.zeros((m,m)); G=np.zeros((m,m))
R=6371000.; T=Transformer.from_crs(4326,32610,always_xy=True)
for f in glob.glob('tiles/relief_?.npy'):
    P=np.load(f); lo=-122.4184+np.degrees(P[:,0]/(R*np.cos(np.radians(37.7793)))); la=37.7793+np.degrees(P[:,1]/R); x,y=T.transform(lo,la); j=((x-D['cx']+D['half'])/C).astype(int); i=((D['cy']+D['half']-y)/C).astype(int); ok=(i>=0)&(j>=0)&(i<m)&(j<m)
    w=ok&(P[:,3]==9); g=ok&((P[:,3]==2)|np.isin(P[:,3],(1,4))&(P[:,2]<15)&(P[:,2]>1.8)); np.add.at(W,(i[w],j[w]),1); np.add.at(G,(i[g],j[g]),1)
s=np.where(W+G>0,W>G,np.nan); s=s[tuple(nd.distance_transform_edt(np.isnan(s),return_distances=False,return_indices=True))]>.5
l,k=nd.label(s); z=np.bincount(l.ravel()); s=(z>3000)[l]&s; l,k=nd.label(~s); z=np.bincount(l.ravel()); s|=~((z>25)[l])&~s     # only big water; drop specks
np.save('sf/water.npy',s); w=nd.zoom(nd.gaussian_filter(s.astype('f4'),1.),n/m,order=1); w=w[:n,:n]; w=np.clip((w-.45)*4,0,1)     # soft edge, about 3 m
l,h,sa,ga=D['grade']; t=(np.array([42,80,99])/255)**(1/ga); t=t.mean()+(t-t.mean())/sa; base=(l+t*(np.array(h)-l)).astype('f4');      # water colour after grading
y=a.mean(2); hp=np.clip((y-nd.gaussian_filter(y,6)),-10,10)*.35; surf=np.clip((y-200)/40,0,1)*np.clip(1-nd.zoom(nd.distance_transform_edt(s),n/m,order=1)[:n,:n]*C/25,0,1)
sea=base+hp[...,None]; sea=sea*(1-surf[...,None])+a*surf[...,None]; o=a*(1-w[...,None])+sea*w[...,None]; Image.fromarray(o.clip(0,255).astype('u1')).save('sf/n_big.png'); print('water share',s.mean().round(3))
