# replaces the photo textures of the two houses and the names on the trains with pictures drawn here: retex.py in.glb out.glb
import json,struct,io,sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; S=2; K=87.7*S; beige='Beige' in sys.argv[1]; rng=np.random.default_rng(5)
C=dict(wall=(226,205,168) if beige else (112,152,186),trim=(243,241,234),door=(38,92,84) if beige else (176,74,48),glass=(46,62,78),roof=(94,90,88))
def noise(h,w,s): a=rng.normal(size=(h//s+2,w//s+2)); return np.asarray(Image.fromarray(a.astype('f4')).resize((w,h),Image.BICUBIC))
def siding(w,h):
    y=np.arange(h)[:,None]%(.115*K)/(.115*K); a=np.ones((h,w))*(.93+.09*y); a=np.where(y<.09,.66,a); row=(np.arange(h)/(.115*K)).astype(int); a*=1+.018*rng.normal(size=row.max()+1)[row][:,None]; a*=1+.012*noise(h,w,24)+.008*rng.normal(size=(h,w)); return Image.fromarray((a[...,None]*np.array(C['wall'])).clip(0,255).astype('u1'))
def window(d,x0,y0,x1,y1,g=2):
    f=.09*K; d.rectangle([x0-f+3,y0-f+4,x1+f+5,y1+f+7],fill=tuple(int(v*.6) for v in C['wall'])); d.rectangle([x0-f,y0-f,x1+f,y1+f],fill=C['trim']); d.rectangle([x0-f*1.4,y1+f*.6,x1+f*1.4,y1+f*1.3],fill=(228,225,217))
    H=int(y1-y0)
    for k in range(H): t=k/H; d.line([x0,y0+k,x1,y0+k],fill=tuple(int(c*(1.55-.75*t)) for c in C['glass']))
    d.polygon([(x0+(x1-x0)*.15,y1),(x0+(x1-x0)*.4,y1),(x0+(x1-x0)*.85,y0),(x0+(x1-x0)*.6,y0)],fill=(92,112,130)); m=.022*K
    for k in range(1,g): x=x0+(x1-x0)*k/g; d.rectangle([x-m,y0,x+m,y1],fill=C['trim'])
    y=(y0+y1)/2; d.rectangle([x0,y-m*1.4,x1,y+m*1.4],fill=C['trim'])
def door(d,x0,y0,x1,y1):
    f=.08*K; d.rectangle([x0-f,y0-f,x1+f,y1],fill=C['trim']); d.rectangle([x0,y0,x1,y1],fill=C['door']); w,h=x1-x0,y1-y0; dk=tuple(int(v*.72) for v in C['door'])
    for a in(.14,.55):
        for c,e in((.42,.62),(.68,.93)): d.rectangle([x0+w*a,y0+h*c,x0+w*(a+.31),y0+h*e],outline=dk,width=4)
    window(d,x0+w*.22,y0+h*.09,x0+w*.78,y0+h*.33,3); d.ellipse([x0+w*.86,y0+h*.52,x0+w*.94,y0+h*.56],fill=(214,190,120))
# openings as x0,y0,x1,y1 in parts of the wall, kept where the rooms have them
W=dict(Ext_MainFront=[(.28,.27,.66,.49),(.28,.66,.66,.91)],Ext_WingFront=[(.15,.09,.43,.30),(.61,.08,.89,.30)])
if beige: W.update(Ext_MainSide=[(.19,.19,.31,.37),(.48,.19,.60,.37),(.74,.19,.86,.37),(.19,.59,.31,.78),(.72,.59,.84,.78)],Ext_MainBack=[(.42,.115,.57,.165),(.65,.385,.85,.465)],Ext_WingSide=[(.18,.08,.32,.26),(.68,.08,.82,.26),(.18,.55,.32,.76),(.68,.55,.82,.76)],Ext_WingBack=[(.14,.09,.40,.27),(.60,.09,.86,.27),(.14,.55,.40,.76),(.60,.55,.86,.76)])
else: W.update(Ext_MainSide=[(.11,.07,.28,.36),(.41,.07,.58,.36),(.71,.07,.88,.36),(.11,.50,.28,.86),(.41,.50,.58,.86),(.71,.50,.88,.86)],Ext_MainBack=[(.29,.27,.70,.49)],Ext_WingSide=[(.15,.07,.35,.33),(.66,.07,.85,.33),(.16,.45,.34,.83),(.66,.45,.84,.83)],Ext_WingBack=[(.12,.07,.46,.33),(.58,.07,.90,.33),(.11,.45,.45,.83),(.57,.45,.90,.83)])
def wall(name,w,h):
    im=siding(w,h); d=ImageDraw.Draw(im); t=.1*K
    if name!='Ext_Siding':
        for x in(0,w-t): d.rectangle([x,0,x+t,h],fill=C['trim'])
        d.rectangle([0,h-.18*K,w,h],fill=(150,146,140))
    for o in W.get(name,[]): window(d,o[0]*w,o[1]*h,o[2]*w,o[3]*h,2 if (o[2]-o[0])*w<1.4*K else 3)
    if name=='Ext_MainBack': door(d,.34*w,.66*h,.66*w,.955*h)
    if name=='Ext_WingFront':      # porch
        y0,y1=.38*h,.49*h
        for k in range(int(y0),int(y1)): d.line([0,k,w,k],fill=tuple(int(v*(.8+.35*(k-y0)/(y1-y0))) for v in C['roof']))
        d.rectangle([0,y1,w,y1+.055*h],fill=C['trim']); s=Image.new('L',im.size,0); ImageDraw.Draw(s).rectangle([0,y1+.055*h,w,h],fill=80); im.paste((24,28,36),(0,0),s); d=ImageDraw.Draw(im)
        window(d,.08*w,.60*h,.44*w,.82*h,3); door(d,.65*w,.585*h,.84*w,.95*h); d.rectangle([0,.95*h,w,h],fill=(150,120,90))
        for x in(.01,.53,.94): d.rectangle([x*w,y1+.05*h,(x+.05)*w,.955*h],fill=C['trim'])
        for y in(.79,.925): d.rectangle([.03*w,y*h,.55*w,(y+.018)*h],fill=C['trim'])
        for x in np.arange(.075,.53,.032): d.rectangle([x*w,.80*h,(x+.011)*w,.93*h],fill=C['trim'])
    return im
def roof(w,h):
    a=np.ones((h,w)); r=h//16
    for k in range(16): v=np.repeat(1+.11*rng.normal(size=9),w//8)[:w]; a[k*r:(k+1)*r]*=np.roll(v,(k%2)*w//16); a[k*r:k*r+3]*=.6
    a*=1+.05*rng.normal(size=(h,w)); return Image.fromarray((a[...,None]*np.array(C['roof'])).clip(0,255).astype('u1'))
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def label(im,t,c,box): 
    d=ImageDraw.Draw(im); s=int(box[3]-box[1]); 
    while ImageFont.truetype(F,s).getlength(t)>box[2]-box[0]: s-=1
    d.text(((box[0]+box[2])/2,(box[1]+box[3])/2),t,font=ImageFont.truetype(F,s),fill=c,anchor='mm'); return im
new={}
for m in j['materials']:
    t=m.get('pbrMetallicRoughness',{}).get('baseColorTexture'); name=m['name']
    if not t: continue
    i=j['textures'][t['index']]['source']; v=j['bufferViews'][j['images'][i]['bufferView']]; o=Image.open(io.BytesIO(B[v.get('byteOffset',0):][:v['byteLength']])); w,h=o.size
    if name=='Ext_Roof': new[i]=roof(512,512)
    elif name in W or name=='Ext_Siding': new[i]=wall(name,w*S,h*S)
    elif name=='LocoName': o=o.convert('RGBA'); a=np.asarray(o); print('loco name corner',a[2,2]); new[i]=label(Image.new('RGBA',(w,h),tuple(a[2,2])),'OPEN EARTH RAIL',(255,210,40,255),(20,30,w-20,h-30))
    elif name=='CoachSide': o=o.convert('RGB'); o.paste(o.crop((640,121,860,150)),(850,121)); new[i]=label(o,'OPEN EARTH RAIL',(28,48,130),(800,122,1120,148))
B=bytearray(B); D={'POSITION':3}      # push inside parts that stick out through the roof back under it
def pos(k):
    A=j['accessors'][k]; v=j['bufferViews'][A['bufferView']]; o=v.get('byteOffset',0)+A.get('byteOffset',0); st=v.get('byteStride',12)//4; return np.ndarray((A['count'],3),'<f4',B,o,(st*4,4)),A
def idx(k):
    A=j['accessors'][k]; v=j['bufferViews'][A['bufferView']]; return np.frombuffer(B,{5121:'u1',5123:'<u2',5125:'<u4'}[A['componentType']],A['count'],v.get('byteOffset',0)+A.get('byteOffset',0))
if any('Attic' in x.get('name','') for x in j['nodes']):
    R=[]; print([(x['name'],{k:x[k] for k in x if k in('translation','rotation','scale','matrix')}) for x in j['nodes']])
    for x in j['nodes']:
        for p in j['meshes'][x['mesh']]['primitives']:
            if j['materials'][p['material']]['name']=='Ext_Roof': R.append(pos(p['attributes']['POSITION'])[0][idx(p['indices'])].reshape(-1,3,3)+np.array(x.get('translation',[0,0,0])))
    R=np.concatenate(R).astype(float); moved=0
    def top(q):       # highest roof height above each point
        h=np.full(len(q),np.nan)
        for t in R:
            a,b_,c=t[:,[0,2]]; d=(b_[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b_[1]-a[1])
            if abs(d)<1e-6: continue
            u=((q[:,0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(q[:,2]-a[1]))/d; w=((b_[0]-a[0])*(q[:,2]-a[1])-(q[:,0]-a[0])*(b_[1]-a[1]))/d
            z=t[0,1]+u*(t[1,1]-t[0,1])+w*(t[2,1]-t[0,1]); h=np.where((u>=-1e-4)&(w>=-1e-4)&(u+w<=1.0001),np.fmax(h,z),h)
        return h
    for x in j['nodes']:
        if not x['name'].startswith('Interior'): continue
        for p in j['meshes'][x['mesh']]['primitives']:
            q,A=pos(p['attributes']['POSITION']); T=np.array(x.get('translation',[0,0,0])); h=top(q+T)-.12-T[1]; bad=q[:,1]>h
            if bad.any(): print(' ',x['name'],j['materials'][p['material']]['name'],bad.sum(),'max over',round(float((q[:,1]-h)[bad].max()),2)); q[bad,1]=h[bad]; A['min']=q.min(0).tolist(); A['max']=q.max(0).tolist(); moved+=bad.sum()
    print('points moved',moved)
P=bytearray(); V=j['bufferViews']; own={j['images'][i]['bufferView']:i for i in new}
for k,v in enumerate(V):
    d=B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
    if k in own and own[k] in new:
        q=io.BytesIO(); im=new[own[k]]; al=im.mode=='RGBA' or 'Coach' in sys.argv[1]; im.save(q,'PNG' if al else 'JPEG',**({} if al else dict(quality=88))); d=q.getvalue(); j['images'][own[k]]['mimeType']='image/png' if al else 'image/jpeg'
    P+=b'\0'*(-len(P)%4); v['byteOffset']=len(P); v['byteLength']=len(d); P+=d
P+=b'\0'*(-len(P)%4); j['buffers'][0]['byteLength']=len(P); J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4)
open(sys.argv[2],'wb').write(b'glTF'+struct.pack('<II',2,28+len(J)+len(P))+struct.pack('<I',len(J))+b'JSON'+J+struct.pack('<I',len(P))+b'BIN\0'+P); print(sys.argv[2],len(P)//1024,'KB, replaced',len(new))
