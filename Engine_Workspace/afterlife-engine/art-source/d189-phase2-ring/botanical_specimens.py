"""Wall-garden specimens grown in local axes (along the case, towards glass, up)."""
import math
import random
from mathutils import Vector
from botanical_material import patch_uv

def V(x=0., y=0., z=0.):
    return Vector((x,y,z))

UP = V(0,0,1)
FRONT = V(0,1,0)
GOLDEN = math.pi * (3-math.sqrt(5))
def flat(a):
    return V(math.cos(a), math.sin(a), 0)
def arch(base, dx, lift, curl=0.):
    return lambda t: base + dx*t + UP*(lift*t + curl*math.sin(math.pi*t))
def bell(t):
    return max(0.,math.sin(math.pi*t))

class Specimen:
    def __init__(self, name):
        self.verts, self.faces, self.uv = [], [], []
        self.random = random.Random(name)

    def grid(self, rows, tile, reverse=False, lower=False):
        start = len(self.verts)
        cols = len(rows[0])
        for j,row in enumerate(rows):
            for i,p in enumerate(row):
                self.verts.append(p)
                self.uv.append(patch_uv(tile, lower, i/(cols-1), j/(len(rows)-1)))
                if i and j:
                    q=start+j*cols+i
                    face=(q-cols-1,q-cols,q,q-1)
                    self.faces.append(face[::-1] if reverse else face)

    def stem(self, path, radius, tip=.55, rings=12, sides=8, woody=False):
        rows = []
        for j in range(rings+1):
            t=j/rings
            tangent=(path(min(1,t+.001))-path(max(0,t-.001))).normalized()
            guide=FRONT if abs(tangent.y)<.94 else UP
            a=tangent.cross(guide).normalized()
            b=tangent.cross(a)
            r=radius*(1-t+t*tip)
            if woody:
                r*=1+.11*(.5+.5*math.cos(t*math.pi*15))**8
            rows.append([path(t)+(a*math.cos(i*math.tau/sides)+b*math.sin(i*math.tau/sides))*r
                         for i in range(sides+1)])
        self.grid(rows,'stem',lower=woody)

    def blade(self, path, width, across, tile, profile, *, rows=17, columns=8,
              pleat=.10, ripple=.035, phase=0., taper=1., edge_kind='', thick=True):
        faces, offsets = [], []
        for j in range(rows+1):
            t=j/rows
            side=across(t) if callable(across) else across
            tangent=(path(min(t+.001,1))-path(max(t-.001,0))).normalized()
            side=(side-tangent*side.dot(tangent)).normalized()
            normal=side.cross(tangent).normalized()
            # Choose the forward/upward surface once, keeping orientation continuous
            # even as the tip rolls underneath the blade.
            if j==0:
                forward=normal.dot(V(0,.82,.57))>=0
            if not forward:
                normal=-normal
            w=max(width*.005,profile(t)*width)
            row=[]
            for i in range(columns+1):
                u=(i/columns)*2-1
                rim=abs(u)
                fold=.10*(1-rim)**6-.055*rim*rim+pleat*math.cos(math.pi*u)*.54
                fold+=ripple*rim**3*math.sin(29*t+phase+u)+.15*u*math.sin(4*t+phase)
                dp=0.
                if edge_kind=='heart':
                    dp=-.65*width*rim**1.75*math.exp(-((t-.14)/.14)**2)
                elif edge_kind=='fan':
                    fold+=.095*math.cos(2*math.pi*u)
                    dp=-width*(.60+.45*math.cos(u*math.pi*2+.4))*t**10
                elif edge_kind=='ruffle':
                    fold+=.12*rim**3*math.sin(40*t+phase+u*.6)
                elif edge_kind=='serrated':
                    w2=w*(1.-.16*rim**3*(.5+.5*math.cos(52*t+u))**3)
                    row.append(path(t)+side*(w2*u)+normal*(w*fold))
                    continue
                row.append(path(t)+side*(w*u)+normal*(w*fold)+tangent*dp)
            faces.append(row)
            offsets.append(normal*max(.00035,width*.009)*taper)
        self.grid(faces,tile,reverse=not forward)
        if thick:
            backs=[[p-off for p in row] for row,off in zip(faces,offsets)]
            self.grid(backs,tile,reverse=forward,lower=True)
            # Separate rims keep front and back UV islands from stretching across
            # unrelated cells of the atlas at glancing angles.
            for i in (0,-1):
                self.grid([[r[i],b[i]] for r,b in zip(faces,backs)],tile,
                          reverse=(i==0)==forward,lower=True)
            for j in (0,-1):
                self.grid([faces[j],backs[j]],tile,reverse=(j==-1)==forward,lower=True)


