#!/usr/bin/env python3
"""
Blender 5.2.3 Reference-Led High-Poly Botanical Specimen Builder (`Step 8 v31r2`):
Models 5 lush, botanically authentic indoor atrium plant donor archetypes with
4-species layered PBR venation maps (`UVMap` / `TEXCOORD_0`) and continuous
biomechanical wind coordinates (`UVWind` / `TEXCOORD_1`: `x = arcLengthS in [0,1]`,
`y = frondId + 0.5 + flutterSigned`):

  0. `S8_PALM_FLOOR_SLIM`          — Multi-cane *Howea forsteriana* (Kentia Palm) with
     ringed crownshaft canes, 12 dense overlapping pinnate fronds (`36-40` leaflets/frond),
     and lush basal *Philodendron* & *Asplenium* understory (`|X|<=0.140, |Z|<=0.290, Y<=1.74`).
  1. `S8_TERRARIUM_TALL_SPECIMEN`  — Clumped basal-sheath *Strelitzia nicolai* (White Bird
     of Paradise) fans angled 3/4 to showcase broad keeled paddle blades + steeply-draped
     heart-shaped fenestrated *Monstera deliciosa* leaves facing the corridor glass (`|X|<=0.550, |Z|<=0.118, Y<=1.66`).
  2. `S8_TERRARIUM_BENCH_SPECIMEN` — Lush mid-height *Monstera deliciosa* fenestrated showcase +
     arching parlor-palm fronds + *Calathea* paddles (`|X|<=0.510, |Z|<=0.080, Y<=0.97`).
  3. `S8_SUITE_SILL_SANSEVIERIA`   — 3 organic rhizome rosettes of variegated *Sansevieria
     Laurentii* twisted succulent blades + cascading *Philodendron* heart leaves (`|X|<=0.340, |Z|<=0.088, Y<=0.78`).
  4. `S8_2F_VIP_PALM_CROWN`        — Full radial Kentia/Parlor Palm fountain crown + broad
     *Philodendron* collar for the 4 2F VIP luxury planters (`|X|<=0.310, |Z|<=0.310, Y<=0.82`).
"""
from pathlib import Path
import json
import math
import random
import struct
import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent.parent
TEX_DIR = ROOT / 'textures'
RENDER_DIR = ROOT / 'renders'
RENDER_DIR.mkdir(parents=True, exist_ok=True)
OUT_BLEND = ROOT / 'PDR-Step8-Botanicals.blend'
OUT_GLB = PROJECT_ROOT / 'assets' / 'PDR-Step8-Botanicals.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
collection = bpy.data.collections.new('PDR_Step8_Botanicals')
scene.collection.children.link(collection)


def e2b(ex: float, ey: float, ez: float) -> tuple[float, float, float]:
    return (float(ex), float(-ez), float(ey))


def load_tex(filename: str, non_color: bool = False) -> bpy.types.Image:
    img = bpy.data.images.load(str(TEX_DIR / filename), check_existing=True)
    img.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    img.pack()
    return img


IMG_LEAF_BASE = load_tex('S8_Botanical_BaseColor.png', non_color=False)
IMG_LEAF_NRM = load_tex('S8_Botanical_Normal.png', non_color=True)
IMG_LEAF_ORM = load_tex('S8_Botanical_ORM.png', non_color=True)

IMG_SUB_BASE = load_tex('S8_Substrate_BaseColor.png', non_color=False)
IMG_SUB_NRM = load_tex('S8_Substrate_Normal.png', non_color=True)
IMG_SUB_ORM = load_tex('S8_Substrate_ORM.png', non_color=True)


