"""Deterministic planted compositions for the wall apertures and floor vessels."""
import math
import random
from gallery_specimen_forms import GallerySpecimen, ConservatorySpecimen, FORMS, ORANGERY_FORMS, CASE_FORMS, V, reed_palm_underplant
from botanical_specimens import UP, GOLDEN, arch, bell, flat
from conservatory_bed import bed_dimensions, conservatory_finishes, epiphyte_mount, planted_bed, pot_dressing
import numpy as np

def leaf_finishes(finish):
    n=512
    v,u=np.mgrid[0:n,0:n]/n
    mid=np.abs(u-.5)*2
    spine=np.exp(-mid*59)
    phase=(v*24-np.sqrt(mid+.002)*4.4+.25*np.sin(v*13)+.15*np.sin(u*21))%1
    ribs=np.exp(-np.minimum(phase,1-phase)**2/.0025)*(1-mid)*np.sin(math.pi*v)
    speck=np.random.default_rng(704).normal(0,.017,(n,n))
    gloss=.53-.11*spine-.047*ribs+.035*mid+speck
    height=.00028*ribs+.00053*spine+.00021*speck
    tone=.69+.21*(1-mid)+.09*np.sin(v*12+mid*2)+.18*ribs+speck
    fine=.035*np.sin((v*74-mid**.65*12)*math.tau)
    tip_light=np.clip(.63+.32*v+.14*mid+.14*ribs+fine,.49,1.25)
    result={}
    for name,col in [('jade',(38,93,62)),('fern',(68,111,57))]:
        rgb=tone[:,:,None]*np.asarray(col)+spine[:,:,None]*np.asarray((21,22,5))
        result[name]=finish(name+' live leaf',rgb,gloss,height,.18,.46,rgb*tip_light[:,:,None]*np.array((.63,1.05,.90)))
        result[name].use_backface_culling=False
    result.update(conservatory_finishes(finish))
    # Keep a restrained subsurface bounce term so real directional normals & waxy specular shine.
    leaf_shader=result['conservatory_leaf'].node_tree.nodes.get('Principled BSDF')
    leaf_shader.inputs['Emission Strength'].default_value=.42
    dry=(tone[:,:,None]*np.array((83,58,32))+ribs[:,:,None]*np.array((21,16,7))
         +mid[:,:,None]**3*np.array((16,11,4)))
    result['fallen_leaf']=finish('fallen leaf ochre cuticle',dry,.76+.12*mid+speck,height,.065,.16,dry*.32)
    result['fallen_leaf'].use_backface_culling=False
    return result

def planted_bay(name,lo,hi,cross,z,turn,mats,collection,names,surface):
    rng=random.Random(name)
    length=hi-lo
    front,back,_=bed_dimensions(name,lo,hi)
    contact=planted_bed(name,lo,hi,cross,turn,mats,collection,names,surface)
    # Set two unequal islands and leave a window onto the lit stone behind.
    if length>2.7:
        stops=[(.105,'fern',.91),(.20,'shield',1.18),(.285,'ribbon',.98),(.38,'ribbon',.64),
               (.68,'vine',.76),(.80,'fern',.92),(.85,'ribbon',1.16),(.94,'fern',.51)]
        rows=(.49,.79,.29,.73,.32,.55,.80,.27)
    else:
        stops=[(.20,'shield',1.15),(.42,'vine',.66),(.81,'fern',.91)]
        # Move the tallest species to the rear, leaving the other side of
        # its island available for a lower specimen and an exposed soil lip.
        heights={'palm':3,'arrow':2,'feather':1,'prayer':1,'nest':0}
        priority=sorted(range(3),key=lambda j:heights[species_at(name+'_'+str(j))])
        rows=[.52]*3
        rows[priority[0]],rows[priority[-1]]=.28,.79
    if rng.random()<.5:stops=[(1-f,k,h) for f,k,h in stops]
    crowns=[]
    for i,(fraction,kind,height) in enumerate(stops):
        along=lo+length*(fraction+rng.uniform(-.019,.019))
        # Plant at actual depth, leaving an uninterrupted front strip of exposed soil.
        depth=math.copysign(front+(back-front)*(rows[i]+rng.uniform(-.035,.035)),cross)
        x,d=(along,depth) if turn else (depth,along)
        height_scale=height*rng.uniform(.86,1.05)
        crowns.append((along,abs(depth)))
        plant(name+'_'+str(i),x,d,contact(along,abs(depth))-.007,turn,height_scale,kind,mats,
              collection,names,surface,(lo+.092,hi-.092))
    planted_understory(name,lo,hi,cross,turn,front,back,crowns,contact,mats,collection,names,surface)
    # Upper epiphytes grow from cork fixed to the masonry, clear of the lens.
    side_front=name.startswith('F_')
    ceiling=2.30 if side_front else (1.965 if turn else 2.09)
    across=math.copysign(back-.085,cross)
    fraction=.19 if rng.random()<.52 else .78
    root=lo+fraction*length
    x,d=(root,across) if turn else (across,root)
    epiphyte_mount(name,root,abs(across),back,ceiling,turn,math.copysign(1,cross),mats,collection,names,surface)
    plant(name+'_TRAIL',x,d,ceiling,turn,.76 if length<2.7 else 1.0,'trailer',mats,
          collection,names,surface,(lo+.092,hi-.092))


