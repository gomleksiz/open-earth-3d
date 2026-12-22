import rasterio,numpy as np; from rasterio.enums import Resampling; from PIL import Image
U='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2026/10/S2B_10SEG_20261015_0_L2A/TCI.tif'
with rasterio.open(U) as d: a=d.read(out_shape=(3,2196,2196),resampling=Resampling.average).transpose(1,2,0)
Image.fromarray(a).save('site/wide.jpg',quality=86)
