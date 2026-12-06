"""Blender 5.x High-Poly Builder — Step 9 v2 Continuous Hall, Gallery & Ring Corridor Ceilings:

Implements User-Approved Redesign Scheme 3 + Full 3-Zone Corridor/Gallery Continuity (`v37`):
  1. `S9_HALL_COFFER_AND_MIRROR` + `S9_HALL_BRASS_LATTICE`:
     - Unifies the previously split Foyer & Atrium mirror pools across the 2F Skybridge (`Z = -17.45..-23.45`)
       into ONE grand unbroken `34.30 m` Smoked-Obsidian Mirror-Glass & Art-Deco Champagne-Brass Vault
       (`X ∈ [-6.22, +6.22] m, Z ∈ [-36.77, -2.23] m`, optically flat `(0, -1, 0)` mirror at `Y = 7.780 m`).
     - Continuous full-hall outer stepped Smoked-Titanium & 2700K Warm-Gold Perimeter Cove Frame
       (`X = ±7.92 m, Z ∈ [-41.45, -1.85] m`, `15.84 m × 39.60 m`) + flanking smoked-titanium soffit
       infill panels sealing the old `Z = -19.80 m` bisecting groove.
     - 100% preserves all 4 Foyer crystal chandeliers, all 6 ceiling vents, and all 10 Stage-front louvre bars.
  2. `S9_2F_GALLERY_CONTINUOUS_COVE`:
     - Continuous West & East 2F VIP Gallery sculpted wall-grazing valances, champagne-brass arrises &
       2700K opal diffusers (`|X| ∈ [9.86, 10.42] m, Y ∈ [7.382, 7.534] m, Z ∈ [-43.45, -19.86] m`),
       closing the `3.88 m` mid-gallery break and `5.39 m` pre-skybridge break.
  3. `S9_1F_GALLERY_CONTINUOUS_SOFFIT`:
     - Continuous West & East 1F Under-Gallery inner & outer architectural light rails
       (`|X| = 8.46 m` & `|X| = 13.66 m`, `Y ∈ [3.356, 3.398] m, Z ∈ [-43.55, -19.88] m`) +
       Skybridge-to-gallery smoked-titanium soffit transition plates (`Z ∈ [-22.80, -22.42] m`).
  4. `S9_RING_CORRIDOR_CONTINUOUS_COVES`:
     - 100% continuous 45°-mitered Outer Ring Cove Loop (`X ∈ [-17.270, +17.270] m × Z ∈ [-47.290, +3.327] m`
       with 4 precision 45° cranked jogs around the street vestibule header `X ∈ [-1.86, +1.86] m`) and
       Inner Ring Cove Loop (`X ∈ [-14.620, +14.620] m × Z ∈ [-44.670, +0.686] m` bridging straight over the
       front inner glass doors), plus 4 octagonal corner ceiling luminaire medallions & joint trims.

Outputs:
  - Layered 1K PBR textures:   `art-source/pdr-step9-obsidian-ceiling/textures/*.png`
  - Editable master file:      `art-source/pdr-step9-obsidian-ceiling/PDR-Step9-Obsidian-Ceiling.blend`
  - Runtime Y-up GLB:          `assets/PDR-Step9-Obsidian-Ceiling.glb`
  - Geometry & channel report: `art-source/pdr-step9-obsidian-ceiling/step9-ceiling-stats.json`
"""
from pathlib import Path
import hashlib
import json
import math
import struct
import bmesh
import bpy
from mathutils import Vector
import numpy as np

ROOT = Path(__file__).resolve().parent
TEX_DIR = ROOT / 'textures'
TEX_DIR.mkdir(parents=True, exist_ok=True)
PROJECT_ROOT = ROOT.parent.parent
OUT_BLEND = ROOT / 'PDR-Step9-Obsidian-Ceiling.blend'
OUT_GLB = PROJECT_ROOT / 'assets' / 'PDR-Step9-Obsidian-Ceiling.glb'
OUT_STATS = ROOT / 'step9-ceiling-stats.json'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def e2b(ex: float, ey: float, ez: float) -> tuple[float, float, float]:
    """ForgeaX Y-up metres (ex, ey, ez) -> Blender Z-up metres (ex, -ez, ey)."""
    return (float(ex), float(-ez), float(ey))


# ===========================================================================
# 1. Layered Procedural PBR Textures (per reference-led-3d-art skill)
# ===========================================================================
def save_rgba_image(name: str, rgb: np.ndarray, colorspace: str) -> bpy.types.Image:
    h, w, c = rgb.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=(c == 4))
    img.colorspace_settings.name = colorspace
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :c] = np.clip(rgb, 0.0, 1.0)
    img.pixels.foreach_set(rgba.ravel())
    out_path = TEX_DIR / f'{name}.png'
    img.filepath_raw = str(out_path)
    img.file_format = 'PNG'
    img.save()
    img.pack()
    return img


rng = np.random.default_rng(20261205)

N = 1024
yy, xx = np.mgrid[:N, :N].astype(np.float32)

fine_streaks = (
    0.55 * np.sin(2.0 * np.pi * (yy * 148.0 + 3.0 * np.sin(2.0 * np.pi * xx * 2.0)) / N)
    + 0.30 * np.sin(2.0 * np.pi * (yy * 311.0 - 2.0 * np.cos(2.0 * np.pi * xx * 3.0)) / N)
    + 0.15 * rng.normal(0.0, 1.0, (N, N)).astype(np.float32)
)
broad_patina = (
    0.50
    + 0.22 * np.sin(2.0 * np.pi * (xx * 2.0 + yy * 1.0) / N)
    + 0.16 * np.cos(2.0 * np.pi * (xx * 3.0 - yy * 2.0) / N)
    + 0.06 * rng.normal(0.0, 1.0, (N, N)).astype(np.float32)
)
nx_metal = 0.012 * np.sin(2.0 * np.pi * xx * 19.0 / N)
ny_metal = 0.055 * fine_streaks
nz_metal = np.sqrt(np.maximum(0.05, 1.0 - nx_metal * nx_metal - ny_metal * ny_metal))
IMG_BRUSHED_NRM = save_rgba_image(
    'S9_Brushed_Architectural_Normal',
    np.stack([0.5 + 0.5 * nx_metal, 0.5 + 0.5 * ny_metal, 0.5 + 0.5 * nz_metal], axis=-1),
    'Non-Color',
)

rough_var = np.clip(0.80 + 0.18 * (broad_patina - 0.5) + 0.06 * fine_streaks, 0.62, 1.0)
IMG_BRUSHED_ORM = save_rgba_image(
    'S9_Brushed_Architectural_ORM',
    np.stack([np.ones_like(rough_var) * 0.98, rough_var, np.ones_like(rough_var)], axis=-1),
    'Non-Color',
)


