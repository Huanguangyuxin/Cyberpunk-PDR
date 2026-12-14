"""Open in a separate Blender process. Never invoke in the user's editing process."""
import sys,bpy,traceback
from pathlib import Path
from mathutils import Vector
file=Path(bpy.data.filepath)
output=Path(sys.argv[-1])
expected={'PDR-Step2-Sapphire-Foyer':(17,(0,19.86,3),1.1),
          'D189-hall-fittings':(51,(4.6,42.23,.5),2.6),
          'PDR-HighTech-Booth':(2,(4.1,1.3,.63),4.2),
          'PDR-R8-Bar-Stool':(14,(0,0,.38),1.24)}
def done():
    try:
        bpy.ops.screen.screenshot(filepath=str(output/(file.stem+'.png')))
        print('GUI_OK',file,len(bpy.context.scene.objects))
    except Exception:traceback.print_exc()
    finally:bpy.ops.wm.quit_blender()

def inspect():
    try:
        n,location,size=expected[file.stem]
        assert len(bpy.context.scene.objects)==n and bpy.context.window is not None
        assert all(im.packed_file or Path(bpy.path.abspath(im.filepath)).exists()
            for im in bpy.data.images if im.source=='FILE' and im.users)
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.overlay.show_overlays=False
                sp.shading.color_type='MATERIAL'
                view=sp.region_3d
                view.view_location=location
                view.view_distance=size
                view.view_rotation=Vector((-.55,1,-.55) if n!=2 else (-1,.6,-.53)).to_track_quat('-Z','Y')
        bpy.app.timers.register(done,first_interval=1.4)
    except Exception:
        traceback.print_exc()
        bpy.ops.wm.quit_blender()
bpy.app.timers.register(inspect,first_interval=.6)
