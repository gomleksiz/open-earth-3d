# one 2 km town in 3D: make.py name -> site/spot/name.bin (gzipped JSON) + name.jpg (ground)
import sys,json,gzip,pickle,math,os,zlib,numpy as np,shapely,shapely.ops,warnings; warnings.simplefilter('ignore'); from shapely import affinity; from scipy import ndimage as nd; from pyproj import Transformer; from PIL import Image,ImageDraw; from rasterio.features import rasterize; from rasterio.transform import from_origin
k=sys.argv[1]; la,lo=json.load(open('tw/spots.json'))[k][1:]; LK=json.load(open('tw/style.json'))[k]; H=1000; T=Transformer.from_crs(4326,f'+proj=tmerc +lat_0={la} +lon_0={lo} +ellps=WGS84',always_xy=True).transform; FR=k=='france'; box=shapely.box(-H,-H,H,H); rng=np.random.default_rng(zlib.crc32(k.encode()))
P=lambda g:shapely.transform(g,lambda q:np.column_stack(T(q[:,0],q[:,1]))); d={q:v.astype('f4') for q,v in np.load(f'tw/d/{k}.npz').items()}; L=lambda f:pickle.load(open(f'tw/d/{k}_{f}.pkl','rb')) if os.path.exists(f'tw/d/{k}_{f}.pkl') else []
def holes(a):      # places the free photo leaves out: take the colour of the ground nearby
    b=nd.binary_dilation(a[:3].sum(0)<=0,iterations=1)
    if not 0<b.mean()<.9: return a
    g=(~b).astype('f4'); f=np.stack([np.full(c.shape,np.median(c[~b]),'f4') for c in a])
    for sg in(40,12,4,1.5): w=nd.gaussian_filter(g,sg); m=np.clip(w*4,0,1); f=f*(1-m)+np.stack([nd.gaussian_filter(c*g,sg) for c in a])/np.maximum(w,1e-4)*m
    return np.where(b,f,a)
d['rgb']=holes(d['rgb'])
polys=lambda g:[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1]
clip=lambda g:shapely.make_valid(g).intersection(box)
# water and ground
W=[q for r in L('water') if 'Poly' in r['geometry'].geom_type for q in polys(clip(P(r['geometry'])))]; sea=[q for r in L('water') if 'Poly' in r['geometry'].geom_type and r['subtype'] in(('river',) if FR else ('ocean',)) for q in polys(clip(P(r['geometry'])))]
ras=lambda G,n,v=1:rasterize([(q,v) for q in G],out_shape=(n,n),transform=from_origin(-H,H,2*H/n,2*H/n),dtype='u1') if G else np.zeros((n,n),'u1')
z=d['z'][0]; z=nd.gaussian_filter(nd.minimum_filter(nd.median_filter(z,5),5),2.2); wm=ras(sea,200).astype(bool); hd=f'spots/hd/{k}_l.npz'; LZ=dict(np.load(hd)) if os.path.exists(hd) else None; HAG=None
if LZ:
    fil=lambda a:a[tuple(nd.distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True))]
    if 'gnd' in LZ:
        g0=LZ['gnd']; has=nd.binary_dilation(np.isfinite(g0),iterations=6); dt=nd.gaussian_filter(nd.median_filter(fil(g0)[::2,::2],3),1.2); has=has[::2,::2]; tp=LZ['top']; tp=np.where(np.isfinite(tp),tp,-999); tp=np.maximum.reduce([tp[::2,::2],tp[1::2,::2],tp[::2,1::2],tp[1::2,1::2]]); tp=np.where(tp<-900,dt,tp)
        MU=nd.gaussian_filter(LZ['mu'],2)[::2,::2]/np.maximum(nd.gaussian_filter(LZ['n'],2)[::2,::2],1e-3)
    else: dt=LZ['dtm']; has=np.isfinite(dt); dt=fil(dt); tp=np.where(np.isfinite(LZ['dsm']),LZ['dsm'],dt); MU=np.where(nd.maximum_filter(d['tree'][0],7)>2,1.,0)
    HAG=np.where(has,np.clip(tp-dt,0,110 if FR else 70),0); off=np.median((z-dt[5::10,5::10])[has[5::10,5::10]]) if has.any() else 0; print('laser ground covers',has.mean().round(3),'offset',round(float(off),1)); m10=nd.uniform_filter(dt,10)[5::10,5::10]; h10=has[5::10,5::10]; z=np.where(h10,m10,z-off)
