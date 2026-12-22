# open street addresses (Overture Maps, addresses theme) for San Francisco and the nine towns
import sys,pickle,collections,shapely; sys.path.insert(0,'spots'); from ov1 import *
P='release/2026-12-16.0/theme=addresses/type=address/'
A={'sf':(-122.517,37.705,-122.355,37.87)}|{k:(lo-.02,la-.015,lo+.02,la+.015) for k,(la,lo) in S.items()}
t=s.get(B+f'?list-type=2&prefix={P}').text; K=list(zip(re.findall('<Key>([^<]+)',t),map(int,re.findall('<Size>([^<]+)',t)))); print(len(K),'files',sum(n for _,n in K)//10**9,'GB',flush=True); t0=time.time(); hit=lambda b,q:b[0]<=q[2] and b[2]>=q[0] and b[1]<=q[3] and b[3]>=q[1]
def f(a):
    k,n=a; F=pq.ParquetFile(R(k,n)); m=F.metadata; c={m.schema.column(i).path:i for i in range(m.num_columns)}; o=[]
    for g in range(m.num_row_groups):
        st=[m.row_group(g).column(c['bbox.'+x]).statistics for x in('xmin','ymin','xmax','ymax')]; b=[st[0].min,st[1].min,st[2].max,st[3].max]; w=[z for z,q in A.items() if hit(b,q)]
        if w: o.append((k,n,g,w))
    return o
with cf.ThreadPoolExecutor(20) as e: H=[x for r in e.map(f,K) for x in r]
print(round(time.time()-t0),'s',len(H),'groups',collections.Counter(w for h in H for w in h[3]),flush=True)
def g(h):
    k,n,i,w=h; T=pq.ParquetFile(R(k,n)).read_row_group(i,columns=['number','street','postcode','geometry','bbox','sources','country']).to_pylist(); o=[]
    for r in T:
        b=r['bbox']
        for z in w:
            if hit((b['xmin'],b['ymin'],b['xmax'],b['ymax']),A[z]): p=shapely.from_wkb(r['geometry']); o.append((z,r['number'],r['street'],r['postcode'],p.x,p.y,r['sources'][0]['dataset'],(r['sources'][0] or {}).get('license')))
    return o
with cf.ThreadPoolExecutor(8) as e: X=[x for r in e.map(g,H) for x in r]
pickle.dump(X,open('addr/a.pkl','wb')); print(round(time.time()-t0),'s',len(X),collections.Counter((x[0],x[6],x[7]) for x in X)); print(X[:2])
