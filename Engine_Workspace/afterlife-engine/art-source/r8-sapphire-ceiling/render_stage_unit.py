"""Open the authored assembly and render its original optics plus a longitudinal section."""
from pathlib import Path
import bpy,bmesh,sys
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=bpy.context.scene
unit=bpy.data.collections['Stage optical array - unit 03']
shown=list(unit.objects)
points=[o.matrix_world@v.co for o in shown for v in o.data.vertices]
cx=(max(p.x for p in points)+min(p.x for p in points))/2
cy=(max(p.y for p in points)+min(p.y for p in points))/2
top=max(p.z for p in points)
def at(dx,dy,dz):return Vector((cx+dx,cy+dy,top+dz))
for o in s.objects:
    if o not in shown:o.hide_render=True
def aim(o,p):o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,position,target,color,energy,width,height):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='RECTANGLE';d.size=width;d.size_y=height;d.color=color
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=position;aim(o,target)
area('Large soft interior return',at(1.9,-.5,-1.6),at(0,0,-.1),(1,.76,.44),68,2.8,1.5)
area('Blue sky spill',at(-1.2,.7,-.55),at(0,0,-.1),(.48,.64,1),28,1,3.0)
area('Copper arris highlight',at(.24,2.0,-.4),at(0,0,-.1),(1,.53,.23),54,.22,2.1)
s.world=bpy.data.worlds.new('Neutral dim architectural fill');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.11,.12,.15,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.32
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.device='CPU'
s.render.resolution_x=1320;s.render.resolution_y=770;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.render.film_transparent=False;s.view_settings.exposure=-.35
cam=bpy.data.cameras.new('Optical assembly review');ob=bpy.data.objects.new('Optical assembly review',cam);s.collection.objects.link(ob);s.camera=ob;cam.lens=40
ob.location=at(2.75,-2.2,-1.85);aim(ob,at(0,-.10,-.12))
s.render.filepath=str(out/'舞台格栅灯_高模斜下近摄.png');bpy.ops.render.render(write_still=True)
# Clip the aisle-facing half along its length, through the optical block. Other
# uncut components remain at their installed position and provide a depth cue.
for o in shown:
    bm=bmesh.new();bm.from_mesh(o.data)
    plane_x=cx+.055
    p=o.matrix_world.inverted()@Vector((plane_x,cy,top))
    result=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                   plane_co=p,plane_no=Vector((1,0,0)),clear_outer=True,dist=.000001)
    bm.to_mesh(o.data);bm.free();o.data.update()
# Crop the centre cells to show the space from the prism face to the lower louvre lip.
cam.lens=60
ob.location=at(1.65,.82,-.72);aim(ob,at(-.02,-.15,-.105))
s.render.filepath=str(out/'舞台格栅灯_真实纵剖特写.png');bpy.ops.render.render(write_still=True)
