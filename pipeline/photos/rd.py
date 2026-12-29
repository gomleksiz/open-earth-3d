# read a downloaded GLB (plain numbers only), y up -> z up; returns X,UV,F,page,images
import json,struct,numpy as np,cv2
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def read(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];d=np.dtype(CT[a['componentType']]);c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride')or d.itemsize*c
        if s==d.itemsize*c:r=np.frombuffer(B,d,a['count']*c,o).reshape(-1,c)
        else:r=np.ndarray((a['count'],c),d,B,o,(s,d.itemsize)).copy()
        return r/np.iinfo(d).max if a.get('normalized')else r
    im=[]
    for t in J.get('images',[]):
        v=J['bufferViews'][t['bufferView']];o=v.get('byteOffset',0);im.append(cv2.imdecode(np.frombuffer(B,'u1',v['byteLength'],o),1))
    X=[];U=[];F=[];P=[];k=0;cols=[]
    def node(i,M):
        nonlocal k
        q=J['nodes'][i];m=np.eye(4)
        if 'matrix'in q:m=np.array(q['matrix'],float).reshape(4,4).T
        else:
            if 'scale'in q:m=np.diag([*q['scale'],1.])
            if 'rotation'in q:
                x,y,z,w=q['rotation'];R=np.eye(4);R[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];m=R@m
            if 'translation'in q:T=np.eye(4);T[:3,3]=q['translation'];m=T@m
        M=M@m
        if 'mesh'in q:
            for r in J['meshes'][q['mesh']]['primitives']:
                if r.get('mode',4)!=4:continue
                v=acc(r['attributes']['POSITION']).astype(float);v=v@M[:3,:3].T+M[:3,3];mt=J['materials'][r['material']]if 'material'in r else{};tx=(mt.get('pbrMetallicRoughness',{}).get('baseColorTexture')or mt.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness',{}).get('diffuseTexture')or mt.get('emissiveTexture')or{})
                pg=J['textures'][tx['index']]['source']if 'index'in tx else -1;tc=r['attributes'].get('TEXCOORD_%d'%tx.get('texCoord',0));u=acc(tc).astype(float)if tc is not None else np.zeros((len(v),2));f=acc(r['indices']).astype(int).reshape(-1,3)if 'indices'in r else np.arange(len(v)).reshape(-1,3)
                X.append(np.c_[v[:,0],-v[:,2],v[:,1]]);U.append(u);F.append(f+k);P.append(np.full(len(f),pg));k+=len(v)
        for c in q.get('children',[]):node(c,M)
    for i in J['scenes'][J.get('scene',0)]['nodes']:node(i,np.eye(4))
    return np.vstack(X),np.vstack(U),np.vstack(F),np.concatenate(P),im,J
def samples(X,U,F,P,im,n=1500000,seed=0):
    V=X[F];a=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1);r=np.random.default_rng(seed);i=r.choice(len(F),n,p=a/a.sum());s=r.random((n,2));s[s.sum(1)>1]=1-s[s.sum(1)>1];w=np.c_[1-s.sum(1),s];p=(V[i]*w[...,None]).sum(1);u=(U[F[i]]*w[...,None]).sum(1);c=np.full((n,3),150,'u1')
    for g in set(P):
        if g<0:continue
        k=P[i]==g;h,q=im[g].shape[:2];c[k]=im[g][(u[k,1]%1*h).astype(int).clip(0,h-1),(u[k,0]%1*q).astype(int).clip(0,q-1)]
    return p,c
def view(p,c,ax,N=700):   # ax: (right, up, depth) rows
    q=p@np.array(ax,float).T;lo=q.min(0);s=(N-10)/np.ptp(q[:,:2],axis=0).max();x=((q[:,0]-lo[0])*s+5).astype(int);y=(N-6-(q[:,1]-lo[1])*s).astype(int);o=np.argsort(q[:,2]);A=np.zeros((N,N,3),'u1');A[y[o],x[o]]=c[o];return A
if __name__=='__main__':
    import sys
    for n in sys.argv[1:]:
        X,U,F,P,im,J=read('dr/in/%s.glb'%n);lo=np.percentile(X,.5,0);hi=np.percentile(X,99.5,0);p,c=samples(X,U,F,P,im)
        k=((p>=lo-.05*(hi-lo))&(p<=hi+.05*(hi-lo))).all(1);p,c=p[k],c[k]
        cv2.imwrite('shots/d_%s.jpg'%n,np.hstack([view(p,c,[[1,0,0],[0,1,0],[0,0,1]]),view(p,c,[[1,0,0],[0,.35,.94],[0,-.94,.35]])]))
        print(n,'faces',len(F),'size',np.ptp(X,0).round(2),'images',[i.shape[:2]for i in im],'pages',np.bincount(P+1).tolist(),J.get('extensionsRequired'),flush=True)
