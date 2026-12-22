import rasterio,numpy as np
from rasterio.windows import from_bounds
from pyproj import Transformer
from PIL import Image
U='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2026/10/S2B_10SEG_20261015_0_L2A/'
x,y=Transformer.from_crs(4326,32610,always_xy=True).transform(-122.4184,37.7793); h=5120
with rasterio.open(U+'TCI.tif') as d:
    print(d.shape,d.bounds,(x,y)); w=from_bounds(x-h,y-h,x+h,y+h,d.transform)
    a=d.read(window=w,boundless=True,fill_value=0).transpose(1,2,0)
print(a.shape,(a==0).all(2).mean()); Image.fromarray(a).save('sf/s2.png')
