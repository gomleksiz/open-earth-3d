# Input pictures go in fac/ and zipin/ (sources in LICENSE.md); fac/win.json marks the windows of the photos
# free building fronts -> one strip of square repeating tiles (colour) + one strip of glass masks
import cv2,numpy as np,glob
N=512;out=[];msk=[];info=[]
def img(n):return cv2.imread(glob.glob('zipin/**/%s-*'%n,recursive=True)[0])
def seam(a,k=14):   # crossfade the edges so the tile repeats
    a=a.astype('f4')
    for ax in(1,0):
        a=np.moveaxis(a,ax,0);n=len(a);b=a.copy()
        for i in range(k):
            t=.5*(1-i/k);b[i]=a[i]*(1-t)+a[n-1-i]*t;b[n-1-i]=a[n-1-i]*(1-t)+a[i]*t
        a=np.moveaxis(b,0,ax)
    return a
def flat(a):   # even out light across the picture
    a=a.astype('f4');l=cv2.GaussianBlur(a.mean(2),(0,0),a.shape[0]*.35,borderType=cv2.BORDER_REFLECT);return a*(l.mean()/l)[...,None]
def add(name,a,m,bays,fl,bw):
    a=cv2.resize(np.clip(a,0,255).astype('uint8'),(N,N),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(N,N),interpolation=cv2.INTER_AREA)
    w=a[m<40].reshape(-1,3).mean(0)if(m<40).any()else a.mean((0,1));out.append(a);msk.append(m);info.append((name,bays,fl,bw,[round(float(x)/255,3)for x in w[::-1]],round(float(m.mean()/255),2)))
def amb(i,bays,fl,bw,gain=1,em=None):
    a=cv2.imread('fac/z/%s_Color.jpg'%i).astype('f4')*gain;H,W=a.shape[:2]
    if em:
        e=cv2.imread('fac/z/%s_Emission.jpg'%em).max(2);h,w=H//fl,W//bays
        E2=cv2.resize(e,(w*bays,h*fl)).reshape(fl,h,bays,w).max((0,2));E2=(E2>28).astype('uint8')
        def cut(p):   # middle of the longest gap
            q=np.tile(p,2);b=(0,0);c=0
            for i_,v in enumerate(q):
                c=0 if v else c+1
                if c>b[0]:b=(c,i_)
            return int(b[1]-b[0]/2)%len(p)
        cx,cy=cut(E2.max(0)),cut(E2.max(1));m=cv2.resize(np.tile(E2,(fl,bays))*255,(W,H));a=np.roll(a,(-cy,-cx),(0,1));m=np.roll(m,(-cy,-cx),(0,1))
    else:
        m=None
    return a,m
for i,em,b,f,bw,g in(('Facade018A','Facade018B',6,6,2.9,1.25),('Facade019A','Facade019B',6,6,2.9,1.5),('Facade020A','Facade020B',6,6,2.9,1.35),('Facade021A','Facade021B',16,12,1.7,1.5),('Facade022A','Facade022B',12,12,2.6,1.7),('Facade023B','Facade023B',8,8,3.2,2.),('Facade024A','Facade024B',8,12,3.4,2.),('Facade025A','Facade025B',12,12,2.6,2.)):
    a,m=amb(i,b,f,bw,g,em);add(i,a,m,b,f,bw)
a=cv2.imread('fac/z/Facade006_Color.jpg').astype('f4');g=(a.mean(2)<150).astype('uint8')*255;a[g>0]*=1.3;r=0
while g[r].mean()>90:r+=1
r+=12;add('Facade006',np.roll(a,-r,0),np.roll(g,-r,0),14,8,1.5)
a=cv2.imread('fac/z/Facade001_Color.jpg').astype('f4')*1.5;add('Facade001',a,np.full(a.shape[:2],255,'uint8'),16,10,1.6)
def quad(n,q,W=1024,H=1024):return cv2.warpPerspective(img(n),cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_CUBIC)
def dark(a,t):
    g=(cv2.GaussianBlur(a,(0,0),3).mean(2)<t).astype('uint8')*255;return cv2.morphologyEx(cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((25,25),'u1')),cv2.MORPH_CLOSE,np.ones((31,31),'u1'))
def quad2(n,q):
    a=cv2.imread('fac/th/b%s.jpg'%n);k=max(a.shape[:2])/900
    return cv2.warpPerspective(a,cv2.getPerspectiveTransform(np.float32(q)*k,np.float32([[0,0],[1024,0],[1024,1024],[0,1024]])),(1024,1024),flags=cv2.INTER_AREA)
