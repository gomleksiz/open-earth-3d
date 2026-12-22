# aerial photo around the tiles, sharpened block by block -> sf/n_big.png, sf/b/<row>_<col>.png (4x). Finished blocks are kept, so the area can grow.
# usage: srblocks.py photo | split | plan RING | run RING      block 0_0 starts at UTM (LEFT0, TOP0); one block = 456 px of 0.6 m
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image
Image.MAX_IMAGE_PIXELS=None
from area import D; CX,CY,HALF=D['cx'],D['cy'],D['half']; PX=.6; B=456; O=682+1025; P=16; LEFT0=CX-HALF+O*PX; TOP0=CY+HALF-O*PX     # O: pixel where block 0_0 starts in n_big
def lift(a):     # open up the deepest tower shadows a little, slightly blue like skylight
    a=a.astype('f4'); return (a+np.exp(-a.mean(2,keepdims=True)/26)*np.array([24,28,36],'f4')).clip(0,255).astype('u1')
def need(ring):
    if ring<0:      # exactly the blocks that color.py had to enlarge
        import glob; return sorted({tuple(map(int,l.split()[1:])) for f in glob.glob('tiles/*/fin.txt') for l in open(f) if l.startswith('unsharp')})
    from pyproj import Transformer
    e0,n0=Transformer.from_crs(4326,32610,always_xy=True).transform(-122.4184,37.7793); t=np.radians(-9.)+0; c=np.radians((-122.4184+123)*np.sin(np.radians(37.7793))); h=460*ring+230+4
    q=np.arange(-h,h+1,8.); X,Y=np.meshgrid(q,q); out=set()
    for dx,dy in((0,0),(-22,6),(-45,0),(-45,14),(0,14)):       # roof lean, up to 260 m tall
        x=X+dx; y=Y+dy; e=x*np.cos(t)+y*np.sin(t); n=-x*np.sin(t)+y*np.cos(t); u=e0+(e*np.cos(c)-n*np.sin(c))*.9996; v=n0+(e*np.sin(c)+n*np.cos(c))*.9996
        out|=set(zip(np.floor((TOP0-v)/PX/B).astype(int).ravel().tolist(),np.floor((u-LEFT0)/PX/B).astype(int).ravel().tolist()))
    return sorted(out,key=lambda k:max(abs(k[0]-2.5),abs(k[1]-2.5)))
if __name__=='__main__':
    a=sys.argv; os.makedirs('sf/b',exist_ok=True); f=lambda r,c:f'sf/b/{r}_{c}.png'
    if a[1]=='photo':
        import types; s=open('code/naip.py').read(); g={}; i=s.index('def tile('); j=s.index('f=lambda'); exec(s[:s.index('cx,cy=')]+s[i:j],g); g['grab']('sf/n_big.png',CX-HALF,CY-HALF,2*HALF,round(2*HALF/PX),round(2*HALF/1230))
    elif a[1]=='split':
        for r in range(6):
            im=Image.open(f'sf/sr_{r}.png')
            for c in range(6): im.crop((c*B*4,0,(c+1)*B*4,B*4)).save(f(r,c))
    else:
        T=[k for k in need(int(a[2])) if not os.path.exists(f(*k))]
        if os.path.exists('sf/water.npy'):      # open water has nothing to sharpen
            w=np.load('sf/water.npy'); q=len(w)/len(np.asarray(Image.open('sf/n_big.png'))); T=[(r,c) for r,c in T if w[int((O+r*B)*q):int((O+r*B+B)*q),int((O+c*B)*q):int((O+c*B+B)*q)].mean()<.97]
        print(len(T),'blocks to do',flush=True)
        if a[1]=='run':
            from srcity import g; A=g(np.asarray(Image.open('sf/n_big.png'))); sys.argv=['sr.py']; import torch; torch.set_num_threads(int(os.environ.get('TH',4))); exec(open('code/sr.py').read().replace('T,p=192,12','T,p=244,12'))
            for r,c_ in T:
                y,x=O+r*B-P,O+c_*B-P; Image.fromarray(A[y:y+B+2*P,x:x+B+2*P]).save('sf/bin.png'); run('sf/bin.png','sf/bout.png')
                Image.open('sf/bout.png').crop((4*P,4*P,4*(P+B),4*(P+B))).save('sf/btmp.png'); os.rename('sf/btmp.png',f(r,c_)); print(r,c_,flush=True)
