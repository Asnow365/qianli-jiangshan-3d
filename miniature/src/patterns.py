"""Read the original project's town and hamlet layout marks, in scroll order."""
import ornament as o, importlib
from collections import Counter
def original():
    homes=[];boats=[];links=[];people=[]
    def home(x,v,s=1,angle=0,kind='house'):homes.append([x,v,s,angle,kind])
    def boat(x,v,s=1,angle=0,sail=False):boats.append([x,v,s,angle,sail])
    def span(points,width=2,covered=False):links.append([points,width,covered])
    def who(x,v,s=1):people.append([x,v,s])
    save=o.home;o.home=home
    for m in ['east','ranges','summit','vales','west']:
        mod=importlib.import_module(m);d=mod.__dict__
        for name in 'path pine cascade grove'.split():d[name]=lambda *a,**k:None
        d.update(home=home,sampan=boat,span=span,traveler=who)
        mod.dress()
    o.home=save
    return [sorted(a,reverse=True) for a in (homes,boats,links,people)]
if __name__=='__main__':
    h,b,l,p=original()
    print(*map(len,(h,b,l,p)),Counter(x[-1] for x in h))
    i=0
    while i<len(h):
        j=i+1
        while j<len(h) and h[j-1][0]-h[j][0]<16 and h[i][0]-h[j][0]<34:j+=1
        print(i,j,round(h[i][0]),round(h[j-1][0]),j-i,''.join(q[-1][0] for q in h[i:j]))
        i=j
