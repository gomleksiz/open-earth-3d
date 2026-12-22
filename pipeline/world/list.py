# lands.json = the first nine + every finished country in out/
import json,os,glob
L=[l for l in json.load(open('../site/lands.json')) if not os.path.exists(f'out/{l["id"]}.json')]; C=dict(peru='South America',japan='Asia')
for l in L: l['c']=C.get(l['id'],'North America')
L=[l for l in L if l['id'] in('canada','usa','peru','cuba','bahamas','florida','alaska','mexico','japan')]
N=dict(sao_tome_and_principe='São Tomé and Príncipe',faeroe_is='Faroe Islands',s_geo_and_the_is='South Georgia',heard_i_and_mcdonald_is='Heard and McDonald Islands',fr_s_antarctic_lands='French Southern Lands',indian_ocean_ter='Australian Indian Ocean Territories',palestine='Palestine',macao='Macao',hong_kong='Hong Kong',dem_rep_congo='DR Congo',macedonia='North Macedonia',russia='Russia',n_cyprus='Northern Cyprus',eswatini='Eswatini',south_korea='South Korea',north_korea='North Korea',laos='Laos',gambia='The Gambia')
IS={'saint_helena','mauritius','maldives','indian_ocean_ter','s_geo_and_the_is','heard_i_and_mcdonald_is','fr_s_antarctic_lands'}
for f in sorted(glob.glob('out/*.json')):
    o=json.load(open(f)); 
    if os.path.exists(f'../site/land/{o["id"]}.jpg'): o['n']=N.get(o['id'],o['n']); o['d']=min(o['d'],5200000 if o['id']!='antarctica' else 7000000); o['r']=min(o['r'],2600000); o['c']='Islands' if o['id'] in IS else o['c']; L.append(o)
import re,unicodedata; slug=lambda s:re.sub(r'\W+','_',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('_'); AD={slug(f['properties']['NAME']):f['properties']['ADMIN'] for f in json.load(open('../peru/ne.json'))['features']}; AD.update(usa='United States of America',macedonia='North Macedonia',dem_rep_congo='Congo (Kinshasa)',guinea_bissau='Guinea Bissau',macao='Macau S.A.R',congo='Congo (Brazzaville)',cote_d_ivoire='Ivory Coast',curacao='Curacao',cook_is='Cook Islands',sao_tome_and_principe='Sao Tome and Principe'); PC={p['c'] for p in json.load(open('../site/places.json'))}
for o in L:
    a=AD.get(o['id']) or o['n']; o.pop('a',None)
    if a!=o['n'] and a in PC: o['a']=a
have={o['n'] for o in L}|{o.get('a') for o in L}; print('places without their own map:',sorted(PC-have))
json.dump(L,open('../site/lands.json','w'),separators=(',',':'),ensure_ascii=False); print(len(L)); print(', '.join(o['n']+' ('+o['c'][:9]+')' for o in L))
