# rides.py DIR OUT : real roller coaster tracks, Ferris wheels, carousels (OpenStreetMap, ODbL) -> one small file
# The map has the tracks from above only. The heights here are worked out: a climb after the station, the drop, smaller and smaller hills, and room where tracks cross.
import sys,json,gzip,re,struct,zlib,numpy as np
from collections import defaultdict,Counter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf
D,OUT=sys.argv[1:3];rd=lambda f:json.load(open(f'{D}/{f}.json',encoding='utf8'))['elements']
W=[w for w in rd('track')if len(w.get('geometry',[]))>1];ST=[];
for s in rd('station'):
    c=s if 'lat'in s else s.get('center');c and ST.append((c['lat'],c['lon']))
ST=np.array(ST);DM=.1;STEP=5.
def num(v):
    m=re.match(r"\s*([\d.]+)\s*(ft|feet|')?",str(v or ''));return float(m[1])*(.3048 if m[2] else 1) if m and m[1]!='.' else 0
KNOWN={'kingda ka':139,'top thrill':128,'falcon':195,'fury 325':99,'millennium force':94.5,'steel vengeance':62,'leviathan':93,'intimidator 305':93,'orion':87,'steel dragon':97,'red force':112,'silver star':73,'shambhala':76,'hyperion':77,'expedition geforce':53,'the voyage':50,'goliath':62,'taron':30,'superman: escape':126,'yukon striker':68,'behemoth':70,'diamondback':70,'nitro':70,'apollo':64,'iron gwazi':63,'el toro':55,'the beast':34,'cyclone':26,'fujiyama':79,'do-dodonpa':49,'eejanaika':76,'takabisha':43,'wildfire':56,'mako':61,'velocicoaster':47,'maverick':32,'x2':53,'twisted colossus':37,'kumba':44,'montu':46,'sheikra':61,'griffon':62,'apocalypse':30,'nemesis':13,'oblivion':20,'the smiler':26,'stealth':62,'saw':30,'icon':27,'the big one':65,'zadra':63,'helix':41,'balder':36,'blue fire':38,'wodan':40,'voltron':33,'t express':56,'hakugei':55,'flying dinosaur':46,'space mountain':25,'big thunder':20}
COL={'brown':0x7a5230,'wood':0x8a6238,'blue':0x2f62b8,'lightskyblue':0x87cefa,'firebrick':0xb22222,'red':0xc8242b,'darkslategrey':0x2f4f4f,'lightgreen':0x90ee90,'orangered':0xff4500,'yellow':0xf0c020,'green':0x2f8a4a,'white':0xf0f0f0,'orange':0xf08020,'purple':0x7a3fa0,'black':0x26282c,'grey':0x8a8f94,'gray':0x8a8f94,'pink':0xe87aa8,'turquoise':0x40c0c0,'cyan':0x30b8d0}
key=lambda p:(round(p['lat'],7),round(p['lon'],7))
N=defaultdict(list)
for i,w in enumerate(W):
    for e in(0,-1):N[key(w['geometry'][e])].append((i,e))