def make_textured_pbr_mat(
    name: str,
    img_base: bpy.types.Image,
    img_nrm: bpy.types.Image,
    img_orm: bpy.types.Image,
    normal_strength: float = 0.85,
    coat: float = 0.20,
    double_sided: bool = True,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    if 'Coat Weight' in bsdf.inputs and coat > 0.0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.22
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    uv_node = nt.nodes.new('ShaderNodeUVMap')
    uv_node.uv_map = 'UVMap'

    nb = nt.nodes.new('ShaderNodeTexImage')
    nb.image = img_base
    nt.links.new(uv_node.outputs['UV'], nb.inputs['Vector'])
    nt.links.new(nb.outputs['Color'], bsdf.inputs['Base Color'])

    nn = nt.nodes.new('ShaderNodeTexImage')
    nn.image = img_nrm
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = normal_strength
    nmap.uv_map = 'UVMap'
    nt.links.new(uv_node.outputs['UV'], nn.inputs['Vector'])
    nt.links.new(nn.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

    no = nt.nodes.new('ShaderNodeTexImage')
    no.image = img_orm
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(uv_node.outputs['UV'], no.inputs['Vector'])
    nt.links.new(no.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])

    gltf_group = bpy.data.node_groups.get('glTF Material Output')
    if gltf_group is None:
        gltf_group = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        gltf_group.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    gn = nt.nodes.new('ShaderNodeGroup')
    gn.node_tree = gltf_group
    nt.links.new(sep.outputs['Red'], gn.inputs['Occlusion'])
    return mat


MAT_FOLIAGE = make_textured_pbr_mat(
    'S8_Tropical_Foliage',
    IMG_LEAF_BASE,
    IMG_LEAF_NRM,
    IMG_LEAF_ORM,
    normal_strength=0.90,
    coat=0.22,
    double_sided=True,
)
MAT_SUBSTRATE = make_textured_pbr_mat(
    'S8_Volcanic_Moss_Substrate',
    IMG_SUB_BASE,
    IMG_SUB_NRM,
    IMG_SUB_ORM,
    normal_strength=0.80,
    coat=0.05,
    double_sided=False,
)

QUAD_PALM = (0.015, 0.485, 0.015, 0.485)
QUAD_MONSTERA = (0.515, 0.985, 0.015, 0.485)
QUAD_STRELITZIA = (0.015, 0.485, 0.515, 0.985)
QUAD_SANSEVIERIA = (0.515, 0.985, 0.515, 0.985)


def map_quad(quad, lu: float, lv: float) -> tuple[float, float]:
    u0, u1, v0, v1 = quad
    return (u0 + max(0.0, min(1.0, lu)) * (u1 - u0), v0 + max(0.0, min(1.0, lv)) * (v1 - v0))


def soft_clamp(val: float, limit: float, knee: float = 0.84) -> float:
    av = abs(val)
    thresh = limit * knee
    if av <= thresh:
        return val
    span = max(1e-5, limit - thresh)
    compressed = thresh + span * math.tanh((av - thresh) / span)
    return math.copysign(min(limit * 0.996, compressed), val)


def cubic_bezier(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, t: float) -> np.ndarray:
    u = 1.0 - t
    return (u ** 3) * p0 + 3.0 * (u ** 2) * t * p1 + 3.0 * u * (t ** 2) * p2 + (t ** 3) * p3


def frame_along_curve(pts: list[np.ndarray]) -> tuple[list[np.ndarray], list[np.ndarray], list[np.ndarray]]:
    n = len(pts)
    tans = []
    for i in range(n):
        d = pts[1] - pts[0] if i == 0 else (pts[-1] - pts[-2] if i == n - 1 else pts[i + 1] - pts[i - 1])
        tans.append(d / max(1e-7, np.linalg.norm(d)))

    world_up = np.array([0.0, 1.0, 0.0])
    side0 = np.cross(world_up, tans[0])
    if np.linalg.norm(side0) < 1e-4:
        side0 = np.cross(np.array([0.0, 0.0, 1.0]), tans[0])
    side0 /= np.linalg.norm(side0)
    up0 = np.cross(tans[0], side0)
    up0 /= np.linalg.norm(up0)

    ups = [up0]
    sides = [side0]
    for i in range(1, n):
        prev_side = sides[-1]
        s_i = prev_side - tans[i] * np.dot(prev_side, tans[i])
        sn = np.linalg.norm(s_i)
        s_i = prev_side if sn < 1e-5 else s_i / sn
        u_i = np.cross(tans[i], s_i)
        u_i /= max(1e-7, np.linalg.norm(u_i))
        sides.append(s_i)
        ups.append(u_i)
    return tans, ups, sides


class BotanicalBuilder:
    def __init__(self, name: str, max_x: float, max_y: float, max_z: float):
        self.name = name
        self.max_x = max_x
        self.max_y = max_y
        self.max_z = max_z
        self.bm = bmesh.new()
        self.uv0 = self.bm.loops.layers.uv.new('UVMap')
        self.uv1 = self.bm.loops.layers.uv.new('UVWind')
        self.mats = [MAT_FOLIAGE, MAT_SUBSTRATE]
        self.frond_counter = 0

    def next_frond_id(self) -> int:
        fid = self.frond_counter
        self.frond_counter += 1
        return fid

    def _safe_pt(self, x: float, y: float, z: float) -> tuple[float, float, float]:
        sx = soft_clamp(x, self.max_x)
        sz = soft_clamp(z, self.max_z)
        sy = min(self.max_y * 0.996, max(-0.025, y))
        return e2b(sx, sy, sz)

    def _add_face(self, verts, uvs0, uvs1, mat_idx: int = 0, smooth: bool = True):
        if len(set(verts)) < len(verts):
            return
        try:
            f = self.bm.faces.new(verts)
            f.material_index = mat_idx
            f.smooth = smooth
            for k, loop in enumerate(f.loops):
                loop[self.uv0].uv = uvs0[k]
                loop[self.uv1].uv = uvs1[k]
        except ValueError:
            pass

    def add_soil_and_pebbles(self, rx: float, rz: float, y_base: float = -0.010, height: float = 0.040, seed: int = 1):
        rng = random.Random(seed)
        rings = 5
        segs = 20
        center_v = self.bm.verts.new(self._safe_pt(0.0, y_base + height, 0.0))
        center_uv = (0.24, 0.50)

        grid_v = []
        grid_uv = []
        for ri in range(1, rings + 1):
            frac = ri / rings
            rad_scale = math.sin(frac * 0.5 * math.pi)
            y = y_base + height * math.cos(frac * 0.5 * math.pi * 0.92)
            row_v = []
            row_uv = []
            for si in range(segs):
                ang = (si / segs) * 2.0 * math.pi
                wob = 1.0 + 0.05 * math.sin(ang * 3.0 + seed)
                px = math.cos(ang) * rx * rad_scale * wob
                pz = math.sin(ang) * rz * rad_scale * wob
                row_v.append(self.bm.verts.new(self._safe_pt(px, y, pz)))
                row_uv.append((0.24 + 0.22 * math.cos(ang) * rad_scale, 0.50 + 0.42 * math.sin(ang) * rad_scale))
            grid_v.append(row_v)
            grid_uv.append(row_uv)

        for si in range(segs):
            sj = (si + 1) % segs
            self._add_face(
                (center_v, grid_v[0][sj], grid_v[0][si]),
                (center_uv, grid_uv[0][sj], grid_uv[0][si]),
                ((0.0, 0.5), (0.0, 0.5), (0.0, 0.5)),
                mat_idx=1,
            )
        for ri in range(rings - 1):
            for si in range(segs):
                sj = (si + 1) % segs
                self._add_face(
                    (grid_v[ri][si], grid_v[ri][sj], grid_v[ri + 1][sj], grid_v[ri + 1][si]),
                    (grid_uv[ri][si], grid_uv[ri][sj], grid_uv[ri + 1][sj], grid_uv[ri + 1][si]),
                    ((0.0, 0.5), (0.0, 0.5), (0.0, 0.5), (0.0, 0.5)),
                    mat_idx=1,
                )

        n_pebbles = max(7, int((rx + rz) * 22))
        for pi in range(n_pebbles):
            ang = pi * 2.39996 + rng.uniform(-0.2, 0.2)
            dist = math.sqrt((pi + 0.4) / n_pebbles) * 0.78
            cx = math.cos(ang) * rx * dist
            cz = math.sin(ang) * rz * dist
            cy = y_base + height * (1.0 - 0.55 * dist * dist) + 0.003
            prx = rng.uniform(0.020, 0.036)
            prz = rng.uniform(0.018, 0.032)
            pry = rng.uniform(0.010, 0.017)
            yaw = rng.uniform(0, math.pi)
            cyaw, syaw = math.cos(yaw), math.sin(yaw)

            lat_n, lon_n = 4, 8
            p_rings = []
            for li in range(lat_n):
                phi = -0.28 * math.pi + (li / lat_n) * 0.70 * math.pi
                cphi, sphi = math.cos(phi), math.sin(phi)
                ring = []
                for ki in range(lon_n):
                    th = (ki / lon_n) * 2.0 * math.pi
                    lx, lz, ly = prx * cphi * math.cos(th), prz * cphi * math.sin(th), pry * sphi
                    wx = cx + lx * cyaw - lz * syaw
                    wz = cz + lx * syaw + lz * cyaw
                    wy = cy + ly
                    ring.append((
                        self.bm.verts.new(self._safe_pt(wx, wy, wz)),
                        (0.75 + 0.18 * cphi * math.cos(th), 0.50 + 0.35 * cphi * math.sin(th)),
                    ))
                p_rings.append(ring)
            top_v = self.bm.verts.new(self._safe_pt(cx, cy + pry, cz))
            top_uv = (0.75, 0.50)
            for li in range(lat_n - 1):
                for ki in range(lon_n):
                    kj = (ki + 1) % lon_n
                    v00, u00 = p_rings[li][ki]
                    v01, u01 = p_rings[li][kj]
                    v11, u11 = p_rings[li + 1][kj]
                    v10, u10 = p_rings[li + 1][ki]
                    self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), ((0.0, 0.5),) * 4, mat_idx=1)
            for ki in range(lon_n):
                kj = (ki + 1) % lon_n
                v00, u00 = p_rings[-1][ki]
                v01, u01 = p_rings[-1][kj]
                self._add_face((v00, v01, top_v), (u00, u01, top_uv), ((0.0, 0.5),) * 3, mat_idx=1)

    def add_tubular_stem(
        self,
        pts: list[np.ndarray],
        s_vals: list[float],
        r_base: float,
        r_tip: float,
        frond_id: int,
        sides_n: int = 6,
        sheath_boost: float = 1.6,
    ):
        """Smooth 6-sided botanical cane/petiole/rachis with clasping basal leaf-sheath flare."""
        _, ups, sides = frame_along_curve(pts)
        rings = []
        for idx, (pt, up, side, sv) in enumerate(zip(pts, ups, sides, s_vals)):
            t = idx / max(1, len(pts) - 1)
            sheath = 1.0 + (sheath_boost - 1.0) * math.exp(-((t / 0.16) ** 2))
            rad = (r_base * (1.0 - t) + r_tip * t) * sheath
            ring = []
            for k in range(sides_n):
                ang = (k / sides_n) * 2.0 * math.pi
                p = pt + side * (math.cos(ang) * rad) + up * (math.sin(ang) * rad)
                v = self.bm.verts.new(self._safe_pt(p[0], p[1], p[2]))
                uv0 = map_quad(QUAD_PALM, 0.45 + 0.10 * (k / sides_n), 0.02 + 0.22 * t)
                uv1 = (float(sv), float(frond_id) + 0.50)
                ring.append((v, uv0, uv1))
            rings.append(ring)

        for i in range(len(rings) - 1):
            for k in range(sides_n):
                kj = (k + 1) % sides_n
                v00, u00, w00 = rings[i][k]
                v01, u01, w01 = rings[i][kj]
                v11, u11, w11 = rings[i + 1][kj]
                v10, u10, w10 = rings[i + 1][k]
                self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), (w00, w01, w11, w10), mat_idx=0)

    def add_palm_cane(self, base_pos: tuple[float, float, float], top_pos: tuple[float, float, float], r_base: float = 0.020):
        """Ringed bamboo-like *Howea forsteriana* crownshaft cane rising out of the soil."""
        fid = self.next_frond_id()
        p0 = np.array(base_pos, dtype=np.float64)
        p1 = np.array(top_pos, dtype=np.float64)
        n_seg = 9
        pts = [p0 * (1 - t) + p1 * t for t in np.linspace(0, 1, n_seg)]
        s_vals = [0.18 * (t ** 1.4) for t in np.linspace(0, 1, n_seg)]
        _, ups, sides = frame_along_curve(pts)
        sides_n = 8
        rings = []
        for idx, (pt, up, side, sv) in enumerate(zip(pts, ups, sides, s_vals)):
            t = idx / (n_seg - 1)
            nodal_ring = 1.0 + 0.10 * (math.cos(t * 5.0 * math.pi) ** 4)
            rad = r_base * (1.0 - 0.25 * t) * nodal_ring
            ring = []
            for k in range(sides_n):
                ang = (k / sides_n) * 2.0 * math.pi
                p = pt + side * (math.cos(ang) * rad) + up * (math.sin(ang) * rad)
                v = self.bm.verts.new(self._safe_pt(p[0], p[1], p[2]))
                uv0 = map_quad(QUAD_PALM, 0.35 + 0.30 * (k / sides_n), 0.02 + 0.14 * t)
                ring.append((v, uv0, (float(sv), float(fid) + 0.50)))
            rings.append(ring)
        for i in range(n_seg - 1):
            for k in range(sides_n):
                kj = (k + 1) % sides_n
                v00, u00, w00 = rings[i][k]
                v01, u01, w01 = rings[i][kj]
                v11, u11, w11 = rings[i + 1][kj]
                v10, u10, w10 = rings[i + 1][k]
                self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), (w00, w01, w11, w10), mat_idx=0)

    def add_pinnate_palm_frond(
        self,
        crown_pos: tuple[float, float, float],
        yaw: float,
        arch_height: float,
        out_reach: float,
        tip_drop: float,
        leaflet_len: float,
        leaflet_width: float,
        n_pairs: int = 18,
        s_start: float = 0.14,
        aniso_x: float = 1.0,
        aniso_z: float = 1.0,
    ):
        """
        Smooth C2 Cubic-Bezier compound pinnate Kentia Palm frond (ZERO stem kink!):
        - Continuous arching rachis from `crown_pos` through `p1, p2` to drooping `p3`
        - Dense, lush overlapping lance-shaped V-folded leaflets (`36-40` leaflets per frond)!
        """
        fid = self.next_frond_id()
        p0 = np.array(crown_pos, dtype=np.float64)
        dx = math.sin(yaw) * aniso_x
        dz = math.cos(yaw) * aniso_z

        p1 = p0 + np.array([dx * out_reach * 0.18, arch_height * 0.72, dz * out_reach * 0.18])
        p2 = p0 + np.array([dx * out_reach * 0.68, arch_height * 1.04, dz * out_reach * 0.68])
        p3 = p0 + np.array([dx * out_reach * 1.00, arch_height * 0.68 - tip_drop, dz * out_reach * 1.00])

        n_spine = 18
        pts = [cubic_bezier(p0, p1, p2, p3, t) for t in np.linspace(0.0, 1.0, n_spine)]
        s_vals = [min(0.86, s_start + (0.86 - s_start) * (t ** 1.05)) for t in np.linspace(0.0, 1.0, n_spine)]
        self.add_tubular_stem(pts, s_vals, r_base=0.0075, r_tip=0.0018, frond_id=fid, sides_n=6, sheath_boost=1.35)
        tans, ups, sides = frame_along_curve(pts)

        for pi in range(n_pairs):
            frac = pi / max(1, n_pairs - 1)
            spine_f = 2.2 + frac * (n_spine - 3.0)
            si0 = min(n_spine - 2, int(spine_f))
            alpha = spine_f - si0
            p_att = pts[si0] * (1.0 - alpha) + pts[si0 + 1] * alpha
            t_vec = tans[si0] * (1.0 - alpha) + tans[si0 + 1] * alpha
            t_vec /= max(1e-7, np.linalg.norm(t_vec))
            u_vec = ups[si0] * (1.0 - alpha) + ups[si0 + 1] * alpha
            u_vec /= max(1e-7, np.linalg.norm(u_vec))
            s_vec = sides[si0] * (1.0 - alpha) + sides[si0 + 1] * alpha
            s_vec /= max(1e-7, np.linalg.norm(s_vec))
            s_att = s_vals[si0] * (1.0 - alpha) + s_vals[si0 + 1] * alpha

            env = math.sin((0.14 + 0.80 * frac) * math.pi) ** 0.58
            l_len = leaflet_len * env
            l_wid = leaflet_width * (0.72 + 0.28 * env)

            for lr_sign in (-1.0, 1.0):
                sweep_dir = s_vec * (lr_sign * 0.78) + t_vec * 0.56 + u_vec * 0.24
                sweep_dir[0] *= aniso_x
                sweep_dir[2] *= aniso_z
                sn = np.linalg.norm(sweep_dir)
                if sn > 1e-6:
                    sweep_dir /= sn

                blade_across = np.cross(sweep_dir, u_vec)
                blade_across /= max(1e-6, np.linalg.norm(blade_across))
                blade_up = np.cross(blade_across, sweep_dir)
                blade_up /= max(1e-6, np.linalg.norm(blade_up))

                n_seg = 5
                rows = []
                for li in range(n_seg):
                    lu = li / (n_seg - 1)
                    w_here = l_wid * math.sin(math.pi * (lu ** 0.68)) * (1.0 - 0.10 * lu)
                    if li == 0:
                        w_here = l_wid * 0.18
                    elif li == n_seg - 1:
                        w_here = 0.0

                    gravity_drop = -l_len * 0.34 * (lu ** 2.0)
                    mid_pt = p_att + sweep_dir * (l_len * lu) + np.array([0.0, gravity_drop, 0.0])
                    s_here = min(1.0, s_att + 0.14 * lu)
                    flut_mid = float(fid) + 0.50 + lr_sign * 0.34 * (lu ** 1.25)

                    if li == n_seg - 1:
                        v_tip = self.bm.verts.new(self._safe_pt(mid_pt[0], mid_pt[1], mid_pt[2]))
                        rows.append([(v_tip, map_quad(QUAD_PALM, 0.50, 0.98), (s_here, flut_mid))])
                    else:
                        v_fold_drop = -w_here * 0.26
                        p_l = mid_pt - blade_across * w_here + blade_up * v_fold_drop
                        p_m = mid_pt + blade_up * (w_here * 0.09 * math.sin(lu * math.pi))
                        p_r = mid_pt + blade_across * w_here + blade_up * v_fold_drop
                        flut_edge = 0.05 * lu if li > 0 else 0.0
                        rows.append([
                            (
                                self.bm.verts.new(self._safe_pt(p_l[0], p_l[1], p_l[2])),
                                map_quad(QUAD_PALM, 0.04, 0.06 + 0.90 * lu),
                                (s_here, max(float(fid) + 0.06, min(float(fid) + 0.94, flut_mid - flut_edge))),
                            ),
                            (
                                self.bm.verts.new(self._safe_pt(p_m[0], p_m[1], p_m[2])),
                                map_quad(QUAD_PALM, 0.50, 0.06 + 0.90 * lu),
                                (s_here, flut_mid),
                            ),
                            (
                                self.bm.verts.new(self._safe_pt(p_r[0], p_r[1], p_r[2])),
                                map_quad(QUAD_PALM, 0.96, 0.06 + 0.90 * lu),
                                (s_here, max(float(fid) + 0.06, min(float(fid) + 0.94, flut_mid + flut_edge))),
                            ),
                        ])

                for li in range(n_seg - 2):
                    r0, r1 = rows[li], rows[li + 1]
                    for side_k in (0, 1):
                        self._add_face(
                            (r0[side_k][0], r0[side_k + 1][0], r1[side_k + 1][0], r1[side_k][0]),
                            (r0[side_k][1], r0[side_k + 1][1], r1[side_k + 1][1], r1[side_k][1]),
                            (r0[side_k][2], r0[side_k + 1][2], r1[side_k + 1][2], r1[side_k][2]),
                        )
                r_prev = rows[n_seg - 2]
                v_tip, u_tip, w_tip = rows[n_seg - 1][0]
                for side_k in (0, 1):
                    self._add_face(
                        (r_prev[side_k][0], r_prev[side_k + 1][0], v_tip),
                        (r_prev[side_k][1], r_prev[side_k + 1][1], u_tip),
                        (r_prev[side_k][2], r_prev[side_k + 1][2], w_tip),
                    )

    def add_monstera_leaf(
        self,
        base_pos: tuple[float, float, float],
        geniculum_pos: tuple[float, float, float],
        blade_len: float,
        blade_wid: float,
        face_yaw: float,
        hang_pitch_deg: float = -66.0,
        roll_deg: float = 0.0,
        fenestrated: bool = True,
    ):
        """
        Authentic *Monstera deliciosa* / *Philodendron* heart-shaped cordate leaf:
        - `hang_pitch_deg = -62..-74 deg` drapes the heart-shaped face toward the viewer (`-Z`)
          inside shallow glass terrariums WITHOUT ever projecting horizontally into glass!
        """
        fid = self.next_frond_id()
        p0 = np.array(base_pos, dtype=np.float64)
        p_gen = np.array(geniculum_pos, dtype=np.float64)
        p1 = p0 + (p_gen - p0) * 0.35 + np.array([0.0, 0.14 * np.linalg.norm(p_gen - p0), 0.02])
        p2 = p0 + (p_gen - p0) * 0.75 + np.array([0.0, 0.08 * np.linalg.norm(p_gen - p0), 0.01])

        n_pet = 10
        pet_pts = [cubic_bezier(p0, p1, p2, p_gen, t) for t in np.linspace(0, 1, n_pet)]
        pet_s = [0.54 * (t ** 1.08) for t in np.linspace(0, 1, n_pet)]
        self.add_tubular_stem(pet_pts, pet_s, r_base=0.0075, r_tip=0.0040, frond_id=fid, sides_n=6, sheath_boost=1.75)

        pitch = math.radians(hang_pitch_deg)
        fwd = np.array([
            math.sin(face_yaw) * math.cos(pitch),
            math.sin(pitch),
            math.cos(face_yaw) * math.cos(pitch),
        ], dtype=np.float64)
        fwd /= np.linalg.norm(fwd)

        right0 = np.array([math.cos(face_yaw), 0.0, -math.sin(face_yaw)], dtype=np.float64)
        up0 = np.cross(right0, fwd)
        up0 /= np.linalg.norm(up0)
        cr, sr = math.cos(math.radians(roll_deg)), math.sin(math.radians(roll_deg))
        right = right0 * cr + up0 * sr
        up = -right0 * sr + up0 * cr

        n_rows = 14
        n_cols = 5
        split_rows = {4, 7, 10} if fenestrated else set()

        midrib_verts = []
        for ri in range(n_rows):
            vf = ri / (n_rows - 1)
            along = blade_len * (vf - 0.14)
            arch_curve = -blade_len * 0.12 * (vf ** 2.0)
            pt = p_gen + fwd * along + up * arch_curve
            sv = min(1.0, 0.54 + 0.46 * max(0.0, vf))
            mv = self.bm.verts.new(self._safe_pt(pt[0], pt[1], pt[2]))
            midrib_verts.append((mv, map_quad(QUAD_MONSTERA, 0.50, 0.04 + 0.94 * vf), (sv, float(fid) + 0.50), pt, sv))

        for side_sign in (-1.0, 1.0):
            grid = []
            for ri in range(n_rows):
                vf = ri / (n_rows - 1)
                mv, m_uv0, m_uv1, m_pt, sv = midrib_verts[ri]
                if vf < 0.22:
                    lt = vf / 0.22
                    half_w = 0.5 * blade_wid * (0.18 + 0.82 * math.sin(lt * 0.5 * math.pi))
                    lobe_back = -blade_len * 0.13 * math.sin(lt * math.pi)
                else:
                    lt = (vf - 0.22) / 0.78
                    half_w = 0.5 * blade_wid * (math.cos(lt * 0.5 * math.pi) ** 0.72)
                    lobe_back = 0.0

                row = [(mv, m_uv0, m_uv1)]
                for ci in range(1, n_cols):
                    uf = ci / (n_cols - 1)
                    camber = blade_wid * (0.06 * math.sin(uf * math.pi) - 0.03 * (uf ** 2))
                    sweep_f = lobe_back * (uf ** 1.05) + blade_len * 0.04 * uf * vf
                    pt = m_pt + right * (side_sign * half_w * uf) + fwd * sweep_f + up * camber
                    uv0 = map_quad(QUAD_MONSTERA, 0.50 + side_sign * 0.47 * uf, 0.04 + 0.94 * vf)
                    flut = float(fid) + 0.50 + side_sign * 0.38 * uf * (0.35 + 0.65 * vf)
                    row.append((self.bm.verts.new(self._safe_pt(pt[0], pt[1], pt[2])), uv0, (min(1.0, sv + 0.06 * uf), flut)))
                grid.append(row)

            for ri in range(n_rows - 1):
                is_split = ri in split_rows
                for ci in range(n_cols - 1):
                    if is_split and ci >= 2:
                        continue
                    v00, u00, w00 = grid[ri][ci]
                    v01, u01, w01 = grid[ri][ci + 1]
                    v11, u11, w11 = grid[ri + 1][ci + 1]
                    v10, u10, w10 = grid[ri + 1][ci]
                    if side_sign > 0:
                        self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), (w00, w01, w11, w10))
                    else:
                        self._add_face((v01, v00, v10, v11), (u01, u00, u10, u11), (w01, w00, w10, w11))

    def add_paddle_leaf(
        self,
        clump_base: tuple[float, float, float],
        geniculum_pos: tuple[float, float, float],
        blade_len: float,
        blade_wid: float,
        reach_yaw: float,
        arch_pitch_deg: float = 56.0,
        face_roll_deg: float = 35.0,
        droop: float = 0.14,
    ):
        """
        Architectural *Strelitzia nicolai* (White Bird of Paradise) / *Calathea* paddle leaf:
        - Emerges from a shared basal fan (`clump_base`) with clasping sheath flare
        - `face_roll_deg` turns the broad paddle lamina toward the corridor viewer (`-Z`)
          while `reach_yaw = +-82 deg` keeps Z depth ultra-slim inside the terrarium!
        """
        fid = self.next_frond_id()
        p0 = np.array(clump_base, dtype=np.float64)
        p_gen = np.array(geniculum_pos, dtype=np.float64)
        p1 = p0 + np.array([0.0, 0.42 * (p_gen[1] - p0[1]), 0.0])
        p2 = p0 + (p_gen - p0) * 0.72 + np.array([0.0, 0.12 * (p_gen[1] - p0[1]), 0.0])

        n_pet = 9
        pet_pts = [cubic_bezier(p0, p1, p2, p_gen, t) for t in np.linspace(0, 1, n_pet)]
        pet_s = [0.46 * (t ** 1.08) for t in np.linspace(0, 1, n_pet)]
        self.add_tubular_stem(pet_pts, pet_s, r_base=0.0110, r_tip=0.0048, frond_id=fid, sides_n=6, sheath_boost=1.9)

        pitch0 = math.radians(arch_pitch_deg)
        horiz = np.array([math.sin(reach_yaw), 0.0, math.cos(reach_yaw)], dtype=np.float64)
        right0 = np.array([math.cos(reach_yaw), 0.0, -math.sin(reach_yaw)], dtype=np.float64)

        n_rows = 15
        n_cols = 4
        mid_rows = []
        for ri in range(n_rows):
            vf = ri / (n_rows - 1)
            ang = pitch0 * (1.0 - 0.75 * vf) - droop * (vf ** 1.8)
            along_h = blade_len * (0.85 * vf + 0.15 * (vf ** 0.85)) * math.cos(pitch0 * 0.55)
            along_y = blade_len * math.sin(pitch0) * vf - blade_len * droop * (vf ** 2.1)
            pt = p_gen + horiz * along_h + np.array([0.0, along_y, 0.0])
            up0 = np.array([-horiz[0] * math.sin(ang), math.cos(ang), -horiz[2] * math.sin(ang)], dtype=np.float64)
            up0 /= max(1e-6, np.linalg.norm(up0))
            cr, sr = math.cos(math.radians(face_roll_deg)), math.sin(math.radians(face_roll_deg))
            right_r = right0 * cr + up0 * sr
            up_r = -right0 * sr + up0 * cr
            sv = min(1.0, 0.46 + 0.54 * vf)
            mv = self.bm.verts.new(self._safe_pt(pt[0], pt[1], pt[2]))
            mid_rows.append((mv, map_quad(QUAD_STRELITZIA, 0.50, 0.03 + 0.94 * vf), (sv, float(fid) + 0.50), pt, right_r, up_r, sv))

        for side_sign in (-1.0, 1.0):
            grid = []
            for ri in range(n_rows):
                vf = ri / (n_rows - 1)
                mv, m_u0, m_u1, m_pt, right_r, up_r, sv = mid_rows[ri]
                hw = 0.5 * blade_wid * (math.sin(math.pi * (vf ** 0.65)) ** 0.58)
                row = [(mv, m_u0, m_u1)]
                for ci in range(1, n_cols):
                    uf = ci / (n_cols - 1)
                    ruffle = blade_wid * 0.03 * math.sin(vf * 4.5 * math.pi + side_sign * 0.7) * (uf ** 1.5)
                    v_keel = blade_wid * 0.08 * uf - blade_wid * 0.05 * (uf ** 2) + ruffle
                    pt = m_pt + right_r * (side_sign * hw * uf) + up_r * v_keel
                    u0 = map_quad(QUAD_STRELITZIA, 0.50 + side_sign * 0.47 * uf, 0.03 + 0.94 * vf)
                    flut = float(fid) + 0.50 + side_sign * 0.36 * uf * (0.3 + 0.7 * vf)
                    row.append((self.bm.verts.new(self._safe_pt(pt[0], pt[1], pt[2])), u0, (min(1.0, sv + 0.04 * uf), flut)))
                grid.append(row)

            for ri in range(n_rows - 1):
                for ci in range(n_cols - 1):
                    if side_sign > 0 and ri == 9 and ci >= 2:
                        continue
                    v00, u00, w00 = grid[ri][ci]
                    v01, u01, w01 = grid[ri][ci + 1]
                    v11, u11, w11 = grid[ri + 1][ci + 1]
                    v10, u10, w10 = grid[ri + 1][ci]
                    if side_sign > 0:
                        self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), (w00, w01, w11, w10))
                    else:
                        self._add_face((v01, v00, v10, v11), (u01, u00, u10, u11), (w01, w00, w10, w11))

    def add_sansevieria_blade(
        self,
        rhizome_pos: tuple[float, float, float],
        height: float,
        width: float,
        lean_x: float,
        lean_z: float,
        face_yaw: float,
        twist_deg: float = 22.0,
    ):
        fid = self.next_frond_id()
        bx, by, bz = rhizome_pos
        n_rows = 15
        n_cols = 5

        grid = []
        for ri in range(n_rows):
            vf = ri / (n_rows - 1)
            cx = bx + lean_x * (vf ** 1.45)
            cz = bz + lean_z * (vf ** 1.45)
            cy = by + height * vf
            yaw = face_yaw + math.radians(twist_deg) * vf
            right = np.array([math.cos(yaw), 0.0, -math.sin(yaw)], dtype=np.float64)
            fwd = np.array([math.sin(yaw), 0.0, math.cos(yaw)], dtype=np.float64)

            if vf < 0.84:
                hw = 0.5 * width * (0.48 + 0.52 * math.sin((vf / 0.84) * 0.78 * math.pi))
            else:
                lt = (vf - 0.84) / 0.16
                hw = 0.5 * width * 0.85 * math.cos(lt * 0.5 * math.pi)

            sv = vf ** 1.15
            row = []
            for ci in range(n_cols):
                ufs = -1.0 + 2.0 * (ci / (n_cols - 1))
                gutter = width * 0.18 * (ufs ** 2 - 0.35) * (1.0 - 0.7 * (vf ** 3))
                s_wave = width * 0.07 * math.sin(vf * 1.5 * math.pi)
                pt = np.array([cx, cy, cz]) + right * (hw * ufs) + fwd * (gutter + s_wave)
                lu = 0.50 + 0.48 * ufs
                lv = 0.02 + 0.96 * vf
                flut = float(fid) + 0.50 + 0.22 * ufs * vf
                row.append((self.bm.verts.new(self._safe_pt(pt[0], pt[1], pt[2])), map_quad(QUAD_SANSEVIERIA, lu, lv), (sv, flut)))
            grid.append(row)

        for ri in range(n_rows - 1):
            for ci in range(n_cols - 1):
                v00, u00, w00 = grid[ri][ci]
                v01, u01, w01 = grid[ri][ci + 1]
                v11, u11, w11 = grid[ri + 1][ci + 1]
                v10, u10, w10 = grid[ri + 1][ci]
                self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), (w00, w01, w11, w10))

    def add_fern_blade(
        self,
        base_pos: tuple[float, float, float],
        length: float,
        width: float,
        yaw: float,
        rise_angle_deg: float = 52.0,
        face_roll_deg: float = 0.0,
        droop: float = 0.18,
    ):
        fid = self.next_frond_id()
        bx, by, bz = base_pos
        horiz = np.array([math.sin(yaw), 0.0, math.cos(yaw)], dtype=np.float64)
        right0 = np.array([math.cos(yaw), 0.0, -math.sin(yaw)], dtype=np.float64)
        up0 = np.array([0.0, 1.0, 0.0], dtype=np.float64)
        cr, sr = math.cos(math.radians(face_roll_deg)), math.sin(math.radians(face_roll_deg))
        right = right0 * cr + up0 * sr
        up_r = -right0 * sr + up0 * cr
        ang0 = math.radians(rise_angle_deg)

        n_rows = 12
        n_cols = 5
        grid = []
        for ri in range(n_rows):
            vf = ri / (n_rows - 1)
            reach = length * math.cos(ang0 * 0.65) * (vf ** 0.92)
            y = by + length * math.sin(ang0) * math.sin(vf * 0.65 * math.pi) - length * droop * (vf ** 2.1)
            center = np.array([bx, y, bz]) + horiz * reach
            center[1] = y
            hw = 0.5 * width * (math.sin(math.pi * (vf ** 0.70)) ** 0.72)
            if ri == 0:
                hw = 0.10 * width
            sv = 0.88 * vf
            row = []
            for ci in range(n_cols):
                ufs = -1.0 + 2.0 * (ci / (n_cols - 1))
                wave_y = width * 0.13 * math.sin(vf * 6.5 * math.pi) * (abs(ufs) ** 1.6)
                keel_y = width * 0.12 * abs(ufs)
                pt = center + right * (hw * ufs) + up_r * (keel_y + wave_y)
                lu = 0.50 + 0.46 * ufs
                lv = 0.04 + 0.92 * vf
                flut = float(fid) + 0.50 + 0.34 * ufs * vf
                row.append((self.bm.verts.new(self._safe_pt(pt[0], pt[1], pt[2])), map_quad(QUAD_MONSTERA, lu, lv), (sv, flut)))
            grid.append(row)

        for ri in range(n_rows - 1):
            for ci in range(n_cols - 1):
                v00, u00, w00 = grid[ri][ci]
                v01, u01, w01 = grid[ri][ci + 1]
                v11, u11, w11 = grid[ri + 1][ci + 1]
                v10, u10, w10 = grid[ri + 1][ci]
                self._add_face((v00, v01, v11, v10), (u00, u01, u11, u10), (w00, w01, w11, w10))

    def finish_object(self) -> bpy.types.Object:
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(f'{self.name}_mesh')
        for m in self.mats:
            mesh.materials.append(m)
        self.bm.to_mesh(mesh)
        self.bm.free()

        mesh.validate(clean_customdata=False)
        mesh.uv_layers['UVMap'].active = True
        mesh.uv_layers['UVMap'].active_render = True
        mesh.calc_tangents(uvmap='UVMap')

        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = (0.0, 0.0, 0.0)
        collection.objects.link(obj)

        coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
        mesh.vertices.foreach_get('co', coords)
        coords = coords.reshape(-1, 3)
        ex, ey, ez = coords[:, 0], coords[:, 2], -coords[:, 1]
        print(
            f'BUILT {self.name:30s}: tris={len(mesh.polygons):5d} verts={len(mesh.vertices):5d} '
            f'fronds={self.frond_counter:2d} '
            f'X=[{ex.min():6.3f},{ex.max():6.3f}] (+-{self.max_x:.3f}) '
            f'Y=[{ey.min():6.3f},{ey.max():6.3f}] ({self.max_y:.3f}) '
            f'Z=[{ez.min():6.3f},{ez.max():6.3f}] (+-{self.max_z:.3f})'
        )
        assert np.abs(ex).max() <= self.max_x + 1e-3
        assert ey.max() <= self.max_y + 1e-3
        assert np.abs(ez).max() <= self.max_z + 1e-3
        return obj


