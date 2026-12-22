import subprocess,sys,numpy as np,concurrent.futures as cf
from pyproj import Transformer
X,Y=Transformer.from_crs(4326,2154,always_xy=True).transform(2.29448,48.85837); x0=round(X)-1100; y0=round(Y)-1100; print(X,Y)
L=dict(mnt='IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93',mns='IGNF_LIDAR-HD_MNS_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93')
def get(a):
    f,l,b,w,fmt,st=a
    u=f'https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS={l}&STYLES={st}&CRS=EPSG:2154&BBOX={b[0]},{b[1]},{b[2]},{b[3]}&WIDTH={w}&HEIGHT={w}&FORMAT={fmt}'
    r=subprocess.run(['curl','-s','--retry','2','-m','50','-o',f,'-w','%{http_code} %{size_download} %{content_type}',u],capture_output=True,text=True); return f,r.stdout
J=[(f'ign/{k}.bil',v,(x0,y0,x0+2200,y0+2200),4400,'image/x-bil;bits=32'.replace(';','%3B').replace('=','%3D'),'normal') for k,v in L.items()]
J+=[(f'ign/o_{i}_{j}.jpg','HR.ORTHOIMAGERY.ORTHOPHOTOS',(x0+j*550,y0+2200-(i+1)*550,x0+(j+1)*550,y0+2200-i*550),2750,'image/jpeg','normal') for i in range(4) for j in range(4)]
with cf.ThreadPoolExecutor(6) as e:
    for r in e.map(get,J): print(*r)
np.save('ign/org.npy',[x0,y0])
for k in L:
    a=np.fromfile(f'ign/{k}.bil','<f4'); print(k,a.size,np.percentile(a,[0,5,50,95,100]) if a.size else '')
