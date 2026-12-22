import urllib.request,urllib.parse,json,io,sys
from concurrent.futures import ThreadPoolExecutor as E
from PIL import Image
U='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/'
def get(p,q):
    for k in range(5):
        try: return urllib.request.urlopen(U+p+'?'+urllib.parse.urlencode(q),timeout=40).read()
        except Exception as e: err=e
    raise err
cx,cy=551215.8,4181487.6
q=json.loads(get('query',dict(geometry=f'{cx},{cy}',geometryType='esriGeometryPoint',inSR=32610,spatialRel='esriSpatialRelIntersects',where='Category=1',outFields='Name,Year,agency,resolution_value,resolution_units,acquisition_date,band_count,LowPS',returnGeometry='false',f='json')))
for f in q.get('features',[]): print(f['attributes'])
if 'error' in q: print(q['error'])
def tile(b,n):
    r=get('exportImage',dict(bbox=','.join(map(str,b)),bboxSR=32610,imageSR=32610,size=f'{n},{n}',format='png',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',f='image')); return Image.open(io.BytesIO(r)).convert('RGB')
def grab(name,l,b,s,px,k):   # s metres square, px pixels, k x k requests
    o=Image.new('RGB',(px,px)); w=s/k; n=px//k; J=[(i,j) for i in range(k) for j in range(k)]
    with E(4) as e:
        for (i,j),im in zip(J,e.map(lambda t:tile((l+t[1]*w,b+s-(t[0]+1)*w,l+(t[1]+1)*w,b+s-t[0]*w),n),J)): o.paste(im,(j*n,i*n))
    o.save(name); print(name,o.size)
f=lambda v:int(v//10)*10
grab('sf/n_city.png',f(cx)-360,f(cy)-360,720,1200,1)          # 0.6 m
grab('sf/n_mid.png',f(cx)-1230,f(cy)-1230,2460,4100//2*2,2)     # 0.6 m
grab('sf/n_near.png',f(cx-5120),f(cy+5120)-10240,10240,4096,2) # 2.5 m
