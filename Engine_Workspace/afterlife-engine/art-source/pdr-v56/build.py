"""Build editable v56 inserts. One Blender unit = 1 m. Inputs are never overwritten."""
from math import sin,cos,pi,exp,sqrt,hypot
from mathutils import Vector
from pathlib import Path
import sys,os,bpy,bmesh,math,ast,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from surfaces import palette
revision=int(sys.argv[-1])
assert revision in (1,2,3,4,5)
V=min(3,revision)
refit=revision>=4
keyed=revision>=5
out=here/('v%d'%revision)
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
M=palette(out/'maps' if refit else here/'maps',refit)
def group(name):
    global col
    col=bpy.data.collections.new(name)
    scene.collection.children.link(col)
def finish(bm,name,slot,sub=0):
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    mesh=bpy.data.meshes.new(name)
    bm.to_mesh(mesh);bm.free();mesh.update()
    mesh.materials.append(M[slot])
    ob=bpy.data.objects.new(name,mesh);col.objects.link(ob)
    if sub:
        mod=ob.modifiers.new('Upholstery | editable quad cage','SUBSURF')
        mod.levels=mod.render_levels=sub
    ob['finish_id']=slot
    return ob

def loft(name,rings,slot,closed=False,sub=0):
    bm=bmesh.new()
    uv=bm.loops.layers.uv.new('Metric')
    rows=[[bm.verts.new(p) for p in ring] for ring in rings]
    n=len(rows[0])
    assert all(len(r)==n for r in rows)
    def face(row,coords,smooth=True):
        f=bm.faces.new(row);f.smooth=smooth
        for l,t in zip(f.loops,coords):l[uv].uv=(t[0]*2,t[1]*2)
    dist=0
    spans=[sum((r[j].co-r[j-1].co).length for r in rows)/len(rows) for j in range(n)]
    for i in range(len(rows)-1+int(closed)):
        a=rows[i];b=rows[(i+1)%len(rows)]
        nextd=dist+sum((v.co-w.co).length for v,w in zip(a,b))/n
        u=0.
        for j in range(n):
            k=(j+1)%n;u1=u+spans[k]
            face([a[j],a[k],b[k],b[j]],[(u,dist),(u1,dist),(u1,nextd),(u,nextd)])
            u=u1
        dist=nextd
    if not closed:
        for row in [rows[0],rows[-1]]:
            f=bm.faces.new(row)
            f.normal_update()
            axis=max(range(3),key=lambda a:abs(f.normal[a]))
            for l in f.loops:l[uv].uv=tuple(l.vert.co[i]*2 for i in range(3) if i!=axis)
            bmesh.ops.triangulate(bm,faces=[f],ngon_method='BEAUTY')
    return finish(bm,name,slot,sub)

def rr(w,h,r,k=5,straight=0):
    pts=[]
    for i,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(k+1):
            a=(i+j/k)*pi/2
            pts.append((x*(w/2-r)+cos(a)*r,y*(h/2-r)+sin(a)*r))
        a,b=pts[-1]
        for j in range(1,straight+1):
            t=1-2*j/(straight+1)
            pts.append((a*t,b) if i%2==0 else (a,b*t))
    return pts

def sweep(name,start,end,profile,slot,n=24):
    p=Vector(start);v=Vector(end)-p
    s=v.normalized();x=s.orthogonal().normalized();y=s.cross(x)
    loft(name,[[p+v*t+r*(cos(2*pi*i/n)*x+sin(2*pi*i/n)*y) for i in range(n)] for t,r in profile],slot)
def arch(x):return 2.96-.48*min(1.,abs(x)/13.4)**2.15
def pipe(name,p,q,r,slot=0):
    t=.003/(Vector(q)-Vector(p)).length
    sweep(name,p,q,[(0,r-.002),(.34*t,r-.0006),(t,r),(1-t,r),(1-.34*t,r-.0006),(1,r-.002)],slot,16 if V==1 else 24)
