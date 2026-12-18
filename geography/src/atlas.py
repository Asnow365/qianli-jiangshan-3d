"""Build one offline viewer. Two lossless 8-bit channels hold the height to 5 cm precision."""
import numpy as np
import subprocess
import json,base64,io
from pathlib import Path
from PIL import Image
from tour import cruise
from mesh import DEM,LC
def data(b):return base64.b64encode(b).decode()
def jpeg(p,w):
    f=io.BytesIO()
    im=Image.open(p)
    im.thumbnail((w,w),Image.Resampling.LANCZOS)
    im.save(f,format='JPEG',quality=88)
    return data(f.getvalue())
h=np.fromfile('data/raster.bin','<f4').reshape(2401,2801)[::2,::2]
val=np.rint((h+90)*20).astype('u2')
assert np.max(abs(val/20-90-h))<.026
m=np.fromfile('data/ink.bin','u1').reshape(2401,2801,4)[::2,::2,3]
pix=np.dstack([val>>8,val&255,m]).astype('u1')
f=io.BytesIO()
Image.fromarray(pix).save(f,format='PNG')
s=Path('src/atlas.html').read_text()
crs='+proj=tmerc +lon_0=116.1 +lat_0=29.51 +k=1 +datum=WGS84 +units=m +no_defs'
# Inverse projection lookup. Bilinear interpolation on a 3 km lattice.
pts=''.join(f'{x} {y}\n' for y in range(36000,-36001,-3000) for x in range(-42000,42001,3000))
geo=subprocess.check_output(['gdaltransform','-s_srs',crs,'-t_srs','EPSG:4326'],input=pts,text=True)
coords=[list(map(float,row.split()[:2])) for row in geo.splitlines()]
for key,v in dict(COORD=json.dumps(coords),ROUTE=json.dumps([np.round(cruise(j/900),4).tolist() for j in range(901)],separators=(',',':')),DEM=DEM,LC=LC,HEIGHT=data(f.getvalue()),PAINT=data(Path('data/stone.jpg').read_bytes()),SMALL=jpeg('data/stone.jpg',460),COVER=jpeg('images/Poyang.jpg',1560)).items():
    assert '@'+key+'@' in s
    s=s.replace('@'+key+'@',v)
Path('Lushan.html').write_text(s)
