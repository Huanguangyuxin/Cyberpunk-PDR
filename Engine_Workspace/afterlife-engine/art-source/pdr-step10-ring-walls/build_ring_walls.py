"""Blender 5.x High-Poly Builder — Step 10 Ring Corridor Wall Redesign (Scheme B):

Implements User-Approved Wall Scheme B (`方案B：深色哑光微纹石材 + 金色装饰艺术框线`):
  1. `S10_RING_STONE_WALL_SLABS`:
     - Replaces the legacy two-tone pale-beige ashlar limestone + reddish-brown fluted walnut dado
       across all 4 wings (`West, East, Front, Rear` — both outer and inner walls) with full-height
       (`Y ∈ [0.145, 2.968] m`) honed Charcoal-Taupe Pietra-Grey veined marble-basalt slabs, plus
       flush spandrel headers above all 4 VIP suite doors, both stairwell portals, and all 15 glass
       botanical vitrines.
     - Carries both metric `UVMap` (`TEXCOORD_0`, `2.40 m` scale with per-bay organic offset) and
       `InstalledCoveWash` (`TEXCOORD_1`, smooth 2700K top-cove grazing wash).
  2. `S10_RING_ARTDECO_BRASS_FRAMES`:
     - True 3D 45°-mitered double-line Art-Deco stepped-corner (`12-segment 阶梯内折切角`) Hairline
       Champagne-Brass frames seated on beveled Patinated Smoked-Bronze shadow gaskets across every
       plain wall bay (`outer & inner`), plus vertical dark-bronze & brass pilaster dividers on long
       runs and corridor-axis-centered end-vista frames around `RING / W` and `RING / E`.
     - Automatically clears all VIP biometric terminals, floating room plaques (`W04, W01, E01, E04`),
       stairwell `02 / UP` signs, vitrines, portals, and rear acoustic ribs.
  3. `S10_RING_RELIEF_GALLERY_FRAMES`:
     - Precision-fitted 3D museum gallery picture-frame mouldings (`Hairline Champagne-Brass` +
       `Patinated Smoked-Bronze` inner fillet) around all 28 carved heron/lotus/fish basalt reliefs,
       preserving 100% of `CARVED BASALT` geometry/UVs/normals and keeping all 28 side-grazing light
       channels completely unobstructed.
  4. `S10_RING_BASE_SKIRTING_AND_PIERS`:
     - Slim `14.6 cm` stepped Patinated Smoked-Bronze + Champagne-Brass cap skirting along all
       corridor bays (keeping the `Y ∈ [0.021, 0.046] m` `P2R_AMBER_W/E` floor-graze light slots open
       and clearing benches & floor-palm planters), plus twin vertical brass reveal flutes, plinth
       collars & crown capitals on all 28 `GALLERY_*_PIER` pilasters, and brass soffit beads on all
       15 botanical vitrines.

Outputs:
  - Layered 2K/1K PBR textures: `art-source/pdr-step10-ring-walls/textures/*.png`
  - Editable Blender master:    `art-source/pdr-step10-ring-walls/PDR-Step10-Ring-Walls.blend`
  - Runtime Y-up GLB:           `assets/PDR-Step10-Ring-Walls.glb`
  - Geometry & channel report:  `art-source/pdr-step10-ring-walls/step10-ring-walls-stats.json`
"""
from __future__ import annotations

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
RING_GLB_PATH = PROJECT_ROOT / 'assets' / 'D189-Phase2-Ring.glb'
OUT_BLEND = ROOT / 'PDR-Step10-Ring-Walls.blend'
OUT_GLB = PROJECT_ROOT / 'assets' / 'PDR-Step10-Ring-Walls.glb'
OUT_STATS = ROOT / 'step10-ring-walls-stats.json'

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


def make_periodic_noise(n: int, seed: int):
    rng_local = np.random.default_rng(seed)
    yy, xx = np.mgrid[:n, :n].astype(np.float32) / n

    def octave(cols: int, rows: int) -> np.ndarray:
        grid = rng_local.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
        gx = xx * cols
        gy = yy * rows
        ix = gx.astype(np.int32) % cols
        iy = gy.astype(np.int32) % rows
        tx = gx - np.floor(gx)
        ty = gy - np.floor(gy)
        tx = tx * tx * (3.0 - 2.0 * tx)
        ty = ty * ty * (3.0 - 2.0 * ty)
        a = grid[iy, ix] * (1.0 - tx) + grid[iy, (ix + 1) % cols] * tx
        b = grid[(iy + 1) % rows, ix] * (1.0 - tx) + grid[(iy + 1) % rows, (ix + 1) % cols] * tx
        return a * (1.0 - ty) + b * ty

    return xx, yy, octave, rng_local


# --- A. 2048x2048 Dark Honed Pietra-Grey / Charcoal-Taupe Veined Stone ---
S_N = 2048
su, sv, s_oct, s_rng = make_periodic_noise(S_N, 20261206)
s_grain = s_rng.normal(0.0, 1.0, (S_N, S_N)).astype(np.float32)

# Layer 1: Smooth multi-scale honed charcoal-taupe slate/marble clouds (zero grid speckle!)
s_cloud = 0.56 * s_oct(3, 3) + 0.29 * s_oct(7, 6) + 0.15 * s_oct(16, 14)
s_bedding = 0.65 * s_oct(5, 11) + 0.35 * s_oct(13, 27)
# Fine isotropic mineral grain via Gaussian-smoothed pixel field (no bilinear grid squares!)
raw_fine = s_rng.normal(0.0, 1.0, (S_N, S_N)).astype(np.float32)
s_micro = (
    0.40 * raw_fine
    + 0.35 * (np.roll(raw_fine, 1, 0) + np.roll(raw_fine, -1, 0) + np.roll(raw_fine, 1, 1) + np.roll(raw_fine, -1, 1)) * 0.25
    + 0.25 * s_oct(48, 48)
)

# Layer 2: Sweeping Architectural Pietra-Grey Diagonal Calcite Veins (~58° primary + ~-48° secondary)
# Macro directional sweep + fine crystalline rock-cleavage crinkle (zero smooth plastic look!)
crinkle_a = 0.0038 * s_oct(78, 74) + 0.0016 * s_oct(190, 184)
drift_a = 0.14 * s_oct(2, 2) + 0.052 * s_oct(5, 4) + 0.018 * s_oct(13, 11) + 0.006 * s_oct(37, 33) + crinkle_a
coord_a = su * 2.0 + sv * 1.0 + drift_a
dist_a = np.abs((coord_a - np.rint(coord_a)))
taper_a = np.clip(0.45 + 0.88 * s_oct(4, 5), 0.05, 1.0) ** 1.25
vein_core_a = np.exp(-((dist_a / 0.0046) ** 1.75)) * taper_a
vein_mid_a = np.exp(-((dist_a / 0.015) ** 1.55)) * taper_a * 0.44
vein_halo_a = np.exp(-((dist_a / 0.058) ** 1.45)) * taper_a

# Secondary offset diagonal vein family
crinkle_b = 0.0032 * s_oct(84, 88) + 0.0014 * s_oct(210, 202)
drift_b = 0.13 * s_oct(3, 2) + 0.048 * s_oct(7, 6) + 0.015 * s_oct(19, 17) + crinkle_b
coord_b = su * 1.0 - sv * 1.0 + 0.37 + drift_b
dist_b = np.abs((coord_b - np.rint(coord_b)))
taper_b = np.clip(0.32 + 0.90 * s_oct(6, 5), 0.0, 1.0) ** 1.35
vein_core_b = np.exp(-((dist_b / 0.0034) ** 1.8)) * taper_b * 0.82

# Branching hairline mineral fractures
drift_c = 0.09 * s_oct(4, 4) + 0.028 * s_oct(11, 12) + 0.0028 * s_oct(96, 92)
coord_c = su * 3.0 + sv * 2.0 + 0.19 + drift_c
dist_c = np.abs((coord_c - np.rint(coord_c)))
taper_c = np.clip(0.26 + 0.90 * s_oct(9, 8), 0.0, 1.0) ** 1.45
vein_fine = np.exp(-((dist_c / 0.0023) ** 1.85)) * taper_c * 0.58

calcite_total = np.clip(vein_core_a + vein_mid_a + vein_core_b + vein_fine, 0.0, 1.15)
breccia_shadow = np.clip(vein_halo_a - vein_core_a, 0.0, 1.0)

# Layer 3: Subtle sub-millimetre honed micro-pores (from true per-pixel RNG, never blocky!)
s_pores = np.clip((s_rng.normal(0.0, 1.0, (S_N, S_N)).astype(np.float32) - 2.15) * 0.85, 0.0, 1.0)

# Base sRGB color: rich honed warm charcoal-taupe Pietra-Grey stone with crisp champagne-calcite diagonal veins
stone_rgb_255 = (
    np.array([67.0, 62.5, 58.0], dtype=np.float32)
    + (10.5 * s_cloud + 5.8 * s_bedding + 2.4 * s_micro - 7.5 * s_pores - 6.0 * breccia_shadow)[..., None]
    + calcite_total[..., None] * np.array([66.0, 51.5, 34.0], dtype=np.float32)
    + vein_halo_a[..., None] * np.array([10.5, 8.0, 5.2], dtype=np.float32)
)
IMG_STONE_BC = save_rgba_image(
    'S10_Dark_Pietra_Stone_BaseColor',
    np.clip(stone_rgb_255 / 255.0, 0.05, 0.95),
    'sRGB',
)

