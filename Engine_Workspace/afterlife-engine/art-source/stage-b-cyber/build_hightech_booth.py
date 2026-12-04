import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PROJECT_ROOT = "/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine"
OUT_BLEND = os.path.join(PROJECT_ROOT, "art-source/stage-b-cyber/PDR-HighTech-Booth.blend")
OUT_GLB = os.path.join(PROJECT_ROOT, "assets/D189-Stage-Side-Booth.glb")
RENDER_DIR = os.path.join(PROJECT_ROOT, "art-source/stage-b-cyber/renders")
os.makedirs(RENDER_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def eng_to_bl(ex, ey, ez):
    # Engine Y-up (ex, ey_up, ez) -> Blender Z-up (bx=ex, by=-ez, bz=ey)
    return Vector((ex, -ez, ey))

def make_mat(name, base_color, metallic=0.0, roughness=0.4, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

# Booth Materials — preserve exact 7 + 5 material names & order so D189-Stage-Side-Booth.glb.meta.json GUIDs stay 100% stable!
MAT_OBSIDIAN = make_mat("HTB_Obsidian_Shell", (0.042, 0.044, 0.052), metallic=0.38, roughness=0.30)
MAT_TITANIUM = make_mat("HTB_Brushed_Titanium", (0.28, 0.29, 0.32), metallic=0.86, roughness=0.38)
MAT_GOLD     = make_mat("HTB_Champagne_Gold", (0.76, 0.58, 0.31), metallic=0.90, roughness=0.38)
MAT_OXBLOOD  = make_mat("HTB_Oxblood_Leather", (0.24, 0.042, 0.048), metallic=0.02, roughness=0.36)
MAT_CHARCOAL = make_mat("HTB_Charcoal_Leather", (0.068, 0.070, 0.080), metallic=0.02, roughness=0.38)
MAT_CYAN_LED = make_mat("HTB_Cyan_Glow", (0.14, 0.86, 1.0), metallic=0.0, roughness=0.15, emission=(0.14, 0.86, 1.0), emission_strength=2.8)
MAT_WARM_LED = make_mat("HTB_Warm_UnderGlow", (1.0, 0.72, 0.38), metallic=0.0, roughness=0.20, emission=(1.0, 0.66, 0.30), emission_strength=1.6)

# Table Materials (MUST preserve exact slot names required by pdr-practical-lights.ts!)
MAT_TABLE_TOP   = make_mat("M07 Satin aggregate table", (0.048, 0.052, 0.062), metallic=0.24, roughness=0.18)
MAT_TABLE_METAL = make_mat("SSB Champagne table metal", (0.76, 0.58, 0.31), metallic=0.92, roughness=0.24)
MAT_LAMP_LENS   = make_mat("SSB Warm lamp lens", (1.0, 0.80, 0.50), metallic=0.0, roughness=0.16, emission=(1.0, 0.70, 0.34), emission_strength=3.6)

def build_beveled_part(bm_target, mat_idx, eng_center, eng_size, rot_eng=(0.0, 0.0, 0.0), bevel_w=0.012, segs=2, taper_top_z=None):
    """Append a beveled high-poly box in Engine coords into bm_target with material index mat_idx."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(eng_size[0], eng_size[2], eng_size[1]), verts=bm.verts)
    if taper_top_z is not None:
        for v in bm.verts:
            if v.co.z > 0:
                if v.co.x < 0:
                    v.co.z += taper_top_z[0]
                else:
                    v.co.z += taper_top_z[1]
    if bevel_w > 0:
        bw = min(bevel_w, min(eng_size) * 0.32)
        if bw > 0.001:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bw, segments=segs, affect='EDGES', clamp_overlap=True)

    uv_layer = bm.loops.layers.uv.verify()
    sx, sy, sz = max(0.02, eng_size[0]), max(0.02, eng_size[2]), max(0.02, eng_size[1])
    for f in bm.faces:
        f.material_index = mat_idx
        f.smooth = True
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            co = l.vert.co
            if ay >= ax and ay >= az:
                l[uv_layer].uv = (co.x / sx + 0.5, co.z / sz + 0.5)
            elif ax >= ay and ax >= az:
                l[uv_layer].uv = (co.y / sy + 0.5, co.z / sz + 0.5)
            else:
                l[uv_layer].uv = (co.x / sx + 0.5, co.y / sy + 0.5)

    rot_bl = Euler((rot_eng[0], -rot_eng[2], rot_eng[1]), 'XYZ').to_matrix().to_4x4()
    trans_bl = Matrix.Translation(eng_to_bl(*eng_center))
    bmesh.ops.transform(bm, matrix=trans_bl @ rot_bl, verts=bm.verts)

    tmp_mesh = bpy.data.meshes.new("_tmp")
    bm.to_mesh(tmp_mesh)
    bm.free()
    bm_target.from_mesh(tmp_mesh)
    bpy.data.meshes.remove(tmp_mesh)

def build_cyl_part(bm_target, mat_idx, eng_center, r1, r2, height, segs=32, flutes=0, flute_amp=0.0):
    """Append a high-poly lathe/fluted cylinder along Engine Y-up with clean UVs & triangulated caps."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=r1, radius2=r2, depth=height)
    if flutes > 0 and flute_amp > 0.0:
        for v in bm.verts:
            rr = math.hypot(v.co.x, v.co.y)
            if rr > 1e-4:
                ang = math.atan2(v.co.y, v.co.x)
                scale = 1.0 + (flute_amp / rr) * math.cos(flutes * ang)
                v.co.x *= scale
                v.co.y *= scale
    bmesh.ops.triangulate(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.verify()
    rmax = max(0.01, max(r1, r2))
    hmax = max(0.01, height)
    for f in bm.faces:
        f.material_index = mat_idx
        f.smooth = True
        for l in f.loops:
            co = l.vert.co
            if abs(f.normal.z) > 0.85:
                l[uv_layer].uv = (co.x / (2.0 * rmax) + 0.5, co.y / (2.0 * rmax) + 0.5)
            else:
                l[uv_layer].uv = (math.atan2(co.y, co.x) / (2.0 * math.pi) + 0.5, co.z / hmax + 0.5)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(eng_to_bl(*eng_center)), verts=bm.verts)
    tmp_mesh = bpy.data.meshes.new("_tmp_cyl")
    bm.to_mesh(tmp_mesh)
    bm.free()
    bm_target.from_mesh(tmp_mesh)
    bpy.data.meshes.remove(tmp_mesh)

def finalize_mesh_obj(name, bm, materials, loc_bl=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in materials:
        mesh.materials.append(m)
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc_bl)
    scene.collection.objects.link(obj)
    return obj

# =============================================================================
# 1. D189 Stage Side Booth Module (Codex H Approved High-Poly Design)
# Exact local Engine center Z = -1.30 (matches boothCentreOffset = 1.30 for 100% West/East symmetry!)
# Local bounds: X[0.02..2.48], Y[0.00..1.18], Z[-2.68..+0.08]
# =============================================================================
booth_mats = [MAT_OBSIDIAN, MAT_TITANIUM, MAT_GOLD, MAT_OXBLOOD, MAT_CHARCOAL, MAT_CYAN_LED, MAT_WARM_LED]
M_OBS, M_TIT, M_GLD, M_OXB, M_CHR, M_CYN, M_WRM = range(7)

bm_booth = bmesh.new()
zc = -1.30
half_w = 1.38   # Z spans [-2.68 .. +0.08] (width 2.76m)

# A. Cantilevered floating recessed plinth — PURE warm champagne-gold under-glow (Codex H!)
build_beveled_part(bm_booth, M_GLD, (0.36, 0.068, zc), (0.58, 0.12, 2.56), bevel_w=0.010)
build_beveled_part(bm_booth, M_WRM, (0.36, 0.015, zc), (0.62, 0.024, 2.60), bevel_w=0.004)
for side in (-1.0, 1.0):
    wz = zc + side * (half_w - 0.34)
    build_beveled_part(bm_booth, M_GLD, (1.30, 0.068, wz), (2.22, 0.12, 0.56), bevel_w=0.010)
    build_beveled_part(bm_booth, M_WRM, (1.30, 0.015, wz), (2.26, 0.024, 0.60), bevel_w=0.004)
    # Subtle warm interior toe-kick trim along U-shaped footwell
    build_beveled_part(bm_booth, M_GLD, (1.42, 0.132, zc + side * (half_w - 0.65)), (1.72, 0.022, 0.026), bevel_w=0.004)
build_beveled_part(bm_booth, M_GLD, (0.69, 0.132, zc), (0.026, 0.022, 1.44), bevel_w=0.004)
# Tiny subtle status pin under rear crown so M_CYN slot stays populated cleanly without cluttering floor
build_beveled_part(bm_booth, M_CYN, (0.14, 0.18, zc), (0.02, 0.02, 0.06), bevel_w=0.002)

# B. Sculpted matte-black obsidian monolithic outer architectural shell (sweeping sloped side wings!)
build_beveled_part(bm_booth, M_OBS, (0.14, 0.65, zc), (0.20, 1.06, 2.74), bevel_w=0.028, segs=3)
build_beveled_part(bm_booth, M_TIT, (0.19, 1.165, zc), (0.085, 0.045, 2.70), bevel_w=0.008)
# Warm concealed backrest crown reveal grazing the oxblood channels!
build_beveled_part(bm_booth, M_WRM, (0.235, 1.132, zc), (0.018, 0.016, 2.34), bevel_w=0.003)

for side in (-1.0, 1.0):
    wall_z = zc + side * (half_w - 0.10)
    build_beveled_part(bm_booth, M_OBS, (1.28, 0.56, wall_z), (2.38, 0.88, 0.20), bevel_w=0.026, segs=3, taper_top_z=(0.18, -0.18))
    build_beveled_part(bm_booth, M_OBS, (0.18, 0.65, zc + side * (half_w - 0.14)), (0.26, 1.04, 0.26), rot_eng=(0.0, math.pi * 0.25, 0.0), bevel_w=0.020)
    inner_z = zc + side * (half_w - 0.21)
    build_beveled_part(bm_booth, M_GLD, (1.32, 0.48, inner_z), (2.22, 0.042, 0.040), bevel_w=0.006)
    build_beveled_part(bm_booth, M_GLD, (2.43, 0.64, inner_z), (0.045, 0.36, 0.045), bevel_w=0.006)
    build_beveled_part(bm_booth, M_TIT, (1.28, 0.99, wall_z), (2.32, 0.042, 0.092), rot_eng=(0.0, 0.0, -0.148), bevel_w=0.007)

# C. Architectural seat deck substrate
build_beveled_part(bm_booth, M_OBS, (0.46, 0.22, zc), (0.64, 0.18, 2.40), bevel_w=0.016)
for side in (-1.0, 1.0):
    build_beveled_part(bm_booth, M_OBS, (1.36, 0.22, zc + side * (half_w - 0.44)), (2.14, 0.18, 0.60), bevel_w=0.016)

# D. Matte charcoal Nappa leather plush beveled seat cushions (ergonomic seat top Y = 0.45m!)
for i in range(3):
    cz = zc + (i - 1) * 0.56
    build_beveled_part(bm_booth, M_CHR, (0.50, 0.375, cz), (0.56, 0.15, 0.545), bevel_w=0.028, segs=3)
for side in (-1.0, 1.0):
    build_beveled_part(bm_booth, M_CHR, (0.50, 0.375, zc + side * (half_w - 0.47)), (0.56, 0.15, 0.54), bevel_w=0.028, segs=3)
for side in (-1.0, 1.0):
    sz = zc + side * (half_w - 0.47)
    for j in range(3):
        cx = 1.04 + j * 0.54
        build_beveled_part(bm_booth, M_CHR, (cx, 0.375, sz), (0.535, 0.15, 0.54), bevel_w=0.028, segs=3)

# E. Precision vertical-fluted dark oxblood-burgundy leather backrest (real 3D individually beveled bolster ribs!)
num_back_flutes = 14
back_span = 2.26
flute_w = back_span / num_back_flutes
for i in range(num_back_flutes):
    fz = (zc - back_span * 0.5) + (i + 0.5) * flute_w
    build_beveled_part(bm_booth, M_OXB, (0.28, 0.78, fz), (0.14, 0.68, flute_w - 0.004), rot_eng=(0.0, 0.0, 0.16), bevel_w=0.024, segs=3)

num_side_flutes = 12
for side in (-1.0, 1.0):
    fz = zc + side * (half_w - 0.27)
    for j in range(num_side_flutes):
        t = j / (num_side_flutes - 1)
        fx = 0.40 + t * 1.92
        fh = 0.66 - t * 0.25
        fy = 0.45 + fh * 0.5
        build_beveled_part(bm_booth, M_OXB, (fx, fy, fz), (0.172, fh, 0.14), rot_eng=(-side * 0.14, 0.0, 0.0), bevel_w=0.022, segs=3)

booth_obj = finalize_mesh_obj("D189 Stage Side Booth Module", bm_booth, booth_mats, loc_bl=(3.2, 0.0, 0.0))

# =============================================================================
# 2. D189 Stage Side Booth Table (Codex H Sculpted Round/Oval Obsidian & Champagne Gold Table)
# Top surface strictly at Y = 0.690 m so pdr-other-screens.ts cocktail glasses (0.690 m) sit 100% flush!
# Drinks sit at local (1.36, 0.690, -1.18) and (1.14, 0.690, -1.45) -> center (1.30, -1.30)
# =============================================================================
table_mats = [MAT_TABLE_TOP, MAT_TABLE_METAL, MAT_LAMP_LENS, MAT_OBSIDIAN, MAT_CYAN_LED]
TM_TOP, TM_MET, TM_LMP, TM_OBS, TM_CYN = range(5)

bm_table = bmesh.new()
tx, tz = 1.32, -1.30

# Lathe-turned sculptural champagne-bronze & honed-obsidian round pedestal (matching Codex H!)
build_cyl_part(bm_table, TM_MET, (tx, 0.016, tz), 0.30, 0.28, 0.032, segs=36)
build_cyl_part(bm_table, TM_OBS, (tx, 0.052, tz), 0.25, 0.21, 0.042, segs=36)
build_cyl_part(bm_table, TM_MET, (tx, 0.355, tz), 0.088, 0.072, 0.57, segs=32, flutes=16, flute_amp=0.003)
build_cyl_part(bm_table, TM_OBS, (tx, 0.642, tz), 0.22, 0.34, 0.036, segs=36)

# Sleek beveled circular/oval honed-obsidian tabletop (exact top contact plane Y = 0.690 m!)
build_cyl_part(bm_table, TM_MET, (tx, 0.671, tz), 0.495, 0.502, 0.024, segs=48)
build_cyl_part(bm_table, TM_TOP, (tx, 0.676, tz), 0.482, 0.486, 0.028, segs=48)
# Subtle recessed dark optical pin inside pedestal collar so TM_CYN slot stays valid without cyan table clutter
build_beveled_part(bm_table, TM_CYN, (tx, 0.635, tz), (0.02, 0.01, 0.02), bevel_w=0.002)

# High-poly fluted warm-amber glass cordless VIP table lamp at (1.12, 0.690, -1.16) — >0.24 m clear of both drinks!
lx, lz = 1.12, -1.16
build_cyl_part(bm_table, TM_MET, (lx, 0.700, lz), 0.048, 0.044, 0.020, segs=28)
build_cyl_part(bm_table, TM_OBS, (lx, 0.720, lz), 0.034, 0.032, 0.022, segs=28)
build_cyl_part(bm_table, TM_LMP, (lx, 0.778, lz), 0.038, 0.036, 0.096, segs=32, flutes=20, flute_amp=0.0022)
build_cyl_part(bm_table, TM_MET, (lx, 0.832, lz), 0.042, 0.038, 0.014, segs=28)

table_obj = finalize_mesh_obj("D189 Stage Side Booth Table", bm_table, table_mats, loc_bl=(3.2, 0.0, 0.0))

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# Render 2 verification views (3/4 Hero + Top Plan) before exporting GLB
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items else 'BLENDER_EEVEE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'PNG'
world = bpy.data.worlds.new("BoothVerifyWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.035, 0.04, 0.06, 1.0)
    bg.inputs["Strength"].default_value = 0.85

key = bpy.data.lights.new("KeyLight", type='AREA')
key.energy = 240
key.size = 3.0
key_obj = bpy.data.objects.new("KeyLight", key)
scene.collection.objects.link(key_obj)
key_obj.location = eng_to_bl(6.8, 3.2, -3.5)
key_obj.rotation_mode = 'QUATERNION'
key_obj.rotation_quaternion = (eng_to_bl(4.5, 0.62, -1.30) - key_obj.location).to_track_quat('-Z', 'Y')

cam_data = bpy.data.cameras.new("VerifyCam")
cam_obj = bpy.data.objects.new("VerifyCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_view(fname, eye_eng, tgt_eng, lens=35):
    cam_data.lens = lens
    cam_obj.location = eng_to_bl(*eye_eng)
    cam_obj.rotation_mode = 'QUATERNION'
    cam_obj.rotation_quaternion = (eng_to_bl(*tgt_eng) - cam_obj.location).to_track_quat('-Z', 'Y')
    scene.render.filepath = os.path.join(RENDER_DIR, fname)
    bpy.ops.render.render(write_still=True)

render_view("04_hightech_booth_hero_check.png", (7.4, 1.55, 0.8), (4.45, 0.58, -1.30), 38)
render_view("05_hightech_booth_top_check.png",  (4.5, 4.6, -1.30), (4.5, 0.45, -1.30), 35)

bpy.ops.object.select_all(action='DESELECT')
booth_obj.select_set(True)
table_obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    use_selection=True,
    export_apply=False,
    export_yup=True,
    export_normals=True,
    export_tangents=True,
    export_texcoords=True,
    export_materials='EXPORT',
)
print(f"[DONE] Exported High-Tech Booth ({len(booth_obj.data.polygons)} + {len(table_obj.data.polygons)} polys) to {OUT_GLB}")
