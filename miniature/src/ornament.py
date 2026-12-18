"""Scale details placed with coordinates from the handscroll, before perspective."""
from math import cos, sin, pi, sqrt, hypot, atan2, ceil
from random import Random
from land import site, height
from watercity import space, q, tri, beam, box, bulb, tint, person, allFaces, vessels

ink, bark, cedar, red = 0x222e32, 0x483829, 0x74442c, 0x93432b
slate, pale, brass = 0x38454a, 0xefdebc, 0xe0ae5d
_homes, _boats, _piers = [], [], []
_pending_trees, _pending_boats = [], []
_strokes = set()
_trees = set()


def plant():
    """Resolve soft anchors after buildings, bridges and trails are present."""
    for args in _pending_trees:
        _pine(*args)
    for args in _pending_boats:
        _sampan(*args)
    _pending_trees.clear()
    _pending_boats.clear()


def pine(x,v,s=1):
    _pending_trees.append((x,v,s))


def sampan(x,v,s=1,angle=0,sail=False):
    _pending_boats.append((x,v,s,angle,sail))


def _rng(x,v):
    return Random(round(x*83963) + round(v*373)*398883)


def _spots(x,z,r):
    yield x,z,0.
    for i in range(1,45):
        d=r*sqrt(i/44)
        yield x+cos(i*2.39996)*d, z+sin(i*2.39996)*d, d


def _foot(x,v,s):
    """Seek a root on solid ground near an ink mark."""
    x,_,z=site(x,v)
    for u,w,d in _spots(x,z,3.2*s):
        if not 118.3<u<2456.7 or not -125<w<119: continue
        h=height(u,w)
        if h>.031 and all((u-a)**2+(w-b)**2>(r+.32*s)**2 for a,b,r in _homes):
            return u,h,w


def _pine(x,v,s=1):
    pos=_foot(x,v,s)
    if not pos: return
    x,y,z=pos
    key=(round(x*1.55),round(z*1.55))
    if key in _trees or (round(x),round(z)) in _strokes:return
    if any((x-a)**2+(z-b)**2<(r+.73*s)**2 for a,b,r in _piers):return
    _trees.add(key)
    rnd=_rng(x,z)
    s*=rnd.uniform(.87,1.17)
    space(x,z,rnd.random()*pi*2)
    # Forked cloud pines with swept, asymmetric branch pads. Each pad has
    # overlapping lobes of different scale and small brush-like leaf tips.
    un=rnd.uniform
    h=s*un(3.6,5.5)
    k=un(-1.28,1.28)*s
    spine=[(0,y-.31*s,0),(.36*k+.14*s,y+.32*h,-.08*s),
           (.71*k-.16*s,y+.56*h,.16*s),(.8*k+.13*s,y+.79*h,.1*s),
           (k,y+h,-.053*s)]
    for i in range(4):
        beam(spine[i],spine[i+1],s*(.144-.027*i),bark,s*(.115-.027*i),3)
    color=rnd.choice([0x204439,0x193935,0x345939,0x48623f,0x56623a,0x163e37,0x465f47])

    def pad(mid,r,hue,theta):
        x,y,z=mid
        top=(x+r*un(-.29,.29),y+r*un(.31,.49),z+r*un(-.21,.21))
        bottom=(x,y-r*.228,z)
        ring=[]
        count=5 if r>.52*s else 4
        for i in range(count):
            angle=theta+i*2*pi/count
            u=r*un(.74,1.28)
            ring.append((x+u*cos(angle),y+r*un(-.14,.19),z+.76*u*sin(angle)))
        shade=tint(hue,.72)
        for i,p in enumerate(ring):
            v=ring[i-1]
            tri(top,p,v,tint(hue,un(.89,1.19)),4)
            tri(bottom,v,p,shade,4)
            if i in (1,3):
                # Sparse needle strokes interrupt the contour.
                mark=(1.27*p[0]-.27*x,p[1]+un(-.22,.19)*r,1.27*p[2]-.27*z)
                tri(mid,mark,tuple(.72*a+.28*b for a,b in zip(p,v)),tint(hue,un(.84,1.36)),4)
    for i in range(5):
        t=i*2.51+un(-.56,.56)
        c,b=cos(t),sin(t)
        r=un(.82,1.22)*s*(1-.075*i)
        a=spine[min(i+1,4)]
        if i<4:
            reach=r*un(.86,1.49)
            knee=(a[0]+c*reach*.59,a[1]+un(.145,.36)*s,a[2]+b*reach*.59)
            end=(a[0]+c*reach,a[1]+un(.38,.68)*s,a[2]+b*reach)
            beam(a,knee,.085*r,bark,.062*r,3)
            beam(knee,end,.062*r,bark,.024*r,3)
        else:
            end=a
            knee=spine[3]
        hue=tint(color,un(.85,1.11)+i*.049)
        pad(end,.7*r,hue,t)
        for side in (-1,1):
            reach=un(.47,.71)*side*r
            tip=(end[0]-reach*b-.14*r*c,end[1]+r*un(-.16,.23),end[2]+reach*c-.14*r*b)
            beam(knee,tip,.041*r,bark,.012*r,3)
            pad(tip,un(.38,.56)*r,tint(hue,un(.87,1.28)),t+side)
    space()


