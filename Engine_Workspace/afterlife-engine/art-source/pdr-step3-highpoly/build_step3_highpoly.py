#!/usr/bin/env python3
"""
Step 3 High-Poly Architectural Stairwell Luminaires, Handrails & Scene Prop Replacements:
  1. `STEP3_STAIRWELL_ARCH`:
     - West & East enclosed 2F stairwells (|x| in [17.85..20.95], z in [-9.50..-22.40], y in [0..6.40])
       + upper 2F connectors (|x| in [15.60..16.90], z = -21.20):
       * Continuous swept ergonomic brushed champagne-bronze tubular handrails (outer + upper inner walls)
         with curved gooseneck returns, cast wall rosettes, and concealed under-rail warm linear LED channels
       * 6 High-Poly 32-flute warm-amber crystal & machined dark-gunmetal vertical stairwell sconces
       * 8 High-Poly sculpted beveled coffered ceiling luminaires with curved parabolic bronze anti-glare louvers
       * 12 Fluted dark-gunmetal & champagne-bronze architectural wall pilasters
       * 2 High-Poly 3D CNC backlit directional stairwell waypoint plaques (`VIP 2F / STAIRS`)
  2. Reusable Local-Origin High-Poly Prop Replacements (matching legacy local pivots & bounds 1:1):
     - `S3_TOUR_SPEAKER_STACK` -> replaces `SPK_W` & `SPK_E` (0.90 x 2.10 x 0.80 m dual-18" subwoofer + horn stack)
     - `S3_VIP_LOUNGE_CHAIR`   -> replaces 12x `VIP_*_LOUNGE_CHAIR_1..3` (fluted oxblood-leather & bronze barrel chair)
     - `S3_VIP_LOUNGE_TABLE`   -> replaces 4x `VIP_*_LOUNGE_TABLE` (obsidian-marble & bronze table + fluted cordless lamp)
     - `S3_LUXURY_PLANTER`     -> replaces 4x `DECOR_PLANT_10..13` (fluted bronze/basalt planter + warm rim light + 3D fronds)
     - `S3_CEIL_DOWNLIGHT_POD` -> replaces 6x `CEIL_L_01..06` (recessed quad-cell gunmetal & bronze ceiling luminaire pod)

Coordinate Contract:
  Engine Y-up (xe, ye, ze) <-> Blender Z-up (xe, -ze, ye).
  Exported with export_yup=True + post-export Gram-Schmidt tangent orthogonalization.
"""

import json
import math
import pathlib
import struct
import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parent
PROJECT = ROOT.parent.parent
OUT_BLEND = ROOT / 'PDR-Step3-Props-Stairs.blend'
OUT_GLB = PROJECT / 'assets' / 'PDR-Step3-Props-Stairs.glb'
RENDER_DIR = ROOT / 'renders'
RENDER_DIR.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
collection = bpy.data.collections.new('PDR_Step3_HighPoly')
scene.collection.children.link(collection)


def e2b(xe, ye, ze):
    return (float(xe), float(-ze), float(ye))


def make_image(name, rgba_u8, non_color=False):
    h, w, c = rgba_u8.shape
    if c == 3:
        alpha = np.full((h, w, 1), 255, dtype=np.uint8)
        rgba_u8 = np.concatenate([rgba_u8, alpha], axis=2)
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    flipped = np.flipud(rgba_u8).astype(np.float32) / 255.0
    img.pixels.foreach_set(flipped.ravel())
    img.pack()
    return img


