#!/usr/bin/env python3
"""
Step 4 High-Poly Mimetic Architectural Water Curtain Wall (吧台前立面真实拟态水帘墙):
  Replaces the flat 60-vertex blue backing (`Cobalt kiln cast modules`), subpixel bubble tank,
  and plain retainers on the East Bar Counter (`y in [0.272..0.918 m]`, 4-segment mitered run
  `L = 12.920 m` along `pdr-bar-footprint.json` stations) while keeping the outer 8 mm low-iron
  glass (`Y-layer clear glazing`), stainless guest countertop, copper kickplate, and 6 bar stools
  100% intact.

  Authored High-Poly Meshes in World Coordinates:
    1. `BW_FLUTED_STONE_BACKING`:
       Sculpted dark volcanic obsidian / split-basalt vertical fluted weir wall (~496 real 3D
       scalloped flutes + horizontal slate cleavage micro-ledges, wet-darkened layered PBR).
    2. `BW_WEIR_AND_TROUGH`:
       Precision brushed-stainless top laminar overflow weir slot (`y = 0.904..0.918 m`),
       recessed top sapphire-cyan grazing optical lens bar, submerged basalt catch trough,
       and bay-aligned bottom warm champagne-amber waterproof uplight lenses.
    3. `BW_BRONZE_MULLIONS`:
       Stepped brushed champagne-bronze upper/lower architectural glazing channels + 9 triple-stepped
       vertical mullions & mitered corner posts with dark gunmetal shadow reveals & EPDM gaskets.
    4. `BW_MIMETIC_WATER_CURTAIN`:
       Dense 3D undulating falling liquid sheet (`520 x 44` grid -> ~45,760 tris) with convex top
       weir meniscus, sculpted Plateau-Rayleigh vertical rivulet cords, cleavage crest swells,
       and baked 1024x1024 seamless Kapitza asymmetric roll-wave normal & flow/thickness maps.
    5. `BW_PLUNGE_POOL`:
       3D standing catch-basin water body with turbulent curtain-impact depression, front glass
       capillary meniscus, and aerated micro-foam zone.
    6. `BW_CAUSTIC_SKIRT`:
       Feathered floor receiver strip (`y = 0.0195 m`, `d = 0.072..0.500 m`) for subtle refracted
       water-curtain caustics in front of the copper plinth.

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
from mathutils import Vector

ROOT = pathlib.Path(__file__).resolve().parent
PROJECT = ROOT.parent.parent
OUT_BLEND = ROOT / 'PDR-Step4-Bar-Waterfall.blend'
OUT_GLB = PROJECT / 'assets' / 'PDR-Step4-Bar-Waterfall.glb'
RENDER_DIR = ROOT / 'renders'
TEX_DIR = ROOT / 'textures'
RENDER_DIR.mkdir(parents=True, exist_ok=True)
TEX_DIR.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
collection = bpy.data.collections.new('PDR_Step4_BarWaterfall')
scene.collection.children.link(collection)

# Exact 5 bar stations from assets/pdr-bar-footprint.json
STATIONS = [
    (10.035, -13.70),
    (9.715, -8.98),
    (10.035, -4.26),
    (10.340, -3.78),
    (13.230, -3.78),
]


def build_segments():
    segs = []
    for i in range(len(STATIONS) - 1):
        x0, z0 = STATIONS[i]
        x1, z1 = STATIONS[i + 1]
        length = math.hypot(x1 - x0, z1 - z0)
        tx = (x1 - x0) / length
        tz = (z1 - z0) / length
        # Outward normal toward guest foyer (-X on long front, +Z on south return)
        nx, nz = -tz, tx
        segs.append({
            'idx': i,
            'x0': x0, 'z0': z0,
            'x1': x1, 'z1': z1,
            'tx': tx, 'tz': tz,
            'nx': nx, 'nz': nz,
            'length': length,
        })
    chain = 0.0
    for i, s in enumerate(segs):
        p = segs[i - 1] if i > 0 else s
        n = segs[i + 1] if i + 1 < len(segs) else s
        d0 = 1.0 + p['nx'] * s['nx'] + p['nz'] * s['nz']
        d1 = 1.0 + s['nx'] * n['nx'] + s['nz'] * n['nz']
        s['m0'] = ((p['nx'] + s['nx']) / d0, (p['nz'] + s['nz']) / d0)
        s['m1'] = ((s['nx'] + n['nx']) / d1, (s['nz'] + n['nz']) / d1)
        s['u0'] = chain
        chain += s['length']
        s['u1'] = chain
    return segs, chain


SEGMENTS, TOTAL_LEN = build_segments()

# Mullion fractional split points per segment:
# Seg 0 (4.731m): 3 bays (~1.577m), Seg 1 (4.731m): 3 bays (~1.577m),
# Seg 2 (0.569m chamfer): 1 bay, Seg 3 (2.890m return): 2 bays (~1.445m)
SEG_BAY_SPLITS = [
    [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0],
    [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0],
    [0.0, 1.0],
    [0.0, 0.5, 1.0],
]


def e2b(xe, ye, ze):
    return (float(xe), float(-ze), float(ye))


def seg_point_e(seg, frac, d, y):
    u_local = frac * seg['length']
    mx = (1.0 - frac) * seg['m0'][0] + frac * seg['m1'][0]
    mz = (1.0 - frac) * seg['m0'][1] + frac * seg['m1'][1]
    xe = seg['x0'] + u_local * seg['tx'] + d * mx
    ze = seg['z0'] + u_local * seg['tz'] + d * mz
    return (xe, y, ze)


def seg_point_b(seg, frac, d, y):
    xe, ye, ze = seg_point_e(seg, frac, d, y)
    return e2b(xe, ye, ze)


def all_mullion_stations():
    """Return unique ordered list of (seg_idx, frac, u_global_m, is_bend) for all 9 mullions/posts."""
    out = []
    for s_idx, splits in enumerate(SEG_BAY_SPLITS):
        seg = SEGMENTS[s_idx]
        for k, f in enumerate(splits):
            if s_idx > 0 and k == 0:
                continue
            is_bend = (f == 0.0 or f == 1.0)
            out.append((s_idx, f, seg['u0'] + f * seg['length'], is_bend))
    return out


MULLIONS = all_mullion_stations()


# ---------------------------------------------------------------------------
# Periodic Noise & Hydrodynamic Texture Synthesis (Layered PBR + Fluid Maps)
# ---------------------------------------------------------------------------
def tileable_fbm(h, w, freq_y, freq_x, octaves=4, seed=17):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    yy = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)[None, :]
    for o in range(octaves):
        fy = max(1, int(round(freq_y * (2 ** o))))
        fx = max(1, int(round(freq_x * (2 ** o))))
        grid = rng.standard_normal((fy, fx)).astype(np.float32)
        # Bicubic-like cosine interpolation on periodic integer lattice
        gy = yy * fy
        gx = xx * fx
        iy0 = np.floor(gy).astype(np.int32) % fy
        ix0 = np.floor(gx).astype(np.int32) % fx
        iy1 = (iy0 + 1) % fy
        ix1 = (ix0 + 1) % fx
        ty = gy - np.floor(gy)
        tx = gx - np.floor(gx)
        sy = ty * ty * (3.0 - 2.0 * ty)
        sx = tx * tx * (3.0 - 2.0 * tx)
        v00 = grid[iy0, ix0]
        v10 = grid[iy0, ix1]
        v01 = grid[iy1, ix0]
        v11 = grid[iy1, ix1]
        val = (v00 * (1.0 - sx) + v10 * sx) * (1.0 - sy) + (v01 * (1.0 - sx) + v11 * sx) * sy
        acc += val * amp
        norm += amp
        amp *= 0.5
    acc /= max(norm, 1e-6)
    return acc


def save_and_pack_image(name, rgba_u8, non_color=False):
    h, w, c = rgba_u8.shape
    if c == 3:
        alpha = np.full((h, w, 1), 255, dtype=np.uint8)
        rgba_u8 = np.concatenate([rgba_u8, alpha], axis=2)
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    flipped = np.flipud(rgba_u8).astype(np.float32) / 255.0
    img.pixels.foreach_set(flipped.ravel())
    img.filepath_raw = str(TEX_DIR / f'{name}.png')
    img.file_format = 'PNG'
    img.save()
    img.pack()
    return img


def height_to_normal_u8(h_f32, strength_x=2.5, strength_y=2.5):
    dx = (np.roll(h_f32, -1, axis=1) - np.roll(h_f32, 1, axis=1)) * 0.5 * strength_x
    dy = (np.roll(h_f32, -1, axis=0) - np.roll(h_f32, 1, axis=0)) * 0.5 * strength_y
    nx = -dx
    ny = dy
    nz = np.ones_like(h_f32)
    inv = 1.0 / np.maximum(np.sqrt(nx * nx + ny * ny + nz * nz), 1e-6)
    r = np.clip((nx * inv * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    g = np.clip((ny * inv * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    b = np.clip((nz * inv * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return np.dstack([r, g, b])


def make_obsidian_slate_textures():
    """
    2048x1024 Layered PBR for Wet-Darkened Sculpted Fluted Black-Obsidian / Basalt Weir Wall:
      - U tiles once per 1.04 m (40 flutes of 26 mm each -> exact periodic alignment!)
      - V spans 0..1 across 0.646 m vertical drop
    """
    h, w = 1024, 2048
    v = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)[:, None]
    u = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)[None, :]

    # 40 scalloped flutes per tile -> crisp ridges at cos=1, concave water chutes at cos=-1
    flutes = 40.0
    phase = u * flutes * 2.0 * math.pi
    chute = 0.5 - 0.5 * np.cos(phase)  # 0 at ridge arris, 1 in deep concave water channel
    ridge_sharp = np.power(1.0 - chute, 2.2)

    # Natural horizontal split-slate cleavage steps & micro-fissures
    strata_coarse = tileable_fbm(h, w, freq_y=18, freq_x=6, octaves=4, seed=31)
    strata_fine = tileable_fbm(h, w, freq_y=64, freq_x=14, octaves=3, seed=73)
    grain = tileable_fbm(h, w, freq_y=128, freq_x=128, octaves=2, seed=109)

    # Terraced slate micro-ledges (causes real water sheet ripples!)
    stair = strata_coarse * 4.5
    ledge_h = (np.floor(stair) + np.clip((stair - np.floor(stair) - 0.65) / 0.35, 0.0, 1.0)) / 4.5

    height = ridge_sharp * 0.68 + ledge_h * 0.22 + strata_fine * 0.07 + grain * 0.03

    # Wet-darkening mask: concave chutes & lower splash zone stay saturated wet & glossy;
    # sharp raised slate arrises have slightly drier micro-matte mineral sheen
    wet_mask = np.clip(chute * 0.85 + 0.22 + strata_coarse * 0.12 + (1.0 - v) * 0.18, 0.0, 1.0)

    # Base color: deep charcoal-obsidian basalt (darkens 45% when wet, subtle cool mineral veins)
    vein = np.clip(tileable_fbm(h, w, freq_y=10, freq_x=22, octaves=3, seed=55) * 1.4, -1.0, 1.0)
    quartz = np.power(np.clip(grain * 1.35, 0.0, 1.0), 4.0) * (1.0 - wet_mask * 0.5)

    dry_rgb = np.stack([
        28.0 + vein * 5.0 + quartz * 34.0,
        32.0 + vein * 6.0 + quartz * 36.0,
        39.0 + vein * 8.0 + quartz * 40.0,
    ], axis=-1)
    wet_rgb = np.stack([
        10.0 + vein * 2.5,
        14.0 + vein * 3.5,
        20.0 + vein * 5.0,
    ], axis=-1)
    base_rgb = np.clip(dry_rgb * (1.0 - wet_mask[..., None]) + wet_rgb * wet_mask[..., None], 4, 95).astype(np.uint8)

    # ORM: R = Occlusion, G = Roughness (wet chutes 0.13, dry slate ridge 0.52), B = Metallic (0.04 mineral)
    ao = np.clip((0.52 + 0.48 * (1.0 - chute * 0.65) - 0.04 * (1.0 - v)) * 255.0, 90, 255).astype(np.uint8)
    rough_f = 0.52 * (1.0 - wet_mask) + 0.13 * wet_mask + np.abs(grain) * 0.04
    rough = np.clip(rough_f * 255.0, 28, 175).astype(np.uint8)
    metal = np.full((h, w), 10, dtype=np.uint8)
    orm = np.dstack([ao, rough, metal])
    nrm = height_to_normal_u8(height, strength_x=7.5, strength_y=5.5)

    return (
        save_and_pack_image('T_BW_ObsidianSlate_Base', base_rgb, non_color=False),
        save_and_pack_image('T_BW_ObsidianSlate_Normal', nrm, non_color=True),
        save_and_pack_image('T_BW_ObsidianSlate_ORM', orm, non_color=True),
    )


def make_mimetic_water_textures():
    """
    1024x1024 Seamless Hydrodynamic Texture Pair for Physical Mimetic Water Curtain:
      1. `T_BW_Water_MacroNormal` (Non-Color RGB):
         - True Kapitza asymmetric falling roll-waves (steep rounded crescent leading nose at -V,
           smooth trailing tail above, bowed downward inside faster flute channels!)
         - Braided Plateau-Rayleigh vertical rivulet meniscus edges
         - High-frequency capillary surface-tension ripples
      2. `T_BW_Water_HydroPack` (Non-Color RGBA):
         - R: Horizontal flow velocity perturbation `0.5 + vx` (meandering around stone ledges)
         - G: Vertical flow speed multiplier `0.5 + vy` (faster in flute centers, drag on ridges)
         - B: Physical water film thickness / rivulet cord mask (0.18 thin film .. 1.0 thick cord)
         - A: Entrained micro-bubble & splash aeration cluster mask
    """
    n = 1024
    v = np.linspace(0.0, 1.0, n, endpoint=False, dtype=np.float32)[:, None]
    u = np.linspace(0.0, 1.0, n, endpoint=False, dtype=np.float32)[None, :]

    # 1. Meandering braided vertical rivulet cords (aligned to 20 flutes/tile + organic weave)
    meander_a = tileable_fbm(n, n, freq_y=4, freq_x=14, octaves=3, seed=201)
    meander_b = tileable_fbm(n, n, freq_y=7, freq_x=24, octaves=3, seed=211)
    u_warped = u + meander_a * 0.022 + meander_b * 0.011

    # Primary flute-guided rivulets (20 streams/tile) + secondary split rivulets (11 streams/tile)
    stream_1 = 0.5 + 0.5 * np.cos(u_warped * 20.0 * 2.0 * math.pi)
    stream_2 = 0.5 + 0.5 * np.cos((u - meander_a * 0.018) * 11.0 * 2.0 * math.pi + 1.3)
    modulate = 0.55 + 0.45 * np.clip(0.5 + tileable_fbm(n, n, freq_y=3, freq_x=9, octaves=2, seed=223), 0.1, 1.0)
    # Plateau-Rayleigh surface tension pinches water into convex rounded cords with thin wet film between
    cord_raw = (stream_1 * 0.68 + stream_2 * 0.32) * modulate
    cord_profile = np.power(np.clip(cord_raw, 0.0, 1.0), 1.45)  # rounded meniscus cross-section

    # 2. Asymmetric Kapitza Roll-Waves (gravity-driven sawtooth-crescent fronts!)
    # Notice: inside faster cords (`cord_profile` high), wave fronts bow DOWNWARD (`-v` shift)!
    bow_shift = cord_profile * 0.28 + tileable_fbm(n, n, freq_y=5, freq_x=8, octaves=2, seed=241) * 0.16

    def kapitza_train(freq_v, freq_u_warp, seed_w):
        warp = tileable_fbm(n, n, freq_y=freq_v // 2, freq_x=freq_u_warp, octaves=2, seed=seed_w) * 0.22
        phase = (v * freq_v + bow_shift * 1.35 + warp) % 1.0
        # Steep rounded leading edge near phase -> 0 (bottom of wave), gentle exponential tail toward phase -> 1 (top)
        front = 1.0 - np.exp(-phase * 14.0)
        tail = np.power(1.0 - phase, 1.85)
        amp_gate = np.clip(0.62 + 0.55 * tileable_fbm(n, n, freq_y=max(2, freq_v // 3), freq_x=freq_u_warp, octaves=2, seed=seed_w + 5), 0.15, 1.2)
        return front * tail * 2.6 * amp_gate

    roll_macro = kapitza_train(freq_v=9, freq_u_warp=7, seed_w=301)
    roll_med = kapitza_train(freq_v=19, freq_u_warp=13, seed_w=317) * 0.58
    roll_fine = kapitza_train(freq_v=37, freq_u_warp=23, seed_w=331) * 0.28

    # 3. Diagonal capillary surface-tension ripples
    cap_1 = np.sin((u * 26.0 + v * 34.0 + meander_b * 1.8) * 2.0 * math.pi) * 0.055
    cap_2 = np.sin((u * 31.0 - v * 29.0 + meander_a * 1.5) * 2.0 * math.pi) * 0.045
    micro_turb = tileable_fbm(n, n, freq_y=72, freq_x=48, octaves=3, seed=353) * 0.09

    # Combined physical liquid surface elevation field
    water_h = (
        cord_profile * 0.46
        + (roll_macro + roll_med + roll_fine) * (0.28 + 0.72 * cord_profile)
        + (cap_1 + cap_2 + micro_turb) * (0.35 + 0.65 * cord_profile)
    )
    water_nrm = height_to_normal_u8(water_h, strength_x=9.5, strength_y=8.5)

    # Flow velocity perturbations & masks
    vx = np.clip(0.5 + (np.roll(meander_a, -2, axis=0) - np.roll(meander_a, 2, axis=0)) * 2.2, 0.05, 0.95)
    vy = np.clip(0.35 + 0.55 * cord_profile + tileable_fbm(n, n, freq_y=6, freq_x=10, octaves=2, seed=401) * 0.12, 0.10, 0.98)
    thickness = np.clip(0.16 + 0.84 * cord_profile * (0.65 + 0.35 * roll_macro), 0.08, 1.0)

    # Sparse entrained micro-bubbles & aerated crest foam flecks
    bub_noise = tileable_fbm(n, n, freq_y=96, freq_x=96, octaves=2, seed=419)
    bub_clusters = tileable_fbm(n, n, freq_y=12, freq_x=16, octaves=2, seed=431)
    foam_mask = np.clip((bub_noise - 0.22) * 3.2, 0.0, 1.0) * np.clip(bub_clusters + 0.35 * roll_macro, 0.0, 1.0)

    hydro_pack = np.dstack([
        (vx * 255.0).astype(np.uint8),
        (vy * 255.0).astype(np.uint8),
        (thickness * 255.0).astype(np.uint8),
        (np.clip(foam_mask, 0.0, 1.0) * 255.0).astype(np.uint8),
    ])

    return (
        save_and_pack_image('T_BW_Water_HydroPack', hydro_pack, non_color=True),
        save_and_pack_image('T_BW_Water_MacroNormal', water_nrm, non_color=True),
    )


def make_champagne_bronze_textures():
    """512x512 Anisotropic Vertical Brushed Champagne-Bronze PBR."""
    n = 512
    brush = tileable_fbm(n, n, freq_y=4, freq_x=128, octaves=3, seed=503)
    patina = tileable_fbm(n, n, freq_y=8, freq_x=8, octaves=2, seed=521)
    r = np.clip(188.0 + brush * 8.0 + patina * 5.0, 152, 218).astype(np.uint8)
    g = np.clip(142.0 + brush * 6.5 + patina * 4.0, 112, 170).astype(np.uint8)
    b = np.clip(88.0 + brush * 5.0 + patina * 3.0, 66, 110).astype(np.uint8)
    base = np.dstack([r, g, b])
    nrm = height_to_normal_u8(brush * 0.25, strength_x=1.6, strength_y=0.35)
    ao = np.full((n, n), 245, dtype=np.uint8)
    rough = np.clip((0.25 + brush * 0.04 + patina * 0.03) * 255.0, 46, 86).astype(np.uint8)
    metal = np.full((n, n), 232, dtype=np.uint8)
    orm = np.dstack([ao, rough, metal])
    return (
        save_and_pack_image('T_BW_Bronze_Base', base, non_color=False),
        save_and_pack_image('T_BW_Bronze_Normal', nrm, non_color=True),
        save_and_pack_image('T_BW_Bronze_ORM', orm, non_color=True),
    )


SLATE_BASE, SLATE_NRM, SLATE_ORM = make_obsidian_slate_textures()
WATER_PACK, WATER_NRM = make_mimetic_water_textures()
BRONZE_BASE, BRONZE_NRM, BRONZE_ORM = make_champagne_bronze_textures()


# ---------------------------------------------------------------------------
# Blender Principled BSDF Materials (Exportable glTF + True Cycles Water Preview)
# ---------------------------------------------------------------------------
def build_textured_pbr_mat(name, base_img, nrm_img, orm_img, normal_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    t_base = nt.nodes.new('ShaderNodeTexImage')
    t_base.image = base_img
    nt.links.new(t_base.outputs['Color'], bsdf.inputs['Base Color'])

    t_orm = nt.nodes.new('ShaderNodeTexImage')
    t_orm.image = orm_img
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(t_orm.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])

    t_nrm = nt.nodes.new('ShaderNodeTexImage')
    t_nrm.image = nrm_img
    nrm_node = nt.nodes.new('ShaderNodeNormalMap')
    nrm_node.inputs['Strength'].default_value = normal_strength
    nt.links.new(t_nrm.outputs['Color'], nrm_node.inputs['Color'])
    nt.links.new(nrm_node.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def build_solid_pbr_mat(name, color_rgba, metallic=0.0, roughness=0.3, emissive_rgb=None, emissive_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = color_rgba
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if emissive_rgb is not None and emissive_strength > 0.0:
        bsdf.inputs['Emission Color'].default_value = (*emissive_rgb, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emissive_strength
    return mat


def build_mimetic_water_mat(name):
    """
    Exports both `T_BW_Water_HydroPack` (in BaseColor slot so glTF importer cooks & binds it!)
    and `T_BW_Water_MacroNormal` (in Normal slot), while giving Cycles true IOR 1.333 refraction
    for our Blender inspection renders!
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Roughness'].default_value = 0.022
    bsdf.inputs['IOR'].default_value = 1.333
    bsdf.inputs['Transmission Weight'].default_value = 1.0
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    # Bind HydroPack to Base Color for glTF texture export (Cycles transmission ignores dark base color when mixed or we set white tint during render)
    t_pack = nt.nodes.new('ShaderNodeTexImage')
    t_pack.image = WATER_PACK
    nt.links.new(t_pack.outputs['Color'], bsdf.inputs['Base Color'])

    t_nrm = nt.nodes.new('ShaderNodeTexImage')
    t_nrm.image = WATER_NRM
    nrm_node = nt.nodes.new('ShaderNodeNormalMap')
    nrm_node.inputs['Strength'].default_value = 0.85
    nt.links.new(t_nrm.outputs['Color'], nrm_node.inputs['Color'])
    nt.links.new(nrm_node.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MAT_SLATE = build_textured_pbr_mat('M_BW_Wet_Obsidian_Slate', SLATE_BASE, SLATE_NRM, SLATE_ORM, normal_strength=1.15)
MAT_BRONZE = build_textured_pbr_mat('M_BW_Champagne_Bronze', BRONZE_BASE, BRONZE_NRM, BRONZE_ORM, normal_strength=0.65)
MAT_GUNMETAL = build_solid_pbr_mat('M_BW_Dark_Gunmetal', (0.032, 0.036, 0.044, 1.0), metallic=0.86, roughness=0.30)
MAT_STAINLESS = build_solid_pbr_mat('M_BW_Stainless_Weir', (0.48, 0.51, 0.55, 1.0), metallic=0.92, roughness=0.20)
MAT_GASKET = build_solid_pbr_mat('M_BW_EPDM_Gasket', (0.014, 0.015, 0.018, 1.0), metallic=0.0, roughness=0.78)
MAT_CYAN_LENS = build_solid_pbr_mat('M_BW_Top_Cyan_Lens', (0.18, 0.72, 0.95, 1.0), metallic=0.0, roughness=0.12, emissive_rgb=(0.24, 0.84, 1.0), emissive_strength=5.2)
MAT_AMBER_LENS = build_solid_pbr_mat('M_BW_Bottom_Amber_Lens', (1.0, 0.68, 0.30, 1.0), metallic=0.0, roughness=0.15, emissive_rgb=(1.0, 0.64, 0.24), emissive_strength=4.0)
MAT_WATER_CURTAIN = build_mimetic_water_mat('M_BW_Mimetic_Water_Curtain')
MAT_PLUNGE_POOL = build_mimetic_water_mat('M_BW_Plunge_Pool')
MAT_CAUSTIC = build_solid_pbr_mat('M_BW_Floor_Caustic', (0.15, 0.65, 0.85, 1.0), metallic=0.0, roughness=0.35)


def build_glass_enclosure_mat(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.94, 0.99, 0.98, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Roughness'].default_value = 0.022
    bsdf.inputs['IOR'].default_value = 1.52
    bsdf.inputs['Transmission Weight'].default_value = 1.0
    return mat


MAT_GLASS_ENCLOSURE = build_glass_enclosure_mat('M_BW_Protective_Glass_Enclosure')


# ---------------------------------------------------------------------------
# Helper: Create BMesh Object with Guaranteed Outward Normals, UV0 & Vertex Color
# ---------------------------------------------------------------------------
def orient_face_e(f, ex, ey, ez):
    f.normal_update()
    target = Vector(e2b(ex, ey, ez))
    if f.normal.dot(target) < 0.0:
        f.normal_flip()


def finish_bmesh_object(name, bm, materials, auto_recalc=False):
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    if auto_recalc:
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    mesh = bpy.data.meshes.new(name)
    for m in materials:
        mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def add_swept_profile_strip(bm, uv_layer, seg, frac0, frac1, profile_dy_uv, mat_idx=0, close_profile=False, cap_ends=False):
    """
    Sweep a 2D cross-section `[(d, y, v_coord), ...]` from `frac0` to `frac1` along `seg`.
    Profile ordered so consecutive points crossed with `+u` point outward!
    Wait: in Engine, `(+u) x (+profile_tangent)` = `(tx, 0, tz) x (dd*nx, dy, dd*nz)`:
    At `dd=0, dy>0` (going UP from bottom to top), `(+u) x (+y) = (-tz, 0, tx) = +n` (OUTWARD)!
    So ordering profile points from BOTTOM to TOP on the front face yields exact CCW outward normals!
    """
    u0_m = seg['u0'] + frac0 * seg['length']
    u1_m = seg['u0'] + frac1 * seg['length']
    ring0 = []
    ring1 = []
    for d, y, _ in profile_dy_uv:
        ring0.append(bm.verts.new(seg_point_b(seg, frac0, d, y)))
        ring1.append(bm.verts.new(seg_point_b(seg, frac1, d, y)))
    m = len(profile_dy_uv)
    count = m if close_profile else m - 1
    for k in range(count):
        kn = (k + 1) % m
        v00, v10, v11, v01 = ring0[k], ring1[k], ring1[kn], ring0[kn]
        try:
            f = bm.faces.new((v00, v10, v11, v01))
            f.material_index = mat_idx
            vt0 = profile_dy_uv[k][2]
            vt1 = profile_dy_uv[kn][2]
            f.loops[0][uv_layer].uv = (u0_m, vt0)
            f.loops[1][uv_layer].uv = (u1_m, vt0)
            f.loops[2][uv_layer].uv = (u1_m, vt1)
            f.loops[3][uv_layer].uv = (u0_m, vt1)
        except ValueError:
            pass
    if cap_ends and m >= 3:
        try:
            f0 = bm.faces.new(list(reversed(ring0)))
            f0.material_index = mat_idx
            for lp, (_, y, vt) in zip(f0.loops, reversed(profile_dy_uv)):
                lp[uv_layer].uv = (vt, y)
            f1 = bm.faces.new(ring1)
            f1.material_index = mat_idx
            for lp, (_, y, vt) in zip(f1.loops, profile_dy_uv):
                lp[uv_layer].uv = (vt, y)
        except ValueError:
            pass


# ---------------------------------------------------------------------------
# 1. `BW_FLUTED_STONE_BACKING`: High-Poly Sculpted Fluted Obsidian/Slate Wall
# ---------------------------------------------------------------------------
def build_fluted_stone_backing():
    """
    True 3D sculpted fluted volcanic basalt/obsidian backing wall:
      - Pitch = 26 mm per flute (~497 real 3D flutes along 12.92 m!)
      - 3 samples per flute (ridge, mid-slope, deep chute) -> ~1,490 horizontal stations x 11 vertical tiers
      - Horizontal split-slate cleavage micro-ledges sculpted directly into 3D vertices!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')

    y_min, y_max = 0.2720, 0.9180
    ny = 12
    ys = np.linspace(y_min, y_max, ny)
    tile_u_m = 1.040  # 40 flutes * 0.026 m = 1.040 m exact periodic tile!
    flute_pitch = 0.026

    for seg in SEGMENTS:
        # Subdivide along segment at ~8.67 mm spacing (3 verts per 26 mm flute!)
        n_flutes = max(4, int(round(seg['length'] / flute_pitch)))
        nu = n_flutes * 3
        grid_v = []
        grid_uv = []
        for iu in range(nu + 1):
            frac = iu / nu
            u_m = seg['u0'] + frac * seg['length']
            # Continuous phase across miter bends via global metric u_m
            flute_phase = (u_m / flute_pitch) * 2.0 * math.pi
            chute = 0.5 - 0.5 * math.cos(flute_phase)  # 0 at ridge, 1 at deep chute
            ridge = (1.0 - chute) ** 1.75

            col_v = []
            col_uv = []
            for iy, y in enumerate(ys):
                v_norm = (y - y_min) / (y_max - y_min)
                # Natural split-slate cleavage ledges at y_norm ~ 0.24, 0.52, 0.77 with subtle horizontal wave
                ledge_wave = 0.04 * math.sin(u_m * 1.7 + 0.6) + 0.025 * math.cos(u_m * 3.9)
                cleavage = (
                    0.0014 * math.tanh((v_norm - (0.26 + ledge_wave)) * 18.0)
                    + 0.0014 * math.tanh((v_norm - (0.56 - ledge_wave * 0.8)) * 18.0)
                    + 0.0011 * math.tanh((v_norm - (0.80 + ledge_wave * 0.6)) * 20.0)
                )
                # Front stone depth d in [0.0195 .. 0.0272 m]
                d = 0.0198 + 0.0062 * ridge + cleavage
                col_v.append(bm.verts.new(seg_point_b(seg, frac, d, y)))
                col_uv.append((u_m / tile_u_m, v_norm))
            grid_v.append(col_v)
            grid_uv.append(col_uv)

        for iu in range(nu):
            for iy in range(ny - 1):
                v00 = grid_v[iu][iy]
                v10 = grid_v[iu + 1][iy]
                v11 = grid_v[iu + 1][iy + 1]
                v01 = grid_v[iu][iy + 1]
                f = bm.faces.new((v00, v10, v11, v01))
                f.material_index = 0
                f.loops[0][uv_layer].uv = grid_uv[iu][iy]
                f.loops[1][uv_layer].uv = grid_uv[iu + 1][iy]
                f.loops[2][uv_layer].uv = grid_uv[iu + 1][iy + 1]
                f.loops[3][uv_layer].uv = grid_uv[iu][iy + 1]
                orient_face_e(f, seg['nx'], 0.0, seg['nz'])

        # Solid light-tight rear backing closure at d = 0.015 m so zero back-bar light leaks through!
        rear_prof = [(0.015, y_max, 1.0), (0.015, y_min, 0.0)]
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, rear_prof, mat_idx=1)

    obj = finish_bmesh_object('BW_FLUTED_STONE_BACKING', bm, [MAT_SLATE, MAT_GUNMETAL])
    # Preserve sharp split-slate ridge highlights while smoothing concave chutes
    return obj


# ---------------------------------------------------------------------------
# 2. `BW_WEIR_AND_TROUGH`: Top Stainless Overflow Weir + Concealed Grazing Lenses
# ---------------------------------------------------------------------------
def build_weir_and_trough():
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    # Materials: [0: MAT_STAINLESS, 1: MAT_GUNMETAL, 2: MAT_CYAN_LENS, 3: MAT_AMBER_LENS]

    # Top slotted laminar weir manifold (`y = 0.903 .. 0.918 m`, `d = 0.020 .. 0.055 m`):
    # Water exits at `d = 0.031..0.035`, `y = 0.908 m`; front stainless baffle + recessed top cyan grazing lens!
    weir_rear_lip = [
        (0.020, 0.903, 0.0),
        (0.030, 0.904, 0.2),
        (0.031, 0.916, 0.5),
        (0.020, 0.918, 0.8),
    ]
    weir_front_baffle = [
        (0.037, 0.916, 0.0),
        (0.038, 0.905, 0.25),
        (0.048, 0.905, 0.50),
        (0.054, 0.903, 0.75),
        (0.055, 0.918, 1.00),
    ]
    # Downward-facing recessed waterproof sapphire-cyan grazing LED lens (`y = 0.9048 m, d = 0.0385..0.0475 m`)
    cyan_lens_prof = [
        (0.0475, 0.9048, 1.0),
        (0.0385, 0.9048, 0.0),
    ]
    # Bottom submerged basalt/gunmetal catch trough liner (`y = 0.272 .. 0.296 m, d = 0.020 .. 0.056 m`)
    trough_prof = [
        (0.020, 0.296, 0.0),
        (0.026, 0.275, 0.25),
        (0.052, 0.274, 0.65),
        (0.0558, 0.295, 0.90),
        (0.0558, 0.272, 1.00),
    ]

    for s_idx, seg in enumerate(SEGMENTS):
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, weir_rear_lip, mat_idx=0)
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, weir_front_baffle, mat_idx=0)
        add_swept_profile_strip(bm, uv_layer, seg, 0.02, 0.98, cyan_lens_prof, mat_idx=2)
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, trough_prof, mat_idx=1)

        # Bay-centered submerged warm champagne-amber uplight pods (2 warm grazing accents per bay, just like Option A!)
        splits = SEG_BAY_SPLITS[s_idx]
        for b in range(len(splits) - 1):
            f_a, f_b = splits[b], splits[b + 1]
            span = f_b - f_a
            n_pods = 1 if seg['length'] * span < 0.85 else 2
            for p_i in range(n_pods):
                fc = f_a + span * ((p_i + 0.5) / n_pods)
                half_f = min(span * 0.14, 0.11 / seg['length'])
                pod_housing = [
                    (0.038, 0.275, 0.0),
                    (0.039, 0.285, 0.25),
                    (0.049, 0.285, 0.75),
                    (0.050, 0.275, 1.0),
                ]
                pod_lens = [
                    (0.0395, 0.2854, 0.0),
                    (0.0485, 0.2854, 1.0),
                ]
                add_swept_profile_strip(bm, uv_layer, seg, fc - half_f, fc + half_f, pod_housing, mat_idx=0, cap_ends=True)
                add_swept_profile_strip(bm, uv_layer, seg, fc - half_f * 0.88, fc + half_f * 0.88, pod_lens, mat_idx=3)

    return finish_bmesh_object('BW_WEIR_AND_TROUGH', bm, [MAT_STAINLESS, MAT_GUNMETAL, MAT_CYAN_LENS, MAT_AMBER_LENS])


# ---------------------------------------------------------------------------
# 3. `BW_BRONZE_MULLIONS`: Brushed Champagne-Bronze Mullions & Glazing Frame
# ---------------------------------------------------------------------------
def build_bronze_mullions():
    """
    Triple-stepped architectural brushed champagne-bronze mullions + upper/lower beveled glazing rails
    framing the 8 mm outer clear glass (`d = 0.0571 .. 0.0651 m`).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    # Materials: [0: MAT_BRONZE, 1: MAT_GUNMETAL, 2: MAT_GASKET]

    # Upper & lower horizontal stepped champagne-bronze glazing retainers (flush with d=0.068m copper plinth!)
    bot_rail = [
        (0.0550, 0.2805, 0.00),
        (0.0658, 0.2805, 0.20),
        (0.0682, 0.2785, 0.35),
        (0.0685, 0.2700, 0.70),
        (0.0660, 0.2680, 0.88),
        (0.0540, 0.2680, 1.00),
    ]
    bot_gasket = [
        (0.0646, 0.2792, 0.0),
        (0.0666, 0.2818, 0.5),
        (0.0648, 0.2835, 1.0),
    ]
    top_rail = [
        (0.0540, 0.9218, 0.00),
        (0.0660, 0.9218, 0.15),
        (0.0685, 0.9200, 0.32),
        (0.0682, 0.9125, 0.68),
        (0.0658, 0.9100, 0.85),
        (0.0550, 0.9100, 1.00),
    ]
    top_gasket = [
        (0.0648, 0.9068, 0.0),
        (0.0666, 0.9082, 0.5),
        (0.0646, 0.9105, 1.0),
    ]

    for seg in SEGMENTS:
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, bot_rail, mat_idx=0)
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, top_rail, mat_idx=0)
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, bot_gasket, mat_idx=2)
        add_swept_profile_strip(bm, uv_layer, seg, 0.0, 1.0, top_gasket, mat_idx=2)

    # 9 Vertical Stepped Architectural Mullions & Mitered Corner Posts (`y = 0.270 .. 0.920 m`)
    y0, y1 = 0.2705, 0.9195
    ny_m = 6
    ys_m = np.linspace(y0, y1, ny_m)

    for s_idx, frac, u_global, is_bend in MULLIONS:
        seg = SEGMENTS[s_idx]
        # Compute local tangent & outward miter normal at this station
        mx = (1.0 - frac) * seg['m0'][0] + frac * seg['m1'][0]
        mz = (1.0 - frac) * seg['m0'][1] + frac * seg['m1'][1]
        mlen = math.hypot(mx, mz)
        nx_u, nz_u = mx / mlen, mz / mlen
        # Perpendicular horizontal tangent `t_u` such that `t_u x (+Y) = +n_u` -> `(tx, 0, tz) x (0, 1, 0) = (-tz, 0, tx)`
        # Therefore `tx = nz_u, tz = -nx_u`? Check: `(-(-nx_u), 0, nz_u) = (+nx_u, 0, +nz_u)`! Exact!
        tx_u, tz_u = nz_u, -nx_u

        cx, _, cz = seg_point_e(seg, frac, 0.0, 0.0)
        half_w = 0.026 if is_bend else 0.021  # 52mm corner posts, 42mm intermediate mullions

        # Outer stepped brushed-bronze cap flush with copper kickplate (`d = 0.0650 .. 0.0686 m`)
        outer_cap_2d = [
            (-half_w * 1.06, 0.0651),
            (-half_w * 0.98, 0.0668),
            (-half_w * 0.80, 0.0672),
            (-half_w * 0.70, 0.0684),
            (-half_w * 0.58, 0.0687),
            (half_w * 0.58, 0.0687),
            (half_w * 0.70, 0.0684),
            (half_w * 0.80, 0.0672),
            (half_w * 0.98, 0.0668),
            (half_w * 1.06, 0.0651),
        ]
        inner_spine_2d = [
            (half_w * 0.68, 0.0568),
            (half_w * 0.52, 0.0290),
            (-half_w * 0.52, 0.0290),
            (-half_w * 0.68, 0.0568),
        ]

        for prof_2d, m_id in ((outer_cap_2d, 0), (inner_spine_2d, 1)):
            rings = []
            for y in ys_m:
                ring = []
                for s_off, d_off in prof_2d:
                    # Keep outer cap projection strictly bounded at miter corners so it never overhangs the plinth!
                    d_eff = min(d_off, 0.0651) * mlen + max(0.0, d_off - 0.0651)
                    xe = cx + s_off * tx_u + d_eff * nx_u
                    ze = cz + s_off * tz_u + d_eff * nz_u
                    ring.append(bm.verts.new(e2b(xe, y, ze)))
                rings.append(ring)
            np_pts = len(prof_2d)
            for iy in range(ny_m - 1):
                v_a = (ys_m[iy] - y0) / 0.65
                v_b = (ys_m[iy + 1] - y0) / 0.65
                for k in range(np_pts - 1):
                    f = bm.faces.new((rings[iy][k], rings[iy][k + 1], rings[iy + 1][k + 1], rings[iy + 1][k]))
                    f.material_index = m_id
                    u_a = k / (np_pts - 1) * 0.16
                    u_b = (k + 1) / (np_pts - 1) * 0.16
                    f.loops[0][uv_layer].uv = (u_a, v_a)
                    f.loops[1][uv_layer].uv = (u_b, v_a)
                    f.loops[2][uv_layer].uv = (u_b, v_b)
                    f.loops[3][uv_layer].uv = (u_a, v_b)
            # Solid end caps at top & bottom of every mullion
            for end_ring in (rings[0], list(reversed(rings[-1]))):
                fc_end = bm.faces.new(end_ring)
                fc_end.material_index = m_id
                for idx_l, lp in enumerate(fc_end.loops):
                    lp[uv_layer].uv = (idx_l * 0.02, 0.05)

        # Vertical EPDM waterproof rubber side gaskets flanking every mullion (`d = 0.0650 .. 0.0668 m`)
        for side_sgn in (-1.0, 1.0):
            g_prof = [
                (side_sgn * half_w * 1.02, 0.0650),
                (side_sgn * half_w * 1.18, 0.0666),
                (side_sgn * half_w * 1.28, 0.0652),
            ]
            g_rings = []
            for y in (0.280, 0.910):
                gr = []
                for s_off, d_off in g_prof:
                    xe = cx + s_off * tx_u + d_off * mx
                    ze = cz + s_off * tz_u + d_off * mz
                    gr.append(bm.verts.new(e2b(xe, y, ze)))
                g_rings.append(gr)
            for k in range(len(g_prof) - 1):
                fg = bm.faces.new((g_rings[0][k], g_rings[0][k + 1], g_rings[1][k + 1], g_rings[1][k]))
                fg.material_index = 2
                fg.loops[0][uv_layer].uv = (0.0, 0.0)
                fg.loops[1][uv_layer].uv = (0.1, 0.0)
                fg.loops[2][uv_layer].uv = (0.1, 1.0)
                fg.loops[3][uv_layer].uv = (0.0, 1.0)

    # 36x CNC Brushed-Bronze & Dark-Gunmetal Sealed Glass Patch Clamps + Hex Bolts at all 4 corners of each bay
    for s_idx, seg in enumerate(SEGMENTS):
        splits = SEG_BAY_SPLITS[s_idx]
        for b in range(len(splits) - 1):
            bay_len = (splits[b + 1] - splits[b]) * seg['length']
            df_in = min(0.036 / seg['length'], (splits[b + 1] - splits[b]) * 0.12)
            df_w = min(0.038 / seg['length'], (splits[b + 1] - splits[b]) * 0.14)
            for is_right in (False, True):
                fa = (splits[b + 1] - df_in - df_w) if is_right else (splits[b] + df_in)
                fb = (splits[b + 1] - df_in) if is_right else (splits[b] + df_in + df_w)
                for is_top in (False, True):
                    ya = 0.874 if is_top else 0.280
                    yb = 0.910 if is_top else 0.316
                    # Low-profile stepped bronze clamp plate (`d = 0.0652 .. 0.0686 m`)
                    clamp_prof = [
                        (0.0652, ya, 0.0),
                        (0.0682, ya + 0.003, 0.25),
                        (0.0686, (ya + yb) * 0.5, 0.50),
                        (0.0682, yb - 0.003, 0.75),
                        (0.0652, yb, 1.0),
                    ]
                    add_swept_profile_strip(bm, uv_layer, seg, fa, fb, clamp_prof, mat_idx=0, cap_ends=True)
                    # Center dark-gunmetal hex fastener head (`d = 0.0685 .. 0.0698 m`)
                    fc_mid = 0.5 * (fa + fb)
                    df_bolt = (fb - fa) * 0.18
                    ym = 0.5 * (ya + yb)
                    bolt_prof = [
                        (0.0684, ym - 0.0052, 0.0),
                        (0.0698, ym - 0.0032, 0.35),
                        (0.0698, ym + 0.0032, 0.65),
                        (0.0684, ym + 0.0052, 1.0),
                    ]
                    add_swept_profile_strip(bm, uv_layer, seg, fc_mid - df_bolt, fc_mid + df_bolt, bolt_prof, mat_idx=1, cap_ends=True)

    return finish_bmesh_object('BW_BRONZE_MULLIONS', bm, [MAT_BRONZE, MAT_GUNMETAL, MAT_GASKET], auto_recalc=True)