built_objects: list[bpy.types.Object] = []

# =============================================================================
# 0. `S8_PALM_FLOOR_SLIM` (Multi-Cane *Howea forsteriana* Kentia Palm)
# =============================================================================
b0 = BotanicalBuilder('S8_PALM_FLOOR_SLIM', max_x=0.140, max_y=1.740, max_z=0.290)
b0.add_soil_and_pebbles(rx=0.132, rz=0.205, y_base=-0.010, height=0.042, seed=101)

# 3 Ringed bamboo-like Kentia canes emerging together at the pot center
canes0 = [
    (( 0.000, 0.00,  0.000), ( 0.000, 0.56,  0.005), 0.019),
    ((-0.016, 0.00, -0.025), (-0.022, 0.42, -0.045), 0.016),
    (( 0.016, 0.00,  0.025), ( 0.022, 0.38,  0.045), 0.015),
]
for c_bot, c_top, cr in canes0:
    b0.add_palm_cane(c_bot, c_top, r_base=cr)

# 12 Dense, feathery overlapping C2 Bezier pinnate fronds in a graceful vase-fountain silhouette!
palm0_fronds = [
    # (crown_pos, yaw_deg, arch_h, reach, drop, leaf_len, leaf_wid, pairs)
    (( 0.000, 0.55,  0.005),    8.0, 1.18, 0.27, 0.04, 0.170, 0.027, 17),
    (( 0.000, 0.55,  0.005), -168.0, 1.12, 0.26, 0.05, 0.170, 0.027, 17),
    (( 0.000, 0.53,  0.005),   32.0, 1.02, 0.27, 0.07, 0.160, 0.026, 16),
    (( 0.000, 0.53,  0.005), -146.0, 0.98, 0.27, 0.08, 0.160, 0.026, 16),
    ((-0.022, 0.41, -0.045), -162.0, 0.92, 0.26, 0.09, 0.155, 0.025, 15),
    ((-0.022, 0.41, -0.045),  144.0, 0.82, 0.26, 0.11, 0.150, 0.024, 15),
    ((-0.022, 0.40, -0.045),  -36.0, 0.84, 0.26, 0.10, 0.150, 0.024, 15),
    (( 0.022, 0.37,  0.045),   18.0, 0.88, 0.26, 0.09, 0.155, 0.025, 15),
    (( 0.022, 0.37,  0.045),  -26.0, 0.78, 0.26, 0.11, 0.150, 0.024, 15),
    (( 0.022, 0.36,  0.045),  138.0, 0.72, 0.25, 0.12, 0.145, 0.024, 14),
    (( 0.000, 0.28,  0.000),   46.0, 0.58, 0.24, 0.12, 0.135, 0.023, 13),
    (( 0.000, 0.28,  0.000), -128.0, 0.54, 0.24, 0.12, 0.135, 0.023, 13),
]
for cpos, yd, ah, reach, drp, ll, lw, npairs in palm0_fronds:
    b0.add_pinnate_palm_frond(cpos, math.radians(yd), ah, reach, drp, ll, lw, n_pairs=npairs, aniso_x=0.46, aniso_z=1.0)

