# trees (Meta/WRI canopy height 1 m), ground (Copernicus DEM 30 m) and photo (Sentinel-2 composite 10 m) per spot
import os,json,math,numpy as np,rasterio,concurrent.futures as cf; from rasterio.warp import reproject,Resampling as Q; from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',GDAL_HTTP_MAX_RETRY='3',VSI_CACHE='TRUE'); S=json.load(open('spots/spots.json')); N=2000   # 2 km square, metres
def tile(la,lo,z=9): n=2**z; return ''.join(str((int((lo+180)/360*n)>>i&1)+2*(int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)>>i&1)) for i in range(z-1,-1,-1))
def cog(la,lo): a,o=math.floor(la),math.floor(lo); return f'{"N" if a>=0 else "S"}{abs(a):02d}',f'{"E" if o>=0 else "W"}{abs(o):03d}'
def one(k):
    la,lo=S[k]; crs=f'+proj=tmerc +lat_0={la} +lon_0={lo} +ellps=WGS84'; o={}
    C={tile(la+a,lo+b) for a in(-.11,0,.11) for b in(-.16,0,.16)}; D={cog(la+a,lo+b) for a in(-.11,0,.11) for b in(-.16,0,.16)}
    J=[('z',[f'https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{a}_00_{b}_00_DEM/Copernicus_DSM_COG_30_{a}_00_{b}_00_DEM.tif' for a,b in D],[1],0,Q.bilinear),('rgb',[f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{a}/ESA_WorldCover_10m_2021_v200_{a}{b}_S2RGBNIR.tif' for a,b in D],[1,2,3],1,Q.average)]
    for nm,U,B,res,rs in J:
        n,off,res=(161,12075.,150.) if nm=='z' else (1200,12000.,20.); a=np.zeros((len(B),n,n),'f4')
        for u in U:
            try:
                with rasterio.open('/vsicurl/'+u) as d:
                    for i,b in enumerate(B): t=np.full((n,n),np.nan,'f4'); reproject(rasterio.band(d,b),t,dst_transform=from_origin(-off,off,res,res),dst_crs=crs,dst_nodata=np.nan,resampling=rs); a[i]=np.where(np.isfinite(t)&(a[i]==0),t,a[i])
            except Exception as e: print(k,nm,str(e)[:100])
        o[nm]=a
    np.savez_compressed(f'spots/{k}_w.npz',**o); return k,{q:(v.shape[1],round(float(v.min()),1),round(float(v.mean()),1),round(float(v.max()),1)) for q,v in o.items()}
with cf.ThreadPoolExecutor(5) as e:
    for r in e.map(one,S): print(*r,flush=True)
