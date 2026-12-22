# one country for the globe from its relief model: make.py id... -> ../site/land/<id>.jpg + .bin, out/<id>.json
# heights: the model (Natural Earth border, Terrarium heights); round it Copernicus GLO-90; colours: ESA WorldCover Sentinel-2 2021 (CC BY 4.0)
import os,sys,json,gzip,re,time,unicodedata,warnings,numpy as np,rasterio,shapely; warnings.simplefilter('ignore'); import concurrent.futures as cf; from rasterio.enums import Resampling as RS; from rasterio.windows import Window; from rasterio.features import rasterize; from rasterio.transform import from_origin; from scipy import ndimage as nd; from PIL import Image; from shapely.geometry import shape; from shapely import affinity
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='20',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_RETRY_DELAY='1',VSI_CACHE='TRUE'); rasterio.env.GDAL_AUTO=1
slug=lambda s:re.sub(r'\W+','_',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('_'); F=json.load(open('../peru/ne.json'))['features']; NE={slug(f['properties']['NAME']):f for f in F}; NE['macedonia']=NE.get('north_macedonia') or NE.get('macedonia'); SH=[shape(f['geometry']) for f in F]
THE={'bahamas','netherlands','maldives','gambia','philippines','united_arab_emirates','marshall_is','dem_rep_congo','dominican_rep','faeroe_is','falkland_is','isle_of_man'}
def cluster(P):      # the main part of the country, not its far islands
    g=sorted((q for q in getattr(P,'geoms',[P]) if q.geom_type=='Polygon'),key=lambda q:-q.area); sets=[]
    c=g[0]; big=max(c.bounds[2]-c.bounds[0],c.bounds[3]-c.bounds[1]); lim=max(.25 if big<.5 else 1.5,min(6,big*.35)); use=[c]; rest=g[1:]; more=True
    while more:
        more=False; H=shapely.box(*shapely.union_all(use).bounds)
        for q in rest[:]:
            if q.distance(H)<lim: use.append(q); rest.remove(q); more=True
        if len(use)>400: use=[shapely.union_all(use)]
    return shapely.union_all(use)
def read(u,tla,tlo,x0,y1,px,py,W,H,bands,rs):      # the part of a 1 degree tile inside the map, at the map's resolution
    c0,c1=max(0,round((tlo-x0)*px)),min(W,round((tlo+1-x0)*px)); r0,r1=max(0,round((y1-tla-1)*py)),min(H,round((y1-tla)*py))
    if c1<=c0 or r1<=r0: return None
    try:
        with rasterio.open('/vsicurl/'+u) as d:
            w=Window((x0+c0/px-tlo)*d.width,(tla+1-(y1-r0/py))*d.height,(c1-c0)/px*d.width,(r1-r0)/py*d.height); return r0,c0,d.read(bands,window=w,out_shape=(len(bands),r1-r0,c1-c0),resampling=rs,boundless=False)
    except Exception as e:
        if '404' in str(e) or 'not exist' in str(e) or 'No such' in str(e): return None
        return 'ERR '+str(e)[:90]
def one(k):
    if os.path.exists(f"out/{k}.json") and os.path.exists(f"../site/land/{k}.jpg"): return k+": have"
    t0=time.time(); m=np.load(f'm/{k}.npz'); M=m['z'].astype('f4'); a,b,c,e=m['lin']; f=NE[k]; P=shapely.make_valid(shape(f['geometry']))
    if P.bounds[2]-P.bounds[0]>180: P=shapely.MultiPolygon([affinity.translate(q,360) if q.bounds[2]<0 else q for q in P.geoms if q.geom_type=='Polygon'])
    if a>180-1e-6 and P.bounds[2]<180: a-=360
    C=P if k in('malaysia',) else cluster(P); X0,Y0,X1,Y1=C.bounds; pad=max(.06,.09*max((X1-X0)*np.cos(np.radians((Y0+Y1)/2)),Y1-Y0)); cl=np.cos(np.radians((Y0+Y1)/2)); X0-=pad/cl; X1+=pad/cl; Y0=max(-85,Y0-pad); Y1=min(84,Y1+pad)
    area=(X1-X0)*cl*(Y1-Y0); py=min(5000,int(np.sqrt(4.4e6/area))); py=py if py>8 else 8; px=max(6,int(py*cl)); x0=np.floor(X0*px)/px; x1=np.ceil(X1*px)/px; y0=np.floor(Y0*py)/py; y1=np.ceil(Y1*py)/py; W,H=round((x1-x0)*px),round((y1-y0)*py)
    pz=max(12,min(1200,int(np.sqrt(3.4e5/area)))); pzx=max(8,int(pz*cl)); nx,ny=round((x1-x0)*pzx)+1,round((y1-y0)*pz)+1; Wz,Hz=nx+1,ny+1
    rgb=np.zeros((H,W,3),'f4'); Z=np.zeros((Hz,Wz),'f4'); J=[]
    for la in range(int(np.floor(y0)),int(np.ceil(y1))):
        for lo in range(int(np.floor(x0)),int(np.ceil(x1))):
            w=(lo+180)%360-180; n=f'{"N" if la>=0 else "S"}{abs(la):02d}',f'{"E" if w>=0 else "W"}{abs(w):03d}'
            if not any(q.intersects(shapely.box(w,la,w+1,la+1)) for q in SH_near(w,la)): continue
            J+=[(rgb,(f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{n[0]}/ESA_WorldCover_10m_2021_v200_{n[0]}{n[1]}_S2RGBNIR.tif',la,lo,x0,y1,px,py,W,H,[1,2,3],RS.average)),(Z,(f'https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{n[0]}_00_{n[1]}_00_DEM/Copernicus_DSM_COG_30_{n[0]}_00_{n[1]}_00_DEM.tif',la,lo,x0,y1,pzx,pz,Wz,Hz,[1],RS.average))]
    bad=0; miss=0
    with cf.ThreadPoolExecutor(int(os.environ.get('TH','14'))) as ex:
        for (A,g),r in zip(J,ex.map(lambda j:read(*j[1]),J)):
            if isinstance(r,str): r=read(*g)
            if isinstance(r,str): bad+=1; print(k,r); continue
            if r is None: miss+=1; continue
            r0,c0,v=r; v=np.nan_to_num(v.astype('f4')); 
            if A.ndim==3: A[r0:r0+v.shape[1],c0:c0+v.shape[2]]=np.moveaxis(v,0,2)
            else: A[r0:r0+v.shape[1],c0:c0+v.shape[2]]=v[0]
    t1=time.time(); lon=np.linspace(x0,x1,nx); lat=np.linspace(y1,y0,ny); LO,LA=np.meshgrid(lon,lat); near=nd.map_coordinates(Z,[(y1-LA)*pz-.5,(LO-x0)*pzx-.5],order=1,mode='nearest'); near=np.where(near<.5,0,near)
    ok=np.isfinite(M); T=M[tuple(nd.distance_transform_edt(~ok,return_indices=True)[1])]-3; st=max(1,(x1-x0)/(nx-1)/b/1.6); T=nd.uniform_filter(T,max(1,round(st))) if st>1.5 else T; u=[(LA-c)/e,(LO-a)/b]; h=nd.map_coordinates(T,u,order=1,mode='nearest'); on=nd.map_coordinates(ok.astype('f4'),u,order=1,cval=0); full=on>.99
    s=full&(h>.12); K=567. ; r_=float((near[s]*h[s]).sum()/(h[s]**2).sum()) if s.sum()>50 else 0; h=h*K; df=abs(near[full]-h[full]); md,p95=(float(np.median(df)),float(np.percentile(df,95))) if full.any() else (0,0); w_=np.clip((on-.3)/.4,0,1); w_=w_*0 if full.sum()<30 or md>75 or (x1-x0)/(nx-1)<b*.45 else w_; h=h*w_+near*(1-w_)
    h0=h.copy(); ed=np.minimum.reduce([LO-x0,x1-LO])/(x1-x0); ev=np.minimum(LA-y0,y1-LA)/(y1-y0); h=h*np.clip(np.minimum(ed,ev)/.05,0,1)**.7; h=np.clip(np.round(h),0,32000).astype('<i2'); D=np.diff(h,axis=1,prepend=0).astype('<i2'); by=np.frombuffer(D.tobytes(),'u1').reshape(-1,2).T.tobytes(); os.makedirs('../site/land',exist_ok=True); open(f'../site/land/{k}.bin','wb').write(gzip.compress(by,9,mtime=0))
    gap=rgb.sum(2)==0; G=np.asarray(Image.open('../site/globe.jpg').crop((0,0,4096,2048)),'f4'); GX=((x0+(np.arange(W)+.5)/px+180)%360)/360*4096-.5; GY=(90-(y1-(np.arange(H)+.5)/py))/180*2048-.5
    bright=np.percentile(rgb[~gap].mean(1),60)/1e4 if (~gap).any() else .1; gain=2.6*np.clip(.17/bright,.55,1.) ; v=rgb/1e4*gain; v=v*(1+v/4)/(1+v*.55); v=np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-6,1)**(1/2.4)-.055); lum=v.mean(2,keepdims=True); v=np.clip(lum+(v-lum)*1.18,0,1)*255
    sea=np.stack([nd.map_coordinates(G[...,i],np.meshgrid(GY,GX,indexing='ij'),order=1,mode='wrap') for i in range(3)],2); bx=shapely.box(x0,y0,x1,y1); L=rasterize([(q,1) for s_ in SH for o in(0,360,-360) for q in [affinity.translate(s_,o) if o else s_] if q.intersects(bx)] or [(bx,0)],out_shape=(H,W),transform=from_origin(x0,y1,1/px,1/py),dtype='u1').astype(bool)
    q_=py*(y1-y0)/200; r1,g1,b1=(rgb[...,i]/1e4 for i in range(3)); wet=((b1>.85*g1)&(b1>r1)&(g1<.25))|gap; land=(L&~gap&~(wet&(nd.gaussian_filter(near_up(near,H,W),1)<.5)))|(~wet&(nd.distance_transform_edt(~L)<max(6,py*.04))); al=nd.gaussian_filter(land.astype('f4'),.8)[...,None]
    ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); shal=ss(g1-r1,.012,.045); q=8; okw=(~gap&~land).astype('f4'); S=lambda A:A[:H//q*q,:W//q*q].reshape(H//q,q,W//q,q).mean((1,3)); sg=max(2.,q_*1.6/q*4); wt=nd.gaussian_filter(S(okw),sg); up=lambda A:near_up(A,H,W)
    am=up(nd.gaussian_filter(S(okw*shal),sg)/(wt+.12)); cm=[up(nd.gaussian_filter(S(okw*shal*v[...,i]),sg)/(nd.gaussian_filter(S(okw*shal),sg)+1e-4)) for i in range(3)]; t=nd.gaussian_filter(ss(nd.distance_transform_edt(~gap),1,max(8,q_*4)),2); aw=shal*t+am*(1-t); sea=np.stack([sea[...,i]*(1-aw)+(v[...,i]*t+cm[i]*(1-t))*aw for i in range(3)],2)
    hz=near_up(h0.astype('f4'),H,W); gy,gx=np.gradient(nd.gaussian_filter(hz,1.2)); km=111200/py; sh=1+np.clip((gx+gy)/km*min(2.4,.9+km/500),-.42,.34); Image.fromarray((np.clip(v*sh[...,None],0,255)*al+sea*(1-al)).astype('u1')).save(f'../site/land/{k}.jpg',quality=78,optimize=True,progressive=True)
    p=f['properties']; n=p['NAME_LONG'] if len(p['NAME_LONG'])<34 else p['NAME']; n=('The ' if k in('bahamas','gambia') else '')+n.replace('The ',''); span=max((x1-x0)*cl,y1-y0)*111.2e3; o=dict(id=k,n=n,y=round((y0+y1)/2,3),x=round((x0+x1)/2,3),d=round(span*1.35),r=round(span*.62),box=[round(q,6) for q in(x0,y0,x1,y1)],nx=nx,ny=ny,c=p['CONTINENT'] if not p['CONTINENT'].startswith('Seven') else 'Islands and Antarctica'); os.makedirs('out',exist_ok=True); json.dump(o,open(f'out/{k}.json','w'),ensure_ascii=False)
    return f'{k}: img {W}x{H} heights {nx}x{ny} tiles {len(J)//2} none {miss} failed {bad} | model share {float((w_>.5).mean()):.0%} scale {r_:.0f} m/mm, differs {md:.0f} m typical, {p95:.0f} at worst 5% | top {h.max()} m | kB {os.path.getsize(f"../site/land/{k}.jpg")//1000}+{os.path.getsize(f"../site/land/{k}.bin")//1000} | {t1-t0:.0f}+{time.time()-t1:.0f} s'
near_up=lambda A,H,W:nd.map_coordinates(A,np.meshgrid((np.arange(H)+.5)/H*A.shape[0]-.5,(np.arange(W)+.5)/W*A.shape[1]-.5,indexing='ij'),order=1,mode='nearest'); TR=shapely.STRtree(SH); SH_near=lambda w,la:[SH[i] for i in TR.query(shapely.box(w,la,w+1,la+1))]
if __name__=='__main__':
    ks=sys.argv[1:]
    with cf.ProcessPoolExecutor(int(os.environ.get('NP','3'))) as e:
        for f in cf.as_completed([e.submit(one,k) for k in ks]):
            try: print(f.result(),flush=True)
            except Exception as x: import traceback; print('FAIL',repr(x)[:300],flush=True)
