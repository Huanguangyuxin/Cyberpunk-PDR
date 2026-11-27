"""Shallow street vestibule, in Blender X/depth/up metres; the walkable shell is owned by the engine."""
from pathlib import Path
from math import cos, sin, pi, tau
import bpy
from mathutils import Vector
from suite_mesh import Loft, tube
from street_door_materials import leaf_finishes


def flat_plate(group, path, front, back, mapped=False):
    """A plate in the image plane. Front points toward the entrance, +depth in Blender."""
    uv = [[((x+2.23)/4.46, (h-.76)/1.99) for x,h in path] for _ in range(2)] if mapped else None
    first = len(group.faces)
    group.sweep([[(x, d, h) for x,h in path] for d in (back,front)], cap_uv=uv)
    for i in range(first,len(group.smooth)):
        group.smooth[i] = False


def rectangle(group, x0, x1, z0, z1, front, back, mapped=False):
    flat_plate(group, [(x0,z0),(x1,z0),(x1,z1),(x0,z1)], front, back, mapped)


def band(group, spine, width, front, back):
    """Mitred sheet strip along an X/Z path, constant physical width through the turns."""
    spine = [Vector(p) for p in spine]
    normals = []
    for p,q in zip(spine, spine[1:]):
        t = (q-p).normalized()
        normals.append(Vector((-t.y,t.x)))
    left,right = [],[]
    for i,p in enumerate(spine):
        a = normals[max(0,i-1)]
        b = normals[min(i,len(normals)-1)]
        m = (a+b).normalized()
        offset = m*width/2/max(.15,m.dot(b))
        left.append(tuple(p+offset))
        right.append(tuple(p-offset))
    # Convex quad-by-quad strip avoids very long concave cap polygons on arcs.
    # A single sweep along the path omits the internal end faces at the mitres.
    first=len(group.faces)
    rows=[[(a[0],back,a[1]),(b[0],back,b[1]),(b[0],front,b[1]),(a[0],front,a[1])]
          for a,b in zip(left,right)]
    group.sweep(rows)
    for i in range(first,len(group.smooth)):
        group.smooth[i]=False


def door_finishes(materials):
    result=dict(materials)
    folder=Path(__file__).with_name('sapphire-street-finishes')
    def pbr(key,color,metal,rough,glow=0.):
        mat=bpy.data.materials.new('Street | '+key)
        mat.use_nodes=True
        b=mat.node_tree.nodes.get('Principled BSDF')
        for i,v in {'Base Color':(*color,1),'Metallic':metal,'Roughness':rough,
                    'Emission Color':(*color,1),'Emission Strength':glow}.items():
            b.inputs[i].default_value=v
        result[key]=mat
        return mat,b
    def tex(mat,name,raw=False):
        im=bpy.data.images.load(str(folder/(name+'.png')),check_existing=True)
        im.colorspace_settings.name='Non-Color' if raw else 'sRGB'
        im.pack()
        node=mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.label=name;node.image=im
        return node.outputs['Color']
    mat,bs=pbr('Titanium',(.16,.18,.21),.65,.36,.075)
    color=tex(mat,'metal-albedo')
    link=mat.node_tree.links.new
    link(color,bs.inputs['Base Color']);link(color,bs.inputs['Emission Color'])
    n=mat.node_tree.nodes.new('ShaderNodeNormalMap');link(tex(mat,'metal-normal',True),n.inputs['Color'])
    link(n.outputs['Normal'],bs.inputs['Normal'])
    split=mat.node_tree.nodes.new('ShaderNodeSeparateColor')
    link(tex(mat,'metal-orm',True),split.inputs['Color'])
    link(split.outputs['Green'],bs.inputs['Roughness'])
    link(split.outputs['Blue'],bs.inputs['Metallic'])
    mat,bs=pbr('Amber',(.87,.42,.046),.02,.31,.95)
    mat.node_tree.links.new(tex(mat,'amber-diffuser'),bs.inputs['Base Color'])
    mat.node_tree.links.new(tex(mat,'amber-diffuser'),bs.inputs['Emission Color'])
    pbr('Blackened',(.031,.037,.043),.46,.39,.07)
    pbr('Pewter',(.39,.315,.215),.72,.29,.12)
    pbr('Reveal',(.018,.022,.032),.32,.58,.10)
    pbr('Gasket',(.019,.023,.027),.02,.71,.07)
    pbr('Tube',(.97,.74,.49),.04,.32,1.37)
    pbr('Status',(.013,.70,.68),.15,.25,.71)
    pbr('GlassEdge',(.036,.30,.28),.34,.22,.23)
    pbr('Recess',(.010,.021,.024),.17,.32,.06)
    mat,bs=pbr('Glass',(.18,.20,.22),.015,.115,0.)
    bs.inputs['Alpha'].default_value=.23
    bs.inputs['IOR'].default_value=1.52
    bs.inputs['Coat Weight'].default_value=.22
    mat.surface_render_method='BLENDED'
    mat.diffuse_color=(.18,.20,.22,.23)
    result.update(leaf_finishes())
    return result


