# coarse ground points (E, N, z, set) over an area's photo square, from all its lidar sets -> tiles/relief_<k>.npy
import json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy,sys,os; sys.path.insert(0,'code'); from area import D; from pyproj import Transformer
B="https://s3-us-west-2.amazonaws.com/usgs-lidar-public/"
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(B+u,timeout=60).read()
        except Exception as e: err=e; time.sleep(1+k)
    raise err
LAT,LON=37.7793,-122.4184; X0,Y0=Transformer.from_crs(4326,3857,always_xy=True).transform(LON,LAT); s=1/np.cos(np.radians(LAT)); lo,la=Transformer.from_crs(32610,4326,always_xy=True).transform(D['cx'],D['cy']); X1,Y1=Transformer.from_crs(4326,3857,always_xy=True).transform(lo,la); r=(D['half']+30)*s; box=(X1-r,Y1-r,X1+r,Y1+r)
k=int(sys.argv[1]); S=D['lidar'][k]; m=json.loads(get(S+'/ept.json')); b=m['bounds']; W=b[3]-b[0]; md=int(np.ceil(np.log2(W/256/s/float(sys.argv[2]))))
def hit(k):
    d,a,c,_=map(int,k.split('-')); w=W/2**d; return d<=md and b[0]+a*w<box[2] and b[0]+(a+1)*w>box[0] and b[1]+c*w<box[3] and b[1]+(c+1)*w>box[1]
nodes={};q=["0-0-0-0"]
while q:
    for n,v in json.loads(get(f"{S}/ept-hierarchy/{q.pop()}.json")).items():
        if hit(n):
            if v==-1: q.append(n)
            elif v>0: nodes[n]=v
def load(n):
    l=laspy.read(io.BytesIO(get(f"{S}/ept-data/{n}.laz"))); x,y,c=np.asarray(l.x),np.asarray(l.y),np.asarray(l.classification); M=(x>box[0])&(x<box[2])&(y>box[1])&(y<box[3]); return np.c_[(x[M]-X0)/s,(y[M]-Y0)/s,np.asarray(l.z)[M],c[M]].astype('f4')
with cf.ThreadPoolExecutor(8) as e: P=np.concatenate(list(e.map(load,nodes)))
c,n=np.unique(P[:,3],return_counts=True); print(S,len(nodes),len(P),'classes',dict(zip(c.astype(int).tolist(),n.tolist())),'z',np.percentile(P[:,2],[1,50,99])); np.save(f'tiles/relief_{k}.npy',P)
