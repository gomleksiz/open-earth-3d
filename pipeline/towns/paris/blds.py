# IGN BD TOPO buildings (Licence Ouverte) -> spots/bld.pkl, same fields as the Overture ones
import json,pickle,shapely,collections; B=[]; seen=set(); why=collections.Counter()
for f in('batiment.json','batiment_5000.json'):
    for r in json.load(open('ign/'+f))['features']:
        p=r['properties']
        if r['id'] in seen: continue
        seen.add(r['id']); g=shapely.force_2d(shapely.geometry.shape(r['geometry'])); c=g.centroid; x,y=(c.x-2.29448)*73350,(c.y-48.85837)*111210
        if p['etat_de_l_objet']!='En service': why['not built']+=1; continue
        if (x*x+y*y<95**2 and p['nature']=='Tour, donjon') or x*x+y*y<72**2: why['tower']+=1; continue
        if (x-586)**2+(y+579)**2<55**2: why['old hall']+=1; continue
        B.append(dict(geometry=shapely.make_valid(g),height=p['hauteur'],num_floors=p['nombre_d_etages'],is_underground=False,**{'class':None},names=None))
print(len(B),dict(why)); pickle.dump({'france':B},open('spots/bld.pkl','wb'))
