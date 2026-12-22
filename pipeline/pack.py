# pack meshes for the web viewer + GLB. optional sf/color.png (aligned to city grid) replaces lidar intensity
import numpy as np, json, os, trimesh
from scipy import ndimage as nd
from PIL import Image
g=np.load('sf/g.npz'); m=np.load('sf/m.npz'); dsm,dtm=g['dsm'],g['dtm']; H,R=float(g['H']),float(g['R']); N=len(dsm)
z0=19.303; HC=230.; os.makedirs('site',exist_ok=True)   # shared zero level
solid=np.where(m['bld'],dsm,dtm); b1,b2=nd.gaussian_filter(solid,10),nd.gaussian_filter(solid,40)
def ao(v):
    i=((H-v[:,1])/R).astype(int).clip(0,N-1); j=((v[:,0]+H)/R).astype(int).clip(0,N-1); z=v[:,2]
    d=np.maximum(b1[i,j]-z,0)/9+np.maximum(b2[i,j]-z,0)/26
    return (255*np.clip(1/(1+d),.25,1)).astype('u1')
dz=nd.gaussian_filter(solid,7); gy,gx=np.gradient(dz); gx,gy=-gx,gy; L=np.hypot(gx,gy)+1e-6
def nrm(v):
    i=((H-v[:,1])/R).astype(int).clip(0,N-1); j=((v[:,0]+H)/R).astype(int).clip(0,N-1); return np.round(np.c_[gx[i,j]/L[i,j],gy[i,j]/L[i,j]]*32000).astype('<i2')
q=lambda a:np.round(a*128).clip(-32768,32767).astype('<i2')   # 1/128 m
out={};blob=b''
def add(n,a):
    global blob
    blob+=b'\0'*(-len(blob)%4); out[n]=[len(blob),a.size,a.dtype.str]; blob+=a.tobytes()
B=np.load('sf/b.npz')
for k,v,f in(('b',B['rv'],B['rf']),('t',m['tv'],m['tf'])):
    v=v.copy(); a=ao(v); v[:,2]-=z0; k=='b' and add('bn',nrm(B['rv'])); add(k+'v',np.c_[q(v),(a.astype('<i2')*128)].astype('<i2')); add(k+'i',f.astype('<u4').ravel())
W=B['W']; n=len(W); o=np.zeros((n,4,8),'<i2')     # x y z | ao | u, wall length, height above street, wall height (cm)
for c,(ix,iz,iu) in enumerate(((0,2,8),(4,6,9),(4,7,9),(0,3,8))):
    v=np.c_[W[:,ix],W[:,ix+1],W[:,iz]]; a=ao(v); gr=W[:,11]; v[:,2]-=z0; o[:,c,:3]=q(v); o[:,c,3]=a.astype('i2')*128; top=np.maximum(W[:,3],W[:,7])
    o[:,c,4]=np.clip(W[:,iu]*100,0,32767); o[:,c,5]=np.clip(W[:,10]*100,0,32767); o[:,c,6]=np.clip((v[:,2]+z0-gr)*100,-32767,32767); o[:,c,7]=np.clip((top-gr)*100,0,32767)
add('w',o.ravel())
T=m['trees']; C=m['C'].copy(); rng=np.random.default_rng(3); seg=[]
for t,(x,y,gz,top,base,r) in enumerate(T):
    c=C[C[:,4]==t]; ht=base+(top-base)*.55; rad=np.clip(top*.016,.05,.5); seg.append([x,y,gz-.2,x,y,gz+ht,rad])
    if top>4:
        for p in c[rng.choice(len(c),min(len(c),int(4+top/2)),replace=False)]:
            s=rng.uniform(.75,1)*base+.25*rng.random()*(ht-base); seg.append([x,y,gz+min(s,ht),*p[:3],rad*.4])
seg=np.array(seg); seg[:,[2,5]]-=z0; add('s',seg.astype('<f4'))
hr=((C[:,2]-T[C[:,4].astype(int),2])/T[C[:,4].astype(int),3]).clip(0,1); tint=rng.random(len(T))[C[:,4].astype(int)]
C=C[(o:=rng.permutation(len(C)))]; hr,tint=hr[o],tint[o]; C[:,2]-=z0
add('c',np.c_[q(C[:,:3]),(np.round(C[:,3]*100)+256*np.round(hr*100)).astype('<i2')].astype('<i2')); add('ct',(tint*255).astype('u1'))
# street view: 2 m grid of ground height (cm) and distance to the nearest building (1/4 m)
o=int((H-HC)/R)+4; tk=np.ones((N,N),bool); tk[((H-T[:,1])/R).astype(int).clip(0,N-1),((T[:,0]+H)/R).astype(int).clip(0,N-1)]=False
cl=nd.distance_transform_edt(~m['bld'])*R; tr=nd.distance_transform_edt(tk)*R<1.8; g2=lambda a:a[o:o+230*8:8,o:o+230*8:8]
add('gh',np.round((g2(dtm)-z0)*100).astype('<i2').ravel()); water=g2(g['water']) if 'water' in g else False      # street view does not walk on water
add('cl',(np.where(water,0,g2(cl))*4).clip(0,255).astype('u1').ravel())
a=np.asarray(Image.open('sf/color.png').convert('RGB').resize((230,230),4)).astype('f4'); r_,g_,b_=a[...,0],a[...,1],a[...,2]
dry=~nd.binary_dilation(water,iterations=9)&(np.hypot(*np.gradient(g2(dtm),2))<.3) if np.any(water) or 'water' in g else True      # beaches, rocks and cliffs are not streets
add('rd',(255*(1-nd.uniform_filter(((b_<.66*np.maximum(r_,g_))&(g_>.7*r_)|g2(g['veg'])).astype('f4'),3))*~g2(tr)*dry).astype('u1').ravel())     # paved, not planted
open('site/city.bin','wb').write(blob)
json.dump(dict(parts=out,H=HC,rot=-float(g['ang']),z0=z0,enc=1,cols=dict(bv=4,bn=2,bi=1,tv=4,ti=1,w=8,c=4,gh=1),trees=len(T),leaves=len(C),btri=len(B['rf'])+2*n),open('site/city.json','w'))
if os.path.exists('sf/color.png'): im=Image.open('sf/color.png').convert('RGB')
else:
    I=g['I']; I=nd.median_filter(I,3); I=(I/np.percentile(I,97)).clip(0,1)**.7; im=Image.fromarray((np.dstack([I*.95+.04,I*.94+.04,I*.9+.05])*255).clip(0,255).astype('u1'))
im.save('site/city.jpg',quality=88); print(len(blob)/1e6,'MB',{k:v[1] for k,v in out.items()},im.size,'z0',z0)
# delta per column, then group equal bytes together: same data, much smaller once compressed
COL=dict(bv=4,bn=2,bi=1,tv=4,ti=1,w=8,c=4,gh=1); enc=bytearray(blob)
for k,s in COL.items():
    o,n,t=out[k]; a=np.frombuffer(blob,t,n,o).reshape(-1,s); u=a.astype('<u4' if t=='<u4' else '<u2'); d=np.diff(u,axis=0,prepend=u[:1]*0); w_=d.dtype.itemsize; B8=8*w_
    d=((d<<1)^(np.zeros_like(d)-(d>>(B8-1)))).astype(d.dtype)
    enc[o:o+n*w_]=d.T.copy().view('u1').reshape(-1,w_).T.tobytes()
import base64; open('site/city-data.json','w').write('["'+base64.b64encode(__import__('gzip').compress(bytes(enc),9)).decode()+'"]')   # text copy: public pages do not serve .bin
