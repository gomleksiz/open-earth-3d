# newer, denser scan wins wherever it has points (3 m cells); the older one fills the rest. Run inside tiles/<i>_<j>.
import numpy as np,os
if os.path.exists('sf/p2.npy'):
    a,b=np.load('sf/p2.npy'),np.load('sf/p.npy'); k=lambda P:((P[:,0]+250)/3).astype(int)*200+((P[:,1]+250)/3).astype(int); n=np.bincount(k(a),minlength=40000); q=n[k(b)]<20
    print('new',len(a),'old kept',q.sum(),'of',len(b)); np.save('sf/pm.npy',np.concatenate([a,b[q]])); os.replace('sf/pm.npy','sf/p.npy'); os.remove('sf/p2.npy')
