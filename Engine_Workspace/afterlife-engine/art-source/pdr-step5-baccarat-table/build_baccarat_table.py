"""Blender 5.2.3 High-Poly Millimetre-Authored Asset Builder:
Step 5 Black Sapphire VIP Punto Banco (Cyber-Baccarat) Gaming Table & Multi-Layer 3D Holograms.

Replaces ONLY the middle gaming table's (`tx = -9.25, tz = -6.80, y_felt = 1.005 m`)
legacy flat-texture hologram cylinders, generic green roulette grid, white cylinder chip
placeholders, and brick card shoe while preserving the table's obsidian-marble & fluted-bronze
pedestal, quilted oxblood leather bumper armrest, 4 chairs, and solid trimesh collider.

Outputs:
  - Editable master: `art-source/pdr-step5-baccarat-table/PDR-Step5-Baccarat-Table.blend`
  - Runtime GLB:     `assets/PDR-Step5-Baccarat-Table.glb` (with orthogonalized unit tangents)
  - Cycles checks:   `/Users/arkliang/.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/blender_step5_baccarat_*.png`
"""
from pathlib import Path
import json
import math
import struct
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent.parent
OUT_BLEND = ROOT / 'PDR-Step5-Baccarat-Table.blend'
OUT_GLB = PROJECT_ROOT / 'assets' / 'PDR-Step5-Baccarat-Table.glb'
ARTIFACT_DIR = Path('/Users/arkliang/.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5')

# Exact recessed central Hero Punto Banco gaming table datum in ForgeaX Y-up metres
# (Staggered V-Chevron Casino Salon: South Roulette at (-9.18, -3.48, +0.20 rad),
#  Center Hero Punto Banco recessed at (-10.58, -6.80, 0.0 rad),
#  North Roulette at (-9.18, -10.12, -0.20 rad))
TX = -10.580
TY = 1.005
TZ = -6.800

ROULETTE_SOUTH = (-9.180, -3.480, 0.200)
ROULETTE_NORTH = (-9.180, -10.120, -0.200)
CARPET_Y = 0.250

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def e2b(ex: float, ey: float, ez: float) -> tuple[float, float, float]:
    """ForgeaX Y-up (ex, ey, ez) -> Blender Z-up (bx, by, bz) = (ex, -ez, ey)."""
    return (ex, -ez, ey)


