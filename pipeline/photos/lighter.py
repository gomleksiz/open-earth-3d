# bake.py NAME FACES ATLAS [crop m] : place a model from its fit, make it lighter, lay out new picture pieces and paint them from the original
import sys,json,time,numpy as np,cv2,scipy.sparse as sp,fast_simplification as fs;sys.path.insert(0,'dr')
from scipy.spatial import cKDTree;from scipy.sparse.csgraph import connected_components as cc;from scipy.ndimage import maximum_filter1d
from rd import read,samples
n,T,AT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);t0=time.time();say=lambda*a:print('%5.1fs'%(time.time()-t0),n,*a,flush=True)
NS=3500000
if n=='baja':   # made here from photos: many big pages
    q=np.load('dr/in/baja.npz');X,U,F,P=(q[k]for k in'XUFP');NS=11000000;im=[cv2.resize(cv2.imread('bj/fu/tex_material_%02d_map_Kd.jpg'%i),(2048,2048),interpolation=3)for i in range(P.max()+1)]
else:X,U,F,P,im,J=read('dr/in/%s.glb'%n)
f=json.load(open('dr/o/%s.fit.json'%n))
if n=='tilbury':k=P==3;F,P=F[k],P[k]
if n=='kokura':   # the model stands in a box: take off its sides and its bottom
    q=X[F];lo_,hi_=X[np.unique(F)].min(0),X[np.unique(F)].max(0);e_=.02*(hi_-lo_);side=np.zeros(len(F),bool)
    for ax_ in(0,1):side|=(q[...,ax_]<lo_[ax_]+e_[ax_]).all(1)|(q[...,ax_]>hi_[ax_]-e_[ax_]).all(1)
    side|=(q[...,2]<lo_[2]+.01*(hi_[2]-lo_[2])).all(1);nz_=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);nz_=nz_[:,2]/np.maximum(np.linalg.norm(nz_,axis=1),1e-12);print('box faces',side.sum(),'of',len(F),lo_,hi_);F,P=F[~side],P[~side]
if 'R'in f:X=X@np.array(f['R']).T
a=np.radians(f['a']);c,s=np.cos(a),np.sin(a);X=(X-[*f['mid'],0])*f['s'];X=np.c_[c*X[:,0]+s*X[:,1]+f['x'],-s*X[:,0]+c*X[:,1]+f['y'],X[:,2]]
if len(sys.argv)>4:R=float(sys.argv[4]);q=X[F].mean(1);k=np.hypot(q[:,0]-f.get('cx',f['x']),q[:,1]-f.get('cy',f['y']))<R;F,P=F[k],P[k]
u,F=np.unique(F,return_inverse=True);F=F.reshape(-1,3);X,U=X[u],U[u];X[:,2]-=np.median(X[:,2]);c0=X.mean(0)
sp_,sc_=samples(X,U,F,P,im,NS)
if n=='baja':k=(np.abs(sc_.astype(int)-[39,127,255]).max(1)>40);say('unpainted',(~k).mean().round(4));sp_,sc_=sp_[k],sc_[k]
im=None;say('faces',len(F),'samples')
_,i,v=np.unique(np.round(X*1000).astype('i8').view([('',np.int64)]*3).ravel(),return_index=True,return_inverse=True);G=v.ravel()[F];V=X[i];G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,2]!=G[:,0])]
V=(V-c0).astype('f4')
for ag in(5,7,9,10):
    if len(G)>T*1.05:V,G=fs.simplify(V,G.astype('i4'),target_count=T,agg=ag);say('agg',ag,len(G))
V=V.astype(float)+c0;G=G.astype(int)
def comps(F,n):return cc(sp.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n)),False)[1]
l=comps(G,len(V));m=np.bincount(l[G[:,0]]);G=G[m[l[G[:,0]]]>30];u,G=np.unique(G,return_inverse=True);G=G.reshape(-1,3);V=V[u];p=V[G];N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);A=np.linalg.norm(N,axis=1);k=A>1e-9;G,N,A=G[k],N[k]/A[k,None],A[k]/2;nf=len(G);say('light',nf)
D=np.array([[0,0,1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,-1]],float);AX=[(0,1),(1,2),(1,2),(0,2),(0,2),(0,1)]
C=N@D.T;C[:,0]+=.12;E=np.sort(np.r_[G[:,:2],G[:,1:],G[:,[2,0]]],1);fi=np.tile(np.arange(nf),3);k=E[:,0]*len(V)+E[:,1];o=np.argsort(k,kind='stable');k,fi=k[o],fi[o];s=np.nonzero(k[1:]==k[:-1])[0];a,b=fi[s],fi[s+1];Ad=sp.csr_matrix((np.ones(2*len(a),'f4'),(np.r_[a,b],np.r_[b,a])),(nf,nf));L=C.argmax(1)
for it in range(30):
    O=np.zeros((nf,6),'f4');O[np.arange(nf),L]=1;Q=np.where(C>.2,C+.35*(Ad@O),-9);q=Q.argmax(1);q=np.where(Q.max(1)>-8,q,L);k=np.random.default_rng(it).random(nf)<.7;L=np.where(k,q,L)
