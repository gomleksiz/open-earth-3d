# counters -> spot/france_t.json: [name, one-way line in decimetres, cars per hour x168, occupancy in tenths of a percent x168], Monday 00:00 first, Paris winter time
import json,pickle,numpy as np,shapely,collections; from pyproj import Transformer
T=Transformer.from_crs(4326,'+proj=tmerc +lat_0=48.85837 +lon_0=2.29448 +ellps=WGS84',always_xy=True).transform; D=json.load(open('fr/tr/raw.json')); R=pickle.load(open('fr/spots/france_road.pkl','rb')); rl=[r[0] for r in R]; tr=shapely.STRtree(rl)
V=collections.defaultdict(dict)
for d,L in D['d'].items():
    for r in L:
        if r['q'] is not None and r['k'] is not None and r['n']>=3: V[r['iu_ac']][((int(d)-1)*24+int(r['h'])+1)%168]=(r['q'],r['k'],r['n'])
out=[]; SEEN=[]; off=[]; box=shapely.box(-985,-985,985,985); K=[]; drop=collections.Counter(); W=[]
for s in D['s']:
    v=V.get(s['iu_ac'],{})
    if s['libelle'].startswith('Souterrain'): drop['underpass']+=1; continue
    if len(v)<150: drop['too few hours']+=1; continue
    g=shapely.transform(shapely.geometry.shape(s['geo_shape']['geometry']),lambda q:np.column_stack(T(q[:,0],q[:,1]))).intersection(box)
    for l in getattr(g,'geoms',[g]):
        if l.geom_type!='LineString' or l.length<25: continue
        n=max(2,int(l.length/6)); P=[]; w_=[]; o_=[]
        for i in range(n+1):
            p=l.interpolate(i/n,normalized=True); a=l.interpolate(max(0,i/n-.02),normalized=True); b=l.interpolate(min(1,i/n+.02),normalized=True); u=np.array([b.x-a.x,b.y-a.y]); u/=np.hypot(*u)+1e-9; best=None
            for j in tr.query(p.buffer(16)):
                r=rl[j]; s_=r.project(p); q=r.interpolate(s_); e=r.interpolate(max(0,s_-2)); f=r.interpolate(min(r.length,s_+2)); t=np.array([f.x-e.x,f.y-e.y]); t/=np.hypot(*t)+1e-9; c=t@u
                if abs(c)>.85 and (best is None or p.distance(q)<best[0]): best=(p.distance(q),np.array([q.x,q.y]),R[j][1],R[j][4],t*np.sign(c))
            if best:
                x=best[1]+(np.array([best[4][1],-best[4][0]])*best[2]/4 if best[3] else 0); P.append(x); w_.append(best[2]*(.5 if best[3] else 1)); o_.append(best[0])
            else: P.append(None); o_.append(99)
        ok=[p for p in P if p is not None]; off+=o_
        if len(ok)<.7*len(P): drop['not on a road above ground']+=1; continue
        ln=shapely.LineString(ok); ln=shapely.simplify(ln,.4); w=float(np.median(w_)); fill=lambda j:[v[h][j] if h in v else np.mean([v[x][j] for x in v]) for h in range(168)]; q=fill(0); k=fill(1); K+=k; W.append(w)
        for z in SEEN:      # two counters snapped to the same side of the same street: keep the first there
            ln=ln.difference(z)
            if hasattr(ln,'geoms'): ln=max(ln.geoms,key=lambda g:g.length,default=ln)
        if ln.is_empty or ln.length<25: drop['overlap']+=1; continue
        SEEN.append(ln.buffer(1.2,cap_style='flat')); c=np.round(np.array(ln.coords)*10).astype(int); out.append([s['libelle'].replace('_',' '),round(w,1),c[0].tolist()+np.diff(c,axis=0).ravel().tolist(),np.round(q).astype(int).tolist(),np.round(np.array(k)*10).astype(int).tolist()])
json.dump(out,open('site/spot/france_t.json','w'),separators=(',',':'),ensure_ascii=False)
off=np.array(off); print('lines',len(out),dict(drop),'on road within 3 m',f'{(off<3).mean():.0%}','within 8',f'{(off<8).mean():.0%}','occupancy %',np.percentile(K,[5,50,75,90,97,100]).round(1),'width',np.percentile(W,[5,50,95]))
Q=np.array([o[3] for o in out]); print('cars/h by hour Tue',Q[:,24:48].mean(0).round().astype(int)); import os; print(os.path.getsize('site/spot/france_t.json')//1000,'kB'); print(sorted([(max(o[4])/10,o[0]) for o in out],reverse=True)[:8])
print('by day',Q.reshape(len(out),7,24).mean((0,2)).round().astype(int))