z=z if FR else np.where(nd.binary_erosion(wm,iterations=1),-.4,np.maximum(z,.35) if sea else z); z=nd.gaussian_filter(z,.35 if LZ else .8); n=201
if FR:      # 5 m grid, so quay walls and terraces stay steep; the river lies flat
    rv=ras(sea,2000).astype(bool)&(ras([shapely.LineString(b['p']).buffer(b['w']/2+2) for b in json.load(open('spots/france_br.json'))],2000)==0); lv=float(np.median(dt[rv])); al=ras(sea,2000).astype(bool); dt=np.where(al,lv,dt); x_,y_=np.meshgrid(np.arange(2000)-999.5,999.5-np.arange(2000)); print('river level',round(lv,1))
    gp=np.asarray(Image.open('spots/hd/france_p.png').resize((2000,2000),Image.BOX)).astype('f4'); gp=nd.uniform_filter(gp,(3,3,1)); MU=np.maximum(MU,nd.maximum_filter((gp[...,1]>gp[...,0]*1.0)&(gp[...,1]>gp[...,2]*1.06),5)); MU=np.where(ras([shapely.LineString(b['p']).buffer(b['w']/2+4) for b in json.load(open('spots/france_br.json'))]+[shapely.Point(0,0).buffer(84)],2000)>0,0,MU)
    HAG=np.where(al|((x_-586)**2+(y_+579)**2<85**2),0,HAG); z=nd.uniform_filter(dt,5)[2::5,2::5]; n=401
m_=z.shape[0]-1; yy,xx=np.meshgrid(np.linspace(0,m_,n),np.linspace(0,m_,n),indexing='ij'); Z=nd.map_coordinates(z,[yy,xx],order=1); c_=z.shape[0]//2; z0=float(z[c_-5:c_+5,c_-5:c_+5].mean())
def at(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); u=np.clip((x+H)/(2*H)*(n-1),0,n-1.0001); v=np.clip((H-y)/(2*H)*(n-1),0,n-1.0001); j=u.astype(int); i=v.astype(int); a=u-j; b=v-i; A,B_,C_,D_=Z[i,j],Z[i,j+1],Z[i+1,j],Z[i+1,j+1]
    return np.where(a+b<=1,A+a*(B_-A)+b*(C_-A),D_+(1-a)*(C_-D_)+(1-b)*(B_-D_))
# buildings
GH=np.load(f'tw/d/{k}_h.npy') if os.path.exists(f'tw/d/{k}_h.npy') else None; out=[]; src=dict(measured=0,mapped=0,floors=0,estimated=0); seen=[]; foot=[]
ROOF=LK['roof']
B=sorted(((P(r['geometry']),r) for r in L('bld') if not r['is_underground']),key=lambda a:-a[0].area); tree=None
xp=lambda a,b:a[0]*b[1]-a[1]*b[0]
def rect(p):
    m=p.minimum_rotated_rectangle
    if m.geom_type!='Polygon': return None,0
    c=np.array(m.exterior.coords)[:4]; e=np.hypot(*(np.roll(c,-1,0)-c).T); c=c if e[0]>=e[1] else np.roll(c,-1,0)
    if not shapely.Polygon(c).exterior.is_ccw: c=c[::-1]; c=np.roll(c,-1,0) if np.hypot(*(c[1]-c[0]))<np.hypot(*(c[2]-c[1])) else c
    return c,p.area/max(m.area,1e-6)
