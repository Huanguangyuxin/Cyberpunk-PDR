"""A/B refinement. Coordinates in local Blender metres. Existing tilted glass is the zero plane."""
from common import *
from mathutils import Matrix
def monitor():
 glass=mat('AB Dark optical glass',(.003,.009,.015),.18,.24)
 rot=Matrix.Rotation(math.radians(20),3,'X');base=Vector((0,.17905731,.00436))
 def screen(name,u,v,w,d,m,b=0):
  ob=box(name,base+rot@Vector((u,v,w)),d,m,b)
  ob.rotation_euler.x=math.radians(20);return ob
 screen('Smoked cover',0,.1,.0014,(.324,.203,.003),glass,.001)
 for s in [-1,1]:
  screen('Rebate',s*.164,.101,.003,(.005,.206,.007),black,.0009)
  screen('End cheek',s*.161,.191,.013,(.005,.023,.022),black,.0012)
 screen('Hood',0,.198,.016,(.332,.012,.035),black,.002)
 screen('Lip',0,.192,.032,(.324,.002,.003),metal,.0005)
 for track,signal in enumerate([aqua,warm]):
  level=.106+track*.046
  for j in range(53):
   h=.002+.032*abs(math.sin(.43*j+track)*math.cos(.177*j+track))**.6
   screen('Wave',-.140+.0048*j,level,.00336,(.0031,h,.00094),signal)
  for j in range(9):
   screen('Meter',.124+.014*track,.086+j*.009,.00336,(.008,.005,.00094),signal if j<7-track else metal)
 for s in range(5):screen('Cue',-.128+.052*s,.183,.00336,(.039,.002,.00094),aqua if s==0 else metal)
 screen('Cursor',-.031,.129,.0041,(.0015,.088,.00062),metal)
 screen('Status',-.076,.077,.00345,(.131,.0016,.001),warm)
 # Braided cable exits the rear of each deck, turns down and meets a flanged grommet.
 for side in (-1,1):
  x=side*.507
  box('Shroud',(x,.243,.034),(.096,.033,.056),metal,.004)
  box('Recess',(x,.259,.034),(.076,.005,.043),black,.001)
  for d in [-.036,.036]:
   bolt=disc('Fastener',0,0,0,.004,.005,gold,8);bolt.location=(x+d,.258,.034);bolt.rotation_euler.x=-pi/2
  boot=disc('Boot',0,0,0,.017,.025,black,16);boot.location=(x,.261,.034);boot.rotation_euler.x=-pi/2
  disc('Pass through',x,.345,0,.029,.007,metal,24);disc('Gland',x,.345,.007,.018,.012,black,16)
  vs=[];fs=[];n=10
  for j in range(29):
   t=j/28
   a=Vector((x,.28,.034));b=Vector((x,.328,.034));c=Vector((x,.345,.063));d=Vector((x,.345,.015))
   p=a*(1-t)**3+3*(1-t)**2*t*b+3*(1-t)*t*t*c+d*t**3
   u=((b-a)*(1-t)**2+2*(c-b)*(1-t)*t+(d-c)*t*t).normalized()
   v=Vector((1,0,0));w=u.cross(v)
   for k in range(n):
    t2=math.tau*k/n
    vs.append(p+(.0099 if j%2 else .011)*(v*cos(t2)+w*sin(t2)))
    if j:
     i=(j-1)*n+k;ii=(j-1)*n+(k+1)%n;fs.append((i,ii,ii+n,i+n))
  fs+=[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
  mesh('Flexible conduit',vs,fs,rubber)
def head():
 # Visible suspension bracket and top ferrule are separate, registered on the same rod.
 for s in (-1,1):
  x=.34*s
  box('Soffit channel',(x,0,1.46),(.084,.533,.048),black,.004)
  box('Return flange',(x,0,1.435),(.096,.544,.008),metal,.001)
  box('Upper rail',(x,0,3.055),(.09,.515,.09),black,.003)
  for t in (-1,1):
   y=.18*t
   turn('Drop socket',x,y,[(.014,1.346),(.023,1.367),(.023,1.393),(.031,1.397),(.031,1.408),(.0076,1.408),(.0076,1.346)],metal,24,True)
   turn('Index',x,y,[(.024,1.37),(.024,1.377),(.022,1.377),(.022,1.37)],gold,20,True)
   for off in [-.025,.025]:
    box('Lug',(x+off,y,1.404),(.012,.047,.056),black,.003)
   pin=disc('Retainer',0,0,0,.009,.076,gold,12);pin.location=(x-.038,y,1.404);pin.rotation_euler.y=pi/2
   turn('Terminal collar',x,y,[(.015,2.94),(.026,2.977),(.026,3.012),(.0076,3.012),(.0076,2.94)],metal,16,True)
   for dx in [-.029,.029]:
    box('Upper clevis',(x+dx,y,2.995),(.014,.054,.064),black,.002)
   pin=disc('Tie pin',0,0,0,.009,.084,gold,12);pin.location=(x-.042,y,2.988);pin.rotation_euler.y=pi/2
 for y in (-.18,.18):
  box('Bearer',(0,y,3.142),(.932,.082,.084),metal,.005)
  for s in [-1,1]:
   box('Seat',(s*.34,y,3.192),(.151,.135,.016),black,.003)
   # The upper bearing plane over LA is at 9.550, above the nominal 9.250 seat.
   x=s*.34
   box('Riser boot',(x,y,3.211),(.125,.108,.022),metal,.003)
   box('Box riser',(x,y,3.349),(.083,.079,.254),black,.004)
   box('Head flange',(x,y,3.488),(.166,.143,.024),metal,.003)
   for sign in (-1,1):
    disc('Stud head',x+.063*sign,y,3.467,.010,.009,black,8)
