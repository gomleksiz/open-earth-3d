# street surfaces for close-up views, 1 m per pixel over 2 km: spots/france_road.pkl (roads with IGN widths), site/spot/france_g.png and spots/france_mk.json (zebra crossings, centre lines)
# red: distance to the kerb (128 = kerb, 16 per metre, more = on the road); green: same for lawns; blue: 255 paved, 128 keep the photo, 0 sandy path
import json,pickle,collections,numpy as np,shapely,shapely.ops; from pyproj import Transformer; from PIL import Image; from scipy import ndimage as nd; from rasterio.features import rasterize; from rasterio.transform import from_origin
T=Transformer.from_crs(4326,'+proj=tmerc +lat_0=48.85837 +lon_0=2.29448 +ellps=WGS84',always_xy=True).transform; H=1000; BX=shapely.box(-H-20,-H-20,H+20,H+20)
loc=lambda g:shapely.transform(shapely.force_2d(g),lambda q:np.column_stack(T(q[:,0],q[:,1]))); parts=lambda g:list(getattr(g,'geoms',[g])); O=lambda f:pickle.load(open(f'spots/{f}.pkl','rb'))['france']
ras=lambda G,n=4000:rasterize([(g,1) for g in G if not g.is_empty],out_shape=(n,n),transform=from_origin(-H,H,2*H/n,2*H/n),dtype='u1').astype(bool) if G else np.zeros((n,n),bool)
R=[]; paths=[]
for f in json.load(open('ign/troncon_de_route.json'))['features']:
    p=f['properties']; g=loc(shapely.geometry.shape(f['geometry'])).intersection(BX); lv=p['position_par_rapport_au_sol']
    if g.is_empty or p['etat_de_l_objet']!='En service' or lv=='-1': continue
    w=p['largeur_de_chaussee']
    for l in parts(g):
        if l.geom_type!='LineString': continue
        if w and w>=2 and p['nature'] not in('Sentier','Escalier','Chemin','Route empierrée'): R.append((l,float(w),lv,p['nom_voie_ban_gauche'] or p['nom_collaboratif_gauche'] or '',p['sens_de_circulation'],p['importance']))
        elif lv=='0': paths.append(l)
