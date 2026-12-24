import sys,numpy as np
R=sys.argv[1];b=open(R+'/4_mesh/mesh.ply','rb').read();h=b.index(b'end_header')+11;H=b[:h].decode()
import re
nv=int(re.search(r'vertex (\d+)',H)[1]);nf=int(re.search(r'face (\d+)',H)[1])
a=np.array(b[h:].split(),dtype=np.float32);V=a[:nv*6].reshape(-1,6);F=a[nv*6:].reshape(-1,4)[:,1:]
F=np.array(b[h:].split()[nv*6:],dtype=np.int32).reshape(-1,4)[:,1:]
np.savez(R+'/mesh.npz',V=V[:,:3],F=F);print(V.shape,F.shape,V[:,:3].min(0),V[:,:3].max(0))
