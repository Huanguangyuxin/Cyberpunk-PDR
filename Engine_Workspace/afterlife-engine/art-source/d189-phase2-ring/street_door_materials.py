"""Isolated surface bindings for the street vestibule slab, door leaf and vision pocket."""
from pathlib import Path

import bpy

FOLDER=Path(__file__).with_name('sapphire-street-finishes')


def _surface(label,color,metal,rough):
    mat=bpy.data.materials.new('Street | '+label)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1.)
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1.)
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=rough
    return mat,shader


def _texture(mat,name,raw=False):
    image=bpy.data.images.load(str(FOLDER/(name+'.png')),check_existing=True)
    image.colorspace_settings.name='Non-Color' if raw else 'sRGB'
    if not image.packed_file:image.pack()
    node=mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.label=name
    node.image=image
    return node.outputs['Color']


def _layered(label, prefix, normal, color, metal, rough, scale, albedo=None):
    mat,shader=_surface(label,color,metal,rough)
    tree=mat.node_tree
    tree.links.new(_texture(mat,albedo or prefix+'-albedo'),shader.inputs['Base Color'])
    split=tree.nodes.new('ShaderNodeSeparateColor')
    tree.links.new(_texture(mat,prefix+'-orm',True),split.inputs['Color'])
    tree.links.new(split.outputs['Green'],shader.inputs['Roughness'])
    tree.links.new(split.outputs['Blue'],shader.inputs['Metallic'])
    nm=tree.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value=scale
    tree.links.new(_texture(mat,normal,True),nm.inputs['Color'])
    tree.links.new(nm.outputs['Normal'],shader.inputs['Normal'])
    return mat


def threshold_basalt():
    return _layered('Threshold basalt','threshold-basalt','threshold-basalt-normal',
                    (.10,.11,.12),0.,.33,.82)


def leaf_finishes():
    blade=_layered('Folded blade','folded-blade','metal-normal',(.10,.11,.12),.72,.37,.63)
    edge=_layered('Milled fold','milled-fold','metal-normal',(.147,.142,.137),
                  .83,.235,.20,albedo='metal-albedo')
    pocket,shader=_surface('Sight well',(.067,.083,.10),.37,.42)
    image=_texture(pocket,'sight-well-back')
    # The cavity has a low base of bounced light. It remains distinctly deeper
    # than the front plate and separate from the thin, reflective viewing glass.
    pocket.node_tree.links.new(image,shader.inputs['Base Color'])
    pocket.node_tree.links.new(image,shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value=.105
    return {'Folded blade':blade,'Milled fold':edge,'Sight well':pocket}
