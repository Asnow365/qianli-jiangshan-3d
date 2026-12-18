"""One self-contained GLB, shared meshes, a looping camera, moving figures and boats."""
from pathlib import Path
import math, json,struct
from math import sin,cos
import numpy as np
from scipy.interpolate import PchipInterpolator
from ground import H,wet
out=Path('Jiangshan.glb')
folder=Path('demo/cache')
# Clock, aim east/up/south, distance, camera yaw and downward angle. Y-up.
R=np.array([
[0,12,5,-34,95,1.44,.226],
[8,16,4,-42,51,1.16,.21],
[16,23,2.3,-63,26,1.01,.246],
[24,27,4,-89,44,1.2,.346],
[33,33,7,-120,95,1.4,.324],
[41,11,5,-160,64,1.63,.293],
[49,8,8,-148,113,1.95,.36],
[59,-91,14,-150,264,1.57,.255],
[70,-358,35,-150,298,1.15,.202],
[80,-406,35,-97,173,.62,.293],
[90,-201,28,18,285,.77,.412],
[101,-57,8,54,162,.94,.461],
[110,-17,6,12,102,1.24,.373],
[118,3,4,14,55,1.21,.276],
[126,13,5,-27,47,1.72,.215],
[133,13.2,5.85,-33.3,24,2.15,.184],
[141,19,3.8,-36,53,1.81,.143],
[150,12,5,-34,95,1.44,.226]])
P=PchipInterpolator(R[:,0],R[:,1:])
def trip(t):return P(t)
def quat(y,x):
 sy,cy=sin(y/2),cos(y/2);sx,cx=sin(x/2),cos(x/2)
 return [cy*sx,sy*cx,-sy*sx,cy*cx]
def camera(t):
    x,y,z,d,a,b=trip(t)
    return [x+d*sin(a)*cos(b),y+d*sin(b),z+d*cos(a)*cos(b)],quat(a,-b)
