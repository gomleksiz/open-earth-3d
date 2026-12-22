# Overture (2026-12) pieces round the picked towns, only the parts of the files that touch them: ovt.py bld|road|water|use
import sys,json,re,pickle,collections,time,shapely,concurrent.futures as cf; sys.path.insert(0,'../spots'); sys.path.append('lib'); import os; import pyarrow.parquet as pq
src=open('../spots/ov1.py').read().split("if __name__")[0].replace("spots/spots.json","../spots/spots.json"); exec(src)
w=sys.argv[1]; S={k:v[1:] for k,v in json.load(open('pick.json' if w=='bld' else 'spots.json')).items() if not os.environ.get('ONLY') or k in os.environ['ONLY'].split(',')}; e1,e2=(.027,.036) if w=='bld' else (.0098,.0135); R0='release/2026-12-16.0/'; t0=time.time(); import math
P,cols=dict(bld=('theme=buildings/type=building/',['height','num_floors','class','is_underground']),road=('theme=transportation/type=segment/',['subtype','class']),water=('theme=base/type=water/',['subtype','class']),use=('theme=base/type=land_use/',['subtype','class']))[w]
Q=[(k,la-e1,la+e1,lo-e2/max(.2,math.cos(math.radians(la))),lo+e2/max(.2,math.cos(math.radians(la)))) for k,(la,lo) in S.items()]
t='';K=[]
while 1:
    x=s.get(B+f'?list-type=2&prefix={R0+P}'+t).text; K+=list(zip(re.findall('<Key>([^<]+)',x),map(int,re.findall('<Size>([^<]+)',x)))); m=re.search('<NextContinuationToken>([^<]+)',x)
    if not m: break
    t='&continuation-token='+re.sub(r'\+','%2B',m[1])
T_='x' if os.environ.get('ONLY') else ''; gf=f'g_{T_}{w}.pkl'
def foot(a):
    k,n=a; m=pq.ParquetFile(R(k,n)).metadata; c={m.schema.column(i).path:i for i in range(m.num_columns)}; o=[]
    for g in range(m.num_row_groups):
        q=m.row_group(g); st={x:q.column(c['bbox.'+x]).statistics for x in('xmin','xmax','ymin','ymax')}; H=[z for z in Q if st['xmin'].min<=z[4] and st['xmax'].max>=z[3] and st['ymin'].min<=z[2] and st['ymax'].max>=z[1]]
        if H: o.append((k,n,g,H))
    return o
if os.path.exists(gf): G=pickle.load(open(gf,'rb'))
else:
    with cf.ThreadPoolExecutor(32) as e: G=[x for r in e.map(foot,K) for x in r]
    pickle.dump(G,open(gf,'wb'))
print(w,len(K),'files',len(G),'pieces',round(time.time()-t0),'s',flush=True); os.makedirs('p_'+w,exist_ok=True)
import numpy as np,pyarrow.compute as pc
def one(j):
    i,(k,n,g,H)=j; f=f'p_{w}/{T_}{i}.pkl'
    if os.path.exists(f): return
    pf=pq.ParquetFile(R(k,n)); t=pf.read_row_group(g,columns=['bbox','geometry']+cols); b=t['bbox'].combine_chunks(); xa,xb,ya,yb=(np.asarray(b.field(x)) for x in('xmin','xmax','ymin','ymax')); o=[]
    for nm,y0,y1,x0,x1 in H:
        ix=np.nonzero((xa<x1)&(xb>x0)&(ya<y1)&(yb>y0))[0]
        for r in (t.take(ix).to_pylist() if len(ix) else []): r['geometry']=shapely.from_wkb(r['geometry']); o.append((nm,r))
    pickle.dump(o,open(f,'wb'))
with cf.ThreadPoolExecutor(int(os.environ.get('TH','10'))) as e:
    for r in e.map(one,enumerate(G)): pass
if w!='bld':
    D=collections.defaultdict(list)
    for i in range(len(G)):
        for nm,r in pickle.load(open(f'p_{w}/{T_}{i}.pkl','rb')): D[nm].append(r)
    for nm,v in D.items(): pickle.dump(v,open(f'd/{nm}_{w}.pkl','wb'))
print(w,'ready',round(time.time()-t0),'s',flush=True)