def height_to_normal_u8(h_f32, strength=2.5):
    dx = (np.roll(h_f32, -1, axis=1) - np.roll(h_f32, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(h_f32, -1, axis=0) - np.roll(h_f32, 1, axis=0)) * 0.5 * strength
    nx = -dx
    ny = dy
    nz = np.ones_like(h_f32)
    inv = 1.0 / np.maximum(np.sqrt(nx * nx + ny * ny + nz * nz), 1e-6)
    r = np.clip((nx * inv * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    g = np.clip((ny * inv * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    b = np.clip((nz * inv * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return np.dstack([r, g, b])


# ---------------------------------------------------------------------------
# Layered Procedural PBR Textures (per reference-led-3d-art/SKILL.md)
# ---------------------------------------------------------------------------
def make_hex_grille_textures():
    """Powder-coated perforated hex-steel speaker grille with deep acoustic backing."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    # Equilateral hex grid (36 cells across)
    freq = 36.0 / n
    rx, ry = 1.0, 1.7320508
    px, py = xx * freq, yy * freq
    ax = (px - rx * np.floor(px / rx)) - 0.5 * rx
    ay = (py - ry * np.floor(py / ry)) - 0.5 * ry
    bx = ((px - 0.5 * rx) - rx * np.floor((px - 0.5 * rx) / rx)) - 0.5 * rx
    by = ((py - 0.5 * ry) - ry * np.floor((py - 0.5 * ry) / ry)) - 0.5 * ry
    use_a = (ax * ax + ay * ay) < (bx * bx + by * by)
    gx = np.where(use_a, ax, bx)
    gy = np.where(use_a, ay, by)
    hex_d = np.maximum(np.abs(gx) * 0.8660254 + np.abs(gy) * 0.5, np.abs(gy))
    # Metal web on hex_d > 0.36, dark acoustic foam cavity inside
    metal_mask = np.clip((hex_d - 0.33) / 0.06, 0.0, 1.0)
    bevel_h = np.clip((hex_d - 0.30) / 0.12, 0.0, 1.0)

    # Subtle radial acoustic cone ghosting behind the grille (dual 18" silhouette)
    u = xx / n
    v = yy / n
    d_lo = np.hypot(u - 0.5, (v - 0.28) * 1.1)
    d_hi = np.hypot(u - 0.5, (v - 0.72) * 1.1)
    cone_ring = (np.exp(-((d_lo - 0.30) ** 2) * 180.0) + np.exp(-((d_hi - 0.30) ** 2) * 180.0)) * 0.35
    dust_cap = (np.exp(-(d_lo ** 2) * 95.0) + np.exp(-(d_hi ** 2) * 95.0)) * 0.28

    cavity = 8.0 + (cone_ring + dust_cap) * 26.0
    web_c = 38.0
    c_val = cavity * (1.0 - metal_mask) + web_c * metal_mask
    albedo = np.dstack([c_val * 0.96, c_val * 0.99, np.clip(c_val * 1.06, 0, 255)]).astype(np.uint8)
    nrm = height_to_normal_u8(bevel_h, strength=3.4)
    ao = np.clip((0.25 + 0.75 * metal_mask) * 255.0, 40, 255).astype(np.uint8)
    rough = np.clip((0.88 - 0.46 * metal_mask) * 255.0, 90, 235).astype(np.uint8)
    metal = np.clip((0.85 * metal_mask) * 255.0, 0, 230).astype(np.uint8)
    orm = np.dstack([ao, rough, metal])
    return (
        make_image('S3_HexGrille_Base', albedo),
        make_image('S3_HexGrille_Normal', nrm, non_color=True),
        make_image('S3_HexGrille_ORM', orm, non_color=True),
    )


def make_fluted_crystal_textures():
    """Warm champagne-amber fluted architectural glass (stairwell sconces & VIP table lamps)."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    u = xx / n
    v = yy / n
    # Soft vertical filament core falloff + fine optical reed shimmer
    core = np.sin(np.clip(v, 0.0, 1.0) * math.pi) ** 0.75
    flute = 0.76 + 0.24 * np.cos(u * 2.0 * math.pi * 32.0)
    lit = np.clip((0.32 + 0.68 * core) * flute, 0.0, 1.0)
    albedo = np.dstack([
        np.clip(75 + lit * 180, 0, 255),
        np.clip(48 + lit * 138, 0, 255),
        np.clip(24 + lit * 78, 0, 255),
    ]).astype(np.uint8)
    emis = np.dstack([
        np.clip(lit * 255, 0, 255),
        np.clip(lit * 182, 0, 255),
        np.clip(lit * 96, 0, 255),
    ]).astype(np.uint8)
    return make_image('S3_FlutedCrystal_Base', albedo), make_image('S3_FlutedCrystal_Emis', emis)


def make_waypoint_plaque_texture():
    """Crisp luxury Black Sapphire x Cyberpunk directional stairwell sign ('VIP GALLERY // 2F UP')."""
    w, h = 512, 192
    img = np.zeros((h, w, 3), dtype=np.float32)
    img[:, :, 0] = 10
    img[:, :, 1] = 14
    img[:, :, 2] = 20

    # Outer precision cyan + champagne double border
    img[10:14, 14:w - 14] = [24, 205, 245]
    img[h - 14:h - 10, 14:w - 14] = [24, 205, 245]
    img[10:h - 10, 14:18] = [24, 205, 245]
    img[10:h - 10, w - 18:w - 14] = [24, 205, 245]

    img[22:25, 28:w - 28] = [225, 168, 86]
    img[h - 25:h - 22, 28:w - 28] = [225, 168, 86]

    # Left glowing upward chevron arrow icon (x in [46..126], y in [44..148])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx_a = 86.0
    for dy_off, col in ((0.0, [35, 228, 255]), (28.0, [245, 185, 92])):
        apex_y = 52.0 + dy_off
        arm = np.abs(yy - (apex_y + np.abs(xx - cx_a) * 0.78))
        mask = (np.abs(xx - cx_a) <= 32.0) & (arm < 5.5)
        img[mask] = col

    # Vertical divider bar
    img[40:h - 40, 146:150] = [225, 168, 86]

    # Stylized minimal geometric glyph blocks reading "2F  VIP  GALLERY"
    gold = [248, 192, 102]
    cyan = [42, 224, 255]
    # Large '2' (x: 172..214, y: 52..140)
    img[52:62, 172:214] = gold
    img[52:98, 204:214] = gold
    img[91:101, 172:214] = gold
    img[96:140, 172:182] = gold
    img[130:140, 172:214] = gold
    # Large 'F' (x: 226..266, y: 52..140)
    img[52:62, 226:266] = gold
    img[52:140, 226:236] = gold
    img[91:101, 226:258] = gold

    # Right sci-fi architectural tier bars (representing 2nd-floor mezzanine deck + holo rail)
    for r_i, (y0, x_len, c) in enumerate(((58, 180, cyan), (82, 148, gold), (106, 180, gold), (128, 115, cyan))):
        img[y0:y0 + 8, 292:292 + x_len] = c

    return make_image('S3_WaypointSign_Emis', np.clip(img, 0, 255).astype(np.uint8))


def make_polyurea_cabinet_textures():
    """Touring Warnex textured polyurea black cabinet finish + subtle edge sheen."""
    n = 256
    rng = np.random.default_rng(903)
    grain = rng.normal(0.5, 0.16, (n, n)).astype(np.float32)
    grain = (grain + np.roll(grain, 1, 0) + np.roll(grain, 1, 1) + np.roll(grain, -1, 0)) * 0.25
    c = np.clip(20.0 + grain * 14.0, 12, 42)
    albedo = np.dstack([c * 0.96, c * 0.98, c * 1.04]).astype(np.uint8)
    nrm = height_to_normal_u8(grain, strength=1.8)
    rough = np.clip((0.56 + (grain - 0.5) * 0.24) * 255.0, 110, 185).astype(np.uint8)
    orm = np.dstack([np.full_like(rough, 245), rough, np.full_like(rough, 18)])
    return (
        make_image('S3_Polyurea_Base', albedo),
        make_image('S3_Polyurea_Normal', nrm, non_color=True),
        make_image('S3_Polyurea_ORM', orm, non_color=True),
    )


def make_botanical_leaf_textures():
    """Rich emerald-jade pleated tropical frond with central midrib & lateral venation."""
    n = 256
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    u = xx / n  # 0..1 across width (midrib at 0.5)
    v = yy / n  # 0..1 base to tip
    mid_d = np.abs(u - 0.5) * 2.0
    midrib = np.exp(-(mid_d ** 2) * 140.0)
    veins = 0.5 + 0.5 * np.cos((v * 26.0 - mid_d * 9.5) * 2.0 * math.pi)
    h = np.clip(0.35 + midrib * 0.45 + veins * 0.16 * (1.0 - midrib), 0.0, 1.0)

    r = np.clip(18 + midrib * 34 + (1.0 - v) * 12 + veins * 8, 0, 255)
    g = np.clip(68 + midrib * 52 + v * 28 + veins * 18, 0, 255)
    b = np.clip(38 + midrib * 24 + v * 14 + veins * 9, 0, 255)
    albedo = np.dstack([r, g, b]).astype(np.uint8)
    nrm = height_to_normal_u8(h, strength=2.2)
    rough = np.clip((0.36 + veins * 0.12 - midrib * 0.08) * 255.0, 70, 155).astype(np.uint8)
    orm = np.dstack([np.full_like(rough, 235), rough, np.zeros_like(rough)])
    return (
        make_image('S3_BotanicalLeaf_Base', albedo),
        make_image('S3_BotanicalLeaf_Normal', nrm, non_color=True),
        make_image('S3_BotanicalLeaf_ORM', orm, non_color=True),
    )


def make_pbr_mat(name, base_color, roughness=0.4, metallic=0.0, textures=None,
                 emission=None, emission_strength=0.0, coat=0.0, double_sided=False):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*base_color, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if 'Coat Weight' in bsdf.inputs and coat > 0.0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.14
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if textures is not None:
        tex_base, tex_nrm, tex_orm = textures
        if tex_base is not None:
            nb = nt.nodes.new('ShaderNodeTexImage')
            nb.image = tex_base
            nt.links.new(nb.outputs['Color'], bsdf.inputs['Base Color'])
        if tex_nrm is not None:
            nn = nt.nodes.new('ShaderNodeTexImage')
            nn.image = tex_nrm
            nmap = nt.nodes.new('ShaderNodeNormalMap')
            nmap.inputs['Strength'].default_value = 0.85
            nt.links.new(nn.outputs['Color'], nmap.inputs['Color'])
            nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
        if tex_orm is not None:
            no = nt.nodes.new('ShaderNodeTexImage')
            no.image = tex_orm
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(no.outputs['Color'], sep.inputs['Color'])
            nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
            nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])

    if emission is not None:
        if isinstance(emission, bpy.types.Image):
            ne = nt.nodes.new('ShaderNodeTexImage')
            ne.image = emission
            nt.links.new(ne.outputs['Color'], bsdf.inputs['Emission Color'])
            if textures is None:
                nt.links.new(ne.outputs['Color'], bsdf.inputs['Base Color'])
        else:
            bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat


def make_oxblood_leather_textures():
    """Full-grain Italian Oxblood Aniline Hide with Voronoi pebble grain & burnished crown roughness."""
    n = 512
    rng = np.random.default_rng(202612075)
    cells = 64
    jitter = rng.uniform(0.14, 0.86, (cells, cells, 2)).astype(np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) * (cells / n)
    ix0 = np.floor(xx).astype(np.int32)
    iy0 = np.floor(yy).astype(np.int32)
    fx, fy = xx - ix0, yy - iy0
    d1 = np.full((n, n), 1e9, dtype=np.float32)
    d2 = np.full((n, n), 1e9, dtype=np.float32)
    for dy in (-1, 0, 1):
        cy = (iy0 + dy) % cells
        for dx in (-1, 0, 1):
            cx = (ix0 + dx) % cells
            px = dx + jitter[cy, cx, 0] - fx
            py = dy + jitter[cy, cx, 1] - fy
            dist = np.sqrt(px * px + py * py)
            sw = dist < d1
            d2 = np.where(sw, d1, np.minimum(d2, dist))
            d1 = np.where(sw, dist, d1)
    groove = np.clip((d2 - d1) / 0.24, 0.0, 1.0)
    pebble = (groove ** 0.55) * np.clip(1.0 - 0.35 * d1 * d1, 0.0, 1.0)
    cloud = np.sin(xx * (2.0 * math.pi / cells) * 3.0) * np.cos(yy * (2.0 * math.pi / cells) * 3.0)
    rgb = (
        np.array([88.0, 19.0, 28.0], dtype=np.float32)
        + (pebble - 0.5)[..., None] * np.array([26.0, 7.0, 9.0], dtype=np.float32)
        + cloud[..., None] * np.array([7.0, 2.0, 2.5], dtype=np.float32)
    )
    albedo = np.clip(rgb, 12, 220).astype(np.uint8)
    nrm = height_to_normal_u8(pebble, strength=2.1)
    ao = np.clip((0.82 + 0.18 * groove) * 255.0, 160, 255).astype(np.uint8)
    rough = np.clip((0.46 - 0.14 * (pebble - 0.45) + 0.04 * cloud) * 255.0, 72, 165).astype(np.uint8)
    orm = np.dstack([ao, rough, np.zeros_like(rough)])
    return (
        make_image('S3_OxbloodHide_Base', albedo),
        make_image('S3_OxbloodHide_Normal', nrm, non_color=True),
        make_image('S3_OxbloodHide_ORM', orm, non_color=True),
    )


hex_tex = make_hex_grille_textures()
crystal_base, crystal_emis = make_fluted_crystal_textures()
waypoint_emis = make_waypoint_plaque_texture()
polyurea_tex = make_polyurea_cabinet_textures()
leaf_tex = make_botanical_leaf_textures()
oxblood_tex = make_oxblood_leather_textures()

MATS = {
    'dark_gunmetal': make_pbr_mat('S3_Dark_Gunmetal', (0.048, 0.054, 0.066), roughness=0.36, metallic=0.88),
    'champagne_bronze': make_pbr_mat('S3_Champagne_Bronze', (0.52, 0.36, 0.17), roughness=0.30, metallic=0.90),
    'antique_bronze': make_pbr_mat('S3_Antique_Bronze', (0.24, 0.16, 0.085), roughness=0.38, metallic=0.86),
    'fluted_crystal': make_pbr_mat('S3_Fluted_Warm_Crystal', (0.92, 0.72, 0.44), roughness=0.16, metallic=0.02,
                                   textures=(crystal_base, None, None), emission=crystal_emis, emission_strength=1.55, coat=0.45),
    'warm_opal': make_pbr_mat('S3_Warm_Silk_Opal', (0.85, 0.66, 0.40), roughness=0.42, metallic=0.0,
                              emission=(1.0, 0.73, 0.40), emission_strength=1.28),
    'rail_led': make_pbr_mat('S3_Handrail_Warm_LED', (0.95, 0.72, 0.38), roughness=0.34, metallic=0.0,
                             emission=(1.0, 0.70, 0.34), emission_strength=1.42),
    'cyan_diode': make_pbr_mat('S3_Cyan_Telemetry_LED', (0.08, 0.86, 1.0), roughness=0.20, metallic=0.0,
                               emission=(0.08, 0.86, 1.0), emission_strength=1.65),
    'waypoint_face': make_pbr_mat('S3_Waypoint_Plaque_Face', (0.08, 0.10, 0.14), roughness=0.22, metallic=0.15,
                                  emission=waypoint_emis, emission_strength=1.55, coat=0.55),
    'polyurea': make_pbr_mat('S3_Touring_Polyurea', (0.05, 0.052, 0.058), roughness=0.56, metallic=0.08, textures=polyurea_tex),
    'hex_grille': make_pbr_mat('S3_Perforated_Hex_Grille', (0.12, 0.13, 0.15), roughness=0.42, metallic=0.82, textures=hex_tex),
    'driver_cone': make_pbr_mat('S3_Carbon_Kevlar_Cone', (0.032, 0.034, 0.038), roughness=0.48, metallic=0.12, coat=0.20),
    'oxblood_leather': make_pbr_mat('S3_Fluted_Oxblood_Leather', (0.19, 0.036, 0.052), roughness=0.40, metallic=0.0, textures=oxblood_tex, coat=0.24),
    'obsidian_stone': make_pbr_mat('S3_Honed_Obsidian_Stone', (0.038, 0.042, 0.050), roughness=0.24, metallic=0.06, coat=0.50),
    'botanical_leaf': make_pbr_mat('S3_Botanical_Frond', (0.12, 0.34, 0.18), roughness=0.34, metallic=0.0,
                                   textures=leaf_tex, emission=(0.06, 0.18, 0.09), emission_strength=0.14,
                                   coat=0.35, double_sided=True),
}


# ---------------------------------------------------------------------------
# High-Poly Multi-Material BMesh Geometry Builder
# ---------------------------------------------------------------------------
class HighPolyBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_idx = {}
        self.explicit_uvs = []

    def slot(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(MATS[key])
        return self.mat_idx[key]

    def tag_faces(self, faces, key, smooth=False):
        idx = self.slot(key)
        for f in faces:
            if f.is_valid:
                f.material_index = idx
                f.smooth = smooth

    def tag_verts(self, verts, key, smooth=False):
        vset = set(verts)
        faces = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        self.tag_faces(faces, key, smooth=smooth)

    def add_box_e(self, size_e, center_e, rot_e=(0.0, 0.0, 0.0), mat='dark_gunmetal', bevel=0.008, segments=2, smooth=False):
        sx, sy_e, sz_e = size_e
        cx, cy_e, cz_e = center_e
        rx_e, ry_e, rz_e = rot_e
        m = (Matrix.Translation((cx, -cz_e, cy_e))
             @ Euler((rx_e, -rz_e, ry_e), 'XYZ').to_matrix().to_4x4()
             @ Matrix.Diagonal((sx, sz_e, sy_e, 1.0)))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        verts = res['verts']
        if bevel > 0.0:
            b = min(bevel, min(sx, sy_e, sz_e) * 0.36)
            vset = set(verts)
            edges = [e for e in self.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
            out = bmesh.ops.bevel(self.bm, geom=edges, offset=b, offset_type='OFFSET',
                                  segments=segments, profile=0.5, affect='EDGES', clamp_overlap=True)
            verts = list(vset | set(out['verts']))
        self.tag_verts(verts, mat, smooth=smooth or (segments >= 2 and bevel > 0.004))
        return verts

    def add_cyl_e(self, r1, r2, height, center_e, axis='Y', segs=24, mat='champagne_bronze', smooth=True, cap_ends=True):
        cx, cy_e, cz_e = center_e
        if axis == 'Y':
            rot = Euler((0.0, 0.0, 0.0), 'XYZ')
        elif axis == 'X':
            rot = Euler((0.0, math.pi * 0.5, 0.0), 'XYZ')
        else:
            rot = Euler((math.pi * 0.5, 0.0, 0.0), 'XYZ')
        m = Matrix.Translation((cx, -cz_e, cy_e)) @ rot.to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=cap_ends, cap_tris=False, segments=segs,
                                    radius1=r1, radius2=r2, depth=height, matrix=m)
        idx = self.slot(mat)
        vset = set(res['verts'])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = idx
                f.smooth = smooth and (len(f.verts) == 4)
        return res['verts']

    def add_lathe_e(self, profile_ry, center_e, axis='Y', segs=32, mat='champagne_bronze', smooth=True, cap_start=True, cap_end=True):
        """Revolve a 2D (radius, axial_pos) profile around Engine Y, X, or Z axis."""
        cx, cy_e, cz_e = center_e
        if axis == 'Y':
            rot = Matrix.Identity(3)
        elif axis == 'X':
            rot = Euler((0.0, math.pi * 0.5, 0.0), 'XYZ').to_matrix()
        else:  # Engine +Z -> Blender -Y
            rot = Euler((math.pi * 0.5, 0.0, 0.0), 'XYZ').to_matrix()
        origin = Vector(e2b(cx, cy_e, cz_e))
        rings = []
        for r, h in profile_ry:
            r_clamped = max(0.0, float(r))
            ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                local = Vector((math.cos(a) * r_clamped, math.sin(a) * r_clamped, float(h)))
                ring.append(self.bm.verts.new(origin + rot @ local))
            rings.append(ring)
        idx = self.slot(mat)
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            v_lo = k / max(1, len(rings) - 1)
            v_hi = (k + 1) / max(1, len(rings) - 1)
            for s in range(segs):
                sn = (s + 1) % segs
                f = self.bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
                f.material_index = idx
                f.smooth = smooth
                self.explicit_uvs.append((f, ((s / segs, v_lo), ((s + 1) / segs, v_lo), ((s + 1) / segs, v_hi), (s / segs, v_hi))))
        if cap_start and profile_ry[0][0] > 1e-4:
            fb = self.bm.faces.new(rings[0][::-1])
            fb.material_index = idx
            fb.smooth = False
        if cap_end and profile_ry[-1][0] > 1e-4:
            ft = self.bm.faces.new(rings[-1])
            ft.material_index = idx
            ft.smooth = False

    def add_fluted_tube_e(self, radius, flute_amp, n_flutes, height, center_e, segs_per_flute=4, mat='fluted_crystal'):
        """True 3D scalloped fluted glass cylinder with cylindrical [0,1] UVs."""
        cx, cy_e, cz_e = center_e
        total_segs = n_flutes * segs_per_flute
        z0 = cy_e - height * 0.5
        z1 = cy_e + height * 0.5
        ring_lo, ring_hi = [], []
        for s in range(total_segs):
            a = 2.0 * math.pi * s / total_segs
            r = radius + flute_amp * math.cos(n_flutes * a)
            px = cx + math.cos(a) * r
            py = -cz_e + math.sin(a) * r
            ring_lo.append(self.bm.verts.new((px, py, z0)))
            ring_hi.append(self.bm.verts.new((px, py, z1)))
        idx = self.slot(mat)
        for s in range(total_segs):
            sn = (s + 1) % total_segs
            f = self.bm.faces.new([ring_lo[s], ring_lo[sn], ring_hi[sn], ring_hi[s]])
            f.material_index = idx
            f.smooth = True
            u0, u1 = s / total_segs, (s + 1) / total_segs
            self.explicit_uvs.append((f, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))))

    def add_swept_tube_e(self, pts_e, radius, ring_segs=16, mat='champagne_bronze', cap_ends=True):
        """Sweep a circular cross-section smoothly along a 3D polyline in Engine coordinates."""
        pts = [Vector(e2b(*p)) for p in pts_e]
        rings = []
        up_ref = Vector((0.0, 0.0, 1.0))
        for i, p in enumerate(pts):
            if i == 0:
                tang = (pts[1] - pts[0]).normalized()
            elif i == len(pts) - 1:
                tang = (pts[-1] - pts[-2]).normalized()
            else:
                tang = ((pts[i] - pts[i - 1]).normalized() + (pts[i + 1] - pts[i]).normalized()).normalized()
            ref = up_ref if abs(tang.dot(up_ref)) < 0.94 else Vector((1.0, 0.0, 0.0))
            side = tang.cross(ref).normalized()
            up = side.cross(tang).normalized()
            ring = []
            for s in range(ring_segs):
                a = 2.0 * math.pi * s / ring_segs
                ring.append(self.bm.verts.new(p + side * (math.cos(a) * radius) + up * (math.sin(a) * radius)))
            rings.append(ring)
        idx = self.slot(mat)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for s in range(ring_segs):
                sn = (s + 1) % ring_segs
                f = self.bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
                f.material_index = idx
                f.smooth = True
        if cap_ends:
            f0 = self.bm.faces.new(rings[0][::-1])
            f0.material_index = idx
            f1 = self.bm.faces.new(rings[-1])
            f1.material_index = idx

    def add_swept_rect_e(self, pts_e, width_x, height_y, mat='dark_gunmetal'):
        """Sweep an axis-aligned rectangular channel (width along Engine X, height along normal in YZ plane)."""
        pts = [Vector(e2b(*p)) for p in pts_e]
        rings = []
        side = Vector((1.0, 0.0, 0.0))
        for i, p in enumerate(pts):
            if i == 0:
                tang = (pts[1] - pts[0]).normalized()
            elif i == len(pts) - 1:
                tang = (pts[-1] - pts[-2]).normalized()
            else:
                tang = ((pts[i] - pts[i - 1]).normalized() + (pts[i + 1] - pts[i]).normalized()).normalized()
            up = side.cross(tang).normalized()
            hw, hh = width_x * 0.5, height_y * 0.5
            ring = [
                self.bm.verts.new(p - side * hw - up * hh),
                self.bm.verts.new(p + side * hw - up * hh),
                self.bm.verts.new(p + side * hw + up * hh),
                self.bm.verts.new(p - side * hw + up * hh),
            ]
            rings.append(ring)
        idx = self.slot(mat)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for s in range(4):
                sn = (s + 1) % 4
                f = self.bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
                f.material_index = idx
                f.smooth = False
        f0 = self.bm.faces.new(rings[0][::-1])
        f0.material_index = idx
        f1 = self.bm.faces.new(rings[-1])
        f1.material_index = idx

    def add_uv_quad_e(self, p0_e, p1_e, p2_e, p3_e, normal_e, mat='waypoint_face'):
        pts = [Vector(e2b(*p)) for p in (p0_e, p1_e, p2_e, p3_e)]
        v = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(v)
        f.material_index = self.slot(mat)
        f.smooth = False
        f.normal_update()
        exp_b = Vector(e2b(*normal_e)).normalized()
        if f.normal.dot(exp_b) < 0.0:
            f.normal_flip()
            self.explicit_uvs.append((f, ((0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))))
        else:
            self.explicit_uvs.append((f, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))))
        return f

    def build(self, uv_scale=1.6):
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        uv_layer = self.bm.loops.layers.uv.verify()
        explicit_set = set()
        for face, uvs in self.explicit_uvs:
            if face.is_valid and len(face.loops) == len(uvs):
                explicit_set.add(face)
                for loop, uv in zip(face.loops, uvs):
                    loop[uv_layer].uv = uv

        ngons = [f for f in self.bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(self.bm, faces=ngons)

        for f in self.bm.faces:
            if f in explicit_set:
                continue
            nx, ny, nz = f.normal
            ax, ay, az = abs(nx), abs(ny), abs(nz)
            if ax >= ay and ax >= az:
                u_ax, v_ax, sgn = 1, 2, math.copysign(1.0, nx)
            elif ay >= az:
                u_ax, v_ax, sgn = 0, 2, -math.copysign(1.0, ny)
            else:
                u_ax, v_ax, sgn = 0, 1, math.copysign(1.0, nz)
            for loop in f.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (co[u_ax] * sgn * uv_scale, co[v_ax] * uv_scale)

        mesh = bpy.data.meshes.new(self.name + '_mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.validate(clean_customdata=False)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


# ===========================================================================
# 1. STEP3_STAIRWELL_ARCH: West & East Enclosed 2F Stairwells + Waypoint Plaques
# ===========================================================================
def smooth_polyline_fillets_e(corners_e, radii, arc_segs=6):
    """Replace interior polyline corners with smooth circular 3D fillets so swept tubes & LED channels never kink."""
    n = len(corners_e)
    if n <= 2:
        return list(corners_e)
    out = [corners_e[0]]
    for i in range(1, n - 1):
        p_prev = Vector(corners_e[i - 1])
        p_curr = Vector(corners_e[i])
        p_next = Vector(corners_e[i + 1])
        v_in = p_prev - p_curr
        v_out = p_next - p_curr
        l_in = v_in.length
        l_out = v_out.length
        r_req = radii[i - 1] if i - 1 < len(radii) else 0.10
        if l_in < 1e-4 or l_out < 1e-4 or r_req <= 1e-4:
            out.append(corners_e[i])
            continue
        u_in = v_in / l_in
        u_out = v_out / l_out
        cos_ang = max(-0.999, min(0.999, u_in.dot(u_out)))
        half_ang = 0.5 * math.acos(cos_ang)
        tan_h = math.tan(half_ang)
        if tan_h < 1e-4:
            out.append(corners_e[i])
            continue
        # Clamp tangent setback so adjacent fillets never overlap
        d_tan = min(r_req / tan_h, l_in * 0.42, l_out * 0.42)
        r_eff = d_tan * tan_h
        t_start = p_curr + u_in * d_tan
        t_end = p_curr + u_out * d_tan
        bisec = (u_in + u_out).normalized()
        sin_h = max(1e-4, math.sin(half_ang))
        center = p_curr + bisec * (r_eff / sin_h)
        e1 = (t_start - center).normalized()
        sweep_ang = math.pi - 2.0 * half_ang
        e2_raw = (t_end - center) - e1 * (t_end - center).dot(e1)
        if e2_raw.length < 1e-5:
            out.append(corners_e[i])
            continue
        e2 = e2_raw.normalized()
        for k in range(arc_segs + 1):
            th = sweep_ang * (k / arc_segs)
            pt = center + (e1 * math.cos(th) + e2 * math.sin(th)) * r_eff
            out.append((float(pt.x), float(pt.y), float(pt.z)))
    out.append(corners_e[-1])
    return out


def add_stair_wall_sconce(b: HighPolyBuilder, side: float, wall_x: float, inward_x: float, cy: float, cz: float):
    """High-Poly 32-flute warm-amber crystal & machined dark-gunmetal vertical stairwell sconce
    (total backplate height 0.96 m -> ±0.48 m so all 3 sconces clear both handrail & ceiling cornice by >= 150 mm!)."""
    # Stepped beveled gunmetal & antique-bronze backplate (height 0.96 m -> cy ± 0.48 m)
    b.add_box_e((0.022, 0.96, 0.23), (wall_x + inward_x * 0.011, cy, cz), mat='dark_gunmetal', bevel=0.006, segments=2)
    b.add_box_e((0.014, 0.87, 0.160), (wall_x + inward_x * 0.026, cy, cz), mat='antique_bronze', bevel=0.005, segments=2)
    # Subtle warm grazing side reveals behind backplate
    for dz in (-0.085, 0.085):
        b.add_box_e((0.008, 0.78, 0.014), (wall_x + inward_x * 0.019, cy, cz + dz), mat='rail_led', bevel=0.0, segments=1)

    cx_tube = wall_x + inward_x * 0.092
    # 32-flute warm crystal glass diffuser column (height 0.70 m -> cy ± 0.35 m)
    b.add_fluted_tube_e(radius=0.054, flute_amp=0.0045, n_flutes=32, height=0.70,
                        center_e=(cx_tube, cy, cz), segs_per_flute=3, mat='fluted_crystal')
    # Lathe-turned top & bottom stepped champagne-bronze capitals + cyan micro-telemetry ring
    cap_prof = [
        (0.062, 0.000), (0.066, 0.016), (0.056, 0.032), (0.046, 0.054), (0.028, 0.074), (0.000, 0.082),
    ]
    b.add_lathe_e(cap_prof, (cx_tube, cy + 0.35, cz), axis='Y', segs=28, mat='champagne_bronze')
    b.add_lathe_e([(r, -h) for r, h in cap_prof[::-1]], (cx_tube, cy - 0.35, cz), axis='Y', segs=28, mat='champagne_bronze')
    for dy_c in (-0.364, 0.364):
        b.add_cyl_e(0.061, 0.061, 0.011, (cx_tube, cy + dy_c, cz), axis='Y', segs=28, mat='cyan_diode')
    # Three horizontal dark-gunmetal retaining rings + wall standoffs
    for dy_r in (-0.23, 0.0, 0.23):
        b.add_cyl_e(0.062, 0.062, 0.016, (cx_tube, cy + dy_r, cz), axis='Y', segs=28, mat='dark_gunmetal')
        b.add_box_e((0.072, 0.022, 0.034), (wall_x + inward_x * 0.053, cy + dy_r, cz), mat='champagne_bronze', bevel=0.004, segments=2)


def add_ceiling_coffer_luminaire(b: HighPolyBuilder, cx: float, ceil_y: float, cz: float, width_x: float, len_z: float, cross_along_z=True):
    """High-poly beveled architectural ceiling coffer luminaire with curved bronze anti-glare louvers."""
    depth = 0.115
    # Outer beveled gunmetal trim flange & coffer walls
    frame_t = 0.058
    b.add_box_e((width_x, depth, frame_t), (cx, ceil_y - depth * 0.5, cz - len_z * 0.5 + frame_t * 0.5), mat='dark_gunmetal', bevel=0.008, segments=2)
    b.add_box_e((width_x, depth, frame_t), (cx, ceil_y - depth * 0.5, cz + len_z * 0.5 - frame_t * 0.5), mat='dark_gunmetal', bevel=0.008, segments=2)
    b.add_box_e((frame_t, depth, len_z - frame_t * 1.6), (cx - width_x * 0.5 + frame_t * 0.5, ceil_y - depth * 0.5, cz), mat='dark_gunmetal', bevel=0.008, segments=2)
    b.add_box_e((frame_t, depth, len_z - frame_t * 1.6), (cx + width_x * 0.5 - frame_t * 0.5, ceil_y - depth * 0.5, cz), mat='dark_gunmetal', bevel=0.008, segments=2)

    # Inner stepped champagne-bronze reflector bevel liner
    in_w = width_x - frame_t * 2.0
    in_l = len_z - frame_t * 2.0
    liner_t = 0.026
    b.add_box_e((in_w + 0.02, 0.048, liner_t), (cx, ceil_y - 0.072, cz - in_l * 0.5), mat='champagne_bronze', bevel=0.005, segments=2)
    b.add_box_e((in_w + 0.02, 0.048, liner_t), (cx, ceil_y - 0.072, cz + in_l * 0.5), mat='champagne_bronze', bevel=0.005, segments=2)
    b.add_box_e((liner_t, 0.048, in_l), (cx - in_w * 0.5, ceil_y - 0.072, cz), mat='champagne_bronze', bevel=0.005, segments=2)
    b.add_box_e((liner_t, 0.048, in_l), (cx + in_w * 0.5, ceil_y - 0.072, cz), mat='champagne_bronze', bevel=0.005, segments=2)

    # Vaulted warm silk-opal diffuser tucked cleanly at the top of the coffer
    b.add_box_e((in_w - 0.02, 0.022, in_l - 0.02), (cx, ceil_y - 0.022, cz), mat='warm_opal', bevel=0.006, segments=2, smooth=True)

    # Parabolic beveled champagne-bronze anti-glare louver blades + central cybernetic spine
    if cross_along_z:
        b.add_box_e((0.032, 0.056, in_l - 0.02), (cx, ceil_y - 0.068, cz), mat='dark_gunmetal', bevel=0.005, segments=2)
        n_blades = 7
        for k in range(1, n_blades):
            bz = (cz - in_l * 0.5) + in_l * (k / n_blades)
            b.add_box_e((in_w - 0.02, 0.054, 0.022), (cx, ceil_y - 0.074, bz), mat='champagne_bronze', bevel=0.006, segments=2, smooth=True)
            if k in (2, 5):
                b.add_cyl_e(0.010, 0.010, 0.012, (cx, ceil_y - 0.102, bz), axis='Y', segs=16, mat='cyan_diode')
    else:
        b.add_box_e((in_w - 0.02, 0.056, 0.032), (cx, ceil_y - 0.068, cz), mat='dark_gunmetal', bevel=0.005, segments=2)
        n_blades = 6
        for k in range(1, n_blades):
            bx = (cx - in_w * 0.5) + in_w * (k / n_blades)
            b.add_box_e((0.022, 0.054, in_l - 0.02), (bx, ceil_y - 0.074, cz), mat='champagne_bronze', bevel=0.006, segments=2, smooth=True)


def add_side_cradle_bracket(b: HighPolyBuilder, wall_x: float, normal_x: float, rail_x: float, ry: float, bz: float):
    """L-shaped architectural side-cradle wall bracket that bypasses the concealed bottom LED diffuser cleanly
    on the wallward side (`rail_x - normal_x * 0.028`) and cradles the side of the bronze handrail tube."""
    # Stepped cast wall rosette below LED plane (`ry - 0.082 m`)
    y_arm = ry - 0.082
    b.add_cyl_e(0.038, 0.038, 0.014, (wall_x + normal_x * 0.007, y_arm, bz), axis='X', segs=20, mat='antique_bronze')
    elbow_x = rail_x - normal_x * 0.032
    arm_pts = smooth_polyline_fillets_e(
        [
            (wall_x + normal_x * 0.010, y_arm, bz),
            (elbow_x, y_arm, bz),
            (elbow_x, ry, bz),
            (rail_x - normal_x * 0.010, ry, bz),
        ],
        [0.024, 0.018],
        arc_segs=4,
    )
    b.add_swept_tube_e(arm_pts, radius=0.0095, ring_segs=12, mat='dark_gunmetal', cap_ends=True)
    # Bronze saddle collar embracing the wallward flank of the handrail tube
    b.add_cyl_e(0.0275, 0.0275, 0.024, (rail_x, ry, bz), axis='Z', segs=20, mat='antique_bronze', cap_ends=True)


def build_stairwell_architecture():
    """Zero-Clipping West & East Enclosed 2F Stairwells (`v33` fix):
    1. Inner handrail (`rx_in`) starts cleanly north of 1F entrance frame (`Z = -12.64 m`) and returns cleanly
       into the solid inner wall at `Z = -19.910 m` BEFORE the open 2F connector doorway (`Z ∈ [-22.40, -20.00]`) —
       eliminating the floating horizontal handrail across the 2F doorway & door-reveal penetration!
    2. Inner ceiling cornice terminates cleanly at `Z = -19.99 m` so it never hangs across the open 2F doorway.
    3. All 3 vertical fluted-crystal wall sconces per stair (`sz = -11.58, -16.30, -20.90`, `height = 0.96 m`)
       sit >= 155..555 mm cleanly above the outer handrail and >= 150 mm below the ceiling cornice — zero sconce clipping!
    4. Sloped-flight outer pilasters sit dead-center on discrete 290 mm stair treads (`Steps #7 & #16`) so bases sit
       100% flush on horizontal stone treads without straddling risers, while brackets sit in clear bays between pilasters
       and use side-cradle arms that never pierce the under-rail LED diffuser!
    """
    b = HighPolyBuilder('STEP3_STAIRWELL_ARCH')
    inner_x = 17.85
    outer_x = 20.95
    ceil_y = 6.40
    deck_y = 4.05
    n_steps = 24
    tread_d = 0.29
    riser_h = deck_y / n_steps  # 0.16875 m
    step_z0 = -12.82
    step_zend = -19.78

    def rail_y_at_z(z_val):
        t = max(0.0, min(1.0, (step_z0 - z_val) / (step_z0 - step_zend)))
        return 0.92 + t * deck_y

    for side in (-1.0, 1.0):
        # 1. Outer Wall Continuous Swept Brushed-Bronze Ergonomic Handrail + Concealed Linear LED Channel
        w_out = side * outer_x
        inward = -side  # +1 on West (-20.95 -> -20.835), -1 on East (+20.95 -> +20.835)
        rx_out = w_out + inward * 0.115  # 45 mm clear in front of 44 mm pilasters!

        outer_corners = [
            (w_out + inward * 0.008, 0.92, -10.62),
            (rx_out, 0.92, -10.62),
            (rx_out, 0.92, step_z0),
            (rx_out, deck_y + 0.92, step_zend),
            (rx_out, deck_y + 0.92, -21.78),
            (w_out + inward * 0.008, deck_y + 0.92, -21.78),
        ]
        rail_pts = smooth_polyline_fillets_e(outer_corners, [0.095, 0.16, 0.16, 0.095], arc_segs=6)
        b.add_swept_tube_e(rail_pts, radius=0.024, ring_segs=20, mat='champagne_bronze')

        # Concealed under-rail gunmetal LED housing & warm linear diffuser along straight + filleted sloped run
        led_corners = [
            (rx_out, 0.880, -10.82),
            (rx_out, 0.880, step_z0),
            (rx_out, deck_y + 0.880, step_zend),
            (rx_out, deck_y + 0.880, -21.58),
        ]
        led_pts = smooth_polyline_fillets_e(led_corners, [0.16, 0.16], arc_segs=6)
        b.add_swept_rect_e(led_pts, width_x=0.034, height_y=0.020, mat='dark_gunmetal')
        glow_pts = [(p[0], p[1] - 0.015, p[2]) for p in led_pts]
        b.add_swept_rect_e(glow_pts, width_x=0.024, height_y=0.012, mat='rail_led')

        # End wall rosettes at smooth 90-deg returns (-10.62 and -21.78)
        b.add_cyl_e(0.042, 0.042, 0.016, (w_out + inward * 0.008, 0.92, -10.62), axis='X', segs=22, mat='antique_bronze')
        b.add_cyl_e(0.042, 0.042, 0.016, (w_out + inward * 0.008, deck_y + 0.92, -21.78), axis='X', segs=22, mat='antique_bronze')

        # Side-cradle wall brackets placed strictly in smooth bays between pilasters (zero LED & pilaster intersection!)
        for bz in (-11.58, -13.88, -16.30, -18.78, -20.90):
            ry = 0.92 if bz >= step_z0 else (deck_y + 0.92 if bz <= step_zend else rail_y_at_z(bz))
            add_side_cradle_bracket(b, w_out, inward, rx_out, ry, bz)

        # 2. Inner Wall Full-Flight Handrail (`Z = -12.64 .. -19.910 m`)
        #    Solid inner wall runs continuously from north of 1F doorway (`Z = -12.49 m`) to south edge of
        #    open 2F connector doorway (`Z = -20.000 m`). Returns cleanly into solid wall at `Z = -19.910 m`
        #    leaving 52 mm wall margin before the open 2F doorway (`ZERO doorway obstruction or frame clipping!`).
        w_in = side * inner_x
        outward = side  # -1 on West (-17.85 -> -17.960), +1 on East (+17.85 -> +17.960)
        rx_in = w_in + outward * 0.110
        in_corners = [
            (w_in + outward * 0.008, 0.92, -12.64),
            (rx_in, 0.92, -12.64),
            (rx_in, 0.92, step_z0),
            (rx_in, deck_y + 0.92, step_zend),
            (rx_in, deck_y + 0.92, -19.910),
            (w_in + outward * 0.008, deck_y + 0.92, -19.910),
        ]
        in_pts = smooth_polyline_fillets_e(in_corners, [0.075, 0.12, 0.060, 0.055], arc_segs=6)
        b.add_swept_tube_e(in_pts, radius=0.024, ring_segs=20, mat='champagne_bronze')

        in_led_corners = [
            (rx_in, 0.880, step_z0 - 0.06),
            (rx_in, deck_y + 0.880, step_zend + 0.06),
        ]
        b.add_swept_rect_e(in_led_corners, width_x=0.032, height_y=0.020, mat='dark_gunmetal')
        b.add_swept_rect_e([(p[0], p[1] - 0.015, p[2]) for p in in_led_corners], width_x=0.022, height_y=0.012, mat='rail_led')

        # Inner handrail end wall rosettes (`-12.640` and `-19.910` — both on 100% solid inner wall!)
        b.add_cyl_e(0.038, 0.038, 0.016, (w_in + outward * 0.008, 0.92, -12.64), axis='X', segs=22, mat='antique_bronze')
        b.add_cyl_e(0.038, 0.038, 0.016, (w_in + outward * 0.008, deck_y + 0.92, -19.910), axis='X', segs=22, mat='antique_bronze')

        for bz in (-13.88, -16.30, -18.78):
            add_side_cradle_bracket(b, w_in, outward, rx_in, rail_y_at_z(bz), bz)

        # 3. Three High-Poly 32-Flute Warm-Crystal Stairwell Wall Sconces per stairwell
        #    Centered in clear wall bays (`sz = -11.58, -16.30, -20.90`) well above the outer handrail (`>= 155..555 mm` clear!)
        for sz, sy in ((-11.58, 1.98), (-16.30, 3.98), (-20.90, 5.63)):
            add_stair_wall_sconce(b, side, w_out, inward, sy, sz)

        # 4. Fluted Dark-Gunmetal & Champagne-Bronze Architectural Wall Pilasters & Upper Cornice
        #    Outer cornice spans full pocket (`Z ∈ [-22.35, -9.55]`); inner cornice stops cleanly at `Z = -19.99 m`
        #    before the open 2F connector doorway (`Z ∈ [-22.40, -20.00]`)!
        b.add_box_e((0.044, 0.14, 12.80), (w_out + inward * 0.022, ceil_y - 0.07, -15.95), mat='dark_gunmetal', bevel=0.006, segments=2)
        b.add_box_e((0.020, 0.032, 12.76), (w_out + inward * 0.046, ceil_y - 0.125, -15.95), mat='champagne_bronze', bevel=0.004, segments=2)
        b.add_box_e((0.042, 0.14, 10.46), (w_in + outward * 0.021, ceil_y - 0.07, -14.76), mat='dark_gunmetal', bevel=0.006, segments=2)
        b.add_box_e((0.020, 0.030, 10.42), (w_in + outward * 0.044, ceil_y - 0.125, -14.76), mat='champagne_bronze', bevel=0.004, segments=2)

        # Pilasters centered cleanly on bottom landing (`-10.12, -12.55`), Tread #7 (`-14.995`), Tread #16 (`-17.605`),
        # and top landing (`-20.02, -22.12`) so every pilaster base sits 100% flat on horizontal stone without straddling risers!
        pilaster_specs = [
            (-10.120, 0.012),
            (-12.550, 0.012),
            (step_z0 - 7.5 * tread_d, 8 * riser_h),     # -14.995 m on Tread #7 (y = 1.350 m)
            (step_z0 - 16.5 * tread_d, 17 * riser_h),   # -17.605 m on Tread #16 (y = 2.86875 m)
            (-20.020, deck_y),
            (-22.120, deck_y),
        ]
        for pz, y_bot in pilaster_specs:
            ph = (ceil_y - 0.14) - y_bot
            py_mid = y_bot + ph * 0.5
            b.add_box_e((0.034, ph, 0.120), (w_out + inward * 0.017, py_mid, pz), mat='dark_gunmetal', bevel=0.005, segments=2)
            for dz_flute in (-0.032, 0.0, 0.032):
                b.add_box_e((0.012, ph - 0.12, 0.012), (w_out + inward * 0.038, py_mid, pz + dz_flute),
                            mat='champagne_bronze', bevel=0.003, segments=1)

        # 5. Four High-Poly Sculpted Beveled Coffered Ceiling Luminaires per side (3 stairwell + 1 upper connector)
        for cz_lum in (-11.30, -16.00, -20.75):
            add_ceiling_coffer_luminaire(b, side * 19.40, ceil_y, cz_lum, width_x=0.74, len_z=1.76, cross_along_z=True)
        add_ceiling_coffer_luminaire(b, side * 16.25, ceil_y, -21.20, width_x=1.32, len_z=0.56, cross_along_z=False)

        # 6. High-Poly 3D Illuminated Stairwell Waypoint Plaque replacing paper-thin P2R_VIP_E/W_STAIR_WAYPOINT
        wx = side * 17.485
        n_face = -side
        b.add_box_e((0.032, 0.185, 0.44), (wx + n_face * 0.012, 1.935, -9.417), mat='dark_gunmetal', bevel=0.006, segments=2)
        b.add_box_e((0.022, 0.155, 0.41), (wx + n_face * 0.024, 1.935, -9.417), mat='champagne_bronze', bevel=0.005, segments=2)
        b.add_box_e((0.010, 0.172, 0.428), (wx + n_face * 0.004, 1.935, -9.417), mat='cyan_diode', bevel=0.002, segments=1)
        fx = wx + n_face * 0.036
        z_lo_s, z_hi_s = -9.605, -9.229
        y_lo_s, y_hi_s = 1.868, 2.002
        if n_face > 0:
            b.add_uv_quad_e((fx, y_lo_s, z_hi_s), (fx, y_lo_s, z_lo_s),
                            (fx, y_hi_s, z_lo_s), (fx, y_hi_s, z_hi_s), (1.0, 0.0, 0.0), mat='waypoint_face')
        else:
            b.add_uv_quad_e((fx, y_lo_s, z_lo_s), (fx, y_lo_s, z_hi_s),
                            (fx, y_hi_s, z_hi_s), (fx, y_hi_s, z_lo_s), (-1.0, 0.0, 0.0), mat='waypoint_face')

    return b.build(uv_scale=1.6)


# ===========================================================================
# 2. S3_TOUR_SPEAKER_STACK: Replaces SPK_W & SPK_E (0.90 x 2.10 x 0.80 m, +Z front)
# ===========================================================================
def build_tour_speaker_stack():
    b = HighPolyBuilder('S3_TOUR_SPEAKER_STACK')

    # Rubber isolation skids on floor (y = 0.00..0.035)
    for sx in (-0.34, 0.34):
        b.add_box_e((0.10, 0.035, 0.70), (sx, 0.0175, 0.0), mat='dark_gunmetal', bevel=0.008, segments=2)

    # ---- Lower Cabinet: Dual-18" Touring Reflex Subwoofer (y = 0.035..1.20 m) ----
    # Outer beveled polyurea shell walls framing a real recessed acoustic front chamber!
    b.add_box_e((0.90, 0.065, 0.78), (0.0, 0.068, -0.01), mat='polyurea', bevel=0.014, segments=3)
    b.add_box_e((0.90, 0.065, 0.78), (0.0, 1.168, -0.01), mat='polyurea', bevel=0.014, segments=3)
    b.add_box_e((0.068, 1.06, 0.78), (-0.416, 0.618, -0.01), mat='polyurea', bevel=0.014, segments=3)
    b.add_box_e((0.068, 1.06, 0.78), (0.416, 0.618, -0.01), mat='polyurea', bevel=0.014, segments=3)
    b.add_box_e((0.78, 1.06, 0.56), (0.0, 0.618, -0.12), mat='polyurea', bevel=0.010, segments=2)
    # Recessed matte-black front baffle board at z = +0.22 + central horizontal brace + corner bass-reflex ports
    b.add_box_e((0.76, 0.048, 0.14), (0.0, 0.618, 0.28), mat='polyurea', bevel=0.008, segments=2)
    for px in (-0.31, 0.31):
        for py in (0.14, 1.09):
            b.add_box_e((0.12, 0.055, 0.14), (px, py, 0.28), mat='dark_gunmetal', bevel=0.006, segments=2)

    # Two real 3D lathe-turned 18-inch subwoofer cones & rubber surrounds (y = 0.36 & y = 0.88)
    woofer_prof = [
        (0.000, 0.052), (0.048, 0.048), (0.078, 0.026),  # Spherical dust cap
        (0.115, 0.008), (0.165, 0.034), (0.192, 0.056),  # Deep carbon-kevlar cone
        (0.204, 0.072), (0.216, 0.074), (0.224, 0.058),  # Half-roll rubber surround
        (0.236, 0.062),                                  # Cast basket flange
    ]
    for wy in (0.36, 0.88):
        b.add_lathe_e(woofer_prof, (0.0, wy, 0.20), axis='Z', segs=36, mat='driver_cone', cap_start=False, cap_end=False)
        b.add_lathe_e([(0.236, 0.262), (0.252, 0.262)], (0.0, wy, 0.0), axis='Z', segs=36, mat='champagne_bronze', cap_start=False, cap_end=False)

    # Curved perforated hex-steel front grille (bowed forward to z = +0.398) + bronze trim rails
    n_arc = 14
    z_g0, y_g0, y_g1 = 0.355, 0.105, 1.132
    idx_g = b.slot('hex_grille')
    v_bot_row, v_top_row = [], []
    for k in range(n_arc + 1):
        u = k / n_arc
        gx = -0.375 + u * 0.750
        gz = z_g0 + 0.042 * math.sin(u * math.pi)
        v_bot_row.append(b.bm.verts.new(e2b(gx, y_g0, gz)))
        v_top_row.append(b.bm.verts.new(e2b(gx, y_g1, gz)))
    for k in range(n_arc):
        f = b.bm.faces.new([v_bot_row[k], v_bot_row[k + 1], v_top_row[k + 1], v_top_row[k]])
        f.material_index = idx_g
        f.smooth = True
        b.explicit_uvs.append((f, ((k / n_arc, 0.0), ((k + 1) / n_arc, 0.0), ((k + 1) / n_arc, 1.0), (k / n_arc, 1.0))))

    # Vertical champagne-bronze side grille retainers & touring side pocket handles
    for sx in (-1.0, 1.0):
        b.add_box_e((0.026, 1.04, 0.036), (sx * 0.382, 0.618, 0.365), mat='champagne_bronze', bevel=0.005, segments=2)
        for hy in (0.38, 0.86):
            # Recessed Penn-Elcom side pocket collar + steel bar grip
            b.add_box_e((0.022, 0.22, 0.16), (sx * 0.446, hy, -0.02), mat='dark_gunmetal', bevel=0.006, segments=2)
            b.add_cyl_e(0.013, 0.013, 0.14, (sx * 0.438, hy, -0.02), axis='Y', segs=14, mat='champagne_bronze')

    # ---- Mid-Stack Rigging Cradle & DSP Telemetry Bar (y = 1.20..1.26 m) ----
    b.add_box_e((0.88, 0.056, 0.76), (0.0, 1.228, -0.01), mat='dark_gunmetal', bevel=0.008, segments=2)
    b.add_box_e((0.68, 0.022, 0.028), (0.0, 1.228, 0.372), mat='champagne_bronze', bevel=0.004, segments=2)
    b.add_box_e((0.28, 0.010, 0.012), (0.0, 1.228, 0.386), mat='cyan_diode', bevel=0.0, segments=1)
    for sx in (-0.39, 0.39):
        b.add_box_e((0.065, 0.072, 0.12), (sx, 1.228, 0.32), mat='champagne_bronze', bevel=0.006, segments=2)

    # ---- Upper Cabinet: Sculpted Bi-Radial Horn & Coaxial Mid-High Top Box (y = 1.26..2.10 m) ----
    b.add_box_e((0.86, 0.058, 0.72), (0.0, 1.288, -0.02), mat='polyurea', bevel=0.012, segments=3)
    b.add_box_e((0.86, 0.058, 0.72), (0.0, 2.071, -0.02), mat='polyurea', bevel=0.012, segments=3)
    b.add_box_e((0.064, 0.74, 0.72), (-0.398, 1.68, -0.02), mat='polyurea', bevel=0.012, segments=3)
    b.add_box_e((0.064, 0.74, 0.72), (0.398, 1.68, -0.02), mat='polyurea', bevel=0.012, segments=3)
    b.add_box_e((0.74, 0.74, 0.50), (0.0, 1.68, -0.13), mat='polyurea', bevel=0.010, segments=2)

    # Lower 12" mid-bass driver (y = 1.48) + Upper flared bi-radial horn throat with bronze phase-plug bullet (y = 1.84)
    mid_prof = [(r * 0.72, z * 0.85) for r, z in woofer_prof]
    b.add_lathe_e(mid_prof, (0.0, 1.48, 0.16), axis='Z', segs=32, mat='driver_cone', cap_start=False, cap_end=False)
    b.add_lathe_e([(0.168, 0.213), (0.184, 0.213)], (0.0, 1.48, 0.0), axis='Z', segs=32, mat='champagne_bronze', cap_start=False, cap_end=False)

    # Sculpted bi-radial acoustic waveguide flare + outer bronze horn flange + central phase-plug bullet!
    horn_prof = [
        (0.032, 0.000), (0.046, 0.045), (0.078, 0.095), (0.135, 0.145), (0.205, 0.185), (0.235, 0.195), (0.268, 0.196),
    ]
    b.add_lathe_e(horn_prof, (0.0, 1.84, 0.145), axis='Z', segs=36, mat='dark_gunmetal', cap_start=True, cap_end=False)
    b.add_lathe_e([(0.232, 0.340), (0.258, 0.343)], (0.0, 1.84, 0.0), axis='Z', segs=36, mat='champagne_bronze', cap_start=False, cap_end=False)
    plug_prof = [
        (0.000, 0.155), (0.016, 0.145), (0.034, 0.105), (0.042, 0.045), (0.036, 0.000),
    ]
    b.add_lathe_e(plug_prof, (0.0, 1.84, 0.155), axis='Z', segs=28, mat='champagne_bronze', cap_start=False, cap_end=False)
    # Acoustic dispersion fins across the waveguide mouth
    for dy_f in (-0.065, 0.065):
        b.add_box_e((0.44, 0.012, 0.085), (0.0, 1.84 + dy_f, 0.30), mat='champagne_bronze', bevel=0.003, segments=1)

    # Upper protective lower-half hex grille over the 12" mid-bass driver (leaving the upper bronze waveguide proudly visible!)
    v_ub, v_ut = [], []
    for k in range(n_arc + 1):
        u = k / n_arc
        gx = -0.355 + u * 0.710
        gz = 0.325 + 0.036 * math.sin(u * math.pi)
        v_ub.append(b.bm.verts.new(e2b(gx, 1.315, gz)))
        v_ut.append(b.bm.verts.new(e2b(gx, 1.645, gz)))
    for k in range(n_arc):
        f = b.bm.faces.new([v_ub[k], v_ub[k + 1], v_ut[k + 1], v_ub[k] if False else v_ut[k]])
        f.material_index = idx_g
        f.smooth = True
        b.explicit_uvs.append((f, ((k / n_arc, 0.0), ((k + 1) / n_arc, 0.0), ((k + 1) / n_arc, 0.5), (k / n_arc, 0.5))))
    b.add_box_e((0.73, 0.024, 0.038), (0.0, 1.652, 0.345), mat='champagne_bronze', bevel=0.005, segments=2)

    for sx in (-1.0, 1.0):
        b.add_box_e((0.024, 0.72, 0.034), (sx * 0.362, 1.68, 0.335), mat='champagne_bronze', bevel=0.004, segments=2)
        b.add_box_e((0.020, 0.20, 0.15), (sx * 0.426, 1.68, -0.02), mat='dark_gunmetal', bevel=0.005, segments=2)
        b.add_cyl_e(0.012, 0.012, 0.13, (sx * 0.418, 1.68, -0.02), axis='Y', segs=14, mat='champagne_bronze')

    return b.build(uv_scale=1.8)


# ===========================================================================
# 3. S3_VIP_LOUNGE_CHAIR: Fluted Oxblood-Leather & Champagne-Bronze Barrel Chair (+Z front)
# ===========================================================================
def build_vip_lounge_chair():
    b = HighPolyBuilder('S3_VIP_LOUNGE_CHAIR')

    # Lathe-turned heavy brushed champagne-bronze swivel trumpet base (y = 0.00..0.34)
    base_prof = [
        (0.248, 0.000), (0.252, 0.014), (0.222, 0.032), (0.102, 0.068),
        (0.048, 0.125), (0.044, 0.288), (0.155, 0.334), (0.238, 0.352), (0.000, 0.354),
    ]
    b.add_lathe_e(base_prof, (0.0, 0.0, 0.0), axis='Y', segs=40, mat='champagne_bronze')
    b.add_cyl_e(0.052, 0.052, 0.036, (0.0, 0.185, 0.0), axis='Y', segs=28, mat='dark_gunmetal')

    # Molded dark-gunmetal & champagne-bronze under-seat cradle + plump cloth-crowned oxblood seat cushion (y = 0.345..0.456)
    b.add_lathe_e([
        (0.232, 0.345), (0.268, 0.362), (0.278, 0.382), (0.262, 0.392),
    ], (0.0, 0.0, 0.012), axis='Y', segs=40, mat='dark_gunmetal', cap_start=False, cap_end=False)
    b.add_lathe_e([
        (0.274, 0.372), (0.281, 0.377), (0.281, 0.385), (0.274, 0.389),
    ], (0.0, 0.0, 0.012), axis='Y', segs=40, mat='champagne_bronze', cap_start=False, cap_end=False)

    # High-poly sculpted seat cushion with sit-compression dimple + 3D perimeter leather welt ring
    seat_prof = [
        (0.000, 0.374), (0.238, 0.374), (0.268, 0.388), (0.278, 0.412),
        (0.272, 0.432), (0.252, 0.444), (0.195, 0.452), (0.105, 0.450), (0.000, 0.446),
    ]
    b.add_lathe_e(seat_prof, (0.0, 0.0, 0.016), axis='Y', segs=44, mat='oxblood_leather')
    welt_seat = [(math.cos(2.0 * math.pi * k / 40) * 0.264, 0.438, 0.016 + math.sin(2.0 * math.pi * k / 40) * 0.264) for k in range(41)]
    b.add_swept_tube_e(welt_seat, radius=0.0042, ring_segs=8, mat='antique_bronze', cap_ends=False)

    # Curved wrap-around 13-channel vertically fluted oxblood-leather barrel backrest with 180° rolled crest!
    n_flutes = 13
    arc_deg = 228.0
    half_rad = math.radians(arc_deg * 0.5)
    segs_flute = 8
    total_s = n_flutes * segs_flute  # 104 circumferential segments!
    n_v_in = 12
    n_v_out = 9
    idx_l = b.slot('oxblood_leather')
    idx_g = b.slot('dark_gunmetal')

    def chair_crest_y(th_val):
        front_taper = 1.0 - 0.27 * ((abs(th_val) / half_rad) ** 2.0)
        return 0.38 + (0.832 - 0.38) * front_taper

    prof_rows = []
    crest_welt_pts = []
    tot_rows = n_v_in + n_v_out
    for ir in range(tot_rows + 1):
        row_v = []
        row_uv = []
        for iseg in range(total_s + 1):
            u = iseg / total_s
            th = -half_rad + u * (2.0 * half_rad)
            end_soft = math.sin(math.pi * min(0.999, max(0.001, 0.03 + 0.94 * u))) ** 0.20
            y_top_here = chair_crest_y(th)
            flute_raw = abs(math.sin(u * n_flutes * math.pi))
            flute_arch = (flute_raw ** 0.66) * end_soft

            if ir <= n_v_in:
                tf = ir / n_v_in
                if tf < 0.80:
                    st = tf / 0.80
                    yy = 0.372 + st * ((y_top_here - 0.030) - 0.372)
                    lumbar = -0.012 * math.sin(math.pi * (st ** 0.8))
                    rr = 0.232 + lumbar + 0.020 * (st ** 1.4) - 0.022 * flute_arch * math.sin(math.pi * min(1.0, st * 0.92 + 0.06))
                else:
                    rc = (tf - 0.80) / 0.20
                    ang_c = rc * (math.pi * 0.5)
                    yy = (y_top_here - 0.030) + 0.030 * math.sin(ang_c)
                    rr = 0.252 + 0.034 * (1.0 - math.cos(ang_c)) - 0.010 * flute_arch * (1.0 - rc)
                v_uv = tf * 1.1
            else:
                tf_o = (ir - n_v_in) / n_v_out
                if tf_o < 0.22:
                    rc2 = tf_o / 0.22
                    ang_c2 = rc2 * (math.pi * 0.5)
                    yy = y_top_here - 0.026 * (1.0 - math.cos(ang_c2))
                    rr = 0.286 + 0.016 * math.sin(ang_c2) * end_soft
                else:
                    so = (tf_o - 0.22) / 0.78
                    yy = (y_top_here - 0.026) * (1.0 - so) + 0.358 * so
                    belly = math.sin(math.pi * min(1.0, so * 0.85 + 0.12))
                    rr = 0.298 + 0.014 * belly * end_soft - 0.030 * (so ** 1.8)
                v_uv = 1.1 + tf_o * 1.0

            px, pz = math.sin(th) * rr, -math.cos(th) * rr
            row_v.append(b.bm.verts.new(e2b(px, yy, pz)))
            row_uv.append((u * 3.2, v_uv))
            if ir == n_v_in and iseg % 2 == 0:
                crest_welt_pts.append((math.sin(th) * (rr + 0.002), yy + 0.003, -math.cos(th) * (rr + 0.002)))
        prof_rows.append((row_v, row_uv))

    for ir in range(tot_rows):
        rv0, ruv0 = prof_rows[ir]
        rv1, ruv1 = prof_rows[ir + 1]
        for iseg in range(total_s):
            f = b.bm.faces.new([rv0[iseg], rv1[iseg], rv1[iseg + 1], rv0[iseg + 1]])
            f.material_index = idx_l
            f.smooth = True
            b.explicit_uvs.append((f, (ruv0[iseg], ruv1[iseg], ruv1[iseg + 1], ruv0[iseg + 1])))

    rv_in0 = prof_rows[0][0]
    rv_out_end = prof_rows[-1][0]
    for iseg in range(total_s):
        fb = b.bm.faces.new([rv_in0[iseg], rv_in0[iseg + 1], rv_out_end[iseg + 1], rv_out_end[iseg]])
        fb.material_index = idx_g
    for end_s, flip_c in ((0, False), (total_s, True)):
        for k_c in range(n_v_out):
            in_i0 = max(0, n_v_in - int(round(k_c * n_v_in / n_v_out)))
            in_i1 = max(0, n_v_in - int(round((k_c + 1) * n_v_in / n_v_out)))
            vo0 = prof_rows[n_v_in + k_c][0][end_s]
            vo1 = prof_rows[n_v_in + k_c + 1][0][end_s]
            vi0 = prof_rows[in_i0][0][end_s]
            vi1 = prof_rows[in_i1][0][end_s]
            verts_c = [vi0, vo0, vo1, vi1] if not flip_c else [vi0, vi1, vo1, vo0]
            uniq = []
            for vv in verts_c:
                if vv not in uniq:
                    uniq.append(vv)
            if len(uniq) >= 3:
                fc = b.bm.faces.new(uniq)
                fc.material_index = idx_l
                fc.smooth = True

    b.add_swept_tube_e(crest_welt_pts, radius=0.0038, ring_segs=8, mat='antique_bronze', cap_ends=True)

    hoop_pts = []
    for k in range(33):
        th = -half_rad * 0.94 + (k / 32.0) * (2.0 * half_rad * 0.94)
        hoop_pts.append((math.sin(th) * 0.312, 0.585 - 0.06 * ((abs(th) / half_rad) ** 2.0), -math.cos(th) * 0.312))
    b.add_swept_tube_e(hoop_pts, radius=0.012, ring_segs=14, mat='champagne_bronze')
    for th_deg in (-58.0, 0.0, 58.0):
        th = math.radians(th_deg)
        rib_pts = [
            (math.sin(th) * 0.258, 0.362, -math.cos(th) * 0.258),
            (math.sin(th) * 0.306, 0.445, -math.cos(th) * 0.306),
            (math.sin(th) * 0.312, 0.585, -math.cos(th) * 0.312),
        ]
        b.add_swept_tube_e(rib_pts, radius=0.010, ring_segs=12, mat='champagne_bronze')

    return b.build(uv_scale=2.2)


# ===========================================================================
# 4. S3_VIP_LOUNGE_TABLE: Honed-Obsidian & Bronze Cocktail Table + Fluted Crystal Lamp
# ===========================================================================
def build_vip_lounge_table():
    b = HighPolyBuilder('S3_VIP_LOUNGE_TABLE')

    # Tiered heavy honed-obsidian & brushed-bronze pedestal base + column (y = 0.00..0.525)
    b.add_cyl_e(0.225, 0.215, 0.028, (0.0, 0.014, 0.0), axis='Y', segs=36, mat='antique_bronze')
    b.add_cyl_e(0.195, 0.180, 0.036, (0.0, 0.046, 0.0), axis='Y', segs=36, mat='obsidian_stone')
    b.add_cyl_e(0.056, 0.048, 0.44, (0.0, 0.284, 0.0), axis='Y', segs=28, mat='dark_gunmetal')
    # Six vertical champagne-bronze architectural fins around central column
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        b.add_box_e((0.014, 0.40, 0.038), (math.sin(a) * 0.058, 0.285, math.cos(a) * 0.058),
                    rot_e=(0.0, a, 0.0), mat='champagne_bronze', bevel=0.003, segments=2)

    # Spider under-plate + warm under-table halo + honed obsidian-marble tabletop (Ø 0.68 m, y = 0.525..0.572)
    b.add_cyl_e(0.22, 0.10, 0.026, (0.0, 0.512, 0.0), axis='Y', segs=32, mat='champagne_bronze')
    b.add_cyl_e(0.28, 0.28, 0.010, (0.0, 0.526, 0.0), axis='Y', segs=36, mat='rail_led')
    b.add_cyl_e(0.340, 0.340, 0.034, (0.0, 0.546, 0.0), axis='Y', segs=44, mat='obsidian_stone')
    # Raised beveled brushed champagne-bronze gallery tray rim around tabletop (r = 0.348)
    rim_prof = [
        (0.330, 0.528), (0.348, 0.532), (0.350, 0.572), (0.338, 0.575), (0.334, 0.562),
    ]
    b.add_lathe_e(rim_prof, (0.0, 0.0, 0.0), axis='Y', segs=44, mat='champagne_bronze')

    # Luxury Cordless Fluted Warm-Crystal Table Lamp centered on tabletop (y = 0.563..0.800)
    lamp_base_prof = [
        (0.068, 0.563), (0.066, 0.578), (0.046, 0.596), (0.022, 0.618), (0.020, 0.665), (0.054, 0.676),
    ]
    b.add_lathe_e(lamp_base_prof, (0.0, 0.0, 0.0), axis='Y', segs=28, mat='champagne_bronze')
    b.add_fluted_tube_e(radius=0.056, flute_amp=0.004, n_flutes=24, height=0.098,
                        center_e=(0.0, 0.726, 0.0), segs_per_flute=3, mat='fluted_crystal')
    lamp_cap_prof = [
        (0.062, 0.774), (0.064, 0.784), (0.042, 0.796), (0.012, 0.801), (0.000, 0.802),
    ]
    b.add_lathe_e(lamp_cap_prof, (0.0, 0.0, 0.0), axis='Y', segs=28, mat='champagne_bronze')

    return b.build(uv_scale=2.2)


# ===========================================================================
# 5. S3_LUXURY_PLANTER: Fluted Dark-Bronze & Basalt Planter + Warm Uplight + 3D Fronds
# ===========================================================================
def build_luxury_planter():
    b = HighPolyBuilder('S3_LUXURY_PLANTER')

    # Stepped antique-bronze recessed shadow plinth (y = 0.00..0.055)
    b.add_cyl_e(0.215, 0.225, 0.055, (0.0, 0.0275, 0.0), axis='Y', segs=36, mat='antique_bronze')
    # Tapered 24-flute honed-obsidian / dark-gunmetal architectural planter body (y = 0.055..0.555)
    n_fl = 24
    segs_tot = n_fl * 3
    n_v = 6
    idx_body = b.slot('dark_gunmetal')
    rings = []
    for iv in range(n_v + 1):
        tv = iv / n_v
        yy = 0.055 + tv * 0.500
        r_base = 0.215 + 0.036 * (tv ** 0.85)
        ring = []
        for s in range(segs_tot):
            a = 2.0 * math.pi * s / segs_tot
            r = r_base + 0.0055 * math.cos(n_fl * a)
            ring.append(b.bm.verts.new(e2b(math.cos(a) * r, yy, math.sin(a) * r)))
        rings.append(ring)
    for iv in range(n_v):
        for s in range(segs_tot):
            sn = (s + 1) % segs_tot
            f = b.bm.faces.new([rings[iv][s], rings[iv][sn], rings[iv + 1][sn], rings[iv + 1][s]])
            f.material_index = idx_body
            f.smooth = True

    # Champagne-bronze waist band & sculpted upper rim collar + thin recessed perimeter warm-LED ring around dark volcanic soil!
    b.add_cyl_e(0.240, 0.242, 0.018, (0.0, 0.24, 0.0), axis='Y', segs=36, mat='champagne_bronze')
    collar_prof = [
        (0.250, 0.545), (0.264, 0.558), (0.264, 0.582), (0.232, 0.585), (0.218, 0.565), (0.218, 0.535),
    ]
    b.add_lathe_e(collar_prof, (0.0, 0.0, 0.0), axis='Y', segs=40, mat='champagne_bronze', cap_start=False, cap_end=False)
    # Open hollow 10 mm perimeter warm-amber ring tucked inside rim (NOT a solid white disc!)
    b.add_lathe_e([(0.206, 0.550), (0.218, 0.558)], (0.0, 0.0, 0.0), axis='Y', segs=40, mat='rail_led', cap_start=False, cap_end=False)
    # Dark volcanic basalt soil bed filling the entire center r in [0..0.208] at y = 0.550
    b.add_cyl_e(0.208, 0.208, 0.020, (0.0, 0.540, 0.0), axis='Y', segs=36, mat='obsidian_stone')

    # 21 Sculpted 3D V-pleated arched botanical fronds in 3 natural radial tiers (y = 0.54..1.28 m)
    idx_leaf = b.slot('botanical_leaf')
    idx_stem = b.slot('antique_bronze')
    tiers = [
        # (count, base_r, top_y, max_r, max_half_w, droop, phase_deg)
        (6, 0.030, 1.275, 0.215, 0.062, 0.045, 0.0),
        (7, 0.055, 1.125, 0.315, 0.070, 0.075, 25.7),
        (8, 0.080, 0.945, 0.375, 0.068, 0.105, 11.2),
    ]
    for count, r0, y_peak, r_max, half_w, droop, ph_deg in tiers:
        for k in range(count):
            az = math.radians(ph_deg + k * (360.0 / count) + 7.5 * math.sin(k * 2.3))
            ca, sa = math.cos(az), math.sin(az)
            tx, tz = -sa, ca  # lateral width tangent
            # Cylindrical petiole stem from soil (0.54) to lamina base (t=0.24)
            stem_pts = []
            for st in (0.0, 0.12, 0.26):
                rr = r0 + (r_max - r0) * (st ** 0.92)
                yy = 0.542 + (y_peak - 0.542) * (1.0 - (1.0 - st) ** 1.75)
                stem_pts.append((ca * rr, yy, sa * rr))
            b.add_swept_tube_e(stem_pts, radius=0.0065, ring_segs=6, mat='botanical_leaf', cap_ends=False)

            # Sculpted 3-row V-section pleated leaf blade (left margin, raised midrib, right margin)
            n_seg = 9
            left_v, mid_v, right_v = [], [], []
            for s in range(n_seg + 1):
                u = s / n_seg
                t = 0.20 + u * 0.80
                rr = r0 + (r_max - r0) * (t ** 0.90)
                yy = 0.542 + (y_peak - 0.542) * (1.0 - (1.0 - t) ** 1.72) - droop * (u ** 2.6)
                # Natural lanceolate width envelope (tapers cleanly to a sharp tip!)
                w_env = math.sin(min(1.0, u * 1.12) * math.pi) ** 0.72 * (1.0 - 0.88 * (u ** 3.2))
                w = max(0.002, half_w * w_env)
                v_pleat = 0.014 * w_env  # 3D V-fold depth so side-light catches both halves!
                twist = 0.14 * math.sin(k * 1.7) * u
                mid_v.append(b.bm.verts.new(e2b(ca * rr, yy + v_pleat, sa * rr)))
                left_v.append(b.bm.verts.new(e2b(ca * rr - tx * w, yy - twist * w, sa * rr - tz * w)))
                right_v.append(b.bm.verts.new(e2b(ca * rr + tx * w, yy + twist * w, sa * rr + tz * w)))

            for s in range(n_seg):
                v0, v1 = s / n_seg, (s + 1) / n_seg
                fl = b.bm.faces.new([left_v[s], mid_v[s], mid_v[s + 1], left_v[s + 1]])
                fl.material_index = idx_leaf
                fl.smooth = True
                b.explicit_uvs.append((fl, ((0.0, v0), (0.5, v0), (0.5, v1), (0.0, v1))))
                fr = b.bm.faces.new([mid_v[s], right_v[s], right_v[s + 1], mid_v[s + 1]])
                fr.material_index = idx_leaf
                fr.smooth = True
                b.explicit_uvs.append((fr, ((0.5, v0), (1.0, v0), (1.0, v1), (0.5, v1))))

    return b.build(uv_scale=2.0)


# ===========================================================================
# 6. S3_CEIL_DOWNLIGHT_POD: Replaces CEIL_L_01..06 (local y in [-0.562..-0.514])
# ===========================================================================
def build_ceil_downlight_pod():
    b = HighPolyBuilder('S3_CEIL_DOWNLIGHT_POD')
    y_ceil = -0.520  # Exact local ceiling plane of CEIL_L_01..06!
    # Beveled dark-gunmetal & champagne-bronze architectural 2x2 quad-cell downlight bezel (0.44 x 0.44 m)
    b.add_box_e((0.44, 0.028, 0.44), (0.0, y_ceil - 0.010, 0.0), mat='dark_gunmetal', bevel=0.007, segments=2)
    b.add_box_e((0.39, 0.018, 0.39), (0.0, y_ceil - 0.024, 0.0), mat='champagne_bronze', bevel=0.005, segments=2)
    b.add_box_e((0.34, 0.016, 0.34), (0.0, y_ceil - 0.020, 0.0), mat='dark_gunmetal', bevel=0.004, segments=2)
    # 4 lathe-turned champagne-bronze parabolic reflector cones + warm silk-opal lenses
    cone_prof = [
        (0.068, y_ceil - 0.032), (0.062, y_ceil - 0.024), (0.048, y_ceil - 0.012), (0.000, y_ceil - 0.010),
    ]
    for dx in (-0.088, 0.088):
        for dz in (-0.088, 0.088):
            b.add_lathe_e(cone_prof, (dx, 0.0, dz), axis='Y', segs=24, mat='champagne_bronze', cap_start=False, cap_end=False)
            b.add_cyl_e(0.044, 0.044, 0.008, (dx, y_ceil - 0.014, dz), axis='Y', segs=24, mat='warm_opal')
    # Central subtle cyan telemetry pin
    b.add_cyl_e(0.012, 0.012, 0.008, (0.0, y_ceil - 0.030, 0.0), axis='Y', segs=16, mat='cyan_diode')
    return b.build(uv_scale=2.4)


objs = [
    build_stairwell_architecture(),
    build_tour_speaker_stack(),
    build_vip_lounge_chair(),
    build_vip_lounge_table(),
    build_luxury_planter(),
    build_ceil_downlight_pod(),
]

# Move local-origin reusable prop templates below the floor in the .blend ONLY?
# NO! Keep all 6 objects at (0,0,0) in the GLB, because:
# - `STEP3_STAIRWELL_ARCH` is instantiated directly in world space;
# - The 5 `S3_*` prop meshes are loaded by individual mesh GUID via `loadFixtureMeshes` (never scene-instantiated)!
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format='GLB',
    use_selection=True,
    export_yup=True,
    export_apply=True,
    export_texcoords=True,
    export_normals=True,
    export_tangents=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
)


def orthogonalize_tangents(path):
    data = bytearray(path.read_bytes())
    json_len = struct.unpack_from('<I', data, 12)[0]
    model = json.loads(data[20:20 + json_len])
    bin_off = 28 + json_len

    def accessor(index, comps):
        e = model['accessors'][index]
        v = model['bufferViews'][e['bufferView']]
        off = bin_off + v.get('byteOffset', 0) + e.get('byteOffset', 0)
        return np.ndarray((e['count'], comps), dtype='<f4', buffer=data,
                          offset=off, strides=(v.get('byteStride', comps * 4), 4))

    for mesh in model.get('meshes', []):
        for prim in mesh.get('primitives', []):
            attrs = prim.get('attributes', {})
            if 'TANGENT' not in attrs or 'NORMAL' not in attrs:
                continue
            n = accessor(attrs['NORMAL'], 3)
            t = accessor(attrs['TANGENT'], 4)
            proj = t[:, :3] - n * (n * t[:, :3]).sum(axis=1, keepdims=True)
            empty = np.linalg.norm(proj, axis=1) < 1e-5
            if np.any(empty):
                f = n[empty]
                proj[empty] = np.cross(f, np.eye(3)[abs(f).argmin(axis=1)])
            t[:, :3] = proj / np.linalg.norm(proj, axis=1, keepdims=True)
            t[:, 3] = np.where(t[:, 3] < 0, -1.0, 1.0)
    path.write_bytes(data)


orthogonalize_tangents(OUT_GLB)

# Render close-up Blender Eevee beauty inspection turntable sheet of our new high-poly props & sconce!
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
world_b = bpy.data.worlds.new('StudioWorld')
scene.world = world_b
world_b.use_nodes = True
bg = world_b.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.018, 0.022, 0.030, 1.0)
bg.inputs[1].default_value = 0.85

# Arrange prop showcase line-up strictly AFTER GLB export for inspection render
objs[0].hide_render = True
showcase_offsets = [
    (objs[1], (-1.65, 0.0, 0.0)),   # Tour speaker stack
    (objs[2], (-0.42, -0.15, 0.0)), # VIP lounge chair
    (objs[3], (0.48, 0.0, 0.0)),    # VIP lounge table + cordless lamp
    (objs[4], (1.42, 0.0, 0.0)),    # Luxury planter
    (objs[5], (0.48, 0.0, 2.25)),   # Ceiling downlight pod above
]
for o, loc in showcase_offsets:
    o.location = loc

for l_name, loc, energy, col in (
    ('KeyWarm', (2.6, -3.4, 2.8), 260.0, (1.0, 0.82, 0.62)),
    ('RimCyan', (-2.8, -2.2, 2.2), 180.0, (0.28, 0.78, 1.0)),
    ('TopFill', (0.0, -1.8, 3.6), 110.0, (0.95, 0.90, 0.85)),
):
    ld = bpy.data.lights.new(l_name, type='AREA')
    ld.energy = energy
    ld.color = col
    ld.size = 2.2
    lo = bpy.data.objects.new(l_name, ld)
    lo.location = loc
    direction = Vector((0.0, 0.0, 0.9)) - Vector(loc)
    lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    collection.objects.link(lo)

cam_d = bpy.data.cameras.new('ShowcaseCam')
cam_d.lens = 42
cam_o = bpy.data.objects.new('ShowcaseCam', cam_d)
cam_o.location = (0.15, -4.35, 1.32)
cam_o.rotation_euler = (Vector((-0.05, 0.0, 0.95)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
collection.objects.link(cam_o)
scene.camera = cam_o
scene.render.filepath = str(RENDER_DIR / 'step3_props_showcase.png')
bpy.ops.render.render(write_still=True)

# Second render: close-up of West stairwell high-poly fluted sconce, handrail & ceiling coffer
for o, _ in showcase_offsets:
    o.hide_render = True
objs[0].hide_render = False
cam_o.location = (-18.45, 9.85, 2.15)  # Engine (-18.45, 2.15, -9.85) looking toward West outer wall (-20.9, 3.6, -15.5)
cam_o.rotation_euler = (Vector((-20.4, 15.2, 3.85)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = str(RENDER_DIR / 'step3_stairwell_closeup.png')
bpy.ops.render.render(write_still=True)

stats = {}
total_tris = 0
for o in objs:
    o.location = (0.0, 0.0, 0.0)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    tris = len(bm.faces)
    total_tris += tris
    bm.free()
    bb = [Vector(c) for c in o.bound_box]
    stats[o.name] = {
        'tris': tris,
        'materials': len(o.data.materials),
        'engineBoundsM': {
            'x': [round(min(p.x for p in bb), 3), round(max(p.x for p in bb), 3)],
            'y': [round(min(p.z for p in bb), 3), round(max(p.z for p in bb), 3)],
            'z': [round(min(-p.y for p in bb), 3), round(max(-p.y for p in bb), 3)],
        },
    }

(ROOT / 'step3-stats.json').write_text(json.dumps({'totalTris': total_tris, 'objects': stats}, indent=2))
print('STEP3_HIGHPOLY_OK', json.dumps({'totalTris': total_tris, 'objects': stats, 'glbBytes': OUT_GLB.stat().st_size}, indent=2))
