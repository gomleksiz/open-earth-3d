import numpy as np,sys; from PIL import Image
for k in sys.argv[1:]:
    b=open(f'rel/{k}.stl','rb').read(); n=int(np.frombuffer(b,'<u4',1,80)[0]); print('==',k,'tri',n,'complete',len(b)==84+50*n)
    m=min(n,(len(b)-84)//50); v=np.frombuffer(b,np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),m,84)['v'].astype(float); p=v.reshape(-1,3); print(' nan',int((~np.isfinite(v)).sum()),'min',p.min(0).round(2),'max',p.max(0).round(2))
    q,i=np.unique(np.round(p,4),axis=0,return_inverse=True); f=i.reshape(-1,3); e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); _,c=np.unique(e[:,0].astype('i8')*len(q)+e[:,1],return_counts=True); print(' edge use',dict(zip(*[x.tolist() for x in np.unique(c,return_counts=True)])))
    u=np.unique(np.round(q[:,0],3)); w=np.unique(np.round(q[:,1],3)); print(' grid',len(u),len(w),'step',np.median(np.diff(u)).round(4),np.median(np.diff(w)).round(4))
    cr=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); t=np.unique(np.round(v[cr[:,2]>1e-9].reshape(-1,3),4),axis=0); np.save(f'rel/{k}.npy',t); print(' top z pct',np.percentile(t[:,2],[0,5,25,50,75,95,100]).round(3))
    s=np.median(np.diff(u)); g=np.zeros((int((p[:,1].max()-p[:,1].min())/s)+2,int((p[:,0].max()-p[:,0].min())/s)+2)); z=t[:,2]; g[((p[:,1].max()-t[:,1])/s).round().astype(int),((t[:,0]-p[:,0].min())/s).round().astype(int)]=60+195*(z-z.min())/(np.percentile(z,99.8)-z.min()); im=Image.fromarray(g.clip(0,255).astype('u1')); im.thumbnail((900,600)); im.save(f'rel/{k}.png')
