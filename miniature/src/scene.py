from craft import *
import craft, shutil
from ground import height,H,wet,sites
from world import DT
from patterns import original
from collections import Counter
from scipy.spatial import cKDTree
folder=Path('demo/cache')
folder.mkdir(exist_ok=True,parents=True)
R.seed(137)
rng=np.random.default_rng(234)
library={};objects=[];cast=[];stops=[];anchors=[];foot=[];plants=[];docks=[]
def consume():
    space()
    fs=np.zeros(len(allFaces),DT)
    fs['p']=np.float32([f[:3] for f in allFaces])
    col=np.uint32([f[3] for f in allFaces])
    fs['color']=(col[:,None]>>[16,8,0])&255
    fs['id']=[f[4] for f in allFaces]
    allFaces.clear()
    a,b,c=fs['p'].transpose(1,0,2)
    return fs[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7]
def define(key,f,*args):
    if key not in library:
        assert not allFaces
        space();f(*args);library[key]=consume()
def place(key,x,y,z,a=0,s=1,kind='set'):
    objects.append((key,x,y,z,a,s,kind))
def prepare():
    for kind in ['house','hut','pavilion','tower']:
        for j in range(5):define(kind+str(j),building,kind,j)
    for j in range(16):define('pine'+str(j),pine,j)
    for kind in ['willow','green','blossom']:
        for j in range(7):define(kind+str(j),foliage,j,kind)
    for j in range(8):define('guest'+str(j),actor,j)
    for j in range(6):define('boat'+str(j),junk,j>=3,j)
def xy(x,z,a,i,j):return x+i*cos(a)-j*sin(a),z+i*sin(a)+j*cos(a)
def clear(x,z,r,ls):
    return all((x-u)**2+(z-v)**2>(rr+r)**2 for u,v,rr in ls)
def person_at(x,y,z,a,s,j=None):
    if j is None:j=R.randrange(8)
    place('guest'+str(j),x,y,z,a,s,'people')
def bridge(j,x,z,u,v,r,covered):
    def end(a):
        for d in np.arange(1,85,.125):
            q=xy(x,z,a,d,0)
            if height(*q)>.07:
                p=xy(x,z,a,d+1.12,0)
                if height(*p)>.05:return p
        raise ValueError((x,z))
    theta=atan2(v,u)
    start=end(theta+pi);finish=end(theta)
    d=math.dist(start,finish)
    assert height(*start)>.05 and height(*finish)>.05
    o.height=height
    o._landing=lambda x,z,r:(x,height(x,z),z)
    # Use the scroll's woodwork with a new profile sampled at both real abutments.
    def pedestrian(i,h,k,s):
        X,Z=xy(*start,theta,i,k)
        person_at(X,h+.018,Z,theta+(-1 if i<d/2 else 1)*pi/2,s)
    o.person=pedestrian
    o.span([start,finish],r,covered)
    y=max(min(d*.102,4.33),height(*start),height(*finish))+.13
    if covered:
        for i in [-1,1]:
            X,Z=xy(*start,theta,d/2+i*1.49,.37*i)
            person_at(X,y+.018,Z,theta+(.42 if i==1 else -.6),.82,3 if i==1 else 1)
    key='span'+str(j)
    library[key]=consume();place(key,0,0,0,kind='bridge')
    for t in np.arange(-.7,d+.7,.66):
        X,Z=xy(*start,theta,t,0)
        stops.append((X,Z,r*.69 if not covered or abs(t-d/2)>4.8 else r*1.42))
    anchors.append((j,start,finish,covered))
    print('Bridge',j,tuple(round(a,2) for a in start),tuple(round(a,2) for a in finish),round(d,1),covered)