def split(p,dp=0):      # cut an L, T or U shape into boxes along the lines of its own walls
    c,f=rect(p)
    if f>.9 or p.area<45 or dp>3 or len(p.exterior.coords)>60: return [p]
    p=shapely.Polygon(shapely.simplify(p,.8).exterior.coords); X=np.array(p.exterior.coords)[:-1]; X=X if p.exterior.is_ccw else X[::-1]; m=len(X); best=None
    for i in range(m):
        a,o,b=X[i-1],X[i],X[(i+1)%m]
        if xp(o-a,b-o)>=-.3: continue
        for d in((o-a),(o-b)):
            L_=np.hypot(*d)
            if L_<.5: continue
            d=d/L_; ln=shapely.LineString([o-d*.05,o+d*200]); 
            try: G_=[g for g in shapely.ops.split(p,ln).geoms if g.area>.5]
            except Exception: continue
            if len(G_)<2 or min(g.area for g in G_)<8: continue
            v=sum(g.area*rect(g)[1] for g in G_)/p.area
            if best is None or v>best[0]: best=(v,G_)
    if not best or best[0]<f+.03: return [p]
    return [y for g in best[1] for y in split(g,dp+1)]
def solid(p,dp=0):      # courtyards stay open: cut a ring-shaped block through its courtyards
    p=shapely.Polygon(p.exterior,[r for r in p.interiors if shapely.Polygon(r).area>7])
    if not p.interiors or dp>9: return [shapely.Polygon(p.exterior)]
    r=max(p.interiors,key=lambda r:shapely.Polygon(r).area); c=shapely.Polygon(r).centroid; m,_=rect(shapely.Polygon(r)); d=(m[2]-m[1])/np.hypot(*(m[2]-m[1])) if m is not None else np.array([1.,0]); o=np.array([c.x,c.y])
    try: g=[q for q in shapely.ops.split(p,shapely.LineString([o-d*400,o+d*400])).geoms if q.area>3]
    except Exception: g=[]
    return [y for q in g for y in solid(q,dp+1)] if len(g)>1 else [shapely.Polygon(p.exterior)]
def attic(p,h):         # a steep zinc attic along the free walls, none where the neighbour's wall stands
    P_=np.array(p.exterior.coords)[:-1]; P_=P_ if p.exterior.is_ccw else P_[::-1]; m=len(P_); E=np.roll(P_,-1,0)-P_; l=np.hypot(*E.T)
    if m>40 or l.min()<.05: return None
    U=E/l[:,None]; N_=np.c_[U[:,1],-U[:,0]]; free=[]
    for i in range(m):
        q=[P_[i]+E[i]*t+N_[i]*1.4 for t in(.25,.5,.75)]; free.append(sum(BM[min(1999,max(0,int(H-y))),min(1999,max(0,int(x+H)))]>h-4 for x,y in q)<2)
    if not any(free): return None
    I=[]
    for i in range(m):
        a,b=i-1,i; da,db=1.25*free[a],1.25*free[b]; cr=xp(U[a],U[b])
        if abs(cr)<.17: v=P_[i]-(N_[a]*da+N_[b]*db)/2
        else: A=P_[i]-N_[a]*da; B_=P_[i]-N_[b]*db; v=A+U[a]*xp(B_-A,U[b])/cr
        if np.hypot(*(v-P_[i]))>4: return None
        I.append(v)
    q=shapely.Polygon(I)
    return np.vstack([P_,I]) if q.is_valid and q.area>.3*p.area and q.exterior.is_ccw else None
S2=np.stack(d['rgb'][:3],2)/1e4
def rcol(q):
    if q.area<260: return -1
    c=q.centroid; i,j=int((H-c.y)/5),int((c.x+H)/5); v=S2[max(0,i-1):i+2,max(0,j-1):j+2].reshape(-1,3).mean(0)*2.9; v=np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-6,1)**(1/2.4)-.055).clip(.12,.95); a,b_,c_=(v*15.99).astype(int); return int(a*256+b_*16+c_)
