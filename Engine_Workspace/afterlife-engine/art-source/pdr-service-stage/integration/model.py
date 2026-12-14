from pathlib import Path
import os,sys
root=Path(os.environ['AB']);out=Path(os.environ['V']);e=Path(os.environ['EV'])
sys.path[:0]=[str(root),str(out)]
os.environ['AB']=str(out);os.environ['E']=str(e)
from common import *
from details import monitor,head
# Keep the editable v58 sources intact. Rebuild the same masters with a higher
# radial resolution for the cooler, shared across the installed service locations.
def build(code):exec(compile(code,'author model','exec'),globals())
sourceA=(root/'service.py').read_text()
cup=sourceA[sourceA.index('def tray'):sourceA.index('table=group')].replace(',48)',',96)')
build(cup)
table=group('AB Ice service')
placements=json.loads((e/'placements.json').read_text())
for j,rec in enumerate(placements[:14]):
 x,h,z=rec['pos'];ob=copy(table,(x,-z,h),rec['yaw']) if j else table
 place(ob,(x,-z,h),rec['yaw']);ob.scale=(rec['scale'],)*3;ob.name=rec['name']
barpart=sourceA[sourceA.index('tray(.176)'):sourceA.index('bar=group')]
body=next(l for l in barpart.splitlines() if l.startswith("turn('Amber reserve'"))
build(barpart.replace(body,''))
bar=group('AB Reserve hardware')
inlay.name='AB D052 Shell'
shader.inputs['Transmission Weight'].default_value=.90;shader.inputs['Metallic'].default_value=0
shader.inputs['Base Color'].default_value=(.97,.87,.71,1);shader.inputs['Roughness'].default_value=.075
build(body)
bottle=group('AB D052 Shell')
spirit=mat('AB D053 Amber',(.58,.136,.009),0,.06)
spirit.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.76
turn('Meniscus',x,0,[(.041,.019),(.049,.025),(.052,.034),(.052,.137),(.051,.138),(.049,.1365)],spirit,48)
liquid=group('AB D053 Amber')
# D053 uses its existing 128px lookup. Blender glTF exports V flipped.
uv=liquid.data.uv_layers.new(name='Liquid depth',do_init=False)
for p in liquid.data.polygons:
 for li in p.loop_indices:
  pt=liquid.data.vertices[liquid.data.loops[li].vertex_index].co
  r=min(1,math.hypot(pt.x-x,pt.y)/.052)
  u,v=(.55+.4*r,.65) if p.normal.z>.6 else (.25,max(0,min(1,(pt.z-.019)/.119)))
  uv.data[li].uv=(u,1-v)
for o in [bar,bottle,liquid]:place(o,(10.36,8.24,1.107))
sourceB=(root/'stage.py').read_text()
build(sourceB[sourceB.index('for side,x'):sourceB.index('dj=group')])
monitor()
dj=group('AB Decks');place(dj,(0,41.55,1.50))
build(sourceB[sourceB.index('for s in (-1,1):\n x=.34'):sourceB.index('la=group')])
head()
la=group('AB Suspension');place(la,(6.9,37.8,6.05),-pi/18)
la.name='AB ARRAY E';copy(la,(-6.9,37.8,6.05),pi/18).name='AB ARRAY W'
save('PDR-Service-Stage')
# All preview cameras and reference meshes are created after export.
build(sourceB[sourceB.index('def ref('):sourceB.index("studio('B-decks'")])
studio('display',[dj,base],(0,41.825,1.555),.69,False)
studio('anchors',[la,host],(6.9,37.8,7.45),1.37,False)
studio('bar',[bar,bottle,liquid],(10.36,8.24,1.239),.61)
studio('bucket',[table],table.location+Vector((0,0,.095)),.455)