# Breakpoints refer to original houses sorted from the right to the left of the silk.
groups=[
(0,56,-353,.83),(2,33,-278,1.19),(12,14,-264,.65),(13,18,-246,-.7),(14,37,-211,.73),
(22,28,-186,.08),(23,4,-199,.18),(24,9,-178,1.6),(27,-9,-158,-1.44),(34,6,-138,-1.12),
(45,60,-130,1.43),(46,17,-105,1.44),(53,12,-76,1.15),(58,4,7,1.59),(65,-8,-78,1.36),(76,-7,-60,.91),
(81,-18,-44,1.35),(82,-28,-38,.85),(89,-9,-46,.498),(90,-31,-54,.85),(94,-56,-37,1.12),
(95,-69,-40,-.3),(96,-70,0,1.47),(101,-46,4,.92),(105,-39,25,1.01),(106,-5,23,1.1),(107,-52,34,1.59),
(113,-66,63,.14),(114,-85,83,.9),(120,-49,92,.84),(125,-84,130,.93),(131,-133,183,1.45),
(144,-185,233,.2),(148,-196,304,.3),(151,-235,287,.81),(156,-222,269,.41),(167,-280,318,1.2),
(168,-280,331,.18),(174,-311,178,-1.43),(179,-250,23,1.08),(188,-466,33,.93),
(189,-430,-87,1.32),(206,-314,-206,1.28),(209,140,-93,-1.1),(220,122,-72,.8),(222,143,49,.44),(227,186,64,1.41)]
def support(x,z,y,s,a):
    space(x,z,a)
    for k in [-1.55,0,1.55]:
        for m in [-1.11,1.11]:
            u,v=xy(x,z,a,k*s,m*s)
            h=height(u,v)-.24*s
            beam((k*s,h,m*s),(k*s,y,m*s),.128*s,wood,n=4)
        beam((k*s,y-.159*s,-1.31*s),(k*s,y-.159*s,1.31*s),.115*s,o.cedar)
    space()
def lodge(number,x,z,s,a,kind):
    cands=[(x,z,0.)]
    best=None;score=1e4
    def search(rad,count):
        nonlocal score,best
        for i in range(count):
            d=rad*sqrt(i/count)
            u,v=xy(x,z,i*2.39996,d,0)
            if height(u,v)<.065 or not clear(u,v,2.18*s,foot) or not clear(u,v,2.17*s,stops):continue
            heights=[height(*xy(u,v,a,dx*s,dz*s)) for dx in [-1.76,-.9,0,.9,1.76] for dz in [-1.27,0,1.27]]
            lo,hi=min(heights),max(heights)
            if lo<.04 or hi-lo>s*1.93:continue
            effort=d*.146+(hi-lo)*.94
            if effort<score:
                score=effort;best=(u,v,lo,hi)
            if effort<d*.146+.02:break
    search(11,124)
    if not best:search(25,521)
    assert best is not None,(number,kind,x,z)
    x,z,lo,hi=best
    foot.append((x,z,s*2.23));y=hi+.167*s
    place(kind+str(number%5),x,y,z,a,s,'building')
    if y-lo>.69*s:support(x,z,y,s,a)
    else:
        space(x,z,a)
        box(0,lo-.24*s,0,3.58*s,y-lo+.17*s,2.57*s,0x99876a)
        space()
    return x,z
def village(homes):
    for gi,(j,tx,tz,angle) in enumerate(groups):
        part=homes[j:groups[gi+1][0] if gi+1<len(groups) else len(homes)]
        u,v=np.mean(np.array([r[:2] for r in part]),axis=0)
        built=[]
        for n,(xs,zs,size,a,kind) in enumerate(part):
            k=1.27 if abs(tz)<120 else 1.14
            scale=np.clip(size*k,.86,1.45)
            if kind=='tower':scale=1.47
            if kind=='pavilion':scale=max(1.18,scale)
            x,z=xy(tx,tz,angle,(xs-u)*.82,(zs-v)*1.24)
            built.append(lodge(j+n,x,z,float(scale),angle+a,kind))
        # A few colour accents and short paths at the original group centroid.
        for u,v in built:
            footpoint=min([q for q in built if q!=(u,v)] or [(u,v)],key=lambda q:math.dist(q,(u,v)))
            if 4.8<math.dist(footpoint,(u,v))<12:trail([(u,v),footpoint],.54)
    print('Houses',len(foot))
