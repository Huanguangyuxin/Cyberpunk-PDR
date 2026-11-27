"""West reception gallery, electronic roulettes and hospitality automaton in metres."""
import math
from collections import defaultdict
from mathutils import Vector
from suite_mesh import Loft, outline, tube, vessel
from club_suite import slab
from club_foyer import foyer, setup_materials, terminal


def rim(group,x,y,z,rx,ry,radius,exponent=.30):
    path=outline(x,y,rx,ry,z,exponent,96)
    tube(group,path+[path[0]],radius,10)


def segment(group,a,b,radii,sides=18):
    a,b=Vector(a),Vector(b);axis=(b-a).normalized()
    tx=axis.cross(Vector((0,1,0)) if abs(axis.y)<.88 else Vector((1,0,0))).normalized()
    ty=axis.cross(tx)
    group.sweep([[tuple(a+(b-a)*t+tx*(rx*math.cos(i*math.tau/sides))+ty*(ry*math.sin(i*math.tau/sides)))
                  for i in range(sides)] for t,rx,ry in radii])


def attendant(get):
    def body(label,mat,levels):
        rows=[outline(x,y,rx,ry,h,exp,44) for x,y,h,rx,ry,exp in levels]
        get(label,mat,label=='cuirass').sweep(rows)
    def pod(label,mat,a,b,r):
        segment(get(label,mat),a,b,[(0,.40*r,.40*r),(.10,.83*r,.81*r),(.34,r,.92*r),
                    (.66,r*.89,r*.84),(.90,.68*r,.69*r),(1,.37*r,.37*r)])
    def bearing(p,r):
        x,y,z=p;segment(get('servo_bearings','gun'),(x-r*.78,y,z),(x+r*.78,y,z),
            [(0,r*.71,r*.71),(.14,r,r),(.85,r,r),(1,r*.72,r*.72)],22)
        for sg in (-1,1):
            segment(get('hub_caps','champagne'),(x+sg*r*.78,y,z),(x+sg*r*.82,y,z),
                   [(0,.57*r,.57*r),(1,.57*r,.57*r)])
    for sgn in (-1,1):
        x=sgn*.12;shift=.053*sgn
        slab(get('feet','gun',True),x,shift+.041,.003,.066,.133,.060,sgn*.10)
        pod('instep','champagne',(x,shift+.09,.046),(x,shift,.153),.077)
        ankle=(x,shift,.126);knee=(sgn*.13,shift+.012,.491);hip=(sgn*.102,0,.871)
        for a,b,r in ((ankle,knee,.066),(knee,hip,.088)):
            pod('leg_shells','champagne',a,b,r);bearing(a,r*.70)
            aa=Vector(a);bb=Vector(b)
            tube(get('leg_servos','gun'),[tuple(aa+Vector((0,-r*.68,0))),tuple(bb+Vector((0,-r*.73,0)))],.019,10)
        bearing(hip,.082)
    body('pelvis','champagne',[(0,0,.795,.084,.071,.83),(0,0,.849,.163,.104,.78),
         (0,-.014,.936,.155,.111,.78),(0,-.008,.986,.108,.081,.80)])
    body('spine','gun',[(0,0,.935,.112,.081,.85),(0,0,1.04,.083,.077,.8),
         (0,0,1.153,.125,.094,.79),(0,0,1.24,.126,.091,.83)])
    for j in range(5):
        h=.964+j*.029
        rim(get('lumbar_reeds','champagne'),0,0,h,.097+abs(j-2)*.006,.080,.007,.86)
    body('cuirass','champagne',[(0,0,1.095,.103,.084,.85),(0,.006,1.15,.162,.099,.83),
        (0,.012,1.213,.204,.121,.83),(0,.005,1.296,.208,.110,.85),
        (0,0,1.334,.165,.084,.89),(0,0,1.350,.076,.061,.90)])
    # Dark diagonal uniform inlay follows the dome of the chest plate.
    tube(get('livery','robot_visor'),[(-.155,.079,1.30),(-.091,.119,1.264),(0,.129,1.222),(.104,.102,1.168)],.018,10)
    body('neck','gun',[(0,0,1.33,.052,.053,1.),(0,-.002,1.423,.043,.047,1.),(0,0,1.46,.06,.054,1.)])
    for j in range(4):rim(get('neck_rings','champagne'),0,0,1.351+j*.021,.052,.051,.006,1.)
    body('head','champagne',[(0,.017,1.426,.042,.054,.82),(0,.019,1.458,.066,.070,.75),
         (0,.008,1.49,.085,.082,.79),(0,-.003,1.565,.096,.091,.86),(0,-.009,1.63,.091,.091,.88),
         (0,-.012,1.677,.069,.071,.94),(0,-.014,1.698,.029,.035,1.)])
    # Chevron visor follows the convex cheek shells, edged lenses, jaw seam, nose and auditory discs.
    for label,mat,h,r in [('brow','champagne',1.595,.011),('visor','robot_visor',1.569,.022),('optic','holo_jade',1.572,.0037)]:
        pts=[(.094*math.sin(a),.086*math.cos(a)+.006,h-.007*abs(math.sin(a))) for a in
             [-1.44+2.88*k/26 for k in range(27)]]
        tube(get(label,mat),pts,r,10)
    pod('face_ridge','champagne',(0,.090,1.575),(0,.103,1.518),.017)
    tube(get('mouth_seam','robot_visor'),[(-.033,.086,1.491),(0,.092,1.487),(.033,.086,1.491)],.0035,8)
    for sgn in (-1,1):bearing((sgn*.09,-.005,1.552),.035)
    for i,(shoulder,elbow,wrist) in enumerate([
            ((-.211,0,1.276),(-.295,.035,1.04),(-.427,.156,1.237)),
            ((.211,0,1.276),(.277,-.008,1.039),(.205,.111,.913))]):
        for p,r in ((shoulder,.082),(elbow,.050),(wrist,.036)):bearing(p,r)
        pod('pauldrons','champagne',shoulder,tuple(Vector(shoulder).lerp(Vector(elbow),.42)),.084)
        pod('upper_arms','champagne',tuple(Vector(shoulder).lerp(Vector(elbow),.22)),elbow,.054)
        pod('forearms','champagne',elbow,wrist,.056)
        w=Vector(wrist);t=w+Vector((-.042,.031,.031) if i==0 else (-.025,.011,-.075))
        pod('palms','champagne',tuple(w),tuple(t),.032)
        for j in range(4):
            off=Vector(((j-1.5)*.012,0,0))
            tip=Vector((-.020,.040,.008) if i==0 else (-.012,.025,-.045))
            tube(get('digits','champagne'),[tuple(t+off),tuple(t+off+tip*.6),tuple(t+off+tip)],.0048,8)
    tx,ty=-.46,.184
    vessel(get('tray','silver'),tx,ty,[(1.302,.065,.065),(1.308,.202,.202),(1.317,.217,.217),(1.328,.211,.211)])
    for x,y in ((tx-.079,ty-.028),(tx+.071,ty-.035),(tx+.012,ty+.088)):
        vessel(get('stemware','silver'),x,y,[(1.329,.029,.029),(1.334,.032,.032),(1.341,.004,.004),
               (1.401,.004,.004),(1.417,.021,.021),(1.458,.03,.03),(1.482,.03,.03)])
        rim(get('flute_rims','porcelain'),x,y,1.482,.03,.03,.0024,1.)


def fit_casino(materials,collection,names,solids):
    finishes=setup_materials(materials)
    for name,depth,station in (('ROULETTE_A',3.06,'01'),('ROULETTE_B',7.97,'02'),
                               ('SERVICE',5.49,None),('FOYER',5.515,None)):
        groups=defaultdict(Loft)
        def get(tag,mat,solid=False):return groups[(tag,mat,solid)]
        if station:
            terminal(get,station)
        elif name=='SERVICE':
            attendant(get)
        else:
            foyer(get)
        def world(a,b,h):return (-12.11+b,depth-a,.144+h)
        for (tag,mat,solid),group in groups.items():
            key='P2R_CLUB_'+name+'_'+tag.upper()
            group.build(key,world,finishes[mat],collection,names)
            if solid:solids.append(key)
