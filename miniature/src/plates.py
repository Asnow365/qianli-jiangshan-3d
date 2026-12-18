from views import *
from PIL import ImageDraw
import math
P=Path(os.getenv('P','.'))
# Target, distance, azimuth, depression, clock, sunlight, solar yaw, solar altitude and lens
takes=[
 ('First',[12,4,-34,69,1.38,.202,3,.095,1.21,.165,1.58]),
 ('Long',[13,5,-32,108,1.67,.278,2,.10,1.42,.16,1.52]),
 ('Breeze',[17,5,-62,41,1.12,.283,4,.11,1.32,.15,1.66]),
 ('Lake',[6,2.2,7,44,.87,.267,7,.12,1.16,.13,1.72]),
 ('Island',[-19,4,14,50,.29,.22,8,.16,.21,.16,1.52]),
 ('Mid',[13,6.2,-34,21,2.26,.18,8,.14,2.54,.145,1.43]),
 ('Crest',[-437,38,-84,75,.43,.27,6,.108,.58,.14,1.6]),
 ('Village',[-42,3,18,46,1.16,.27,12,.116,.9,.129,1.47]),
 ('Wind',[25,1.18,-46,13,1.68,.145,0,.31,1.55,.14,1.71]),
 ('Dusk',[28,5,-37,105,1.06,.16,9,.433,1.19,.098,1.87]),
 ('Blue',[11,4,-132,122,1.36,.18,7,.139,1.19,.148,1.91]),
 ('High',[-316,28,-167,221,1.11,.29,8,.105,1.29,.19,1.68]),
 ('Moon',[13,4,-33,57,1.68,.138,8,.937,1.42,.133,1.38]),
 ('Chasm',[15,3,-157,35,2.28,.196,9,.115,2.44,.175,1.51]),
 ('Range',[-8,7,-58,227,1.37,.434,6,.13,1.05,.14,1.68]),
 ('Town',[12,4,-84,41,.667,.329,2,.18,.84,.12,1.52])]
def proof():
 d=open_city(720,320)
 for j in range(0,len(takes),8):
    sheet=Image.new('RGB',(1104,984))
    for i,(n,cam) in enumerate(takes[j:j+8]):
        im=Image.fromarray(d(cam))
        im.save(P/('checks/'+n+'.jpg'),quality=93)
        sheet.paste(im.resize((550,244),Image.Resampling.LANCZOS),(552*(i%2),246*(i//2)))
    sheet.save(P/('checks/sheet%d.jpg'%j),quality=94)
if __name__=='__main__':proof()
