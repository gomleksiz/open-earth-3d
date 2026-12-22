# aerial photo of an area (0.6 m) from the USGS image service -> sf/n_big.png. Run in the area's work folder.
import urllib.request,urllib.parse,io,json,sys; sys.path.insert(0,'code'); from area import D; from concurrent.futures import ThreadPoolExecutor as E; from PIL import Image
U='https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPPlus/ImageServer/'
def get(p,q):
    for k in range(5):
        try: return urllib.request.urlopen(U+p+'?'+urllib.parse.urlencode(q),timeout=40).read()
        except Exception as e: err=e
    raise err
h=D['half']; k=max(1,round(h/600)); w=2*h/k; n=round(w/.6); l,b=D['cx']-h,D['cy']-h
q=json.loads(get('query',dict(geometry=f"{D['cx']},{D['cy']}",geometryType='esriGeometryPoint',inSR=32610,spatialRel='esriSpatialRelIntersects',where='Category=1',outFields='Name,Year',returnGeometry='false',f='json'))); print([f['attributes'] for f in q.get('features',[])])
def t(a): i,j=a; return a,Image.open(io.BytesIO(get('exportImage',dict(bbox=f'{l+j*w},{b+2*h-(i+1)*w},{l+(j+1)*w},{b+2*h-i*w}',bboxSR=32610,imageSR=32610,size=f'{n},{n}',format='png',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',f='image')))).convert('RGB')
o=Image.new('RGB',(n*k,n*k))
with E(4) as e:
    for (i,j),im in e.map(t,[(i,j) for i in range(k) for j in range(k)]): o.paste(im,(j*n,i*n))
o.save('sf/n_big.png'); print(o.size)
