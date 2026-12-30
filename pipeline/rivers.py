# rivers.py DIR : the middle line and width of each lazy river around Orlando (OpenStreetMap, ODbL): lazy.json -> rivers.json
import sys,json,numpy as np,cv2
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter1d as gf
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
D=sys.argv[1];E={e['id']:e for e in json.load(open(f'{D}/lazy.json',encoding='utf8'))['elements']};C=.5;out=[]
def loc(o):
    k=np.cos(np.radians(o[0]))*111320;return lambda g:np.array([[(p['lon']-o[1])*k,(p['lat']-o[0])*110574]for p in g])
def rings(ms):   # member lines -> closed rings
    ms=[list(m)for m in ms];R=[]
    while ms:
        r=ms.pop(0);q=1
        while q and r[0]!=r[-1]:
            q=0
            for i,m in enumerate(ms):
                if m[0]==r[-1]or m[-1]==r[-1]:r+=(m if m[0]==r[-1]else m[::-1])[1:];ms.pop(i);q=1;break
        R.append(r)
    return R
def save(name,o,P,w,cl):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[P,P[:1]],axis=0).T))];n=int(s[-1]/2);u=np.arange(n)/n*s[-1];md='wrap'if cl else'nearest'
    if not cl:s=s[:-1];n=int(s[-1]/2);u=np.linspace(0,s[-1],n)
    X=np.c_[[np.interp(u,s,np.r_[v,v[:1]]if cl else v)for v in(P[:,0],P[:,1],w)]].T;X=gf(X,1.6,axis=0,mode=md);k=np.cos(np.radians(o[0]))*111320
    a=X[0,:2];out.append(dict(n=name,la=round(o[0]+a[1]/110574,6),lo=round(o[1]+a[0]/k,6),c=int(cl),p=np.round(np.diff(np.round((X[:,:2]-a)*10),axis=0)).astype(int).ravel().tolist(),w=np.round(np.clip(X[:,2],1.3,4.5)*10).astype(int).tolist()));print(name,round(s[-1]),'m, closed',cl,'half width',X[:,2].min().round(1),X[:,2].max().round(1),out[-1]['la'],out[-1]['lo'])
def area(name,rid):
    e=E[rid];ms=e.get('members');o=(e['bounds']['minlat'],e['bounds']['minlon']);f=loc(o)
    O=rings([m['geometry']for m in ms if m['role']=='outer'])if ms else[e['geometry']];I=rings([m['geometry']for m in ms if m['role']=='inner'])if ms else[]
    O=[f(r)for r in O];I=[f(r)for r in I];mx=max(r.max(0).max()for r in O);N=int(mx/C)+16;px=lambda r:np.round(r/C+8).astype(np.int32);m=np.zeros((N,N),'u1');cv2.fillPoly(m,[px(r)for r in O],1);
    for r in I:cv2.fillPoly(m,[px(r)],0)
    dt=edt(m)*C;ys,xs=np.nonzero(m);id_=np.full((N,N),-1);id_[ys,xs]=np.arange(len(xs));big=max(I,key=lambda r:cv2.contourArea(r.astype('f4')),default=None);A0=sum(cv2.contourArea(r.astype('f4'))for r in O);cut=np.zeros((N,N),'u1');loop=big is not None and cv2.contourArea(big.astype('f4'))>(.05 if rid==14699801 else .25)*A0
    if loop:
        ob=np.vstack([np.c_[np.linspace(a,b,40)]for r in O for a,b in zip(r,r[1:])]);d=np.hypot(*(big[:,None]-ob[None]).transpose(2,0,1));i,j=np.unravel_index(d.argmin(),d.shape);v=ob[j]-big[i];cv2.line(cut,tuple(map(int,px(big[i]-v))),tuple(map(int,px(ob[j]+v))),1,2)
        t=np.array([-v[1],v[0]])/np.hypot(*v);mid=(big[i]+ob[j])/2
    ok=(m>0)&(cut==0);rr=[];cc=[];vv=[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=ok[max(0,-dy):N-max(0,dy),max(0,-dx):N-max(0,dx)];y,x=np.nonzero(ok);k=(y+dy<N)&(x+dx<N)&(x+dx>=0);y,x=y[k],x[k];k=ok[y+dy,x+dx];y,x=y[k],x[k];rr.append(id_[y,x]);cc.append(id_[y+dy,x+dx]);vv.append(np.hypot(dy,dx)*(1+30/(.3+np.minimum(dt[y,x],dt[y+dy,x+dx]))**2))
    G=coo_matrix((np.r_[tuple(vv)],(np.r_[tuple(rr)],np.r_[tuple(cc)])),shape=(len(xs),)*2).tocsr();near=lambda q:int(np.argmin(np.where(ok[ys,xs],np.hypot(xs-(q[0]/C+8),ys-(q[1]/C+8))-.6*dt[ys,xs]/C,1e9)))
    if loop:a,b=near(mid+t*2.2),near(mid-t*2.2)
    else:
        d0=dijkstra(G,False,int(np.argmax(dt[ys,xs])));a=int(np.argmax(np.where(np.isfinite(d0),d0,-1)));d1=dijkstra(G,False,a);b=int(np.argmax(np.where(np.isfinite(d1),d1,-1)))
    _,pr=dijkstra(G,False,a,return_predecessors=True);q=[b]
    while q[-1]!=a and pr[q[-1]]>=0:q.append(pr[q[-1]])
    q=np.array(q);P=np.c_[(xs[q]-8)*C,(ys[q]-8)*C];gap=np.hypot(*(P[0]-P[-1]));im=cv2.cvtColor(m*90+cut*60,cv2.COLOR_GRAY2BGR);cv2.polylines(im,[px(P)],loop or gap<40,(80,220,255),2);cv2.putText(im,name[:14],(4,N-6),0,.5,(255,)*3,1);pics.append(im[::-1]);save(name,o,P,dt[ys[q],xs[q]],loop or gap<40)
def line(name,ids,w):
    r=rings([E[i]['geometry']for i in ids])[0];o=(r[0]['lat'],r[0]['lon']);P=loc(o)(r);cl=np.hypot(*(P[0]-P[-1]))<30;P=P[:-1]if np.hypot(*(P[0]-P[-1]))<.1 else P;save(name,o,P,np.full(len(P),w),cl)
pics=[]
for n,i in(("Cabana Bay Beach Resort",9583622),("Hilton Orlando",18699731),("Hilton Buena Vista Palace",14699801),("Aquatica",1911942),("Typhoon Lagoon",3900985)):area(n,i)
line("Volcano Bay, Kopiko Wai",(585979029,585979028),2.6);line("Volcano Bay, TeAwa",(585979030,578272916),3);line("Blizzard Beach",(95936570,95936556,95939586,95939587),2.2)
json.dump(out,open(f'{D}/rivers.json','w'));S=[cv2.copyMakeBorder(cv2.resize(p,None,fx=k,fy=k),0,460-int(p.shape[0]*k),0,460-int(p.shape[1]*k),0)[:460,:460]for p in pics for k in[455/max(p.shape)]];cv2.imwrite('../shots/rivers.png',np.hstack(S))