def grove(x,v,n=7,r=4,s=1):
    rng=_rng(x,v)
    phase=rng.uniform(0,2*pi)
    for i in range(n):
        d=sqrt((i+.05)/max(n,1))*r
        a=phase+i*2.4
        pine(x+cos(a)*d,v+sin(a)*d*.47,s*rng.uniform(.64,1.17))


def _roof(y,a,b,s,hue,hip=False):
    # The ridge line and eaves turn up independently. A four-sided hip
    # shortens the ridge, with little terminal ornaments above the corners.
    k=.37 if hip else .87
    rise=b*(.68 if hip else .55)
    def p(u,t,side):
        return (a*u*(k+(1-k)*t),y+rise*(1-t)**1.65+s*(.13+.21*t)*u**6,side*b*t)
    for side in [-1,1]:
        for j in range(-3,3):
            u=j/3
            w=(j+1)/3
            for i in range(3):
                t=i/3
                v=(i+1)/3
                q(p(u,t,side),p(w,t,side),p(w,v,side),p(u,v,side),
                  tint(hue,1.16-i*.078+j*.013))
            pa=p(u,1,side)
            pb=p(w,1,side)
            q(pa,pb,(pb[0],pb[1]-s*.114,pb[2]),(pa[0],pa[1]-s*.114,pa[2]),ink)
        for i in range(3):
            t=i/3
            v=(i+1)/3
            if i:
                q(p(side,t,1),p(side,t,-1),p(side,v,-1),p(side,v,1),tint(hue,.84))
            else:
                tri(p(side,t,1),p(side,v,-1),p(side,v,1),tint(hue,.84))
            if hip:
                for k2 in [-1,1]:
                    beam(p(side,t,k2),p(side,v,k2),s*.059,slate,n=3)
        beam(p(side,0,1),(side*(a*k+.16*s),y+rise+.36*s,0),s*.094,ink,s*.04)
    beam(p(-1,0,1),p(1,0,1),s*.089,tint(hue,1.16))
    # Round ceramic tile caps and a lighter glaze on the edge of every wing
    for side in (-1,1):
        for j in range(6):
            w=p(j/3-1,1,side)
            v=p((j+1)/3-1,1,side)
            beam(w,v,.038*s,0x4b8281,n=3)
        if a>2.51*s:
            for j in range(-15,16):
                u=j/15
                for i in range(3):
                    beam(p(u,i/3,side),p(u,(i+1)/3,side),s*.021,0x38667a,n=3)
    return y+rise


