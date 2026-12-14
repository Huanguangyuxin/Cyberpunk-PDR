"""Blender 5.x: six installed east-bar stools use one mesh and the original three finishes.
Run Blender --background --python this_file. Dimensions in metres, floor origin at z=0.
"""
from pathlib import Path
import os
import json
import math
import struct
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT.parent.parent / 'assets'
MODEL = 'PDR-R8-Bar-Stool'
MATERIALS = ('M_STEEL_BLACK', 'M_CHROME', 'M_LEATHER_WINE')
T = 2 * math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.preferences.filepaths.save_version = 0


def original_materials():
    """Pack exactly the albedo, ORM and normal images already resident in the hall, for author preview."""
    materials = []
    with (ASSETS / 'Club_Upper_WB015_bcf6514f.glb').open('rb') as glb, TemporaryDirectory() as temp:
        glb.seek(12)
        size, _ = struct.unpack('<II', glb.read(8))
        doc = json.loads(glb.read(size))
        start = glb.tell() + 8
        for name in MATERIALS:
            desc = next(m for m in doc['materials'] if m['name'] == name)
            mat = bpy.data.materials.new(name)
            if bpy.app.version < (5,0,0): mat.use_nodes = True
            nodes = mat.node_tree.nodes
            links = mat.node_tree.links
            bsdf = nodes.get('Principled BSDF')
            pbr = desc['pbrMetallicRoughness']
            bsdf.inputs['Base Color'].default_value = pbr.get('baseColorFactor', [1,1,1,1])
            for field, index in [('Albedo', pbr.get('baseColorTexture')), ('ORM', pbr.get('metallicRoughnessTexture')), ('Normal', desc.get('normalTexture'))]:
                if index is None:
                    continue
                image = doc['images'][doc['textures'][index['index']]['source']]
                view = doc['bufferViews'][image['bufferView']]
                glb.seek(start + view.get('byteOffset', 0))
                path = Path(temp) / (image['name'] + '.png')
                path.write_bytes(glb.read(view['byteLength']))
                tex = nodes.new('ShaderNodeTexImage')
                tex.label = field
                tex.image = bpy.data.images.load(str(path))
                if field != 'Albedo':
                    tex.image.colorspace_settings.name = 'Non-Color'
                tex.image.pack()
                if field == 'Albedo':
                    links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
                elif field == 'Normal':
                    normal = nodes.new('ShaderNodeNormalMap')
                    links.new(tex.outputs['Color'], normal.inputs['Color'])
                    links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
                else:
                    channels = nodes.new('ShaderNodeSeparateColor')
                    links.new(tex.outputs['Color'], channels.inputs[0])
                    links.new(channels.outputs['Green'], bsdf.inputs['Roughness'])
                    links.new(channels.outputs['Blue'], bsdf.inputs['Metallic'])
            materials.append(mat)
    return materials


materials = original_materials()


def surface(name, verts, faces, face_uvs, slot):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name='Upholstery and metal scale')
    for poly, coords in zip(mesh.polygons, face_uvs):
        poly.use_smooth = True
        for loop, coord in zip(poly.loop_indices, coords):
            uv.data[loop].uv = coord
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(materials[slot])
    return obj