def palm(s):
    r=s.random
    for i,(base,h) in enumerate(((V(-.17,-.025),.89),(V(.16,.03),.58))):
        drift=V(r.uniform(-.075,.07),r.uniform(-.045,.045))
        trunk=arch(base,drift,h)
        s.stem(trunk,.017,tip=.67,rings=33,sides=12,woody=True)
        for k in range(5):
            a=k*GOLDEN+i+r.uniform(-.19,.19)
            d=flat(a)
            root=trunk(.77+.046*k)
            arm=arch(root,d*(.27+.05*r.random()),.13+.025*k,.045)
            s.stem(arm,.0068,.60)
            base_fan=arm(1)
            central=(d*.78+UP*(.63+.05*k)).normalized()
            width_axis=V(-d.y,d.x,.28*math.sin(k)).normalized()
            count=r.randrange(6,9)
            spread=r.uniform(.88,1.14)
            size=r.uniform(.25,.36)
            for j in range(count):
                a2=spread*((j+.5)/count*2-1)
                direction=(central*math.cos(a2)+width_axis*math.sin(a2)).normalized()
                axis=-central*math.sin(a2)+width_axis*math.cos(a2)
                reach=size*(1-.21*abs(a2/spread)**2)*r.uniform(.95,1.045)
                path=lambda t: base_fan+direction*reach*t + UP*(.033*bell(t)-.047*t*t)
                # The folded palm segments share a narrow base and open into a fan.
                pro=lambda t: .016+min(t*3.45,1.)*(1-.29*t**3)
                s.blade(path,spread*reach/count*.88,axis,'palm',pro,rows=13,columns=6,
                        phase=j*.51,edge_kind='fan')

def nest(s):
    r=s.random
    phase=r.random()*math.tau
    for i in range(18):
        a=i*GOLDEN+phase+r.uniform(-.13,.13)
        d=flat(a)
        stage=i/17
        base=d*(.012+.032*stage)
        reach=(.065+.37*stage)*r.uniform(.83,1.14)
        length=(.50+.26*stage)*r.uniform(.81,1.18)
        def path(t):
            return base+d*(reach*(.11*t+1.00*t*t)) + UP*(length*(t+.20*bell(t)-(.10+.39*stage)*t**3))
        side=V(-d.y,d.x,.26*math.sin(a))
        profile=lambda t: (.033+bell(t**.95)**.45)*(1-.22*t)
        s.blade(path,.038+stage*.035,side,'nest',profile,rows=25,columns=8,
                phase=a,edge_kind='ruffle')
    for i in range(2):
        a=i*2.1+phase
        path=lambda t: V(.015*math.sin(t*5+a),.02*math.cos(t*5+a),.46*t)
        s.stem(path,.006,tip=.29)

def feather(s):
    r=s.random
    for k in range(7):
        a=k*GOLDEN+r.uniform(-.38,.38)
        d=flat(a)
        side=V(-d.y,d.x,.19*math.sin(a))
        reach=r.uniform(.36,.67)
        h=r.uniform(.27,.56)
        def shaft(t): return d*(reach*t**1.52)+UP*(h*(1.75*t-1.02*t*t))
        s.stem(shaft,.006,.14,rings=18)
        for j in range(1,15):
            t=.06+.9*j/15
            span=reach*(.31*bell(t**.76)**.68+.015)
            for sign in (-1,1):
                root=shaft(t+sign*.007)
                advance=side*sign*span+d*(.025+.044*t)+UP*(.003-.052*t)
                path=arch(root,advance,0,.021*(1-t))
                wide=(d*.8+UP*.18)
                s.blade(path,.026*(.26+bell(t)**.7),wide,'feather',lambda l:.025+bell(l**.66)**.73,
                        rows=12,columns=4,edge_kind='serrated',thick=False,phase=a+j)
    # Tight young circinate fronds rise above the mature divided blades.
    for k in range(2):
        root=V(.035*k-.03,0)
        shaft=lambda t: root+V(.08*t,.017*k,.36*t)
        s.stem(shaft,.006,.76)
        def crozier(t):
            angle=math.pi+t*math.tau*1.24
            radius=.041*(1-.75*t)
            return shaft(1)+V(.041+radius*math.cos(angle),.005*t,-radius*math.sin(angle))
        s.stem(crozier,.0045,.66,rings=21)

