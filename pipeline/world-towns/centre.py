# centre each town on its own buildings; split the buildings per town: d/<id>_bld.pkl, spots.json
import json,pickle,math,os,numpy as np; from scipy import ndimage as nd
P=json.load(open('pick.json')); S={}; os.makedirs('d',exist_ok=True); weak=[]; import glob,collections; CC=collections.defaultdict(list); F=sorted(glob.glob('p_bld/*.pkl')); where=collections.defaultdict(set)
if not os.path.exists('cc.pkl'):
    for f in F:
        for nm,r in pickle.load(open(f,'rb')): p=r['geometry'].bounds; CC[nm].append(((p[0]+p[2])/2,(p[1]+p[3])/2)); where[nm].add(f)
    pickle.dump(({k:np.array(v) for k,v in CC.items()},dict(where)),open('cc.pkl','wb'))
CC,where=pickle.load(open('cc.pkl','rb'))
for k,(n,la,lo) in P.items():
    c=CC.get(k,np.zeros((0,2))); cl=math.cos(math.radians(la)); x=(c[:,0]-lo)*111320*cl; y=(c[:,1]-la)*110700; G=np.histogram2d(y,x,bins=80,range=[[-4000,4000]]*2)[0]; N=nd.uniform_filter(G,17,mode='constant')*289; yy,xx=np.meshgrid(np.arange(-3950,4000,100),np.arange(-3950,4000,100),indexing='ij')
    C=nd.gaussian_filter(G,4,mode='constant'); near=np.hypot(yy,xx); sc=np.minimum(N,2600)/2600+.5*C/max(C.max(),1e-9)-np.maximum(0,near-300)/2600-np.maximum(0,N-4200)/4000; sc[(abs(yy)>1900)|(abs(xx)>1900)]=-9; i,j=np.unravel_index(sc.argmax(),sc.shape); i,j=(40,40) if k in('vatican',) else (i,j); la2,lo2=la+yy[i,j]/110700,lo+xx[i,j]/111320/cl; m=range(int(((abs(x-xx[i,j])<1050)&(abs(y-yy[i,j])<1050)).sum()))
    if len(m)<25: weak.append((k,n,len(c),len(m))); 
    if len(m)<8: continue
    S[k]=[n,round(la2,5),round(lo2,5)]; print(k,n,len(m),'moved',round(near[i,j]),end=' | ')
json.dump(S,open('spots.json','w'),ensure_ascii=False); print('\n',len(S),'towns; few buildings:',weak)

out=collections.defaultdict(list); left={k:len(where[k]) for k in S}
for f in F:
    seen=set()
    for nm,r in pickle.load(open(f,'rb')):
        if nm not in S: continue
        seen.add(nm); n,la,lo=S[nm]; p=r['geometry'].bounds
        if abs((p[1]+p[3])/2-la)*110700<1050 and abs((p[0]+p[2])/2-lo)*111320*math.cos(math.radians(la))<1050: out[nm].append(r)
    for nm in seen:
        left[nm]-=1
        if left[nm]==0: pickle.dump(out.pop(nm),open(f'd/{nm}_bld.pkl','wb'))
print('left over',list(out))
