"""Private suite media installation. Depth is measured from the existing side wall."""
import math
from suite_plan import INNER
from suite_mesh import tube

MID=3.12
RADIUS=72
MAPPING={'lounge_case':.68,'media_ebony':.68,'media_cloth':.42,
         'table_stone':1.52,'media_slate':1.52,'media_enamel':.112,
         'media_paper':.089,'media_rubber':.072,'media_metal':.145,'salon_bronze':.235}


def metric_uv(obj, key, side, center, faces=None):
    """One physical tile size on broad surfaces, side cuts and bevels; no stretched caps."""
    if key not in MAPPING:
        return
    span=MAPPING[key]
    mesh=obj.data
    uv=mesh.uv_layers.active
    for p in mesh.polygons if faces is None else faces:
        nx,ny,nz=map(abs,p.normal)
        for i in p.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
            s=side*x-INNER-MID
            d=side*(center-y)
            if nz>=max(nx,ny): a,b=s,d
            elif ny>=nx: a,b=s,z
            else: a,b=d,z
            uv.data[i].uv=(a/span,b/span)


def cabinet_installation(mesh,board,half):
    def point(d,s,z): return (half-d,MID+s,z)
    def plank(label,left,right,bottom,top,back,front,finish,bevel=.0,solid=False):
        return board(label,half-front,MID+left,bottom,half-back,MID+right,top,finish,solid,bevel)
    def profile(label,finish,rectangles):
        """Miter continuous mineral/copper frames with actual reveals and cut slopes."""
        group=mesh(label,finish)
        rings=[]
        for left,right,bottom,top,depth in rectangles:
            rings.append([point(depth,left,bottom),point(depth,right,bottom),
                          point(depth,right,top),point(depth,left,top)])
        # Winding the exterior and interior surfaces from a closed cross section.
        for a,b in zip(rings,rings[1:]+rings[:1]):
            for j in range(4):
                n=(j+1)%4
                face=[a[j],b[j],b[n],a[n]]
                i=len(group.vertices);group.vertices.extend(face)
                group.face(tuple(i+k for k in range(4)),[(0,0),(0,1),(1,1),(1,0)],False)
    def lip(label,key,hmin,hmax,left,right,d,face=.008):
        plank(label,left,right,hmin,hmax,d,d+face,key,min(face*.28,.002))
    def wire(label,key,points,r,sides=8):
        tube(mesh(label,key),[point(*p) for p in points],r,sides)

    # Expanded architectural salon installation (4.28 m wide x 2.72 m high) so the bronze fan
    # and flanking two-way monitors command the wall from sofa eye-height without touching doorways/walls.
    core=plank('MEDIA_CABINET',-2.08,2.08,.018,.822,.022,.55,'media_ebony',.021,True)
    # Recess the bottom of the wall-mounted case behind the drawer fronts.
    coords=[v.co for v in core.data.vertices]
    ax=0 if max(c.x for c in coords)-min(c.x for c in coords)<1 else 1
    # The short axis spans the .528 m case depth; direction is towards the player.
    midpoint=(max(c[ax] for c in coords)+min(c[ax] for c in coords))*.5
    bay_side=-1 if core.name.startswith('P2R_VIP_W') else 1
    for c in coords:
        if c.z<.06 and bay_side*(c[ax]-midpoint)>0:
            c[ax]-=bay_side*.13
    core.data.update()
    for i in range(6):
        a=-2.075+i*.692; b=a+.684
        plank('MEDIA_DRAWER_'+str(i),a,b,.166,.802,.514,.560,'lounge_case',.009)
        if i in (1,3):
            plank('MEDIA_BRONZE_JOINT_'+str(i),b+.001,b+.006,.18,.783,.550,.562,'media_metal',.0009)
    # Thin top slab, full perimeter dark cut edge, lower undercut and upper chamfer.
    stone=mesh('MEDIA_COUNTER','table_stone')
    rows=[]
    for z,f,l,r,ch in ((.817,.566,-2.110,2.110,.020),(.826,.576,-2.120,2.120,.022),
                        (.853,.594,-2.132,2.132,.024),(.871,.594,-2.132,2.132,.024),
                        (.880,.585,-2.122,2.122,.022)):
        back=.014
        plan=[(back,l+ch),(back+ch,l),(f-ch,l),(f,l+ch),
              (f,r-ch),(f-ch,r),(back+ch,r),(back,r-ch)]
        rows.append([point(d,s,z) for d,s in plan])
    stone.sweep(rows)
    lip('MEDIA_FASCIA_CARRIER','media_metal',.795,.818,-2.080,2.080,.559,.014)
    lip('MEDIA_FASCIA_LENS','warm',.806,.813,-2.060,2.060,.574,.002)
    # One uninterrupted mineral field across the entire installation (4.28 m wide x 1.84 m tall).
    plank('SALON_MINERAL_FIELD',-2.140,2.140,.882,2.720,.008,.049,'media_slate',.008)
    bronze_fan(mesh,point,wire)
    for side in (-1,1):
        end='L' if side<0 else 'R'
        s=1.480*side
        def wing(label,l,r,b,t,d0,d1,key,radius=.0):
            return plank(label+'_'+end,s+l,s+r,b,t,d0,d1,key,radius)
        # Finely fluted ebony and three separated brass reveals frame the optical panel.
        s0,s1=sorted((1.775*side,2.135*side))
        plank('MEDIA_WING_LINING_'+end,s0,s1,.885,2.695,.015,.110,'media_ebony',.012)
        for k in range(12):
            x=s0+.018+k*(s1-s0-.036)/11
            wing('EBONY_FLUTE_'+str(k),x-s-.011,x-s+.011,.896,2.684,.106,.140,
                 'media_metal' if k in (1,10) else 'media_ebony',.006)
        profile('WING_GILT_EDGE','media_metal',[
            (s-.265,s+.265,.887,2.692,.039),(s-.265,s+.265,.887,2.692,.152),
            (s-.245,s+.245,.904,2.672,.159),(s-.238,s+.238,.910,2.665,.124),
            (s-.238,s+.238,.910,2.665,.039)])
        wing('REED_RECESS',-.238,.238,1.392,2.664,.020,.056,'media_jade_back',.007)
        wing('REED_REAR_PLY',-.228,.228,1.414,2.638,.075,.083,'media_smoke',.002)
        # Bevelled front smoked glass pane catches crisp edge highlights under raking light
        wing('REED_COVER',-.236,.236,1.400,2.658,.142,.152,'media_smoke',.003)
        for k in (-1,1):
            offset=k*.235
            wing('GLASS_SHOE_'+str(k),offset-.004,offset+.004,1.404,2.648,.140,.156,'media_metal',.0015)
        wing('WING_DIVIDER',-.248,.248,1.376,1.402,.06,.172,'media_metal',.004)
        papyrus(wire,s,side)
        # Larger, crisp two-way studio monitor sized to read cleanly from sofa eye-height
        wing('MONITOR',-.232,.232,.886,1.372,.045,.184,'media_enamel',.014)
        for h,radius,tweeter in ((1.048,.124,False),(1.272,.056,True)):
            driver(mesh,point,s,h,radius,tweeter)
        for ds in (-.182,.182):
            for z in (.918,1.338):
                wire('SPEAKER_FIXINGS','media_metal',[(.185,s+ds,z),(.189,s+ds,z)],.0032,12)
        source=side*1.778
        plank('MEDIA_REVEAL_GILT_'+end,source-.015,source+.015,.889,2.692,.054,.148,'media_metal',.004)
        plank('MEDIA_REVEAL_LIGHT_'+end,source-.004,source+.004,.917,2.670,.149,.153,'warm',.001)
    # Top fascia and existing linear luminaire above the bronze fan.
    plank('SALON_ART_WASH_HOUSING',-2.125,2.125,2.684,2.732,.018,.238,'media_metal',.009)
    plank('SALON_ART_WASH_DIFFUSER',-1.920,1.920,2.675,2.683,.165,.220,'warm',.002)


