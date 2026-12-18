"""Porcelain figures, boats and painted eaves in the same coordinates as the scroll."""
import watercity as w
from watercity import *
import ornament as o
o.red=0xb54528;o.slate=0x24505c;o.pale=0xffebc8
o.bark=0x533931;o.cedar=0x894328;o.brass=0xf8b859
colors=[0x248277,0xba3d28,0x4777a3,0xf4ddb1,0xd28b32,0x405982,0x985976,0x278e98]
def ring(x,y,z,r,b,t,h,col,n=10,dx=0,dz=0):
    for i in range(n+1):
        a=2*pi*i/n
        c=cos(a);s=sin(a)
        u=(x+c*r,y,z+s*b);v=(x+c*r*t+dx,y+h,z+s*b*t+dz)
        if i:q(U,u,v,V,tint(col,1+.056*cos(a*5)))
        U,V=u,v
def actor(j,walk=True):
    red=colors[j%len(colors)]
    skin=0xffcb92;hair=0x302737;belt=0x604331
    a=.085 if walk else 0
    for side in [-1,1]:
        x=.109*side
        bulb(x,.056,.032+side*a,.081,.057,hair,6,rz=1.47)
        beam((x,.063,a*side),(x,.49,.01),.087,0x584649,.097,6)
    ring(0,.20,0,.272,.214,.64,.513,red)
    ring(0,.212,0,.273,.215,.98,.039,0xf3c47a)
    ring(0,.69,0,.176,.153,1.18,.333,red)
    ring(0,.678,0,.191,.166,.973,.079,belt)
    bulb(0,1,0,.197,.102,red,8,rz=.76)
    for k in (-1,1):
        beam((.093*k,1.074,.04),(-.084*k,.836,.182),.032,0xffecc7,.016)
        elbow=(k*(.28 if not walk else .298),.856,.063)
        wrist=(.16*k,.74+.15*(not walk)+.08*k,.26 if not walk else .13+.086*k)
        beam((.142*k,1,0),elbow,.106,red,.116,6)
        beam(elbow,wrist,.106,red,.15,7)
        bulb(*wrist,.084,.079,skin,6)
    beam((0,1,0),(0,1.15,0),.079,skin,n=6)
    bulb(0,1.242,0,.206,.229,skin,10,rz=.9)
    bulb(0,1.343,-.029,.224,.182,hair,10)
    for d in [-1,1]:
        bulb(.168*d,1.28,.063,.039,.111,hair,5)
        bulb(.078*d,1.244,.152,.019,.035,0x241e29,5,rz=.79)
    beam((-.026,1.157,.14),(.026,1.157,.14),.008,0x9b3833,n=3)
    if j%4==0:
        bulb(0,1.414,0,.368,.132,0xd99945,10)
        bulb(0,1.484,0,.201,.107,0xe2ad53,9)
    else:
        bulb(0,1.497,-.044,.10,.118,hair,7)
        ring(0,1.465,-.044,.104,.10,1,.04,0xfbb348,7)
        if j%2:
            beam((-.145,1.53,-.031),(.15,1.562,-.018),.012,gold)
            bulb(.146,1.561,-.018,.031,.037,0xe35128,5)
    if j in [2,5,7]:
        beam((.18,.85,.216),(.33,1.94,.08),.017,wood,n=5)
        for i in range(13):
            a=i*pi/6
            p=(.33+.53*cos(a),1.815-.08*cos(a),.08+.53*sin(a))
            if i:
                tri((.33,1.964,.08),P,p,0xdc3f21 if j==7 else 0xfdda8b)
                beam((.33,1.964,.08),p,.006,wood,n=3)
            P=p
        bulb(.33,1.96,.08,.04,.057,wood)
