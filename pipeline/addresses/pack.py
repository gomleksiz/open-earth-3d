# street addresses for the search box: one file per place, streets then [number, x, y] in 1e-5 degrees as steps
import pickle,json,collections,re,os,math
X=pickle.load(open('addr/a.pkl','rb')); FREE=('PDDL-1.0','LicenseRef-Public-Domain-US','LicenseRef-Public-Domain-US-FL-Law','LicenseRef-Public-Domain-US-CA-Law'); N={'sf':'San Francisco, California','alaska':'Sitka, Alaska','florida':'Key West, Florida','usa':'Kitty Hawk, North Carolina'}; out='site/addr'; os.makedirs(out,exist_ok=True)
for z,nm in N.items():
    S=collections.defaultdict(dict)
    for a,num,st,pc,x,y,src,lic in X:
        if a!=z or lic not in FREE or not num or not st or (z=='sf' and 'san_francisco' not in src): continue
        st=re.sub(r'\s+',' ',st).strip(); st=' '.join(w.capitalize() if len(w)>2 and w.isupper() or st.isupper() else w for w in st.split(' ')); st=re.sub(r"(\d+)(St|Nd|Rd|Th)\b",lambda m:m[1]+m[2].lower(),st); st=re.sub(r"'S\b","'s",st); st=re.sub(r'^0+(?=\d)','',st); num=re.sub(r'\s+',' ',num.strip()); S[st].setdefault(num,(x,y,pc))
    o=[];n=0
    for st in sorted(S):
        L=sorted(S[st].items(),key=lambda e:(int((re.match(r'\d+',e[0]) or ['0'])[0]),e[0])); px=py=0;r=[]
        for num,(x,y,pc) in L:
            a,b=round(x*1e5),round(y*1e5); r+=[int(num) if num.isdigit() else num,a-px,b-py]; px,py=a,b; n+=1
        o.append([st,r])
    json.dump({'n':nm,'s':o},open(f'{out}/{z}.json','w'),separators=(',',':')); print(z,n,len(o),os.path.getsize(f'{out}/{z}.json')//1024,'KB',o[len(o)//2][0],o[0][0])
