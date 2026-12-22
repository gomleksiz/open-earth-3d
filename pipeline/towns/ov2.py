import pickle,json,sys,collections,shapely,pyarrow.parquet as pq; sys.path.insert(0,'spots'); from ov1 import R,S; import concurrent.futures as cf
H=pickle.load(open('spots/groups.pkl','rb'))
def f(h):
    nm,k,n,g,*_=h; la,lo=S[nm]; t=pq.ParquetFile(R(k,n)).read_row_group(g,columns=['id','bbox','geometry','height','num_floors','sources','names','class','roof_shape','roof_height','is_underground','facade_color','roof_color']); o=[]
    b=t['bbox'].to_pylist()
    ix=[i for i,q in enumerate(b) if q['xmin']<lo+.012 and q['xmax']>lo-.012 and q['ymin']<la+.0095 and q['ymax']>la-.0095]
    for r in (t.take(ix).to_pylist() if ix else []):
        r['geometry']=shapely.from_wkb(r['geometry']); o.append(r)
    return nm,o
D=collections.defaultdict(list)
with cf.ThreadPoolExecutor(8) as e:
    for nm,o in e.map(f,H): D[nm]+=o
for nm,o in D.items(): print(nm,len(o),'with height',sum(r['height'] is not None for r in o),'floors',sum(r['num_floors'] is not None for r in o),dict(collections.Counter(s['dataset'] for r in o for s in r['sources'][:1])),dict(collections.Counter(r['class'] for r in o if r['class']).most_common(4)))
pickle.dump(dict(D),open('spots/bld.pkl','wb'))
