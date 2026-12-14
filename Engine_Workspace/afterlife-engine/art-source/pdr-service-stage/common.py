import os,sys,bpy,math,bmesh,json
from math import pi,sin,cos
from pathlib import Path
from mathutils import Vector
E=Path(os.environ['E']);R=Path(os.environ['AB']);V=Path(os.environ['VV'])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.render.engine='CYCLES';scene.cycles.samples=10
scene.render.resolution_x=980;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Studio');scene.world.color=(.095,.105,.155)
scene.render.image_settings.file_format='PNG';bpy.context.preferences.filepaths.save_version=0
def mat(name,c,m,r,e=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;b=a.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*c,1)),('Metallic',m),('Roughness',r),('Emission Color',(*c,1)),('Emission Strength',e)]:b.inputs[k].default_value=v
 return a
black=mat('Carbon satin',(.012,.017,.028),.46,.32);blue=mat('Ink enamel',(.016,.053,.086),.51,.22)
gold=mat('Pale bronze',(.65,.366,.144),.92,.235);metal=mat('Brushed nickel',(.39,.441,.50),.88,.26)
inlay=mat('Amber lacquer',(.34,.058,.013),.3,.16);rubber=mat('Soft touch',(.008,.006,.009),.02,.61)
aqua=mat('Ice blue marker',(.09,.58,.64),.28,.23,.68);warm=mat('Honey marker',(.85,.25,.049),.3,.23,.68)
def mesh(name,vs,fs,m,bevel=0):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);ob.data.materials.append(m)
 if bevel:
  mod=ob.modifiers.new('Edge break','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True
  ob.modifiers.new('Face weights','WEIGHTED_NORMAL')
 return ob
def box(name,p,d,m,b=0,angle=0):
 x,y,z=[a/2 for a in d]
 v=[(s*x,t*y,u*z) for u in (-1,1) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 ob=mesh(name,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m,b)
 ob.location=p;ob.rotation_euler[2]=angle;return ob
def turn(name,x,y,profile,m,n=40,ring=False):
 v=[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),h) for r,h in profile for i in range(n)]
 f=[]
 for j in range(len(profile)-int(not ring)):
  for i in range(n):
   u=j*n+i;t=j*n+(i+1)%n;f.append((u,t,(t+n)%len(v),(u+n)%len(v)))
 if not ring:f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
 ob=mesh(name,v,f,m)
 for i,p in enumerate(ob.data.polygons):
  if i<len(f)-(0 if ring else 2) and abs(p.normal.z)<(.87 if name in ("Jigger","Amber reserve") else .05):p.use_smooth=True
 return ob
def disc(name,x,y,z,r,h,m,n=32):
 return turn(name,x,y,[(r,z),(r,z+h)],m,n)
def group(name):
 bpy.ops.object.select_all(action='DESELECT');objs=[o for o in scene.objects if o.type=='MESH' and not o.get('done')]
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join()
 o=bpy.context.object;scene.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR');o.name=o.data.name=name;o['done']=True
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges)
 assert min(f.calc_area() for f in bm.faces)>1e-12
 bm.normal_update()
 uv=bm.loops.layers.uv.new('Metric')
 for f in bm.faces:
  k=max(range(3),key=lambda k:abs(f.normal[k]))
  for l in f.loops:
   pt=l.vert.co
   l[uv].uv=(pt[(k+1)%3]*4,pt[(k+2)%3]*4)
 bm.to_mesh(o.data);bm.free();o.data.update();return o
def place(o,p,angle=0):
 o.location=p;o.rotation_euler.z=angle
def copy(o,p,angle):
 t=o.copy();scene.collection.objects.link(t);place(t,p,angle);return t
def save(name):
 bpy.ops.object.select_all(action='DESELECT')
 stats=[]
 for o in scene.objects:
  if o.type!='MESH':continue
  o.select_set(True);pts=[o.matrix_world@a.co for a in o.data.vertices]
  stats.append(dict(name=o.name,tris=len(o.data.polygons),position=list(o.location),angle=o.rotation_euler.z))
 bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(R/(name+'.blend')))
 bpy.ops.export_scene.gltf(filepath=str(R/(name+'.glb')),use_selection=True,export_format='GLB',export_tangents=True,export_yup=True,export_materials='EXPORT')
 (E/(name+'.json')).write_text(json.dumps(stats,indent=2))
def studio(name,obs,center,width,back=True):
 for o in scene.objects:o.hide_render=o not in obs
 c=Vector(center)
 if back:box('Inspection surface',(c.x,c.y,c.z-width*.22),(width*8,width*8,.008),black)
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=width
 lights=[]
 for xyz,col,power in [((-1,-1,1.8),(1,.81,.6),47),((.6,1,1.15),(.48,.75,1),61),((1,-.6,.58),(1,.63,.32),13)]:
  l=bpy.data.objects.new('Strip',bpy.data.lights.new('Strip','AREA'));scene.collection.objects.link(l);l.location=c+Vector(xyz)*width;l.rotation_euler=(c-l.location).to_track_quat('-Z','Y').to_euler();l.data.color=col;l.data.energy=power*width*width;l.data.shape='RECTANGLE';l.data.size=.4*width;l.data.size_y=1.6*width;lights.append(l)
 for j,v in enumerate([(1,-1.6,1.05),(-.4,-1,.2),(.05,-.1,1)]):
  cam.location=c+Vector(v).normalized()*width*2;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(E/f'{name}-{j}.png');bpy.ops.render.render(write_still=True)
 for o in lights:o.data.energy=0
