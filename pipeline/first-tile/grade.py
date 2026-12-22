import numpy as np
from PIL import Image
from scipy import ndimage as nd
c=np.asarray(Image.open('sf/n_city.png')).astype('f4'); lo,hi=np.percentile(c,1,axis=(0,1)),np.percentile(c,98.5,axis=(0,1))
def g(a):
    a=((a.astype('f4')-lo)/(hi-lo)).clip(0,1.15); a=a/(1+.12*np.maximum(a-.75,0)); y=a.mean(2,keepdims=True); a=(y+(a-y)*1.3).clip(0,1)**1.18; return (a.clip(0,1)*255).astype('u1')
A=Image.fromarray(g(c)); A.save('sf/n_city_g.png'); A.crop((150,150,1050,1050)).save('sf/n_city_c.png')
for k in('mid','near'):
    a=Image.open(f'sf/n_{k}.png'); a=a.crop((0,0,4096,4096)) if k=='near' else a; Image.fromarray(g(np.asarray(a))).save(f'site/{k}.jpg',quality=84)
# offset between photo and lidar, using ground only (roofs lean in the photo)
from pyproj import Transformer
G=np.load('sf/g.npz'); I=G['I']; N=len(I); H=230; t=np.radians(-9.)
e0,n0=Transformer.from_crs(4326,32610,always_xy=True).transform(-122.4184,37.7793)
lo0=int(551215.8//10)*10-360; la0=int(4181487.6//10)*10-360; conv=np.radians((-122.4184+123)*np.sin(np.radians(37.7793)))   # grid vs true north
xs=(np.arange(N)+.5)*.25-H; X,Y=np.meshgrid(xs,-xs); E=X*np.cos(-t)-Y*np.sin(-t); Q=X*np.sin(-t)+Y*np.cos(-t)
ex=E*np.cos(conv)-Q*np.sin(conv); ny=E*np.sin(conv)+Q*np.cos(conv)
ex*=.9996; ny*=.9996
def samp(img,px,dx=0,dy=0):  # px metres per pixel, img origin at lo0,la0+720
    u=(e0+ex+dx-lo0)/px-.5; v=(la0+720-(n0+ny+dy))/px-.5; return np.stack([nd.map_coordinates(img[...,k].astype('f4'),[v,u],order=1,mode='nearest') for k in range(3)],2)
if __name__=='__main__':
    m=~nd.binary_dilation(G['bld']|G['veg'],iterations=8); a=nd.gaussian_filter(np.minimum(I,np.percentile(I,95)),2); hp=lambda q:q-nd.gaussian_filter(q,20)
    a=hp(a)[m]; a=(a-a.mean())/a.std(); best=[]; img=np.asarray(A)
    for dx in np.arange(-6,6.1,1.5):
        for dy in np.arange(-6,6.1,1.5):
            b=hp(samp(img,.6,dx,dy).mean(2))[m]; best.append((float((a*(b-b.mean())/b.std()).mean()),dx,dy))
    _,x0,y0=max(best); fine=[]
    for dx in np.arange(x0-1,x0+1.1,.5):
        for dy in np.arange(y0-1,y0+1.1,.5):
            b=hp(samp(img,.6,dx,dy).mean(2))[m]; fine.append((float((a*(b-b.mean())/b.std()).mean()),dx,dy))
    print('conv deg',np.degrees(conv),'offset',max(fine),'zero',[q for q in best if q[1]==q[2]==0]); json_=max(fine)
    np.save('sf/off.npy',np.array(json_)); Image.fromarray(samp(img,.6,json_[1],json_[2]).clip(0,255).astype('u1')).save('sf/color.png')