import json,os
R=json.load(open('fac/win.json'))if os.path.exists('fac/win.json')else{}
def rect(n):
    m=np.zeros((1024,1024),'uint8')
    for x0,y0,x1,y1 in R.get(n,[]):m[int(y0*10.24):int(y1*10.24),int(x0*10.24):int(x1*10.24)]=255
    return m
for n,a,b,f,w in(('ph114',quad('114',[[90,110],[868,110],[868,480],[90,480]]),7,3,2.8),('ph083',quad('083',[[272,262],[553,218],[558,482],[247,486]]),4,2,2.4),('ph041',quad('041',[[122,128],[371,173],[371,401],[122,391]]),2,2,3.4),
  ('ph00',quad2('00',[[316,122],[662,108],[672,458],[316,462]]),3,2,3.),('ph05',quad2('05',[[130,228],[505,232],[505,478],[128,484]]),3,2,3.6),('ph08',quad2('08',[[310,153],[588,155],[590,283],[308,281]]),4,1,2.3),('ph11',quad2('11',[[168,205],[438,208],[446,543],[166,543]]),2,2,3.4)):
    if n=='ph083':a[int(80*10.24):int(97.5*10.24),470:570]=cv2.resize(a[int(60*10.24):int(97.5*10.24),252:290][-179:],(100,179))
    if n=='ph05':
        m=np.zeros((1024,1024),'uint8')
        for p,q,t in(((0,295),(515,12),9),((0,860),(1023,530),9),((120,0),(300,140),6),((290,130),(290,350),46),((290,150),(1023,650),7),((215,60),(300,170),6),((410,460),(420,700),40),((420,560),(20,860),7),((420,480),(0,830),6),((195,755),(225,810),24)):cv2.line(m,p,q,255,t)
        a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
    if n=='ph041':a=cv2.resize(a[26:],(1024,1024))
    add(n,seam(flat(a)),rect(n),b,f,w)
nF=len(out)
def mat(n,s,crop=None):
    a=cv2.imread(s).astype('f4')
    if crop:a=a[:crop[0],:crop[1]]
    a=flat(a);a=a.mean(2,keepdims=True).repeat(3,2);a=(a/a.mean()-1)*(1.6 if a.std()<9 else 1.1)*128+128;a=np.clip(a,0,255).astype('uint8');out.append(cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA));msk.append(np.zeros((N,N),'uint8'));info.append(('MAT',n,a.std()))
P='viewer/tx/'
mat('brick','fac/z/Bricks074_Color.jpg');mat('plaster','fac/z/Plaster001_Color.jpg');mat('concrete','fac/z/Concrete034_Color.jpg');mat('boards','fac/z/Planks021_Color.jpg');mat('ashlar',P+'ashlar.jpg')
big=[]
for a,(n,*_)in list(zip(out,info))[10:17]:
    a=a.copy()
    for q in range(10):cv2.line(a,(q*51,0),(q*51,511),(0,255,255),1);cv2.line(a,(0,q*51),(511,q*51),(0,255,255),1);cv2.putText(a,str(q),(q*51,10),0,.35,(0,0,255),1);cv2.putText(a,str(q),(0,q*51+10),0,.35,(0,0,255),1)
    big.append(a)
big.append(np.hstack([cv2.resize(x,(256,256))for x in out[17:19]]).repeat(2,0))
cv2.imwrite('shots/ph7.jpg',np.vstack([np.hstack(big[:4]),np.hstack(big[4:8])]))
for r in info:print(*r)
cv2.imwrite('fac/strip.png',np.vstack(out));cv2.imwrite('fac/mask.png',np.vstack(msk))
o=[np.hstack([cv2.resize(a,(300,300)),cv2.resize(cv2.merge([m]*3),(150,150)).repeat(1,0)if 0 else cv2.copyMakeBorder(cv2.resize(cv2.merge([m]*3),(150,150)),0,150,0,0,0)])for a,m in zip(out,msk)]
while len(o)%4:o.append(o[0]*0)
cv2.imwrite('shots/tiles.jpg',np.vstack([np.hstack(o[i:i+4])for i in range(0,len(o),4)]))

import subprocess
S=np.vstack(out);cv2.imwrite('viewer/tx/fronts.webp',S,[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite('viewer/tx/glass.webp',np.vstack([cv2.resize(m,(256,256),interpolation=cv2.INTER_AREA)for m in msk]),[cv2.IMWRITE_WEBP_QUALITY,60])
print(S.shape,len(out),nF);print('FT',','.join('vec3(%d.,%d.,%.1f)'%r[1:4]for r in info[:nF]))
