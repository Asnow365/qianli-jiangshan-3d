import struct,json
import numpy as np
from pathlib import Path
from scipy.ndimage import map_coordinates
from tour import cruise
import math
from subprocess import check_output
with open('Lushan.glb','rb') as f:
    magic,ver,size,length,tag=struct.unpack('<4sIII4s',f.read(20))
    assert (magic,ver,tag)==(b'glTF',2,b'JSON') and size==Path(f.name).stat().st_size
    doc=json.loads(f.read(length)); assert len(doc['meshes'])==len(doc['meshes'][0]['primitives'])==1
    assert struct.unpack('<I4s',f.read(8))[1]==b'BIN\0'
    data=f.read()
def field(index,c,k='<f4'):
    item=doc['accessors'][index]
    start=doc['bufferViews'][item['bufferView']]['byteOffset']
    return np.frombuffer(data,dtype=k,count=item['count']*c,offset=start).reshape(-1,c)
mesh=field(0,3).reshape(1201,1401,3)
assert np.array_equal(mesh[0,:,0],np.arange(-42000,42001,60))
assert np.array_equal(mesh[:,0,2],np.arange(-36000,36001,60))
assert np.array_equal(np.fromfile('data/raster.bin','<f4').reshape(2401,2801)[::2,::2],mesh[:,:,1])
assert np.max(np.abs(np.linalg.norm(field(1,3),axis=1)-1))<1e-5
idx=field(3,1,'<u4').reshape(-1,3)
assert idx.max()==1682600 and len(idx)==3360000
cam=field(5,3)
assert len(cam)==901
print('Interior DSM range in metres:',mesh[:,:,1].min(),mesh[:,:,1].max())
h=map_coordinates(mesh[:,:,1],[600+cam[:,2]/60,700+cam[:,0]/60],order=1,mode='nearest')
inside=(np.abs(cam[:,2])<=36000)&(np.abs(cam[:,0])<=42000)
print('Camera minimum clearance',min((cam[:,1]-h)[inside]),'inside',sum(inside))
assert inside.all() and min((cam[:,1]-h)[inside])>250
print('Corners and peak in WGS84')
z,x=np.unravel_index(mesh[:,:,1].argmax(),mesh.shape[:2])
crs='+proj=tmerc +lon_0=116.1 +lat_0=29.51 +k=1 +datum=WGS84 +units=m +no_defs'
control=[(-42000,36000),(42000,36000),(-42000,-36000),(42000,-36000),(x*60-42000,36000-z*60)]
for e,n in control:
    cmd=['gdaltransform','-s_srs',crs,'-t_srs','EPSG:4326']
    result=check_output(cmd,input=f'{e} {n}\n',text=True)
    reverse=check_output(cmd+['-i'],input=result,text=True)
    assert np.hypot(*(np.fromstring(reverse,sep=' ')[:2]-[e,n]))<.01
    print(e,n,result.strip())
