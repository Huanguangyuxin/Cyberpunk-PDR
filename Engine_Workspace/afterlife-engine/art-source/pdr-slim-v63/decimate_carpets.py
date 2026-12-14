import bpy
import os

glb_path = os.path.abspath("assets/PDR_Carpets_D113.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)

meshes = [obj for obj in bpy.data.objects if obj.type == 'MESH']
before_tris = 0
after_tris = 0

for obj in meshes:
    mesh = obj.data
    tris = sum(len(p.vertices) - 2 for p in mesh.polygons)
    before_tris += tris
    # Borders need slightly higher relative density to preserve braided corners; flat bodies crush safely to 4%
    is_border = "BORDER" in obj.name.upper()
    ratio = 0.14 if is_border else 0.045
    if tris < 3000:
        after_tris += tris
        continue
    mod = obj.modifiers.new(name="SlimDecimate", type='DECIMATE')
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    new_tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    after_tris += new_tris
    print(f"  {obj.name:44s}: {tris:6d} -> {new_tris:6d} tris (ratio={ratio})")

print(f"TOTAL CARPETS TRIS: {before_tris:,} -> {after_tris:,} ({after_tris/before_tris*100:.1f}%)")

bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format='GLB',
    export_texcoords=True,
    export_normals=True,
    export_tangents=True,
    export_materials='EXPORT',
    export_yup=True,
    export_apply=True,
)
print("Exported PDR_Carpets_D113.glb cleanly.")
