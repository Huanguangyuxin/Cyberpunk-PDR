import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

ROOT = "/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine"
OUT_DIR = os.path.join(ROOT, "art-source", "stage-b-cyber")
TEX_DIR = os.path.join(OUT_DIR, "textures")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
OUT_GLB = os.path.join(ROOT, "assets", "PDR-StageB-HighPoly.glb")
OUT_BLEND = os.path.join(OUT_DIR, "PDR-StageB-HighPoly.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def eng_to_bl(ex, ey, ez):
    return Vector((ex, -ez, ey))

# =============================================================================
# 1. Layered Procedural Texture for Warm Vertical-Fluted Frosted Crystal Sconce
#    Creates soft vertical optical falloff (warm honey core -> amber ends) + fine
#    frosted glass micro-rib luminance so the 36-flute 3D cylinder never clips flat!
# =============================================================================
def build_sconce_glass_textures():
    w, h = 512, 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / float(w)
    v = yy / float(h)  # 0 = bottom cap, 1 = top cap

    # Smooth vertical filament falloff: brightest warm honey-gold in center, soft amber near bronze caps,
    # plus subtle dark-shadow bands at v=0.20 and v=0.80 where the bronze clamping collars embrace the glass!
    env = np.sin(np.clip(v, 0.0, 1.0) * math.pi) ** 0.55
    collar_dip = 1.0 - 0.28 * np.exp(-((v - 0.20) / 0.032) ** 2) - 0.28 * np.exp(-((v - 0.80) / 0.032) ** 2)
    flute_wave = 0.84 + 0.16 * np.cos(u * 2.0 * math.pi * 36.0)
    lum = np.clip((0.22 + 0.78 * env) * collar_dip * flute_wave, 0.0, 1.0)

    # Rich 2700K warm amber-champagne color gradient (warm cream-gold core -> deep honey-amber edges)
    r = np.clip(45 + lum * 210, 0, 255).astype(np.uint8)
    g = np.clip(26 + (lum ** 1.22) * 168, 0, 255).astype(np.uint8)
    b = np.clip(12 + (lum ** 1.65) * 96, 0, 255).astype(np.uint8)
    albedo_path = os.path.join(TEX_DIR, "STAGEB_FlutedGlass_Base.png")
    emis_path = os.path.join(TEX_DIR, "STAGEB_FlutedGlass_Emis.png")

    def save_png(path, rgb):
        img = bpy.data.images.new(os.path.basename(path), width=w, height=h, alpha=False)
        rgba = np.dstack([rgb.astype(np.float32) / 255.0, np.ones((h, w, 1), dtype=np.float32)])
        img.pixels.foreach_set(rgba.ravel())
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        bpy.data.images.remove(img)
        return bpy.data.images.load(path)

    er = np.clip(lum * 255, 0, 255).astype(np.uint8)
    eg = np.clip((lum ** 1.25) * 176, 0, 255).astype(np.uint8)
    eb = np.clip((lum ** 1.75) * 86, 0, 255).astype(np.uint8)
    return save_png(albedo_path, np.dstack([r, g, b])), save_png(emis_path, np.dstack([er, eg, eb]))

glass_base_img, glass_emis_img = build_sconce_glass_textures()

# =============================================================================
# 2. Import Read-Only Reference Hall Collection for Verification Renders
# =============================================================================
ref_col = bpy.data.collections.new("REF_HALL")
scene.collection.children.link(ref_col)

def import_ref_glb(rel_path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, rel_path))
    added = [o for o in bpy.data.objects if o not in before]
    for o in added:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        ref_col.objects.link(o)
    return added

import_ref_glb("assets/Club_Upper_WB015_bcf6514f.glb")
import_ref_glb("assets/PDR_FORGEAX_OFFICIAL_D080.glb")
import_ref_glb("assets/D189-Stage-Side-Booth.glb")

# =============================================================================
# 3. Layered PBR Materials for STAGE_B_HIGHPOLY
# =============================================================================
stage_col = bpy.data.collections.new("STAGE_B_HIGHPOLY")
scene.collection.children.link(stage_col)