# Lush Bird's-Nest Fern & Philodendron collar around cane base
for fy_deg, fl in ((4.0, 0.25), (176.0, 0.24), (28.0, 0.22), (-152.0, 0.21), (-28.0, 0.20), (152.0, 0.20)):
    b0.add_fern_blade((0.0, 0.02, 0.0), fl, 0.076, math.radians(fy_deg), rise_angle_deg=52.0, droop=0.14)

built_objects.append(b0.finish_object())

# =============================================================================
# 1. `S8_TERRARIUM_TALL_SPECIMEN` (Natural Asymmetric 1.66m Tropical Showcase)
# =============================================================================
b1 = BotanicalBuilder('S8_TERRARIUM_TALL_SPECIMEN', max_x=0.550, max_y=1.660, max_z=0.118)
b1.add_soil_and_pebbles(rx=0.510, rz=0.105, y_base=-0.012, height=0.045, seed=202)

strel_tall = [
    # Natural asymmetric Bird-of-Paradise heights & angles (dominant right-center hero + layered fan!)
    (( 0.05, 0.01, 0.03), ( 0.12, 0.94,  0.01), 0.74, 0.25,  82.0, 58.0,  42.0, 0.12),
    ((-0.07, 0.01, 0.03), (-0.15, 0.80,  0.01), 0.68, 0.24, -84.0, 54.0, -42.0, 0.14),
    ((-0.01, 0.01, 0.04), (-0.02, 0.96,  0.02), 0.60, 0.23, -72.0, 68.0, -50.0, 0.10),
    (( 0.07, 0.01, 0.02), ( 0.26, 0.66,  0.00), 0.62, 0.22,  88.0, 44.0,  46.0, 0.15),
    ((-0.08, 0.01, 0.02), (-0.28, 0.56,  0.00), 0.58, 0.21, -88.0, 40.0, -46.0, 0.16),
    (( 0.08, 0.01, 0.02), ( 0.36, 0.42, -0.01), 0.48, 0.19,  86.0, 34.0,  48.0, 0.18),
    ((-0.09, 0.01, 0.02), (-0.36, 0.38, -0.01), 0.46, 0.18, -86.0, 32.0, -48.0, 0.18),
]
for cb, gp, bl, bw, ry, ap, fr, drp in strel_tall:
    b1.add_paddle_leaf(cb, gp, bl, bw, math.radians(ry), arch_pitch_deg=ap, face_roll_deg=fr, droop=drp)

