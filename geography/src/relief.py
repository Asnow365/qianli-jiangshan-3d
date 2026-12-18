"""Style only the texture. Geometric elevation is the unexaggerated projected DSM."""
import numpy as np
import scipy.ndimage as ndi
from PIL import Image
from pathlib import Path
import math
def rgb(s):return np.array([s>>16,s>>8&255,s&255],np.float32)
def ramp(a,b,t):
    x=np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
def mix(a,b,t):
    if isinstance(t,np.ndarray) and t.ndim==2:t=t[:,:,None]
    return a+(b-a)*t

def wash(h,cover):
    blur=ndi.gaussian_filter
    water=cover==80
    dz,dx=np.gradient(blur(h,.95),30)
    slope=np.hypot(dx,dz)
    relief=blur(h,9)
    broad=blur(h,32)
    fold=np.tanh((h-relief)*.018)
    ridge=np.tanh((h-broad)*.005)
    # malachite at the foot of the range, azurite above, ochre on the flats
    g=np.random.default_rng(1113)
    n=g.standard_normal(h.shape,dtype=np.float32)
    grain=blur(n,2)*6.5
    tide=blur(n,12)*39
    dry=ramp(18,115,h+28*grain*.3+19*tide+61*slope)
    lapis=ramp(150,1380,h+223*ridge+135*fold+69*tide)
    shade=mix(rgb(0xc5aa69),rgb(0x588d64),dry)
    shade=mix(shade,rgb(0x248273),ramp(52,470,h+84*ridge+81*fold))
    shade=mix(shade,rgb(0x155f84),ramp(95,1005,h+122*ridge+125*fold)*.85)
    shade=mix(shade,rgb(0x1a4376),lapis*.85)
    shade=mix(shade,rgb(0x355d3b),.41*blur((cover==10).astype('f'),.58)*(1-.78*dry))
    shade=mix(shade,rgb(0xc89c5d),.48*blur((cover==60).astype('f'),.85))
    shade=mix(shade,rgb(0x917a59),.49*blur((cover==50).astype('f'),1.1))
    shade=mix(shade,rgb(0x86a574),.66*blur((cover==90).astype('f'),.65))
    # Hillshade from the upper left. Ambient ink settles into the narrowest ravines.
    incidence=(.77*dx+.51*dz+.52)/np.sqrt(1+slope*slope)
    illumination=1+.52*(incidence-.52)+.098*fold+.09*ridge
    detail=np.tanh((h-blur(h,2.3))/8)
    k=illumination+.068*detail+.033*n+.032*grain+.048*tide
    k-=.23*ramp(.5,1.7,grain)*ramp(.04,.34,slope)
    k-=.12*ramp(.03,.26,slope)*ramp(.15,.9,-detail)
    shore=ndi.distance_transform_edt(~water).astype('f')
    shade=mix(shade,rgb(0xd8bc7f),.62*ramp(2.9,0,shore))
    shade*=np.clip(k,.41,1.55)[:,:,None]
    fetch=ndi.distance_transform_edt(water).astype('f')
    lake=mix(rgb(0x315e55),rgb(0x57978a),ramp(0,21,fetch)**.6)
    lake=mix(lake,rgb(0x357d82),ramp(12,110,fetch))
    lake*= (1+.045*tide+.04*grain+.032*n)[:,:,None]
    shaded=mix(shade,lake,water.astype('f'))
    return np.uint8(np.clip(shaded,0,255))

if __name__=='__main__':
    h=np.asarray(Image.open('data/gdem.vrt.tif'),dtype='<f4')
    m=np.asarray(Image.open('data/gworld.tif.tif'))
    assert h.shape==m.shape==(2401,2801) and np.isfinite(h).all()
    ink=wash(h,m)
    h.tofile('data/raster.bin')
    np.dstack([ink,np.uint8(m==80)*255]).tofile('data/ink.bin')
    im=Image.fromarray(ink)
    im.save('data/stone.jpg',quality=96,subsampling=0)
    im.thumbnail((1100,1100));im.save('checks/sheet.jpg',quality=96)
    print('Water mask cells',np.sum(m==80),'of',m.size)
    print('All 30 m',h.min(),h.max(),'60 m vertices',h[::2,::2].min(),h[::2,::2].max())
    i,j=np.unravel_index(h.argmax(),h.shape)
    print(i,j,30*j-42000,36000-30*i)