road=shapely.unary_union([l.buffer(w/2,cap_style='flat') if l.length>2*w else l.buffer(w/2) for l,w,lv,*_ in R]+[l.interpolate(e,normalized=True).buffer(w/2-.05) for l,w,*_ in R for e in(0,1)]).buffer(3.2).buffer(-3.2).buffer(-1).buffer(1)
# streets joined end to end, for the cars
G=collections.defaultdict(list); [G[(n,w,lv,s=='Double sens',imp)].append(l) for l,w,lv,n,s,imp in R]
J=[(q,w,'residential' if w<9 else 'primary',n,two,imp,lv) for (n,w,lv,two,imp),L in G.items() for q in parts(shapely.line_merge(shapely.MultiLineString(L)))]
pickle.dump(J,open('spots/france_road.pkl','wb')); print('streets',len(R),'joined',len(J),'over 110 m',sum(j[0].length>110 for j in J))
use=[(loc(r['geometry']),r['class']) for r in O('use') if 'Poly' in r['geometry'].geom_type]; pick=lambda *c:[g for g,k in use if k in c]
water=ras([loc(r['geometry']) for r in O('water') if 'Poly' in r['geometry'].geom_type]); rd=ras([road]); bl=ras([loc(b['geometry']) for b in O('bld')])
ov=[(loc(r['geometry']),r) for r in O('cross') if r['subtype']=='road' and 'Line' in r['geometry'].geom_type]
park=ras(pick('park','garden','playground','recreation_ground')); foot=ras([g.buffer(1.5) for g,r in ov if r['class'] in('footway','path','pedestrian') and r['subclass'] is None]+[l.buffer(1.6) for l in paths])
im=Image.open('spots/hd/france_p.png').resize((4000,4000),Image.BICUBIC); a=nd.uniform_filter(np.asarray(im).astype('f4'),(5,5,1)); lum=a.mean(2); green=(a[...,1]>a[...,0]*1.0)&(a[...,1]>a[...,2]*1.06)
sandy=nd.binary_opening((lum>120)&(a[...,0]>a[...,2]*1.12)&~green,iterations=2)
lawn=(ras(pick('grass','meadow','flowerbed'))|(park&nd.binary_opening(green,iterations=2)))&~rd&~bl&~water&~foot; lawn=nd.binary_opening(lawn,iterations=1)
gravel=park&(foot|sandy)&~rd&~bl&~water&~lawn; free=~bl&~rd&~water&~park&~lawn
walk=nd.binary_dilation(rd,iterations=1); 
walk=nd.binary_dilation(rd,structure=nd.generate_binary_structure(2,1),iterations=22,mask=rd|free)&~rd|(ras(pick('pedestrian','plaza'))&~rd&~bl&~water&~park&~lawn)|(ras([g.buffer(1.4) for g,r in ov if r['subclass']=='sidewalk'])&free)
walk|=np.hypot(*np.meshgrid(np.linspace(-1000,1000,4000),np.linspace(1000,-1000,4000)))<62
import concurrent.futures as cf
sdf=lambda m:np.clip(128+16*(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))/2,0,255); half=lambda x:x.reshape(2000,2,2000,2).mean((1,3))
sf=np.where(walk|rd,255.,np.where(gravel,0.,128.)); sf=nd.gaussian_filter(sf,1.)
out=np.stack([half(sdf(rd)),half(sdf(lawn)),half(sf)],2).round().astype('u1'); Image.fromarray(out).save('site/spot/france_g.png',optimize=True); print({k:f'{v.mean():.1%}' for k,v in dict(road=rd,lawn=lawn,sand=gravel,paved=walk).items()})
# markings
MK=dict(z=[],l=[]); seen=[]; inn=road.buffer(-.15); shapely.prepare(inn); no=None
for g,r in ov:
    if r['subclass']!='crosswalk': continue
    for q in parts(g.intersection(shapely.clip_by_rect(inn,*g.buffer(3).bounds))):
        if q.geom_type!='LineString' or not 2.5<q.length<34: continue
        a_,b_=q.coords[0],q.coords[-1]; m=((a_[0]+b_[0])/2,(a_[1]+b_[1])/2)
        if max(abs(m[0]),abs(m[1]))>990 or any(abs(m[0]-u)+abs(m[1]-v)<3 for u,v in seen): continue
        seen.append(m); MK['z'].append([round(v*10) for v in(*a_,*b_)])
Z=[shapely.LineString([(z[0]/10,z[1]/10),(z[2]/10,z[3]/10)]).buffer(4.5) for z in MK['z']]; ends=[shapely.Point(l.coords[e]) for l,w,*_ in R for e in(0,-1)]; c=collections.Counter((round(p.x),round(p.y)) for p in ends); node=[shapely.Point(k).buffer(7) for k,v in c.items() if v>2]
Z_=Z+node; tr=shapely.STRtree(Z_)
for l,w,cl,n,two,imp,lv in J:
    if not two or w<7: continue
    for q in parts(l.difference(shapely.unary_union([Z_[i] for i in tr.query(l)]))):
        if q.geom_type=='LineString' and q.length>9:
            for s in np.arange(1.5,q.length-3,6.5): t=shapely.ops.substring(q,s,s+3); MK['l'].append([round(v*10) for v in(*t.coords[0],*t.coords[-1])])
MK['l']=[m for m in MK['l'] if max(map(abs,m))<9900]; json.dump(MK,open('spots/france_mk.json','w')); print('zebras',len(MK['z']),'dashes',len(MK['l']))
v=out.astype('f4'); p=np.asarray(im.resize((2000,2000))).copy(); p[v[...,2]>190]=[150,150,155]; p[v[...,2]<60]=[222,196,140]; p[v[...,1]>128]=[70,150,60]; p[v[...,0]>128]=[50,50,58]; Image.fromarray(p[500:1500,600:1600]).save('g.jpg',quality=88)
