"""Two native Blender joints for each continuous, reclining holographic cat."""
import math

import bpy
from mathutils import Vector


def bind_cat_neck(body, skull_pivot, turn_weights, collection):
    if len(turn_weights) != len(body.data.vertices):
        raise ValueError(f'{body.name}: missing cervical weights')
    prefix, suffix = body.name.rsplit('BODY_', 1)
    name = prefix + 'RIG_' + suffix
    chest = prefix + 'JOINT_CHEST_' + suffix
    skull = prefix + 'JOINT_SKULL_' + suffix
    armature = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, armature)
    collection.objects.link(rig)
    rig.location = body.location.copy()
    skull_offset = Vector(skull_pivot) - rig.location
    body.parent = rig
    body.location = (0, 0, 0)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        for label, pivot in ((chest, Vector((0, 0, 0))), (skull, skull_offset)):
            bone = armature.edit_bones.new(label)
            bone.head = pivot
            bone.tail = pivot + Vector((0, 0, .10))
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
    chest_group = body.vertex_groups.new(name=chest)
    skull_group = body.vertex_groups.new(name=skull)
    for index, value in enumerate(turn_weights):
        weight = float(value)
        if not math.isfinite(weight) or not 0 <= weight <= 1:
            raise ValueError(f'{body.name}: invalid cervical weight {weight}')
        if weight < 1:
            chest_group.add([index], 1 - weight, 'REPLACE')
        if weight > 0:
            skull_group.add([index], weight, 'REPLACE')
    modifier = body.modifiers.new('Weighted neck turn', 'ARMATURE')
    modifier.object = rig
    rig.select_set(False)
