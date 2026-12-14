import os,sys
sys.path.insert(0,os.environ['AB'])
from common import *
for side,x in [(-1,-.68),(1,.62)]:
 accent=aqua if side==-1 else warm
 for r,w,h,m in [(.157,.012,.006,metal),(.143,.004,.004,accent),(.116,.0015,.002,black),(.086,.003,.0015,gold),(.063,.038,.003,blue)]:
  turn('Jog track',x,0,[(r,0),(r,h*.6),(r-.0006,h),(r-w,h),(r-w,0)],m,64,True).location.z=.072
 for j in range(32):
  a=j*pi/16
  box('Index',(x+.151*cos(a),.151*sin(a),.0785),(.007 if j%4==0 else .003,.002,.001),black,0,a)
 for j in range(6):
  for k in range(2):
   u=side*.651+(j-2.5)*.054;v=-.207+.031*k;assert abs(v)-.014>=.162-1e-8
   box('Pad socket',(u,v,.063),(.05,.028,.006),black,.001)
   box('Transport',(u,v,.068),(.043,.024,.005),accent if (j+k+side)%4==0 else blue,.0015)
 for j in range(6):
  box('Cue',(side*.65+(j-2.5)*.062,.193,.064),(.051,.023,.008),black,.001)
  box('Index',(side*.65+(j-2.5)*.062,.192,.0686),(.03,.002,.0012),metal)
 # Two infill panels on the existing stone, between mixer and decks.
 u=side*.294
 box('Channel strip',(u,0,.038),(.226,.437,.076),black,.005)
 box('Face',(u,0,.077),(.218,.427,.002),blue,.0006)
 for j in [-1,1]:
  x1=u+j*.05
  box('Fader slot',(x1,-.071,.079),(.009,.199,.002),rubber)
  for k in range(11):
   box('dB',(x1-.02,-.161+k*.018,.0786),(.018 if k%5==0 else .009,.0014,.0012),metal)
  y=-.074+.034*j+.021*side
  box('Fader',(x1,y,.09),(.042,.021,.022),metal,.002)
  box('Fader line',(x1,y,.1015),(.036,.002,.001),black)
  for k in range(9):
   box('Meter',(x1-.017,.054+k*.014,.079),(.012,.009,.002),rubber if k>6+j else warm if k>5 else aqua)
   box('Meter scale',(x1+.002,.054+k*.014,.079),(.011,.001,.002),metal)
  for k in range(2):
   disc('Cue button',x1+.024,.082+.057*k,.078,.013,.012,black,20)
   disc('Cue LED',x1+.024,.082+.057*k,.09,.008,.001,accent if k==0 else gold,20)
for i in range(4):
 for j in range(5):
  x=(i-1.5)*.08;y=(j-2)*.085
  turn('Knob cap',x,y,[(.013,.098),(.013,.103),(.012,.116),(.010,.118)],rubber,16)
  turn('Chrome collar',x,y,[(.016,.080),(.016,.083),(.011,.084),(.011,.080)],gold if j==4 else metal,20,True)
  a=(i*2-j)*.47;box('Witness',(x+.006*cos(a),y+.006*sin(a),.11845),(.009,.002,.0009),aqua if i<2 else warm,0,a)
dj=group('B01  Channel strips and decks');place(dj,(0,41.55,1.5))
for s in (-1,1):
 x=.34*s
 box('Recessed side sill',(x,0,.071),(.058,.288,.026),black,.003)
 box('Rail cap',(x,0,.088),(.072,.288,.008),metal,.002)
 box('Amber insert',(x,0,.093),(.015,.24,.002),gold)
 for y in (-.18,.18):
  box('Shoe',(x,y,.089),(.076,.079,.02),metal,.003)
  turn('Receiver',x,y,[(.032,.099),(.032,.107),(.026,.115),(.019,.129),(.0148,.129),(.0148,.099)],black,24,True)
  turn('Split ferrule',x,y,[(.017,.201),(.019,.218),(.015,.242),(.011,.246),(.0075,.246),(.0075,.220),(.015,.220),(.015,.201)],metal,20,True)
  for z in [.212,.221]:
   turn('Sleeve detail',x,y,[(.019,z),(.019,z+.003),(.017,z+.003),(.017,z)],gold,20,True)
  for t in [-1,1]:
   disc('Socket',x+.028*t,y+.027,.099,.006,.005,black,6)
   disc('Plug',x+.028*t,y+.027,.104,.003,.0008,gold,6)
 for y in [-.204,.204]:
  box('Lower cheek',(s*.439,y,.017),(.017,.109,.081),black,.002)
  for v in [-.033,.033]:
   a=disc('Recess pin',0,0,0,.011,.009,metal,12);a.rotation_euler.y=pi/2*s;a.location=(s*.4475,y+v,.022)
la=group('B02  Array rail');place(la,(6.9,37.8,6.05),-pi/18)
copy(la,(-6.9,37.8,6.05),pi/18)
save('B-stage')
# Existing geometry for review only. No camera, light or host meshes in delivered assets.
def ref(path,name,loc,angle):
 bpy.ops.import_scene.gltf(filepath=str(Path(os.environ['A'])/'assets'/path))
 o=next(a for a in bpy.context.scene.objects if a.type=='MESH' and a.name.startswith(name))
 o.rotation_mode='XYZ';o.rotation_euler=(0,0,0);place(o,loc,angle);return o
base=ref('Club_Upper_WB015_bcf6514f.glb','STAGE_PLATFORM_DJ',(0,0,0),0)
host=ref('PDR-Step1-HighPoly.glb','HP_LINE_ARRAY',la.location,la.rotation_euler.z)
bpy.context.view_layer.update()
assert (la.matrix_world.translation-host.matrix_world.translation).length<.00001
assert la.matrix_world.to_quaternion().rotation_difference(host.matrix_world.to_quaternion()).angle<.00001
for x in (-.34,.34):
 for y in (-.18,.18):
  pts=[v.co for v in host.data.vertices if abs(v.co.z-3)<.0001 and abs(v.co.x-x)<.01 and abs(v.co.y-y)<.01]
  center=sum(pts,Vector())/len(pts)
  assert (la.matrix_world@Vector((x,y,3))-host.matrix_world@center).length<.00001,center
studio('B-decks',[dj,base],(0,41.55,1.57),2.16,False)
studio('B-array',[la,host],(6.9,37.8,6.12),1.5,False)
studio('B-full',[la,host],(6.9,37.8,6.96),5.9,False)
