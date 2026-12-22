# one country map for the globe: heights from the relief model, colours from the satellite mosaic: land_make.py name -> site/land/name.jpg + name.bin
import sys,os,json,gzip,numpy as np,warnings; warnings.simplefilter('ignore'); from scipy import ndimage as nd; from PIL import Image; from pyproj import Transformer; import shapely,shapely.affinity; from shapely.geometry import shape; from shapely.ops import transform
sys.path.insert(0,'code'); import land_box as LB; k=sys.argv[1]; x0,y0,x1,y1=LB.BOX[k]; p=LB.PX[k]; sx_,sy_=LB.STEP[k]; W,H=(x1-x0)*p,(y1-y0)*p
rgb=np.zeros((H,W,3),'f4'); Z=np.zeros(((y1-y0)*60,(x1-x0)*60),'f4')
for f in os.listdir(f'land/{k}'):
    la,lo=map(int,f[:-4].split('_')); d=np.load(f'land/{k}/{f}'); r,c=y1-1-la,lo-x0
    if 'rgb' in d: rgb[r*p:r*p+p,c*p:c*p+p]=np.moveaxis(d['rgb'],0,2)
    if 'z' in d: Z[r*60:r*60+60,c*60:c*60+60]=d['z']
# heights of the relief model on a lon/lat grid
nx,ny=round((x1-x0)/sx_)+1,round((y1-y0)/sy_)+1; lon=np.linspace(x0,x1,nx); lat=np.linspace(y1,y0,ny); LO,LA=np.meshgrid(lon,lat); src=LB.SRC[k]; t=np.load(src['npy']); x,y,z=t.T
st=json.load(open('rel/st.json'))['features'] if k in('alaska','florida') else json.load(open('peru/ne.json'))['features']
P=[shape(f['geometry']) for f in st if (f['properties'].get('name') if k in('alaska','florida') else f['properties'].get('ADMIN')) in src['who']][0]
if k=='usa': P=shapely.MultiPolygon([q for q in P.geoms if q.bounds[0]>-130 and q.bounds[1]>24 and q.bounds[3]<50])
if k=='japan': P=shapely.MultiPolygon([q for q in P.geoms if q.bounds[0]<150])
wrap=lambda a:np.where(a>180,a-360,np.where(a<-180,a+360,a))
if 'crs' in src:
    T=Transformer.from_crs(4326,src['crs'],always_xy=True); B=transform(T.transform,P).buffer(0).bounds; q=src['q']; sx=(B[2]-B[0])/np.ptp(x); sy=(B[3]-B[1])/np.ptp(y); X,Y=T.transform(wrap(LO),LA); mx=(X-B[0]-q[0]*1e3)/(sx*(1+q[1]/1e3))+x.min(); my=(Y-B[1]-q[2]*1e3)/(sy*(1+q[3]/1e3))+y.min()
elif 'lin' in src: a,b,c,d=src['lin']; mx=(LO-a)/b; my=(LA-c)/d
else: B=P.bounds; q=src['q']; mx=(LO-B[0]-q[0])/((B[2]-B[0])/np.ptp(x)*(1+q[1]/100))+x.min(); my=(LA-B[1]-q[2])/((B[3]-B[1])/np.ptp(y)*(1+q[3]/100))+y.min()
s=np.median(np.diff(np.unique(np.round(x,3)))); xs=np.unique(np.round(x,3)); s=(xs[-1]-xs[0])/round((xs[-1]-xs[0])/s); M=np.full((round(np.ptp(y)/s)+3,round(np.ptp(x)/s)+3),np.nan); M[((y-y.min())/s).round().astype(int)+1,((x-x.min())/s).round().astype(int)+1]=(z-3)*src['m']
ok=np.isfinite(M); M=M[tuple(nd.distance_transform_edt(~ok,return_indices=True)[1])]; u=[(my-y.min())/s+1,(mx-x.min())/s+1]; h=nd.map_coordinates(M,u,order=1,mode='nearest'); on=nd.map_coordinates(ok.astype('f4'),u,order=1,cval=0)
near=nd.map_coordinates(Z,[(y1-LA)*60-.5,(LO-x0)*60-.5],order=1,mode='nearest'); near=np.where(near<1,0,near); h=np.where(on>.45,h,near)
chk=near[on>.99]-h[on>.99]; print(k,'grid',nx,ny,'model cells',int((on>.45).sum()),'median difference from the real heights m',np.median(abs(chk)).round(1),'99%',np.percentile(abs(chk),99).round())
for nm,la,lo,real in LB.PEAK.get(k,[]):      # round the famous peaks use the finer free heights, so they keep their true shape
    lo=lo-360 if k=='alaska' and lo>0 else lo; w=np.clip(2-np.hypot((LO-lo)*np.cos(np.radians(la)),LA-la)*111.2/22,0,1); h=h*(1-w)+np.maximum(h,near)*w