def fit(p,base,h,s,A):
    ring,f=rect(p); poly=np.array(p.exterior.coords)[:-1]; poly=poly if shapely.Polygon(poly).exterior.is_ccw else poly[::-1]; box=ring is not None and f>.84; R0=ring if box else poly
    if ring is None: return R0,h,0,0,0
    e=[ring[1]-ring[0],ring[2]-ring[1]]; W1=np.hypot(*e[1]); 
    if HAG is not None:
        q=p.buffer(-.9); q=q if q.area>6 else p.buffer(-.3); x0,y0,x1,y1=p.bounds; i0,i1,j0,j1=max(0,int(H-y1)),min(2000,int(H-y0)+1),max(0,int(x0+H)),min(2000,int(x1+H)+1); i0,j0=min(i0,1999),min(j0,1999); i1,j1=max(i1,i0+1),max(j1,j0+1); I,J=np.mgrid[i0:i1,j0:j1]; X=J.ravel()-H+.5; Y=H-I.ravel()-.5; w=shapely.contains_xy(q,X,Y)&has[i0:i1,j0:j1].ravel(); 
        if w.sum()>=6:
            v=(HAG+dt)[i0:i1,j0:j1].ravel()[w]-base; X,Y=X[w],Y[w]; k_=v>1.8
            if k_.mean()>.5:
                X,Y,v=X[k_],Y[k_],v[k_]; md=np.median(v); k_=abs(v-md)<max(4,md*.7); X,Y,v=X[k_],Y[k_],v[k_]; fl=np.median(v); best=(np.abs(v-fl).mean()*.95,R0,float(fl),0,0)
                if box and len(v)>=8 and W1<30:
                    c=ring.mean(0); 
                    for t_,rg in(('g',ring),('g',np.roll(ring,-1,0)),('h',ring),('s',ring),('s',np.roll(ring,-1,0)),('s',np.roll(ring,-2,0)),('s',np.roll(ring,-3,0))):
                        ux=rg[1]-rg[0]; l=np.hypot(*ux); ux=ux/l; uy=np.array([-ux[1],ux[0]]); wd=np.hypot(*(rg[2]-rg[1])); a=(X-c[0])*ux[0]+(Y-c[1])*ux[1]; b_=(X-c[0])*uy[0]+(Y-c[1])*uy[1]
                        F=1-abs(b_)/(wd/2) if t_=='g' else np.minimum(1,np.minimum(wd/2-abs(b_),l/2-abs(a))/(wd/2)) if t_=='h' else (b_+wd/2)/wd
                        M=np.c_[np.ones(len(F)),F]; ok=np.ones(len(F),bool)
                        for _ in range(3): co=np.linalg.lstsq(M[ok],v[ok],rcond=None)[0]; rs=abs(M@co-v); ok=rs<=max(.25,np.percentile(rs,80))
                        ev,rs_=co[0],co[1]; er=np.minimum(rs,3).mean()+(.02 if t_=='g' else .04 if t_=='h' else .1)
                        if rs_>.5 and (not FR or rs_<(2.6 if t_=='s' else 6)) and rs_/(wd/2 if t_!='s' else wd)<2.2 and ev>1.4 and er<best[0]: best=(er,rg,float(ev+rs_),float(rs_),dict(g=1,h=2,s=3)[t_])
                return best[1],max(2.2,min(110,best[2])),best[3],best[4],1
    if ROOF and box and W1<17 and h<14 and p.area>12: return ring,h,min(W1/2*ROOF,h*.62 if LK.get('steep') else h*.42),2 if LK.get('hip') and int(p.area*10)%3==0 else 1,0
    return R0,h,0,0,0
