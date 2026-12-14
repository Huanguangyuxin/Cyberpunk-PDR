"""v58 local tool. Read the two archived pre-edit Blender masters, never rebuild the scene."""
from pathlib import Path
import os,bpy,bmesh,sys,math,runpy
from mathutils import Vector
ev=Path(os.environ['EV']);rev=int(sys.argv[-1])
src=Path(__file__).resolve().parent.parent
dest=ev/('r1' if rev==1 else 'native');dest.mkdir(exist_ok=True)
skin=runpy.run_path(str(src/'pdr-step2-sapphire-foyer/truss_saddles.py'))['skin']
blades=runpy.run_path(str(src/'hall-redesign/stage_wings.py'))['BLADES']
def save(bm,o):
 bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
 bm.to_mesh(o.data);bm.free();o.data.update()
def bridge(o):
 bm=bmesh.new();bm.from_mesh(o.data);slots={m.name:i for i,m in enumerate(o.data.materials)}
 steel,black,brass=[slots[k] for k in ['SF_Forged_Steel','SF_Dark_Gunmetal','SF_Champagne_Bronze']]
 h=lambda x:2.96-.48*min(1,abs(x)/13.4)**2.15
 discard=[];remaining=set(bm.verts)
 while remaining:
  group=[remaining.pop()]
  for p in group:
   for edge in p.link_edges:
    q=edge.other_vert(p)
    if q in remaining:remaining.remove(q);group.append(q)
  if len(group) not in (40,64):continue
  c=sum((v.co for v in group),Vector())/len(group)
  if abs(c.x-round(c.x/1.6875)*1.6875)>.0001:continue
  dist=min(abs(c.y-a) for a in (19.86,22.54))
  if len(group)==64 and dist<.0001 and abs(c.z-h(c.x))<.05:discard.append(group)
  if len(group)==40 and .092<dist<.104 and abs(c.z-h(c.x)-.046)<.001:discard.append(group)
 print('islands',len(discard),flush=True);assert len(discard)==136
 bmesh.ops.delete(bm,geom=sum(discard,[]),context='VERTS')
 # Two rolled crowns about y +/-55 mm. 2.4 mm joint line, a continuous central throat.
 def section(side,t):
  waist=(40 if rev==1 else 29) if side>0 else (35 if rev==1 else 25)
  half=[(0,waist),(24,43),(38,52),(55,56),(73,53),(89,45),(100,35),(100,6),(97,1.2)]
  pts=[(-d,a) for d,a in reversed(half[1:])]+half
  return [(d*(1-.044*t)*.001,side*(a-(3*t if a>6 else 0))*.001) for d,a in pts]
 for y in [19.86,22.54]:
  for i in range(-8,9):
   x=i*1.6875;z=h(x)
   for side in (-1,1):
    skin(bm,[[(x+dx,y+d,z+a) for d,a in section(side,t)] for dx,t in [(-.108,1),(-.102,0),(.102,0),(.108,1)]],black if side<0 else steel)
    # Recessed boss, with base tucked into the outer crown. Bronze surround and dark recess.
    skin(bm,[[(x+r*math.cos(j*math.tau/10),y+side*depth,z+.024+r*math.sin(j*math.tau/10)) for j in range(10)]
      for depth,r in [(.089,.0198),(.106,.0195),(.108,.0135),(.102,.0115)]],[black,brass,steel])
 save(bm,o)
def foot(sc):
 housing=sc.objects['Fan blade uplight housing'];glass=sc.objects['Fan blade footlight glass']
 bm=bmesh.new();bm.from_mesh(housing.data)
 top=.513 if rev==1 else .515
 for v in glass.data.vertices:
  v.co.z=.510+(v.co.z-.510)*(top-.510)/.0129
 glass.data.update()
 for side in (-1,1):
  for base,_,_,_,foot,_,depth in blades:
   cx=side*(base-.138);half=foot*.283
   # Bent vanes shaded to audience side. Radiused bite on the top edge.
   for j in range(4 if rev==1 else 3):
    d=.192+.169*(j+1)/(5 if rev==1 else 4)
    lip=.005 if rev==1 else .003
    path=[(-.001,top),(.001,top),(lip+.001,.5217),(lip+.0003,.5228),(lip-.001,.5228),(lip-.002,.5218)]
    skin(bm,[[(cx+x,-depth-d-a,z) for a,z in path] for x in [-half+.010,half-.010]],0)
   # Independent edge rails rest on the tray, outside the glass.
   for sign in (-1,1):
    skin(bm,[[(cx+sign*(half-d),-depth-a,z) for d,z in [(.0025,.510),(.0058,.510),(.0058,.522),(.0099,.522),(.0099,.5229),(.0025,.5229)]] for a in [.1912,.3618]],0)
 save(bm,housing)
for j,(name,glb) in enumerate([('PDR-Step2-Sapphire-Foyer','PDR-Step2-Sapphire-Foyer'),('D189-hall-fittings','D189-Hall-Fittings')]):
 bpy.ops.wm.open_mainfile(filepath=str(ev/'masters'/(name+'.blend')))
 bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene
 if j==0:bridge(sc.objects['SF_BRIDGE_TRUSS'])
 else:foot(sc)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in sc.objects:ob.select_set(ob.name=='SF_BRIDGE_TRUSS' if not j else ob.name.startswith('Fan blade '))
 count=sum(len(f.vertices)-2 for ob in bpy.context.selected_objects for f in ob.data.polygons)
 print('v58',glb,count,flush=True);assert count<=[24000,4500][j]
 bpy.ops.wm.save_as_mainfile(filepath=str(dest/(name+'.blend')))
 if rev>1:bpy.ops.export_scene.gltf(use_selection=True,filepath=str(dest/(glb+'.glb')),export_format='GLB',export_yup=True,export_apply=True,export_tangents=True)
