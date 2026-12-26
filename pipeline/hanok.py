# Cuts mapped house outlines (OpenStreetMap, saved from Overpass as JSON with "out geom") into straight wings for viewer/hanok.js.
# usage: hanok.py out.json id lat lon houses.json walls.json [id lat lon houses.json walls.json ...]
import json,math,sys
def rings(e):
    if e['type']=='way':return [e['geometry']]
    return [m['geometry'] for m in e.get('members',[]) if m.get('role')=='outer' and 'geometry' in m]
def inside(P,x,y):
    c=False;j=len(P)-1
    for i in range(len(P)):
        a,b=P[i],P[j]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
        j=i
    return c
def wings(P):
    # direction of the longest side, then the biggest rectangles that fit on a half-metre grid
    k=max(range(len(P)),key=lambda i:math.dist(P[i],P[(i+1)%len(P)]));a=math.atan2(P[(k+1)%len(P)][1]-P[k][1],P[(k+1)%len(P)][0]-P[k][0]);c,s=math.cos(a),math.sin(a)
    Q=[(x*c+y*s,-x*s+y*c) for x,y in P];x0=min(q[0] for q in Q);x1=max(q[0] for q in Q);y0=min(q[1] for q in Q);y1=max(q[1] for q in Q)
    h=.5;n=max(1,round((x1-x0)/h));m=max(1,round((y1-y0)/h));hx=(x1-x0)/n;hy=(y1-y0)/m
    G=[[inside(Q,x0+(i+.5)*hx,y0+(j+.5)*hy) for i in range(n)] for j in range(m)];tot=sum(map(sum,G));out=[];left=tot
    while left>.1*tot and len(out)<6:
        best=(0,);H=[0]*n
        for j in range(m):
            for i in range(n):H[i]=H[i]+1 if G[j][i] else 0
            for i in range(n):
                hh=H[i]
                for w in range(i,n):
                    hh=min(hh,H[w])
                    if not hh:break
                    if hh*(w-i+1)>best[0]:best=(hh*(w-i+1),i,w+1,j+1-hh,j+1)
        if not best[0]:break
        _,i0,i1,j0,j1=best;w,d=(i1-i0)*hx,(j1-j0)*hy
        for j in range(j0,j1):
            for i in range(i0,i1):G[j][i]=False
        left-=best[0]
        if min(w,d)<1.9:continue
        u,v=x0+(i0+i1)/2*hx,y0+(j0+j1)/2*hy;r=a+(math.pi/2 if d>w else 0)
        out.append([round(u*c-v*s,1),round(u*s+v*c,1),round(max(w,d),1),round(min(w,d),1),round(math.degrees(r)%180,1)])
    return out
A=sys.argv[2:];R={}
for q in range(0,len(A),5):
    id,la,lo,H,W=A[q],float(A[q+1]),float(A[q+2]),A[q+3],A[q+4];X=lambda p:((p['lon']-lo)*111320*math.cos(math.radians(la)),(p['lat']-la)*110950);B=[];L=[]
    for e in json.load(open(H,encoding='utf8'))['elements']:
        if e.get('tags',{}).get('building') in('school','fire_station'):continue
        for g in rings(e):
            P=[X(p) for p in g][:-1]
            if len(P)<3:continue
            ar=abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
            if ar<9 or ar>700:continue
            w=wings(P)
            if not w:continue
            t=(e['id']*7919)%100;B.append([1 if ar>115 or len(w)>2 or t<22 else 0]+[round(v*10) for x in w for v in x])   # no map says which roofs are straw: small houses mostly are
    for e in json.load(open(W,encoding='utf8'))['elements']:L.append([round(v*10) for p in e['geometry'] for v in X(p)])
    R[id]={'b':B,'w':L};print(id,len(B),'houses',sum(b[0] for b in B),'tiled',sum((len(b)-1)//5 for b in B),'wings',len(L),'walls')
json.dump(R,open(sys.argv[1],'w'),separators=(',',':'))