if FR: BM=np.where(ras([q for g,r in B for q in polys(g)],2000)>0,HAG,0); B=[(p,r) for g,r in B for q in polys(g) for p in solid(q)]
for g,r in B:
    for q in polys(g):
        c=q.centroid
        if q.area<9 or abs(c.x)>H-4 or abs(c.y)>H-4: continue
        q=shapely.simplify(q,.35); 
        if q.is_empty or not q.is_valid: continue
        h=r['height']; s='mapped'
        if h is not None and 'roof'!=r['class']: h=float(h)
        else:
            h=None
            if GH is not None:
                x0,y0,x1,y1=q.bounds; i0,i1,j0,j1=int(H-y1),int(H-y0)+1,int(x0+H),int(x1+H)+1; w=GH[max(0,i0):i1,max(0,j0):j1]
                if w.size: 
                    v=float(np.percentile(w,85))
                    if v>2.2: h=v; s='measured'
            if h is None and r['num_floors']: h=3.1*r['num_floors']+.6; s='floors'
            if h is None: a=q.area; u=rng.random(); h=2.5 if a<25 or r['class'] in('shed','garage','roof') else 3.3+u*1.2 if a<120 else (4.2+u*2.6) if a<500 else 5.5+u*3; h*=1.7 if LK.get('steep') and 70<a<500 else 1; s='estimated'
        h=min(max(h,2.2),110 if FR else 70); c0=np.array(q.exterior.coords)[:-1]; gz=at(c0[:,0],c0[:,1]); b=float(gz.min())-z0; foot.append(q); U=[x for x in split(q)]; res=[]
        for p_ in U:
            f=fit(p_,b+z0,h,s,q.area)
            if FR and f[3]==0 and 11<f[1]<34 and p_.area>45:
                a_=attic(p_,f[1]); f=(a_,f[1],min(3.1,f[1]*.2),4,f[4]) if a_ is not None else f
            res.append(f)
        if any(x[4] for x in res): s='measured'
        src[s]+=1; sd=int(rng.integers(0,1000)); col=rcol(q)
        for ring,ht,rf,ty,_ in res: ii=np.round(ring*10).astype(int); out.append([round(b*10)-3,round(ht*10)+3,round(rf*10),sd,int(s=='estimated'),ty,col]+ii[0].tolist()+np.diff(ii,axis=0).ravel().tolist())
bm=ras(foot,2000).astype(bool)
# trees: crown tops in the 1 m canopy height map
C=d['tree'][0]; far=nd.binary_dilation(bm,iterations=1)
if HAG is not None: C=np.where(has,np.where((MU>.28)&(HAG<40),HAG,0),C); far=nd.binary_dilation(bm,iterations=2)
if 1: w1=nd.binary_erosion(ras(W,2000).astype(bool),iterations=2); RD=[]
WID=dict(motorway=14,trunk=12,primary=10,secondary=9,tertiary=8,residential=6.5,unclassified=6,living_street=5,service=4,pedestrian=4,track=3,footway=1.8,path=1.4,steps=1.8,cycleway=2.2); road=[]
for r in L('road'):
    if r['subtype']!='road' or r['class'] is None: continue
    g=P(r['geometry']).intersection(shapely.box(-H-20,-H-20,H+20,H+20)); road+=[(q,WID.get(r['class'],5),r['class']) for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='LineString' and not q.is_empty]