def joint(x,y,z,side):
    w=[0,.193,.215,.223][V]
    belly=[0,.003,.011,.014][V]
    for sign in [-1,1]:
        rings=[]
        for h,dw,r in [(.0015,.006,.016),(.002,.002,.015),(.004,0,.014),(.009,0,.014),(.031,.009,.017),(.044,.034,.019),(.052,.062,.022),(.055,.074,.023),(.056,.079,.024)]:
            ring=[]
            for u,v in rr(w-dw,.207-dw*.51,r,4):
                tuck=belly*exp(-(u/.039)**2)*(1-h/.06)
                ring.append((x+u,y+v-math.copysign(tuck,v),z+sign*h))
            rings.append(ring)
        loft('Split saddle',rings,0)
    loft('Isolation seam',[[(x+u,y+v,z+h) for u,v in rr(w-.019,.169,.019)] for h in [-.0015,.0015]],1)
    for sign in [-1,1]:
        bx=x+sign*.061
        for h in [-.021,.021]:
            def center(d):return (bx,y+side*d,z+h)
            sweep('Countersunk bezel',center(.097),center(.108),[(0,.014),(.49,.017),(.82,.0168),(1,.014)],2,24)
            if V==3:
                socket=[]
                for dep,rad,hexagon in [(.108,.011,False),(.109,.012,False),(.111,.011,False),(.112,.009,False),(.112,.006,True),(.111,.0054,True),(.109,.0054,True)]:
                    ring=[]
                    for j in range(18):
                        a=2*pi*j/18
                        rr0=rad*cos(pi/6)/cos(a%(pi/3)-pi/6) if hexagon else rad
                        ring.append((bx+rr0*cos(a),y+side*dep,z+h+rr0*sin(a)))
                    socket.append(ring)
                loft('Socket cap',socket,1)
            elif V>1:
                sweep('Socket cap',center(.108),center(.112),[(0,.012),(.42,.012),(.85,.011),(1,.009)],1,18)
                sweep('Hex recess',center(.112),center(.1126),[(0,.006),(1,.0054)],0,6)
    hh=3.14-z
    if hh>.08:
        sweep('Post seat',(x,y,z+.056),(x,y,z+hh),[(0,.042),(.028,.042),(.05,.04),(.105,.027),(.165,.021),(.24,.02),(.78,.02),(.89,.024),(.95,.037),(.985,.042),(1,.042)],1,20)
    for sign in [-1,1]:
        if abs(x+sign*.20)>13.51:continue
        def pt(d):return (x+sign*d,y,z+d*(arch(x+sign*1.6875)-z)/1.6875)
        # Both sockets seat against the chamfered end face.
        for dy in [-.055,.055]:
            def p(d):
                a,b,c=pt(d);return (a,b+dy,c)
            sweep('Ferrule',p(w/2-.013),p(.153),[(0,.036),(.16,.041),(.44,.041),(.51,.039),(.67,.038),(.76,.036),(.90,.036),(1,.032)],1,24)
            if V>1:sweep('Inlaid ring',p(.13),p(.134),[(0,.038),(.22,.0395),(.8,.0395),(1,.038)],2,24)
def bridge():
    group('01.Bridge')
    for y,side in [(19.86,-1),(22.54,1)]:
        for j in range(17):
            x=(j-8)*1.6875;z=arch(x)
            joint(x,y,z,side)
            if j==16:continue
            q=x+1.6875
            for dy in [-.055,.055]:
                def at(t):return (x+1.6875*t,y+dy,z+(arch(q)-z)*t)
                pipe('Lower chord',at(.153/1.6875),at(1-.153/1.6875),.032)
