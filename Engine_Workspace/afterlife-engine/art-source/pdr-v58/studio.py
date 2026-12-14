"""Render six orthographic inspection frames for each group without saving inspection rigs."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
hd='--detail' in sys.argv
out=Path(bpy.data.filepath).parent/('detail' if hd else 'checks')
out.mkdir(exist_ok=True)
s.render.engine='CYCLES'
s.cycles.samples=4;s.cycles.max_bounces=3;s.cycles.use_denoising=True
s.render.resolution_x=510;s.render.resolution_y=340;s.render.resolution_percentage=100
if hd:
    s.render.resolution_x=960;s.render.resolution_y=640
    s.cycles.samples=8;s.cycles.device='CPU'
    s.render.threads_mode='FIXED';s.render.threads=4
s.render.threads_mode='FIXED';s.render.threads=3
s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Studio');s.world.color=(.26,.26,.28)
def obj(data):
    ob=bpy.data.objects.new(data.name,data);s.collection.objects.link(ob);return ob
cam=obj(bpy.data.cameras.new('Inspection'))
cam.data.type='ORTHO';cam.data.clip_start=.004
s.camera=cam
lights=[obj(bpy.data.lights.new('Softbox','AREA')) for _ in range(3)]
clay=bpy.data.materials.new('Wire')
nd=clay.node_tree.nodes
wf=nd.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs[0].default_value=.52
mix=nd.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.58,.64,.7,1);mix.inputs[2].default_value=(.02,.021,.023,1)
clay.node_tree.links.new(wf.outputs[0],mix.inputs[0]);clay.node_tree.links.new(mix.outputs[0],nd.get('Principled BSDF').inputs['Base Color'])
for i,(pos,size,detail,zoom) in enumerate([((0,19.86,3.007),.51,(.035,19.785,2.96),.297),((4.54,42.63,.491),1.38,(4.645,42.08,.51),.61),((1.27,1.30,.70),3.19,(.54,.505,.52),1.08),((0,0,.38),1.26,(.055,-.177,.708),.48)]):
    if i!=int(sys.argv[-1]):continue
    if i==1:pos=(4.402,42.19,.50);size=.98;detail=(4.56,42.17,.519);zoom=.42
    if i==2:pos=(4.47,1.3,.70);detail=(3.89,.53,.49);size=3.82
    if hd and i==2:size=3.68
    for o in s.objects:
        if o.type!='MESH':continue
        o.hide_render=not (o.name=='SF_BRIDGE_TRUSS' if i==0 else o.name.startswith('Fan blade') if i==1 else o.name=='D189 Stage Side Booth Module' if i==2 else True)
    for j,offset in enumerate([(0,-1,.13),(.96,-.13,.23),(.64,-1,.52),(0,1,.19),(.86,-.46,.27),(.66,-1,.72)]):
        p=Vector(detail if j==4 else pos);width=zoom if j==4 else size
        if i==1 and j==3:p=Vector((4.63,42.28,.5));width=3.5
        ori=lambda v:Vector((-v[1],v[0],v[2]) if i==2 else v)
        def place(ob,v):
            d=ori(v)*width
            ob.location=p+d;ob.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        place(cam,Vector(offset).normalized()*1.55)
        cam.data.ortho_scale=width
        if i==0:cam.data.clip_end=width*2.4
        else:cam.data.clip_end=50
        for k,(l,v) in enumerate(zip(lights,[(-.8,-.8,1.35),(1.2,.5,.72),(.3,-1,.25)])):
            place(l,v);l.data.energy=[45,68,14][k]*width**2;l.data.size=width*[1.25,.44,.75][k]
        s.view_layers[0].material_override=clay if j==5 else None
        s.render.filepath=str(out/('%d-%d.png'%(i,j)))
        bpy.ops.render.render(write_still=True)