if FR: road=[(q,w,c) for q,w,c in road if w<2.5]+[(q,w,c) for q,w,c,*_ in pickle.load(open('spots/france_road.pkl','rb'))]
rm=ras([q.buffer(w/2-(2.4 if FR else .6)) for q,w,c in road if w>3.5],2000).astype(bool); Cs=nd.gaussian_filter(np.where(far|w1|rm,0,C),1.0); hh=Cs
pk=[]; R_=lambda h:np.clip(1.6+h*.2,2,6.5); occ=np.zeros_like(bm); cand=np.argwhere((nd.maximum_filter(Cs,5)==Cs)&(C>2.8)&~far&~w1&~rm); hv=C[cand[:,0],cand[:,1]]; o=np.argsort(-hv-rng.random(len(hv))*2)
for q in o:
    i,j=cand[q]; 
    if occ[i,j]: continue
    r=float(R_(hv[q])); y_,x_=np.ogrid[-9:10,-9:10]; m=(y_*y_+x_*x_)<(r*(1.0 if hv[q]>9 else 1.3))**2; a,b_=max(0,i-9),max(0,j-9); sub=occ[a:i+10,b_:j+10]; sub|=m[9-(i-a):9-(i-a)+sub.shape[0],9-(j-b_):9-(j-b_)+sub.shape[1]]; pk.append((j-H+rng.random(),H-i-rng.random(),hv[q],r))
CAP=9000; cut=''
if len(pk)>CAP: s=np.sort(rng.permutation(len(pk))[:CAP]); f=math.sqrt(len(pk)/CAP); cut=f' (from {len(pk)})'; pk=[(x,y,h,min(9,r*f)) for x,y,h,r in (pk[i] for i in s)]
t=np.array(pk) if pk else np.zeros((0,4)); tz=at(t[:,0],t[:,1])-z0
def sharpen(a):     # Real-ESRGAN (realesr-general-x4v3, BSD-3): 200 x 200 real points -> 800 x 800, keeping their average colour
    import onnxruntime as ort; o_=ort.SessionOptions(); o_.intra_op_num_threads=2; S=ort.InferenceSession(os.environ.get('SHARP','site/sharp.onnx'),o_,providers=['CPUExecutionProvider']); a=a.reshape(3,200,2,200,2).mean((2,4))/255; o=np.zeros((3,800,800),'f4'); q=np.pad(a,((0,0),(10,10),(10,10)),mode='reflect').astype('f4')
    for i in(0,100):
        for j in(0,100): o[:,i*4:i*4+400,j*4:j*4+400]=S.run(None,{'x':q[None,:,i:i+120,j:j+120]})[0][0][:,40:440,40:440]
    for _ in range(2): e=a-o.reshape(3,200,4,200,4).mean((2,4)); o+=np.stack([nd.zoom(c,4,order=1,grid_mode=True,mode='nearest') for c in e])
    return (o*255).clip(0,255)
# ground picture: satellite colour, land use, water, streets
N=2048; px=N/2/H; a=d['rgb'][:3]/1e4*2.6; a=np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)*255; b5=nd.binary_dilation(nd.zoom(bm.astype('u1'),.2,order=0).astype(bool),iterations=1)
a=sharpen(a); b5=nd.binary_dilation(nd.zoom(bm.astype('u1'),.4,order=0).astype(bool),iterations=2)      # 10 m photo sharpened 4x
base=[]                                       # leave the roofs out of the ground colour
for c in a:                                   # fill in under the houses from the ground nearby, never black
    w=(~b5).astype('f4'); f_=np.full(c.shape,np.median(c[~b5]),'f4')
    for sg in(48,16,6,2.8): sw=nd.gaussian_filter(w,sg); m_=np.clip(sw*4,0,1); f_=f_*(1-m_)+nd.gaussian_filter(c*w,sg)/np.maximum(sw,1e-4)*m_
    base.append(np.where(b5,f_,c))
base=np.stack([nd.zoom(c,N/c.shape[0],order=1) for c in base],2); g3=nd.gaussian_filter(rng.standard_normal((N,N)),.7)*7+nd.gaussian_filter(rng.standard_normal((N,N)),5)*35; base=np.clip(base*.97+g3[...,None],0,255); im=Image.fromarray(base.astype('u1')).convert('RGB'); D=ImageDraw.Draw(im,'RGBA'); q2=lambda c:[((x+H)*px,(H-y)*px) for x,y in c]
for r in L('use'):
    col={'pitch':(88,140,72,170),'grass':(110,146,80,130),'park':(106,142,78,90),'golf':(110,150,80,90),'school':(150,140,120,40),'parking':(120,120,122,150),'beach':(226,208,166,200),'cemetery':(130,150,105,90)}.get(r['class'] or '',None) or {'park':(106,142,78,80)}.get(r['subtype'],None)
    if col and 'Poly' in r['geometry'].geom_type:
        for p in polys(clip(P(r['geometry']))): D.polygon(q2(p.exterior.coords),fill=col)
