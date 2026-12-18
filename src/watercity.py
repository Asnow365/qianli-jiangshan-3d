"""Common geometry for the Qianli handscroll. Y points up."""
import numpy as np, random, math, struct, os, json, sys, time, hashlib
from math import pi,sin,cos,sqrt,atan2
from pathlib import Path
from functools import lru_cache
R=random.Random(1597)
un=R.uniform;pick=R.choice
OUT=Path(os.environ.get('QIANLI_OUT','.'))
allFaces=[]
vessels=[]
O=X=Z=0.; C=1.;S=0.
def space(x=0,z=0,angle=0):
    global X,Z,C,S
    X=x;Z=z;C=cos(angle);S=sin(angle)
def w(v):
    x,y,z=v
    return (x*C-z*S+X,y,x*S+z*C+Z)
def tri(a,b,c,t,m=0):
    allFaces.append((w(a),w(b),w(c),t,m))
def q(a,b,c,d,t,m=0):
    tri(a,b,c,t,m);tri(a,c,d,t,m)
def tint(c,k):return sum(int(min(255,max(0,((c>>s)&255)*k)))<<s for s in (16,8,0))
def box(x,y,z,sx,sy,sz,t,m=0):
    a=x-sx/2;b=x+sx/2;h=y+sy;u=z-sz/2;v=z+sz/2
    q((a,h,u),(a,h,v),(b,h,v),(b,h,u),t,m)
    q((a,y,u),(b,y,u),(b,y,v),(a,y,v),t,m)
    for i,j,k,l in [(a,u,b,u),(b,u,b,v),(b,v,a,v),(a,v,a,u)]:
        q((i,y,j),(i,h,j),(k,h,l),(k,y,l),t,m)
def beam(a,b,r,t,r2=None,n=4):
    if r2 is None:r2=r
    x,y,z=a;u,v,j=b;dx=u-x;dy=v-y;dz=j-z
    l=max(.000001,sqrt(dx*dx+dy*dy+dz*dz));k=atan2(dz,dx)
    m=sin(k);d=cos(k);e=dy/l;f=sqrt(dx*dx+dz*dz)/l
    for i in range(n+1):
        p=(i+.5)*2*pi/n;h=cos(p);o=sin(p);g=-m*h+d*e*o;qa=d*h+m*e*o
        A=(x+r*g,y-r*f*o,z+r*qa);B=(u+r2*g,v-r2*f*o,j+r2*qa)
        if i:q(U,V,B,A,t)
        U,V=A,B
def bulb(x,y,z,r,h,t,n=6,m=0,rz=1):
    for i in range(n+1):
        a=2*pi*i/n;u=cos(a)*r;v=sin(a)*r*rz
        b=(x+u*.72,y+h*.57,z+v*.72);c=(x+u,y-h*.23,z+v)
        if i:
            tri((x,y+h,z),B,b,t,m);q(B,D,c,b,t,m);tri(D,(x,y-h,z),c,t,m)
        B,D=b,c
ivory=0xeee0c5
wood=0x5a392b
tile=0x354351
gold=0xe2b35e
sienna=0xa54229
clay=0xcaaa86
water=0.0
# Idle motion metadata stays separate from the rigid export.
poses=[]
def living(draw):
    from functools import wraps
    @wraps(draw)
    def mark(x,y,z,*args,**kwargs):
        begin=len(allFaces)
        origin=w((x,y,z))
        draw(x,y,z,*args,**kwargs)
        poses.append((begin,len(allFaces),origin))
    return mark
@living
def person(x,y,z,h=1,t=None):
    col=t or pick([0x426274,0x354962,0x455865,0x935343,0xd5bd96,0xa37256,0x374446,0x6d7164])
    # Long robe, contrasted sash, split sleeves and cloth cap or topknot.
    b=y+h*.22;top=y+h*1.22
    for i in (-1,1):
        beam((x+i*.105*h,y,z+.04*i),(x+i*.085*h,b+.25*h,z),.081*h,0x302b2d)
        beam((x+i*.16*h,y+1.12*h,z),(x+i*.297*h,y+.72*h,z+.14*h),.115*h,col,.144*h)
    beam((x,b,z),(x,top,z),.341*h,col,.246*h,5)
    beam((x,y+h*.791,z),(x,y+h*.855,z),h*.313,0x53332d,h*.307,5)
    bulb(x,y+1.34*h,z,h*.145,.202*h,0xd59566,5)
    for side in (-1,1):
        tri((x+.021*h*side,y+.868*h,z+side*.254*h),(x-.16*h*side,y+1.216*h,z+side*.158*h),(x-.082*h*side,y+1.211*h,z+side*.188*h),0xe3d4b4)
    bulb(x,y+1.474*h,z,h*.175,.093*h,0x2e2728,5)
    hat=R.random()
    if hat<.21:bulb(x,y+1.525*h,z,h*.318,.139*h,0xb88245,6)
    elif hat<.68:beam((x,y+1.48*h,z),(x,y+1.66*h,z),.15*h,0x27252a,.096*h,5)
    else:bulb(x,y+1.591*h,z,.08*h,.106*h,0x211f20,4)