def make_pbr_mat(name, base_color, metallic=0.0, roughness=0.4, emission=None, emission_strength=0.0, base_img=None, emis_img=None, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if base_img is not None:
        nb = nt.nodes.new("ShaderNodeTexImage")
        nb.image = base_img
        nt.links.new(nb.outputs["Color"], bsdf.inputs["Base Color"])
    if emis_img is not None:
        ne = nt.nodes.new("ShaderNodeTexImage")
        ne.image = emis_img
        nt.links.new(ne.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    elif emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

MAT_DARK_STEEL     = make_pbr_mat("STAGEB_Mat_DarkSteel", (0.048, 0.052, 0.064), metallic=0.86, roughness=0.32)
MAT_DARK_BRONZE    = make_pbr_mat("STAGEB_Mat_DarkBronze", (0.14, 0.10, 0.065), metallic=0.86, roughness=0.42)
MAT_CHAMPAGNE_GOLD = make_pbr_mat("STAGEB_Mat_ChampagneGold", (0.68, 0.50, 0.25), metallic=0.90, roughness=0.40)
MAT_SMOKED_GLASS   = make_pbr_mat("STAGEB_Mat_SmokedObsidian", (0.030, 0.036, 0.048), metallic=0.25, roughness=0.14, coat=0.75)
MAT_FLUTED_GLASS   = make_pbr_mat("STAGEB_Mat_FlutedWarmGlass", (0.95, 0.74, 0.44), metallic=0.04, roughness=0.34,
                                  base_img=glass_base_img, emis_img=glass_emis_img, emission_strength=2.4, coat=0.25)
MAT_WARM_COVE      = make_pbr_mat("STAGEB_Mat_WarmCoveDiffuser", (0.96, 0.72, 0.40), metallic=0.0, roughness=0.35,
                                  emission=(1.0, 0.68, 0.34), emission_strength=0.90)
MAT_CYAN_INLAY     = make_pbr_mat("STAGEB_Mat_CyanFloorLED", (0.12, 0.82, 0.98), metallic=0.05, roughness=0.20,
                                  emission=(0.14, 0.86, 1.0), emission_strength=1.7)
MAT_WARM_STEP      = make_pbr_mat("STAGEB_Mat_WarmStepLED", (0.96, 0.74, 0.42), metallic=0.05, roughness=0.24,
                                  emission=(1.0, 0.72, 0.36), emission_strength=1.2)
MAT_HOLO_CYAN      = make_pbr_mat("STAGEB_Mat_HoloCyan", (0.03, 0.08, 0.12), metallic=0.10, roughness=0.15,
                                  emission=(0.12, 0.86, 1.0), emission_strength=2.2)
MAT_HOLO_MAGENTA   = make_pbr_mat("STAGEB_Mat_HoloMagenta", (0.10, 0.03, 0.10), metallic=0.10, roughness=0.15,
                                  emission=(1.0, 0.24, 0.68), emission_strength=2.2)

# =============================================================================
# 4. Batched High-Poly Multi-Material BMesh Builder (100% Triangulated + Clean UVs)
# =============================================================================
class HighPolyBatch:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []
        self.mat_map = {}

    def slot(self, mat):
        if mat.name not in self.mat_map:
            self.mat_map[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_map[mat.name]

    def _append_bm(self, sub_bm):
        tmp = bpy.data.meshes.new("_tmp_hp")
        sub_bm.to_mesh(tmp)
        sub_bm.free()
        self.bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)

    def add_box(self, eng_center, eng_size, mat, rot_eng=(0.0, 0.0, 0.0), bevel_w=0.006, segs=2):
        idx = self.slot(mat)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(eng_size[0], eng_size[2], eng_size[1]), verts=bm.verts)
        if bevel_w > 0.0:
            bw = min(bevel_w, min(eng_size) * 0.32)
            if bw > 0.0004:
                bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bw, segments=segs, affect='EDGES', clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        uv_layer = bm.loops.layers.uv.verify()
        sx, sy, sz = max(0.01, eng_size[0]), max(0.01, eng_size[2]), max(0.01, eng_size[1])
        for f in bm.faces:
            f.material_index = idx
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
        bmesh.ops.transform(bm, matrix=Matrix.Translation(eng_to_bl(*eng_center)) @ rot_bl, verts=bm.verts)
        self._append_bm(bm)

    def add_beam(self, p0_eng, p1_eng, width, height, mat, bevel_w=0.002):
        """Beveled strip spanning strictly from p0_eng to p1_eng in XZ plane."""
        v0 = eng_to_bl(*p0_eng)
        v1 = eng_to_bl(*p1_eng)
        dv = v1 - v0
        length = dv.length
        if length < 0.005:
            return
        idx = self.slot(mat)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(length, width, height), verts=bm.verts)
        bw = min(bevel_w, min(width, height) * 0.30)
        if bw > 0.0004:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bw, segments=2, affect='EDGES', clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            f.material_index = idx
            f.smooth = True
            for l in f.loops:
                l[uv_layer].uv = (l.vert.co.x / max(0.02, length) + 0.5, l.vert.co.y / max(0.02, width) + 0.5)
        rot_q = dv.normalized().to_track_quat('X', 'Z')
        mat_xform = Matrix.Translation((v0 + v1) * 0.5) @ rot_q.to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=mat_xform, verts=bm.verts)
        self._append_bm(bm)

    def add_hollow_diamond(self, cx, cy, cz, outer_side, bar_w, thick_y, mat, bevel_w=0.0018):
        """True 4-bar hollow rotated-45-deg diamond frame so real wet floor reflects inside the center!"""
        half = (outer_side - bar_w) * 0.5
        bar_len = outer_side - bar_w * 0.02
        # Local diamond axes rotated +45 deg around Y: u1 = (1,0,1)/sqrt(2), u2 = (-1,0,1)/sqrt(2)
        s = math.sqrt(0.5)
        offsets = [
            ( half * s,  half * s,  math.pi * 0.25),
            (-half * s, -half * s,  math.pi * 0.25),
            (-half * s,  half * s, -math.pi * 0.25),
            ( half * s, -half * s, -math.pi * 0.25),
        ]
        for dx, dz, yaw in offsets:
            self.add_box((cx + dx, cy, cz + dz), (bar_len, thick_y, bar_w), mat,
                         rot_eng=(0.0, yaw, 0.0), bevel_w=bevel_w, segs=2)

    def add_lathe_cyl(self, eng_center, r1, r2, height, mat, axis='Y', segs=36, v_rings=1, flutes=0, flute_amp=0.0):
        """High-poly lathe or multi-ring fluted cylinder with exact [0,1] cylindrical UVs."""
        idx = self.slot(mat)
        bm = bmesh.new()
        if flutes > 0 and v_rings >= 2:
            # Build explicit multi-ring fluted cylinder with exact [0, 1] UVs for smooth vertical falloff!
            rings = []
            for rv in range(v_rings + 1):
                tv = rv / float(v_rings)
                z_local = -0.5 * height + tv * height
                r_base = r1 + (r2 - r1) * tv
                ring_verts = []
                for s_i in range(segs):
                    ang = 2.0 * math.pi * s_i / float(segs)
                    rr = r_base + flute_amp * math.cos(flutes * ang)
                    ring_verts.append(bm.verts.new((rr * math.cos(ang), rr * math.sin(ang), z_local)))
                rings.append(ring_verts)
            uv_layer = bm.loops.layers.uv.verify()
            for rv in range(v_rings):
                v0 = rv / float(v_rings)
                v1 = (rv + 1) / float(v_rings)
                for s_i in range(segs):
                    ns = (s_i + 1) % segs
                    u0 = s_i / float(segs)
                    u1 = (s_i + 1) / float(segs)
                    f = bm.faces.new((rings[rv][s_i], rings[rv][ns], rings[rv + 1][ns], rings[rv + 1][s_i]))
                    f.material_index = idx
                    f.smooth = True
                    for loop, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                        loop[uv_layer].uv = uv
            # Triangulated top & bottom caps
            bot_c = bm.verts.new((0.0, 0.0, -0.5 * height))
            top_c = bm.verts.new((0.0, 0.0, +0.5 * height))
            for s_i in range(segs):
                ns = (s_i + 1) % segs
                fb = bm.faces.new((bot_c, rings[0][ns], rings[0][s_i]))
                ft = bm.faces.new((top_c, rings[-1][s_i], rings[-1][ns]))
                for fc, vc in ((fb, 0.02), (ft, 0.98)):
                    fc.material_index = idx
                    fc.smooth = False
                    for l in fc.loops:
                        l[uv_layer].uv = (0.5, vc)
            bmesh.ops.triangulate(bm, faces=bm.faces)
        else:
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=r1, radius2=r2, depth=height)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            uv_layer = bm.loops.layers.uv.verify()
            rmax = max(0.01, max(r1, r2))
            hmax = max(0.01, height)
            for f in bm.faces:
                f.material_index = idx
                f.smooth = abs(f.normal.z) < 0.85
                for l in f.loops:
                    co = l.vert.co
                    if abs(f.normal.z) >= 0.85:
                        l[uv_layer].uv = (co.x / (2.0 * rmax) + 0.5, co.y / (2.0 * rmax) + 0.5)
                    else:
                        l[uv_layer].uv = (math.atan2(co.y, co.x) / (2.0 * math.pi) + 0.5, co.z / hmax + 0.5)

        if axis == 'Y':
            rot_bl = Matrix.Identity(4)
        elif axis == 'X':
            rot_bl = Euler((0.0, math.pi * 0.5, 0.0), 'XYZ').to_matrix().to_4x4()
        else:  # Engine Z -> Blender -Y
            rot_bl = Euler((-math.pi * 0.5, 0.0, 0.0), 'XYZ').to_matrix().to_4x4()

        bmesh.ops.transform(bm, matrix=Matrix.Translation(eng_to_bl(*eng_center)) @ rot_bl, verts=bm.verts)
        self._append_bm(bm)

    def add_torus_ring(self, eng_center, major_r, minor_r, mat, segs=48, minor_segs=14, rot_eng=(0.0, 0.0, 0.0)):
        idx = self.slot(mat)
        bm = bmesh.new()
        grid = []
        for i in range(segs):
            a = 2.0 * math.pi * i / float(segs)
            ca, sa = math.cos(a), math.sin(a)
            row = []
            for j in range(minor_segs):
                b = 2.0 * math.pi * j / float(minor_segs)
                r = major_r + minor_r * math.cos(b)
                z = minor_r * math.sin(b)
                row.append(bm.verts.new((r * ca, r * sa, z)))
            grid.append(row)
        uv_layer = bm.loops.layers.uv.verify()
        for i in range(segs):
            ni = (i + 1) % segs
            u0, u1 = i / float(segs), (i + 1) / float(segs)
            for j in range(minor_segs):
                nj = (j + 1) % minor_segs
                v0, v1 = j / float(minor_segs), (j + 1) / float(minor_segs)
                f = bm.faces.new((grid[i][j], grid[ni][j], grid[ni][nj], grid[i][nj]))
                f.material_index = idx
                f.smooth = True
                for l, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                    l[uv_layer].uv = uv
        bmesh.ops.triangulate(bm, faces=bm.faces)
        rot_bl = Euler((rot_eng[0], -rot_eng[2], rot_eng[1]), 'XYZ').to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation(eng_to_bl(*eng_center)) @ rot_bl, verts=bm.verts)
        self._append_bm(bm)

    def finish(self, origin_eng=(0.0, 0.0, 0.0)):
        if origin_eng != (0.0, 0.0, 0.0):
            bmesh.ops.transform(self.bm, matrix=Matrix.Translation(-eng_to_bl(*origin_eng)), verts=self.bm.verts)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name + "_mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        mesh.validate(clean_customdata=False)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = eng_to_bl(*origin_eng)
        stage_col.objects.link(obj)
        return obj

