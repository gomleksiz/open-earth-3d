# laser scan of a 2 km town -> spots/hd/<k>_l.npz at 0.5 m: top (highest point), gnd (ground), veg (share of points with several echoes), n, cls6
import sys,json,io,time,urllib.request,concurrent.futures as cf,numpy as np,laspy; from pyproj import Transformer
k,SET=sys.argv[1:3]; la,lo=json.load(open('spots/spots.json'))[k]; B=f"https://s3-us-west-2.amazonaws.com/usgs-lidar-public/{SET}/"; T0=time.time(); H=1000; R=.5; N=4000
def get(u):
    for q in range(5):
        try: return urllib.request.urlopen(B+u,timeout=60).read()
        except Exception as e: err=e; time.sleep(1+q)
    raise err
m=json.loads(get('ept.json')); b=m['bounds']; W=b[3]-b[0]; X0,Y0=Transformer.from_crs(4326,3857,always_xy=True).transform(lo,la); s=1/np.cos(np.radians(la)); r=1010*s; box=(X0-r,Y0-r,X0+r,Y0+r); MD=int(np.ceil(np.log2(W/128/s/.35)))
def hit(q):
    d,a,c,_=map(int,q.split('-')); w=W/2**d; return d<=MD and b[0]+a*w<box[2] and b[0]+(a+1)*w>box[0] and b[1]+c*w<box[3] and b[1]+(c+1)*w>box[1]
nodes={}; q=['0-0-0-0']
with cf.ThreadPoolExecutor(12) as e:
    while q:
        n=[]
        for j in e.map(lambda x:json.loads(get(f'ept-hierarchy/{x}.json')),q):
            for a,v in j.items():
                if hit(a):
                    if v==-1: n.append(a)
                    elif v>0: nodes[a]=v
        q=n
print(k,len(nodes),'files',sum(nodes.values())//10**6,'M points, depth',MD,round(time.time()-T0),'s',flush=True)
T=Transformer.from_crs(3857,f'+proj=tmerc +lat_0={la} +lon_0={lo} +ellps=WGS84',always_xy=True)
gx,gy=np.meshgrid(np.linspace(-r,r,41),np.linspace(-r,r,41)); ex,ey=T.transform(X0+gx.ravel(),Y0+gy.ravel()); A=np.c_[gx.ravel(),gy.ravel(),np.ones(gx.size)]; cx,cy=(np.linalg.lstsq(A,v,rcond=None)[0] for v in(ex,ey)); print('fit error m',np.abs(A@cx-ex).max().round(3),np.abs(A@cy-ey).max().round(3))
top=np.full(N*N,-999,'f4'); gs=np.zeros(N*N); gc=np.zeros(N*N); mu=np.zeros(N*N,'f4'); ct=np.zeros(N*N,'f4'); c6=np.zeros(N*N,'f4'); wt=np.zeros(N*N,'f4'); C={}
def load(q):
    l=laspy.read(io.BytesIO(get(f'ept-data/{q}.laz'))); u=np.asarray(l.x)-X0; v=np.asarray(l.y)-Y0; x=cx[0]*u+cx[1]*v+cx[2]; y=cy[0]*u+cy[1]*v+cy[2]; z=np.asarray(l.z); c=np.asarray(l.classification); M=(abs(x)<H-.01)&(abs(y)<H-.01)&~np.isin(c,(7,18)); return (((H-y[M])/R).astype(int)*N+((x[M]+H)/R).astype(int)),z[M].astype('f4'),c[M],np.asarray(l.number_of_returns)[M]>1
with cf.ThreadPoolExecutor(8) as e:
    L=list(nodes)
    for a in range(0,len(L),24):
        for i,z,c,nr in e.map(load,L[a:a+24]):
            for cc,v in zip(*np.unique(c,return_counts=True)): C[int(cc)]=C.get(int(cc),0)+int(v)
            w=np.isin(c,(9,40,41,42,45)); g=c==2; t=~w&(c!=20)&(c!=17); np.maximum.at(top,i[t],z[t]); np.add.at(gs,i[g],z[g]); np.add.at(gc,i[g],1); np.add.at(mu,i[nr],1); np.add.at(ct,i,1); np.add.at(c6,i[c==6],1); np.add.at(wt,i[w],1)
f=lambda a:a.reshape(N,N).astype('f4'); top[top<-900]=np.nan; np.savez(f'spots/hd/{k}_l.npz',top=f(top),gnd=f(np.where(gc>0,gs/np.maximum(gc,1),np.nan)),mu=f(mu),n=f(ct),c6=f(c6),wt=f(wt)); print(k,'classes',C,'per m2',round(ct.sum()/4e6,1),'top',np.nanpercentile(top,[1,50,99.9]).round(1),round(time.time()-T0),'s')
