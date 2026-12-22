# typical week from Paris's permanent road counters (ODbL), 1 Nov to 21 Dec 2026, by weekday and hour (UTC), around the tower
import subprocess,json,concurrent.futures as cf
U='https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-permanents/records'; W="within_distance(geo_point_2d,geom'POINT(2.29448 48.85837)',1450m)"
def q(**k):
    a=['curl','-s','--retry','2','-m','50','-G',U]
    for n,v in k.items(): a+=['--data-urlencode',f'{n}={v}']
    return json.loads(subprocess.run(a,capture_output=True,text=True).stdout)
S=[]; o=0
while True:
    r=q(select='iu_ac,libelle,geo_shape,etat_barre',where=W+" and t_1h=date'2026-12-21T17:00:00Z'",limit=100,offset=o)['results']; S+=r; o+=100
    if len(r)<100: break
print('counters',len(S))
def day(w):
    d=[]
    for h in range(0,24,6):
        r=q(select='avg(q) as q,avg(k) as k,count(*) as n',group_by="iu_ac,date_format(t_1h,'HH') as h",where=W+f" and t_1h>=date'2026-11-01' and date_format(t_1h,'e')='{w}' and hour(t_1h)>={h} and hour(t_1h)<{h+6}",limit=2000)
        if 'results' not in r: print(w,h,str(r)[:300]); return w,d
        d+=r['results']
    return w,d
with cf.ThreadPoolExecutor(4) as e: D=dict(e.map(day,range(1,8)))
print({k:len(v) for k,v in D.items()},D[1][:2]); json.dump(dict(s=S,d=D),open('raw.json','w'))