# =============================================================================
# ASSEMBLY 1: STRUCTURAL COLONNADE PILASTERS & CHAMPAGNE-BRONZE COLLARS
# Runtime column height is 0.00 .. 3.40 m (lifted +0.85 from WB015 2.55 m!).
# Real ARCH_COLUMNS sit at x = ±10.55, z = -26.90, -32.50, -38.10, -43.70.
# Add matching dark-steel/bronze pilaster at z = -22.78 under bridge haunch so
# all 3 VIP booth bays (-24.65, -29.70, -35.30) are symmetrically framed!
# =============================================================================
col_batch = HighPolyBatch("STAGEB_Colonnade_Trim")
col_zs_real = [-26.90, -32.50, -38.10, -43.70]
for side in (-1.0, 1.0):
    cx = side * 10.55
    # Bridge-junction framing pilaster at z = -22.78 (y = 0.00 .. 3.40 m)
    col_batch.add_box((cx, 1.70, -22.78), (0.29, 3.40, 0.29), MAT_DARK_STEEL, bevel_w=0.008)
    for cz in [-22.78] + col_zs_real:
        # Stepped brushed champagne-gold base plinth & soffit capital collars (exact runtime 3.40 m soffit!)
        col_batch.add_box((cx, 0.032, cz), (0.37, 0.064, 0.37), MAT_DARK_BRONZE, bevel_w=0.008)
        col_batch.add_box((cx, 0.074, cz), (0.33, 0.024, 0.33), MAT_CHAMPAGNE_GOLD, bevel_w=0.005)
        col_batch.add_box((cx, 3.368, cz), (0.37, 0.064, 0.37), MAT_DARK_BRONZE, bevel_w=0.008)
        col_batch.add_box((cx, 3.326, cz), (0.33, 0.024, 0.33), MAT_CHAMPAGNE_GOLD, bevel_w=0.005)
