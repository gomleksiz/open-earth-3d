# real traffic lights and stop signs of San Francisco (DataSF, public domain) -> signs.json: [east, north, up, heading of the drivers who see it, group] ; signs.py data_folder out.json [tile folders]
import json,sys,os,collections,numpy as np; from area import _t,_o
D,out,*TF=sys.argv[1:]; ox,oy,s=_o(); tr=_t(4326,3857); en=lambda p:np.array([(a-o)/s for a,o in zip(tr.transform(p[0],p[1]),(ox,oy))]); L=lambda n:json.load(open(f'{D}/{n}.json'))
T=np.radians(-9); ct,st=np.cos(T),np.sin(T); G={}
def tile(p):
    x,y=p[0]*ct-p[1]*st,p[0]*st+p[1]*ct; i,j=int(round(x/460)),int(round(y/460))
    if (i,j) not in G:
        f=next((f'{t}/{i}_{j}/sf' for t in TF if os.path.exists(f'{t}/{i}_{j}/sf/m.npz')),None); G[i,j]=None if f is None else (np.load(f+'/g.npz')['dtm'],np.load(f+'/m.npz')['bld'])
    return G[i,j],int(np.clip((250-(y-460*j))/.25,0,1999)),int(np.clip((x-460*i+250)/.25,0,1999)),i,j
def z(p): g,a,b,i,j=tile(p); return None if g is None else float(np.median(g[0][max(0,a-3):a+4,max(0,b-3):b+4]))-19.303-(i*i+j*j)*460*460/2/6371000
def bld(p): g,a,b,*_=tile(p); return g is not None and bool(g[1][a,b])
def side(p,q):       # free distance from the middle of the street to the houses
    for r in np.arange(3,32,.5):
        if bld(p+q*r): return r
    return 32
ends=collections.defaultdict(list)
for l in L('lines'):
    if str(l.get('active')).lower()!='true' or 'line' not in l: continue
    c=[en(p) for p in l['line']['coordinates']]; ow=l.get('oneway','B')
    for node,c,inn in((l['f_node_cnn'],c,ow!='F'),(l['t_node_cnn'],c[::-1],ow!='T')): ends[str(int(float(node)))].append((l['street'],np.array(c),inn))
def arms(n):
    r=[]
    for name,c,inn in ends.get(n,[]):
        S=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; k=min(25,S[-1]); a=np.array([np.interp(k,S,c[:,i]) for i in(0,1)]); d=c[0]-a; m=np.hypot(*d)
        if m<4: continue
        d/=m; q=np.array([d[1],-d[0]]); w=[side(c[0]-d*t,e) for t in(16,22,28,34) if t<S[-1]-8 for e in(q,-q)] or [10]; w=float(np.median(w)); r.append(dict(n=name,d=d,q=q,inn=inn,c=c[0],w=float(np.clip(w-3.9 if w<16 else w-5,4.5,15))))     # w: middle to kerb
    return r
def cross(A,a): w=[b['w'] for b in A if abs(a['d']@b['d'])<.7]; return max(w) if w else a['w']
R=dict(light=[],stop=[]); stat=collections.Counter()
for g,r in enumerate(x for x in L('signals') if x.get('type')=='SIGNAL' and 'shape' in x):
    n=str(int(float(r['cnn']))); p=en(r['shape']['coordinates'])
    if tile(p)[0] is None: continue
    A=arms(n); stat['junctions']+=1
    if not A: stat['junction without streets']+=1; continue
    ref=A[0]['d']
    for a in A:
        if not a['inn']: continue
        o=a['c']+a['d']*(cross(A,a)+.8)+a['q']*(a['w']+.8); h=z(o)
        if h is None or bld(o): stat['light skipped']+=1; continue
        R['light'].append([*np.round(o,2),round(h,2),round(float(np.degrees(np.arctan2(a['d'][0],a['d'][1])))%360,1),g*2+int(abs(a['d']@ref)<.7)])
W=dict(NB=0,EB=90,SB=180,WB=270); done=set()
for r in L('stops'):
    if 'shape' not in r or 'cnn' not in r or r.get('st_facing') not in W: continue
    p=en(r['shape']['coordinates'])
    if tile(p)[0] is None: continue
    stat['stop records']+=1; n=str(int(float(r['cnn']))); A=arms(n); t=np.radians(W[r['st_facing']]); t=np.array([np.sin(t),np.cos(t)]); B=[a for a in A if a['inn'] and a['n']==r.get('street') and a['d']@t>.35]
    if not B: B=[a for a in A if a['inn'] and a['d']@t>.85]      # street renamed: the heading is clear enough
    if not B: stat['stop without a matching street']+=1; continue
    a=max(B,key=lambda a:a['d']@t); k=(n,a['n'],r['st_facing'])
    if k in done: continue
    done.add(k); o=a['c']-a['d']*(cross(A,a)+1.5)+a['q']*(a['w']+.6); h=z(o)
    if h is None or bld(o): stat['stop skipped']+=1; continue
    R['stop'].append([*np.round(o,2),round(h,2),round(float(np.degrees(np.arctan2(a['d'][0],a['d'][1])))%360,1),0])
json.dump(R,open(out,'w'),separators=(',',':')); print(dict(stat),{k:len(v) for k,v in R.items()},os.path.getsize(out)//1024,'KB')