def stage():
    group('02.Shoes')
    from runpy import run_path
    blades=run_path(str(here.parent/'hall-redesign/stage_wings.py'))['BLADES']
    def platform(name,cx,cy,width,depth,profile,slot,closed=False):
        loft(name,[[(cx+u,cy+v,h) for u,v in rr(width-d,depth-d,min(r,(depth-d)*.46),4)] for h,d,r in profile],slot,closed)
    for side in [-1,1]:
        for base,_,_,_,width,_,depth in blades:
            x=side*base;y=-depth;w=width+.036
            # An asymmetric folded shoe reaches under the ridge at depth +.32.
            platform('Shoe.plinth',x,y-.110,w,.444,[(.445,.047,.015),(.448,.041,.016),(.458,.041,.016),(.462,.039,.014),(.464,.012,.011),(.469,.004,.014),(.475,0,.016),(.504,0,.016),(.507,.008,.016),(.508,.012,.016)],0)
            platform('Shoe.gasket',x,y-.110,w,.444,[(.508,.021,.011),(.511,.021,.011)],1)
            platform('Shoe.rolled lip',x,y-.110,w,.444,[(.511,.008,.014),(.513,.006,.014),(.520,.006,.014),(.524,.010,.014),(.525,.016,.012)],2 if V==1 else 1)
            cy=y-.391
            slot=[0,.052,.031,.024][V]
            length=w*(.69+.055*V)
            if V>1:
                limit={3.8:.161,4.54:.345,5.45:.48}[base]
                lo=-w/2+.032
                length=limit-lo
                x+=side*(lo+limit)/2
            d=.118
            lip=[0,.52,.536,.532][V]
            if refit:
                platform('Housing.plinth',x,cy,length,d,[(.459,.002,.012),(.461,0,.012),(.483,0,.012),(.484,.005,.012),(.49,.005,.012),(.491,0,.012),(.497,0,.012),(.498,.002,.012)],0)
            else:platform('Housing.plinth',x,cy,length,d,[(.445,.028,.015),(.450,.021,.014),(.463,.02,.014),(.47,.009,.014),(.476,0,.012),(.493,0,.012),(.498,.003,.011)],0)
            if refit:
                # Narrow exterior front aperture, closed at both ends. A continuous
                # lower apron couples the plinth to the optical rail at floor level.
                platform('Housing.apron',x,cy+.0008,length+.007,d+.001,[(.445,.009,.014),(.451,.006,.013),(.454,.004,.012),(.459,.002,.012)],0)
                platform('Glass.slit',x,cy-d/2-.0003,length-.036,.0028,[(.484,.0006,.0006),(.485,0,.0008),(.489,0,.0008),(.490,.0005,.0006)],5)
            # 45-degree mitred reveal and raised front hood, flush at rear.
            rings=[]
            for h,delta,ratio in [(.498,.002,0),(.504,0,0),(.513,.002,.5),(.517,.006,1),(.518,.012 if V==3 else .010,1),(.518,d-slot-.012,.12),(.515,d-slot-.004,0),(.512,d-slot,0),(.498,d-slot,0)]:
                rings.append([(x+u,cy+v,h+max(0,-v*2/d)*(lip-.518)*ratio) for u,v in rr(length-delta,d-delta,min(.01,(d-delta)*.28),5)])
            loft('Housing.baffle',rings,2,True)
            platform('Glass.diffuser',x,cy,length-d+slot-.003,slot-.002,[(.498,0,.006),(.509,0,.006),(.511,.002,.005)],5)
            for s in [-1,1]:
                cx=x+s*(length/2-.021)
                sweep('Housing.pin',(cx,cy,.518),(cx,cy,.520),[(0,.006),(.62,.006),(1,.005)],0,12)