def main():
    objects=json.loads((folder/'objects.json').read_text())
    src=np.load(folder/'library.npz')
    array=bytearray();vias=[];attrs=[];primitives=[];nodes=[]
    def push(k,v):k.append(v);return len(k)-1
    def view(b,**kw):
        p=push(vias,dict(buffer=0,byteLength=len(b),byteOffset=len(array),**kw))
        array.extend(b);array.extend(b'\0'*(-len(array)%4))
        return p
    def accessor(v,ty,n,code=5126,**kw):
        return push(attrs,dict(bufferView=v,componentType=code,type=ty,count=n,**kw))
    def positions(p):
        v=view(p.astype('<f4').tobytes(),target=34962)
        return accessor(v,'VEC3',len(p),min=p.min(0).tolist(),max=p.max(0).tolist())
    def indices(f):
        size=f.max()>65535
        v=view(f.astype('<u4' if size else '<u2').tobytes(),target=34963)
        return accessor(v,'SCALAR',f.size,5125 if size else 5123)
    def colors(rgb):
        c=rgb.astype('f4')/255
        c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        ca=np.full((len(c),4),65535,'<u2')
        ca[:,:3]=np.rint(65535*c)
        return accessor(view(ca.tobytes(),target=34962),'VEC4',len(ca),5123,normalized=True)
    def geom(key,fs):
        xyz=fs['p'].reshape(-1,3);rgb=np.repeat(fs['color'],3,0)
        raw=np.zeros((len(xyz),16),'u1')
        raw[:,:12]=xyz.astype('<f4').view('u1').reshape(-1,12);raw[:,12:15]=rgb
        _,ix,faces=np.unique(raw.view('V16').ravel(),return_index=True,return_inverse=True)
        p=xyz[ix];c=rgb[ix]
        f=faces.reshape(-1,3)
        # Share the position/color stream across the silk lights and opaque materials.
        attributes=dict(POSITION=positions(p),COLOR_0=colors(c))
        part=[]
        for mat,mask in [(2,~np.isin(fs['id'],[11,12])),(3,fs['id']==11),(4,fs['id']==12)]:
            if np.any(mask):part.append(dict(attributes=attributes,indices=indices(f[mask]),material=mat))
        return push(primitives,dict(name=key,primitives=part))
    terrain=np.load(folder/'terrain.npz')
    f=terrain['f'];ix,idx=np.unique(f,return_inverse=True)
    idx=idx.reshape(-1,3)
    z,x=np.divmod(ix,2801)
    p=np.stack([x-1400,H[z,x],z-1200],axis=1).astype('f4')
    rgb=terrain['rgb'][z,x]
    lake=wet.ravel()[f].all(1)
    normal=np.zeros_like(p)
    diff=p[idx[:,1]]-p[idx[:,0]]
    n=np.cross(diff,p[idx[:,2]]-p[idx[:,0]])
    for i in range(3):np.add.at(normal,idx[:,i],n)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    attr=dict(POSITION=positions(p),COLOR_0=colors(rgb),NORMAL=accessor(view(normal.tobytes(),target=34962),'VEC3',len(p)))
    water_attr=dict(POSITION=attr['POSITION'])
    g=push(primitives,dict(name='青绿山水',primitives=[dict(attributes=attr,indices=indices(idx[~lake]),material=0),dict(attributes=water_attr,indices=indices(idx[lake]),material=1)]))
    root=dict(name='千里江山图 · 一桥入画',children=[],extras=dict(centre=[116.10,29.51],grid='WGS84 tmerc k=1',axes='X east, -Z north, Y elevation, local lake plane Y=0',metresPerUnit=30,theme='stylized miniature'))
    nodes.append(root);root['children'].append(push(nodes,dict(name='庐山、鄱阳湖与长江',mesh=g)))
    kinds={'building':'村舍与楼阁','tree':'云松与花林','bridge':'桥与水榭','boat':'舟楫与船夫','bank':'石滩与芦苇','people':'游人','set':'埠头与乡道'}
    groups={}
    for k,title in kinds.items():
        groups[k]=push(nodes,dict(name=title,children=[]))
        root['children'].append(groups[k])
    mesh={k:geom(k,src[k]) for k in src.files if k in {o[0] for o in objects}}
    print('mesh bytes',len(array),flush=True)
    anim=dict(name='一桥入画 · 湖山行旅',channels=[],samplers=[])
    def grid(dt):
        t=np.arange(0,150+dt*.5,dt,dtype='<f4')
        return t,accessor(view(t.tobytes()),'SCALAR',len(t),min=[0],max=[150])
    def track(i,attr,clock,p):
        a=np.asarray(p,dtype='<f4')
        assert np.isfinite(a).all()
        if attr=='rotation':assert abs(np.linalg.norm(a,axis=1)-1).max()<.00001
        output=accessor(view(a.tobytes()),'VEC'+str(a.shape[1]),len(a))
        samp=push(anim['samplers'],dict(input=clock,output=output,interpolation='LINEAR'))
        anim['channels'].append(dict(sampler=samp,target=dict(node=i,path=attr)))
        nodes[i][attr]=a[0].tolist()
    t,clock=grid(.25);tv,tc=grid(.5)
    nb=npeople=0
    for j,(key,x,y,z,a,s,k) in enumerate(objects):
        v=push(nodes,dict(name=f'{key}_{j:04d}',mesh=mesh[key],translation=[x,y,z],scale=[s,s,s],rotation=quat(-a,0)))
        nodes[groups[k]]['children'].append(v)
        if k=='boat':
            phase=2*np.pi*(t+5)/5+nb*2.386
            pos=np.stack([x+.52*cos(a)*np.sin(phase),y+.057*np.sin(2*phase+.3),z+.35*sin(a)*np.sin(phase)+.1*np.cos(phase)],axis=1)
            rot=[quat(-.036*cos(u)-a,-.021*sin(u-.8)) for u in phase]
            track(v,'translation',clock,pos);track(v,'rotation',clock,rot)
            nb+=1
        if k=='people':
            ph=tv*math.tau/5+npeople*4.71
            track(v,'rotation',tc,[quat(-a+.092*cos(u),.024*sin(u-.7)) for u in ph])
            npeople+=1
    camera_node=push(nodes,dict(name='沿湖过桥',camera=0))
    root['children'].append(camera_node)
    t,clock=grid(.125)
    loc,rot=zip(*(camera(j) for j in t))
    track(camera_node,'translation',clock,loc);track(camera_node,'rotation',clock,rot)
    def material(name,r=.9,col=[1,1,1,1],**prop):
        return dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=col,metallicFactor=0,roughnessFactor=r),**prop)
    materials=[material('石青石绿'),material('湖水',.31,[.055,.314,.327,1]),material('漆木、布衫与枝叶'),material('纸窗',emissiveFactor=[.091,.042,.008]),material('灯笼',emissiveFactor=[.52,.087,.016])]
    notice='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium (CC BY 4.0).'
    doc=dict(asset=dict(version='2.0',generator='Qianli | Lake and Village',copyright=notice),scene=0,scenes=[dict(name='江山行旅',nodes=[0])],nodes=nodes,animations=[anim],meshes=primitives,accessors=attrs,materials=materials,bufferViews=vias,buffers=[dict(byteLength=len(array))],cameras=[dict(type='perspective',perspective=dict(yfov=2*math.atan(.5/1.56),znear=.14,zfar=5400,aspectRatio=16/7))])
    js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with out.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(array)))
        f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js)
        f.write(struct.pack('<I4s',len(array),b'BIN\0'));f.write(array)
    print('nodes',len(nodes),'bytes',out.stat().st_size,'camera',len(loc))
if __name__=='__main__':main()
