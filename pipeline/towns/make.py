# one 2 km town in 3D: make.py name -> site/spot/name.bin (gzipped JSON) + name.jpg (ground)
import sys,json,gzip,pickle,math,os,zlib,numpy as np,shapely,shapely.ops,warnings; warnings.simplefilter('ignore'); from shapely import affinity; from scipy import ndimage as nd; from pyproj import Transformer; from PIL import Image,ImageDraw; from rasterio.features import rasterize; from rasterio.transform import from_origin
k=sys.argv[1]; la,lo=json.load(open('spots/spots.json'))[k]; H=1000; T=Transformer.from_crs(4326,f'+proj=tmerc +lat_0={la} +lon_0={lo} +ellps=WGS84',always_xy=True).transform; box=shapely.box(-H,-H,H,H); rng=np.random.default_rng(zlib.crc32(k.encode()))
P=lambda g:shapely.transform(g,lambda q:np.column_stack(T(q[:,0],q[:,1]))); d=np.load(f'spots/{k}.npz'); L=lambda f:pickle.load(open(f'spots/{f}.pkl','rb')).get(k,[])
polys=lambda g:[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1]
clip=lambda g:shapely.make_valid(g).intersection(box)
# water and ground
W=[q for r in L('water') if 'Poly' in r['geometry'].geom_type for q in polys(clip(P(r['geometry'])))]; sea=[q for r in L('water') if 'Poly' in r['geometry'].geom_type and r['subtype'] in('ocean',) for q in polys(clip(P(r['geometry'])))]
ras=lambda G,n,v=1:rasterize([(q,v) for q in G],out_shape=(n,n),transform=from_origin(-H,H,2*H/n,2*H/n),dtype='u1') if G else np.zeros((n,n),'u1')
z=d['z'][0]; z=nd.gaussian_filter(nd.minimum_filter(nd.median_filter(z,5),5),2.2); wm=ras(sea,200).astype(bool); z=np.where(nd.binary_erosion(wm,iterations=1),-.4,np.maximum(z,.5) if sea else z); z=nd.gaussian_filter(z,.8); n=101; yy,xx=np.meshgrid(np.linspace(0,199,n),np.linspace(0,199,n),indexing='ij'); Z=nd.map_coordinates(z,[yy,xx],order=1); z0=float(z[95:105,95:105].mean())
at=lambda x,y:nd.map_coordinates(Z,[(H-np.asarray(y,float))/20,(np.asarray(x,float)+H)/20],order=1,mode='nearest')
# buildings
GH=np.load(f'spots/{k}_h.npy') if os.path.exists(f'spots/{k}_h.npy') else None; out=[]; src=dict(measured=0,mapped=0,floors=0,estimated=0); seen=[]; foot=[]
ROOF=dict(canada=.42,usa=.45,alaska=.5,florida=.42,bahamas=.45,cuba=.38,mexico=0,peru=.42,japan=1.15)[k]
B=sorted(((P(r['geometry']),r) for r in L('bld') if not r['is_underground']),key=lambda a:-a[0].area); tree=None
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
            if h is None: a=q.area; u=rng.random(); h=2.5 if a<25 or r['class'] in('shed','garage','roof') else 3.3+u*1.2 if a<120 else (4.2+u*2.6) if a<500 else 5.5+u*3; h*=1.7 if k=='japan' and 70<a<500 else 1; s='estimated'
        h=min(max(h,2.2),70); m=q.minimum_rotated_rectangle; mc=np.array(m.exterior.coords)[:4]; e=np.hypot(*(np.roll(mc,-1,0)-mc).T); fill=q.area/max(m.area,1); W_=min(e[0],e[1]); rf=0
        if ROOF and fill>.86 and W_<16 and h<14 and q.area>14: rf=min(W_/2*ROOF,h*.62 if k=='japan' else h*.42); ring=mc if e[0]>=e[1] else np.roll(mc,-1,0)
        elif ROOF and h<12 and W_<18 and q.area<700 and fill>.6: ring=np.array(q.exterior.coords)[:-1]; rf=-min(2.2,W_*.12)       # odd shapes: a low hip
        else: ring=np.array(q.exterior.coords)[:-1]
        if len(ring)<3: continue
        if shapely.Polygon(ring).exterior.is_ccw is False: ring=ring[::-1]; ring=np.roll(ring,-1,0) if rf>0 and np.hypot(*(ring[1]-ring[0]))<np.hypot(*(ring[2]-ring[1])) else ring
        b=float(at(ring[:,0],ring[:,1]).min())-z0; src[s]+=1; ii=np.round(ring*10).astype(int); out.append([round(b*10)-3,round(h*10)+3,round(rf*10),int(rng.integers(0,1000)),int(s=='estimated')]+ii[0].tolist()+np.diff(ii,axis=0).ravel().tolist()); foot.append(q)