def fit_vestibule_portal(materials, collection, names):
    """Open northern threshold and a closed street-facing outer pair, all inside the frozen shell."""
    finishes=door_finishes(materials)
    batches={}
    def mesh(label,mat,edge=.002):
        key=(label,mat,edge)
        if key not in batches:batches[key]=Loft()
        return batches[key]
    def rect(label,mat,x0,x1,z0,z1,front,back,edge=.002):
        rectangle(mesh(label,mat,edge),min(x0,x1),max(x0,x1),z0,z1,front,back)
    def plate(label,mat,path,d,thickness,edge=.003):
        flat_plate(mesh(label,mat,edge),path,d,d-thickness)
    def rail(label,mat,path,width,d,thickness=.015,edge=.0015):
        band(mesh(label,mat,edge),path,width,d,d-thickness)
    def casing(label,half,z0,z1,front,width,thickness,mat):
        cut=z1-z0
        path=[(-half,.033),(-half,z0),(-half+cut,z1),(half-cut,z1),(half,z0),(half,.033)]
        rail(label,mat,path,width,front,thickness)
    def sconce(label,x,d,middle):
        rect(label+'-shoe','Reveal',x-.106,x+.106,middle-.560,middle+.560,d-.004,d-.085,.010)
        for i,span in enumerate([.82,1.03,.82]):
            cx=x+(i-1)*.061
            h0=middle-span*.5;h1=middle+span*.5
            # Forward-projecting cluster centre with spun stepped collars on both ends.
            cd=d+.037-(i!=1)*.017
            for a,b,r in [(h0-.044,h0-.010,.032),(h0-.010,h0+.021,.029),
                          (h1-.021,h1+.010,.029),(h1+.010,h1+.044,.032)]:
                tube(mesh(label+'-ferrules','Pewter',0),[(cx,cd,a),(cx,cd,b)],r,28)
            tube(mesh(label+'-electric-rods','Tube',0),[(cx,cd,h0+.018),(cx,cd,h1-.018)],.022,28)
            for sign in (-1,1):
                q=cx+sign*.020
                tube(mesh(label+'-glass-fins','Pewter',0),[(q,cd+.012,h0+.020),(q,cd+.012,h1-.020)],.0021,12)

    # Foreground threshold of the ring. The double chisel profile sits on the ring face,
    # clear of the original 3.182-m inner lining up through head height.
    for sign in (-1,1):
        def mirror(path):return [(sign*x,z) for x,z in path]
        plate('Near-pier-cassettes','Blackened',mirror([(1.619,.027),(2.156,.027),(2.156,2.973),
              (1.667,2.973),(1.605,2.902),(1.605,2.806),(1.619,2.791)]),-3.333,.237,.007)
        for j in range(10):
            x=sign*(1.930+j*.021)
            rect('Near-recessed-fins','Titanium',x-.005,x+.005,.146,2.882,-3.312,-3.333,.003)
        rect('Near-basalt-foot','stone',sign*1.641,sign*2.151,.022,.155,-3.304,-3.352,.007)
        sconce('Near-mast',sign*1.798,-3.291,1.805)
    rect('Near-soffit','Blackened',-1.825,1.825,2.798,2.980,-3.297,-3.571,.007)
    casing('Near-deep-fold',1.705,2.572,2.862,-3.253,.099,.084,'Titanium')
    casing('Near-outline',1.773,2.607,2.928,-3.266,.024,.026,'Pewter')
    casing('Near-gasket',1.629,2.652,2.814,-3.286,.014,.029,'Gasket')
    # Honeyed, divided canopy glazing faces down into the threshold, with a
    # deep reveal. Its lower lip remains above the measured walking clearance.
    def canopy_plate(label, material, footprint, bottom, thickness, edge=.003):
        mesh(label,material,edge).sweep([[(x,d,z) for x,d in footprint] for z in (bottom,bottom+thickness)])
    for i in range(5):
        x=-1.30+i*.520
        canopy_plate('Near-canopy-diffuser','Amber',[(x+.009,-3.191),(x+.510,-3.191),
            (x+.477,-3.827),(x-.024,-3.827)],2.783,.027)
    for y in (-3.177,-3.841):
        rect('Near-canopy-casing','Blackened',-1.335,1.333,2.778,2.825,y+.015,y-.015)
    for x in (-1.335,1.333):
        rect('Near-canopy-casing','Blackened',x-.019,x+.019,2.779,2.824,-3.161,-3.852)
    for sign in (-1,1):
        for y in (-4.30,-6.47):
            rect('Recessed-downlight-slot','Blackened',sign*.79-.173,sign*.79+.173,2.966,2.993,y+.036,y-.036)
            rect('Recessed-downlight-lens','Tube',sign*.79-.135,sign*.79+.135,2.960,2.968,y+.009,y-.009)

    # Back wall of the actual street vestibule. Its original 6m-wide collision surface is
    # preserved at d=-7.2m; every decorative plate and gasket remains in front of that wall.
    rect('Outer-wall-field','Reveal',-2.989,2.989,.025,3.067,-7.151,-7.193,.004)
    for sign in (-1,1):
        for j,(a,b) in enumerate([(1.62,1.80),(1.814,2.41),(2.423,2.977)]):
            rect('Outer-side-plating','Titanium',sign*a,sign*b,.563,2.929,-7.113,-7.150,.006)
            rect('Outer-skirt','stone',sign*a,sign*b,.042,.545,-7.103,-7.146,.005)
        for j in range(12):
            x=sign*(1.81+j*.018)
            rect('Outer-side-flutes','Blackened',x-.004,x+.004,.559,2.900,-7.083,-7.119,.002)
        sconce('Rear-mast',sign*1.845,-7.029,1.665)
    casing('Outer-fascia',1.592,2.678,2.913,-7.065,.111,.083,'Titanium')
    casing('Outer-metal-seam',1.627,2.725,2.948,-7.055,.015,.015,'Pewter')
    casing('Outer-slide-cassette',1.454,2.627,2.779,-7.059,.076,.066,'Blackened')

    # Root metal backing in and behind the gasket / glass; each leaf has a real window
    # aperture built from seven profiled surround plates, as opposed to a decal on a door.
    rect('Outer-gasket-ground','Gasket',-1.448,1.448,.033,2.24,-7.128,-7.15)
    for sign in (-1,1):
        def mirror(path):return [(sign*x,z) for x,z in path]
        outer=[(.017,.323),(.627,.323),(1.293,.323),(1.293,1.802),(1.293,2.202),(.617,2.202),(.017,2.202)]
        inner=[(.345,.623),(.549,.623),(.549,1.638),(.798,1.980),(.798,2.147),(.617,2.147),(.345,1.868)]
        for i in range(len(inner)):
            j=(i+1)%len(inner)
            poly=[outer[i],outer[j],inner[j],inner[i]]
            plate('Outer-leaf-folds','Folded blade',
                  mirror(poly),-7.051-(i%3)*.004,.041,.004)
        # Broad folded diagonal armor outside the window, picked out by a
        # fine milled bevel. Its ends meet the side rail and impact plate.
        plate('Diagonal-armour','Milled fold',mirror([(.577,.342),(1.279,1.289),
              (1.279,1.722),(.577,.788)]),-7.033,.030,.007)
        pts=mirror(inner)
        plate('Sight-pocket','Sight well',pts,-7.117,.009)
        for x,z,h in ((.405,.85,.18),(.507,1.37,.13),(.434,1.80,.15),(.669,2.05,.067)):
            rect('Sight-interior-contacts','GlassEdge',sign*(x-.005),sign*(x+.005),z-h,z+h,-7.104,-7.115,.001)
        for q in range(len(inner)):
            p0,p1=inner[q],inner[(q+1)%len(inner)]
            rail('Sight-rebates','Pewter',mirror([p0,p1]),.012,-7.042,.017,.0015)
        plate('Sight-glass-face','Glass',pts,-7.071,.008,.002)
        rail('Sight-polished-edge','GlassEdge',mirror([inner[0],inner[-1],inner[-2]]),.009,-7.064,.010)
        # Door reinforcement and impact plate, then the blade's elastomer meeting edge.
        rect('Leaf-kick','Folded blade',sign*.023,sign*1.289,.047,.310,-7.031,-7.077,.006)
        rect('Blade-nose','Gasket',sign*.007,sign*.026,.033,2.198,-7.039,-7.080,.003)
        rect('Blade-nose-reflection','Pewter',sign*.029,sign*.037,.051,2.185,-7.037,-7.054,.0011)
        # Tiny standoffs grip the kick plates.
        for x in (.081,1.240):
            for z in (.088,.271):
                tube(mesh('Fastener-heads','Blackened',0),[(sign*x,-7.034,z),(sign*x,-7.025,z)],.0105,20)
        for j in range(7):
            x=sign*(1.318+j*.018)
            rect('Slider-pockets','Blackened',x-.004,x+.004,.034,2.202,-7.092,-7.119)
    for z,h in [(2.199,.028),(2.222,.012)]:
        rect('Header-drive-rail','Pewter',-1.442,1.442,z,z+h,-7.052,-7.126,.002)

    # This is a transom ABOVE the working leaves, distinct from the small copper edge.
    # Substantial curved, inverted steel came is silhouetted against a layered opaline lightbox.
    y0,y1=2.258,2.763
    aperture=[(-1.442,y0),(-1.442,2.626),(-1.306,y1),(1.306,y1),(1.442,2.626),(1.442,y0)]
    plate('Transom-diffuser','Amber',aperture,-7.082,.028,.005)
    for sign in (-1,1):
        for low,hi,end,curvature in [(.10,.29,2.754,.32),(.17,.74,2.754,.33),(.24,1.07,2.754,.47),(.36,1.42,2.603,.72)]:
            points=[]
            for i in range(39):
                t=i/38
                points.append((sign*(low+(hi-low)*t),y0+(end-y0)*(t+curvature*t*(1-t))))
            rail('Transom-curved-came','Blackened',points,.039,-7.046,.042,.003)
        rail('Transom-stepped-returns','Blackened',[(sign*1.425,2.430),(sign*1.120,2.430),
            (sign*1.120,2.399),(sign*.943,2.399),(sign*.943,2.337)],.027,-7.042,.034)
    rect('Transom-center-mullion','Blackened',-.035,.035,y0,y1,-7.035,-7.080,.003)
    for x in (-1.20,1.20):
        rect('Transom-edge-mullion','Blackened',x-.009,x+.009,y0,2.749,-7.049,-7.078,.002)

    # Reader with an optically isolated reader window, NFC glyph and independent lamps.
    rect('Reader-chamfered-body','Pewter',1.982,2.172,1.025,1.418,-7.025,-7.11,.012)
    rect('Reader-window','Recess',1.991,2.163,1.034,1.408,-7.010,-7.027,.008)
    rect('Reader-wake-light','Status',2.035,2.118,1.091,1.099,-7.004,-7.013,.002)
    rect('Reader-status-light','Amber',2.047,2.110,1.350,1.358,-7.004,-7.013,.002)
    for radius in (.022,.037,.052):
        for sign in (-1,1):
            arc=[(2.077+sign*radius*cos(-.72+i*1.44/12),1.224+radius*sin(-.72+i*1.44/12)) for i in range(13)]
            rail('Reader-wireless-etch','Pewter',arc,.004,-7.005,.004,.0005)
    for j in range(4):
        y=-7.067+j*.020
        rows=[[(-1.466,y,z),(1.466,y,z),(1.466,y+.009,z),(-1.466,y+.009,z)] for z in (.015,.028)]
        mesh('Threshold-swept-track','Blackened',.002).sweep(rows)
    for sign in (-1,1):
        for offset in (0.,.062):
            path=[(sign*(1.063+offset),-3.525),(sign*(1.063+offset),-4.52),
                  (sign*(.926+offset),-4.705),(sign*(.926+offset),-6.945)]
            for p,q in zip(path,path[1:]):
                delta=Vector(q)-Vector(p);delta.normalize()
                n=Vector((-delta.y,delta.x))*.005
                fp=[Vector(p)-n,Vector(q)-n,Vector(q)+n,Vector(p)+n]
                mesh('Flush-guide-inlay','Pewter',0).sweep([[(v.x,v.y,z) for v in fp] for z in (.023,.025)])
    def leaf_height(z):
        # Proportions measured in the chosen design: impact panel 14% and
        # fanlight 25% of the door height. Keep the outer frame and floor fixed.
        keys=((0.,0.),(.323,.388),(2.258,2.074),(2.763,2.775),(3.067,3.067))
        for (lo,a),(hi,b) in zip(keys,keys[1:]):
            if z<=hi:
                return a+(b-a)*(z-lo)/(hi-lo)
        return z

    for (label,finish,edge),data in batches.items():
        # Facing streetward is -depth: the viewer's right is Blender -X.
        # The small reader has bilaterally symmetrical hardware, so translate the complete
        # assembly to the other pier without a negative scale or inverted face normals.
        shift=-4.154 if label.startswith('Reader-') else 0.
        moving_leaf=label.startswith(('Outer-leaf','Leaf-kick','Blade-','Sight-','Diagonal-armour',
            'Fastener-heads','Slider-pockets','Header-drive','Transom-','Outer-gasket'))
        wide=label not in {'Outer-wall-field','Outer-side-plating','Outer-skirt','Flush-guide-inlay'}
        def gate_coordinates(x,d,z):
            if label.startswith('Rear-mast'):
                z=1.735+(z-1.665)*1.23
            elif moving_leaf:
                z=leaf_height(z)
            return ((x+shift)*(1.105 if wide and d < -6.96 else 1.),d,z)
        obj=data.build('P2R_VIP_F_STREET_'+label,gate_coordinates,finishes[finish],collection,names)
        if finish=='Sight well':
            # Map the original pocket, including its mirrored mate, into the same
            # scale as the existing 8 mm viewing glass and mechanical contacts.
            layer=obj.data.uv_layers.active
            bottom=leaf_height(.623)
            height=leaf_height(2.147)-bottom
            for poly in obj.data.polygons:
                if abs(poly.normal.y)<.95:
                    continue
                for li in poly.loop_indices:
                    x,_,z=obj.data.vertices[obj.data.loops[li].vertex_index].co
                    layer.data[li].uv=((abs(x)/1.105-.345)/(.798-.345),(z-bottom)/height)
        if edge:
            mod=obj.modifiers.new('Milled edge radius','BEVEL')
            if finish=='Folded blade':
                obj.data.materials.append(finishes['Milled fold'])
                mod.material=len(obj.data.materials)-1
            mod.width=edge
            mod.segments=4
            mod.limit_method='ANGLE'
            mod.harden_normals=True
            norm=obj.modifiers.new('Area weighted plate faces','WEIGHTED_NORMAL')
            norm.keep_sharp=True
