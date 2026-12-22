# driving line of Highway 101 over the Golden Gate Bridge -> site/roads.json: points [east, north, up] every 10 m, south to north. Run in the Golden Gate work folder.
# hand-traced from the aerial photo on the ground, measured from the lidar on the raised decks, and the bridge model's own road surface in between
import json,sys,os,glob,numpy as np; from scipy import ndimage as nd
S=[(-4679,2749),(-4763,2816),(-4830,2887),(-4897.5,2963),(-4960,3034),(-5023.5,3114),(-5085,3185),(-5123.5,3220),(-5137,3240),(-5149.5,3260),(-5160,3280),(-5169,3300),(-5176,3320),(-5181.5,3340)]
N=[(-5399,5660),(-5401,5680),(-5403,5700),(-5405,5720),(-5408,5740),(-5412.5,5760),(-5417,5780),(-5424.5,5800),(-5433.5,5820),(-5444,5840),(-5456,5860),(-5470,5880),(-5498,5917),(-5599,5992),(-5699,6081),(-5778,6188)]
P=np.array(S+N,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.arange(0,L[-1],10); E=np.stack([np.interp(s,L,P[:,k]) for k in(0,1)],1); E=nd.gaussian_filter1d(E,2.5,axis=0,mode='nearest')
t=np.radians(-9); x=E[:,0]*np.cos(t)-E[:,1]*np.sin(t); y=E[:,0]*np.sin(t)+E[:,1]*np.cos(t); z=np.full(len(E),np.nan); G={}
for k in range(len(E)):
    i,j=int(np.round(x[k]/460)),int(np.round(y[k]/460)); f=f'tiles/{i}_{j}/sf/g.npz'
    if not os.path.exists(f): continue
    if (i,j) not in G: g=np.load(f); G[i,j]=(g['dtm'],g['dsm'],g['deck'])
    a,b=int((250-y[k]+460*j)/.25),int((x[k]-460*i+250)/.25); q=np.s_[a-12:a+13,b-12:b+13]; d,h,m=[v[q] for v in G[i,j]]; z[k]=(np.median(h[m]) if m.mean()>.3 else np.median(d))-19.303-(i*i+j*j)*460*460/2/6371000
al=((E[:,0]+5291.75)*np.sin(np.radians(-5.34))+(E[:,1]-4505.5)*np.cos(np.radians(5.34)))      # metres along the bridge from its middle, north positive
on=abs(al)<1150; A=np.arange(0,1201,150); H=[75.25,75.03,74.03,72.26,69.67,67.25,65.6,64.2,63.4]; zb=np.interp(abs(al),A,H)-22.1+.00234*al
for a in(-1153,1153): k=np.argmin(abs(al-a)); print('join',a,'road',np.round(z[k-3:k+4],1),'bridge',np.round(zb[k-3:k+4],1))
z=np.where(on,zb,z); z=np.interp(s,s[~np.isnan(z)],z[~np.isnan(z)]); z=nd.gaussian_filter1d(z,1.5,mode='nearest'); print('length',s[-1],'max slope',abs(np.diff(z)/10).max().round(3),'z',z.min().round(1),z.max().round(1))
json.dump([dict(name='Highway 101, Golden Gate Bridge',speed=20,lanes=[4.6,7.7],trucks=9,cars=5,p=np.round(np.c_[E,z],2).ravel().tolist())],open(sys.argv[1],'w'),separators=(',',':'))
