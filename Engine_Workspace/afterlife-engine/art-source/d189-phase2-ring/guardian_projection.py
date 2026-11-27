"""Original reclining cats in a glazed, walk-around optical recess.

Metres in the projection frame: paws project toward +X, +Z is up, -Y faces the room.
Each cat has closed surfaces and native node pivots for its pose.
"""
import math
from cat_sculpture import build_reclining_cat
from cat_vitrine import add_vitrine, vitrine_finishes

import numpy as np


def projection_finishes(material):
    shades = {
        'jade_shadow': ((.004, .019, .017), (.004, .057, .043), .80),
        'jade_mid':    ((.007, .051, .037), (.013, .25, .17), 1.00),
        'jade_light':  ((.008, .075, .047), (.024, .53, .32), 1.08),
        'jade_edge':   ((.012, .088, .067), (.11, .77, .54), 1.12),
        'rose_edge':   ((.060, .005, .021), (.51, .025, .114), 1.05),
        'rose_dark':   ((.023, .002, .012), (.20, .008, .047), .84),
    }
    mats = {key: material('VIP projection '+key, base, .65, 0., emission=emission, strength=power)
            for key, (base, emission, power) in shades.items()}
    mats['optical_felt'] = material('VIP black projection baffle', (.007, .009, .010), .96)
    mats['projector_glass'] = material('VIP smoked projector iris', (.018, .041, .040), .18, .63)
    import bpy
    def baked(name, rgb, roughness, metalness, weight):
        h,w=rgb.shape[:2]
        image=bpy.data.images.new(name,width=w,height=h,alpha=False)
        rgba=np.ones((h,w,4),dtype=np.float32)
        rgba[:,:,:3]=np.clip(rgb/255.,0,1)
        image.pixels.foreach_set(rgba.ravel())
        image.pack()
        m=material('VIP '+name,(.02,.03,.03),roughness,metalness)
        bs=m.node_tree.nodes.get('Principled BSDF')
        tex=m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=image
        m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=weight
        return m

    mats['cat_projection_skin']=material('VIP reclining cat optical skin',(.012,.18,.14),
                                         .65,0.,emission=(.01,.34,.26),strength=1.)
    mats['cat_projection_eye']=material('VIP reclining cat optical eyes',(.035,.38,.26),
                                        .42,0.,emission=(.06,.49,.32),strength=1.05)

    # Brown-black bookmatched stone with narrow mineral deposits, independently sampled pores
    # and a broad grazing wash. It can still be read through unlit gaps in the projection.
    y,x=np.mgrid[0:1024,0:1024].astype(np.float32)/1024.
    tau=math.tau
    wave=np.sin(tau*(x*2+y+.125*np.sin(tau*(y+x))+.06*np.sin(tau*(3*x-2*y))))
    finer=np.sin(tau*(7*x+4*y+.09*np.sin(tau*3*y)))
    deposits=np.exp(-(wave/.024)**2)*(.36+.16*finer)
    grit=np.random.default_rng(44697).normal(0.,.96,(1024,1024))
    variation=4.*wave+2.2*finer+1.9*np.sin(tau*(y-x))+grit
    stone=(np.array([42,35,32])+variation[...,None]*np.array([1.,.88,.81])
           +deposits[...,None]*np.array([30,20,11]))
    mats['smoked_umber']=baked('smoked umber schist',stone,.32,.36,.65)
    mats['black_bronze']=material('VIP oxided architectural bronze',(.058,.043,.032),.32,.68,
                                emission=(.018,.012,.008),strength=.65)
    mats['sill_wash']=material('VIP indirect projector sill wash',(.038,.117,.093),.48,.12,
                               emission=(.017,.094,.067),strength=.78)
    mats.update(vitrine_finishes(material))
    return mats


