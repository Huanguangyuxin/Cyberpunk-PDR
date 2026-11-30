"""Editable millimetre-authored marker, optical receiver and rail instrument.
Run projection_textures.py and receiver_contact.py once with Pillow + NumPy, then blender -b -P build_settlement.py.
Each runtime mesh uses its own bottom centre mounting datum. The four Blender
objects are separated on the author's workbench for review.
"""
from pathlib import Path
import math
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
TITLE = 'PDR-Roulette-Settlement'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'


def material(name, color, roughness, metal=0, coat=0, alpha=1, emission=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    for k,value in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',roughness),
                    ('Coat Weight',coat),('Coat Roughness',.16),('Alpha',alpha),
                    ('Emission Color',(*color,1)),('Emission Strength',emission)]:
        p.inputs[k].default_value = value
    if alpha < 1:
        m.surface_render_method='BLENDED'
    return m


# Optical surfaces are authored in linear RGB. Keep scanner lines visibly cooler
# than the amber up-cone and the gold numeral carried by the game.
ice = material('RS_Ice_White_Luminous_Silhouette',(.32,.72,1),.34,0,0,1,3.7)
echo = material('RS_Blue_Spectral_Echo',(.045,.41,1),.39,0,0,.67,2.5)
field = material('RS_Azure_Transmitted_Scan_Field',(.62,.87,1),.52,0,0,.55,5.1)
beam = material('RS_Rose_Amber_Projector_Curtain',(1,.16,.034),.67,0,0,.55,2.6)
for surface,path in [(field,'chip-scan-field.png'),(beam,'projector-curtain.png')]:
    tex=surface.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(ROOT/path))
    tex.image.pack()
    bsdf=surface.node_tree.nodes.get('Principled BSDF')
    for slot in ('Base Color','Emission Color'):
        surface.node_tree.links.new(tex.outputs['Color'],bsdf.inputs[slot])
    surface.node_tree.links.new(tex.outputs['Alpha'],bsdf.inputs['Alpha'])

metal = material('RS_Black_anodised_shell',(.039,.046,.055),.31,.82)
bronze = material('RS_Satin_champagne_edge',(.48,.245,.080),.29,.88)
lining = material('RS_Charcoal_aperture_gasket',(.014,.018,.020),.74)
glass = material('RS_Smoked_optical_glass',(.036,.051,.054),.205,.04,.32,.93)
contact = glass.node_tree.nodes.new('ShaderNodeTexImage')
contact.label = 'Baked chip contact / existing 100 mm UV / +X observer'
contact.image = bpy.data.images.load(str(ROOT/'receiver-contact.png'))
contact.image.pack()
glass_shader = glass.node_tree.nodes.get('Principled BSDF')
glass.node_tree.links.new(contact.outputs['Color'],glass_shader.inputs['Emission Color'])
glass_shader.inputs['Emission Strength'].default_value = 1
receive_arc = material('RS_Receiver_Cyan_Arc',(.016,.67,.60),.28,.04,.20,1,2.2)
edge = material('RS_Aqua_optical_seam',(.045,.38,.34),.30,.12,.15,1,1.5)
screen = material('RS_Dark_analyser_window',(.012,.029,.034),.19,.16,.65)