for nm,la,lo,real in LB.PEAK.get(k,[]):      # famous peaks keep their real height
    lo=lo-360 if k=='alaska' and lo>0 else lo; dk=np.hypot((LO-lo)*np.cos(np.radians(la)),LA-la)*111.2; near_=dk<5; i=np.unravel_index(np.where(near_,h,-1).argmax(),h.shape); d2=np.hypot((LO-LO[i])*np.cos(np.radians(la)),LA-LA[i])*111.2; was=h[i]; h=h+max(0,real-was)*np.exp(-(d2/3.6)**1.3); print('  ',nm,round(float(was)),'->',round(float(h[i])))
ed=np.minimum.reduce([(LO-x0),(x1-LO)])/(x1-x0); ev=np.minimum(LA-y0,y1-LA)/(y1-y0); e=np.minimum(ed,ev); h=h*np.clip(e/.05,0,1)**.7; h=np.clip(np.round(h),0,32000).astype('<i2')
os.makedirs('site/land',exist_ok=True); D=np.diff(h,axis=1,prepend=0).astype('<i2'); b=np.frombuffer(D.tobytes(),'u1').reshape(-1,2).T.tobytes(); open(f'site/land/{k}.bin','wb').write(gzip.compress(b,9))
# colours
gap=rgb.sum(2)==0; g=np.asarray(Image.open('site/globe.jpg').crop((0,0,4096,2048)),'f4'); GX=((x0+(np.arange(W)+.5)/p+180)%360)/360*4096-.5; GY=(90-(y1-(np.arange(H)+.5)/p))/180*2048-.5
v=rgb/10000*LB.GAIN.get(k,2.6); v=v*(1+v/4)/(1+v*.55); v=np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-6,1)**(1/2.4)-.055); lum=v.mean(2,keepdims=True); v=np.clip(lum+(v-lum)*1.18,0,1)*255
sea=np.stack([nd.map_coordinates(g[...,c],np.meshgrid(GY,GX,indexing='ij'),order=1,mode='wrap') for c in range(3)],2); 
from rasterio.features import rasterize; from rasterio.transform import from_origin
G=[shape(f['geometry']) for f in json.load(open('peru/ne.json'))['features']]; box=shapely.box(x0,y0,x1,y1); G=[shapely.affinity.translate(q,o) for q in G for o in(0,-360) if shapely.affinity.translate(q,o).intersects(box)]
L=rasterize([(q,1) for q in G],out_shape=(H,W),transform=from_origin(x0,y1,1/p,1/p),dtype='u1').astype(bool); r_,g_,b_=(rgb[...,c]/1e4 for c in range(3))
wet=((b_>.85*g_)&(b_>r_)&(g_<.25))|gap; land=(L&~gap)|(~wet&(nd.distance_transform_edt(~L)<p*.04)); al=nd.gaussian_filter(land.astype('f4'),.8)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); shal=ss(g_-r_,.012,.045); q=8; ok=(~gap&~land).astype('f4')      # clear shallow water keeps its own colour, deep water takes the globe's
S=lambda A:A[:H//q*q,:W//q*q].reshape(H//q,q,W//q,q).mean((1,3)); sg=p*.05/q; w=nd.gaussian_filter(S(ok),sg); up=lambda A:nd.zoom(A,(H/A.shape[0],W/A.shape[1]),order=1)[:H,:W]; am=up(nd.gaussian_filter(S(ok*shal),sg)/(w+.12)); cm=[up(nd.gaussian_filter(S(ok*shal*v[...,c]),sg)/(nd.gaussian_filter(S(ok*shal),sg)+1e-4)) for c in range(3)]
t=nd.gaussian_filter(ss(nd.distance_transform_edt(~gap),1,p*.05),2); aw=shal*t+am*(1-t); sea=np.stack([sea[...,c]*(1-aw)+(v[...,c]*t+cm[c]*(1-t))*aw for c in range(3)],2); a=al[...,None]
hz=nd.zoom(h.astype('f4'),(H/ny,W/nx),order=1)[:H,:W]; gy,gx=np.gradient(nd.gaussian_filter(hz,1.2)); km=111200/p; sh=1+np.clip((gx/np.cos(np.radians((y0+y1)/2))+gy)/km*LB.SHADE.get(k,2.4),-.42,.34)      # light from the north-west
Image.fromarray((np.clip(v*sh[...,None],0,255)*a+sea*(1-a)).astype('u1')).save(f'site/land/{k}.jpg',quality=82,optimize=True)
print('  files MB',[round(os.path.getsize(f'site/land/{k}.{e}')/1e6,2) for e in('jpg','bin')],(W,H))