def prayer(s):
    r=s.random
    phase=r.random()*math.tau
    for i in range(9):
        a=i*GOLDEN+phase
        d=flat(a)
        rise=r.uniform(.16,.41)
        start=d*r.uniform(.06,.23)+UP*rise
        petiole=arch(V(),d*start.dot(d),rise,.045)
        s.stem(petiole,.006,tip=.70)
        length=r.uniform(.23,.45)
        path=arch(start,d*length,r.uniform(.03,.17),.072)
        side=V(-d.y,d.x,.60*math.sin(i*1.6))
        s.blade(path,length*.27,side,'prayer',lambda t:.011+bell(t**.81)**.78,
                rows=19,columns=8,phase=a,edge_kind='heart',pleat=.12)

def antler(s):
    r=s.random
    root=V(0,.018,.04)
    # Overlapping sterile shields grip the mount. Their cupped shape also
    # obscures the attachment points of the bifurcating fertile fronds.
    for k,(offset,w,h) in enumerate(((-.075,.15,.22),(.07,.12,.18),(.006,.12,.25))):
        path=lambda t: root+V(offset*(.38+.70*t),-.027+.080*bell(t),h*t-.035)
        s.blade(path,w,V(1,.08,.08*math.sin(k)),'shield',
                lambda t:.045+bell(t**.73)**.58,rows=19,columns=10,
                phase=k*.9,edge_kind='ruffle')
    for k in range(5):
        side=(-1,1)[k%2]
        def branch(origin, dx, dz, width, level):
            length=math.hypot(dx,dz)
            path=lambda t: origin+V(dx*t,.055*bell(t)+.055*t,dz*t+.043*bell(t))
            across=V(dz/length,.14,-dx/length)
            profile=lambda t: .52+.47*bell(.43*t+.10) if level<2 else .06+.86*(1-t**2.1)
            s.blade(path,width,across,'antler',profile,rows=12,columns=6,phase=k+level)
            if level==2: return
            start=path(.96)
            for fork in (-1,1):
                turn=math.atan2(dz,dx)+fork*r.uniform(.32,.63)
                child=length*r.uniform(.66,.79)
                branch(start,math.cos(turn)*child,math.sin(turn)*child-.029,
                       width*.67, level+1)
        branch(root+V(side*.02,0,.03*k),side*(.075+.066*k),.23-.072*k,.044-.001*k,0)

def satin(s):
    r=s.random
    for k in range(3):
        sign=(-1,1,1)[k]
        h=(.88,.72,.43)[k]*r.uniform(.90,1.10)
        offset=(k-1)*.035
        def vine(t):
            return V(offset+sign*(.13*t+.115*math.sin(t*7+k)*t),.025+.12*t,h*(-t)+.06)
        s.stem(vine,.0045,.42,rings=22)
        for j in range(8):
            t=.06+j*.124
            side=(-1)**(j+k)
            pet=arch(vine(t),V(side*.06,.048,-.023),.015,.016)
            s.stem(pet,.0028,.56,rings=5,sides=6)
            scale=(1-.47*t)*r.uniform(.82,1.12)
            path=arch(pet(1),V(side*.13,.055,-.13)*scale,0,.025)
            axis=V(.92,.18,-side*.63)
            s.blade(path,.069*scale,axis,'satin',lambda x:.024+bell(x**.57)**.78,
                    rows=14,columns=6,edge_kind='heart',phase=k+j*.51)
            # Aerial root follows the shoot towards the wet back wall.
            s.stem(arch(vine(t),V(-side*.012,-.020,-.043)*scale,0),.0015,.14,rings=4,sides=5)