col_batch.finish()

# =============================================================================
# ASSEMBLY 2: 12 MUSEUM-GRADE HIGH-POLY VERTICAL FLUTED-GLASS SCONCES (Codex H!)
# 6 sconces per side (2 flanking each of the 3 VIP booth bays):
#   Bay 1 (-24.65): z = -22.925 (dir -1) & z = -26.755 (dir +1)
#   Bay 2 (-29.70): z = -27.045 (dir -1) & z = -32.355 (dir +1)
#   Bay 3 (-35.30): z = -32.645 (dir -1) & z = -37.955 (dir +1)
# Mounted cleanly onto the +/-Z faces of the x = ±10.55 colonnade piers!
# =============================================================================
sconce_batch = HighPolyBatch("STAGEB_Sconces_1F")

def build_vertical_fluted_sconce(batch, x_col, y_mid, z_face, dir_z):
    """Build 1 Art-Deco / Black Sapphire vertical 36-flute ribbed glass & bronze sconce."""
    # 1. Stepped dark-bronze & champagne-gold wall escutcheon backplate flush on column face
    z_plate = z_face + dir_z * 0.012
    batch.add_box((x_col, y_mid, z_plate), (0.115, 0.98, 0.024), MAT_DARK_BRONZE, bevel_w=0.005, segs=2)
    batch.add_box((x_col, y_mid, z_plate + dir_z * 0.012), (0.082, 0.92, 0.012), MAT_CHAMPAGNE_GOLD, bevel_w=0.003, segs=2)

    # Axis of the suspended fluted crystal-glass cylinder: 0.098 m proud of column face
    z_cyl = z_face + dir_z * 0.098
    glass_h = 0.84
    glass_r = 0.046

    # 2. Twin horizontal machined bronze standoff arms + decorative clamping collars (at ±0.26 m)
    for dy_arm in (-0.26, +0.26):
        ya = y_mid + dy_arm
        z_arm_mid = 0.5 * (z_face + z_cyl)
        batch.add_box((x_col, ya, z_arm_mid), (0.044, 0.034, 0.098), MAT_DARK_BRONZE, bevel_w=0.005)
        # Lathe-turned twin bronze clamping ring embracing the fluted glass cylinder
        batch.add_lathe_cyl((x_col, ya, z_cyl), glass_r + 0.010, glass_r + 0.010, 0.028, MAT_CHAMPAGNE_GOLD, segs=40)
        batch.add_lathe_cyl((x_col, ya, z_cyl), glass_r + 0.014, glass_r + 0.014, 0.012, MAT_DARK_BRONZE, segs=40)

    # 3. 36-Flute Longitudinally Ribbed Warm-Amber Frosted Crystal-Glass Cylinder (72 radial segs x 16 vertical rings!)
    batch.add_lathe_cyl(
        (x_col, y_mid, z_cyl),
        r1=glass_r, r2=glass_r, height=glass_h,
        mat=MAT_FLUTED_GLASS, segs=72, v_rings=16, flutes=36, flute_amp=0.0020,
    )

    # 4. Slender vertical brushed-bronze front frame bars flanking the glass (Art-Deco lantern cage!)
    for sx in (-1.0, 1.0):
        batch.add_lathe_cyl((x_col + sx * (glass_r + 0.010), y_mid, z_cyl), 0.0075, 0.0075, glass_h + 0.02, MAT_DARK_BRONZE, segs=12)

    # 5. Stepped lathe-turned champagne-bronze top & bottom end-caps + tapered Art-Deco finials!
    for sgn in (-1.0, 1.0):
        y_cap1 = y_mid + sgn * (glass_h * 0.5 + 0.018)
        y_cap2 = y_mid + sgn * (glass_h * 0.5 + 0.044)
        y_fin  = y_mid + sgn * (glass_h * 0.5 + 0.082)
        batch.add_lathe_cyl((x_col, y_cap1, z_cyl), glass_r + 0.011, glass_r + 0.008, 0.036, MAT_CHAMPAGNE_GOLD, segs=40)
        batch.add_lathe_cyl((x_col, y_cap2, z_cyl), glass_r * 0.78, glass_r * 0.58, 0.026, MAT_DARK_BRONZE, segs=36)
        r_lo = glass_r * 0.34 if sgn > 0 else 0.006
        r_hi = 0.006 if sgn > 0 else glass_r * 0.34
        batch.add_lathe_cyl((x_col, y_fin, z_cyl), r_lo, r_hi, 0.055, MAT_CHAMPAGNE_GOLD, segs=24)

