"""Reopen the accepted masters. Keep unrelated authoring objects and maps untouched."""
from pathlib import Path
import os,bpy,runpy
src=Path(__file__).resolve().parent.parent
out=Path(os.environ['PDR_STAGE'])
base=Path(os.environ['PDR_ORIGINAL'])
for name,script,method,title in [
 ('PDR-Step2-Sapphire-Foyer','pdr-step2-sapphire-foyer/truss_saddles.py','replace','PDR-Step2-Sapphire-Foyer'),
 ('D189-hall-fittings','hall-redesign/stage_wings.py','fit_shoes','D189-Hall-Fittings')]:
    bpy.ops.wm.open_mainfile(filepath=str(base/(name+'.blend')))
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    runpy.run_path(str(src/script))[method](scene if method=='fit_shoes' else scene.objects['SF_BRIDGE_TRUSS'])
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')))
    if os.getenv('PDR_PREVIEW'):continue
    bpy.ops.object.select_all(action='DESELECT')
    for ob in scene.objects:ob.select_set(ob.name=='SF_BRIDGE_TRUSS' or ob.name.startswith('Fan blade '))
    bpy.ops.export_scene.gltf(use_selection=True,filepath=str(out/(title+'.glb')),export_format='GLB',export_yup=True,export_apply=True,export_tangents=True)
