# objraw.py DIR NAME DB GEO OUT : painted .obj with many pages -> plain arrays, plus where on Earth it is (from the photos' GPS)
import sys,re,json,numpy as np,cv2
U,N,DB,GEO,OUT=sys.argv[1:6]
src=open('pg/fromobj.py').read();src=src[:src.index('V=[];T=[]')].split('\n',3);exec('import struct,sqlite3\n'+src[3])
t=open(f'{U}/{N}.obj').read();V=np.array(re.findall(r'^v (\S+) (\S+) (\S+)',t,re.M),dtype='f8');T=np.array(re.findall(r'^vt (\S+) (\S+)',t,re.M),dtype='f8')
F=[];P=[]
for s in re.split(r'^usemtl ',t,flags=re.M)[1:]:
    pg=int(re.match(r'\S*?(\d+)\s',s).group(1));a=np.array(re.findall(r'(\d+)/(\d+)',s),dtype=int).reshape(-1,3,2);F.append(a);P.append(np.full(len(a),pg))
F=np.vstack(F)-1;P=np.concatenate(P);print('faces',len(F),'pages',P.max()+1,V.min(0).round(1),V.max(0).round(1))
X=V[F[...,0]].reshape(-1,3);uv=T[F[...,1]].reshape(-1,2);uv[:,1]=1-uv[:,1]
np.savez(OUT,X=X,U=uv.astype('f4'),F=np.arange(len(X)).reshape(-1,3),P=P,o=o)
json.dump(dict(a=0,mid=[0,0],s=1,x=0,y=0,la=float(o[1]),lo=float(o[0])),open('dr/o/baja.fit.json','w'))
