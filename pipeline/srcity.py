# sharpen the aerial photo over all tiles, in strips -> sf/sr_k.png ; strip k covers rows [k*S, (k+1)*S) of the crop
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np, os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
c=np.asarray(Image.open('sf/n_city.png' if os.path.exists('sf/n_city.png') else '../../sf/n_city.png')).astype('f4'); lo,hi=np.percentile(c,1,axis=(0,1)),np.percentile(c,98.5,axis=(0,1))
from area import D as _D
def g(a):
    if 'grade' in _D:      # softer tones for countryside: black and white levels, saturation, gamma
        l,h,sa,ga=_D['grade']; a=((a.astype('f4')-l)/(np.array(h,'f4')-l)).clip(0,1.15); a=a/(1+.12*np.maximum(a-.75,0)); y=a.mean(2,keepdims=True); k=((y-.08)/.18).clip(0,1); k=k*k*(3-2*k); sa=sa*(.25+.75*k)      # deep shade turns neutral, not blue
        return ((y+(a-y)*sa).clip(0,1)**ga*255).astype('u1')
    a=((a.astype('f4')-lo)/(hi-lo)).clip(0,1.15); a=a/(1+.12*np.maximum(a-.75,0)); y=a.mean(2,keepdims=True); a=(y+(a-y)*1.3).clip(0,1)**1.18; return (a.clip(0,1)*255).astype('u1')
O=682; L=2736; K=6; S=L//K; P=16     # crop origin (px), size, strips
if __name__=='__main__':
    A=g(np.asarray(Image.open('sf/n_mid.png')))
    sys.argv=['sr.py']; exec(open('code/sr.py').read())
    for k in range(K):
        o=f'sf/sr_{k}.png'
        if os.path.exists(o): continue
        Image.fromarray(A[O+k*S-P:O+(k+1)*S+P,O-P:O+L+P]).save(f'sf/srin_{k}.png'); run(f'sf/srin_{k}.png','sf/srtmp.png')
        Image.open('sf/srtmp.png').crop((4*P,4*P,4*(P+L),4*(P+S))).save(o)