sconce_mounts = [
    (-22.925, -1.0), (-26.755, +1.0),  # Bay 1
    (-27.045, -1.0), (-32.355, +1.0),  # Bay 2
    (-32.645, -1.0), (-37.955, +1.0),  # Bay 3
]
for side in (-1.0, 1.0):
    x_col = side * 10.55
    for z_face, dir_z in sconce_mounts:
        build_vertical_fluted_sconce(sconce_batch, x_col, 2.02, z_face, dir_z)
sconce_batch.finish()

# =============================================================================
# ASSEMBLY 3: 6 CANTILEVERED BOOTH HOLOGRAPHIC ORDERING ARMRESTS (Codex H / B-03!)
# Snapped directly onto the stage-facing (-Z) front wing tip of each of the 6 booths:
#   Booth bays: DW1/DE1 (-24.65), DW3/DE3 (-29.70), DW5/DE5 (-35.30)
#   Stage-side wing tip sits at X = ∓11.34, Y = 0.825 m, Z = centreZ - 1.28 m!
#   NO floor legs — pure sleek architectural cantilever integrated into the booth shell!
# =============================================================================
arm_batch = HighPolyBatch("STAGEB_BoothArmrest_Pads")
booth_holo_specs = [
    ("DW1", -1.0, -24.65), ("DE1", +1.0, -24.65),
    ("DW3", -1.0, -29.70), ("DE3", +1.0, -29.70),
    ("DW5", -1.0, -35.30), ("DE5", +1.0, -35.30),
]

for bid, side, cz_bay in booth_holo_specs:
    # Stage-facing front wing tip of booth
    px = side * 11.30
    py = 0.835
    pz = cz_bay - 1.28

    # Cantilevered sculpted dark-steel & champagne-gold mounting bracket gripping booth wing
    arm_batch.add_box((px + side * 0.14, py - 0.045, pz), (0.34, 0.065, 0.22), MAT_DARK_STEEL, bevel_w=0.012, segs=3)
    # Sleek circular/oval cantilevered titanium & champagne-gold service armrest tray (ZERO floor post!)
    arm_batch.add_lathe_cyl((px, py, pz), 0.235, 0.245, 0.028, MAT_DARK_STEEL, segs=48)
    arm_batch.add_lathe_cyl((px, py + 0.004, pz), 0.248, 0.252, 0.014, MAT_CHAMPAGNE_GOLD, segs=48)
    arm_batch.add_lathe_cyl((px, py + 0.015, pz), 0.222, 0.226, 0.008, MAT_SMOKED_GLASS, segs=48)
    # Precision recessed optical holographic projector lens well + cyan ring aperture
    arm_batch.add_lathe_cyl((px, py + 0.020, pz), 0.088, 0.082, 0.010, MAT_CHAMPAGNE_GOLD, segs=36)
    arm_batch.add_torus_ring((px, py + 0.025, pz), 0.072, 0.0070, MAT_CYAN_INLAY, segs=36, minor_segs=10)

    # Separate holographic entities centered at their own pivot so installStageBCyberpunk binds
    # our GPU input.frameTime Fresnel/scanline WGSL shader AND animates smooth 3D rotation (graphs = 1)!
    inward_tilt_z = -side * 0.42  # Tilts ~24 deg toward the seated VIP guest & hall!
    forward_tilt_x = 0.18

    # A. Subtle slim volumetric optical projection beam rising from emitter well (stays cleanly below MainRing!)
    b_cone = HighPolyBatch(f"STAGEB_BoothHolo_{bid}_Cone")
    idx_c = b_cone.slot(MAT_HOLO_CYAN)
    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=False, cap_tris=False, segments=32, radius1=0.026, radius2=0.086, depth=0.16)
    bmesh.ops.triangulate(bm_c, faces=bm_c.faces)
    uv_c = bm_c.loops.layers.uv.verify()
    for f in bm_c.faces:
        f.material_index = idx_c
        f.smooth = True
        for l in f.loops:
            co = l.vert.co
            l[uv_c].uv = (math.atan2(co.y, co.x) / (2.0 * math.pi) + 0.5, co.z / 0.16 + 0.5)
    bmesh.ops.transform(bm_c, matrix=Matrix.Translation(eng_to_bl(px, py + 0.108, pz)), verts=bm_c.verts)
    b_cone._append_bm(bm_c)
    b_cone.finish(origin_eng=(px, py + 0.108, pz))

    # B. Floating Tilted Translucent Cyan Holographic Selection Ring + Concentric Reticle Ring!
    ring_origin = (px, py + 0.215, pz)
    b_ring = HighPolyBatch(f"STAGEB_BoothHolo_{bid}_MainRing")
    b_ring.add_torus_ring(ring_origin, 0.195, 0.0110, MAT_HOLO_CYAN, segs=56, minor_segs=12)
    b_ring.add_torus_ring(ring_origin, 0.138, 0.0070, MAT_HOLO_CYAN, segs=48, minor_segs=10)
    # 4 crisp compass tick-marks around the holographic selection dial
    for k in range(4):
        ang = k * math.pi * 0.5
        b_ring.add_box(
            (px + math.cos(ang) * 0.166, py + 0.215, pz + math.sin(ang) * 0.166),
            (0.034, 0.007, 0.012), MAT_HOLO_CYAN, rot_eng=(0.0, -ang, 0.0), bevel_w=0.001,
        )
    ring_obj = b_ring.finish(origin_eng=ring_origin)
    ring_obj.rotation_euler = Euler((forward_tilt_x, -inward_tilt_z, 0.0), 'XYZ')

    # C. 4 Floating Magenta Drink-Index Selector Micro-Rings hovering in a graceful arc above the cyan dial (Codex H!)
    arc_origin = (px + side * 0.03, py + 0.355, pz - 0.02)
    b_arc = HighPolyBatch(f"STAGEB_BoothHolo_{bid}_DrinkArc")
    for k in range(4):
        t_arc = (k - 1.5) / 1.5  # -1.0 .. +1.0
        dz_m = t_arc * 0.125
        dy_m = (1.0 - t_arc * t_arc) * 0.032
        dx_m = abs(t_arc) * (-side * 0.022)
        b_arc.add_torus_ring(
            (arc_origin[0] + dx_m, arc_origin[1] + dy_m, arc_origin[2] + dz_m),
            0.026, 0.0060, MAT_HOLO_MAGENTA, segs=28, minor_segs=10,
            rot_eng=(0.35, -side * math.pi * 0.45, 0.0),
        )
    b_arc.finish(origin_eng=arc_origin)