class Form:
    def __init__(self, name):
        self.name=name
        self.v=[]
        self.f=[]
        self.sm=[]
        self.mats=[]
        self.slots=[]
        self.uv={}

    def face(self, indices, mat, smooth):
        if mat not in self.mats:
            self.mats.append(mat)
        self.f.append(indices)
        self.slots.append(self.mats.index(mat))
        self.sm.append(smooth)

    def shell(self, loops, mat, frame='XY', origin=(0,0,0)):
        """CCW sections ordered bottom to top. Cap only the solid's ends."""
        rings = []
        for contour,z in loops:
            ring=[]
            for x,y in contour:
                px,py,pz = (x,y,z) if frame=='XY' else (z,x,y)
                ring.append(len(self.v))
                self.v.append(tuple((a+b)/1000 for a,b in zip((px,py,pz),origin)))
            rings.append(ring)
        self.face(rings[0][::-1],mat,False)
        for low,high in zip(rings,rings[1:]):
            for i in range(len(low)):
                j=(i+1)%len(low)
                self.face((low[i],low[j],high[j],high[i]),mat,True)
        self.face(rings[-1],mat,False)

    def finish(self, location=(0,0,0)):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],self.f)
        mesh.update()
        for m in self.mats:
            mesh.materials.append(m)
        uv=mesh.uv_layers.new(name='Optical coordinates')
        for p,slot,smooth in zip(mesh.polygons,self.slots,self.sm):
            p.material_index=slot
            p.use_smooth=smooth
            for li in p.loop_indices:
                index=mesh.loops[li].vertex_index
                x,y,z=self.v[index]
                if index in self.uv:
                    q=self.uv[index]
                elif self.mats[slot] == glass and p.normal.z <= .65:
                    # Keep underside and edge facets in a zero-energy texel.
                    # Their projected UVs otherwise fold back into the footprint.
                    q=(.5,.9)
                else:
                    q=(x/.1,y/.1) if abs(p.normal.z)>.65 else ((y if abs(p.normal.x)>.65 else x)/.1,z/.1)
                uv.data[li].uv=q
        obj=bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.location=location
        return obj


def circle(r,n):
    return [(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n)) for i in range(n)]


def rounded(w,h,r):
    r=min(r,w/2-.02,h/2-.02)
    result=[]
    for k,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(9):
            a=(k+i/8)*math.pi/2
            result.append((sx*(w/2-r)+math.cos(a)*r,sy*(h/2-r)+math.sin(a)*r))
    return result


def panel(obj, location, sections, mat, frame='XY'):
    obj.shell([(rounded(w,h,r),z) for w,h,r,z in sections],mat,frame,location)


def round_plate(obj, location, sections, mat, count=80):
    obj.shell([(circle(r,count),z) for r,z in sections],mat,origin=location)


def band(form, radius, z, width, height, intervals, mat, count):
    """Spin a six-point optical section only along the illuminated angular intervals."""
    profile=[(-width*.5,-height*.24),(-width*.37,-height*.5),
             (width*.34,-height*.5),(width*.5,0),(width*.31,height*.5),
             (-width*.42,height*.5)]
    for start,end in intervals:
        steps=max(2,round(count*(end-start)/360))
        rows=[]
        for j in range(steps+1):
            theta=math.radians(start+(end-start)*j/steps)
            row=[]
            for dr,dz in profile:
                row.append(len(form.v))
                form.v.append(((radius+dr)*math.cos(theta)*1.010124/1000,
                               (radius+dr)*math.sin(theta)/1000,(z+dz)/1000))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for j in range(len(profile)):
                k=(j+1)%len(profile)
                form.face((a[j],b[j],b[k],a[k]),mat,True)
        form.face(rows[0],mat,False)
        form.face(rows[-1][::-1],mat,False)


