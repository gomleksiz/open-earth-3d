import sys,json,re,urllib.request,mgrs,numpy as np,rasterio,os
sys.path.insert(0,'code'); from sites import S
from concurrent.futures import ThreadPoolExecutor as E
from rasterio.windows import from_bounds; from pyproj import Transformer; from PIL import Image
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'; os.makedirs('lm_s2',exist_ok=True); M=mgrs.MGRS()
def rd(u):
    for _ in range(3):
        try: return urllib.request.urlopen(u,timeout=20).read().decode()
        except Exception as e: x=e
    return ''
def meta(p):
    try: d=json.loads(rd(B+p+p.split('/')[-2]+'.json'))['properties']; return d.get('eo:cloud_cover',99),d.get('s2:nodata_pixel_percentage',99),p
    except Exception: return 99,99,p
def one(s):
    id,_,_,la,lo=s[:5]
    if os.path.exists(f'lm_s2/{id}.png'): return id,'have'
    m=M.toMGRS(la,lo,MGRSPrecision=0); m=m if isinstance(m,str) else m.decode(); z,b,q=int(m[:-3]),m[-3],m[-2:]; b='T' if id=='heaven' else b
    months=(1,2,12,11) if la<0 else (6,7,8,5) if la>32 else (11,12,1,2); L=[]
    for y in(2026,2025):
        for mo in months: L+=re.findall(r'<Prefix>(sentinel[^<]*_L2A/)',rd(f'{B}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/{z}/{b}/{q}/{y}/{mo}/'))
    with E(8) as e: c=sorted(e.map(meta,L))
    ep=(32600 if la>=0 else 32700)+z; x,y=Transformer.from_crs(4326,ep,always_xy=True).transform(lo,la); x0,y0=int(x//10)*10-5120,int(y//10)*10-5120; best=None
    for cc,nd,p in [t for t in c if t[1]<60][:4]:
        try:
            with rasterio.open(B+p+'TCI.tif') as d: a=d.read(window=from_bounds(x0,y0,x0+10240,y0+10240,d.transform),boundless=True,fill_value=0).transpose(1,2,0)
        except Exception: continue
        blank=(a.max(2)==0).mean(); mid=a[352:672,352:672]; sc=blank*5+(mid.min(2)>235).mean()
        if best is None or sc<best[0]: best=(sc,a,p,cc,blank)
        if sc<.02: break
    if not best: return id,'none',len(L)
    Image.fromarray(best[1][:1024,:1024]).save(f'lm_s2/{id}.png'); json.dump(dict(epsg=ep,x0=x0,y0=y0,scene=best[2].split('/')[-2]),open(f'lm_s2/{id}.json','w')); return id,best[2].split('/')[-2],round(best[3],2),round(best[4],2),round(best[0],3)
with E(6) as e:
    for r in e.map(one,S): print(*r,flush=True)