used=set();C=[]
def xy(g,o):k=np.cos(np.radians(o[0]));return np.array([[(p['lon']-o[1])*111320*k,(p['lat']-o[0])*110574]for p in g])
order=sorted(range(len(W)),key=lambda i:-len(W[i]['geometry']))
for i0 in order:
    if i0 in used:continue
    used.add(i0);o=(W[i0]['geometry'][0]['lat'],W[i0]['geometry'][0]['lon']);chain=[(i0,1)]
    def grow(end):   # straight on at every joint
        i,d=chain[-1]if end else chain[0];g=W[i]['geometry'];s=(d>0)==bool(end);k=key(g[-1 if s else 0]);a=xy(g,o);t=a[-1]-a[-2]if s else a[0]-a[1];b=None;bs=-.2
        for j,e in N[k]:
            if j in used:continue
            q=xy(W[j]['geometry'],o);u=q[1]-q[0]if e==0 else q[-2]-q[-1];c=(u@t)/max(1e-6,np.hypot(*u)*np.hypot(*t))
            if c>bs:b=(j,e);bs=c
        if b is None:return False
        used.add(b[0]);dd=(1 if b[1]==0 else -1)
        if end:chain.append((b[0],dd))
        else:chain.insert(0,(b[0],-dd))
        return True
    first=lambda:key(W[chain[0][0]]['geometry'][0 if chain[0][1]>0 else -1]);last=lambda:key(W[chain[-1][0]]['geometry'][-1 if chain[-1][1]>0 else 0])
    while first()!=last()and grow(1):pass
    while first()!=last()and grow(0):pass
    P=[];LY=[];tg={};vote=0;nm=Counter();ln=0
    for i,d in chain:
        w=W[i];t=w.get('tags',{});q=xy(w['geometry'],o)[::d];l=np.hypot(*np.diff(q,axis=0).T).sum();ow=t.get('oneway');vote+=l*d*(1 if ow!='-1'else -1)*(1 if ow in('yes','-1')else .01)
        try:ly=float(t.get('layer',0))
        except ValueError:ly=0
        if t.get('tunnel')in('yes','covered'):ly=min(ly,-1)
        s=1 if P else 0;P+=q[s:].tolist();LY+=[ly]*(len(q)-s);n=t.get('name:en')or t.get('name');n and nm.update({n:l})
        for k in t:tg.setdefault(k,t[k])
        ln+=l*(t.get('indoor')=='yes')
    P=np.array(P);LY=np.array(LY);closed=first()==last()
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=s[-1]
    if L<45 or ln>.6*L or tg.get('area')=='yes'or not closed and L<90:continue
    if vote<0:P,LY=P[::-1],LY[::-1];s=L-s[::-1]
    k=np.r_[True,np.diff(s)>.05];s,P,LY=s[k],P[k],LY[k];n=max(12,int(round(L/STEP)));u=np.arange(n)/n*L if closed else np.linspace(0,L,n)
    from scipy.interpolate import PchipInterpolator as PI_,CubicSpline
    X=np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])];X=gf(X,.9,axis=0,mode='wrap'if closed else'nearest')
    if not closed:X[0],X[-1]=P[0],P[-1]
    C.append(dict(o=o,X=X,ly=np.interp(u,s,LY),closed=closed,L=L,tg=tg,name=nm.most_common(1)[0][0]if nm else''))