arm_batch.finish()

# =============================================================================
# ASSEMBLY 4: 2ND-FLOOR HIGH-POLY BEVELED DARK-BRONZE INDIRECT COVE VALANCES
# Upgrades 2F VIP headers & upper valance strips (runtime Y = 6.32 m & 7.42 m)
# into shielded architectural dark-bronze millwork coves with soft warm grazing!
# =============================================================================
cove_batch = HighPolyBatch("STAGEB_2FCoves")
vip_spans = [(-23.25, -33.30), (-33.50, -43.85)]
for side in (-1.0, 1.0):
    nx_in = -side
    x_vip = side * 10.36
    for z_hi, z_lo in vip_spans:
        sz = z_hi - z_lo
        mz = 0.5 * (z_hi + z_lo)
        # Beveled dark-bronze architectural transom header & shielded warm indirect cove at Y = 6.30 m
        cove_batch.add_box((x_vip, 6.30, mz), (0.14, 0.15, sz), MAT_DARK_BRONZE, bevel_w=0.008, segs=2)
        cove_batch.add_box((x_vip + nx_in * 0.055, 6.245, mz), (0.060, 0.040, sz - 0.06), MAT_CHAMPAGNE_GOLD, bevel_w=0.004)
        cove_batch.add_box((x_vip + nx_in * 0.035, 6.365, mz), (0.060, 0.036, sz - 0.16), MAT_WARM_COVE, bevel_w=0.003)

    # Full-length upper 2F ceiling cornice dark-bronze beveled baffle shielding raw ceiling grazer (Y = 7.40 m)
    full_sz = -22.70 - (-43.90)
    full_mz = 0.5 * (-22.70 + -43.90)
    cove_batch.add_box((side * 10.22, 7.41, full_mz), (0.16, 0.14, full_sz), MAT_DARK_BRONZE, bevel_w=0.008, segs=2)
    cove_batch.add_box((side * 10.22 + nx_in * 0.068, 7.355, full_mz), (0.060, 0.040, full_sz - 0.08), MAT_CHAMPAGNE_GOLD, bevel_w=0.004)

    # Under-gallery 1F outer wall concealed warm indirect cove valance (Y = 3.36 m along x = ±13.62)
    cove_batch.add_box((side * 13.60, 3.35, full_mz), (0.14, 0.085, full_sz), MAT_DARK_BRONZE, bevel_w=0.006)
    cove_batch.add_box((side * 13.54, 3.315, full_mz), (0.065, 0.034, full_sz - 0.20), MAT_WARM_COVE, bevel_w=0.003)

cove_batch.finish()

# =============================================================================
# ASSEMBLY 5: 100% RESTORED `05` BENCHMARK FLOOR INLAY (FOYER + MEDALLION + DANCE APRON)
#   - Foyer (z = -1.8..-19.6): fy = 0.0055 m (cleanly above +0.0029 m Honed aggregate flags)
#   - Under-bridge triple hollow diamond medallion (z = -21.20): fy = 0.0065 m
#   - Dance-floor apron (z = -22.65..-39.15): fy = 0.0225 m (STRICTLY ABOVE Hall staggered
#     mineral flags max Y = 0.021 m so 100% of cyan & twin gold borders remain crisp & unbroken!)
# =============================================================================
floor_batch = HighPolyBatch("STAGEB_FloorInlay")