bm=ras(foot,2000).astype(bool)
# trees: crown tops in the 1 m canopy height map
C=d['tree'][0]; far=nd.binary_dilation(bm,iterations=1); w1=nd.binary_erosion(ras(W,2000).astype(bool),iterations=2); RD=[]
WID=dict(motorway=14,trunk=12,primary=10,secondary=9,tertiary=8,residential=6.5,unclassified=6,living_street=5,service=4,pedestrian=4,track=3,footway=1.8,path=1.4,steps=1.8,cycleway=2.2); road=[]
for r in L('road'):
    if r['subtype']!='road' or r['class'] is None: continue
    g=P(r['geometry']).intersection(shapely.box(-H-20,-H-20,H+20,H+20)); road+=[(q,WID.get(r['class'],5),r['class']) for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='LineString' and not q.is_empty]
rm=ras([q.buffer(w/2-.6) for q,w,c in road if w>3.5],2000).astype(bool); Cs=nd.gaussian_filter(np.where(far|w1|rm,0,C),1.0); hh=Cs
pk=[]; R_=lambda h:np.clip(1.6+h*.2,2,6.5); occ=np.zeros_like(bm); cand=np.argwhere((nd.maximum_filter(Cs,5)==Cs)&(C>2.8)&~far&~w1&~rm); hv=C[cand[:,0],cand[:,1]]; o=np.argsort(-hv-rng.random(len(hv))*2)
for q in o:
    i,j=cand[q]; 
    if occ[i,j]: continue
    r=float(R_(hv[q])); y_,x_=np.ogrid[-9:10,-9:10]; m=(y_*y_+x_*x_)<(r*(1.0 if hv[q]>9 else 1.3))**2; a,b_=max(0,i-9),max(0,j-9); sub=occ[a:i+10,b_:j+10]; sub|=m[9-(i-a):9-(i-a)+sub.shape[0],9-(j-b_):9-(j-b_)+sub.shape[1]]; pk.append((j-H+rng.random(),H-i-rng.random(),hv[q],r))
CAP=16000; cut=''
if len(pk)>CAP: s=np.sort(rng.permutation(len(pk))[:CAP]); f=math.sqrt(len(pk)/CAP); cut=f' (from {len(pk)})'; pk=[(x,y,h,min(9,r*f)) for x,y,h,r in (pk[i] for i in s)]
t=np.array(pk) if pk else np.zeros((0,4)); tz=at(t[:,0],t[:,1])-z0
# ground picture: satellite colour, land use, water, streets
N=2048; px=N/2/H; a=d['rgb'][:3]/1e4*2.6; a=np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)*255; b5=nd.binary_dilation(nd.zoom(bm.astype('u1'),.2,order=0).astype(bool),iterations=1)
base=[]                                       # leave the roofs out of the ground colour
for c in a: w=(~b5).astype('f4'); base.append(nd.gaussian_filter(c*w,1.4)/(nd.gaussian_filter(w,1.4)+.02)*(1) )
base=np.stack([nd.zoom(c,N/400,order=1) for c in base],2); g3=nd.gaussian_filter(rng.standard_normal((N,N)),.7)*7+nd.gaussian_filter(rng.standard_normal((N,N)),5)*35; base=np.clip(base*.97+g3[...,None],0,255); im=Image.fromarray(base.astype('u1')).convert('RGB'); D=ImageDraw.Draw(im,'RGBA'); q2=lambda c:[((x+H)*px,(H-y)*px) for x,y in c]
for r in L('use'):
    col={'pitch':(88,140,72,170),'grass':(110,146,80,130),'park':(106,142,78,90),'golf':(110,150,80,90),'school':(150,140,120,40),'parking':(120,120,122,150),'beach':(226,208,166,200),'cemetery':(130,150,105,90)}.get(r['class'] or '',None) or {'park':(106,142,78,80)}.get(r['subtype'],None)
    if col and 'Poly' in r['geometry'].geom_type:
        for p in polys(clip(P(r['geometry']))): D.polygon(q2(p.exterior.coords),fill=col)