# Height field (in metres over a 2.40 m tile) -> tangent-space normal
stone_h = (
    0.00058 * s_micro
    + 0.00034 * s_bedding
    + 0.00028 * calcite_total
    - 0.00095 * s_pores
    + 0.00004 * s_grain
)
tile_span = 2.40
s_dy, s_dx = np.gradient(stone_h, tile_span / S_N, tile_span / S_N)
s_nrm = np.dstack([-s_dx * 1.15, -s_dy * 1.15, np.ones_like(s_dx)])
s_nrm /= np.linalg.norm(s_nrm, axis=2, keepdims=True)
IMG_STONE_NRM = save_rgba_image(
    'S10_Dark_Pietra_Stone_Normal',
    0.5 + 0.5 * s_nrm,
    'Non-Color',
)

# ORM: satin-matte honed charcoal matrix (0.46..0.56) vs smoother crystalline calcite veins (0.33..0.40)
stone_rough = np.clip(
    0.49 + 0.045 * s_cloud + 0.035 * s_bedding + 0.12 * s_pores - 0.13 * calcite_total,
    0.32,
    0.66,
)
stone_ao = np.clip(0.985 - 0.10 * s_pores - 0.03 * breccia_shadow, 0.82, 1.0)
IMG_STONE_ORM = save_rgba_image(
    'S10_Dark_Pietra_Stone_ORM',
    np.dstack([stone_ao, stone_rough, np.zeros_like(stone_rough)]),
    'Non-Color',
)

# Free temporary 2K arrays
del su, sv, s_grain, raw_fine, s_cloud, s_bedding, s_micro, drift_a, coord_a, dist_a, taper_a, vein_core_a, vein_mid_a, vein_halo_a
del drift_b, coord_b, dist_b, taper_b, vein_core_b, drift_c, coord_c, dist_c, taper_c, vein_fine, calcite_total, breccia_shadow
del s_pores, stone_rgb_255, stone_h, s_dy, s_dx, s_nrm, stone_rough, stone_ao

# --- B. 256x512 Vertical 2700K Top-Cove Wall-Grazing Indirect Map (`TEXCOORD_1`) ---
# v=0 is bottom skirting (Y=0.145m), v=1 is top ceiling cove reveal (Y=2.968m).
CW_H, CW_W = 512, 128
cy_grid, cx_grid = np.mgrid[:CW_H, :CW_W].astype(np.float32)
v_norm = cy_grid / (CW_H - 1.0)  # 0 at bottom -> 1 at top in Blender image buffer
u_norm = cx_grid / (CW_W - 1.0)
# Gentle top-down 2700K cove grazing wash + balanced ambient bounce so dark veined stone reads warm & tactile
top_wash = 0.68 * np.exp(-(((1.0 - v_norm) / 0.21) ** 1.60)) + 0.26 * (v_norm ** 1.30)
base_fill = 0.24 + 0.06 * np.exp(-((v_norm / 0.16) ** 2))
lateral_soft = 0.95 + 0.05 * np.sin(math.pi * np.clip(u_norm, 0.0, 1.0))
wash_level = (base_fill + top_wash) * lateral_soft
# Warm-neutral 2700K illumination on charcoal-taupe stone (cancels blue skylight shadow cast)
cove_wash_srgb = np.clip(
    wash_level[..., None] * np.array([0.44, 0.37, 0.29], dtype=np.float32),
    0.0,
    1.0,
)
IMG_COVE_WASH = save_rgba_image('S10_Wall_Cove_Wash_Indirect', cove_wash_srgb, 'sRGB')

