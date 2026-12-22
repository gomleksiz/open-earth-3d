import json,numpy as np
from pyproj import Transformer
T=Transformer.from_crs(32610,4326,always_xy=True); R=6371000.;la0,lo0=np.radians(37.7793),np.radians(-122.4184)
B=np.array([[-np.sin(lo0),np.cos(lo0),0],[-np.sin(la0)*np.cos(lo0),-np.sin(la0)*np.sin(lo0),np.cos(la0)],[np.cos(la0)*np.cos(lo0),np.cos(la0)*np.sin(lo0),np.sin(la0)]])
def grid(l,b,r,t,n=25):
    x,y=np.meshgrid(np.linspace(l,r,n),np.linspace(t,b,n)); lo,la=map(np.radians,T.transform(x.ravel(),y.ravel()))
    p=R*np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]@B.T; p[:,2]-=R; return np.round(p,1).ravel().tolist()
cx,cy=551215.8,4181487.6; h=5120
f=lambda v:np.floor(v/10)*10
j=dict(wide=grid(499980,4090200,609780,4200000),near=grid(f(cx-h),f(cy+h)-10240,f(cx-h)+10240,f(cy+h)))
json.dump(j,open('site/patches.json','w'))
