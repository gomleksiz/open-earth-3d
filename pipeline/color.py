# true-ortho colour for one tile (run inside tiles/<i>_<j>): sharpened aerial photo, roof lean corrected by measured height
import sys,os; import numpy as np; from PIL import Image; from scipy import ndimage as nd; from pyproj import Transformer
Image.MAX_IMAGE_PIXELS=None; ti,tj=map(int,os.path.basename(os.getcwd()).split('_')); M=3072 if ti==tj==0 else 2048
m=np.load('sf/m.npz'); G=np.load('sf/g.npz'); H=float(G['H']); N=len(m['d']); kx,ky=-.17,.05; t=np.radians(-9.)
O,L,K=682,2736,6; S=L//K; left=551210-1230+O*.6; top=4181480+1230-O*.6
e0,n0=Transformer.from_crs(4326,32610,always_xy=True).transform(-122.4184,37.7793); conv=np.radians((-122.4184+123)*np.sin(np.radians(37.7793)))
h=nd.maximum_filter(np.where(m['bld'],m['d']-G['dtm'],0).astype('f4'),3)
c=(np.arange(M)+.5)*(460/M)-230; X,Y=np.meshgrid(c,-c); j=((X+H)/.25).astype(int).clip(0,N-1); i=((H-Y)/.25).astype(int).clip(0,N-1); hh=h[i,j]; X=X+460*ti+kx*hh; Y=Y+460*tj+ky*hh
e=X*np.cos(t)+Y*np.sin(t); q=-X*np.sin(t)+Y*np.cos(t); u=(e0+(e*np.cos(conv)-q*np.sin(conv))*.9996-left)/.15-.5; v=(top-n0-(e*np.sin(conv)+q*np.cos(conv))*.9996)/.15-.5
a=max(int(v.min())-2,0); b=min(int(v.max())+3,L*4); l=max(int(u.min())-2,0); r=min(int(u.max())+3,L*4)
W=np.concatenate([np.asarray(Image.open(f'../../sf/sr_{k}.png' if os.path.exists(f'../../sf/sr_{k}.png') else f'../../sf/prev_{k}.png').crop((l,0,r,4*S))) for k in range(a//(4*S),(b-1)//(4*S)+1)]); v-=a//(4*S)*4*S; u-=l
o=np.stack([nd.map_coordinates(W[...,k],[v,u],order=1,mode='nearest') for k in range(3)],2); Image.fromarray(o).save('sf/color.png'); print('colour',o.shape)
