# settings of the area being built: area.json in the work folder (default: central San Francisco)
import json,os
D=dict(name="central San Francisco",cx=551210,cy=4181480,half=1845,lean=[-.17,.05],lidar=["CA_SanFrancisco_1_B23"])     # photo centre (UTM 10N) and half width, photo lean per metre of height
for p in("area.json","../../area.json"):
    if os.path.exists(p): D.update(json.load(open(p))); break

# the one map frame everything uses: metres east and north of 37.7793, -122.4184, as the lidar is stored (web mercator, scaled) <-> UTM 10N photo coordinates
def _t(a,b):
    from pyproj import Transformer; return Transformer.from_crs(a,b,always_xy=True)
def _o():
    import math; return (*_t(4326,3857).transform(-122.4184,37.7793),1/math.cos(math.radians(37.7793)))
def en2utm(e,n): x,y,s=_o(); return _t(3857,32610).transform(x+e*s,y+n*s)
def utm2en(u,v): x,y,s=_o(); a,b=_t(32610,3857).transform(u,v); return (a-x)/s,(b-y)/s
