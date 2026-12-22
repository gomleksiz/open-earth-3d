# true-ortho colour for one tile (run inside tiles/<i>_<j>): sharpened aerial photo, roof lean corrected by measured height
import sys,os; sys.path.insert(0,'../../code'); from area import D as AR; import numpy as np; from PIL import Image; from scipy import ndimage as nd; from pyproj import Transformer
Image.MAX_IMAGE_PIXELS=None; ti,tj=map(int,os.path.basename(os.getcwd()).split('_')); M=3072 if ti==tj==0 else 2048
m=np.load('sf/m.npz'); G=np.load('sf/g.npz'); H=float(G['H']); N=len(m['d']); kx,ky=AR['lean']; t=np.radians(-9.)
sys.path.insert(0,'../../code'); from srblocks import lift,LEFT0 as left,TOP0 as top; Q=1824      # sharpened blocks of 1824 px, 0.15 m
h=nd.maximum_filter(np.where(m['bld'],m['d']-G['dtm'],0).astype('f4'),3)
if AR.get('leansea'): h=h+np.maximum(nd.gaussian_filter(G['dtm'],2),0)      # the photo was flattened as if this were sea: ground leans too
c=(np.arange(M)+.5)*(460/M)-230; X,Y=np.meshgrid(c,-c); j=((X+H)/.25).astype(int).clip(0,N-1); i=((H-Y)/.25).astype(int).clip(0,N-1); hh=h[i,j]; X=X+460*ti+kx*hh; Y=Y+460*tj+ky*hh
e=X*np.cos(t)+Y*np.sin(t); q=-X*np.sin(t)+Y*np.cos(t); from area import en2utm; u,v=en2utm(e,q); u=(u-left)/.15-.5; v=(top-v)/.15-.5
def block(y,x):     # a block that is not sharpened yet is simply enlarged
    f=f'../../sf/b/{y}_{x}.png'
    if os.path.exists(f): return np.asarray(Image.open(f))
    print('unsharpened',y,x); from srcity import g; from srblocks import O,B; c=Image.open('../../sf/n_big.png').crop((O+x*B,O+y*B,O+x*B+B,O+y*B+B)); return np.asarray(Image.fromarray(g(np.asarray(c))).resize((Q,Q),Image.BICUBIC))
a,b,l,r=int(v.min())-2,int(v.max())+3,int(u.min())-2,int(u.max())+3; W=np.zeros((b-a,r-l,3),'u1')
for y in range(a//Q,(b-1)//Q+1):
    for x in range(l//Q,(r-1)//Q+1):
        p=block(y,x); y0,y1,x0,x1=max(a,y*Q),min(b,y*Q+Q),max(l,x*Q),min(r,x*Q+Q); W[y0-a:y1-a,x0-l:x1-l]=p[y0-y*Q:y1-y*Q,x0-x*Q:x1-x*Q]
v-=a; u-=l
o=np.stack([nd.map_coordinates(W[...,k],[v,u],order=1,mode='nearest') for k in range(3)],2); o=lift(o)
if 'water' in G and G['water'].any():      # city light is dimmer than the plain photo around it: brighten the sea so the two meet
    w=nd.gaussian_filter(G['water'].astype('f4'),4)[i,j][...,None]
    if AR.get('leansea'): p=o[(w[...,0]>.99)]; p=np.median(p[::97],0); d=np.clip((abs(o-p).max(2,keepdims=True)-14)/14,0,1)*w; o=o*(1-d)+p*d      # leaned land pictured on open water
    l=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4); L=l(o/255.)*(1+w*np.array([.185,.332,.366])); o=(np.where(L<.0031308,L*12.92,1.055*np.maximum(L,1e-9)**(1/2.4)-.055)*255).clip(0,255).round().astype('u1')
Image.fromarray(o).save('sf/color.png'); print('colour',o.shape)
