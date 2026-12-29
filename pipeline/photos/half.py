# half.py FROM TO : every second pixel of each saved OpenMVS depth map (4x lighter to glue together)
import sys,glob,os,struct,numpy as np
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
def go(p):
    b=open(p,'rb').read();ty=b[2];iw,ih,w,h=struct.unpack_from('<4I',b,4);n=struct.unpack_from('<H',b,28)[0];o=30+n;k=struct.unpack_from('<I',b,o)[0];o+=4+4*k
    K=np.frombuffer(b,'<f8',9,o).reshape(3,3).copy();e=o+21*8;assert ty==7 and len(b)==e+w*h*20,(p,ty,len(b)-e-w*h*20)
    D=np.frombuffer(b,'<f4',w*h,e).reshape(h,w);N=np.frombuffer(b,'<f4',w*h*3,e+w*h*4).reshape(h,w,3);C=np.frombuffer(b,'<f4',w*h,e+w*h*16).reshape(h,w)
    if os.path.basename(p)in('depth0000.dmap','depth0001.dmap','depth0300.dmap'):print(os.path.basename(p),iw,ih,w,h,K.round(1).tolist(),'filled',(D>0).mean().round(2),'depth',np.median(D[D>0]).round(1))
    K[:2]/=2;D,N,C=(np.ascontiguousarray(a[::2,::2])for a in(D,N,C));H,W=D.shape
    open(B+'/'+os.path.basename(p),'wb').write(b[:4]+struct.pack('<4I',W,H,W,H)+b[20:o]+K.tobytes()+b[o+72:e]+D.tobytes()+N.tobytes()+C.tobytes());return (D>0).sum()
L=sorted(glob.glob(A+'/*.dmap'))
with ThreadPoolExecutor(4)as x:r=list(x.map(go,L))
print(len(L),'maps',sum(r)/1e6,'million points')