print(len(C),'coasters',round(sum(c['L']for c in C)/1000),'km, closed',sum(c['closed']for c in C),flush=True)
bad=tot=0;out=[];blob=[]
for c in C:
    X,n,L,tg,o=c['X'],len(c['X']),c['L'],c['tg'],c['o'];d=L/n;cl=c['closed'];nm=c['name'].lower();md='wrap'if cl else'nearest'
    al='alpine'in tg.get('roller_coaster:type','')+tg.get('roller_coaster:track','')or re.search(r'alpine|bob|rodel|mountain coaster|toboggan|luge',nm)or L>3000;h=num(tg.get('height'));h=h if 4<h<200 else 0
    for k,v in KNOWN.items():
        if k in nm and L>400:h=v
    H=h or float(np.clip(.031*L,3.5,62));wood='wood'in tg.get('material','')+tg.get('roller_coaster:track','')
    T=np.roll(X,-1,0)-np.roll(X,1,0)if cl else np.gradient(X,axis=0);a=np.unwrap(np.arctan2(T[:,1],T[:,0]));dk=np.diff(np.r_[a,a[0]+2*np.pi*round((a[-1]-a[0])/2/np.pi)]if cl else np.r_[a,a[-1]]);K=np.abs(gf(dk,1.5,mode=md))/d   # bend: 1/radius
    if al:z=np.full(n,1.2)
    else:
        m=max(4,int(round(1.95*H/d)));m=min(m,int(n*.33));H=min(H,m*d*.62);lo=3. if H>8 else 1.6
        q=X-[(0,0)];s0=None
        if len(ST):
            sx=np.c_[(ST[:,1]-o[1])*111320*np.cos(np.radians(o[0])),(ST[:,0]-o[0])*110574];sx=sx[np.hypot(*sx.T)<1500]
            if len(sx):dd=np.hypot(X[:,None,0]-sx[None,:,0],X[:,None,1]-sx[None,:,1]);i=np.unravel_index(dd.argmin(),dd.shape);s0=i[0]if dd[i]<14 else None
        KK=np.r_[K,K]if cl else np.r_[K,np.full(n,9)];cs=np.r_[0,np.cumsum(KK)]
        if s0 is None:st=np.arange(n)if cl else np.arange(max(1,int(n*.3)))
        else:st=s0+np.arange(2,max(4,int(n*.28)))
        cost=[cs[min(2*n,i+m)]-cs[i]for i in st%(n if cl else 2*n)];i=int(st[int(np.argmin(cost))]);s0=(i-max(4,int(20/d)))if s0 is None else s0
        if not cl:s0=max(0,s0);i=max(i,s0+1)
        r=(np.arange(n)-s0)%n if cl else np.arange(n);li=(i-s0)%n if cl else i;z=np.full(n,lo);J=np.argsort(r)if cl else np.arange(n);kk=gf(K,2,mode=md)[J];zz=np.full(n,lo);top=min(n-3,li+m)
        up=np.arange(li,top);zz[up]=lo+(H-lo)*(.5-.5*np.cos(np.pi*np.clip((up-li)/m*.94+.03,0,1)))*.35+(H-lo)*.65*(up-li)/m;fl=min(n-1,top+max(1,int(7/d)));zz[top:fl]=H
        end=n-max(3,int(min(45,L*.07)/d));e=max(1,end-fl);ph=0.;pz=0
        for j in range(fl,end):
            t=(j-fl)/e;E=lo+(H-lo)*max(.1,.86-.66*t);lam=np.clip(3.1*E,26,170);w=np.clip((kk[j]-.02)/.05,0,1);ph+=d/lam*2*np.pi;c_=.5+.5*np.cos(ph);zz[j]=(lo+(E-lo)*c_**1.15)*(1-w)+w*(lo+(E-lo)*.42)
            if j==fl:pass
        zz[end:]=lo;z[J]=zz;z=gf(z,1.3 if d*1.3<9 else 1,mode=md)
    c.update(z=z,al=al,H=H,wood=wood)
# room where tracks cross, their own and each other's: the layer in the map says which part of one track is on top, else the higher one
A0=np.r_[0,np.cumsum([len(c['X'])for c in C])];CI=np.repeat(np.arange(len(C)),np.diff(A0));Z=np.concatenate([c['z']for c in C]);LY=np.concatenate([c['ly']for c in C]);XY=np.vstack([c['X']for c in C]);NN=np.diff(A0)[CI];CL=np.array([c['closed']for c in C])[CI];AL=np.array([c['al']for c in C])[CI];HM=np.array([max(c['H']*1.02,9)for c in C])[CI]
TG=[];EC=[]
for c in C:
    X=c['X'];v=np.roll(X,-1,0)-np.roll(X,1,0)if c['closed']else np.gradient(X,axis=0);TG.append(v/np.maximum(1e-6,np.hypot(*v.T))[:,None]);la=np.radians(c['o'][0]+X[:,1]/110574);lo=np.radians(c['o'][1]+X[:,0]/(111320*np.cos(np.radians(c['o'][0]))));EC.append(6371000*np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)])