def papyrus(wire,s,side):
    """Original botanical ornament in two optical planes; each crown has radial fronds."""
    for j,(delta,top,span) in enumerate(((-.152,2.14,.058),(-.098,2.345,.070),
                (0.,2.505,.086),(.100,2.320,.072),(.156,2.175,.058))):
        x=s+side*delta
        base=s+side*delta*.16
        tip=top-.066
        stem=[]
        for k in range(21):
            t=k/20.
            stem.append((.104+.008*t,base+(x-base)*t**2.1,1.445+(tip-1.445)*t))
        wire('PAPYRUS_STEMS','media_oldgold',stem,.0021)
        for k in range(13):
            a=(k-6)/6
            end=x+a*span
            crown=top-.038*a*a
            branch=[]
            for i in range(8):
                t=i/7
                branch.append((.116+.006*t,x+(end-x)*t**1.55,tip+(crown-tip)*(1.12*t-.12*t*t)))
            wire('PAPYRUS_FANS','media_jade',branch,.00145)
        # Intermittent scan-lines are engraved on a second ply, only inside the small fan.
        for i in range(5):
            t=(i+1)/6
            w=span*(.17+.64*t**1.36)
            wire('PAPYRUS_SCAN','media_jade',[(.130,x-w,tip+.058*t),(.130,x+w,tip+.058*t)],.0006,5)


