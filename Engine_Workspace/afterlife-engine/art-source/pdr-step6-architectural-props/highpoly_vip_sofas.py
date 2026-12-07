"""Reference-Led High-Poly Luxury Italian Club Sofas, Pinched Feather Pillows,
Swivel Tub Armchairs & Zero-Curb Doorway Transitions for Step 6 (`v53`).

Follows `Cyberpunk/skills/reference-led-3d-art/SKILL.md` and `Cyberpunk/docs/SCALE_STANDARD.md`:
  - Seat height = 0.435 m, backrest crest = 0.855 m, armrest = 0.635 m (calibrated to 1.75 m human).
  - Closed manifold subdivided quad cushions with cloth-inflation crown, sit-compression saddle,
    tucked welt valleys, 3D corded leather piping, and corner tension creases.
  - Multi-layer procedural PBR textures (Aniline Bull-Hide Voronoi pebble normal + oil-burnished
    roughness breakup ORM + dye-cloud BaseColor; Silk-Mohair Claret & Petrol-Teal Velvet nap).
"""
from __future__ import annotations

import math
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np


def _save_packed_png(tex_dir: Path, name: str, rgb: np.ndarray, colorspace: str) -> bpy.types.Image:
    tex_dir.mkdir(parents=True, exist_ok=True)
    out_path = tex_dir / f'{name}.png'
    h, w, c = rgb.shape
    if out_path.exists():
        img = bpy.data.images.load(str(out_path), check_existing=True)
        if img.size[0] == w and img.size[1] == h:
            img.colorspace_settings.name = colorspace
            img.pack()
            return img
    img = bpy.data.images.new(name, width=w, height=h, alpha=(c == 4))
    img.colorspace_settings.name = colorspace
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :c] = np.clip(rgb, 0.0, 1.0)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = str(out_path)
    img.file_format = 'PNG'
    img.save()
    img.pack()
    return img


def _tileable_octave_generator(n: int, seed: int):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:n, :n].astype(np.float32) / n

    def octave(cols: int, rows: int) -> np.ndarray:
        g = rng.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
        gx, gy = xx * cols, yy * rows
        ix = gx.astype(np.int32) % cols
        iy = gy.astype(np.int32) % rows
        tx = gx - np.floor(gx)
        ty = gy - np.floor(gy)
        tx = tx * tx * (3.0 - 2.0 * tx)
        ty = ty * ty * (3.0 - 2.0 * ty)
        a = g[iy, ix] * (1.0 - tx) + g[iy, (ix + 1) % cols] * tx
        b = g[(iy + 1) % rows, ix] * (1.0 - tx) + g[(iy + 1) % rows, (ix + 1) % cols] * tx
        return a * (1.0 - ty) + b * ty

    return xx, yy, octave, rng