def make_chip(runtime=False):
    marker=Form('SETTLE_CREDIT_CHIP')
    n=96 if runtime else 160
    # Silhouette and clear gaps remain readable without alpha sorting; in plan
    # there are two broad partial rims with narrow breaks at different bearings.
    band(marker,39.1,1.05,1.8,2.1,[(1.5,174),(179,353.5)],ice,n)
    band(marker,39.4,7.9,1.2,1.58,[(3,158),(162,353)],ice,n)
    band(marker,36.5,5.0,2.6,.96,[(k+4,k+54) for k in range(0,360,60)],echo,n)
    band(marker,31.9,2.6,1.3,.82,[(k+13,k+98) for k in range(0,360,120)],echo,n)
    band(marker,29.9,7.53,1,.68,[(k+6,k+82) for k in range(0,360,90)],ice,n)
    # A single scan field crosses the centre. Deeper ghost bands remain visible
    # through it. The radial break-up has no printed inscription or solid clay.
    row=[]
    for x,y in circle(36.0,n):
        row.append(len(marker.v))
        marker.v.append((x/1000,y/1000,.00645))
        marker.uv[row[-1]]=(.5+x/72,.5+y/72)
    marker.face(row,field,False)
    # A few translucent side scans join the upper and lower silhouettes visually,
    # with alternating blank sectors where the board can be seen through the chip.
    for k in range(0,360,45):
        previous=None
        for j in range(6 if runtime else 10):
            t=j/(5 if runtime else 9)
            theta=math.radians(k+4+22*t)
            row=[]
            z1=1.6+.45*t
            z2=6.8-.7*t
            for z,v,dr in [(z1,.18,0),(z2,.82,.4)]:
                row.append(len(marker.v))
                marker.v.append(((38.2+dr)*math.cos(theta)*1.010124/1000,
                                 (38.2+dr)*math.sin(theta)/1000,z/1000))
                marker.uv[row[-1]]=(.32+.38*t,v)
            if previous:
                marker.face((previous[0],row[0],row[1],previous[1]),field,True)
            previous=row
    # Floating small luminous dash groups register the rim from oblique views.
    for k in range(0,360,45):
        band(marker,37.6,3.65,1.5,1.13,[(k+.5,k+8.5)],ice,n)
    return marker.finish(location=(-.16,0,0))


def make_fan():
    fan=Form('SETTLE_PROJECTOR_FAN')
    # Asymmetric coaxial light curtains. Each is optically thin, has two faces
    # through the material and takes its width and intensity from a local atlas.
    for k in range(11):
        theta=(k+.24*math.sin(k*2.1))*math.tau/11
        height=[118,100,112,106,117][k%5]
        radius=[39,33,38,36,40][k%5]
        span=math.radians([18,12,17,15][k%4])
        previous=None
        for t in (0,.13,.40,.72,1):
            row=[]
            for u in (0,.25,.50,.75,1):
                angle=theta+span*(u-.5)+.028*t
                rr=1.5+(radius-1.5)*t
                row.append(len(fan.v))
                fan.v.append((rr*math.cos(angle)/1000,rr*math.sin(angle)/1000,height*t/1000))
                fan.uv[row[-1]]=(u,t)
            if previous:
                for i in range(4):
                    fan.face((previous[i],previous[i+1],row[i+1],row[i]),beam,True)
            previous=row
    # Pale cyan source line and a small projected point anchor the fan to the
    # live glass socket. Nothing in the aperture casts an actual scene light.
    round_plate(fan,(0,0,0),[(2.9,0),(3.1,.55),(1.6,2.4)],ice,36)
    band(fan,4.6,.55,.9,.52,[(1,350)],echo,42)
    return fan.finish(location=(-.16,.14,0))


master_chip=make_chip()
make_fan()

dock=Form('SETTLE_OPTICAL_DOCK')
panel(dock,(0,0,0),[(119,232,26,0),(124,238,28,1.5),(126,242,29,4),
                     (126,242,29,10),(123,239,28,11.5)],lining)
panel(dock,(0,0,0),[(123,239,28,11.4),(125,241,29,12),(125,241,29,14),(123,239,28,15)],bronze)
panel(dock,(0,0,0),[(122,237,27,14.9),(123,238,28,16),(122,237,27,19),
                     (116,231,25,23),(112,227,24,24)],metal)