# ---------------------------------------------------------------------------
# 4. `BW_MIMETIC_WATER_CURTAIN`: High-Poly 3D Undulating Falling Water Sheet
# ---------------------------------------------------------------------------
def build_mimetic_water_curtain():
    """
    True 3D sculpted water sheet (`d in [0.0312 .. 0.0388 m]`, `y in [0.293 .. 0.911 m]`):
      - Emerges with a curved laminar meniscus out of the top weir slot (`y = 0.911 -> 0.885 m`)
      - Undulates across sculpted Plateau-Rayleigh vertical rivulet cords & stone cleavage steps
      - Encodes physical hydro-state in Vertex Color `(R=cordWeight, G=fallProgress, B=bayEdgeDrag, A=1)`
        so WGSL can modulate downward gravitational acceleration, refraction thickness & plunge splash!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    uv_edge_layer = bm.loops.layers.uv.new('UVEdge')
    col_layer = bm.loops.layers.color.new('Color')

    y_bot, y_top = 0.2930, 0.9110
    ny = 40
    # Cosine-clustered near top weir meniscus and bottom plunge impact for smooth high-curvature silhouettes
    t_lin = np.linspace(0.0, 1.0, ny)
    t_clustered = 0.5 - 0.5 * np.cos(t_lin * math.pi)
    ys = y_bot + (0.72 * t_lin + 0.28 * t_clustered) * (y_top - y_bot)

    flute_pitch = 0.026
    tile_w = 0.520  # 20 flutes per 0.52m UV tile -> ~2000 texels/m crisp hydrodynamic normal resolution!
    tile_h = 0.618

    for s_idx, seg in enumerate(SEGMENTS):
        splits = SEG_BAY_SPLITS[s_idx]
        for b in range(len(splits) - 1):
            # Inset 14 mm from mullion inner spines so each bay's water curtain sits cleanly between mullions
            inset_f = min(0.016 / seg['length'], (splits[b + 1] - splits[b]) * 0.08)
            f0 = splits[b] + inset_f
            f1 = splits[b + 1] - inset_f
            bay_len = (f1 - f0) * seg['length']
            nu = max(16, int(round(bay_len / 0.022)))  # ~22 mm horizontal mesh pitch

            grid_v = []
            grid_uv = []
            grid_vc = []

            for iu in range(nu + 1):
                bay_t = iu / nu
                frac = f0 + bay_t * (f1 - f0)
                u_m = seg['u0'] + frac * seg['length']
                edge_dist_m = min(bay_t, 1.0 - bay_t) * bay_len
                edge_taper = min(1.0, edge_dist_m / 0.055)  # smooth meniscus boundary drag near mullions

                # Multi-scale 3D vertical water cord undulation (aligned with stone flutes + natural merge/split)
                flute_c = 0.5 - 0.5 * math.cos((u_m / flute_pitch) * 2.0 * math.pi)
                macro_cord = 0.5 + 0.5 * math.sin(u_m * 14.5 + 0.7 * math.sin(u_m * 3.8))
                sub_cord = 0.5 + 0.5 * math.cos(u_m * 29.0 - 0.9)

                col_v = []
                col_uv = []
                col_vc = []
                for iy, y in enumerate(ys):
                    v_up = (y - y_bot) / (y_top - y_bot)  # 0 at plunge pool, 1 at top weir
                    fall = 1.0 - v_up                     # 0 at top weir, 1 at plunge pool

                    # Top laminar weir exit curve (`fall in [0..0.07]`): emerges from slot `d = 0.0325` and swells outward
                    weir_curve = math.sin(min(1.0, fall / 0.065) * math.pi * 0.5)
                    # Gravity thins the mean sheet slightly (`h ~ v^-1/3`) while amplifying rivulet cord contrast!
                    cord_amp = (0.35 + 0.65 * math.sqrt(fall)) * edge_taper
                    cord_val = (0.50 * flute_c + 0.34 * macro_cord + 0.16 * sub_cord) * cord_amp

                    # Gentle 3D swell over the stone's 3 horizontal cleavage ledges
                    ledge_wave = 0.04 * math.sin(u_m * 1.7 + 0.6) + 0.025 * math.cos(u_m * 3.9)
                    crest = (
                        math.exp(-(((v_up - (0.26 + ledge_wave)) / 0.045) ** 2)) * 0.0016
                        + math.exp(-(((v_up - (0.56 - ledge_wave * 0.8)) / 0.045) ** 2)) * 0.0015
                        + math.exp(-(((v_up - (0.80 + ledge_wave * 0.6)) / 0.040) ** 2)) * 0.0012
                    )
                    # Slight inward pull at bottom plunge impact (`v_up < 0.04`)
                    plunge_curve = -0.0012 * math.exp(-((v_up / 0.035) ** 2))

                    d = 0.0318 + 0.0022 * weir_curve + 0.0038 * cord_val + crest + plunge_curve
                    col_v.append(bm.verts.new(seg_point_b(seg, frac, d, y)))
                    col_uv.append((u_m / tile_w, (y - y_bot) / tile_h))
                    col_vc.append((
                        float(np.clip(0.20 + 0.80 * cord_val, 0.0, 1.0)),  # R: cord thickness weight
                        float(np.clip(fall, 0.0, 1.0)),                    # G: fall progress (0 top -> 1 bottom)
                        float(np.clip(edge_taper, 0.0, 1.0)),              # B: mullion boundary factor
                        1.0,
                    ))
                grid_v.append(col_v)
                grid_uv.append(col_uv)
                grid_vc.append(col_vc)

            for iu in range(nu):
                for iy in range(ny - 1):
                    f = bm.faces.new((
                        grid_v[iu][iy],
                        grid_v[iu + 1][iy],
                        grid_v[iu + 1][iy + 1],
                        grid_v[iu][iy + 1],
                    ))
                    f.material_index = 0
                    coords = [
                        (iu, iy),
                        (iu + 1, iy),
                        (iu + 1, iy + 1),
                        (iu, iy + 1),
                    ]
                    for lp, (ci, cj) in zip(f.loops, coords):
                        lp[uv_layer].uv = grid_uv[ci][cj]
                        lp[uv_edge_layer].uv = (grid_vc[ci][cj][2], ci / max(nu, 1))
                        lp[col_layer] = grid_vc[ci][cj]
                    orient_face_e(f, seg['nx'], 0.0, seg['nz'])

    return finish_bmesh_object('BW_MIMETIC_WATER_CURTAIN', bm, [MAT_WATER_CURTAIN])


# ---------------------------------------------------------------------------
# 5. `BW_PLUNGE_POOL`: 3D Agitated Standing Catch Basin + Glass Meniscus
# ---------------------------------------------------------------------------
def build_plunge_pool():
    """
    3D standing water body (`y ~ 0.275 .. 0.301 m`, `d = 0.0265 .. 0.0564 m`) inside the lower glazing:
      - Impact trough at `d = 0.0335 m` where the water curtain strikes, rebounding into standing waves
      - Concave capillary meniscus climbing `3.2 mm` up the inner face of the clear glass (`d = 0.0564 m`)
      - Front vertical liquid body face visible through the bottom glazing strip
      - Vertex Color `G = 2.0` range? Vertex colors are clamped [0..1], so we set `A = 0.25` (or `B` = radial
        distance from curtain impact line) so the shared water shader renders concentric impact ripples & foam!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    uv_edge_layer = bm.loops.layers.uv.new('UVEdge')
    col_layer = bm.loops.layers.color.new('Color')

    # Cross-section from front lower liquid edge up to glass meniscus and back to stone wall:
    # Ordered so `(+u) x (+profile)` points UP & OUTWARD toward viewer!
    # Check:
    #  From `(d=0.0564, y=0.276)` -> `(d=0.0564, y=0.3015)`: `(+u) x (+y) = +n` (OUTWARD front liquid face!)
    #  From `(d=0.0564, y=0.3015)` -> `(d=0.0265, y=0.2985)`: `dd < 0` (-n), `(+u) x (-n) = (tx,0,tz) x (tz,0,-tx) = (0, +1, 0)` (UPWARD top pool surface!)
    d_samples = [
        (0.0564, 0.2755, 0.00, 1.0),  # bottom front behind glass
        (0.0564, 0.2965, 0.22, 0.85), # upper front liquid face
        (0.0562, 0.3012, 0.30, 0.78), # concave capillary glass meniscus lip
        (0.0535, 0.2980, 0.38, 0.65),
        (0.0490, 0.2974, 0.50, 0.45),
        (0.0435, 0.2986, 0.62, 0.22), # rebound wave ridge in front of curtain impact!
        (0.0385, 0.2962, 0.74, 0.06), # aerated plunge impact zone!
        (0.0335, 0.2948, 0.84, 0.00), # curtain impact trough center (`B = 0.0` -> peak impact foam!)
        (0.0295, 0.2972, 0.93, 0.15),
        (0.0265, 0.2985, 1.00, 0.35), # rear stone meniscus
    ]

    for s_idx, seg in enumerate(SEGMENTS):
        splits = SEG_BAY_SPLITS[s_idx]
        for b in range(len(splits) - 1):
            inset_f = min(0.014 / seg['length'], (splits[b + 1] - splits[b]) * 0.07)
            f0 = splits[b] + inset_f
            f1 = splits[b + 1] - inset_f
            bay_len = (f1 - f0) * seg['length']
            nu = max(22, int(round(bay_len / 0.018)))

            rings_v = []
            rings_uv = []
            rings_vc = []
            for iu in range(nu + 1):
                frac = f0 + (iu / nu) * (f1 - f0)
                u_m = seg['u0'] + frac * seg['length']
                ripple = (
                    0.0018 * math.sin(u_m * 31.0 + 0.6 * math.cos(u_m * 11.0))
                    + 0.0012 * math.cos(u_m * 57.0 - 0.8)
                    + 0.0022 * max(0.0, math.sin(u_m * 17.5 + 1.1)) ** 3
                )
                rv, ruv, rvc = [], [], []
                for idx_p, (d, y_base, vt, impact_dist) in enumerate(d_samples):
                    crown_boost = 1.65 if idx_p in (5, 6, 7) else 0.75
                    y = y_base + (ripple * crown_boost * (1.0 - impact_dist * 0.45) if idx_p >= 2 else 0.0)
                    rv.append(bm.verts.new(seg_point_b(seg, frac, d, y)))
                    ruv.append((u_m / 0.520, vt))
                    # Mark pool mode via R=0.95, G=1.0, B=impact_dist (0 right at splash line -> 1 far)
                    rvc.append((0.95, 1.0, float(impact_dist), 0.25))
                rings_v.append(rv)
                rings_uv.append(ruv)
                rings_vc.append(rvc)

            m_p = len(d_samples)
            for iu in range(nu):
                for k in range(m_p - 1):
                    f = bm.faces.new((
                        rings_v[iu][k],
                        rings_v[iu + 1][k],
                        rings_v[iu + 1][k + 1],
                        rings_v[iu][k + 1],
                    ))
                    f.material_index = 0
                    for lp, (ci, cj) in zip(f.loops, [(iu, k), (iu + 1, k), (iu + 1, k + 1), (iu, k + 1)]):
                        lp[uv_layer].uv = rings_uv[ci][cj]
                        edge_d = min(ci / max(nu, 1), 1.0 - ci / max(nu, 1)) * bay_len
                        lp[uv_edge_layer].uv = (min(1.0, edge_d / 0.045), ci / max(nu, 1))
                        lp[col_layer] = rings_vc[ci][cj]
                    if k < 2:
                        orient_face_e(f, seg['nx'], 0.0, seg['nz'])
                    else:
                        orient_face_e(f, 0.0, 1.0, 0.0)

    return finish_bmesh_object('BW_PLUNGE_POOL', bm, [MAT_PLUNGE_POOL])