def building(kind,style):
    o.slate=[0x215060,0x294454,0x34505f,0x335c5e][style%4]
    o.pale=[0xfaf2d6,0xffe4b8,0xf6e3b3,0xffefdb][style%4]
    # A separate plinth fits the four sampled ground elevations.
    box(0,-.125,0,3.77,.129,2.73,0xc9b688)
    o._hall(0,1,kind)
    for d in [-1,1]:
        if kind in ('house','hut'):
            h=1.53 if kind=='hut' else 1.86
            for u in [-1.26,-.89,.89,1.26]:
                box(u,.4,d*1.184,.038,.944,.043,0x704426)
            for u in (-1,1):
                box(u*1.658,.51,0,.035,.732,1.07,0x613e32)
                for j in range(4):
                    box(u*1.68,.565,-.387+j*.257,.034,.589,.182,0xe4c284,11)
            box(0,h-.213,d*1.283,3.76,.11,.134,0x864325)
            box(0,.017,d*1.337,1.12,.071,.45,0x9b7754)
            if style%3==0:
                beam((1.46,h-.14,d*1.354),(1.46,h-.59,d*1.354),.023,wood)
                bulb(1.46,h-.51,d*1.354,.135,.177,0xdb4023,6,12)
                box(0,h-.423,1.39*d,.77,.26,.052,0x26514c)
                for v in [-1,0,1]:box(.182*v,h-.364,d*1.421,.081,.112,.019,0xffca78)
            if style%4==0 and d==1:
                beam((-1.6,.01,1.41),(-1.6,3.31,1.41),.029,wood)
                beam((-1.6,3.22,1.41),(-2.4,3.22,1.41),.026,wood)
                box(-2,2.11,1.41,.62,1.07,.028,0xb43921)
                for j in range(3):box(-2,2.32+j*.276,1.41,.22,.13,.034,0xffcb60)
    # Vertical posts and silk lattice on the gable walls
    if kind in ('house','hut'):
        for d in [-1,1]:
            for k in [-1,1]:
                box(1.655*d,0,1.075*k,.091,h,.087,0x673422)
            box(1.657*d,1.34,0,.101,.109,2.31,0x824126)
            box(1.669*d,.392,0,.087,.076,2.32,0x824126)
    if kind=='tower':
        for j,(a,b,h) in enumerate([(1.4,1.15,0),(1.19,.978,2.40)]):
            for d in [-1,1]:
                for k in (-.82,.82):
                    box(a*d,h+.23,b*k,.085,1.42,.093,0x922e23)
                for k in (-.34,.34):
                    box(a*d,h+.653,k,.066,.73,.58,0x7d3820)
                    for m in [-1,0,1]:
                        box((a+.039)*d,h+.699,k+.162*m,.046,.65,.13,0xe1a75d,11)
    if kind=='tower':
        for y,h in [(2.31,1.46),(4.47,1.22)]:
            for k in [-1,1]:
                for j in range(-3,4):
                    box(h*j/3,y,k*(h*.9),.047,.44,.061,0xaa3d22)
                box(0,y+.411,k*(h*.9),h*2.09,.079,.083,0xd35329)
def pine(j):
    o._foot=lambda x,z,s:(x,0,z)
    o._homes.clear();o._trees.clear();o._piers.clear()
    x=11*j+100.
    o._pine(x,0,1.)
    # Recenter only the tree that was created for this reusable asset.
    for i,f in enumerate(allFaces):
        allFaces[i]=tuple((a-x,b,c) for a,b,c in f[:3])+f[3:]
