import os,sys
sys.path.insert(0,os.environ['AB'])
from common import *
def tray(r):
 turn('Low foot',0,0,[(r-.013,0),(r-.010,.003),(r-.002,.005),(r,.011),(r,.018),(r-.004,.018),(r-.006,.009)],black,56)
 turn('Rolled rim',0,0,[(r,.015),(r+.0005,.018),(r-.001,.019),(r-.005,.019),(r-.004,.015)],gold,56,True)
 disc('Leather inset',0,0,.009,r-.008,.001,rubber,48)
def stripe(x,r,z,h,n,m):
 return turn('Ferrule',x,0,[(r-.001,z),(r,z+.001),(r,z+h-.001),(r-.001,z+h)],m,n)
tray(.147)
x=-.022
turn('Double wall cooler',x,0,[(.061,.010),(.065,.013),(.071,.033),(.073,.137),(.072,.141)],blue,48)
stripe(x,.067,.013,.009,48,gold);stripe(x,.074,.134,.008,48,metal)
for j in range(24):
 a=j*pi/12
 o=box('Flute',(x+.0718*cos(a),.0718*sin(a),.082),(.002,.0026,.096),gold if j%3==0 else black,0,a);o.rotation_euler.y=.019
turn('Stepped lid',x,0,[(.071,.142),(.074,.144),(.074,.148),(.069,.151),(.058,.153),(.056,.157),(.024,.159)],metal,48)
stripe(x,.057,.154,.004,40,gold)
for s in (-1,1):box('Pull end',(x+s*.019,0,.168),(.007,.012,.018),gold,.001)
box('Lid bridge',(x,0,.179),(.046,.012,.008),gold,.002)
# Spring tongs laid flat inside the rim with a continuous U and two angled scallop tips.
for s in (-1,1):
 box('Spring',( .088+s*.014,.003,.014),(.004,.121,.008),metal,.0007)
 box('Tong jaw',(.088+s*.016,-.066,.014),(.012,.021,.008),gold,.001,s*.23)
 for j in range(3): box('Tooth',(.088+s*.010+(.073-j*.005-.066)*s*.23,-.073+j*.005,.014),(.005,.002,.006),metal)
box('Spring return',(.088,.063,.014),(.032,.006,.008),metal,.001)
table=group('A01  Supper service');bounds=json.loads((V/'after/bounds-after.json').read_text())
anchors=[]
for a in bounds:
 if not a['name'].startswith('SSB_TABLE_D') or a['min'] is None:continue
 side=1 if 'DW' in a['name'] else -1
 cx=(a['min'][0]+a['max'][0])/2;cz=(a['min'][2]+a['max'][2])/2
 p=(cx+side*.17,-cz+side*.16,.69)
 assert math.hypot(.17,.16)+.148<.486
 for d in bounds:
  if d['name'].startswith('DRINK_BOOTH_'+a['name'][-3:]+'_') and d['min'] and d['name'].endswith(('COUPE','TUMBLER')):
   assert math.hypot(sum([d['min'][0],d['max'][0]])*.5-p[0],(d['min'][2]+d['max'][2])*.5+p[1])>.21
 anchors.append((p,0 if side==1 else pi))
assert len(anchors)==6
place(table,*anchors[0])
for a in anchors[1:]:copy(table,*a)
tray(.176)
x=-.048
shader=inlay.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.165,.027,.006,1)
shader.inputs['Coat Weight'].default_value=.46
shader.inputs['Coat Roughness'].default_value=.12
turn('Amber reserve',x,0,[(.047,.01),(.055,.016),(.057,.03),(.057,.151),(.0565,.156),(.053,.163),(.046,.171),(.029,.183),(.021,.196),(.021,.234)],inlay,48)
stripe(x,.058,.019,.008,48,gold);stripe(x,.058,.067,.05,48,blue)
for z in [.068,.112]:stripe(x,.059,z,.004,48,gold)
for i in range(-2,3):
 a=i*pi/24
 overlap=.058*cos(pi/48)-(.0583-.001)
 assert overlap>.0005
 box('Mark',(x+.0583*sin(a),-.0583*cos(a),.092),(.003,.002,.029-.006*abs(i)),gold,.00045,a)
stripe(x,.023,.203,.031,24,gold);stripe(x,.018,.234,.019,24,black)
turn('Cut stopper',x,0,[(.023,.241),(.032,.25),(.032,.27),(.027,.275)],blue,10)
stripe(x,.033,.259,.005,10,gold)
for y in (-.056,.056):
 turn('Jigger',.076,y,[(.024,.01),(.025,.012),(.009,.046),(.009,.054),(.027,.105),(.026,.107),(.024,.105),(.007,.055)],metal,48)
 stripe(.076,.011,.045,.012,24,gold).location.y=y
bar=group('A02  Backbar reserve');place(bar,(10.36,8.24,1.107))
save('A-service')
studio('A-bar',[bar],(10.36,8.24,1.239),.61);studio('A-table',[table],table.location+Vector((0,0,.095)),.455)
# Context shots use original mesh support and drink roots moved to v58 world bounds.
bpy.ops.import_scene.gltf(filepath=str(Path(os.environ['A'])/'assets/D189-Stage-Side-Booth.glb'))
seat=bpy.data.objects['D189 Stage Side Booth Table']
seat.location=(-13.7,23.35,0)
bpy.ops.import_scene.gltf(filepath=str(Path(os.environ['A'])/'assets/Club_Upper_WB015_bcf6514f.glb'))
cups=[]
for name in ['DRINK_BOOTH_DW1_COUPE','DRINK_BOOTH_DW1_TUMBLER']:
 c=bpy.data.objects[name]
 record=next(d for d in bounds if d['name']==name and d['min'])
 c.location=((record['min'][0]+record['max'][0])*.5,-(record['min'][2]+record['max'][2])*.5,record['min'][1])
 cups+=list(c.children)
svc=next(o for o in scene.objects if o.name.startswith('A01 ') and o.location.x<0 and o.location.y<26)
studio('A-context',[svc,seat]+cups,(-12.38,24.65,.74),1.29,False)
