"""Gallery, movie and orthographic image share the same scene as the GLB."""
from views import *
import math
OUT=Path('media')
OUT.mkdir(exist_ok=True)
# Aim x,y,z, distance, yaw, depression, water phase, daylight, solar yaw and altitude, focal length.
TAKES=[
('Village',[2310,7,64,87,.321,.247,6,.18,.02,.088,1.32],-.069,4.5,-.033),
('Azure',[1931,13,27,133,-.227,.313,9,.088,-.14,.14,1.34],.212,8.3,-.033),
('Bridge',[1803,4.1,68,56,.28,.195,12,.112,.109,.118,1.35],.206,5.9,-.051),
('Jade',[1667,17,29,135,.56,.307,15,.075,-.13,.127,1.31],.138,7.2,.036),
('Inlet',[1285,2,45,57,.593,.131,18,.135,.175,.118,1.34],-.115,4.21,.018),
('Peaks',[999,22,37,151,-.269,.28,21,.084,.06,.128,1.32],.188,9.59,-.04),
('Cascade',[985,5,51,51,.087,.19,24,.112,-.132,.078,1.34],.152,4.34,-.032),
('Pines',[750,12,38,119,.23,.34,27,.264,.022,.085,1.32],-.174,7.3,-.046),
('Sails',[550,9,21,110,-.522,.134,30,.471,-.301,.093,1.343],.163,6.6,-.038),
('Moon',[1805,5.4,66,72,-.209,.115,33,.902,.045,.112,1.269],-.149,-7.7,.029)]
def frame_cam(shot,u,t):
    name,p,sw,track,tilt=shot
    v=p.copy();a=2*(u-.5)
    v[0]-=track*a;v[3]-=v[3]*(.083 if name not in ['Moon','Peaks'] else -.091)*a;v[4]+=sw*a;v[5]+=tilt*a;v[6]+=t
    return v
def test():
    d=open_city(816,354)
    sheet=Image.new('RGB',(3*442,len(TAKES)*195))
    for j,shot in enumerate(TAKES):
        for i,u in enumerate([0,.5,1]):
            cam=frame_cam(shot,u,u*3)
            im=Image.fromarray(d(cam))
            sheet.paste(im.resize((438,190),Image.Resampling.LANCZOS),(442*i,195*j))
    sheet.save('checks/lens.jpg',quality=91)
def gallery():
    d=open_city(3328,1440)
    for name,p,*etc in TAKES:
        im=Image.fromarray(d(p))
        im.resize((2496,1080),Image.Resampling.LANCZOS).save(OUT/(name+'.jpg'),quality=94,subsampling=0)
        print('still',name,flush=True)
def panorama(preview=False):
    # Match the aspect ratio of the painted silk, with a common lens, sun and time.
    step,extra,h=(400,64,342) if preview else (1800,144,1540)
    count=20
    d=open_city(step+2*extra,h)
    plate=Image.new('RGB',(step*count,h))
    for j in range(count):
        v=[118+(j+.5)*2339/count,0,0,240,0,math.pi/6,9,.112,.13,.123,240*step*count/(2339*h),1]
        im=Image.fromarray(d(v))
        plate.paste(im.crop((extra,0,extra+step,h)),(step*j,0))
    if preview:
        for j in range(5):
            plate.crop((1600*j,0,(j+1)*1600,h)).save('checks/section%d.jpg'%j,quality=94)
        plate.thumbnail((2340,400));plate.save('checks/trace.jpg',quality=96)
    else:
        plate.save(OUT/'Qianli-36K.jpg',quality=94,subsampling=0)
        plate.thumbnail((4600,800),Image.Resampling.LANCZOS)
        plate.save(OUT/'Scroll.jpg',quality=95,subsampling=0)
    print('scroll',plate.size,flush=True)
if __name__=='__main__':
    Path('checks').mkdir(exist_ok=True)
    test()
    panorama(True)
