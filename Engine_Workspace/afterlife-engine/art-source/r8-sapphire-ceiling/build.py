"""Sapphire foyer and hall ceiling renovation. X=east, Y=depth, Z=height in metres.
Two shallow perimeter coves, broad titanium sheets and spun covers for the three existing pendants.
Production meshes use exactly the transforms of the receiving GLB nodes.
"""
from pathlib import Path
import math, bpy, numpy as np
ROOT=Path(__file__).resolve().parent
import sys
sys.path.insert(0,str(ROOT))
import stage_fixture
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0

def texture(name,values,colorspace):
    h,w,_=values.shape
    img=bpy.data.images.new(name,width=w,height=h,alpha=False)
    img.colorspace_settings.name=colorspace
    rgba=np.ones((h,w,4),np.float32)
    rgba[:,:,:3]=np.clip(values,0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw=str(ROOT/(name+'.png'))
    img.file_format='PNG'
    img.save()
    img.pack()
    return img

# Subdued directional polish, broad patina and micro-scratches, independent of emissive trim.
rng=np.random.default_rng(303)
n=512
yy,xx=np.mgrid[:n,:n]
direction=rng.normal(0,.22,(n,1))+.15*np.sin(2*np.pi*(yy*2+xx)/n)+rng.normal(0,.035,(n,n))
tone=.5+.7*direction
orm=texture('R8 satin crossgrain ORM',np.stack([np.ones_like(tone),.74+.24*tone,np.ones_like(tone)],axis=-1),'Non-Color')
bump=rng.normal(0,.013,(n,n))+.08*np.sin(2*np.pi*yy*53/n)
normal=texture('R8 satin hairline normal',np.stack([.5+.001*np.sin(xx/16),.5+bump,np.sqrt(np.maximum(0,.25-bump*bump))+.5],axis=-1),'Non-Color')
def mat(name,color,metal,rough,emit=None,grain=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;m.use_backface_culling=True
    tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:p.inputs[k].default_value=v
    if emit:
        p.inputs['Emission Color'].default_value=(*emit[0],1)
        p.inputs['Emission Strength'].default_value=emit[1]
    if grain:
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=normal
        bumpnode=tree.nodes.new('ShaderNodeNormalMap');bumpnode.inputs['Strength'].default_value=.32
        tree.links.new(tex.outputs['Color'],bumpnode.inputs['Color'])
        tree.links.new(bumpnode.outputs['Normal'],p.inputs['Normal'])
        # Tint and roughness are independently adjustable after glTF export.
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=orm
        sep=tree.nodes.new('ShaderNodeSeparateColor');tree.links.new(tex.outputs['Color'],sep.inputs['Color'])
        mul=tree.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=rough
        tree.links.new(sep.outputs['Green'],mul.inputs[0]);tree.links.new(mul.outputs[0],p.inputs['Roughness'])
    return m
mats={}
def make(name,*args):
    mats[name]=mat(name,*args)
A='Sapphire charcoal satin'
B='Sapphire bronze shadow'
G='Sapphire champagne arris'
D='Sapphire panel shadow'
L='Sapphire opal amber'
R='Sapphire smoke titanium panels'
make(A,(.116,.093,.076),.42,.45,((.041,.029,.021),1),True)
make(B,(.186,.112,.065),.67,.38,((.057,.033,.018),.73),True)
make(G,(.472,.283,.114),.82,.29,((.114,.060,.025),.75),True)
make(D,(.018,.017,.016),.32,.54,((.011,.009,.008),.72))
make(L,(.55,.32,.145),0,.84,((1,.49,.175),.88))
make(R,(.139,.115,.099),.55,.38,None,True)
make('M18_BAND_COOL',(.71,.46,.22),0,.3,((1,.64,.26),1.3))
make('M18_BAND_COOL_DIM',(.32,.18,.07),0,.3,((1,.44,.12),.7))
make('WB015_M_OPAL_WHITE',(.8,.7,.56),0,.28,((1,.60,.23),1.6))

STAGE_DIFFUSER='Sapphire stage amber silk opal'
make(STAGE_DIFFUSER,(.72,.38,.13),.04,.33,((1,.49,.16),1.62))
make(stage_fixture.PRISM,(.71,.36,.13),.04,.31,((1,.48,.17),1.48))
make(stage_fixture.SHELL,(.38,.23,.14),.75,.39,((.065,.035,.014),.75),True)
make(stage_fixture.LIP,(.55,.31,.14),.82,.29,((.082,.044,.018),.80),True)
make(stage_fixture.DARK,(.052,.042,.037),.43,.49,((.019,.012,.009),.8),True)
# Existing stage floor spans x=-6..6, depth 38.09..44.0. Leave the mirrorball axis dark.
STAGE_BARS=[(side*(3.52+offset*.72),39.20,length)
            for side in (-1,1) for offset,length in zip((-2,-1,0,1,2),(1.54,2.37,3.28,2.37,1.54))]
WIDTH, DEPTH = 28.6, 44.6
CENTRES = [(-9.45,4.45),(-9.45,9.15),(0,9.50)]
# Fixed first-bounce irradiance from the folded perimeter slot and three existing crystal pendants.
# Texture covers the whole ceiling once. Brush grain/roughness tile independently.
width_px,height_px=1024,1596
px=(np.arange(width_px)+.5)/width_px*WIDTH-14.3
py=(np.arange(height_px)+.5)/height_px*DEPTH-.3
gx,gy=np.meshgrid(px,py)
ends=np.minimum(np.minimum(gy+.3,44.3-gy),abs(gy-19.8))
edge=np.minimum(14.3-abs(gx),ends)
distance=np.maximum(0,edge-.62)
brightness=.038+.34*np.exp(-distance/.39)+.080*np.exp(-distance/1.6)
for x,y in CENTRES:
    dx,dy=gx-x,gy-y
    r=np.hypot(dx,dy)
    angle=np.arctan2(dy,dx)
    collector=np.exp(-((r-.85)/.88)**2)
    broken=np.power(.5+.5*np.cos(angle*16+1.8*np.sin(angle*5)+3.5*r),3.7)
    brightness+=collector*(.068+.085*broken)
# The 54 panels meet edge-to-edge. Integrate the depth cue over each texel's
# footprint, so the shadow seam fades with distance through ordinary mip filtering.
panel_shadow=np.zeros_like(brightness)
for start,end,ny in [(-.3,19.8,4),(19.8,44.3,5)]:
    in_field=(abs(gx)<=13.625)&(gy>=start+.675)&(gy<=end-.675)
    distances=[abs(gx-x) for x in np.linspace(-13.625,13.625,7)[1:-1]]
    distances.extend(abs(gy-y) for y in np.linspace(start+.675,end-.675,ny+1)[1:-1])
    seam_dist=np.minimum.reduce(distances)
    panel_shadow+=in_field*.17*np.exp(-.5*(seam_dist/.019)**2)
brightness*=1-panel_shadow
# Restrict the fixture bounce to the stage footprint. All foyer/bridge texels stay identical.
stage_mask=(gy>=37.52)&(gy<=44)&(abs(gx)<=6)
for x,cy,length in STAGE_BARS:
    dx=abs(gx-x);dy=np.maximum(abs(gy-cy)-length/2,0)
    local=np.hypot(dx,dy)
    brightness+=stage_mask*.165*np.exp(-(local/.24)**1.4)
warm=np.stack([brightness,brightness*.59+.006,brightness*.33+.008],axis=2)
indirect=texture('R8 fixed cove and pendant bounce',warm,'sRGB')
m=mats[R];tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
for t in list(tree.nodes):
    if t.type=='TEX_IMAGE':
        uv=tree.nodes.new('ShaderNodeUVMap');uv.uv_map='Brushed grain'
        tree.links.new(uv.outputs['UV'],t.inputs['Vector'])
for t in tree.nodes:
    if t.type=='NORMAL_MAP':t.uv_map='Brushed grain'
light=tree.nodes.new('ShaderNodeTexImage');light.image=indirect
uv=tree.nodes.new('ShaderNodeUVMap');uv.uv_map='UVMap'
tree.links.new(uv.outputs['UV'],light.inputs['Vector'])
tree.links.new(light.outputs['Color'],p.inputs['Emission Color'])
p.inputs['Emission Strength'].default_value=1.0

class Batch:
    def __init__(self,key,shift=0):self.key=key;self.shift=shift;self.v=[];self.f=[];self.m=[]
    def surface(self,rows,material):
        start=len(self.v)
        self.v.extend((x,y,z-self.shift) for x,y,z in rows);self.f.append(tuple(range(start,start+len(rows))));self.m.append(material)
    def finish(self):
        mesh=bpy.data.meshes.new(self.key);verts=[]; indices={}
        faces=[]
        for f in self.f:
            ids=[]
            for i in f:
                point=tuple(round(x,6) for x in self.v[i])
                if point not in indices:indices[point]=len(verts);verts.append(point)
                ids.append(indices[point])
            faces.append(ids)
        mesh.from_pydata(verts,[],faces);mesh.update()
        ob=bpy.data.objects.new(self.key,mesh);scene.collection.objects.link(ob)
        palette=list(dict.fromkeys(self.m))
        for m in palette:mesh.materials.append(mats[m])
        mesh.uv_layers.new(name='UVMap')
        mesh.uv_layers.new(name='Brushed grain')
        uv=mesh.uv_layers[0]
        grain=mesh.uv_layers[1]
        for p,m in zip(mesh.polygons,self.m):
            p.material_index=palette.index(m)
            axis=max(range(3),key=lambda i:abs(p.normal[i]))
            axes=((1,2),(0,2),(0,1))[axis]
            for li in p.loop_indices:
                co=mesh.vertices[mesh.loops[li].vertex_index].co
                planar=(co[axes[0]]/1.75,co[axes[1]]/1.75)
                grain.data[li].uv=planar
                uv.data[li].uv=((co.x+14.3)/WIDTH,(co.y+.3)/DEPTH) if m==R else planar
        mesh.uv_layers.active_index=0
        ob.modifiers.new('Triangulate export faces','TRIANGULATE')
        return ob
def rect(x0,y0,x1,y1,z):
    return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]

def ring(batch,outer,inner,material):
    for i,p in enumerate(outer):
        j=(i+1)%len(outer)
        batch.surface((p,inner[i],inner[j],outer[j]),material)

def open_ring(batch,cx,cy,r,z,segments=96):
    return [(cx+r*math.cos(i*math.tau/segments),cy+r*math.sin(i*math.tau/segments),z)
            for i in range(segments)]

def underside(batch,x0,y0,x1,y1,z,material):
    batch.surface(rect(x0,y0,x1,y1,z)[::-1],material)

def sheet(batch,x0,y0,x1,y1,z,material,bevel=.0025):
    """Downward pan with a small folded edge; shadow joints are open onto the plenum."""
    outer=rect(x0,y0,x1,y1,z+bevel)
    face=rect(x0+bevel,y0+bevel,x1-bevel,y1-bevel,z)
    ring(batch,outer,face,material)
    batch.surface(face[::-1],material)

def slot(batch,x0,y0,x1,y1,z):
    """Six real inset vents. The perforation/louvres sit inside a physical hole in a sheet."""
    outer=rect(x0,y0,x1,y1,z)
    frame=rect(x0+.011,y0+.011,x1-.011,y1-.011,z-.001)
    throat=rect(x0+.018,y0+.018,x1-.018,y1-.018,z+.019)
    ring(batch,outer,frame,B)
    ring(batch,frame,throat,D)
    batch.surface(throat[::-1],D)
    pitch=.035
    n=int((x1-x0-.07)/pitch)
    for i in range(n):
        x=(x0+x1)/2+(i-(n-1)/2)*pitch
        batch.surface([(x-.007,y0+.023,z+.014),(x-.007,y1-.023,z+.014),
                       (x+.006,y1-.023,z+.004),(x+.006,y0+.023,z+.004)],A)

def pane(batch,x0,y0,x1,y1,z,vent):
    if not vent:
        underside(batch,x0,y0,x1,y1,z,R)
        return
    cx,cy=(x0+x1)/2,(y0+y1)/2
    xa,xb=cx-.53,cx+.53
    ya,yb=cy-.235,cy+.235
    cover=rect(x0,y0,x1,y1,z)
    ring(batch,cover,rect(xa,ya,xb,yb,z),R)
    slot(batch,xa,ya,xb,yb,z)

roof=Batch('ARCH_ROOF_SLAB',.65)
mounts=Batch('ARCH_ROOF_BEAMS',.65)
front=Batch('WB018_CEIL_BAND_FRONT')
gallery=Batch('WB018_ROOF_LIGHT_BANDS_COOL')
optic=Batch('CEIL_L_01',8.05)
TOP=7.534
x0,x1=-14.3,14.3
first,last=-.3,44.3
outside=rect(x0,first,x1,last,9.55)
roof.surface(outside,A)
ring(roof,outside,rect(x0,first,x1,last,7.315),A)

def perimeter(y0,y1):
    # Outer fascia, a 60 mm shallow tread, a concealed lamp, and the broad inner reflector.
    # All faces share a rolled section running around the room, independent of the sheet layout.
    section=[(0,7.315,A),(.195,7.315,A),(.217,7.331,A),(.217,7.379,A),
             (.233,7.383,A),(.449,7.383,A),(.477,7.404,A),(.477,7.426,A),
             (.583,7.445,L),(.618,7.493,A),(.675,TOP,R)]
    prev=None
    for d,z,material in section:
        outline=rect(x0+d,y0+d,x1-d,y1-d,z)
        if prev is not None:
            if y0==first and material==L:
                # The short approach diffuser gets the original light donor. Both meshes
                # share boundary vertices in world space and own disjoint source faces.
                for i in range(1,4):
                    j=(i+1)%4
                    roof.surface([prev[i],outline[i],outline[j],prev[j]],material)
                xa,xb=-8,8
                for left,right,batch,mat in [(None,xa,roof,material),(xa,xb,front,'M18_BAND_COOL'),(xb,None,roof,material)]:
                    lo=prev[0] if left is None else (left,prev[0][1],prev[0][2])
                    li=outline[0] if left is None else (left,outline[0][1],outline[0][2])
                    ri=outline[1] if right is None else (right,outline[1][1],outline[1][2])
                    ro=prev[1] if right is None else (right,prev[1][1],prev[1][2])
                    batch.surface([lo,li,ri,ro],mat)
            else:
                ring(roof,prev,outline,material)
        prev=outline
    # Large satin panels; irregular lap rhythm around the casino and upper gallery.
    bounds_x=np.linspace(x0+.675,x1-.675,7)
    n=4 if y1<20 else 5
    bounds_y=np.linspace(y0+.675,y1-.675,n+1)
    for i,(a,b) in enumerate(zip(bounds_x,bounds_x[1:])):
        for j,(u,v) in enumerate(zip(bounds_y,bounds_y[1:])):
            vents={(0,0),(4,0),(5,2)} if y1<20 else {(1,1),(5,1),(4,3)}
            pane(roof,a,u,b,v,TOP,(i,j) in vents)
    # Continuous matte plenum cap occludes the higher services behind seams and grilles.
    # It is above all visible trim (44 mm clear), has no metallic reflection or bright rim.
    underside(roof,x0,y0,x1,y1,TOP+.063,D)

perimeter(first,19.80)
perimeter(19.80,last)

def rose(x,y):
    # 112-sided turned bronze canopy. Five microgrooves catch the light across its shallow bowl.
    points=[(.824,TOP),(.824,TOP-.018),(.818,TOP-.030),(.804,TOP-.038),(.765,TOP-.040),
            (.746,TOP-.060),(.711,TOP-.070),(.665,TOP-.078),(.57,TOP-.09),(.47,TOP-.105),
            (.355,TOP-.116),(.258,TOP-.122),(.214,TOP-.126),(.203,TOP-.138),(.175,TOP-.143),
            (.155,TOP-.144),(.125,TOP-.158),(.095,TOP-.165),(.060,TOP-.166)]
    rows=[]
    for a,b in zip(points,points[1:]):
        rows.append(a)
        if .25<a[0]<.75:
            r=(a[0]+b[0])*.5;z=(a[1]+b[1])*.5
            rows.extend([(r+.0025,z),(r,z+.0018),(r-.0025,z)])
    rows.append(points[-1])
    prev=None
    for index,(r,z) in enumerate(rows):
        circle=open_ring(mounts,x,y,r,z,112)
        if prev:ring(mounts,prev,circle,G if index not in (1,5) else B)
        prev=circle
    # Narrow annular ferrule, the existing pendant stem runs through its inner hole.
    ring(mounts,prev,open_ring(mounts,x,y,.048,TOP-.159,112),B)
for x,y in CENTRES:rose(x,y)

# Keep five independently selectable parts per fitting in the Blender file. Only
# the distributable mesh joins them to the original roof entity during export.
families=('Rolled bronze chassis','Cast end caps','Prismatic honey optics','Angled louvres','Ceiling shoes and socket heads')
stage_objects=[]
for index,(cx,cy,length) in enumerate(STAGE_BARS,1):
    group=bpy.data.collections.new('Stage optical array - unit %02d'%index)
    scene.collection.children.link(group)
    batches=[Batch('Stage %02d - %s'%(index,part),.65) for part in families]
    stage_fixture.create(batches,cx,cy,length,TOP)
    for part in batches:
        ob=part.finish();group.objects.link(ob);scene.collection.objects.unlink(ob)
        stage_objects.append(ob)

def recess(batch,cx,cy,height):
    prev=open_ring(batch,cx,cy,.119,height+.003,48)
    for rad,h,material in [(.118,0,B),(.114,-.002,G),(.106,-.003,G),(.098,-.003,B),
                           (.085,.007,B),(.075,.016,G),(.062,.020,B)]:
        curr=open_ring(batch,cx,cy,rad,height+h,48)
        ring(batch,prev,curr,material);prev=curr
    batch.surface(prev[::-1],'WB015_M_OPAL_WHITE')
# Roof panels are opaque; expose the optics at the panel surface, directly below the cone opening.
recess(optic,0,0,TOP-.024)

# Flush soffit panels behind the existing bridge, between the four genuine deck bays and fascia beams.
for sign in (-1,1):
    for u,v in [(22.76,26.64),(27.16,32.24),(32.76,37.84),(38.36,43.44)]:
        for center,w in [(9.475,1.81),(12.17,3.21)]:
            cx=sign*center;a,b=cx-w/2,cx+w/2
            outer=rect(a,u,b,v,3.247)
            inner=rect(a+.09,u+.09,b-.09,v-.09,3.279)
            ring(gallery,outer,inner,B)
            inset=rect(a+.115,u+.115,b-.115,v-.115,3.286)
            ring(gallery,inner,inset,A)
            underside(gallery,a+.115,u+.115,b-.115,v-.115,3.286,A)
            # A single lateral cove per soffit, its tilted baffle shields the LED.
            if center==9.475:
                edge=a+.072 if sign==1 else b-.072
                underside(gallery,edge-.022,u+.12,edge+.022,v-.12,3.261,'M18_BAND_COOL_DIM')
for b in (roof,mounts,optic,front,gallery):b.finish()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Sapphire interior ceiling.blend'))
bpy.ops.object.select_all(action='DESELECT')
export_roof=bpy.data.objects['ARCH_ROOF_SLAB'];export_roof.select_set(True)
for ob in stage_objects:ob.select_set(True)
bpy.context.view_layer.objects.active=export_roof
bpy.ops.object.join()
bpy.ops.export_scene.gltf(filepath=str(ROOT/'ceiling-parts.glb'),export_format='GLB',export_apply=True,
                          export_normals=True,export_tangents=True,export_texcoords=True)
