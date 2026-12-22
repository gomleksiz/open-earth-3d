# the plain photo laid under an area: under.py out.jpg [pixels]   (run in the area's work folder)
import sys; sys.path.insert(0,'code'); from srcity import g; from srblocks import lift; import numpy as np; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
a=np.asarray(Image.open('sf/n_big.png')); m=Image.fromarray(lift(np.concatenate([g(a[i:i+1025]) for i in range(0,len(a),1025)]))); n=int(sys.argv[2]) if len(sys.argv)>2 else len(a); (m if n==len(a) else m.resize((n,n),Image.LANCZOS)).save(sys.argv[1],quality=87)
