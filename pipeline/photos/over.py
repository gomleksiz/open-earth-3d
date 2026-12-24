import sys,numpy as np,cv2
from cam import Cams
R=sys.argv[1];c=Cams(R);V=np.load(R+'/mesh.npz')['V'];print('RW ortho',np.abs(c.RW[0]@c.RW[0].T-np.eye(3)).max())
out=[]
for i in np.linspace(0,c.n-1,4).astype(int):
    im=c.img(i,800);h,w=im.shape[:2];x,y,z=c.proj(i,V,800/c.w0);ok=(z>0)&(x>=0)&(x<w)&(y>=0)&(y<h);D=np.full((h,w),9e9);np.minimum.at(D,(y[ok].astype(int),x[ok].astype(int)),z[ok])
    D=cv2.erode(D.astype('f4'),np.ones((3,3)));D[D>1e8]=0;e=cv2.dilate((np.abs(cv2.Laplacian(D,cv2.CV_32F))>1.4/float(c.S)).astype('u1'),np.ones((2,2)));o=im.copy();o[e>0]=(0,0,255);out.append(o)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(out[k:k+2]) for k in range(0,4,2)]))
