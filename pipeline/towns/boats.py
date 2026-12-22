# open water for the boats: smooth, sea-level places in the town pictures, away from docks and buildings
import json,gzip,numpy as np; from PIL import Image; from scipy import ndimage as nd
T=json.load(open('site/towns.json'))
for t in T:
    k=t['id']; t.pop('sea',None)
    if k not in('alaska','bahamas','florida','usa'): continue
    J=json.loads(gzip.decompress(open(f'site/spot/{k}.bin','rb').read())); 
    if k=='alaska': print({a:(len(v) if hasattr(v,'__len__') else v) for a,v in J.items()})
    im=Image.open(f'site/spot/{k}.jpg').convert('RGB').resize((1000,1000),Image.BOX); a=np.asarray(im).astype(float); g=a.mean(2); sd=np.sqrt(np.maximum(0,nd.uniform_filter(g*g,9)-nd.uniform_filter(g,9)**2)); wet=((a[...,2]>a[...,0]+8)|(k=='usa'))&(sd<6)   # 2 m cells, blue or green water
    z=J.get('z') or J.get('g'); 
    if isinstance(z,list) and len(z)==201*201: Z=np.array(z).reshape(201,201); sea=np.asarray(Image.fromarray((Z<=np.percentile(Z,3)+8).astype('u1')*255).resize((1000,1000),Image.NEAREST))>0; wet&=sea
    else: print(k,'no ground grid',type(z))
    wet=nd.binary_opening(wet,iterations=3); wet=nd.binary_closing(wet,iterations=3); D=nd.distance_transform_edt(np.pad(wet,1))[1:-1,1:-1]*2; o=[]; rng=np.random.default_rng(7)
    P=np.argwhere(D>22); rng.shuffle(P)
    for want in(110,60,34,0,0):
        for i,j in P:
            if len([q for q in o if q[2]==want])>=(2 if want else 4) : break
            x,y=round(j*2-999),round(999-i*2)
            if D[i,j]<want+22 or any(np.hypot(q[0]-x,q[1]-y)<q[2]+want+45 for q in o): continue
            o.append([x,y,want])
    t['sea']=o; print(k,round(wet.mean()*100),'% open water',o)
json.dump(T,open('site/towns.json','w'),separators=(',',':'),ensure_ascii=False)