def chair():
    group('03.Booth')
    # An arc-length sweep around the actual HTB shell. Closed profile with
    # compression isolated to the inside of both returns.
    r=.34;leg=2.365-.585;arc=.5*pi*r;rear=1.55
    length=2*leg+2*arc+rear
    def u(s):
        mirror=s>length*.5
        if mirror:s=length-s
        if s<leg:x,y,nx,ny=2.365-s,.185,0,1
        elif s<leg+arc:
            a=(s-leg)/r;nx,ny=sin(a),cos(a)
            x,y=.585-r*nx,.525-r*ny
        else:x,y,nx,ny=.245,.525+s-leg-arc,1,0
        if mirror:y,ny=2.6-y,-ny
        return x,y,nx,ny
    rings=[]; cord=[]
    profile=[(.008,.0,0),(.128,0,0),(.143,.014,.15),(.15,.042,.5),(.168,.118,.81),(.17,.24,1),(.161,.36,1),(.145,.51,1),(.126,.68,1),(.112,.83,.94),(.109,.90,.84),(.106,.946,.66),(.098,.975,.46),(.084,.994,.23),(.070,1,.09),(.055,.997,.04),(.039,.982,0),(.024,.955,0),(.013,.925,0),(.008,.89,0),(.006,.17,0),(.006,.014,0)]
    if refit:
        # Back of the channel upholstery tucks into its two end panels, with
        # a separate dark leather insert returning into the wall-side stile.
        for side in (-1,1):
            yc=1.3+side*(1.1445 if keyed else 1.146)
            # Original shell inside is at .120, channel rear at .191.
            # The gold rail tops out at .501. Leave a 3mm visible reveal.
            if keyed:
                loft('Return pad',[[(1.479+x,yc+y,z) for x,y in rr(1.772-d,.071-d,.009,5,5)]
                     for z,d in [(.504,.012),(.505,.006),(.506,.002),(.511,0),(.527,0),(.56,0),(.718,0),(.780,0),(.805,0),(.820,.002),(.835,.009),(.841,.020)]],4,sub=1)
                continue
            loft('Return pad',[[(x,yc+y,z) for x,y in
                 [(a+1.446,b) for a,b in rr(1.842-d,.067-d,.013,5)]]
                 for z,d in [(.451,.009),(.453,.004),(.467,.002),(.482,0),(.802,0),(.824,.003),(.838,.011),(.843,.020)]],4,sub=1)
    if keyed:
        # Integral flat hidden mounting land on the back. Add support rings
        # around it to keep smoothing away from the measured x=.24 plane.
        profile=profile[:-3]+[(.008,.89,0),(.006,.82,0),(.006,.75,0),(.006,.68,0),(.006,.30,0),(.006,.24,0),(.006,.19,0),(.006,.17,0),(.006,.014,0)]
    count=34*(8 if V<3 else 10)
    for i in range(count+1):
        s=length*i/count;x,y,nx,ny=u(s)
        t=max(0,min(1,(x-.45)/1.915))
        crest=1.122-.264*t*t*(3-2*t)
        corner=4*(nx*ny)**2
        phase=i*34/count
        bulge=abs(sin(pi*phase))**.60
        end=max(0,1-min(s,length-s)/.048)
        def point(d,h):return x+nx*d,y+ny*d,h
        row=[]
        for d,f,weight in profile:
            wrinkle=(V-1)*.0019*sin(96*s+13*f)*exp(-((f-.18)/.16)**2)*(.2+.8*corner)
            lofted=([0,.025,.039,.043][V]*bulge-.009)*(1-.26*corner)
            depth=d+(lofted+wrinkle)*weight
            h=.456+(crest-.456)*f if V<3 else .451+(crest-.451)*f-.009*(1-bulge)*f**8
            if refit:
                h+=.005*(1-f)**4
                if f<.25:depth+=.0019*sin(133*s+f*18)*exp(-((f-.09)/.068)**2)*corner
            if keyed and not weight and d==.006 and .19<=f<=.82:
                if .64<y<1.96 and nx>.999:
                    depth-=.011*min(1,(y-.64)/.08,(1.96-y)/.08)
            if keyed and weight:
                depth+=.0038*weight*exp(-((f-.21)/.14)**2)*sin(121*s-16*f)*(.10+.90*corner)
            row.append(point(.064+(depth-.064)*(1-.28*end),h-(.001 if refit else .006)*end))
        rings.append(row)
        cord.append([point(.065+.0034*cos(a*pi/5),crest-.009*(1-bulge)-.006*end+.0034*sin(a*pi/5)) for a in range(10)])
    loft('Channel back',rings,3,sub=1)
    loft('Crest piping',cord,3)
    # The deck top is exactly .310 m. Seat gaps are 4 mm.
    def pad(x,y,w,l,j):
        rings=[]; welt=[]
        for h,d in [(.310,.061),(.310,.039),(.316,.024),(.329,.011),(.35,.003),(.374,.001),(.388,.002),(.392,.007),(.395,.007),(.398,.003),(.410,.006),(.427,.015),(.44,.034),(.447,.063),(.451,.094),(.452,.13),(.450,.169),(.448,.21),(.447,.258),(.447,.30)]:
            row=[]
            for a,b in rr(w-d,l-d,min(.068,(min(w,l)-d)*.38),5,5):
                u=2*a/w;v=2*b/l
                force=exp(-2.6*(u*u+v*v))
                pull=sin(55*u+32*v+j)*abs(u*v)**3
                crown=h-(V-1)*(.012 if refit else .008)*force*max(0,(h-.39)/.062)
                if refit:
                    crown+=.0024*max(0,(h-.39)/.062)*sin(91*a-58*b+1.1*j)*abs(u*v)**2
                if keyed and h>.410:
                    crown+=.0042*sin(79*a+63*b+j*.9)*abs(u*v)**1.2*min((h-.410)/.025,1)
                row.append((x+a,y+b,crown+(.001+V*.002)*pull*(min(1.,(h-.310)/.04) if V==3 else 1.)))
            rings.append(row)
        loft('Seat saddle',rings,4,sub=1)
        for a,b in rr(w-.004,l-.004,.068,7,5):
            dx=a-max(-w/2+.070,min(w/2-.070,a))
            dy=b-max(-l/2+.070,min(l/2-.070,b))
            R=hypot(dx,dy)
            welt.append([(x+a+dx/R*.0031*cos(i*pi/4),y+b+dy/R*.0031*cos(i*pi/4),.394+.0031*sin(i*pi/4)) for i in range(8)])
        loft('Seat cord',welt,3,True)
    for i in range(3):pad(.520,.876+i*.424,.546,.420,i) if V>1 else pad(.520,.777+i*.523,.546,.519,i)
    for j,y in enumerate([.39,2.21] if V>1 else [.351,2.249]):
        pad(.518,y,.542,.540 if V>1 else .325,j)
        for k in range(2):pad(1.183+.778*k,y,.774,.540 if V>1 else .325,3+j+k)