monstera_tall = [
    ((-0.05, 0.02, 0.02), (-0.19, 0.82, -0.03), 0.35, 0.29, 168.0, -68.0,  10.0, True),
    (( 0.04, 0.02, 0.02), ( 0.15, 0.72, -0.03), 0.33, 0.27, -166.0, -70.0, -12.0, True),
    (( 0.00, 0.02, 0.01), ( 0.02, 0.54, -0.04), 0.31, 0.26, 178.0, -72.0,  -4.0, True),
    ((-0.18, 0.02, 0.02), (-0.35, 0.54, -0.02), 0.28, 0.24, 156.0, -68.0,  16.0, True),
    (( 0.18, 0.02, 0.02), ( 0.33, 0.48, -0.02), 0.28, 0.24, -154.0, -68.0, -16.0, True),
    ((-0.24, 0.02, 0.01), (-0.42, 0.32, -0.02), 0.24, 0.20, 148.0, -66.0,  20.0, False),
    (( 0.24, 0.02, 0.01), ( 0.41, 0.35, -0.02), 0.24, 0.20, -148.0, -66.0, -20.0, False),
]
for bp, gp, bl, bw, fy, hp, rl, fen in monstera_tall:
    b1.add_monstera_leaf(bp, gp, bl, bw, math.radians(fy), hang_pitch_deg=hp, roll_deg=rl, fenestrated=fen)

