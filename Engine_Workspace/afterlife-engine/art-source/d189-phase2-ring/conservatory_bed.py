"""Dressed-slate wall, three-dimensional planting beds and botanical surfaces (metres)."""
import math
import random

import numpy as np
from mathutils import Vector

from botanical_specimens import V

# Eight laminae, each with a second tile for its underside. A whole atlas maps
# species identity and growth tissue independently of planting hole or orientation.
SPECIES = ('palm','nest','feather','prayer','arrow','satin','hoya','antler')
LEAF_COLOURS = (
    ((70,110,63),(103,131,83)), ((105,141,61),(121,149,84)),
    ((77,118,61),(120,146,87)), ((72,104,68),(109,64,77)),
    ((61,105,81),(111,145,109)), ((62,106,84),(117,134,98)),
    ((105,143,98),(125,147,114)), ((124,150,124),(153,162,137)),
)


def atlas_uv(kind, lower, u, v):
    cell = SPECIES.index(kind)
    return ((cell%4+.027+.946*u)/4, ((cell//4)*2+int(lower)+.027+.946*v)/4)


def noise(n, cols, rows, seed):
    rng = np.random.default_rng(seed)
    grid = rng.normal(0,.55,(rows,cols)).astype(np.float32)
    x,y = np.arange(n)*cols/n,np.arange(n)*rows/n
    ix,iy = x.astype(int),y.astype(int)
    fx,fy = x-ix,y-iy
    fx,fy = fx**2*(3-2*fx),fy**2*(3-2*fy)
    a = grid[iy[:,None],ix]*(1-fx)+grid[iy[:,None],(ix+1)%cols]*fx
    b = grid[((iy+1)%rows)[:,None],ix]*(1-fx)+grid[((iy+1)%rows)[:,None],(ix+1)%cols]*fx
    return a*(1-fy[:,None])+b*fy[:,None]


def palette(shape, color):
    return shape[:,:,None]*np.array(color, dtype=np.float32)


def conservatory_finishes(writer):
    def finish(name,rgb,rough,height,width,length,indirect):
        for channel,field in (('albedo',rgb),('roughness',rough),('height',height),('indirect',indirect)):
            if not np.isfinite(field).all():
                raise ValueError(f'{name}: {channel} contains a non-finite value')
        return writer(name,rgb,rough,height,width,length,indirect)

    n=512
    y,x=np.mgrid[0:n,0:n].astype(np.float32)/(n-1)
    x=np.clip((x-.027)/.946,0,1)
    v=np.clip((y-.027)/.946,0,1)
    u=2*x-1
    a=abs(u)
    rgb=np.zeros((n*4,n*4,3),np.float32)
    rough=np.empty(rgb.shape[:2],np.float32)
    height=np.empty_like(rough)
    indirect=np.empty_like(rgb)
    for idx, species in enumerate(SPECIES):
        rng=np.random.default_rng(990+idx)
        wax=.08*noise(n,4,7,884+idx)+.032*noise(n,34,48,902+idx)
        pores=rng.normal(0,1,(n,n))
        center=np.exp(-(a/(.032-.020*v+.002))**1.5)*(1-.48*v)
        # Curving, tapering secondary veins lead *toward* the tip as they
        # travel from the central rib, rather than stripes across the lamina.
        flow=v*(10 if species in ('prayer','arrow') else 18)-3.4*a**.76+(.13*u+.13*np.sin(v*14))
        distance=abs((flow+.5)%1-.5)
        ribs=np.exp(-(distance/(.038+.016*(1-a)))**2)*(1-.86*a)
        net=np.exp(-((abs((flow*3.2+u*2.8+.5)%1-.5))/.045)**2)*(.18+.52*a)
        tone=.95+.07*v-.10*a**2+wax+.018*pores
        midcolor=(26,25,8)
        if species=='nest':
            midcolor=(-84,-76,-45)
        elif species=='prayer':
            tone-=.43*np.exp(-(distance/.27)**2)*np.maximum(0,np.sin(math.pi*a))**.6
        elif species=='arrow':
            ribs=np.clip(ribs*1.85,0,1); midcolor=(46,48,26)
        elif species=='palm':
            ribs=(.5+.5*np.cos(a*math.pi*6))**10*.65
        elif species=='satin':
            stain=np.clip((noise(n,24,38,489)+.48*noise(n,7,8,591)-.25)*1.5,0,1)
            tone+=.55*stain*(.25+.75*a)
        elif species=='hoya':
            ribs*=.15; midcolor=(10,13,5)
        elif species=='antler':
            ribs*=.18; tone+=.038*pores; midcolor=(11,12,6)
        margin=(a**10)*np.maximum(0,np.sin(np.pi*v))**.7
        for underside in (0,1):
            row=(idx//4)*2+underside;col=idx%4
            patch=np.s_[row*n:(row+1)*n,col*n:(col+1)*n]
            val=palette(tone,LEAF_COLOURS[idx][underside])+palette(center,midcolor)+palette(ribs,(18,21,8))+palette(net,(6,7,2))+palette(margin,(7,5,-3))
            rgb[patch]=val
            # Glossy waxy upper cuticle vs satin matte underside (eliminates flat plastic look)
            rough[patch]=np.clip((.54 if species=='antler' else .29)+underside*.18+.05*a+wax*.45-.095*center-.045*ribs,.18,.78)
            height[patch]=(.00085*center+.00034*ribs+.000075*net+.000018*pores)*(1+underside*.45)
            indirect[patch]=val*(.48+.28*v-.14*a)[:,:,None]
    leaf=finish('orangery living blades',rgb,rough,height,1.24,1.62,indirect)
    leaf.use_backface_culling=False
    leaf_bs=leaf.node_tree.nodes.get('Principled BSDF')
    leaf_bs.inputs['Coat Weight'].default_value=.24
    leaf_bs.inputs['Coat Roughness'].default_value=.22
    result={'conservatory_leaf':leaf}

    n=1024
    y,x=np.mgrid[0:n,0:n]/n
    broad=noise(n,6,7,597)
    medium=noise(n,44,54,598)
    small=noise(n,148,168,599)
    grain=np.random.default_rng(741).normal(0,1,(n,n))
    clump=broad*.43+medium*.36+small*.28
    # Dark damp humus, decomposing bark chips, fine volcanic grit and wet contact pockets.
    bark=np.clip((noise(n,128,86,229)+.38*medium-.28)*1.2,0,1)
    sand=np.clip((grain-1.15)*.85,0,1)
    wet=np.clip(-medium*.68-broad*.46,0,.78)
    soil=palette(.96+.26*clump-.18*wet,(62,48,36))+palette(bark,(24,17,10))+palette(sand,(28,25,20))
    result['humus']=finish('loam bark and mineral',soil,np.clip(.88-.32*wet+.04*small,.42,.95),
                           .0068*clump+.0026*bark+.00095*sand,.46,.46,soil*.48)
    foliation=noise(n,6,34,122)+.43*noise(n,14,88,123)+.21*noise(n,44,196,124)
    lamina=np.clip((foliation-.24)*1.65,0,1)
    crystal=np.clip((grain-1.35)*.70,0,1)
    stone=palette(1+.11*broad+.075*medium+.048*small,(82,78,72))+palette(lamina,(18,18,16))+palette(crystal,(16,17,16))
    result['dressed_slate']=finish('cleft taupe greywacke',stone,np.clip(.56+.07*medium-.12*crystal,.34,.78),
                            .0052*broad+.0028*medium+.0024*lamina+.00024*small,.71,.62,stone*.44)
    rind=palette(.94+.10*broad+.14*medium+.10*small,(92,62,40))+palette(bark,(22,14,7))
    result['root_bark']=finish('orchid bark chips',rind,.78-.055*medium,
                              .0036*noise(n,24,84,154)+.0010*small,.38,.26,rind*.52)
    n=256
    yy,xx=np.mgrid[0:n,0:n]/n
    fibers=noise(n,49,4,1229)+.24*noise(n,84,11,152)
    collars=(.5+.5*np.cos(math.tau*(yy*9+.09*np.sin(xx*math.tau))))**13
    stems=palette(.90+.12*fibers-.07*collars+.14*yy,(91,111,65))
    result['reed_cortex']=finish('living petiole and fibre',stems,.51+.056*collars-.021*fibers,
                                  .00023*fibers+.00073*collars,.071,.63,stems*.59)
    core_grain=.18*noise(n,61,7,283)+.08*noise(n,14,3,284)
    exposed=palette(1+core_grain,(147,111,80))
    result['cork_core']=finish('weathered cambium and aerial root',exposed,.72+.11*core_grain,
                                .0018*core_grain,.22,.33,exposed*.56)
    return result


class Batch:
    def __init__(self):
        self.vertices=[]; self.faces=[]; self.uv=[]

    def face(self, pts, coords, reverse=False):
        k=len(self.vertices)
        self.vertices.extend(pts);self.uv.extend(coords)
        ids=tuple(range(k,k+len(pts)))
        self.faces.append(ids[::-1] if reverse else ids)

    def emit(self,name,material,collection,names,surface,smooth=False):
        return surface(name,self.vertices,self.faces,self.uv,material,collection,names,smooth)


def slate_wall(name,center,width,height,normal,tangent,mats,collection,names,surface):
    """Individually bedded ashlar with mortar shadows, chipped arrises and coarse cleft faces."""
    c=Vector(center); front=Vector(normal); side=Vector(tangent); up=V(0,0,1)
    yaw=side.cross(up).dot(front)<0
    # Front bay has a structural exterior wall 147 mm behind its old rock
    # centre. The other pockets are deeper. Put the blocks behind the foliage.
    c-=front*(.120 if name.startswith('F_') else .072)
    def point(u,z,d):
        return c+side*u+up*z+front*d
    stones,joints=Batch(),Batch()
    def quad(batch,arr,uv,flip=False):
        batch.face([point(*p) for p in arr],uv,yaw!=flip)
    quad(joints,[(-width/2,0,-.012),(width/2,0,-.012),(width/2,height,-.012),(-width/2,height,-.012)],
         [(0,0),(width,0),(width,height),(0,height)])
    rng=random.Random('bond '+name)
    courses=round(height/.26)
    bottom=0.
    for row in range(courses):
        top=height if row==courses-1 else (row+1)*height/courses+rng.uniform(-.049,.049)
        a=-width*.5
        while a<width*.5-.0005:
            span=rng.uniform(.43,.86) if a>-width*.499 or row%2==0 else rng.uniform(.21,.35)
            b=min(width*.5,a+span)
            if width*.5-b<.17:b=width*.5
            left,right,low,high=a+.005,b-.005,bottom+.004,top-.004
            span=right-left;level=rng.uniform(.001,.012)
            # Closed shoulder bevel casts a narrow dark lip around every block.
            rim=[(left,low+.008),(left+.011,low),(right-.012,low),(right,low+.008),
                 (right,high-.009),(right-.009,high),(left+.014,high),(left,high-.008)]
            center_u=(left+right)*.5; center_z=(low+high)*.5
            outer=[(u,z,-.009) for u,z in rim]
            land=[(u,z,level) for u,z in rim]
            inner=[(u+(.004 if u<center_u else -.004),z+(.004 if z<center_z else -.004),
                    level+rng.uniform(.003,.010)) for u,z in rim]
            phase=rng.random()*2;phase2=rng.random()*2
            def coords(poly):return [(u/.71+phase,z/.62+phase2) for u,z,d in poly]
            for k in range(8):
                j=(k+1)%8
                for s0,s1 in ((outer,land),(land,inner)):
                    poly=[s0[k],s0[j],s1[j],s1[k]]
                    quad(stones,poly,[(0,0),(.51,0),(.51,.019),(0,.019)])
            face_center=(center_u+.035*span,center_z,level+rng.uniform(.011,.020))
            for k in range(8):
                tri=[inner[k],inner[(k+1)%8],face_center]
                quad(stones,tri,coords(tri))
            a=b
        bottom=top
    # Slate-finished reveal inside the rear case where its brass jamb is shallow.
    depth=.305 if name.startswith('R_') else (.233 if name.startswith('F_') else .30)
    for u,flip in ((-width/2,True),(width/2,False)):
        quad(stones,[(u,0,0),(u,0,depth),(u,height,depth),(u,height,0)],
             [(0,0),(depth/.71,0),(depth/.71,height/.62),(0,height/.62)],flip)
    quad(stones,[(-width/2,height,0),(width/2,height,0),(width/2,height,depth),(-width/2,height,depth)],
         [(0,0),(width/.71,0),(width/.71,depth/.62),(0,depth/.62)])
    joints.emit(name+'_BED_JOINT',mats['gun'],collection,names,surface)
    return stones.emit(name+'_ROCK',mats['dressed_slate'],collection,names,surface)


def bed_dimensions(name,lo,hi):
    if name.startswith('F_'): return 3.326,3.549,1.074
    if name.startswith('R_'): return 47.612,47.982,1.084
    return 17.638,17.962,1.063 if hi-lo>1.60 else .423


def soil_height(u,depth,front,back,datum,phase):
    f=(depth-front)/(back-front)
    return datum+.041*f+.009*math.sin(8.1*u+2.5*f+phase)+.005*math.sin(16*u-6*f+phase)


def planted_bed(name,lo,hi,cross,turn,mats,collection,names,surface):
    """The front glass reveals an actual dark earth section above the original bench."""
    front,back,datum=bed_dimensions(name,lo,hi)
    rng=random.Random(name+' substrate')
    phase=rng.uniform(0,math.tau)
    sign=math.copysign(1.,cross)
    def p(u,d,z):return (u,sign*d,z) if turn else (sign*d,u,z)
    rev=(sign if turn else -sign)<0
    def level(u,d):return soil_height(u,d,front,back,datum,phase)
    a,b=lo+.042,hi-.042
    sections=max(16,math.ceil((b-a)/.050))
    soil,organic,mineral,liner=Batch(),Batch(),Batch(),Batch()
    def quad(batch,verts,uv,flip=False):
        batch.face([p(*v) for v in verts],uv,rev!=flip)
    for j in range(sections):
        ua=a+(b-a)*j/sections;ub=a+(b-a)*(j+1)/sections
        for k in range(5):
            da=front+(back-front)*k/5;db=front+(back-front)*(k+1)/5
            top=[(ua,da,level(ua,da)),(ub,da,level(ub,da)),(ub,db,level(ub,db)),(ua,db,level(ua,db))]
            quad(soil,top,[(u/.46,d/.46) for u,d,z in top])
        loz=datum-.085
        face=[(ua,front,loz),(ub,front,loz),(ub,front,level(ub,front)),(ua,front,level(ua,front))]
        quad(soil,face,[(u/.46,z/.46) for u,d,z in face])
    # A shallow steel tray carries the bed. The folded top sits below the exposed
    # soil face so the whole window never reads as a pot filled up to its lip.
    lower=.321 if not turn else (.806 if name.startswith('R_') else .961)
    edge=datum-.071
    front_panel=[(a,front-.004,lower),(b,front-.004,lower),(b,front-.004,edge),(a,front-.004,edge)]
    quad(liner,front_panel,[(0,0),((b-a)*2,0),((b-a)*2,1),(0,1)])
    top_lip=[(a,front-.008,edge),(b,front-.008,edge),(b,front+.008,edge+.003),(a,front+.008,edge+.003)]
    quad(liner,top_lip,[(0,0),((b-a)*2,0),((b-a)*2,.03),(0,.03)])
    for k in range(round((b-a)*(back-front)*210)):
        u=rng.uniform(a+.016,b-.016);d=rng.uniform(front+.012,back-.012)
        is_bark=k%5!=0
        radius=rng.uniform(.007,.019) if is_bark else rng.uniform(.003,.009)
        long=radius*rng.uniform(1.0,1.85)
        h=radius*rng.uniform(.32,.67)
        z=level(u,d)+.001
        ang=rng.random()*math.tau
        poly=[]
        for i in range(6):
            t=i*math.tau/6
            x0=long*math.cos(t)*rng.uniform(.78,1.15);y0=radius*.62*math.sin(t)
            poly.append((u+x0*math.cos(ang)-y0*math.sin(ang),d+x0*math.sin(ang)+y0*math.cos(ang),z+.001*math.sin(t)))
        peak=(u+.12*radius,d-.075*radius,z+h)
        batch=organic if is_bark else mineral
        for i in range(6):
            pts=[poly[i],poly[(i+1)%6],peak]
            quad(batch,pts,[(ux/.13,dx/.13) for ux,dx,zx in pts])
    soil.emit(name+'_HUMUS_SECTION',mats['humus'],collection,names,surface)
    organic.emit(name+'_BARK_MULCH',mats['root_bark'],collection,names,surface)
    mineral.emit(name+'_GRIT',mats['dressed_slate'],collection,names,surface)
    liner.emit(name+'_TRAY_LINER',mats['gun'],collection,names,surface)
    return level


def epiphyte_mount(name,along,depth,back,z,turn,sign,mats,collection,names,surface):
    """A split, forked cork limb with lifted plates, exposed wood and clinging rootlets."""
    rng=random.Random(name+' fissured cork')
    bark,wood,roots=Batch(),Batch(),Batch()
    flip=(sign if turn else -sign)<0
    hand=rng.choice((-1,1))
    def world(p):
        u,d,h=p
        return (along+u,sign*(depth+d),z+h) if turn else (sign*(depth+d),along+u,z+h)

    def swept(batch,path,radius,n,sides,corrugation,fracture=False):
        # The taper and the split rim both follow the fibre axis of the limb.
        phase=rng.random()*math.tau
        rim=[rng.uniform(-.018,.019) if fracture else 0 for _ in range(sides)]
        courses=[]
        for j in range(n+1):
            t=j/n
            direction=(path(min(1,t+.001))-path(max(0,t-.001))).normalized()
            a=direction.cross(V(0,1,0)).normalized()
            b=direction.cross(a)
            slab=[]
            for k in range(sides):
                th=math.tau*k/sides
                band=th+phase+.26*math.sin(4*t+phase)+.25*t
                ridge=1+corrugation*(.68*math.sin(7*band)+.36*math.sin(11*band+4*t))
                point=path(t)+(a*math.cos(th)+b*math.sin(th))*radius(t)*ridge
                point+=direction*rim[k]*t**9
                slab.append(world(point))
            courses.append(slab)
        for j in range(n):
            for k in range(sides):
                i=(k+1)%sides
                uv=[(k/sides,j/n),((k+1)/sides,j/n),((k+1)/sides,(j+1)/n),(k/sides,(j+1)/n)]
                batch.face([courses[j][k],courses[j][i],courses[j+1][i],courses[j+1][k]],uv,flip)
        if fracture:
            cap=world(path(1)-direction*.007)
            for k in range(sides):
                i=(k+1)%sides
                wood.face([courses[-1][k],courses[-1][i],cap],[(k/sides,1),((k+1)/sides,1),(.52,.58)],flip)

    def trunk(t):
        return V(hand*(.22*(t-.54)+.017*math.sin(6*t)),
                 .056+.018*math.cos(6.0*t-.9),-.226+.462*t)
    def trunk_r(t):return (.047+.015*math.sin(math.pi*t))*(1-.40*t)
    swept(bark,trunk,trunk_r,23,30,.15,True)
    joint=trunk(.49)
    def stub(t):
        return joint+V(-hand*(.158*t+.018*math.sin(t*3.5)),.005*math.sin(t*3.1),.116*t+.016*math.sin(math.pi*t))
    swept(bark,stub,lambda t:.037*(1-.54*t),13,20,.14,True)
    # Rough sheets lift from the cambium, with gaps and torn ends casting
    # silhouette shadows. Each sheet overlaps only part of one side.
    for i in range(12):
        start=rng.uniform(.03,.76); stop=min(.98,start+rng.uniform(.13,.34))
        side=rng.uniform(-1.0,.98); wr=rng.uniform(.008,.016)
        left_pull=rng.uniform(.004,.012);right_pull=rng.uniform(.001,.008)
        rows=[]
        for k in range(6):
            a=k/5;t=start+(stop-start)*a
            c=trunk(t);r=trunk_r(t);sx=side*.78
            base=V(c.x+r*sx,c.y-r*math.sqrt(max(.05,1-sx*sx)),c.z)
            w=wr*(.40+.65*math.sin(math.pi*(.10+.83*a)))
            point=base+V(hand*.016*math.sin(math.pi*a),-.009*a,0)
            rows.append([world(point+V(-w,-left_pull*a,-.013 if k==5 else 0)),
                         world(point+V(-.002,-.007-.009*a,0)),
                         world(point+V(w,-right_pull*a,.008 if k==5 else 0))])
        for j in range(5):
            for k in range(2):
                bark.face([rows[j][k],rows[j][k+1],rows[j+1][k+1],rows[j+1][k]],
                          [(k*.5,j*.2),((k+1)*.5,j*.2),((k+1)*.5,(j+1)*.2),(k*.5,(j+1)*.2)],flip)
    # Thin pale roots run *on* the front side and disappear inside furrows.
    # Their bases share the true shoot origin. Forking and taper preclude a
    # regular spiral or tie-wire appearance.
    for i in range(8):
        target=(.11+i*.098)+rng.uniform(-.024,.024)
        sx=rng.uniform(-.72,.72)
        def root(t):
            q=.50+(target-.50)*t
            c=trunk(q);r=trunk_r(q)
            sa=sx*math.sin(math.pi*t*.73)
            p=V(c.x+r*sa+.005*math.sin(9*t+i)*t,
                c.y-r*math.sqrt(1-sa*sa)-.004*math.sin(math.pi*t)+.009*t**8,c.z)
            return V().lerp(p,min(1,t*6))
        swept(roots,root,lambda t:.0026*(1-.79*t),14,6,0)
        if i%2==0:
            node=root(.66);end=root(.91)+V(hand*.010,.002,-.013)
            def lateral(t):
                return node.lerp(end,t)+V(.003*math.sin(math.pi*t),-.002*math.sin(math.pi*t),0)
            swept(roots,lateral,lambda t:.0015*(1-.82*t),7,5,0)
    bark.emit(name+'_EPIPHYTE_CORK',mats['root_bark'],collection,names,surface)
    wood.emit(name+'_FRACTURED_WOOD',mats['cork_core'],collection,names,surface)
    roots.emit(name+'_AERIAL_ROOTS',mats['cork_core'],collection,names,surface,True)


def pot_dressing(name,x,d,z,mats,collection,names,surface):
    """Top-dress the freestanding original vessels within their four lip corners."""
    half_x,half_d=(.273,.201) if name.startswith('R_') else (.198,.266)
    soil,chips=Batch(),Batch()
    rng=random.Random(name+' mulch')
    phase=rng.uniform(0,math.tau)
    def h(u,v):
        return z+.012+.010*math.cos(u*11+phase)*math.cos(v*15)+.004*math.sin(u*36-v*17)
    for j in range(9):
        for i in range(11):
            ua,ub=x+half_x*(i/11*2-1),x+half_x*((i+1)/11*2-1)
            va,vb=d+half_d*(j/9*2-1),d+half_d*((j+1)/9*2-1)
            vs=[(u,v,h(u,v)) for u,v in ((ua,va),(ub,va),(ub,vb),(ua,vb))]
            soil.face(vs,[(u/.46,v/.46) for u,v,_ in vs])
    for k in range(47):
        u=x+rng.uniform(-half_x+.012,half_x-.012);v=d+rng.uniform(-half_d+.012,half_d-.012)
        rad=rng.uniform(.005,.013)
        base=h(u,v)-.001
        pts=[(u+rad*math.cos(i*math.tau/5)*1.3,v+rad*.61*math.sin(i*math.tau/5),base) for i in range(5)]
        for i in range(5):
            tri=[pts[i],pts[(i+1)%5],(u+.002,v,base+.46*rad)]
            chips.face(tri,[(a/.13,b/.13) for a,b,c in tri])
    soil.emit(name+'_MULCH_SURFACE',mats['humus'],collection,names,surface)
    chips.emit(name+'_PINE_BARK',mats['root_bark'],collection,names,surface)
