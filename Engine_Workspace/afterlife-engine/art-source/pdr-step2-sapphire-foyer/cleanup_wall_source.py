"""Keep editable fittings sources in sync with the R8 physical wall retirement."""
from pathlib import Path
import re
import runpy
import bpy
import bmesh

rules=runpy.run_path(str(Path(__file__).with_name('retire_wall_finishes.py')))

def cleanup(asset):
    remove=rules['TARGETS'][asset]
    for ob in list(bpy.context.scene.objects):
        canonical=re.sub(r'\.\d{3}$','',ob.name)
        if canonical in remove:
            bpy.data.objects.remove(ob,do_unlink=True)
        elif asset=='D189-Rear-Finishes' and canonical=='Garnet glazed running bond':
            mesh=ob.data
            bm=bmesh.new();bm.from_mesh(mesh)
            discard=[f for f in bm.faces if not all(
                (p:=ob.matrix_world@v.co).x>7 and p.z<.02 for v in f.verts)]
            bmesh.ops.delete(bm,geom=discard,context='FACES')
            if bm.faces:
                bm.to_mesh(mesh);ob.name=rules['APRON'];mesh.name=rules['APRON']
            else:
                bpy.data.objects.remove(ob,do_unlink=True)
            bm.free()
    bpy.ops.outliner.orphans_purge(do_recursive=True)

if __name__=='__main__':
    label={'D189-hall-fittings':'D189-Hall-Fittings','D189-rear-finishes':'D189-Rear-Finishes'}[Path(bpy.data.filepath).stem]
    cleanup(label);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