# ---------------------------------------------------------------------------
# 6. `BW_CAUSTIC_SKIRT`: Subtle Refracted Water Caustic Receiver on Floor
# ---------------------------------------------------------------------------
def build_caustic_skirt():
    """
    Feathered floor receiver strip (`y = 0.0195 m`, `d = 0.072 .. 0.480 m`) directly in front
    of the bar copper kickplate. UV.y runs `0.0` at plinth base -> `1.0` at outer fade edge.
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    d_inner, d_outer = 0.072, 0.480
    y_floor = 0.0195

    for seg in SEGMENTS:
        nu = max(4, int(round(seg['length'] / 0.25)))
        for iu in range(nu):
            fa = iu / nu
            fb = (iu + 1) / nu
            ua = seg['u0'] + fa * seg['length']
            ub = seg['u0'] + fb * seg['length']
            # Ordering `(inner_a, outer_a, outer_b, inner_b)`:
            # `(outer - inner)` is `+n`, `(b - a)` is `+u`; `(+n) x (+u) = (-tz,0,tx) x (tx,0,tz) = (0, +1, 0)` (+Y UP!)
            v00 = bm.verts.new(seg_point_b(seg, fa, d_inner, y_floor))
            v10 = bm.verts.new(seg_point_b(seg, fa, d_outer, y_floor))
            v11 = bm.verts.new(seg_point_b(seg, fb, d_outer, y_floor))
            v01 = bm.verts.new(seg_point_b(seg, fb, d_inner, y_floor))
            f = bm.faces.new((v00, v10, v11, v01))
            f.material_index = 0
            f.loops[0][uv_layer].uv = (ua, 0.0)
            f.loops[1][uv_layer].uv = (ua, 1.0)
            f.loops[2][uv_layer].uv = (ub, 1.0)
            f.loops[3][uv_layer].uv = (ub, 0.0)
            orient_face_e(f, 0.0, 1.0, 0.0)

    return finish_bmesh_object('BW_CAUSTIC_SKIRT', bm, [MAT_CAUSTIC])


# ---------------------------------------------------------------------------
# 7. `BW_PROTECTIVE_GLASS_ENCLOSURE`: 9-Bay Beveled 8.5mm Sealed Tempered Low-Iron Glass
# ---------------------------------------------------------------------------
def build_protective_glass_enclosure():
    """
    High-poly 9-bay sealed tempered low-iron protective glass panels (`d = 0.0620 .. 0.0654 m`,
    `y = 0.2805 .. 0.9095 m`) with 45-degree polished perimeter bevels (`4.5 mm` chamfer all around
    every bay!) and exact world-meter UVs (`u = u_m / 0.520`, `v_up = (y - y0) / (y1 - y0)` ->
    glTF `uv.y = 0.0` at top, `1.0` at bottom).
    Vertex Color `B` encodes bevel border factor (`1.0` on 45-deg polished edge chamfer, `0.0` on flat pane).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')

    y_bot, y_top = 0.2808, 0.9092
    bevel_h = 0.0055
    d_edge = 0.0622
    d_face = 0.0654

    # Vertical profile with bottom 45-deg polished bevel, subdivided main glass pane, and top 45-deg bevel
    y_inner = np.linspace(y_bot + bevel_h, y_top - bevel_h, 15)
    ys = np.concatenate(([y_bot], y_inner, [y_top]))

    for s_idx, seg in enumerate(SEGMENTS):
        splits = SEG_BAY_SPLITS[s_idx]
        for b in range(len(splits) - 1):
            inset_f = min(0.019 / seg['length'], (splits[b + 1] - splits[b]) * 0.07)
            f0 = splits[b] + inset_f
            f1 = splits[b + 1] - inset_f
            bay_len = (f1 - f0) * seg['length']
            bevel_f = min(0.0055 / seg['length'], (f1 - f0) * 0.05)

            nu_inner = max(14, int(round(bay_len / 0.075)))
            f_inner = np.linspace(f0 + bevel_f, f1 - bevel_f, nu_inner)
            fs = np.concatenate(([f0], f_inner, [f1]))

            grid_v = []
            grid_uv = []
            for iu, frac in enumerate(fs):
                u_m = seg['u0'] + frac * seg['length']
                is_u_edge = (iu == 0 or iu == len(fs) - 1)
                col_v = []
                col_uv = []
                for iy, y in enumerate(ys):
                    is_y_edge = (iy == 0 or iy == len(ys) - 1)
                    d = d_edge if (is_u_edge or is_y_edge) else d_face
                    col_v.append(bm.verts.new(seg_point_b(seg, float(frac), d, float(y))))
                    col_uv.append((u_m / 0.520, (float(y) - y_bot) / (y_top - y_bot)))
                grid_v.append(col_v)
                grid_uv.append(col_uv)

            for iu in range(len(fs) - 1):
                for iy in range(len(ys) - 1):
                    f = bm.faces.new((
                        grid_v[iu][iy],
                        grid_v[iu + 1][iy],
                        grid_v[iu + 1][iy + 1],
                        grid_v[iu][iy + 1],
                    ))
                    f.material_index = 0
                    for lp, (ci, cj) in zip(f.loops, [(iu, iy), (iu + 1, iy), (iu + 1, iy + 1), (iu, iy + 1)]):
                        lp[uv_layer].uv = grid_uv[ci][cj]
                    orient_face_e(f, seg['nx'], 0.0, seg['nz'])

    return finish_bmesh_object('BW_PROTECTIVE_GLASS_ENCLOSURE', bm, [MAT_GLASS_ENCLOSURE])


