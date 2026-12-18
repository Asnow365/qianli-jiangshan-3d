"""Check the delivered model, looping takes, synchronized survey and MP4."""
from pathlib import Path
import json
import struct
import subprocess
from PIL import Image
import numpy as np


def scene():
    with open('model/Qianli.glb','rb') as f:
        ident,version,total,size,kind=struct.unpack('<4s4I',f.read(20))
        assert ident==b'glTF' and version==2 and kind==0x4e4f534a
        assert total==Path(f.name).stat().st_size
        model=json.loads(f.read(size))
        length,kind=struct.unpack('<II',f.read(8))
        assert kind==0x004e4942
        data=f.read()
        assert length==len(data)==model['buffers'][0]['byteLength']
    nodes=model['nodes']
    assert model['scenes'][0]['nodes']==[0]
    assert set(nodes[0]['children'])==set(range(1,len(nodes)))
    assert len([n for n in nodes if n.get('name','').startswith('河船')])==58
    assert len(model['cameras'])==1 and len(model['animations'])==1
    def read(i):
        a=model['accessors'][i]
        b=model['bufferViews'][a['bufferView']]
        cols={'VEC4':4,'VEC3':3,'SCALAR':1}[a['type']]
        dt={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        step=np.dtype(dt).itemsize
        return np.ndarray((a['count'],cols),dt,buffer=data,
            offset=b.get('byteOffset',0)+a.get('byteOffset',0),
            strides=(b.get('byteStride',step*cols),step))
    tri=0
    for mesh in model['meshes']:
        for p in mesh['primitives']:
            pts=read(p['attributes']['POSITION'])
            assert np.isfinite(pts).all()
            ids=read(p['indices'])
            assert ids.max()<len(pts) and len(ids)%3==0
            assert len(read(p['attributes']['COLOR_0']))==len(pts)
            tri+=len(ids)//3
    assert tri==1877435
    anim=model['animations'][0]
    assert len(anim['channels'])==118
    for ch in anim['channels']:
        sampler=anim['samplers'][ch['sampler']]
        times=read(sampler['input'])[:,0]
        values=read(sampler['output'])
        assert len(times)==len(values) and np.all(np.diff(times)>0)
        assert np.isfinite(values).all() and times[0]==0 and times[-1]==180
        if ch['target']['path']=='rotation':
            assert np.allclose(np.linalg.norm(values,axis=1),1)
        elif 'camera' in nodes[ch['target']['node']]:
            assert values[0,0]>2350 and values[-1,0]<185
        else:
            assert np.ptp(values[:,1])>.1
            assert np.allclose(values[0],values[50],atol=1e-4)
    print('One scene,',tri,'triangles, 58 animated vessels, 180 s camera')


def media():
    Image.MAX_IMAGE_PIXELS=100000000
    for path,sz in [('media/Qianli-36K.jpg',(36000,1540)),('reference/Wang-Ximeng.jpg',(39974,1600))]:
        with Image.open(path) as im:
            assert im.size==sz
            im.verify()
    for key in ['Mountain','Moonbridge']:
        with Image.open('media/'+key+'.webp') as im:
            assert im.n_frames==75 and im.info['loop']==0 and im.size==(960,408)
            arr=[]
            duration=0
            for i in range(im.n_frames):
                im.seek(i)
                im.load()
                arr.append(np.asarray(im.resize((96,41)),dtype=np.float32))
                duration+=im.info['duration']
            assert duration==5000
            step=np.abs(np.roll(arr,1,axis=0)-arr).mean(axis=(1,2,3))
            assert step.min()>.01 and step[0]<2*step[1:].max()
            print(key,'75 frames,',duration,'ms, seam',round(float(step[0]),2))
    movie='media/Qianli.mp4'
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
    video=next(s for s in streams if s['codec_type']=='video')
    audio=next(s for s in streams if s['codec_type']=='audio')
    assert (video['width'],video['height'],video['nb_frames'],video['r_frame_rate'])==(1920,816,'720','24/1')
    assert (video['codec_name'],audio['codec_name'],audio['channels'],audio['sample_rate'])==('h264','aac',2,'48000')
    assert all(abs(float(s['duration'])-30)<.03 for s in (video,audio))
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-'],check=True)
    print('720 frames and stereo, full decode OK')


if __name__=='__main__':
    scene()
    media()
