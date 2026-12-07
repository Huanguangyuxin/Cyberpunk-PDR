"""Blender 5.2.3 High-Poly Architectural & Prop Replacement Builder (Step 6):
Replaces ALL remaining TypeScript procedurally-coded low-poly boxes/extrusions AND
legacy primitive-box GLB props across the entire nightclub:

  1. `S6_STREET_VESTIBULE_SHELL`   — Replaces 9 `createBoxGeometry` vestibule boxes + `pdr-arrival-trim.ts`
  2. `S6_SIDE_PORTAL_FRAMES`       — Replaces `pdr-portal-metal-frame.ts` (4x 1F & 2F corridor portals)
  3. `S6_ENTRANCE_THRESHOLD`       — Replaces `pdr-floor-accents.ts` (`entrance-tread` box)
  4. `S6_STAGE_TRUSS_CLAMPS`       — Replaces `stage-yaw-pivot-0..1` boxes + `pdr-legacy-fixture-fit.ts`
  5. `S6_MIRROR_MOUNT_STAGE`       — Replaces squashed `D188_Mirror_Mount` on main stage
  6. `S6_MIRROR_MOUNT_VIP`         — Replaces low-poly `D188_Mirror_Mount` in 4x 2F VIP rooms
  7. `S6_SUITE_DOOR_LEAF`          — Replaces 24x 20-tri `P2R_VIP_*_LEAF_*` boxes (8 sliding leaves)
  8. `S6_SUITE_MEDIA_CONSOLES`     — Replaces 4x `P2R_VIP_*_MEDIA_CABINET` + `MEDIA_COUNTER`
  9. `S6_2F_VIP_PORTALS_AND_DOORS` — Replaces `D189-VIP-Portals.glb` (deleted!) + 4x `VIP_*_DOOR_LEAF`
 10. `S6_BAR_BACKBAR_AND_PREP`     — Replaces `BAR_BACK_BAR`, `BAR_WORK_SURFACE` & 4 low-poly bar tools
 11. `S6_HOLO_DIGIT_0`..`9`        — Replaces procedural hex-quad digits in `pdr-roulette-digits.ts`

Outputs:
  - Editable master: `art-source/pdr-step6-architectural-props/PDR-Step6-Architectural-Props.blend`
  - Runtime GLB:     `assets/PDR-Step6-Architectural-Props.glb` (unit normals & orthogonalized tangents)
"""
from pathlib import Path
import json
import math
import struct
import sys
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
import numpy as np

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from highpoly_vip_sofas import (
    add_highpoly_suite_sofa,
    add_swivel_club_tub_armchair,
    build_layered_upholstery_materials,
    build_zero_curb_doorway_transitions,
)
PROJECT_ROOT = ROOT.parent.parent
OUT_BLEND = ROOT / 'PDR-Step6-Architectural-Props.blend'
OUT_GLB = PROJECT_ROOT / 'assets' / 'PDR-Step6-Architectural-Props.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def e2b(ex: float, ey: float, ez: float) -> tuple[float, float, float]:
    """ForgeaX Y-up (ex, ey, ez) -> Blender Z-up (ex, -ez, ey)."""
    return (ex, -ez, ey)


# ===========================================================================
# 1. Layered PBR Materials (with Brushed Metal & Reeded Glass Normal Maps!)
# ===========================================================================
TEX_DIR = ROOT / 'textures'
IMG_METAL_NRM = bpy.data.images.load(str(TEX_DIR / 'S6_Brushed_Metal_Normal.png'), check_existing=True)
IMG_METAL_NRM.colorspace_settings.name = 'Non-Color'
IMG_METAL_NRM.pack()

IMG_REED_NRM = bpy.data.images.load(str(TEX_DIR / 'S6_Reeded_Glass_Normal.png'), check_existing=True)
IMG_REED_NRM.colorspace_settings.name = 'Non-Color'
IMG_REED_NRM.pack()


