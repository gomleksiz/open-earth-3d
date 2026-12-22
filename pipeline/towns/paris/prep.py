# IGN aerial photo + laser heights -> local 2 km square (metres, centred on the tower)
import numpy as np,rasterio; from PIL import Image; from rasterio.warp import reproject,Resampling as Q; from rasterio.transform import from_origin
import os; x0,y0=np.load('ign/org.npy'); crs='+proj=tmerc +lat_0=48.85837 +lon_0=2.29448 +ellps=WGS84'; os.makedirs('spots/hd',exist_ok=True); o={}
for k,n in(('mnt','dtm'),('mns','dsm')):
    a=np.fromfile(f'ign/{k}.bil','<f4').reshape(4400,4400); a=np.where((a<-50)|(a>500),np.nan,a); t=np.full((2000,2000),np.nan,'f4'); reproject(a,t,src_transform=from_origin(x0,y0+2200,.5,.5),src_crs='EPSG:2154',dst_transform=from_origin(-1000,1000,1,1),dst_crs=crs,src_nodata=np.nan,dst_nodata=np.nan,resampling=Q.average if n=='dtm' else Q.med); o[n]=t; print(n,np.isnan(t).mean())
np.savez_compressed('spots/hd/france_l.npz',**o)
im=np.vstack([np.hstack([np.asarray(Image.open(f'ign/o_{i}_{j}.jpg')) for j in range(4)]) for i in range(4)]); N=8192; t=np.zeros((3,N,N),'u1')
reproject(np.moveaxis(im,2,0),t,src_transform=from_origin(x0,y0+2200,.2,.2),src_crs='EPSG:2154',dst_transform=from_origin(-1000,1000,2000/N,2000/N),dst_crs=crs,resampling=Q.cubic,num_threads=2)
im=Image.fromarray(np.moveaxis(t,0,2)); im.save('photo8k.png',compress_level=1); im.resize((1400,1400),Image.LANCZOS).save('v0.jpg',quality=85); c=N//2; im.crop((c-900,c-900,c+900,c+900)).resize((1200,1200),Image.LANCZOS).save('v1.jpg',quality=85)
h=np.clip((o['dsm']-o['dtm'])/60*255,0,255); Image.fromarray(h.astype('u1')).resize((1400,1400)).save('v2.png')
