# country relief models (STL, 1 mm = about 10 km, plain lat/lon) -> m/<id>.npz: height grid in mm and its place on the map
import zipfile,glob,json,re,sys,os,numpy as np,shapely,unicodedata; from shapely.geometry import shape; from shapely import affinity; from rasterio.features import rasterize; from rasterio.transform import Affine; from scipy import ndimage as nd,optimize; from scipy.signal import fftconvolve; import concurrent.futures as cf
T=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); slug=lambda s:re.sub(r'\W+','_',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('_')
NE={slug(f['properties']['NAME']):f for f in json.load(open('../peru/ne.json'))['features']}; NE['macedonia']=NE.get('north_macedonia') or NE.get('macedonia')
def grid(b):
    v=np.frombuffer(b,T,-1,84)['v']; e1=v[:,1]-v[:,0]; e2=v[:,2]-v[:,0]; up=(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])>1e-7; t=v[up].reshape(-1,3); x,y=t[:,0],t[:,1]; xs=np.unique(np.round(x,3)); d=np.diff(xs); s=np.median(d[d>.6*np.median(d)]); s=(xs[-1]-xs[0])/round((xs[-1]-xs[0])/s); ys=np.unique(np.round(y,3)); sy=np.median(np.diff(ys)[np.diff(ys)>.6*s]) if len(ys)>1 else s; sy=(ys[-1]-ys[0])/max(1,round((ys[-1]-ys[0])/sy))
    j=((x-xs[0])/s).round().astype(int); i=((y-ys[0])/sy).round().astype(int); M=np.full((i.max()+1,j.max()+1),np.nan,'f4'); M[i,j]=t[:,2]; return M,float(xs[0]),float(ys[0]),float(s),float(sy)
def one(a):
    z,n=a; k=n[:-11]
    if os.path.exists(f'm/{k}.npz'): return k,'have'
    if k not in NE: return k,'NO OUTLINE'
    M,x0,y0,s,sy=grid(zipfile.ZipFile(z).read(n)); ok=np.isfinite(M); P0=shapely.make_valid(shape(NE[k]['geometry'])); best=None; PS=[P0]
    if P0.bounds[2]-P0.bounds[0]>180: PS=[shapely.MultiPolygon([affinity.translate(q,360) if q.bounds[2]<0 else q for q in P0.geoms if q.geom_type=='Polygon'])]
    h,w=ok.shape; f=max(1,int(np.ceil(max(h,w)/420))); mk=ok[:h//f*f,:w//f*f].reshape(h//f,f,w//f,f).mean((1,3)).astype('f4') if min(h,w)>=f else ok.astype('f4'); C=111.2/10.27
    for P in PS:
        big=max(getattr(P,'geoms',[P]),key=lambda q:q.area); la={round((P.bounds[1]+P.bounds[3])/2,2),round((big.bounds[1]+big.bounds[3])/2,2),round(P.representative_point().y,2)}
        for l in la:
            sx=C*np.cos(np.radians(l)); dx,dy=s*f/sx,sy*f/C; bx=P.bounds if (P.bounds[2]-P.bounds[0])/dx<2500 else (big.bounds[0]-w*f*dx/f,big.bounds[1]-h*dy,big.bounds[2]+w*dx,big.bounds[3]+h*dy); W=int((bx[2]-bx[0])/dx)+3; H=int((bx[3]-bx[1])/dy)+3
            if W*H>4e7: continue
            R=rasterize([(P,1)],out_shape=(H,W),transform=Affine(dx,0,bx[0]-dx,0,dy,bx[1]-dy),dtype='u1',all_touched=min(mk.shape)<40).astype('f4'); pad=np.pad(R,((mk.shape[0],)*2,(mk.shape[1],)*2)); c=fftconvolve(pad,mk[::-1,::-1],mode='valid'); i,j=np.unravel_index(c.argmax(),c.shape); sc=c[i,j]/max(1,mk.sum())
            if best is None or sc>best[0]: best=(sc,bx[0]-dx+(j-mk.shape[1]+.5/f)*dx,bx[1]-dy+(i-mk.shape[0]+.5/f)*dy,s/sx,sy/C,P)
    sc,lo0,la0,dx,dy,P=best; ii,jj=np.nonzero(ok|nd.binary_dilation(ok,iterations=6)); r=np.random.default_rng(1); q=r.permutation(len(ii))[:60000]; ii,jj=ii[q],jj[q]; val=ok[ii,jj]
    # fine fit against the border itself
    ext=(lo0-20*dx,la0-20*dy,lo0+(w+20)*dx,la0+(h+20)*dy); g=max((ext[2]-ext[0])/3000,(ext[3]-ext[1])/3000,min(dx,dy)/3); W,H=int((ext[2]-ext[0])/g)+1,int((ext[3]-ext[1])/g)+1; R=rasterize([(P,1)],out_shape=(H,W),transform=Affine(g,0,ext[0],0,g,ext[1]),dtype='u1').astype('f4'); B=nd.gaussian_filter(R,max(1,dx/g)); 
    def err(p):
        x=lo0+p[0]*dx+jj*dx*(1+p[2]/w); y=la0+p[1]*dy+ii*dy*(1+p[3]/h); v=nd.map_coordinates(B,[(y-ext[1])/g-.5,(x-ext[0])/g-.5],order=1,cval=0); return np.mean((v-val)**2)
    o=min((optimize.minimize(err,[a,b,0,0],method='Nelder-Mead',options=dict(xatol=.02,fatol=1e-6,initial_simplex=np.array([[a,b,0,0],[a+2,b,0,0],[a,b+2,0,0],[a,b,3,0],[a,b,0,3]]))) for a,b in((0,0),)),key=lambda o:o.fun); p=o.x; x=lo0+p[0]*dx+jj*dx*(1+p[2]/w); y=la0+p[1]*dy+ii*dy*(1+p[3]/h); X=((x-ext[0])/g).astype(int).clip(0,W-1); Y=((y-ext[1])/g).astype(int).clip(0,H-1); hit=(R[Y,X]>.5)==val
    np.savez_compressed(f'm/{k}.npz',z=M,lin=[lo0+p[0]*dx,dx*(1+p[2]/w),la0+p[1]*dy,dy*(1+p[3]/h)]); return k,f'grid {w}x{h} step {dx*111.2*np.cos(np.radians(la0)):.2f} km first {sc:.2f} border agrees {hit.mean():.1%} shift {np.round(p,1).tolist()} lon {lo0:.1f}..{lo0+w*dx:.1f} lat {la0:.1f}..{la0+h*dy:.1f} mm {np.nanmin(M):.2f}..{np.nanmax(M):.1f}'
if __name__=='__main__':
    J=[(i.file_size,z,i.filename) for z in glob.glob('stl/*.zip') for i in zipfile.ZipFile(z).infolist()]; J=sorted(J); D={}; [D.setdefault(j[2],j) for j in J if j[2][:-11] not in('usa','antarctica','peru','florida','alaska','mexico','japan','cuba','bahamas','norfolk_island','ashmore_and_cartier_is') and not os.path.exists(f'm/{j[2][:-11]}.npz')]; J=list(D.values()); J=[j for j in J if j[0]<float(sys.argv[2])*1e6 and j[0]>=float(sys.argv[1])*1e6]
    with cf.ProcessPoolExecutor(2) as e:
        for r in e.map(one,[j[1:] for j in J]): print(*r,flush=True)
