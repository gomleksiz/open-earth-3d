# compare a relief model with Copernicus heights and the Natural Earth border: stlcmp.py cuba|bahamas|florida
import os,sys,json,math,numpy as np,rasterio,shapely,concurrent.futures as cf; from shapely.geometry import shape; from scipy import ndimage as nd, optimize as op; from PIL import Image
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT='20',GDAL_HTTP_MAX_RETRY='3'); k=sys.argv[1]; n=60
F=[f for f in json.load(open('rel/st.json'))['features'] if f['properties']['name']=='Florida' and f['properties']['admin'].startswith('United')] if k=='florida' else [f for f in json.load(open('peru/ne.json'))['features'] if f['properties']['ADMIN'] in(('Cuba',) if k=='cuba' else ('The Bahamas','Bahamas'))]
P=shape(F[0]['geometry']); B=P.bounds; x0,y0,x1,y1=math.floor(B[0])-1,math.floor(B[1])-1,math.ceil(B[2])+1,math.ceil(B[3])+1; D=np.zeros(((y1-y0)*n,(x1-x0)*n),'f4'); st={}
def t(a):
    la,lo=a; q=f'Copernicus_DSM_COG_30_N{la:02d}_00_W{-lo:03d}_00_DEM'
    try:
        with rasterio.open(f'/vsicurl/https://copernicus-dem-90m.s3.amazonaws.com/{q}/{q}.tif') as d: return a,d.read(1,out_shape=(n,n),resampling=rasterio.enums.Resampling.average),'ok'
    except Exception as e: return a,None,'none' if '404' in str(e) or 'not exist' in str(e) else str(e)[:60]
with cf.ThreadPoolExecutor(8) as e:
    for (la,lo),z,s in e.map(t,[(la,lo) for la in range(y0,y1) for lo in range(x0,x1)]):
        st[s]=st.get(s,0)+1
        if z is not None: D[(y1-1-la)*n:(y1-la)*n,(lo-x0)*n:(lo-x0+1)*n]=z
print('==',k,'DEM',st,'bounds',np.round(B,2)); x,y,z=np.load(f'rel/{k}.npy').T; dem=lambda lo,la:nd.map_coordinates(D,[(y1-la)*n-.5,(lo-x0)*n-.5],order=1,mode='nearest')
sx=(B[2]-B[0])/(x.max()-x.min()); sy=(B[3]-B[1])/(y.max()-y.min()); s=np.random.default_rng(0).permutation(len(x))[:15000]
def m(q): a=sx*(1+q[1]/100); b=sy*(1+q[3]/100); return B[0]+q[0]+a*(x-x.min()),B[1]+q[2]+b*(y-y.min()),a,b
def c(q): lo,la,*_=m(q); h=dem(lo[s],la[s]); return -np.corrcoef(h,z[s])[0,1]
r=min((op.minimize(c,[u,0,v,0],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-7,maxiter=500,initial_simplex=np.array([[u,0,v,0],[u+.05,0,v,0],[u,2,v,0],[u,0,v+.05,0],[u,0,v,2]]))) for u in(0,.04) for v in(0,.04)),key=lambda r:r.fun)
lo,la,a,b=m(r.x); h=dem(lo,la); k2,k0=np.polyfit(h,z,1); print(' start corr',round(-c([0]*4),4),'best',round(-r.fun,4),'shift',r.x.round(3),'metres per unit',round(1/k2,1),'base',round(k0,2),'stretch',round(111320*b*k2,1),'cos ratio',round(a/b*math.cos(math.radians((B[1]+B[3])/2)),3),'step km',round(b*np.median(np.diff(np.unique(np.round(y,3))))*111.3,2))
H=(z-3)/k2; d=H-h; print(' error m 50/90/99',np.percentile(abs(d),[50,90,99]).round(1),'peak model',H.max().round(),'real',D[tuple(slice(None) for _ in D.shape)].max().round(),'at sea level %',round(float((z<3.0005).mean()*100),1))
g=b*np.median(np.diff(np.unique(np.round(y,3)))); W,Q=int((B[2]-B[0]+.4)/g),int((B[3]-B[1]+.4)/g); M=np.zeros((Q,W),bool); M[((B[3]+.2-la)/g).astype(int).clip(0,Q-1),((lo-B[0]+.2)/g).astype(int).clip(0,W-1)]=1; M=nd.binary_closing(M,iterations=1)
gx,gy=np.meshgrid(B[0]-.2+(np.arange(W)+.5)*g,B[3]+.2-(np.arange(Q)+.5)*g); I=shapely.contains_xy(P,gx,gy); miss=I&~M; print(' land missing %',round(miss.sum()/I.sum()*100,2),'extra %',round((M&~I).sum()/I.sum()*100,2))
l,q=nd.label(miss,np.ones((3,3))); L=sorted(((int((l==v).sum()),v) for v in range(1,q+1)),reverse=True)[:8]
for c_,v in L:
    if c_>=4: w=l==v; print('  missing about km2',round(c_*(g*111)**2*math.cos(math.radians(gy[w].mean()))),'at',gy[w].mean().round(2),gx[w].mean().round(2))
isl=list(P.geoms) if hasattr(P,'geoms') else [P]; big=[i for i in isl if i.area*111**2*.9>20]; print(' islands over 20 km2:',len(big),'absent:',[tuple(np.round(i.centroid.coords[0],2)) for i in big if not (M&shapely.contains_xy(i,gx,gy)).any()])
o=np.zeros((Q,W,3),'u1'); o[M&I]=150; o[miss]=(255,40,40); o[M&~I]=(60,120,255); Image.fromarray(o).save(f'rel/{k}_cmp.png')