def planted_understory(name,lo,hi,cross,turn,front,back,crowns,contact,mats,collection,names,surface):
    """Low creeping shoots share islands and a soil surface with the larger crowns."""
    rng=random.Random(name+' understorey')
    live=ConservatorySpecimen(name+' seedlings','satin')
    dry=GallerySpecimen(name+' leaf fall')
    anchors=sorted(crowns)
    # In a long pocket, two island groups are separated by an open break.
    # In short pockets a few offset satellites link the three adult crowns.
    sign=math.copysign(1,cross)
    for i,(parent,depth) in enumerate(anchors):
        neighbour=anchors[i+1 if i<len(anchors)-1 else i-1][0]
        middle=parent+(neighbour-parent)*rng.uniform(.24,.42)
        middle=max(lo+.225,min(hi-.225,middle))
        depth=front+(back-front)*rng.uniform(.36,.68)
        live.species=rng.choice(('satin','hoya','prayer'))
        phase=rng.uniform(0,math.tau)
        for j in range(rng.randint(4,7)):
            shot=V(middle+rng.uniform(-.095,.095),depth+rng.uniform(-.027,.027))
            spread=rng.uniform(.055,.132)
            for k in range(rng.randint(4,7)):
                az=phase+(j*.86+k)*GOLDEN+rng.uniform(-.29,.33)
                axis=V(math.cos(az),.34*math.sin(az))
                side=V(-math.sin(az),.35*math.cos(az),rng.uniform(-.18,.29))
                size=spread*rng.uniform(.72,1.24)
                lift=size*rng.uniform(.41,.95)
                tip=shot+axis*(size*.21)+UP*(lift*.39)
                stalk=arch(shot,tip-shot,0,.006)
                live.stem(stalk,.0019,.52,rings=4,sides=5)
                blade=arch(tip,axis*size,lift*.37,.034)
                width=size*(.15 if live.species=='hoya' else .27)
                live.blade(blade,width,side,'seedling',lambda t:.011+bell(t**.81)**.71,
                           rows=9,columns=4,pleat=.18)
        for j in range(rng.randint(2,4)):
            root=V(middle+rng.uniform(-.12,.12),depth+rng.uniform(-.032,.032),.004)
            az=phase+j*GOLDEN; axis=V(math.cos(az),.42*math.sin(az))
            side=V(-math.sin(az),.52*math.cos(az),rng.uniform(-.36,.41))
            length=rng.uniform(.060,.144)
            dry.blade(arch(root,axis*length,.002,rng.uniform(.008,.018)),length*.20,
                      side,'satin',lambda t:.012+bell(t**.69)**.70,rows=11,columns=6,pleat=.55)
    # Fit the complete ground-cover geometry inside the tray, leaving its
    # front soil lip exposed. Foliage height follows the same humus relief.
    edge_front=front+.030; edge_back=back-.027
    all_points=[p for batch in (live,dry) for vertices,_,_ in batch.batches.values() for p in vertices]
    low=min(p.y for p in all_points); high=max(p.y for p in all_points)
    scale=min(1.,(edge_back-edge_front)/(high-low))
    shift=max(edge_front-low*scale,min(0.,edge_back-high*scale))
    reversed_winding=(sign if turn else -sign)<0
    def emit(mesh,group,tag,material):
        vertices,faces,uv=mesh.batches[group]
        coords=[]
        for p in vertices:
            depth=p.y*scale+shift; z=contact(p.x,depth)+p.z
            coords.append((p.x,sign*depth,z) if turn else (sign*depth,p.x,z))
        if reversed_winding:faces=[face[::-1] for face in faces]
        surface(name+tag,coords,faces,uv,mats[material],collection,names,True)
    emit(live,'leaf','_LOW_FRONDS_conservatory_leaf','conservatory_leaf')
    emit(live,'stalk','_LOW_FRONDS_reed_cortex','reed_cortex')
    emit(dry,'leaf','_FALLEN_LEAVES','fallen_leaf')


