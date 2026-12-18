"""World coordinates from the handscroll. One surface, including under the river.
The fixed survey projection is v = 50 + .5*z - cos(30°)*y.
"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
X0,X1=118,2457
Z0,Z1=-126,120
DX,DZ=.5,.75
X=np.arange(X0,X1+DX/2,DX)
Z=np.arange(Z0,Z1+DZ/2,DZ)
H=np.full((len(X),len(Z)),-.6)
tone=np.zeros_like(H,dtype=np.int8)
value=np.zeros_like(H)
ink=np.zeros_like(H)
C=math.sqrt(.75)
rng=np.random.default_rng(1113)
def noise(a,b):
    return map_coordinates(rng.standard_normal((int((X1-X0)/a+4),int((Z1-Z0)/b+4))),np.array(np.broadcast_arrays((X[:,None]-X0)/a,(Z[None,:]-Z0)/b)),order=3)
# Nested fluting follows the long axis of each spur.
N=noise(8,13); M=noise(2.95,7); D=noise(1.26,3.7)
grain=noise(.67,1.06)
reeds=noise(4.1,10.6)
types=['jade','rock','mist','sand','pine']
records=[]
def ridge(points,depth=28,back=26,style='jade'):
    pts=np.asarray(points,float)
    assert np.all(np.diff(pts[:,0])>0),points
    records.append((points,depth,back,style))
    a=max(0,np.searchsorted(X,pts[0,0]));b=np.searchsorted(X,pts[-1,0],side='right')
    t,f=PchipInterpolator(pts[:,0],pts[:,1:],axis=0)(X[a:b]).T
    rise=np.maximum(.08,f-t)
    dz=np.minimum(depth,.90*rise)
    peak=(rise-.5*dz)/C
    front=2*(f-50)
    spine=front-dz
    tail=np.minimum(back,1.25*rise+1.)
    c=max(0,np.searchsorted(Z,np.min(spine-tail)-8))
    d=np.searchsorted(Z,np.max(front)+8)
    if c>=d:return
    J=np.s_[a:b,c:d]
    z=Z[None,c:d]
    p=peak[:,None]
    # Drifting shoulders, buttresses, scrub and a low rock shelf at the foreshore.
    run=z-spine[:,None]
    along=run/np.where(run<0,tail[:,None],dz[:,None])
    field=.48*N[J]+.4*M[J]+.22*D[J]+.11*grain[J]
    base=abs(along)
    r=base*(1+np.clip(.14*field+.063*reeds[J],-.31,.42)*np.minimum(1,base*2))
    r=np.clip(r,0,1.25)
    k=1.40 if style in ['jade','rock'] else 1.68
    profile=(1-r**k)*(1-r*.43)
    q=np.maximum(0,1.-np.abs(r-.54)*1.85)
    high=np.clip((p-1)/6,0,1)
    relief=np.minimum(p,32)*(.132*field+.053*(abs(M[J])-.6)+.024*grain[J])
    y=p*profile+q*relief*high
    # Silhouettes converge at the ends. Disturbed contours are strongest on slopes.
    y+=np.minimum(1.1,p*.047)*(.6*M[J]+.23*D[J]+.12*grain[J])
    y+=np.minimum(.86,p*.18)*np.exp(-((r-.91)/.104)**2)*(.72+.38*M[J])
    y=np.minimum(y, p*1.04+.1)
    y-=np.maximum(base-1.08,0)*.9
    hit=y>H[J]
    H[J][hit]=y[hit]
    tone[J][hit]=types.index(style)
    value[J][hit]=np.broadcast_to(np.clip(p/18,0,1),y.shape)[hit]
    ink[J][hit]=np.clip((profile+.08*field)[hit],0,1)
def finalize():
    H[:]=gaussian_filter(H,(.74,.65),mode='nearest')
    # Ink washes over ochre ground, malachite shoulder, indigo summit.
    rgb=np.empty((*H.shape,3),np.uint8)
    ramps=[
    [0xc89d61,0xa69760,0x729465,0x468974,0x267e7c,0x226a86,0x305a88],
    [0xbb8d58,0x958452,0x67896c,0x418373,0x206981,0x245574,0x213e60],
    [0xc6af80,0xa7aa7b,0x7fa383,0x70a294,0x58989c,0x50879e,0x457698],
    [0xc6a766,0xb49f65,0x9b955a,0xacaa66,0x9ea45c,0x7f995d,0x67905e],
    [0xb38750,0x958d54,0x8c9957,0x688e57,0x3b7954,0x216258,0x1b5157]]
    rate=(.58*ink+.32*np.minimum(1,H/24.)+.10*value)*(.61+.39*value)
    shade=np.clip(.98+.065*D+.044*grain+.049*M+.027*N,.71,1.18)
    rate=np.clip((rate+.092*reeds+.064*M+.046*D)*np.clip(H/.88,0,1),0,1)
    for i,colors in enumerate(ramps):
        sel=tone==i
        for k in range(3):
            vals=[(c>>(16-8*k))&255 for c in colors]
            rgb[:,:,k][sel]=np.clip(np.interp(rate[sel],np.linspace(0,1,7),vals)*shade[sel],0,255)
    return rgb
def height(x,z):
    a=min(len(X)-1.000001,max(0,(x-X0)/DX)); b=min(len(Z)-1.000001,max(0,(z-Z0)/DZ))
    i=int(a);j=int(b);u=a-i;v=b-j
    return float(H[i,j]*(1-max(u,v))+H[i+1,j+1]*min(u,v)+(u-v)*H[i+1,j] if u>=v else H[i,j]*(1-v)+H[i+1,j+1]*u+(v-u)*H[i,j+1])
def site(x,v):
    # Walk the viewing ray from the foreground, refining the first contact.
    x=float(x);z0=2*(v-50.)
    i=min(len(X)-2,max(0,int((x-X0)/DX)))
    f=np.clip((x-X[i])/DX,0,1)
    row=(1-f)*H[i]+f*H[i+1]
    hits=np.nonzero((Z>=z0)&(Z-2*C*row<=z0))[0]
    if not len(hits):return (x,0.,z0)
    j=hits[-1]
    a=Z[j];b=min(Z1,a+DZ)
    for _ in range(11):
        z=(a+b)*.5
        if z-2*C*height(x,z)>z0:b=z
        else:a=z
    return (x,max(0.,height(x,a)),float(a))
def meshes(dt):
    rgb=finalize()
    grid=np.stack(np.broadcast_arrays(X[:,None],H,Z[None,:]),axis=2).astype('f4')
    for k in range(0,len(X)-1,160):
        r=grid[k:k+161]
        c=rgb[k:k+161]
        wet=np.maximum.reduce([r[:-1,:-1,1],r[1:,:-1,1],r[:-1,1:,1],r[1:,1:,1]])>-.19
        i,j=np.where(wet)
        part=np.zeros(len(i)*2,dtype=dt)
        part['id']=5
        for off,(dx,dz) in enumerate([([0,0,1],[0,1,1]),([0,1,1],[0,1,0])]):
            ix,iz=i[:,None]+dx,j[:,None]+dz
            part['p'][off::2]=r[ix,iz]
            cols=c[ix,iz]
            part['color'][off::2]=cols.mean(axis=1)
            # Carry the three original per-vertex pigments into the GLB and shader.
            part['uv'][off::2].view('u1').reshape(len(i),12)[:,:9]=cols.reshape(-1,9)
        yield part
    x,z=np.meshgrid(np.linspace(X0,X1,401),np.linspace(Z0,Z1,43),indexing='ij')
    water=np.stack([x,x*0,z],axis=2)
    part=np.zeros(2*(x.shape[0]-1)*(x.shape[1]-1),dtype=dt)
    i,j=np.indices((x.shape[0]-1,x.shape[1]-1)).reshape(2,-1)
    for off,(dx,dz) in enumerate([([0,0,1],[0,1,1]),([0,1,1],[0,1,0])]):
        part['p'][off::2]=water[i[:,None]+dx,j[:,None]+dz]
    part['color']=[77,130,122];part['id']=2
    yield part
