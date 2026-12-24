import zipfile,sys,json,os
from PIL import Image
d=sys.argv[1];z=zipfile.ZipFile(d+'/z.zip');assert all('..' not in n and n[0]!='/' for n in z.namelist());z.extractall(d,[n for n in z.namelist() if '/3_dense' not in n])
r=[d+'/'+n for n in os.listdir(d) if os.path.isdir(d+'/'+n)][0];s=json.load(open(r+'/2_sfm/sfm.json'));I=s['intrinsics'];fs=sorted(os.listdir(r+'/1_uav_images'))
gps=0;sz={}
for f in fs:
    im=Image.open(r+'/1_uav_images/'+f);sz[im.size]=sz.get(im.size,0)+1;gps+=4 in im.getexif().get_ifd(0x8825)
print(r,'poses',len(s['poses']),'photos',len(fs),'gps',gps,sz,[(i['width'],i['height'],i['type'],i['pxFocalLength'][:7] if isinstance(i['pxFocalLength'],str) else i['pxFocalLength'],i.get('distortionParams')) for i in I],'views' in s and s['views'][0])