def trail(points,r):
    last=None
    for (x,z),(u,v) in zip(points,points[1:]):
        d=math.dist((x,z),(u,v))
        a=atan2(v-z,u-x)
        for t in np.linspace(0,d,max(3,int(d*4))):
            pts=[xy(x,z,a,t,k*r) for k in [-.5,.5]]
            pts=[(i,height(i,j)+.025,j) for i,j in pts]
            if min(p[1] for p in pts)<.052:last=None;continue
            if last:q(*last,*reversed(pts),0xd4ae6f)
            last=pts
def landing(x,z,a,d,market=False):
    # Walk a ray from the village to deep enough water for a loading pier.
    for u in np.arange(0,13,.25):
        if height(*xy(x,z,a,u,0))==0:break
    else:return
    x,z=xy(x,z,a,u-1.8,0)
    if not clear(x,z,1.36,stops) or not clear(x,z,1.3,foot):return
    width=3.2 if market else 2.15
    h=max(.722,height(x,z)+.22)
    space(x,z,a)
    for i in range(math.ceil(d/.37)):
        b=i*.37
        box(b,h-.12,0,.361,.12,width,tint(0xb97445,un(.94,1.18)))
        stops.append((*xy(x,z,a,b,0),width*.56))
        if i%4==0:
            for side in [-1,1]:
                m=side*(width-.14)*.5
                beam((b,-.39,m),(b,h+.31,m),.119,wood,.107,5)
                if i%8==0:bulb(b,h+.31,m,.14,.067,0xd2985f,5)
    for side in [-1,1]:
        beam((-.25,h-.17,side*width*.44),(d+.12,h-.17,side*width*.44),.141,wood)
    if market:
        for t in [1.5,4.5]:
            for b in [-1,1]:beam((t,h,b*1.36),(t,h+2.23,b*1.36),.069,wood)
        for i in range(6):
            b=i*.58+1.23
            for d0 in [-1,1]:
                q((b,h+2.72,0),(b+.58,h+2.72,0),(b+.58,h+2.1,d0*1.7),(b,h+2.1,d0*1.7),0xd44c27 if i%2 else 0xffda89)
        for j in range(3):
            box(1.94+j*.91,h,.8,.81,.57,.52,0x936338)
            for k in range(6):bulb(1.72+j*.91+.206*(k%3),h+.59,.681+.23*(k//3),.118,.093,0xf7a126 if j else 0x9ad843)
        person_at(*xyz(x,h,z,a,2.7,-.029),a,.91,3)
    else:
        for b in [-1,1]:bulb(d-2.3,h+.234,b*.45,.325,.32,0xb47136,8)
    space()
    person_at(*xyz(x,h,z,a,d-1.18,-.24),a-1.2,.87,4 if not market else 7)
    docks.append((x,z,a,d))
def xyz(x,y,z,a,u,v):
    X,Z=xy(x,z,a,u,v);return X,y,Z
def passengers(count):
    for i in range(count):
        for j in range(70):
            n=(i*47+j)%len(foot)
            key,x,y,z,a,s,k=[ob for ob in objects if ob[-1]=='building'][n]
            u,v=xy(x,z,a,un(-1.47,1.47)*s,un(2.,3.93)*s)
            h=height(u,v)
            if h<.072 or not clear(u,v,-.18,foot) or not clear(u,v,.38,stops):continue
            if abs(height(u+.25,v)-h)>.125:continue
            person_at(u,h-.021,v,a+un(-1.1,1.1),un(.74,.962))
            stops.append((u,v,.47));break
def forest():
    used=set();pt=[]
    def tree(x,z,s,kind=None):
        if height(x,z)<.077:return
        if not clear(x,z,.61*s,foot) or not clear(x,z,.888*s,stops):return
        cell=(round(x/1.35),round(z/1.35))
        if cell in used:return
        if kind is None:kind=pick(['pine']*7+['green']*4+['blossom']+['willow']*2)
        if height(x,z)>6:kind=pick(['pine']*4+['green'])
        used.add(cell)
        place(kind+str(R.randrange(16 if kind=='pine' else 7)),x,height(x,z)-.02,z,un(0,6.28),s,'tree')
    for x,z,s in foot:
        for t in range(5):
            a=un(0,6.28);r=un(3.2,9.7)
            tree(x+cos(a)*r,z+sin(a)*r,un(.48,1.51))
    for x,z in [(18,-65),(7,2),(-12,-54),(-27,-29),(-37,14),(8,-96),(21,-118),(0,-141),(-11,-119),(-47,36),(127,-88),(-8,24),(142,-72)]:
        for _ in range(33):
            tree(x+un(-11,11),z+un(-9,9),un(.59,1.88))
    # Full-resolution terrain collars define additional wooded headlands.
    for x,z in sites+[(un(-108,221),un(-286,154)) for _ in range(160)]:
        for t in range(24):
            a=un(0,6.28);r=un(1,22)
            tree(x+cos(a)*r,z+sin(a)*r,un(.41,1.29))
    print('trees',len(used))
def launch(b):
    centers=[(79,-354),(83,-286),(31,-233),(65,-206),(84,-147),(33,-177),(54,-83),(32,-98),(35,-54),(22,-53),(29,-33),(6,-24),(43,-17),(-14,-6),(18,-9),(-27,2),(-20,27),(21,25),(77,0),(107,-83),(115,-55),(132,-40),(19,76),(44,99),(24,151),(-80,212),(-119,272),(-187,271),(-194,252),(-228,318),(108,76),(171,60),(175,-8),(218,-228),(299,-493),(335,-902),(-231,-798),(-518,-780),(-12,912),(-83,568)]
    spots=[];preferred=[(25,-46,1.96),(32,-28,1.44),(4,-14,-.45),(-23,9,.18),(45,-120,.36),(9,-154,1.35)]
    for i,(x0,z0,s0,a,sail) in enumerate(b):
        x,z=centers[(i-6)%len(centers)]
        s=min(1.53,max(.91,s0*1.48))
        angle=a+un(-1.55,1.55)
        if i<len(preferred):x,z,angle=preferred[i];s=1.32;sail=i in [1,5]
        for k in range(530):
            r=0 if k==0 else sqrt(k)*3
            u=x+r*cos(k*2.4);v=z+r*sin(k*2.4)
            if height(u,v)>0 or not clear(u,v,3.5*s,stops+spots):continue
            if all(height(*xy(u,v,angle,ss,dd))==0 for ss in np.arange(-3.5*s,3.51*s,.43) for dd in [-1.25*s,0,1.25*s]):break
        else:raise ValueError(i)
        spots.append((u,v,3.61*s))
        place('boat'+str(i%3+3*int(sail)),u,0.,v,angle,s,'boat')
    print('sampans',len(spots))
def stone(j):
    rnd=random.Random(83*j)
    for k in range(3):
        t=rnd.choice([0x675548,0x806644,0x636658,0x627453,0x655242,0x384843])
        u=k*.63
        a=rnd.uniform(.25,.71)
        bulb(u,.055,.14*sin(k),a,a*rnd.uniform(.63,1.07),t,5,rz=.91)
        if j%2:bulb(u-.05,a*.52,.14*sin(k),a*.71,a*.36,0x799047,5,4,rz=.88)
def reeds(j):
    g=random.Random(377+j)
    for i in range(11):
        x,z=g.uniform(-.59,.59),g.uniform(-.43,.43)
        col=pick([0xafb441,0x527637,0x6a9546,0xdab654])
        for k in (-1,1):
            h=g.uniform(.31,.94)
            tri((x-.07,-.18,z),(x+.056,-.18,z+.067),(x+.24*k,h,z+.075*k),col,4)
        if i%4==0:bulb(x,.67,z,.038,.142,0x98632f,4)
def margins():
    from scipy import ndimage
    for i in range(5):
        define('stone'+str(i),stone,i);define('reed'+str(i),reeds,i)
    rim=(~wet)&ndimage.maximum_filter(wet,3)
    points=np.argwhere(rim[912:1360,1290:1620])
    boats=[(x,z,3.84*s) for key,x,y,z,a,s,k in objects if k=='boat']
    for j,i in enumerate(rng.permutation(len(points))[:1400]):
        z,x=points[i]
        x=float(x)-110;z=float(z)-288
        if not clear(x,z,1.17,stops+boats) or not clear(x,z,.31,foot):continue
        kind=pick(['stone','stone','reed'])
        place(kind+str(j%5),x,height(x,z)-.092,z,un(-3,3),un(.53,1.16),'bank')
    print('bank stones and reeds',sum(i[-1]=='bank' for i in objects))
def save():
    np.savez(folder/'library.npz',**library)
    ship=0;out=folder/'land.bin'
    shutil.copyfile(folder/'t.bin',out)
    with out.open('ab') as stream:
        for key,x,y,z,a,s,k in objects:
            f=library[key].copy()
            c=cos(a);b=sin(a)
            f['p']=(f['p']@np.float32([[c,0,b],[0,1,0],[-b,0,c]]))*s+np.float32([x,y,z])
            if k=='people':
                f['g']=3+len(cast);cast.append((x,y,z,0.))
            if k=='boat':
                f['g']=1;f['uv'][:,:4]=[ship,round(x*10),round(z*10),round(a*1000)];ship+=1
            f.tofile(stream)
    np.asarray(cast,'<f4').tofile(folder/'actors.bin')
    print(Counter(i[-1] for i in objects),out.stat().st_size//56,'faces')
    (folder/'objects.json').write_text(json.dumps(objects))
    (folder/'stops.json').write_text(json.dumps([anchors,docks]))
def setup():
    h,b,l,p=original()
    prepare()
    for j,q0 in enumerate([(2,-159,1,0,2.24,True),(41,-114,1,0,1.67,False),(14,-37,12,-67,3.36,True),(-24,15,1,0,2,True),(-181,264,0,1,2,True),(166,60,1,0,1.67,False),(-61,76,1,0,1.35,False)]):
        bridge(j,*q0)
    village(h)
    for a in [[(18,-65),(7,-70),(0,-78),(-12,-71),(-18,-44),(-33,-35)],[(8,-4),(5,7),(3,15),(-4,24)],[(-38,15),(-47,24),(-51,40)]]:
        trail(a,1.06)
    for args in [(18,-83,.08,10,True),(16,-59,.9,8),(9,8,-.04,10,True),(-40,7,.04,9),(-21,-28,.8,9,True),(23,-124,-.2,9),(37,-179,.15,9),(131,-77,2.52,10,True),(-183,246,1.5,8),(-51,116,.58,12,True)]:
        landing(*args)
    for z in range(-140,42,6):
        if (z>-68 and z<-5) or z>20:continue
        x=16 if z<-62 else 2
        if height(x,z)<.05:continue
        if not clear(x+7,z,8.61,[(i,j,4) for i,j,*_ in docks]):continue
        landing(x,z,un(-.28,.28),un(7.1,11.1),True)
    library['shore']=consume();place('shore',0,0,0)
    print('docks',docks)
    passengers(len(p)+36)
    launch(b);forest()
    margins()
    save()
if __name__=='__main__':setup()