# The sequences follow the existing planting holes from one end of each recess
# to the other. The final species grows from the original upper-lip anchor.
BAY_FLORA = {
    'W_PLANTER_0': ('palm', 'prayer', 'nest', 'satin'),
    'W_PLANTER_1': ('nest', 'feather', 'arrow', 'antler'),
    'W_PLANTER_2': ('arrow', 'prayer', 'feather', 'hoya'),
    'W_PLANTER_3': ('prayer', 'nest', 'palm', 'antler'),
    'W_PLANTER_4': ('arrow', 'palm', 'prayer', 'satin'),
    'E_PLANTER_0': ('feather', 'nest', 'prayer', 'hoya'),
    'E_PLANTER_1': ('prayer', 'palm', 'feather', 'satin'),
    'E_PLANTER_2': ('nest', 'prayer', 'arrow', 'hoya'),
    'E_PLANTER_3': ('palm', 'feather', 'nest', 'antler'),
    'E_PLANTER_4': ('arrow', 'prayer', 'nest', 'satin'),
    'E_PLANTER_5': ('nest', 'feather', 'palm', 'hoya'),
    'F_PLANT_WEST': ('feather', 'palm', 'prayer', 'nest', 'prayer', 'nest', 'arrow', 'feather', 'satin'),
    'F_PLANT_EAST': ('nest', 'arrow', 'feather', 'prayer', 'nest', 'prayer', 'palm', 'nest', 'hoya'),
    'R_PLANT_0': ('prayer', 'palm', 'nest', 'feather', 'prayer', 'nest', 'arrow', 'feather', 'antler'),
    'R_PLANT_1': ('feather', 'arrow', 'prayer', 'feather', 'nest', 'palm', 'nest', 'prayer', 'satin'),
}
POT_FLORA = {
    'W_FLOOR_PALM': ('palm', 'arrow', 'feather'),
    'E_FLOOR_PALM': ('nest', 'palm', 'prayer'),
    'R_FLOOR_PALM': ('feather', 'arrow'),
    'W04_SILL': ('prayer', 'arrow', 'nest', 'prayer', 'feather'),
    'W01_SILL': ('palm', 'nest', 'prayer', 'feather'),
    'E01_SILL': ('nest', 'feather', 'arrow', 'prayer', 'feather'),
    'E04_SILL': ('arrow', 'prayer', 'palm', 'nest'),
}
REED_PALM_POTS={'W_FLOOR_PALM_0','E_FLOOR_PALM_0','E_FLOOR_PALM_2','R_FLOOR_PALM_1'}
SOURCE_FINISH = {'fern':'fern', 'ribbon':'fern', 'shield':'jade', 'vine':'jade', 'trailer':'jade'}


def species_at(name, kind=None):
    station, _, index = name.rpartition('_')
    if station in BAY_FLORA:
        return BAY_FLORA[station][-1 if index == 'TRAIL' else int(index)]
    if station in POT_FLORA:
        selection = POT_FLORA[station]
        return selection[int(index) % len(selection)]
    # The shared plant API can also be used with an arbitrary station name.
    return {'fern':'feather', 'ribbon':'nest', 'shield':'arrow',
            'vine':'prayer', 'trailer':'satin'}[kind]


