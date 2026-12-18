from plates import *
from math import sin,cos,pi
out=Path('media')
out.mkdir(exist_ok=True)
B=dict(takes)
B["Dusk"][5]=.139; B["Dusk"][9]=.138
B.update({
 'Valley':[-5,8,-69,183,1.35,.265,6,.095,1.12,.137,1.66],
 'Landing':[26,.92,-69.4,12,.903,.15,5,.108,1.22,.17,1.46],
 'Silk':[17,3,-56,43,1.091,.309,12,.111,1.42,.16,1.53],
 'Rovers':[15.55,4.3,-45.2,9.1,2.19,.168,8,.19,1.82,.113,1.57],
 'Sampan':[25,1.11,-46,12.6,1.7,.126,10,.15,1.91,.106,1.47],
 'Dawn':[14,4.8,-35,85,1.42,.17,6,.148,1.205,.128,1.665],
 'Port':[17,4,-69,47,1.024,.296,1,.91,.93,.158,1.49],
 'Gate':[13.2,5.86,-33.3,23,2.15,.184,7,.099,2.41,.168,1.46],
 'Towers':[-7,6,-78,51,.743,.291,1,.114,.59,.14,1.58],
 'Mirage':[7,5.2,-28,83,1.847,.146,0,.928,1.54,.106,1.61]})
# name, duration, angle, zoom and tilt amplitude, lateral motion
shots=[('Valley',4,.107,.13,-.071,13),('Sampan',3,-.164,.123,.033,1.1),('Silk',3,.155,.119,-.066,4.3),('Landing',3,-.186,.089,-.045,1.96),('Lake',3,.212,.114,.029,4.2),('Gate',4,-.21,.069,-.061,2),('Dawn',3,-.113,-.095,-.042,8),('Dusk',3,.082,.073,-.032,6),('Mirage',4,-.099,-.172,.012,-7)]
def lens(name,t,angle,zoom,tilt,travel,u,seconds):
 p=B[name].copy()
 k=u*2-1;k=(1.16-.16*k*k)*k
 p[0]+=cos(p[4])*k*travel;p[2]-=sin(p[4])*k*travel
 p[4]+=angle*k;p[3]*=1-zoom*k;p[5]+=tilt*k;p[6]=seconds+5
 return p
def sheet():
    d=open_city(768,336)
    sheet=Image.new('RGB',(3*416,184*len(shots)))
    t=0
    for y,sh in enumerate(shots):
        for x,u in enumerate([0,.5,1]):
            im=Image.fromarray(d(lens(*sh,u,t+u*sh[1])))
            sheet.paste(im.resize((414,181),Image.Resampling.LANCZOS),(416*x,184*y))
        t+=sh[1]
    sheet.save(P/'checks/cine.jpg',quality=94)
def gallery():
    d=open_city(2992,1309)
    for name in 'Valley First Dawn Landing Sampan Gate Lake Dusk Mirage Silk Rovers Island'.split():
        view=Image.fromarray(d(B[name]))
        view.resize((2560,1120),Image.Resampling.LANCZOS).save(out/(name+'.jpg'),quality=94,subsampling=0)
        print(name,flush=True)
def movie():
    w,h=1536,672
    d=open_city(w,h)
    cfg=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i','demo/river.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-threads','2','-maxrate','10000k','-bufsize','13000k','-af','volume=-3dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=千里江山 · 一桥入画','Jiangshan.mp4']
    enc=subprocess.Popen(cfg,stdin=subprocess.PIPE)
    start=time.time();j=0
    for sh in shots:
        n=sh[1]*24
        for k in range(n):
            cam=lens(*sh,(k+.5)/n,j/24)
            if j%48==0:print(j,round(time.time()-start,2),sh[0],flush=True)
            img=d(cam,lens(*sh,(k+1)/n,(j+.5)/24))
            enc.stdin.write(img.tobytes());j+=1
    enc.stdin.close()
    assert enc.wait()==0 and j==720
    print('film',time.time()-start,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
