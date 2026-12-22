# trees (Meta/WRI 1 m), ground (Copernicus 30/90 m), photo (Sentinel-2 2021), measured heights (Google Open Buildings 2.5D 2023) per town: ras.py -> d/<id>.npz, _w.npz, _h.npy
import os,sys,json,math,re,urllib.request as u,numpy as np,rasterio,concurrent.futures as cf; from rasterio.warp import reproject,Resampling as Q; from rasterio.transform import from_origin; from pyproj import Transformer
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',GDAL_HTTP_MAX_RETRY='3',VSI_CACHE='TRUE'); S={k:v[1:] for k,v in json.load(open('spots.json')).items()}; N=2000; G='https://storage.googleapis.com/open-buildings-temporal-data/'; J_=lambda x:json.loads(u.urlopen(x,timeout=30).read())
def tile(la,lo,z=9): n=2**z; return ''.join(str((int((lo+180)/360*n)>>i&1)+2*(int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)>>i&1)) for i in range(z-1,-1,-1))
def cog(la,lo): a,o=math.floor(la),math.floor((lo+180)%360-180); return f'{"N" if a>=0 else "S"}{abs(a):02d}',f'{"E" if o>=0 else "W"}{abs(o):03d}'
if not os.path.exists('man.json'):
    M=[]; t=''
    while 1:
        r=J_('https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o?prefix=v1/manifests/&maxResults=1000&fields=nextPageToken,items/name'+t); M+=[i['name'] for i in r['items'] if '_2023' in i['name']]
        if 'nextPageToken' not in r: break
        t='&pageToken='+u.quote(r['nextPageToken'])
    json.dump(M,open('man.json','w'))
MAN=json.load(open('man.json'))
def lay(k,U,B,n,off,res,rs,crs):
    a=np.zeros((len(B),n,n),'f4')
    for x in U:
        for q in range(3):
            try:
                with rasterio.open('/vsicurl/'+x) as d:
                    for i,b in enumerate(B): t=np.full((n,n),np.nan,'f4'); reproject(rasterio.band(d,b),t,dst_transform=from_origin(-off,off,res,res),dst_crs=crs,dst_nodata=np.nan,resampling=rs); a[i]=np.where(np.isfinite(t)&(a[i]==0),t,a[i])
                break
            except Exception as e:
                if any(w in str(e) for w in('404','not exist','No such')): break
                if q==2: print(k,'LOST',x[-50:],str(e)[:80],flush=True)
    return a
def one(k):
    if os.path.exists(f'd/{k}_ok'): return k,'have'
    la,lo=S[k]; crs=f'+proj=tmerc +lat_0={la} +lon_0={lo} +ellps=WGS84'; cl=max(.15,math.cos(math.radians(la))); e=.0094; f=.0094/cl; C={tile(la+a,lo+b) for a in(-e,e) for b in(-f,f)}; D={cog(la+a,lo+b) for a in(-e,e) for b in(-f,f)}; W={cog(la+a,lo+b) for a in(-.11,0,.11) for b in(-.11/cl,0,.11/cl)}
    dem=lambda D,r,m:[f'https://copernicus-dem-{m}m.s3.amazonaws.com/Copernicus_DSM_COG_{r}_{a}_00_{b}_00_DEM/Copernicus_DSM_COG_{r}_{a}_00_{b}_00_DEM.tif' for a,b in D]; s2=lambda D:[f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{a}/ESA_WorldCover_10m_2021_v200_{a}{b}_S2RGBNIR.tif' for a,b in D]
    z=lay(k,dem(D,10,30),[1],200,1000.,10.,Q.cubic,crs); z=z if z.any() else lay(k,dem(D,30,90),[1],200,1000.,10.,Q.cubic,crs)
    tr=lay(k,[f'https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{q}.tif' for q in C],[1],2000,1000.,1.,Q.max,crs); np.savez_compressed(f'd/{k}.npz',tree=np.clip(tr,0,80).astype('u1') if tr.max()>0 else tr.astype('u1'),z=z,rgb=lay(k,s2(D),[1,2,3],400,1000.,5.,Q.cubic,crs).clip(0,65000).astype('u2')); np.savez_compressed(f'd/{k}_w.npz',z=lay(k,dem(W,30,90),[1],161,12075.,150.,Q.bilinear,crs),rgb=lay(k,s2(W),[1,2,3],1000,12000.,24.,Q.average,crs).clip(0,65000).astype('u2'))
    zone=int((lo+180)//6)+1; n=0; a=np.zeros((2000,2000),'f4')
    for ep in(32600+zone,32700+zone):
        for m in[m for m in MAN if f'EPSG_{ep}_2023' in m]:
            x,y=Transformer.from_crs(4326,ep,always_xy=True).transform(lo,la); j=J_(G+m); pre=j['uriPrefix'].replace('gs://open-buildings-temporal-data/',G)
            for s in j['tilesets'][0]['sources']:
                t=s['affineTransform']
                if t['translateX']<x+1100 and t['translateX']+12500>x-1100 and t['translateY']>y-1100 and t['translateY']-12500<y+1100:
                    try:
                        with rasterio.open('/vsicurl/'+pre+s['uris'][0]) as d: b=[i+1 for i,q in enumerate(d.descriptions) if q and 'height' in q]; w=np.zeros((2000,2000),'f4'); reproject(rasterio.band(d,b[0] if b else 2),w,dst_transform=from_origin(-1000,1000,1,1),dst_crs=crs,resampling=Q.average); a=np.fmax(a,w); n+=1
                    except Exception as e_: print(k,'heights',str(e_)[:80])
    if n and a.max()>1.5: np.save(f'd/{k}_h.npy',np.nan_to_num(a).astype('f2'))
    open(f'd/{k}_ok','w').close(); return k,'trees',round(float((tr>3).mean())*100),'% ground',round(float(z.min())),round(float(z.max())),'measured heights' if n and a.max()>1.5 else '-'
if __name__=='__main__':
    with cf.ThreadPoolExecutor(int(os.environ.get('TH','8'))) as e:
        for f in cf.as_completed([e.submit(one,k) for k in S]):
            try: print(*f.result(),flush=True)
            except Exception as x: print('FAIL',repr(x)[:200],flush=True)
