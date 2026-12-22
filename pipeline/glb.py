import numpy as np, trimesh, sys, json
from PIL import Image
from trimesh.visual.material import PBRMaterial as M
from trimesh.visual import TextureVisuals as TV
# usage, inside tiles/<i>_<j>: glb.py <outdir> [trees]
import os; name=os.path.basename(os.getcwd()); ti,tj=map(int,name.split('_')); out=sys.argv[1]; m=np.load('sf/m.npz'); b=np.load('sf/b.npz'); H=230.; img=Image.open('site/city.jpg'); z0=19.303
t=np.radians(-json.load(open('site/city.json'))['rot']); 
def fin(v):  # city grid -> east/north/up -> glTF (x east, y up, z south)
    a=-t; X,Y=v[:,0]+460*ti,v[:,1]+460*tj; x=X*np.cos(a)-Y*np.sin(a); y=X*np.sin(a)+Y*np.cos(a); return np.c_[x,v[:,2]-z0,-y]
def tx(v,f): return trimesh.Trimesh(fin(v),f,process=False,visual=TV(uv=v[:,:2]/(2*H)+.5,material=M(baseColorTexture=img,roughnessFactor=.95,metallicFactor=0)))
def pl(v,f,c): return trimesh.Trimesh(fin(v),f,process=False,visual=TV(material=M(baseColorFactor=c,roughnessFactor=.95,metallicFactor=0,doubleSided=True)))
W=b['W']; v=np.stack([W[:,[0,1,2]],W[:,[4,5,6]],W[:,[4,5,7]],W[:,[0,1,3]]],1).reshape(-1,3); i=np.arange(len(W))[:,None]*4
s=trimesh.Scene(); s.add_geometry(tx(m['tv'],m['tf']),geom_name='ground'); s.add_geometry(tx(b['rv'],b['rf']),geom_name='roofs'); s.add_geometry(pl(v,np.r_[i+[0,1,2],i+[0,2,3]],[176,166,148,255]),geom_name='walls')
s.export(out+f'/sf_{name}_buildings.glb')
if len(sys.argv)<3: sys.exit()
B=json.load(open('site/city.json')); o,n,_=B['parts']['s']; S=np.fromfile('site/city.bin','<f4',n,offset=o).reshape(-1,7).astype(float); S[:,[2,5]]+=z0
d=S[:,3:6]-S[:,:3]; d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross(d,[.3,.9,.1]); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(d,u); V=[]
for e,r in((0,1),(3,.6)):
    for k in range(5): a=k*2*np.pi/5; V.append(S[:,e:e+3]+(np.cos(a)*u+np.sin(a)*w)*S[:,6:7]*r)
V=np.stack(V,1); F=np.array([[k,(k+1)%5,5+(k+1)%5] for k in range(5)]+[[k,5+(k+1)%5,5+k] for k in range(5)]); F=(F[None]+np.arange(len(S))[:,None,None]*10).reshape(-1,3)
C=m['C']; r=np.random.default_rng(2); n=len(C); L=[]
for k in range(6):
    q=r.normal(size=(n,3)); q/=np.linalg.norm(q,axis=1)[:,None]; a=np.cross(q,r.normal(size=(n,3))); a/=np.linalg.norm(a,axis=1)[:,None]; c=np.cross(q,a); z=C[:,3:4]
    L.append(np.stack([C[:,:3]+z*(.45*q+x*a+y*c) for x,y in((-.6,-.4),(.6,-.4),(0,.75))],1))
L=np.concatenate(L,1).reshape(-1,3)
s=trimesh.Scene(); s.add_geometry(pl(V.reshape(-1,3),F,[110,90,72,255]),geom_name='trunks_and_branches'); s.add_geometry(pl(L,np.arange(len(L)).reshape(-1,3),[78,104,44,255]),geom_name='leaves'); s.export(out+f'/sf_{name}_trees.glb')
for f in('buildings','trees')[:len(sys.argv)-1]:
    x=trimesh.load(f'{out}/sf_{name}_{f}.glb'); print(f,x.extents,sum(len(g.faces) for g in x.geometry.values()))