def epiphyte_mount(s, kind):
    # Bark is mortised into the rock behind the shield/vine root, leaving a
    # narrow visible lip. Cork ridges and the curling roots are real geometry.
    scale=.83 if kind=='antler' else .56
    start=V(-.10,-.12,-.13)*scale
    def wood(t):
        return start+V(.17*t+.021*math.sin(5*t),.09*bell(t),.34*t)*scale
    rows=[]
    for j in range(19):
        t=j/18
        center=wood(t)
        radius=(.040+.078*bell(.14+.70*t)**.9)*(1-.50*t)
        ring=[]
        for k in range(19):
            a=math.tau*k/18
            ridges=1+.12*math.sin(5*a+.72*t)+.064*math.cos(8*a-1.8*t)
            ring.append(center+V(radius*math.cos(a)*scale,
                                 radius*.53*math.sin(a)*scale, .011*math.sin(3*a+.5*t)*scale)*ridges)
        rows.append(ring)
    s.grid(rows,'stem',lower=True)
    for j in (0,-1):
        rim=rows[j]
        middle=sum(rim[:-1],V())/(len(rim)-1)
        s.grid([rim,[middle+(v-middle)*.016 for v in rim]],'stem',reverse=j==0,lower=True)
    for k in range(7):
        angle=k*GOLDEN
        clasp=lambda t: V(.014*math.cos(angle)+(.069+.032*math.sin(angle))*math.sin(2.6*t+angle)*t,
                          .02-.05*t-.063*t*t, .04+.12*t*math.cos(angle)-.032*t*t)*scale
        s.stem(clasp,.0036*scale,.30,rings=11,sides=6,woody=True)

GENERATORS={'palm':palm, 'nest':nest, 'antler':antler, 'satin':satin,
            'feather':feather, 'prayer':prayer}

# (species, root along the opening, spread across the opening, height as a
# fraction of the aperture, mounting height). Negative height would mirror
# leaf anatomy, so hanging specimens explicitly grow down from their anchor.
LAYOUTS={
    'W_PLANTER_0':[('palm',.34,.58,.81,0),('prayer',.72,.47,.27,0),('satin',.80,.30,.34,.94)],
    'W_PLANTER_1':[('antler',.76,.41,.34,.57),('nest',.31,.56,.47,0),('feather',.64,.36,.19,0)],
    'W_PLANTER_2':[('satin',.35,.54,.71,.86),('prayer',.73,.55,.36,0)],
    'W_PLANTER_3':[('nest',.72,.53,.68,0),('feather',.25,.44,.29,0),('antler',.24,.35,.26,.62)],
    'W_PLANTER_4':[('prayer',.29,.50,.52,0),('antler',.70,.55,.40,.54),('satin',.55,.25,.24,.70)],
    'E_PLANTER_0':[('feather',.31,.60,.54,0),('antler',.74,.45,.41,.52)],
    'E_PLANTER_1':[('prayer',.69,.55,.55,0),('satin',.22,.32,.47,.88),('nest',.24,.33,.21,0)],
    'E_PLANTER_2':[('antler',.36,.60,.39,.49),('nest',.76,.44,.35,0)],
    'E_PLANTER_3':[('palm',.75,.47,.76,0),('feather',.31,.57,.31,0),('prayer',.52,.21,.17,0)],
    'E_PLANTER_4':[('satin',.63,.63,.59,.85),('feather',.23,.43,.37,0),('prayer',.74,.34,.22,0)],
    'E_PLANTER_5':[('nest',.34,.62,.67,0),('antler',.78,.35,.25,.62),('feather',.78,.37,.17,0)],
    'F_PLANT_WEST':[('palm',.25,.35,.78,0),('prayer',.49,.27,.31,0),('satin',.60,.23,.51,.88),
                    ('antler',.84,.30,.42,.51),('feather',.83,.27,.20,0)],
    'F_PLANT_EAST':[('satin',.11,.19,.56,.94),('nest',.27,.36,.54,0),('antler',.54,.25,.30,.49),
                    ('prayer',.79,.39,.45,0),('feather',.62,.18,.19,0)],
    'R_PLANT_0':[('antler',.19,.30,.39,.51),('prayer',.21,.32,.32,0),('satin',.44,.23,.28,.87),
                 ('palm',.74,.43,.85,0),('feather',.86,.20,.21,0)],
    'R_PLANT_1':[('nest',.19,.31,.61,0),('feather',.39,.26,.25,0),('antler',.56,.32,.48,.46),
                 ('prayer',.81,.33,.38,0),('satin',.89,.18,.34,.93)],
}