shallow=tuple(LK['sea']); wmN=Image.fromarray(ras(W,N)*255); im.paste(Image.new('RGB',(N,N),tuple(int(v*.86) for v in shallow)),(0,0),Image.fromarray((nd.gaussian_filter(np.asarray(wmN).astype('f4'),1.2)*.94).astype('u1'))); D=ImageDraw.Draw(im,'RGBA')
for ph in(0,1):
    for q,w,c in sorted(road,key=lambda r:r[1]):
        soft=c in('footway','path','track','steps','pedestrian'); col=((196,182,152) if soft else (172,168,160)) if ph==0 else ((206,194,166) if c in('path','track') else (190,184,172) if soft else (104,105,108)); 
        if soft and ph==0: continue
        c_=q2(q.coords); ww=max(1,round((w+(1.8 if ph==0 else 0))*px)); D.line(c_,fill=col+(255,),width=ww,joint='curve')
        for x_,y_ in(c_[0],c_[-1]): D.ellipse((x_-ww/2,y_-ww/2,x_+ww/2,y_+ww/2),fill=col+(255,))
for q,w,c in road:
    if w>=8: 
        for s in np.arange(0,q.length,9): D.line(q2(shapely.ops.substring(q,s,min(q.length,s+4)).coords),fill=(232,226,205,220),width=1)
sh=nd.gaussian_filter(np.roll(ras(foot,N).astype('f4'),(1,1),(0,1)),2.2); im=Image.fromarray(np.clip(np.asarray(im)*(1-.12*sh)[...,None],0,255).astype('u1')); os.makedirs('site/spot',exist_ok=True); im.resize((1280,1280),Image.LANCZOS).save(f'site/spot/{k}.jpg',quality=78,optimize=True)
import base64
NAR=('footway','path','steps','cycleway','track','pedestrian'); big=[(q,w) for q,w,c in road if w>=5 and c not in NAR]; tr_=shapely.STRtree([q for q,w in big]); RB=[]
for q,w,c in road:
    m=max(1,int(np.ceil(q.length/4))); D_=np.linspace(0,q.length,m+1); X=np.array([q.interpolate(v).coords[0] for v in D_]); on=(abs(X)<=H-1).all(1)
    if on.sum()<2: continue
    i0=int(np.argmax(on)); i1=len(on)-int(np.argmax(on[::-1])); X=X[i0:i1]; 
    if len(X)<2: continue
    ok=np.ones(len(X),int)
    if w>=5 and c not in NAR:
        for i,xy in enumerate(X):
            P_=shapely.Point(xy)
            for t_ in tr_.query(P_.buffer(12)):
                o,ow=big[t_]
                if o is q: continue
                if o.distance(P_)<ow/2+2.5 and not(min(o.distance(shapely.Point(q.coords[0])),9)<.1 and min(o.distance(shapely.Point(q.coords[-1])),9)<.1 and False): 
                    s_=o.project(P_)      # the same street going on is not a crossing
                    a=np.array(o.interpolate(min(o.length,s_+3)).coords[0])-np.array(o.interpolate(max(0,s_-3)).coords[0]); b=X[min(i+1,len(X)-1)]-X[max(0,i-1)]
                    if abs(xp(a,b))/(np.hypot(*a)*np.hypot(*b)+1e-6)>.45: ok[i]=0; break
    ii=np.round(X*10).astype(int); RB.append([round(w*10),NAR.index(c)+1 if c in NAR else 0,int(''.join(map(str,ok[:1]))),ii[0].tolist()+np.diff(ii,axis=0).ravel().tolist(),''.join(map(str,ok))])
