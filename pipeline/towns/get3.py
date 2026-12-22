import urllib.request as u,urllib.parse as p,json,io,re,sys,os,time,concurrent.futures as cf,numpy as np,rasterio
from PIL import Image; from pyproj import Transformer; from rasterio.warp import reproject,Resampling as Q; from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_MAX_RETRY='3')
S=json.load(open('spots/spots.json')); g=lambda x,t=60:u.urlopen(x,timeout=t).read(); pj=lambda k:f'+proj=tmerc +lat_0={S[k][0]} +lon_0={S[k][1]} +ellps=WGS84'
U='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/'
def ph(k,e,t=5):
    la,lo=S[k]; x,y=Transformer.from_crs(4326,e,always_xy=True).transform(lo,la); x,y=round(x),round(y); w=2100/t; n=1050
    def one(a):
        i,j=a
        for q in range(8):
            try:
                b=(x-1050+j*w,y+1050-(i+1)*w,x-1050+(j+1)*w,y+1050-i*w); r=g(U+'exportImage?'+p.urlencode(dict(bbox=','.join(map(str,b)),bboxSR=e,imageSR=e,size=f'{n},{n}',format='png',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(where="agency='USDA'",mosaicMethod='esriMosaicAttribute',sortField='Year',sortValue=2050)),f='image'))); return i,j,np.asarray(Image.open(io.BytesIO(r)).convert('RGB'))
            except Exception as er: E=er; time.sleep(1+q)
        raise E
    A=np.zeros((3,n*t,n*t),'u1')
    with cf.ThreadPoolExecutor(3) as ex:
        for i,j,a in ex.map(one,[(i,j) for i in range(t) for j in range(t)]): A[:,i*n:i*n+n,j*n:j*n+n]=np.moveaxis(a,2,0)
    o=np.zeros((3,4096,4096),'u1'); reproject(A,o,src_transform=from_origin(x-1050,y+1050,2100/(n*t),2100/(n*t)),src_crs=e,dst_transform=from_origin(-1000,1000,2000/4096,2000/4096),dst_crs=pj(k),resampling=Q.cubic); Image.fromarray(np.moveaxis(o,0,2)).save(f'spots/hd/{k}_p.png'); return k,'photo',(o.sum(0)==0).mean()
def ca():
    r={}
    for t in('dsm','dtm'):
        for i in('5_3','2_4'):
            with rasterio.open(f'/vsicurl/https://canelevation-dem.s3.ca-central-1.amazonaws.com/hrdem-mosaic-1m/{i}-mosaic-1m-{t}.tif') as d:
                a=np.full((2000,2000),np.nan,'f4'); reproject(rasterio.band(d,1),a,dst_transform=from_origin(-1000,1000,1,1),dst_crs=pj('canada'),dst_nodata=np.nan,resampling=Q.bilinear)
            if np.isfinite(a).mean()>.3: r[t]=a; break
    np.savez('spots/hd/canada_l.npz',**r); return 'canada',{t:(np.isfinite(a).mean().round(3),np.nanpercentile(a,[1,50,99]).round(1)) for t,a in r.items()},(np.nanpercentile(r['dsm']-r['dtm'],[50,90,99])).round(1)
def lst(pre,n=8000):
    r=[];t=''
    while 1:
        s=g(f'https://prd-tnm.s3.amazonaws.com/?list-type=2&prefix={pre}'+t).decode(); r+=re.findall(r'<Key>([^<]+)</Key>',s); m=re.search(r'<NextContinuationToken>([^<]+)',s)
        if not m or len(r)>n: return r
        t='&continuation-token='+p.quote(m[1])
def ak():
    x,y=Transformer.from_crs(4326,32608,always_xy=True).transform(S['alaska'][1],S['alaska'][0]); o=[(x,y)]
    for P in('AK_SouthEastLandslides_D22/AK_SELandslides_1_D22/','AK_SouthEastLandslides_D22/AK_SELandslides_2_D22/','AK_GlacierTongassLandslides_D23/AK_GlacierTongassLandslides_4_D23/','AK_GlacierTongassLandslides_D23/AK_GlacierTongassLandslides_5_D23/'):
        l=[a.split('/')[-1] for a in lst('StagedProducts/Elevation/LPC/Projects/'+P+'LAZ/')]; o.append((P,len(l),l[:2],l[-2:]))
    return o
def oam():
    B='https://oin-hotosm-temp.s3.amazonaws.com/?list-type=2'; r=[];t=''
    while 1:
        s=g(B+'&delimiter=/'+t).decode(); r+=re.findall(r'<Prefix>([^<]+)</Prefix>',s); m=re.search(r'<NextContinuationToken>([^<]+)',s)
        if not m: break
        t='&continuation-token='+p.quote(m[1])
    return len(r),r[:5],r[-5:]
def run(f):
    try: return f()
    except Exception as e: return repr(e)[:300]
if __name__=='__main__':
    F=dict(usa=lambda:ph('usa',32618),florida=lambda:ph('florida',32617),ca=ca,ak=ak,oam=oam); print(sys.argv[1],str(run(F[sys.argv[1]]))[:1500],flush=True)
