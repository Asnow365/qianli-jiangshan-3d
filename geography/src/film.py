from pathlib import Path
import ctypes as c,os
import numpy as np
from PIL import Image
from tour import cruise
lib=c.CDLL(os.getenv('GEO_LIB','./landscape.so'))
lib.init()
lib.draw.argtypes=[c.c_int,c.c_int,c.c_void_p,c.c_void_p]
def take(w,h,cam,t=5,tone=.14,wide=0,step=2,sun=(.72,.144)):
    src=np.array([*cam,t,tone,wide,step,*sun],'<f4')
    a=np.empty((h,w,3),'u1')
    lib.draw(w,h,src.ctypes.data,a.ctypes.data)
    return Image.fromarray(a)
cams=[
 [-10500,600,-590,18900,50,6,2.31],
 [-12100,793,0,9560,53,7,1.9],
 [-7800,771,-7580,9400,103,8,1.64],
 [-13900,1150,880,5500,74,9,1.65],
 [3600,30,-9300,17540,-44,14,1.59],
 [6300,23,-22900,21000,194,27,1.62],
 [-11800,860,-3440,16550,151,6,1.88],
 [-10610,750,-4150,17500,80,4,2.25],
]
scroll=[-10000,770,-3000,65000,54,4,1]
def test():
    s=Image.new('RGB',(1350,4*300+150))
    for j,cam in enumerate(cams):
        im=take(675,300,cam,tone=.54 if j in (0,6) else .09)
        s.paste(im,(675*(j%2),300*(j//2)))
    s.paste(take(1350,150,scroll,wide=49500,step=1),(0,1200))
    s.save('checks/test.jpg',quality=96)
if __name__=='__main__':test()

shots=[
('Poyang',[-6300,480,980,19900,64,3.5,2.84],.39, .76,.159, -5, 990,750),
('Lushan',[-11900,811,-2180,10900,54,7.6,1.92],.09,1.45,.05, 7,720,570),
('Crest',[-8400,965,-6700,7700,109,11,1.65],.02,-.56,.18, -8,550,410),
('Channel',[3500,30,-7900,18400,-44,15.5,1.65],.05,.225,-.41,-6,1250,1380),
('Confluence',[7700,22,-23600,19200,193,29,1.76],.13,.72,-.20,8,1310,950),
('Twilight',[-10100,460,-2800,21100,65,4.3,2.34],.74,.267,.185,4,-1450,-1090)]
def shot(idx,f):
    name,cam,tone,hx,hy,angle,travel,approach=shots[idx]
    k=(f-.5)*2
    k=.71*k+.29*(1.5*k-.5*k**3)
    pos=cam.copy()
    a=np.radians(pos[4])
    pos[0]+=np.cos(a)*travel*k
    pos[2]-=np.sin(a)*travel*k
    pos[3]-=approach*k
    pos[4]+=angle*k
    pos[5]-=k*[.63,1.9,1.6,1.8,2.6,.78][idx]
    return pos,5*idx+5*f,tone,0,2,(hx+np.radians(angle)*k*pos[-1]/2.35,hy+(cam[5]-pos[5])*.024)
def plates():
    frame=take(23400,1000,[-8500,510,-3750,65000,62,4.65,1],t=4,tone=.16,wide=68600,step=1,sun=(.803,.142))
    frame.save('images/Lushan-23400.jpg',quality=95,subsampling=0)
    frame.thumbnail((3510,150),Image.Resampling.LANCZOS)
    frame.save('images/Long.jpg',quality=96,subsampling=0)
    for i,(name,*rest) in enumerate(shots):
        cam=list(shot(i,.5))
        cam[4]=1
        view=take(3440,1464,*cam)
        view.resize((2820,1200),Image.Resampling.LANCZOS).save('images/'+name+'.jpg',quality=95,subsampling=0)
def movie():
    import subprocess,time
    w,h=1600,680
    encoder=subprocess.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i','data/river.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','17','-threads','2','-maxrate','8100k','-bufsize','10800k','-af','volume=-3dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=千里江山 · 庐山鄱湖','Lushan.mp4'],stdin=subprocess.PIPE)
    start=time.monotonic()
    for i in range(len(shots)):
        for j in range(120):
            if j%30==0:print(i,j,round(time.monotonic()-start,1),flush=True)
            im=take(w,h,*shot(i,(j+.5)/120))
            encoder.stdin.write(im.tobytes())
    encoder.stdin.close()
    assert encoder.wait()==0
