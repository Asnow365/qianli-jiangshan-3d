from views import *
import math
P=Path(os.getenv('P','.'))
def pose(x,z,a,b,y,width,n,v=1,clock=0):
    return [x+v*math.cos(a),y,z-v*math.sin(a),700,a,b,6,clock,.40,.30,700*n/width,1]
sets=[(0,-55,1.32,.084,6,613),(0,-55,1.29,.056,10,638),(-10,-49,1.31,.154,4,592)]
def check():
    d=open_city(1760,166)
    page=Image.new('RGB',(1760,166*len(sets)))
    for i,shot in enumerate(sets):
        page.paste(Image.fromarray(d(pose(*shot,1760/166,0))), (0,166*i))
    page.save(P/'checks/roll.jpg',quality=94)
def wide(index=0):
    step=1800;extra=102;h=2520
    x,z,a,b,y,width=sets[index]
    total=12
    d=open_city(step+2*extra,h)
    im=Image.new('RGB',(total*step,h))
    blend=80
    mask=np.clip(np.round(np.linspace(0,255,2*blend)[None,:]*np.ones((h,1))),0,255).astype('uint8')
    for i in range(total):
        v=width*((i+.5)/total-.5)
        col=Image.fromarray(d(pose(x,z,a,b,y,width,total*step/h,v,.11)))
        im.paste(col.crop((extra,0,step+extra,h)),(step*i,0))
        if i:
            # Dissolve screen-space grain across the shared area, leaving the world aligned.
            im.paste(Image.composite(col.crop((extra-blend,0,extra+blend,h)),previous,Image.fromarray(mask)),(step*i-blend,0))
        previous=col.crop((step+extra-blend,0,step+extra+blend,h))
        print('strip',i,flush=True)
    im.save('media/Lakeshore.jpg',quality=95,subsampling=0)
    im.thumbnail((3300,400),Image.Resampling.LANCZOS);im.save('media/Scroll.jpg',quality=94)
if __name__=='__main__':check()