TG=np.vstack(TG);EC=np.vstack(EC);pr=np.array(sorted(cKDTree(EC).query_pairs(3.9)));i,j=pr.T;g=np.abs(i-j);same=CI[i]==CI[j];g=np.where(CL[i],np.minimum(g,NN[i]-g),g);k=~same|(g>5);i,j,same=i[k],j[k],same[k]
OX=np.array([c['o']for c in C])[CI];P2=np.c_[(OX[:,1])*111320*np.cos(np.radians(OX[:,0]))+XY[:,0],OX[:,0]*110574+XY[:,1]];kx=np.cos(np.radians(OX[i,0]));d=np.c_[(OX[j,1]-OX[i,1])*111320*kx+XY[j,0]-XY[i,0],(OX[j,0]-OX[i,0])*110574+XY[j,1]-XY[i,1]]
cr=lambda a,b:np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);par=np.abs((TG[i]*TG[j]).sum(1))>.85;k=~par|(np.minimum(cr(d,TG[i]),cr(d,TG[j]))<2.2);i,j,same=i[k],j[k],same[k];dl=np.where(same,LY[i]-LY[j],0);NEED=3.7
def lack(Z):
    dz=Z[i]-Z[j];sg=np.where(dl!=0,np.sign(dl),np.where(dz>=0,1,-1));return NEED-sg*dz,sg
def smooth(v,s):
    o=np.zeros_like(v)
    for q in range(len(C)):
        a,b=A0[q],A0[q+1]
        if v[a:b].any():o[a:b]=gf(v[a:b],s,mode='wrap'if C[q]['closed']else'nearest')
    return o
q,_=lack(Z);print('crossing points',len(i),'too close before',int((q>1.2).sum()),flush=True)
def steep(Z,n):   # no steeper than about 57 degrees
    f=np.arange(len(Z))+1;b=f-2;e=A0[1:]-1;s=A0[:-1];cl=CL[s];f[e]=np.where(cl,s,e);b[s]=np.where(cl,e,s);dd=np.array([c['L']/len(c['X'])for c in C])[CI]
    for _ in range(n):Z=np.where(AL,Z,np.minimum(Z,np.minimum(Z[f],Z[b])+1.55*dd))
    return Z
for it in range(150):
    q,sg=lack(Z);k=q>.15
    if not k.any():break
    hi=np.where(sg>0,i,j)[k];lw=np.where(sg>0,j,i)[k];up=np.zeros(len(Z));dn=np.zeros(len(Z));np.maximum.at(up,hi,q[k]*.7);np.maximum.at(dn,lw,np.minimum(q[k]*.4,np.maximum(0,Z[lw]-1.5)));Z=np.maximum(Z+smooth(up-dn,1.8)*3.2,1.2)
    if it<60:Z=np.minimum(Z,HM)
    if it%10==9:Z=steep(Z,40)
Z=steep(Z,60);q,_=lack(Z);print('too close after',int((q>1.2).sum()),'of',len(q),'in',len(set(CI[i[q>1.2]])),'coasters',flush=True)
for q,c in enumerate(C):
    X,z,n,tg,o,cl,al,wood=c['X'],Z[A0[q]:A0[q+1]],len(c['X']),c['tg'],c['o'],c['closed'],c['al'],c['wood']
    mt=(tg.get('colour')or'').lower();col=COL.get(mt.split(';')[0].strip(),-1)
    if re.match(r'#[0-9a-f]{6}$',mt):col=int(mt[1:],16)
    if wood:col=0x8a6238
    Q=np.round(np.c_[X,z]/DM).astype(int);dl=np.diff(Q,axis=0)
    if np.abs(dl).max()>127:continue
    out.append([round(o[0]+Q[0,1]*DM/110574,6),round(o[1]+Q[0,0]*DM/(111320*np.cos(np.radians(o[0]))),6),int(cl)|2*bool(al)|4*bool(wood),n,int(Q[0,2]),col,c['name'][:60]]);blob.append(dl.astype('i1'));c['z']=z
wh=[];WG={}
for e in rd('wgeo'):   # which way a wheel faces: the long side of its outline
    q=xy(e['geometry'],(e['geometry'][0]['lat'],e['geometry'][0]['lon']))
    if len(q)<4:continue
    d=np.diff(q,axis=0);l=np.hypot(*d.T);b=(9e9,0,0)
    for i in np.nonzero(l>.5)[0]:
        a_=np.arctan2(d[i,1],d[i,0]);c_,s_=np.cos(a_),np.sin(a_);u,v=q@[c_,s_],q@[-s_,c_];U,V_=np.ptp(u),np.ptp(v)
        if U*V_<b[0]:b=(U*V_,np.degrees(a_)+(0 if U>=V_ else 90),max(U,V_)/max(.1,min(U,V_)),max(U,V_))
    if b[0]<9e9:WG[e['id']]=(round(b[1]%180),b[2],b[3])