def foliage(j,kind):
    g=random.Random(j*17+8343)
    lean=g.uniform(-.54,.54)
    top=3.06+g.random()*1.53
    knee=(.63*lean,top*.38,-.1)
    beam((0,-.44,0),knee,.185,0x593b2a,.125,5)
    beam(knee,(lean,top,0),.129,wood,.046,5)
    base=g.choice([0x508348,0x568c4d,0x266b4f,0x3b8265]) if kind=='green' else (0xe78775 if kind=='blossom' else 0x80a843)
    for i in range(7):
        a=i*2.4
        r=g.uniform(.7,1.35) if i<6 else .23
        u=lean+r*cos(a);v=r*sin(a);y=top-.75+.19*i
        mid=(u*.58,y-.36,v*.59)
        beam(knee,mid,.089,wood,.063,4)
        beam(mid,(u,y,v),.065,wood,.027,4)
        t=g.uniform(.57,1.1)
        color=tint(base,g.uniform(.77,1.14))
        bulb(u,y,v,t,t*.81,color,6,4)
        bulb(u-.19*t,y+.288*t,v+.098*t,t*.81,t*.618,tint(color,1.26),6,4)
        if kind!='willow':
            for l in range(3):
                # Smaller clouds breaking the silhouette and gold or rose highlights
                theta=a+2.094*l+g.uniform(-.38,.38)
                ru=t*g.uniform(.6,.92)
                bulb(u+cos(theta)*ru,y+g.uniform(.04,.51)*t,v+sin(theta)*ru,t*g.uniform(.26,.48),.318*t,tint(color,g.uniform(.89,1.38)),4,4)
        if kind=='willow' and i<6:
            for k in range(6):
                b=k*1.047
                s=(u+.64*cos(b),y+.14,v+.64*sin(b))
                e=(s[0]+g.uniform(.01,.24),max(.5,y-g.uniform(1,2.65)),s[2])
                q(s,(s[0]+.129,s[1]-.19,s[2]+.126),e,(e[0]-.1,e[1]+.47,e[2]-.138),tint(base,g.uniform(.8,1.45)),4)
def junk(sail,j):
    dark=0x533424
    hue=[0x996033,0x884429,0xb66730][j%3]
    def edge(k,j):
        return 3*k,.297+.299*k**4,j*.57*(1-.89*k**4)
    for i in range(12):
        u=i/6-1;v=u+1/6
        q(edge(u,-1),edge(u,1),edge(v,1),edge(v,-1),tint(hue,1.42 if i%2 else 1.31))
        for side in [-1,1]:
            a,b=edge(u,side),edge(v,side)
            c=(b[0]*.9,-.18,b[2]*.69);d=(a[0]*.9,-.18,a[2]*.69)
            q(a,b,c,d,hue);beam(a,b,.049,dark)
            beam((a[0],a[1]-.084,a[2]),(b[0],b[1]-.084,b[2]),.023,gold,n=3)
    for side in [-1,1]:
        a,b=edge(side,1),edge(side,-1)
        q(a,b,(b[0]*.9,-.18,b[2]*.69),(a[0]*.9,-.18,a[2]*.69),dark)
    if sail:
        beam((0,.28,0),(0,4.74,0),.061,wood,.026)
        def pt(k,d):return ((d*(1.09-.27*k)-.14*k),(1.17+3.23*k),(d*.36+.55*sin(pi*k)))
        for i in range(8):
            t=i/8
            q(pt(t,-1),pt(t,1),pt(t+.125,1),pt(t+.125,-1),0xffefca if i%2 else 0xf4d5a0)
            beam(pt(t,-1.05),pt(t,1.05),.025,0x966134,n=3)
        for d in [-1,1]:beam((0,4.41,0),edge(.83*d,1),.012,wood,n=3)
        tri((0,4.7,0),(0,4.42,0),(-.99,4.53,.21),0xb83121)
        for k in range(3):box(-.72-.4*k,.36,-.21,.315,.36,.39,0xd89141)
    else:
        def arch(k,i):return k,.28+.825*sin(i*pi/8),.567*cos(i*pi/8)
        for n in range(8):
            q(arch(-1.72,n),arch(.53,n),arch(.53,n+1),arch(-1.72,n+1),0xb48048 if n%2 else 0xc19b5b)
            for k in (-1.73,-1.,-.27,.54):beam(arch(k,n),arch(k,n+1),.032,dark,n=3)
        beam((.43,.32,-.514),(.43,1.48,-.514),.018,wood,n=3)
        bulb(.43,1.374,-.514,.135,.196,0xdd3921,6,12)
    space(1.47,0,-.2)
    n=len(allFaces)
    actor(0,False)
    for i in range(n,len(allFaces)):
        f=allFaces[i];allFaces[i]=tuple((1.47+(a-1.47)*.81,.316+b*.81,c*.81) for a,b,c in f[:3])+f[3:]
    space()
    beam((1.27,1.19,.16),(3.06,-.19,1.16),.033,wood)
    beam((2.67,.12,.96),(3.06,-.19,1.16),.069,wood,.091)