def _hall(y,s,kind):
    hut=kind=='hut'
    paw=kind=='pavilion'
    tower=kind=='tower'
    a=(1.4 if tower or paw else 1.65)*s
    b=1.15*s
    h=(1.53 if hut else 1.86)*s
    hue=0x90704b if hut else slate
    wall=0xd9b884 if hut else pale
    for level in range(3 if tower else 1):
        open_floor=paw or (tower and level==2)
        if not open_floor:
            box(0,y,0,2*a,h+.13*s,2*b,wall)
            for face in [-1,1]:
                z=face*(b+.021*s)
                # Lighted paper shutters either side of the central doorway.
                for j in [-1,0,1]:
                    u=a*j*.657
                    lo=y+(.4 if j else .01)*s
                    wide=a*.49
                    hi=y+1.37*s
                    q((u-wide/2,lo,z),(u+wide/2,lo,z),(u+wide/2,hi,z),(u-wide/2,hi,z),
                      bark if not j else 0x926d45,11 if j else 0)
                    if j:
                        beam((u,lo,z),(u,hi,z),s*.052,bark,n=3)
                        beam((u-wide/2,hi-.22*s,z),(u+wide/2,hi-.22*s,z),s*.04,bark,n=3)
        for side in [-1,1]:
            z=side*(b+.055*s)
            box(0,y+h-.15*s,z,2*a+.27*s,.21*s,.17*s,red if open_floor else cedar)
            for j in (-1,1) if open_floor else (-1,-.33,.33,1):
                beam((j*a,y,z),(j*a,y+h+.21*s,z),.096*s,red if open_floor else cedar)
            if open_floor:
                beam((-a,y+.34*s,z),(a,y+.34*s,z),.055*s,red)
                beam((side*a,y+.34*s,b),(side*a,y+.34*s,-b),.055*s,red)
                beam((side*a,y+h,z),(side*a,y+h-.4*s,z),.021*s,bark)
                bulb(side*a,y+h-.43*s,z,.139*s,.20*s,0xe37f33,5,12)
        cap=_roof(y+h,a+.48*s,b+.43*s,s,hue,paw or tower)
        if tower and level<2:
            y=cap-.52*s
            a*=.85
            b*=.85
            box(0,y-.12*s,0,2*a+.59*s,.145*s,2*b+.59*s,red)
    if tower or paw:
        beam((0,cap,0),(0,cap+.57*s,0),.15*s,ink,.026*s,6)
        bulb(0,cap+.32*s,0,.11*s,.115*s,brass,5)


def home(x,v,s=1,angle=0,kind='house'):
    x,y,z=site(x,v)
    # Avoid a flat stamp hovering above a tilted hill. The footings reach
    # below all four corners, with preference given to sites on natural flats.
    c,t=cos(angle),sin(angle)
    corners=[(i*c-j*t,i*t+j*c) for i in (-1.7*s,1.7*s) for j in (-1.2*s,1.2*s)]
    score=float('inf')
    corners.extend([(i*c-j*t,i*t+j*c) for i,j in [(1.65*s,0),(-1.65*s,0),(0,1.17*s),(0,-1.17*s)]])
    for a,b,d in _spots(x,z,max(9*s,6)):
        if not 118+2*s<a<2457-2*s:continue
        center=height(a,b)
        if center<.035 or any((a-u)**2+(b-w)**2<(r+1.95*s)**2 for u,w,r in _homes):
            continue
        samples=[height(a+i,b+j) for i,j in corners]+[center]
        lo=min(samples)
        hi=max(samples)
        effort=(hi-lo)+.19*d+max(0,-lo)*2+.21*abs(50+.5*b-.866*hi-v)
        if effort<score:
            score=effort
            best=a,b,hi,lo
            if score<.31*s:break
    if score==float('inf'):return
    a,b,hi,lo=best
    if hi-lo>3.9*s:return
    _homes.append((a,b,2.01*s))
    space(a,b,angle)
    y=hi+.11*s
    if hi-lo>1.17*s or lo<-.1:
        # An open timber trestle carries the floor over sloping ground.
        for i in (-1.57,0,1.57):
            for j in (-1.13,1.13):
                beam((i*s,lo-.19*s,j*s),(i*s,y,j*s),.147*s,bark)
            beam((i*s,y-.174*s,-1.32*s),(i*s,y-.174*s,1.32*s),.135*s,cedar)
        for j in (-1.13,1.13):
            beam((-1.85*s,y-.12*s,j*s),(1.85*s,y-.12*s,j*s),.128*s,cedar)
    else:
        box(0,lo-.15*s,0,3.51*s,y-lo+.12*s,2.55*s,0x99866a)
    box(0,y-.048*s,0,3.75*s,.093*s,2.72*s,0xd2be94)
    _hall(y,s,kind)
    space()


