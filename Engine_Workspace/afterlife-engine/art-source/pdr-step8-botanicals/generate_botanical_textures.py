#!/usr/bin/env python3
"""
Procedural High-Resolution Layered PBR Botanical Atlas Generator (`Step 8 v31`):
Generates 1024x1024 botanical leaf venation & stem textures (`BaseColor`, `Normal`, `ORM`)
plus 512x512 volcanic humus, bryophyte moss & wet river-pebble substrate maps:

4-Quadrant Leaf Atlas (`UV0`, `v=0` at bottom in OpenGL / PIL `y = (1 - v) * H`):
  - Q0 (`u in [0.0, 0.5], v in [0.0, 0.5]`): Kentia / Parlor Palm (*Howea forsteriana*)
      lance leaflet with central raised midrib, fine parallel monocot veins & olive petiole base.
  - Q1 (`u in [0.5, 1.0], v in [0.0, 0.5]`): *Monstera deliciosa* & *Philodendron*
      glossy rainforest jade blade with lighter chartreuse primary midrib & pinnate lateral veins.
  - Q2 (`u in [0.0, 0.5], v in [0.5, 1.0]`): *Strelitzia nicolai* (White Bird of Paradise)
      architectural blue-emerald paddle leaf with warm gold-green midrib & fine 65-deg feather veins.
  - Q3 (`u in [0.5, 1.0], v in [0.5, 1.0]`): *Sansevieria trifasciata 'Laurentii'*
      cross-banded deep cypress succulent blade with signature warm golden-chartreuse margins!
"""
import os
import numpy as np
from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures')
os.makedirs(OUT_DIR, exist_ok=True)


def hash_noise(x: np.ndarray, y: np.ndarray, seed: int = 0) -> np.ndarray:
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    xf = x - xi
    yf = y - yi
    ux = xf * xf * (3.0 - 2.0 * xf)
    uy = yf * yf * (3.0 - 2.0 * yf)

    def h(ix, iy):
        n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)

    v00 = h(xi, yi)
    v10 = h(xi + 1, yi)
    v01 = h(xi, yi + 1)
    v11 = h(xi + 1, yi + 1)
    return (v00 * (1 - ux) + v10 * ux) * (1 - uy) + (v01 * (1 - ux) + v11 * ux) * uy


def fbm(x: np.ndarray, y: np.ndarray, seed: int = 1, octaves: int = 4) -> np.ndarray:
    val = np.zeros_like(x, dtype=np.float32)
    amp = 0.5
    fx, fy = x.copy(), y.copy()
    for o in range(octaves):
        val += amp * hash_noise(fx, fy, seed + o * 31)
        fx *= 2.03
        fy *= 2.01
        amp *= 0.5
    return val


