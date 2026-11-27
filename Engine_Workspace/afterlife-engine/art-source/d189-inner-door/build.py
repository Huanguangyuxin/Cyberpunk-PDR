"""Millimetre-scale AFTERIMAGE inner doors. Blender -b -P build.py -- /path/to/artifacts."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix


HERE=Path(__file__).resolve().parent
OUT=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else HERE
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.0
meshgroups={}
material={}
source={}
for key,name in [('frame','Frame and stationary pivot plates'),('west','West swing leaf'),('east','East swing leaf')]:
    coll=bpy.data.collections.new(name);scene.collection.children.link(coll);source[key]=coll;meshgroups[key]=[]

def buildmat(key,name,color,metal,rough,tex=None,transparent=False,emit=0):
    mat=bpy.data.materials.new('Inner | '+name);material[key]=mat; mat.use_nodes=True
    nodes=mat.node_tree.nodes; links=mat.node_tree.links
    bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if emit:
        bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=emit
    if tex:
        uv=nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap';uv.location=(-920,10)
        def read(suffix,colorspace,x,y):
            im=bpy.data.images.load(str(HERE/'surfaces'/(tex+'-'+suffix+'.png')),check_existing=True)
            im.colorspace_settings.name=colorspace;im.pack()
            node=nodes.new('ShaderNodeTexImage');node.image=im;node.location=(x,y);links.new(uv.outputs['UV'],node.inputs['Vector'])
            return node
        col=read('color','sRGB',-680,390)
        links.new(col.outputs['Color'],bs.inputs['Base Color'])
        if transparent:
            links.new(col.outputs['Alpha'],bs.inputs['Alpha']);mat.surface_render_method='BLENDED'
            bs.inputs['IOR'].default_value=1.49
        mr=read('mr','Non-Color',-680,0)
        spl=nodes.new('ShaderNodeSeparateColor');spl.location=(-360,40)
        links.new(mr.outputs['Color'],spl.inputs[0]);links.new(spl.outputs['Green'],bs.inputs['Roughness']);links.new(spl.outputs['Blue'],bs.inputs['Metallic'])
        normal=read('normal','Non-Color',-680,-320)
        nm=nodes.new('ShaderNodeNormalMap');nm.uv_map='UVMap';nm.location=(-370,-200)
        links.new(normal.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    return mat
buildmat('graph','Anodised graphite',(.12,.14,.16),.70,.34,'anodised')
buildmat('brass','Champagne bronze',(.38,.23,.12),.81,.275,'champagne')
buildmat('bright','Polished bevel',(.54,.39,.24),.85,.19,'bright-cut')
buildmat('kick','Shoe plate',(.20,.18,.15),.73,.32,'kick')
buildmat('ebony','Polished ebony',(.09,.052,.031),.025,.29,'ebony')
buildmat('glass','Smoke laminate',(.08,.18,.19),0,.105,'laminate',True)
buildmat('rubber','Glazing gasket',(.013,.015,.019),.08,.59)
buildmat('wire','Bronze frit',(.32,.21,.11),.53,.32)
buildmat('wine','Oxide lacquer',(.103,.026,.032),.38,.33)
buildmat('led','Amber silk',(1.0,.49,.135),.17,.31,emit=1.05)
buildmat('word','Engraved pale alloy',(.74,.55,.33),.62,.27,emit=.16)

def xyz(point):
    x,h,d=point;return (x,-d,h)
def part(key,label,verts,faces,slot,bevel=0,customuv=None,smooth=False):
    mesh=bpy.data.meshes.new(label);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(label,mesh);source[key].objects.link(obj);meshgroups[key].append(obj)
    mesh.materials.append(material[slot]);uv=mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        normal=poly.normal;axis=max(range(3),key=lambda a:abs(normal[a]))
        poly.use_smooth=smooth
        for li in poly.loop_indices:
            x,y,h=mesh.vertices[mesh.loops[li].vertex_index].co
            if customuv and axis==1:
                x0,x1,h0,h1=customuv;coord=((x-x0)/(x1-x0),(h-h0)/(h1-h0))
            else:
                coord=((y,h) if axis==0 else ((x,h) if axis==1 else (x,y)))
                coord=(coord[0]/.84,coord[1]/.84)
            uv.data[li].uv=coord
    if bevel:
        mod=obj.modifiers.new('Machined edge radius','BEVEL');mod.width=bevel;mod.segments=4
        mod.limit_method='ANGLE';mod.angle_limit=math.radians(24);mod.harden_normals=True
        mod=obj.modifiers.new('Face-weighted shop normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=55
    return obj

def ordered(poly):
    return poly if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))>0 else poly[::-1]
def rect(x0,x1,h0,h1):return [(x0,h0),(x1,h0),(x1,h1),(x0,h1)]
def clipped(x0,x1,h0,h1,c):
    return [(x0+c,h0),(x1-c,h0),(x1,h0+c),(x1,h1-c),(x1-c,h1),(x0+c,h1),(x0,h1-c),(x0,h0+c)]
def slab(key,label,poly,d0,d1,slot,r=0,uv=None):
    poly=ordered(poly);d0,d1=sorted((d0,d1));n=len(poly)
    verts=[xyz((x,h,d)) for d in (d0,d1) for x,h in poly]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return part(key,label,verts,faces,slot,r,uv)
def box(k,label,x0,x1,h0,h1,d0,d1,mat,r=0):
    return slab(k,label,rect(x0,x1,h0,h1),d0,d1,mat,r)
def inset(poly,offset):
    p=[Vector(q) for q in ordered(poly)];res=[]
    for i,b in enumerate(p):
        a,c=p[i-1],p[(i+1)%len(p)]
        t1=(b-a).normalized();t2=(c-b).normalized()
        n1,n2=Vector((-t1.y,t1.x)),Vector((-t2.y,t2.x))
        v=(n1+n2);res.append(tuple(b+v*(offset/(1+n1.dot(n2)))))
    return res
def rim(k,label,poly,width,d0,d1,mat,r=.0008):
    p=ordered(poly);q=inset(p,width);d0,d1=sorted((d0,d1));n=len(p)
    verts=[xyz((x,h,d)) for d,path in ((d0,p),(d0,q),(d1,p),(d1,q)) for x,h in path];faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i),(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j)])
    return part(k,label,verts,faces,mat,r)
def stroke_outline(xy,w):
    p=[Vector(q) for q in xy];dirs=[(b-a).normalized() for a,b in zip(p,p[1:])]
    ns=[Vector((-t.y,t.x)) for t in dirs];offs=[ns[0]]
    offs.extend((a+b)/(1+a.dot(b)) for a,b in zip(ns,ns[1:]));offs.append(ns[-1])
    poly=[tuple(a+b*w/2) for a,b in zip(p,offs)]+[tuple(a-b*w/2) for a,b in reversed(list(zip(p,offs)))]
    return ordered(poly)
def stroke(k,label,xy,w,d0,d1,mat,r=.0006):
    return slab(k,label,stroke_outline(xy,w),d0,d1,mat,r)
def pressed_ribs(k,label,paths,width,d0,d1,mat,r):
    # A single stamped face at every junction. Overlapping solid strokes at a
    # letter junction or the fan root have coplanar caps even at full precision.
    from mathutils.geometry import delaunay_2d_cdt
    vertices=[];outlines=[]
    for path in paths:
        outline=stroke_outline(path,width)
        start=len(vertices);vertices.extend(Vector(v) for v in outline)
        outlines.append(list(range(start,start+len(outline))))
    if len(paths)==1:return slab(k,label,[tuple(v) for v in vertices],d0,d1,mat,r)
    pts,_,triangles,_,_,orig=delaunay_2d_cdt(vertices,[],outlines,1,1e-8,True)
    cover=[t for t,source in zip(triangles,orig) if source]
    edges={}
    for t in cover:
        for a,b in zip(t,t[1:]+t[:1]):
            if (b,a) in edges:del edges[(b,a)]
            else:edges[(a,b)]=True
    lo,hi=sorted((d0,d1));n=len(pts)
    verts=[xyz((v.x,v.y,d)) for d in (lo,hi) for v in pts]
    faces=[tuple(reversed(t)) for t in cover]+[tuple(v+n for v in t) for t in cover]
    faces.extend((a,b,b+n,a+n) for a,b in edges)
    return part(k,label,verts,faces,mat,r)
def rod(k,label,path,radius,mat,count=24):
    points=[Vector(xyz(p)) for p in path];normals=[];verts=[];faces=[]
    for i,p in enumerate(points):
        t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        x=Vector((1,0,0)) if abs(t.x)<.85 else Vector((0,1,0))
        v1=t.cross(x).normalized();v2=t.cross(v1)
        for j in range(count):
            theta=2*math.pi*j/count
            verts.append(p+radius*(math.cos(theta)*v1+math.sin(theta)*v2))
    faces.append(tuple(reversed(range(count))))
    for i in range(len(points)-1):
        for j in range(count):
            at=i*count;next=(j+1)%count;faces.append((at+j,at+next,at+count+next,at+count+j))
    faces.append(tuple(range((len(points)-1)*count,len(points)*count)))
    return part(k,label,verts,faces,mat,0,smooth=True)
def disk(k,label,x,h,d,r,length,mat,ax='d'):
    if ax=='h':return rod(k,label,[(x,h-length/2,d),(x,h+length/2,d)],r,mat,48)
    return rod(k,label,[(x,h,d-length/2),(x,h,d+length/2)],r,mat,32)
def sign(k,label,x,h,d,look):
    glyphs={
        'A': [[(0,0),(.48,1),(1,0)],[(.22,.42),(.78,.42)]],
        'F': [[(.1,0),(.1,1),(.98,1)],[(.1,.55),(.77,.55)]],
        'T': [[(0,1),(1,1)],[(.5,1),(.5,0)]],
        'E': [[(.97,1),(.1,1),(.1,0),(.98,0)],[(.1,.52),(.79,.52)]],
        'R': [[(.10,0),(.10,1),(.62,1),(.85,.92),(.94,.76),(.85,.62),(.63,.53),(.10,.53)],[(.56,.53),(.99,0)]],
        'I': [[(.5,0),(.5,1)]],
        'M': [[(.05,0),(.05,1),(.5,.37),(.95,1),(.95,0)]],
        'G': [[(.94,.79),(.84,.92),(.66,.993),(.39,1),(.18,.91),(.055,.67),(.055,.36),(.16,.13),(.39,.008),(.63,0),(.84,.09),(.94,.18),(.94,.48),(.56,.48)]],
    }
    word='AFTERIMAGE';pitch=.096;w=.053;height=.078
    for i,char in enumerate(word):
        start=(i-(len(word)-1)/2)*pitch-w/2
        lines=[[(x+look*(start+u*w),h+(v-.5)*height) for u,v in line] for line in glyphs[char]]
        pressed_ribs(k,label+' '+str(i+1)+' '+char,lines,.0056,d-.0015,d+.002,'word',.0006)
# x and height follow the architectural document. Depth here is engine +Z, toward the corridor.
AX=1.032; DEPTH=.15; BASE=.041; TOP=2.645; CENTRE_SPLIT=.006
def between(a,b):return min(a,b),max(a,b)
def leaflet(sx):
    k='west' if sx<0 else 'east';pfx=k.title()+' / '
    def x(u):return sx*u
    def cut(poly):return [(x(a),b) for a,b in poly]
    def facebox(label,u0,u1,b,t,d0,d1,slot,r):
        return box(k,pfx+label,*between(x(u0),x(u1)),b,t,d0,d1,slot,r)
    lo,hi=.100,.935;gb=.484;gt=2.552
    door=rect(*between(x(.006),x(1.067)),BASE,TOP)
    glass=rect(*between(x(lo),x(hi)),gb,gt)
    # Each opening is physically cut through. The glazing rests on individual rolled beads.
    facebox('meeting stile',CENTRE_SPLIT,lo,BASE,TOP,.117,.183,'graph',.0034)
    facebox('hanging stile',hi,1.067,BASE,TOP,.117,.183,'graph',.0034)
    facebox('pivot head rail',lo,hi,gt,TOP,.117,.183,'graph',.0028)
    facebox('kick backing pan',lo,hi,BASE,gb,.118,.182,'graph',.0022)
    for h in (.32,1.36,2.39):
        # A close-fitting three-piece finger/cover rides with the leaf on its true rotation axis.
        disk(k,pfx+'pivot knuckle',x(AX),h,.15,.023,.073,'brass','h')
        disk(k,pfx+'knuckle joint',x(AX),h+.038,.15,.020,.003,'rubber','h')
        for off in (-.043,.043):disk(k,pfx+'knuckle cap',x(AX),h+off,.15,.018,.004,'bright','h')
    for h in (.065,2.63):disk(k,pfx+'door pivot spindle',x(AX),h,.15,.016,.084,'brass','h')
    # Glass surfaces are physically connected to the fluted marginal strip.
    # Seven samples around each flute, a 0.7 mm wave and a 6.1 mm period.
    xs=[(lo+(hi-lo)*.75*i/10) for i in range(11)]
    start=xs[-1];waves=32;samples=waves*8
    xs=xs+[start+(hi-start)*i/samples for i in range(1,samples+1)]
    verts=[];faces=[];L=len(xs)
    for face in (-1,1):
        for h in (gb,gt):
            for u in xs:
                phase=max(0.,(u-start)/(hi-start))*waves*math.tau
                swell=(1-math.cos(phase))*.00048 if u>=start else 0
                verts.append(xyz((x(u),h,DEPTH+face*(.0042+swell))))
    for j in range(L-1):
        # Order chosen from physical outward normals, independently for east/west leaves.
        q=(j,j+1,L+j+1,L+j);faces.append(tuple(q if sx<0 else reversed(q)))
        f=(2*L+j,3*L+j,3*L+j+1,2*L+j+1);faces.append(tuple(f if sx<0 else reversed(f)))
        faces.append((j,2*L+j,2*L+j+1,j+1) if sx<0 else (j+1,2*L+j+1,2*L+j,j))
        faces.append((L+j+1,3*L+j+1,3*L+j,L+j) if sx<0 else (L+j,3*L+j,3*L+j+1,L+j+1))
    faces.extend([(0,L,3*L,2*L),(L-1,3*L-1,4*L-1,2*L-1)])
    pane=part(k,pfx+'laminated etched glass with optical flutes',verts,faces,'glass',
              customuv=(*between(x(lo),x(hi)),gb,gt))
    for poly in pane.data.polygons:
        poly.use_smooth=abs(poly.normal.y)>.83
    for n in range(3):
        line=[(lo-.002,2.101+.043*n),(.30+.008*n,2.101+.043*n),(.475+.008*n,2.234+.043*n),(hi+.002,2.234+.043*n)]
        stroke(k,pfx+'encapsulated folded bronze line '+str(n+1),cut(line),.0098,DEPTH-.00165,DEPTH+.00165,'brass',.0006)
    for front,tag in ((1,'corridor'),(-1,'hall')):
        def d(off):return DEPTH+front*off
        gasket=inset(glass,-.008)
        rim(k,pfx+tag+' EPDM glass seat',gasket,.013,*between(d(.0045),d(.012)),'rubber',.0013)
        bead=inset(glass,-.016)
        rim(k,pfx+tag+' stepped glazing bead',bead,.018,*between(d(.011),d(.031)),'graph',.0022)
        rim(k,pfx+tag+' polished fillet',inset(glass,-.001),.0032,*between(d(.012),d(.016)),'bright',.00065)
        kick=rect(*between(x(.09),x(.998)),.078,gb-.012)
        slab(k,pfx+tag+' solid folded kick plate',kick,*between(d(.031),d(.035)),'kick',.0013)
        stroke(k,pfx+tag+' base hem',cut([(.088,.077),(.997,.077)]),.005,*between(d(.033),d(.036)),'bright')
        stroke(k,pfx+tag+' closing lip',cut([(.016,.057),(.016,TOP-.014)]),.0035,*between(d(.032),d(.035)),'bright')
        # Door pull bows off the stile; tapered solid tips return to through-bolted lugs.
        grip=.057;heights=[.834,.860,.886,.92,1.46,1.495,1.520,1.545]
        scales=[.33,.78,1.,1.,1.,1.,.78,.33]
        offsets=[.044,.049,.070,.084,.084,.070,.049,.044]
        verts=[];faces=[]
        for h,sc,off in zip(heights,scales,offsets):
            for a,b in [(-.019,-.009),(-.014,-.015),(.010,-.015),(.019,-.007),(.019,.008),(.010,.015),(-.010,.015),(-.019,.007)]:
                verts.append(xyz((x(grip+a*sc),h,d(off-.0024+b*sc))))
        for row in range(len(heights)-1):
            for j in range(8):faces.append((8*row+j,8*row+(j+1)%8,8*(row+1)+(j+1)%8,8*(row+1)+j))
        faces.extend([tuple(reversed(range(8))),tuple(range(56,64))])
        if sx*front<0:faces=[tuple(reversed(f)) for f in faces]
        part(k,pfx+tag+' chamfered cast pull',verts,faces,'brass',.0015)
        for h in (.866,1.514):
            facebox(tag+' spindle escutcheon',grip-.024,grip+.024,h-.038,h+.037,d(.037),d(.032),'graph',.003)
            disk(k,pfx+tag+' bronze pull foot',x(grip),h,d(.043),.015,.022,'bright')

leaflet(-1);leaflet(1)

# Stationary metal liners reach the original hall wall sheets at ±2.66 / 3.80 m.
# The finished opening stays below the corridor ceiling at 3.00 m.
k='frame'
def sidepanel(label,s,poly,d0,d1,slot,r=0):
    return slab(k,label,[(s*x,h) for x,h in poly],d0,d1,slot,r)
for s in (-1,1):
    prefix='West ' if s<0 else 'East '
    box(k,prefix+'side wall core',*between(s*1.094,s*2.67),.009,3.795,-.081,.280,'graph',.0035)
    for h in (.038,2.656):
        box(k,prefix+'stationary pivot receiver',*between(s*.996,s*1.079),h-.003,h+.002,.110,.190,'graph',.0018)
        disk(k,prefix+'pivot bearing seat',s*AX,h+.001,.15,.023,.003,'bright','h')
for face,tag,skin in ((1,'Corridor',.287),(-1,'Hall',-.091)):
    def d(v):return skin+v*face
    def wallpiece(label,profile,a,b,slot,r):
        return slab(k,tag+' '+label,profile,*between(d(a),d(b)),slot,r)
    def ribbon(label,path,width,a,b,slot,r=.001):
        return stroke(k,tag+' '+label,path,width,*between(d(a),d(b)),slot,r)
    a=1.1;b=1.49;head=2.998
    # The hall back of the header is taller to enter its original 3.8 m wall rebate.
    panel=rect(-2.67,2.67,2.666,3.797)
    wallpiece('cut-out jamb header backing',panel,0,.010,'graph',.0021)
    for s in (-1,1):
        def side(label,poly,sa,sb,slot,r):
            return wallpiece(label+(' east' if s==1 else ' west'),[(s*x,h) for x,h in poly],sa,sb,slot,r)
        side('rebated near jamb',rect(1.094,1.242,.018,2.665),.005,.042,'graph',.002)
        side('chamfered outer wrap',[(1.255,.02),(1.472,.02),(1.472,2.777),(1.255,2.984),(1.201,2.958),(1.381,2.750),(1.381,.021)],.008,.038,'graph',.002)
        side('folded champagne upstand',[(1.235,.018),(1.272,.018),(1.272,2.756),(1.085,2.946),(1.047,2.946),(1.235,2.746)],.034,.052,'brass',.002)
        # Fluted black jamb to either side, with individual polished lands.
        side('side flute shadow bed',rect(1.47,1.73,.018,3.13),.006,.023,'rubber',.001)
        for i in range(10):
            x=1.48+i*.025
            side('rounded ebony jamb flute',rect(x,x+.018,.023,3.13),.023,.037+(.003 if i%3==0 else 0),'ebony',.0032)
        for i,(lo,hi) in enumerate([(1.735,2.17),(2.18,2.64)]):
            side('wall panel border',rect(lo,hi,.018,3.69),.007,.0165,'brass',.0015)
            side('enamelled wall liner',clipped(lo+.006,hi-.006,.023,3.683,.008),.013,.023,'graph',.0020)
        ribbon('amber jamb filament',[(s*1.291,.085),(s*1.291,2.716)],.007,.036,.040,'led',.001)
        ribbon('jamb metal shadow line',[(s*1.194,.05),(s*1.194,2.713),(s*1.035,2.885)],.011,.032,.045,'bright',.0015)
        # Two discontinuous rails separate the jamb mitre from the upper folded surround.
        ribbon('jamb crown mitre',[(s*1.427,2.610),(s*1.427,2.763),(s*1.245,2.949),(s*1.168,2.949)],.037,.030,.056,'brass',.0018)
    ribbon('main head and side wrap',[(-1.46,.025),(-1.46,2.770),(-1.259,2.969),(1.259,2.969),(1.46,2.770),(1.46,.025)],.032,.019,.044,'brass',.0018)
    wallpiece('braking head fascia',clipped(-1.226,1.226,2.660,2.946,.093),.02,.041,'graph',.0027)
    wallpiece('recessed wordmark escutcheon',clipped(-1.174,1.174,2.736,2.922,.058),.041,.047,'wine',.0020)
    wallpiece('graphite legend field',clipped(-1.155,1.155,2.745,2.916,.052),.046,.049,'graph',.0012)
    ribbon('header bronze lip',[(-1.184,2.689),(1.184,2.689)],.02,.044,.061,'brass',.0018)
    ribbon('protected line of light',[(-1.130,2.677),(1.130,2.677)],.006,.044,.053,'led',.001)
    sign(k,tag+' built-up AFTERIMAGE letters',0,2.830,d(.0525),face)
    # Engraved quarter-fan ribs stay beside the letters, with no operable central mullion.
    for s in (-1,1):
        root=(s*.664,2.748);fan=[];paths=[]
        for i in range(6):
            theta=math.radians(12+12*i)
            rx=.437;ry=.183
            tip=(root[0]+s*rx*math.cos(theta),root[1]+ry*math.sin(theta))
            path=[root,(root[0]+s*rx*.42*math.cos(theta),root[1]+ry*.22*math.sin(theta)),tip]
            paths.append(path)
            fan.append(tip)
        pressed_ribs(k,tag+' pressed fan',paths,.014,d(.050),d(.055),'brass',.001)
        ribbon('pressed fan rim',fan,.006,.052,.056,'bright',.0007)
box(k,'Head liner joining stationary pivot receivers',-1.099,1.099,2.657,2.70,-.092,.316,'graph',.0025)
# Flat spacer behind the upper jamb under the hall's original graphite facing.
# Two independent plates at each bearing, outside the swing's swept clear space.
for s in (-1,1):
    for h,label in ((.025,'floor'),(2.650,'head')):
        poly=clipped(s*AX-.036,s*AX+.036,h-.003,h+.003,.002)
        slab('frame',label+' pivot flange',poly,.10,.20,'brass',.0007)
# Orient closed solids. Explicit normal generation allows the actual glazing back face to sort separately.
import bmesh
for group,objects in meshgroups.items():
    for ob in objects:
        if ob.type!='MESH':continue
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free();ob.data.update()
scene['reference']='宝石青内门-定稿原型.png · real double-leaf, ring/front-hall finishes'
scene['open_angles_deg']='W -85°, E +85°, engine Y'
scene['engine_pivot_W']=(-AX,0,DEPTH);scene['engine_pivot_E']=(AX,0,DEPTH)
scene['surface_description']='Anodised sheet, PVD champagne, polished returns, rubbed ebony, edge-fritted/fluted smoke laminate'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'D189-Inner-Door.blend'),compress=True)
# Keep machining controls intact in the saved model. Each leaf is one rigid body in-engine.
deps=bpy.context.evaluated_depsgraph_get();assets=[]
for key,node in [('frame','INNER_DOOR_FRAME'),('west','INNER_DOOR_W'),('east','INNER_DOOR_E')]:
    cooked=[]
    for ob in meshgroups[key]:
        evaluated=ob.evaluated_get(deps)
        mesh=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=True,depsgraph=deps)
        mesh.transform(ob.matrix_world);m=bpy.data.objects.new('cooked '+ob.name,mesh);scene.collection.objects.link(m);cooked.append(m)
    bpyroot=bpy.data.objects.new(node,bpy.data.meshes.new(node+' source'))
    scene.collection.objects.link(bpyroot)
    bpyroot.location=xyz(((0 if key=='frame' else (-AX if key=='west' else AX)),0,(0 if key=='frame' else DEPTH)))
    bpy.ops.object.select_all(action='DESELECT');bpyroot.select_set(True)
    for ob in cooked:ob.select_set(True)
    bpy.context.view_layer.objects.active=bpyroot;bpy.ops.object.join()
    bpyroot.data.name=node
    bm=bmesh.new();bm.from_mesh(bpyroot.data)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='FIXED',ngon_method='BEAUTY')
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<5e-13],context='FACES')
    bm.to_mesh(bpyroot.data);bm.free();bpyroot.data.update()
    # Newly exposed machining faces require their own metric unwrap; inherited
    # UVs on a tiny arc can collapse to a line at the neighbouring planar island.
    mesh=bpyroot.data;uv=mesh.uv_layers.active
    for poly in mesh.polygons:
        corners=list(poly.loop_indices);uvs=[uv.data[l].uv.copy() for l in corners]
        a,b=uvs[1]-uvs[0],uvs[2]-uvs[0]
        if abs(a.x*b.y-a.y*b.x)>2e-9:continue
        points=[mesh.vertices[mesh.loops[li].vertex_index].co.copy() for li in corners]
        side=points[1]-points[0];up=points[2]-points[0];face=side.cross(up)
        if face.length<1e-14:continue
        ux=side.normalized();uy=face.normalized().cross(ux)
        base=Vector((uvs[0].x%1,uvs[0].y%1))
        # Clamp subpixel islands to at least 1/100 texel to survive UV quantization.
        uvscale=max(1/.84,math.sqrt(4e-8/face.length))
        for li,p in zip(corners,points):
            delta=p-points[0]
            uv.data[li].uv=(base.x+delta.dot(ux)*uvscale,base.y+delta.dot(uy)*uvscale)
    assets.append(bpyroot)
bpy.ops.object.select_all(action='DESELECT')
for ob in assets:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'D189-Inner-Door.glb'),export_format='GLB',use_selection=True,
    export_texcoords=True,export_normals=True,export_tangents=True,export_animations=False,export_yup=True,export_extras=False)
print('AUTHORED',[(k,len(v)) for k,v in meshgroups.items()])
# Blender can encode an undefined in-plane derivative on sparse bevel caps.
import json
sys.path.insert(0,str(HERE))
from tangent_frame import certify
qc=certify(OUT/'D189-Inner-Door.glb')
assert all(p['badBasisVerticesAfter']==0 for p in qc),qc
(OUT/'mesh-basis-check.json').write_text(json.dumps(qc,indent=2)+'\n')
