# glb.py IN.npz ATLAS.png OUT.glb SIZE QUALITY : small GLB, metres, y up, x east, z south, base in the middle at height 0
import sys,json,struct,numpy as np,cv2
z=np.load(sys.argv[1]);X=z['X'];F=z['F'].astype('u4');im=cv2.imread(sys.argv[2]);n=int(sys.argv[4])
if im.shape[0]!=n:im=cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA)
# level ground: fit a gentle plane to the lowest points, take its slope out, and let nothing dip under it
Fi=F.astype(int);xy0=X[:,:2].min(0);cel=((X[:,:2]-xy0)//2).astype(int);W=cel.max(0)+1;ci=cel[:,0]*W[1]+cel[:,1];mn=np.full(W[0]*W[1],1e9);np.minimum.at(mn,ci,X[:,2]);k=np.nonzero(mn<1e8)[0];Q=np.c_[(k//W[1]+.5)*2+xy0[0],(k%W[1]+.5)*2+xy0[1],np.ones(len(k))];zq=mn[k];rng=np.random.default_rng(0);best=(-1,None)
for _ in range(3000):
    s=rng.choice(len(k),3,replace=False)
    try:p=np.linalg.solve(Q[s],zq[s])
    except np.linalg.LinAlgError:continue
    if np.hypot(p[0],p[1])>.12:continue
    r=zq-Q@p;n_=(np.abs(r)<.35).sum()-.3*(r<-1.5).sum()
    if n_>best[0]:best=(n_,p)
p=best[1];r=zq-Q@p;g=np.abs(r)<.5;p=np.linalg.lstsq(Q[g],zq[g],rcond=None)[0];print('ground slope %',(100*np.hypot(p[0],p[1])).round(1),'ground cells',g.sum(),'of',len(k))
h=np.maximum(X[:,2]-(X[:,0]*p[0]+X[:,1]*p[1]+p[2]),.04)   # height over the sloping ground: used for the fade; the building itself stays upright
# outline of the piece, and how far each corner is from its edge (the edge fades out)
C=.25;wh=(np.ptp(X[:,:2],axis=0)/C).astype(int)+9;px=((X[:,:2]-xy0)/C+4);ms=np.zeros((wh[1],wh[0]),'uint8');cv2.fillPoly(ms,[t_ for t_ in np.round(px[Fi]).astype(np.int32)],255) if 0 else [cv2.fillConvexPoly(ms,q_,255) for q_ in np.round(px[Fi]).astype(np.int32)]
ms=cv2.morphologyEx(ms,cv2.MORPH_CLOSE,np.ones((13,13),'uint8'));cs=cv2.findContours(ms,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];big=max(cs,key=cv2.contourArea);ms[:]=0;cv2.drawContours(ms,[big],-1,255,-1);ms=cv2.copyMakeBorder(ms,1,1,1,1,cv2.BORDER_CONSTANT)[1:-1,1:-1];ds=cv2.distanceTransform(ms,cv2.DIST_L2,5)*C
import os
BL=float(os.environ.get('BL','0'))
if BL:   # land that is higher than the land around it: lean it down to the edge like a hillside
    g_=np.full((W[0],W[1]),1e9,'f4').ravel();np.minimum.at(g_,ci,h.astype('f4'));g_=g_.reshape(W[0],W[1]);hv_=(g_<1e8).astype('f4');e_=cv2.erode(np.where(hv_>0,g_,1e3).astype('f4'),np.ones((5,5)));ok_=(e_<900).astype('f4');b_=cv2.GaussianBlur(np.where(ok_>0,e_,0).astype('f4'),(0,0),2)/np.maximum(cv2.GaussianBlur(ok_,(0,0),2),1e-3)
    gx=((X[:,1]-xy0[1])/2-.5).astype('f4');gy=((X[:,0]-xy0[0])/2-.5).astype('f4');gv=cv2.remap(b_,gx.reshape(-1,1),gy.reshape(-1,1),1,borderMode=cv2.BORDER_REPLICATE).ravel() if len(gx)<32000 else np.concatenate([cv2.remap(b_,gx[i:i+30000].reshape(-1,1),gy[i:i+30000].reshape(-1,1),1,borderMode=cv2.BORDER_REPLICATE).ravel()for i in range(0,len(gx),30000)])
    w_=np.clip(1-ds[px[:,1].astype(int),px[:,0].astype(int)]/BL,0,1);w_=w_*w_*(3-2*w_);h=np.maximum(h-w_*gv,.04);print('edge was up to',(gv*(w_>.8)).max().round(1),'m high')
GR=float(os.environ.get('GR','0'));base=h
if GR:   # hilly land: keep its real shape, and tell the map how the ground goes (lowest ground around every GR metres, over the sloping plane)
    q_=np.linalg.lstsq(Q,zq,rcond=None)[0]
    for _ in range(12):r_=zq-Q@q_;w_=np.where(r_>1.5,.15,1);q_=np.linalg.lstsq(Q*w_[:,None],zq*w_,rcond=None)[0]
    p=q_;h=X[:,2]-(X[:,0]*p[0]+X[:,1]*p[1]+p[2]);g_=np.full(W[0]*W[1],1e3,'f4');np.minimum.at(g_,ci,h.astype('f4'));g_=g_.reshape(W[0],W[1]);g_=cv2.medianBlur(np.where(g_>900,50,g_).astype('f4'),3);g_[g_>45]=1e3
    lo2=cv2.erode(g_,np.ones((2*int(GR/2)+1,)*2),borderValue=1e3);nx,ny=int(np.ceil(W[0]*2/GR))+1,int(np.ceil(W[1]*2/GR))+1;ii=np.minimum(np.arange(nx)*GR/2,W[0]-1).astype(int);jj=np.minimum(np.arange(ny)*GR/2,W[1]-1).astype(int);gg=lo2[np.ix_(ii,jj)]
    bad=gg>900
    while bad.any():   # past the edge: carry on with the nearest ground
        v_=np.where(bad,0,gg);n_=cv2.blur(v_,(3,3),borderType=cv2.BORDER_CONSTANT);m_=cv2.blur((~bad).astype('f4'),(3,3),borderType=cv2.BORDER_CONSTANT);t_=bad&(m_>0);gg=np.where(t_,n_/np.maximum(m_,1e-6),gg);bad&=~t_
    gg=gg-.2;mx,my=np.ptp(X[:,:2],axis=0)/2;at_=lambda x,y:cv2.remap(gg.astype('f4'),np.atleast_2d(y/GR).astype('f4'),np.atleast_2d(x/GR).astype('f4'),1,borderMode=cv2.BORDER_REPLICATE).ravel()
    s_=at_(mx,my)[0];gg-=s_;h=h-s_;base=h-np.concatenate([at_(X[i:i+30000,0]-xy0[0],X[i:i+30000,1]-xy0[1])for i in range(0,len(X),30000)]);print('ground grid',gg.shape,gg.min().round(1),gg.max().round(1),'under the model by',np.percentile(base,[0,1,5,50]).round(1))
al=np.clip((ds[px[:,1].astype(int),px[:,0].astype(int)]-.15)/3,0,1);al=np.maximum(al,np.clip((base-(3.5 if GR else 1.2))/1.,0,1))
mid=(X[:,:2].min(0)+X[:,:2].max(0))/2;P=np.c_[X[:,0]-mid[0],h+(X[:,0]-mid[0])*p[0]+(X[:,1]-mid[1])*p[1],-(X[:,1]-mid[1])]
pol=max(cv2.findContours((ds>2).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea);pol=cv2.approxPolyDP(pol,5,True).reshape(-1,2);pol=((pol-4)*C+xy0-mid).round(1)
ctr=(P.min(0)+P.max(0))/2;sc=np.abs(P-ctr).max();q=np.round((P-ctr)/sc*32767).astype('<i2');GM=2.5
uv=np.round(np.clip(z['UV'],0,1)*65535).astype('<u2');co=np.round(np.clip(z['G']/GM,0,1)*255).astype('uint8')
V=P[F.astype(int)];N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);
# order corners by first use (friendlier to gzip and the graphics card)
u,first=np.unique(F.ravel(),return_index=True);o=u[np.argsort(first)];r=np.empty(len(P),'u4');r[o]=np.arange(len(o));F=r[F];q,uv,co,al=q[o],uv[o],co[o],al[o]
pad=lambda b:b+b'\0'*(-len(b)%4)
bs=[pad(np.c_[q,np.zeros(len(q),'<i2')].astype('<i2').tobytes()),pad(uv.tobytes()),pad(np.c_[co,np.round(al*255).astype('uint8')].tobytes()),pad(F.astype('<u4').tobytes()),pad(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,int(sys.argv[5])])[1].tobytes())]
of=np.r_[0,np.cumsum([len(b) for b in bs])];bv=[{'buffer':0,'byteOffset':int(of[i]),'byteLength':len(b),**({'byteStride':[8,4,4][i],'target':34962} if i<3 else {'target':34963} if i==3 else {})} for i,b in enumerate(bs)]
lon=float(z['o'][0]+mid[0]/(111320*np.cos(np.radians(z['o'][1]))));lat=float(z['o'][1]+mid[1]/110574)
J={'asset':{'version':'2.0','generator':'open-earth-3d photogrammetry'},'extensionsUsed':['KHR_mesh_quantization','KHR_materials_unlit','EXT_texture_webp'],'extensionsRequired':['KHR_mesh_quantization','EXT_texture_webp'],'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'translation':ctr.tolist(),'scale':[float(sc)]*3}],
'meshes':[{'primitives':[{'attributes':{'POSITION':0,'TEXCOORD_0':1,'COLOR_0':2},'indices':3,'material':0}]}],'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},'alphaMode':'BLEND','extensions':{'KHR_materials_unlit':{}}}],
'textures':[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':0}}}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'images':[{'bufferView':4,'mimeType':'image/webp'}],
'accessors':[{'bufferView':0,'componentType':5122,'normalized':True,'count':len(q),'type':'VEC3','min':(q.min(0)/1).tolist(),'max':(q.max(0)/1).tolist()},{'bufferView':1,'componentType':5123,'normalized':True,'count':len(q),'type':'VEC2'},{'bufferView':2,'componentType':5121,'normalized':True,'count':len(q),'type':'VEC4'},{'bufferView':3,'componentType':5125,'count':int(F.size),'type':'SCALAR'}],
'bufferViews':bv,'buffers':[{'byteLength':int(of[-1])}],'extras':{'gain':GM,'lat':lat,'lon':lon}}
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);B=b''.join(bs)
open(sys.argv[3],'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+B)
print('lat lon',lat,lon,'size m',np.ptp(P,0).round(1),'parts KB',[len(b)//1024 for b in bs])

if len(sys.argv)>6:json.dump({'y':round(lat,7),'x':round(lon,7),'h':round(float(P[:,1].max()),1),'g':[round(float(p[0]),4),round(float(p[1]),4)],'p':pol.tolist(),**({'gr':dict(s=GR,w=gg.shape[0],x=round(float(-mx),1),y=round(float(-my),1),z=round(float(gg.min()),1),d=__import__('base64').b64encode(np.round((gg.T-gg.min())*10).clip(0,255).astype('u1').tobytes()).decode())}if GR else{})},open(sys.argv[6],'w'));print('outline',len(pol),'corners')