for fx, fy_deg, froll, fl in (
    (-0.26, -86.0, -32.0, 0.30), (-0.08, -78.0, -38.0, 0.25),
    ( 0.09,  78.0,  38.0, 0.26), ( 0.27,  86.0,  32.0, 0.29),
    (-0.40, -88.0, -28.0, 0.24), ( 0.40,  88.0,  28.0, 0.24),
):
    b1.add_fern_blade((fx, 0.02, 0.01), fl, 0.092, math.radians(fy_deg), rise_angle_deg=50.0, face_roll_deg=froll, droop=0.14)

built_objects.append(b1.finish_object())

# =============================================================================
# 2. `S8_TERRARIUM_BENCH_SPECIMEN` (Natural Asymmetric 0.97m Tropical Arrangement)
# =============================================================================
b2 = BotanicalBuilder('S8_TERRARIUM_BENCH_SPECIMEN', max_x=0.510, max_y=0.970, max_z=0.080)
b2.add_soil_and_pebbles(rx=0.470, rz=0.070, y_base=-0.010, height=0.036, seed=303)

# Off-center parlor palm clump (`x = -0.08`) arching asymmetrically across the showcase
b2.add_palm_cane((-0.08, 0.0, 0.01), (-0.09, 0.20, 0.01), r_base=0.015)
for cpos, yd, ah, reach, ll in (
    ((-0.09, 0.19, 0.01), -86.0, 0.64, 0.40, 0.150),
    ((-0.09, 0.19, 0.01),  84.0, 0.68, 0.50, 0.155),
    ((-0.09, 0.17, 0.01), -92.0, 0.48, 0.38, 0.135),
    ((-0.09, 0.17, 0.01),  90.0, 0.52, 0.46, 0.140),
    ((-0.09, 0.20, 0.01),  76.0, 0.72, 0.34, 0.140),
):
    b2.add_pinnate_palm_frond(cpos, math.radians(yd), ah, reach, 0.10, ll, 0.023, n_pairs=15, aniso_x=1.0, aniso_z=0.32)

