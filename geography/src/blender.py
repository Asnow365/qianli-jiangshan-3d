import bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(Path('Lushan.glb').resolve()))
o,=[o for o in s.objects if o.type=='MESH']
camera,=[o for o in s.objects if o.type=='CAMERA']
assert len(o.data.polygons)==3360000
print('MESH',len(o.data.vertices),len(o.data.polygons),o.dimensions)
assert max(abs(x-y) for x,y in zip(o.dimensions,[84000,72000]))<.01
s.frame_set(0);p=camera.matrix_world.translation.copy()
s.frame_set(2160);q=camera.matrix_world.translation.copy()
assert (p-q).length>10000
print('BLENDER OK',p,q)