def make_pbr_mat(
    name: str,
    base_color: tuple[float, float, float],
    metallic: float,
    roughness: float,
    base_color_img: bpy.types.Image | None = None,
    normal_img: bpy.types.Image | None = None,
    normal_strength: float = 0.28,
    orm_img: bpy.types.Image | None = None,
    use_direct_orm: bool = False,
    emit_color: tuple[float, float, float] | None = None,
    emit_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    tree = mat.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*base_color, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness

    if base_color_img is not None:
        uv_bc = tree.nodes.new('ShaderNodeUVMap')
        uv_bc.uv_map = 'UVMap'
        tex_bc = tree.nodes.new('ShaderNodeTexImage')
        tex_bc.image = base_color_img
        tree.links.new(uv_bc.outputs['UV'], tex_bc.inputs['Vector'])
        tree.links.new(tex_bc.outputs['Color'], bsdf.inputs['Base Color'])

    if emit_color is not None and emit_strength > 0.0:
        bsdf.inputs['Emission Color'].default_value = (*emit_color, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emit_strength

    if normal_img is not None:
        uv_node = tree.nodes.new('ShaderNodeUVMap')
        uv_node.uv_map = 'UVMap'
        tex_n = tree.nodes.new('ShaderNodeTexImage')
        tex_n.image = normal_img
        tree.links.new(uv_node.outputs['UV'], tex_n.inputs['Vector'])
        nrm_node = tree.nodes.new('ShaderNodeNormalMap')
        nrm_node.uv_map = 'UVMap'
        nrm_node.inputs['Strength'].default_value = normal_strength
        tree.links.new(tex_n.outputs['Color'], nrm_node.inputs['Color'])
        tree.links.new(nrm_node.outputs['Normal'], bsdf.inputs['Normal'])

    if orm_img is not None:
        uv_node2 = tree.nodes.new('ShaderNodeUVMap')
        uv_node2.uv_map = 'UVMap'
        tex_orm = tree.nodes.new('ShaderNodeTexImage')
        tex_orm.image = orm_img
        tree.links.new(uv_node2.outputs['UV'], tex_orm.inputs['Vector'])
        sep = tree.nodes.new('ShaderNodeSeparateColor')
        tree.links.new(tex_orm.outputs['Color'], sep.inputs['Color'])
        if use_direct_orm:
            tree.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
            tree.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
        else:
            mul = tree.nodes.new('ShaderNodeMath')
            mul.operation = 'MULTIPLY'
            mul.inputs[1].default_value = roughness
            tree.links.new(sep.outputs['Green'], mul.inputs[0])
            tree.links.new(mul.outputs[0], bsdf.inputs['Roughness'])

    return mat


# Material Palette matching Scheme 3, R8 Sapphire Ceiling, & D189 Ring Corridor
MAT_SMOKED_TITANIUM = make_pbr_mat(
    'S9_Smoked_Titanium_Soffit',
    base_color=(0.142, 0.118, 0.100),
    metallic=0.64,
    roughness=0.36,
    normal_img=IMG_BRUSHED_NRM,
    normal_strength=0.28,
    orm_img=IMG_BRUSHED_ORM,
    emit_color=(0.045, 0.030, 0.018),
    emit_strength=0.55,
)

MAT_DARK_BRONZE_GASKET = make_pbr_mat(
    'S9_Dark_Bronze_Shadow_Gasket',
    base_color=(0.058, 0.044, 0.034),
    metallic=0.58,
    roughness=0.46,
    normal_img=IMG_BRUSHED_NRM,
    normal_strength=0.20,
    emit_color=(0.018, 0.012, 0.008),
    emit_strength=0.35,
)

MAT_CHAMPAGNE_BRASS = make_pbr_mat(
    'S9_Champagne_Brass_Inlay',
    base_color=(0.70, 0.49, 0.25),
    metallic=0.91,
    roughness=0.21,
    normal_img=IMG_BRUSHED_NRM,
    normal_strength=0.16,
    orm_img=IMG_BRUSHED_ORM,
    emit_color=(0.24, 0.14, 0.06),
    emit_strength=0.78,
)

MAT_COVE_WASHED_BRONZE = make_pbr_mat(
    'S9_Cove_Washed_Satin_Bronze',
    base_color=(0.36, 0.24, 0.13),
    metallic=0.74,
    roughness=0.31,
    normal_img=IMG_BRUSHED_NRM,
    normal_strength=0.24,
    orm_img=IMG_BRUSHED_ORM,
    emit_color=(0.48, 0.26, 0.10),
    emit_strength=0.92,
)

MAT_WARM_COVE_OPAL = make_pbr_mat(
    'S9_Warm_2700K_Cove_Opal',
    base_color=(0.92, 0.68, 0.38),
    metallic=0.0,
    roughness=0.42,
    emit_color=(1.0, 0.62, 0.27),
    emit_strength=2.35,
)

MAT_RING_AMBER_OPAL = make_pbr_mat(
    'S9_Ring_Gallery_Amber_Diffuser',
    base_color=(0.86, 0.56, 0.24),
    metallic=0.0,
    roughness=0.38,
    emit_color=(1.0, 0.55, 0.18),
    emit_strength=2.65,
)

MAT_RING_GUNMETAL = make_pbr_mat(
    'S9_Ring_Satin_Gunmetal',
    base_color=(0.098, 0.104, 0.118),
    metallic=0.66,
    roughness=0.44,
    normal_img=IMG_BRUSHED_NRM,
    normal_strength=0.22,
    orm_img=IMG_BRUSHED_ORM,
    emit_color=(0.025, 0.024, 0.026),
    emit_strength=0.30,
)

MAT_RING_COPPER = make_pbr_mat(
    'S9_Ring_Brushed_Copper_Trim',
    base_color=(0.48, 0.31, 0.17),
    metallic=0.84,
    roughness=0.32,
    normal_img=IMG_BRUSHED_NRM,
    normal_strength=0.20,
    orm_img=IMG_BRUSHED_ORM,
    emit_color=(0.12, 0.072, 0.036),
    emit_strength=0.55,
)

# Scheme 3 (`C3`) Layered 1K PBR Maps for Book-Matched Brushed Smoked-Titanium Chevron Planks
# (4 planks per 0.88 m tile = 220 mm architectural plank pitch -> ~1,163 texels/m in U & V!)
PLANK_COUNT = 4.0
u_plank = (xx / float(N)) * PLANK_COUNT
plank_id = np.floor(u_plank).astype(np.int32) % 4
plank_f = u_plank - np.floor(u_plank)  # [0, 1) across each 220 mm plank
seam_dist = np.minimum(plank_f, 1.0 - plank_f)  # 0 at V-groove seam, 0.5 at plank center

# Layer 1: Base smoked-titanium / warm obsidian-gunmetal alloy + subtle plank-to-plank anodized shift + dark bronze V-grooves
# v40 (R39-02): wider/darker V-grooves + stronger plank-to-plank tone so the chevron reads at 3-15 m eye distance
plank_tone_lut = np.array([0.86, 1.12, 0.93, 1.08], dtype=np.float32)
plank_tone = plank_tone_lut[plank_id]
groove_mask = np.clip((0.036 - seam_dist) / 0.016, 0.0, 1.0)
shoulder_mask = np.exp(-((seam_dist - 0.046) / 0.014) ** 2)
grain_along = (
    0.58 * np.sin(2.0 * np.pi * (yy * 184.0 + 2.5 * np.sin(2.0 * np.pi * xx * 2.0)) / N)
    + 0.28 * np.sin(2.0 * np.pi * (yy * 372.0 - 2.0 * np.cos(2.0 * np.pi * xx * 3.0)) / N)
    + 0.14 * rng.normal(0.0, 1.0, (N, N)).astype(np.float32)
)
plank_patina = (
    0.50
    + 0.18 * np.sin(2.0 * np.pi * (xx * 2.0 + yy * 1.0) / N)
    + 0.12 * np.cos(2.0 * np.pi * (xx * 1.0 - yy * 2.0) / N)
)
# Warmer smoked-titanium / bronze-umber alloy (was reading cool navy under the dark environment in v39)
bc_flat_r = (0.172 + 0.022 * (plank_patina - 0.5) + 0.010 * grain_along) * plank_tone + 0.030 * shoulder_mask
bc_flat_g = (0.138 + 0.018 * (plank_patina - 0.5) + 0.008 * grain_along) * plank_tone + 0.022 * shoulder_mask
bc_flat_b = (0.106 + 0.014 * (plank_patina - 0.5) + 0.006 * grain_along) * plank_tone + 0.012 * shoulder_mask
bc_r = bc_flat_r * (1.0 - groove_mask) + 0.020 * groove_mask
bc_g = bc_flat_g * (1.0 - groove_mask) + 0.015 * groove_mask
bc_b = bc_flat_b * (1.0 - groove_mask) + 0.011 * groove_mask
IMG_RING_CHEVRON_BC = save_rgba_image(
    'S9_Ring_Chevron_Plank_BaseColor',
    np.stack([bc_r, bc_g, bc_b], axis=-1),
    'sRGB',
)

# Layer 2: Crisp V-groove bevel normal + longitudinal brushed metal micro-normal
signed_seam = np.where(plank_f < 0.5, +1.0, -1.0)
bevel_slope = 0.46 * signed_seam * np.exp(-((seam_dist - 0.028) / 0.012) ** 2)
chev_nx = bevel_slope + 0.014 * np.sin(2.0 * np.pi * xx * 24.0 / N) * (1.0 - groove_mask)
chev_ny = 0.058 * grain_along * (1.0 - 0.7 * groove_mask)
chev_nz = np.sqrt(np.maximum(0.08, 1.0 - chev_nx * chev_nx - chev_ny * chev_ny))
IMG_RING_SOFFIT_NRM = save_rgba_image(
    'S9_Ring_Uniform_Soffit_Normal',
    np.stack([0.5 + 0.5 * chev_nx, 0.5 + 0.5 * chev_ny, 0.5 + 0.5 * chev_nz], axis=-1),
    'Non-Color',
)

# Layer 3: Multi-source ORM (R=AO with darkened V-grooves, G=Satin Brushed Roughness, B=Anodized Metallic)
chev_ao = 0.99 * (1.0 - groove_mask) + 0.38 * groove_mask
plank_rough_lut = np.array([0.36, 0.44, 0.39, 0.46], dtype=np.float32)
chev_rough = np.clip(
    (plank_rough_lut[plank_id] + 0.045 * (plank_patina - 0.5) + 0.025 * grain_along) * (1.0 - groove_mask)
    + 0.56 * groove_mask,
    0.22,
    0.65,
)
chev_metal = 0.55 * (1.0 - groove_mask) + 0.30 * groove_mask
IMG_RING_SOFFIT_ORM = save_rgba_image(
    'S9_Ring_Uniform_Soffit_ORM',
    np.stack([chev_ao, chev_rough, chev_metal], axis=-1),
    'Non-Color',
)

MAT_RING_UNIFORM_SOFFIT = make_pbr_mat(
    'S9_Ring_Uniform_Satin_Soffit',
    base_color=(0.172, 0.138, 0.106),
    metallic=0.55,
    roughness=0.41,
    base_color_img=IMG_RING_CHEVRON_BC,
    normal_img=IMG_RING_SOFFIT_NRM,
    normal_strength=0.55,
    orm_img=IMG_RING_SOFFIT_ORM,
    use_direct_orm=True,
    emit_color=(0.060, 0.042, 0.026),
    emit_strength=0.42,
)

# R39-03: satin smoked-glass spine deck (softer than the hall mirror so the RING / W plaque is not mirrored crisply)
MAT_RING_SPINE_GLASS = make_pbr_mat(
    'S9_Ring_Spine_Smoked_Glass',
    base_color=(0.070, 0.064, 0.062),
    metallic=0.62,
    roughness=0.34,
)

MAT_RING_ICE_CYAN_SPINE = make_pbr_mat(
    'S9_Ring_Ice_Cyan_Spine_Fillet',
    base_color=(0.28, 0.84, 0.96),
    metallic=0.06,
    roughness=0.24,
    emit_color=(0.20, 0.84, 0.98),
    emit_strength=1.85,
)

MAT_ICE_CYAN_FILLET = make_pbr_mat(
    'S9_Ice_Cyan_Optical_Fillet',
    base_color=(0.32, 0.85, 0.94),
    metallic=0.05,
    roughness=0.28,
    emit_color=(0.24, 0.86, 0.98),
    emit_strength=1.52,
)

# Optically flat (0,-1,0) tempered smoked-obsidian mirror-glass plate
MAT_OBSIDIAN_MIRROR = make_pbr_mat(
    'S9_Smoked_Obsidian_Mirror_Glass',
    base_color=(0.108, 0.100, 0.106),
    metallic=0.94,
    roughness=0.092,
)


# ===========================================================================
# 2. High-Poly Architectural Geometry Builders (ForgeaX Y-up -> Blender Z-up)
# ===========================================================================
class ArchMeshBuilder:
    def __init__(self, name: str, recalc_manifold_normals: bool = False, custom_uv_fn=None):
        self.name = name
        self.recalc_manifold_normals = recalc_manifold_normals
        self.custom_uv_fn = custom_uv_fn
        self.bm = bmesh.new()
        self.mats: list[bpy.types.Material] = []
        self.mat_map: dict[str, int] = {}

    def mat_idx(self, mat: bpy.types.Material) -> int:
        if mat.name not in self.mat_map:
            self.mat_map[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_map[mat.name]

    def add_quad_e(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
        mat: bpy.types.Material,
        flip: bool = False,
    ):
        pts = [p3, p2, p1, p0] if flip else [p0, p1, p2, p3]
        verts = [self.bm.verts.new(e2b(*p)) for p in pts]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self.mat_idx(mat)
            f.smooth = False
        except ValueError:
            pass

    def add_poly_e(self, pts_e: list[tuple[float, float, float]], mat: bpy.types.Material, flip: bool = False):
        pts = list(reversed(pts_e)) if flip else pts_e
        if len(pts) < 3:
            return
        verts = [self.bm.verts.new(e2b(*p)) for p in pts]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self.mat_idx(mat)
            f.smooth = False
        except ValueError:
            pass

    def add_rect_ring_section(
        self,
        cx: float,
        cz: float,
        base_hx: float,
        base_hz: float,
        profile: list[tuple[float, float, bpy.types.Material]],
        inward_sign: float = -1.0,
        flip_winding: bool = False,
    ):
        loops = []
        for off, wy, mat in profile:
            hx = base_hx + inward_sign * off
            hz = base_hz + inward_sign * off
            ring_pts = [
                (cx - hx, wy, cz - hz),
                (cx + hx, wy, cz - hz),
                (cx + hx, wy, cz + hz),
                (cx - hx, wy, cz + hz),
            ]
            loops.append((ring_pts, mat))

        for k in range(len(loops) - 1):
            pts_a, _ = loops[k]
            pts_b, mat_seg = loops[k + 1]
            for side in range(4):
                nxt = (side + 1) % 4
                self.add_quad_e(
                    pts_a[side],
                    pts_a[nxt],
                    pts_b[nxt],
                    pts_b[side],
                    mat_seg,
                    flip=flip_winding,
                )

    def add_closed_loop_solid(
        self,
        path_xz: list[tuple[float, float]],
        section: list[tuple[float, float, bpy.types.Material]],
    ):
        """Sweeps a closed 2D cross-section `[(lateral_offset, world_y, segment_mat), ...]`
        around a closed XZ polygon `path_xz` with exact angle-bisector mitered corners!
        For a path ordered `(-X,-Z) -> (+X,-Z) -> (+X,+Z) -> (-X,+Z)`, right-hand normal
        points INWARD toward the loop interior (`lateral_offset > 0` = inward).
        Closed cross-section (`section[0]` connects back to `section[-1]`) forms a 100%
        watertight manifold torus so `recalc_face_normals` guarantees outward normals!
        """
        m = len(path_xz)
        assert m >= 3
        seg_normals: list[tuple[float, float]] = []
        for i in range(m):
            x0, z0 = path_xz[i]
            x1, z1 = path_xz[(i + 1) % m]
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz)
            assert ln > 1e-5, f'Zero-length segment at {i}'
            ux, uz = dx / ln, dz / ln
            # Right-hand perpendicular in XZ (`(-uz, ux)`):
            # For (-1,-1)->(+1,-1): dx=+2, dz=0 -> ux=1, uz=0 -> n=(0, +1) = INWARD!
            seg_normals.append((-uz, ux))

        miters: list[tuple[float, float]] = []
        for i in range(m):
            na = seg_normals[(i - 1) % m]
            nb = seg_normals[i]
            bx, bz = na[0] + nb[0], na[1] + nb[1]
            bl = math.hypot(bx, bz)
            if bl < 1e-5:
                miters.append(nb)
            else:
                bx, bz = bx / bl, bz / bl
                dot = max(0.25, bx * nb[0] + bz * nb[1])
                miters.append((bx / dot, bz / dot))

        k_sec = len(section)
        rings: list[list[tuple[float, float, float]]] = []
        for off, wy, _ in section:
            ring = [(path_xz[i][0] + off * miters[i][0], wy, path_xz[i][1] + off * miters[i][1]) for i in range(m)]
            rings.append(ring)

        for s in range(k_sec):
            s_nxt = (s + 1) % k_sec
            mat_seg = section[s][2]
            ra = rings[s]
            rb = rings[s_nxt]
            for i in range(m):
                j = (i + 1) % m
                self.add_quad_e(ra[i], ra[j], rb[j], rb[i], mat_seg)

    def add_linear_solid_bar(
        self,
        ax: float,
        az: float,
        bx: float,
        bz: float,
        section: list[tuple[float, float, bpy.types.Material]],
        cap_mat: bpy.types.Material,
    ):
        """Sweeps a closed 2D cross-section `[(lateral_offset, world_y, segment_mat), ...]`
        from `(ax, az)` to `(bx, bz)` with watertight end caps.
        Right-hand lateral offset `(+px, +pz) = (-uz, +ux)`.
        """
        dx, dz = bx - ax, bz - az
        ln = math.hypot(dx, dz)
        if ln < 1e-5:
            return
        ux, uz = dx / ln, dz / ln
        px, pz = -uz, ux
        ring_a = [(ax + off * px, wy, az + off * pz) for off, wy, _ in section]
        ring_b = [(bx + off * px, wy, bz + off * pz) for off, wy, _ in section]
        k_sec = len(section)
        for s in range(k_sec):
            s_nxt = (s + 1) % k_sec
            self.add_quad_e(ring_a[s], ring_b[s], ring_b[s_nxt], ring_a[s_nxt], section[s][2])
        self.add_poly_e(ring_a, cap_mat, flip=True)
        self.add_poly_e(ring_b, cap_mat, flip=False)

    def add_subdivided_mirror_plane(
        self,
        x0: float,
        x1: float,
        z0: float,
        z1: float,
        wy: float,
        nx: int,
        nz: int,
        mat: bpy.types.Material,
    ):
        """Creates a perfectly flat downward-facing (`normal = (0, -1, 0)`) subdivided plane."""
        xs = np.linspace(x0, x1, nx + 1)
        zs = np.linspace(z0, z1, nz + 1)
        for i in range(nx):
            xa, xb = float(xs[i]), float(xs[i + 1])
            for j in range(nz):
                za, zb = float(zs[j]), float(zs[j + 1])
                self.add_quad_e(
                    (xa, wy, za),
                    (xb, wy, za),
                    (xb, wy, zb),
                    (xa, wy, zb),
                    mat,
                    flip=False,
                )

    def add_muntin_bar(
        self,
        ax: float,
        az: float,
        bx: float,
        bz: float,
        y_glass: float,
        half_w: float = 0.018,
        drop: float = 0.022,
    ):
        sec = [
            (-half_w - 0.0030, y_glass, MAT_DARK_BRONZE_GASKET),
            (-half_w, y_glass - 0.0040, MAT_CHAMPAGNE_BRASS),
            (-half_w + 0.0012, y_glass - drop + 0.0038, MAT_CHAMPAGNE_BRASS),
            (-half_w + 0.0048, y_glass - drop, MAT_CHAMPAGNE_BRASS),
            (+half_w - 0.0048, y_glass - drop, MAT_CHAMPAGNE_BRASS),
            (+half_w - 0.0012, y_glass - drop + 0.0038, MAT_CHAMPAGNE_BRASS),
            (+half_w, y_glass - 0.0040, MAT_DARK_BRONZE_GASKET),
            (+half_w + 0.0030, y_glass, MAT_DARK_BRONZE_GASKET),
        ]
        self.add_linear_solid_bar(ax, az, bx, bz, sec, MAT_CHAMPAGNE_BRASS)

    def add_octagon_boss(
        self,
        cx: float,
        cz: float,
        y_glass: float,
        radius: float = 0.052,
        drop: float = 0.024,
        ring_mats: tuple[bpy.types.Material, bpy.types.Material] | None = None,
    ):
        dark_m, bright_m = ring_mats if ring_mats else (MAT_DARK_BRONZE_GASKET, MAT_CHAMPAGNE_BRASS)
        sides = 8
        rings = [
            (radius + 0.008, y_glass, dark_m),
            (radius, y_glass - 0.005, dark_m),
            (radius - 0.003, y_glass - drop + 0.005, bright_m),
            (radius - 0.010, y_glass - drop, bright_m),
            (radius * 0.48, y_glass - drop, bright_m),
            (radius * 0.42, y_glass - drop + 0.004, dark_m),
        ]
        # Top cap so it's also a closed manifold solid if `recalc_manifold_normals=True`
        top_pts = [
            (
                cx + (radius + 0.008) * math.cos((i + 0.5) * math.tau / sides),
                y_glass + 0.003,
                cz + (radius + 0.008) * math.sin((i + 0.5) * math.tau / sides),
            )
            for i in range(sides)
        ]
        self.add_poly_e(top_pts, dark_m, flip=True)
        prev_pts = top_pts
        for r, wy, mat in rings:
            pts = [
                (
                    cx + r * math.cos((i + 0.5) * math.tau / sides),
                    wy,
                    cz + r * math.sin((i + 0.5) * math.tau / sides),
                )
                for i in range(sides)
            ]
            for i in range(sides):
                j = (i + 1) % sides
                self.add_quad_e(prev_pts[i], prev_pts[j], pts[j], pts[i], mat)
            prev_pts = pts
        self.add_poly_e(prev_pts, bright_m, flip=False)

    def add_surface_trim_frame(
        self,
        cx: float,
        cz: float,
        hx: float,
        hz: float,
        y_ceil: float = 7.534,
        drop: float = 0.026,
        width: float = 0.088,
    ):
        prof = [
            (0.000, y_ceil, MAT_DARK_BRONZE_GASKET),
            (0.005, y_ceil - 0.005, MAT_DARK_BRONZE_GASKET),
            (0.012, y_ceil - drop + 0.005, MAT_SMOKED_TITANIUM),
            (0.018, y_ceil - drop, MAT_CHAMPAGNE_BRASS),
            (0.032, y_ceil - drop, MAT_CHAMPAGNE_BRASS),
            (0.036, y_ceil - drop + 0.003, MAT_SMOKED_TITANIUM),
            (width - 0.036, y_ceil - drop + 0.003, MAT_SMOKED_TITANIUM),
            (width - 0.032, y_ceil - drop, MAT_CHAMPAGNE_BRASS),
            (width - 0.018, y_ceil - drop, MAT_CHAMPAGNE_BRASS),
            (width - 0.012, y_ceil - drop + 0.005, MAT_SMOKED_TITANIUM),
            (width - 0.005, y_ceil - 0.005, MAT_DARK_BRONZE_GASKET),
            (width, y_ceil, MAT_DARK_BRONZE_GASKET),
        ]
        self.add_rect_ring_section(cx, cz, hx, hz, prof, inward_sign=-1.0)

    def finalize(self) -> bpy.types.Object:
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        if self.recalc_manifold_normals:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()

        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()

        for m in self.mats:
            mesh.materials.append(m)

        uv0 = mesh.uv_layers.new(name='UVMap')
        uv1 = mesh.uv_layers.new(name='DetailUV')
        for poly in mesh.polygons:
            n = poly.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            axes = ((1, 2), (0, 2), (0, 1))[ax]
            c_co = poly.center
            cx_e, cy_e, cz_e = float(c_co.x), float(c_co.z), float(-c_co.y)
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                if self.custom_uv_fn is not None:
                    uv0.data[li].uv = self.custom_uv_fn(float(co.x), float(co.z), float(-co.y), cx_e, cz_e)
                else:
                    uv0.data[li].uv = (co[axes[0]] / 1.75, co[axes[1]] / 1.75)
                uv1.data[li].uv = ((co.x + 14.3) / 28.6, (co.y + 0.3) / 44.6)

        mesh.uv_layers.active_index = 0
        bmesh_tri = bmesh.new()
        bmesh_tri.from_mesh(mesh)
        bmesh.ops.triangulate(bmesh_tri, faces=bmesh_tri.faces)
        bmesh_tri.to_mesh(mesh)
        bmesh_tri.free()
        mesh.update()

        obj = bpy.data.objects.new(self.name, mesh)
        scene.collection.objects.link(obj)
        return obj


def build_coffer_profile(
    y_ceil: float,
    y_drop: float,
    y_mirror: float,
    include_cyan_fillet: bool = True,
) -> list[tuple[float, float, bpy.types.Material]]:
    prof: list[tuple[float, float, bpy.types.Material]] = [
        (0.000, y_ceil + 0.004, MAT_DARK_BRONZE_GASKET),
        (0.000, y_ceil, MAT_DARK_BRONZE_GASKET),
        (0.008, y_ceil - 0.006, MAT_DARK_BRONZE_GASKET),
        (0.014, y_drop + 0.008, MAT_SMOKED_TITANIUM),
        (0.022, y_drop, MAT_CHAMPAGNE_BRASS),
        (0.044, y_drop, MAT_CHAMPAGNE_BRASS),
        (0.049, y_drop + 0.003, MAT_SMOKED_TITANIUM),
        (0.305, y_drop + 0.003, MAT_SMOKED_TITANIUM),
        (0.310, y_drop, MAT_CHAMPAGNE_BRASS),
        (0.334, y_drop, MAT_CHAMPAGNE_BRASS),
        (0.342, y_drop + 0.008, MAT_CHAMPAGNE_BRASS),
        (0.342, y_drop + 0.052, MAT_DARK_BRONZE_GASKET),
        (0.326, y_drop + 0.052, MAT_DARK_BRONZE_GASKET),
        (0.326, y_drop + 0.042, MAT_DARK_BRONZE_GASKET),
        (0.388, y_drop + 0.088, MAT_WARM_COVE_OPAL),
        (0.415, y_drop + 0.145, MAT_COVE_WASHED_BRONZE),
        (0.470, y_mirror - 0.085, MAT_COVE_WASHED_BRONZE),
        (0.492, y_mirror - 0.075, MAT_CHAMPAGNE_BRASS),
        (0.520, y_mirror - 0.026, MAT_SMOKED_TITANIUM),
    ]
    if include_cyan_fillet:
        prof.extend([
            (0.532, y_mirror - 0.022, MAT_DARK_BRONZE_GASKET),
            (0.546, y_mirror - 0.014, MAT_ICE_CYAN_FILLET),
            (0.554, y_mirror - 0.004, MAT_CHAMPAGNE_BRASS),
            (0.560, y_mirror, MAT_DARK_BRONZE_GASKET),
        ])
    else:
        prof.extend([
            (0.544, y_mirror - 0.014, MAT_CHAMPAGNE_BRASS),
            (0.554, y_mirror - 0.004, MAT_CHAMPAGNE_BRASS),
            (0.560, y_mirror, MAT_DARK_BRONZE_GASKET),
        ])
    return prof


# ===========================================================================
# 3. Zone A: Unified Full-Hall Mirror Vault (`S9_HALL_COFFER_AND_MIRROR` + `S9_HALL_BRASS_LATTICE`)
# ===========================================================================
# Continuous Cutout in ARCH_ROOF_SLAB: X in [-6.10, +6.10], Z in [-36.65, -2.35] (34.30 m continuous!)
# Outer Collar overlaps ARCH_ROOF_SLAB by 120 mm (`hx = 6.22`, `hz = 17.27` around `(0.0, -19.50)` -> Z in [-36.77, -2.23])
HALL_CX, HALL_CZ = 0.0, -19.50
HALL_COLLAR_HX, HALL_COLLAR_HZ = 6.22, 17.27
HALL_MIRROR_Y = 7.780
HALL_DROP_Y = 7.452
CEIL_Y = 7.534

hall_shell = ArchMeshBuilder('S9_HALL_COFFER_AND_MIRROR', recalc_manifold_normals=False)

# 3A. Single Unbroken 34.54 m Two-Step Recessed Hall Coffer Collar & Mirror-Glass Vault
hall_prof = build_coffer_profile(CEIL_Y, HALL_DROP_Y, HALL_MIRROR_Y, include_cyan_fillet=True)
hall_shell.add_rect_ring_section(HALL_CX, HALL_CZ, HALL_COLLAR_HX, HALL_COLLAR_HZ, hall_prof, inward_sign=-1.0)

mirror_hx = HALL_COLLAR_HX - 0.560  # 5.66 m -> 11.32 m wide
mirror_hz = HALL_COLLAR_HZ - 0.560  # 16.71 m -> 33.42 m continuous length (Z in [-36.21, -2.79])
hall_shell.add_subdivided_mirror_plane(
    HALL_CX - mirror_hx,
    HALL_CX + mirror_hx,
    HALL_CZ - mirror_hz,
    HALL_CZ + mirror_hz,
    HALL_MIRROR_Y,
    nx=18,
    nz=48,
    mat=MAT_OBSIDIAN_MIRROR,
)

# Continuous light-tight matte dark plenum cap above the entire 34.54 m vault (`Y = 7.840 m`)
hall_shell.add_subdivided_mirror_plane(
    HALL_CX - HALL_COLLAR_HX,
    HALL_CX + HALL_COLLAR_HX,
    HALL_CZ - HALL_COLLAR_HZ,
    HALL_CZ + HALL_COLLAR_HZ,
    HALL_MIRROR_Y + 0.060,
    nx=2,
    nz=6,
    mat=MAT_DARK_BRONZE_GASKET,
)

# 3B. Continuous Full-Hall Stepped Smoked-Titanium & 2700K Warm-Gold Perimeter Cove Frame
# Spans X in [-7.92, +7.92], Z in [-41.45, -1.85] (center = (0.0, -21.65), hx = 7.92, hz = 19.80),
# running UNBROKEN from Entrance across the 2F Skybridge to the Stage Header while clearing all 6 vents,
# all 4 Foyer chandelier medallions (|X| >= 8.626), and all 10 Stage-front louvre bars!
outer_hall_prof = [
    (0.000, CEIL_Y + 0.003, MAT_DARK_BRONZE_GASKET),
    (0.000, CEIL_Y, MAT_DARK_BRONZE_GASKET),
    (0.010, CEIL_Y - 0.056, MAT_SMOKED_TITANIUM),
    (0.022, CEIL_Y - 0.062, MAT_CHAMPAGNE_BRASS),
    (0.048, CEIL_Y - 0.062, MAT_CHAMPAGNE_BRASS),
    (0.055, CEIL_Y - 0.058, MAT_SMOKED_TITANIUM),
    (0.240, CEIL_Y - 0.058, MAT_SMOKED_TITANIUM),
    (0.252, CEIL_Y - 0.062, MAT_CHAMPAGNE_BRASS),
    (0.272, CEIL_Y - 0.062, MAT_CHAMPAGNE_BRASS),
    (0.278, CEIL_Y - 0.032, MAT_WARM_COVE_OPAL),
    (0.310, CEIL_Y - 0.006, MAT_COVE_WASHED_BRONZE),
    (0.330, CEIL_Y, MAT_DARK_BRONZE_GASKET),
]
hall_shell.add_rect_ring_section(0.0, -21.65, 7.92, 19.80, outer_hall_prof, inward_sign=-1.0)

# 3C. Flanking Smoked-Titanium Soffit Infill Panels sealing the old R8 `Z = -19.80` bisecting groove
# (`|X| in [6.18, 13.64], Z in [-20.54, -19.06], Y = 7.534 m`) so the flanking perimeter soffits are 100% continuous!
for side_s in (-1.0, +1.0):
    xa, xb = sorted((side_s * 6.18, side_s * 13.64))
    hall_shell.add_subdivided_mirror_plane(xa, xb, -20.54, -19.06, CEIL_Y, nx=4, nz=2, mat=MAT_SMOKED_TITANIUM)

# 3D. Continuous Architectural Surface Trim Frames around the 4 Foyer Chandeliers & 2 Stage Louvre Banks
# West Foyer continuous bay (`X in [-12.55, -8.25], Z in [-18.40, -3.20]`, clearing Vent (0,0) at Z=-2.72)
hall_shell.add_surface_trim_frame(-10.40, -10.80, 2.15, 7.60, y_ceil=CEIL_Y, drop=0.026, width=0.088)
# East Foyer continuous bay (`X in [+8.25, +12.55], Z in [-18.40, -3.20]`, enclosing East chandeliers & Vent (5,2) cleanly)
hall_shell.add_surface_trim_frame(+10.40, -10.80, 2.15, 7.60, y_ceil=CEIL_Y, drop=0.026, width=0.088)
# West & East Stage-Front Louvre Banks (`X = ±3.52, Z = -39.20`)
hall_shell.add_surface_trim_frame(-3.52, -39.20, 2.05, 1.92, y_ceil=CEIL_Y, drop=0.022, width=0.075)
hall_shell.add_surface_trim_frame(+3.52, -39.20, 2.05, 1.92, y_ceil=CEIL_Y, drop=0.022, width=0.075)

obj_hall_shell = hall_shell.finalize()


# 3E. Continuous 33.38 m 3D Beveled Champagne-Brass Art-Deco Muntin Lattice (`S9_HALL_BRASS_LATTICE`)
# Unites Foyer Sunburst Bay + Skybridge Linking Medallion Bay + Dancefloor Atrium X-Diamond Bay!
hall_lattice = ArchMeshBuilder('S9_HALL_BRASS_LATTICE', recalc_manifold_normals=True)
xL = -mirror_hx + 0.02  # -5.64
xR = +mirror_hx - 0.02  # +5.64
zN = HALL_CZ - mirror_hz + 0.02  # -36.19 (North / Stage end)
zS = HALL_CZ + mirror_hz - 0.02  # -2.81  (South / Entrance end)

FOYER_BAY_CZ = -9.70
BRIDGE_BAY_CZ = -20.50
ATRIUM_BAY_CZ = -30.30
Z_FB = -16.60   # Foyer-to-Bridge interlocking diamond node
Z_BA = -24.40   # Bridge-to-Atrium interlocking diamond node

# Unbroken full-length longitudinal side spines (`X = ±2.85`, `Z = -36.19..-2.81`)
for x_div in (-2.85, +2.85):
    hall_lattice.add_muntin_bar(x_div, zS, x_div, zN, HALL_MIRROR_Y, half_w=0.015, drop=0.018)

# --- South Foyer Sunburst & Double-Octagon Bay (`Z in [-16.60, -2.81]`, center `-9.70`) ---
oct_rx, oct_rz = 1.28, 1.62
oct_pts = [
    (-oct_rx * 0.45, FOYER_BAY_CZ + oct_rz),
    (+oct_rx * 0.45, FOYER_BAY_CZ + oct_rz),
    (+oct_rx, FOYER_BAY_CZ + oct_rz * 0.45),
    (+oct_rx, FOYER_BAY_CZ - oct_rz * 0.45),
    (+oct_rx * 0.45, FOYER_BAY_CZ - oct_rz),
    (-oct_rx * 0.45, FOYER_BAY_CZ - oct_rz),
    (-oct_rx, FOYER_BAY_CZ - oct_rz * 0.45),
    (-oct_rx, FOYER_BAY_CZ + oct_rz * 0.45),
]
for i in range(8):
    j = (i + 1) % 8
    hall_lattice.add_muntin_bar(
        oct_pts[i][0], oct_pts[i][1], oct_pts[j][0], oct_pts[j][1], HALL_MIRROR_Y, half_w=0.021, drop=0.024
    )
in_rx, in_rz = 0.72, 0.92
in_pts = [(p[0] * (in_rx / oct_rx), FOYER_BAY_CZ + (p[1] - FOYER_BAY_CZ) * (in_rz / oct_rz)) for p in oct_pts]
for i in range(8):
    j = (i + 1) % 8
    hall_lattice.add_muntin_bar(
        in_pts[i][0], in_pts[i][1], in_pts[j][0], in_pts[j][1], HALL_MIRROR_Y, half_w=0.016, drop=0.019
    )

# Foyer full-span inscribed diamond (`(0, zS) -> (xR, -9.70) -> (0, Z_FB) -> (xL, -9.70)`)
foyer_diamond = [(0.0, zS), (xR, FOYER_BAY_CZ), (0.0, Z_FB), (xL, FOYER_BAY_CZ)]
for i in range(4):
    j = (i + 1) % 4
    hall_lattice.add_muntin_bar(
        foyer_diamond[i][0], foyer_diamond[i][1], foyer_diamond[j][0], foyer_diamond[j][1],
        HALL_MIRROR_Y, half_w=0.020, drop=0.023,
    )

# Foyer radiating sunburst rays
foyer_rays = [
    (oct_pts[1], (xR, zS)),
    (oct_pts[2], (xR, FOYER_BAY_CZ + 3.45)),
    (oct_pts[3], (xR, FOYER_BAY_CZ - 3.45)),
    (oct_pts[4], (xR, Z_FB)),
    (oct_pts[5], (xL, Z_FB)),
    (oct_pts[6], (xL, FOYER_BAY_CZ - 3.45)),
    (oct_pts[7], (xL, FOYER_BAY_CZ + 3.45)),
    (oct_pts[0], (xL, zS)),
]
for (sx, sz), (tx, tz) in foyer_rays:
    hall_lattice.add_muntin_bar(sx, sz, tx, tz, HALL_MIRROR_Y, half_w=0.017, drop=0.020)

# Foyer central spines & cross-ribs (stopping cleanly at octagon)
hall_lattice.add_muntin_bar(0.0, zS, 0.0, FOYER_BAY_CZ + oct_rz, HALL_MIRROR_Y, half_w=0.019, drop=0.022)
hall_lattice.add_muntin_bar(0.0, FOYER_BAY_CZ - oct_rz, 0.0, Z_FB, HALL_MIRROR_Y, half_w=0.019, drop=0.022)
hall_lattice.add_muntin_bar(xL, FOYER_BAY_CZ, -oct_rx, FOYER_BAY_CZ, HALL_MIRROR_Y, half_w=0.019, drop=0.022)
hall_lattice.add_muntin_bar(+oct_rx, FOYER_BAY_CZ, xR, FOYER_BAY_CZ, HALL_MIRROR_Y, half_w=0.019, drop=0.022)
for z_div in (FOYER_BAY_CZ + 3.45, FOYER_BAY_CZ - 3.45, Z_FB):
    hall_lattice.add_muntin_bar(xL, z_div, xR, z_div, HALL_MIRROR_Y, half_w=0.016, drop=0.019)

# --- Central Skybridge Interlocking Diamond Bay (`Z in [-24.40, -16.60]`, center `-20.50`) ---
# Directly links Foyer apex `(0, Z_FB)` to Atrium apex `(0, Z_BA)` with zero break!
bridge_diamond = [(0.0, Z_FB), (xR, BRIDGE_BAY_CZ), (0.0, Z_BA), (xL, BRIDGE_BAY_CZ)]
for i in range(4):
    j = (i + 1) % 4
    hall_lattice.add_muntin_bar(
        bridge_diamond[i][0], bridge_diamond[i][1], bridge_diamond[j][0], bridge_diamond[j][1],
        HALL_MIRROR_Y, half_w=0.020, drop=0.023,
    )
# Inner Skybridge diamond medallion + continuous central & transverse spines + corner X-diagonals
bridge_inner = [
    (0.0, BRIDGE_BAY_CZ + 1.55),
    (+1.48, BRIDGE_BAY_CZ),
    (0.0, BRIDGE_BAY_CZ - 1.55),
    (-1.48, BRIDGE_BAY_CZ),
]
for i in range(4):
    j = (i + 1) % 4
    hall_lattice.add_muntin_bar(
        bridge_inner[i][0], bridge_inner[i][1], bridge_inner[j][0], bridge_inner[j][1],
        HALL_MIRROR_Y, half_w=0.016, drop=0.019,
    )
hall_lattice.add_muntin_bar(0.0, Z_FB, 0.0, Z_BA, HALL_MIRROR_Y, half_w=0.020, drop=0.023)
hall_lattice.add_muntin_bar(xL, BRIDGE_BAY_CZ, xR, BRIDGE_BAY_CZ, HALL_MIRROR_Y, half_w=0.019, drop=0.022)
hall_lattice.add_muntin_bar(xL, Z_FB, xR, Z_BA, HALL_MIRROR_Y, half_w=0.016, drop=0.019)
hall_lattice.add_muntin_bar(xR, Z_FB, xL, Z_BA, HALL_MIRROR_Y, half_w=0.016, drop=0.019)
hall_lattice.add_muntin_bar(xL, Z_BA, xR, Z_BA, HALL_MIRROR_Y, half_w=0.016, drop=0.019)

# --- North Dancefloor Atrium X-Diamond Bay (`Z in [-36.19, -24.40]`, center `-30.30`) ---
hall_lattice.add_muntin_bar(0.0, Z_BA, 0.0, zN, HALL_MIRROR_Y, half_w=0.021, drop=0.024)
hall_lattice.add_muntin_bar(xL, ATRIUM_BAY_CZ, xR, ATRIUM_BAY_CZ, HALL_MIRROR_Y, half_w=0.020, drop=0.023)
atrium_diamond = [(0.0, Z_BA), (xR, ATRIUM_BAY_CZ), (0.0, zN), (xL, ATRIUM_BAY_CZ)]
for i in range(4):
    j = (i + 1) % 4
    hall_lattice.add_muntin_bar(
        atrium_diamond[i][0], atrium_diamond[i][1], atrium_diamond[j][0], atrium_diamond[j][1],
        HALL_MIRROR_Y, half_w=0.021, drop=0.024,
    )
hall_lattice.add_muntin_bar(xL, Z_BA, xR, zN, HALL_MIRROR_Y, half_w=0.018, drop=0.021)
hall_lattice.add_muntin_bar(xR, Z_BA, xL, zN, HALL_MIRROR_Y, half_w=0.018, drop=0.021)
atrium_inner = [
    (0.0, ATRIUM_BAY_CZ + 1.85),
    (+1.65, ATRIUM_BAY_CZ),
    (0.0, ATRIUM_BAY_CZ - 1.85),
    (-1.65, ATRIUM_BAY_CZ),
]
for i in range(4):
    j = (i + 1) % 4
    hall_lattice.add_muntin_bar(
        atrium_inner[i][0], atrium_inner[i][1], atrium_inner[j][0], atrium_inner[j][1],
        HALL_MIRROR_Y, half_w=0.016, drop=0.019,
    )

boss_nodes = (
    [(0.0, zS + 0.04), (0.0, Z_FB), (0.0, BRIDGE_BAY_CZ), (0.0, Z_BA), (0.0, ATRIUM_BAY_CZ), (0.0, zN - 0.04)]
    + [(xL + 0.04, FOYER_BAY_CZ), (xR - 0.04, FOYER_BAY_CZ),
       (xL + 0.04, BRIDGE_BAY_CZ), (xR - 0.04, BRIDGE_BAY_CZ),
       (xL + 0.04, ATRIUM_BAY_CZ), (xR - 0.04, ATRIUM_BAY_CZ)]
    + oct_pts + bridge_inner + atrium_inner
)
for bx, bz in boss_nodes:
    hall_lattice.add_octagon_boss(bx, bz, HALL_MIRROR_Y, radius=0.050, drop=0.024)

obj_hall_lattice = hall_lattice.finalize()


# ===========================================================================
# 4. Zone B1: Continuous 2F VIP Gallery Ceiling Coves (`S9_2F_GALLERY_CONTINUOUS_COVE`)
# ===========================================================================
# Replaces the broken 2-piece `Gallery grazer valance` & `Gallery grazer diffuser`
# with ONE unbroken `23.59 m` sculpted architectural valance & 2700K wall-grazing
# diffuser along both West (`X < 0`) and East (`X > 0`) 2F galleries (`Z in [-43.45, -19.86]`)!
gal2f = ArchMeshBuilder('S9_2F_GALLERY_CONTINUOUS_COVE', recalc_manifold_normals=True)

for side in (-1.0, +1.0):
    # Sweeping from South (`zA = -19.86`) to North (`zB = -43.45`):
    # `ux = 0, uz = -1` -> right-hand `px = -uz = +1, pz = 0` (+X)!
    # We define coordinates by `abs_x = 10.14 + d`, so `x = side * abs_x -> offset = side * abs_x`.
    def x_off(abs_x: float) -> float:
        return side * abs_x

    # 1. Sculpted Smoked-Titanium & Champagne-Brass Valance Body (`|X| in [9.865, 10.418], Y in [7.398, 7.534]`)
    valance_sec = [
        (x_off(9.865), 7.534, MAT_DARK_BRONZE_GASKET),
        (x_off(9.865), 7.408, MAT_SMOKED_TITANIUM),
        (x_off(9.878), 7.398, MAT_CHAMPAGNE_BRASS),
        (x_off(9.915), 7.398, MAT_CHAMPAGNE_BRASS),
        (x_off(9.922), 7.416, MAT_DARK_BRONZE_GASKET),
        (x_off(10.090), 7.416, MAT_DARK_BRONZE_GASKET),
        (x_off(10.098), 7.398, MAT_CHAMPAGNE_BRASS),
        (x_off(10.406), 7.398, MAT_SMOKED_TITANIUM),
        (x_off(10.418), 7.410, MAT_DARK_BRONZE_GASKET),
        (x_off(10.418), 7.534, MAT_DARK_BRONZE_GASKET),
    ]
    gal2f.add_linear_solid_bar(0.0, -19.86, 0.0, -43.45, valance_sec, MAT_SMOKED_TITANIUM)

    # 2. Continuous Recessed 2700K Warm Opal Grazing Diffuser (`|X| in [9.932, 10.078], Y in [7.384, 7.415]`)
    diff_sec = [
        (x_off(9.932), 7.415, MAT_DARK_BRONZE_GASKET),
        (x_off(9.940), 7.384, MAT_WARM_COVE_OPAL),
        (x_off(10.070), 7.384, MAT_WARM_COVE_OPAL),
        (x_off(10.078), 7.415, MAT_DARK_BRONZE_GASKET),
    ]
    gal2f.add_linear_solid_bar(0.0, -19.90, 0.0, -43.41, diff_sec, MAT_CHAMPAGNE_BRASS)

obj_gal2f = gal2f.finalize()


# ===========================================================================
# 5. Zone B2: Continuous 1F Under-Gallery Ceiling Soffit & Light Rails (`S9_1F_GALLERY_CONTINUOUS_SOFFIT`)
# ===========================================================================
# Eliminates the 4-dash broken ceiling strips under the West & East 2F galleries (`diag_06`)
# and bridges the soffit gap into `SF_BRIDGE_TRUSS` (`Z = -22.80..-19.88`)!
gal1f = ArchMeshBuilder('S9_1F_GALLERY_CONTINUOUS_SOFFIT', recalc_manifold_normals=True)

for side in (-1.0, +1.0):
    def x1f(abs_x: float) -> float:
        return side * abs_x

    # 1. Unbroken Inner Dancefloor-Edge Cove Rail (`|X| in [8.34, 8.54], Y in [3.356, 3.399], Z in [-43.55, -19.88]`)
    # Sits cleanly 1 mm below the `Y = 3.400 m` transverse girders so zero girders chop through it!
    inner_1f_sec = [
        (x1f(8.340), 3.399, MAT_DARK_BRONZE_GASKET),
        (x1f(8.340), 3.364, MAT_SMOKED_TITANIUM),
        (x1f(8.352), 3.356, MAT_CHAMPAGNE_BRASS),
        (x1f(8.382), 3.356, MAT_CHAMPAGNE_BRASS),
        (x1f(8.392), 3.362, MAT_WARM_COVE_OPAL),
        (x1f(8.498), 3.362, MAT_WARM_COVE_OPAL),
        (x1f(8.508), 3.356, MAT_CHAMPAGNE_BRASS),
        (x1f(8.532), 3.356, MAT_SMOKED_TITANIUM),
        (x1f(8.540), 3.399, MAT_DARK_BRONZE_GASKET),
    ]
    gal1f.add_linear_solid_bar(0.0, -19.88, 0.0, -43.55, inner_1f_sec, MAT_CHAMPAGNE_BRASS)

    # 2. Unbroken Outer Booth-Wall Grazing Rail (`|X| in [13.56, 13.75], Y in [3.356, 3.399], Z in [-43.55, -19.88]`)
    outer_1f_sec = [
        (x1f(13.560), 3.399, MAT_DARK_BRONZE_GASKET),
        (x1f(13.568), 3.356, MAT_SMOKED_TITANIUM),
        (x1f(13.592), 3.356, MAT_CHAMPAGNE_BRASS),
        (x1f(13.602), 3.362, MAT_WARM_COVE_OPAL),
        (x1f(13.715), 3.362, MAT_WARM_COVE_OPAL),
        (x1f(13.725), 3.356, MAT_CHAMPAGNE_BRASS),
        (x1f(13.750), 3.364, MAT_DARK_BRONZE_GASKET),
        (x1f(13.750), 3.399, MAT_DARK_BRONZE_GASKET),
    ]
    gal1f.add_linear_solid_bar(0.0, -19.88, 0.0, -43.55, outer_1f_sec, MAT_CHAMPAGNE_BRASS)

    # 3. Smoked-Titanium Soffit Bridge Transition Infill (`|X| in [8.35, 13.76], Z in [-22.82, -22.42], Y in [3.646, 3.686]`)
    infill_sec = [
        (x1f(8.35), 3.686, MAT_DARK_BRONZE_GASKET),
        (x1f(8.35), 3.646, MAT_SMOKED_TITANIUM),
        (x1f(13.76), 3.646, MAT_SMOKED_TITANIUM),
        (x1f(13.76), 3.686, MAT_DARK_BRONZE_GASKET),
    ]
    gal1f.add_linear_solid_bar(0.0, -22.42, 0.0, -22.82, infill_sec, MAT_SMOKED_TITANIUM)

obj_gal1f = gal1f.finalize()


# ===========================================================================
# 6. Zone C: User-Approved Scheme 3 (`C3`) Ring Corridor Ceiling System
#    - `S9_RING_CONTINUOUS_SOFFIT`: Book-Matched Brushed Smoked-Titanium Chevron Plank Deck (`Y = 2.985 m`)
#    - `S9_RING_CORRIDOR_CONTINUOUS_COVES`: Multi-Step 2700K Warm-Gold, Satin-Bronze & Champagne-Brass Cornices
#    - `S9_RING_SPINE_MIRROR_DECK` + `S9_RING_OPTICAL_SPINE_AND_INLAYS`: Central Smoked-Obsidian/Champagne-Brass/Ice-Cyan
#      Spine + Full 4-Wing 3D Hairline Champagne-Brass Art-Deco Diamond & Triple-Line Chevron Marquetry
# ===========================================================================
RING_SOFFIT_Y = 2.985
CHEV_SLOPE = 0.72
CHEV_TILE_U = 0.880  # 4 planks * 220 mm


def ring_chevron_uv(ex: float, _ey: float, ez: float, cx_e: float, cz_e: float) -> tuple[float, float]:
    """Conformal (`∇u · ∇v = 0`) book-matched V-chevron UV mapping per wing & half-corridor!
    Uses polygon centroid `(cx_e, cz_e)` to pick the exact wing & inner/outer half cleanly across shared
    45° corner miter edges and centerline vertices (zero UV stretching on boundary triangles!).
    """
    d_w = -14.300 - cx_e
    d_e = cx_e - 14.300
    d_f = cz_e - 0.300
    d_r = -44.300 - cz_e
    m = max(d_w, d_e, d_f, d_r)
    if m == d_w:
        along = -ez
        lat = ex - (-15.930)
        side_s = +1.0 if (cx_e - (-15.930)) >= 0.0 else -1.0
    elif m == d_e:
        along = -ez
        lat = (-ex) - (-15.930)
        side_s = +1.0 if ((-cx_e) - (-15.930)) >= 0.0 else -1.0
    elif m == d_f:
        along = ex
        lat = (+1.980) - ez
        side_s = +1.0 if ((+1.980) - cz_e) >= 0.0 else -1.0
    else:
        along = ex
        lat = ez - (-45.990)
        side_s = +1.0 if (cz_e - (-45.990)) >= 0.0 else -1.0

    d_abs = side_s * lat
    u = (along + CHEV_SLOPE * d_abs) / CHEV_TILE_U
    v = (lat - CHEV_SLOPE * side_s * along) / CHEV_TILE_U
    return (u, v)


ring_soffit = ArchMeshBuilder(
    'S9_RING_CONTINUOUS_SOFFIT',
    recalc_manifold_normals=False,
    custom_uv_fn=ring_chevron_uv,
)

t_samples = [0.0, 0.55, 1.10, 1.65, 2.20, 2.75, 3.30]


def add_wing_mitered_strip(pt_fn, n_along: int):
    for it in range(len(t_samples) - 1):
        ta, tb = t_samples[it], t_samples[it + 1]
        for iu in range(n_along):
            ua = iu / float(n_along)
            ub = (iu + 1) / float(n_along)
            p00 = pt_fn(ta, ua)
            p10 = pt_fn(tb, ua)
            p11 = pt_fn(tb, ub)
            p01 = pt_fn(ta, ub)
            ring_soffit.add_quad_e(p00, p10, p11, p01, MAT_RING_UNIFORM_SOFFIT, flip=False)


add_wing_mitered_strip(
    lambda t, u: (-14.300 - t, RING_SOFFIT_Y, (0.300 + t) * (1.0 - u) + (-44.300 - t) * u),
    n_along=44,
)
add_wing_mitered_strip(
    lambda t, u: ((-14.300 - t) * (1.0 - u) + (14.300 + t) * u, RING_SOFFIT_Y, -44.300 - t),
    n_along=32,
)
add_wing_mitered_strip(
    lambda t, u: (14.300 + t, RING_SOFFIT_Y, (-44.300 - t) * (1.0 - u) + (0.300 + t) * u),
    n_along=44,
)
add_wing_mitered_strip(
    lambda t, u: ((14.300 + t) * (1.0 - u) + (-14.300 - t) * u, RING_SOFFIT_Y, 0.300 + t),
    n_along=32,
)

obj_ring_soffit = ring_soffit.finalize()


# 6B. `S9_RING_CORRIDOR_CONTINUOUS_COVES`:
# Multi-step 2700K Warm-Gold, Cove-Washed Satin-Bronze, Smoked-Titanium & Hairline Champagne-Brass
# Architectural Perimeter Cornices (`Y in [2.922, 2.986] m`), completely clear of all doorways & basalt piers!
ring_ceil = ArchMeshBuilder('S9_RING_CORRIDOR_CONTINUOUS_COVES', recalc_manifold_normals=True)

outer_ring_cove_sec = [
    (-0.048, 2.986, MAT_RING_GUNMETAL),
    (-0.048, 2.942, MAT_RING_GUNMETAL),
    (-0.034, 2.930, MAT_RING_AMBER_OPAL),
    (-0.004, 2.930, MAT_RING_AMBER_OPAL),
    (+0.006, 2.940, MAT_RING_GUNMETAL),
    (+0.032, 2.940, MAT_COVE_WASHED_BRONZE),
    (+0.036, 2.922, MAT_CHAMPAGNE_BRASS),
    (+0.062, 2.922, MAT_CHAMPAGNE_BRASS),
    (+0.068, 2.938, MAT_COVE_WASHED_BRONZE),
    (+0.104, 2.938, MAT_COVE_WASHED_BRONZE),
    (+0.110, 2.948, MAT_WARM_COVE_OPAL),
    (+0.126, 2.948, MAT_WARM_COVE_OPAL),
    (+0.132, 2.944, MAT_SMOKED_TITANIUM),
    (+0.228, 2.944, MAT_SMOKED_TITANIUM),
    (+0.236, 2.954, MAT_CHAMPAGNE_BRASS),
    (+0.258, 2.954, MAT_CHAMPAGNE_BRASS),
    (+0.268, 2.972, MAT_DARK_BRONZE_GASKET),
    (+0.276, 2.986, MAT_DARK_BRONZE_GASKET),
]

outer_ring_path = [
    (-17.270, -47.290),
    (+17.270, -47.290),
    (+17.270, +3.327),
    (+1.982, +3.327),
    (+1.860, +3.205),
    (-1.860, +3.205),
    (-1.982, +3.327),
    (-17.270, +3.327),
]
ring_ceil.add_closed_loop_solid(outer_ring_path, outer_ring_cove_sec)

inner_ring_cove_sec = [
    (-0.280, 2.986, MAT_DARK_BRONZE_GASKET),
    (-0.272, 2.972, MAT_DARK_BRONZE_GASKET),
    (-0.262, 2.954, MAT_CHAMPAGNE_BRASS),
    (-0.240, 2.954, MAT_CHAMPAGNE_BRASS),
    (-0.232, 2.944, MAT_SMOKED_TITANIUM),
    (-0.138, 2.944, MAT_SMOKED_TITANIUM),
    (-0.132, 2.948, MAT_WARM_COVE_OPAL),
    (-0.116, 2.948, MAT_WARM_COVE_OPAL),
    (-0.110, 2.938, MAT_COVE_WASHED_BRONZE),
    (-0.072, 2.938, MAT_COVE_WASHED_BRONZE),
    (-0.066, 2.922, MAT_CHAMPAGNE_BRASS),
    (-0.042, 2.922, MAT_CHAMPAGNE_BRASS),
    (-0.038, 2.942, MAT_COVE_WASHED_BRONZE),
    (-0.006, 2.942, MAT_RING_GUNMETAL),
    (+0.004, 2.930, MAT_RING_AMBER_OPAL),
    (+0.034, 2.930, MAT_RING_AMBER_OPAL),
    (+0.048, 2.942, MAT_RING_GUNMETAL),
    (+0.048, 2.986, MAT_RING_GUNMETAL),
]

inner_ring_path = [
    (-14.620, -44.360),
    (-14.310, -44.670),
    (+14.310, -44.670),
    (+14.620, -44.360),
    (+14.620, +0.376),
    (+14.310, +0.686),
    (-14.310, +0.686),
    (-14.620, +0.376),
]
ring_ceil.add_closed_loop_solid(inner_ring_path, inner_ring_cove_sec)

obj_ring_ceil = ring_ceil.finalize()


# 6C. `S9_RING_SPINE_MIRROR_DECK` + `S9_RING_OPTICAL_SPINE_AND_INLAYS`:
#   1) Closed 4-sided 45°-chamfered Central Spine Twin Rails (`Champagne-Brass + Whisper Ice-Cyan Fillet + Smoked-Titanium`)
#   2) Smoked-Obsidian Mirror-Glass Central Spine Deck (`Y = 2.954 m`, `normal = (0,-1,0)`) + 68 Coffer Brass Collars
#   3) Full 4-Wing 3D Chamfered Hairline Champagne-Brass Art-Deco Diamond & Triple-Line Chevron Marquetry (`Y in [2.973, 2.985]`)
ring_spine_deck = ArchMeshBuilder('S9_RING_SPINE_MIRROR_DECK', recalc_manifold_normals=False)
ring_inlays = ArchMeshBuilder('S9_RING_OPTICAL_SPINE_AND_INLAYS', recalc_manifold_normals=True)

SPINE_CHAMFER = 0.420
spine_path = [
    (-15.930, -45.990 + SPINE_CHAMFER),
    (-15.930 + SPINE_CHAMFER, -45.990),
    (+15.930 - SPINE_CHAMFER, -45.990),
    (+15.930, -45.990 + SPINE_CHAMFER),
    (+15.930, +1.980 - SPINE_CHAMFER),
    (+15.930 - SPINE_CHAMFER, +1.980),
    (-15.930 + SPINE_CHAMFER, +1.980),
    (-15.930, +1.980 - SPINE_CHAMFER),
]


def make_spine_rail_sec(sign_dir: float) -> list[tuple[float, float, bpy.types.Material]]:
    pts = [
        (sign_dir * 0.268, 2.986, MAT_DARK_BRONZE_GASKET),
        (sign_dir * 0.268, 2.950, MAT_DARK_BRONZE_GASKET),
        (sign_dir * 0.272, 2.943, MAT_CHAMPAGNE_BRASS),
        (sign_dir * 0.292, 2.943, MAT_CHAMPAGNE_BRASS),
        (sign_dir * 0.295, 2.954, MAT_RING_GUNMETAL),
        (sign_dir * 0.298, 2.952, MAT_RING_ICE_CYAN_SPINE),
        (sign_dir * 0.312, 2.952, MAT_RING_ICE_CYAN_SPINE),
        (sign_dir * 0.315, 2.954, MAT_RING_GUNMETAL),
        (sign_dir * 0.319, 2.945, MAT_SMOKED_TITANIUM),
        (sign_dir * 0.344, 2.945, MAT_SMOKED_TITANIUM),
        (sign_dir * 0.348, 2.952, MAT_CHAMPAGNE_BRASS),
        (sign_dir * 0.358, 2.952, MAT_CHAMPAGNE_BRASS),
        (sign_dir * 0.365, 2.986, MAT_DARK_BRONZE_GASKET),
    ]
    return pts if sign_dir > 0.0 else list(reversed(pts))


ring_inlays.add_closed_loop_solid(spine_path, make_spine_rail_sec(+1.0))
ring_inlays.add_closed_loop_solid(spine_path, make_spine_rail_sec(-1.0))

SIDE_COFFERS_Z = [-1.70, -5.95, -10.20, -14.45, -18.70, -22.95, -27.20, -31.45, -35.70, -39.95]
FRONT_COFFERS_X = [-14.10, -9.55, -5.15, 0.00, +5.15, +9.55, +14.10]
REAR_COFFERS_X = [-14.40, -10.35, -5.45, -0.80, +3.95, +8.65, +13.50]
COFFER_HALF_LEN = 0.768
SPINE_DECK_HW = 0.270
SPINE_DECK_Y = 2.954


def add_collar_bar_xz(ax: float, az: float, bx: float, bz: float):
    collar_sec = [
        (-0.015, 2.985, MAT_DARK_BRONZE_GASKET),
        (-0.013, 2.944, MAT_CHAMPAGNE_BRASS),
        (+0.013, 2.944, MAT_CHAMPAGNE_BRASS),
        (+0.015, 2.985, MAT_DARK_BRONZE_GASKET),
    ]
    ring_inlays.add_linear_solid_bar(ax, az, bx, bz, collar_sec, MAT_CHAMPAGNE_BRASS)


def add_spine_wing_panels_and_collars(
    fixed_coord: float,
    stations_asc: list[float],
    limit_lo: float,
    limit_hi: float,
    along_is_z: bool,
):
    gaps: list[tuple[float, float]] = []
    cur = limit_lo
    for st in sorted(stations_asc):
        c_lo = st - COFFER_HALF_LEN
        c_hi = st + COFFER_HALF_LEN
        if c_lo > cur + 0.02:
            gaps.append((cur, c_lo))
        cur = c_hi
        if along_is_z:
            add_collar_bar_xz(fixed_coord - SPINE_DECK_HW, c_lo, fixed_coord + SPINE_DECK_HW, c_lo)
            add_collar_bar_xz(fixed_coord - SPINE_DECK_HW, c_hi, fixed_coord + SPINE_DECK_HW, c_hi)
        else:
            add_collar_bar_xz(c_lo, fixed_coord - SPINE_DECK_HW, c_lo, fixed_coord + SPINE_DECK_HW)
            add_collar_bar_xz(c_hi, fixed_coord - SPINE_DECK_HW, c_hi, fixed_coord + SPINE_DECK_HW)
    if limit_hi > cur + 0.02:
        gaps.append((cur, limit_hi))

    for g_lo, g_hi in gaps:
        n_seg = max(1, int(round((g_hi - g_lo) / 0.85)))
        if along_is_z:
            ring_spine_deck.add_subdivided_mirror_plane(
                fixed_coord - SPINE_DECK_HW,
                fixed_coord + SPINE_DECK_HW,
                g_lo,
                g_hi,
                SPINE_DECK_Y,
                nx=1,
                nz=n_seg,
                mat=MAT_RING_SPINE_GLASS,
            )
        else:
            ring_spine_deck.add_subdivided_mirror_plane(
                g_lo,
                g_hi,
                fixed_coord - SPINE_DECK_HW,
                fixed_coord + SPINE_DECK_HW,
                SPINE_DECK_Y,
                nx=n_seg,
                nz=1,
                mat=MAT_RING_SPINE_GLASS,
            )


TAN225 = math.tan(math.pi / 8.0)
SPINE_PANEL_STOP = SPINE_CHAMFER + SPINE_DECK_HW * TAN225  # 0.5318 m -> exact zero-overlap miter join!

add_spine_wing_panels_and_collars(-15.930, SIDE_COFFERS_Z, -45.990 + SPINE_PANEL_STOP, +1.980 - SPINE_PANEL_STOP, along_is_z=True)
add_spine_wing_panels_and_collars(+15.930, SIDE_COFFERS_Z, -45.990 + SPINE_PANEL_STOP, +1.980 - SPINE_PANEL_STOP, along_is_z=True)
add_spine_wing_panels_and_collars(+1.980, FRONT_COFFERS_X, -15.930 + SPINE_PANEL_STOP, +15.930 - SPINE_PANEL_STOP, along_is_z=False)
add_spine_wing_panels_and_collars(-45.990, REAR_COFFERS_X, -15.930 + SPINE_PANEL_STOP, +15.930 - SPINE_PANEL_STOP, along_is_z=False)

for sx_c, cz_c, sz_sign in (
    (-1.0, +1.980, +1.0),
    (+1.0, +1.980, +1.0),
    (-1.0, -45.990, -1.0),
    (+1.0, -45.990, -1.0),
):
    cx_c = sx_c * 15.930
    d_in = SPINE_DECK_HW
    c_out = SPINE_CHAMFER - d_in * TAN225
    pts_turn = [
        (cx_c - sx_c * d_in, SPINE_DECK_Y, cz_c - sz_sign * SPINE_PANEL_STOP),
        (cx_c + sx_c * d_in, SPINE_DECK_Y, cz_c - sz_sign * SPINE_PANEL_STOP),
        (cx_c + sx_c * d_in, SPINE_DECK_Y, cz_c - sz_sign * c_out),
        (cx_c - sx_c * c_out, SPINE_DECK_Y, cz_c + sz_sign * d_in),
        (cx_c - sx_c * SPINE_PANEL_STOP, SPINE_DECK_Y, cz_c + sz_sign * d_in),
        (cx_c - sx_c * SPINE_PANEL_STOP, SPINE_DECK_Y, cz_c - sz_sign * d_in),
    ]
    area2 = 0.0
    for k in range(len(pts_turn)):
        x0, _, z0 = pts_turn[k]
        x1, _, z1 = pts_turn[(k + 1) % len(pts_turn)]
        area2 += x0 * z1 - z0 * x1
    ring_spine_deck.add_poly_e(pts_turn, MAT_RING_SPINE_GLASS, flip=(area2 < 0.0))

obj_ring_spine_deck = ring_spine_deck.finalize()


# v40 (R39-01): every wing's brass marquetry is clipped to its own trapezoid, bounded by the two 45° corner
# miter lines through the inner wall corners (±14.3, +0.3) / (±14.3, -44.3). Nothing crosses into the next wing;
# each corner is closed by ONE clean triple-line brass miter bundle (picture-frame joint).
MITER_INSET = 0.06
WING_CLIPS = {
    'W': [lambda x, z: (-14.3 - x) - (z - 0.3), lambda x, z: (-14.3 - x) - (-44.3 - z)],
    'E': [lambda x, z: (x - 14.3) - (z - 0.3), lambda x, z: (x - 14.3) - (-44.3 - z)],
    'F': [lambda x, z: (z - 0.3) - (-14.3 - x), lambda x, z: (z - 0.3) - (x - 14.3)],
    'R': [lambda x, z: (-44.3 - z) - (-14.3 - x), lambda x, z: (-44.3 - z) - (x - 14.3)],
}
active_clip: list = []
clip_stats = {'kept': 0, 'trimmed': 0, 'dropped': 0}


def clip_segment(ax: float, az: float, bx: float, bz: float):
    t0, t1 = 0.0, 1.0
    for f in active_clip:
        fa = f(ax, az) - MITER_INSET
        fb = f(bx, bz) - MITER_INSET
        if fa < 0.0 and fb < 0.0:
            return None
        if fa < 0.0 or fb < 0.0:
            t = fa / (fa - fb)
            if fa < 0.0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    if t1 - t0 < 1e-4:
        return None
    return (ax + (bx - ax) * t0, az + (bz - az) * t0, ax + (bx - ax) * t1, az + (bz - az) * t1, t0 > 0.0 or t1 < 1.0)


def add_ring_brass_bar(ax: float, az: float, bx: float, bz: float, half_w: float = 0.0072, drop: float = 0.0115):
    if active_clip:
        seg = clip_segment(ax, az, bx, bz)
        if seg is None:
            clip_stats['dropped'] += 1
            return
        ax, az, bx, bz, trimmed = seg
        if math.hypot(bx - ax, bz - az) < 0.05:
            clip_stats['dropped'] += 1
            return
        clip_stats['trimmed' if trimmed else 'kept'] += 1
    ring_inlays.add_muntin_bar(ax, az, bx, bz, RING_SOFFIT_Y, half_w=half_w, drop=drop)


def populate_wing_art_deco_marquetry(
    stations: list[float],
    lat_spine_out: float,
    lat_cornice_out: float,
    lat_spine_in: float,
    lat_cornice_in: float,
    to_xz,
    end_lo: float,
    end_hi: float,
):
    st_sorted = sorted(stations)
    for s_c in st_sorted:
        # v41: a diamond that would run past the wing's straight section into the corner miter zone is skipped
        # (only its center pin-bar is kept), so no chopped stubs or crossing lines appear at corners.
        diamond_fits = (s_c - 1.34 >= end_lo) and (s_c + 1.34 <= end_hi)
        for d_along, hw, dr in (((1.34, 0.0078, 0.0120), (1.08, 0.0060, 0.0100)) if diamond_fits else ()):
            p_top_o = to_xz(s_c - d_along, lat_spine_out)
            p_mid_o = to_xz(s_c, lat_cornice_out)
            p_bot_o = to_xz(s_c + d_along, lat_spine_out)
            add_ring_brass_bar(*p_top_o, *p_mid_o, half_w=hw, drop=dr)
            add_ring_brass_bar(*p_mid_o, *p_bot_o, half_w=hw, drop=dr)

            p_top_i = to_xz(s_c - d_along, lat_spine_in)
            p_mid_i = to_xz(s_c, lat_cornice_in)
            p_bot_i = to_xz(s_c + d_along, lat_spine_in)
            add_ring_brass_bar(*p_top_i, *p_mid_i, half_w=hw, drop=dr)
            add_ring_brass_bar(*p_mid_i, *p_bot_i, half_w=hw, drop=dr)

        add_ring_brass_bar(*to_xz(s_c, lat_spine_out), *to_xz(s_c, lat_cornice_out), half_w=0.0065, drop=0.0105)
        add_ring_brass_bar(*to_xz(s_c, lat_spine_in), *to_xz(s_c, lat_cornice_in), half_w=0.0065, drop=0.0105)

    dividers = [end_lo] + [0.5 * (st_sorted[k] + st_sorted[k + 1]) for k in range(len(st_sorted) - 1)] + [end_hi]
    for d_s in dividers:
        for delta, hw in ((-0.055, 0.0055), (0.0, 0.0080), (+0.055, 0.0055)):
            s_line = d_s + delta
            add_ring_brass_bar(*to_xz(s_line, lat_spine_out), *to_xz(s_line, lat_cornice_out), half_w=hw, drop=0.0110)
            add_ring_brass_bar(*to_xz(s_line, lat_spine_in), *to_xz(s_line, lat_cornice_in), half_w=hw, drop=0.0110)
        for sign_fan in (-1.0, +1.0):
            s_target = d_s + sign_fan * 0.68
            if end_lo <= s_target <= end_hi:
                add_ring_brass_bar(
                    *to_xz(d_s, lat_cornice_out), *to_xz(s_target, lat_spine_out), half_w=0.0055, drop=0.0095
                )
                add_ring_brass_bar(
                    *to_xz(d_s, lat_cornice_in), *to_xz(s_target, lat_spine_in), half_w=0.0055, drop=0.0095
                )


active_clip[:] = WING_CLIPS['W']
populate_wing_art_deco_marquetry(
    SIDE_COFFERS_Z,
    lat_spine_out=-16.295,
    lat_cornice_out=-16.992,
    lat_spine_in=-15.565,
    lat_cornice_in=-14.902,
    to_xz=lambda z_s, x_l: (x_l, z_s),
    end_lo=-43.95,
    end_hi=-0.05,
)
active_clip[:] = WING_CLIPS['E']
populate_wing_art_deco_marquetry(
    SIDE_COFFERS_Z,
    lat_spine_out=+16.295,
    lat_cornice_out=+16.992,
    lat_spine_in=+15.565,
    lat_cornice_in=+14.902,
    to_xz=lambda z_s, x_l: (x_l, z_s),
    end_lo=-43.95,
    end_hi=-0.05,
)
active_clip[:] = WING_CLIPS['F']
populate_wing_art_deco_marquetry(
    FRONT_COFFERS_X,
    lat_spine_out=+2.345,
    lat_cornice_out=+2.925,
    lat_spine_in=+1.615,
    lat_cornice_in=+0.968,
    to_xz=lambda x_s, z_l: (x_s, z_l),
    end_lo=-13.95,
    end_hi=+13.95,
)
active_clip[:] = WING_CLIPS['R']
populate_wing_art_deco_marquetry(
    REAR_COFFERS_X,
    lat_spine_out=-46.355,
    lat_cornice_out=-47.012,
    lat_spine_in=-45.625,
    lat_cornice_in=-44.952,
    to_xz=lambda x_s, z_l: (x_s, z_l),
    end_lo=-13.95,
    end_hi=+13.95,
)

active_clip.clear()

# One clean triple-line brass miter bundle per corner, laid exactly on the 45° miter line
# from the inner cornice edge (a = 0.60 m) to the outer cornice edge (a = 2.69 m).
# The central spine deck (Y = 2.954) sits below it, so the bundle reads as two clean halves either side of the spine.
for sx, sz, cz in ((-1.0, +1.0, +0.3), (+1.0, +1.0, +0.3), (-1.0, -1.0, -44.3), (+1.0, -1.0, -44.3)):
    cx = sx * 14.3
    perp = (sx / math.sqrt(2.0), -sz / math.sqrt(2.0))  # perpendicular to miter direction (sx, sz)/sqrt2
    for off, hw, dr in ((-0.055, 0.0058, 0.0110), (0.0, 0.0085, 0.0125), (+0.055, 0.0058, 0.0110)):
        a0, a1 = 0.60, 2.69
        ring_inlays.add_muntin_bar(
            cx + sx * a0 + perp[0] * off, cz + sz * a0 + perp[1] * off,
            cx + sx * a1 + perp[0] * off, cz + sz * a1 + perp[1] * off,
            RING_SOFFIT_Y, half_w=hw, drop=dr,
        )

print('RING_MARQUETRY_CLIP_STATS', json.dumps(clip_stats))

obj_ring_inlays = ring_inlays.finalize()


# ===========================================================================
# 7. Export Editable `.blend` + Runtime Y-up `.glb` & Verify Normals/Tangents/UVs
# ===========================================================================
objs = [
    obj_hall_shell,
    obj_hall_lattice,
    obj_gal2f,
    obj_gal1f,
    obj_ring_soffit,
    obj_ring_ceil,
    obj_ring_spine_deck,
    obj_ring_inlays,
]

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]

bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format='GLB',
    use_selection=True,
    export_apply=False,
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_tangents=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
)