# Asymmetric Calathea / Strelitzia paddles (`right-side tall paddle + mid-left paddle`)
for cb, gp, bl, bw, ry, ap, fr in (
    (( 0.10, 0.01, 0.02), ( 0.18, 0.50, 0.01), 0.46, 0.19,  84.0, 54.0,  44.0),
    ((-0.12, 0.01, 0.02), (-0.22, 0.40, 0.01), 0.40, 0.17, -86.0, 46.0, -44.0),
    (( 0.08, 0.01, 0.02), ( 0.02, 0.54, 0.01), 0.38, 0.17, -78.0, 58.0, -48.0),
):
    b2.add_paddle_leaf(cb, gp, bl, bw, math.radians(ry), arch_pitch_deg=ap, face_roll_deg=fr, droop=0.11)

# Asymmetric Monstera deliciosa showcase leaves
monstera_bench = [
    ((-0.04, 0.02, 0.01), (-0.06, 0.64, -0.02), 0.29, 0.25, 174.0, -72.0,   6.0, True),
    (( 0.12, 0.02, 0.01), ( 0.24, 0.56, -0.02), 0.27, 0.23, -166.0, -72.0, -12.0, True),
    ((-0.18, 0.02, 0.01), (-0.33, 0.48, -0.01), 0.25, 0.21, 160.0, -72.0,  16.0, True),
    (( 0.06, 0.02, 0.01), ( 0.10, 0.38, -0.03), 0.24, 0.20, -176.0, -74.0,  -4.0, True),
    (( 0.22, 0.02, 0.01), ( 0.38, 0.38, -0.01), 0.23, 0.19, -156.0, -72.0, -18.0, False),
]
for bp, gp, bl, bw, fy, hp, rl, fen in monstera_bench:
    b2.add_monstera_leaf(bp, gp, bl, bw, math.radians(fy), hang_pitch_deg=hp, roll_deg=rl, fenestrated=fen)

for fx, fy_deg, froll in ((-0.28, -88.0, -34.0), (-0.02, 84.0, 36.0), (0.28, 88.0, 32.0), (-0.39, -88.0, -28.0)):
    b2.add_fern_blade((fx, 0.02, 0.01), 0.24, 0.082, math.radians(fy_deg), rise_angle_deg=50.0, face_roll_deg=froll, droop=0.13)

built_objects.append(b2.finish_object())

# =============================================================================
# 3. `S8_SUITE_SILL_SANSEVIERIA` (3 Clumped Rhizome Rosettes of Sansevieria + Heartleaf Philodendron)
# =============================================================================
b3 = BotanicalBuilder('S8_SUITE_SILL_SANSEVIERIA', max_x=0.340, max_y=0.780, max_z=0.088)
b3.add_soil_and_pebbles(rx=0.310, rz=0.074, y_base=-0.010, height=0.034, seed=404)

# 3 Natural Tight Rhizome Rosettes (`left = -0.19`, `center = 0.00`, `right = +0.19`) — NOT fence pickets!
rosette_blades = [
    # Left rhizome (`x = -0.19`)
    ((-0.19, 0.01,  0.00), 0.64, 0.074, -0.07, -0.012,  12.0,  22.0),
    ((-0.18, 0.01,  0.01), 0.54, 0.068,  0.03,  0.016, -22.0, -18.0),
    ((-0.20, 0.01, -0.01), 0.44, 0.064, -0.10,  0.012,  28.0,  16.0),
    ((-0.17, 0.01,  0.00), 0.36, 0.058,  0.05, -0.018, -14.0,  18.0),
    # Tall sculptural center rhizome (`x = 0.00`)
    (( 0.00, 0.01,  0.01), 0.76, 0.082,  0.00, -0.010,   4.0, -24.0),
    ((-0.02, 0.01,  0.00), 0.68, 0.076, -0.06,  0.016,  20.0,  20.0),
    (( 0.02, 0.01, -0.01), 0.60, 0.072,  0.06, -0.016, -18.0, -18.0),
    (( 0.01, 0.01,  0.01), 0.46, 0.064, -0.04, -0.018,  26.0,  16.0),
    ((-0.01, 0.01,  0.00), 0.35, 0.056,  0.04,  0.018, -28.0, -14.0),
    # Right rhizome (`x = +0.19`)
    (( 0.19, 0.01,  0.00), 0.66, 0.076,  0.07, -0.012, -10.0,  22.0),
    (( 0.18, 0.01,  0.01), 0.56, 0.068, -0.03,  0.016,  22.0, -20.0),
    (( 0.20, 0.01, -0.01), 0.45, 0.064,  0.10,  0.012, -26.0,  16.0),
    (( 0.17, 0.01,  0.00), 0.34, 0.056, -0.05, -0.018,  16.0, -16.0),
]
for rpos, sh, sw, lx, lz, yd, tw in rosette_blades:
    b3.add_sansevieria_blade(rpos, sh, sw, lx, lz, math.radians(yd), twist_deg=tw)

