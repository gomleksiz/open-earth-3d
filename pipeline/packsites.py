import sys,json,gzip,base64,os,struct,numpy as np
sys.path.insert(0,'code'); from sites import S; from packglb import pack; from pyproj import Transformer; from PIL import Image
R=6371000.; os.makedirs('site/lm',exist_ok=True); out=[]
gz=lambda b:'["'+base64.b64encode(gzip.compress(b,9)).decode()+'"]'
def grid(ep,la,lo,x0,y0,s,n=13):
    a,o=np.radians(la),np.radians(lo); B=np.array([[-np.sin(o),np.cos(o),0],[-np.sin(a)*np.cos(o),-np.sin(a)*np.sin(o),np.cos(a)],[np.cos(a)*np.cos(o),np.cos(a)*np.sin(o),np.sin(a)]])
    x,y=np.meshgrid(np.linspace(x0,x0+s,n),np.linspace(y0+s,y0,n)); L,A=map(np.radians,Transformer.from_crs(ep,4326,always_xy=True).transform(x.ravel(),y.ravel())); p=R*np.c_[np.cos(A)*np.cos(L),np.cos(A)*np.sin(L),np.sin(A)]@B.T; p[:,2]-=R; return np.round(p,1).ravel().tolist()
for id,n,pl,la,lo,up,lift,clip in S:
    f=open(f'lm_in/{id}.glb','rb'); h=f.read(20); j=json.loads(f.read(struct.unpack('<I',h[12:16])[0])); A=[j['accessors'][p['attributes']['POSITION']] for m in j['meshes'] for p in m['primitives']]
    lo3,hi3=np.min([a['min'] for a in A],0),np.max([a['max'] for a in A],0); m=json.load(open(f'lm_s2/{id}.json'))
    out.append(dict(id=id,n=n,a=pl,y=la,x=lo,up=up,lift=lift,clip=clip,w=round(float(max(hi3[0]-lo3[0],hi3[2]-lo3[2]))),h=round(float(hi3[1]))+lift,yr=m['scene'][10:14],
      p0=grid(m['epsg'],la,lo,m['x0'],m['y0'],10240),p1=grid(m['epsg'],la,lo,m['x0']+3520,m['y0']+3520,3200)))
    g=f'site/lm/{id}.json'
    if not os.path.exists(g): open(g,'w').write(pack(f'lm_out/{id}.glb'))
    mute=lambda a:a.mean(2,keepdims=True)*[1.09,1,.84]*.6+a*.4; tone=(lambda i:Image.fromarray((255*(mute(np.asarray(i)[...,:3]/255.)**1.4*.8).clip(0,1)).astype('u1'))) if id in('pyramids','sphinx','parthenon','petra') else (lambda i:i)   # overexposed scenes
    tone(Image.open(f'lm_s2/{id}.png')).save(f'site/lm/{id}-0.jpg',quality=86)
    if os.path.exists(f'lm_s2/{id}_sr.png'): tone(Image.open(f'lm_s2/{id}_sr.png')).save(f'site/lm/{id}-1.jpg',quality=86)
open('site/sites.json','w').write('[\n'+',\n'.join(json.dumps(o,separators=(',',':')) for o in out)+'\n]')
cx,cy=551210,4181480; P=json.load(open('site/patches.json')); P['mid']=grid(32610,37.7793,-122.4184,cx-1845,cy-1845,3690); json.dump(P,open('site/patches.json','w'))
