from showcase import *
def loop(n,key):
    d=open_city(1152,504)
    frames=[]
    for i in range(80):
        angle=i*math.tau/80
        cam=B[n].copy()
        cam[4]+=sin(angle)*.163
        cam[3]*=1+.109*cos(angle)
        cam[5]+=.044*cos(angle)
        cam[0]+=cos(B[n][4])*3*sin(angle);cam[2]-=sin(B[n][4])*3*sin(angle)
        cam[6]=i/16+5
        im=Image.fromarray(d(cam))
        frames.append(im.resize((992,434),Image.Resampling.LANCZOS))
    frames[0].save(out/(key+'.webp'),save_all=True,append_images=frames[1:],duration=[62,63]*40,quality=83,method=4,loop=0)
    print(key,flush=True)
if __name__=='__main__':
    loop('First','Harbour');loop('Mirage','Lamps')
