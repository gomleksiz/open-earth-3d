# satellite colours (ESA WorldCover Sentinel-2 median 2021, CC BY 4.0) and neighbour heights (Copernicus GLO-90) for one map: land_fetch.py name
import os,sys,time,json,numpy as np,rasterio,concurrent.futures as cf; from rasterio.enums import Resampling as RS
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='1',VSI_CACHE='TRUE')
BOX=dict(canada=(-142,41,-52,84),usa=(-127,23,-65,51),peru=(-83,-20,-67,1),cuba=(-86,19,-73,24),bahamas=(-81,20,-71,28),florida=(-89,24,-79,32),alaska=(-189,50,-128,73),mexico=(-120,13,-85,34),japan=(122,23,150,47)); PX=dict(canada=88,usa=112,alaska=112,mexico=176,peru=256,japan=208,cuba=384,bahamas=400,florida=400)
k=sys.argv[1]; x0,y0,x1,y1=BOX[k]; p=PX[k]; f=f'land/{k}'; os.makedirs(f,exist_ok=True)
def one(a):
    la,lo=a; w=(lo+180)%360-180; o=f'{f}/{la}_{lo}.npz'
    if os.path.exists(o): return 'have'
    n=f'{"N" if la>=0 else "S"}{abs(la):02d}{"E" if w>=0 else "W"}{abs(w):03d}'; r={}
    for key,u,b,sh in(('rgb',f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{n[:3]}/ESA_WorldCover_10m_2021_v200_{n}_S2RGBNIR.tif',[1,2,3],(3,p,p)),('z',f'https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{n[:3]}_00_{n[3:]}_00_DEM/Copernicus_DSM_COG_30_{n[:3]}_00_{n[3:]}_00_DEM.tif',1,(60,60))):
        try:
            with rasterio.open('/vsicurl/'+u) as d: r[key]=d.read(b,out_shape=sh,resampling=RS.average)
        except Exception as e:
            if not('404' in str(e) or 'not exist' in str(e) or 'No such' in str(e)): return 'error '+str(e)[:80]
    np.savez_compressed(o,**r); return 'land' if 'rgb' in r else 'sea'
T=[(la,lo) for la in range(y0,y1) for lo in range(x0,x1)]; t=time.time(); st={}
with cf.ThreadPoolExecutor(int(os.environ.get('TH','8'))) as e:
    for s in e.map(one,T): st[s]=st.get(s,0)+1
print(k,len(T),st,round(time.time()-t),'s',flush=True)
