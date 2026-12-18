"""A north-up locator for the orthographic scroll. Pixel centres = projected DSM posts."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import cos,sin,radians
import numpy as np
import subprocess
ivory='#f8f2df';ink='#193e40';red='#a33c28';muted='#5b6a60';gold='#fbe8a6'
w,h=3040,3040
im=Image.new('RGB',(w,h),ivory)
d=ImageDraw.Draw(im,'RGBA')
@lru_cache(None)
def face(px,style):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+style+'.ttc',px,index=2)
def label(x,y,word,size,col=ink,anchor='mm',f='SansCJK-Regular',halo=0,edge=ivory):
    d.text((x,y),word,fill=col,font=face(size,f),stroke_width=halo,stroke_fill=edge,anchor=anchor)
song='SerifCJK-Bold';hei='SansCJK-Bold'
def xy(e,n):return 1520+e/0.03,1510-n/0.03
col=np.fromfile('data/ink.bin','u1').reshape(2401,2801,4)
image=Image.fromarray(col[:,:,:3])
im.paste(image,(120,310))
d.rectangle([120,310,2920,2710],outline=ink,width=3)
# Publication masthead
d.rounded_rectangle((120,78,243,203),radius=9,fill=red)
for j,c in enumerate('江山圖錄'):
    label(153+j%2*58,107+j//2*58,c,51,ivory,f=song)
label(295,134,'庐山、鄱阳湖与长江',104,anchor='lm',f=song)
label(2920,103,'千 里 江 山 图     /     江 西   ·   九 江',44,anchor='rm',f=song)
label(2920,179,'84 × 72 km       •       116.10° E     29.51° N',39,muted,'rm')
d.line((120,239,2920,239),fill=muted,width=2)
# WGS84 graticule transformed into the local metric CRS
crs='+proj=tmerc +lon_0=116.1 +lat_0=29.51 +k=1 +datum=WGS84 +units=m +no_defs'
def project(coords):
    table=''.join(f'{x} {y}\n' for x,y in coords)
    rows=subprocess.check_output(['gdaltransform','-s_srs','EPSG:4326','-t_srs',crs],input=table,text=True)
    return [xy(float(a)/1000,float(b)/1000) for a,b,c in (r.split() for r in rows.splitlines())]
for lon in (115.8,116,116.2,116.4):
    pts=project([(lon,lat) for lat in np.linspace(29.833,29.186,65)])
    d.line(pts,fill=(253,246,217,92),width=2)
    label(pts[0][0],271,f'{lon:.1f}° E',33,muted)
for lat in (29.2,29.4,29.6,29.8):
    pts=project([(lon,lat) for lon in np.linspace(115.669,116.531,66)])
    d.line(pts,fill=(253,246,217,92),width=2)
    label(59,pts[0][1],f'{lat}°',33,muted)
    label(2980,pts[-1][1],f'{lat}°',33,muted)
def landmark(e,n,s,px):
    label(*xy(e,n),s,px,ink,f=song,halo=6)
landmark(-25.5,28.5,'长   江',76)
landmark(-11.7,21.15,'九 江',64)
landmark(-11.95,5.5,'庐  山',98)
landmark(11.2,20,'湖 口',57)
landmark(-.9,-21,'鄱 阳 湖',84)
# Confluence, summit, scroll's line of sight
def dot(e,n,c=red):
    x,y=xy(e,n)
    d.ellipse((x-18,y-18,x+18,y+18),fill=c,outline=ivory,width=5)
def path(pts,c=red,width=6):
    for a,b in [(ivory,width+8),(c,width)]:
        d.line([xy(*p) for p in pts],fill=a,width=b,joint='curve')
def note(x,y,s,side='lm',size=49):
    label(*xy(x,y),s,size,red,side,hei,5)
path([(-14.04,-1.02),(-20.3,-4.15),(-22,-4.15)])
dot(-14.04,-1.02)
note(-22.6,-4.15,'网格最高点  1,470 m','rm')
path([(10.85,26.95),(16,29),(17.4,29)])
dot(10.85,26.95)
note(18,29,'江湖交汇')
a=radians(28)
def axial(t,r=0):
    return -8.5+t*cos(a)+r*sin(a),3.75-t*sin(a)+r*cos(a)
path([axial(23),axial(0),axial(1.56,-.62),axial(0),axial(1.56,.62)],width=10)
dot(*axial(23))
note(12.9,-7.1,'长卷视向   298°')
x,y=xy(37.6,30)
d.ellipse((x-92,y-142,x+92,y+142),fill=(250,243,220,228))
label(x,y-83,'北',45,ink,f=song)
d.polygon([(x,y-44),(x-41,y+89),(x,y+60),(x+41,y+89)],fill=ink)
d.polygon([(x,y-28),(x+34,y+80),(x,y+54)],fill=red)
# Scale bar
x,y=xy(-37.8,-32)
d.rounded_rectangle((x-55,y-90,x+636,y+60),18,fill=(250,243,220,224))
for i in range(3):
    q=x+i*500/3
    d.rectangle((q,y,q+500/3,y+23),ink if i%2==0 else ivory,outline=ink,width=3)
for i,s in enumerate(['0','5','10','15 km']):
    label(x+i*500/3,y-41,s,37,f=hei)
d.line((120,2772,2920,2772),fill=muted,width=2)
label(120,2850,'方位按投影格网北计。红箭头示意从东南偏东望向庐山，长卷右端朝北偏东。',47,anchor='lm',f=song)
label(120,2950,'地表高程   Copernicus DEM GLO-30      /      永久水体   ESA WorldCover 2021      /      当代地貌，青绿设色',39,muted,'lm')
im.save('images/Orientation.jpg',quality=93,subsampling=0)
im.resize((1000,1000),Image.Resampling.LANCZOS).save('checks/chart.jpg',quality=95)