B64=lambda a:base64.b64encode(a.astype('u1').tobytes()).decode(); solid=ras(foot,1000).astype(bool)|(ras([shapely.Point(x,y).buffer(.5) for x,y,h,r in pk],1000).astype(bool)); cl=nd.distance_transform_edt(~solid)*2; BR=json.load(open(f'spots/{k}_br.json')) if os.path.exists(f'spots/{k}_br.json') else []
cl=np.where(ras(W,1000)>0,0,cl)
if BR: cl=np.where(ras([shapely.LineString(b['p']).buffer(b['w']/2-.6,cap_style='flat') for b in BR if b['k'] in('stone','steel')],1000)>0,4,cl)
cl=cl[::2,::2]; rd=ras([q.buffer(w/2+.5) for q,w,c in road if w>=3],500)
q0=dict(np.load(f'tw/d/{k}_w.npz')); q0_n=q0['rgb'].copy(); wz=q0['z']; g2=np.linspace(-12000,12000,161); GX,GY=np.meshgrid(g2,-g2); ins=np.maximum(abs(GX),abs(GY)); wz=np.where(ins<H-90,at(np.clip(GX,-H,H),np.clip(GY,-H,H))-14,wz)-z0
wa=holes(q0['rgb'].astype('f4'))[:3]/1e4*2.6; wa=np.where(wa<=.0031308,wa*12.92,1.055*np.clip(wa,1e-6,1)**(1/2.4)-.055)*255; nod=(q0['rgb'][:3].sum(0)<=0)&(nd.zoom(q0['z'].reshape(161,161),(wa.shape[1]/161,wa.shape[2]/161),order=1)<1); sm=np.clip((.6-nd.zoom(nd.gaussian_filter(np.where(q0['z'].reshape(161,161)<=.05,0,1.2),.6),(wa.shape[1]/161,wa.shape[2]/161),order=1))/.25,0,1)*(1 if sea else 0); sm=np.maximum(sm,nod); wa=wa*(1-sm)+np.array(shallow)[:,None,None]*.88*sm; Image.fromarray(np.clip(np.moveaxis(wa,0,2),0,255).astype('u1')).resize((1000,1000),Image.LANCZOS).save(f'site/spot/{k}_w.jpg',quality=72,optimize=True) if os.path.isdir('site/spot') else 0
pic=f'spots/hd/{k}_p.png'; ph=os.path.exists(pic)
if ph: im=Image.open(pic); im.save(f'site/spot/{k}.jpg',quality=80,optimize=True)
J=dict(n=n,photo=int(ph),r=RB,cl=B64(np.clip(cl*4,0,255)),rd=B64(rd),w=np.round(wz).astype(int).ravel().tolist(),h=H,z0=round(z0,1),z=np.round((Z-z0)*100).astype(int).ravel().tolist(),b=out,t=[v for (x,y,h,r),q in zip(pk,tz) for v in(round(x*10),round(y*10),round(float(q)*10),round(float(h)*10),round(r*10))]); J['nb']=len(foot); J['br']=[{**b,'z':[round(v-z0,2) for v in b['z']]} for b in BR]; J.pop('br') if not BR else 0; J.update(near=1,mk=json.load(open('spots/france_mk.json'))) if FR else 0; by=gzip.compress(json.dumps(J,separators=(',',':')).encode(),9,mtime=0); open(f'site/spot/{k}.bin','wb').write(by)
print(k,'buildings',len(foot),'parts',len(out),'roofs',np.bincount([o[5] for o in out],minlength=4).tolist(),src,'trees',len(pk),cut,'roads',len(road),'water',round(ras(W,400).mean()*100),'% ground',round(float(Z.min())),round(float(Z.max())),'m, kB',len(by)//1000,os.path.getsize(f'site/spot/{k}.jpg')//1000)