# ===========================================================================
# 1. Layered PBR & Optical Materials
# ===========================================================================
def make_pbr_mat(
    name: str,
    base_color=(0.1, 0.1, 0.1),
    metallic=0.0,
    roughness=0.35,
    coat=0.0,
    alpha=1.0,
    emission_color=None,
    emission_strength=0.0,
    tex_path: Path | None = None,
    emissive_tex: bool = False,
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
        bsdf.inputs['Coat Roughness'].default_value = 0.12
    bsdf.inputs['Alpha'].default_value = alpha
    if alpha < 1.0:
        mat.surface_render_method = 'BLENDED'
    if emission_color is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission_color, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    if tex_path is not None:
        img = bpy.data.images.load(str(tex_path), check_existing=True)
        img.pack()
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        tex.extension = 'CLIP'
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if emissive_tex:
            nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
            bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat


MATS = {
    'table_print': make_pbr_mat(
        'BC_PuntoBanco_Antiglare_Print',
        base_color=(0.04, 0.05, 0.065),
        metallic=0.06,
        roughness=0.34,
        coat=0.22,
        emission_strength=0.68,
        tex_path=ROOT / 'textures' / 'BC_PuntoBanco_Table_Print.png',
        emissive_tex=True,
    ),
    'scoreboard': make_pbr_mat(
        'BC_Rail_Scoreboard_OLED',
        base_color=(0.02, 0.03, 0.04),
        metallic=0.10,
        roughness=0.18,
        coat=0.55,
        emission_strength=1.35,
        tex_path=ROOT / 'textures' / 'BC_Rail_Scoreboard.png',
        emissive_tex=True,
    ),
    'bronze': make_pbr_mat('BC_Brushed_Champagne_Bronze', (0.52, 0.34, 0.14), metallic=0.90, roughness=0.26),
    'dark_bronze': make_pbr_mat('BC_Aged_Patinated_Bronze', (0.24, 0.15, 0.07), metallic=0.84, roughness=0.34),
    'black_ceramic': make_pbr_mat('BC_Anodized_Black_Ceramic', (0.028, 0.033, 0.042), metallic=0.55, roughness=0.24, coat=0.35),
    'gunmetal': make_pbr_mat('BC_Machined_Gunmetal', (0.085, 0.098, 0.115), metallic=0.88, roughness=0.28),
    'chrome': make_pbr_mat('BC_Polished_Chrome', (0.76, 0.79, 0.82), metallic=0.96, roughness=0.12),
    'smoked_acrylic': make_pbr_mat('BC_Smoked_Optical_Acrylic', (0.03, 0.045, 0.055), metallic=0.04, roughness=0.10, coat=0.60, alpha=0.52),
    'optical_lens': make_pbr_mat('BC_Projector_Optical_Lens', (0.02, 0.05, 0.07), metallic=0.12, roughness=0.12, coat=0.75, emission_color=(0.05, 0.42, 0.52), emission_strength=0.55),
    'cyan_slit': make_pbr_mat('BC_Laser_Scanner_Cyan', (0.12, 0.82, 0.98), metallic=0.0, roughness=0.20, emission_color=(0.15, 0.88, 1.0), emission_strength=3.2),
    'amber_slit': make_pbr_mat('BC_Emitter_Amber_Ring', (1.0, 0.52, 0.18), metallic=0.0, roughness=0.22, emission_color=(1.0, 0.48, 0.14), emission_strength=2.6),
    # Physical Casino Chips & VIP Plaques (multi-color grooved clay/ceramic + gold edge inlays)
    'chip_oxblood': make_pbr_mat('BC_Chip_Oxblood_Clay', (0.34, 0.045, 0.068), metallic=0.08, roughness=0.36, coat=0.18),
    'chip_sapphire': make_pbr_mat('BC_Chip_Sapphire_Clay', (0.035, 0.19, 0.28), metallic=0.10, roughness=0.34, coat=0.18),
    'chip_obsidian': make_pbr_mat('BC_Chip_Obsidian_Clay', (0.032, 0.038, 0.048), metallic=0.15, roughness=0.32, coat=0.22),
    'chip_ivory': make_pbr_mat('BC_Chip_Ivory_Gold_Accent', (0.78, 0.71, 0.56), metallic=0.22, roughness=0.30),
    'plaque_jade': make_pbr_mat('BC_VIP_Plaque_Deep_Jade', (0.024, 0.14, 0.13), metallic=0.18, roughness=0.18, coat=0.65),
    'plaque_crimson': make_pbr_mat('BC_VIP_Plaque_Imperial_Crimson', (0.26, 0.028, 0.052), metallic=0.18, roughness=0.18, coat=0.65),
    'card_stock': make_pbr_mat('BC_Cyber_Playing_Card_Stock', (0.045, 0.052, 0.066), metallic=0.20, roughness=0.22, coat=0.40),
    'crystal_glass': make_pbr_mat('BC_Cut_Crystal_Glassware', (0.68, 0.76, 0.82), metallic=0.02, roughness=0.06, coat=0.80, alpha=0.36),
    'whiskey_amber': make_pbr_mat('BC_Single_Malt_Amber', (0.62, 0.22, 0.03), metallic=0.0, roughness=0.08, alpha=0.78, emission_color=(0.45, 0.16, 0.02), emission_strength=0.28),
    # Sculpted Casino Seating, VIP Cocktail Booths & Sunburst Credenza Materials
    'oxblood_leather': make_pbr_mat('BC_Quilted_Oxblood_Leather', (0.215, 0.022, 0.038), metallic=0.02, roughness=0.36, coat=0.28),
    'leather_piping': make_pbr_mat('BC_Oxblood_Leather_Welt', (0.120, 0.012, 0.022), metallic=0.04, roughness=0.28, coat=0.38),
    'obsidian_stone': make_pbr_mat('BC_Honed_Obsidian_Stone', (0.018, 0.021, 0.027), metallic=0.08, roughness=0.16, coat=0.55),
    'warm_lamp_crystal': make_pbr_mat('BC_Warm_Crystal_Diffuser', (1.0, 0.72, 0.40), metallic=0.0, roughness=0.18, coat=0.45, emission_color=(1.0, 0.66, 0.32), emission_strength=2.5),
    'warm_cove_led': make_pbr_mat('BC_Warm_Plinth_Cove_LED', (1.0, 0.68, 0.34), metallic=0.0, roughness=0.24, emission_color=(1.0, 0.64, 0.28), emission_strength=2.1),
    'emerald_bottle': make_pbr_mat('BC_Dark_Emerald_Glass_Bottle', (0.015, 0.085, 0.042), metallic=0.02, roughness=0.08, coat=0.85),
    # Holographic materials (overridden at runtime with custom WGSL shaders, previewable in Blender Cycles!)
    'holo_wire_cyan': make_pbr_mat('BC_Holo_Wire_Cyan', (0.28, 0.88, 1.0), roughness=0.20, alpha=0.92, emission_color=(0.22, 0.86, 1.0), emission_strength=4.2),
    'holo_field_cyan': make_pbr_mat('BC_Holo_Field_Cyan', (0.10, 0.56, 0.86), roughness=0.30, alpha=0.24, emission_color=(0.10, 0.62, 0.96), emission_strength=2.2),
    'holo_wire_coral': make_pbr_mat('BC_Holo_Wire_Coral', (1.0, 0.36, 0.44), roughness=0.20, alpha=0.92, emission_color=(1.0, 0.32, 0.42), emission_strength=4.2),
    'holo_field_coral': make_pbr_mat('BC_Holo_Field_Coral', (0.78, 0.16, 0.28), roughness=0.30, alpha=0.24, emission_color=(0.88, 0.20, 0.32), emission_strength=2.2),
    'holo_wire_gold': make_pbr_mat('BC_Holo_Wire_Gold', (1.0, 0.78, 0.36), roughness=0.20, alpha=0.92, emission_color=(1.0, 0.74, 0.30), emission_strength=4.0),
    'holo_beam_fan': make_pbr_mat('BC_Holo_Beam_Fan', (1.0, 0.42, 0.18), roughness=0.40, alpha=0.28, emission_color=(1.0, 0.38, 0.14), emission_strength=2.4),
}


# ===========================================================================
# 2. Clean BMesh Procedural Geometry Helper (Engine Y-up Coordinates!)
# ===========================================================================
class EngineMeshBuilder:
    """Builds clean quad/tri BMesh geometry directly in Engine Y-up coordinates (local or world)."""

    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new('UVMap')
        self.mats: list[bpy.types.Material] = []

    def mat_idx(self, key: str) -> int:
        m = MATS[key]
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def _xform(self, pt, center=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        x, y, z = pt
        # 1. Roll around local Z
        if roll != 0.0:
            cr, sr = math.cos(roll), math.sin(roll)
            x, y = x * cr - y * sr, x * sr + y * cr
        # 2. Pitch around local X
        if pitch != 0.0:
            cp, sp = math.cos(pitch), math.sin(pitch)
            y, z = y * cp - z * sp, y * sp + z * cp
        # 3. Yaw around Engine +Y
        if yaw != 0.0:
            cy, sy = math.cos(yaw), math.sin(yaw)
            x, z = x * cy + z * sy, -x * sy + z * cy
        return (center[0] + x, center[1] + y, center[2] + z)

    def add_face_e(self, pts_e, mat_key: str, uvs=None, smooth=False):
        mi = self.mat_idx(mat_key)
        verts = [self.bm.verts.new(e2b(*p)) for p in pts_e]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mi
        f.smooth = smooth
        for idx, loop in enumerate(f.loops):
            if uvs is not None:
                loop[self.uv_layer].uv = uvs[idx]
            else:
                p = pts_e[idx]
                loop[self.uv_layer].uv = (p[0] * 2.5 + p[2] * 0.37, p[1] * 2.5 + p[2] * 2.1)
        return f

    def add_loft_e(self, rings_e: list[list[tuple[float, float, float]]], mat_key: str, cap_start=True, cap_end=True, smooth=True, v_uv_span=(0.0, 1.0)):
        """Loft closed CCW profiles (when viewed from +Y looking -Y: X right, -Z up -> CCW in (X, -Z) or auto-oriented outward)."""
        mi = self.mat_idx(mat_key)
        b_rings = [[self.bm.verts.new(e2b(*p)) for p in ring] for ring in rings_e]
        n = len(rings_e[0])
        created = []
        for r_idx in range(len(b_rings) - 1):
            r0, r1 = b_rings[r_idx], b_rings[r_idx + 1]
            t0 = v_uv_span[0] + (v_uv_span[1] - v_uv_span[0]) * (r_idx / max(1, len(b_rings) - 1))
            t1 = v_uv_span[0] + (v_uv_span[1] - v_uv_span[0]) * ((r_idx + 1) / max(1, len(b_rings) - 1))
            for i in range(n):
                j = (i + 1) % n
                u0, u1 = i / n, (i + 1) / n
                try:
                    f = self.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
                    f.material_index = mi
                    f.smooth = smooth
                    for lp, uv in zip(f.loops, ((u0, t0), (u1, t0), (u1, t1), (u0, t1))):
                        lp[self.uv_layer].uv = uv
                    created.append(f)
                except ValueError:
                    pass
        if cap_start and n >= 3:
            try:
                f0 = self.bm.faces.new(b_rings[0][::-1])
                f0.material_index = mi
                f0.smooth = False
                for k, lp in enumerate(f0.loops):
                    p = rings_e[0][n - 1 - k]
                    lp[self.uv_layer].uv = (p[0] * 3.0 + 0.5, p[2] * 3.0 + 0.5)
                created.append(f0)
            except ValueError:
                pass
        if cap_end and n >= 3:
            try:
                f1 = self.bm.faces.new(b_rings[-1])
                f1.material_index = mi
                f1.smooth = False
                for k, lp in enumerate(f1.loops):
                    p = rings_e[-1][k]
                    lp[self.uv_layer].uv = (p[0] * 3.0 + 0.5, p[2] * 3.0 + 0.5)
                created.append(f1)
            except ValueError:
                pass
        return created

    def add_rounded_box_e(self, sx: float, sy: float, sz: float, center=(0.0, 0.0, 0.0), corner_r=0.008, bevel_y=0.003, mat_key='bronze', yaw=0.0, pitch=0.0, roll=0.0, segs_corner=4, smooth=True):
        """High-poly chamfered & rounded-plan solid box centered at `center` with total dimensions `(sx, sy, sz)`."""
        cr = min(corner_r, sx * 0.45, sz * 0.45)
        by = min(bevel_y, sy * 0.42)

        def rect_ring(scale_xz: float, y_local: float):
            hx = max(0.0005, sx * 0.5 - cr) * scale_xz
            hz = max(0.0005, sz * 0.5 - cr) * scale_xz
            rr = cr * scale_xz
            pts = []
            # CCW in Blender XY = (ex, -ez): corners (+hx,-hz), (-hx,-hz), (-hx,+hz), (+hx,+hz)
            corners = [(hx, -hz, 0.0), (-hx, -hz, math.pi * 0.5), (-hx, hz, math.pi), (hx, hz, math.pi * 1.5)]
            for cx0, cz0, a0 in corners:
                for s in range(segs_corner + 1):
                    ang = a0 + (math.pi * 0.5) * (s / segs_corner)
                    px = cx0 + rr * math.cos(ang)
                    pz = cz0 - rr * math.sin(ang)
                    pts.append(self._xform((px, y_local, pz), center, yaw, pitch, roll))
            return pts

        sh = max(0.86, 1.0 - (by / max(0.002, min(sx, sz) * 0.5)))
        rings = [
            rect_ring(sh, -sy * 0.5),
            rect_ring(1.0, -sy * 0.5 + by),
            rect_ring(1.0, sy * 0.5 - by),
            rect_ring(sh, sy * 0.5),
        ]
        self.add_loft_e(rings, mat_key, cap_start=True, cap_end=True, smooth=smooth)

    def add_lathe_y(self, profile_ry: list[tuple[float, float]], center=(0.0, 0.0, 0.0), segs=36, mat_key='bronze', cap_start=False, cap_end=False, smooth=True, yaw=0.0, pitch=0.0):
        """Revolve `(radius, y_local)` profile around local +Y axis."""
        rings = []
        for rad, yl in profile_ry:
            r_eff = max(0.0002, rad)
            ring = []
            for i in range(segs):
                a = math.tau * i / segs
                px = r_eff * math.cos(a)
                pz = -r_eff * math.sin(a)
                ring.append(self._xform((px, yl, pz), center, yaw, pitch))
            rings.append(ring)
        self.add_loft_e(rings, mat_key, cap_start=cap_start, cap_end=cap_end, smooth=smooth)

    def add_arc_band_e(self, radius: float, y_local: float, width_r: float, height_y: float, deg_intervals: list[tuple[float, float]], center=(0.0, 0.0, 0.0), segs_full=96, mat_key='holo_wire_cyan', tilt_x=0.0, tilt_z=0.0):
        """Spun 6-point diamond optical band across broken angular intervals (zero closed-cylinder look!)."""
        sec = [
            (-width_r * 0.50, 0.0),
            (-width_r * 0.32, -height_y * 0.50),
            (width_r * 0.32, -height_y * 0.50),
            (width_r * 0.50, 0.0),
            (width_r * 0.32, height_y * 0.50),
            (-width_r * 0.32, height_y * 0.50),
        ]
        mi = self.mat_idx(mat_key)
        for d0, d1 in deg_intervals:
            steps = max(2, round(segs_full * abs(d1 - d0) / 360.0))
            rows = []
            for s in range(steps + 1):
                ang = math.radians(d0 + (d1 - d0) * (s / steps))
                ca, sa = math.cos(ang), math.sin(ang)
                row = []
                for dr, dy in sec:
                    rr = radius + dr
                    pt = self._xform((rr * ca, y_local + dy, -rr * sa), center, 0.0, tilt_x, tilt_z)
                    row.append(self.bm.verts.new(e2b(*pt)))
                rows.append(row)
            m = len(sec)
            for s in range(steps):
                u0, u1 = s / steps, (s + 1) / steps
                for k in range(m):
                    kn = (k + 1) % m
                    try:
                        f = self.bm.faces.new((rows[s][k], rows[s + 1][k], rows[s + 1][kn], rows[s][kn]))
                        f.material_index = mi
                        f.smooth = True
                        for lp, uv in zip(f.loops, ((u0, k / m), (u1, k / m), (u1, (k + 1) / m), (u0, (k + 1) / m))):
                            lp[self.uv_layer].uv = uv
                    except ValueError:
                        pass
            for end_row, flip in ((rows[0], True), (rows[-1], False)):
                try:
                    fc = self.bm.faces.new(end_row[::-1] if flip else end_row)
                    fc.material_index = mi
                    fc.smooth = False
                    for idx, lp in enumerate(fc.loops):
                        lp[self.uv_layer].uv = (0.5 + 0.3 * math.cos(idx), 0.5 + 0.3 * math.sin(idx))
                except ValueError:
                    pass

    def add_tube_path_e(self, pts_e: list[tuple[float, float, float]], radius: float, segs=8, mat_key='holo_wire_cyan', closed=False, cap_ends=True):
        """Sweep a tubular 3D stroke along a 3D polyline in Engine coordinates."""
        if len(pts_e) < 2:
            return
        vecs = [Vector(p) for p in pts_e]
        count = len(vecs)
        rings = []
        for i in range(count):
            if closed:
                tangent = (vecs[(i + 1) % count] - vecs[(i - 1) % count]).normalized()
            elif i == 0:
                tangent = (vecs[1] - vecs[0]).normalized()
            elif i == count - 1:
                tangent = (vecs[-1] - vecs[-2]).normalized()
            else:
                tangent = (vecs[i + 1] - vecs[i - 1]).normalized()
            up_ref = Vector((0.0, 1.0, 0.0)) if abs(tangent.y) < 0.92 else Vector((1.0, 0.0, 0.0))
            n1 = tangent.cross(up_ref).normalized()
            n2 = tangent.cross(n1).normalized()
            ring = []
            for s in range(segs):
                a = math.tau * s / segs
                p = vecs[i] + n1 * (radius * math.cos(a)) + n2 * (radius * math.sin(a))
                ring.append((p.x, p.y, p.z))
            rings.append(ring)
        if closed:
            rings.append(rings[0])
            self.add_loft_e(rings, mat_key, cap_start=False, cap_end=False, smooth=True)
        else:
            self.add_loft_e(rings, mat_key, cap_start=cap_ends, cap_end=cap_ends, smooth=True)

    def build_object(self, world_pos_e=(0.0, 0.0, 0.0), rot_euler_e=(0.0, 0.0, 0.0)) -> bpy.types.Object:
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=0.00005)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        # Triangulate n-gons (>4 verts) so MikkTSpace tangent export has zero warnings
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
        obj.location = e2b(*world_pos_e)
        # Convert Engine (pitch_X, yaw_Y, roll_Z) if needed; keep identity on object and drive dynamic pose in ECS!
        if any(abs(v) > 1e-6 for v in rot_euler_e):
            # Engine R = Ry(yaw) * Rx(pitch) * Rz(roll) mapped into Blender Z-up basis B = [[1,0,0],[0,0,-1],[0,1,0]]
            pitch, yaw, roll = rot_euler_e
            re = Euler((pitch, yaw, roll), 'YXZ').to_matrix()
            basis = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
            rb = basis @ re @ basis.transposed()
            obj.rotation_euler = rb.to_euler('XYZ')
        return obj


# ===========================================================================
# 3. Build Static High-Poly Tabletop, Moldings & Emitter Apertures
# ===========================================================================
def add_casino_chip(b: EngineMeshBuilder, cx: float, y_bot: float, cz: float, body_mat: str, rot_yaw=0.0, radius=0.0215, h=0.0034, segs=28):
    """High-poly 43mm luxury clay/ceramic casino chip with chamfered rims, recessed center inlay & 6 edge spots."""
    profile = [
        (0.002, 0.0),
        (radius - 0.0012, 0.0),
        (radius, 0.0006),
        (radius, h - 0.0006),
        (radius - 0.0012, h),
        (radius * 0.64, h),
        (radius * 0.61, h - 0.0004),
        (0.002, h - 0.0004),
    ]
    b.add_lathe_y(profile, center=(cx, y_bot, cz), segs=segs, mat_key=body_mat, cap_start=True, cap_end=True, smooth=True)
    # Center metallic gold/ivory medallion disc + 6 edge spot inlays
    b.add_lathe_y([(0.001, h - 0.00035), (radius * 0.56, h - 0.00035), (radius * 0.56, h + 0.00015), (0.001, h + 0.00015)],
                  center=(cx, y_bot, cz), segs=20, mat_key='chip_ivory', cap_end=True, smooth=False)
    for k in range(6):
        ang = rot_yaw + k * math.tau / 6.0
        sx = cx + (radius - 0.0024) * math.cos(ang)
        sz = cz - (radius - 0.0024) * math.sin(ang)
        b.add_rounded_box_e(0.0052, h + 0.0002, 0.0042, center=(sx, y_bot + h * 0.5, sz),
                            corner_r=0.001, bevel_y=0.0004, mat_key='chip_ivory', yaw=ang, segs_corner=2, smooth=False)


def add_vip_plaque(b: EngineMeshBuilder, cx: float, y_bot: float, cz: float, body_mat: str, yaw=0.0):
    """High-limit rectangular VIP Ceramic Plaque (90 x 55 x 4.2 mm) with gold metallic core bezel."""
    b.add_rounded_box_e(0.055, 0.0042, 0.090, center=(cx, y_bot + 0.0021, cz),
                        corner_r=0.006, bevel_y=0.0007, mat_key=body_mat, yaw=yaw, segs_corner=4, smooth=True)
    b.add_rounded_box_e(0.036, 0.0006, 0.066, center=(cx, y_bot + 0.0043, cz),
                        corner_r=0.003, bevel_y=0.0002, mat_key='bronze', yaw=yaw, segs_corner=3, smooth=False)
    b.add_rounded_box_e(0.0556, 0.0012, 0.022, center=(cx, y_bot + 0.0021, cz),
                        corner_r=0.002, bevel_y=0.0002, mat_key='chip_ivory', yaw=yaw, segs_corner=2, smooth=False)


def build_tabletop_and_emitters():
    b = EngineMeshBuilder('BC_TABLETOP_LAYOUT')

    # 1. Exact Stadium Anti-Glare Printed Glass Surface (`1.08 x 2.22 m` at `y = TY = 1.0052 m`)
    # Subdivide stadium cleanly as radial rings around the 2 semicircle centers + central grid so shading & UVs are pristine
    perim = []
    n_arc = 36
    # North semicircle (`z_center = TZ - 0.57`, angle `pi .. 2*pi` -> `x` from `-0.54` to `+0.54`, `z` down to `-1.11`)
    for i in range(n_arc + 1):
        a = math.pi * (i / n_arc)
        u = -0.54 * math.cos(a)
        v = -0.57 - 0.54 * math.sin(a)
        perim.append((u, v))
    # South semicircle (`z_center = TZ + 0.57`)
    for i in range(n_arc + 1):
        a = math.pi * (i / n_arc)
        u = 0.54 * math.cos(a)
        v = 0.57 + 0.54 * math.sin(a)
        perim.append((u, v))

    # Build concentric stadium strips from center spine out to perimeter (`zero n-gon distortion!`)
    mi = b.mat_idx('table_print')
    n_p = len(perim)
    radial_steps = [0.0, 0.25, 0.55, 0.82, 1.0]
    v_grid = []
    uv_grid = []
    for rf in radial_steps:
        ring_v = []
        ring_uv = []
        for (u, v) in perim:
            # Spine runs from (0, -0.57) to (0, +0.57)
            v_spine = max(-0.57, min(0.57, v))
            uu = u * rf
            vv = v_spine + (v - v_spine) * rf
            wx, wy, wz = TX + uu, TY + 0.0004, TZ + vv
            ring_v.append(b.bm.verts.new(e2b(wx, wy, wz)))
            # glTF V=0 is image TOP (`v = -1.11`), V=1 is image BOTTOM (`v = +1.11`); Blender UV has (0,0) bottom-left so V_blender = 1 - V_img!
            u_img = uu / 1.08 + 0.5
            v_img = vv / 2.22 + 0.5
            ring_uv.append((u_img, 1.0 - v_img))
        v_grid.append(ring_v)
        uv_grid.append(ring_uv)

    for r_i in range(1, len(radial_steps)):
        for i in range(n_p):
            j = (i + 1) % n_p
            v00, v01 = v_grid[r_i - 1][i], v_grid[r_i - 1][j]
            v11, v10 = v_grid[r_i][j], v_grid[r_i][i]
            if (v00.co - v01.co).length < 1e-5 and (v10.co - v11.co).length < 1e-5:
                continue
            verts = []
            uvs = []
            for vv, uu in ((v00, uv_grid[r_i - 1][i]), (v01, uv_grid[r_i - 1][j]), (v11, uv_grid[r_i][j]), (v10, uv_grid[r_i][i])):
                if not verts or (vv.co - verts[-1].co).length > 1e-5:
                    verts.append(vv)
                    uvs.append(uu)
            if len(verts) >= 3 and (verts[0].co - verts[-1].co).length > 1e-5:
                try:
                    # Ensure upward normal (+Z in Blender = +Y in Engine!)
                    f = b.bm.faces.new(verts)
                    f.normal_update()
                    if f.normal.z < 0:
                        f.normal_flip()
                        uvs = uvs[::-1]
                    f.material_index = mi
                    f.smooth = False
                    for lp, uv_c in zip(f.loops, uvs):
                        lp[b.uv_layer].uv = uv_c
                except ValueError:
                    pass

    # 2. Physical 3D Machined Champagne-Bronze Bezel Frame around Central Optical Dealing Arena
    arena_path = []
    aw, al, ar = 0.125, 0.475, 0.032
    cx_a = TX - 0.010
    for k, (sx, sz, a0) in enumerate(((1, -1, 0.0), (-1, -1, math.pi * 0.5), (-1, 1, math.pi), (1, 1, math.pi * 1.5))):
        for s in range(7):
            ang = a0 + (math.pi * 0.5) * (s / 6)
            arena_path.append((cx_a + sx * (aw - ar) + ar * math.cos(ang), TY + 0.0020, TZ + sz * (al - ar) - ar * math.sin(ang)))
    b.add_tube_path_e(arena_path, radius=0.0022, segs=8, mat_key='bronze', closed=True)

    # 3. Three Flush CNC Optical Hologram Projector Apertures (Punto North, Crown Center, Banco South)
    emitter_specs = [
        (-0.010, -0.270, 0.068, 'cyan_slit'),   # Punto (Player) optical emitter
        (-0.010,  0.000, 0.078, 'amber_slit'),  # Central Crown / Pot gyro emitter
        (-0.010,  0.270, 0.068, 'amber_slit'),  # Banco (Banker) optical emitter
    ]
    for (du, dv, rad, accent_key) in emitter_specs:
        ex, ez = TX + du, TZ + dv
        # Outer stepped brushed-bronze bezel ring
        b.add_lathe_y([
            (rad + 0.016, 0.0002),
            (rad + 0.018, 0.0025),
            (rad + 0.012, 0.0068),
            (rad - 0.002, 0.0068),
            (rad - 0.006, 0.0018),
        ], center=(ex, TY, ez), segs=48, mat_key='bronze', smooth=True)
        # Inner dark anodized collimator collar
        b.add_lathe_y([
            (rad - 0.005, 0.0015),
            (rad - 0.005, 0.0052),
            (rad - 0.016, 0.0040),
            (0.002, 0.0022),
        ], center=(ex, TY, ez), segs=40, mat_key='black_ceramic', cap_end=True, smooth=True)
        # Smoked convex optical glass projector lens
        b.add_lathe_y([
            (0.001, 0.0062),
            (rad * 0.45, 0.0058),
            (rad - 0.014, 0.0042),
        ], center=(ex, TY, ez), segs=40, mat_key='optical_lens', cap_start=True, smooth=True)
        # Segmented luminous calibration arcs inside bezel
        b.add_arc_band_e(rad - 0.009, 0.0054, 0.0026, 0.0014,
                         [(12, 78), (102, 168), (192, 258), (282, 348)],
                         center=(ex, TY, ez), segs_full=64, mat_key=accent_key)

    return b.build_object()


# ===========================================================================
# 4. Build High-Poly Dealer Casino Hardware, Cup Holders, Whiskey & Scoreboard
# ===========================================================================
def build_dealer_and_rail_hardware():
    b = EngineMeshBuilder('BC_DEALER_HARDWARE')

    # --- A. Recessed 8-Channel Brushed-Brass Dealer Chip & Plaque Float (`u = -0.31, v = 0.00`) ---
    fx, fz = TX - 0.310, TZ
    fw, fl = 0.212, 0.468
    # Outer beveled brushed champagne-bronze flange & inner charcoal tray bed
    b.add_rounded_box_e(fw, 0.012, fl, center=(fx, TY + 0.005, fz), corner_r=0.014, bevel_y=0.003, mat_key='bronze', segs_corner=5)
    b.add_rounded_box_e(fw - 0.024, 0.010, fl - 0.024, center=(fx, TY + 0.007, fz), corner_r=0.010, bevel_y=0.002, mat_key='black_ceramic', segs_corner=4)
    # Longitudinal divider ribs creating 6 outer chip racks + central VIP plaque well
    for z_div in (-0.216, -0.162, -0.108, -0.054, 0.054, 0.108, 0.162, 0.216):
        b.add_rounded_box_e(fw - 0.032, 0.015, 0.0055, center=(fx, TY + 0.011, fz + z_div),
                            corner_r=0.0015, bevel_y=0.0012, mat_key='bronze', segs_corner=2)
    # Central brushed-brass locking spine & twin security cylinder locks
    b.add_rounded_box_e(0.012, 0.018, fl - 0.020, center=(fx - 0.088, TY + 0.012, fz), corner_r=0.003, bevel_y=0.002, mat_key='gunmetal', segs_corner=2)
    for lz in (-0.19, 0.19):
        b.add_lathe_y([(0.001, 0.022), (0.0075, 0.022), (0.0075, 0.015)], center=(fx - 0.088, TY, fz + lz), segs=18, mat_key='chrome', cap_start=True)

    # Populate the 6 chip channels with horizontal-stacked 43mm clay chips standing on edge (`realistic casino float!`)
    channel_specs = [
        (-0.189, 'chip_obsidian', 16),
        (-0.135, 'chip_oxblood',  18),
        (-0.081, 'chip_sapphire', 17),
        ( 0.081, 'chip_sapphire', 18),
        ( 0.135, 'chip_oxblood',  15),
        ( 0.189, 'chip_ivory',    14),
    ]
    for (zc_off, cmat, count) in channel_specs:
        for idx in range(count):
            # Chips stand vertically on edge along X inside each trough!
            cx_i = (fx - 0.062) + idx * 0.0082
            # Vertical standing disc oriented along X
            b.add_rounded_box_e(0.0034, 0.041, 0.041, center=(cx_i, TY + 0.021, fz + zc_off),
                                corner_r=0.018, bevel_y=0.001, mat_key=cmat, segs_corner=4)
            if idx % 2 == 0:
                b.add_rounded_box_e(0.0036, 0.007, 0.0415, center=(cx_i, TY + 0.021, fz + zc_off),
                                    corner_r=0.001, bevel_y=0.0005, mat_key='chip_ivory', segs_corner=2, smooth=False)

    # Populate central wide well (`z in [-0.048, +0.048]`) with two neat stacks of VIP Ceramic Plaques!
    for s_idx, (px_off, pmat, n_plq) in enumerate(((-0.032, 'plaque_jade', 5), (0.038, 'plaque_crimson', 4))):
        for k in range(n_plq):
            add_vip_plaque(b, fx + px_off, TY + 0.0122 + k * 0.0044, fz, pmat, yaw=0.015 * (k - 2))

    # --- B. Optical Electronic Smart Card Shoe (`u = -0.275, v = -0.635`, angled `26 deg`) ---
    sx, sz = TX - 0.275, TZ - 0.635
    syaw = 0.45  # angled ergonomically toward central dealing arena
    def shoe_pt(lx, ly, lz):
        cy, sy = math.cos(syaw), math.sin(syaw)
        return (sx + lx * cy + lz * sy, TY + ly, sz - lx * sy + lz * cy)

    # Sloped CNC black-ceramic base wedge + twin brushed champagne-bronze side cheek plates
    b.add_rounded_box_e(0.118, 0.024, 0.365, center=shoe_pt(0.0, 0.012, 0.0), corner_r=0.014, bevel_y=0.004, mat_key='black_ceramic', yaw=syaw, segs_corner=4)
    b.add_rounded_box_e(0.124, 0.008, 0.372, center=shoe_pt(0.0, 0.004, 0.0), corner_r=0.015, bevel_y=0.002, mat_key='bronze', yaw=syaw, segs_corner=4)
    # Rear elevated motor/optics housing (`lz = -0.11.. -0.175`)
    b.add_rounded_box_e(0.114, 0.128, 0.115, center=shoe_pt(0.0, 0.068, -0.120), corner_r=0.012, bevel_y=0.005, mat_key='black_ceramic', yaw=syaw, segs_corner=4)
    # Side sculpted cheek rails sloping down toward front dealing mouth (`+lz`)
    for side in (-1.0, 1.0):
        b.add_rounded_box_e(0.012, 0.072, 0.330, center=shoe_pt(side * 0.054, 0.056, 0.010),
                            corner_r=0.004, bevel_y=0.003, mat_key='gunmetal', yaw=syaw, pitch=0.22, segs_corner=3)
        b.add_rounded_box_e(0.004, 0.042, 0.295, center=shoe_pt(side * 0.061, 0.054, 0.012),
                            corner_r=0.002, bevel_y=0.001, mat_key='bronze', yaw=syaw, pitch=0.22, segs_corner=2)
        # Knurled brass thumb-fasteners on cheek plate
        for kz in (-0.09, 0.08):
            b.add_lathe_y([(0.001, 0.006), (0.007, 0.006), (0.007, 0.0)],
                          center=shoe_pt(side * 0.063, 0.052 - kz * 0.20, kz), segs=16, mat_key='bronze', cap_start=True, pitch=math.pi * 0.5, yaw=syaw + math.pi * 0.5)

    # Visible slanted 6-deck stack of black-and-gold cyber playing cards inside the shoe!
    for c_i in range(22):
        frac = c_i / 21.0
        cz_l = -0.045 + frac * 0.165
        cy_l = 0.068 - frac * 0.032
        b.add_rounded_box_e(0.088, 0.0018, 0.063, center=shoe_pt(0.0, cy_l, cz_l),
                            corner_r=0.004, bevel_y=0.0003, mat_key='bronze' if c_i % 5 == 0 else 'card_stock',
                            yaw=syaw, pitch=0.58, segs_corner=2, smooth=False)

    # Weighted solid-brass roller sled pressing the card stack + twin chrome guide rods
    b.add_rounded_box_e(0.090, 0.026, 0.036, center=shoe_pt(0.0, 0.078, -0.058),
                        corner_r=0.005, bevel_y=0.003, mat_key='bronze', yaw=syaw, pitch=0.58, segs_corner=3)
    for rx_s in (-0.036, 0.036):
        b.add_tube_path_e([shoe_pt(rx_s, 0.088, -0.075), shoe_pt(rx_s, 0.038, 0.148)], radius=0.0028, segs=10, mat_key='chrome')

    # Front precision optical card-exit gate + glowing cyan laser scanner bar + card peeking out!
    b.add_rounded_box_e(0.116, 0.034, 0.042, center=shoe_pt(0.0, 0.026, 0.162), corner_r=0.008, bevel_y=0.003, mat_key='bronze', yaw=syaw, segs_corner=3)
    b.add_rounded_box_e(0.092, 0.0035, 0.008, center=shoe_pt(0.0, 0.023, 0.183), corner_r=0.001, bevel_y=0.0005, mat_key='cyan_slit', yaw=syaw, segs_corner=2)
    b.add_rounded_box_e(0.086, 0.0015, 0.055, center=shoe_pt(0.0, 0.019, 0.192), corner_r=0.004, bevel_y=0.0003, mat_key='card_stock', yaw=syaw, pitch=0.14, segs_corner=3)

    # Tinted Smoked-Acrylic Hinged Cover Hood over the shoe channel
    b.add_rounded_box_e(0.104, 0.006, 0.275, center=shoe_pt(0.0, 0.086, 0.022),
                        corner_r=0.010, bevel_y=0.0015, mat_key='smoked_acrylic', yaw=syaw, pitch=0.22, segs_corner=4)

    # --- C. Smoked-Acrylic Discard Card Rack & Solid Cast-Brass Drop Slot (`u = -0.265, v = +0.585`) ---
    dx, dz = TX - 0.265, TZ + 0.585
    dyaw = -0.38
    def disc_pt(lx, ly, lz):
        cy, sy = math.cos(dyaw), math.sin(dyaw)
        return (dx + lx * cy + lz * sy, TY + ly, dz - lx * sy + lz * cy)

    b.add_rounded_box_e(0.112, 0.014, 0.082, center=disc_pt(0.0, 0.007, 0.0), corner_r=0.010, bevel_y=0.002, mat_key='bronze', yaw=dyaw, segs_corner=4)
    for sz_w in (-0.033, 0.033):
        for sx_l in (-0.032, 0.032):
            # Twin smoked-acrylic side walls with central finger gap between -0.032 and +0.032!
            b.add_rounded_box_e(0.034, 0.096, 0.006, center=disc_pt(sx_l, 0.058, sz_w), corner_r=0.003, bevel_y=0.0015, mat_key='smoked_acrylic', yaw=dyaw, segs_corner=3)
    b.add_rounded_box_e(0.006, 0.096, 0.072, center=disc_pt(-0.048, 0.058, 0.0), corner_r=0.003, bevel_y=0.0015, mat_key='bronze', yaw=dyaw, segs_corner=3)
    # Stack of 14 burned/dealt cards resting neatly inside discard tray
    for k in range(14):
        b.add_rounded_box_e(0.088, 0.0016, 0.062, center=disc_pt(0.001 * math.sin(k * 1.7), 0.016 + k * 0.0022, 0.0),
                            corner_r=0.004, bevel_y=0.0003, mat_key='bronze' if k == 13 else 'card_stock', yaw=dyaw + 0.015 * math.cos(k), segs_corner=3)

    # Flush Cast-Brass Bill / Plaque Drop Slot Bezel + Security Paddle (`u = -0.205, v = +0.385`)
    bx_s, bz_s = TX - 0.205, TZ + 0.385
    b.add_rounded_box_e(0.054, 0.005, 0.084, center=(bx_s, TY + 0.0025, bz_s), corner_r=0.008, bevel_y=0.0012, mat_key='bronze', segs_corner=4)
    b.add_rounded_box_e(0.014, 0.006, 0.058, center=(bx_s, TY + 0.0030, bz_s), corner_r=0.002, bevel_y=0.0005, mat_key='black_ceramic', segs_corner=2)
    # Brass push paddle resting beside drop slot
    b.add_rounded_box_e(0.026, 0.006, 0.072, center=(bx_s - 0.048, TY + 0.003, bz_s + 0.02), corner_r=0.005, bevel_y=0.001, mat_key='bronze', yaw=0.18, segs_corner=3)
    b.add_lathe_y([(0.001, 0.026), (0.009, 0.024), (0.006, 0.005)], center=(bx_s - 0.048, TY + 0.004, bz_s - 0.005), segs=20, mat_key='bronze', cap_start=True)

    # --- D. 5 High-Poly Lathed Spun-Brass Cup Wells + Cut-Crystal Whiskey Glass (`y = 1.050 m` on leather rail) ---
    coaster_spots = [(0.56, -0.58), (0.56, 0.0), (0.56, 0.58), (-0.56, -0.45), (-0.56, 0.45)]
    y_rail = 0.24 + 0.810  # 1.050 m top of quilted oxblood armrest
    for idx_c, (dx_c, dz_c) in enumerate(coaster_spots):
        cx_c, cz_c = TX + dx_c, TZ + dz_c
        # Rolled spun-brass outer bezel + recessed dark interior cup
        b.add_lathe_y([
            (0.046, 0.002),
            (0.048, 0.009),
            (0.045, 0.015),
            (0.038, 0.015),
            (0.036, 0.004),
        ], center=(cx_c, y_rail, cz_c), segs=36, mat_key='bronze', smooth=True)
        b.add_lathe_y([
            (0.002, 0.0045),
            (0.0355, 0.0045),
            (0.0355, 0.012),
        ], center=(cx_c, y_rail, cz_c), segs=32, mat_key='black_ceramic', cap_start=True, smooth=True)

        # Place a luxury cut-crystal Old Fashioned whiskey rocks glass in the middle East guest coaster!
        if idx_c == 1:
            gy = y_rail + 0.005
            b.add_lathe_y([
                (0.002, 0.0),
                (0.032, 0.0),
                (0.035, 0.086),
                (0.0335, 0.088),
                (0.0305, 0.016),
                (0.002, 0.016),
            ], center=(cx_c, gy, cz_c), segs=24, mat_key='crystal_glass', cap_start=True, cap_end=True, smooth=False)
            # Single-malt amber whiskey liquid + spherical crystal ice ball
            b.add_lathe_y([
                (0.002, 0.017),
                (0.0298, 0.017),
                (0.0312, 0.048),
                (0.024, 0.049),
                (0.002, 0.0475),
            ], center=(cx_c, gy, cz_c), segs=24, mat_key='whiskey_amber', cap_start=True, cap_end=True, smooth=True)
            b.add_lathe_y([
                (0.001, 0.024),
                (0.015, 0.031),
                (0.019, 0.042),
                (0.015, 0.053),
                (0.001, 0.059),
            ], center=(cx_c + 0.002, gy, cz_c - 0.002), segs=20, mat_key='crystal_glass', cap_start=True, cap_end=True, smooth=True)

    # --- E. East Hall-Facing Apron OLED Bead-Road Scoreboard (`x = TX + 0.626, y = 0.900, z = TZ`) ---
    rx = TX + 0.624
    ry = 0.902
    rz = TZ
    # Anodized black-ceramic & champagne-bronze machined bezel housing facing +X (toward main hall!)
    b.add_rounded_box_e(0.022, 0.088, 0.368, center=(rx - 0.006, ry, rz), corner_r=0.006, bevel_y=0.004, mat_key='black_ceramic', segs_corner=3)
    b.add_rounded_box_e(0.010, 0.080, 0.358, center=(rx + 0.004, ry, rz), corner_r=0.005, bevel_y=0.002, mat_key='bronze', segs_corner=3)
    # OLED display quad facing +X (`u` runs North->South: `z` from `rz + 0.172` to `rz - 0.172`? Wait: viewer at +X looking -X has RIGHT = -Z (North) and LEFT = +Z (South)!)
    # Check: viewer at (+X) looking (-1, 0, 0), up = (0, 1, 0) -> right = forward x up = (-1,0,0) x (0,1,0) = (0, 0, -1)!
    # So screen LEFT is +Z (`rz + 0.172`) and screen RIGHT is -Z (`rz - 0.172`)!
    sx_f = rx + 0.0095
    hh, hw = 0.035, 0.172
    b.add_face_e(
        [
            (sx_f, ry - hh, rz + hw),  # bottom-left -> Blender UV (0, 0)
            (sx_f, ry - hh, rz - hw),  # bottom-right -> Blender UV (1, 0)
            (sx_f, ry + hh, rz - hw),  # top-right -> Blender UV (1, 1)
            (sx_f, ry + hh, rz + hw),  # top-left -> Blender UV (0, 1)
        ],
        mat_key='scoreboard',
        uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        smooth=False,
    )

    return b.build_object()


# ===========================================================================
# 5. Build High-Poly VIP Player Chip Stacks, Plaques & Commission Puck
# ===========================================================================
def build_player_bets():
    b = EngineMeshBuilder('BC_PLAYER_BETS')
    rng = np.random.default_rng(9902)

    def add_stack(u: float, v: float, colors: list[str]):
        for i, cmat in enumerate(colors):
            jx = float(rng.uniform(-0.0012, 0.0012)) if i > 0 else 0.0
            jz = float(rng.uniform(-0.0012, 0.0012)) if i > 0 else 0.0
            rot = float(rng.uniform(0.0, math.tau))
            add_casino_chip(b, TX + u + jx, TY + 0.0005 + i * 0.00345, TZ + v + jz, cmat, rot_yaw=rot)

    # Seat 1 (East-North): heavy PUNTO bet (2 stacks + 2 VIP Jade Plaques!)
    add_stack(0.372, -0.44, ['chip_obsidian', 'chip_obsidian', 'chip_sapphire', 'chip_sapphire', 'chip_sapphire', 'chip_ivory'])
    add_stack(0.368, -0.38, ['chip_sapphire', 'chip_sapphire', 'chip_ivory'])
    add_vip_plaque(b, TX + 0.372, TY + 0.0005, TZ - 0.29, 'plaque_jade', yaw=0.08)
    add_vip_plaque(b, TX + 0.375, TY + 0.0048, TZ - 0.286, 'plaque_jade', yaw=-0.05)

    # Seat 2 (East-South): BANCO high-roller stack + Crimson VIP Plaque + P-Pair side bet
    add_stack(0.285, 0.35, ['chip_obsidian', 'chip_oxblood', 'chip_oxblood', 'chip_oxblood', 'chip_oxblood', 'chip_ivory', 'chip_ivory'])
    add_vip_plaque(b, TX + 0.285, TY + 0.0005, TZ + 0.45, 'plaque_crimson', yaw=-0.12)
    add_stack(0.179, -0.31, ['chip_sapphire', 'chip_ivory', 'chip_ivory'])

    # Seat 3 (North End) & Egalite Tie bet
    add_stack(0.04, -0.86, ['chip_sapphire', 'chip_sapphire', 'chip_sapphire', 'chip_ivory'])
    add_stack(0.179, 0.00, ['chip_obsidian', 'chip_ivory'])

    # Turned Brushed-Bronze & Black-Onyx Dealer Marker Puck (`u = +0.10, v = -0.49`)
    px, pz = TX + 0.095, TZ - 0.505
    b.add_lathe_y([
        (0.002, 0.0005),
        (0.032, 0.0005),
        (0.034, 0.003),
        (0.034, 0.011),
        (0.031, 0.014),
        (0.022, 0.014),
    ], center=(px, TY, pz), segs=36, mat_key='bronze', cap_start=True, smooth=True)
    b.add_lathe_y([
        (0.001, 0.0145),
        (0.023, 0.0145),
        (0.023, 0.0125),
    ], center=(px, TY, pz), segs=32, mat_key='black_ceramic', cap_start=True, smooth=False)

    return b.build_object()


# ===========================================================================
# 6. Build Multi-Layer 3D Animated Holographic Assemblies (Local Origin Pivots!)
# ===========================================================================
def add_3d_spade_pip(b: EngineMeshBuilder, cx: float, cy: float, z_depth: float, scale: float, wire_mat: str):
    """Sculpted 3D extruded Spade emblem on BOTH front (+z) and back (-z) of a holographic card."""
    pts_2d = []
    # Sample excluding exact cusp t=0/pi or use finer smooth spacing
    for i in range(36):
        t = math.tau * (i + 0.5) / 36.0
        x = 0.76 * (math.sin(t) ** 3)
        y = 0.62 * math.cos(t) - 0.25 * math.cos(2 * t) - 0.09 * math.cos(3 * t) - 0.03 * math.cos(4 * t)
        pts_2d.append((cx + x * scale, cy - y * scale + 0.12 * scale))
    r_w = 0.0011 * max(0.60, min(1.35, scale / 0.022))
    for sz in (-z_depth, z_depth):
        b.add_tube_path_e([(px, py, sz) for (px, py) in pts_2d], radius=r_w, segs=6, mat_key=wire_mat, closed=True)
        b.add_tube_path_e([
            (cx - 0.06 * scale, cy - 0.22 * scale, sz),
            (cx - 0.22 * scale, cy - 0.68 * scale, sz),
            (cx + 0.22 * scale, cy - 0.68 * scale, sz),
            (cx + 0.06 * scale, cy - 0.22 * scale, sz),
        ], radius=r_w * 0.9, segs=6, mat_key=wire_mat, closed=False)


def add_3d_diamond_pip(b: EngineMeshBuilder, cx: float, cy: float, z_depth: float, scale: float, wire_mat: str):
    """Sculpted 3D faceted octahedral Diamond emblem on front & back of a holographic card."""
    for sz in (-z_depth, z_depth):
        pts = [
            (cx, cy + 0.85 * scale, sz),
            (cx + 0.58 * scale, cy, sz),
            (cx, cy - 0.85 * scale, sz),
            (cx - 0.58 * scale, cy, sz),
        ]
        b.add_tube_path_e(pts, radius=0.0012 * max(0.60, min(1.35, scale / 0.022)), segs=6, mat_key=wire_mat, closed=True)
        b.add_tube_path_e([(cx, cy + 0.52 * scale, sz * 1.18), (cx, cy - 0.52 * scale, sz * 1.18)], radius=0.0009, segs=6, mat_key='holo_wire_gold')
        b.add_tube_path_e([(cx - 0.36 * scale, cy, sz * 1.18), (cx + 0.36 * scale, cy, sz * 1.18)], radius=0.0009, segs=6, mat_key='holo_wire_gold')


GLYPH_STROKES = {
    'A': [[(-0.38, -0.50), (0.0, 0.50), (0.38, -0.50)], [(-0.23, -0.10), (0.23, -0.10)]],
    '8': [
        [(0.32 * math.cos(a), 0.24 + 0.23 * math.sin(a)) for a in np.linspace(0, math.tau, 17)],
        [(0.35 * math.cos(a), -0.24 + 0.25 * math.sin(a)) for a in np.linspace(0, math.tau, 17)],
    ],
    'K': [[(-0.32, -0.50), (-0.32, 0.50)], [(0.34, 0.48), (-0.28, 0.02), (0.36, -0.48)]],
    '7': [[(-0.36, 0.48), (0.36, 0.48), (-0.10, -0.48)]],
    '9': [
        [(0.33 * math.cos(a), 0.21 + 0.26 * math.sin(a)) for a in np.linspace(0, math.tau, 17)],
        [(0.33, 0.22), (0.33, -0.18), (0.22, -0.40), (0.02, -0.50), (-0.24, -0.42)],
    ],
}


def add_3d_glyph(b: EngineMeshBuilder, ch: str, cx: float, cy: float, z_off: float, w: float, h: float, radius: float, mat_key: str):
    # With card/badge rotated by yaw = +pi/2 (facing +X hall viewer), local +X maps to -Z (screen-RIGHT)!
    for stroke in GLYPH_STROKES[ch]:
        pts = [(cx + u * w, cy + v * h, z_off) for (u, v) in stroke]
        b.add_tube_path_e(pts, radius=radius, segs=8, mat_key=mat_key, closed=False)


def build_holo_card(name: str, rank: str, suit: str, wire_mat: str, field_mat: str, world_pos_e, rot_euler_e):
    """Multi-layer 3D holographic playing card (`114 x 166 x 7.6 mm`) centered at local (0,0,0).
    Card face normal is local +Z / -Z (symmetric double-sided 3D relief!).
    """
    b = EngineMeshBuilder(name)
    hw, hh = 0.057, 0.083
    cr = 0.009

    def card_loop(inset: float, z_plane: float):
        pts = []
        w_i, h_i = hw - inset, hh - inset
        r_i = max(0.002, cr - inset * 0.5)
        for sx, sy, a0 in ((1, 1, 0.0), (-1, 1, math.pi * 0.5), (-1, -1, math.pi), (1, -1, math.pi * 1.5)):
            for s in range(5):
                ang = a0 + (math.pi * 0.5) * (s / 4)
                pts.append((sx * (w_i - r_i) + r_i * math.cos(ang), sy * (h_i - r_i) + r_i * math.sin(ang), z_plane))
        return pts

    # Layer 1: Primary 3D chamfered wireframe rim + front & rear spectral depth-echo frames (`z = 0, ±3.2 mm`)
    b.add_tube_path_e(card_loop(0.0, 0.0), radius=0.0016, segs=8, mat_key=wire_mat, closed=True)
    for z_echo in (-0.0032, 0.0032):
        b.add_tube_path_e(card_loop(0.0045, z_echo), radius=0.0008, segs=6, mat_key=wire_mat, closed=True)
        # 4 Cyber Corner Telemetry L-Brackets
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                b.add_tube_path_e([
                    (sx * (hw + 0.004), sy * (hh - 0.020), z_echo * 1.15),
                    (sx * (hw + 0.004), sy * (hh + 0.004), z_echo * 1.15),
                    (sx * (hw - 0.020), sy * (hh + 0.004), z_echo * 1.15),
                ], radius=0.0010, segs=6, mat_key='holo_wire_gold')

    # Layer 2: Translucent Scan-Field Core Quad (`UV [0..1]`, bound to custom WGSL scanline + point-cloud shader!)
    iw, ih = hw - 0.003, hh - 0.003
    b.add_face_e(
        [(-iw, -ih, 0.0), (iw, -ih, 0.0), (iw, ih, 0.0), (-iw, ih, 0.0)],
        mat_key=field_mat,
        uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        smooth=False,
    )

    # Layer 3: Sculpted 3D Corner Ranks & Suit Pips floating `±2.4 mm` proud on BOTH faces!
    for sz in (-0.0024, 0.0024):
        add_3d_glyph(b, rank, -hw + 0.015, hh - 0.020, sz, 0.014, 0.018, 0.0012, wire_mat)
        add_3d_glyph(b, rank, hw - 0.015, -hh + 0.020, sz, 0.014, 0.018, 0.0012, wire_mat)

    pip_fn = add_3d_spade_pip if suit == 'spade' else add_3d_diamond_pip
    if rank == 'A':
        # Giant sculpted center Ace Spade + inner cyber halo ring!
        pip_fn(b, 0.0, 0.0, 0.0028, 0.032, wire_mat)
        pts_ring = [(0.038 * math.cos(math.tau * i / 36), 0.038 * math.sin(math.tau * i / 36), 0.0020) for i in range(36)]
        b.add_tube_path_e(pts_ring, radius=0.0008, segs=6, mat_key='holo_wire_gold', closed=True)
    elif rank == '8':
        for px_p in (-0.020, 0.020):
            for py_p in (-0.045, -0.015, 0.015, 0.045):
                pip_fn(b, px_p, py_p, 0.0024, 0.0115, wire_mat)
    elif rank == 'K':
        # Royal Cyber-Crown Diamond Medallion
        pip_fn(b, 0.0, -0.006, 0.0028, 0.026, wire_mat)
        for sz in (-0.0028, 0.0028):
            b.add_tube_path_e([
                (-0.024, 0.026, sz), (-0.028, 0.048, sz), (-0.012, 0.036, sz),
                (0.0, 0.052, sz), (0.012, 0.036, sz), (0.028, 0.048, sz), (0.024, 0.026, sz), (-0.024, 0.026, sz),
            ], radius=0.0012, segs=6, mat_key='holo_wire_gold', closed=True)
    elif rank == '7':
        spots = [(-0.020, 0.044), (0.020, 0.044), (0.0, 0.022), (-0.020, 0.0), (0.020, 0.0), (-0.020, -0.042), (0.020, -0.042)]
        for px_p, py_p in spots:
            pip_fn(b, px_p, py_p, 0.0024, 0.0115, wire_mat)

    return b.build_object(world_pos_e=world_pos_e, rot_euler_e=rot_euler_e)


def build_holo_projector_fan(name: str, world_pos_e, scale_xz=1.0, height_m=0.125):
    """12-petal coaxial curved volumetric projector beam curtain (`UV v=0` at aperture -> `v=1` at top)."""
    b = EngineMeshBuilder(name)
    mi = b.mat_idx('holo_beam_fan')
    for k in range(12):
        theta = (k + 0.18 * math.sin(k * 2.3)) * math.tau / 12.0
        h_p = height_m * (0.88 + 0.12 * ((k * 3) % 4) / 3.0)
        r_top = (0.048 + 0.008 * (k % 3)) * scale_xz
        span = math.radians(20.0 if k % 2 == 0 else 14.0)
        rows_v = []
        rows_uv = []
        for t in (0.0, 0.16, 0.44, 0.74, 1.0):
            r_cur = 0.010 * scale_xz + (r_top - 0.010 * scale_xz) * t
            row = []
            ruv = []
            for u in (0.0, 0.25, 0.50, 0.75, 1.0):
                ang = theta + span * (u - 0.5) + 0.04 * t
                px = r_cur * math.cos(ang)
                pz = -r_cur * math.sin(ang)
                py = h_p * t
                row.append(b.bm.verts.new(e2b(px, py, pz)))
                ruv.append((u, t))
            rows_v.append(row)
            rows_uv.append(ruv)
        for r_i in range(len(rows_v) - 1):
            for c_i in range(4):
                try:
                    f = b.bm.faces.new((rows_v[r_i][c_i], rows_v[r_i][c_i + 1], rows_v[r_i + 1][c_i + 1], rows_v[r_i + 1][c_i]))
                    f.material_index = mi
                    f.smooth = True
                    for lp, uv_c in zip(f.loops, (rows_uv[r_i][c_i], rows_uv[r_i][c_i + 1], rows_uv[r_i + 1][c_i + 1], rows_uv[r_i + 1][c_i])):
                        lp[b.uv_layer].uv = uv_c
                except ValueError:
                    pass
    return b.build_object(world_pos_e=world_pos_e)


def build_holo_crown_assemblies():
    """Three counter-rotating 3D volumetric holographic assemblies above the central Crown aperture (`v = 0`).
    ZERO closed cylinders — pure broken-arc optical telemetry rings, levitating holo-plaques & faceted sapphire gem!
    """
    cx, cz = TX - 0.010, TZ

    # 1. Outer Broken-Arc Telemetry Ring (`BC_HOLO_CROWN_OUTER`, Ø 256 mm at y = TY + 0.235)
    b_out = EngineMeshBuilder('BC_HOLO_CROWN_OUTER')
    b_out.add_arc_band_e(0.128, 0.0, 0.0042, 0.0055, [(4, 76), (94, 166), (184, 256), (274, 346)], segs_full=96, mat_key='holo_wire_cyan')
    b_out.add_arc_band_e(0.122, 0.018, 0.0024, 0.0030, [(k * 30 + 3, k * 30 + 21) for k in range(12)], segs_full=96, mat_key='holo_wire_gold')
    b_out.add_arc_band_e(0.122, -0.018, 0.0024, 0.0030, [(k * 45 + 6, k * 45 + 34) for k in range(8)], segs_full=96, mat_key='holo_wire_cyan')
    # 16 vertical floating micro-tick stadia bars (non-connected airy 3D reticle!)
    for k in range(16):
        ang = math.tau * k / 16.0
        rx, rz = 0.132 * math.cos(ang), -0.132 * math.sin(ang)
        hh = 0.022 if k % 4 == 0 else 0.011
        b_out.add_tube_path_e([(rx, -hh, rz), (rx, hh, rz)], radius=0.0011, segs=6,
                              mat_key='holo_wire_gold' if k % 4 == 0 else 'holo_wire_cyan')
    obj_out = b_out.build_object(world_pos_e=(cx, TY + 0.245, cz))

    # 2. Inner Tilted Gimbal Gyro + 4 Orbiting 3D Holographic VIP Plaques (`BC_HOLO_CROWN_INNER`)
    b_in = EngineMeshBuilder('BC_HOLO_CROWN_INNER')
    b_in.add_arc_band_e(0.088, 0.0, 0.0035, 0.0042, [(8, 168), (188, 348)], segs_full=84, mat_key='holo_wire_gold', tilt_x=0.34)
    b_in.add_arc_band_e(0.080, 0.0, 0.0028, 0.0034, [(22, 142), (202, 322)], segs_full=84, mat_key='holo_wire_coral', tilt_z=-0.38)
    # 4 Orbiting translucent holographic plaques (`42 x 26 mm` wireframe + scan core)
    for k in range(4):
        ang = math.tau * k / 4.0 + 0.35
        px, pz = 0.096 * math.cos(ang), -0.096 * math.sin(ang)
        py = 0.018 * math.sin(k * 1.57)
        wmat = 'holo_wire_cyan' if k % 2 == 0 else 'holo_wire_coral'
        fmat = 'holo_field_cyan' if k % 2 == 0 else 'holo_field_coral'
        b_in.add_rounded_box_e(0.003, 0.026, 0.044, center=(px, py, pz), corner_r=0.004, bevel_y=0.001, mat_key=fmat, yaw=-ang, pitch=0.22, segs_corner=3)
        b_in.add_arc_band_e(0.012, py, 0.0016, 0.0016, [(0, 355)], center=(px, 0.0, pz), segs_full=24, mat_key=wmat)
    obj_in = b_in.build_object(world_pos_e=(cx, TY + 0.245, cz))

    # 3. Central Faceted 3D Black-Sapphire Gem & Crown Spire (`BC_HOLO_CROWN_CORE`)
    b_core = EngineMeshBuilder('BC_HOLO_CROWN_CORE')
    # Translucent inner faceted sapphire bipyramid core
    b_core.add_lathe_y([
        (0.001, -0.068),
        (0.028, -0.018),
        (0.042, 0.008),
        (0.026, 0.042),
        (0.001, 0.078),
    ], segs=8, mat_key='holo_field_cyan', cap_start=True, cap_end=True, smooth=False)
    # Crisp 3D wireframe crown ribs around the 8-faceted gem
    for k in range(8):
        ang = math.tau * k / 8.0
        ca, sa = math.cos(ang), -math.sin(ang)
        pts = [
            (0.0, -0.072, 0.0),
            (0.030 * ca, -0.018, 0.030 * sa),
            (0.045 * ca, 0.008, 0.045 * sa),
            (0.028 * ca, 0.044, 0.028 * sa),
            (0.0, 0.082, 0.0),
        ]
        b_core.add_tube_path_e(pts, radius=0.0012, segs=6, mat_key='holo_wire_cyan' if k % 2 == 0 else 'holo_wire_gold')
    b_core.add_arc_band_e(0.046, 0.008, 0.0022, 0.0022, [(0, 358)], segs_full=48, mat_key='holo_wire_gold')
    obj_core = b_core.build_object(world_pos_e=(cx, TY + 0.255, cz))

    return [obj_out, obj_in, obj_core]


def build_holo_score_badge(name: str, digit: str, wire_mat: str, world_pos_e):
    """Floating 3D vector numeral (`9` or `7`) + segmented halo bracket facing +X (toward main hall!)."""
    b = EngineMeshBuilder(name)
    # Build in local XY then face +X (`yaw = +pi/2` puts local +Z -> +X, local +X -> -Z North!)
    add_3d_glyph(b, digit, 0.0, 0.0, 0.0, 0.032, 0.046, 0.0024, wire_mat)
    # Twin depth echo stroke
    add_3d_glyph(b, digit, 0.0, 0.0, -0.005, 0.032, 0.046, 0.0011, 'holo_wire_gold')
    # Segmented bracket arcs around numeral
    for sx in (-1.0, 1.0):
        pts = [(sx * (0.034 + 0.008 * math.cos(a)), 0.038 * math.sin(a), 0.0) for a in np.linspace(-1.05, 1.05, 11)]
        b.add_tube_path_e(pts, radius=0.0013, segs=6, mat_key='holo_wire_gold')
    return b.build_object(world_pos_e=world_pos_e, rot_euler_e=(0.0, math.pi * 0.5, 0.0))


# ===========================================================================
# 6B. Build Rearranged Casino Salon Seating, Curved VIP Cocktail Lounge Alcoves
#     & Central Sunburst Champagne Credenza (`BC_CASINO_LOUNGE_SEATING`)
# ===========================================================================
def add_tumbler_with_ice(b: EngineMeshBuilder, gx: float, gy: float, gz: float, scale=1.0):
    """High-poly faceted crystal whiskey tumbler with amber single-malt & ice sphere."""
    b.add_lathe_y([
        (0.002 * scale, 0.000),
        (0.031 * scale, 0.000),
        (0.033 * scale, 0.004 * scale),
        (0.036 * scale, 0.072 * scale),
        (0.0345 * scale, 0.072 * scale),
        (0.0315 * scale, 0.014 * scale),
        (0.002 * scale, 0.014 * scale),
    ], center=(gx, gy, gz), segs=28, mat_key='crystal_glass', cap_start=True, cap_end=True, smooth=True)
    b.add_lathe_y([
        (0.001 * scale, 0.015 * scale),
        (0.031 * scale, 0.015 * scale),
        (0.0325 * scale, 0.044 * scale),
        (0.001 * scale, 0.044 * scale),
    ], center=(gx, gy, gz), segs=24, mat_key='whiskey_amber', cap_start=True, cap_end=True, smooth=True)
    b.add_lathe_y([
        (0.001 * scale, 0.021 * scale),
        (0.013 * scale, 0.025 * scale),
        (0.017 * scale, 0.036 * scale),
        (0.013 * scale, 0.047 * scale),
        (0.001 * scale, 0.051 * scale),
    ], center=(gx + 0.002 * scale, gy, gz - 0.002 * scale), segs=18, mat_key='crystal_glass', cap_start=True, cap_end=True, smooth=True)


def add_cordless_crystal_lamp(b: EngineMeshBuilder, lx: float, ly: float, lz: float):
    """20-flute warm-amber cordless Art-Deco crystal table lamp (`total h = 0.252 m`)."""
    # Stepped brushed-bronze circular foot & stem
    b.add_lathe_y([
        (0.002, 0.000),
        (0.058, 0.000),
        (0.060, 0.008),
        (0.052, 0.015),
        (0.018, 0.022),
        (0.013, 0.088),
        (0.044, 0.096),
        (0.048, 0.104),
        (0.002, 0.104),
    ], center=(lx, ly, lz), segs=32, mat_key='bronze', cap_start=True, cap_end=True, smooth=True)
    # 20-flute glowing warm-amber cut-crystal lantern drum (`y = 0.104 .. 0.222`)
    n_flutes = 20
    rings = []
    for yl, r_mul in ((0.104, 0.96), (0.112, 1.00), (0.214, 1.00), (0.222, 0.95)):
        ring = []
        for i in range(n_flutes * 2):
            ang = math.tau * i / (n_flutes * 2)
            r = (0.048 if i % 2 == 0 else 0.0435) * r_mul
            ring.append((lx + r * math.cos(ang), ly + yl, lz - r * math.sin(ang)))
        rings.append(ring)
    b.add_loft_e(rings, 'warm_lamp_crystal', cap_start=True, cap_end=True, smooth=False)
    # Conical brushed-bronze top glare shield & finial (`y = 0.220 .. 0.252`)
    b.add_lathe_y([
        (0.002, 0.220),
        (0.054, 0.220),
        (0.056, 0.226),
        (0.022, 0.242),
        (0.008, 0.246),
        (0.011, 0.251),
        (0.001, 0.253),
    ], center=(lx, ly, lz), segs=32, mat_key='bronze', cap_start=True, cap_end=True, smooth=True)


def add_sculpted_casino_barrel_chair(b: EngineMeshBuilder, cx: float, cz: float, yaw_rad: float, y0: float = CARPET_Y):
    """High-poly Art-Deco 9-channel tufted barrel casino & club chair.
    Scale standard (`SCALE_STANDARD.md`):
      - Local `-X` is FRONT (facing the gaming/cocktail table when `yaw_rad = 0`);
      - Local `+X` is BACK (curved bronze-belted rear shell facing the main hall);
      - Seat height above carpet = `0.456 m` (`world Y = 0.706 m`);
      - Total height above carpet = `0.834 m` (`world Y = 1.084 m`), width = `0.52 m`, depth = `0.51 m`.
    """
    def xf(lx: float, ly: float, lz: float):
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        return (cx + lx * cy + lz * sy, y0 + ly, cz - lx * sy + lz * cy)

    # 1. Four splayed tapered champagne-bronze legs with dark-bronze sockets & brass glides
    leg_mounts = [
        (-0.175, -0.175, -0.205, -0.205),
        (-0.175,  0.175, -0.205,  0.205),
        ( 0.170, -0.180,  0.212, -0.212),
        ( 0.170,  0.180,  0.212,  0.212),
    ]
    for (tx_l, tz_l, bx_l, bz_l) in leg_mounts:
        p_bot = xf(bx_l, 0.000, bz_l)
        p_fer = xf(bx_l * 0.96 + tx_l * 0.04, 0.036, bz_l * 0.96 + tz_l * 0.04)
        p_top = xf(tx_l, 0.378, tz_l)
        b.add_tube_path_e([p_bot, p_fer], radius=0.0135, segs=12, mat_key='bronze', cap_ends=True)
        b.add_tube_path_e([p_fer, p_top], radius=0.0155, segs=12, mat_key='dark_bronze', cap_ends=True)

    # Cross X-stretcher with central bronzehub ring at y = 0.165 m
    b.add_tube_path_e([xf(-0.193, 0.165, -0.193), xf(0.196, 0.165, 0.196)], radius=0.0085, segs=10, mat_key='bronze')
    b.add_tube_path_e([xf(-0.193, 0.165,  0.193), xf(0.196, 0.165, -0.196)], radius=0.0085, segs=10, mat_key='bronze')
    b.add_lathe_y([(0.002, 0.153), (0.034, 0.153), (0.036, 0.165), (0.034, 0.177), (0.002, 0.177)],
                  center=xf(0.0, 0.0, 0.0), segs=20, mat_key='bronze', cap_start=True, cap_end=True)

    # 2. Under-seat brushed-bronze circular apron ring (`y = 0.368 .. 0.394`)
    b.add_lathe_y([
        (0.005, 0.368),
        (0.228, 0.368),
        (0.238, 0.382),
        (0.232, 0.396),
        (0.005, 0.396),
    ], center=xf(0.0, 0.0, 0.0), segs=36, mat_key='bronze', cap_start=True, cap_end=True, smooth=True)

    # 3. Plump Squircle Oxblood-Leather Seat Cushion (`top at y0 + 0.456 = 0.706 m`) + Perimeter Welt Piping
    n_seat = 32
    seat_rings = []
    for yl, sc in ((0.392, 0.91), (0.406, 0.99), (0.438, 1.00), (0.452, 0.94), (0.456, 0.72)):
        ring = []
        for i in range(n_seat):
            a = math.tau * i / n_seat
            ca, sa = math.cos(a), math.sin(a)
            # Subtle superellipse squircle (slightly wider at front knees)
            rx = 0.242 * sc * (abs(ca) ** 0.82) * (1.0 if ca >= 0 else -1.0)
            rz = 0.246 * sc * (abs(sa) ** 0.82) * (1.0 if sa >= 0 else -1.0)
            ring.append(xf(rx - 0.012, yl, rz))
        seat_rings.append(ring)
    b.add_loft_e(seat_rings, 'oxblood_leather', cap_start=True, cap_end=True, smooth=True)

    welt_pts = []
    for i in range(n_seat):
        a = math.tau * i / n_seat
        ca, sa = math.cos(a), math.sin(a)
        rx = 0.236 * (abs(ca) ** 0.82) * (1.0 if ca >= 0 else -1.0) - 0.012
        rz = 0.240 * (abs(sa) ** 0.82) * (1.0 if sa >= 0 else -1.0)
        welt_pts.append(xf(rx, 0.448, rz))
    b.add_tube_path_e(welt_pts, radius=0.0055, segs=8, mat_key='leather_piping', closed=True)

    # 4. Curved Horseshoe Barrel Backrest Shell (`sweeps α ∈ [-96°, +96°]` centered on `+X` back!)
    # Slopes smoothly from `h = 0.834 m` at center back (`α = 0`) down to `h = 0.648 m` swept armrests (`|α| = 96°`)
    n_arc = 25
    alphas = [math.radians(-96.0 + 192.0 * i / (n_arc - 1)) for i in range(n_arc)]

    def top_h(al: float) -> float:
        u = abs(al) / math.radians(96.0)
        return 0.834 - 0.186 * (u * u * (3.0 - 2.0 * u))

    # Build closed cross-section loft along `alphas` for the structural outer curved leather shell
    shell_sections = []
    for idx_a, al in enumerate(alphas):
        ca, sa = math.cos(al), math.sin(al)
        th = top_h(al)
        r_in = 0.206
        r_out = 0.258
        # 8-point rounded cross-section in radial-vertical plane
        prof = [
            (r_in + 0.006, 0.415),
            (r_out - 0.006, 0.415),
            (r_out, 0.435),
            (r_out + 0.004, 0.5*(0.435 + th)),
            (r_out - 0.004, th - 0.018),
            (0.5*(r_in + r_out), th),
            (r_in + 0.004, th - 0.018),
            (r_in, 0.5*(0.435 + th)),
        ]
        # Slight taper at armrest tips
        shrink = 0.90 if idx_a in (0, n_arc - 1) else 1.0
        rmid = 0.5 * (r_in + r_out)
        ymid = 0.5 * (0.415 + th)
        ring = []
        for rr, yy in prof:
            rr_s = rmid + (rr - rmid) * shrink
            yy_s = ymid + (yy - ymid) * shrink
            ring.append(xf(rr_s * ca, yy_s, rr_s * sa))
        shell_sections.append(ring)
    b.add_loft_e(shell_sections, 'oxblood_leather', cap_start=True, cap_end=True, smooth=True)

    # 5. Nine Plump Interior Vertical Channel-Tufted Leather Cushion Flutes
    n_ch = 9
    for c_i in range(n_ch):
        a0 = math.radians(-84.0 + 168.0 * (c_i + 0.08) / n_ch)
        a1 = math.radians(-84.0 + 168.0 * (c_i + 0.92) / n_ch)
        amid = 0.5 * (a0 + a1)
        th_c = top_h(amid) - 0.022
        ch_rings = []
        for v_t, puff in ((0.0, 0.25), (0.08, 0.95), (0.50, 1.00), (0.92, 0.95), (1.0, 0.25)):
            yy = 0.440 + (th_c - 0.440) * v_t
            ring = []
            # Closed 8-point pillow loop between a0 and a1 protruding inward to r = 0.178
            for s_u, r_off in (
                (0.0, 0.212), (0.25, 0.212 - 0.028 * puff), (0.50, 0.212 - 0.034 * puff),
                (0.75, 0.212 - 0.028 * puff), (1.0, 0.212), (0.75, 0.216), (0.50, 0.218), (0.25, 0.216)
            ):
                aa = a0 + (a1 - a0) * s_u
                ring.append(xf(r_off * math.cos(aa), yy, r_off * math.sin(aa)))
            ch_rings.append(ring)
        b.add_loft_e(ch_rings, 'oxblood_leather', cap_start=True, cap_end=True, smooth=True)

    # 6. Exterior Curved Brushed-Champagne-Bronze Belt Band & Vertical Rear Spine Clasp (Hall-facing back detail!)
    belt_pts = [xf(0.264 * math.cos(al), 0.595 + 0.035 * math.cos(al), 0.264 * math.sin(al)) for al in alphas[2:-2]]
    b.add_tube_path_e(belt_pts, radius=0.0095, segs=10, mat_key='bronze', cap_ends=True)
    crest_pts = [xf(0.232 * math.cos(al), top_h(al) + 0.005, 0.232 * math.sin(al)) for al in alphas]
    b.add_tube_path_e(crest_pts, radius=0.0080, segs=10, mat_key='leather_piping', cap_ends=True)
    # Rear vertical bronze spine medallion on `+X`
    b.add_rounded_box_e(0.018, 0.34, 0.036, center=xf(0.264, 0.615, 0.0), corner_r=0.005, bevel_y=0.004, mat_key='bronze', yaw=yaw_rad, segs_corner=2)


def add_curved_vip_banquette_alcove(b: EngineMeshBuilder, z_center: float, is_south: bool, y0: float = CARPET_Y):
    """Sculpted Art-Deco Curved C-Arc VIP Spectator Lounge Booth + Oval Obsidian Cocktail Table + Club Armchair.
    Replaces the rigid 9.4m wall bench & 5 square vertical divider boards with warm, conversational luxury seating!
    """
    half_z = 1.36  # Total banquette width = 2.72 m (`South: [-4.91, -2.19]`, `North: [-11.41, -8.69]`)
    n_seg = 28

    def spine_x(u: float) -> float:
        # Smooth C-curve: snug against West wall (`-13.56`) in center, curving `+0.38 m` East at the ends!
        return -13.56 + 0.38 * (u ** 4)

    def spine_pt(u: float):
        z = z_center + u * half_z
        x = spine_x(u)
        # Analytical tangent in (x, z) -> inward normal toward +X (East)
        dx_du = 1.52 * (u ** 3)
        dz_du = half_z
        t_len = math.hypot(dx_du, dz_du)
        # Moving from -Z to +Z (`u: -1 -> +1`), East-facing normal is `(dz_du, -dx_du) / t_len`
        nx = dz_du / t_len
        nz = -dx_du / t_len
        return x, z, nx, nz

    # 1. Curved Stepped Obsidian-Marble Plinth Base + Recessed Warm Toe-Kick Cove (`y0 .. y0 + 0.39 m`)
    plinth_sections = []
    cove_pts = []
    brass_trim_pts = []
    seat_sections = []
    welt_pts = []
    back_sections = []
    crest_pts = []

    for i in range(n_seg + 1):
        u = -1.0 + 2.0 * i / n_seg
        bx, bz, nx, nz = spine_pt(u)
        end_taper = 0.94 if i in (0, n_seg) else 1.0

        def off(d_east: float, ly: float):
            return (bx + nx * d_east, y0 + ly, bz + nz * d_east)

        # Plinth cross-section (`d = 0.02 .. 0.68 m`, `ly = 0.0 .. 0.39 m`)
        plinth_sections.append([
            off(0.02, 0.000),
            off(0.60 * end_taper, 0.000),
            off(0.60 * end_taper, 0.055),
            off(0.66 * end_taper, 0.068),
            off(0.66 * end_taper, 0.385),
            off(0.02, 0.385),
        ])
        cove_pts.append(off(0.618 * end_taper, 0.036))
        brass_trim_pts.append(off(0.668 * end_taper, 0.072))

        # Plump Curved Oxblood-Leather Seat Cushion (`ly = 0.385 .. 0.456 m` -> world Y = 0.706 m!)
        seat_sections.append([
            off(0.16, 0.385),
            off(0.69 * end_taper, 0.385),
            off(0.72 * end_taper, 0.415),
            off(0.71 * end_taper, 0.448),
            off(0.64 * end_taper, 0.458),
            off(0.20, 0.454),
        ])
        welt_pts.append(off(0.705 * end_taper, 0.446))

        # Curved Structural Backrest Shell (`ly = 0.42 .. 0.895 m` -> world Y = 1.145 m)
        back_h = 0.895 - 0.075 * (u ** 6)
        back_sections.append([
            off(0.00, 0.410),
            off(0.23, 0.410),
            off(0.21, 0.640),
            off(0.18, back_h - 0.020),
            off(0.09, back_h),
            off(0.00, back_h - 0.015),
        ])
        crest_pts.append(off(0.095, back_h + 0.014))

    b.add_loft_e(plinth_sections, 'obsidian_stone', cap_start=True, cap_end=True, smooth=True)
    b.add_tube_path_e(cove_pts, radius=0.011, segs=8, mat_key='warm_cove_led', cap_ends=True)
    b.add_tube_path_e(brass_trim_pts, radius=0.009, segs=10, mat_key='bronze', cap_ends=True)
    b.add_loft_e(seat_sections, 'oxblood_leather', cap_start=True, cap_end=True, smooth=True)
    b.add_tube_path_e(welt_pts, radius=0.006, segs=8, mat_key='leather_piping', cap_ends=True)
    b.add_loft_e(back_sections, 'oxblood_leather', cap_start=True, cap_end=True, smooth=True)
    b.add_tube_path_e(crest_pts, radius=0.018, segs=12, mat_key='bronze', cap_ends=True)

    # 2. Sixteen Sculpted Vertical Channel-Tufted Leather Pillows along the Curved Backrest
    n_flutes = 16
    for f_i in range(n_flutes):
        u0 = -0.95 + 1.90 * (f_i + 0.07) / n_flutes
        u1 = -0.95 + 1.90 * (f_i + 0.93) / n_flutes
        umid = 0.5 * (u0 + u1)
        top_ly = 0.872 - 0.075 * (umid ** 6)
        flute_rings = []
        for vt, puff in ((0.0, 0.25), (0.08, 0.95), (0.50, 1.00), (0.92, 0.95), (1.0, 0.25)):
            ly = 0.448 + (top_ly - 0.448) * vt
            ring = []
            for su, d_out in (
                (0.0, 0.195), (0.25, 0.195 + 0.044 * puff), (0.50, 0.195 + 0.054 * puff),
                (0.75, 0.195 + 0.044 * puff), (1.0, 0.195), (0.75, 0.180), (0.50, 0.175), (0.25, 0.180)
            ):
                uu = u0 + (u1 - u0) * su
                px, pz, nx, nz = spine_pt(uu)
                ring.append((px + nx * d_out, y0 + ly, pz + nz * d_out))
            flute_rings.append(ring)
        b.add_loft_e(flute_rings, 'oxblood_leather', cap_start=True, cap_end=True, smooth=True)

    # 3. Sculpted Rolled Armrest Bolsters & Obsidian/Bronze End Pedestals at both C-arc tips (`NO square brass dividers!`)
    for s_end in (-1.0, 1.0):
        ex, ez, enx, enz = spine_pt(s_end * 0.98)
        arm_yaw = math.atan2(-enz, enx)
        b.add_rounded_box_e(0.64, 0.46, 0.13, center=(ex + enx * 0.34, y0 + 0.23, ez + enz * 0.34 + s_end * 0.06),
                            corner_r=0.032, bevel_y=0.012, mat_key='obsidian_stone', yaw=arm_yaw, segs_corner=4)
        b.add_rounded_box_e(0.66, 0.028, 0.145, center=(ex + enx * 0.34, y0 + 0.468, ez + enz * 0.34 + s_end * 0.06),
                            corner_r=0.032, bevel_y=0.006, mat_key='bronze', yaw=arm_yaw, segs_corner=4)
        # Rolled cylindrical leather arm bolster on top of end pedestal
        p_a0 = (ex + enx * 0.08, y0 + 0.535, ez + enz * 0.08 + s_end * 0.05)
        p_a1 = (ex + enx * 0.62, y0 + 0.535, ez + enz * 0.62 + s_end * 0.05)
        b.add_tube_path_e([p_a0, p_a1], radius=0.062, segs=18, mat_key='oxblood_leather', cap_ends=True)
        b.add_tube_path_e([
            (ex + enx * 0.61, y0 + 0.535, ez + enz * 0.61 + s_end * 0.05),
            (ex + enx * 0.635, y0 + 0.535, ez + enz * 0.635 + s_end * 0.05),
        ], radius=0.054, segs=18, mat_key='bronze', cap_ends=True)

    # 4. Paired Oval Obsidian-Marble & Fluted-Bronze Cocktail Table (`tx = -12.14, tz = z_center, top = y0 + 0.545 = 0.795 m`)
    ctx_t, ctz_t = -12.14, z_center
    rx_t, rz_t = 0.30, 0.48
    n_ov = 36

    def oval_ring(sx_m: float, sz_m: float, ly: float):
        return [
            (ctx_t + rx_t * sx_m * math.cos(math.tau * i / n_ov), y0 + ly, ctz_t - rz_t * sz_m * math.sin(math.tau * i / n_ov))
            for i in range(n_ov)
        ]

    # Oval bronze & obsidian floor base
    b.add_loft_e([oval_ring(0.72, 0.72, 0.000), oval_ring(0.74, 0.74, 0.018), oval_ring(0.66, 0.66, 0.042)],
                 'bronze', cap_start=True, cap_end=True, smooth=True)
    b.add_loft_e([oval_ring(0.56, 0.56, 0.042), oval_ring(0.42, 0.42, 0.485)],
                 'obsidian_stone', cap_start=True, cap_end=True, smooth=True)
    # 8 vertical champagne-bronze pedestal flutes
    for k in range(8):
        ang = math.tau * k / 8.0
        px = ctx_t + rx_t * 0.50 * math.cos(ang)
        pz = ctz_t - rz_t * 0.50 * math.sin(ang)
        qx = ctx_t + rx_t * 0.40 * math.cos(ang)
        qz = ctz_t - rz_t * 0.40 * math.sin(ang)
        b.add_tube_path_e([(px, y0 + 0.040, pz), (qx, y0 + 0.495, qz)], radius=0.010, segs=8, mat_key='bronze')

    # Honed obsidian tabletop + raised champagne-bronze gallery rim (`top at y0 + 0.545 = 0.795 m`)
    b.add_loft_e([
        oval_ring(0.94, 0.94, 0.490),
        oval_ring(1.00, 1.00, 0.508),
        oval_ring(1.00, 1.00, 0.545),
        oval_ring(0.92, 0.92, 0.545),
    ], 'obsidian_stone', cap_start=True, cap_end=True, smooth=True)
    rim_loop = oval_ring(1.005, 1.005, 0.546)
    b.add_tube_path_e(rim_loop, radius=0.009, segs=10, mat_key='bronze', closed=True)

    # Tabletop Props: Warm 20-flute cordless crystal lamp + 2 cut-crystal whiskey tumblers + VIP chip coaster!
    top_y = y0 + 0.545
    add_cordless_crystal_lamp(b, ctx_t - 0.03, top_y, ctz_t)
    add_tumbler_with_ice(b, ctx_t + 0.09, top_y, ctz_t - 0.22, scale=0.92)
    add_tumbler_with_ice(b, ctx_t + 0.07, top_y, ctz_t + 0.24, scale=0.92)
    add_vip_plaque(b, ctx_t - 0.06, top_y + 0.0005, ctz_t + (0.28 if is_south else -0.28), 'plaque_crimson' if is_south else 'plaque_jade', yaw=0.28)
    for k_c, cm in enumerate(('chip_obsidian', 'chip_oxblood', 'chip_ivory')):
        add_casino_chip(b, ctx_t + 0.02, top_y + 0.0005 + k_c * 0.0035, ctz_t + (-0.31 if is_south else 0.31), cm, rot_yaw=k_c * 0.7)

    # 5. Paired Angled Conversation Club Armchair (generous 85cm entry gap past banquette bolster + 2.0m pit corridor!)
    if is_south:
        add_sculpted_casino_barrel_chair(b, -11.78, -4.64, yaw_rad=1.08, y0=y0)
    else:
        add_sculpted_casino_barrel_chair(b, -11.78, -8.96, yaw_rad=-1.08, y0=y0)


def add_central_sunburst_credenza(b: EngineMeshBuilder, y0: float = CARPET_Y):
    """Low-profile Stepped Obsidian & Fluted-Bronze Champagne Credenza (`cx = -13.30, cz = -6.80, top = 0.880 m`).
    Sits cleanly below the Gold Sunburst dome (`Z = -6.80`) so 100% of the sunburst medallion shines unobstructed!
    """
    cx, cz = -13.30, -6.80
    # Warm recessed toe-kick plinth + bronze base frame
    b.add_rounded_box_e(0.50, 0.060, 1.80, center=(cx, y0 + 0.030, cz), corner_r=0.14, bevel_y=0.006, mat_key='black_ceramic', segs_corner=6)
    b.add_rounded_box_e(0.52, 0.020, 1.82, center=(cx, y0 + 0.042, cz), corner_r=0.14, bevel_y=0.004, mat_key='warm_cove_led', segs_corner=6)
    b.add_rounded_box_e(0.56, 0.028, 1.92, center=(cx, y0 + 0.072, cz), corner_r=0.16, bevel_y=0.006, mat_key='bronze', segs_corner=6)

    # Main credenza cabinet body (`y0 + 0.086 .. y0 + 0.590`)
    b.add_rounded_box_e(0.54, 0.504, 1.90, center=(cx, y0 + 0.338, cz), corner_r=0.16, bevel_y=0.012, mat_key='obsidian_stone', segs_corner=8)
    # Vertical champagne-bronze tambour ribs along the East front & curved ends
    for dz_r in np.linspace(-0.76, 0.76, 17):
        b.add_tube_path_e([(cx + 0.273, y0 + 0.105, cz + float(dz_r)), (cx + 0.273, y0 + 0.575, cz + float(dz_r))],
                          radius=0.0065, segs=8, mat_key='bronze')
    # Central Art-Deco diamond bronze medallion pull on East face
    b.add_rounded_box_e(0.016, 0.15, 0.15, center=(cx + 0.276, y0 + 0.34, cz), corner_r=0.012, bevel_y=0.004, mat_key='bronze', roll=math.pi * 0.25, segs_corner=2)

    # Stepped honed-obsidian & brushed-bronze gallery top (`top at y0 + 0.630 = 0.880 m`)
    b.add_rounded_box_e(0.58, 0.040, 1.96, center=(cx, y0 + 0.610, cz), corner_r=0.17, bevel_y=0.008, mat_key='obsidian_stone', segs_corner=8)
    b.add_rounded_box_e(0.595, 0.018, 1.975, center=(cx, y0 + 0.624, cz), corner_r=0.175, bevel_y=0.004, mat_key='bronze', segs_corner=8)
    top_y = y0 + 0.633

    # Centerpiece: Spun Champagne-Bronze Chiller Bucket + Tilted Dark-Emerald Magnum Bottle (`at cz = -6.80`)
    b.add_lathe_y([
        (0.002, 0.000), (0.078, 0.000), (0.082, 0.014), (0.072, 0.028),
        (0.098, 0.195), (0.106, 0.205), (0.098, 0.208), (0.088, 0.192),
        (0.066, 0.045), (0.002, 0.045),
    ], center=(cx + 0.02, top_y, cz), segs=32, mat_key='bronze', cap_start=True, cap_end=True, smooth=True)
    # Tilted Champagne Magnum bottle emerging from bucket (`neck wrapped in gold foil`)
    b.add_lathe_y([
        (0.002, 0.00), (0.046, 0.00), (0.046, 0.15), (0.036, 0.20), (0.017, 0.25), (0.016, 0.31), (0.002, 0.31),
    ], center=(cx + 0.02, top_y + 0.04, cz), segs=24, mat_key='emerald_bottle', cap_start=True, cap_end=True, smooth=True, pitch=0.22)
    b.add_lathe_y([
        (0.0175, 0.23), (0.0172, 0.312), (0.020, 0.316), (0.019, 0.326), (0.001, 0.326),
    ], center=(cx + 0.02, top_y + 0.04, cz), segs=24, mat_key='bronze', cap_end=True, smooth=True, pitch=0.22)

    # South Wing of Credenza (`cz + 0.54`): Inlaid Bronze Gallery Tray + 4 Crystal Champagne Coupe Glasses
    b.add_rounded_box_e(0.28, 0.014, 0.44, center=(cx + 0.02, top_y + 0.007, cz + 0.54), corner_r=0.04, bevel_y=0.003, mat_key='bronze', segs_corner=4)
    b.add_rounded_box_e(0.25, 0.006, 0.41, center=(cx + 0.02, top_y + 0.013, cz + 0.54), corner_r=0.035, bevel_y=0.001, mat_key='black_ceramic', segs_corner=4)
    for gx_o, gz_o in ((-0.055, -0.10), (0.055, -0.10), (-0.055, 0.10), (0.055, 0.10)):
        b.add_lathe_y([
            (0.001, 0.000), (0.032, 0.000), (0.033, 0.003), (0.005, 0.008),
            (0.004, 0.078), (0.042, 0.095), (0.046, 0.122), (0.044, 0.122),
            (0.038, 0.098), (0.001, 0.084),
        ], center=(cx + 0.02 + gx_o, top_y + 0.016, cz + 0.54 + gz_o), segs=22, mat_key='crystal_glass', cap_start=True, cap_end=True, smooth=True)

    # North Wing of Credenza (`cz - 0.54`): 2 High-Limit Anodized Ceramic & Bronze VIP Chip Coffers
    b.add_rounded_box_e(0.24, 0.056, 0.34, center=(cx + 0.02, top_y + 0.028, cz - 0.52), corner_r=0.018, bevel_y=0.006, mat_key='black_ceramic', yaw=0.08, segs_corner=4)
    b.add_rounded_box_e(0.246, 0.010, 0.346, center=(cx + 0.02, top_y + 0.044, cz - 0.52), corner_r=0.018, bevel_y=0.002, mat_key='bronze', yaw=0.08, segs_corner=4)
    b.add_rounded_box_e(0.18, 0.042, 0.24, center=(cx + 0.03, top_y + 0.077, cz - 0.50), corner_r=0.014, bevel_y=0.005, mat_key='plaque_crimson', yaw=-0.06, segs_corner=4)


def build_casino_lounge_seating():
    """Complete rearranged Casino Pit Chairs (`9`) + Twin Curved VIP Cocktail Booths (`South & North`)
    + Central Sunburst Credenza (`BC_CASINO_LOUNGE_SEATING`, registered as solid trimesh collider!).
    """
    b = EngineMeshBuilder('BC_CASINO_LOUNGE_SEATING')
    chair_centres = []

    def place_table_chair(tx_t: float, tz_t: float, yaw_t: float, lx: float, lz: float, local_yaw: float):
        cy, sy = math.cos(yaw_t), math.sin(yaw_t)
        wx = tx_t + lx * cy + lz * sy
        wz = tz_t - lx * sy + lz * cy
        add_sculpted_casino_barrel_chair(b, wx, wz, yaw_t + local_yaw, y0=CARPET_Y)
        chair_centres.append((wx, wz))

    # 1. South Cyber-Roulette (`(-9.18, -3.48, yaw = +0.20)`): 3 chairs wrapping East rail & outer SE curve
    sx, sz, syaw = ROULETTE_SOUTH
    place_table_chair(sx, sz, syaw, 0.97, -0.50, -0.12)
    place_table_chair(sx, sz, syaw, 0.99,  0.18,  0.05)
    place_table_chair(sx, sz, syaw, 0.76,  0.88,  0.46)

    # 2. Center Hero VIP Punto Banco (`(-10.58, -6.80, yaw = 0.0)`): 3 chairs in symmetric East crescent
    place_table_chair(TX, TZ, 0.0, 0.96, -0.64, -0.18)
    place_table_chair(TX, TZ, 0.0, 1.01,  0.00,  0.00)
    place_table_chair(TX, TZ, 0.0, 0.96,  0.64,  0.18)

    # 3. North Cyber-Roulette (`(-9.18, -10.12, yaw = -0.20)`): 3 chairs wrapping East rail & outer NE curve
    nx_t, nz_t, nyaw = ROULETTE_NORTH
    place_table_chair(nx_t, nz_t, nyaw, 0.97,  0.50,  0.12)
    place_table_chair(nx_t, nz_t, nyaw, 0.99, -0.18, -0.05)
    place_table_chair(nx_t, nz_t, nyaw, 0.76, -0.88, -0.46)

    # Verify pairwise separation across all 9 gaming chairs (`chair diameter = 0.52 m` -> min centre dist > 0.62 m!)
    min_chair_dist = min(
        math.hypot(chair_centres[i][0] - chair_centres[j][0], chair_centres[i][1] - chair_centres[j][1])
        for i in range(len(chair_centres))
        for j in range(i + 1, len(chair_centres))
    )
    print(f'Verified 9 gaming table chairs: min centre-to-centre spacing = {min_chair_dist:.3f} m (zero collisions!)')
    assert min_chair_dist > 0.60, f'Gaming chairs too close: {min_chair_dist:.3f} m'

    # 4. West Sunburst Wall: South & North Curved VIP Cocktail Lounge Alcoves + Central Sunburst Credenza
    add_curved_vip_banquette_alcove(b, z_center=-3.55, is_south=True, y0=CARPET_Y)
    add_curved_vip_banquette_alcove(b, z_center=-10.05, is_south=False, y0=CARPET_Y)
    add_central_sunburst_credenza(b, y0=CARPET_Y)

    return b.build_object()


# ===========================================================================
# 7. Assemble Complete Scene, Render Cycles Check Shots, Export & Verify GLB
# ===========================================================================
objs = [
    build_tabletop_and_emitters(),
    build_dealer_and_rail_hardware(),
    build_player_bets(),
    build_casino_lounge_seating(),
    # 3 Coaxial Optical Projector Fans
    build_holo_projector_fan('BC_HOLO_FAN_PUNTO', (TX - 0.010, TY + 0.006, TZ - 0.270), scale_xz=0.95, height_m=0.130),
    build_holo_projector_fan('BC_HOLO_FAN_CROWN', (TX - 0.010, TY + 0.006, TZ + 0.000), scale_xz=1.12, height_m=0.165),
    build_holo_projector_fan('BC_HOLO_FAN_BANCO', (TX - 0.010, TY + 0.006, TZ + 0.270), scale_xz=0.95, height_m=0.130),
    # 4 Multi-Layer 3D Holographic Playing Cards (tilted toward +X hall viewer!)
    build_holo_card('BC_HOLO_CARD_P1', 'A', 'spade',   'holo_wire_cyan',  'holo_field_cyan',  (TX + 0.005, TY + 0.175, TZ - 0.340), (-0.38, math.pi * 0.54, 0.0)),
    build_holo_card('BC_HOLO_CARD_P2', '8', 'spade',   'holo_wire_cyan',  'holo_field_cyan',  (TX + 0.015, TY + 0.195, TZ - 0.200), (-0.34, math.pi * 0.46, 0.0)),
    build_holo_card('BC_HOLO_CARD_B1', 'K', 'diamond', 'holo_wire_coral', 'holo_field_coral', (TX + 0.015, TY + 0.195, TZ + 0.200), (-0.34, math.pi * 0.54, 0.0)),
    build_holo_card('BC_HOLO_CARD_B2', '7', 'diamond', 'holo_wire_coral', 'holo_field_coral', (TX + 0.005, TY + 0.175, TZ + 0.340), (-0.38, math.pi * 0.46, 0.0)),
    # Floating 3D Score Numerals (`9` Natural over Punto, `7` over Banco)
    build_holo_score_badge('BC_HOLO_SCORE_P', '9', 'holo_wire_cyan',  (TX + 0.010, TY + 0.325, TZ - 0.270)),
    build_holo_score_badge('BC_HOLO_SCORE_B', '7', 'holo_wire_coral', (TX + 0.010, TY + 0.315, TZ + 0.270)),
]
objs.extend(build_holo_crown_assemblies())

total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
print(f'Built {len(objs)} Step 5 Baccarat objects, total triangles = {total_tris}')

# Save clean editable master .blend BEFORE adding temporary Cycles studio lights/cameras
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

# Export ONLY the 15 Step 5 objects (`export_apply=False` preserves local pivots on animated holo meshes!)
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

import sys
if '--skip-cycles' in sys.argv:
    sys.exit(0)

# --- Render 2 Blender Cycles Verification Shots (per reference-led-3d-art skill!) ---
world = bpy.data.worlds.new('StudioCheck')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.012, 0.015, 0.022, 1.0)
bg.inputs['Strength'].default_value = 0.65