def driver(mesh,point,s,h,r,tweeter):
    def revolved(label,key,profile,cap=False):
        draft=mesh(label,key)
        rows=[]
        for depth,ratio in profile:
            row=[]
            for i in range(RADIUS):
                a=math.tau*i/RADIUS
                row.append(point(depth,s+r*ratio*math.cos(a),h+r*ratio*math.sin(a)))
            rows.append(row)
        first=len(draft.vertices)
        for row in rows:
            draft.vertices.extend(row)
        # Outer to inner, wound towards the room. No solid discs seal annular profiles.
        for j in range(len(rows)-1):
            for k in range(RADIUS):
                k1=(k+1)%RADIUS
                a=first+j*RADIUS+k
                b=first+j*RADIUS+k1
                inds=(a,a+RADIUS,b+RADIUS,b)
                uv=[(draft.vertices[i][1],draft.vertices[i][2]) for i in inds]
                draft.face(inds,uv,True)
        if cap:
            i=len(draft.vertices)
            draft.vertices.append(point(profile[-1][0],s,h))
            edge=first+(len(rows)-1)*RADIUS
            for k in range(RADIUS):
                inds=(edge+k,i,edge+(k+1)%RADIUS)
                draft.face(inds,[(draft.vertices[a][1],draft.vertices[a][2]) for a in inds],True)
    # Front baffle is at .184; the deepest cellulose fold clears it by 10 mm.
    fac=.56 if tweeter else 1.
    def p(values): return [(.186+dep*fac,rad) for dep,rad in values]
    revolved('DRIVER_RINGS','media_metal',p([(.004,1.02),(.018,1.01),(.023,.968),(.019,.924),(.014,.898)]))
    revolved('DRIVER_SURROUND','media_rubber',p([(.014,.898),(.024,.885),(.029,.848),(.028,.806),(.020,.768),(.014,.738)]))
    revolved('DRIVER_CONES','media_paper',p([(.014,.738),(.011,.680),(.015,.648),(.011,.615),
                           (.009,.575),(.012,.545),(.009,.510),(.006,.375),(.008,.305)]))
    profile=[(.008,.305),(.014,.285),(.022,.240),(.030,.185),(.035,.118),(.037,.056),(.038,.009)]
    revolved('DRIVER_DOME','media_metal' if tweeter else 'media_rubber',p(profile),True)