def plant(name, x, d, z, turn, size, kind, mats, collection, names, surface, opening=None):
    species = species_at(name, kind)
    corridor = not any(name.startswith(code+'_') for code in ('W01','W04','E01','E04'))
    if corridor and not opening and '_FLOOR_PALM_' in name:
        pot_dressing(name,x,d,z,mats,collection,names,surface)
    specimen = ConservatorySpecimen(name,species) if corridor else GallerySpecimen(name)
    forms=(CASE_FORMS if opening else ORANGERY_FORMS) if corridor else FORMS
    forms[species](specimen)
    if corridor:
        specimen.mature_crown()
        if name in REED_PALM_POTS:
            reed_palm_underplant(specimen,name)
        if name.startswith('E_PLANTER_0_') and kind!='trailer':
            # Keep each root exactly on its soil contact. The grouped plants
            # grow asymmetrically out of that contact at different levels.
            lean,stretch,turning={'feather':(-.34,1.23,.20),'nest':(.13,.80,-.21),'prayer':(.44,1.10,.31)}[species]
            for vertices,_,_ in specimen.batches.values():
                for p in vertices:
                    t=max(0,p.z)
                    angle=turning*min(1,t*2.5)
                    px=p.x*math.cos(angle)-p.y*math.sin(angle)
                    py=p.x*math.sin(angle)+p.y*math.cos(angle)
                    p.x=px+lean*t**1.2
                    p.y=py
                    p.z+=t*(stretch-1)
    hanging = kind == 'trailer'
    sign = math.copysign(1., d if turn else x)
    facing = -sign
    origin_along = x if turn else d
    origin_depth = d if turn else x
    points = [p for vs, _, _ in specimen.batches.values() for p in vs]
    if hanging:
        # Seat the topmost surface flush against the original overhead anchor.
        top = max(p.z for p in points)
        for p in points:
            p.z -= top
    if opening:
        lo, hi = opening
        if turn and d < 0:
            front, back = 3.322, 3.524
        elif turn:
            front, back = 47.601, 47.973
        else:
            front, back = 17.632, 17.946
        # Positive local Y faces the glass. Upper-lip anchors can be only
        # 19 mm behind it: grow away from that lip into the depth of the bed.
        if hanging:
            for p in points:
                if species in ('satin', 'antler'):
                    p.y = -p.y
                else:
                    p.y -= min(.15, .68*abs(p.z))
        if not hanging:
            crown_limit=2.568 if turn and d<0 else (2.21 if turn else 2.326)
            size=min(size,(crown_limit-z)/max(.001,max(p.z for p in points)))
        span_along = min(size,
                         (origin_along-lo)/max(.001, -min(p.x for p in points)),
                         (hi-origin_along)/max(.001, max(p.x for p in points)))
        # The original front and rear pockets have shallow roots behind their
        # jambs. Let the canopy arch back into that space as it grows. Its
        # two sides can use different room behind and in front of the crown.
        if turn and not hanging:
            for p in points:
                p.y -= .14*(1-math.exp(-4*max(p.z, 0)))
        front_scale = min(size, max(.01, abs(origin_depth) - (front + .018)) / max(.001, max(p.y for p in points)))
        back_scale = min(size, max(.01, (back - .015) - abs(origin_depth)) / max(.001, -min(p.y for p in points)))
    elif corridor and '_FLOOR_PALM_' in name:
        # Corridor floor planters sit at |x|=14.62 or d=44.62, only 0.16 m from the inner
        # wall / relief faces (14.46 / 44.46). Note facing=-sign means p.y > 0 goes TOWARD
        # the inner wall and p.y < 0 goes out into the corridor! Lean upper fronds gently
        # toward the corridor and strictly clamp the wall-facing side <= 0.095 m (zero clipping).
        for p in points:
            p.y -= .095 * (1. - math.exp(-3.4 * max(p.z, 0.)))
        span_along = min(size * .82, .44 / max(.001, max(abs(p.x) for p in points)))
        wall_reach = max(.001, max(0., max(p.y for p in points)))
        corridor_reach = max(.001, max(0., -min(p.y for p in points)))
        front_scale = min(size * .42, .095 / wall_reach)
        back_scale = min(size * .86, .34 / corridor_reach)
    else:
        # Suite window sills have independent soil trays with >= 0.28 m wall clearance.
        span_along = size
        front_scale = min(size * .78, .22 / max(.001, max(0., max(p.y for p in points))))
        back_scale = min(size * .81, .26 / max(.001, max(0., -min(p.y for p in points))))
    def world(p):
        along = origin_along+span_along*p.x
        depth = origin_depth+facing*(front_scale if p.y>0 else back_scale)*p.y
        height = z+size*p.z
        return (along, depth, height) if turn else (depth, along, height)

    inward_hanging = opening and species in ('satin', 'antler')
    determinant = (facing if turn else -facing)*(-1 if inward_hanging else 1)
    for group, (verts, faces, uv) in specimen.batches.items():
        transformed = [world(p) for p in verts]
        if determinant < 0:
            faces = [face[::-1] for face in faces]
        if group == 'stalk' and not hanging:
            # Small root continuations penetrate the moist substrate below the crown.
            roots = GallerySpecimen(name)
            for local, radius in specimen.basal_stems:
                a = V(*world(local))
                b = V(a.x, a.y, z-(.027 if opening else .006))
                def underground(t):
                    return a.lerp(b, t)
                roots.stem(underground, min(.013, radius*size), tip=.57, rings=6, sides=6)
            extension, extra_faces, extra_uv = roots.batches['stalk']
            offset = len(transformed)
            faces = faces+[tuple(i+offset for i in face) for face in extra_faces]
            transformed.extend(extension)
            uv = uv+extra_uv
        material = SOURCE_FINISH[kind] if group == 'leaf' else 'leaf_dark'
        if corridor:
            material = 'conservatory_leaf' if group == 'leaf' else 'reed_cortex'
        surface(name+'_FRONDS_'+material, transformed, faces, uv, mats[material], collection, names, True)