# Broad glossy Philodendron heart leaves + wavy Asplenium ferns tucked between the 3 rosettes!
for bp, gp, bl, bw, fy, rl in (
    ((-0.09, 0.02, 0.00), (-0.10, 0.28, -0.02), 0.20, 0.17, 174.0,  12.0),
    (( 0.09, 0.02, 0.00), ( 0.10, 0.27, -0.02), 0.20, 0.17, -174.0, -12.0),
):
    b3.add_monstera_leaf(bp, gp, bl, bw, math.radians(fy), hang_pitch_deg=-70.0, roll_deg=rl, fenestrated=False)

for fx, fy_deg, froll in ((-0.24, -86.0, -28.0), (-0.09, -82.0, -32.0), (0.09, 82.0, 32.0), (0.24, 86.0, 28.0)):
    b3.add_fern_blade((fx, 0.02, 0.00), 0.20, 0.072, math.radians(fy_deg), rise_angle_deg=50.0, face_roll_deg=froll, droop=0.14)

built_objects.append(b3.finish_object())

# =============================================================================
# 4. `S8_2F_VIP_PALM_CROWN` (Full Radial Kentia/Parlor Palm Fountain Crown for 4 2F VIP Planters)
# =============================================================================
b4 = BotanicalBuilder('S8_2F_VIP_PALM_CROWN', max_x=0.310, max_y=0.820, max_z=0.310)
b4.add_soil_and_pebbles(rx=0.185, rz=0.185, y_base=-0.008, height=0.032, seed=505)

b4.add_palm_cane((0.0, 0.0, 0.0), (0.0, 0.24, 0.0), r_base=0.017)
b4.add_palm_cane((-0.02, 0.0, 0.015), (-0.03, 0.18, 0.02), r_base=0.014)
b4.add_palm_cane(( 0.02, 0.0, -0.015), ( 0.03, 0.17, -0.02), r_base=0.014)

for k in range(11):
    ang = k * 2.39996
    tier = k / 10.0
    ah = 0.54 - 0.18 * tier
    reach = 0.21 + 0.06 * tier
    cy = 0.23 - 0.07 * tier
    b4.add_pinnate_palm_frond(
        (0.018 * math.sin(ang), cy, 0.018 * math.cos(ang)),
        ang, ah, reach, tip_drop=0.12 + 0.06 * tier, leaflet_len=0.135, leaflet_width=0.022,
        n_pairs=15, aniso_x=1.0, aniso_z=1.0,
    )

for k in range(6):
    ang = k * (2.0 * math.pi / 6.0) + 0.3
    b4.add_monstera_leaf(
        (0.02 * math.sin(ang), 0.01, 0.02 * math.cos(ang)),
        (0.13 * math.sin(ang), 0.24, 0.13 * math.cos(ang)),
        blade_len=0.17, blade_wid=0.15, face_yaw=ang, hang_pitch_deg=-56.0, fenestrated=False,
    )

built_objects.append(b4.finish_object())

# =============================================================================
# Save Editable `.blend` & Export Verified `.glb`
# =============================================================================
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

bpy.ops.object.select_all(action='DESELECT')
for o in built_objects:
    o.location = (0.0, 0.0, 0.0)
    o.select_set(True)
bpy.context.view_layer.objects.active = built_objects[0]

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


def orthogonalize_and_verify_botanical_glb(path: Path):
    data = bytearray(path.read_bytes())
    jlen = struct.unpack_from('<I', data, 12)[0]
    model = json.loads(data[20:20 + jlen])
    bin_off = 28 + jlen

    def acc(index: int, comps: int):
        e = model['accessors'][index]
        v = model['bufferViews'][e['bufferView']]
        off = bin_off + v.get('byteOffset', 0) + e.get('byteOffset', 0)
        return np.ndarray(
            (e['count'], comps), dtype='<f4', buffer=data,
            offset=off, strides=(v.get('byteStride', comps * 4), 4),
        )

    max_dot = 0.0
    total_verts = 0
    total_prims = 0
    for mesh in model.get('meshes', []):
        for prim in mesh.get('primitives', []):
            total_prims += 1
            attrs = prim['attributes']
            assert 'TEXCOORD_0' in attrs and 'TEXCOORD_1' in attrs
            assert 'NORMAL' in attrs and 'TANGENT' in attrs
            n = acc(attrs['NORMAL'], 3)
            t = acc(attrs['TANGENT'], 4)
            uv1 = acc(attrs['TEXCOORD_1'], 2)
            total_verts += len(n)
            assert np.all(np.isfinite(uv1))
            assert uv1[:, 0].min() >= -1e-4 and uv1[:, 0].max() <= 1.001

            n_len = np.linalg.norm(n, axis=1, keepdims=True)
            n[:] = np.where(n_len > 1e-6, n / n_len, np.array([0.0, 1.0, 0.0], dtype='<f4'))
            proj = t[:, :3] - n * (n * t[:, :3]).sum(axis=1, keepdims=True)
            empty = np.linalg.norm(proj, axis=1) < 1e-5
            if np.any(empty):
                f = n[empty]
                proj[empty] = np.cross(f, np.eye(3, dtype='<f4')[abs(f).argmin(axis=1)])
            t[:, :3] = proj / np.linalg.norm(proj, axis=1, keepdims=True)
            t[:, 3] = np.where(t[:, 3] < 0, -1.0, 1.0)
            dots = np.abs((n * t[:, :3]).sum(axis=1)).max()
            max_dot = max(max_dot, float(dots))

    path.write_bytes(data)
    print(f'VERIFIED {path.name}: {len(model["meshes"])} meshes, {total_prims} prims, {total_verts} verts, max |n·t| = {max_dot:.7f}')


orthogonalize_and_verify_botanical_glb(OUT_GLB)

# =============================================================================
# Render Full 5-Archetype Studio Lineup Sheet (Turned to Each Plant's Showcase Face!)
# =============================================================================
# Rotate `S8_PALM_FLOOR_SLIM` 90 deg in preview so we see its wide feathery Z-fan!
preview_placements = [
    (-2.15, math.radians(90.0)),
    (-1.05, 0.0),
    ( 0.22, 0.0),
    ( 1.28, 0.0),
    ( 2.15, 0.0),
]
for o, (sx, rz) in zip(built_objects, preview_placements):
    o.location = (sx, 0.0, 0.0)
    o.rotation_euler = (0.0, 0.0, rz)

world = bpy.data.worlds.new('StudioWorld')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.038, 0.042, 0.052, 1.0)
bg.inputs['Strength'].default_value = 1.0

for lname, loc, rot_deg, energy, col in (
    ('KeyLight', (1.0, -4.2, 3.4), (52.0, 0.0, 14.0), 480.0, (1.0, 0.88, 0.72)),
    ('FillLight', (-2.8, -3.6, 2.2), (62.0, 0.0, -30.0), 220.0, (0.76, 0.88, 1.0)),
    ('RimLight', (0.0, 2.8, 2.9), (-48.0, 0.0, 180.0), 280.0, (1.0, 0.76, 0.48)),
):
    ld = bpy.data.lights.new(lname, type='AREA')
    ld.energy = energy
    ld.size = 3.2
    ld.color = col
    lo = bpy.data.objects.new(lname, ld)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)

cam_d = bpy.data.cameras.new('LineupCam')
cam_d.lens = 26.0
cam_o = bpy.data.objects.new('LineupCam', cam_d)
cam_o.location = (0.00, -4.65, 0.92)
direction = Vector((0.00, 0.0, 0.68)) - cam_o.location
cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(cam_o)
scene.camera = cam_o

scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE'
scene.render.resolution_x = 1920
scene.render.resolution_y = 840
scene.render.filepath = str(RENDER_DIR / 'botanical_lineup.png')
bpy.ops.render.render(write_still=True)
print('RENDERED studio lineup:', RENDER_DIR / 'botanical_lineup.png')