# A. Front Foyer Processional Runway & Side Gold Frames (z = -1.85 .. -19.55)
fy_foyer = 0.0055
foyer_z0, foyer_z1 = -1.85, -19.55
foyer_len = foyer_z0 - foyer_z1
foyer_mz = 0.5 * (foyer_z0 + foyer_z1)

for side in (-1.0, 1.0):
    # Twin straight glowing electric-cyan runway lines + flanking dark-steel & champagne-gold bezels
    floor_batch.add_box((side * 2.15, fy_foyer, foyer_mz), (0.130, 0.006, foyer_len), MAT_DARK_STEEL, bevel_w=0.0018)
    floor_batch.add_box((side * 2.15, fy_foyer + 0.002, foyer_mz), (0.070, 0.005, foyer_len - 0.04), MAT_CYAN_INLAY, bevel_w=0.0015)
    floor_batch.add_box((side * 1.98, fy_foyer, foyer_mz), (0.056, 0.005, foyer_len), MAT_CHAMPAGNE_GOLD, bevel_w=0.0015)
    floor_batch.add_box((side * 2.34, fy_foyer, foyer_mz), (0.068, 0.005, foyer_len), MAT_CHAMPAGNE_GOLD, bevel_w=0.0015)

    # Rectilinear brushed champagne-gold foyer side zone frames (visible in 05 benchmark foreground!)
    fx_in, fx_out = side * 2.68, side * 5.88
    fz_s, fz_n = -2.20, -19.45
    floor_batch.add_beam((fx_in,  fy_foyer, fz_s), (fx_in,  fy_foyer, fz_n), 0.070, 0.005, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((fx_out, fy_foyer, fz_s), (fx_out, fy_foyer, fz_n), 0.078, 0.005, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((fx_in,  fy_foyer, fz_n), (fx_out, fy_foyer, fz_n), 0.072, 0.005, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((fx_in,  fy_foyer, fz_s), (fx_out, fy_foyer, fz_s), 0.072, 0.005, MAT_CHAMPAGNE_GOLD)

# Central hollow champagne-gold diamond procession + interrupted twin center spine + short angled Art-Deco wing ticks!
diamond_zs = [-5.20, -10.20, -15.20]
spine_segs = [(-1.85, -4.25), (-6.15, -9.25), (-11.15, -14.25), (-16.15, -19.35)]
for sz0, sz1 in spine_segs:
    for sx in (-0.18, +0.18):
        floor_batch.add_beam((sx, fy_foyer, sz0), (sx, fy_foyer, sz1), 0.056, 0.005, MAT_CHAMPAGNE_GOLD)

for dz in diamond_zs:
    # True hollow 4-bar champagne-gold diamond frame (wet dark floor shines inside center!)
    floor_batch.add_hollow_diamond(0.0, fy_foyer + 0.001, dz, outer_side=1.18, bar_w=0.145, thick_y=0.006, mat=MAT_CHAMPAGNE_GOLD)
    # Short angled Art-Deco gold wing ticks flanking each diamond (signature 05 foreground detail!)
    for side in (-1.0, 1.0):
        floor_batch.add_beam((side * 0.96, fy_foyer, dz + 0.14), (side * 1.72, fy_foyer, dz + 0.44), 0.056, 0.005, MAT_CHAMPAGNE_GOLD)

# B. Under-Bridge Triple Concentric Hollow Champagne-Gold Medallion (z = -21.20)
fy_med = 0.0070
floor_batch.add_hollow_diamond(0.0, fy_med,          -21.20, outer_side=2.68, bar_w=0.135, thick_y=0.006, mat=MAT_CHAMPAGNE_GOLD)
floor_batch.add_hollow_diamond(0.0, fy_med + 0.0005, -21.20, outer_side=1.90, bar_w=0.115, thick_y=0.006, mat=MAT_CHAMPAGNE_GOLD)
floor_batch.add_hollow_diamond(0.0, fy_med + 0.0010, -21.20, outer_side=1.12, bar_w=0.105, thick_y=0.006, mat=MAT_CHAMPAGNE_GOLD)

# Transverse threshold champagne-gold bands tying under-bridge medallion to the outer hall frames
for side in (-1.0, 1.0):
    floor_batch.add_beam((side * 1.95, fy_med, -20.05), (side * 9.32, fy_med, -20.05), 0.075, 0.006, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((side * 1.95, fy_med, -22.35), (side * 9.32, fy_med, -22.35), 0.075, 0.006, MAT_CHAMPAGNE_GOLD)

# C. Main Hall / Dance-Floor Apron (fy_apron = 0.0235 m -> cleanly above 0.021 m Hall staggered mineral flags!)
fy_apron = 0.0235
# 1) Crisp 4-sided continuous glowing electric-cyan quadrilateral framing the sunken dance floor
cx_d = 6.94
cz_ds, cz_dn = -24.48, -37.82
floor_batch.add_beam((-cx_d, fy_apron, cz_ds), (-cx_d, fy_apron, cz_dn), 0.140, 0.007, MAT_DARK_STEEL)
floor_batch.add_beam((+cx_d, fy_apron, cz_ds), (+cx_d, fy_apron, cz_dn), 0.140, 0.007, MAT_DARK_STEEL)
floor_batch.add_beam((-cx_d, fy_apron, cz_ds), (+cx_d, fy_apron, cz_ds), 0.140, 0.007, MAT_DARK_STEEL)
floor_batch.add_beam((-cx_d, fy_apron, cz_dn), (+cx_d, fy_apron, cz_dn), 0.140, 0.007, MAT_DARK_STEEL)

floor_batch.add_beam((-cx_d, fy_apron + 0.0025, cz_ds), (-cx_d, fy_apron + 0.0025, cz_dn), 0.075, 0.006, MAT_CYAN_INLAY)
floor_batch.add_beam((+cx_d, fy_apron + 0.0025, cz_ds), (+cx_d, fy_apron + 0.0025, cz_dn), 0.075, 0.006, MAT_CYAN_INLAY)
floor_batch.add_beam((-cx_d, fy_apron + 0.0025, cz_ds), (+cx_d, fy_apron + 0.0025, cz_ds), 0.075, 0.006, MAT_CYAN_INLAY)
floor_batch.add_beam((-cx_d, fy_apron + 0.0025, cz_dn), (+cx_d, fy_apron + 0.0025, cz_dn), 0.075, 0.006, MAT_CYAN_INLAY)

# 2) Twin Concentric Rectilinear Brushed Champagne-Gold Outer Borders around Dance Floor (exact 05 & Codex H!)
gold_frames = [
    (8.56, -23.35, -38.52, 0.085),
    (9.28, -22.75, -39.04, 0.090),
]
for gx, gz_s, gz_n, gw in gold_frames:
    floor_batch.add_beam((-gx, fy_apron, gz_s), (-gx, fy_apron, gz_n), gw, 0.006, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((+gx, fy_apron, gz_s), (+gx, fy_apron, gz_n), gw, 0.006, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((-gx, fy_apron, gz_s), (+gx, fy_apron, gz_s), gw, 0.006, MAT_CHAMPAGNE_GOLD)
    floor_batch.add_beam((-gx, fy_apron, gz_n), (+gx, fy_apron, gz_n), gw, 0.006, MAT_CHAMPAGNE_GOLD)

# 3) 3 Warm Champagne-Gold Stage Step Nosings (matching 05 benchmark — clean, open stage!)
for s in range(3):
    step_y = 0.146 + s * 0.148
    step_z = -38.08 - s * 0.34
    step_w = 11.4 - s * 0.30
    floor_batch.add_box((0.0, step_y, step_z), (step_w, 0.030, 0.046), MAT_DARK_BRONZE, bevel_w=0.005)
    floor_batch.add_box((0.0, step_y, step_z + 0.021), (step_w - 0.12, 0.022, 0.020), MAT_WARM_STEP, bevel_w=0.003)

floor_batch.finish()

# Save editable .blend master
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

# =============================================================================
# 5. Render 3 Multi-Angle Close-Up & Overview Verification Renders in Blender
# =============================================================================
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items else 'BLENDER_EEVEE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'PNG'
world = bpy.data.worlds.new("StageBVerifyWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.025, 0.03, 0.05, 1.0)
    bg.inputs["Strength"].default_value = 0.75

fill = bpy.data.lights.new("VerifyKey", type='AREA')
fill.energy = 180
fill.size = 4.0
fill_obj = bpy.data.objects.new("VerifyKey", fill)
scene.collection.objects.link(fill_obj)
fill_obj.location = eng_to_bl(-7.2, 2.5, -26.0)
fill_obj.rotation_mode = 'QUATERNION'
fill_obj.rotation_quaternion = (eng_to_bl(-10.55, 2.02, -26.9) - fill_obj.location).to_track_quat('-Z', 'Y')

cam_data = bpy.data.cameras.new("VerifyCam")
cam_obj = bpy.data.objects.new("VerifyCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_check(fname, eye_eng, tgt_eng, lens=35):
    cam_data.lens = lens
    cam_obj.location = eng_to_bl(*eye_eng)
    cam_obj.rotation_mode = 'QUATERNION'
    cam_obj.rotation_quaternion = (eng_to_bl(*tgt_eng) - cam_obj.location).to_track_quat('-Z', 'Y')
    scene.render.filepath = os.path.join(RENDER_DIR, fname)
    bpy.ops.render.render(write_still=True)

render_check("06_sconce_macro_hero.png", (-9.15, 2.05, -25.85), (-10.55, 2.02, -26.82), 45)
render_check("07_booth_holo_armrest_closeup.png", (-9.65, 1.32, -24.85), (-11.30, 1.02, -25.93), 40)

# =============================================================================
# 6. Export ONLY STAGE_B_HIGHPOLY Collection to assets/PDR-StageB-HighPoly.glb
# =============================================================================
bpy.ops.object.select_all(action='DESELECT')
total_polys = 0
for o in stage_col.objects:
    o.select_set(True)
    if o.type == 'MESH':
        total_polys += len(o.data.polygons)
bpy.context.view_layer.objects.active = stage_col.objects[0]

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
    export_image_format='AUTO',
)
print(f"[DONE] Exported {len(stage_col.objects)} STAGE_B_HIGHPOLY objects ({total_polys} triangles) to {OUT_GLB}")
