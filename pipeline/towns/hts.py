# measured building heights (Google Open Buildings 2.5D Temporal, 2023, CC BY 4.0) for four places
import json,urllib.request as u,re; g=lambda x:json.loads(u.urlopen(x,timeout=25).read())
A='https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o?'; t='';N=[]
while 1:
    r=g(A+'prefix=v1/manifests/&maxResults=1000&fields=nextPageToken,items/name'+t); N+=[i['name'] for i in r['items']]
    if 'nextPageToken' not in r: break
    t='&pageToken='+u.quote(r['nextPageToken'])
print(len(N),N[1:4]); M=[n for n in N if re.search('EPSG_(32718|32616|32617|32618)_2023',n)]; print(len(M),M[:4])
x=g('https://storage.googleapis.com/open-buildings-temporal-data/'+M[0]); print(json.dumps(x)[:1500]); json.dump(M,open('spots/man.json','w'))
