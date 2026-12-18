"""One contiguous, metre-scale ground mesh in glTF 2.0 and a moving survey camera."""
from pathlib import Path
import json,struct,math
import numpy as np
from math import sin,cos,radians
from tour import cruise
DEM='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.'
LC='© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium'
name='庐山 · 鄱阳湖 · 长江'
def export():
    y=np.fromfile('data/raster.bin','<f4').reshape(2401,2801)[::2,::2]
    nr,nc=y.shape
    z,x=np.mgrid[-36000:36001:60,-42000:42001:60]
    points=np.dstack((x,y,z)).astype('<f4').reshape(-1,3)
    dz,dx=np.gradient(y,60)
    normal=np.dstack((-dx,np.ones_like(y),-dz)).reshape(-1,3)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    uv=np.dstack(((x/30+1400.5)/2801,(z/30+1200.5)/2401)).reshape(-1,2)
    uv=np.rint(65535*uv).astype('<u2')
    a=np.arange(nc*nr,dtype='<u4').reshape(nr,nc)[:-1,:-1].ravel()
    faces=np.stack((a,a+nc,a+nc+1,a,a+nc+1,a+1),axis=1).ravel()
    vs=[];ac=[];data=bytearray()
    def view(bytes_,**kwargs):
        i=len(vs);vs.append(dict(buffer=0,byteOffset=len(data),byteLength=len(bytes_),**kwargs))
        data.extend(bytes_);data.extend(b'\0'*(-len(data)%4))
        return i
    def field(buf,ty,fmt=5126,target=34962,**more):
        vi=view(buf.tobytes(),**(dict(target=target) if target else {}))
        i=len(ac);ac.append(dict(bufferView=vi,type=ty,count=len(buf),componentType=fmt,**more))
        return i
    attrs=dict(POSITION=field(points,'VEC3',min=points.min(0).tolist(),max=points.max(0).tolist()),NORMAL=field(normal,'VEC3'),TEXCOORD_0=field(uv,'VEC2',5123,normalized=True))
    faceidx=field(faces,'SCALAR',5125,34963)
    img=view(Path('data/stone.jpg').read_bytes())
    prim=dict(attributes=attrs,indices=faceidx,material=0)
    clocks=np.linspace(0,90,901,dtype='<f4')
    key=field(clocks,'SCALAR',target=None,min=[0],max=[90])
    poses=[];rots=[]
    for t in clocks:
        tx,ty,tz,d,a,b,f=cruise(float(t)/90)
        a,b=radians(a),radians(b)
        poses.append([tx+d*sin(a)*cos(b),ty+d*sin(b),tz+d*cos(a)*cos(b)])
        rots.append([-cos(a/2)*sin(b/2),sin(a/2)*cos(b/2),sin(a/2)*sin(b/2),cos(a/2)*cos(b/2)])
    tr=field(np.array(poses,'<f4'),'VEC3',target=None)
    rot=field(np.array(rots,'<f4'),'VEC4',target=None)
    animation=dict(name='沿湖入江',samplers=[dict(input=key,output=v,interpolation='LINEAR') for v in [tr,rot]],channels=[dict(sampler=i,target=dict(node=1,path=k)) for i,k in enumerate(['translation','rotation'])])
    geo=dict(datum='WGS 84',projection='Transverse Mercator',longitude0=116.1,latitude0=29.51,k0=1,vertical='EGM2008',units='m',axes='+X east, -Z north, +Y height',gridStep=60,exaggeration=1)
    m=dict(asset=dict(version='2.0',generator='Qianli / True Relief',copyright=DEM+' '+LC),scene=0,scenes=[dict(name=name,nodes=[0,1])],nodes=[dict(mesh=0,name=name,extras=geo),dict(camera=0,name='沿湖入江',translation=poses[0],rotation=rots[0])],meshes=[dict(primitives=[prim],name='84 km × 72 km')],images=[dict(mimeType='image/jpeg',bufferView=img)],samplers=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)],textures=[dict(source=0,sampler=0)],materials=[dict(name='石青与石绿',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),roughnessFactor=.91,metallicFactor=0))],cameras=[dict(type='perspective',perspective=dict(znear=5,zfar=160000,yfov=2*math.atan(.5/f),aspectRatio=2.35))],animations=[animation],accessors=ac,bufferViews=vs,buffers=[dict(byteLength=len(data))])
    desc=json.dumps(m,separators=(',',':'),ensure_ascii=False).encode()
    desc+=b' '*(-len(desc)%4)
    with open('Lushan.glb','wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON'))
        file.write(desc)
        file.write(struct.pack('<I4s',len(data),b'BIN\0'))
        file.write(data)
    print(len(points),len(faces)//3,Path('Lushan.glb').stat().st_size)
if __name__=='__main__':export()