def branch_skin(piece, path, base_radius, end_radius, phase, rings=23):
    """Swept, tapered cork with longitudinal fissures and a weathered end."""
    rows=[]
    for j in range(rings+1):
        t=j/rings
        direction=(path(min(1,t+.001))-path(max(0,t-.001))).normalized()
        a=direction.cross(FRONT if abs(direction.y)<.95 else UP).normalized()
        b=direction.cross(a)
        radius=base_radius*(1-t)**.8+end_radius*t
        ring=[]
        for k in range(15):
            angle=math.tau*k/14
            grain=angle+phase+.64*t+.085*math.sin(8*t)
            ridge=1+.18*math.cos(5*grain)+.08*math.sin(3*grain+2*t)+.035*math.sin(13*grain)
            ring.append(path(t)+(a*math.cos(angle)+b*math.sin(angle))*radius*ridge)
        rows.append(ring)
    piece.grid(rows,'stem',lower=True)
    center=path(1)
    piece.grid([rows[-1],[center+(v-center)*.012 for v in rows[-1]]],'shield',lower=True)

def mounted_branch(name,kind,center,depth,root_height,lo,hi,z,front,back,top,layout):
    """Place supporting deadwood in actual metres, independent of the leaf crown's fit."""
    wood=Specimen(name+' mount')
    rng=wood.random
    length=hi-lo
    ground=[lo+q*length for _,q,_,_,level in layout if level==0]
    # Select a visible line to the bed, through a space between terrestrial specimens.
    spread=min(.50,.21*length)
    starts=[max(lo+.10,min(hi-.10,center+s*spread)) for s in (-1,1)]
    start_x=max(starts,key=lambda x:min((abs(x-p) for p in ground),default=1))
    flank=1 if start_x>center else -1
    root=V(center,-min(back-.057,max(front+.082,depth-.026)),root_height)
    middle_depth=-(front+(back-front)*.47)
    if kind=='antler':
        foot=V(start_x,middle_depth,z+.012)
        bend=V(center+flank*spread*.76,middle_depth+.014,z+(root.z-z)*.46)
        def main(t):
            return (1-t)**2*foot+2*(1-t)*t*bend+t*t*root+V(.035*math.sin(math.pi*t*2)*math.sin(math.pi*t),0,0)
        branch_skin(wood,main,.047,.023,rng.random()*6,30)
        # A fork and an exposed broken sprig pass under and to the side of
        # the shield frond. Their attachment remains legible in frontal light.
        base=main(.59)
        reach=min(.26,spread*.77)
        elbow=base+V(-flank*reach*.30,-.016,.14)
        tip=base+V(-flank*reach,.020,.19)
        branch_skin(wood,lambda t:(1-t)**2*base+2*t*(1-t)*elbow+tip*t*t,.023,.007,1.2,15)
        toe=main(.09)
        for dx in (-.105,.093):
            end=V(min(hi-.07,max(lo+.07,foot.x+dx)),middle_depth+.035,z+.008)
            branch_skin(wood,lambda t:(1-t)*toe+t*end+V(0,.012*bell(t),-.018*bell(t)),
                        .0176,.0038,dx*11,12)
    else:
        # Short vines root into branchwood fixed along the upper rock face.
        free=min(max(hi-center-.07,center-lo-.07),min(.37,.22*length))
        side=1 if hi-center>center-lo else -1
        seat=root+V(side*free,-.022,-.21)
        def main(t):
            return (1-t)*seat+t*root+V(-side*.045*bell(t),.022*bell(t),.056*bell(t))
        branch_skin(wood,main,.033,.013,rng.random()*6,20)
        branch_skin(wood,lambda t:main(.42)+V(side*.13*t,.008*t,.081*t+.027*bell(t)),
                    .015,.004,2.15,12)
    # Strands start on the cork just below the crown, wrap around its near
    # face, and taper into the bark. The skirt reads against the darker wood.
    for k in range(10):
        angle=.45+k*.59
        offset=V(.049*math.cos(angle),.032+.014*math.sin(angle),.019*math.sin(angle))
        dist=(.19+.21*rng.random()) if kind=='antler' else (.25+.42*rng.random())
        def clasp(t):
            point=main(1-t*dist)
            return point+offset*(1-.60*t)+V(.014*math.sin(7*t+angle)*bell(t),
                                               .012*math.sin(4*t)*bell(t),0)
        wood.stem(clasp,.0046 if k%3==0 else .0032,.15,rings=12,sides=6)
    for v in wood.verts:
        v.x=max(lo+.052,min(hi-.052,v.x))
        v.y=max(-back,min(-front-.004,v.y))
        v.z=max(z+.002,min(top-.003,v.z))
    return wood

