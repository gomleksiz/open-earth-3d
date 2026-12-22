import sys,json,urllib.request,concurrent.futures as cf,numpy as np,laspy,io
from pyproj import Transformer
name,lat,lon,half,out=sys.argv[1],*map(float,sys.argv[2:5]),sys.argv[5]
B=f"https://s3-us-west-2.amazonaws.com/usgs-lidar-public/{name}/"
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(B+u,timeout=60).read()
        except Exception as e: err=e
    raise err
m=json.loads(get("ept.json")); print(m['points'],m['srs'].get('horizontal'),m['span'],m['dataType'],[d['name'] for d in m['schema']])
b=m['bounds']; W=b[3]-b[0]
x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(lon,lat)
s=1/np.cos(np.radians(lat)); h=half*s
box=(x-h,y-h,x+h,y+h)
def hit(k):
    d,i,j,_=map(int,k.split('-')); w=W/2**d
    return b[0]+i*w<box[2] and b[0]+(i+1)*w>box[0] and b[1]+j*w<box[3] and b[1]+(j+1)*w>box[1]
nodes={};q=["0-0-0-0"]
while q:
    n=q.pop(); H=json.loads(get(f"ept-hierarchy/{n}.json"))
    for k,v in H.items():
        if not hit(k): continue
        if v==-1: q.append(k)
        elif v>0: nodes[k]=v
print(len(nodes),'nodes',sum(nodes.values()),'pts')
def load(k):
    l=laspy.read(io.BytesIO(get(f"ept-data/{k}.laz")))
    X=np.asarray(l.x);Y=np.asarray(l.y);M=(X>box[0])&(X<box[2])&(Y>box[1])&(Y<box[3])
    f=lambda a:np.asarray(a)[M]
    return np.c_[(X[M]-x)/s,(Y[M]-y)/s,f(l.z),f(l.classification),f(l.return_number),f(l.number_of_returns),f(l.intensity)].astype('f4')
with cf.ThreadPoolExecutor(16) as e: P=np.concatenate(list(e.map(load,nodes)))
np.save(out,P)
print(P.shape,'density',len(P)/(2*half)**2,'z',np.percentile(P[:,2],[0,1,50,99,100]))
c,n=np.unique(P[:,3],return_counts=True);print(dict(zip(c.tolist(),n.tolist())))