def spun(name, profile, slot, count, closed=False, tailored=False):
    # Rows follow the outside profile from underside to upper face. Planar pole caps
    # use the actual centre, avoiding a disk of coincident vertices and UV tangents.
    verts, faces, uvs, rows = [], [], [], []
    length = [0.]
    for j, (r, z) in enumerate(profile):
        if j:
            length.append(length[-1] + math.dist(profile[j-1], (r,z)))
        row = []
        for i in range(count if r else 1):
            a = i * T / count
            # Twelve broad upholstered gores draw in at the side. The pull fades
            # out toward the centre so the standing view reads as one cushion.
            pull = ((1 + math.cos(12*a)) * .5)**3 if tailored else 0
            side = max(0., 1 - abs(z-.702)/.051)
            petal = max(0., 1 - abs(r-.168)/.105)
            radius = r - .00082 * pull * side**2
            height = z - .0035 * pull * petal**2 * max(0,1-abs(z-.748)/.011) if tailored and z>.737 else z
            row.append(len(verts))
            verts.append((radius*math.cos(a), radius*math.sin(a), height))
        rows.append(row)
    for j in range(len(rows) if closed else len(rows)-1):
        k = (j+1)%len(rows)
        ra, rb = rows[j], rows[k]
        for i in range(count):
            n = (i+1)%count
            q = [ra[i%len(ra)], ra[n%len(ra)], rb[n%len(rb)], rb[i%len(rb)]]
            v0, v1 = length[j], (length[k] if k else length[-1] + math.dist(profile[-1],profile[0]))
            # Use planar coordinates on horizontal caps and crowned seat surfaces;
            # otherwise scale circumference and meridian equally in physical metres.
            flat = abs(profile[k][1]-profile[j][1]) < abs(profile[k][0]-profile[j][0])*.6
            def uv_at(index, fraction, v):
                x,y,_ = verts[index]
                return (.5+x/.35,.5+y/.35) if flat else (fraction*max(.1, T*max(r for r,z in profile))/.35, v/.35)
            coords=[uv_at(q[0],i/count,v0),uv_at(q[1],(i+1)/count,v0),uv_at(q[2],(i+1)/count,v1),uv_at(q[3],i/count,v1)]
            unique = list(dict.fromkeys(q))
            faces.append(unique)
            uvs.append([coords[q.index(idx)] for idx in unique])
    return surface(name, verts, faces, uvs, slot)


def ellipse_ring(name, radius, z, rx, rz, slot, count, sides=8):
    profile = [(radius+rx*math.cos(T*j/sides), z+rz*math.sin(T*j/sides)) for j in range(sides)]
    return spun(name, profile, slot, count, closed=True)


def arm(name, angle, config, density):
    """Vertical planes carry rising sculpted struts. Cross sections taper at the rim."""
    verts, faces, uvs = [], [], []
    radial=Vector((math.cos(angle),math.sin(angle),0))
    circum=Vector((-radial.y,radial.x,0))
    up=Vector((0,0,1))
    n = 8*density
    for j,(r,h,w,thick) in enumerate(config):
        a,b = config[max(0,j-1)],config[min(len(config)-1,j+1)]
        normal = (up*(b[0]-a[0])-radial*(b[1]-a[1])).normalized()
        for i in range(n):
            phi = i*T/n
            point = radial*r + up*h + circum*(w*math.cos(phi)) + normal*(thick*math.sin(phi))
            verts.append(tuple(point))
    for j in range(len(config)-1):
        for i in range(n):
            ix=(i+1)%n
            faces.append((j*n+i,j*n+ix,(j+1)*n+ix,(j+1)*n+i))
            uvs.append(((i/n,j/10),((i+1)/n,j/10),((i+1)/n,(j+1)/10),(i/n,(j+1)/10)))
    for j in (0,len(config)-1):
        indices = list(range(j*n,(j+1)*n))
        if j == 0: indices.reverse()
        faces.append(indices)
        uvs.append([(.5+.2*math.cos(i*T/n),.5+.2*math.sin(i*T/n)) for i in indices])
    return surface(name,verts,faces,uvs,1)


