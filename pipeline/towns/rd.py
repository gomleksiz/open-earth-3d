import sys,json,re,pickle,collections,shapely,concurrent.futures as cf,pyarrow.parquet as pq; sys.path.insert(0,'spots'); import ov1; from ov1 import R,S,s,B
def theme(P,cols,out):
    t='';K=[]
    while 1:
        x=s.get(B+f'?list-type=2&prefix={P}'+t).text; K+=list(zip(re.findall('<Key>([^<]+)',x),map(int,re.findall('<Size>([^<]+)',x)))); m=re.search('<NextContinuationToken>([^<]+)',x)
        if not m: break
        t='&continuation-token='+re.sub(r'\+','%2B',m[1])
    def f(a):
        k,n=a; pf=pq.ParquetFile(R(k,n)); m=pf.metadata; c={m.schema.column(i).path:i for i in range(m.num_columns)}; o=[]
        for g in range(m.num_row_groups):
            q=m.row_group(g); st={x:q.column(c['bbox.'+x]).statistics for x in('xmin','xmax','ymin','ymax')}; H=[nm for nm,(la,lo) in S.items() if st['xmin'].min<=lo+.013 and st['xmax'].max>=lo-.013 and st['ymin'].min<=la+.0098 and st['ymax'].max>=la-.0098]
            if not H: continue
            t=pf.read_row_group(g,columns=['bbox','geometry']+cols); b=t['bbox'].to_pylist()
            for nm in H:
                la,lo=S[nm]; ix=[i for i,q in enumerate(b) if q['xmin']<lo+.013 and q['xmax']>lo-.013 and q['ymin']<la+.0098 and q['ymax']>la-.0098]
                for r in (t.take(ix).to_pylist() if ix else []): r['geometry']=shapely.from_wkb(r['geometry']); o.append((nm,r))
        return o
    D=collections.defaultdict(list)
    with cf.ThreadPoolExecutor(20) as e:
        for o in e.map(f,K):
            for nm,r in o: D[nm].append(r)
    pickle.dump(dict(D),open(out,'wb')); print(out,len(K),'files',{k:len(v) for k,v in D.items()},flush=True)
w=sys.argv[1]; R0='release/2026-12-16.0/'
if w=='road': theme(R0+'theme=transportation/type=segment/',['subtype','class','road_surface','road_flags'],'spots/road.pkl')
if w=='water': theme(R0+'theme=base/type=water/',['subtype','class'],'spots/water.pkl')
if w=='use': theme(R0+'theme=base/type=land_use/',['subtype','class'],'spots/use.pkl'); 
