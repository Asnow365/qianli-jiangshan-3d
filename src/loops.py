"""Looping tracking shots for the project cover. No external assets."""
from show import *
def camera(i,u,t):
    a,b=math.sin(math.tau*u),math.cos(math.tau*u)
    if i==0:return [997+5*b,21,34+3*a,146+8*b,-.205+.227*a,.265+.045*b,t+7,.106,.09,.12,1.32]
    return [1803+3*b,5.1,66+1.93*a,73+5*b,-.16+.201*a,.131+.032*b,t+21,.901,.041,.107,1.298]
def loops():
    draw=open_city(1280,544)
    for i,name in enumerate(['Mountain','Moonbridge']):
        count,fps,pre=75,15,9
        lead=[];frames=[]
        for j in range(-pre,count):
            cam=camera(i,(j%count)/count,j/fps)
            img=Image.fromarray(draw(cam)).resize((960,408),Image.Resampling.LANCZOS)
            if j<0:lead.append(img);continue
            if j>=count-pre:
                k=j-count+pre
                img=Image.blend(img,lead[k],.5-.5*math.cos(math.pi*(k+1)/pre))
            frames.append(img)
            if j%25==0:print(name,j,flush=True)
        dt=[round(1000*(j+1)/fps)-round(1000*j/fps) for j in range(count)]
        frames[0].save(OUT/(name+'.webp'),save_all=True,append_images=frames[1:],quality=82,kmin=1,kmax=1,duration=dt,method=4,loop=0)
if __name__=='__main__':loops()