def stools():
    group('04.Bar')
    src=here.parent/'r8-bar-stool/build.py'
    tree=ast.parse(src.read_text())
    funcs=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in ('surface','spun','arm','ellipse_ring','make_stool')]
    env=dict(bpy=bpy,Vector=Vector,T=2*pi,math=math,materials=[M[0],M[1],M[3]])
    exec(compile(ast.Module(body=funcs,type_ignores=[]),str(src),'exec'),env)
    prev=set(scene.objects)
    env['make_stool'](2)
    for ob in set(scene.objects)-prev:
        for c in list(ob.users_collection):c.objects.unlink(ob)
        col.objects.link(ob)
        ob['finish_id']=M.index(ob.data.materials[0])
        if V==3 and ob.name.startswith('06'):
            ob.modifiers.new('Machined end caps','TRIANGULATE').min_vertices=5
        if ob.name.startswith('09'):
            for v in ob.data.vertices:
                x,y,z=v.co;r=hypot(x,y)
                if V==3:
                    v.co.x*=1.0096;v.co.y*=1.0096
                if z>.729:
                    v.co.z+=(V-1)*(.0031 if refit else .002)*((1+cos(12*math.atan2(y,x)))*.5)**3*max(0.,1-abs(r-.168)/.105)
        if ob.name.startswith(('10','11')):
            for v in ob.data.vertices:
                x,y,z=v.co;a=math.atan2(y,x);t=(V-1)*(.23 if refit else .5)*((1+cos(12*a))*.5)**3
                v.co.x*=(1-.008*t)*(1.0096 if V==3 else 1);v.co.y*=(1-.008*t)*(1.0096 if V==3 else 1)
                if z>.72:v.co.z-=.0038*t
        for uv in ob.data.uv_layers.active.data:uv.uv*=2
bridge();stage();chair();stools()
for ob in scene.objects:
    ob['source']=ob.name
    ob['cage_vertices']=len(ob.data.vertices)
bpy.context.view_layer.update()
if refit:
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_location=(0,19.86,3.0)
            space.region_3d.view_distance=.74
            space.region_3d.view_rotation=Vector((-.6,1,-.42)).to_track_quat('-Z','Y')
            space.shading.color_type='MATERIAL'
            space.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(out/'PDR-v56.blend'),compress=True)
print('AUTHOR',revision,len(scene.objects))