for lname, pos_e, energy, col, sz in (
    ('KeyWarm', (TX + 0.65, TY + 1.65, TZ - 0.35), 85.0, (1.0, 0.78, 0.52), 1.3),
    ('RimCool', (TX - 0.95, TY + 1.15, TZ + 0.55), 45.0, (0.35, 0.78, 1.0), 1.1),
    ('LoungeFill', (-8.20, 3.80, -6.80), 420.0, (1.0, 0.76, 0.52), 5.0),
):
    ld = bpy.data.lights.new(lname, type='AREA')
    ld.energy = energy
    ld.color = col
    ld.size = sz
    lo = bpy.data.objects.new(lname, ld)
    scene.collection.objects.link(lo)
    lo.location = e2b(*pos_e)
    direction = Vector(e2b(TX, TY + 0.12, TZ)) - lo.location
    lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 900

cam_data = bpy.data.cameras.new('CheckCam')
cam_data.lens = 35.0
cam_obj = bpy.data.objects.new('CheckCam', cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

for out_name, eye_e, aim_e, lens in (
    ('blender_step5_baccarat_overview.png', (TX + 1.38, TY + 0.72, TZ + 1.12), (TX - 0.08, TY + 0.14, TZ - 0.05), 34.0),
    ('blender_step5_casino_layout_check.png', (-6.35, 2.75, -1.85), (-11.60, 0.82, -7.20), 24.0),
):
    cam_data.lens = lens
    cam_obj.location = e2b(*eye_e)
    d = Vector(e2b(*aim_e)) - cam_obj.location
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = str(ARTIFACT_DIR / out_name)
    bpy.ops.render.render(write_still=True)
    print('Rendered Cycles verification:', out_name)
