# settings of the area being built: area.json in the work folder (default: central San Francisco)
import json,os
D=dict(name="central San Francisco",cx=551210,cy=4181480,half=1845,lean=[-.17,.05],lidar=["CA_SanFrancisco_1_B23"])     # photo centre (UTM 10N) and half width, photo lean per metre of height
for p in("area.json","../../area.json"):
    if os.path.exists(p): D.update(json.load(open(p))); break