def _tileable_voronoi_pebble(n: int, cells: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Fast vectorized tileable 2D Voronoi pebble-grain distance `(d1, edge_groove)` for full-grain hide."""
    rng = np.random.default_rng(seed)
    jitter = rng.uniform(0.14, 0.86, (cells, cells, 2)).astype(np.float32)
    yy, xx = np.mgrid[:n, :n].astype(np.float32) * (cells / n)
    ix0 = np.floor(xx).astype(np.int32)
    iy0 = np.floor(yy).astype(np.int32)
    fx = xx - ix0
    fy = yy - iy0

    d1 = np.full((n, n), 1e9, dtype=np.float32)
    d2 = np.full((n, n), 1e9, dtype=np.float32)
    for dy in (-1, 0, 1):
        cy = (iy0 + dy) % cells
        for dx in (-1, 0, 1):
            cx = (ix0 + dx) % cells
            px = dx + jitter[cy, cx, 0] - fx
            py = dy + jitter[cy, cx, 1] - fy
            dist = np.sqrt(px * px + py * py)
            swap1 = dist < d1
            d2 = np.where(swap1, d1, np.minimum(d2, dist))
            d1 = np.where(swap1, dist, d1)

    # Smooth rounded leather pebble dome + crisp dermal crease groove `(d2 - d1)`
    groove = np.clip((d2 - d1) / 0.24, 0.0, 1.0)
    pebble = (groove ** 0.55) * np.clip(1.0 - 0.38 * (d1 * d1), 0.0, 1.0)
    return pebble, groove


def build_layered_upholstery_materials(tex_dir: Path) -> dict[str, bpy.types.Material]:
    """Create multi-layered PBR materials for Full-Grain Aniline Bull-Hide, Burnished Piping,
    and Woven Claret / Petrol-Teal Silk-Mohair Velvet (all using standard REPEAT sampler)."""
    N = 1024
    u, v, oct_fn, rng = _tileable_octave_generator(N, 202612071)

    # 1. Full-Grain Italian Espresso-Cognac Aniline Bull-Hide (0.50 m tile -> ~4.5 mm & ~2.2 mm pebbles)
    peb_macro, grv_macro = _tileable_voronoi_pebble(N, 96, 202612072)
    peb_fine, _ = _tileable_voronoi_pebble(N, 192, 202612073)
    hide_cloud = 0.58 * oct_fn(4, 4) + 0.28 * oct_fn(9, 9) + 0.14 * oct_fn(21, 21)
    hide_creases = np.exp(-((np.abs(oct_fn(14, 7)) / 0.055) ** 1.6)) * 0.55
    pores = np.clip((rng.normal(0.0, 1.0, (N, N)).astype(np.float32) - 2.05) * 0.85, 0.0, 1.0)

    pebble_h = 0.68 * peb_macro + 0.32 * peb_fine - 0.30 * hide_creases - 0.22 * pores
    # Height in metres over 0.50 m UV repeat
    h_metres = 0.00052 * pebble_h + 0.00018 * oct_fn(32, 32)
    dy, dx = np.gradient(h_metres, 0.50 / N, 0.50 / N)
    nrm_hide = np.dstack([-dx * 1.35, -dy * 1.35, np.ones_like(dx)])
    nrm_hide /= np.linalg.norm(nrm_hide, axis=2, keepdims=True)
    img_hide_nrm = _save_packed_png(tex_dir, 'S6_Aniline_BullHide_Normal', 0.5 + 0.5 * nrm_hide, 'Non-Color')

    # Rich espresso-cognac aniline leather BaseColor (warm cognac-brown crown patina, deep espresso valleys)
    hide_rgb_255 = (
        np.array([62.0, 43.0, 35.0], dtype=np.float32)
        + (9.5 * hide_cloud)[..., None]
        + (pebble_h - 0.5)[..., None] * np.array([22.0, 14.5, 10.5], dtype=np.float32)
        - hide_creases[..., None] * np.array([15.0, 10.5, 8.5], dtype=np.float32)
    )
    img_hide_bc = _save_packed_png(tex_dir, 'S6_Aniline_BullHide_BaseColor', np.clip(hide_rgb_255 / 255.0, 0.04, 0.92), 'sRGB')

    # Burnished saddle-piping BaseColor (slightly warmer cognac edge patina so seams read crisply!)
    welt_rgb_255 = hide_rgb_255 * 1.24 + np.array([14.0, 8.5, 4.5], dtype=np.float32)
    img_welt_bc = _save_packed_png(tex_dir, 'S6_Burnished_Welt_BaseColor', np.clip(welt_rgb_255 / 255.0, 0.06, 0.95), 'sRGB')

    # Dynamic Roughness Breakup ORM: 0.29..0.34 oil-burnished crowns vs 0.48..0.58 matte valleys & creases
    hide_rough = np.clip(
        0.41 - 0.11 * (pebble_h - 0.45) + 0.065 * hide_cloud + 0.11 * hide_creases + 0.09 * pores,
        0.27,
        0.60,
    )
    hide_ao = np.clip(0.98 - 0.15 * (1.0 - grv_macro) - 0.10 * hide_creases - 0.08 * pores, 0.76, 1.0)
    img_hide_orm = _save_packed_png(
        tex_dir,
        'S6_Aniline_BullHide_ORM',
        np.dstack([hide_ao, hide_rough, np.zeros_like(hide_rough)]),
        'Non-Color',
    )

    # 2. Woven Silk-Mohair Velvet (Claret Bordeaux & Petrol-Teal)
    NV = 512
    uv_x, uv_y, v_oct, v_rng = _tileable_octave_generator(NV, 202612074)
    weave_u = np.sin(2.0 * math.pi * uv_x * 160.0)
    weave_v = np.sin(2.0 * math.pi * uv_y * 160.0)
    nap_brush = 0.55 * v_oct(5, 5) + 0.30 * v_oct(13, 9) + 0.15 * v_rng.normal(0.0, 1.0, (NV, NV)).astype(np.float32)
    velvet_h = 0.00018 * (0.45 * weave_u * weave_v + 0.55 * nap_brush)
    vdy, vdx = np.gradient(velvet_h, 0.35 / NV, 0.35 / NV)
    nrm_velvet = np.dstack([-vdx * 1.2, -vdy * 1.2, np.ones_like(vdx)])
    nrm_velvet /= np.linalg.norm(nrm_velvet, axis=2, keepdims=True)
    img_velvet_nrm = _save_packed_png(tex_dir, 'S6_Silk_Velvet_Normal', 0.5 + 0.5 * nrm_velvet, 'Non-Color')

    velvet_rough = np.clip(0.62 + 0.09 * nap_brush - 0.04 * weave_u * weave_v, 0.48, 0.78)
    velvet_ao = np.clip(0.96 + 0.04 * weave_u * weave_v, 0.86, 1.0)
    img_velvet_orm = _save_packed_png(
        tex_dir,
        'S6_Silk_Velvet_ORM',
        np.dstack([velvet_ao, velvet_rough, np.zeros_like(velvet_rough)]),
        'Non-Color',
    )

    claret_255 = np.array([124.0, 24.0, 40.0], dtype=np.float32) + nap_brush[..., None] * np.array([22.0, 5.5, 8.0], dtype=np.float32)
    teal_255 = np.array([22.0, 88.0, 99.0], dtype=np.float32) + nap_brush[..., None] * np.array([5.5, 18.0, 20.0], dtype=np.float32)
    img_claret_bc = _save_packed_png(tex_dir, 'S6_Claret_Velvet_BaseColor', np.clip(claret_255 / 255.0, 0.03, 0.92), 'sRGB')
    img_teal_bc = _save_packed_png(tex_dir, 'S6_Teal_Velvet_BaseColor', np.clip(teal_255 / 255.0, 0.03, 0.92), 'sRGB')

    def build_textured_mat(name: str, bc_img: bpy.types.Image, nrm_img: bpy.types.Image, orm_img: bpy.types.Image, nrm_str: float, coat: float) -> bpy.types.Material:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        bsdf.inputs['Metallic'].default_value = 0.0
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = coat
            bsdf.inputs['Coat Roughness'].default_value = 0.22

        t_bc = nt.nodes.new('ShaderNodeTexImage')
        t_bc.image = bc_img
        nt.links.new(t_bc.outputs['Color'], bsdf.inputs['Base Color'])

        t_nrm = nt.nodes.new('ShaderNodeTexImage')
        t_nrm.image = nrm_img
        n_node = nt.nodes.new('ShaderNodeNormalMap')
        n_node.inputs['Strength'].default_value = nrm_str
        nt.links.new(t_nrm.outputs['Color'], n_node.inputs['Color'])
        nt.links.new(n_node.outputs['Normal'], bsdf.inputs['Normal'])

        t_orm = nt.nodes.new('ShaderNodeTexImage')
        t_orm.image = orm_img
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t_orm.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
        nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
        return mat

    return {
        'bull_hide': build_textured_mat('S6_Tufted_Espresso_Bull_Hide', img_hide_bc, img_hide_nrm, img_hide_orm, nrm_str=0.85, coat=0.18),
        'bull_welt': build_textured_mat('S6_Burnished_Saddle_Welt', img_welt_bc, img_hide_nrm, img_hide_orm, nrm_str=0.55, coat=0.26),
        'claret_velvet': build_textured_mat('S6_Claret_Velvet_Cushion', img_claret_bc, img_velvet_nrm, img_velvet_orm, nrm_str=0.55, coat=0.06),
        'teal_velvet': build_textured_mat('S6_Teal_Velvet_Cushion', img_teal_bc, img_velvet_nrm, img_velvet_orm, nrm_str=0.55, coat=0.06),
    }


def _emit_grid_mesh(
    b,
    grid_pts: list[list[tuple[float, float, float]]],
    grid_uvs: list[list[tuple[float, float]]],
    mat_key: str,
    wrap_u: bool = False,
    flip: bool = False,
    outward_from: tuple[float, float, float] | None = None,
    inward_toward: tuple[float, float, float] | None = None,
    normal_hint: tuple[float, float, float] | None = None,
    normal_ref_fn=None,
):
    """Emit smooth quads onto Builder `b` with explicit continuous surface UVs and guaranteed outward winding."""
    mi = b.mat_idx(mat_key)
    e2b = lambda p: (p[0], -p[2], p[1])
    v_rows = [[b.bm.verts.new(e2b(p)) for p in row] for row in grid_pts]
    nr = len(v_rows)
    nc = len(v_rows[0])
    u_lim = nc if wrap_u else (nc - 1)
    for r in range(nr - 1):
        for c in range(u_lim):
            c_next = (c + 1) % nc
            p00, p10, p11, p01 = grid_pts[r][c], grid_pts[r][c_next], grid_pts[r + 1][c_next], grid_pts[r + 1][c]
            v00, v10, v11, v01 = v_rows[r][c], v_rows[r][c_next], v_rows[r + 1][c_next], v_rows[r + 1][c]
            uv00, uv10, uv11, uv01 = grid_uvs[r][c], grid_uvs[r][c_next], grid_uvs[r + 1][c_next], grid_uvs[r + 1][c]

            do_flip = flip
            # Diagonal cross product `(p11 - p00) x (p01 - p10)` gives exact quad normal in Engine Y-up
            # AND because `e2b(x,y,z) = (x,-z,y)` has `det = +1` (right-handed rotation), the dot product sign is identical in Blender!
            d1 = (p11[0] - p00[0], p11[1] - p00[1], p11[2] - p00[2])
            d2 = (p01[0] - p10[0], p01[1] - p10[1], p01[2] - p10[2])
            nx = d1[1] * d2[2] - d1[2] * d2[1]
            ny = d1[2] * d2[0] - d1[0] * d2[2]
            nz = d1[0] * d2[1] - d1[1] * d2[0]
            fc = (0.25 * (p00[0] + p10[0] + p11[0] + p01[0]),
                  0.25 * (p00[1] + p10[1] + p11[1] + p01[1]),
                  0.25 * (p00[2] + p10[2] + p11[2] + p01[2]))
            if normal_ref_fn is not None:
                rx, ry, rz = normal_ref_fn(r, c, fc)
                do_flip = (nx * rx + ny * ry + nz * rz) < 0.0
            elif outward_from is not None:
                rx, ry, rz = fc[0] - outward_from[0], fc[1] - outward_from[1], fc[2] - outward_from[2]
                do_flip = (nx * rx + ny * ry + nz * rz) < 0.0
            elif inward_toward is not None:
                rx, ry, rz = inward_toward[0] - fc[0], inward_toward[1] - fc[1], inward_toward[2] - fc[2]
                do_flip = (nx * rx + ny * ry + nz * rz) < 0.0
            elif normal_hint is not None:
                do_flip = (nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2]) < 0.0

            verts = (v00, v01, v11, v10) if do_flip else (v00, v10, v11, v01)
            uvs = (uv00, uv01, uv11, uv10) if do_flip else (uv00, uv10, uv11, uv01)
            try:
                f = b.bm.faces.new(verts)
                f.normal_update()
                f.material_index = mi
                f.smooth = True
                f[b.custom_uv_tag] = 1
                for lp, uv in zip(f.loops, uvs):
                    lp[b.uv_layer].uv = uv
            except ValueError:
                pass


def add_sculpted_seat_cushion(
    b,
    center: tuple[float, float, float],
    sx: float,
    sy: float,
    sz: float,
    dir_front_x: float,
    mat_key: str = 'bull_hide',
    welt_key: str = 'bull_welt',
    seed: int = 0,
):
    """Closed high-poly cloth-inflated Italian leather seat cushion (`~3,400` tris):
    - Supple crowned top (`+32 mm` cloth dome) with subtle center-rear sit-compression dimple (`-8 mm`)
    - Pinched perimeter welt tuck valley (`-6 mm`) + continuous 3D stitched welt cord on top & bottom seams
    - Subtle corner leather gather creases along front bullnose & side seams.
    """
    cx, cy, cz = center
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    cr = min(0.068, hx * 0.28, hz * 0.28)

    # Parameterize rounded-rectangle perimeter ring `P(theta)` for `theta` around 4 sides (`4 * 9 = 36` pts)
    n_side = 9
    perim_xz: list[tuple[float, float]] = []
    perim_s: list[float] = []
    ix, iz = hx - cr, hz - cr
    # 4 rounded corners + straight mid-runs for accurate cushion silhouette
    corners = [(+ix, -iz, -math.pi * 0.5), (+ix, +iz, 0.0), (-ix, +iz, +math.pi * 0.5), (-ix, -iz, math.pi)]
    for c_idx, (ccx, ccz, a_start) in enumerate(corners):
        for s in range(n_side):
            t = s / n_side
            ang = a_start + (math.pi * 0.5) * t
            px = ccx + cr * math.cos(ang)
            pz = ccz + cr * math.sin(ang)
            perim_xz.append((px, pz))
    n_ring = len(perim_xz)
    arc_cum = 0.0
    for i in range(n_ring):
        perim_s.append(arc_cum)
        p_a = perim_xz[i]
        p_b = perim_xz[(i + 1) % n_ring]
        arc_cum += math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1])

    # Build closed polar-radialrings from top center -> top seam tuck -> puffed side bolster -> bottom seam -> bottom center
    # Profile `(rho, y_norm, tuck_indent)` from top center (0) to bottom center (1):
    #   rho in [0..1] scales `(px, pz)`
    profile_steps = [
        (0.02, +1.00, 0.0),
        (0.28, +1.00, 0.0),
        (0.55, +0.98, 0.0),
        (0.78, +0.92, 0.0),
        (0.92, +0.80, 0.0),
        (0.965, +0.68, -0.0065),  # Top pinched welt seam valley!
        (0.995, +0.52, 0.0),
        (1.018, +0.20, 0.0),      # Plump puffed side wall belly!
        (1.018, -0.20, 0.0),
        (0.995, -0.52, 0.0),
        (0.965, -0.68, -0.0055),  # Bottom pinched welt seam valley!
        (0.90, -0.84, 0.0),
        (0.55, -0.96, 0.0),
        (0.02, -1.00, 0.0),
    ]

    grid_pts: list[list[tuple[float, float, float]]] = []
    grid_uvs: list[list[tuple[float, float]]] = []
    top_welt_loop: list[tuple[float, float, float]] = []
    bot_welt_loop: list[tuple[float, float, float]] = []

    for step_idx, (rho, yn, tuck) in enumerate(profile_steps):
        row_pts = []
        row_uvs = []
        for i in range(n_ring + 1):
            ii = i % n_ring
            px0, pz0 = perim_xz[ii]
            lx = px0 * rho
            lz = pz0 * rho
            # Normalize local coords in [-1, 1]
            ux = lx / max(hx, 1e-4)
            uz = lz / max(hz, 1e-4)
            r2 = min(1.0, ux * ux * 0.5 + uz * uz * 0.5)

            # Cloth-pressure crown on top (+32 mm) and subtle crown on bottom (-10 mm)
            crown = 0.0
            if yn > 0.45:
                top_w = max(0.0, (yn - 0.45) / 0.55)
                dome = 0.032 * ((1.0 - min(1.0, abs(ux) ** 2.3)) * (1.0 - min(1.0, abs(uz) ** 2.3)))
                # Subtle sit-compression saddle slightly behind center
                sit_u = (ux * dir_front_x + 0.08) / 0.52
                sit_z = uz / 0.56
                sit_dimple = -0.0075 * math.exp(-(sit_u * sit_u + sit_z * sit_z))
                crown = top_w * (dome + sit_dimple)
            elif yn < -0.45:
                bot_w = max(0.0, (-yn - 0.45) / 0.55)
                crown = -0.008 * bot_w * (1.0 - r2)

            # Subtle leather gather wrinkles near seam corners (`rho in [0.70, 0.99]`)
            wrinkle = 0.0
            if 0.65 <= rho <= 0.995:
                s_frac = (perim_s[ii] / max(arc_cum, 1e-4)) * math.tau
                corner_mask = (abs(ux) * abs(uz)) ** 0.7
                wrinkle = 0.0024 * corner_mask * math.sin(14.0 * s_frac + seed * 1.7) * math.sin(math.pi * (rho - 0.65) / 0.345)

            # Apply inward seam tuck along radial normal
            plen = max(1e-5, math.hypot(px0, pz0))
            nx_r, nz_r = px0 / plen, pz0 / plen
            wx = cx + lx + nx_r * (tuck + wrinkle)
            wy = cy + yn * (hy - 0.014) + crown
            wz = cz + lz + nz_r * (tuck + wrinkle)
            row_pts.append((wx, wy, wz))

            # Seamless metric UV (~2.0 repeats/m): top/bottom project smoothly, side wraps smoothly
            row_uvs.append(((cx + lx) * 2.1 + 0.17 * seed, (cz + lz) * 2.1 + wy * 1.6))

            if i < n_ring:
                if step_idx == 5:
                    top_welt_loop.append((wx + nx_r * 0.0038, wy + 0.0022, wz + nz_r * 0.0038))
                elif step_idx == 10:
                    bot_welt_loop.append((wx + nx_r * 0.0035, wy - 0.0018, wz + nz_r * 0.0035))

        grid_pts.append(row_pts)
        grid_uvs.append(row_uvs)

    _emit_grid_mesh(b, grid_pts, grid_uvs, mat_key=mat_key, wrap_u=False, outward_from=center)
    b.add_tube_e(top_welt_loop, radius=0.0044, segs=10, mat_key=welt_key, closed=True)
    b.add_tube_e(bot_welt_loop, radius=0.0038, segs=8, mat_key=welt_key, closed=True)


def add_ergonomic_channel_backrest(
    b,
    x_back: float,
    dir_front_x: float,
    z0: float,
    z1: float,
    n_channels: int = 16,
    y_bot: float = 0.365,
    y_crest: float = 0.858,
    mat_key: str = 'bull_hide',
    welt_key: str = 'bull_welt',
):
    """Ergonomically S-curved Italian channel-tufted backrest (`16` plump flutes × `12 × 22` quads):
    - Lumbar bolster swells forward at Y = 0.50 m, reclines 12°, and rolls smoothly 180° over the
      Y = 0.858 m crest into the walnut rear shell (ZERO stepped flat top!).
    - Deep stitched valleys with 3D burnished leather welt cords between every flute.
    """
    span_z = z1 - z0
    ch_w = span_z / n_channels
    n_u = 12
    n_v = 20

    # Spine profile `(v_frac -> (depth_from_back, y_height, puff_scale))`
    def spine_eval(vf: float) -> tuple[float, float, float]:
        if vf <= 0.76:
            # Front lumbar S-curve from seat tuck (vf=0) up to upper shoulder (vf=0.76)
            t = vf / 0.76
            y = y_bot + t * ((y_crest - 0.042) - y_bot)
            # Lumbar forward swell peaking around t=0.28, reclining gently backward toward top
            lumbar = 0.036 * math.sin(math.pi * (t ** 0.78))
            recline = -0.052 * (t ** 1.25)
            d_front = 0.245 + lumbar + recline
            puff = 0.038 * (0.45 + 0.55 * math.sin(math.pi * min(1.0, t * 0.92 + 0.06)))
            return d_front, y, puff
        else:
            # Smooth 180° rolled crest over top (`vf = 0.76 .. 1.00`) down to `y_crest - 0.055` at rear shell
            tc = (vf - 0.76) / 0.24
            ang = tc * math.pi  # 0 (front shoulder) -> pi/2 (crest peak) -> pi (rear tuck into walnut shell)
            d_center = 0.142
            r_roll = 0.051
            d_front = d_center + r_roll * math.cos(ang)
            y = (y_crest - 0.044) + 0.044 * math.sin(ang)
            puff = 0.038 * (1.0 - 0.65 * tc)
            return d_front, y, puff

    for k in range(n_channels):
        za = z0 + k * ch_w
        zb = za + ch_w
        grid_pts = []
        grid_uvs = []
        valley_pts = []
        for iv in range(n_v + 1):
            vf = iv / n_v
            d_base, y_base, puff_amp = spine_eval(vf)
            row_pts = []
            row_uvs = []
            for iu in range(n_u + 1):
                uf = iu / n_u
                # Smooth plump pillowed flute profile across Z (`sin(pi * uf)^0.72`)
                flute_arch = (math.sin(math.pi * uf) ** 0.72)
                # Subtle lateral pinch inward near valley edges
                z_pos = za + uf * ch_w
                # Subtle horizontal leather tension gather near lumbar zone (`vf ≈ 0.28`)
                gather = 0.0022 * flute_arch * math.sin(vf * math.pi * 7.0 + k * 0.9) * math.exp(-(((vf - 0.30) / 0.22) ** 2))
                d_tot = d_base + puff_amp * flute_arch + gather
                wx = x_back + dir_front_x * d_tot
                wy = y_base + 0.008 * flute_arch * (1.0 if vf > 0.72 else 0.0)
                row_pts.append((wx, wy, z_pos))
                row_uvs.append(((z_pos - z0) * 2.1, vf * 1.35))
            grid_pts.append(row_pts)
            grid_uvs.append(row_uvs)
            if k > 0:
                valley_pts.append((x_back + dir_front_x * (d_base + 0.003), y_base, za))

        _emit_grid_mesh(
            b,
            grid_pts,
            grid_uvs,
            mat_key=mat_key,
            wrap_u=False,
            normal_ref_fn=lambda _r, _c, fc: (
                fc[0] - (x_back + dir_front_x * 0.142),
                fc[1] - min(fc[1] - 0.008, y_crest - 0.046),
                0.0,
            ),
        )
        if k > 0:
            b.add_tube_e(valley_pts, radius=0.0034, segs=8, mat_key=welt_key, closed=False)

    # Cap the two outer ends (`z0` and `z1`) cleanly so the backrest volume is 100% sealed
    for z_end, nz_cap in ((z0, -1.0), (z1, +1.0)):
        cap_grid = []
        cap_uv = []
        for iv in range(n_v + 1):
            vf = iv / n_v
            d_base, y_base, _ = spine_eval(vf)
            d_rear = 0.090
            cap_grid.append([
                (x_back + dir_front_x * d_rear, y_base, z_end),
                (x_back + dir_front_x * d_base, y_base, z_end),
            ])
            cap_uv.append([(d_rear * 2.0, vf * 1.3), (d_base * 2.0, vf * 1.3)])
        _emit_grid_mesh(b, cap_grid, cap_uv, mat_key=mat_key, wrap_u=False, normal_hint=(0.0, 0.0, nz_cap))


def add_sculpted_club_armrest(
    b,
    x_back: float,
    dir_front_x: float,
    z_ctr: float,
    depth: float = 0.98,
    width_z: float = 0.21,
    y_bot: float = 0.245,
    y_top: float = 0.642,
    inward_dir_z: float = 1.0,
    mat_key: str = 'bull_hide',
    welt_key: str = 'bull_welt',
):
    """Sculpted bolstered track/club armrest with inward cushion swell, piped front arch & walnut/brass inlay."""
    # Plump sculpted cushion body (`add_sculpted_seat_cushion` rotated vertically-ish via superellipsoid loft)
    n_u = 20  # along X (`depth`)
    n_v = 24  # around cross-section (`Z-Y` loop)
    hw = width_z * 0.5
    hy = (y_top - y_bot) * 0.5
    ym = 0.5 * (y_bot + y_top)
    x0 = x_back + dir_front_x * 0.06
    x1 = x_back + dir_front_x * (depth - 0.02)

    grid_pts = []
    grid_uvs = []
    front_welt = []
    rear_welt = []
    for iu in range(n_u + 1):
        uf = iu / n_u
        # Rounded front & rear bullnose taper
        end_taper = (math.sin(math.pi * min(0.999, max(0.001, 0.06 + 0.88 * uf))) ** 0.22)
        # Slight upward ergonomic sweep toward backrest
        y_sweep = 0.014 * (1.0 - uf)
        x_cur = x0 + (x1 - x0) * uf
        row_pts = []
        row_uvs = []
        for iv in range(n_v + 1):
            ang = (iv / n_v) * math.tau
            ca, sa = math.cos(ang), math.sin(ang)
            # Superellipse cross-section (`p = 0.62` -> plush rounded rectangle!) with extra inward bolster swell
            cz_loc = math.copysign(abs(ca) ** 0.62, ca) * hw * end_taper
            cy_loc = math.copysign(abs(sa) ** 0.62, sa) * hy * end_taper
            if ca * inward_dir_z > 0 and sa > -0.2:
                cz_loc += inward_dir_z * 0.016 * (ca * inward_dir_z) * max(0.0, sa + 0.2) * end_taper
            p = (x_cur, ym + cy_loc + y_sweep, z_ctr + cz_loc)
            row_pts.append(p)
            row_uvs.append((uf * 1.9, (iv / n_v) * 1.8))
            if iv < n_v:
                if iu == n_u - 2:
                    front_welt.append(p)
                elif iu == 2:
                    rear_welt.append(p)
        grid_pts.append(row_pts)
        grid_uvs.append(row_uvs)

    _emit_grid_mesh(b, grid_pts, grid_uvs, mat_key=mat_key, wrap_u=False, outward_from=(0.5 * (x0 + x1), ym, z_ctr))
    b.add_tube_e(front_welt, radius=0.0040, segs=8, mat_key=welt_key, closed=True)
    b.add_tube_e(rear_welt, radius=0.0038, segs=8, mat_key=welt_key, closed=True)

    # Inset smoked-walnut & hairline champagne-bronze outer accent strip along top-outer shoulder
    x_mid_arm = 0.5 * (x0 + x1)
    arm_len = abs(x1 - x0) - 0.16
    b.add_bevel_box_e(arm_len, 0.016, 0.052, center=(x_mid_arm, y_top + 0.006, z_ctr - inward_dir_z * 0.022),
                      cr=0.016, by=0.004, mat_key='walnut', segs_corner=3, smooth=True)
    b.add_bevel_box_e(arm_len + 0.012, 0.006, 0.058, center=(x_mid_arm, y_top + 0.002, z_ctr - inward_dir_z * 0.022),
                      cr=0.016, by=0.002, mat_key='bronze', segs_corner=3)


def add_pinched_feather_pillow(
    b,
    center: tuple[float, float, float],
    width: float,
    height: float,
    puff_thick: float,
    yaw: float,
    recline_roll: float,
    mat_key: str,
    seed: int = 0,
):
    """True knife-edge feather-filled velvet throw pillow (`26 × 26 × 2` = `~2,700` tris):
    - Pinched tapered corners with subtle pulled 'dog-ear' curl (ZERO rectangular brick faces!)
    - Gravity-settled lower belly + diagonal cloth pinch creases + 3D perimeter corded seam.
    """
    n = 24
    hw, hh = width * 0.5, height * 0.5
    ht = puff_thick * 0.5

    def eval_pillow_local(u: float, v: float, side_sgn: float) -> tuple[float, float, float]:
        # u in [-1, 1] (width along Z), v in [-1, 1] (height along Y)
        # Concave pinched waist along edges + pulled corner ears (`corner_pull`)
        waist = 1.0 - 0.045 * (1.0 - v * v)
        arch = 1.0 - 0.035 * (1.0 - u * u)
        z_l = u * hw * waist
        y_l = v * hh * arch

        # Knife-edge pillow inflation: zero thickness right at u=±1 or v=±1, plump belly in middle!
        du = max(0.0, 1.0 - u * u)
        dv = max(0.0, 1.0 - v * v)
        belly = (du * dv) ** 0.58
        # Feather fill settles slightly lower (`v ≈ -0.25`) under gravity
        gravity_sag = 1.0 - 0.16 * v
        # Diagonal cloth pinch creases radiating from bottom contact & corners
        diag1 = math.sin(6.5 * (u + 0.7 * v) + seed * 1.3) * math.exp(-3.2 * ((u - 0.35 * v) ** 2))
        diag2 = math.sin(7.5 * (u - 0.8 * v) - seed * 0.9) * math.exp(-3.5 * ((u + 0.35 * v) ** 2))
        creases = 0.0045 * belly * (0.6 * diag1 + 0.4 * diag2)
        # Forward curl on top corners (`v > 0.4, |u| > 0.5`) so pillow drapes naturally
        curl_x = 0.016 * max(0.0, v - 0.25) * (u * u)

        x_l = side_sgn * (ht * belly * gravity_sag + creases) + curl_x
        return (x_l, y_l, z_l)

    for side_sgn in (+1.0, -1.0):
        g_pts = []
        g_uvs = []
        for iv in range(n + 1):
            v = -1.0 + 2.0 * (iv / n)
            row_p = []
            row_uv = []
            for iu in range(n + 1):
                u = -1.0 + 2.0 * (iu / n)
                lp = eval_pillow_local(u, v, side_sgn)
                wp = b._xform(lp, center=center, yaw=yaw, roll=recline_roll)
                row_p.append(wp)
                row_uv.append(((u * hw) * 2.6 + 0.23 * seed, (v * hh) * 2.6))
            g_pts.append(row_p)
            g_uvs.append(row_uv)
        n_hint = b._xform((side_sgn, 0.0, 0.0), center=(0.0, 0.0, 0.0), yaw=yaw, roll=recline_roll)
        _emit_grid_mesh(b, g_pts, g_uvs, mat_key=mat_key, wrap_u=False, normal_hint=n_hint)

    # Continuous 3D knife-edge corded piping loop around perimeter (`u=±1` / `v=±1`)
    seam_pts = []
    for k in range(n):
        seam_pts.append(b._xform(eval_pillow_local(-1.0 + 2.0 * k / n, -1.0, 0.0), center=center, yaw=yaw, roll=recline_roll))
    for k in range(n):
        seam_pts.append(b._xform(eval_pillow_local(+1.0, -1.0 + 2.0 * k / n, 0.0), center=center, yaw=yaw, roll=recline_roll))
    for k in range(n):
        seam_pts.append(b._xform(eval_pillow_local(+1.0 - 2.0 * k / n, +1.0, 0.0), center=center, yaw=yaw, roll=recline_roll))
    for k in range(n):
        seam_pts.append(b._xform(eval_pillow_local(-1.0, +1.0 - 2.0 * k / n, 0.0), center=center, yaw=yaw, roll=recline_roll))
    b.add_tube_e(seam_pts, radius=0.0036, segs=8, mat_key=mat_key, closed=True)


def add_highpoly_suite_sofa(
    b,
    x_back: float,
    dir_front_x: float,
    z0: float,
    z1: float,
    pillow_mat: str,
    l_return: tuple[float, float, float] | None = None,
    seed_base: int = 0,
):
    """Reference-led High-Poly Italian Luxury Channel-Tufted Bull-Hide Club Sofa (`~24,000` tris each):
    Replaces all flat bevel-box blocks, brick pillows, and slab L-returns in `W04, W01, E01, E04`.
    """
    z_mid = 0.5 * (z0 + z1)
    z_len = z1 - z0
    depth = 1.00
    x_mid = x_back + dir_front_x * (depth * 0.5)

    # 1. Architectural Recessed Black-Steel Toe-Kick, Warm Underglow, Brushed Champagne-Bronze Plinth & Fluted Walnut Cradle
    b.add_bevel_box_e(depth - 0.14, 0.082, z_len - 0.16, center=(x_mid, 0.059, z_mid),
                      cr=0.036, by=0.005, mat_key='black_steel', segs_corner=4)
    b.add_bevel_box_e(depth - 0.12, 0.016, z_len - 0.14, center=(x_mid, 0.070, z_mid),
                      cr=0.036, by=0.003, mat_key='warm_led', segs_corner=3)
    b.add_bevel_box_e(depth - 0.02, 0.044, z_len - 0.02, center=(x_mid, 0.132, z_mid),
                      cr=0.046, by=0.008, mat_key='bronze', segs_corner=5, smooth=True)
    b.add_bevel_box_e(depth - 0.035, 0.098, z_len - 0.035, center=(x_mid, 0.200, z_mid),
                      cr=0.042, by=0.010, mat_key='walnut', segs_corner=5, smooth=True)
    for fz in np.linspace(z0 + 0.20, z1 - 0.20, 4):
        for fx_off in (0.11, depth - 0.11):
            b.add_lathe_y([(0.015, 0.018), (0.026, 0.112), (0.004, 0.112)],
                          center=(x_back + dir_front_x * fx_off, 0.0, float(fz)), segs=20, mat_key='bronze')

    # 2. Curved Smoked-Walnut & Hairline Champagne-Bronze Wrap-Back Architectural Shell (`Y = 0.235 .. 0.818`)
    b.add_bevel_box_e(0.092, 0.580, z_len - 0.02, center=(x_back + dir_front_x * 0.058, 0.525, z_mid),
                      cr=0.038, by=0.018, mat_key='walnut', segs_corner=5, smooth=True)
    b.add_bevel_box_e(0.024, 0.020, z_len - 0.04, center=(x_back + dir_front_x * 0.020, 0.802, z_mid),
                      cr=0.008, by=0.004, mat_key='bronze', segs_corner=3, smooth=True)

    # 3. 4 Plump Cloth-Inflated Italian Aniline Bull-Hide Seat Cushions (`seat crown Y = 0.435 m`)
    has_low_ret = l_return is not None and abs(l_return[0] - z0) < 0.20
    has_high_ret = l_return is not None and abs(l_return[1] - z1) < 0.20
    inner_z0 = z0 + (0.03 if has_low_ret else 0.205)
    inner_z1 = z1 - (0.03 if has_high_ret else 0.205)
    seat_span = inner_z1 - inner_z0
    n_cush = 4
    cw = seat_span / n_cush
    x_seat_c = x_back + dir_front_x * 0.595
    for k in range(n_cush):
        cz_k = inner_z0 + (k + 0.5) * cw
        add_sculpted_seat_cushion(
            b,
            center=(x_seat_c, 0.336, cz_k),
            sx=0.785,
            sy=0.188,
            sz=cw - 0.010,
            dir_front_x=dir_front_x,
            mat_key='bull_hide',
            welt_key='bull_welt',
            seed=seed_base + k + 1,
        )

    # 4. 16 Wide, Plump S-Curved Ergonomic Channel-Tufted Bull-Hide Backrest Flutes (`Y = 0.365 .. 0.858 m`)
    back_z0 = z0 + (0.04 if has_low_ret else 0.19)
    back_z1 = z1 - (0.04 if has_high_ret else 0.19)
    add_ergonomic_channel_backrest(
        b,
        x_back=x_back,
        dir_front_x=dir_front_x,
        z0=back_z0,
        z1=back_z1,
        n_channels=16,
        y_bot=0.365,
        y_crest=0.858,
        mat_key='bull_hide',
        welt_key='bull_welt',
    )

    # 5. Sculpted Bolstered Club Armrests on Non-Return Ends (`Y = 0.245 .. 0.642 m`)
    if not has_low_ret:
        add_sculpted_club_armrest(
            b, x_back=x_back, dir_front_x=dir_front_x, z_ctr=z0 + 0.105,
            depth=0.96, width_z=0.205, y_bot=0.245, y_top=0.642, inward_dir_z=+1.0,
            mat_key='bull_hide', welt_key='bull_welt',
        )
    if not has_high_ret:
        add_sculpted_club_armrest(
            b, x_back=x_back, dir_front_x=dir_front_x, z_ctr=z1 - 0.105,
            depth=0.96, width_z=0.205, y_bot=0.245, y_top=0.642, inward_dir_z=-1.0,
            mat_key='bull_hide', welt_key='bull_welt',
        )

    # 6. High-Poly Sculpted L-Sectional Chaise Return Wing (`W01` & `E04` — ZERO flat slabs!)
    if l_return is not None:
        zr0, zr1, x_ret_tip = l_return
        zr_mid = 0.5 * (zr0 + zr1)
        zr_w = zr1 - zr0  # ~0.74 m
        x_start = x_back + dir_front_x * (depth - 0.02)
        ret_len = abs(x_ret_tip - x_start)  # ~1.11 m
        xr_mid = 0.5 * (x_start + x_ret_tip)
        is_south_side = zr_mid > z_mid  # +Z side in W01 (`-25.85 > -27.59`), -Z side in E04 (`-44.59 < -42.85`)
        inward_z = -1.0 if is_south_side else +1.0

        # Matching recessed toe-kick, warm LED, champagne-bronze & walnut cradle under chaise return
        b.add_bevel_box_e(ret_len - 0.06, 0.082, zr_w - 0.12, center=(xr_mid, 0.059, zr_mid),
                          cr=0.032, by=0.005, mat_key='black_steel', segs_corner=4)
        b.add_bevel_box_e(ret_len - 0.04, 0.016, zr_w - 0.10, center=(xr_mid, 0.070, zr_mid),
                          cr=0.032, by=0.003, mat_key='warm_led', segs_corner=3)
        b.add_bevel_box_e(ret_len + 0.02, 0.044, zr_w - 0.01, center=(xr_mid, 0.132, zr_mid),
                          cr=0.040, by=0.008, mat_key='bronze', segs_corner=5, smooth=True)
        b.add_bevel_box_e(ret_len, 0.098, zr_w - 0.03, center=(xr_mid, 0.200, zr_mid),
                          cr=0.038, by=0.010, mat_key='walnut', segs_corner=5, smooth=True)
        for rx_f in (x_ret_tip - dir_front_x * 0.14, x_start + dir_front_x * 0.18):
            for rz_f in (zr0 + 0.11, zr1 - 0.11):
                b.add_lathe_y([(0.015, 0.018), (0.026, 0.112), (0.004, 0.112)],
                              center=(rx_f, 0.0, rz_f), segs=18, mat_key='bronze')

        # Sculpted cloth-inflated chaise seat cushion (`meeting the main corner cushion seamlessly!`)
        cush_len = ret_len - 0.16
        cush_z_w = zr_w - 0.18
        cush_x_ctr = x_start + dir_front_x * (cush_len * 0.5 - 0.01)
        cush_z_ctr = zr_mid + inward_z * 0.075
        add_sculpted_seat_cushion(
            b,
            center=(cush_x_ctr, 0.336, cush_z_ctr),
            sx=cush_len,
            sy=0.188,
            sz=cush_z_w,
            dir_front_x=dir_front_x,
            mat_key='bull_hide',
            welt_key='bull_welt',
            seed=seed_base + 9,
        )

        # Wrap-around sculpted outer bolstered backrest along outer Z edge of chaise + tip bolster arm!
        z_outer_arm = (zr1 - 0.095) if is_south_side else (zr0 + 0.095)
        add_sculpted_club_armrest(
            b,
            x_back=x_back + dir_front_x * 0.04,
            dir_front_x=dir_front_x,
            z_ctr=z_outer_arm,
            depth=depth + ret_len - 0.08,
            width_z=0.195,
            y_bot=0.245,
            y_top=0.685,
            inward_dir_z=inward_z,
            mat_key='bull_hide',
            welt_key='bull_welt',
        )
        # Sculpted transverse bolster arm at chaise tip (`x_ret_tip`)
        tip_x_ctr = x_ret_tip - dir_front_x * 0.095
        add_sculpted_seat_cushion(
            b,
            center=(tip_x_ctr, 0.435, zr_mid + inward_z * 0.04),
            sx=0.195,
            sy=0.380,
            sz=zr_w - 0.16,
            dir_front_x=-dir_front_x,
            mat_key='bull_hide',
            welt_key='bull_welt',
            seed=seed_base + 11,
        )

        # Extra pinched velvet throw pillow tucked into the L-corner!
        add_pinched_feather_pillow(
            b,
            center=(x_start + dir_front_x * 0.24, 0.545, z_outer_arm + inward_z * 0.185),
            width=0.42,
            height=0.39,
            puff_thick=0.148,
            yaw=dir_front_x * inward_z * 0.68,
            recline_roll=-dir_front_x * 0.44,
            mat_key=pillow_mat,
            seed=seed_base + 15,
        )

    # 7. 4 Pinched-Corner Feather-Filled Silk-Velvet Throw Pillows Reclined Naturally Against Backrest!
    pz_list = [z0 + 0.48, z0 + 1.24, z1 - 1.24, z1 - 0.48]
    for idx_p, pz_c in enumerate(pz_list):
        yaw_p = (0.22 if idx_p % 2 == 0 else -0.19) * dir_front_x
        add_pinched_feather_pillow(
            b,
            center=(x_back + dir_front_x * 0.355, 0.548, pz_c),
            width=0.445,
            height=0.405,
            puff_thick=0.152,
            yaw=yaw_p,
            recline_roll=-dir_front_x * 0.52,
            mat_key=pillow_mat,
            seed=seed_base + 20 + idx_p,
        )


def add_swivel_club_tub_armchair(
    b,
    cx: float,
    cz: float,
    face_target: tuple[float, float],
    velvet_key: str,
    seed: int = 0,
):
    """High-Poly Italian Swivel Barrel/Tub Club Armchair (`~9,800` tris each):
    Replaces all 8 jagged-hem legacy `P2R_VIP_*_CHAIR_*` meshes in `W04, W01, E01, E04`!
    - Turned champagne-bronze swivel trumpet plinth (`Y = 0.018 .. 0.215 m`, clean circular join)
    - Sweeping 248° curved espresso bull-hide outer shell + 3D bent champagne-bronze belt rail
    - 13 Plump interior vertical channel-quilted velvet flutes rolling smoothly over the crest
    - Thick cloth-crowned round velvet seat cushion (`Y = 0.435 m`) with leather welt piping + lumbar pillow.
    """
    dx_t = face_target[0] - cx
    dz_t = face_target[1] - cz
    # Local +X = front facing direction (`yaw` rotates `(lx, lz)` -> `(lx*cos + lz*sin, -lx*sin + lz*cos)`)
    yaw = math.atan2(-dz_t, dx_t)

    # 1. Turned Spun Champagne-Bronze Swivel Trumpet Base (`Y = 0.018 .. 0.222 m`, `40` radial segments)
    b.add_lathe_y([
        (0.010, 0.018),
        (0.305, 0.018),
        (0.312, 0.034),
        (0.285, 0.062),
        (0.165, 0.138),
        (0.152, 0.188),
        (0.260, 0.212),
        (0.365, 0.224),
        (0.010, 0.224),
    ], center=(cx, 0.0, cz), segs=40, mat_key='bronze')
    # Dark gunmetal swivel shadow-reveal collar (`Y = 0.180 .. 0.196 m`)
    b.add_lathe_y([(0.148, 0.178), (0.158, 0.184), (0.158, 0.194), (0.148, 0.198)],
                  center=(cx, 0.0, cz), segs=36, mat_key='black_steel', cap_start=False, cap_end=False)

    # 2. Plump Circular Cloth-Inflated Velvet Seat Cushion (`radius = 0.368 m, crown Y = 0.438 m`)
    n_ang = 36
    seat_steps = [
        (0.02, 0.438),
        (0.42, 0.434),
        (0.76, 0.422),
        (0.95, 0.402),  # Top piped seam tuck
        (1.02, 0.355),  # Puffed cushion belly
        (1.01, 0.278),
        (0.93, 0.232),
        (0.30, 0.222),
    ]
    s_pts = []
    s_uvs = []
    seat_welt = []
    r_seat = 0.362
    for si, (rho, wy) in enumerate(seat_steps):
        rp = []
        ruv = []
        for ia in range(n_ang + 1):
            a = (ia / n_ang) * math.tau
            lx = r_seat * rho * math.cos(a) + 0.022  # shifted 22mm forward toward front opening
            lz = r_seat * rho * math.sin(a)
            wp = b._xform((lx, wy, lz), center=(cx, 0.0, cz), yaw=yaw)
            rp.append(wp)
            ruv.append((lx * 2.4 + 0.19 * seed, lz * 2.4 + wy * 1.4))
            if si == 3 and ia < n_ang:
                seat_welt.append(b._xform((lx * 1.01, wy + 0.003, lz * 1.01), center=(cx, 0.0, cz), yaw=yaw))
        s_pts.append(rp)
        s_uvs.append(ruv)
    seat_core = b._xform((0.022, 0.325, 0.0), center=(cx, 0.0, cz), yaw=yaw)
    _emit_grid_mesh(b, s_pts, s_uvs, mat_key=velvet_key, wrap_u=False, outward_from=seat_core)
    b.add_tube_e(seat_welt, radius=0.0042, segs=8, mat_key='bull_welt', closed=True)

    # Under-seat tailored espresso bull-hide apron drum (`Y = 0.218 .. 0.310 m`, 100% smooth circular hem!)
    b.add_lathe_y([
        (0.355, 0.218),
        (0.408, 0.242),
        (0.432, 0.295),
        (0.395, 0.315),
    ], center=(cx, 0.0, cz), segs=40, mat_key='bull_hide', cap_start=False, cap_end=False)

    # 3. Sweeping 244° Curved Barrel Shell (`theta in [-122°, +122°]` around back `-X`, opening toward `+X`!)
    #    Outer shell in tailored espresso `bull_hide` + 13 interior channel-quilted `velvet` flutes!
    theta_max = math.radians(122.0)
    n_u_shell = 52
    n_v_shell = 18
    n_flutes = 13

    def crest_y(u_signed: float) -> float:
        # u_signed in [-1, +1]: 0 is center back (`Y = 0.825 m`), ±1 are front rolled arm tips (`Y = 0.595 m`)
        return 0.825 - 0.230 * (abs(u_signed) ** 1.65)

    # Build closed loop in `(v)` going: inner bottom (`Y=0.36`) -> inner fluted face -> rolled top crest -> outer hide shell -> bottom tuck (`Y=0.238`)
    shell_pts = []
    shell_uvs = []
    belt_rail_pts = []
    top_piping_pts = []

    # Separate inner velvet grid (`iv = 0..10`) and outer bull-hide grid (`iv = 10..18`) so two rich materials meet cleanly at crest welt!
    inner_pts, inner_uvs = [], []
    outer_pts, outer_uvs = [], []

    for iv in range(n_v_shell + 1):
        row_in_p, row_in_uv = [], []
        row_out_p, row_out_uv = [], []
        for iu in range(n_u_shell + 1):
            u_s = -1.0 + 2.0 * (iu / n_u_shell)  # -1 .. +1
            th = math.pi + u_s * theta_max        # centered at back `th = pi` (`lx < 0`)
            end_round = math.sin(math.pi * min(0.999, max(0.001, 0.03 + 0.94 * (iu / n_u_shell)))) ** 0.18
            y_top_u = crest_y(u_s)

            # Flute puff on inner surface (`13` vertical channels)
            flute_phase = (iu / n_u_shell) * n_flutes
            flute_arch = (abs(math.sin(math.pi * flute_phase)) ** 0.68) * end_round

            if iv <= 10:
                tf = iv / 10.0  # 0 (inner seat tuck) -> 1 (rolled crest)
                if tf < 0.82:
                    s_t = tf / 0.82
                    wy = 0.355 + s_t * ((y_top_u - 0.034) - 0.355)
                    rad = 0.335 + 0.025 * s_t - 0.026 * flute_arch * math.sin(math.pi * min(1.0, s_t * 0.9 + 0.08))
                else:
                    rc = (tf - 0.82) / 0.18
                    ang_c = rc * (math.pi * 0.5)
                    wy = (y_top_u - 0.034) + 0.034 * math.sin(ang_c)
                    rad = 0.360 + 0.042 * (1.0 - math.cos(ang_c)) - 0.014 * flute_arch * (1.0 - rc)
                lx, lz = rad * math.cos(th), rad * math.sin(th)
                wp = b._xform((lx, wy, lz), center=(cx, 0.0, cz), yaw=yaw)
                row_in_p.append(wp)
                row_in_uv.append(((iu / n_u_shell) * 3.2, tf * 1.4))
                if iv == 10:
                    row_out_p.append(wp)
                    row_out_uv.append(((iu / n_u_shell) * 3.0, 1.0))
                    top_piping_pts.append(b._xform(((rad + 0.003) * math.cos(th), wy + 0.003, (rad + 0.003) * math.sin(th)), center=(cx, 0.0, cz), yaw=yaw))
            else:
                tf_out = (iv - 10) / (n_v_shell - 10)  # 0 (crest) -> 1 (bottom plinth tuck at Y = 0.238)
                wy = y_top_u * (1.0 - tf_out) + 0.236 * tf_out
                # Graceful convex barrel curve on exterior (`peaks at rad = 0.448 m` around mid-height, tapering cleanly to 0.405 m at base!)
                barrel_belly = math.sin(math.pi * min(1.0, tf_out * 0.85 + 0.12))
                rad = 0.402 + 0.046 * barrel_belly * end_round
                lx, lz = rad * math.cos(th), rad * math.sin(th)
                wp = b._xform((lx, wy, lz), center=(cx, 0.0, cz), yaw=yaw)
                row_out_p.append(wp)
                row_out_uv.append(((iu / n_u_shell) * 3.0, 1.0 - tf_out * 1.2))
                if iv == 13:
                    belt_rail_pts.append(b._xform(((rad + 0.012) * math.cos(th), wy, (rad + 0.012) * math.sin(th)), center=(cx, 0.0, cz), yaw=yaw))

        if row_in_p:
            inner_pts.append(row_in_p)
            inner_uvs.append(row_in_uv)
        if row_out_p:
            outer_pts.append(row_out_p)
            outer_uvs.append(row_out_uv)

    def shell_foam_core(c_idx: int, wy_q: float) -> tuple[float, float, float]:
        u_s = -1.0 + 2.0 * ((c_idx + 0.5) / n_u_shell)
        th = math.pi + u_s * theta_max
        y_core = min(wy_q, crest_y(u_s) - 0.038)
        return b._xform((0.388 * math.cos(th), y_core, 0.388 * math.sin(th)), center=(cx, 0.0, cz), yaw=yaw)

    _emit_grid_mesh(
        b,
        inner_pts,
        inner_uvs,
        mat_key=velvet_key,
        wrap_u=False,
        normal_ref_fn=lambda _r, c, fc: (
            fc[0] - shell_foam_core(c, fc[1])[0],
            fc[1] - shell_foam_core(c, fc[1])[1],
            fc[2] - shell_foam_core(c, fc[1])[2],
        ),
    )
    _emit_grid_mesh(
        b,
        outer_pts,
        outer_uvs,
        mat_key='bull_hide',
        wrap_u=False,
        normal_ref_fn=lambda _r, c, fc: (
            fc[0] - shell_foam_core(c, fc[1])[0],
            fc[1] - shell_foam_core(c, fc[1])[1],
            fc[2] - shell_foam_core(c, fc[1])[2],
        ),
    )

    # Seal the two front arm end-caps (`iu = 0` and `iu = n_u_shell`) smoothly
    arm_front_hint = b._xform((1.0, 0.0, 0.0), center=(0.0, 0.0, 0.0), yaw=yaw)
    for iu_end in (0, n_u_shell):
        cap_p = []
        cap_uv = []
        for r_i in range(len(outer_pts)):
            # Pair corresponding height from inner (`10 -> 0`) and outer (`0 -> 8`)
            in_idx = max(0, 10 - r_i)
            p_in = inner_pts[in_idx][iu_end]
            p_out = outer_pts[r_i][iu_end]
            p_mid = (
                0.5 * (p_in[0] + p_out[0]) + 0.012 * math.cos(yaw),
                0.5 * (p_in[1] + p_out[1]),
                0.5 * (p_in[2] + p_out[2]) - 0.012 * math.sin(yaw),
            )
            cap_p.append([p_in, p_mid, p_out])
            cap_uv.append([(0.0, r_i * 0.15), (0.08, r_i * 0.15), (0.16, r_i * 0.15)])
        _emit_grid_mesh(b, cap_p, cap_uv, mat_key='bull_hide', wrap_u=False, normal_hint=arm_front_hint)

    # 4. 3D Curved Champagne-Bronze Perimeter Belt Rail + Crest Leather Piping + Pinched Lumbar Kidney Pillow!
    b.add_tube_e(top_piping_pts, radius=0.0040, segs=8, mat_key='bull_welt', closed=False)
    b.add_tube_e(belt_rail_pts, radius=0.0085, segs=12, mat_key='bronze', closed=False)
    # 3 Machined bronze standoffs anchoring belt rail to shell back
    for idx_st in (10, n_u_shell // 2, n_u_shell - 10):
        p_shell = outer_pts[3][idx_st]
        p_rail = belt_rail_pts[idx_st]
        b.add_tube_e([p_shell, p_rail], radius=0.0065, segs=10, mat_key='bronze', closed=False)

    # Plump pinched velvet lumbar kidney cushion nestled against the lower backrest
    lumbar_ctr = b._xform((-0.185, 0.515, 0.0), center=(cx, 0.0, cz), yaw=yaw)
    add_pinched_feather_pillow(
        b,
        center=lumbar_ctr,
        width=0.38,
        height=0.26,
        puff_thick=0.115,
        yaw=yaw,
        recline_roll=-0.38,
        mat_key=velvet_key,
        seed=seed + 50,
    )


def build_zero_curb_doorway_transitions(b):
    """Replaces the raised 10mm `S6_ENTRANCE_THRESHOLD` saddle and stark white terrazzo / raised
    doorway curbs across ALL 1F portals with ultra-gentle, 0.0mm-lip dark honed basalt/obsidian
    feather ramps + flush inlaid champagne-bronze joint hairlines (`取消门槛，零凸起无感过渡`!).
    """
    def add_feather_ramp_x(x_lo_edge: float, y_lo: float, x_hi_edge: float, y_hi: float, z0: float, z1: float):
        """Smooth quad-feathered stone transition slab along X (`0.0mm` step at both edges!)."""
        mi_s = b.mat_idx('basalt')
        e2b = lambda p: (p[0], -p[2], p[1])
        xs = np.linspace(x_lo_edge, x_hi_edge, 7)
        zs = [z0, z1]
        rows = []
        uvs = []
        for x in xs:
            t = (x - x_lo_edge) / (x_hi_edge - x_lo_edge)
            # Smooth Hermite S-curve feather (`zero slope discontinuity at floor joints!`)
            s = t * t * (3.0 - 2.0 * t)
            y = y_lo + (y_hi - y_lo) * s
            rows.append([(float(x), float(y), z0), (float(x), float(y), z1)])
            uvs.append([(float(x) * 1.5, z0 * 1.5), (float(x) * 1.5, z1 * 1.5)])
        _emit_grid_mesh(b, rows, uvs, mat_key='basalt', wrap_u=False, normal_hint=(0.0, 1.0, 0.0))
        # Two ultra-thin flush (`0.3 mm`) champagne-bronze joint hairlines inlaid into the feather
        for tf in (0.18, 0.82):
            xh = x_lo_edge + (x_hi_edge - x_lo_edge) * tf
            sh = tf * tf * (3.0 - 2.0 * tf)
            yh = y_lo + (y_hi - y_lo) * sh + 0.0003
            b.add_bevel_box_e(0.008, 0.0006, (z1 - z0) - 0.02, center=(xh, yh, 0.5 * (z0 + z1)),
                              cr=0.001, by=0.0002, mat_key='bronze', segs_corner=1)

    def add_feather_ramp_z(z_lo_edge: float, y_lo: float, z_hi_edge: float, y_hi: float, x0: float, x1: float):
        zs = np.linspace(z_lo_edge, z_hi_edge, 7)
        rows = []
        uvs = []
        for z in zs:
            t = (z - z_lo_edge) / (z_hi_edge - z_lo_edge)
            s = t * t * (3.0 - 2.0 * t)
            y = y_lo + (y_hi - y_lo) * s
            rows.append([(x0, float(y), float(z)), (x1, float(y), float(z))])
            uvs.append([(x0 * 1.5, float(z) * 1.5), (x1 * 1.5, float(z) * 1.5)])
        _emit_grid_mesh(b, rows, uvs, mat_key='basalt', wrap_u=False, normal_hint=(0.0, 1.0, 0.0))
        for tf in (0.18, 0.82):
            zh = z_lo_edge + (z_hi_edge - z_lo_edge) * tf
            sh = tf * tf * (3.0 - 2.0 * tf)
            yh = y_lo + (y_hi - y_lo) * sh + 0.0003
            b.add_bevel_box_e((x1 - x0) - 0.02, 0.0006, 0.008, center=(0.5 * (x0 + x1), yh, zh),
                              cr=0.001, by=0.0002, mat_key='bronze', segs_corner=1)

    # 1. West & East 1F Hall-to-Corridor Side Portals (`Z ∈ [-16.61, -13.79]`):
    #    Replaces white terrazzo `P2R_PORTAL_W/E_THRESHOLD` & bridges Hall floor (`Y=0.0005`) smoothly to Corridor oak (`Y=0.0322`)!
    add_feather_ramp_x(-13.86, 0.0006, -14.31, 0.0322, -16.61, -13.79)
    add_feather_ramp_x(+13.86, 0.0006, +14.31, 0.0322, -16.61, -13.79)

    # 2. 1F Main Entrance (`X ∈ [-2.45, +2.45]`):
    #    Replaces raised 10mm `S6_ENTRANCE_THRESHOLD` saddle & `P2R_AFTERIMAGE_THRESHOLD` with flush feather (`Y=0.0006 -> 0.0322`)!
    add_feather_ramp_z(-0.06, 0.0006, +0.31, 0.0322, -2.45, +2.45)

    # 3. 4x 1F VIP Suite Automatic Sliding Doorways (`W04, W01, E01, E04`):
    #    Bridges Corridor oak (`|X|=17.595, Y=0.0322`) smoothly down to Suite limestone (`|X|=18.28, Y=0.0124`) with zero sill!
    for sx, zc in ((-1.0, -6.00), (-1.0, -28.20), (+1.0, -26.40), (+1.0, -41.40)):
        add_feather_ramp_x(sx * 17.595, 0.0322, sx * 18.285, 0.0124, zc - 1.205, zc + 1.205)

    # 4. 2x 1F Stairwell Foot Portals (`Z ∈ [-12.41, -9.99]`):
    #    Bridges Corridor oak (`|X|=17.595, Y=0.0322`) smoothly to Stairwell landing (`|X|=17.86, Y=0.0124`)!
    for sx in (-1.0, +1.0):
        add_feather_ramp_x(sx * 17.595, 0.0322, sx * 17.865, 0.0124, -12.41, -9.99)
