"""A single continuous orbit on the lake. Motion and glints return to the initial phase."""
from film import take
from PIL import Image
import math
frames=[]
for i in range(96):
    p=math.tau*i/96
    s,c=math.sin(p),math.cos(p)
    cam=[-9900+1180*s,498+90*c,-2180-772*s,19100+1750*c,61+10*s,5+1.78*c,2.36]
    im=take(1128,480,cam,t=5+2.8*s,tone=.32,step=2,sun=(.725+0.163*s,.162-.06*c))
    frames.append(im.resize((940,400),Image.Resampling.LANCZOS))
frames[0].save('images/Passage.webp',save_all=True,append_images=frames[1:],duration=80,quality=82,method=4,loop=0)
