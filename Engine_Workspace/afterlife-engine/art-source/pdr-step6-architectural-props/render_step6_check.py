"""Quick Cycles multi-angle studio inspection of PDR-Step6-Architectural-Props.blend."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

BLEND = Path(__file__).resolve().parent / 'PDR-Step6-Architectural-Props.blend'
OUT_DIR = Path('/Users/arkliang/.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5')

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'METAL'
prefs.get_devices()
for d in prefs.devices:
    d.use = True
scene.cycles.device = 'GPU'
scene.cycles.samples = 36
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = 0.6

world = bpy.data.worlds.new('StudioCheckWorld')
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.04, 0.048, 0.062, 1.0)
bg.inputs['Strength'].default_value = 1.4
scene.world = world

cam_data = bpy.data.cameras.new('CheckCam')
cam_data.lens = 35.0
cam_obj = bpy.data.objects.new('CheckCam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj


def add_key_light(name, loc, energy, color=(1.0, 0.90, 0.78), size=1.8):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.color = color
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    scene.collection.objects.link(lo)
    return lo


def look_at(obj, eye, target):
    obj.location = Vector(eye)
    direction = Vector(target) - Vector(eye)
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


# Remember: Blender Z-up = (ex, -ez, ey)!
def e2b(ex, ey, ez):
    return (ex, -ez, ey)


# 1. Street Vestibule & Arrival Fan-Relief Panels (`Engine eye=(0, 1.60, 4.10) -> target=(1.8, 1.45, 6.2)`)
l1 = add_key_light('VestKey', e2b(-1.0, 2.5, 4.6), 180.0, (1.0, 0.85, 0.68), 1.6)
look_at(l1, e2b(-1.0, 2.5, 4.6), e2b(2.2, 1.4, 5.8))
look_at(cam_obj, e2b(-1.35, 1.55, 4.15), e2b(2.25, 1.48, 5.85))
scene.render.filepath = str(OUT_DIR / 'blender_step6_check_01_vestibule.png')
bpy.ops.render.render(write_still=True)

# 2. Suite Automatic Door Leaf (`centered at origin`) + Stage Motor Mount (`move temporarily for studio turntable check`)
door = bpy.data.objects['S6_SUITE_DOOR_LEAF']
mount_s = bpy.data.objects['S6_MIRROR_MOUNT_STAGE']
d8 = bpy.data.objects['S6_HOLO_DIGIT_8']
mount_s.location = e2b(0.0, -0.35, 0.85)
d8.location = e2b(0.0, 0.25, 0.85)
d8.scale = (6.0, 6.0, 6.0)
l2 = add_key_light('DoorKey', e2b(-1.6, 0.8, 1.1), 160.0, (0.92, 0.96, 1.0), 1.5)
look_at(l2, e2b(-1.6, 0.8, 1.1), e2b(0.0, 0.1, 0.2))
look_at(cam_obj, e2b(-1.65, 0.22, 0.95), e2b(0.0, 0.05, 0.25))
scene.render.filepath = str(OUT_DIR / 'blender_step6_check_02_door_mounts_digits.png')
bpy.ops.render.render(write_still=True)

# 3. Bar Illuminated Backbar, Stainless Prep Island & Copper Shaker / Crystal Flasks
l3 = add_key_light('BarKey', e2b(10.1, 2.1, -6.2), 260.0, (1.0, 0.88, 0.74), 2.2)
look_at(l3, e2b(10.1, 2.1, -6.2), e2b(12.6, 1.25, -7.8))
look_at(cam_obj, e2b(10.25, 1.48, -6.10), e2b(12.65, 1.22, -8.25))
scene.render.filepath = str(OUT_DIR / 'blender_step6_check_03_bar_backbar_tools.png')
bpy.ops.render.render(write_still=True)
print('Rendered 3 Blender Cycles check images.')