def height_to_normal(height: np.ndarray, strength: float = 2.5) -> np.ndarray:
    dy, dx = np.gradient(height)
    nx = -dx * strength
    ny = dy * strength  # OpenGL +Y tangent normal
    nz = np.ones_like(height)
    inv = 1.0 / np.maximum(1e-6, np.sqrt(nx * nx + ny * ny + nz * nz))
    rgb = np.stack([0.5 + 0.5 * nx * inv, 0.5 + 0.5 * ny * inv, 0.5 + 0.5 * nz * inv], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def build_leaf_atlas(size: int = 1024):
    half = size // 2
    albedo = np.zeros((size, size, 3), dtype=np.float32)
    height = np.zeros((size, size), dtype=np.float32)
    rough = np.full((size, size), 0.34, dtype=np.float32)
    ao = np.ones((size, size), dtype=np.float32)

    # Local quadrant coordinates: lu in [0, 1] across width (`0.5` = midrib),
    # lv in [0, 1] from leaf base (`0`) to leaf tip (`1`).
    u1d = np.linspace(0.0, 1.0, half, endpoint=False) + 0.5 / half
    v1d = np.linspace(1.0, 0.0, half, endpoint=False) - 0.5 / half  # top row is lv=1, bottom row is lv=0
    lu, lv = np.meshgrid(u1d, v1d)
    dist_mid = np.abs(lu - 0.5) * 2.0  # 0 at midrib, 1 at outer edge

    # -------------------------------------------------------------------------
    # Q0 (Bottom-Left in UV -> rows [half:size, 0:half]): Kentia Palm Leaflet & Cane
    # -------------------------------------------------------------------------
    n0 = fbm(lu * 14.0, lv * 18.0, seed=11)
    midrib0 = np.exp(-((dist_mid / 0.065) ** 2))
    parallel_veins = 0.5 + 0.5 * np.cos(dist_mid * np.pi * 26.0)
    base_olive = np.exp(-((lv / 0.14) ** 2))
    tip_warm = np.clip((lv - 0.82) / 0.18, 0.0, 1.0)

    col0 = (
        np.array([0.115, 0.295, 0.132])[None, None, :] * (0.86 + 0.28 * n0[:, :, None])
        + np.array([0.105, 0.185, 0.065])[None, None, :] * (midrib0 * (1.0 - 0.55 * lv))[:, :, None]
        + np.array([0.025, 0.052, 0.018])[None, None, :] * (parallel_veins * 0.45)[:, :, None]
        + np.array([0.110, 0.085, 0.025])[None, None, :] * (base_olive * 0.65)[:, :, None]
        + np.array([0.045, 0.075, 0.015])[None, None, :] * (tip_warm * 0.45)[:, :, None]
    )
    h0 = 0.48 * midrib0 * (1.0 - 0.45 * lv) + 0.10 * parallel_veins + 0.06 * n0
    r0 = 0.29 + 0.07 * (1.0 - parallel_veins) + 0.10 * base_olive - 0.04 * midrib0
    ao0 = 0.88 + 0.12 * parallel_veins - 0.08 * np.exp(-(((dist_mid - 0.07) / 0.03) ** 2))

    albedo[half:, :half] = col0
    height[half:, :half] = h0
    rough[half:, :half] = r0
    ao[half:, :half] = ao0

    # -------------------------------------------------------------------------
    # Q1 (Bottom-Right in UV -> rows [half:size, half:size]): Monstera / Philodendron
    # -------------------------------------------------------------------------
    n1 = fbm(lu * 10.0, lv * 10.0, seed=29)
    midrib1 = np.exp(-((dist_mid / (0.058 * (1.05 - 0.65 * lv))) ** 2))
    # Pinnate herringbone lateral veins arching from midrib toward margin
    vein_coord = lv * 8.5 - 1.35 * (dist_mid ** 1.25)
    lat_vein = np.exp(-(((np.abs(np.sin(vein_coord * np.pi))) / 0.11) ** 2)) * np.clip(dist_mid * 5.0, 0.0, 1.0) * (1.0 - 0.35 * dist_mid)
    pillow1 = np.sin(np.clip(vein_coord * np.pi, 0, 100)) ** 2 * (1.0 - midrib1)
    vein_mask1 = np.maximum(midrib1, 0.72 * lat_vein)

    col1 = (
        np.array([0.092, 0.258, 0.118])[None, None, :] * (0.85 + 0.30 * n1[:, :, None])
        + np.array([0.035, 0.075, 0.025])[None, None, :] * pillow1[:, :, None] * 0.35
        + np.array([0.165, 0.265, 0.085])[None, None, :] * vein_mask1[:, :, None] * 0.75
    )
    h1 = 0.55 * midrib1 + 0.26 * lat_vein + 0.18 * pillow1 + 0.05 * n1
    r1 = 0.24 + 0.08 * n1 + 0.07 * vein_mask1
    ao1 = 0.90 + 0.10 * pillow1 - 0.10 * lat_vein * (1.0 - midrib1)

    albedo[half:, half:] = col1
    height[half:, half:] = h1
    rough[half:, half:] = r1
    ao[half:, half:] = ao1

    # -------------------------------------------------------------------------
    # Q2 (Top-Left in UV -> rows [0:half, 0:half]): Strelitzia / Calathea Paddle Leaf
    # -------------------------------------------------------------------------
    n2 = fbm(lu * 12.0, lv * 14.0, seed=53)
    midrib2 = np.exp(-((dist_mid / (0.052 * (1.1 - 0.55 * lv))) ** 2))
    # Fine 65-degree feather-parallel lateral striations characteristic of Bird of Paradise!
    feather_phase = (lv * 42.0 - dist_mid * 11.5) * np.pi
    feather = 0.5 + 0.5 * np.cos(feather_phase)
    calathea_band = 0.5 + 0.5 * np.cos((lv * 11.0 - dist_mid * 3.2) * np.pi)

    col2 = (
        np.array([0.102, 0.278, 0.172])[None, None, :] * (0.88 + 0.24 * n2[:, :, None])
        + np.array([0.048, 0.105, 0.048])[None, None, :] * (calathea_band * 0.32 * (1.0 - dist_mid * 0.5))[:, :, None]
        + np.array([0.245, 0.310, 0.088])[None, None, :] * midrib2[:, :, None] * 0.85
        + np.array([0.018, 0.038, 0.020])[None, None, :] * feather[:, :, None] * 0.35
    )
    h2 = 0.60 * midrib2 + 0.11 * feather + 0.08 * calathea_band + 0.04 * n2
    r2 = 0.31 + 0.06 * (1.0 - feather) - 0.05 * midrib2 + 0.05 * n2
    ao2 = 0.90 + 0.10 * feather - 0.07 * np.exp(-(((dist_mid - 0.06) / 0.025) ** 2))

    albedo[:half, :half] = col2
    height[:half, :half] = h2
    rough[:half, :half] = r2
    ao[:half, :half] = ao2

    # -------------------------------------------------------------------------
    # Q3 (Top-Right in UV -> rows [0:half, half:size]): Sansevieria Laurentii
    # -------------------------------------------------------------------------
    n3 = fbm(lu * 16.0, lv * 22.0, seed=79)
    wiggle = 0.06 * (fbm(lu * 7.0, lv * 18.0, seed=91) - 0.5)
    # Iconic horizontal mottled sage-silver cross-banding + warm golden margin!
    cross_band = 0.5 + 0.5 * np.sin((lv * 17.5 + wiggle * 8.0 + 0.22 * fbm(lu * 9.0, lv * 9.0, seed=103)) * 2.0 * np.pi)
    cross_band = np.clip((cross_band - 0.32) / 0.55, 0.0, 1.0)
    gold_margin = np.clip((dist_mid - (0.74 + wiggle)) / 0.10, 0.0, 1.0)
    long_grooves = 0.5 + 0.5 * np.cos(lu * np.pi * 48.0)

    center_col = (
        np.array([0.095, 0.235, 0.130])[None, None, :] * (1.0 - 0.55 * cross_band[:, :, None])
        + np.array([0.235, 0.395, 0.245])[None, None, :] * (0.65 * cross_band[:, :, None])
    ) * (0.90 + 0.20 * n3[:, :, None])
    margin_col = np.array([0.565, 0.615, 0.195])[None, None, :] * (0.88 + 0.22 * n3[:, :, None])
    col3 = center_col * (1.0 - gold_margin[:, :, None]) + margin_col * gold_margin[:, :, None]

    h3 = -0.22 * (1.0 - dist_mid * dist_mid) + 0.09 * long_grooves + 0.06 * gold_margin + 0.04 * cross_band
    r3 = 0.30 + 0.05 * (1.0 - long_grooves) + 0.04 * n3
    ao3 = 0.92 + 0.08 * long_grooves

    albedo[:half, half:] = col3
    height[:half, half:] = h3
    rough[:half, half:] = r3
    ao[:half, half:] = ao3

    # Convert rich botanical values cleanly to deep rainforest-emerald sRGB 8-bit PNGs
    albedo_srgb = np.clip(np.power(np.clip(albedo * 0.62, 0.0, 1.0), 1.0 / 1.85) * 255.0, 0, 255).astype(np.uint8)
    nrm_rgb = height_to_normal(height, strength=3.4)
    orm_rgb = np.stack([
        np.clip(ao * 255.0, 0, 255),
        np.clip(rough * 255.0, 0, 255),
        np.zeros_like(ao),  # metallic = 0.0
    ], axis=-1).astype(np.uint8)

    Image.fromarray(albedo_srgb).save(os.path.join(OUT_DIR, 'S8_Botanical_BaseColor.png'))
    Image.fromarray(nrm_rgb).save(os.path.join(OUT_DIR, 'S8_Botanical_Normal.png'))
    Image.fromarray(orm_rgb).save(os.path.join(OUT_DIR, 'S8_Botanical_ORM.png'))

    # -------------------------------------------------------------------------
    # Substrate Atlas (`512x512`): Left half = Moist Volcanic Humus & Cushion Moss,
    # Right half = Smooth Dark Basalt River Pebbles
    # -------------------------------------------------------------------------
    s_sz = 512
    su, sv = np.meshgrid(np.linspace(0, 1, s_sz, endpoint=False), np.linspace(0, 1, s_sz, endpoint=False))
    sn1 = fbm(su * 24.0, sv * 24.0, seed=201, octaves=5)
    sn2 = fbm(su * 52.0, sv * 52.0, seed=233, octaves=4)
    moss_patch = np.clip((fbm(su * 7.5, sv * 7.5, seed=257, octaves=4) - 0.48) / 0.22, 0.0, 1.0)
    is_pebble = (su >= 0.5).astype(np.float32)

    soil_col = (
        np.array([0.042, 0.032, 0.024])[None, None, :] * (0.70 + 0.65 * sn1[:, :, None]) * (1.0 - moss_patch[:, :, None])
        + np.array([0.085, 0.215, 0.072])[None, None, :] * (0.75 + 0.55 * sn2[:, :, None]) * moss_patch[:, :, None]
    )
    pebble_col = np.array([0.065, 0.070, 0.076])[None, None, :] * (0.78 + 0.45 * sn1[:, :, None])
    sub_albedo = soil_col * (1.0 - is_pebble[:, :, None]) + pebble_col * is_pebble[:, :, None]
    sub_h = (0.35 * sn1 + 0.25 * sn2 + 0.22 * moss_patch) * (1.0 - is_pebble) + (0.10 * sn1) * is_pebble
    sub_rough = (0.86 - 0.08 * moss_patch) * (1.0 - is_pebble) + (0.28 + 0.12 * sn1) * is_pebble
    sub_ao = (0.76 + 0.24 * sn1) * (1.0 - is_pebble) + (0.88 + 0.12 * sn1) * is_pebble

    sub_srgb = np.clip(np.power(np.clip(sub_albedo, 0.0, 1.0), 1.0 / 2.2) * 255.0, 0, 255).astype(np.uint8)
    sub_nrm = height_to_normal(sub_h, strength=2.6)
    sub_orm = np.stack([
        np.clip(sub_ao * 255.0, 0, 255),
        np.clip(sub_rough * 255.0, 0, 255),
        np.zeros_like(sub_ao),
    ], axis=-1).astype(np.uint8)

    Image.fromarray(sub_srgb).save(os.path.join(OUT_DIR, 'S8_Substrate_BaseColor.png'))
    Image.fromarray(sub_nrm).save(os.path.join(OUT_DIR, 'S8_Substrate_Normal.png'))
    Image.fromarray(sub_orm).save(os.path.join(OUT_DIR, 'S8_Substrate_ORM.png'))
    print(f'Generated 6 layered PBR botanical textures in {OUT_DIR}')


if __name__ == '__main__':
    build_leaf_atlas(1024)
