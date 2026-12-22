# a third argument (any text) also fetches the newer scan, as p2.npy
# lidar for one tile of the shared street grid. usage: fetchtile.py i j   (tile 0 0 = Civic Center; i east, j north, 460 m steps)
# or: fetchtile.py relief   -> coarse ground points around all tiles
import sys,os; sys.path.insert(0,'code'); from area import D
import json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy
from pyproj import Transformer
SET=D["lidar"][0 if len(sys.argv)>3 or sys.argv[1]=="relief" else int(int(sys.argv[2])>=D.get("split",99))]; B=f"https://s3-us-west-2.amazonaws.com/usgs-lidar-public/{SET}/"     # north of row "split": second scan
LAT,LON,A=37.7793,-122.4184,np.radians(-9.); T0=time.time()
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(B+u,timeout=60).read()
        except Exception as e: err=e; time.sleep(1+k)
    raise err
rel=sys.argv[1]=='relief'; ct,st=np.cos(A),np.sin(A)
i,j=(0,0) if rel else map(int,sys.argv[1:3]); h=1950 if rel else 250; cx,cy=460*i,460*j
out='tiles/relief.npy' if rel else f'tiles/{i}_{j}/sf/p{"2" if len(sys.argv)>3 else ""}.npy'; os.makedirs(os.path.dirname(out),exist_ok=True)
if os.path.exists(out): sys.exit()
m=json.loads(get("ept.json")); b=m['bounds']; W=b[3]-b[0]; X0,Y0=Transformer.from_crs(4326,3857,always_xy=True).transform(LON,LAT); s=1/np.cos(np.radians(LAT))
E,N=(0,0) if rel else (cx*ct+cy*st,-cx*st+cy*ct); r=h if rel else h*(ct+abs(st)); box=(X0+(E-r)*s,Y0+(N-r)*s,X0+(E+r)*s,Y0+(N+r)*s)
md=int(np.ceil(np.log2(W/256/s/1.6))) if rel else 99
def hit(k):
    d,a,c,_=map(int,k.split('-')); w=W/2**d; return d<=md and b[0]+a*w<box[2] and b[0]+(a+1)*w>box[0] and b[1]+c*w<box[3] and b[1]+(c+1)*w>box[1]
nodes={};q=["0-0-0-0"]
while q:
    for k,v in json.loads(get(f"ept-hierarchy/{q.pop()}.json")).items():
        if hit(k):
            if v==-1: q.append(k)
            elif v>0: nodes[k]=v
def load(k):
    l=laspy.read(io.BytesIO(get(f"ept-data/{k}.laz"))); e=(np.asarray(l.x)-X0)/s; n=(np.asarray(l.y)-Y0)/s; c=np.asarray(l.classification); z=np.asarray(l.z)
    if rel: M=(abs(e)<h)&(abs(n)<h)&(c==2); return np.c_[e[M],n[M],z[M]].astype('f4')
    x=e*ct-n*st-cx; y=e*st+n*ct-cy; M=(abs(x)<h)&(abs(y)<h)&(c!=7)&(c!=18)&(z>-3)     # already in tile coordinates
    f=lambda a:np.asarray(a)[M]; return np.c_[x[M],y[M],z[M],f(c),f(l.return_number),f(l.number_of_returns),f(l.intensity)].astype('f4')
with cf.ThreadPoolExecutor(10) as e: P=np.concatenate(list(e.map(load,nodes)))
np.save(out+'.tmp.npy',P); os.rename(out+'.tmp.npy',out); print(out,len(nodes),P.shape,round(len(P)/(2*h)**2,1),'z',P[:,2].min().round(),np.percentile(P[:,2],[1,50,99]).round(),round(time.time()-T0),'s',flush=True)