same=L[a]==L[b];pa=cc(sp.coo_matrix((np.ones(same.sum()),(a[same],b[same])),(nf,nf)),False)[1];K=pa.max()+1;say('pieces',K)
u2,I=np.unique(G.ravel()*K+np.repeat(pa,3),return_inverse=True);I=I.reshape(-1,3);src,pc=u2//K,u2%K;pl=np.zeros(K,int);pl[pa]=L;W=V[src];ax=np.array(AX)[pl[pc]];q2=np.c_[W[np.arange(len(W)),ax[:,0]],W[np.arange(len(W)),ax[:,1]]]
lo=np.full((K,2),1e9);hi=-lo;np.minimum.at(lo,pc,q2);np.maximum.at(hi,pc,q2)
def pack(d):
    wh=np.minimum(np.ceil((hi-lo)/d)+3,AT).astype(int);pos=np.zeros((K,2),int);sky=np.zeros(AT,int)
    if (wh[:,0]*wh[:,1]).sum()>AT*AT*.93 or wh.max()>=AT:return None
    for r in np.argsort(-wh[:,1],kind='stable'):
        w,h=wh[r];top=maximum_filter1d(sky,w,origin=-(w//2))[:AT-w+1];x=int(top.argmin());y=int(sky[x:x+w].max())
        if y+h>AT:return None
        pos[r]=x,y;sky[x:x+w]=y+h
    return wh,pos
d=np.sqrt(((hi-lo).prod(1)).sum()/(AT*AT*.8))
while(r:=pack(d))is None:d*=1.05
wh,pos=r;uv=(q2-lo[pc])/d+1.5+pos[pc];say('dot size cm',round(100*d,1))
t=uv[I];pp=W[I];b0=np.floor(t.min(1)-1).astype(int);b1=np.ceil(t.max(1)+1).astype(int);wd=b1-b0;pm=np.zeros((AT*AT,3),'f4');bd=np.full(AT*AT,1e9,'f4');ar=wd.prod(1);o=np.argsort(ar);i=0
while i<nf:   # every dot of every triangle: its place in 3D (dots just outside count too, so edges stay clean)
    j=i+max(1,int(np.searchsorted(np.cumsum(ar[o[i:i+400000]]),6e6)));q=o[i:j];i=j;id_=np.repeat(np.arange(len(q)),ar[q]);st=np.r_[0,np.cumsum(ar[q])[:-1]];k=np.arange(len(id_))-st[id_];w=wd[q,0][id_];x=b0[q,0][id_]+k%w;y=b0[q,1][id_]+k//w
    A3=t[q];e1,e2=A3[:,1]-A3[:,0],A3[:,2]-A3[:,0];dt=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];dt=np.where(abs(dt)<1e-9,1e-9,dt);dx,dy=x+.5-A3[id_,0,0],y+.5-A3[id_,0,1];g1=(dx*e2[id_,1]-dy*e2[id_,0])/dt[id_];g2=(dy*e1[id_,0]-dx*e1[id_,1])/dt[id_];g0=1-g1-g2;out=np.maximum(0,-np.minimum(np.minimum(g0,g1),g2))
    ed=out*np.sqrt(abs(dt[id_]));k=(ed<1.6)&(x>=0)&(y>=0)&(x<AT)&(y<AT);g=np.clip(np.c_[g0,g1,g2][k],0,1);g/=g.sum(1,keepdims=True);P3=(pp[q][id_[k]]*g[...,None]).sum(1);ix=y[k]*AT+x[k];ed=ed[k];r=np.argsort(-ed,kind='stable');ix,ed,P3=ix[r],ed[r],P3[r];kk=ed<=bd[ix];pm[ix[kk]]=P3[kk];np.minimum.at(bd,ix,ed)
has=np.nonzero(bd<1e8)[0];say('dots',len(has));tr=cKDTree(sp_.astype('f4'),balanced_tree=False,compact_nodes=False);img=np.zeros((AT*AT,3),'f4');dd,jj=tr.query(pm[has],k=3,workers=4,eps=.5);w=1/(dd+.01)**2;img[has]=(sc_[jj]*w[...,None]).sum(1)/w.sum(1)[:,None];img=img.reshape(AT,AT,3);ms=(bd<1e8).reshape(AT,AT).astype('f4')
lv=[(img*ms[...,None],ms)]
while lv[-1][1].shape[0]>8:a_,b_=lv[-1];h=a_.shape[0]//2;lv.append((cv2.resize(a_,(h,h),interpolation=3),cv2.resize(b_,(h,h),interpolation=3)))
fl=lv[-1][0]/np.maximum(lv[-1][1],1e-6)[...,None]
for a_,b_ in lv[-2::-1]:up=cv2.resize(fl,a_.shape[1::-1]);fl=np.where(b_[...,None]>0,a_/np.maximum(b_,1e-6)[...,None],up)
cv2.imwrite('dr/f/%s.png'%n,fl.clip(0,255).astype('u1'));np.savez('dr/f/%s.npz'%n,X=W,UV=uv/AT,G=np.ones((len(W),3)),F=I.astype('u4'),o=np.array([f['lo'],f['la']]));say('done',len(W),'corners')
