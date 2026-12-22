# bridges and the metro viaduct: centre line, width and deck height (from the laser surface) every 6 m
import json,numpy as np,shapely; from pyproj import Transformer; from scipy import ndimage as nd
T=Transformer.from_crs(4326,'+proj=tmerc +lat_0=48.85837 +lon_0=2.29448 +ellps=WGS84',always_xy=True).transform; D=np.load('spots/hd/france_l.npz'); S,G=D['dsm'],D['dtm']; out=[]
at=lambda A,x,y:A[np.clip((1000-np.asarray(y)).astype(int),0,1999),np.clip((np.asarray(x)+1000).astype(int),0,1999)]
def add(n,P,w,kind,off=(0,),ext=0,**k):
    l=shapely.LineString(P).intersection(shapely.box(-996,-996,996,996)); m=max(2,int(l.length/6)); s=np.linspace(0,l.length,m+1); C=np.array([l.interpolate(v).coords[0] for v in s]); d=np.gradient(C,axis=0); d/=np.hypot(*d.T)[:,None]; N_=np.c_[-d[:,1],d[:,0]]
    z=np.array([np.median([at(S,*(c+n_*(o+e)+t*a)) for o in off for e in(-1,0,1) for a in(-1,1)]) for c,n_,t in zip(C,N_,d)]); g=at(G,C[:,0],C[:,1])
    z=nd.median_filter(z,7,mode='nearest'); z=nd.gaussian_filter1d(z,2.,mode='nearest'); out.append(dict(n=n,k=kind,w=w,p=np.round(C,1).tolist(),z=np.round(z,2).tolist(),**k)); print(n,'length',round(l.length),'width',w,'deck',z.min().round(1),z.max().round(1),'ground',g.min().round(1),np.round(z[::max(1,m//8)],1))
F={r['properties']['toponyme']:r for r in json.load(open('ign/construction_surfacique_0.json'))['features'] if r['properties']['nature']=='Pont'}
def axis(n):
    p=shapely.transform(shapely.force_2d(shapely.geometry.shape(F[n]['geometry'])),lambda q:np.column_stack(T(q[:,0],q[:,1]))); c=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; e=np.hypot(*(np.roll(c,-1,0)-c).T); c=c if e[0]>=e[1] else np.roll(c,-1,0); return [((c[0]+c[3])/2).tolist(),((c[1]+c[2])/2).tolist()],round(float(min(e)),1),round(float(max(e)))
for n in F: print(n,axis(n))
a,w,L=axis("Pont d'Iéna"); add("Pont d'Iéna",a,w,'stone',spans=5)
a,w,L=axis("Pont de l'Alma"); add("Pont de l'Alma",a,w,'steel',spans=2)
add('Passerelle Debilly',[(147,530),(220,391)],8,'steel',spans=3)
a,w,L=axis('Pont de Bir Hakeim'); add('Pont de Bir-Hakeim',a,w,'steel',off=(-9,9),spans=7)
add('Metro line 6',[(-656,-70),(-589,-172),(-402,-458),(-262,-669),(-157,-828),(-135,-848),(-102,-867),(50,-938),(206,-1013)],7.5,'metro',step=12)
add('Viaduc de Rouelle',[(-1008,-609),(-984,-622),(-948,-640),(-851,-672),(-816,-678),(-771,-680),(-730,-677),(-696,-669),(-664,-655)],10,'rail',spans=9)
for o in out:      # station roofs and a treetop are not deck
    top=dict(M=41.4,D=35.5).get('M' if 'Metro' in o['n'] else 'D' if 'Debilly' in o['n'] else '',1e9); o['z']=[min(v,top) for v in o['z']]
json.dump(out,open('spots/france_br.json','w'))
