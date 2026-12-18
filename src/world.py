"""Compose the entire scroll on one river bed in a single coordinate system."""
import importlib
import json
from watercity import *
DT=np.dtype([('p','<f4',(3,3)),('color','u1',3),('id','u1'),('uv','<i2',6),('g','<f4')])
names='west vales summit ranges east'.split()
def make_fs(first,cast=None):
    fs=np.zeros(len(allFaces),dtype=DT)
    fs['p']=np.array([f[:3] for f in allFaces],dtype='f4')
    keys=np.array([f[3] for f in allFaces],dtype='u4')
    fs['color']=((keys[:,None]>>[16,8,0])&255).astype('u1')
    fs['id']=[f[4] for f in allFaces];allFaces.clear()
    for i,(a,b,x,z,angle) in enumerate(vessels):
        fs['g'][a:b]=1
        fs['uv'][a:b,:4]=[i+first,round(10*x),round(100*z),round(1000*angle)]
    if cast is not None:
        for a,b,origin in poses:
            if fs['g'][a]:continue
            assert len(cast)<4093
            fs['g'][a:b]=3+len(cast)
            cast.append((*origin,0.))
    v=fs['p']
    mask=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)>1e-7
    assert np.isfinite(v).all()
    return fs[mask]
cache=Path('demo/cache')
def assemble(only=None):
    import land
    cache.mkdir(parents=True,exist_ok=True)
    cast=[]
    count=0;first=0
    summary={}
    parts=[importlib.import_module(name) for name in names if not only or name in only]
    for part in parts:part.terrain()
    print('ridges',len(land.records),'anchors',sum(len(r[0]) for r in land.records),flush=True)
    with (cache/'land.bin').open('wb') as f:
        for batch in land.meshes(DT):
            count+=len(batch)
            batch.tofile(f)
        print('surface',count,'highest',land.H.max(),flush=True)
        summary['surface']=[count,0]
        for j,part in enumerate(parts):
            name=part.__name__
            R.seed(1113+307*j)
            vessels.clear();poses.clear();space()
            part.dress()
            import ornament
            ornament.plant()
            fs=make_fs(first,cast)
            fs.tofile(f)
            summary[name]=[len(fs),len(vessels)]
            count+=len(fs)
            first+=len(vessels)
            print(name,len(fs),len(vessels),flush=True)
        import accents
        vessels.clear();poses.clear()
        accents.scatter()
        fs=make_fs(first,cast)
        fs.tofile(f)
        summary['accents']=[len(fs),0]
        count+=len(fs)
    print('trees',len(ornament._trees),'buildings',len(ornament._homes))
    np.asarray(cast,dtype='<f4').tofile(cache/'actors.bin')
    print('total' ,count,first,flush=True)
    (cache/'summary.json').write_text(json.dumps(summary))
def read():
    return np.memmap(cache/'land.bin',mode='r',dtype=DT)
if __name__=='__main__':assemble(sys.argv[1:])
