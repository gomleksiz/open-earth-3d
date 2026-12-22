import os,json,urllib.request as u,numpy as np,rasterio,concurrent.futures as cf; from rasterio.warp import reproject,Resampling as Q; from rasterio.transform import from_origin; from pyproj import Transformer
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25'); S=json.load(open('spots/spots.json')); Mx=json.load(open('spots/man.json')); G='https://storage.googleapis.com/open-buildings-temporal-data/'; E=dict(peru=32718,mexico=32616,cuba=32617,bahamas=32618)
def one(k):
    la,lo=S[k]; e=E[k]; x,y=Transformer.from_crs(4326,e,always_xy=True).transform(lo,la); a=np.zeros((2000,2000),'f4'); n=0
    for m in Mx:
        if f'EPSG_{e}_2023' not in m: continue
        j=json.loads(u.urlopen(G+m,timeout=30).read()); pre=j['uriPrefix'].replace('gs://open-buildings-temporal-data/',G)
        for s in j['tilesets'][0]['sources']:
            t=s['affineTransform']; 
            if t['translateX']<x+1100 and t['translateX']+12500>x-1100 and t['translateY']>y-1100 and t['translateY']-12500<y+1100:
                p=pre+s['uris'][0]
                try:
                    with rasterio.open('/vsicurl/'+p) as d:
                        if not n: print(k,d.count,d.descriptions,d.dtypes,d.res)
                        b=[i+1 for i,q in enumerate(d.descriptions) if q and 'height' in q]; b=b[0] if b else 2; w=np.zeros((2000,2000),'f4'); reproject(rasterio.band(d,b),w,dst_transform=from_origin(-1000,1000,1,1),dst_crs=f'+proj=tmerc +lat_0={la} +lon_0={lo} +ellps=WGS84',resampling=Q.average); a=np.fmax(a,w); n+=1
                except Exception as x_: print(k,p[-60:],str(x_)[:120])
    if n: np.save(f'spots/{k}_h.npy',np.nan_to_num(a))
    return k,n,'files; height max',a.max(),'p99',np.percentile(a[a>1],99) if (a>1).any() else None,'covered %',round((a>1.5).mean()*100,1)
with cf.ThreadPoolExecutor(4) as x:
    for r in x.map(one,E): print(*r,flush=True)
