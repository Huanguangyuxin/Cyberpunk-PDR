"""Shared original stone textures and conforming high-relief panel meshes."""
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

MAPS_DIR = Path(__file__).with_name('relief_maps')


def stone_material(material, maps):
    label = 'HH carved basalt'
    def image(file, suffix, raw=False):
        img = bpy.data.images.load(str(MAPS_DIR / file), check_existing=False)
        img.name = label+suffix
        img.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'
        img.pack()
        return img
    maps[label] = image('mineral-base.png', '')
    result = material('VIP carved basalt', (.19,.12,.08), texture=label)
    nodes, links = result.node_tree.nodes, result.node_tree.links
    shader = nodes.get('Principled BSDF')
    def attach(file, suffix, raw):
        node = nodes.new('ShaderNodeTexImage')
        node.image = image(file, suffix, raw)
        node.extension = 'CLIP'
        return node.outputs['Color']
    normal = nodes.new('ShaderNodeNormalMap')
    links.new(attach('engraving-normal.png',' normal',True),normal.inputs['Color'])
    links.new(normal.outputs['Normal'], shader.inputs['Normal'])
    surface = nodes.new('ShaderNodeSeparateColor')
    links.new(attach('honed-surface.png',' surface',True),surface.inputs['Color'])
    links.new(surface.outputs['Green'],shader.inputs['Roughness'])
    links.new(surface.outputs['Blue'],shader.inputs['Metallic'])
    links.new(attach('jamb-bounce.png',' fixed indirect',False), shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value=1.
    shader.inputs['Specular IOR Level'].default_value=.33
    with np.load(MAPS_DIR/'plate-geometry.npz') as geometry:
        registers = [(geometry['verts'+str(i)],geometry['faces'+str(i)]) for i in range(3)]
    return result, registers


def local_stone_mesh(key, order, outward_y, width, height, registers, material):
    positions=[]; uvs=[]; faces=[]
    offset=0
    for row,source in enumerate(order):
        coords,triangles=registers[source]
        u,v,elevation=coords.T
        positions.append(np.column_stack((width*(u-.5), outward_y*(.012+elevation), height*(1-(row+v)/3))))
        uvs.append(np.column_stack((u,1-(source+v)/3)))
        if outward_y < 0: triangles=triangles[:,::-1]
        faces.append(triangles+offset)
        offset+=len(u)
    positions=np.concatenate(positions).astype(np.float32)
    faces=np.concatenate(faces).astype(np.int32)
    uv=np.concatenate(uvs).astype(np.float32)
    mesh=bpy.data.meshes.new(key)
    mesh.vertices.add(len(positions))
    mesh.vertices.foreach_set('co',positions.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.update(calc_edges=True)
    layer=mesh.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',uv[faces.ravel()].ravel())
    mesh.materials.append(material)
    return mesh


def sculpted_face(name, center, normal, tangent, width, height, registers, material, collection, names):
    # The source panel lives in the X/Z plane. A proper rigid rotation places
    # it against any of the four jambs without reflecting the normal map.
    up=Vector((0,0,1))
    x_axis=Vector(tangent)
    y_axis=up.cross(x_axis)
    signed_direction=y_axis.dot(Vector(normal))
    if abs(abs(signed_direction)-1.) > 1e-6:
        raise ValueError('Stone frame must have a horizontal orthonormal tangent and normal')
    outward_y=1 if signed_direction>0 else -1
    variant=int(name.rsplit('_',1)[1])%3
    order=((0,1,2),(1,2,0),(2,0,1))[variant]
    mesh_key=f'P2R_VIP_STONE_REGISTER_{variant}_{width:g}x{height:g}_Y{outward_y}'
    mesh=bpy.data.meshes.get(mesh_key)
    if mesh is None:
        mesh=local_stone_mesh(mesh_key,order,outward_y,width,height,registers,material)
    elif len(mesh.materials)!=1 or mesh.materials[0]!=material:
        raise ValueError('Stone instance and source must share the same material')
    key='P2R_VIP_'+name+'_CARVING'
    obj=bpy.data.objects.new(key,mesh)
    collection.objects.link(obj)
    frame=Matrix((x_axis,y_axis,up)).transposed().to_4x4()
    frame.translation=Vector(center)
    obj.matrix_world=frame
    names.append(key)
    return obj
