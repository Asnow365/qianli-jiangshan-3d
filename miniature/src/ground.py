"""Continuous, conforming terrain. One horizontal and vertical unit is 30 metres."""
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
from PIL import Image
from world import DT
raw=np.fromfile('data/raster.bin','<f4').reshape(2401,2801)
ink=np.fromfile('data/ink.bin','u1').reshape(2401,2801,4)
wet=ink[:,:,3]>0
# Water represented by a single specular plane. Preserve the local relief above it.
H=np.where(wet,0.,np.maximum(.085,(raw-11.)/30)).astype('<f4')
# Hand drawing sites, with a full detail collar, also used in the placement pass
sites=[(-220,295),(-171,246),(-113,237),(-288,333),(-46,166),(126,206),(-440,-86),(-468,33),(-307,-212),(-192,-162),(-135,-50),(-254,26),(-318,175),(-109,36),(-40,-259),(56,-355),(99,-429),(120,-522),(246,-452),(282,-258),(370,-851),(-218,-794),(-548,-791),(-70,595),(-29,892),(303,-17),(-302,693)]
def grid():
 # Eight-post tiles, progressively denser at shore, settlements and on the massif.
 # Neighbours share every boundary vertex, even across level changes.
 tz,tx=np.mgrid[-1200:1200:8,-1400:1400:8]+4
 def fold(a,fn):
    return fn(a[:-1,:-1].reshape(300,8,350,8),axis=(1,3))
 high=fold(H,np.max)
 shore=nd.maximum_filter(fold(wet,np.max),3)&(~nd.minimum_filter(fold(wet,np.min),3))
 near=(tx>-130)&(tx<265)&(tz>-330)&(tz<185)
 for x,z in sites+[(-133,183)]:near|=(np.hypot(tx-x,tz-z)<40)
 mid=(tx>-590)&(tx<335)&(tz>-510)&(tz<380)
 stride=np.where(near,1,np.where((mid&(shore|(high>5)))|((high>19)),2,np.where(shore|mid|(high>3),4,8)))
 ts=[]
 def ind(i,j):return (i+1200)*2801+j+1400
 for step in (1,2,4,8):
    mask=stride==step
    sides=[np.minimum(stride,np.roll(stride,n,axis=m)) for n,m in [(1,1),(-1,0),(-1,1),(1,0)]]
    diff=np.any([b<stride for b in sides],0)
    row=tz[mask&~diff]-4;col=tx[mask&~diff]-4
    a=ind(row,col)[:,None]+np.array([i*2801+j for i in range(0,8,step) for j in range(0,8,step)])
    a=a.ravel()
    ts.append(np.stack((a,a+2801*step,a+2802*step,a,a+2802*step,a+step),1).reshape(-1,3))
    border=[]
    for i,j in np.argwhere(mask&diff):
        pitch=[int(s[i,j]) for s in sides]
        orig=int(ind(tz[i,j]-4,tx[i,j]-4))
        for u in range(0,8,step):
            for v in range(0,8,step):
                a=orig+u*2801+v
                r=[pitch[0] if v==0 else step,pitch[1] if u+step==8 else step,pitch[2] if v+step==8 else step,pitch[3] if u==0 else step]
                poly=[a+q*2801 for q in range(0,step,r[0])]
                poly +=[a+step*2801+q for q in range(0,step,r[1])]
                poly +=[a+step*2802-q*2801 for q in range(0,step,r[2])]
                poly +=[a+step-q for q in range(0,step,r[3])]
                if len(poly)==4:border.extend([(poly[0],poly[1],poly[2]),(poly[0],poly[2],poly[3])])
                else:border.extend([(a+1401*step,b,poly[(n+1)%len(poly)]) for n,b in enumerate(poly)])
    if border:ts.append(np.asarray(border))
    print('terrain stride',step,mask.sum(),flush=True)
 return np.concatenate(ts).astype('i4')
def dye():
 # Transfer the mineral palette, keep the dry shoreline warm against the jade lake.
 from scipy.ndimage import gaussian_filter
 green=np.float32([78,163,108])
 rgb=ink[:,:,:3].astype('f')
 h=H
 rng=np.random.default_rng(517)
 n=gaussian_filter(rng.standard_normal(h.shape,dtype=np.float32),sigma=6)*20
 wash=np.clip(h*.51+n*.21+.16,0,1)*np.clip(1.09-h*.077,0,1)
 land=(np.clip(h*.62,0,1)[:,:,None]*green+(1-np.clip(h*.62,0,1)[:,:,None])*np.float32([218,183,99]))
 rgb=rgb*.51+land*.49
 m=np.clip(h*.054,0,1)[:,:,None]
 rgb=rgb*(1-m)+(ink[:,:,:3]*.48+np.float32([8,42,100]))*m
 rgb+=(np.float32([-17,11,9])*wash[:,:,None]+np.float32([8,7,3]))
 rgb[wet]=np.float32([48,137,139])
 # Preserve the warm rim of an island right to the waterline.
 bank=wet&nd.maximum_filter(~wet,3)
 rgb[bank]=np.float32([193,159,93])
 return np.clip(rgb,0,255).astype('u1')
def build():
 p=Path('demo/cache');p.mkdir(exist_ok=True,parents=True)
 f=grid()
 rgb=dye()
 v=np.unique(f)
 print(len(v),'vertices',len(f),'faces')
 # The only free boundary is the 84 x 72 km perimeter.
 edge=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
 key=np.min(edge,axis=1).astype('i8')*H.size+np.max(edge,axis=1)
 e,c=np.unique(key,return_counts=True)
 assert c.max()==2
 edge=e[c==1]
 x,z=edge//H.size,edge%H.size
 assert np.all(((x%2801==z%2801)&np.isin(x%2801,[0,2800]))|((x//2801==z//2801)&np.isin(x//2801,[0,2400])))
 assert len(v)-len(e)+len(f)==1
 print('boundary edges',len(edge),'Euler 1, conforming')
 np.savez(p/'terrain.npz',f=f,rgb=rgb)
 with (p/'t.bin').open('wb') as stream:
    for m in range(0,len(f),150000):
        ind=f[m:m+150000]
        batch=np.zeros(len(ind),DT)
        z,x=np.divmod(ind,2801)
        batch['p']=np.stack((x-1400,H[z,x],z-1200),axis=-1)
        g=rgb[z,x]
        batch['uv'].view('u1').reshape(-1,12)[:,:9]=g.reshape(-1,9)
        batch['color']=g.mean(1)
        water=wet[z,x].all(1)
        batch['id']=np.where(water,2,5)
        batch.tofile(stream)
def height(x,z):
 x+=1400;z+=1200
 i=int(z);j=int(x);a=x-j;b=z-i
 return float(H[i,j])*(1-max(a,b))+float(H[i+1,j+1])*min(a,b)+float(H[i,j+1])*max(0,a-b)+float(H[i+1,j])*max(0,b-a)
if __name__=='__main__':build()