def hamlet(x,v,n=4,s=1):
    a=_rng(x,v).uniform(-.41,.41)
    cols=max(1,ceil(sqrt(n)))
    for j in range(n):
        u=((j%cols)-(cols-1)*.5)*4.67*s
        w=(j//cols-((n-1)//cols)*.5)*4.5*s
        home(x+cos(a)*u-sin(a)*w,v+.5*(sin(a)*u+cos(a)*w),s,a,'house' if j%3!=1 else 'hut')


def traveler(x,v,s=1):
    p=_foot(x,v,s)
    if p:
        a,y,b=p
        space(a,b,_rng(x,v).uniform(-pi,pi))
        person(0,y-.035*s,0,.836*s)
        space()


def _sampan(x,v,s=1,angle=0,sail=False):
    # Leave enough shoal clearance for the animated oarsman, yaw and drift.
    c,t=cos(angle),sin(angle)
    z=(v-50)*2
    shape=[(i*c-j*t,i*t+j*c) for i in [j*(.44*s+.073) for j in range(-8,9)]
           for j in (-.65*s,0,.65*s)]
    for a,b,d in _spots(x,z,max(s*12.5,9)):
        if not 118+4*s<a<2457-4*s or abs(b)>103 or height(a,b)>=-.04:continue
        if any((a-u)**2+(b-w)**2<(r+3.64*s)**2 for u,w,r in _piers+_homes):continue
        if any((a-u)**2+(b-w)**2<(r+2.88*s)**2 for u,w,r in _boats):continue
        if all(height(a+i,b+j)<-.012 for i,j in shape):break
    else:return
    x,z=a,b
    _boats.append((x,z,2.88*s))
    start=len(allFaces)
    space(x,z,angle)
    dark=bark
    hue=_rng(x,v).choice([0x806343,0x955c34,0x7e543a])
    def edge(k,j):
        return 3*s*k,s*(.297+.299*k**4),s*j*.57*(1-.89*k**4)
    for i in range(10):
        u=i*.2-1
        w=u+.2
        q(edge(u,-1),edge(u,1),edge(w,1),edge(w,-1),tint(hue,1.42 if i%2 else 1.31))
        for side in [-1,1]:
            a,b=edge(u,side),edge(w,side)
            q(a,b,(b[0]*.9,-s*.18,b[2]*.69),(a[0]*.9,-s*.18,a[2]*.69),hue)
            q(a,b,(b[0],b[1]+s*.064,b[2]),(a[0],a[1]+s*.064,a[2]),dark)
    for side in [-1,1]:
        a,b=edge(side,1),edge(side,-1)
        q(a,b,(b[0]*.9,-s*.18,b[2]*.69),(a[0]*.9,-s*.18,a[2]*.69),dark)
    if sail:
        h=4.37*s
        beam((0,.28*s,0),(0,h,0),s*.061,bark,.026*s)
        def sailpoint(k,side):
            return ((side*(.98-.27*k)-.074*k)*s,(1.34+2.71*k)*s,(side*.34+.48*sin(pi*k))*s)
        for k in range(6):
            t=k/6
            q(sailpoint(t,-1),sailpoint(t,1),sailpoint(t+1/6,1),sailpoint(t+1/6,-1),
              0xffecc2 if k%2 else 0xf3dcaa)
            beam(sailpoint(t,-1.05),sailpoint(t,1.05),.022*s,0x956637,n=3)
        for side in [-1,1]:
            beam((0,h-.27*s,0),edge(.83*side,1),.012*s,bark,n=3)
        tri((0,h,0),(0,h-.28*s,0),(-.89*s,h-.17*s,.21*s),0xb6492b)
    else:
        # Split bamboo shelter with hoop ribs.
        def arch(k,i):
            return k*s,s*(.28+.735*sin(i*pi/6)),s*.547*cos(i*pi/6)
        for j in range(6):
            q(arch(-1.72,j),arch(.53,j),arch(.53,j+1),arch(-1.72,j+1),
              0xaf894d if j%2 else 0xb89555)
            for k in (-1.73,.54):
                q(arch(k,j),arch(k,j+1),arch(k-.055,j+1),arch(k-.055,j),bark)
    # A figure in a straw rain cape, with the sweep trailing to starboard.
    beam((1.57*s,.30*s,0),(1.40*s,1.14*s,0),s*.247,0x343c42,s*.159,5)
    beam((1.41*s,.89*s,0),(1.40*s,1.16*s,0),s*.32,hue,s*.19,5)
    bulb(1.4*s,1.22*s,0,.128*s,.168*s,0xce9668,4)
    bulb(1.4*s,1.367*s,0,.324*s,.13*s,0xbe9351,5)
    beam((1.39*s,1.064*s,.124*s),(1.64*s,.92*s,.35*s),.084*s,0x394748)
    beam((1.27*s,1.19*s,.16*s),(3.06*s,-.19*s,1.16*s),.033*s,bark)
    beam((2.67*s,.12*s,.96*s),(3.06*s,-.19*s,1.16*s),.069*s,bark,.091*s)
    vessels.append((start,len(allFaces),x,z,angle))
    space()


def _landing(x,v,r):
    # A bridge's two abutments belong to the *low* bank, which may be in
    # front of a village or partly hidden by a mountain from the scroll view.
    z=2*(v-50)
    val=float('inf')
    best=x,.12,z
    for a,b,d in _spots(x,z,min(4,r)):
        h=height(a,b)
        if h>.025 and h+.28*d<val:
            best=a,h,b
            val=h+.28*d
    return best


def _bridge_hall(u,h,s):
    # Raise an open viewing hall on a square of extra piles. The lower
    # pavilion is flanked by benches, with a clerestory above the deck.
    space(*u)
    box(0,h-.31*s,0,7.52*s,.32*s,4.36*s,cedar)
    for side in [-1,1]:
        for j in [-3,-1,1,3]:
            z=1.79*s*side
            beam((s*j,-.31,z),(s*j,h+2.19*s,z),.133*s,bark,.09*s,5)
            box(s*j,h+1.78*s,z,.4*s,.23*s,.4*s,red)
            if abs(j)==1:
                bulb(j*s,h+1.66*s,z,.141*s,.225*s,0xe68937,5,12)
        beam((-3.16*s,h+.37*s,z),(3.16*s,h+.37*s,z),.131*s,red)
        box(0,h+1.99*s,z,7.43*s,.21*s,.214*s,red)
        for j in [-3,0,3]:
            beam((j*s,h-.72*s,z*.58),(j*s,h-.26*s,z*1.19),.091*s,bark)
    lower=_roof(h+2.21*s,4.54*s,2.62*s,s,slate,True)
    box(0,lower-.5*s,0,3.15*s,.92*s,2.09*s,red)
    for j in [-1,1]:
        z=1.06*s*j
        for k in [-1,0,1]:
            box(k*.91*s,lower-.14*s,z,.728*s,.439*s,.042*s,0xb49261,11)
    for d in (-1,1):
        for v in [-1.32,1.32]:
            box(v*s,lower-.33*s,d*1.089*s,.106*s,.72*s,.09*s,brass)
        for i in (-2,-1,1,2):
            box(i*.51*s,lower-.102*s,d*1.088*s,.052*s,.40*s,.059*s,cedar)
        for m in (-2,2):
            beam((m*s,h+2.13*s,d*2.134*s),(m*s,h+1.43*s,d*2.134*s),.019*s,bark)
            bulb(m*s,h+1.51*s,d*2.134*s,.167*s,.224*s,0xe64a1e,8,12)
            for r in [-1,1]:
                beam((m*s,h+1.25*s,d*2.134*s),(m*s,h+1.51*s+r*.18*s,d*2.134*s),.028*s,brass,n=4)
    cap=_roof(lower+.4*s,2.39*s,1.89*s,s,slate,True)
    beam((0,cap,0),(0,cap+.71*s,0),.156*s,ink,.021*s,6)
    bulb(0,cap+.35*s,0,.133*s,.147*s,brass,6)


def span(points,width=2,covered=False):
    if len(points)<2:return
    (x,v),(a,b)=points[0],points[-1]
    length=hypot(a-x,2*(b-v))
    radius=length*.18
    x,y,z=_landing(x,v,radius)
    a,h,k=_landing(a,b,radius)
    length=hypot(a-x,k-z)
    if length<.25:return
    angle=atan2(k-z,a-x)
    c,t=cos(angle),sin(angle)
    space(x,z,angle)
    # The profile is specified in painted coordinates so the crest of the
    # timberwork remains directly underneath the marked hall.
    u=length*.5
    peak=min(length*.102,4.33)
    if len(points)>=3:
        j=len(points)//2
        X,V=points[j]
        if abs(c)>.35:u=min(.7*length,max(.3*length,(X-x)/c))
        peak=min(max(.13,peak*.69,(50+.5*(z+u*t)-V)/.8660254),length*.134)
    # Keep both outside beams above the higher side of an uneven bank.
    # Steps lead to the raised threshold, rather than ending it in mid-air.
    def landing_height(p,g,sign):
        threshold=max(height(x+(p+sign*j)*c-w*t, z+(p+sign*j)*t+w*c)
                      for j in (0,.66,1.28,2.3) for w in (-width*.5,0,width*.5))
        floor=min(g+.78,max(g,threshold))
        box(p-.09*sign,-.34,0,.42,floor+.45,width,0xab916a)
        for i in range(1,4):
            box(p-(.159+i*.273)*sign,-.34,0,.274,
                floor+.45-(floor-g+.12)*i*.274,width*.966,0xccac76)
        return floor
    y=landing_height(0,y,1)
    h=landing_height(length,h,-1)
    crest=max(y,h,peak)+.13
    s=min(width*.46,length*.069,1.28)
    hall=covered and length>4
    flat=s*3.58 if hall else 0.
    scale=min(1.,width*.56)
    def deck(q):
        if abs(q-u)<=flat:return crest
        if q<u:return y+.12+(crest-y-.12)*(q/(u-flat))**.92
        return h+.12+(crest-h-.12)*(max(0.,length-q)/(length-u-flat))**.92
    n=max(2,round(length/(2.35*max(.6,scale))))
    r=width*.5
    marks=sorted({length*j/n for j in range(n+1) if abs(length*j/n-u)>flat+.12}|{u-flat,u+flat})
    for i,lo in enumerate(marks):
        _piers.append((x+lo*c,z+lo*t,2.4*s if hall and abs(lo-u)<flat+.1 else r))
        if i==0 and hall:
            _piers.append((x+u*c,z+u*t,3.04*s))
        floor=deck(lo)
        if not hall or abs(lo-u)>flat+.075:
            for side in [-1,1]:
                w=side*r*.89
                beam((lo,-.35,w*.93),(lo,floor+.544*scale,w),.103*scale,bark,.067*scale)
                if i and i<len(marks)-1 and floor>.95:
                    beam((lo,floor-.879,w),(lo+.568,floor-.16,w),.073*scale,cedar)
                    beam((lo,floor-.879,w),(lo-.568,floor-.16,w),.073*scale,cedar)
            if length>39 and 2<i<len(marks)-2 and i%3==0:
                for side in [-1,1]:
                    a=side*r*.89
                    beam((lo,floor+.4,a),(lo,floor+1.37,a),.043,bark)
                    bulb(lo,floor+1.27,a,.115,.165,0xd64528,7,12)
            beam((lo,floor-.23,-r),(lo,floor-.23,r),.133*scale,cedar)
        if i==0:continue
        v=marks[i-1]
        h0=deck(v)
        if hall and abs((v+lo)/2-u)<flat:continue
        def board(z,offset=0):
            return (v,h0+offset,z),(lo,floor+offset,z)
        q(*board(-r),*reversed(board(r)),0xc3a069 if i%2 else 0xba985e)
        q(*board(r,-.199),*reversed(board(-r,-.199)),bark)
        for side in [-1,1]:
            w=side*r
            q(*board(w),*reversed(board(w,-.199)),cedar)
            beam(*board(w*.89,.423*scale),.053*scale,red)
            if length>14:beam(*board(w*.89,.15*scale),.038*scale,cedar)
    for frac in ([.24,.69] if length>23 else [.33] if length>11 else []):
        p=frac*length
        person(p,deck(p),.47*r if frac<.5 else -.41*r,.72*scale)
    if hall:
        _bridge_hall((x+u*c,z+u*t,angle),crest,s)
    space()


def _stroke(points,step):
    if not points:return []
    route=[site(*points[0])]
    for (x,v),(a,b) in zip(points,points[1:]):
        n=ceil(hypot(a-x,b-v)/step)
        for j in range(1,n+1):
            route.append(site(x+(a-x)*j/n,v+(b-v)*j/n))
    return route


def path(points,width=.65):
    # Terrain below the middle and both edges is sampled separately. Cut
    # the trail at contour occlusions, so it never crosses the sky as a cord.
    space()
    route=_stroke(points,.345)
    prev=None
    for j,(x,y,z) in enumerate(route):
        a,_,b=route[max(0,j-1)]
        c,_,d=route[min(len(route)-1,j+1)]
        if y<=.005 or hypot(c-a,d-b)>2.84:
            prev=None
            continue
        t=atan2(d-b,c-a)
        r=width*(.282+.03*sin(j*.316))
        def pick(k):
            u=x-r*k*sin(t)
            w=z+r*k*cos(t)
            return u,height(u,w)+.048,w
        row=[pick(i) for i in (-1,0,1)]
        _strokes.add((round(x),round(z)))
        if prev:
            for i in (0,1):
                strip=(prev[i],prev[i+1],row[i+1],row[i])
                values=[p[1] for p in strip]
                if min(values)>.028 and max(values)-min(values)<.45:
                    q(*strip,0xa78e61 if (j//3)%2 else 0x998358)
        prev=row


def cascade(points,width=1.2):
    # Thin, irregular threads of white and turquoise over a slab of rock.
    # Flow stops at projection jumps; the lower segment resumes in front.
    space()
    route=_stroke(points,.267)
    if len(route)<2:return
    if route[0][1]<route[-1][1]:route.reverse()
    prev=None
    for j,(x,y,z) in enumerate(route):
        if prev and (abs(z-lastZ)>1.43 or y-lastY>.17 or lastY-y>1.22):
            prev=None
        a,_,b=route[max(0,j-1)]
        c,_,d=route[min(len(route)-1,j+1)]
        t=atan2(d-b,c-a)
        r=.5*width*(1+.178*sin(j*.36)+.169*sin(j*.094))
        row=[]
        for i,k in enumerate((-1,-.73,-.54,.19,.58,1)):
            u=x-r*k*sin(t)
            w=z+r*k*cos(t)
            h=max(0,height(u,w))+.089+.02*sin(i*3+j*.34)
            row.append((u,h,w))
        if prev and max(y,lastY)>.001:
            for i,tone in enumerate((0xacded3,0xfffbef,0xbcdfd5,0xe7f8ea,0x88c9ca)):
                strip=(prev[i],prev[i+1],row[i+1],row[i])
                if max(t[1] for t in strip)-min(t[1] for t in strip)<2:
                    q(*strip,tone,6)
            if lastY-y>.21 and (j%11==3 or y<.15):
                bulb(x,y+.1,z,.32*width,.119*width,0xd3ede5,5,6)
        _strokes.add((round(x),round(z)))
        prev=row
        lastZ=z
        lastY=y
