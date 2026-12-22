# how far the aerial photo leans per metre of height: photo edges against measured building outlines. leanfit.py <area folder> i_j ...   (colour made with lean 0,0)
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd
A=[]
for t in sys.argv[2:]:
    p=f'{sys.argv[1]}/tiles/{t}/sf/'; m=np.load(p+'m.npz'); g=np.load(p+'g.npz'); N=2048; a=np.asarray(Image.open(p+'color.png').convert('L')).astype('f4'); s=460/N
    c=(np.arange(N)+.5)*s-230; j=((c+250)/.25).astype(int); B=m['bld']; b=B[np.ix_(j,j)]; h=np.where(B,m['d']-g['dtm'],0)[np.ix_(j,j)]
    gm=nd.gaussian_gradient_magnitude(a,1.5); gm=np.minimum(gm,np.percentile(gm,98)); l,n=nd.label(b); out=[]
    for k,sl in enumerate(nd.find_objects(l),1):
        q=l[sl]==k
        if q.sum()*s*s<250: continue
        H=np.median(h[sl][q]); y0,x0=sl[0].start-45,sl[1].start-45; y1,x1=sl[0].stop+45,sl[1].stop+45
        if H<5 or min(y0,x0)<0 or max(y1,x1)>N: continue
        e=np.pad(q,5); e=e&~nd.binary_erosion(e,iterations=2); yy,xx=np.nonzero(e); yy+=sl[0].start-5; xx+=sl[1].start-5
        R=range(-36,37); S=nd.gaussian_filter(np.array([[gm[yy+dy,xx+dx].mean() for dx in R] for dy in R]),1); w=np.unravel_index(S.argmax(),S.shape); out.append((round(float(H),1),round((w[1]-36)*s,1),round(-(w[0]-36)*s,1),round(float((S.max()-S.mean())/S.std()),1)))
    o=[v for v in out if v[3]>3]; A+=o; print(t,len(out),o[:12])
if A: A=np.array(A); print('lean per metre x,y',np.median(A[:,1]/A[:,0]).round(3),np.median(A[:,2]/A[:,0]).round(3),'offset m',np.median(A[:,1]),np.median(A[:,2]),'from',len(A))
