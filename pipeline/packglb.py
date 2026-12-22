# lossless repack of a GLB: bytes of vertex and index data are delta-coded per column and grouped -> ["<gzip base64>",[[offset,length,stride],...]]
import json,struct,gzip,base64,sys,numpy as np
def pack(p):
    b=bytearray(open(p,'rb').read()); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); base=28+L; S={}; W={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    for a in j['accessors']:
        v=j['bufferViews'][a['bufferView']]; S[a['bufferView']]=v.get('byteStride') or W[a['componentType']]*C[a['type']]
    T=[]
    for k,s in S.items():
        v=j['bufferViews'][k]; o=base+v.get('byteOffset',0); n=v['byteLength']//s*s
        if n<256: continue
        a=np.frombuffer(bytes(b[o:o+n]),'u1').reshape(-1,s); b[o:o+n]=np.diff(a,axis=0,prepend=a[:1]*0).T.tobytes(); T.append([o,n,s])
    return json.dumps([base64.b64encode(gzip.compress(bytes(b),9)).decode(),T],separators=(',',':'))
if __name__=='__main__': open(sys.argv[2],'w').write(pack(sys.argv[1]))
