import bpy,os,bmesh
from pathlib import Path
e=Path(os.environ['EV'])
bpy.ops.wm.open_mainfile(filepath=str(e/'base/D189-hall-fittings.blend'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT')
obj=bpy.data.objects['Fan blade uplight housing']
bm=bmesh.new();bm.from_mesh(obj.data);left=set(bm.verts);count=0
while left:
 group=[left.pop()]
 for v in group:
  for edge in v.link_edges:
   other=edge.other_vert(v)
   if other in left:left.remove(other);group.append(other)
 tip=[v for v in group if abs(v.co.z-.5228)<1e-6]
 if not tip:continue
 assert len(group)==12 and len(tip)==4
 def width():return max(v.co.y for v in tip)-min(v.co.y for v in tip)
 mid=sum(v.co.y for v in tip)/4
 assert abs(width()-.0013)<.00001
 for v in group:
  if v.co.z>.5216:
   # At the far lamp, 7.8 mm rise left a subpixel aperture between the three vanes.
   # Use a shallower fold to keep roughly two pixels of exposed diffuser per pitch.
   v.co.y+=(.0005 if v.co.y>mid else -.0005)-.0016
   v.co.z-=.0023
 assert all(abs(v.co.z-.5205)<1e-6 for v in tip)
 assert abs(width()-.0023)<.00001
 count+=1
assert count==18
bm.normal_update();bm.to_mesh(obj.data);bm.free();obj.data.update()
obj.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(e/'native/D189-hall-fittings.blend'))
bpy.ops.export_scene.gltf(use_selection=True,filepath=str(e/'native/D189-Hall-Fittings.glb'),export_format='GLB',export_yup=True,export_apply=True,export_tangents=True)