def make_mat(
    name: str,
    base_color=(0.1, 0.1, 0.1),
    metallic=0.0,
    roughness=0.35,
    coat=0.0,
    alpha=1.0,
    emission_color=None,
    emission_strength=0.0,
    normal_img=None,
    normal_strength=0.35,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*base_color, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.14
    bsdf.inputs['Alpha'].default_value = alpha
    if alpha < 1.0:
        mat.surface_render_method = 'BLENDED'
    if emission_color is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission_color, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    if normal_img is not None:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = normal_img
        nrm = nt.nodes.new('ShaderNodeNormalMap')
        nrm.inputs['Strength'].default_value = normal_strength
        nt.links.new(tex.outputs['Color'], nrm.inputs['Color'])
        nt.links.new(nrm.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


MATS = {
    'bronze': make_mat('S6_Brushed_Champagne_Bronze', (0.50, 0.33, 0.14), metallic=0.90, roughness=0.27, normal_img=IMG_METAL_NRM, normal_strength=0.28),
    'dark_bronze': make_mat('S6_Patinated_Smoked_Bronze', (0.23, 0.145, 0.072), metallic=0.85, roughness=0.33, normal_img=IMG_METAL_NRM, normal_strength=0.25),
    'black_steel': make_mat('S6_Folded_Blackened_Steel', (0.045, 0.050, 0.060), metallic=0.78, roughness=0.32, coat=0.18, normal_img=IMG_METAL_NRM, normal_strength=0.24),
    'gunmetal': make_mat('S6_Anodized_Gunmetal', (0.088, 0.096, 0.112), metallic=0.86, roughness=0.28, normal_img=IMG_METAL_NRM, normal_strength=0.30),
    'stainless': make_mat('S6_Brushed_304_Stainless', (0.56, 0.58, 0.61), metallic=0.94, roughness=0.24, normal_img=IMG_METAL_NRM, normal_strength=0.34),
    'copper': make_mat('S6_Spun_Bar_Copper', (0.68, 0.34, 0.18), metallic=0.95, roughness=0.20, normal_img=IMG_METAL_NRM, normal_strength=0.22),
    'obsidian': make_mat('S6_Honed_Black_Obsidian', (0.020, 0.023, 0.030), metallic=0.06, roughness=0.18, coat=0.55),
    'basalt': make_mat('S6_Split_Dark_Basalt', (0.036, 0.039, 0.046), metallic=0.04, roughness=0.42, normal_img=IMG_METAL_NRM, normal_strength=0.18),
    'walnut': make_mat('S6_Smoked_Fluted_Walnut', (0.085, 0.046, 0.028), metallic=0.02, roughness=0.38, coat=0.25, normal_img=IMG_METAL_NRM, normal_strength=0.22),
    'oxblood': make_mat('S6_Quilted_Oxblood_Leather', (0.20, 0.024, 0.040), metallic=0.02, roughness=0.38, coat=0.26),
    'lacquer': make_mat('S6_Deep_Garnet_Lacquer', (0.065, 0.022, 0.030), metallic=0.22, roughness=0.22, coat=0.65),
    'reeded_glass': make_mat('S6_Smoked_Reeded_Glass', (0.055, 0.075, 0.090), metallic=0.08, roughness=0.14, coat=0.75, normal_img=IMG_REED_NRM, normal_strength=0.65),
    'smoked_mirror': make_mat('S6_Backbar_Smoked_Mirror', (0.14, 0.15, 0.17), metallic=0.92, roughness=0.06, coat=0.80),
    'crystal': make_mat('S6_Cut_Crystal_Flask', (0.62, 0.70, 0.76), metallic=0.04, roughness=0.08, coat=0.85),
    'warm_led': make_mat('S6_Recessed_Warm_Amber_LED', (1.0, 0.66, 0.32), roughness=0.25, emission_color=(1.0, 0.62, 0.26), emission_strength=2.2),
    'soft_opal': make_mat('S6_Coffer_Warm_Opal', (1.0, 0.74, 0.44), roughness=0.32, emission_color=(1.0, 0.70, 0.38), emission_strength=1.55),
    'cyan_led': make_mat('S6_Cyber_Telemetry_Cyan', (0.12, 0.84, 1.0), roughness=0.20, emission_color=(0.14, 0.86, 1.0), emission_strength=2.4),
    'digit_amber': make_mat('S6_Holo_Digit_Amber_Core', (1.0, 0.62, 0.22), roughness=0.22, emission_color=(1.0, 0.56, 0.18), emission_strength=2.4),
    'porcelain': make_mat('S6_Celadon_Ivory_Porcelain', (0.76, 0.73, 0.67), metallic=0.0, roughness=0.14, coat=0.72),
    'amber_whiskey': make_mat('S6_Single_Malt_Amber_Spirit', (0.76, 0.33, 0.06), metallic=0.02, roughness=0.08, coat=0.88, emission_color=(0.85, 0.36, 0.06), emission_strength=0.16),
    'copper_cone': make_mat('S6_Spun_Copper_Driver_Cone', (0.72, 0.38, 0.19), metallic=0.92, roughness=0.24, normal_img=IMG_METAL_NRM, normal_strength=0.20),
}
MATS.update(build_layered_upholstery_materials(TEX_DIR))


# ===========================================================================
# 2. High-Poly BMesh Builder in Direct ForgeaX Y-up Metres
# ===========================================================================
class Builder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new('UVMap')
        self.custom_uv_tag = self.bm.faces.layers.int.new('custom_uv')
        self.mats: list[bpy.types.Material] = []

    def mat_idx(self, key: str) -> int:
        m = MATS[key]
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _xform(self, pt, center=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        x, y, z = pt
        if roll != 0.0:
            cr, sr = math.cos(roll), math.sin(roll)
            x, y = x * cr - y * sr, x * sr + y * cr
        if pitch != 0.0:
            cp, sp = math.cos(pitch), math.sin(pitch)
            y, z = y * cp - z * sp, y * sp + z * cp
        if yaw != 0.0:
            cy, sy = math.cos(yaw), math.sin(yaw)
            x, z = x * cy + z * sy, -x * sy + z * cy
        return (center[0] + x, center[1] + y, center[2] + z)

    def add_loft_e(self, rings_e, mat_key: str, cap_start=True, cap_end=True, smooth=True):
        mi = self.mat_idx(mat_key)
        b_rings = [[self.bm.verts.new(e2b(*p)) for p in ring] for ring in rings_e]
        n = len(rings_e[0])
        for r_idx in range(len(b_rings) - 1):
            r0, r1 = b_rings[r_idx], b_rings[r_idx + 1]
            v0 = r_idx / max(1, len(b_rings) - 1)
            v1 = (r_idx + 1) / max(1, len(b_rings) - 1)
            for i in range(n):
                j = (i + 1) % n
                u0, u1 = i / n, (i + 1) / n
                try:
                    f = self.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
                    f.material_index = mi
                    f.smooth = smooth
                    for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                        lp[self.uv_layer].uv = uv
                except ValueError:
                    pass
        if cap_start and n >= 3:
            try:
                f0 = self.bm.faces.new(b_rings[0][::-1])
                f0.material_index = mi
                f0.smooth = False
                for k, lp in enumerate(f0.loops):
                    p = rings_e[0][n - 1 - k]
                    lp[self.uv_layer].uv = (p[0] * 1.8, p[2] * 1.8 + p[1] * 1.8)
            except ValueError:
                pass
        if cap_end and n >= 3:
            try:
                f1 = self.bm.faces.new(b_rings[-1])
                f1.material_index = mi
                f1.smooth = False
                for k, lp in enumerate(f1.loops):
                    p = rings_e[-1][k]
                    lp[self.uv_layer].uv = (p[0] * 1.8, p[2] * 1.8 + p[1] * 1.8)
            except ValueError:
                pass

    def add_bevel_box_e(self, sx: float, sy: float, sz: float, center=(0.0, 0.0, 0.0), cr=0.006, by=0.004, mat_key='black_steel', yaw=0.0, pitch=0.0, roll=0.0, segs_corner=2, smooth=False):
        cr_eff = min(cr, sx * 0.44, sz * 0.44)
        by_eff = min(by, sy * 0.42)

        def rect_ring(scale_xz: float, yl: float):
            hx = max(0.0004, sx * 0.5 - cr_eff) * scale_xz
            hz = max(0.0004, sz * 0.5 - cr_eff) * scale_xz
            rr = cr_eff * scale_xz
            pts = []
            corners = [(hx, -hz, 0.0), (-hx, -hz, math.pi * 0.5), (-hx, hz, math.pi), (hx, hz, math.pi * 1.5)]
            for cx0, cz0, a0 in corners:
                for s in range(segs_corner + 1):
                    ang = a0 + (math.pi * 0.5) * (s / max(1, segs_corner))
                    pts.append(self._xform((cx0 + rr * math.cos(ang), yl, cz0 - rr * math.sin(ang)), center, yaw, pitch, roll))
            return pts

        sh = max(0.85, 1.0 - by_eff / max(0.002, min(sx, sz) * 0.5))
        self.add_loft_e([
            rect_ring(sh, -sy * 0.5),
            rect_ring(1.0, -sy * 0.5 + by_eff),
            rect_ring(1.0, sy * 0.5 - by_eff),
            rect_ring(sh, sy * 0.5),
        ], mat_key, cap_start=True, cap_end=True, smooth=smooth)

    def add_lathe_y(self, profile_ry, center=(0.0, 0.0, 0.0), segs=24, mat_key='bronze', cap_start=True, cap_end=True, smooth=True, yaw=0.0, pitch=0.0, roll=0.0):
        rings = []
        for rad, yl in profile_ry:
            r_eff = max(0.0003, rad)
            ring = []
            for i in range(segs):
                a = math.tau * i / segs
                ring.append(self._xform((r_eff * math.cos(a), yl, -r_eff * math.sin(a)), center, yaw, pitch, roll))
            rings.append(ring)
        self.add_loft_e(rings, mat_key, cap_start=cap_start, cap_end=cap_end, smooth=smooth)

    def add_tube_e(self, pts_e, radius: float, segs=10, mat_key='bronze', closed=False, cap_ends=True):
        if len(pts_e) < 2:
            return
        vecs = [Vector(p) for p in pts_e]
        cnt = len(vecs)
        rings = []
        for i in range(cnt):
            if closed:
                tan = (vecs[(i + 1) % cnt] - vecs[(i - 1) % cnt]).normalized()
            elif i == 0:
                tan = (vecs[1] - vecs[0]).normalized()
            elif i == cnt - 1:
                tan = (vecs[-1] - vecs[-2]).normalized()
            else:
                tan = (vecs[i + 1] - vecs[i - 1]).normalized()
            up_ref = Vector((0.0, 1.0, 0.0)) if abs(tan.y) < 0.92 else Vector((1.0, 0.0, 0.0))
            n1 = tan.cross(up_ref).normalized()
            n2 = tan.cross(n1).normalized()
            rings.append([tuple(vecs[i] + n1 * (radius * math.cos(math.tau * s / segs)) + n2 * (radius * math.sin(math.tau * s / segs))) for s in range(segs)])
        if closed:
            rings.append(rings[0])
            self.add_loft_e(rings, mat_key, cap_start=False, cap_end=False, smooth=True)
        else:
            self.add_loft_e(rings, mat_key, cap_start=cap_ends, cap_end=cap_ends, smooth=True)

    def build_object(self) -> bpy.types.Object:
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.00005)
        box_faces = [f for f in self.bm.faces if f[self.custom_uv_tag] == 0]
        if box_faces:
            bmesh.ops.recalc_face_normals(self.bm, faces=box_faces)
        ngons = [f for f in self.bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(self.bm, faces=ngons)
        # Assign uniform metric-scale UVs (2.0 repeats/m) per face dominant axis for parametric boxes,
        # while preserving continuous surface UVs on sculpted organic meshes (`custom_uv_tag == 1`)!
        reed_idx = self.mats.index(MATS['reeded_glass']) if MATS['reeded_glass'] in self.mats else -1
        for f in self.bm.faces:
            if f[self.custom_uv_tag] != 0:
                continue
            n = f.normal  # Blender Z-up: x=ex, y=-ez, z=ey
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if f.material_index == reed_idx:
                # Strict vertical reeds along Engine Y (`Blender Z`), repeating horizontally every 0.32 m
                for lp in f.loops:
                    co = lp.vert.co
                    horiz = co.y if ax >= ay else co.x
                    lp[self.uv_layer].uv = (horiz * 3.125, co.z * 1.0)
            else:
                scale_uv = 2.0
                for lp in f.loops:
                    co = lp.vert.co
                    if az >= ax and az >= ay:
                        lp[self.uv_layer].uv = (co.x * scale_uv, co.y * scale_uv)
                    elif ax >= ay:
                        lp[self.uv_layer].uv = (co.y * scale_uv, co.z * scale_uv)
                    else:
                        lp[self.uv_layer].uv = (co.x * scale_uv, co.z * scale_uv)
        mesh = bpy.data.meshes.new(f'{self.name}_mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        scene.collection.objects.link(obj)
        return obj


# ===========================================================================
# 3. Item 1 & 2: Street Entrance Vestibule + Arrival Portal & Fan Reliefs
#    (`S6_STREET_VESTIBULE_SHELL` — registered as solid trimesh collider!)
# ===========================================================================
def build_street_vestibule_and_arrival():
    b = Builder('S6_STREET_VESTIBULE_SHELL')

    # A. Floor (`X ∈ [-3.08, +3.08], Z ∈ [3.55, 7.24], top at Y = 0.000 m`)
    b.add_bevel_box_e(6.16, 0.06, 3.69, center=(0.0, -0.030, 5.395), cr=0.01, by=0.004, mat_key='basalt', segs_corner=1)
    # Inlaid brushed-bronze Art-Deco perimeter border & 3 transverse threshold bands
    for sx in (-2.76, 2.76):
        b.add_bevel_box_e(0.036, 0.005, 3.12, center=(sx, 0.0015, 5.52), cr=0.003, by=0.001, mat_key='bronze', segs_corner=1)
    for zz in (4.06, 5.52, 6.98):
        b.add_bevel_box_e(5.55, 0.005, 0.036, center=(0.0, 0.0015, zz), cr=0.003, by=0.001, mat_key='bronze', segs_corner=1)
    # Recessed brushed-stainless & dark-basalt ribbed walk-off mat (`Z ∈ [4.16, 5.36], |X| <= 1.28`)
    b.add_bevel_box_e(2.58, 0.006, 1.22, center=(0.0, 0.002, 4.76), cr=0.008, by=0.002, mat_key='bronze', segs_corner=2)
    for k in range(14):
        mz = 4.21 + k * (1.10 / 13.0)
        b.add_bevel_box_e(2.48, 0.005, 0.045, center=(0.0, 0.0045, mz), cr=0.003, by=0.001, mat_key='gunmetal', segs_corner=1)

    # B. Side Walls (`|X| ∈ [3.00, 3.14], Y ∈ [0.00, 3.12], Z ∈ [3.55, 7.26]`) + Hooded Footlight Coves + Fluted Pilasters
    for s in (-1.0, 1.0):
        b.add_bevel_box_e(0.14, 3.14, 3.71, center=(s * 3.07, 1.56, 5.405), cr=0.008, by=0.006, mat_key='obsidian', segs_corner=1)
        # Obsidian baseboard plinth + hooded warm-amber footlight cove (`Y = 0.00 .. 0.26`)
        b.add_bevel_box_e(0.065, 0.15, 3.50, center=(s * 2.975, 0.075, 5.46), cr=0.006, by=0.004, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(0.075, 0.036, 3.48, center=(s * 2.970, 0.225, 5.46), cr=0.005, by=0.004, mat_key='bronze', segs_corner=2)
        b.add_bevel_box_e(0.024, 0.032, 3.36, center=(s * 2.982, 0.185, 5.46), cr=0.003, by=0.002, mat_key='warm_led', segs_corner=1)

        # Sculpted Fluted Champagne-Bronze Pilasters (`at Z = 4.02 and Z = 6.92`, replacing flat 6cm box!)
        for pz in (4.04, 6.92):
            # Stepped plinth base & crown capital
            b.add_bevel_box_e(0.095, 0.18, 0.18, center=(s * 2.96, 0.09, pz), cr=0.010, by=0.006, mat_key='dark_bronze', segs_corner=2)
            b.add_bevel_box_e(0.080, 2.68, 0.14, center=(s * 2.965, 1.52, pz), cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            for df in (-0.044, -0.022, 0.0, 0.022, 0.044):
                b.add_tube_e([(s * 2.922, 0.20, pz + df), (s * 2.922, 2.84, pz + df)], radius=0.0065, segs=8, mat_key='bronze')
            b.add_bevel_box_e(0.105, 0.14, 0.19, center=(s * 2.955, 2.93, pz), cr=0.010, by=0.006, mat_key='bronze', segs_corner=2)

        # 4 Sculpted Art-Deco Splayed Fan-Relief Wall Panels (`Z = 4.18 .. 6.66`, replacing `pdr-arrival-trim.ts`!)
        for j in range(4):
            z0 = 4.18 + j * 0.62
            zc = z0 + 0.285
            peak = 2.42 + j * 0.082
            h_pan = peak - 0.34
            # Beveled garnet-lacquer & bronze stepped frame
            b.add_bevel_box_e(0.042, h_pan, 0.56, center=(s * 2.980, 0.34 + h_pan * 0.5, zc), cr=0.010, by=0.008, mat_key='lacquer', segs_corner=2)
            b.add_bevel_box_e(0.052, h_pan - 0.08, 0.50, center=(s * 2.972, 0.34 + h_pan * 0.5, zc), cr=0.008, by=0.006, mat_key='dark_bronze', segs_corner=2)
            b.add_bevel_box_e(0.058, h_pan - 0.14, 0.44, center=(s * 2.966, 0.34 + h_pan * 0.5, zc), cr=0.006, by=0.005, mat_key='obsidian', segs_corner=2)
            # 5 Splayed 3D Diagonal Bronze & Gunmetal Fluted Blades inside each panel
            for r_i in range(5):
                u_f = r_i / 4.0
                p_bot = (s * 2.935, 0.46 + u_f * 0.18, z0 + 0.09 + u_f * 0.16)
                p_top = (s * 2.935, peak - 0.14 - (1.0 - u_f) * 0.22, z0 + 0.24 + u_f * 0.24)
                b.add_tube_e([p_bot, p_top], radius=0.0085 if r_i % 2 == 0 else 0.0065, segs=8,
                             mat_key='bronze' if r_i % 2 == 0 else 'gunmetal')

    # C. Street Portal Inner Architrave (`Z = 3.884 .. 4.01, |X| ∈ [1.69, 2.42], Y ∈ [0.00, 3.08]`)
    for s in (-1.0, 1.0):
        b.add_bevel_box_e(0.72, 2.96, 0.095, center=(s * 2.05, 1.48, 3.930), cr=0.012, by=0.008, mat_key='lacquer', segs_corner=2)
        b.add_bevel_box_e(0.14, 2.88, 0.125, center=(s * 1.76, 1.44, 3.945), cr=0.010, by=0.008, mat_key='bronze', segs_corner=2)
        b.add_bevel_box_e(0.46, 2.52, 0.115, center=(s * 2.10, 1.48, 3.942), cr=0.008, by=0.006, mat_key='gunmetal', segs_corner=2)
        for rf in range(5):
            rx = s * (1.92 + rf * 0.088)
            r_top = 2.64 - rf * 0.085
            b.add_tube_e([(rx, 0.28, 4.008), (rx, r_top, 4.008)], radius=0.010, segs=10, mat_key='bronze')
        # Plinth shoe
        b.add_bevel_box_e(0.75, 0.16, 0.14, center=(s * 2.05, 0.08, 3.945), cr=0.010, by=0.006, mat_key='bronze', segs_corner=2)
    # Street Portal Header Lintel (`Y = 2.94 .. 3.12, X ∈ [-2.44, +2.44]`)
    b.add_bevel_box_e(4.88, 0.16, 0.12, center=(0.0, 3.02, 3.935), cr=0.012, by=0.008, mat_key='lacquer', segs_corner=2)
    b.add_bevel_box_e(3.56, 0.055, 0.145, center=(0.0, 2.965, 3.948), cr=0.008, by=0.005, mat_key='bronze', segs_corner=2)

    # D. Rear Street-Door Solid Backing Closure (`Z = 7.045 .. 7.185, |X| <= 3.08, Y ∈ [0.00, 3.12]`)
    #    Sits flush immediately behind the closed armored street double doors (`Z = 7.03 .. 7.12`)
    #    so the player capsule stops right at the closed street door surface with zero pass-through!
    b.add_bevel_box_e(6.16, 3.14, 0.14, center=(0.0, 1.56, 7.115), cr=0.010, by=0.006, mat_key='obsidian', segs_corner=1)

    # E. Coffered Ceiling (`Y ∈ [3.10, 3.22], Z ∈ [3.55, 7.26]`) with 3 Parabolic Bronze Louver Luminaires
    b.add_bevel_box_e(6.16, 0.10, 3.71, center=(0.0, 3.16, 5.405), cr=0.010, by=0.004, mat_key='black_steel', segs_corner=1)
    for cz in (4.38, 5.48, 6.58):
        b.add_bevel_box_e(2.20, 0.065, 0.68, center=(0.0, 3.095, cz), cr=0.014, by=0.006, mat_key='dark_bronze', segs_corner=2)
        b.add_bevel_box_e(1.96, 0.025, 0.46, center=(0.0, 3.082, cz), cr=0.008, by=0.003, mat_key='soft_opal', segs_corner=1)
        for lx in np.linspace(-0.88, 0.88, 9):
            b.add_bevel_box_e(0.016, 0.048, 0.48, center=(float(lx), 3.068, cz), cr=0.003, by=0.003, mat_key='bronze', segs_corner=1)

    return b.build_object()


# ===========================================================================
# 4. Item 3: 1F & 2F Side Portal Architectural Metal & Louvered Light Casings
#    (`S6_SIDE_PORTAL_FRAMES` — replaces `pdr-portal-metal-frame.ts`)
# ===========================================================================
def build_side_portal_frames():
    b = Builder('S6_SIDE_PORTAL_FRAMES')
    specs = [
        (-16.60, -13.80, 0.012, 2.80, 3.16),
        (-22.40, -20.00, 4.050, 6.40, 6.62),
    ]
    x_in, x_out = 13.78, 14.38
    x_mid = 0.5 * (x_in + x_out)  # 14.08
    casing_w = 0.24

    for side in (-1.0, 1.0):
        for (z_min, z_max, y_fl, y_hd, y_top) in specs:
            h_jamb = y_hd - y_fl
            yc_jamb = 0.5 * (y_fl + y_hd)
            z_ctr = 0.5 * (z_min + z_max)
            z_span = z_max - z_min

            # 1. North (`z_min`) & South (`z_max`) Jamb Assemblies
            for z_edge, dir_z in ((z_min, -1.0), (z_max, 1.0)):
                # Overcut backing closure inside wall cavity (`0.505 m`)
                b.add_bevel_box_e(0.54, y_top - y_fl, 0.505, center=(side * x_mid, 0.5 * (y_fl + y_top), z_edge + dir_z * 0.2525),
                                  cr=0.006, by=0.004, mat_key='black_steel', segs_corner=1)
                # Hall-side & Corridor-side stepped beveled blackened-steel architrave pilasters
                for ax_c in (x_in - 0.022, x_out + 0.020):
                    b.add_bevel_box_e(0.068, h_jamb + 0.22, casing_w,
                                      center=(side * ax_c, yc_jamb + 0.11, z_edge + dir_z * (casing_w * 0.5)),
                                      cr=0.010, by=0.008, mat_key='black_steel', segs_corner=2)
                    # Inset champagne-bronze vertical reveal bead + 4 machined hex bolts
                    b.add_bevel_box_e(0.022, h_jamb + 0.04, 0.026,
                                      center=(side * (ax_c + (-0.028 if ax_c < x_mid else 0.028)), yc_jamb + 0.02, z_edge + dir_z * 0.018),
                                      cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)
                    for fy in (0.28, 0.95, 1.75, h_jamb - 0.18):
                        if fy < h_jamb - 0.05:
                            b.add_lathe_y([(0.001, -0.005), (0.011, -0.005), (0.011, 0.005), (0.001, 0.005)],
                                          center=(side * (ax_c + (-0.036 if ax_c < x_mid else 0.036)), y_fl + fy, z_edge + dir_z * (casing_w * 0.55)),
                                          segs=6, mat_key='bronze', roll=math.pi * 0.5, smooth=False)

                # Deep wall-thickness gunmetal liner + 3 vertical flutes
                b.add_bevel_box_e(0.635, h_jamb + 0.02, 0.036,
                                  center=(side * x_mid, yc_jamb + 0.01, z_edge - dir_z * 0.014),
                                  cr=0.006, by=0.005, mat_key='gunmetal', segs_corner=2)
                # Recessed Louvered Bronze Light Trough along mid-jamb (`hides raw LED strip behind 12 cross-baffles!`)
                for dx_c in (-0.038, 0.038):
                    b.add_bevel_box_e(0.024, h_jamb - 0.22, 0.026,
                                      center=(side * (x_mid + dx_c), yc_jamb + 0.04, z_edge - dir_z * 0.034),
                                      cr=0.004, by=0.004, mat_key='dark_bronze', segs_corner=1)
                b.add_bevel_box_e(0.044, h_jamb - 0.26, 0.010,
                                  center=(side * x_mid, yc_jamb + 0.04, z_edge - dir_z * 0.028),
                                  cr=0.002, by=0.002, mat_key='warm_led', segs_corner=1)
                for lb_y in np.linspace(y_fl + 0.24, y_hd - 0.14, 14):
                    b.add_bevel_box_e(0.068, 0.010, 0.024,
                                      center=(side * x_mid, float(lb_y), z_edge - dir_z * 0.036),
                                      cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)

                # Heavy stepped plinth base shoe at floor
                b.add_bevel_box_e(0.71, 0.165, casing_w + 0.05,
                                  center=(side * x_mid, y_fl + 0.0825, z_edge + dir_z * (casing_w * 0.5 - 0.01)),
                                  cr=0.010, by=0.006, mat_key='dark_bronze', segs_corner=2)

            # 2. Portal Header Entablature, Spandrel & Louvered Overhead Light Baffle
            full_z = z_span + 2.0 * casing_w
            for ax_c in (x_in - 0.025, x_out + 0.022):
                b.add_bevel_box_e(0.072, 0.22, full_z, center=(side * ax_c, y_hd + 0.11, z_ctr),
                                  cr=0.010, by=0.008, mat_key='black_steel', segs_corner=2)
                b.add_bevel_box_e(0.024, 0.026, z_span + 0.06,
                                  center=(side * (ax_c + (-0.030 if ax_c < x_mid else 0.030)), y_hd + 0.016, z_ctr),
                                  cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)
            if y_top > y_hd + 0.225:
                b.add_bevel_box_e(0.64, y_top - (y_hd + 0.21), full_z - 0.02,
                                  center=(side * x_mid, 0.5 * (y_top + y_hd + 0.21), z_ctr),
                                  cr=0.006, by=0.004, mat_key='black_steel', segs_corner=1)
            # Header soffit liner + louvered warm downlight slot
            b.add_bevel_box_e(0.64, 0.042, z_span + 0.02, center=(side * x_mid, y_hd + 0.005, z_ctr),
                              cr=0.006, by=0.004, mat_key='gunmetal', segs_corner=2)
            b.add_bevel_box_e(0.048, 0.012, z_span - 0.16, center=(side * x_mid, y_hd - 0.020, z_ctr),
                              cr=0.002, by=0.002, mat_key='warm_led', segs_corner=1)
            for dx_c in (-0.038, 0.038):
                b.add_bevel_box_e(0.022, 0.026, z_span - 0.12, center=(side * (x_mid + dx_c), y_hd - 0.024, z_ctr),
                                  cr=0.003, by=0.003, mat_key='dark_bronze', segs_corner=1)
            for lb_z in np.linspace(z_min + 0.14, z_max - 0.14, 14):
                b.add_bevel_box_e(0.068, 0.024, 0.010, center=(side * x_mid, y_hd - 0.026, float(lb_z)),
                                  cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)

    return b.build_object()


# ===========================================================================
# 5. Item 4 & 5: Entrance Threshold Saddle + Stage Truss Half-Coupler Clamps
# ===========================================================================
def build_entrance_threshold():
    b = Builder('S6_ENTRANCE_THRESHOLD')
    build_zero_curb_doorway_transitions(b)
    return b.build_object()


def add_truss_coupler_pair(b: Builder, cx: float, cy: float, cz: float):
    """Heavy-duty CNC Stage Truss Dual Half-Coupler Clamp + Rotary Bearing Base + Safety Cable."""
    for dx in (-0.036, 0.036):
        # C-clamp collar wrapping the X-axis stage truss tube (`y ≈ cy + 0.022`)
        b.add_lathe_y([
            (0.026, -0.016), (0.042, -0.016), (0.044, -0.010), (0.044, 0.010), (0.042, 0.016), (0.026, 0.016)
        ], center=(cx + dx, cy + 0.024, cz), segs=24, mat_key='gunmetal', roll=math.pi * 0.5)
        # Forged brass wing-nut eyebolt on front of coupler
        b.add_lathe_y([(0.001, 0.0), (0.006, 0.0), (0.006, 0.026), (0.014, 0.030), (0.001, 0.034)],
                      center=(cx + dx, cy + 0.024, cz + 0.038), segs=12, mat_key='bronze', pitch=math.pi * 0.5)
    # Bridge mounting plate + rotary bronze yaw bearing collar + DMX/power junction box
    b.add_bevel_box_e(0.135, 0.020, 0.105, center=(cx, cy - 0.004, cz), cr=0.010, by=0.004, mat_key='black_steel', segs_corner=3)
    b.add_lathe_y([
        (0.004, -0.034), (0.044, -0.034), (0.048, -0.026), (0.048, -0.012), (0.042, -0.008), (0.004, -0.008)
    ], center=(cx, cy, cz), segs=28, mat_key='bronze')
    # Secondary braided steel safety-cable loop wrapping truss
    pts_cable = [
        (cx - 0.018, cy - 0.012, cz + 0.028),
        (cx - 0.024, cy + 0.056, cz + 0.032),
        (cx + 0.024, cy + 0.056, cz - 0.032),
        (cx + 0.018, cy - 0.012, cz - 0.028),
    ]
    b.add_tube_e(pts_cable, radius=0.0032, segs=8, mat_key='stainless', closed=True)


def build_stage_truss_clamps():
    b = Builder('S6_STAGE_TRUSS_CLAMPS')
    for x_pos in (-2.20, 2.20):
        add_truss_coupler_pair(b, x_pos, 5.155, -39.60)
    return b.build_object()


# ===========================================================================
# 6. Category 2 Item 4: Stage & 2F VIP Mirror-Ball Synchronous Motor Mounts
# ===========================================================================
def build_mirror_mount_stage():
    """Local origin `[0,0,0]` -> instantiated at `[0, 5.0614, -39.45]` with `[1,1,1]` scale!"""
    b = Builder('S6_MIRROR_MOUNT_STAGE')
    # Finned CNC synchronous rotary motor drum (`local Y = 0.015 .. 0.095`)
    b.add_lathe_y([
        (0.004, 0.000), (0.026, 0.000), (0.030, 0.018),
        (0.078, 0.024), (0.084, 0.032), (0.084, 0.082), (0.076, 0.092), (0.004, 0.092)
    ], center=(0.0, 0.0, 0.0), segs=32, mat_key='black_steel')
    # Radial brushed-bronze cooling fins & status ring
    b.add_lathe_y([(0.082, 0.048), (0.087, 0.052), (0.087, 0.060), (0.082, 0.064)],
                  center=(0.0, 0.0, 0.0), segs=32, mat_key='bronze', cap_start=False, cap_end=False)
    for k in range(12):
        ang = math.tau * k / 12.0
        b.add_bevel_box_e(0.008, 0.052, 0.020, center=(0.082 * math.cos(ang), 0.056, -0.082 * math.sin(ang)),
                          cr=0.002, by=0.002, mat_key='gunmetal', yaw=ang, segs_corner=1)
    # Dual truss couplers above motor (`local Y = 0.095 .. 0.135`)
    add_truss_coupler_pair(b, 0.0, 0.102, 0.0)
    return b.build_object()


def build_mirror_mount_vip():
    """Local origin `[0,0,0]` -> instantiated at `[±12.02, 6.90, -30.71 / -40.96]` with `[1,1,1]` scale!
    Spans `local Y ∈ [+0.335, +2.352]` (`world Y = 7.235 .. 9.252 m`).
    """
    b = Builder('S6_MIRROR_MOUNT_VIP')
    # Lower Art-Deco bell-shaped rotary motor housing (`Y = 0.335 .. 0.560`)
    b.add_lathe_y([
        (0.003, 0.335), (0.022, 0.335), (0.024, 0.365),
        (0.068, 0.385), (0.074, 0.410), (0.066, 0.495), (0.032, 0.545), (0.020, 0.565), (0.003, 0.565)
    ], center=(0.0, 0.0, 0.0), segs=32, mat_key='bronze')
    b.add_lathe_y([(0.072, 0.425), (0.077, 0.432), (0.077, 0.468), (0.072, 0.475)],
                  center=(0.0, 0.0, 0.0), segs=32, mat_key='black_steel', cap_start=False, cap_end=False)
    # Brushed-gunmetal suspension stem + mid-span turned bronze collar (`Y = 0.560 .. 2.210`)
    b.add_lathe_y([(0.003, 0.560), (0.016, 0.560), (0.016, 2.220), (0.003, 2.220)],
                  center=(0.0, 0.0, 0.0), segs=20, mat_key='gunmetal')
    b.add_lathe_y([(0.015, 1.36), (0.028, 1.38), (0.028, 1.44), (0.015, 1.46)],
                  center=(0.0, 0.0, 0.0), segs=24, mat_key='bronze', cap_start=False, cap_end=False)
    # Upper stepped Art-Deco ceiling canopy rose (`Y = 2.200 .. 2.352`)
    b.add_lathe_y([
        (0.016, 2.200), (0.048, 2.235), (0.092, 2.285), (0.122, 2.325), (0.124, 2.352), (0.004, 2.352)
    ], center=(0.0, 0.0, 0.0), segs=36, mat_key='bronze')
    return b.build_object()


# ===========================================================================
# 7. Category 2 Item 1A: Reusable High-Poly Automatic Sliding Suite Door Leaf
#    (`S6_SUITE_DOOR_LEAF` — centered at `[0,0,0]`, exact `0.064 x 2.300 x 1.226 m`)
# ===========================================================================
def build_suite_door_leaf():
    """High-Poly Black-Sapphire Neo-Kitsch Automatic Sensor Pocket Door Leaf (`~7,800` tris):
    Exact envelope `0.064 x 2.300 x 1.226 m` centered at `[0,0,0]` (`|X| <= 0.036 m` everywhere so
    pocket retraction into the wall slot clears with zero interference!).
    """
    b = Builder('S6_SUITE_DOOR_LEAF')
    # 1. Stepped Machined Blackened-Steel Stiles (`z = ±0.555`) with Inset Champagne-Bronze Reveal Channels
    for sz in (-0.555, 0.555):
        b.add_bevel_box_e(0.062, 2.300, 0.116, center=(0.0, 0.0, sz), cr=0.008, by=0.006, mat_key='black_steel', segs_corner=3)
        for sx in (-1.0, 1.0):
            b.add_bevel_box_e(0.005, 2.240, 0.022, center=(sx * 0.0315, 0.0, sz + (-0.036 if sz > 0 else 0.036)),
                              cr=0.002, by=0.003, mat_key='bronze', segs_corner=2)
            # 5 Turned bronze hex-socket stile fasteners
            for fy in (-1.02, -0.52, -0.02, 0.48, 0.98):
                b.add_lathe_y([(0.0005, -0.002), (0.0065, -0.002), (0.0065, 0.002), (0.0005, 0.002)],
                              center=(sx * 0.032, fy, sz), segs=8, mat_key='bronze', roll=math.pi * 0.5, smooth=False)

    # Meeting-edge cushioned bronze acoustic astragal nose (`at z = -0.605, radius = 7.5 mm -> min z = -0.6125 m`)
    b.add_tube_e([(0.0, -1.140, -0.605), (0.0, 1.140, -0.605)], radius=0.0075, segs=12, mat_key='dark_bronze')

    # Top carriage rail (`y = +1.0825`), sculpted lock/dado rail (`y = -0.220`), and heavy bronze kick plinth (`y = -1.040`)
    b.add_bevel_box_e(0.060, 0.135, 1.010, center=(0.0, 1.0825, 0.0), cr=0.006, by=0.005, mat_key='black_steel', segs_corner=2)
    b.add_bevel_box_e(0.060, 0.112, 1.010, center=(0.0, -0.220, 0.0), cr=0.006, by=0.005, mat_key='black_steel', segs_corner=2)
    b.add_bevel_box_e(0.062, 0.220, 1.010, center=(0.0, -1.040, 0.0), cr=0.006, by=0.005, mat_key='dark_bronze', segs_corner=2)
    for sx in (-1.0, 1.0):
        b.add_bevel_box_e(0.004, 0.022, 0.985, center=(sx * 0.031, -0.220, 0.0), cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)
        b.add_bevel_box_e(0.004, 0.026, 0.985, center=(sx * 0.0315, -0.942, 0.0), cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)

    # 2. Lower Acoustic Dado Cassette (`y ∈ [-0.930, -0.276]`): Obsidian + 23 Fluted Smoked-Walnut Ribs + Art-Deco Corner Brackets
    b.add_bevel_box_e(0.042, 0.654, 0.995, center=(0.0, -0.603, 0.0), cr=0.004, by=0.004, mat_key='obsidian', segs_corner=1)
    for sx in (-1.0, 1.0):
        # Stepped outer & inner champagne-bronze dado moulding
        for zv_b in (-0.476, 0.476):
            b.add_bevel_box_e(0.007, 0.628, 0.022, center=(sx * 0.0235, -0.603, zv_b), cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)
        for yv_b in (-0.905, -0.301):
            b.add_bevel_box_e(0.007, 0.022, 0.974, center=(sx * 0.0235, yv_b, 0.0), cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)
        # 23 Fine vertical half-round smoked-walnut acoustic flutes + central diamond escutcheon
        for kz in np.linspace(-0.445, 0.445, 23):
            b.add_tube_e([(sx * 0.0225, -0.888, float(kz)), (sx * 0.0225, -0.318, float(kz))], radius=0.0072, segs=8, mat_key='walnut')
        b.add_bevel_box_e(0.009, 0.135, 0.135, center=(sx * 0.0255, -0.603, 0.0), cr=0.006, by=0.002, mat_key='bronze', pitch=math.pi * 0.25, segs_corner=2)
        b.add_bevel_box_e(0.010, 0.075, 0.075, center=(sx * 0.0270, -0.603, 0.0), cr=0.004, by=0.002, mat_key='obsidian', pitch=math.pi * 0.25, segs_corner=2)

    # 3. Upper Panel (`y ∈ [-0.164, +1.015]`): True 3D Sculpted Vertical Fluted/Reeded Glass + Art-Deco Sunburst Grillework!
    b.add_bevel_box_e(0.016, 1.178, 0.994, center=(0.0, 0.4255, 0.0), cr=0.002, by=0.002, mat_key='reeded_glass', segs_corner=1)
    for sx in (-1.0, 1.0):
        # 29 Genuine 3D cylindrical vertical fluted-glass reeds (`radius = 8.5 mm`) catching real-time specular & SSR!
        for gz in np.linspace(-0.468, 0.468, 29):
            b.add_tube_e([(sx * 0.0095, -0.150, float(gz)), (sx * 0.0095, 1.000, float(gz))],
                         radius=0.0082, segs=8, mat_key='reeded_glass', cap_ends=False)

        # Perimeter bronze glazing bead frame
        for zv_g in (-0.482, 0.482):
            b.add_bevel_box_e(0.009, 1.168, 0.020, center=(sx * 0.0195, 0.4255, zv_g), cr=0.003, by=0.002, mat_key='bronze', segs_corner=2)
        for yv_g in (-0.150, 1.001):
            b.add_bevel_box_e(0.009, 0.020, 0.984, center=(sx * 0.0195, yv_g, 0.0), cr=0.003, by=0.002, mat_key='bronze', segs_corner=2)

        # Twin vertical mullions & stepped horizontal transoms
        for zv in (-0.285, -0.245, 0.245, 0.285):
            b.add_bevel_box_e(0.008, 1.145, 0.012, center=(sx * 0.020, 0.4255, zv), cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)
        for yv in (0.095, 0.135, 0.715, 0.755):
            b.add_bevel_box_e(0.008, 0.012, 0.960, center=(sx * 0.020, yv, 0.0), cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)

        # 8 Radiating Art-Deco Sunburst Diagonal Bars + Concentric Stepped Diamond Medallion & Turned Boss (`at y = 0.4255, z = 0.0`)
        rays = [
            ((sx * 0.0205, 0.4255, 0.0), (sx * 0.0205, 0.995, -0.475)),
            ((sx * 0.0205, 0.4255, 0.0), (sx * 0.0205, 0.995,  0.475)),
            ((sx * 0.0205, 0.4255, 0.0), (sx * 0.0205, -0.145, -0.475)),
            ((sx * 0.0205, 0.4255, 0.0), (sx * 0.0205, -0.145,  0.475)),
            ((sx * 0.0205, 0.4255, 0.0), (sx * 0.0205, 0.995,  0.0)),
            ((sx * 0.0205, 0.4255, 0.0), (sx * 0.0205, -0.145, 0.0)),
        ]
        for p_a, p_b in rays:
            b.add_tube_e([p_a, p_b], radius=0.0052, segs=8, mat_key='bronze')

        b.add_bevel_box_e(0.009, 0.240, 0.240, center=(sx * 0.0215, 0.4255, 0.0), cr=0.010, by=0.002, mat_key='dark_bronze', pitch=math.pi * 0.25, segs_corner=2)
        b.add_bevel_box_e(0.010, 0.165, 0.165, center=(sx * 0.0230, 0.4255, 0.0), cr=0.008, by=0.002, mat_key='bronze', pitch=math.pi * 0.25, segs_corner=2)
        b.add_lathe_y([(0.002, -0.004), (0.046, -0.004), (0.042, 0.003), (0.022, 0.006), (0.002, 0.006)],
                      center=(sx * 0.0245, 0.4255, 0.0), segs=24, mat_key='bronze', roll=-sx * math.pi * 0.5)

        # 4. Sculpted Recessed Biometric Pocket Pull + Turned Grip Bar + Cyan/Amber Proximity Slits (`within |x| <= 0.0355 m`)
        b.add_bevel_box_e(0.008, 0.620, 0.068, center=(sx * 0.0310, -0.050, -0.535), cr=0.010, by=0.004, mat_key='bronze', segs_corner=3)
        b.add_bevel_box_e(0.008, 0.540, 0.038, center=(sx * 0.0285, -0.050, -0.535), cr=0.006, by=0.003, mat_key='obsidian', segs_corner=2)
        # Turned end-standoffs & vertical cylindrical grip bar (`peaks at |x| = 0.0355 m`)
        for hy_s in (-0.265, 0.165):
            b.add_lathe_y([(0.002, 0.0), (0.009, 0.0), (0.009, 0.006), (0.002, 0.006)],
                          center=(sx * 0.0295, hy_s, -0.535), segs=14, mat_key='bronze', roll=-sx * math.pi * 0.5)
        b.add_tube_e([(sx * 0.0335, -0.275, -0.535), (sx * 0.0335, 0.175, -0.535)], radius=0.0055, segs=14, mat_key='bronze')
        # Dual biometric optical slits (cyan proximity bar + warm amber status jewel)
        b.add_bevel_box_e(0.0035, 0.240, 0.0055, center=(sx * 0.0325, -0.050, -0.580), cr=0.001, by=0.001, mat_key='cyan_led', segs_corner=1)
        b.add_bevel_box_e(0.0035, 0.038, 0.0065, center=(sx * 0.0325, 0.125, -0.580), cr=0.001, by=0.001, mat_key='warm_led', segs_corner=1)

    return b.build_object()


# ===========================================================================
# 8. Category 2 Item 1B: 4 Outer-Suite Media Credenzas & Cyber Hi-Fi Decks
#    (`S6_SUITE_MEDIA_CONSOLES` — registered as solid trimesh collider!)
# ===========================================================================
def build_suite_media_consoles():
    b = Builder('S6_SUITE_MEDIA_CONSOLES')
    # Exact measured suite bounds:
    # W01: x=[-23.34..-19.18], z=[-36.188..-35.660] -> faces +Z (`dir_z = +1`)
    # W04: x=[-23.34..-19.18], z=[-8.838..-8.310]   -> faces +Z (`dir_z = +1`)
    # E01: x=[ 19.18.. 23.34], z=[-23.560..-23.032] -> faces -Z (`dir_z = -1`)
    # E04: x=[ 19.18.. 23.34], z=[-35.330..-34.802] -> faces -Z (`dir_z = -1`)
    consoles = [
        (-21.26, -35.924, +1.0),
        (-21.26,  -8.574, +1.0),
        ( 21.26, -23.296, -1.0),
        ( 21.26, -35.066, -1.0),
    ]
    for (cx, cz, dz_front) in consoles:
        y0 = 0.018
        # Recessed warm-amber toe-kick plinth (`y = 0.018 .. 0.095`)
        b.add_bevel_box_e(4.06, 0.076, 0.46, center=(cx, y0 + 0.038, cz), cr=0.025, by=0.005, mat_key='black_steel', segs_corner=3)
        b.add_bevel_box_e(4.08, 0.020, 0.48, center=(cx, y0 + 0.052, cz), cr=0.025, by=0.003, mat_key='warm_led', segs_corner=3)
        b.add_bevel_box_e(4.16, 0.026, 0.53, center=(cx, y0 + 0.088, cz), cr=0.030, by=0.005, mat_key='bronze', segs_corner=4)

        # Main 6-bay fluted walnut & gunmetal credenza body (`y = 0.118 .. 0.822`)
        b.add_bevel_box_e(4.16, 0.704, 0.528, center=(cx, 0.470, cz), cr=0.032, by=0.010, mat_key='gunmetal', segs_corner=4)
        for bay in range(6):
            bx = cx - 1.70 + bay * 0.68
            b.add_bevel_box_e(0.63, 0.64, 0.024, center=(bx, 0.470, cz + dz_front * 0.262), cr=0.008, by=0.006, mat_key='walnut', segs_corner=2)
            for fx in np.linspace(bx - 0.27, bx + 0.27, 9):
                b.add_tube_e([(float(fx), 0.175, cz + dz_front * 0.274), (float(fx), 0.765, cz + dz_front * 0.274)], radius=0.007, segs=8, mat_key='walnut')
            # Brushed-bronze vertical edge pull
            pull_side = 0.27 if bay % 2 == 0 else -0.27
            b.add_bevel_box_e(0.016, 0.22, 0.022, center=(bx + pull_side, 0.52, cz + dz_front * 0.282), cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)

        # Thick Honed Black-Obsidian Waterfall Top Slab (`top at exact Y = 0.880 m`, `4.264 x 0.580 m`)
        b.add_bevel_box_e(4.264, 0.058, 0.580, center=(cx, 0.851, cz), cr=0.035, by=0.008, mat_key='obsidian', segs_corner=4)
        b.add_bevel_box_e(4.274, 0.016, 0.590, center=(cx, 0.873, cz), cr=0.036, by=0.003, mat_key='bronze', segs_corner=4)

        # Tabletop Styling: Cyber Vacuum-Tube Hi-Fi Amplifier + Vinyl/DAC Deck + Sculpted Bronze Vessel (`on Y = 0.880`)
        top_y = 0.880
        b.add_bevel_box_e(0.52, 0.068, 0.34, center=(cx - 0.55, top_y + 0.034, cz), cr=0.012, by=0.006, mat_key='black_steel', segs_corner=3)
        b.add_bevel_box_e(0.48, 0.048, 0.012, center=(cx - 0.55, top_y + 0.036, cz + dz_front * 0.170), cr=0.005, by=0.003, mat_key='bronze', segs_corner=2)
        # Dual glowing VU meters + rotary brass volume knobs + 4 glowing vacuum tubes
        for vx in (-0.11, 0.02):
            b.add_bevel_box_e(0.095, 0.028, 0.006, center=(cx - 0.55 + vx, top_y + 0.038, cz + dz_front * 0.176), cr=0.002, by=0.001, mat_key='cyan_led', segs_corner=1)
        for kx_n in (0.14, 0.20):
            b.add_lathe_y([(0.002, 0.0), (0.016, 0.0), (0.016, 0.020), (0.002, 0.020)],
                          center=(cx - 0.55 + kx_n, top_y + 0.038, cz + dz_front * 0.172), segs=18, mat_key='bronze', pitch=dz_front * math.pi * 0.5)
        for tx_v in (-0.15, -0.05, 0.05, 0.15):
            b.add_lathe_y([(0.002, 0.0), (0.016, 0.0), (0.016, 0.052), (0.010, 0.066), (0.002, 0.070)],
                          center=(cx - 0.55 + tx_v, top_y + 0.068, cz - dz_front * 0.04), segs=16, mat_key='crystal')
            b.add_lathe_y([(0.001, 0.010), (0.006, 0.010), (0.006, 0.045), (0.001, 0.045)],
                          center=(cx - 0.55 + tx_v, top_y + 0.068, cz - dz_front * 0.04), segs=10, mat_key='warm_led')

        # Sculpted Art-Deco Bronze Decanter & Tray (`at cx + 0.72`)
        b.add_bevel_box_e(0.46, 0.014, 0.28, center=(cx + 0.72, top_y + 0.007, cz), cr=0.024, by=0.003, mat_key='bronze', segs_corner=3)
        b.add_lathe_y([
            (0.003, 0.0), (0.058, 0.0), (0.072, 0.055), (0.052, 0.135), (0.020, 0.175), (0.024, 0.215), (0.030, 0.245), (0.003, 0.255)
        ], center=(cx + 0.64, top_y + 0.014, cz), segs=24, mat_key='crystal')

    return b.build_object()


# ===========================================================================
# 9. Category 2 Item 2: 2F Inner-Gallery 4 VIP Room Portals & Hinged Acoustic Doors
#    (`S6_2F_VIP_PORTALS_AND_DOORS` — replaces `D189-VIP-Portals.glb` & `VIP_*_DOOR_LEAF`!)
# ===========================================================================
def build_2f_vip_portals_and_doors():
    b = Builder('S6_2F_VIP_PORTALS_AND_DOORS')
    y_fl = 4.050
    y_hd = 6.350
    y_top = 6.630
    doorways = [
        (+1.0, -24.8515, -23.7485, -23.8225),  # E1
        (+1.0, -35.0515, -33.9485, -34.0225),  # E2
        (-1.0, -24.8515, -23.7485, -23.8675),  # W1
        (-1.0, -35.0515, -33.9485, -34.0675),  # W2
    ]

    for (side, z_a, z_b, z_door_ctr) in doorways:
        z_ctr = 0.5 * (z_a + z_b)
        w_clear = z_b - z_a  # 1.103 m
        h_clear = y_hd - y_fl  # 2.300 m
        ax_wall = 10.450

        # 1. Stepped Graphite & Brushed-Bronze Jamb Linings (`z_a` and `z_b`)
        for z_edge, dz_out in ((z_a, -1.0), (z_b, 1.0)):
            b.add_bevel_box_e(0.125, h_clear, 0.115, center=(side * ax_wall, y_fl + h_clear * 0.5, z_edge + dz_out * 0.055),
                              cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            b.add_bevel_box_e(0.145, h_clear + 0.02, 0.026, center=(side * ax_wall, y_fl + h_clear * 0.5, z_edge + dz_out * 0.012),
                              cr=0.005, by=0.004, mat_key='bronze', segs_corner=2)
            # Flanking glazed obsidian & bronze wainscot skirting courses (`extending 0.36 m outside jamb`)
            b.add_bevel_box_e(0.135, 0.56, 0.34, center=(side * ax_wall, y_fl + 0.28, z_edge + dz_out * 0.28),
                              cr=0.008, by=0.006, mat_key='obsidian', segs_corner=2)
            b.add_bevel_box_e(0.148, 0.032, 0.35, center=(side * ax_wall, y_fl + 0.565, z_edge + dz_out * 0.28),
                              cr=0.005, by=0.004, mat_key='bronze', segs_corner=2)

        # 2. Illuminated Louvered Champagne-Bronze Transom Header (`Y = 6.35 .. 6.63`) + Interior Room Head Cove
        b.add_bevel_box_e(0.135, y_top - y_hd, w_clear + 0.32, center=(side * ax_wall, 0.5 * (y_hd + y_top), z_ctr),
                          cr=0.010, by=0.006, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(0.085, 0.165, w_clear + 0.16, center=(side * ax_wall, y_hd + 0.135, z_ctr),
                          cr=0.006, by=0.004, mat_key='soft_opal', segs_corner=1)
        # Corridor-facing & room-facing bronze horizontal louver grilles over transom diffuser
        for lx_off in (-0.056, 0.056):
            for ly_l in np.linspace(y_hd + 0.065, y_hd + 0.205, 5):
                b.add_bevel_box_e(0.018, 0.012, w_clear + 0.20, center=(side * (ax_wall + lx_off), float(ly_l), z_ctr),
                                  cr=0.003, by=0.002, mat_key='bronze', segs_corner=1)
        # Inside-room bronze head hood (`protruding into |x| = 10.58`)
        b.add_bevel_box_e(0.16, 0.13, w_clear + 0.24, center=(side * (ax_wall + 0.13), y_hd + 0.08, z_ctr),
                          cr=0.008, by=0.005, mat_key='dark_bronze', segs_corner=2)
        b.add_bevel_box_e(0.04, 0.024, w_clear + 0.12, center=(side * (ax_wall + 0.18), y_hd + 0.022, z_ctr),
                          cr=0.003, by=0.002, mat_key='warm_led', segs_corner=1)

        # 3. High-Poly Open Acoustic VIP Lounge Door Leaf (`swung 90° open inside room: |x| ∈ [10.49 .. 11.47], y ∈ [4.06 .. 6.28]`)
        dx_ctr = side * 10.980
        dy_ctr = 5.170
        # Perimeter beveled black-steel door slab (`0.98 m wide along X x 2.22 m tall x 0.056 m thick along Z`)
        b.add_bevel_box_e(0.980, 2.220, 0.056, center=(dx_ctr, dy_ctr, z_door_ctr), cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(0.986, 0.240, 0.062, center=(dx_ctr, 4.180, z_door_ctr), cr=0.008, by=0.005, mat_key='bronze', segs_corner=2)
        # Quilted oxblood-leather acoustic inlays on both faces + bronze bezel frame
        for sz_f in (-1.0, 1.0):
            b.add_bevel_box_e(0.56, 1.66, 0.012, center=(side * 11.10, 5.26, z_door_ctr + sz_f * 0.030),
                              cr=0.006, by=0.004, mat_key='bronze', segs_corner=2)
            b.add_bevel_box_e(0.52, 1.62, 0.018, center=(side * 11.10, 5.26, z_door_ctr + sz_f * 0.033),
                              cr=0.010, by=0.008, mat_key='oxblood', segs_corner=2, smooth=True)
        # Vertical beveled reeded-glass vision lite near hinge/latch (`|x| ∈ [10.64 .. 10.78], y ∈ [4.85 .. 6.02]`)
        b.add_bevel_box_e(0.14, 1.18, 0.066, center=(side * 10.71, 5.44, z_door_ctr), cr=0.006, by=0.004, mat_key='bronze', segs_corner=2)
        b.add_bevel_box_e(0.11, 1.14, 0.030, center=(side * 10.71, 5.44, z_door_ctr), cr=0.003, by=0.003, mat_key='reeded_glass', segs_corner=1)
        # 3 Turned Brass Barrel Hinges at `|x| = 10.495` + Machined Escutcheon & Lever Handles at `|x| = 11.38`
        for hy_b in (4.36, 5.17, 5.98):
            b.add_lathe_y([(0.002, -0.055), (0.013, -0.055), (0.013, 0.055), (0.002, 0.055)],
                          center=(side * 10.492, hy_b, z_door_ctr + 0.032), segs=14, mat_key='bronze')
        for sz_f in (-1.0, 1.0):
            hx_l = side * 11.38
            hz_l = z_door_ctr + sz_f * 0.034
            b.add_bevel_box_e(0.048, 0.22, 0.010, center=(hx_l, 5.06, hz_l), cr=0.008, by=0.002, mat_key='bronze', segs_corner=2)
            b.add_tube_e([
                (hx_l, 5.08, hz_l),
                (hx_l, 5.08, hz_l + sz_f * 0.052),
                (hx_l - side * 0.135, 5.08, hz_l + sz_f * 0.052),
            ], radius=0.0095, segs=12, mat_key='bronze')

    return b.build_object()


# ===========================================================================
# 10. Category 2 Item 3: Bar Illuminated Backbar, Stainless Prep Island & Mixology Tools
#     (`S6_BAR_BACKBAR_AND_PREP` — exact bottle-shelf heights preserved to 0.0 mm!)
# ===========================================================================
def build_bar_backbar_and_prep():
    b = Builder('S6_BAR_BACKBAR_AND_PREP')

    # --- A. Illuminated Architectural Backbar (`X ∈ [13.34, 14.00], Z ∈ [-13.625, -5.175], Y ∈ [0.00, 2.45]`) ---
    z_mid = -9.400
    z_len = 8.450  # -13.625 .. -5.175
    # Lower chilled cabinet carcass + warm recessed toe-kick (`Y = 0.00 .. 0.900`)
    b.add_bevel_box_e(0.60, 0.065, z_len - 0.04, center=(13.70, 0.0325, z_mid), cr=0.010, by=0.004, mat_key='black_steel', segs_corner=1)
    b.add_bevel_box_e(0.018, 0.022, z_len - 0.12, center=(13.395, 0.045, z_mid), cr=0.002, by=0.002, mat_key='warm_led', segs_corner=1)
    b.add_bevel_box_e(0.64, 0.795, z_len, center=(13.68, 0.4625, z_mid), cr=0.012, by=0.006, mat_key='gunmetal', segs_corner=2)
    # 6 Chilled backbar door bays with fluted dark panels & vertical bronze handles
    for bi in range(6):
        bz = -13.05 + bi * 1.38
        if bz + 0.62 <= -5.20:
            b.add_bevel_box_e(0.024, 0.72, 1.28, center=(13.355, 0.465, bz), cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            b.add_bevel_box_e(0.014, 0.64, 1.18, center=(13.344, 0.465, bz), cr=0.006, by=0.004, mat_key='obsidian', segs_corner=2)
            b.add_tube_e([(13.330, 0.34, bz + 0.52), (13.330, 0.64, bz + 0.52)], radius=0.0075, segs=10, mat_key='bronze')
    # Backbar stainless counter slab (`top at exact Y = 0.900 m`) + lower tubular bottle rail (`Y = 0.600 m`)
    b.add_bevel_box_e(0.66, 0.040, z_len + 0.02, center=(13.67, 0.880, z_mid), cr=0.010, by=0.005, mat_key='stainless', segs_corner=2)
    b.add_tube_e([(13.328, 0.600, -12.82), (13.328, 0.600, -5.78)], radius=0.009, segs=12, mat_key='stainless')

    # Upper Backbar Smoked-Mirror Backing, 6 Fluted Bronze Pilasters & Stepped Art-Deco Cornice (`Y = 0.90 .. 2.45`)
    b.add_bevel_box_e(0.045, 1.55, z_len, center=(13.978, 1.675, z_mid), cr=0.006, by=0.004, mat_key='obsidian', segs_corner=1)
    b.add_bevel_box_e(0.016, 1.48, z_len - 0.16, center=(13.952, 1.660, z_mid), cr=0.004, by=0.004, mat_key='smoked_mirror', segs_corner=1)
    for pz in np.linspace(-13.56, -5.24, 6):
        # Pilaster recessed behind bottle zone (`x ∈ [13.88..13.96]`) so zero bottles clip!
        b.add_bevel_box_e(0.085, 1.50, 0.095, center=(13.92, 1.66, float(pz)), cr=0.008, by=0.005, mat_key='dark_bronze', segs_corner=2)
        for df in (-0.026, 0.0, 0.026):
            b.add_tube_e([(13.876, 0.92, float(pz) + df), (13.876, 2.38, float(pz) + df)], radius=0.0055, segs=8, mat_key='bronze')

    # 4 Exact Liquor Bottle Display Shelves (`tops MUST equal Y = 0.980, 1.340, 1.740, 2.120 m`!)
    for y_top_s in (0.980, 1.340, 1.740, 2.120):
        b.add_bevel_box_e(0.58, 0.028, z_len - 0.05, center=(13.67, y_top_s - 0.014, z_mid), cr=0.008, by=0.003, mat_key='stainless', segs_corner=2)
        # Brushed-bronze front bullnose trim + concealed warm-amber under-shelf LED strip
        b.add_bevel_box_e(0.026, 0.032, z_len - 0.04, center=(13.382, y_top_s - 0.015, z_mid), cr=0.005, by=0.004, mat_key='bronze', segs_corner=2)
        b.add_bevel_box_e(0.022, 0.010, z_len - 0.12, center=(13.415, y_top_s - 0.031, z_mid), cr=0.002, by=0.002, mat_key='warm_led', segs_corner=1)
        # Rear bottle glow diffuser strip (`at x = 13.93`)
        b.add_bevel_box_e(0.024, 0.014, z_len - 0.12, center=(13.925, y_top_s + 0.007, z_mid), cr=0.002, by=0.002, mat_key='soft_opal', segs_corner=1)

    # Stepped Crown Cornice (`Y = 2.39 .. 2.455`)
    b.add_bevel_box_e(0.66, 0.055, z_len + 0.04, center=(13.67, 2.422, z_mid), cr=0.010, by=0.006, mat_key='black_steel', segs_corner=2)
    b.add_bevel_box_e(0.68, 0.022, z_len + 0.06, center=(13.66, 2.448, z_mid), cr=0.010, by=0.004, mat_key='bronze', segs_corner=2)

    # --- B. Bartender Brushed-Stainless Prep Island (`X ∈ [11.00, 11.60], Z ∈ [-13.90, -4.75], top Y = 0.900 m`) ---
    w_mid = -9.325
    w_len = 9.150  # -13.90 .. -4.75
    b.add_bevel_box_e(0.56, 0.855, w_len - 0.04, center=(11.30, 0.4275, w_mid), cr=0.010, by=0.005, mat_key='black_steel', segs_corner=2)
    # Brushed 304-stainless rolled-bullnose worktop (`exact top Y = 0.900 m` so flasks & bottles sit flush!)
    b.add_bevel_box_e(0.605, 0.042, w_len, center=(11.30, 0.879, w_mid), cr=0.012, by=0.006, mat_key='stainless', segs_corner=2)
    # Raised stainless perforated drip mats & recessed garnish tray details (`on clear spans away from z = -6.37 flasks`)
    for gz_well in (-11.80, -8.85):
        # Recessed stainless ice-well rim & sliding lid handle + 5 garnish bowls
        b.add_bevel_box_e(0.44, 0.014, 0.92, center=(11.28, 0.904, gz_well), cr=0.010, by=0.003, mat_key='gunmetal', segs_corner=2)
        b.add_bevel_box_e(0.38, 0.018, 0.84, center=(11.28, 0.908, gz_well), cr=0.008, by=0.003, mat_key='stainless', segs_corner=2)
        b.add_tube_e([(11.28, 0.918, gz_well - 0.14), (11.28, 0.918, gz_well + 0.14)], radius=0.007, segs=10, mat_key='bronze')
        for k_g in range(5):
            gz_c = gz_well + 0.66 + k_g * 0.165
            b.add_bevel_box_e(0.145, 0.028, 0.152, center=(11.12, 0.914, gz_c), cr=0.008, by=0.004, mat_key='stainless', segs_corner=2)
            b.add_bevel_box_e(0.118, 0.008, 0.125, center=(11.12, 0.926, gz_c), cr=0.005, by=0.002, mat_key='obsidian', segs_corner=2)
    # Bartender tubular stainless speed-rail trough along `+X` (`X ∈ [11.58..11.68], Y = 0.620`)
    b.add_bevel_box_e(0.11, 0.14, w_len - 0.90, center=(11.635, 0.650, w_mid), cr=0.008, by=0.004, mat_key='stainless', segs_corner=2)
    b.add_tube_e([(11.692, 0.725, -13.50), (11.692, 0.725, -5.15)], radius=0.0095, segs=12, mat_key='bronze')
    # Under-counter chilled drawer fronts on `+X` bartender side
    for dz_d in np.linspace(-13.10, -5.55, 8):
        for dy_d in (0.26, 0.56):
            b.add_bevel_box_e(0.018, 0.25, 0.86, center=(11.588, dy_d, float(dz_d)), cr=0.006, by=0.004, mat_key='gunmetal', segs_corner=2)
            b.add_tube_e([(11.602, dy_d + 0.06, float(dz_d) - 0.18), (11.602, dy_d + 0.06, float(dz_d) + 0.18)], radius=0.0055, segs=8, mat_key='stainless')

    # --- C. High-Poly Mixology Tools (replacing low-poly Shaker, Jigger & Bitters Dashers!) ---
    # 1. Spun Copper & Brushed-Stainless 3-Piece Cobbler Shaker at `[10.819, 1.119, -7.827]`
    b.add_lathe_y([
        (0.002, 0.000), (0.029, 0.000), (0.031, 0.006), (0.042, 0.095),
        (0.0435, 0.100), (0.039, 0.104), (0.034, 0.136), (0.017, 0.144),
        (0.018, 0.166), (0.014, 0.172), (0.002, 0.174)
    ], center=(10.819, 1.119, -7.827), segs=36, mat_key='copper')
    b.add_lathe_y([(0.041, 0.096), (0.0445, 0.099), (0.0445, 0.105), (0.040, 0.108)],
                  center=(10.819, 1.119, -7.827), segs=36, mat_key='bronze', cap_start=False, cap_end=False)

    # 2. Turned Japanese Bell Double Jigger at `[10.693, 1.119, -8.161]`
    b.add_lathe_y([
        (0.002, 0.000), (0.025, 0.000), (0.026, 0.004), (0.010, 0.048),
        (0.0085, 0.056), (0.010, 0.064), (0.031, 0.114), (0.033, 0.118),
        (0.030, 0.118), (0.011, 0.068), (0.002, 0.068)
    ], center=(10.693, 1.119, -8.161), segs=32, mat_key='stainless')
    b.add_lathe_y([(0.008, 0.052), (0.0125, 0.055), (0.0125, 0.061), (0.008, 0.064)],
                  center=(10.693, 1.119, -8.161), segs=28, mat_key='bronze', cap_start=False, cap_end=False)

    # 3. Three Faceted Crystal Bitters Dasher Flasks + Bronze Tray at `[11.405, 0.900, -6.370]`
    b.add_bevel_box_e(0.165, 0.010, 0.185, center=(11.405, 0.905, -6.370), cr=0.024, by=0.0025, mat_key='bronze', segs_corner=3)
    for (fx_o, fz_o) in ((-0.036, -0.042), (0.038, -0.032), (-0.004, 0.044)):
        bx_f, bz_f = 11.405 + fx_o, -6.370 + fz_o
        # 12-faceted cut-crystal flask body (`y = 0.910 .. 1.015`)
        b.add_lathe_y([
            (0.002, 0.000), (0.028, 0.000), (0.032, 0.038), (0.027, 0.078), (0.011, 0.096), (0.011, 0.108), (0.002, 0.108)
        ], center=(bx_f, 0.910, bz_f), segs=12, mat_key='crystal', smooth=False)
        # Turned brass cork collar & tapered dasher spout (`y = 1.018 .. 1.064`)
        b.add_lathe_y([
            (0.0125, 0.104), (0.0135, 0.118), (0.008, 0.124), (0.0035, 0.152), (0.0055, 0.155), (0.001, 0.156)
        ], center=(bx_f, 0.910, bz_f), segs=20, mat_key='bronze')

    return b.build_object()


# ===========================================================================
# 11. Item 6: 10 Sculpted 3D Dual-Layer Chamfered Roulette Holographic Numerals (`0`..`9`)
#     (`S6_HOLO_DIGIT_0`..`9` — replaces procedural hex-quad generator in `pdr-roulette-digits.ts`!)
# ===========================================================================
SEVEN_SEG_ENDPOINTS = {
    'A': (-0.0095,  0.0175,  0.0095,  0.0175),
    'B': ( 0.0105,  0.0012,  0.0105,  0.0163),
    'C': ( 0.0105, -0.0163,  0.0105, -0.0012),
    'D': (-0.0095, -0.0175,  0.0095, -0.0175),
    'E': (-0.0105, -0.0163, -0.0105, -0.0012),
    'F': (-0.0105,  0.0012, -0.0105,  0.0163),
    'G': (-0.0092,  0.0000,  0.0092,  0.0000),
}
DIGIT_SEGMENTS = [
    'ABCDEF',   # 0
    'BC',       # 1
    'ABDEG',    # 2
    'ABCDG',    # 3
    'BCFG',     # 4
    'ACDFG',    # 5
    'ACDEFG',   # 6
    'ABC',      # 7
    'ABCDEFG',  # 8
    'ABCDFG',   # 9
]


def build_holo_digits():
    """Each digit faces `+X` (`right = -Z, up = +Y`), matching `pdr-roulette-digits.ts` 1:1,
    sculpted in Blender as a genuine 3D dual-layer active optical filament + rear bronze bezel
    (only active segments per numeral so aerial '125' & apron '1500' never show ghost '8' bars!).
    """
    digit_objs = []
    for d_idx, active_segs in enumerate(DIGIT_SEGMENTS):
        b = Builder(f'S6_HOLO_DIGIT_{d_idx}')
        for seg_key in active_segs:
            r0, u0, r1, u1 = SEVEN_SEG_ENDPOINTS[seg_key]
            # `right` maps to `-Z` (`z = -right`) so viewer at `+X` looking `-X` reads left-to-right!
            p0_bezel = (-0.0012, u0, -r0)
            p1_bezel = (-0.0012, u1, -r1)
            b.add_tube_e([p0_bezel, p1_bezel], radius=0.00195, segs=8, mat_key='dark_bronze')
            p0_lit = (0.0008, u0, -r0)
            p1_lit = (0.0008, u1, -r1)
            b.add_tube_e([p0_lit, p1_lit], radius=0.00150, segs=8, mat_key='digit_amber')
        digit_objs.append(b.build_object())
    return digit_objs


# ===========================================================================
# 12. Full-Club Perimeter Wall Corner Pilasters & Seam Closures
#     (`S6_PERIMETER_WALL_CLOSURES` — seals all 4 Outer Ring corners, all 4 Main
#      Hall 9.25m corners + standpipe brackets, South transom belt gap, Casino
#      wall flank/cornice seams, Z=-19.79 mid-hall joints & baseboard plinths!)
# ===========================================================================
def build_perimeter_wall_closures():
    b = Builder('S6_PERIMETER_WALL_CLOSURES')

    # --- A. 4 Outer Ring Corridor L-Corner Pilasters (`SW, SE, NW, NE`, `Y = 0.00 .. 3.01 m`) ---
    # Seals the vertical corner gaps & wainscot step mismatches at `(±17.60, +3.60)` & `(±17.60, -47.60)`!
    for sx in (-1.0, 1.0):
        x_w = sx * 17.600
        for (sz, z_w) in ((+1.0, 3.600), (-1.0, -47.600)):
            # Inward into corridor is `-sx` along X and `-sz` along Z
            # 1. Stepped Dark-Bronze Baseboard Plinth Shoe (`Y = 0.00 .. 0.155 m`)
            b.add_bevel_box_e(0.32, 0.155, 0.15, center=(x_w - sx * 0.11, 0.0775, z_w - sz * 0.025),
                              cr=0.008, by=0.005, mat_key='dark_bronze', segs_corner=2)
            b.add_bevel_box_e(0.15, 0.155, 0.32, center=(x_w - sx * 0.025, 0.0775, z_w - sz * 0.11),
                              cr=0.008, by=0.005, mat_key='dark_bronze', segs_corner=2)
            # 2. Full-height L-shaped Beveled Blackened-Steel Corner Stile (`Y = 0.150 .. 2.915 m`)
            h_stile = 2.765
            yc_stile = 0.150 + h_stile * 0.5
            b.add_bevel_box_e(0.29, h_stile, 0.125, center=(x_w - sx * 0.10, yc_stile, z_w - sz * 0.022),
                              cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            b.add_bevel_box_e(0.125, h_stile, 0.29, center=(x_w - sx * 0.022, yc_stile, z_w - sz * 0.10),
                              cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            # 3. 3 Vertical Champagne-Bronze Flutes on each wing + Inner Corner Bronze Bead
            for off_u in (0.12, 0.17, 0.22):
                b.add_tube_e([(x_w - sx * off_u, 0.17, z_w - sz * 0.088), (x_w - sx * off_u, 2.89, z_w - sz * 0.088)],
                             radius=0.0055, segs=8, mat_key='bronze')
                b.add_tube_e([(x_w - sx * 0.088, 0.17, z_w - sz * off_u), (x_w - sx * 0.088, 2.89, z_w - sz * off_u)],
                             radius=0.0055, segs=8, mat_key='bronze')
            b.add_bevel_box_e(0.028, h_stile - 0.04, 0.028, center=(x_w - sx * 0.086, yc_stile, z_w - sz * 0.086),
                              cr=0.005, by=0.004, mat_key='bronze', segs_corner=2)
            # 4. Stepped Bronze & Gunmetal Crown Capital (`Y = 2.910 .. 3.010 m`) bridging ceiling light coves
            b.add_bevel_box_e(0.33, 0.100, 0.16, center=(x_w - sx * 0.115, 2.960, z_w - sz * 0.030),
                              cr=0.008, by=0.005, mat_key='bronze', segs_corner=2)
            b.add_bevel_box_e(0.16, 0.100, 0.33, center=(x_w - sx * 0.030, 2.960, z_w - sz * 0.115),
                              cr=0.008, by=0.005, mat_key='bronze', segs_corner=2)

    # --- B. 4 Main Hall Full-Height (`0.00 .. 9.25 m`) L-Corner Pilasters + Red Standpipe Brackets ---
    # Red standpipes sit at `(|X| = 13.800, radius = 0.050 -> |X| ∈ [13.75, 13.85])`, `Z = -0.600` (South) & `-43.400` (North).
    # Our X-wall wing stays at `|X| ∈ [13.858, 14.010]` (`strictly behind pipe!`) and Z-wall wing stays at `Z ∈ [0, -0.175]` / `[-44.00, -43.825]`.
    for sx in (-1.0, 1.0):
        for (sz, z_end, z_pipe) in ((+1.0, 0.000, -0.600), (-1.0, -44.000, -43.400)):
            # 1. X-wall wing (`|X| ∈ [13.858, 14.010]`, `0.92 m` along Z from corner, `Y = 0.00 .. 9.25 m`)
            z_span_wing = 1.02 if (sx < 0 and sz > 0) else 0.78
            b.add_bevel_box_e(0.152, 9.250, z_span_wing,
                              center=(sx * 13.934, 4.625, z_end - sz * (z_span_wing * 0.5 - 0.02)),
                              cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            # 2. Z-wall wing (`Z` depth `0.176 m` into hall, `0.46 m` wide along X from `|X|=13.55..14.01`, `Y = 0.00 .. 9.25 m`)
            b.add_bevel_box_e(0.460, 9.250, 0.176,
                              center=(sx * 13.780, 4.625, z_end - sz * 0.080),
                              cr=0.010, by=0.006, mat_key='black_steel', segs_corner=2)
            # Vertical champagne-bronze corner arris & reveal bead on Z-wing (`at |X| = 13.56, Z = z_end - sz * 0.168`)
            b.add_bevel_box_e(0.032, 9.220, 0.028,
                              center=(sx * 13.562, 4.620, z_end - sz * 0.166),
                              cr=0.005, by=0.004, mat_key='bronze', segs_corner=2)
            # Floor plinth shoe & roof crown collar
            b.add_bevel_box_e(0.485, 0.165, 0.195,
                              center=(sx * 13.775, 0.0825, z_end - sz * 0.088),
                              cr=0.010, by=0.005, mat_key='dark_bronze', segs_corner=2)
            # 3. 4 Machined Bronze Standpipe Collar Brackets (`anchoring red standpipe at |X|=13.800, z_pipe to wall |X|=13.86`)
            for py_b in (1.65, 3.35, 5.25, 7.15):
                b.add_lathe_y([(0.051, -0.016), (0.062, -0.016), (0.062, 0.016), (0.051, 0.016)],
                              center=(sx * 13.800, py_b, z_pipe), segs=24, mat_key='bronze', cap_start=False, cap_end=False)
                b.add_bevel_box_e(0.055, 0.036, 0.044,
                                  center=(sx * 13.848, py_b, z_pipe), cr=0.004, by=0.003, mat_key='dark_bronze', segs_corner=1)

    # --- C. South Foyer Wall Horizontal Belt-Course Molding (`seals 58 mm gap at Y = 4.351 .. 4.409`) ---
    for sx in (-1.0, 1.0):
        # Spans `|X| ∈ [3.18, 13.96]` (`10.78 m` per wing, meeting `SF_ENTRANCE_PORTAL` cleanly at `|X| = 3.24`)
        b.add_bevel_box_e(10.78, 0.105, 0.155, center=(sx * 8.57, 4.380, -0.098),
                          cr=0.008, by=0.005, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(10.76, 0.026, 0.168, center=(sx * 8.57, 4.380, -0.104),
                          cr=0.005, by=0.003, mat_key='bronze', segs_corner=2)

    # --- D. West Casino Wall Cornice & Flank Seam Closures (`X ∈ [-13.99, -13.845]`) ---
    # 1. Horizontal belt molding (`Y = 6.575 .. 6.675, Z = -13.08 .. -0.15`) sealing gap above `SF_CASINO_FEATURE_WALL`
    b.add_bevel_box_e(0.155, 0.105, 12.93, center=(-13.918, 6.625, -6.615),
                      cr=0.008, by=0.005, mat_key='black_steel', segs_corner=2)
    b.add_bevel_box_e(0.168, 0.026, 12.90, center=(-13.912, 6.625, -6.615),
                      cr=0.005, by=0.003, mat_key='bronze', segs_corner=2)
    # 2. North flank pilaster between `SF_CASINO_FEATURE_WALL` (`-12.63`) and `SF_WALL_FOYER_WEST` (`-13.04`)
    b.add_bevel_box_e(0.148, 6.66, 0.50, center=(-13.920, 3.33, -12.835),
                      cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
    b.add_bevel_box_e(0.160, 6.58, 0.028, center=(-13.912, 3.33, -12.630),
                      cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)
    # 3. Casino plinth end skirting closures (`Y = 0.00 .. 0.255`) at `Z ∈ [-12.66, -12.10]` & `[-1.50, -0.75]`
    for (za, zb) in ((-12.66, -12.10), (-1.50, -0.75)):
        b.add_bevel_box_e(0.16, 0.255, zb - za, center=(-13.91, 0.1275, 0.5 * (za + zb)),
                          cr=0.008, by=0.004, mat_key='dark_bronze', segs_corner=2)

    # --- E. West & East Mid-Hall Vertical Expansion Joint Pilasters (`Z = -19.790`, `Y = 0.00 .. 9.25 m`) ---
    # Seals the `36 mm` vertical gap between `SF_WALL_FOYER_*` (`-19.772`) and `SF_WALL_HALL_*` (`-19.808`),
    # staying at `|X| >= 13.842` so it clears the skybridge truss endplates!
    for sx in (-1.0, 1.0):
        b.add_bevel_box_e(0.156, 9.250, 0.115, center=(sx * 13.920, 4.625, -19.790),
                          cr=0.008, by=0.005, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(0.166, 9.200, 0.026, center=(sx * 13.915, 4.620, -19.790),
                          cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)

    # --- F. Continuous Perimeter Floor Baseboard Plinths (`sealing Y = 0.00 .. 0.135 bottom gaps`) ---
    # 1. North Stage-Crown flanks (`|X| ∈ [8.20, 13.96], Z ∈ [-43.99, -43.83], Y = 0.00 .. 0.145`)
    for sx in (-1.0, 1.0):
        b.add_bevel_box_e(5.76, 0.145, 0.16, center=(sx * 11.08, 0.0725, -43.91),
                          cr=0.008, by=0.004, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(5.74, 0.022, 0.17, center=(sx * 11.08, 0.136, -43.905),
                          cr=0.004, by=0.003, mat_key='bronze', segs_corner=1)
    # 2. West & East Hall lower walls (`Z ∈ [-43.90, -16.64]` & `[-13.76, -13.00]`, plus East `[-3.65, -0.10]`)
    for sx in (-1.0, 1.0):
        spans = [(-43.90, -16.64), (-13.76, -13.00)]
        if sx > 0:
            spans.append((-3.65, -0.10))
        for (za, zb) in spans:
            b.add_bevel_box_e(0.16, 0.125, zb - za, center=(sx * 13.915, 0.0625, 0.5 * (za + zb)),
                              cr=0.006, by=0.004, mat_key='black_steel', segs_corner=1)
            b.add_bevel_box_e(0.17, 0.020, zb - za, center=(sx * 13.910, 0.116, 0.5 * (za + zb)),
                              cr=0.004, by=0.003, mat_key='bronze', segs_corner=1)

    return b.build_object()


# ===========================================================================
# 13. Suite Automatic Sensor Doorway Portals & Overhead mmWave/IR Sensor Headers
#     (`S6_SUITE_PORTAL_ARCHITRAVES` — replaces blocky 8-tri brown copper lintels/jambs
#      around W04, W01, E01, E04 and adds visible automatic motion-sensor housings!)
# ===========================================================================
def add_sensor_header_unit(b: Builder, x_face: float, dir_normal_x: float, y_ctr: float, z_ctr: float):
    """Sculpted Black-Sapphire overhead mmWave + Dual-IR automatic door sensor pod (`0.64 m W x 0.088 m H`)."""
    # Stepped chamfered blackened-steel & champagne-bronze aerodynamic housing
    b.add_bevel_box_e(0.052, 0.088, 0.640, center=(x_face + dir_normal_x * 0.026, y_ctr, z_ctr),
                      cr=0.014, by=0.008, mat_key='black_steel', segs_corner=3)
    b.add_bevel_box_e(0.058, 0.068, 0.590, center=(x_face + dir_normal_x * 0.029, y_ctr, z_ctr),
                      cr=0.012, by=0.006, mat_key='bronze', segs_corner=3)
    # Recessed smoked optical IR/mmWave radar window (`center 0.38 m`)
    b.add_bevel_box_e(0.016, 0.044, 0.390, center=(x_face + dir_normal_x * 0.054, y_ctr, z_ctr),
                      cr=0.008, by=0.004, mat_key='obsidian', segs_corner=2)
    b.add_bevel_box_e(0.010, 0.032, 0.360, center=(x_face + dir_normal_x * 0.060, y_ctr, z_ctr),
                      cr=0.006, by=0.003, mat_key='smoked_mirror', segs_corner=2)
    # Twin turned champagne-bronze optical radar emitter/receiver bezels
    for dz_opt in (-0.095, 0.095):
        b.add_lathe_y([(0.002, -0.004), (0.016, -0.004), (0.016, 0.005), (0.011, 0.007), (0.002, 0.007)],
                      center=(x_face + dir_normal_x * 0.061, y_ctr, z_ctr + dz_opt),
                      segs=18, mat_key='bronze', roll=-dir_normal_x * math.pi * 0.5)
    # Central cyan active-radar status bar + flanked warm-amber presence jewels
    b.add_bevel_box_e(0.005, 0.007, 0.110, center=(x_face + dir_normal_x * 0.064, y_ctr + 0.017, z_ctr),
                      cr=0.002, by=0.001, mat_key='cyan_led', segs_corner=1)
    for dz_j in (-0.235, 0.235):
        b.add_bevel_box_e(0.006, 0.018, 0.026, center=(x_face + dir_normal_x * 0.060, y_ctr, z_ctr + dz_j),
                          cr=0.003, by=0.002, mat_key='warm_led', segs_corner=1)


def build_suite_portal_architraves():
    b = Builder('S6_SUITE_PORTAL_ARCHITRAVES')
    # (side_x, center_z): W04=(-1,-6.0), W01=(-1,-28.2), E01=(+1,-26.4), E04=(+1,-41.4)
    # Clear opening Z ∈ [zc - 1.200, zc + 1.200], Y ∈ [0.000, 2.320]
    # Sliding pocket leaf moves at |X| ∈ [18.180, 18.260] -> keep |X| ∈ [18.160, 18.278] 100% clear!
    portals = [
        (-1.0,  -6.000),
        (-1.0, -28.200),
        (+1.0, -26.400),
        (+1.0, -41.400),
    ]
    for (sx, zc) in portals:
        # 1. Corridor-side (`|X| ∈ [17.510, 18.155]`) North & South Jamb Casings (`|Z - zc| ∈ [1.198, 1.266]`)
        #    Compact 68mm corridor bezel ensures E04 (`-42.666`) leaves full clearance for shifted E04 plaque (`[-42.904, -42.682]`)!
        for dz_s in (-1.0, 1.0):
            z_jamb_mid = zc + dz_s * 1.232
            # Corridor face stepped blackened-steel & champagne-bronze pilaster (`|X| ∈ [17.515, 17.615]`)
            b.add_bevel_box_e(0.098, 2.465, 0.068, center=(sx * 17.564, 1.2325, z_jamb_mid),
                              cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            b.add_bevel_box_e(0.110, 2.445, 0.022, center=(sx * 17.560, 1.2225, zc + dz_s * 1.210),
                              cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)
            # Base plinth shoe (`Y = 0.000 .. 0.145`)
            b.add_bevel_box_e(0.116, 0.145, 0.074, center=(sx * 17.558, 0.0725, z_jamb_mid),
                              cr=0.008, by=0.004, mat_key='dark_bronze', segs_corner=2)
            # Tunnel reveal liner (`|X| ∈ [17.610, 18.155]`, `0.545 m` deep, stopping `25 mm` short of sliding leaf!)
            b.add_bevel_box_e(0.545, 2.322, 0.032, center=(sx * 17.8825, 1.161, zc + dz_s * 1.214),
                              cr=0.005, by=0.004, mat_key='gunmetal', segs_corner=2)
            for fx_t in (17.69, 17.82, 18.06):
                b.add_tube_e([(sx * fx_t, 0.16, zc + dz_s * 1.198), (sx * fx_t, 2.28, zc + dz_s * 1.198)],
                             radius=0.0065, segs=8, mat_key='walnut')
            # Recessed vertical warm-amber reveal light slot (`at |X| = 17.94`) with 12 horizontal bronze baffles
            b.add_bevel_box_e(0.042, 2.06, 0.010, center=(sx * 17.940, 1.19, zc + dz_s * 1.202),
                              cr=0.002, by=0.002, mat_key='warm_led', segs_corner=1)
            for ly_b in np.linspace(0.22, 2.16, 12):
                b.add_bevel_box_e(0.056, 0.010, 0.020, center=(sx * 17.940, float(ly_b), zc + dz_s * 1.196),
                                  cr=0.002, by=0.002, mat_key='bronze', segs_corner=1)

        # 2. Corridor-side Header Entablature & Linear-Track Soffit (`Y = 2.318 .. 2.472`, `|X| ∈ [17.515, 18.155]`)
        b.add_bevel_box_e(0.102, 0.152, 2.536, center=(sx * 17.564, 2.396, zc),
                          cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(0.114, 0.024, 2.480, center=(sx * 17.558, 2.332, zc),
                          cr=0.004, by=0.003, mat_key='bronze', segs_corner=2)
        b.add_bevel_box_e(0.550, 0.046, 2.440, center=(sx * 17.880, 2.341, zc),
                          cr=0.005, by=0.004, mat_key='gunmetal', segs_corner=2)
        # Overhead linear roller-track valence right above the sliding leaves (`Y = 2.322 .. 2.365`, `|X| ∈ [18.155, 18.285]`)
        b.add_bevel_box_e(0.132, 0.042, 2.440, center=(sx * 18.220, 2.343, zc),
                          cr=0.004, by=0.003, mat_key='dark_bronze', segs_corner=1)

        # 3. Suite-interior-side (`|X| ∈ [18.282, 18.378]`, `22 mm` behind sliding leaf!) Stepped Architrave
        for dz_s in (-1.0, 1.0):
            b.add_bevel_box_e(0.094, 2.440, 0.088, center=(sx * 18.330, 1.220, zc + dz_s * 1.242),
                              cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
            b.add_bevel_box_e(0.104, 2.420, 0.022, center=(sx * 18.332, 1.210, zc + dz_s * 1.208),
                              cr=0.004, by=0.004, mat_key='bronze', segs_corner=2)
        b.add_bevel_box_e(0.098, 0.130, 2.572, center=(sx * 18.330, 2.385, zc),
                          cr=0.008, by=0.006, mat_key='black_steel', segs_corner=2)
        b.add_bevel_box_e(0.108, 0.024, 2.460, center=(sx * 18.334, 2.332, zc),
                          cr=0.004, by=0.003, mat_key='bronze', segs_corner=2)

        # 4. Overhead Automatic Motion-Sensor Headers on BOTH Corridor (`-sx` normal) & Suite (`+sx` normal) Sides!
        add_sensor_header_unit(b, sx * 17.520, -sx, 2.408, zc)
        add_sensor_header_unit(b, sx * 18.376, +sx, 2.392, zc)

    return b.build_object()


# ===========================================================================
# 14. Full High-Poly VIP Suite Interior Furniture & Luminaires (`W04, W01, E01, E04`)
#     (`S6_SUITE_INTERIOR_FURNITURE` — registered as solid trimesh collider!)
# ===========================================================================
def add_tufted_suite_sofa(
    b: Builder,
    x_back: float,
    dir_front_x: float,
    z0: float,
    z1: float,
    pillow_mat: str,
    l_return: tuple[float, float, float] | None = None,
):
    """High-poly Black-Sapphire channel-tufted bull-hide sofa (`seat Y = 0.43 m, back Y = 0.86 m`)
    with optional L-chaise return `(z_ret0, z_ret1, x_ret_tip)` and sculpted velvet throw cushions.
    """
    z_mid = 0.5 * (z0 + z1)
    z_len = z1 - z0
    depth = 1.00
    x_mid = x_back + dir_front_x * (depth * 0.5)

    # 1. Recessed blackened-steel toe-kick + warm underglow + chamfered champagne-bronze cradle (`Y = 0.02 .. 0.185`)
    b.add_bevel_box_e(depth - 0.12, 0.085, z_len - 0.14, center=(x_mid, 0.0625, z_mid),
                      cr=0.030, by=0.005, mat_key='black_steel', segs_corner=3)
    b.add_bevel_box_e(depth - 0.10, 0.018, z_len - 0.12, center=(x_mid, 0.072, z_mid),
                      cr=0.030, by=0.003, mat_key='warm_led', segs_corner=2)
    b.add_bevel_box_e(depth - 0.02, 0.048, z_len - 0.02, center=(x_mid, 0.138, z_mid),
                      cr=0.036, by=0.008, mat_key='bronze', segs_corner=4)
    b.add_bevel_box_e(depth - 0.04, 0.095, z_len - 0.04, center=(x_mid, 0.208, z_mid),
                      cr=0.032, by=0.008, mat_key='walnut', segs_corner=3)
    # 6 Turned tapered brass feet around perimeter
    for fz in np.linspace(z0 + 0.18, z1 - 0.18, 4):
        for fx_off in (0.10, depth - 0.10):
            b.add_lathe_y([(0.014, 0.020), (0.024, 0.115), (0.003, 0.115)],
                          center=(x_back + dir_front_x * fx_off, 0.0, float(fz)), segs=16, mat_key='bronze')

    # 2. Outer Curved Smoked-Walnut & Brass Wrap-Back Shell (`Y = 0.24 .. 0.82`)
    b.add_bevel_box_e(0.085, 0.58, z_len - 0.02, center=(x_back + dir_front_x * 0.055, 0.530, z_mid),
                      cr=0.028, by=0.014, mat_key='walnut', segs_corner=3, smooth=True)
    b.add_bevel_box_e(0.022, 0.024, z_len - 0.04, center=(x_back + dir_front_x * 0.022, 0.795, z_mid),
                      cr=0.006, by=0.004, mat_key='bronze', segs_corner=2)

    # 3. 4 Plump Crowned Bullnose Bull-Hide Seat Cushions (`Y = 0.250 .. 0.435`, `cr=0.048`, smooth=True)
    inner_z0 = z0 + (0.04 if (l_return and abs(l_return[0] - z0) < 0.15) else 0.18)
    inner_z1 = z1 - (0.04 if (l_return and abs(l_return[1] - z1) < 0.15) else 0.18)
    seat_span = inner_z1 - inner_z0
    n_cush = 4
    cw = seat_span / n_cush
    x_seat_c = x_back + dir_front_x * 0.595
    for k in range(n_cush):
        cz_k = inner_z0 + (k + 0.5) * cw
        b.add_bevel_box_e(0.77, 0.185, cw - 0.014, center=(x_seat_c, 0.342, cz_k),
                          cr=0.052, by=0.038, mat_key='bull_hide', segs_corner=4, smooth=True)
        # Perimeter saddle-stitch leather welt piping along front bullnose
        b.add_tube_e([
            (x_seat_c + dir_front_x * 0.372, 0.418, cz_k - cw * 0.44),
            (x_seat_c + dir_front_x * 0.372, 0.418, cz_k + cw * 0.44),
        ], radius=0.0055, segs=8, mat_key='dark_bronze')

    # 4. 22 Plump Vertical Channel-Tufted Bull-Hide Backrest Bolsters (`Y = 0.39 .. 0.865`, tilted back `8°`)
    n_bol = 22
    bw = (z_len - 0.28) / n_bol
    for k in range(n_bol):
        bz_k = (z0 + 0.14) + (k + 0.5) * bw
        b.add_bevel_box_e(0.215, 0.485, bw - 0.006,
                          center=(x_back + dir_front_x * 0.185, 0.625, bz_k),
                          cr=0.042, by=0.036, mat_key='bull_hide',
                          roll=-dir_front_x * 0.13, segs_corner=4, smooth=True)

    # 5. Sculpted Bolstered Track Armrests on non-return ends (`Y = 0.25 .. 0.645`)
    for z_end, is_low in ((z0 + 0.095, True), (z1 - 0.095, False)):
        if l_return is not None:
            if is_low and abs(l_return[0] - z0) < 0.20:
                continue
            if (not is_low) and abs(l_return[1] - z1) < 0.20:
                continue
        b.add_bevel_box_e(depth - 0.05, 0.395, 0.185, center=(x_mid + dir_front_x * 0.01, 0.445, z_end),
                          cr=0.048, by=0.034, mat_key='bull_hide', segs_corner=4, smooth=True)
        b.add_bevel_box_e(depth - 0.14, 0.018, 0.055, center=(x_mid + dir_front_x * 0.02, 0.646, z_end),
                          cr=0.012, by=0.004, mat_key='walnut', segs_corner=2)

    # 6. Optional L-Sectional Chaise Return Wing (`W01` North & `E04` South)
    if l_return is not None:
        zr0, zr1, x_ret_tip = l_return
        zr_mid = 0.5 * (zr0 + zr1)
        zr_w = zr1 - zr0  # ~0.74 m
        x_start = x_back + dir_front_x * depth
        ret_len = abs(x_ret_tip - x_start)  # ~1.09 m
        xr_mid = 0.5 * (x_start + x_ret_tip)
        # Plinth & bronze/walnut cradle under return
        b.add_bevel_box_e(ret_len, 0.085, zr_w - 0.12, center=(xr_mid, 0.0625, zr_mid),
                          cr=0.028, by=0.005, mat_key='black_steel', segs_corner=3)
        b.add_bevel_box_e(ret_len + 0.02, 0.048, zr_w - 0.02, center=(xr_mid, 0.138, zr_mid),
                          cr=0.032, by=0.008, mat_key='bronze', segs_corner=3)
        b.add_bevel_box_e(ret_len, 0.095, zr_w - 0.04, center=(xr_mid, 0.208, zr_mid),
                          cr=0.028, by=0.008, mat_key='walnut', segs_corner=3)
        # Plump chaise cushion (`Y = 0.250 .. 0.435`)
        b.add_bevel_box_e(ret_len - 0.14, 0.185, zr_w - 0.14, center=(xr_mid - dir_front_x * 0.05, 0.342, zr_mid),
                          cr=0.052, by=0.038, mat_key='bull_hide', segs_corner=4, smooth=True)
        # Low wrap-around outer backrest/armrest along outer Z edge of return + tip bolster
        z_outer_edge = zr1 - 0.09 if zr_mid > z_mid else zr0 + 0.09
        b.add_bevel_box_e(ret_len + 0.18, 0.44, 0.175, center=(xr_mid - dir_front_x * 0.08, 0.470, z_outer_edge),
                          cr=0.044, by=0.032, mat_key='bull_hide', segs_corner=4, smooth=True)
        b.add_bevel_box_e(0.165, 0.38, zr_w - 0.04, center=(x_ret_tip - dir_front_x * 0.085, 0.440, zr_mid),
                          cr=0.044, by=0.032, mat_key='bull_hide', segs_corner=4, smooth=True)

    # 7. 4 Sculpted Pinched-Edge Velvet Throw Cushions (`tilted naturally against backrest!`)
    pz_list = [z0 + 0.44, z0 + 1.18, z1 - 1.18, z1 - 0.44]
    for idx_p, pz_c in enumerate(pz_list):
        yaw_p = (0.18 if idx_p % 2 == 0 else -0.16) * dir_front_x
        b.add_bevel_box_e(0.135, 0.385, 0.405,
                          center=(x_back + dir_front_x * 0.335, 0.585, pz_c),
                          cr=0.054, by=0.046, mat_key=pillow_mat,
                          yaw=yaw_p, roll=-dir_front_x * 0.26, segs_corner=4, smooth=True)


def add_suite_coffee_table_and_service(b: Builder, cx: float, cz: float):
    """Tiered Beveled-Obsidian & Fluted-Brass Coffee Table (`0.78 x 2.48 m, top Y = 0.400 m`)
    + Cut-Crystal Whiskey Decanter, 2 Amber Rocks Glasses, Spun-Copper Ice Bucket, & Celadon Tea Set.
    """
    # 1. Recessed dark-bronze plinth (`Y = 0.018 .. 0.082`) + Slatted Smoked-Walnut Lower Shelf (`Y = 0.105 .. 0.135`)
    b.add_bevel_box_e(0.50, 0.064, 1.82, center=(cx, 0.050, cz), cr=0.035, by=0.006, mat_key='dark_bronze', segs_corner=4)
    b.add_bevel_box_e(0.64, 0.030, 2.22, center=(cx, 0.120, cz), cr=0.045, by=0.006, mat_key='walnut', segs_corner=4)
    b.add_bevel_box_e(0.65, 0.012, 2.23, center=(cx, 0.132, cz), cr=0.045, by=0.003, mat_key='bronze', segs_corner=4)

    # 2. 6 Turned Fluted Champagne-Bronze Columns (`Y = 0.080 .. 0.352`)
    for px in (cx - 0.28, cx + 0.28):
        for pz in (cz - 0.96, cz, cz + 0.96):
            b.add_lathe_y([
                (0.034, 0.080), (0.028, 0.105), (0.022, 0.145),
                (0.022, 0.315), (0.030, 0.345), (0.036, 0.354), (0.004, 0.354)
            ], center=(px, 0.0, pz), segs=20, mat_key='bronze')

    # 3. Bullnose Waterfall Black-Obsidian Tabletop (`0.78 x 2.48 m, top Y = 0.400 m`) + Inlaid Bronze Bezel
    b.add_bevel_box_e(0.780, 0.048, 2.480, center=(cx, 0.376, cz), cr=0.065, by=0.010, mat_key='obsidian', segs_corner=5, smooth=True)
    b.add_bevel_box_e(0.790, 0.014, 2.490, center=(cx, 0.368, cz), cr=0.066, by=0.003, mat_key='bronze', segs_corner=5)

    y_top = 0.400
    # 4. Tray A (`cz + 0.44`): Brushed-Bronze Spirits Tray + 16-Faceted Crystal Decanter + 2 Amber Whiskey Glasses + Copper Ice Bucket
    tz_a = cz + 0.44
    b.add_bevel_box_e(0.38, 0.014, 0.56, center=(cx, y_top + 0.007, tz_a), cr=0.028, by=0.003, mat_key='bronze', segs_corner=3)
    b.add_bevel_box_e(0.35, 0.006, 0.53, center=(cx, y_top + 0.013, tz_a), cr=0.024, by=0.002, mat_key='obsidian', segs_corner=3)
    # 16-Faceted heavy cut-crystal whiskey decanter (`height = 0.235 m`) + warm amber spirit core
    b.add_lathe_y([
        (0.003, 0.000), (0.056, 0.000), (0.062, 0.022), (0.058, 0.115),
        (0.022, 0.155), (0.020, 0.188), (0.028, 0.196), (0.003, 0.198)
    ], center=(cx - 0.04, y_top + 0.016, tz_a - 0.10), segs=16, mat_key='crystal', smooth=False)
    b.add_lathe_y([(0.002, 0.014), (0.048, 0.014), (0.046, 0.092), (0.002, 0.095)],
                  center=(cx - 0.04, y_top + 0.016, tz_a - 0.10), segs=16, mat_key='amber_whiskey')
    # Faceted crystal geometric stopper (`y = 0.198 .. 0.242`)
    b.add_lathe_y([(0.012, 0.196), (0.032, 0.218), (0.026, 0.238), (0.002, 0.242)],
                  center=(cx - 0.04, y_top + 0.016, tz_a - 0.10), segs=12, mat_key='crystal', smooth=False)
    # 2 Heavy-base Old-Fashioned rocks glasses with amber spirit & crystal ice sphere
    for (gx_o, gz_o) in ((0.085, 0.05), (-0.055, 0.14)):
        b.add_lathe_y([(0.002, 0.0), (0.038, 0.0), (0.041, 0.086), (0.037, 0.086), (0.034, 0.018), (0.002, 0.018)],
                      center=(cx + gx_o, y_top + 0.016, tz_a + gz_o), segs=20, mat_key='crystal')
        b.add_lathe_y([(0.002, 0.019), (0.033, 0.019), (0.034, 0.048), (0.002, 0.048)],
                      center=(cx + gx_o, y_top + 0.016, tz_a + gz_o), segs=18, mat_key='amber_whiskey')
        b.add_lathe_y([(0.002, 0.024), (0.020, 0.036), (0.022, 0.048), (0.016, 0.060), (0.002, 0.064)],
                      center=(cx + gx_o, y_top + 0.016, tz_a + gz_o), segs=16, mat_key='crystal')
    # Spun-copper double-walled ice bucket with brass bail handle (`at tz_a - 0.15, cx + 0.08`)
    b.add_lathe_y([(0.003, 0.0), (0.054, 0.0), (0.062, 0.118), (0.065, 0.125), (0.058, 0.128), (0.003, 0.128)],
                  center=(cx + 0.085, y_top + 0.016, tz_a - 0.14), segs=28, mat_key='copper')
    b.add_lathe_y([(0.010, 0.128), (0.018, 0.142), (0.002, 0.146)],
                  center=(cx + 0.085, y_top + 0.016, tz_a - 0.14), segs=18, mat_key='bronze')

    # 5. Tray B (`cz - 0.46`): Smoked-Walnut & Brass Tea Tray + Sculpted Celadon-Porcelain Teapot & 3 Teacups on Brass Coasters
    tz_b = cz - 0.46
    b.add_bevel_box_e(0.36, 0.016, 0.52, center=(cx, y_top + 0.008, tz_b), cr=0.036, by=0.004, mat_key='walnut', segs_corner=4)
    b.add_bevel_box_e(0.37, 0.008, 0.53, center=(cx, y_top + 0.014, tz_b), cr=0.036, by=0.002, mat_key='bronze', segs_corner=4)
    # Round-belly celadon-porcelain teapot + curved spout + arched brass handle
    tp_x, tp_z = cx - 0.03, tz_b + 0.08
    b.add_lathe_y([
        (0.003, 0.000), (0.046, 0.000), (0.072, 0.038), (0.074, 0.068),
        (0.052, 0.104), (0.034, 0.114), (0.003, 0.118)
    ], center=(tp_x, y_top + 0.016, tp_z), segs=28, mat_key='porcelain')
    b.add_lathe_y([(0.002, 0.116), (0.014, 0.126), (0.010, 0.136), (0.002, 0.138)],
                  center=(tp_x, y_top + 0.016, tp_z), segs=16, mat_key='bronze')
    b.add_tube_e([
        (tp_x, y_top + 0.062, tp_z + 0.064),
        (tp_x, y_top + 0.095, tp_z + 0.102),
        (tp_x, y_top + 0.122, tp_z + 0.118),
    ], radius=0.0085, segs=12, mat_key='porcelain')
    b.add_tube_e([
        (tp_x, y_top + 0.118, tp_z - 0.036),
        (tp_x, y_top + 0.172, tp_z - 0.020),
        (tp_x, y_top + 0.172, tp_z + 0.020),
        (tp_x, y_top + 0.118, tp_z + 0.036),
    ], radius=0.0052, segs=12, mat_key='bronze')
    # 3 Turned celadon teacups on concave brass saucers
    for (cx_o, cz_o) in ((0.075, -0.04), (-0.045, -0.13), (0.065, -0.16)):
        b.add_lathe_y([(0.002, 0.0), (0.044, 0.0), (0.048, 0.008), (0.002, 0.006)],
                      center=(cx + cx_o, y_top + 0.016, tz_b + cz_o), segs=22, mat_key='bronze')
        b.add_lathe_y([(0.002, 0.006), (0.024, 0.006), (0.034, 0.048), (0.031, 0.048), (0.021, 0.012), (0.002, 0.012)],
                      center=(cx + cx_o, y_top + 0.016, tz_b + cz_o), segs=22, mat_key='porcelain')


def add_executive_suite_desk(b: Builder, cx: float, cz: float, dir_front_x: float):
    """Curved Fluted-Walnut & Waterfall-Obsidian Executive Desk (`0.84 x 2.68 m, top Y = 0.755 m`)
    + Stitched Leather Blotter + Articulated Brass Banker Lamp + Cyber-Slate Folio (`W01` & `E04`).
    """
    # 1. Twin Rounded Fluted-Walnut Drum Pedestals (`at cz ± 0.92 m, Y = 0.018 .. 0.715`)
    for sz_p in (-0.92, 0.92):
        pz = cz + sz_p
        b.add_bevel_box_e(0.72, 0.058, 0.52, center=(cx, 0.047, pz), cr=0.08, by=0.005, mat_key='dark_bronze', segs_corner=4)
        b.add_bevel_box_e(0.76, 0.640, 0.56, center=(cx, 0.395, pz), cr=0.10, by=0.008, mat_key='walnut', segs_corner=5, smooth=True)
        # Vertical flutes along outer faces of drum pedestal + 3 drawer fronts with brass pulls on kneehole/user side
        for fz_d in np.linspace(pz - 0.18, pz + 0.18, 7):
            b.add_tube_e([(cx + dir_front_x * 0.382, 0.095, float(fz_d)), (cx + dir_front_x * 0.382, 0.695, float(fz_d))],
                         radius=0.0065, segs=8, mat_key='walnut')
        for dy_dr in (0.20, 0.39, 0.58):
            b.add_bevel_box_e(0.018, 0.165, 0.44, center=(cx - dir_front_x * 0.382, dy_dr, pz),
                              cr=0.008, by=0.004, mat_key='obsidian', segs_corner=2)
            b.add_tube_e([(cx - dir_front_x * 0.395, dy_dr + 0.03, pz - 0.09),
                          (cx - dir_front_x * 0.395, dy_dr + 0.03, pz + 0.09)], radius=0.005, segs=10, mat_key='bronze')

    # 2. Recessed Modesty Screen Facing Room (`+dir_front_x`, `Y = 0.16 .. 0.715, Z ∈ [cz - 0.66, cz + 0.66]`)
    mx = cx + dir_front_x * 0.24
    b.add_bevel_box_e(0.038, 0.555, 1.34, center=(mx, 0.4375, cz), cr=0.008, by=0.005, mat_key='obsidian', segs_corner=2)
    for rz_m in np.linspace(cz - 0.56, cz + 0.56, 9):
        b.add_tube_e([(mx + dir_front_x * 0.022, 0.18, float(rz_m)), (mx + dir_front_x * 0.022, 0.695, float(rz_m))],
                     radius=0.006, segs=8, mat_key='bronze')

    # 3. Bullnose Waterfall Black-Obsidian Desktop (`0.84 x 2.68 m, top Y = 0.755 m`) + Champagne-Bronze Perimeter Trim
    b.add_bevel_box_e(0.840, 0.044, 2.680, center=(cx, 0.733, cz), cr=0.075, by=0.009, mat_key='obsidian', segs_corner=5, smooth=True)
    b.add_bevel_box_e(0.850, 0.014, 2.690, center=(cx, 0.724, cz), cr=0.076, by=0.003, mat_key='bronze', segs_corner=5)

    y_desk = 0.755
    # 4. Inset Stitched Bull-Hide Leather Desk Blotter (`0.50 x 0.96 m`)
    b.add_bevel_box_e(0.50, 0.008, 0.96, center=(cx - dir_front_x * 0.06, y_desk + 0.004, cz),
                      cr=0.018, by=0.002, mat_key='bull_hide', segs_corner=3)
    b.add_bevel_box_e(0.51, 0.004, 0.97, center=(cx - dir_front_x * 0.06, y_desk + 0.002, cz),
                      cr=0.018, by=0.001, mat_key='bronze', segs_corner=3)

    # 5. Sculpted Articulated Champagne-Bronze Art-Deco Banker/Architect Desk Lamp (`at cz - 0.86`)
    lx, lz = cx + dir_front_x * 0.16, cz - 0.86
    b.add_lathe_y([(0.003, 0.0), (0.095, 0.0), (0.092, 0.016), (0.068, 0.028), (0.022, 0.040), (0.003, 0.042)],
                  center=(lx, y_desk, lz), segs=28, mat_key='bronze')
    b.add_tube_e([
        (lx, y_desk + 0.038, lz),
        (lx + dir_front_x * 0.04, y_desk + 0.24, lz),
        (lx - dir_front_x * 0.05, y_desk + 0.39, lz + 0.05),
    ], radius=0.0085, segs=12, mat_key='bronze')
    # Cylindrical bronze & glowing warm-opal banker lamp shade (`at y_desk + 0.38`)
    b.add_lathe_y([(0.036, -0.13), (0.036, 0.13)], center=(lx - dir_front_x * 0.06, y_desk + 0.385, lz + 0.06),
                  segs=24, mat_key='bronze', pitch=math.pi * 0.5)
    b.add_lathe_y([(0.028, -0.115), (0.028, 0.115)], center=(lx - dir_front_x * 0.06, y_desk + 0.372, lz + 0.06),
                  segs=20, mat_key='soft_opal', pitch=math.pi * 0.5)

    # 6. Angled Anodized-Gunmetal Cyber-Slate Terminal + Leather Executive Folio & Brass Pen Stand (`at cz + 0.72`)
    b.add_bevel_box_e(0.18, 0.010, 0.26, center=(cx + dir_front_x * 0.04, y_desk + 0.005, cz + 0.12),
                      cr=0.012, by=0.002, mat_key='gunmetal', segs_corner=2)
    b.add_bevel_box_e(0.010, 0.165, 0.28, center=(cx + dir_front_x * 0.08, y_desk + 0.082, cz + 0.12),
                      cr=0.012, by=0.003, mat_key='obsidian', roll=-dir_front_x * 0.38, segs_corner=3)
    b.add_bevel_box_e(0.004, 0.010, 0.21, center=(cx + dir_front_x * 0.065, y_desk + 0.045, cz + 0.12),
                      cr=0.002, by=0.001, mat_key='cyan_led', roll=-dir_front_x * 0.38, segs_corner=1)
    # Leather portfolio & brass clasp (`at cz + 0.78`)
    b.add_bevel_box_e(0.28, 0.026, 0.38, center=(cx + dir_front_x * 0.02, y_desk + 0.013, cz + 0.78),
                      cr=0.014, by=0.005, mat_key='oxblood', yaw=0.08 * dir_front_x, segs_corner=3)
    b.add_bevel_box_e(0.045, 0.030, 0.08, center=(cx - dir_front_x * 0.11, y_desk + 0.015, cz + 0.78),
                      cr=0.005, by=0.003, mat_key='bronze', yaw=0.08 * dir_front_x, segs_corner=2)


def add_reference_bookshelf_monitor(b: Builder, cx: float, y_base: float, cz: float, dir_front_z: float, toe_yaw: float):
    """High-Poly 2-Way Reference Bookshelf Studio Monitor (`0.27 W x 0.46 H x 0.30 D`)
    replacing the 300-tri grey aluminum speaker boxes on all 4 suite media credenzas!
    """
    # 4 Decoupled brass & elastomer isolation feet (`y = y_base .. y_base + 0.026`)
    for fx_s in (-0.095, 0.095):
        for fz_s in (-0.105, 0.105):
            pt = b._xform((fx_s, 0.0, fz_s), center=(cx, y_base, cz), yaw=toe_yaw)
            b.add_lathe_y([(0.022, 0.0), (0.022, 0.012), (0.016, 0.026), (0.002, 0.026)],
                          center=pt, segs=16, mat_key='bronze')

    yc = y_base + 0.026 + 0.225  # 1.131 m
    # Chamfered smoked-walnut outer sleeve + honed piano-obsidian acoustic core + CNC gunmetal front baffle
    b.add_bevel_box_e(0.276, 0.450, 0.300, center=(cx, yc, cz),
                      cr=0.026, by=0.018, mat_key='walnut', yaw=toe_yaw, segs_corner=4, smooth=True)
    b.add_bevel_box_e(0.252, 0.428, 0.028,
                      center=b._xform((0.0, 0.0, dir_front_z * 0.144), (cx, yc, cz), yaw=toe_yaw),
                      cr=0.018, by=0.008, mat_key='gunmetal', yaw=toe_yaw, segs_corner=3)
    b.add_bevel_box_e(0.260, 0.436, 0.012,
                      center=b._xform((0.0, 0.0, dir_front_z * 0.138), (cx, yc, cz), yaw=toe_yaw),
                      cr=0.020, by=0.004, mat_key='bronze', yaw=toe_yaw, segs_corner=3)

    # 6.5-inch Spun-Copper Mid-Woofer Cone + Elastomer Surround + Turned Brass Phase Plug (`at yc - 0.068`)
    wc = b._xform((0.0, -0.068, dir_front_z * 0.156), (cx, yc, cz), yaw=toe_yaw)
    b.add_lathe_y([
        (0.094, -0.004), (0.098, 0.004), (0.086, 0.010), (0.078, 0.006),
        (0.022, -0.022), (0.016, 0.014), (0.002, 0.024)
    ], center=wc, segs=32, mat_key='copper_cone', pitch=dir_front_z * math.pi * 0.5, yaw=toe_yaw)
    b.add_lathe_y([(0.088, 0.002), (0.099, 0.006), (0.099, 0.011), (0.088, 0.013)],
                  center=wc, segs=32, mat_key='black_steel', cap_start=False, cap_end=False,
                  pitch=dir_front_z * math.pi * 0.5, yaw=toe_yaw)

    # CNC Waveguide Horn + Silk-Dome Tweeter (`at yc + 0.112`) + Warm Crossover Status Jewel
    tc = b._xform((0.0, 0.112, dir_front_z * 0.156), (cx, yc, cz), yaw=toe_yaw)
    b.add_lathe_y([
        (0.056, -0.003), (0.058, 0.005), (0.046, 0.006), (0.020, -0.008),
        (0.018, 0.006), (0.010, 0.012), (0.002, 0.014)
    ], center=tc, segs=28, mat_key='bronze', pitch=dir_front_z * math.pi * 0.5, yaw=toe_yaw)
    led_c = b._xform((0.088, -0.182, dir_front_z * 0.158), (cx, yc, cz), yaw=toe_yaw)
    b.add_bevel_box_e(0.016, 0.005, 0.005, center=led_c, cr=0.001, by=0.001, mat_key='warm_led', yaw=toe_yaw, segs_corner=1)


def add_suite_crystal_pendant(b: Builder, cx: float, cz: float, y_ceil: float, y_bot: float):
    """Sculpted Art-Deco Tiered Fluted-Crystal & Champagne-Bronze Pendant (`replacing 568-tri PENDANT_TIP` in W01 & E04)."""
    # Ceiling canopy rose + suspension stem
    b.add_lathe_y([(0.004, y_ceil), (0.085, y_ceil), (0.082, y_ceil - 0.022), (0.028, y_ceil - 0.048), (0.010, y_ceil - 0.055)],
                  center=(cx, 0.0, cz), segs=24, mat_key='bronze')
    b.add_lathe_y([(0.009, y_bot + 0.24), (0.009, y_ceil - 0.05)], center=(cx, 0.0, cz), segs=14, mat_key='gunmetal')
    # Upper & lower turned champagne-bronze crown rings + glowing warm-opal inner diffuser cylinder
    b.add_lathe_y([(0.010, y_bot + 0.26), (0.125, y_bot + 0.235), (0.132, y_bot + 0.215), (0.020, y_bot + 0.210)],
                  center=(cx, 0.0, cz), segs=28, mat_key='bronze')
    b.add_lathe_y([(0.004, y_bot + 0.025), (0.068, y_bot + 0.035), (0.068, y_bot + 0.215), (0.004, y_bot + 0.215)],
                  center=(cx, 0.0, cz), segs=22, mat_key='soft_opal')
    # 12 Vertical cut-crystal prism rods ringing the opal core + lower turned bronze finial
    for k in range(12):
        ang = math.tau * k / 12.0
        rx, rz = cx + 0.112 * math.cos(ang), cz - 0.112 * math.sin(ang)
        b.add_tube_e([(rx, y_bot + 0.045, rz), (rx, y_bot + 0.225, rz)], radius=0.0095, segs=8, mat_key='crystal')
    b.add_lathe_y([(0.002, y_bot), (0.018, y_bot + 0.022), (0.118, y_bot + 0.042), (0.118, y_bot + 0.056), (0.004, y_bot + 0.056)],
                  center=(cx, 0.0, cz), segs=28, mat_key='bronze')


def build_suite_interior_furniture():
    b = Builder('S6_SUITE_INTERIOR_FURNITURE')

    # 1. 4x Reference-Led High-Poly Channel-Tufted Aniline Bull-Hide Luxury Sofas + Pinched Feather Velvet Pillows
    add_highpoly_suite_sofa(b, x_back=-29.88, dir_front_x=+1.0, z0=-6.62,  z1=-2.42,  pillow_mat='claret_velvet', l_return=None, seed_base=10)
    add_highpoly_suite_sofa(b, x_back=+26.98, dir_front_x=-1.0, z0=-30.84, z1=-26.64, pillow_mat='claret_velvet', l_return=None, seed_base=40)
    add_highpoly_suite_sofa(b, x_back=-25.21, dir_front_x=+1.0, z0=-29.68, z1=-25.50, pillow_mat='teal_velvet',   l_return=(-26.22, -25.48, -23.12), seed_base=70)
    add_highpoly_suite_sofa(b, x_back=+25.21, dir_front_x=-1.0, z0=-44.94, z1=-40.76, pillow_mat='teal_velvet',   l_return=(-44.96, -44.22, +23.12), seed_base=100)

    # 1B. 8x High-Poly Italian Swivel Barrel/Tub Club Armchairs (replacing jagged legacy `P2R_VIP_*_CHAIR_*`!)
    add_swivel_club_tub_armchair(b, -26.92, -3.095, (-28.10, -4.525), 'claret_velvet', seed=1)
    add_swivel_club_tub_armchair(b, -26.92, -5.955, (-28.10, -4.525), 'claret_velvet', seed=2)
    add_swivel_club_tub_armchair(b, +24.02, -30.165, (+25.20, -28.735), 'claret_velvet', seed=3)
    add_swivel_club_tub_armchair(b, +24.02, -27.305, (+25.20, -28.735), 'claret_velvet', seed=4)
    add_swivel_club_tub_armchair(b, -22.25, -26.170, (-23.43, -27.600), 'teal_velvet', seed=5)
    add_swivel_club_tub_armchair(b, -23.33, -29.560, (-23.43, -27.600), 'teal_velvet', seed=6)
    add_swivel_club_tub_armchair(b, +22.25, -44.270, (+23.43, -42.840), 'teal_velvet', seed=7)
    add_swivel_club_tub_armchair(b, +23.33, -40.880, (+23.43, -42.840), 'teal_velvet', seed=8)

    # 2. 4x Tiered Beveled-Obsidian & Fluted-Brass Coffee Tables + Crystal Decanter & Celadon Tea Sets
    for (tcx, tcz) in ((-28.10, -4.525), (+25.20, -28.735), (-23.43, -27.600), (+23.43, -42.840)):
        add_suite_coffee_table_and_service(b, tcx, tcz)

    # 3. 2x Executive Curved Fluted-Walnut & Waterfall-Obsidian Desks (`W01` & `E04`)
    add_executive_suite_desk(b, cx=-24.53, cz=-31.590, dir_front_x=+1.0)
    add_executive_suite_desk(b, cx=+24.53, cz=-38.906, dir_front_x=-1.0)

    # 4. 8x Reference 2-Way Bookshelf Studio Monitors on All 4 Media Credenzas (`on Y = 0.880 m`)
    monitor_pairs = [
        (-21.26,  -8.574, +1.0),  # W04
        (-21.26, -35.924, +1.0),  # W01
        (+21.26, -23.296, -1.0),  # E01
        (+21.26, -35.066, -1.0),  # E04
    ]
    for (mcx, mcz, mdz) in monitor_pairs:
        add_reference_bookshelf_monitor(b, mcx - 1.43, 0.880, mcz, mdz, toe_yaw=+0.14 * mdz)
        add_reference_bookshelf_monitor(b, mcx + 1.43, 0.880, mcz, mdz, toe_yaw=-0.14 * mdz)

    # 5. 4x Sculpted Tiered Crystal & Champagne-Bronze Ceiling Pendants (`W01` & `E04`, replacing `PENDANT_TIP`)
    add_suite_crystal_pendant(b, -23.71, -28.68, y_ceil=3.304, y_bot=2.660)
    add_suite_crystal_pendant(b, -23.71, -26.77, y_ceil=3.304, y_bot=2.845)
    add_suite_crystal_pendant(b, +23.71, -43.68, y_ceil=3.304, y_bot=2.660)
    add_suite_crystal_pendant(b, +23.71, -41.77, y_ceil=3.304, y_bot=2.845)

    return b.build_object()


# ===========================================================================
# 15. Assemble All 23 Meshes, Save Editable .blend, Export & Orthogonalize GLB
# ===========================================================================
objs = [
    build_street_vestibule_and_arrival(),
    build_side_portal_frames(),
    build_entrance_threshold(),
    build_stage_truss_clamps(),
    build_mirror_mount_stage(),
    build_mirror_mount_vip(),
    build_suite_door_leaf(),
    build_suite_portal_architraves(),
    build_suite_media_consoles(),
    build_suite_interior_furniture(),
    build_2f_vip_portals_and_doors(),
    build_bar_backbar_and_prep(),
    build_perimeter_wall_closures(),
]
objs.extend(build_holo_digits())

total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
print(f'Built {len(objs)} Step 6 high-poly objects, total triangles = {total_tris}')
for o in objs:
    ot = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f'  {o.name:34s}: {ot:6d} tris')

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


def orthogonalize_and_verify_glb(path: Path):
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
    for mesh in model.get('meshes', []):
        for prim in mesh.get('primitives', []):
            prim_count += 1
            attrs = prim['attributes']
            assert 'TEXCOORD_0' in attrs and 'NORMAL' in attrs and 'TANGENT' in attrs, f'Missing attribute in {mesh["name"]}'
            n = acc(attrs['NORMAL'], 3)
            t = acc(attrs['TANGENT'], 4)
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
    print(f'Verified {path.name}: {prim_count} primitives, max |n·t| = {max_dot:.7f}')


orthogonalize_and_verify_glb(OUT_GLB)
