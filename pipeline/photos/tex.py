# photos + camera spots + shape -> a textured model. tex.py DIR OUT FACES CM_PER_TEXEL ATLAS
import sys,time,json,numpy as np,cv2,fast_simplification as fs,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components as cc
from scipy.sparse.linalg import cg
from cam import Cams
R,OUT,NF,CM,AT=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]);t0=time.time();say=lambda *a:print(f'{time.time()-t0:5.1f}s',*a,flush=True)
c=Cams(R);m=np.load(R+'/mesh.npz');V0,F0=m['V'],m['F'];S=float(c.S)
def comps(F,n):
    g=sp.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n));return cc(g,False)[1]
l=comps(F0,len(V0));n=np.bincount(l[F0[:,0]]);F0=F0[n[l[F0[:,0]]]>len(F0)*.0008]
V,F=fs.simplify(V0,F0,target_count=NF,agg=4);V=V.astype('f8');F=F.astype(int)
l=comps(F,len(V));n=np.bincount(l[F[:,0]]);F=F[n[l[F[:,0]]]>40];u,F=np.unique(F,return_inverse=True);F=F.reshape(-1,3);V=V[u];say('shape',len(V),len(F))
P=V[F];N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1)/2;N/=np.maximum(2*A,1e-12)[:,None];M=P.mean(1);nf=len(F)
SC=np.zeros((nf,c.n),'f4');VI=[None]*c.n;CO=np.full((nf,c.n,3),np.nan,'f4');W=1000;sc=W/c.w0;H=int(c.h0*sc)
lin=lambda x:np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
from concurrent.futures import ThreadPoolExecutor as TP
IM=list(TP(6).map(lambda i:lin(cv2.GaussianBlur(c.img(i,W),(0,0),1.2).astype('f4')/255),range(c.n)));say('photos')
def look(i):
    x,y,z=c.proj(i,V0,sc);h,w=IM[i].shape[:2];ok=(z>0)&(x>=0)&(x<w)&(y>=0)&(y<h);D=np.full((h,w),1e6,'f4');np.minimum.at(D,(y[ok].astype(int),x[ok].astype(int)),z[ok].astype('f4'));D=cv2.erode(D,np.ones((3,3)))
    vis=np.zeros(len(V),bool);x,y,z=c.proj(i,V,sc);ok=(z>0)&(x>=8)&(x<w-8)&(y>=8)&(y<h-8);xi,yi=x[ok].astype(int),y[ok].astype(int);vis[ok]=z[ok]<D[yi,xi]+.22/S;VI[i]=np.c_[x,y]
    d=c.C[i]-M;r=np.linalg.norm(d,axis=1);cs=(N*d).sum(1)/r;f=vis[F].all(1)&(cs>.17)
    SC[f,i]=(cs[f]**1.0)/r[f]**1.3;q=VI[i][F[f]].mean(1).astype(int);CO[f,i]=IM[i][q[:,1],q[:,0]]
list(TP(4).map(look,range(c.n)));say('seen by',np.bincount(np.minimum((SC>0).sum(1),6)))
# every photo gets its own brightness factor, so that photos of the same wall agree
LG=np.log(np.maximum(CO.mean(2),.004))[::7];gn=np.zeros(c.n)
for _ in range(12):
    mu=np.nanmedian(LG-gn[None],1);st_=np.nan_to_num(np.nanmedian(LG-mu[:,None],0));gn=gn*.3+.7*st_;gn-=np.median(gn)
