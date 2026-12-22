import sys; sys.path.insert(0,'code'); from grade import *
a=np.asarray(Image.open('sf/n_near.png')).astype('f4'); l=np.percentile(a[::8,::8],.5,axis=(0,1))*.75; b=((a-l)/(hi-l)).clip(0,1.1); y=b.mean(2,keepdims=True); b=(y+(b-y)*1.25).clip(0,1); Image.fromarray((b*255).astype('u1')).save('site/near.jpg',quality=82)