# Black backplate and low dome optical glass physically cover the receiving end.
round_plate(dock,(0,-57,23.5),[(47,0),(49,1),(49,3.3),(48,4.5)],bronze)
round_plate(dock,(0,-57,27.8),[(46.7,0),(47,.35),(46.7,.8)],lining)
round_plate(dock,(0,-57,28.55),[(45.6,0),(46.2,.5),(45.7,1.1),(44.8,1.45)],glass)
# Remove the single flat glass cap. Its replacement below shares the
# adjacent rim vertices and gives the receiving arc a dedicated, flush strip.
glass_perimeter=dock.f.pop()
dock.slots.pop()
dock.sm.pop()
# The projector/feeder port is a real open mouth between its upper cap and sill.
panel(dock,(0,86,23.7),[(84,38,9,0),(85,39,9,1.5),(80,34,8,16),(77,32,7,19.3)],metal)
panel(dock,(0,84,42.7),[(73,32,6,0),(74,32,6,1.8)],bronze)
for side in (-1,1):
    panel(dock,(side*31,86,44.4),[(12,30,3,0),(12,29,3,7.4)],metal)
panel(dock,(0,93,44.4),[(52,10,2,0),(52,10,2,7.6)],lining)
panel(dock,(0,86,51.4),[(73,32,6,0),(78,34,7,2),(77,33,7,4),(68,27,6,8.3),(62,25,5,8.8)],metal)
panel(dock,(0,71.2,51.3),[(46,1.8,.6,0),(46,1.8,.6,1.2)],edge)
# Two unlit bronze guide tracks end before the receiver dish.
for x in (-25.5,25.5):
    panel(dock,(x,30,23.85),[(1.4,68,.65,0),(1.4,68,.65,.5)],bronze)
# A 144-degree, 1.4 mm optical inlay faces the player, where the glass
# catches a traveling chip. Sharing boundary vertices avoids overlapping faces.
insert_rings=[]
for radius in (37.1,38.5):
    row=[]
    for x,y in circle(radius,80):
        row.append(len(dock.v))
        dock.v.append((x/1000,(y-57)/1000,.030))
    insert_rings.append(row)
inner,outer=insert_rings
dock.face(inner,glass,False)
for i in range(80):
    j=(i+1)%80
    dock.face((inner[i],outer[i],outer[j],inner[j]),receive_arc if i<16 or i>=64 else glass,False)
    dock.face((outer[i],glass_perimeter[i],glass_perimeter[j],outer[j]),glass,False)
dock.finish()

rail=Form('SETTLE_RAIL_DISPLAY')
# Section coordinates follow screen-right (Blender +Y) and screen-up (Blender +Z).
for y in (-132,132):
    panel(rail,(-101,y,38),[(16,31,3,0),(16,31,3,97),(23,36,4,100)],metal,'YZ')
panel(rail,(0,0,38),[(323,72,8,-6),(339,76,10,-3),(341,76,10,0),
                      (340,75,9,5),(337,72,8,7.3)],metal,'YZ')
panel(rail,(0,0,38),[(333,68,7,7.1),(334,68,7,8.0),(334,68,7,8.8)],bronze,'YZ')
panel(rail,(0,0,38),[(327,63,6,8.7),(328,64,6,9.2),(326,62,5,10)],lining,'YZ')
panel(rail,(0,0,38),[(320,57,5,9.8),(320,57,5,10.5),(318,55,4,11)],screen,'YZ')
rail.finish(location=(.18,0,0))

# Author placement separates templates; mesh-local mounting datums are untouched.
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.clip_start=.001
        a.spaces.active.region_3d.view_distance=.62
        a.spaces.active.shading.color_type='MATERIAL'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(TITLE+'.blend')))
# Export the concentric rims at runtime density using the same silhouettes.
bpy.data.objects.remove(master_chip,do_unlink=True)
for mesh in list(bpy.data.meshes):
    if mesh.users==0:
        bpy.data.meshes.remove(mesh)
make_chip(runtime=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT.parent.parent/'assets'/(TITLE+'.glb')),
    export_format='GLB',export_yup=True,export_extras=False,export_animations=False,
    export_normals=True,export_texcoords=True,export_materials='EXPORT')
