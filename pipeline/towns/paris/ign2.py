import subprocess,numpy as np,concurrent.futures as cf
x0,y0=np.load('ign/org.npy')
def get(a):
    Y,i,j=a; f=f'ign/p{Y}_{i}_{j}.jpg'; b=(x0+j*550,y0+2200-(i+1)*550,x0+(j+1)*550,y0+2200-i*550)
    u=f'https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS{Y}&STYLES=normal&CRS=EPSG:2154&BBOX={b[0]},{b[1]},{b[2]},{b[3]}&WIDTH=2750&HEIGHT=2750&FORMAT=image/jpeg'
    return f,subprocess.run(['curl','-s','--retry','3','-m','60','-o',f,'-w','%{http_code} %{size_download}',u],capture_output=True,text=True).stdout
with cf.ThreadPoolExecutor(8) as e: print([r for r in e.map(get,[(2021,i,j) for i in range(4) for j in range(4)]+[(2018,i,j) for i in(2,3) for j in(2,3)]) if not r[1].startswith('200')])
