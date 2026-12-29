# find turn, size and place of a model on the map: its raised parts against the building outlines
import sys,json,numpy as np,cv2;sys.path.insert(0,'dr');from rd import *
n,s0,s1,step=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
X,U,F,P,im,J=read('dr/in/%s.glb'%n)
if n=='tilbury':k=P==3;F=F[k];P=P[k]
import os
RR=json.load(open('dr/o/%s.R.json'%n))if os.path.exists('dr/o/%s.R.json'%n)else None
if RR:X=X@np.array(RR).T
p,c=samples(X,U,F,P,im,1200000);k=(p>=np.percentile(p,.3,0)-1e-6).all(1)&(p<=np.percentile(p,99.7,0)+(0,0,1e9)).all(1);p,c=p[k],c[k].astype(float)
sm=(s0+s1)/2;mid=(p.min(0)+p.max(0))[:2]/2
if len(sys.argv)>7:
    if sys.argv[7]=='tower':   # turn around the tallest thin thing
        i_=((p[:,:2]-p[:,:2].min(0))/1).astype(int);w_=i_.max(0)+1;t_=np.full(w_[0]*w_[1],-1e9);np.maximum.at(t_,i_[:,0]*w_[1]+i_[:,1],p[:,2]);t_=t_.reshape(w_);u_=t_.copy();u_[t_<-1e8]=np.median(t_);u_=u_.astype('f4');e_=u_-cv2.morphologyEx(u_,cv2.MORPH_OPEN,np.ones((13,13)));e_[:12]=e_[-12:]=0;e_[:,:12]=e_[:,-12:]=0;y_,x_=np.unravel_index(cv2.GaussianBlur(e_,(0,0),1.5).argmax(),e_.shape);mid=np.array([y_+.5,x_+.5])+p[:,:2].min(0);print('tower at',mid.round(1),'height',e_.max().round(1),flush=True)
if len(sys.argv)>7 and sys.argv[7].startswith('at'):mid=np.array([float(v)for v in sys.argv[7][2:].split(',')])
q=(p-[*mid,0])*sm   # metres, roughly
G=1.;W=int(abs(q[:,:2]).max()*2/G)+9;ij=((q[:,:2]/G)+W/2).astype(int).clip(0,W-1);top=np.full(W*W,-1e9);id_=ij[:,1]*W+ij[:,0];o=np.argsort(q[:,2]);top[id_[o]]=q[o,2];col=np.zeros((W*W,3));col[id_[o]]=c[o]
have=top>-1e8;t=top.reshape(W,W).copy();hv=cv2.morphologyEx(have.reshape(W,W).astype('u1'),cv2.MORPH_CLOSE,np.ones((5,5)));t[t<-1e8]=np.nan;t=np.where(np.isnan(t),np.nanmedian(t),t).astype('f4');t=cv2.medianBlur(t,3)
R=int(float(sys.argv[5])if len(sys.argv)>5 else 41)|1;g=cv2.GaussianBlur(cv2.morphologyEx(t,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(R,R))),(0,0),4);h=t-g;C=col.reshape(W,W,3);green=C[...,1]>C[...,2]*1.06
m=((h>2.5)&(hv>0)&~green).astype('u1')
if n=='hore':m=(C[...,1]<1.12*C[...,0]).astype('u1')&hv;g_=W//5;m[:g_]=m[-g_:]=0;m[:,:g_]=m[:,-g_:]=0
if n=='tilbury':yy,xx=np.mgrid[:W,:W]-W/2;m=(m>0)&(h>3)&(((abs(xx+4)<60)&(yy>40))|((abs(xx-58)<14)&(abs(yy-7)<38)));m=m.astype('u1')
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));cv2.imwrite('shots/m_%s.png'%n,m[::-1]*255)
d=json.load(open('dr/o/%s.osm.json'%n));S=np.array(d['L']);N=1024;f=lambda x,y:(x/G+N/2,y/G+N/2)
O=np.zeros((N,N),'u1')
i=0
while i<len(S):   # walls come in rings
    r=[S[i,:2]];j=i
    while j+1<len(S)and np.allclose(S[j,2:4],S[j+1,:2],atol=.06):j+=1;r.append(S[j,:2])
    cv2.fillPoly(O,[np.int32([f(*a)for a in r])],1);i=j+1
H_=[float(v)for v in sys.argv[6].split(',')]if len(sys.argv)>6 else None   # hint: x,y,reach,turn,+-turn
def run(rots,scs,D=1):
    N=1024//D;m_=cv2.resize(m.astype('f4'),None,fx=1/D,fy=1/D,interpolation=3);h_=cv2.resize(hv.astype('f4'),None,fx=1/D,fy=1/D,interpolation=3);W=len(m_);OF=np.fft.rfft2(cv2.resize(O.astype('f4'),(N,N),interpolation=3));B=[]
    for s in scs:
        for a in rots:
            M=cv2.getRotationMatrix2D((W/2,W/2),a,s/sm);M[:,2]+=N/2-W/2;mm=cv2.warpAffine(m_,M,(N,N));vv=cv2.warpAffine(h_,M,(N,N))
            K1=np.conj(np.fft.rfft2(mm));K2=np.conj(np.fft.rfft2(vv));it=np.fft.irfft2(OF*K1);un=mm.sum()+np.fft.irfft2(OF*K2)-it;q=it/np.maximum(un,mm.sum()*.5);
            if H_:
                g_=(np.arange(N)+N//2)%N-N//2;q=np.where((abs(g_*D-H_[0])[None]<=H_[2])&(abs(g_*D-H_[1])[:,None]<=H_[2]),q,-1)
            y,x=np.unravel_index(q.argmax(),q.shape);B.append((q[y,x],s,a,((x+N//2)%N-N//2)*D,((y+N//2)%N-N//2)*D))
    return sorted(B,reverse=True)
A=run(np.arange(H_[3]-H_[4],H_[3]+H_[4]+.1,2)if H_ else np.arange(0,360,4),np.arange(s0,s1+1e-9,step),4);b=A[0];alt=next((x for x in A if abs((x[2]-b[2]+180)%360-180)>15),None);b=run(b[2]+np.arange(-4,4.1,1),b[1]*np.linspace(.94,1.06,7),2)[0];b=run(b[2]+np.arange(-1,1.1,.5),b[1]*np.linspace(.985,1.015,5))[0]
print(n,'score %.3f size x%.4f turn %.1f at %d,%d'%b,'| next best',[round(float(v),3)for v in alt]if alt else'',flush=True)
M=cv2.getRotationMatrix2D((W/2,W/2),b[2],b[1]/sm);M[:,2]+=N/2-W/2;M[0,2]+=b[3];M[1,2]+=b[4];A=cv2.warpAffine(C.astype('u1'),M,(N,N));e=O-cv2.erode(O,np.ones((3,3)));A[e>0]=(0,255,255)
cx,cy=int(N/2+b[3]),int(N/2+b[4]);w=int(W*b[1]/sm*.62)+20;cv2.imwrite('shots/r_%s.png'%n,cv2.resize(A[max(0,cy-w):cy+w,max(0,cx-w):cx+w][::-1],(700,700),interpolation=1))
json.dump(dict(s=b[1],a=b[2],x=b[3]*G,y=b[4]*G,mid=mid.tolist(),la=d['la'],lo=d['lo'],**({'R':RR}if RR else{})),open('dr/o/%s.fit.json'%n,'w'))
