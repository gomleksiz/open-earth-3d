# sharpen the aerial photo over all tiles, in strips -> sf/sr_k.png ; strip k covers rows [k*S, (k+1)*S) of the crop
import sys; sys.path.insert(0,'code'); import numpy as np, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
c=np.asarray(Image.open('sf/n_city.png')).astype('f4'); lo,hi=np.percentile(c,1,axis=(0,1)),np.percentile(c,98.5,axis=(0,1))
def g(a):
    a=((a.astype('f4')-lo)/(hi-lo)).clip(0,1.15); a=a/(1+.12*np.maximum(a-.75,0)); y=a.mean(2,keepdims=True); a=(y+(a-y)*1.3).clip(0,1)**1.18; return (a.clip(0,1)*255).astype('u1')
A=g(np.asarray(Image.open('sf/n_mid.png'))); O=682; L=2736; K=6; S=L//K; P=16     # crop origin (px), size, strips
if __name__=='__main__':
    sys.argv=['sr.py']; exec(open('code/sr.py').read())
    for k in range(K):
        o=f'sf/sr_{k}.png'
        if os.path.exists(o): continue
        Image.fromarray(A[O+k*S-P:O+(k+1)*S+P,O-P:O+L+P]).save(f'sf/srin_{k}.png'); run(f'sf/srin_{k}.png','sf/srtmp.png')
        Image.open('sf/srtmp.png').crop((4*P,4*P,4*(P+L),4*(P+S))).save(o)
