"""Render isolated inspection views from the saved editable .blend (Cycles CPU)."""
from pathlib import Path
import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent
VIEWS = OUT / 'views'
VIEWS.mkdir(exist_ok=True)
module = bpy.data.objects['D189 Stage Side Booth Module']
table = bpy.data.objects['D189 Stage Side Booth Table']
scene = bpy.context.scene

scene.world = bpy.data.worlds.new('Studio dark')
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.055, .058, .068, 1)
bg.inputs[1].default_value = .6


# Keep the v2 studio rig and camera framing registered with the enlarged plan.
# Only X/Y move; all light heights and camera elevations stay in real metres.
PLAN_X, PLAN_Y = 1.20, 1.08
def plan(p):
    return (p[0] * PLAN_X, p[1] * PLAN_Y, p[2])


def area(name, pos, power, colour, size, target=(1.0, 1.3, .7)):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy = power
    light.color = colour
    light.shape = 'RECTANGLE'
    light.size = size[0]
    light.size_y = size[1]
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = plan(pos)
    obj.rotation_euler = (Vector(plan(target)) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj


# The first pass used a very hot four-light rig; AgX lifted the burgundy leather
# into salmon and blew the bronze out to champagne.  Match the reference's dark
# studio instead so the isolated views read like the in-engine club lighting.
area('Key warm', (4.4, -1.0, 3.2), 430, (1, .72, .45), (4, 4))
area('Fill cool', (-2.0, 3.6, 2.4), 250, (.55, .68, 1), (4, 4))
area('Top soft', (1.2, 1.3, 4.2), 330, (1, .93, .84), (5, 5))
area('Toe bounce', (3.4, 1.3, .55), 85, (1, .48, .18), (3, 1.2))

cam_data = bpy.data.cameras.new('Inspection')
camera = bpy.data.objects.new('Inspection', cam_data)
scene.collection.objects.link(camera)
scene.camera = camera
cam_data.clip_start = .02

scene.render.engine = 'CYCLES'
scene.cycles.samples = 20
scene.cycles.use_denoising = True
scene.render.resolution_x = 1100
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 92
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -.25

VIEWSpec = [
    ('01_module_front_no_table', (4.75, 1.30, 1.62), (1.02, 1.30, .62), 42, False),
    ('02_module_three_quarter_no_table', (4.15, -1.55, 1.85), (1.02, 1.20, .62), 40, False),
    ('03_module_reverse', (-2.35, 1.30, 1.78), (.72, 1.30, .70), 40, False),
    ('04_module_with_table', (4.05, 1.30, 1.50), (1.05, 1.30, .60), 44, True),
    ('05_screen_backrest_seam', (2.55, 1.32, 1.52), (.34, 1.32, 1.05), 66, False),
    ('06_toe_light_close', (3.10, 1.30, .56), (1.20, 1.30, .16), 60, False),
    ('07_top_oblique', (3.05, 4.20, 2.75), (1.02, 1.30, .55), 40, True),
]
for name, eye, target, lens, with_table in VIEWSpec:
    table.hide_render = not with_table
    camera.location = plan(eye)
    camera.rotation_euler = (Vector(plan(target)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens
    scene.render.filepath = str(VIEWS / (name + '.jpg'))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name, flush=True)
table.hide_render = False
print('DONE', flush=True)