for e in rd('wheel'):
    t=e.get('tags',{});p=e if 'lat'in e else e.get('center')or{'lat':(e['bounds']['minlat']+e['bounds']['maxlat'])/2,'lon':(e['bounds']['minlon']+e['bounds']['maxlon'])/2};b=e.get('bounds');an=-1
    if t.get('indoor')=='yes':continue
    H=num(t.get('height'));dm=num(t.get('diameter'));w=0
    if b:
        k=np.cos(np.radians(p['lat']));bx,by=(b['maxlon']-b['minlon'])*111320*k,(b['maxlat']-b['minlat'])*110574;w=np.hypot(bx,by);an=round(float(np.degrees(np.arctan2(by,bx))))
    if e['type']=='way'and e['id']in WG:g_=WG[e['id']];an=g_[0]if g_[1]>1.25 else -1;w=g_[2]
    H=H if 5<H<270 else dm*1.1 if dm>5 else min(60,max(12,w*1.05))if w>8 else 34 if t.get('name')else 20
    wh.append([round(p['lat'],6),round(p['lon'],6),round(H),an,(t.get('name:en')or t.get('name')or'')[:60]])
rv=[[r['n'],r['la'],r['lo'],r['c'],r['p'],r['w']]for r in json.load(open(f'{D}/rivers.json'))]   # from rivers.py
mo=[]
for e in rd('more'):
    t=e.get('tags',{});p=e if 'lat'in e else e.get('center')or(e.get('bounds')and{'lat':(e['bounds']['minlat']+e['bounds']['maxlat'])/2,'lon':(e['bounds']['minlon']+e['bounds']['maxlon'])/2})
    if not p or t.get('indoor')=='yes'or'level'in t:continue
    k=dict(carousel=0,swing_carousel=1,drop_tower=2)[t['attraction']];H=num(t.get('height'));mo.append([k,round(p['lat'],6),round(p['lon'],6),round(H if 5<H<140 else[0,14,38][k])])
B=b''.join(b.tobytes()for b in blob);J=json.dumps(dict(c=out,w=wh,m=mo,r=rv),ensure_ascii=False,separators=(',',':')).encode();open(OUT,'wb').write(gzip.compress(struct.pack('<I',len(J))+J+B,9,mtime=0))
import os;print(len(out),'kept',len(wh),'wheels',len(mo),'small rides',os.path.getsize(OUT)//1024,'KB');hh=[(round(Z[A0[q]:A0[q+1]].max()/max(c['H'],9),2),round(c['H']),c['name'])for q,c in enumerate(C)if not c['al']];print('taller than planned x1.25:',sum(h[0]>1.25 for h in hh),sorted(hh,key=lambda h:-h[0])[:14])
import cv2
def pic(name):
    c=max((c for c in C if name in c['name'].lower()and'z'in c),key=lambda c:c['L'],default=None)
    if c is None:print('no',name);return np.zeros((300,1000,3),'u1')
    X,z=c['X'],c['z'];I=np.full((300,1000,3),255,'u1');s=np.arange(len(z))/len(z)*980+10;k=260/max(z.max(),10);cv2.polylines(I,[np.c_[s,285-z*k].astype(np.int32)],False,(180,60,20),2,16);cv2.putText(I,'%s  %dm long, top %dm'%(c['name'].encode('ascii','ignore').decode(),c['L'],z.max()),(300,24),0,.6,(0,0,0),1,16);return I
print(sum(bool(c['name'])for c in C),'have names; top 12:',[(c['name'],round(c['L']),round(c['z'].max()))for c in sorted((c for c in C if c['name']and'z'in c),key=lambda c:-c['z'].max())[:12]])
cv2.imwrite('../shots/hills.png',np.vstack([pic(n)for n in('millennium','steel vengeance','silver star','cyclone')]))
