# collect packed tiles -> site/city/*, site/tiles.json
import json,glob,os,shutil
os.makedirs('site/city',exist_ok=True); o=[]
for d in sorted(glob.glob('tiles/*/site/city.json')+glob.glob('gg/tiles/*/site/city.json')+glob.glob('alc/tiles/*/site/city.json')):
    n=d.split('/')[-3]; i,j=map(int,n.split('_')); q=d[:-9]; o.append(dict(i=i,j=j,m=json.load(open(d)))); shutil.copy(q+'city-data.json',f'site/city/{n}.json'); shutil.copy(q+'city.jpg',f'site/city/{n}.jpg')
json.dump(o,open('site/tiles.json','w'),separators=(',',':')); print(len(o),'tiles; trees',sum(t['m']['trees'] for t in o),'building triangles',sum(t['m']['btri'] for t in o))
