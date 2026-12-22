# towns.json = the first ten + every town built from spots.json
import json,os
S=json.load(open('tw/spots.json')); K=json.load(open('tw/style.json')); N={l['id']:l['n'] for l in json.load(open('site/lands.json'))}; old=json.load(open('site/towns.json')); keep=[t for t in old if 'st' not in t]; L=[]
for k,(n,la,lo) in S.items():
    if not os.path.exists(f'site/spot/{k}.bin'): continue
    c=N.get(k,k); t=dict(id=k,n=n if n.lower()==c.lower() else f'{n}, {c}',c=c,y=la,x=lo,st=K[k]['st'],src=('Heights: Google Open Buildings 2.5D (CC BY 4.0) and OpenStreetMap' if os.path.exists(f'tw/d/{k}_h.npy') else 'Heights: OpenStreetMap where mapped, the rest estimated')+' | Trees: Meta and WRI (CC BY 4.0) | Ground: Copernicus Sentinel-2 and DEM')
    if K[k]['look'].get('left'): t['lh']=1
    L.append(t)
json.dump(keep+L,open('site/towns.json','w'),separators=(',',':'),ensure_ascii=False); print(len(keep),'+',len(L))
