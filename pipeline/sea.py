# even water colour: photo seams, glare, waves and landmark pictures on the sea are replaced; keeps the original as sf/n_raw.png. Water comes from the lidar classes.
import sys,os,glob; sys.path.insert(0,'code'); import numpy as np; from PIL import Image; from scipy import ndimage as nd; from pyproj import Transformer; from area import D,en2utm
Image.MAX_IMAGE_PIXELS=None
if not os.path.exists('sf/n_raw.png'): os.rename('sf/n_big.png','sf/n_raw.png')
a=np.asarray(Image.open('sf/n_raw.png')).astype('f4'); n=len(a); C=3.; m=int(2*D['half']/C); W=np.zeros((m,m)); G=np.zeros((m,m)); K=np.zeros((m,m))
for f in glob.glob('tiles/relief_?.npy'):
    P=np.load(f); x,y=en2utm(P[:,0],P[:,1]); j=((x-D['cx']+D['half'])/C).astype(int); i=((D['cy']+D['half']-y)/C).astype(int); ok=(i>=0)&(j>=0)&(i<m)&(j<m)
    w=ok&(P[:,3]==9); g=ok&((P[:,3]==2)|np.isin(P[:,3],(1,4))&(P[:,2]<15)&(P[:,2]>1.8)); np.add.at(W,(i[w],j[w]),1)
    if D.get('leansea'):      # land is pictured shifted by its height: keep it there
        t=np.radians(-9.); kx,ky=D['lean']; dx=kx*np.cos(t)+ky*np.sin(t); dy=-kx*np.sin(t)+ky*np.cos(t)
        for f_ in(.33,.66,1.): u,v=en2utm(P[g,0]+dx*P[g,2]*f_,P[g,1]+dy*P[g,2]*f_); np.add.at(G,(((D['cy']+D['half']-v)/C).astype(int).clip(0,m-1),((u-D['cx']+D['half'])/C).astype(int).clip(0,m-1)),9)
    np.add.at(G,(i[g],j[g]),1); r=ok&(P[:,3]==2)&(P[:,2]>.6); np.add.at(K,(i[r],j[r]),1)
s=np.where(W+G>0,W>G,np.nan); far=nd.distance_transform_edt(np.isnan(s))*C>45      # a wide gap in the scan is open water
s=s[tuple(nd.distance_transform_edt(np.isnan(s),return_distances=False,return_indices=True))]>.5; s|=far
l,k=nd.label(s); z=np.bincount(l.ravel()); s=(z>3000)[l]&s; l,k=nd.label(~s); z=np.bincount(l.ravel()); s|=~((z>25)&(np.bincount(l.ravel(),(K>0).ravel())>.1*z))[l]&~s     # only big water; drop specks
np.save('sf/water.npy',s); w=nd.zoom(nd.gaussian_filter(s.astype('f4'),1.),n/m,order=1); w=w[:n,:n]; w=np.clip((w-.45)*4,0,1)     # soft edge, about 3 m
l,h,sa,ga=D['grade']; t=(np.array([42,80,99])/255)**(1/ga); t=t.mean()+(t-t.mean())/sa; base=(l+t*(np.array(h)-l)).astype('f4');      # water colour after grading
y=a.mean(2); hp=np.clip((y-nd.gaussian_filter(y,6)),-10,10)*.35; surf=np.clip((y-200)/40,0,1)*np.clip(1-nd.zoom(nd.distance_transform_edt(s),n/m,order=1)[:n,:n]*C/25,0,1)
sea=base+hp[...,None]; sea=sea*(1-surf[...,None])+a*surf[...,None]; o=a*(1-w[...,None])+sea*w[...,None]; Image.fromarray(o.clip(0,255).astype('u1')).save('sf/n_tmp.png'); os.replace('sf/n_tmp.png','sf/n_big.png'); print('water share',s.mean().round(3))