# ---------------------------------------------------------------------------
# Build All 7 High-Poly Objects, Save .blend, Export .glb & Orthogonalize Tangents
# ---------------------------------------------------------------------------
objs = [
    build_fluted_stone_backing(),
    build_weir_and_trough(),
    build_bronze_mullions(),
    build_mimetic_water_curtain(),
    build_plunge_pool(),
    build_caustic_skirt(),
    build_protective_glass_enclosure(),
]

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    use_selection=True,
    export_format='GLB',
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

# ---------------------------------------------------------------------------
# True Raytraced Cycles Inspection Renders (Strictly AFTER GLB Export!)
# ---------------------------------------------------------------------------
# For Cycles raytraced transmission preview, set water Base Color to pure clear [0.92, 0.98, 1.0]
# (the packed HydroPack texture was already exported into the GLB above!)
for wmat in (MAT_WATER_CURTAIN, MAT_PLUNGE_POOL):
    bsdf = wmat.node_tree.nodes['Principled BSDF']
    for lk in list(bsdf.inputs['Base Color'].links):
        wmat.node_tree.links.remove(lk)
    bsdf.inputs['Base Color'].default_value = (0.90, 0.97, 1.0, 1.0)

objs[5].hide_render = True  # hide helper caustic strip during pure raytraced studio render