def make_stool(density):
    n=36*density
    spun('01 Floating bell / spun steel', [(0,0),(.183,0),(.190,.003),(.192,.010),(.191,.015),(.181,.020),(.149,.024),(.122,.029),(.100,.039),(.079,.057),(.062,.082),(.054,.106),(.051,.130),(.048,.166),(.047,.209),(.047,.219),(0,.219)], 0,n)
    ellipse_ring('02 Rolled nickel shoe at bell lip',.189,.014,.0035,.0034,1,n)
    spun('03 Machined swivel spindle',[(0,.206),(.046,.206),(.050,.212),(.051,.222),(.049,.230),(.045,.235),(.040,.263),(.0365,.326),(.0335,.444),(.035,.534),(.040,.583),(.049,.602),(.055,.609),(.055,.617),(0,.617)],1,n)
    spun('04 Footrail boss',[(0,.22),(.048,.22),(.052,.227),(.052,.248),(.048,.257),(.043,.262),(0,.262)],0,n)
    ellipse_ring('05 Raised footrail / rolled oval section',.182,.301,.011,.009,1,n,10)
    for i in range(4):
        arm(f'06.{i+1} Curved forged footrail bracket',T*i/4,[(.048,.239,.016,.009),(.065,.244,.015,.009),(.099,.257,.011,.007),(.137,.275,.009,.0065),(.160,.288,.008,.006),(.181,.300,.009,.0065)],density)
    spun('07 Flared pressed pan and swivel bearing',[(0,.601),(.046,.601),(.055,.607),(.060,.619),(.080,.628),(.120,.637),(.168,.642),(.191,.647),(.202,.653),(.204,.658),(.203,.667),(.192,.672),(0,.672)],0,n)
    ellipse_ring('08 Rolled edge / swivel pan',.204,.657,.0035,.0035,1,n)
    # Upper bead belongs to the cushion. Distinct, restrained rounded channel
    # shoulders and broad compressed crown give it visible volume at player height.
    n=48*density
    # The two welt centrelines meet the tangent shoulders at 678 and 737 mm.
    spun('09 Wine leather / tailored cushion',[(0,.672),(.185,.672),(.205,.6724),(.211,.6745),
        (.2125,.678),(.2165,.687),(.2195,.705),(.2179,.720),(.215,.731),(.2099,.737),
        (.205,.7425),(.195,.748),(.174,.755),(.15,.759),(.123,.7603),
        (.087,.7588),(.053,.756),(.025,.7532),(0,.7529)],2,n,tailored=True)
    ellipse_ring('10 Lower leather welt',.2147,.678,.0033,.0031,2,n,6)
    ellipse_ring('11 Tucked upper piping',.2123,.737,.00325,.0031,2,n,6)


def select_parts():
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = sorted(bpy.context.selected_objects,key=lambda o:o.name)[0]


make_stool(density=1)
select_parts()
out_dir=Path(os.environ.get('PDR_STAGE',str(ROOT)))
bpy.ops.wm.save_as_mainfile(filepath=str(out_dir/(MODEL+'.blend')), compress=True)
if os.getenv('PDR_PREVIEW'): raise SystemExit(0)
bpy.ops.object.join()
stool = bpy.context.object
stool.name = stool.data.name = 'R8_Tailored_Swivel_Stool'
assert [m.name for m in stool.data.materials] == list(MATERIALS)
# Native MeshRenderer retains the hall's live materials. The delivery mesh only
# needs these three material-slot identities; shipping the original PNGs twice
# would load more than 11 MB for a single stool.
for mat, color, metallic, rough in zip(materials,[(.034,.030,.029),(.68,.66,.62),(.17,.043,.028)],[.68,.94,0],[.34,.28,.46]):
    mat.node_tree.nodes.clear()
    bsdf=mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value=(*color,1)
    bsdf.inputs['Metallic'].default_value=metallic
    bsdf.inputs['Roughness'].default_value=rough
    out=mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(bsdf.outputs['BSDF'],out.inputs['Surface'])
stool.modifiers.new('Triangulate support caps for tangent export','TRIANGULATE')
bpy.ops.export_scene.gltf(filepath=str((out_dir if os.getenv('PDR_STAGE') else ASSETS)/(MODEL+'.glb')),export_format='GLB',use_selection=True,
    export_apply=True,export_normals=True,export_tangents=True,export_texcoords=True,export_extras=False)
