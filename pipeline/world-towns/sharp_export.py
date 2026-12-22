# Real-ESRGAN realesr-general-x4v3 (BSD-3) -> viewer/sharp.onnx. usage: sharp_export.py realesr-general-x4v3.pth sharp.onnx (needs torch, onnx)
import sys,torch,torch.nn as nn,torch.nn.functional as F
class S(nn.Module):
    def __init__(s,n=32,f=64):
        super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
        for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
        s.body=nn.ModuleList(b+[nn.Conv2d(f,48,3,1,1)])
    def forward(s,x):
        o=x
        for m in s.body: o=m(o)
        return F.pixel_shuffle(o,4)+F.interpolate(x,scale_factor=4)
g=S(); g.load_state_dict(torch.load(sys.argv[1],weights_only=True,map_location='cpu')['params']); g.eval()
torch.onnx.export(g,torch.zeros(1,3,120,120),sys.argv[2],input_names=['x'],output_names=['y'],opset_version=17,dynamo=False)