def bronze_fan(mesh,point,wire):
    """High-poly solid folded bronze leaves with smooth curved silhouettes, double chased spines and cast boss."""
    base=1.035
    count=13
    angles=[math.radians(-70+140*i/(count-1)) for i in range(count)]
    # 11 cross-sections x 32 longitudinal steps eliminate faceted low-poly edges in close & sofa views
    directions=(-1.,-.86,-.64,-.38,-.16,0.,.16,.38,.64,.86,1.)
    steps=32
    for i,theta in enumerate(angles):
        tier=abs(i-count//2)
        # Every second blade is mounted deeper; the folds of its neighbours overlap its edge.
        proud=.028*(tier%2)
        span=1-.042*(tier%2)
        def tip(t,cross):
            width=.106*(.25+.75*math.sin(math.pi*(.070+.875*t))**.72)
            turn=theta+.045*math.sin(math.pi*t)*math.sin(2*theta)
            ang=turn+cross*width
            radius=.105+.895*t
            end=.976+.024*(1-cross*cross)
            lead=span*radius*(1+(end-1)*t*t*t)
            x=1.185*lead*math.sin(ang)
            z=base+1.505*lead*math.cos(ang)
            folded=(1-abs(cross))**1.20
            d=.096+.056*(1-t)+proud+.054*folded*math.sin(math.pi*(.065+.89*t))
            d+=.014*math.sin(1.4*math.pi*t+.24*tier)
            return d,x,z
        finish='salon_bronze' if i%2 else 'media_metal'
        draft=mesh('SALON_CHASED_LEAVES' if i%2 else 'SALON_GILT_LEAVES',finish)
        first=len(draft.vertices)
        for back in (False,True):
            for j in range(steps+1):
                for cross in directions:
                    d,x,z=tip(j/steps,cross)
                    draft.vertices.append(point(d-(.010 if back else 0),x,z))
        across=len(directions); panel=(steps+1)*across
        def facet(ids, smooth=True):
            draft.face(tuple(first+k for k in ids),[(draft.vertices[first+k][1],draft.vertices[first+k][2]) for k in ids],smooth)
        for j in range(steps):
            for k in range(across-1):
                q=j*across+k
                front=(q,q+across,q+across+1,q+1)
                facet(front, True)
                facet(tuple(v+panel for v in reversed(front)), True)
        rim=list(range(across))
        rim+=list(range(2*across-1,panel,across))
        rim+=list(range(panel-2,panel-across-1,-1))
        rim+=list(range(panel-2*across,0,-across))
        for a,b in zip(rim,rim[1:]+rim[:1]):facet((a,b,b+panel,a+panel), False)
        spine=[]
        for j in range(27):
            d,x,z=tip(.08+.86*j/26,0)
            spine.append((d+.0022,x,z))
        wire('SALON_BURNISHED_MIDRIBS','media_metal',spine,.0048,12)
        if i%2==0:
            for sg in (-1,1):
                path=[]
                for j in range(21):
                    d,x,z=tip(.28+.60*j/20,.54*sg)
                    path.append((d+.0012,x,z))
                wire('SALON_FINE_CHASING','salon_bronze',path,.0022,8)
    for j,(rx,rz,r) in enumerate(((1.205,1.585,.013),(1.168,1.544,.0056))):
        path=[]
        for k in range(97):
            a=math.radians(-78+156*k/96)
            path.append((.084+j*.006,rx*math.sin(a),base+rz*math.cos(a)))
        wire('SALON_CROWN_ARCS','media_metal',path,r,14)
    draft=mesh('SALON_PIVOT_BOSS','salon_bronze')
    rows=[]
    for d,r in ((.050,.114),(.124,.144),(.176,.148),(.196,.138),(.210,.112),
                (.232,.092),(.248,.052),(.253,.016)):
        rows.append([point(d,r*math.cos(math.tau*i/72),base+.032+r*math.sin(math.tau*i/72)) for i in range(72)])
    draft.sweep(rows)