# Add studio floor, counter top nose & copper plinth stand-in for faithful visual context
ctx_bm = bmesh.new()
ctx_uv = ctx_bm.loops.layers.uv.new('UVMap')
for seg in SEGMENTS:
    add_swept_profile_strip(ctx_bm, ctx_uv, seg, 0.0, 1.0, [(0.068, 0.018, 0.0), (0.068, 0.270, 1.0)], mat_idx=0)
    add_swept_profile_strip(ctx_bm, ctx_uv, seg, 0.0, 1.0, [(0.072, 0.920, 0.0), (0.088, 1.060, 1.0)], mat_idx=1)
    add_swept_profile_strip(ctx_bm, ctx_uv, seg, 0.0, 1.0, [(0.068, 0.018, 0.0), (2.200, 0.018, 1.0)], mat_idx=2)
MAT_COPPER_CTX = build_solid_pbr_mat('CtxCopper', (0.72, 0.42, 0.22, 1.0), metallic=0.92, roughness=0.22)
MAT_PEWTER_CTX = build_solid_pbr_mat('CtxPewter', (0.38, 0.41, 0.45, 1.0), metallic=0.88, roughness=0.26)
MAT_FLOOR_CTX = build_solid_pbr_mat('CtxFloor', (0.035, 0.038, 0.044, 1.0), metallic=0.0, roughness=0.28)
ctx_obj = finish_bmesh_object('CTX_STANDIN', ctx_bm, [MAT_COPPER_CTX, MAT_PEWTER_CTX, MAT_FLOOR_CTX])

