"""Blender master in mm along face u, up v and outward depth d. Packed geometry uses metres."""
import bpy,bmesh,os,sys,json,math
from pathlib import Path
from math import cos,sin,pi
from mathutils import Vector
ev=Path(os.environ['EV'])
rev=int(sys.argv[-1]); out=ev/f'r{rev}';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
sc.render.threads_mode='FIXED';sc.render.threads=6
sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.27,.29,.34)
with bpy.data.libraries.load(str(next(Path('art-source/pdr-step6-architectural-props').glob('PDR*.blend')))) as (src,dst):
 dst.materials=[m for m in src.materials if m.startswith('S6_')]
mats={i:next(m for m in dst.materials if k in m.name) for i,k in {0:'Blackened',1:'Champagne',2:'Obsidian',5:'Amber_LED',7:'Reeded',8:'Gunmetal',9:'Stainless',16:'Walnut',17:'Telemetry'}.items()}
parts={};objects={}
def mesh(mat,pts,faces,label):
 me=bpy.data.meshes.new(label)
 me.from_pydata([(x/1000,-d/1000,y/1000) for x,y,d in pts],[],faces)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges),label
 bm.to_mesh(me);bm.free();me.update()
 uv=me.uv_layers.new()
 for p in me.polygons:
  a=max(range(3),key=lambda i:abs(p.normal[i]))
  for j in p.loop_indices:
   v=me.vertices[me.loops[j].vertex_index].co
   scale=(.024 if mat==7 else .34) if rev>1 else 3
   uv.data[j].uv=(.32+v[(a+1)%3]*scale,.32+v[(a+2)%3]*scale)
 me.materials.append(mats[mat]);o=bpy.data.objects.new(label,me);sc.collection.objects.link(o)
 objects.setdefault(group,[]).append(o)
 me.calc_loop_triangles()
 faces=[list(f.vertices) for f in me.loop_triangles]
 parts.setdefault(group,[]).append([mat,label,pts,faces])