gn=np.clip(gn,-.9,.9);say('photo brightness spread',gn.min().round(2),gn.max().round(2))
for i in range(c.n):IM[i]=IM[i]*np.float32(np.exp(-gn[i]))
CO*=np.exp(-gn)[None,:,None].astype('f4')
med=np.nanmedian(CO,1);dev=np.linalg.norm(CO-med[:,None],axis=2)   # a photo that disagrees with the others shows something else
per=[np.nanmedian(dev[:,i]) for i in range(c.n)];bad=[i for i in range(c.n) if per[i]>3*np.nanmedian(per)];say('photo mismatch median',np.nanmedian(per).round(4),'worst',np.nanmax(per).round(4),'dropped',[str(c.files[i]) for i in bad]);SC[:,bad]=0
many=(SC>0).sum(1)>=4;SC[many[:,None]&(dev>.16)]*=.15
SC/=np.maximum(SC.max(1,keepdims=True),1e-12)
E=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[2,0]]],1);fi=np.tile(np.arange(nf),3);k=E[:,0]*len(V)+E[:,1];o=np.argsort(k,kind='stable');k,fi=k[o],fi[o];s=np.nonzero(k[1:]==k[:-1])[0];a,b=fi[s],fi[s+1]
Ad=sp.csr_matrix((np.ones(2*len(a),'f4'),(np.r_[a,b],np.r_[b,a])),(nf,nf));L=np.where(SC.max(1)>0,SC.argmax(1),-1);rng=np.random.default_rng(0)
for it in range(60):
    O=np.zeros((nf,c.n),'f4');g=L>=0;O[np.nonzero(g)[0],L[g]]=1;T=np.where(SC>0,SC+(.05+.02*it)*(Ad@O),-1);n=np.where(T.max(1)>0,T.argmax(1),-1);u=rng.random(nf)<.6;L=np.where(u,n,L)
same=L[a]==L[b];pa=cc(sp.coo_matrix((np.ones(same.sum()),(a[same],b[same])),(nf,nf)),False)[1];np_=pa.max()+1;say('pieces',np_,'unseen faces',(L<0).sum())
# ---- even out colours: one factor per (corner, photo), joined across seams
key=F*(c.n+1)+(L+1)[:,None];uk,inv=np.unique(key.ravel(),return_inverse=True);I=inv.reshape(-1,3);vv,ll=uk//(c.n+1),uk%(c.n+1)-1;K=len(uk)
col=np.full((K,3),np.nan);g=ll>=0
for i in range(c.n):
    q=ll==i
    if q.any():p=VI[i][vv[q]].astype('f4');col[q]=cv2.remap(cv2.GaussianBlur(IM[i],(0,0),2.5),p[:,0],p[:,1],cv2.INTER_LINEAR).reshape(-1,3)
col=np.log(np.maximum(col,.004));o=np.argsort(vv,kind='stable');s=np.nonzero(vv[o][1:]==vv[o][:-1])[0];p,q=o[s],o[s+1];ok=g[p]&g[q];p,q=p[ok],q[ok]
e=np.unique(np.sort(np.r_[I[:,:2],I[:,1:],I[:,[2,0]]],1),axis=0);ne=len(e);D=sp.coo_matrix((np.r_[np.ones(len(p)),-np.ones(len(p)),np.full(ne,3.),np.full(ne,-3.),np.full(K,.08)],(np.r_[np.arange(len(p)),np.arange(len(p)),len(p)+np.arange(ne),len(p)+np.arange(ne),len(p)+ne+np.arange(K)],np.r_[p,q,e[:,0],e[:,1],np.arange(K)])),(len(p)+ne+K,K)).tocsr()
G=np.zeros((K,3))
for ch in range(3):
    r=np.zeros(D.shape[0]);r[:len(p)]=np.clip(col[q,ch]-col[p,ch],-1,1);G[:,ch]=cg(D.T@D+sp.eye(K)*1e-6,D.T@r,rtol=1e-4,maxiter=1500)[0]
say('seam step before',np.abs(col[p]-col[q]).mean().round(3),'after',np.abs(col[p]+G[p]-col[q]-G[q]).mean().round(3));g0=G.mean(1,keepdims=True);G=np.clip(np.exp(g0+(G-g0)*.35)*np.exp(-np.where(ll>=0,gn[np.maximum(ll,0)],0))[:,None],.3,2.5)   # mostly brightness: colour drift looks pink or green
# unseen corners: colour spreads in from the neighbours
un=~g;Cn=np.exp(np.nan_to_num(col)+np.where(ll>=0,gn[np.maximum(ll,0)],0)[:,None])*G;Vc=np.zeros((len(V),3));Vw=np.zeros(len(V));np.add.at(Vc,vv[g],Cn[g]);np.add.at(Vw,vv[g],1);Va=sp.coo_matrix((np.ones(nf*6),(np.r_[F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]],np.r_[F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]])),(len(V),)*2).tocsr()
kn=Vw>0;Vc[kn]/=Vw[kn,None]
for _ in range(200):
    if kn.all():break
    w=Va@kn.astype(float);n=(~kn)&(w>0)
    if not n.any():break
    Vc[n]=(Va@(Vc*kn[:,None]))[n]/w[n,None];kn=kn|n