# Add realistic grazing top cyan & bottom warm area lights inside cavity + foyer ambient key
for lname, e_pos, e_aim, energy, col, sx, sy in [
    ('TopCyanGraze', (9.74, 0.902, -8.20), (9.74, 0.30, -8.20), 28.0, (0.30, 0.85, 1.0), 3.2, 0.03),
    ('BotWarmGraze', (9.75, 0.288, -8.20), (9.74, 0.85, -8.20), 14.0, (1.0, 0.66, 0.26), 2.8, 0.03),
    ('FoyerWarmFill', (7.20, 2.30, -7.50), (9.75, 0.65, -8.30), 65.0, (1.0, 0.88, 0.74), 1.8, 1.2),
]:
    ld = bpy.data.lights.new(lname, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = col
    lo = bpy.data.objects.new(lname, ld)
    lo.location = e2b(*e_pos)
    lo.rotation_euler = (Vector(e2b(*e_aim)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    collection.objects.link(lo)

world_b = bpy.data.worlds.new('WaterfallWorld')
scene.world = world_b
world_b.use_nodes = True
bg = world_b.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.015, 0.020, 0.028, 1.0)
bg.inputs[1].default_value = 0.65

scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    scene.cycles.device = 'GPU'
except Exception as exc:
    print('Cycles Metal note:', exc)

scene.render.resolution_x = 1440
scene.render.resolution_y = 810

cam_d = bpy.data.cameras.new('WaterfallCam')
cam_d.lens = 50
cam_o = bpy.data.objects.new('WaterfallCam', cam_d)
collection.objects.link(cam_o)
scene.camera = cam_o

# Render 1: Macro oblique close-up of center mullion + fluted obsidian slate + cascading water cords + plunge pool
cam_o.location = e2b(8.62, 0.68, -8.35)
cam_o.rotation_euler = (Vector(e2b(9.74, 0.58, -8.85)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = str(RENDER_DIR / 'waterfall_closeup_cycles.png')
bpy.ops.render.render(write_still=True)

# Render 2: Multi-bay elevation view matching Option A detail camera
cam_d.lens = 38
cam_o.location = e2b(7.35, 0.92, -8.45)
cam_o.rotation_euler = (Vector(e2b(9.82, 0.60, -8.45)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = str(RENDER_DIR / 'waterfall_bay_elevation.png')
bpy.ops.render.render(write_still=True)

stats = {}
total_tris = 0
for o in objs:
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
            'x': [round(min(p.x for p in bb), 4), round(max(p.x for p in bb), 4)],
            'y': [round(min(p.z for p in bb), 4), round(max(p.z for p in bb), 4)],
            'z': [round(min(-p.y for p in bb), 4), round(max(-p.y for p in bb), 4)],
        },
    }

(ROOT / 'step4-waterfall-stats.json').write_text(json.dumps({'totalTris': total_tris, 'objects': stats}, indent=2))
print('STEP4_BAR_WATERFALL_OK', json.dumps({'totalTris': total_tris, 'objects': stats, 'glbBytes': OUT_GLB.stat().st_size}, indent=2))
