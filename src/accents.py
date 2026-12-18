"""Angular shoreline rocks, small tea-coloured foothill washes and ink dots."""
import numpy as np
import land
from watercity import space, tri, tint, pick, un, R, pi, sin, cos
def scatter():
    import ornament
    space()
    H=land.H
    # Use a separate seed so that changing the brushwork never repositions a house.
    R.seed(111305)
    rng=np.random.default_rng(111305)
    shore=(H>-.12)&(H<.64)
    face=(H>2)&(H<39)&(land.reeds>.24)&(land.M<.43)
    empty=set()
    for x,z,r in ornament._homes+ornament._piers+ornament._boats:
        for i in range(-int(r)-2,int(r)+3):
            for j in range(-int(r)-2,int(r)+3):empty.add((round(x)+i,round(z)+j))
    def rock(x,y,z,r,h,tone,sides):
        # Offset, fractured schist, anchored at the bottom to the slope.
        a=un(0,pi); top=(x+r*.23,y+h,z+r*.1)
        tip=(x,y-h*.91,z)
        ring=[]
        for i in range(sides):
            t=a+i*2*pi/sides
            ring.append((x+r*sin(t)*un(.7,1.21),y+un(.07,.61)*h,z+.86*r*cos(t)))
        for i,q in enumerate(ring):
            p=ring[i-1]
            tri(top,p,q,tint(tone,un(.77,1.14)))
            tri(tip,q,p,tint(tone,.72))
    for low,mask,n in [(True,shore,1590),(False,face,2110)]:
        ij=np.array(np.where(mask)).T
        if not len(ij):continue
        for i,j in ij[rng.choice(len(ij),min(n,len(ij)),replace=False)]:
            x=land.X[i];z=land.Z[j]
            gr=pick([0x867958,0x666557,0x786242,0x906949,0x726e4b,0x515d57]) if low else pick([0x315f51,0x354d3e,0x285147,0x416557,0x1a5155,0x154450])
            r=un(.24,.93) if low else un(.19,.67)
            for k in range(R.randint(2,6)):
                u=x+un(-2,2)*r;w=z+un(-1.4,1.4)*r
                if not 118.6<u<2456.4 or w>119 or w<-124:continue
                if (round(u),round(w)) in empty or (round(u),round(w)) in ornament._strokes:continue
                y=land.height(u,w)
                if y<-.13 or (not low and y<1):continue
                size=r*un(.45,1.23)
                rock(u,y,w,size,size*un(.58,1.18),gr,5 if low else 4)