def planted_bay(name,lo,hi,cross,z,turn,mats,collection,names,surface):
    # Positive local depth points towards the visitor. Geometrically fit each
    # specimen before placement so a blade cannot be sheared flat at the glass.
    if not turn:
        front=17.632
        back=17.938
        top=2.315
    elif name.startswith('R_'):
        front=47.554
        back=47.966
        top=2.202
    else:
        front=3.144
        back=3.565
        top=2.557
    usable_height=top-z
    length=hi-lo
    sign=1 if cross>0 else -1
    facing=sign if not turn else -sign
    for i,(kind,spot,span,h,level) in enumerate(LAYOUTS[name]):
        source=Specimen(name+'_'+kind+'_'+str(i))
        if level:
            epiphyte_mount(source,kind)
        GENERATORS[kind](source)
        minx,miny,minz=(min(p[n] for p in source.verts) for n in range(3))
        maxx,maxy,maxz=(max(p[n] for p in source.verts) for n in range(3))
        center=lo+length*spot
        room_left=center-lo-.051
        room_right=hi-center-.051
        sx=min(span*length/(maxx-minx),room_left/max(.001,-minx),room_right/max(.001,maxx))
        sz=h*usable_height/(maxz-minz)
        sy=min((back-front-.032)/(maxy-miny),sx*.91)
        if level:
            depth_offset=back-.004
            base_height=z+level*usable_height
            # Both epiphytes have their crowns (local coordinate zero) mounted
            # against the rock, while their fronds grow towards the visitor.
            if kind=='antler':
                base_height=min(base_height,top-maxz*sz)
                base_height=max(base_height,z-minz*sz)
            else:
                base_height=min(base_height,top-maxz*sz)
        else:
            base_height=z-minz*sz+.002
            depth_offset=(back+front)*.5+(maxy+miny)*sy*.5
        if level:
            depth_offset=min(depth_offset,back+miny*sy)
            depth_offset=max(depth_offset,front+maxy*sy)
        vertices=[]
        for p in source.verts:
            along=center+p.x*sx
            d=sign*(depth_offset-p.y*sy)
            coords=(along,d,base_height+p.z*sz) if turn else (d,along,base_height+p.z*sz)
            vertices.append(coords)
        if level:
            wood=mounted_branch(name+'_'+kind,kind,center,depth_offset,base_height,
                                lo,hi,z,front,back,top,LAYOUTS[name])
            start=len(vertices)
            for point in wood.verts:
                d=-sign*point.y
                vertices.append((point.x,d,point.z) if turn else (d,point.x,point.z))
            source.faces.extend([tuple(start+v for v in face) for face in wood.faces])
            source.uv.extend(wood.uv)
        faces=source.faces if facing>0 else [face[::-1] for face in source.faces]
        surface(name+'_SPECIMEN_'+str(i)+'_'+kind.upper(),vertices,faces,source.uv,
                mats['herbarium'],collection,names,True)
