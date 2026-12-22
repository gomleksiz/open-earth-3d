# IGN aerial photos 2021 (and 2018 where a temporary hall stood) -> spots/hd/france_p.png, 4096 px over 2 km
import numpy as np; from PIL import Image,ImageDraw; from rasterio.warp import reproject,Resampling as Q; from rasterio.transform import from_origin; from scipy import ndimage as nd
x0,y0=np.load('ign/org.npy'); crs='+proj=tmerc +lat_0=48.85837 +lon_0=2.29448 +ellps=WGS84'; N=4096
def warp(im,X,Y):
    t=np.zeros((3,N,N),'u1'); reproject(np.moveaxis(im,2,0),t,src_transform=from_origin(X,Y,.2,.2),src_crs='EPSG:2154',dst_transform=from_origin(-1000,1000,2000/N,2000/N),dst_crs=crs,resampling=Q.average,num_threads=3); return np.moveaxis(t,0,2)
L=lambda y,R:np.vstack([np.hstack([np.asarray(Image.open(f'ign/p{y}_{i}_{j}.jpg')) for j in R]) for i in R])
a=warp(L(2021,range(4)),x0,y0+2200).astype('f4'); b=warp(L(2018,(2,3)),x0+1100,y0+1100).astype('f4')
px=lambda P:[((x+1000)*N/2000,(1000-y)*N/2000) for x,y in P]
def mask(P,s): m=Image.new('L',(N,N)); ImageDraw.Draw(m).polygon(px(P),fill=255); return np.clip(nd.gaussian_filter(np.asarray(m).astype('f4')/255,s),0,1)[...,None]
if __name__=='__main__':
    for nm,P in(('hall',(480,-700,700,-470)),('tower',(-140,-140,140,140))):
        for q,im in(('21',a),('18',b)):
            c=px([(P[0],P[3]),(P[2],P[1])]); Image.fromarray(im[int(c[0][1]):int(c[1][1]),int(c[0][0]):int(c[1][0])].astype('u1')).resize((900,900)).save(f'c_{nm}{q}.png')
    W=Image.new('RGB',(1800,900)); W.paste(Image.open('c_tower21.png'),(0,0)); W.paste(Image.open('c_hall21.png'),(900,0)); W.save('c.jpg')