def rect(x,y,w,h,r=0,n=1):
 if not r:return [(x+i*w/2,y+j*h/2) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
 return [(x+i*(w/2-r)+r*cos((k+t/n)*pi/2),y+j*(h/2-r)+r*sin((k+t/n)*pi/2)) for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in range(n+1)]
def loft(m,L,label,loop=False):
 n=len(L[0][0]);verts=[(x,y,z) for pts,z in L for x,y in pts]
 assert len(verts)==n*len(L)
 f=[] if loop else [list(range(n)),list(range(len(verts)-n,len(verts)))]
 for i in range(len(L)-1+loop):
  a=i*n;b=(a+n)%len(verts)
  for j in range(n):
   k=(j+1)%n;f.append([a+j,a+k,b+k,b+j])
 mesh(m,verts,f,label)
def box(m,x,y,w,h,d,e,r=0,b=0,label='rail'):
 n=1
 L=[(rect(x,y,w,h,r,n),d),(rect(x,y,w,h,r,n),e-b)]
 if b:L.append((rect(x,y,w-2*b,h-2*b,max(.1,r-b) if r else 0,n),e))
 loft(m,L,label)
def bezel(m,x,y,w,h,r,d,e,b,t,label):
 def rr(a):return rect(x,y,w-a*2,h-a*2,max(.4,r-a),1)
 loft(m,[(rr(0),d),(rr(0),e-b),(rr(b),e),(rr(t-.6),e),(rr(t),e-.6),(rr(t),d)],label,True)
def circle(x,y,r,N):return [(x+r*cos(i*2*pi/N),y+r*sin(i*2*pi/N)) for i in range(N)]
group='reader'
box(0,0,0,88,171,.1,2.1,5,0,'shadow 2')
box(1,0,0,92,175,2.1,7.1,6,.65,'mount 5')
bezel(8,0,0,87,170,6,7.1,15.1,1.9,6,'45 deg gunmetal')
box(0,0,0,75,158,7.1,10,0,0,'substrate')
N=[0,24,24,24,24][rev]
def ring(r):return circle(0,-33,r,N)
def span(w,h,y):
 corners=rect(0,y,w,h)
 return [tuple(a+(b-a)*i/(N//4) for a,b in zip(corners[k],corners[(k+1)%4])) for k in range(4) for i in range(N//4)]
def perimeter():
 # Begin at mid-right, like the circular opening
 L=span(73,84,-33)
 return L[-round(N/8):]+L[:-round(N/8)]
loft(7,[(perimeter(),10),(perimeter(),13.6),(ring(27),13.6),(ring(26),12.8),(ring(26),10)],'glass annulus',True)
loft(1,[(ring(26),10),(ring(26),12.75),(ring(25.2),12.75),(ring(24.8),12.25),(ring(24.8),10)],'turned inner lip',True)
loft(2,[(ring(24.8),10),(ring(24.8),11.95)],'recess floor')
loft(7,[(ring(22.9),11.95),(ring(22.9),13.15),(ring(22.3),13.55)],'capacitive centre')
if rev>1:
 for i in range(2):
  a=i*pi
  box(1,24*cos(a),-33+24*sin(a),1.1 if i%2==0 else 2,2 if i%2==0 else 1.1,11.95,12.35,label='index')
box(7,0,22,73,26,10,13.6,label='visor')
box(7,0,60,73,30,10,13.6,label='visor')
for i in [-1,1]:
 box(7,32*i,40,9,10,10,13.6,label='visor')
 box(8,0,40+i*3,55,4,10,13.2,0,.5,'slot lip')
box(17,0,40,44 if rev==1 else 34,2,10,12.9,label='2 mm status')
if rev>1:box(5,21,40,3,2,10,12.9,label='standby')
if rev>=3:
 for j in (-1,1):
  box(1,j*4,-33,1.2,7,13.55,13.82,label='touch')
 for i in [-1,1]:
  box(1,0,i*76.6,54,1.3,10,13.3,label='fillet')
group='plaque'
box(0,0,0,174,104,.1,4,5,0,'shadow')
box(2,0,0,186,116,4,10,7,.5,'obsidian')
bezel(1,0,0,192,122,8,10,17,1.4,5,'floating bronze')
for i in (-1,1):
 box(5,0,i*54,142,1.25 if rev>1 else 2,10,11.3,label='recessed opal')
 box(1,0,i*52.7,151,1.2,10,13,0,.35,'baffle')
 box(1,0,i*36,146,1.4,10,13,0,.35,'divider')
 if rev>1:
  for j in range(-2,3):box(1,6*j,i*44,1.6,5 if j==0 else 3,10,12.5,label='graduation')
def inset(p,h):
 # Clockwise letter contours. Intersect adjacent offset lines to retain the sharp W crotches.
 def inward(a,b):
  t=(Vector(b)-Vector(a)).normalized()
  return Vector((t.y,-t.x))
 result=[]
 for a,b,c in zip(p[-1:]+p[:-1],p,p[1:]+p[:1]):
  u,v=inward(a,b),inward(b,c)
  result.append(tuple(Vector(b)+h*(u+v)/(1+u.dot(v))))
 return result
h=.35 if rev==3 else .68
def letter(k,x):
 polys={'W':[(-20,24),(-13,24),(-9,-10),(-3,10),(3,10),(9,-10),(13,24),(20,24),(13,-24),(7,-24),(0,-3),(-7,-24),(-13,-24)],
 'E':[(-16,24),(16,24),(16,17),(-9,17),(-9,4),(11,4),(11,-3),(-9,-3),(-9,-17),(16,-17),(16,-24),(-16,-24)],
 '1':[(-12,14),(-2,24),(5,24),(5,-17),(14,-17),(14,-24),(-13,-24),(-13,-17),(-2,-17),(-2,14),(-12,6)],
 '2':[(-16,24),(10,24),(16,18),(16,4),(10,-3),(-9,-7),(-9,-17),(16,-17),(16,-24),(-16,-24),(-16,-6),(-10,0),(9,5),(9,17),(-16,17)],
 '4':[(-16,24),(-9,24),(-9,-3),(6,-3),(6,16),(13,16),(13,-3),(18,-3),(18,-10),(13,-10),(13,-24),(6,-24),(6,-10),(-16,-10)]}
 if k=='0':
  a=rect(x,0,32,48,7);b=rect(x,0,18,34,3)
  loft(1,[(a,10),(a,13-h),(rect(x,0,32-2*h,48-2*h,7-h),13),(rect(x,0,18+2*h,34+2*h,3+h),13),(b,13-h),(b,10)],'zero',True)
 else:
  a=[(u+x,v) for u,v in polys[k]]
  loft(1,[(a,10),(a,13-h),(inset(a,h),13)],k)
for code in ['W04','E04','W01','E01','W1','E1','W2','E2']:
 group=code
 for i,k in enumerate(code):letter(k,(i-(len(code)-1)*.5)*47)
group='air'
# u = across, v = upward into plenum, d = longitudinal
box(0,0,18.75,95,1.5,-800,800,label='plenum')
for i in (-1,1):
 box(8,44*i,1,7,2,-800,800,label='flush edge')
 box(0,41.5*i,10,2,16,-800,800,label='wall')
 x=i*21
 p=[(x-1,18),(x+1,18),(x+1,6),(x+6,6),(x+6,4.5),(x+5,3.5),(x-5,3.5),(x-6,4.5),(x-6,6),(x-1,6)]
 if rev>1:p[2:3]=[(x+1,7.5),(x+2.5,6)];p.extend([(x-2.5,6),(x-1,7.5)])
 loft(9,[(p,-797),(p,797)],'T blade')
box(8,0,9,3,18,-797,797,label='septum')
for a,b in [(-800,-797),(797,800)]:box(8,0,9,81,18,a,b,label='end')
group='hatch'
for i in (-1,1):
 box(0,298.5*i,0,3,600,0,.7,label='reveal')
 box(0,0,298.5*i,594,3,0,.7,label='reveal')
 for x,y,w,h in [(299.375*i,0,1.25,600),(0,299.375*i,597.5,1.25)]:
  box(0 if rev==4 else 8,x,y,w,h,.7,.95,label='flat rim')
 a=circle(264*i,264*i,7,18);b=circle(264*i,264*i,6,18)
 loft(8,[(a,0),(a,.8),(b,1.35)],'lock')
 box(2,264*i,264*i,9,1,1.35,1.48,label='slot')
counts={k:sum(len(p[3]) for p in P) for k,P in parts.items()}
print('COUNTS',counts,flush=True)
(out/'parts.json').write_text(json.dumps(parts))
for k,O in objects.items():
 for o in O:
  if k=='reader':o.location.z=-.180
  elif k=='air':o.location.x=.3
  elif k=='hatch':o.location.x=1
  else:o.location.z=.180
  o.hide_render=k not in ('W04','plaque','reader')
  if o.hide_render:o.hide_set(True)
if rev==4:
 # Hidden 1:1 scale check layer, independent of the exported visual fitout.
 col=bpy.data.collections.new('CALIB');sc.collection.children.link(col)
 for name,xyz,dims in [('metre',(1.9,0,.5),(1,1,1)),('standing',(2.85,0,.875),(.42,.26,1.75))]:
  bpy.ops.mesh.primitive_cube_add(size=1,location=xyz)
  o=bpy.context.object;o.name=name;o.dimensions=dims
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o)
 col.hide_render=True;col.hide_viewport=True
 bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Suite.blend'))
exec((Path(__file__).parent/'render.py').read_text())
