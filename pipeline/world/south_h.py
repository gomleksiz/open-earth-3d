# ice surface of Antarctica from Copernicus GLO-90, 0.25 degree means -> ant_z.npy (lat -60..-90, lon -180..180)
import os,numpy as np,rasterio,json,shapely,concurrent.futures as cf; from shapely.geometry import shape; from rasterio.enums import Resampling as RS
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='20',GDAL_HTTP_MAX_RETRY='3'); P=shapely.make_valid([shape(f['geometry']) for f in json.load(open('../peru/ne.json'))['features'] if f['properties']['NAME']=='Antarctica'][0]); shapely.prepare(P)
J=[(la,lo) for la in range(-90,-60) for lo in range(-180,180) if (la>-83 or lo%2==0) and (la>-88 or lo%6==0) and P.intersects(shapely.box(lo,la,lo+1,la+1).buffer(.05))]; Z=np.full((120,1440),np.nan,'f4'); print(len(J),flush=True); bad=0
def rd(a):
    la,lo=a; n=f'S{-la:02d}_00_{"E" if lo>=0 else "W"}{abs(lo):03d}_00'
    try:
        with rasterio.open(f'/vsicurl/https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{n}_DEM/Copernicus_DSM_COG_30_{n}_DEM.tif') as d: return a,d.read(1,out_shape=(4,4),resampling=RS.average)
    except Exception as e: return a,None if '404' in str(e) or 'not exist' in str(e) else str(e)[:80]
with cf.ThreadPoolExecutor(24) as e:
    for (la,lo),v in e.map(rd,J):
        if isinstance(v,str): bad+=1
        elif v is not None: r=(-60-la-1)*4; c=(lo+180)*4; Z[r:r+4,c:c+4]=v
np.save('ant_z.npy',Z); print('done failed',bad,'have',np.isfinite(Z).mean(),'max',np.nanmax(Z))