# --- C. 1024x1024 Brushed Hairline Metal Normal & ORM (matching Step 9 Scheme 3 Brass) ---
M_N = 1024
mu, mv, m_oct, m_rng = make_periodic_noise(M_N, 20261207)
m_fine = (
    0.55 * np.sin(2.0 * math.pi * (mv * 156.0 + 0.025 * np.sin(2.0 * math.pi * mu * 2.0)))
    + 0.30 * np.sin(2.0 * math.pi * (mv * 318.0 - 0.018 * np.cos(2.0 * math.pi * mu * 3.0)))
    + 0.15 * m_rng.normal(0.0, 1.0, (M_N, M_N)).astype(np.float32)
)
m_patina = 0.50 + 0.24 * m_oct(3, 3) + 0.14 * m_oct(9, 9)
mnx = 0.012 * np.sin(2.0 * math.pi * mu * 18.0)
mny = 0.048 * m_fine
mnz = np.sqrt(np.maximum(0.05, 1.0 - mnx * mnx - mny * mny))
IMG_METAL_NRM = save_rgba_image(
    'S10_Brushed_Metal_Normal',
    np.dstack([0.5 + 0.5 * mnx, 0.5 + 0.5 * mny, 0.5 + 0.5 * mnz]),
    'Non-Color',
)
m_rough_mod = np.clip(0.84 + 0.14 * (m_patina - 0.5) + 0.05 * m_fine, 0.68, 1.0)
IMG_METAL_ORM = save_rgba_image(
    'S10_Brushed_Metal_ORM',
    np.dstack([np.ones_like(m_rough_mod) * 0.98, m_rough_mod, np.ones_like(m_rough_mod)]),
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
    emit_img: bpy.types.Image | None = None,
    emit_uv_map: str | None = None,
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

    if emit_img is not None and emit_strength > 0.0:
        uv_em = tree.nodes.new('ShaderNodeUVMap')
        uv_em.uv_map = emit_uv_map or 'UVMap'
        tex_em = tree.nodes.new('ShaderNodeTexImage')
        tex_em.image = emit_img
        tex_em.extension = 'EXTEND'
        tree.links.new(uv_em.outputs['UV'], tex_em.inputs['Vector'])
        tree.links.new(tex_em.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    elif emit_color is not None and emit_strength > 0.0:
        bsdf.inputs['Emission Color'].default_value = (*emit_color, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emit_strength

    if normal_img is not None:
        uv_n = tree.nodes.new('ShaderNodeUVMap')
        uv_n.uv_map = 'UVMap'
        tex_n = tree.nodes.new('ShaderNodeTexImage')
        tex_n.image = normal_img
        tree.links.new(uv_n.outputs['UV'], tex_n.inputs['Vector'])
        nrm_node = tree.nodes.new('ShaderNodeNormalMap')
        nrm_node.uv_map = 'UVMap'
        nrm_node.inputs['Strength'].default_value = normal_strength
        tree.links.new(tex_n.outputs['Color'], nrm_node.inputs['Color'])
        tree.links.new(nrm_node.outputs['Normal'], bsdf.inputs['Normal'])

    if orm_img is not None:
        uv_o = tree.nodes.new('ShaderNodeUVMap')
        uv_o.uv_map = 'UVMap'
        tex_o = tree.nodes.new('ShaderNodeTexImage')
        tex_o.image = orm_img
        tree.links.new(uv_o.outputs['UV'], tex_o.inputs['Vector'])
        sep = tree.nodes.new('ShaderNodeSeparateColor')
        tree.links.new(tex_o.outputs['Color'], sep.inputs['Color'])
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


MAT_PIETRA_STONE = make_pbr_mat(
    'S10_Dark_Honed_Pietra_Stone',
    base_color=(0.068, 0.058, 0.050),
    metallic=0.0,
    roughness=0.46,
    base_color_img=IMG_STONE_BC,
    normal_img=IMG_STONE_NRM,
    normal_strength=0.78,
    orm_img=IMG_STONE_ORM,
    use_direct_orm=True,
    emit_img=IMG_COVE_WASH,
    emit_uv_map='InstalledCoveWash',
    emit_strength=0.52,
)

# Single-UV variant for runtime binding onto existing 1-UV vitrine stone returns & relief reveals
MAT_PIETRA_RETURN = make_pbr_mat(
    'S10_Dark_Honed_Pietra_Return',
    base_color=(0.068, 0.058, 0.050),
    metallic=0.0,
    roughness=0.46,
    base_color_img=IMG_STONE_BC,
    normal_img=IMG_STONE_NRM,
    normal_strength=0.72,
    orm_img=IMG_STONE_ORM,
    use_direct_orm=True,
    emit_color=(0.062, 0.051, 0.040),
    emit_strength=0.60,
)

MAT_CHAMPAGNE_BRASS = make_pbr_mat(
    'S10_Champagne_Brass_Inlay',
    base_color=(0.70, 0.49, 0.25),
    metallic=0.91,
    roughness=0.28,
    normal_img=IMG_METAL_NRM,
    normal_strength=0.18,
    orm_img=IMG_METAL_ORM,
    emit_color=(0.20, 0.125, 0.055),
    emit_strength=0.52,
)

MAT_DARK_BRONZE = make_pbr_mat(
    'S10_Patinated_Smoked_Bronze',
    base_color=(0.068, 0.054, 0.044),
    metallic=0.72,
    roughness=0.40,
    normal_img=IMG_METAL_NRM,
    normal_strength=0.22,
    orm_img=IMG_METAL_ORM,
    emit_color=(0.022, 0.017, 0.013),
    emit_strength=0.36,
)

MATS = {
    'stone': MAT_PIETRA_STONE,
    'stone_return': MAT_PIETRA_RETURN,
    'brass': MAT_CHAMPAGNE_BRASS,
    'bronze': MAT_DARK_BRONZE,
}


# ===========================================================================
# 2. High-Poly Wall Geometry Builder in Direct ForgeaX Y-up Metres
# ===========================================================================
class WallBuilder:
    def __init__(self, name: str, with_cove_uv: bool = False):
        self.name = name
        self.bm = bmesh.new()
        self.uv0 = self.bm.loops.layers.uv.new('UVMap')
        self.uv1 = self.bm.loops.layers.uv.new('InstalledCoveWash') if with_cove_uv else None
        self.mats: list[bpy.types.Material] = []

    def mat_idx(self, key: str) -> int:
        m = MATS[key]
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _set_face_uvs(
        self,
        face: bmesh.types.BMFace,
        pts_e: list[tuple[float, float, float]],
        u_scale: float,
        u_phase: tuple[float, float] = (0.0, 0.0),
        cove_bounds_u: tuple[float, float] | None = None,
        along_axis: int = 2,
    ):
        n = face.normal  # Blender Z-up: x=ex, y=-ez, z=ey
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp, pe in zip(face.loops, pts_e):
            ex, ey, ez = pe
            if az >= ax and az >= ay:
                u0, v0 = ex * u_scale + u_phase[0], ez * u_scale + u_phase[1]
            elif ax >= ay:
                u0, v0 = ez * u_scale + u_phase[0], ey * u_scale + u_phase[1]
            else:
                u0, v0 = ex * u_scale + u_phase[0], ey * u_scale + u_phase[1]
            lp[self.uv0].uv = (u0, v0)
            if self.uv1 is not None:
                v_wash = max(0.004, min(0.996, (ey - 0.145) / (2.968 - 0.145)))
                if cove_bounds_u is not None:
                    coord_u = ez if along_axis == 2 else ex
                    span = max(0.1, cove_bounds_u[1] - cove_bounds_u[0])
                    u_wash = max(0.01, min(0.99, (coord_u - cove_bounds_u[0]) / span))
                else:
                    u_wash = 0.5
                lp[self.uv1].uv = (u_wash, v_wash)

    def add_quad_e(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
        mat_key: str,
        u_scale: float = 1.0 / 2.40,
        u_phase: tuple[float, float] = (0.0, 0.0),
        cove_bounds_u: tuple[float, float] | None = None,
        along_axis: int = 2,
        smooth: bool = False,
    ):
        mi = self.mat_idx(mat_key)
        pts_e = [p0, p1, p2, p3]
        verts = [self.bm.verts.new(e2b(*p)) for p in pts_e]
        try:
            f = self.bm.faces.new(verts)
            f.normal_update()  # CRITICAL: update face normal BEFORE dominant-axis UV projection!
            f.material_index = mi
            f.smooth = smooth
            self._set_face_uvs(f, pts_e, u_scale, u_phase, cove_bounds_u, along_axis)
        except ValueError:
            pass

    def add_wall_slab(
        self,
        axis_normal: str,  # '+X', '-X', '+Z', '-Z'
        w_face: float,
        thickness: float,
        u0: float,
        u1: float,
        y0: float,
        y1: float,
        bevel: float = 0.003,
        mat_key: str = 'stone',
        u_scale: float = 1.0 / 2.40,
        seed_idx: int = 0,
    ):
        """Build a closed, front-chamfered architectural slab facing `axis_normal`."""
        if (u1 - u0) < 0.003 or (y1 - y0) < 0.003:
            return
        bv = min(bevel, 0.25 * (u1 - u0), 0.25 * (y1 - y0), 0.45 * thickness)
        # Deterministic organic UV offset so neighboring stone slabs never mirror/repeat identically
        phase = ((seed_idx * 0.3713) % 1.0, (seed_idx * 0.6180) % 1.0)
        along_ax = 2 if axis_normal in ('+X', '-X') else 0

        def pt(u: float, y: float, depth_into_corridor: float) -> tuple[float, float, float]:
            # depth_into_corridor == 0 is w_face; negative goes into wall backing; positive goes proud into corridor
            if axis_normal == '+X':
                return (w_face + depth_into_corridor, y, u)
            if axis_normal == '-X':
                return (w_face - depth_into_corridor, y, u)
            if axis_normal == '+Z':
                return (u, y, w_face + depth_into_corridor)
            return (u, y, w_face - depth_into_corridor)

        # Ensure outward CCW winding when viewed from corridor (`+normal`)
        # For +X: right along corridor when facing wall (-X look) is +Z (`u` increasing -> right!). Wait:
        # Let's check cross product explicitly and flip quad if needed!
        n_vec = {
            '+X': np.array([1.0, 0.0, 0.0]),
            '-X': np.array([-1.0, 0.0, 0.0]),
            '+Z': np.array([0.0, 0.0, 1.0]),
            '-Z': np.array([0.0, 0.0, -1.0]),
        }[axis_normal]

        def emit_oriented(q0, q1, q2, q3, expected_dir):
            e1 = np.array(q1) - np.array(q0)
            e2 = np.array(q3) - np.array(q0)
            cr = np.cross(e1, e2)
            if np.dot(cr, expected_dir) < 0:
                pts = [q0, q3, q2, q1]
            else:
                pts = [q0, q1, q2, q3]
            self.add_quad_e(
                pts[0], pts[1], pts[2], pts[3],
                mat_key=mat_key,
                u_scale=u_scale,
                u_phase=phase,
                cove_bounds_u=(u0, u1),
                along_axis=along_ax,
                smooth=False,
            )

        u_dir = np.array([0.0, 0.0, 1.0]) if along_ax == 2 else np.array([1.0, 0.0, 0.0])
        y_dir = np.array([0.0, 1.0, 0.0])

        # Front flat face (inset by `bv` on all 4 edges)
        f0 = pt(u0 + bv, y0 + bv, 0.0)
        f1 = pt(u1 - bv, y0 + bv, 0.0)
        f2 = pt(u1 - bv, y1 - bv, 0.0)
        f3 = pt(u0 + bv, y1 - bv, 0.0)
        emit_oriented(f0, f1, f2, f3, n_vec)

        # Bevel shoulder ring at depth = -bv
        s0 = pt(u0, y0, -bv)
        s1 = pt(u1, y0, -bv)
        s2 = pt(u1, y1, -bv)
        s3 = pt(u0, y1, -bv)
        emit_oriented(s0, s1, f1, f0, n_vec - y_dir)
        emit_oriented(f3, f2, s2, s3, n_vec + y_dir)
        emit_oriented(s0, f0, f3, s3, n_vec - u_dir)
        emit_oriented(f1, s1, s2, f2, n_vec + u_dir)

        # Side returns & rear cap back to `-thickness`
        b0 = pt(u0, y0, -thickness)
        b1 = pt(u1, y0, -thickness)
        b2 = pt(u1, y1, -thickness)
        b3 = pt(u0, y1, -thickness)
        emit_oriented(b0, b1, s1, s0, -y_dir)
        emit_oriented(s3, s2, b2, b3, +y_dir)
        emit_oriented(b0, s0, s3, b3, -u_dir)
        emit_oriented(s1, b1, b2, s2, +u_dir)
        emit_oriented(b1, b0, b3, b2, -n_vec)

    def sweep_wall_loop_2d(
        self,
        axis_normal: str,
        w_face: float,
        loop_uy: list[tuple[float, float]],
        width: float,
        d_base: float,
        d_peak: float,
        chamfer: float,
        mat_key: str,
        u_scale: float = 1.6,
    ):
        """45°-mitered 3D chamfered architectural moulding swept around a closed orthogonal `(u, y)` loop!

        Cross-section across moulding width (`offset in [-hw, +hw]` from centerline):
          `(-hw, d_base) -> (-hw + ch, d_peak) -> (+hw - ch, d_peak) -> (+hw, d_base)`
        Guarantees airtight 45° miters at every 90° stepped corner with zero overlapping end-boxes!
        """
        n_pts = len(loop_uy)
        if n_pts < 4:
            return
        # Ensure loop_uy is CCW in `(u, y)` plane
        area2 = 0.0
        for i in range(n_pts):
            u_a, y_a = loop_uy[i]
            u_b, y_b = loop_uy[(i + 1) % n_pts]
            area2 += (u_a * y_b - u_b * y_a)
        pts_2d = list(loop_uy) if area2 > 0 else list(reversed(loop_uy))

        # Compute exact miter offset vector `m_i` at each vertex so `dot(m_i, left_normal_edge) == 1`
        miters: list[tuple[float, float]] = []
        for i in range(n_pts):
            p_prev = pts_2d[(i - 1) % n_pts]
            p_curr = pts_2d[i]
            p_next = pts_2d[(i + 1) % n_pts]
            d0 = np.array([p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]], dtype=np.float64)
            d1 = np.array([p_next[0] - p_curr[0], p_next[1] - p_curr[1]], dtype=np.float64)
            l0 = np.linalg.norm(d0)
            l1 = np.linalg.norm(d1)
            d0 = d0 / max(l0, 1e-9)
            d1 = d1 / max(l1, 1e-9)
            # Outward (right-hand) normal of CCW polygon is `(dy, -dx)`
            n0 = np.array([d0[1], -d0[0]])
            n1 = np.array([d1[1], -d1[0]])
            bis = n0 + n1
            blen = np.linalg.norm(bis)
            if blen < 1e-6:
                miters.append((float(n0[0]), float(n0[1])))
            else:
                bis /= blen
                denom = max(0.35, float(np.dot(bis, n0)))
                m = bis / denom
                miters.append((float(m[0]), float(m[1])))

        hw = 0.5 * width
        ch = min(chamfer, hw * 0.42)
        profile = [
            (-hw, d_base),
            (-hw + ch, d_peak),
            (+hw - ch, d_peak),
            (+hw, d_base),
        ]

        def to_world(u: float, y: float, d_proud: float) -> tuple[float, float, float]:
            if axis_normal == '+X':
                return (w_face + d_proud, y, u)
            if axis_normal == '-X':
                return (w_face - d_proud, y, u)
            if axis_normal == '+Z':
                return (u, y, w_face + d_proud)
            return (u, y, w_face - d_proud)

        n_vec = {
            '+X': np.array([1.0, 0.0, 0.0]),
            '-X': np.array([-1.0, 0.0, 0.0]),
            '+Z': np.array([0.0, 0.0, 1.0]),
            '-Z': np.array([0.0, 0.0, -1.0]),
        }[axis_normal]

        rings: list[list[tuple[float, float, float]]] = []
        for (uc, yc), (mu_i, my_i) in zip(pts_2d, miters):
            rings.append([to_world(uc + off * mu_i, yc + off * my_i, dp) for (off, dp) in profile])

        for i in range(n_pts):
            r_a = rings[i]
            r_b = rings[(i + 1) % n_pts]
            for s_idx in range(len(profile) - 1):
                q0 = r_a[s_idx]
                q1 = r_b[s_idx]
                q2 = r_b[s_idx + 1]
                q3 = r_a[s_idx + 1]
                # Use both diagonals `(q2 - q0) x (q3 - q1)` so mitered trapezoids always give exact area normal!
                d_ac = np.array(q2) - np.array(q0)
                d_bd = np.array(q3) - np.array(q1)
                cr = np.cross(d_ac, d_bd)
                if np.dot(cr, n_vec) < 0:
                    self.add_quad_e(q0, q3, q2, q1, mat_key=mat_key, u_scale=u_scale)
                else:
                    self.add_quad_e(q0, q1, q2, q3, mat_key=mat_key, u_scale=u_scale)

    def finish_object(self) -> bpy.types.Object:
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.00004)
        # Do NOT call recalc_face_normals on open mitered ribbon shells — every quad is already wound analytically!
        self.bm.normal_update()
        ngons = [f for f in self.bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(self.bm, faces=ngons)
        mesh = bpy.data.meshes.new(f'{self.name}_mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        scene.collection.objects.link(obj)
        return obj


def make_stepped_artdeco_loop(u0: float, u1: float, y0: float, y1: float, step: float) -> list[tuple[float, float]]:
    """12-vertex closed orthogonal Art-Deco inward-stepped corner polygon (`阶梯内折切角`)."""
    s = min(step, 0.32 * (u1 - u0), 0.22 * (y1 - y0))
    if s < 0.025:
        return [(u0, y0), (u1, y0), (u1, y1), (u0, y1)]
    return [
        (u0 + s, y0),
        (u1 - s, y0),
        (u1 - s, y0 + s),
        (u1, y0 + s),
        (u1, y1 - s),
        (u1 - s, y1 - s),
        (u1 - s, y1),
        (u0 + s, y1),
        (u0 + s, y1 - s),
        (u0, y1 - s),
        (u0, y0 + s),
        (u0 + s, y0 + s),
    ]


def offset_stepped_loop_inward(u0: float, u1: float, y0: float, y1: float, step: float, inset: float) -> list[tuple[float, float]]:
    """Exact concentric parallel inward offset of distance `inset` around the 12-vertex stepped polygon!"""
    d = inset
    s = min(step, 0.32 * (u1 - u0), 0.22 * (y1 - y0))
    if s < 0.025 or (u1 - u0 - 2 * (s + d)) < 0.08:
        return [(u0 + d, y0 + d), (u1 - d, y0 + d), (u1 - d, y1 - d), (u0 + d, y1 - d)]
    # Exact parallel offset at distance `d` inward from each edge of `make_stepped_artdeco_loop`
    return [
        (u0 + s + d, y0 + d),
        (u1 - s - d, y0 + d),
        (u1 - s - d, y0 + s + d),
        (u1 - d, y0 + s + d),
        (u1 - d, y1 - s - d),
        (u1 - s - d, y1 - s - d),
        (u1 - s - d, y1 - d),
        (u0 + s + d, y1 - d),
        (u0 + s + d, y1 - s - d),
        (u0 + d, y1 - s - d),
        (u0 + d, y0 + s + d),
        (u0 + s + d, y0 + s + d),
    ]


def stretches(lo: float, hi: float, cuts: list[tuple[float, float]], min_len: float = 0.04) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    cur = lo
    for a, b in sorted(cuts):
        if a > cur + min_len:
            out.append((cur, a))
        cur = max(cur, b)
    if hi > cur + min_len:
        out.append((cur, hi))
    return out


# ===========================================================================
# 3. Extract Exact Bounds of the 28 Carved Reliefs & 28 Piers from D189-Phase2-Ring.glb
# ===========================================================================
def read_ring_glb_reliefs_and_piers():
    raw = RING_GLB_PATH.read_bytes()
    jlen = struct.unpack_from('<I', raw, 12)[0]
    gltf = json.loads(raw[20:20 + jlen].decode('utf-8'))
    bin_off = 28 + jlen

    def get_acc(idx: int):
        acc = gltf['accessors'][idx]
        bv = gltf['bufferViews'][acc['bufferView']]
        off = bin_off + bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
        ctype = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}[acc['componentType']]
        ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[acc['type']]
        stride = bv.get('byteStride', np.dtype(ctype).itemsize * ncomp)
        item = np.dtype(ctype).itemsize * ncomp
        arr = np.frombuffer(raw, dtype=np.uint8, count=stride * acc['count'], offset=off).reshape(acc['count'], stride)[:, :item]
        return np.frombuffer(arr.tobytes(), dtype=ctype).reshape(acc['count'], ncomp)

    reliefs = []
    piers = []
    for node in gltf['nodes']:
        if 'mesh' not in node:
            continue
        nm = node.get('name', '')
        if 'CARVED BASALT' in nm:
            prim = gltf['meshes'][node['mesh']]['primitives'][0]
            pos = get_acc(prim['attributes']['POSITION'])
            indices = get_acc(prim['indices']).ravel()
            parent = list(range(len(pos)))

            def find(x: int) -> int:
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            for a, b, c in indices.reshape(-1, 3):
                ra, rb, rc = find(int(a)), find(int(b)), find(int(c))
                parent[rb] = ra
                parent[rc] = ra
            comps: dict[int, list[int]] = {}
            for v in range(len(pos)):
                comps.setdefault(find(v), []).append(v)
            wing = nm.split('_')[3]  # W, E, F, R
            for vs in comps.values():
                pts = pos[vs]
                reliefs.append((wing, pts.min(axis=0).tolist(), pts.max(axis=0).tolist()))
        elif nm.endswith('_PIER') and '_GALLERY_' in nm:
            prim = gltf['meshes'][node['mesh']]['primitives'][0]
            pos = get_acc(prim['attributes']['POSITION'])
            wing = nm.split('_')[2]  # W, E, F, R
            piers.append((nm, wing, pos.min(axis=0).tolist(), pos.max(axis=0).tolist()))

    assert len(reliefs) == 28, f'Expected 28 carved basalt reliefs, found {len(reliefs)}'
    assert len(piers) == 28, f'Expected 28 gallery piers, found {len(piers)}'
    return reliefs, piers


RELIEFS_28, PIERS_28 = read_ring_glb_reliefs_and_piers()


# ===========================================================================
# 4. Exact Architectural Layout Constants Across All 4 Ring Corridor Wings
# ===========================================================================
W_PLANTS_D = [(1.0, 2.5), (23.5, 25.6), (30.0, 31.4), (35.0, 36.4), (41.0, 42.6)]
E_PLANTS_D = [(5.5, 7.2), (23.1, 24.7), (28.2, 29.7), (33.2, 34.7), (38.2, 39.7), (43.1, 44.8)]
F_PLANT_X = (6.60, 10.10)
R_PLANTS_X = [(-10.90, -7.80), (5.20, 8.70)]

SIDE_STONES_D = (1.5, 6.2, 10.85, 19.3, 24.7, 30.1, 35.5, 41.1)
FRONT_STONES_X = (-12.0, -7.95, -4.32, 4.32, 8.55, 12.3)
REAR_STONES_X = (-11.15, -6.7, -3.58, 3.65, 8.15, 12.45)

# Suite door architrave spans in Z (`zc ± 1.266 m`)
W_SUITE_CUTS_Z = [(-7.266, -4.734), (-29.466, -26.934)]
E_SUITE_CUTS_Z = [(-27.666, -25.134), (-42.666, -40.134)]
STAIR_CUT_Z = (-12.490, -9.910)
SIDE_PORTAL_CUT_Z = (-16.840, -13.560)
SIDE_PORTAL_FRAME_CUT_Z = (-17.140, -13.260)


# ===========================================================================
# 5. Build Assembly 1: Full-Height Dark Honed Pietra Stone Wall Slabs,
#    Airtight 4-Corner Inner Closures & Flush 15-Vitrine Surrounds
# ===========================================================================
stone_builder = WallBuilder('S10_RING_STONE_WALL_SLABS', with_cove_uv=True)
slab_seed = 0
WALL_TOP_Y = 2.988  # Seals flush against S9_RING_CONTINUOUS_SOFFIT (Y = 2.985 m) with 0.0 mm crack!


def add_stone(axis_n: str, w_face: float, thick: float, u0: float, u1: float, y0: float = 0.145, y1: float = WALL_TOP_Y, mat_key: str = 'stone'):
    global slab_seed
    slab_seed += 1
    stone_builder.add_wall_slab(axis_n, w_face, thick, u0, u1, y0, y1, bevel=0.0025, mat_key=mat_key, seed_idx=slab_seed)


# Subterranean anchor quad so `S10_Dark_Honed_Pietra_Return` exports with full textures/samplers
add_stone('+Z', -47.56, 0.02, -0.10, +0.10, -0.45, -0.35, mat_key='stone_return')

# 1A. West & East Outer Walls (`|X|_face = 17.546 m`) — tight flush cuts to exact vitrine openings!
W_BENCHED_IDX = {1, 4}
E_BENCHED_IDX = {0, 5}
for side, axis_n, suite_cuts, plants_d, benched_set in (
    (-1.0, '+X', W_SUITE_CUTS_Z, W_PLANTS_D, W_BENCHED_IDX),
    (+1.0, '-X', E_SUITE_CUTS_Z, E_PLANTS_D, E_BENCHED_IDX),
):
    w_f = side * 17.546
    vitrine_cuts_z = [(-(hi - 0.008), -(lo + 0.008)) for (lo, hi) in plants_d]
    all_cuts = suite_cuts + [STAIR_CUT_Z] + vitrine_cuts_z
    for za, zb in stretches(-47.54, +3.48, all_cuts, min_len=0.03):
        add_stone(axis_n, w_f, 0.056, za, zb, 0.145, WALL_TOP_Y)
    # Spandrel headers above VIP suite portals (`Y = 2.470 .. 2.988`)
    for za, zb in suite_cuts:
        add_stone(axis_n, w_f, 0.056, za - 0.02, zb + 0.02, 2.470, WALL_TOP_Y)
    # Spandrel header above Stairwell foot portal (`Y = 2.918 .. 2.988`)
    add_stone(axis_n, w_f, 0.056, STAIR_CUT_Z[0] - 0.02, STAIR_CUT_Z[1] + 0.02, 2.918, WALL_TOP_Y)
    # Flush spandrel headers (`Y = 2.362 .. 2.988`), non-benched lower aprons (`Y = 0.145 .. 0.348`),
    # and recessed inward Pietra-stone jamb returns (`|X| = 17.546 .. 17.630`) on all 11 W/E vitrines!
    for idx_v, (lo, hi) in enumerate(plants_d):
        z_v0, z_v1 = -(hi - 0.008), -(lo + 0.008)
        add_stone(axis_n, w_f, 0.088, z_v0 - 0.02, z_v1 + 0.02, 2.362, WALL_TOP_Y)
        if idx_v not in benched_set:
            add_stone(axis_n, w_f, 0.088, z_v0 - 0.02, z_v1 + 0.02, 0.145, 0.348)
        # Inward jamb returns sealing wall (`17.546`) to glass (`17.616`) with zero corridor protrusion!
        y_ret_lo = 0.965 if idx_v in benched_set else 0.345
        if side < 0:
            add_stone('+Z', z_v0, 0.030, -17.635, -17.546, y_ret_lo, 2.366)
            add_stone('-Z', z_v1, 0.030, -17.635, -17.546, y_ret_lo, 2.366)
        else:
            add_stone('+Z', z_v0, 0.030, +17.546, +17.635, y_ret_lo, 2.366)
            add_stone('-Z', z_v1, 0.030, +17.546, +17.635, y_ret_lo, 2.366)
        # On benched vitrines, fill wall behind bench ends (`Y = 0.145 .. 0.985`) so zero gap shows at bench corners
        if idx_v in benched_set:
            add_stone(axis_n, w_f, 0.056, z_v0 - 0.02, z_v0 + 0.05, 0.145, 0.985)
            add_stone(axis_n, w_f, 0.056, z_v1 - 0.05, z_v1 + 0.02, 0.145, 0.985)

# 1B. West & East Inner Walls (`|X|_face = 14.409 m`) — extended full length `[-44.415, +0.478]` to close all 4 inner 90° corners!
for side, axis_n in ((-1.0, '-X'), (+1.0, '+X')):
    w_f = side * 14.409
    for za, zb in ((-44.415, -16.82), (-13.58, +0.478)):
        add_stone(axis_n, w_f, 0.058, za, zb, 0.145, WALL_TOP_Y)

# 1C. Front Outer Wall (`Z_face = +3.468 m`, facing `-Z`) & Front Inner Wall (`Z_face = +0.468 m`, facing `+Z`)
# Note: Below Y = 0.902 m, Front Outer stone wall runs right behind the tufted benches (`X = ±6.60 .. ±10.10`),
# while above Y = 0.902 m, closed Pietra-stone side cheeks wrap forward to `Z = +3.292 m` to meet the front glass (`Z = +3.302 m`)
# with ZERO pillar cutting down into the tufted bench!
f_outer_cuts = [(-10.092, -6.608), (-1.745, +1.745), (+6.608, +10.092)]
for xa, xb in stretches(-17.54, +17.54, f_outer_cuts, min_len=0.03):
    add_stone('-Z', +3.468, 0.115, xa, xb, 0.145, WALL_TOP_Y)
for sx in (-1.0, +1.0):
    xa, xb = sorted((sx * F_PLANT_X[0], sx * F_PLANT_X[1]))  # [-10.10, -6.60] & [+6.60, +10.10]
    # Lower wall continuity behind bench ends (`Y = 0.145 .. 0.915`)
    add_stone('-Z', +3.468, 0.115, xa - 0.03, xa + 0.08, 0.145, 0.915)
    add_stone('-Z', +3.468, 0.115, xb - 0.08, xb + 0.03, 0.145, 0.915)
    # Closed Upper Vitrine Box Side Cheeks (`Y = 0.902 .. 2.988`, `Z = 3.292 .. 3.495`, penetrating 27mm into wall!)
    # Left cheek (`X ∈ [xa - 0.068, xa + 0.016]`): front `-Z` face + outer `-X` face + inner `+X` reveal
    add_stone('-Z', +3.292, 0.205, xa - 0.068, xa + 0.016, 0.902, WALL_TOP_Y)
    add_stone('-X', xa - 0.068, 0.084, 3.292, 3.495, 0.902, WALL_TOP_Y)
    add_stone('+X', xa + 0.016, 0.084, 3.292, 3.495, 0.902, 2.625)
    # Right cheek (`X ∈ [xb - 0.016, xb + 0.068]`): front `-Z` face + outer `+X` face + inner `-X` reveal
    add_stone('-Z', +3.292, 0.205, xb - 0.016, xb + 0.068, 0.902, WALL_TOP_Y)
    add_stone('+X', xb + 0.068, 0.084, 3.292, 3.495, 0.902, WALL_TOP_Y)
    add_stone('-X', xb - 0.016, 0.084, 3.292, 3.495, 0.902, 2.625)
    # Flush Upper Spandrel Header (`Y = 2.620 .. 2.988`, `Z = 3.292 .. 3.495`)
    add_stone('-Z', +3.292, 0.205, xa - 0.068, xb + 0.068, 2.620, WALL_TOP_Y)

# Front Inner Wall extended full width `[-14.418, -2.445]` & `[+2.445, +14.418]` to seal inner corners & main entrance jambs!
for xa, xb in ((-14.418, -2.445), (+2.445, +14.418)):
    add_stone('+Z', +0.468, 0.055, xa, xb, 0.145, WALL_TOP_Y)

# 1D. Rear Outer Wall (`Z_face = -47.530 m`, facing `+Z`) & Rear Inner Wall (`Z_face = -44.405 m`, facing `-Z`)
r_outer_cuts = [(-10.880, -7.820), (+5.220, +8.680)]
for xa, xb in stretches(-17.54, +17.54, r_outer_cuts, min_len=0.03):
    add_stone('+Z', -47.530, 0.068, xa, xb, 0.145, WALL_TOP_Y)
for xa, xb in R_PLANTS_X:
    rx0, rx1 = xa + 0.020, xb - 0.020
    # Flush spandrel header at `Z = -47.530` (`Y = 2.242 .. 2.988`)
    add_stone('+Z', -47.530, 0.088, rx0 - 0.02, rx1 + 0.02, 2.242, WALL_TOP_Y)
    # Lower wall continuity behind bench ends (`Y = 0.145 .. 0.985`)
    add_stone('+Z', -47.530, 0.068, rx0 - 0.03, rx0 + 0.06, 0.145, 0.985)
    add_stone('+Z', -47.530, 0.068, rx1 - 0.06, rx1 + 0.03, 0.145, 0.985)
    # Inward jamb returns sealing `Z = -47.530` to glass `Z = -47.590` (`Y = 0.965 .. 2.246`)
    add_stone('+X', rx0, 0.030, -47.608, -47.530, 0.965, 2.246)
    add_stone('-X', rx1, 0.030, -47.608, -47.530, 0.965, 2.246)

# Rear Inner Wall extended full width `[-14.418, +14.418]` to seal inner NW & NE corners!
add_stone('-Z', -44.405, 0.068, -14.418, +14.418, 0.145, WALL_TOP_Y)


# ===========================================================================
# 6. Build Assembly 2: 3D Art-Deco Stepped-Corner Champagne-Brass Bay Frames
# ===========================================================================
frame_builder = WallBuilder('S10_RING_ARTDECO_BRASS_FRAMES', with_cove_uv=False)


def add_pilaster_divider(axis_n: str, w_face: float, u_ctr: float, y0: float = 0.148, y1: float = 2.915):
    """Slim beveled Smoked-Bronze + central Hairline Champagne-Brass vertical bay divider."""
    frame_builder.add_wall_slab(axis_n, w_face + (0.008 if axis_n in ('+X', '+Z') else -0.008), 0.010,
                                u_ctr - 0.022, u_ctr + 0.022, y0, y1, bevel=0.003, mat_key='bronze', u_scale=1.2)
    frame_builder.add_wall_slab(axis_n, w_face + (0.012 if axis_n in ('+X', '+Z') else -0.012), 0.006,
                                u_ctr - 0.0045, u_ctr + 0.0045, y0 + 0.02, y1 - 0.02, bevel=0.0015, mat_key='brass', u_scale=1.6)


def add_bay_artdeco_frame(
    axis_n: str,
    w_face: float,
    u_lo: float,
    u_hi: float,
    y_lo: float = 0.285,
    y_hi: float = 2.785,
):
    w = u_hi - u_lo
    if w < 0.68:
        return
    margin = 0.135 if w >= 1.25 else 0.095
    u0, u1 = u_lo + margin, u_hi - margin
    step = min(0.118, max(0.068, 0.165 * (u1 - u0)))

    outer_loop = make_stepped_artdeco_loop(u0, u1, y_lo, y_hi, step)
    # 1. Beveled Dark-Bronze shadow reveal gasket (`20 mm` wide, `3.0 mm` proud)
    frame_builder.sweep_wall_loop_2d(axis_n, w_face, outer_loop, width=0.020, d_base=-0.0005, d_peak=0.0030, chamfer=0.0025, mat_key='bronze', u_scale=1.4)
    # 2. Primary Outer Hairline Champagne-Brass stepped frame (`12.5 mm` wide, `7.0 mm` proud)
    frame_builder.sweep_wall_loop_2d(axis_n, w_face, outer_loop, width=0.0125, d_base=0.0028, d_peak=0.0070, chamfer=0.0028, mat_key='brass', u_scale=1.8)
    # 3. Concentric Inner Hairline Champagne-Brass stepped frame (`6.5 mm` wide, `5.0 mm` proud, `35 mm` inward)
    if (u1 - u0) >= 0.56:
        inner_loop = offset_stepped_loop_inward(u0, u1, y_lo, y_hi, step, inset=0.035)
        frame_builder.sweep_wall_loop_2d(axis_n, w_face, inner_loop, width=0.0065, d_base=0.0005, d_peak=0.0050, chamfer=0.0018, mat_key='brass', u_scale=1.8)


def add_subdivided_bay_run(axis_n: str, w_face: float, u_lo: float, u_hi: float, max_bay_w: float = 3.65):
    span = u_hi - u_lo
    if span < 0.68:
        return
    n_bays = max(1, math.ceil(span / max_bay_w))
    pitch = span / n_bays
    for k in range(n_bays):
        ba = u_lo + k * pitch + (0.022 if k > 0 else 0.0)
        bb = u_lo + (k + 1) * pitch - (0.022 if k + 1 < n_bays else 0.0)
        add_bay_artdeco_frame(axis_n, w_face, ba, bb)
        if k > 0:
            add_pilaster_divider(axis_n, w_face, u_lo + k * pitch)


# --- 2A. West Outer Wall (`X = -17.546`, `+X` normal) ---
# Exact clear bays respecting S6 corner pilasters (`±3.24`, `-47.24`), vitrines, VIP doors/plaques, & `02 / UP` stair sign (`[-9.81, -9.03]`):
for za, zb in [
    (-47.24, -42.66),  # 4.58 m -> 2 bays
    (-40.92, -36.46),  # 4.46 m -> 2 bays
    (-34.92, -31.46),  # 3.46 m -> 1 bay
    (-26.92, -25.66),  # 1.26 m -> 1 bay
    (-23.42, -12.50),  # 10.92 m -> 3 bays
    ( -8.96,  -7.66),  # 1.30 m -> cleanly between `02 / UP` (-9.03) and `W04` reader/plaque (-7.586)!
    ( -4.72,  -2.56),  # 2.16 m -> 1 bay
    ( -0.92,  +3.24),  # 4.16 m -> 2 bays
]:
    add_subdivided_bay_run('+X', -17.546, za, zb, max_bay_w=3.65)

# --- 2B. East Outer Wall (`X = +17.546`, `-X` normal) ---
for za, zb in [
    (-47.24, -44.86),  # 2.38 m -> 1 bay
    (-38.12, -34.76),  # 3.36 m -> 1 bay
    (-33.12, -29.76),  # 3.36 m -> 1 bay
    (-23.02, -12.50),  # 10.52 m -> 3 bays
    ( -8.96,  -7.30),  # 1.66 m -> cleanly between `02 / UP` (-9.03) and `E_PLANTER_0` (-7.20)!
    ( -5.42,  +3.24),  # 8.66 m -> 3 bays
]:
    add_subdivided_bay_run('-X', +17.546, za, zb, max_bay_w=3.65)

# --- 2C. West & East Inner Quiet Bays (`|X| = 14.409`, clearing `S6_SIDE_PORTAL_FRAMES` `[-17.14, -13.26]` & inner corners!) ---
w_inner_relief_cuts = [SIDE_PORTAL_FRAME_CUT_Z] + [(-(d + 1.530), -(d - 1.490)) for d in SIDE_STONES_D]
for za, zb in stretches(-44.30, +0.34, w_inner_relief_cuts, min_len=0.68):
    add_subdivided_bay_run('-X', -14.409, za, zb, max_bay_w=3.60)

e_inner_relief_cuts = [SIDE_PORTAL_FRAME_CUT_Z] + [(-(d + 1.490), -(d - 1.530)) for d in SIDE_STONES_D]
for za, zb in stretches(-44.30, +0.34, e_inner_relief_cuts, min_len=0.68):
    add_subdivided_bay_run('+X', +14.409, za, zb, max_bay_w=3.60)

# --- 2D. Front Outer (`Z = +3.468`, `-Z` normal) & Front Inner (`Z = +0.468`, `+Z` normal) ---
add_bay_artdeco_frame('-Z', +3.468, -17.24, -14.56)
add_pilaster_divider('-Z', +3.468, -14.54)
add_subdivided_bay_run('-Z', +3.468, -14.52, -10.22, max_bay_w=2.40)

add_subdivided_bay_run('-Z', +3.468, -6.50, -1.77, max_bay_w=2.60)
add_subdivided_bay_run('-Z', +3.468, +1.77, +6.50, max_bay_w=2.60)

add_subdivided_bay_run('-Z', +3.468, +10.22, +14.52, max_bay_w=2.40)
add_pilaster_divider('-Z', +3.468, +14.54)
add_bay_artdeco_frame('-Z', +3.468, +14.56, +17.24)

f_inner_cuts = [(-2.54, +2.54)] + [(x - 1.530, x + 1.490) for x in FRONT_STONES_X]
for xa, xb in stretches(-14.30, +14.30, f_inner_cuts, min_len=0.68):
    add_bay_artdeco_frame('+Z', +0.468, xa, xb)

# --- 2E. Rear Outer (`Z = -47.530`, `+Z` normal) & Rear Inner (`Z = -44.405`, `-Z` normal) ---
add_bay_artdeco_frame('+Z', -47.530, -17.24, -14.56)
add_pilaster_divider('+Z', -47.530, -14.54)
add_bay_artdeco_frame('+Z', -47.530, -14.52, -10.96)

add_subdivided_bay_run('+Z', -47.530, -7.76, +5.14, max_bay_w=3.30)

add_subdivided_bay_run('+Z', -47.530, +8.76, +14.52, max_bay_w=3.00)
add_pilaster_divider('+Z', -47.530, +14.54)
add_bay_artdeco_frame('+Z', -47.530, +14.56, +17.24)

r_inner_cuts = [(x - 1.490, x + 1.530) for x in REAR_STONES_X] + [(-12.44, -11.05), (+10.94, +12.33)]
for xa, xb in stretches(-14.30, +14.30, r_inner_cuts, min_len=0.68):
    add_subdivided_bay_run('-Z', -44.405, xa, xb, max_bay_w=2.40)


# ===========================================================================
# 7. Build Assembly 3: 28 Carved-Basalt Relief 3D Champagne-Brass Gallery Frames
# ===========================================================================
relief_frame_builder = WallBuilder('S10_RING_RELIEF_GALLERY_FRAMES', with_cove_uv=False)

for wing, lo_pt, hi_pt in RELIEFS_28:
    # Determine wall normal & along-corridor bounds from exact relief slab bbox:
    # Remember grazing light channel sits immediately outside one vertical edge:
    #   W (`-X` normal): relief Z=[lo_z, hi_z], tangent=+Z -> light channel is at `hi_z + 0.009..0.055`, pier is at `hi_z + 0.062`!
    #   E (`+X` normal): relief Z=[lo_z, hi_z], tangent=-Z -> light channel is at `lo_z - 0.055..-0.009`, pier is at `lo_z - 0.062`!
    #   F (`+Z` normal): relief X=[lo_x, hi_x], tangent=+X -> light channel is at `hi_x + 0.009..0.055`, pier is at `hi_x + 0.062`!
    #   R (`-Z` normal): relief X=[lo_x, hi_x], tangent=-X -> light channel is at `lo_x - 0.055..-0.009`, pier is at `lo_x - 0.062`!
    y_bot = 0.036
    y_top = 2.946
    if wing == 'W':
        axis_n = '-X'
        w_base = -14.462  # stone reveal plane; relief protrudes toward -X (`-14.490`)
        u_lo = lo_pt[2] - 0.012
        u_hi = hi_pt[2] + 0.003  # hugs relief edge tightly without blocking `_GRAZING_LENS` (`hi_z + 0.013..0.026`)!
    elif wing == 'E':
        axis_n = '+X'
        w_base = +14.462
        u_lo = lo_pt[2] - 0.003  # hugs relief edge tightly without blocking `_GRAZING_LENS`!
        u_hi = hi_pt[2] + 0.012
    elif wing == 'F':
        axis_n = '+Z'
        w_base = +0.510
        u_lo = lo_pt[0] - 0.012
        u_hi = hi_pt[0] + 0.003
    else:  # 'R'
        axis_n = '-Z'
        w_base = -44.475
        u_lo = lo_pt[0] - 0.003
        u_hi = hi_pt[0] + 0.012

    rect_loop = [(u_lo, y_bot), (u_hi, y_bot), (u_hi, y_top), (u_lo, y_top)]
    # Stepped Smoked-Bronze deep gallery shadow bezel (`22 mm` wide, `24 mm` proud)
    relief_frame_builder.sweep_wall_loop_2d(
        axis_n, w_base, rect_loop, width=0.022, d_base=-0.012, d_peak=0.024, chamfer=0.003, mat_key='bronze', u_scale=1.6
    )
    # Beveled Hairline Champagne-Brass museum picture-frame crown moulding (`13 mm` wide, `31 mm` proud)
    relief_frame_builder.sweep_wall_loop_2d(
        axis_n, w_base, rect_loop, width=0.013, d_base=0.023, d_peak=0.031, chamfer=0.003, mat_key='brass', u_scale=1.8
    )


# ===========================================================================
# 8. Build Assembly 4: Slim 14.6 cm Stepped Base Skirtings, 28 Pilaster Flutes & Vitrine Beads
# ===========================================================================
skirt_builder = WallBuilder('S10_RING_BASE_SKIRTING_AND_PIERS', with_cove_uv=False)


def add_skirting_run(axis_n: str, w_face: float, u0: float, u1: float, y_bot: float):
    """Stepped Smoked-Bronze base skirting (`16 mm` proud) + Hairline Champagne-Brass top bead (`Y = 0.146 m`)."""
    if (u1 - u0) < 0.05:
        return
    sgn = 1.0 if axis_n in ('+X', '+Z') else -1.0
    skirt_builder.add_wall_slab(
        axis_n, w_face + sgn * 0.015, 0.020, u0, u1, y_bot, 0.140, bevel=0.003, mat_key='bronze', u_scale=1.2
    )
    skirt_builder.add_wall_slab(
        axis_n, w_face + sgn * 0.018, 0.022, u0, u1, 0.138, 0.147, bevel=0.002, mat_key='brass', u_scale=1.8
    )


# 4A. Outer W & E Base Skirtings (`y_bot = 0.052 m` so `P2R_AMBER_W/E` floor-graze slot `0.021..0.046 m` stays 100% open!)
for side, axis_n, suite_cuts, plants_d, benched_set in (
    (-1.0, '+X', W_SUITE_CUTS_Z, W_PLANTS_D, W_BENCHED_IDX),
    (+1.0, '-X', E_SUITE_CUTS_Z, E_PLANTS_D, E_BENCHED_IDX),
):
    w_f = side * 17.546
    # On non-benched vitrines, skirting runs continuously under the vitrine apron (`Y = 0.052 .. 0.147`)!
    benched_cuts = [(-(plants_d[idx][1] + 0.01), -(plants_d[idx][0] - 0.01)) for idx in benched_set]
    cuts = suite_cuts + [STAIR_CUT_Z] + benched_cuts
    for za, zb in stretches(-47.31, +3.31, cuts, min_len=0.06):
        add_skirting_run(axis_n, w_f, za, zb, y_bot=0.052)

# 4B. Inner W & E Base Skirtings (extended full length `[-44.42, +0.48]` to miter cleanly at all 4 inner 90° corners!)
palm_cuts_z = [(-4.38, -3.72), (-27.47, -26.81), (-38.78, -38.12)]
w_skirt_cuts = [SIDE_PORTAL_CUT_Z] + [(-(d + 1.530), -(d - 1.490)) for d in SIDE_STONES_D] + palm_cuts_z
e_skirt_cuts = [SIDE_PORTAL_CUT_Z] + [(-(d + 1.490), -(d - 1.530)) for d in SIDE_STONES_D] + palm_cuts_z
for za, zb in stretches(-44.42, +0.48, w_skirt_cuts, min_len=0.05):
    add_skirting_run('-X', -14.409, za, zb, y_bot=0.016)
for za, zb in stretches(-44.42, +0.48, e_skirt_cuts, min_len=0.05):
    add_skirting_run('+X', +14.409, za, zb, y_bot=0.016)

# 4C. Front & Rear Base Skirtings (extended to `±14.42` on inner corners & tight to benches/entrance!)
for xa, xb in stretches(-17.31, +17.31, f_outer_cuts, min_len=0.05):
    add_skirting_run('-Z', +3.468, xa, xb, y_bot=0.016)
f_inner_skirt_cuts = [(-2.46, +2.46)] + [(x - 1.530, x + 1.490) for x in FRONT_STONES_X]
for xa, xb in stretches(-14.42, +14.42, f_inner_skirt_cuts, min_len=0.05):
    add_skirting_run('+Z', +0.468, xa, xb, y_bot=0.016)
for xa, xb in stretches(-17.31, +17.31, r_outer_cuts, min_len=0.05):
    add_skirting_run('+Z', -47.530, xa, xb, y_bot=0.016)
r_palm_cuts_x = [(-9.04, -8.36), (+5.94, +6.84)]  # includes shifted R_FLOOR_PALM_1!
for xa, xb in stretches(-14.42, +14.42, r_inner_cuts + r_palm_cuts_x, min_len=0.05):
    add_skirting_run('-Z', -44.405, xa, xb, y_bot=0.016)

# 4C-bis. 4 Airtight 90° Convex Inner-Corner Smoked-Bronze & Hairline Champagne-Brass Pilasters (`Inner_SW/SE/NW/NE`)
for sx_c, axis_x in ((-1.0, '-X'), (+1.0, '+X')):
    x_c = sx_c * 14.409
    for sz_c, z_c, axis_z in ((+1.0, +0.468, '+Z'), (-1.0, -44.405, '-Z')):
        # X-facing wing (`Z` span `0.11 m` inward from corner)
        z_a, z_b = sorted((z_c + sz_c * 0.016, z_c - sz_c * 0.095))
        skirt_builder.add_wall_slab(axis_x, x_c + sx_c * 0.014, 0.022, z_a, z_b, 0.016, WALL_TOP_Y, bevel=0.003, mat_key='bronze', u_scale=1.2)
        skirt_builder.add_wall_slab(axis_x, x_c + sx_c * 0.018, 0.008, z_c - sz_c * 0.068, z_c - sz_c * 0.058 if sz_c < 0 else z_c - sz_c * 0.058, 0.148, 2.935, bevel=0.0015, mat_key='brass', u_scale=1.8) if False else None
        za_f, zb_f = sorted((z_c - sz_c * 0.068, z_c - sz_c * 0.058))
        skirt_builder.add_wall_slab(axis_x, x_c + sx_c * 0.018, 0.008, za_f, zb_f, 0.148, 2.935, bevel=0.0015, mat_key='brass', u_scale=1.8)
        # Z-facing wing (`X` span `0.11 m` inward from corner)
        x_a, x_b = sorted((x_c + sx_c * 0.016, x_c - sx_c * 0.095))
        skirt_builder.add_wall_slab(axis_z, z_c + sz_c * 0.014, 0.022, x_a, x_b, 0.016, WALL_TOP_Y, bevel=0.003, mat_key='bronze', u_scale=1.2)
        xa_f, xb_f = sorted((x_c - sx_c * 0.068, x_c - sx_c * 0.058))
        skirt_builder.add_wall_slab(axis_z, z_c + sz_c * 0.018, 0.008, xa_f, xb_f, 0.148, 2.935, bevel=0.0015, mat_key='brass', u_scale=1.8)
        # Vertical Champagne-Brass corner arris bead right on the 90° apex
        za_ap, zb_ap = sorted((z_c + sz_c * 0.002, z_c + sz_c * 0.018))
        skirt_builder.add_wall_slab(axis_x, x_c + sx_c * 0.018, 0.016, za_ap, zb_ap, 0.018, 2.960, bevel=0.002, mat_key='brass', u_scale=1.8)

# 4D. Refined Champagne-Brass Vertical Flutes, Base Plinth Collars & Crown Capitals on All 28 `GALLERY_*_PIER` Pilasters
for pier_name, wing, lo_pt, hi_pt in PIERS_28:
    if wing == 'W':
        axis_n, p_face, u_lo, u_hi = '-X', lo_pt[0], lo_pt[2], hi_pt[2]
    elif wing == 'E':
        axis_n, p_face, u_lo, u_hi = '+X', hi_pt[0], lo_pt[2], hi_pt[2]
    elif wing == 'F':
        axis_n, p_face, u_lo, u_hi = '+Z', hi_pt[2], lo_pt[0], hi_pt[0]
    else:
        axis_n, p_face, u_lo, u_hi = '-Z', lo_pt[2], lo_pt[0], hi_pt[0]

    sgn = 1.0 if axis_n in ('+X', '+Z') else -1.0
    u_mid = 0.5 * (u_lo + u_hi)
    # Twin vertical Hairline Champagne-Brass architectural flutes on corridor face (`±0.095 m` from pier center)
    for du in (-0.095, +0.095):
        skirt_builder.add_wall_slab(
            axis_n, p_face + sgn * 0.0055, 0.007, u_mid + du - 0.0045, u_mid + du + 0.0045,
            0.155, 2.912, bevel=0.0018, mat_key='brass', u_scale=1.8
        )
    # Base plinth brass collar (`Y = 0.136 .. 0.148 m`) & top capital collar (`Y = 2.916 .. 2.932 m`)
    skirt_builder.add_wall_slab(
        axis_n, p_face + sgn * 0.008, 0.012, u_lo - 0.003, u_hi + 0.003,
        0.136, 0.148, bevel=0.002, mat_key='brass', u_scale=1.8
    )
    skirt_builder.add_wall_slab(
        axis_n, p_face + sgn * 0.008, 0.012, u_lo - 0.003, u_hi + 0.003,
        2.916, 2.932, bevel=0.002, mat_key='brass', u_scale=1.8
    )

# 4E. Precision-Mitered 3D Smoked-Bronze & Hairline Champagne-Brass Vitrine Bezels on All 15 Botanical Vitrines!
for side, axis_n, plants_d, benched_set in (
    (-1.0, '+X', W_PLANTS_D, W_BENCHED_IDX),
    (+1.0, '-X', E_PLANTS_D, E_BENCHED_IDX),
):
    w_f = side * 17.546
    for idx_v, (lo, hi) in enumerate(plants_d):
        z_v0, z_v1 = -(hi - 0.008), -(lo + 0.008)
        y_v0 = 0.980 if idx_v in benched_set else 0.348
        y_v1 = 2.362
        v_loop = [(z_v0, y_v0), (z_v1, y_v0), (z_v1, y_v1), (z_v0, y_v1)]
        skirt_builder.sweep_wall_loop_2d(axis_n, w_f, v_loop, width=0.032, d_base=-0.018, d_peak=0.008, chamfer=0.003, mat_key='bronze', u_scale=1.5)
        skirt_builder.sweep_wall_loop_2d(axis_n, w_f, v_loop, width=0.012, d_base=0.007, d_peak=0.013, chamfer=0.0025, mat_key='brass', u_scale=1.8)

for sx in (-1.0, +1.0):
    xa, xb = sorted((sx * F_PLANT_X[0], sx * F_PLANT_X[1]))
    fx0, fx1 = xa + 0.016, xb - 0.016
    f_loop = [(fx0, 0.908), (fx1, 0.908), (fx1, 2.620), (fx0, 2.620)]
    skirt_builder.sweep_wall_loop_2d('-Z', +3.292, f_loop, width=0.032, d_base=-0.016, d_peak=0.008, chamfer=0.003, mat_key='bronze', u_scale=1.5)
    skirt_builder.sweep_wall_loop_2d('-Z', +3.292, f_loop, width=0.012, d_base=0.007, d_peak=0.013, chamfer=0.0025, mat_key='brass', u_scale=1.8)

for xa, xb in R_PLANTS_X:
    rx0, rx1 = xa + 0.020, xb - 0.020
    r_loop = [(rx0, 0.980), (rx1, 0.980), (rx1, 2.242), (rx0, 2.242)]
    skirt_builder.sweep_wall_loop_2d('+Z', -47.530, r_loop, width=0.032, d_base=-0.018, d_peak=0.008, chamfer=0.003, mat_key='bronze', u_scale=1.5)
    skirt_builder.sweep_wall_loop_2d('+Z', -47.530, r_loop, width=0.012, d_base=0.007, d_peak=0.013, chamfer=0.0025, mat_key='brass', u_scale=1.8)


# ===========================================================================
# 9. Finalize Meshes, Save Editable .blend, Export Y-up GLB & Orthogonalize Tangents
# ===========================================================================
objs = [
    stone_builder.finish_object(),
    frame_builder.finish_object(),
    relief_frame_builder.finish_object(),
    skirt_builder.finish_object(),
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
    model = json.loads(data[20:20 + jlen])
    bin_off = 28 + jlen

    def acc(index: int, comps: int):
        e = model['accessors'][index]
        v = model['bufferViews'][e['bufferView']]
        off = bin_off + v.get('byteOffset', 0) + e.get('byteOffset', 0)
        return np.ndarray((e['count'], comps), dtype='<f4', buffer=data,
                          offset=off, strides=(v.get('byteStride', comps * 4), 4))

    max_dot = 0.0
    prim_count = 0
    tri_total = 0
    per_mesh = {}
    for mesh in model.get('meshes', []):
        m_tris = 0
        for prim in mesh.get('primitives', []):
            prim_count += 1
            attrs = prim['attributes']
            assert 'POSITION' in attrs and 'NORMAL' in attrs and 'TANGENT' in attrs and 'TEXCOORD_0' in attrs, (
                f'Missing vertex attribute in {mesh["name"]}: {list(attrs.keys())}'
            )
            p = acc(attrs['POSITION'], 3)
            n = acc(attrs['NORMAL'], 3)
            t = acc(attrs['TANGENT'], 4)
            uv0 = acc(attrs['TEXCOORD_0'], 2)
            assert np.all(np.isfinite(p)) and np.all(np.isfinite(n)) and np.all(np.isfinite(t)) and np.all(np.isfinite(uv0))
            n64 = n.astype(np.float64)
            t64 = t[:, :3].astype(np.float64)
            n_len = np.linalg.norm(n64, axis=1, keepdims=True)
            n64 = np.where(n_len > 1e-9, n64 / n_len, np.array([0.0, 1.0, 0.0], dtype=np.float64))
            proj = t64 - n64 * (n64 * t64).sum(axis=1, keepdims=True)
            empty = np.linalg.norm(proj, axis=1) < 1e-6
            if np.any(empty):
                f = n64[empty]
                proj[empty] = np.cross(f, np.eye(3, dtype=np.float64)[abs(f).argmin(axis=1)])
            t64 = proj / np.linalg.norm(proj, axis=1, keepdims=True)
            # Re-project once more after f32 round-trip so f32 dot is < 1e-6
            n[:] = n64.astype('<f4')
            n32_d = n.astype(np.float64)
            proj2 = t64 - n32_d * (n32_d * t64).sum(axis=1, keepdims=True)
            t[:, :3] = (proj2 / np.linalg.norm(proj2, axis=1, keepdims=True)).astype('<f4')
            t[:, 3] = np.where(t[:, 3] < 0, -1.0, 1.0)
            dots = float(np.abs((n * t[:, :3]).sum(axis=1)).max())
            max_dot = max(max_dot, dots)
            idx_cnt = model['accessors'][prim['indices']]['count']
            m_tris += idx_cnt // 3
        tri_total += m_tris
        per_mesh[mesh['name']] = m_tris

    # Name every glTF sampler deterministically so ForgeaX `asset import` assigns unique sourceKeys
    sampler_names = ['S10_Tile_Sampler', 'S10_Clamp_Sampler']
    for idx_s, s_obj in enumerate(model.get('samplers', [])):
        s_obj['name'] = sampler_names[idx_s] if idx_s < len(sampler_names) else f'S10_Sampler_{idx_s}'

    new_json = json.dumps(model, separators=(',', ':')).encode('utf-8')
    pad = (4 - (len(new_json) % 4)) % 4
    new_json_padded = new_json + (b' ' * pad)
    bin_payload = bytes(data[bin_off:])
    total_len = 12 + 8 + len(new_json_padded) + 8 + len(bin_payload)
    out_bytes = bytearray()
    out_bytes += struct.pack('<4sII', b'glTF', 2, total_len)
    out_bytes += struct.pack('<II', len(new_json_padded), 0x4E4F534A)
    out_bytes += new_json_padded
    out_bytes += struct.pack('<II', len(bin_payload), 0x004E4942)
    out_bytes += bin_payload
    path.write_bytes(out_bytes)
    sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    stats = {
        'glb': str(path.relative_to(PROJECT_ROOT)),
        'blend': str(OUT_BLEND.relative_to(PROJECT_ROOT)),
        'bytes': path.stat().st_size,
        'sha256': sha256,
        'primitives': prim_count,
        'triangles': tri_total,
        'maxNormalTangentDot': max_dot,
        'meshes': per_mesh,
        'materials': [m['name'] for m in model.get('materials', [])],
    }
    OUT_STATS.write_text(json.dumps(stats, indent=2, ensure_ascii=False))
    print('STEP10_RING_WALLS_BUILD_OK', json.dumps(stats, ensure_ascii=False))
    return stats


orthogonalize_and_verify_glb(OUT_GLB)