def guardian_pair(mesh, board, half, depth, ceiling):
    from suite_mesh import tube, vessel

    factor=min(1.29,(ceiling-.865)/1.84)
    axis_x=min(half*.45,2.55)
    platform=depth-1.12
    foot=.61
    width=axis_x+factor*1.49
    add_vitrine(mesh,board,width,depth,ceiling)
    # Full wall-depth reveal with stepped ceiling/side returns. The projector anchors
    # align to the room, while the scanline sculptures stand 1.04m forward of the rear.
    # Alternating solids all have real side returns. The centre is a smoked stone
    # pier; the oblique front fins occlude the sculptures during lateral movement.
    bay=2*(width+.28)/5
    for j in range(5):
        lo=-width-.28+bay*j
        setback=(.110,.183,.242,.183,.110)[j]
        board('STONE_BAY_'+str(j),lo+.023,depth-setback,.32,lo+bay-.023,depth-.061,
              ceiling-.10,'smoked_umber',bevel=.012)
        if j<4:
            edge=lo+bay
            board('RECESSED_JOINT_'+str(j),edge-.022,depth-.202,.342,edge+.022,depth-.12,
                  ceiling-.14,'black_bronze',bevel=.007)
    for sign in (-1,1):
        edge=sign*(width+.17)
        board('BAFFLE_JAMB_'+str(sign),edge-.079,depth-.93,.26,edge+.079,depth-.096,
              ceiling-.09,'smoked_umber',bevel=.024)
        board('JAMB_PIN_'+str(sign),edge-.009,depth-.941,.32,edge+.009,depth-.918,
              ceiling-.19,'copper',bevel=.003)
        # Out-of-plane divider like an architectural beam in front of a gallery window.
        a=sign*(axis_x+.30)
        rows=[]
        for z,offset in ((.31,-.085),(1.46,-.015),(ceiling-.128,.141)):
            u=a+sign*offset
            front=depth-1.87
            rows.append([(u-.047,front,z),(u+.044,front+.020,z),
                         (u+.046,front+.177,z),(u-.047,front+.18,z)])
        mesh('OBLIQUE_DIVIDERS','black_bronze').sweep(rows)
        tube(mesh('FIN_GLANCING_EDGE','copper'),
             [(r[0][0],r[0][1]-.003,r[0][2]) for r in rows],.0034,6)
        # Side pockets flank the Optical bench. Leaves have folded blades and a midrib.
        cx=sign*(width-.05)
        cy=depth-1.44
        vessel(mesh('NARROW_TROUGH','black_bronze'),cx,cy,[(.335,.28,.13),(.48,.30,.14)],.61)
        for i in range(19):
            phi=i*2.399963+sign*.27
            reach=.12+.23*((i*7)%13)/12
            rise=.16+.41*((i*5)%17)/16
            start=(cx+.06*math.cos(phi),cy+.03*math.sin(phi),.476)
            direction=(math.cos(phi),math.sin(phi))
            vertices=[]
            for step in range(8):
                t=step/7
                curve=rise*(1.8*t-1.01*t*t)
                wid=.025*math.sin(math.pi*t)**.74+.0007
                mid=(start[0]+direction[0]*reach*t,start[1]+direction[1]*reach*t,start[2]+curve)
                vertices.extend([(mid[0]-direction[1]*wid,mid[1]+direction[0]*wid,mid[2]),
                                 (mid[0],mid[1],mid[2]+wid*.38),
                                 (mid[0]+direction[1]*wid,mid[1]-direction[0]*wid,mid[2])])
            leaf=mesh('EDGE_PLANTING','fern')
            first=len(leaf.vertices)
            leaf.vertices.extend(vertices)
            for j in range(7):
                for k in range(2):
                    v=first+3*j+k
                    leaf.face((v,v+1,v+4,v+3),((0,j/7),(1,j/7),(1,(j+1)/7),(0,(j+1)/7)),False)
    board('RECESSED_CORNICE',-width-.24,depth-.45,ceiling-.12,
          width+.24,depth-.10,ceiling-.052,'black_bronze',bevel=.016)
    board('SHADOW_SILL',-width-.20,depth-1.76,.035,width+.20,depth-.24,.315,'ebony',bevel=.06)
    board('OPTICAL_BENCH',-width-.18,depth-1.736,.30,width+.18,depth-.28,.336,
          'projector_glass',bevel=.012)
    board('SILL_COPING',-width-.17,depth-1.744,.266,width+.17,depth-1.731,.284,'black_bronze')
    for s in (-1,1):
        suffix='L' if s<0 else 'R'
        toward_center=-s
        # Turn each guardian eight degrees toward the observer so the ears, paws and
        # cheek plane separate at standing eye height. Mirroring occurs before yaw.
        pitch=math.radians(8)
        def local(x,y,z):
            return (s*axis_x+toward_center*factor*(x*math.cos(pitch)+y*math.sin(pitch)),
                    platform+factor*(-x*math.sin(pitch)+y*math.cos(pitch)),foot+factor*z)
        vessel(mesh('OPTICAL_PORTS','ebony'),s*axis_x,platform,
               [(.336,.68,.31),(.356,.69,.32),(.410,.63,.285),(.438,.55,.255)],.64)
        vessel(mesh('IRIS_GLASS','projector_glass'),s*axis_x,platform,
               [(.438,.52,.238),(.445,.50,.225)],.72)
        for row,rad in enumerate((.44,.37,.29)):
            coords=[(s*axis_x+rad*math.cos(j*math.tau/60),platform+rad*.48*math.sin(j*math.tau/60),
                     .448+.001*row) for j in range(61)]
            tube(mesh('IRIS_ENGRAVING','jade_mid' if row==1 else 'copper'),coords,.0035,6)
        for j in range(4):
            a=(j+.5)*math.tau/4
            coords=[(s*axis_x+.63*math.cos(a+t*.36),platform+.31*math.sin(a+t*.36),.407)
                    for t in np.linspace(0,1,13)]
            tube(mesh('RING_DIFFUSERS','sill_wash'),coords,.009,8)
        board('BAY_BOUNCE_'+suffix,s*axis_x-1.14,depth-1.771,.237,
              s*axis_x+1.14,depth-1.759,.255,'sill_wash',bevel=.005)
        for j in range(9):
            a=(j+1)*math.pi/10
            x=s*axis_x+.62*math.cos(a)
            y=platform-.28*math.sin(a)
            tube(mesh('IRIS_DIODES','jade_light'),[(x-.012,y,.419),(x+.012,y,.419)],.0035,6)
        build_reclining_cat(mesh,local,suffix,factor,toward_center<0)