G[un]=np.clip(Vc[vv[un]],0,2.2)
# ---- cut the pieces out of the photos and pack them
uv=np.zeros((K,2));rects=[];ordr=np.argsort(pa,kind='stable');st=np.r_[0,np.nonzero(np.diff(pa[ordr]))[0]+1,nf]
# corners must belong to one piece only
key=I*1+0;u2,I2=np.unique(I.ravel().astype(np.int64)*np_+np.repeat(pa,3),return_inverse=True);I2=I2.reshape(-1,3);src=u2//np_;pc=u2%np_;L2=ll[src];X2=V[vv[src]];G2=G[src];pl=np.zeros(np_,int);pl[pa]=L
full=np.zeros((len(u2),2))
for i in range(c.n):
    q=L2==i
    if q.any():x,y,z=c.proj(i,X2[q]);full[q]=np.c_[x,y]
gw=np.zeros(np_);gp=np.zeros(np_);t=full[I2];ar=np.abs(np.cross(np.c_[t[:,1]-t[:,0],np.zeros(nf)],np.c_[t[:,2]-t[:,0],np.zeros(nf)])[:,2])/2;np.add.at(gw,pa,A*S*S);np.add.at(gp,pa,ar)
lo=np.full((np_,2),1e9);hi=np.full((np_,2),-1e9);np.minimum.at(lo,pc,full);np.maximum.at(hi,pc,full)
sk=np.minimum(1,np.sqrt(np.maximum(gw,1e-9)/np.maximum(gp,1e-9))/(CM/100));sk[pl<0]=0
def pack(f):
    wh=np.where(pl[:,None]<0,0,np.ceil((hi-lo)*(sk*f)[:,None])+5).astype(int);wh=np.minimum(wh,AT);pos=np.zeros((np_,2),int);sky=np.zeros(AT,int);sky[:8]=8
    for r in np.argsort(-wh[:,1]):
        w,h=wh[r]
        if w==0:continue
        w=min(w,AT)
        from scipy.ndimage import maximum_filter1d
        top=maximum_filter1d(sky,w,origin=-(w//2) if w%2 else -(w//2)+0)[:AT-w+1] if w>1 else sky;x=int(top.argmin());y=int(sky[x:x+w].max())
        if y+h>AT:return None
        pos[r]=x,y;sky[x:x+w]=y+h
    return wh,pos,sky.max()
f=1.
while(r:=pack(f)) is None:f*=.93
wh,pos,top=r;say('atlas zoom',round(f,3),'cm per dot',round(CM/f,2),'height used',top)
atlas=np.full((AT,AT,3),128,'uint8');atlas[:8,:8]=255
for i in range(c.n):
    rs=np.nonzero(pl==i)[0]
    if not len(rs):continue
    im=c.img(i,c.w0);pyr=[im]
    for r in rs:
        k=sk[r]*f;w,h=wh[r];MM=np.float32([[1/k,0,lo[r,0]-2/k],[0,1/k,lo[r,1]-2/k]]);lv=max(0,int(np.floor(np.log2(1/k))))
        while len(pyr)<=lv:pyr.append(cv2.resize(pyr[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        MM=MM/2**lv;atlas[pos[r,1]:pos[r,1]+h,pos[r,0]:pos[r,0]+w]=cv2.warpAffine(pyr[lv],MM,(int(w),int(h)),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
UV=np.where((pl[pc]<0)[:,None],4,(full-lo[pc])*(sk[pc]*f)[:,None]+2+pos[pc]+.5*0)/AT;say('painted')
XE=S*X2@c.Z.T+c.T   # metres: east, north, up
np.savez(OUT+'.npz',X=XE,UV=UV,G=G2,F=I2,o=c.o);cv2.imwrite(OUT+'.png',atlas);cv2.imwrite(OUT+'_s.jpg',cv2.resize(atlas,(1024,1024),interpolation=cv2.INTER_AREA));say('done',len(XE),'corners',XE.min(0).round(1),XE.max(0).round(1),'origin',c.o)