shallow=dict(florida=(58,140,150),bahamas=(70,170,176),usa=(74,108,116),alaska=(44,74,84),canada=(62,92,92)).get(k,(70,104,100)); wmN=Image.fromarray(ras(W,N)*255); im.paste(Image.new('RGB',(N,N),shallow),(0,0),Image.fromarray((nd.gaussian_filter(np.asarray(wmN).astype('f4'),1.2)*.86).astype('u1'))); D=ImageDraw.Draw(im,'RGBA')
for ph in(0,1):
    for q,w,c in sorted(road,key=lambda r:r[1]):
        soft=c in('footway','path','track','steps','pedestrian'); col=((196,182,152) if soft else (172,168,160)) if ph==0 else ((206,194,166) if c in('path','track') else (190,184,172) if soft else (104,105,108)); 
        if soft and ph==0: continue
        c_=q2(q.coords); ww=max(1,round((w+(1.8 if ph==0 else 0))*px)); D.line(c_,fill=col+(255,),width=ww,joint='curve')
        for x_,y_ in(c_[0],c_[-1]): D.ellipse((x_-ww/2,y_-ww/2,x_+ww/2,y_+ww/2),fill=col+(255,))
for q,w,c in road:
    if w>=8: 
        for s in np.arange(0,q.length,9): D.line(q2(shapely.ops.substring(q,s,min(q.length,s+4)).coords),fill=(232,226,205,220),width=1)
sh=nd.gaussian_filter(np.roll(ras(foot,N).astype('f4'),(1,1),(0,1)),2.2); im=Image.fromarray(np.clip(np.asarray(im)*(1-.32*sh)[...,None],0,255).astype('u1')); os.makedirs('site/spot',exist_ok=True); im.save(f'site/spot/{k}.jpg',quality=84,optimize=True)
import base64
B64=lambda a:base64.b64encode(a.astype('u1').tobytes()).decode(); solid=ras(foot,1000).astype(bool)|(ras([shapely.Point(x,y).buffer(.5) for x,y,h,r in pk],1000).astype(bool)); cl=nd.distance_transform_edt(~solid)*2; cl=np.where(ras(W,1000)>0,0,cl)[::2,::2]; rd=ras([q.buffer(w/2+.5) for q,w,c in road if w>=3],500)
q0=np.load(f'spots/{k}_w.npz'); wz=q0['z']; g2=np.linspace(-12000,12000,161); GX,GY=np.meshgrid(g2,-g2); ins=np.maximum(abs(GX),abs(GY)); wz=np.where(ins<H-90,at(np.clip(GX,-H,H),np.clip(GY,-H,H))-14,wz)-z0
wa=q0['rgb'][:3]/1e4*2.6; wa=np.where(wa<=.0031308,wa*12.92,1.055*np.clip(wa,1e-6,1)**(1/2.4)-.055)*255; nod=q0['rgb'][:3].sum(0)<=0; wa=np.where(nod,np.array(shallow)[:,None,None]*.55,wa); Image.fromarray(np.clip(np.moveaxis(wa,0,2),0,255).astype('u1')).save(f'site/spot/{k}_w.jpg',quality=80,optimize=True) if os.path.isdir('site/spot') else 0
J=dict(cl=B64(np.clip(cl*4,0,255)),rd=B64(rd),w=np.round(wz).astype(int).ravel().tolist(),h=H,z0=round(z0,1),z=np.round((Z-z0)*10).astype(int).ravel().tolist(),b=out,t=[v for (x,y,h,r),q in zip(pk,tz) for v in(round(x*10),round(y*10),round(float(q)*10),round(float(h)*10),round(r*10))]); by=gzip.compress(json.dumps(J,separators=(',',':')).encode(),9,mtime=0); open(f'site/spot/{k}.bin','wb').write(by)
print(k,'buildings',len(out),src,'trees',len(pk),cut,'roads',len(road),'water',round(ras(W,400).mean()*100),'% ground',round(float(Z.min())),round(float(Z.max())),'m, kB',len(by)//1000,os.path.getsize(f'site/spot/{k}.jpg')//1000)
