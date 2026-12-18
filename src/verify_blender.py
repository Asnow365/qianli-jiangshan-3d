"""Run with blender -b --factory-startup --python-exit-code 1 --python src/verify_blender.py."""
import bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(Path('model/Qianli.glb').resolve()))
objs=list(sc.objects)
ships=[o for o in objs if o.name.startswith('河船')]
camera=next(o for o in objs if o.type=='CAMERA')
print('objects',len(objs),'ships',len(ships),'cameras',camera.name)
def sample(t):
    sc.frame_set(t)
    bpy.context.view_layer.update()
    return [o.matrix_world.translation.copy() for o in ships+[camera]]
p,q,r,e=sample(0),sample(35),sample(120),sample(4320)
print('camera',p[-1],q[-1],e[-1])
print('motion',min((i-j).length for i,j in zip(p,q)),'loop',max((i-j).length for i,j in zip(p[:-1],r[:-1])))
assert len(ships)==58 and min((i-j).length for i,j in zip(p,q))>.001 and max((i-j).length for i,j in zip(p[:-1],r[:-1]))<.0001
assert p[-1].x>2350 and e[-1].x<185
print("Imported face count",sum(len(o.data.polygons) for o in objs if o.type=="MESH"))
assert sum(len(o.data.polygons) for o in objs if o.type=='MESH')==1877435
print('BLENDER OK')
