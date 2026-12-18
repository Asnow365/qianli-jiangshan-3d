"""Reproject the painting to WGS84 for a ground overlay, not a flat stretch between corners."""
import numpy as np
import subprocess,zipfile,io,json,math
from pathlib import Path
from PIL import Image
from xml.etree import ElementTree as ET
from html import escape
from mesh import DEM,LC
from tour import cruise
crs='+proj=tmerc +lon_0=116.1 +lat_0=29.51 +k=1 +datum=WGS84 +units=m +no_defs'
def gdal(prog,*args):
    return subprocess.check_output([prog,*map(str,args)],text=True)
gdal('gdal_translate','-q','-a_srs',crs,'-a_ullr',-42015,36015,42015,-36015,
     '-co','COMPRESS=DEFLATE','-mo','COPYRIGHT='+DEM+' '+LC,'data/stone.jpg','data/relief.tif')
W,S,E,N=115.665,29.184,116.535,29.835
nx,ny=2900,2412
gdal('gdalwarp','-q','-overwrite','-t_srs','EPSG:4326','-te',W,S,E,N,'-ts',nx,ny,'-r','bilinear','-dstalpha','data/relief.tif','data/geographic.tif')
info=json.loads(gdal('gdalinfo','-json','data/geographic.tif'))
assert np.allclose(info['geoTransform'],[W,(E-W)/nx,0,N,0,(S-N)/ny])
im=Image.open('data/geographic.tif')
assert im.mode=='RGBA' and im.size==(nx,ny)
png=io.BytesIO();im.save(png,format='PNG')
def wgs(pts):
    buf=''.join(f'{x} {y}\n' for x,y in pts)
    res=subprocess.check_output(['gdaltransform','-s_srs',crs,'-t_srs','EPSG:4326'],input=buf,text=True)
    return [tuple(map(float,row.split()[:2])) for row in res.splitlines()]
def line(points):
    return ' '.join(f'{x:.8f},{y:.8f},0' for x,y in wgs(points))
path=[]
for j in range(91):
    x,y,z,d,a,b,f=cruise(j/90)
    r=d*math.cos(math.radians(b))
    path.append((x+r*math.sin(math.radians(a)),-z-r*math.cos(math.radians(a))))
test=wgs([(-14040,-1020),(0,0)])
assert np.allclose(test,[(115.95520646,29.50071908),(116.10,29.51)],rtol=0,atol=1e-7)
assert all(W<x<E and S<y<N for x,y in wgs(path))
assert all(im.getpixel((int((x-W)*nx/(E-W)),int((N-y)*ny/(N-S))))[-1]==255 for x,y in test)
doc=f'''<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
<Document>
 <name>庐山鄱湖 · 千里江山图</name>
 <description>现代地表晕渲，青绿设色。水域为 2021 年常年水体。{escape(DEM+' '+LC+' (CC BY 4.0) https://doi.org/10.5281/zenodo.7254221')}</description>
 <Style id="red"><LineStyle><color>ff2635ac</color><width>3</width></LineStyle></Style>
 <Style id="cream"><LineStyle><color>ffd2faff</color><width>3</width></LineStyle></Style>
 <GroundOverlay>
  <name>青绿山水覆图</name>
  <Icon><href>jiangshan.png</href></Icon>
  <LatLonBox><north>{N}</north><south>{S}</south><east>{E}</east><west>{W}</west></LatLonBox>
 </GroundOverlay>
 <Placemark><name>60 米网格最高点 · 1470 米</name><Point><coordinates>{line([(-14040,-1020)])}</coordinates></Point></Placemark>
 <Placemark><name>长卷视线 · 298°</name><styleUrl>#red</styleUrl><LineString><tessellate>1</tessellate><coordinates>{line([(-8500+23000*math.cos(math.radians(28)),3750-23000*math.sin(math.radians(28))),(-8500,3750)])}</coordinates></LineString></Placemark>
 <Placemark><name>沿湖入江 · 游览相机地面轨迹</name><styleUrl>#cream</styleUrl><LineString><tessellate>1</tessellate><coordinates>{line(path)}</coordinates></LineString></Placemark>
</Document>
</kml>'''
with zipfile.ZipFile('Lushan.kmz','w',zipfile.ZIP_DEFLATED) as z:
    for name,payload in [('doc.kml',doc.encode()),('jiangshan.png',png.getvalue())]:
        z.writestr(zipfile.ZipInfo(name),payload,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile('Lushan.kmz') as z:
    assert z.testzip() is None
    k=ET.fromstring(z.read('doc.kml'))
    assert k.find('.//{*}href').text in z.namelist() and len(k.findall('.//{*}Placemark'))==3
    assert len(k.findall('.//{*}coordinates')[-1].text.split())==91
    print('KMZ ok',len(png.getvalue()),test)