def orthogonalize_and_verify_glb(path: Path) -> dict:
    data = bytearray(path.read_bytes())
    jlen = struct.unpack_from('<I', data, 12)[0]
    model = json.loads(data[20 : 20 + jlen])
    bin_off = 28 + jlen

    def acc(index: int, comps: int):
        e = model['accessors'][index]
        v = model['bufferViews'][e['bufferView']]
        off = bin_off + v.get('byteOffset', 0) + e.get('byteOffset', 0)
        return np.ndarray(
            (e['count'], comps),
            dtype='<f4',
            buffer=data,
            offset=off,
            strides=(v.get('byteStride', comps * 4), 4),
        )

    max_dot = 0.0
    prim_count = 0
    total_tris = 0
    mesh_reports = {}
    for mesh in model.get('meshes', []):
        m_tris = 0
        min_pos = np.array([np.inf, np.inf, np.inf], dtype=np.float64)
        max_pos = np.array([-np.inf, -np.inf, -np.inf], dtype=np.float64)
        mirror_normals_down = None
        for prim in mesh.get('primitives', []):
            prim_count += 1
            attrs = prim['attributes']
            assert (
                'POSITION' in attrs and 'NORMAL' in attrs and 'TANGENT' in attrs and 'TEXCOORD_0' in attrs
            ), f'Missing vertex attribute in {mesh["name"]}'
            pos = acc(attrs['POSITION'], 3)
            n = acc(attrs['NORMAL'], 3)
            t = acc(attrs['TANGENT'], 4)
            uv = acc(attrs['TEXCOORD_0'], 2)
            assert np.isfinite(pos).all() and np.isfinite(uv).all(), f'Non-finite pos/uv in {mesh["name"]}'
            min_pos = np.minimum(min_pos, pos.min(axis=0))
            max_pos = np.maximum(max_pos, pos.max(axis=0))

            n_len = np.linalg.norm(n, axis=1, keepdims=True)
            n[:] = np.where(n_len > 1e-6, n / n_len, np.array([0.0, -1.0, 0.0], dtype='<f4'))
            proj = t[:, :3] - n * (n * t[:, :3]).sum(axis=1, keepdims=True)
            empty = np.linalg.norm(proj, axis=1) < 1e-5
            if np.any(empty):
                f = n[empty]
                proj[empty] = np.cross(f, np.eye(3, dtype='<f4')[abs(f).argmin(axis=1)])
            t[:, :3] = proj / np.linalg.norm(proj, axis=1, keepdims=True)
            t[:, 3] = np.where(t[:, 3] < 0, -1.0, 1.0)
            dots = float(np.abs((n * t[:, :3]).sum(axis=1)).max())
            max_dot = max(max_dot, dots)

            mat_name = model['materials'][prim['material']]['name']
            if mat_name in ('S9_Smoked_Obsidian_Mirror_Glass', 'S9_Ring_Uniform_Satin_Soffit', 'S9_Ring_Spine_Smoked_Glass'):
                mirror_normals_down = [float(n[:, 1].min()), float(n[:, 1].max())]
                assert np.allclose(n[:, 1], -1.0, atol=1e-4), f'{mat_name} normal not (0,-1,0): {mirror_normals_down}'

            idx_count = model['accessors'][prim['indices']]['count']
            m_tris += idx_count // 3
        total_tris += m_tris
        mesh_reports[mesh['name']] = {
            'triangles': m_tris,
            'engineBoundsMinM': [round(float(x), 4) for x in min_pos],
            'engineBoundsMaxM': [round(float(x), 4) for x in max_pos],
            'mirrorNormalYRange': mirror_normals_down,
        }

    path.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    report = {
        'glb': str(path.relative_to(PROJECT_ROOT)),
        'bytes': len(data),
        'sha256': sha,
        'primitives': prim_count,
        'totalTriangles': total_tris,
        'maxAbsNormalDotTangent': round(max_dot, 8),
        'hallUnifiedCutoutM': {'x': [-6.10, 6.10], 'z': [-36.65, -2.35]},
        'flankingBridgeGrooveCutoutsM': [
            {'x': [-13.62, -6.10], 'z': [-20.50, -19.10]},
            {'x': [6.10, 13.62], 'z': [-20.50, -19.10]},
        ],
        'meshes': mesh_reports,
    }
    OUT_STATS.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


orthogonalize_and_verify_glb(OUT_GLB)
