# which pieces of the Overture building files cover our nine spots?
import requests,re,io,json,time,pickle,concurrent.futures as cf,pyarrow.parquet as pq
S=json.load(open('spots/spots.json')); B='https://overturemaps-us-west-2.s3.amazonaws.com/'; P='release/2026-12-16.0/theme=buildings/type=building/'; s=requests.Session(); s.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=32,max_retries=3))
class R(io.RawIOBase):
    def __init__(z,k,n): z.k,z.n,z.p=k,n,0
    def seekable(z): return True
    def readable(z): return True
    def seek(z,o,w=0): z.p=o if w==0 else z.p+o if w==1 else z.n+o; return z.p
    def tell(z): return z.p
    def read(z,n=-1):
        n=z.n-z.p if n<0 else min(n,z.n-z.p)
        if n<=0: return b''
        r=s.get(B+z.k,headers={'Range':f'bytes={z.p}-{z.p+n-1}'},timeout=40); r.raise_for_status(); z.p+=len(r.content); return r.content
    def readall(z): return z.read(-1)
if __name__=='__main__':
    t=s.get(B+f'?list-type=2&prefix={P}').text; K=list(zip(re.findall('<Key>([^<]+)',t),map(int,re.findall('<Size>([^<]+)',t)))); print(len(K),'files',sum(n for _,n in K)//10**9,'GB'); t0=time.time()
    def f(a):
        k,n=a; m=pq.ParquetFile(R(k,n)).metadata; c={m.schema.column(i).path:i for i in range(m.num_columns)}; o=[]
        for g in range(m.num_row_groups):
            q=m.row_group(g); st={x:q.column(c['bbox.'+x]).statistics for x in('xmin','xmax','ymin','ymax')}
            for nm,(la,lo) in S.items():
                if st['xmin'].min<=lo+.015 and st['xmax'].max>=lo-.015 and st['ymin'].min<=la+.012 and st['ymax'].max>=la-.012: o.append((nm,k,n,g,q.num_rows,q.total_byte_size))
        return o
    with cf.ThreadPoolExecutor(24) as e: H=[x for r in e.map(f,K) for x in r]
    pickle.dump(H,open('spots/groups.pkl','wb')); print(round(time.time()-t0),'s',[(h[0],h[1][-20:],h[3],h[4],h[5]//10**6) for h in H])
