"""Run only in a separate Blender process dedicated to the GUI smoke test."""
import bpy, sys
from pathlib import Path
assert not bpy.app.background
assert Path(bpy.data.filepath).name=='PDR-v56.blend'
def capture():
    w=bpy.context.window_manager.windows[0]
    assert any(a.type=='VIEW_3D' for a in w.screen.areas)
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.screenshot(filepath=str(Path(sys.argv[-1])/'blender-window.png'))
        print('GUI_OK',bpy.data.filepath,len(bpy.context.scene.objects),flush=True)
        bpy.ops.wm.quit_blender()
    return None
bpy.app.timers.register(capture,first_interval=5.0)
