# Real-ESRGAN x4plus (BSD-3) generator, tiled CPU inference. usage: sr.py in.png out.png [blend] 
import sys,torch,torch.nn as nn,torch.nn.functional as F,numpy as np,time
from PIL import Image
c=lambda a,b:nn.Conv2d(a,b,3,1,1); lr=lambda x:F.leaky_relu(x,.2)
class RDB(nn.Module):
    def __init__(s):
        super().__init__()
        for i in range(1,6): setattr(s,f'conv{i}',c(64+32*(i-1),32 if i<5 else 64))
    def forward(s,x):
        f=[x]
        for i in range(1,5): f.append(lr(getattr(s,f'conv{i}')(torch.cat(f,1))))
        return s.conv5(torch.cat(f,1))*.2+x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.conv_first=c(3,64); s.body=nn.Sequential(*[RRDB() for _ in range(23)]); s.conv_body=c(64,64)
        s.conv_up1,s.conv_up2,s.conv_hr,s.conv_last=c(64,64),c(64,64),c(64,64),c(64,3)
    def forward(s,x):
        f=s.conv_first(x); f=f+s.conv_body(s.body(f)); u=lambda t:F.interpolate(t,scale_factor=2)
        return s.conv_last(lr(s.conv_hr(lr(s.conv_up2(u(lr(s.conv_up1(u(f)))))))))
n=Net(); n.load_state_dict(torch.load('model/x4plus.pth',weights_only=True)['params_ema']); n.eval()
def run(i_,o_):
    im=Image.open(i_).convert('RGB'); a=np.asarray(im).astype('f4')/255; H,W,_=a.shape; T,p=192,12
    x=F.pad(torch.tensor(a).permute(2,0,1)[None],(p,p,p,p),mode='reflect'); o=np.zeros((H*4,W*4,3),'f4'); t=time.time()
    with torch.inference_mode():
        for i in range(0,H,T):
            for j in range(0,W,T):
                y=n(x[:,:,i:i+T+2*p,j:j+T+2*p])[0].permute(1,2,0).numpy(); h,w=min(T,H-i)*4,min(T,W-j)*4
                o[i*4:i*4+h,j*4:j*4+w]=y[p*4:p*4+h,p*4:p*4+w]
            pass
    print(o_ if 0 else i_,round(time.time()-t),flush=True)
    # back-projection: force the result to average back to the real pixels, so only sub-pixel detail is inferred
    for _ in range(3):
        e=a-o.reshape(H,4,W,4,3).mean((1,3)); e=np.stack([np.asarray(Image.fromarray(e[...,k]).resize((W*4,H*4),Image.BICUBIC)) for k in range(3)],2); o+=e
    Image.fromarray((o.clip(0,1)*255+.5).astype('u1')).save(o_)
for k in range(1,len(sys.argv),2): run(sys.argv[k],sys.argv[k+1])
