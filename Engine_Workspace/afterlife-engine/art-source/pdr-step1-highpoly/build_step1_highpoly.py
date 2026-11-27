"""Step 1 P0 High-Poly Blender Generator for R5 Restored Original Hall.

Builds editable high-poly replacements (1 unit = 1 m, Blender Z-up -> glTF Y-up):
  1. HP_STAGE_MONITOR_*  (replaces 12-tri STAGE_MONITOR_1 & STAGE_MONITOR_2)
  2. HP_LINE_ARRAY_*     (replaces 300-tri LA_E & LA_W)
  3. HP_BAR_POS_*        (replaces 80-tri BAR_POS_AND_MATS)

Outputs:
  - art-source/pdr-step1-highpoly/PDR-Step1-HighPoly.blend
  - assets/PDR-Step1-HighPoly.glb
"""
import json
import math
import struct
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT.parent.parent
ASSETS = ENGINE / 'assets'
OUT_BLEND = ROOT / 'PDR-Step1-HighPoly.blend'
OUT_GLB = ASSETS / 'PDR-Step1-HighPoly.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
collection = bpy.data.collections.new('PDR_Step1_HighPoly')
scene.collection.children.link(collection)


# ---------------------------------------------------------------------------
# Procedural PBR Textures & Materials (packed into .blend and exported to GLB)
# ---------------------------------------------------------------------------
TEX_DIR = ROOT / 'textures'
TEX_DIR.mkdir(exist_ok=True)


def make_image(name, rgba_u8, non_color=False):
    h, w, c = rgba_u8.shape
    if c == 3:
        rgba = np.concatenate([rgba_u8, np.full((h, w, 1), 255, dtype=np.uint8)], axis=2)
    else:
        rgba = rgba_u8
    # Flip vertically for Blender bottom-to-top pixel layout, ensure C-contiguous float32
    flat = np.ascontiguousarray(rgba[::-1], dtype=np.float32) / 255.0
    img = bpy.data.images.new(name, width=w, height=h, alpha=(c == 4))
    img.pixels.foreach_set(flat.ravel())
    img.update()
    # Save editable layered PNG source to disk & reload cleanly so Blender 5.2 glTF exporter
    # embeds real pixel data rather than an uninitialized zero buffer.
    out_png = TEX_DIR / f'{name}.png'
    img.filepath_raw = str(out_png)
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    loaded = bpy.data.images.load(str(out_png))
    loaded.name = name
    loaded.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    loaded.pack()
    return loaded


def make_polyurea_textures():
    """Touring speaker cabinet rough speckle polyurea coating."""
    rng = np.random.default_rng(20771)
    n = 512
    g = rng.normal(0.0, 1.0, (n, n)).astype(np.float32)
    coarse = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1) + np.roll(g, (1, 1), (0, 1))) * 0.25
    h = np.clip(0.5 + coarse * 0.16 + g * 0.08, 0.0, 1.0)
    base = np.clip(22 + h * 16, 14, 48).astype(np.uint8)
    albedo = np.dstack([base, base, np.clip(base + 2, 0, 255).astype(np.uint8)])
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 2.2
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 2.2
    nrm = np.dstack([-dx, -dy, np.ones_like(dx)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    nrm_u8 = np.clip((nrm * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8)
    rough = np.clip((0.54 + (0.5 - h) * 0.18) * 255, 90, 220).astype(np.uint8)
    orm = np.dstack([np.full_like(rough, 255), rough, np.full_like(rough, 18, dtype=np.uint8)])
    return (
        make_image('HP_Polyurea_Base', albedo),
        make_image('HP_Polyurea_Normal', nrm_u8, non_color=True),
        make_image('HP_Polyurea_ORM', orm, non_color=True),
    )


def make_grille_textures():
    """Hex-perforated steel acoustic speaker grille."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    pitch = 16.0
    row_h = pitch * 0.8660254
    ry = np.floor(yy / row_h)
    lx = (xx + (ry % 2) * (pitch * 0.5)) % pitch - pitch * 0.5
    ly = (yy % row_h) - row_h * 0.5
    dist = np.sqrt(lx * lx + ly * ly)
    hole = np.clip((dist - pitch * 0.30) / 1.4, 0.0, 1.0)  # 0 inside hole, 1 metal web
    lum = np.clip(9 + hole * 44, 6, 64).astype(np.uint8)
    albedo = np.dstack([lum, lum, np.clip(lum + 4, 0, 255).astype(np.uint8)])
    dx = (np.roll(hole, -1, 1) - np.roll(hole, 1, 1)) * 2.4
    dy = (np.roll(hole, -1, 0) - np.roll(hole, 1, 0)) * 2.4
    nrm = np.dstack([-dx, -dy, np.ones_like(dx)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    nrm_u8 = np.clip((nrm * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8)
    rough = np.clip((0.78 - hole * 0.38) * 255, 60, 230).astype(np.uint8)
    metal = np.clip((0.10 + hole * 0.78) * 255, 0, 255).astype(np.uint8)
    orm = np.dstack([np.clip(80 + hole * 175, 0, 255).astype(np.uint8), rough, metal])
    return (
        make_image('HP_Grille_Base', albedo),
        make_image('HP_Grille_Normal', nrm_u8, non_color=True),
        make_image('HP_Grille_ORM', orm, non_color=True),
    )


def make_pos_screen_texture():
    """Crisp Cyberpunk hospitality cocktail/tab POS touchscreen UI (512x512)."""
    w, h = 512, 512
    img = np.zeros((h, w, 3), dtype=np.uint8)
    # Deep obsidian-navy background
    img[:, :] = (8, 16, 26)
    # Top header bar (cyber cyan accent)
    img[18:56, 18:494] = (14, 34, 52)
    img[54:58, 18:494] = (28, 210, 235)
    # Header logo pill + status chips
    img[26:46, 28:150] = (32, 220, 240)
    img[30:42, 360:425] = (230, 150, 55)
    img[30:42, 438:482] = (35, 215, 165)

    # Left drink category tile grid (3x3 glossy cards)
    colors = [
        (24, 155, 185), (195, 115, 42), (45, 130, 195),
        (165, 58, 82),  (32, 168, 148), (185, 130, 52),
        (55, 105, 175), (175, 72, 118), (38, 165, 190),
    ]
    for r in range(3):
        for c in range(3):
            x0, x1 = 22 + c * 98, 22 + c * 98 + 88
            y0, y1 = 74 + r * 102, 74 + r * 102 + 88
            col = colors[r * 3 + c]
            img[y0:y1, x0:x1] = (15, 28, 42)
            # Top colored accent bar + subtle border
            img[y0:y0 + 10, x0:x1] = col
            img[y0:y1, x0:x0 + 2] = (26, 62, 86)
            img[y0:y1, x1 - 2:x1] = (26, 62, 86)
            img[y1 - 2:y1, x0:x1] = (26, 62, 86)
            # Abstract label bars inside tile
            img[y0 + 24:y0 + 34, x0 + 10:x1 - 16] = (180, 225, 240)
            img[y0 + 44:y0 + 52, x0 + 10:x1 - 30] = (90, 145, 175)
            img[y0 + 64:y0 + 76, x0 + 10:x0 + 52] = col

    # Right order receipt / tab panel
    img[74:412, 326:494] = (12, 22, 34)
    img[74:78, 326:494] = (210, 140, 52)
    for idx in range(7):
        yy = 94 + idx * 36
        img[yy:yy + 8, 338:436] = (160, 210, 230)
        img[yy:yy + 8, 450:484] = (230, 165, 72)
        img[yy + 18:yy + 20, 338:484] = (22, 46, 68)
    # Total bar + Pay CTA button
    img[352:364, 338:420] = (210, 235, 245)
    img[350:366, 434:484] = (40, 235, 250)
    img[376:406, 336:484] = (28, 195, 220)

    # Bottom numeric quick-pad / action dock
    img[424:494, 22:494] = (14, 26, 38)
    for k in range(5):
        bx0 = 32 + k * 92
        bx1 = bx0 + 80
        img[436:482, bx0:bx1] = (22, 46, 68) if k < 4 else (205, 128, 42)
        img[436:440, bx0:bx1] = (45, 210, 235) if k < 4 else (255, 185, 85)

    return make_image('HP_Bar_POS_UI', img)


def make_pbr_mat(name, base_color, roughness, metallic, textures=None, emission=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*base_color, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if coat > 0.0 and 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
    if textures:
        tex_base, tex_nrm, tex_orm = textures
        if tex_base:
            n_b = nt.nodes.new('ShaderNodeTexImage')
            n_b.image = tex_base
            nt.links.new(n_b.outputs['Color'], bsdf.inputs['Base Color'])
        if tex_nrm:
            n_n = nt.nodes.new('ShaderNodeTexImage')
            n_n.image = tex_nrm
            nrm_map = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(n_n.outputs['Color'], nrm_map.inputs['Color'])
            nt.links.new(nrm_map.outputs['Normal'], bsdf.inputs['Normal'])
        if tex_orm:
            n_o = nt.nodes.new('ShaderNodeTexImage')
            n_o.image = tex_orm
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(n_o.outputs['Color'], sep.inputs['Color'])
            nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
            nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    if emission is not None:
        if isinstance(emission, bpy.types.Image):
            n_e = nt.nodes.new('ShaderNodeTexImage')
            n_e.image = emission
            nt.links.new(n_e.outputs['Color'], bsdf.inputs['Emission Color'])
            nt.links.new(n_e.outputs['Color'], bsdf.inputs['Base Color'])
        else:
            bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat


poly_tex = make_polyurea_textures()
grille_tex = make_grille_textures()
pos_ui_tex = make_pos_screen_texture()

MATS = {
    'cabinet': make_pbr_mat('HP_Touring_Cabinet', (0.045, 0.048, 0.055), 0.58, 0.08, textures=poly_tex),
    'grille': make_pbr_mat('HP_Acoustic_Grille', (0.07, 0.075, 0.085), 0.44, 0.78, textures=grille_tex),
    'gunmetal': make_pbr_mat('HP_Machined_Gunmetal', (0.09, 0.098, 0.112), 0.34, 0.84),
    'bronze': make_pbr_mat('HP_Satin_Bronze', (0.44, 0.28, 0.14), 0.32, 0.88),
    'steel': make_pbr_mat('HP_Forged_Steel', (0.22, 0.24, 0.27), 0.28, 0.92),
    'cone': make_pbr_mat('HP_Speaker_Cone', (0.032, 0.034, 0.040), 0.48, 0.12),
    'rubber': make_pbr_mat('HP_Molded_Rubber', (0.028, 0.030, 0.034), 0.78, 0.02),
    'glass': make_pbr_mat('HP_Smoked_Glass', (0.014, 0.020, 0.026), 0.12, 0.10, coat=0.85),
    'pos_ui': make_pbr_mat('HP_Bar_POS_Screen', (0.04, 0.08, 0.10), 0.14, 0.05, emission=pos_ui_tex, emission_strength=1.35, coat=0.7),
    'cyan_led': make_pbr_mat('HP_Cyan_LED', (0.02, 0.05, 0.06), 0.2, 0.0, emission=(0.08, 0.85, 0.95), emission_strength=2.4),
    'amber_led': make_pbr_mat('HP_Amber_LED', (0.05, 0.03, 0.01), 0.2, 0.0, emission=(1.0, 0.56, 0.16), emission_strength=2.2),
}


# ---------------------------------------------------------------------------
# Multi-Material High-Poly Mesh Accumulator
# ---------------------------------------------------------------------------
class MultiMatBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_idx = {}

    def _slot(self, mat_key):
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_list)
            self.mat_list.append(MATS[mat_key])
        return self.mat_idx[mat_key]

    def _tag_faces(self, verts, mat_key, smooth=False):
        idx = self._slot(mat_key)
        vset = set(verts)
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = idx
                f.smooth = smooth

    def add_box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), mat='cabinet', bevel=0.0, segments=2, smooth=False):
        sx, sy, sz = size
        m = Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        verts = res['verts']
        if bevel > 0.0:
            b = min(bevel, min(sx, sy, sz) * 0.40)
            vset = set(verts)
            edges = [e for e in self.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
            out = bmesh.ops.bevel(self.bm, geom=edges, offset=b, offset_type='OFFSET',
                                  segments=segments, profile=0.5, affect='EDGES', clamp_overlap=True)
            verts = list(set(verts) | {g for g in out['verts']})
        self._tag_faces(verts, mat, smooth=smooth)
        return verts

    def add_cyl(self, r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), segs=20, mat='gunmetal', smooth=True):
        m = Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs,
                                    radius1=r1, radius2=r2, depth=depth, matrix=m)
        self._tag_faces(res['verts'], mat, smooth=smooth)
        return res['verts']

    def add_prism_x(self, yz_profile, x0, x1, mat='cabinet', bevel=0.0, segments=2, smooth=False):
        """Extrude a 2D (y, z) polygon along X in [x0, x1], optionally bevelled."""
        v_lo = [self.bm.verts.new((x0, y, z)) for (y, z) in yz_profile]
        v_hi = [self.bm.verts.new((x1, y, z)) for (y, z) in yz_profile]
        n = len(yz_profile)
        faces = [
            self.bm.faces.new(v_lo[::-1]),
            self.bm.faces.new(v_hi),
        ]
        for i in range(n):
            j = (i + 1) % n
            faces.append(self.bm.faces.new([v_lo[i], v_lo[j], v_hi[j], v_hi[i]]))
        all_v = v_lo + v_hi
        if bevel > 0.0:
            vset = set(all_v)
            edges = [e for e in self.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
            out = bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, offset_type='OFFSET',
                                  segments=segments, profile=0.5, affect='EDGES', clamp_overlap=True)
            all_v = list(vset | set(out['verts']))
        self._tag_faces(all_v, mat, smooth=smooth)
        return all_v

    def add_uv_quad(self, p0, p1, p2, p3, mat='pos_ui'):
        """Add an explicitly UV-mapped quad [0..1]^2 for crisp screen UI display."""
        v = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(v)
        f.material_index = self._slot(mat)
        f.smooth = False
        return f

    def build(self, uv_scale=2.5, explicit_uv_faces=None):
        explicit_set = set(explicit_uv_faces or [])
        # Do NOT run recalc_face_normals on standalone single-sided explicit UV quads
        # (recalc_face_normals flips open non-manifold quads inconsistently).
        solid_faces = [f for f in self.bm.faces if f not in explicit_set]
        bmesh.ops.recalc_face_normals(self.bm, faces=solid_faces)
        self.bm.normal_update()
        # Ensure clean triangles/quads for tangent export
        ngons = [f for f in self.bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(self.bm, faces=ngons)

        uv_layer = self.bm.loops.layers.uv.verify()
        for f in self.bm.faces:
            if f in explicit_set and len(f.loops) == 4:
                for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                    loop[uv_layer].uv = uv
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
                loop[uv_layer].uv = (sgn * co[u_ax] * uv_scale, co[v_ax] * uv_scale)

        mesh = bpy.data.meshes.new(self.name + '_mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        mesh.update()
        for m in self.mat_list:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# 1. HP_STAGE_MONITOR (Touring Dual-Driver Floor Wedge, 0.60 x 0.60 x 0.42 m)
#    Blender local: X in [-0.30, +0.30], Y in [-0.30, +0.30], Z in [0, +0.42]
#    Slanted front grille faces Blender -Y & +Z -> glTF +Z & +Y (toward DJ).
# ---------------------------------------------------------------------------
def build_stage_monitor():
    b = MultiMatBuilder('HP_STAGE_MONITOR')
    # Touring asymmetric wedge profile in (y, z)
    # Rear vertical wall near y=+0.28, top deck, 38-deg slanted acoustic face down to low nose at y=-0.28
    profile = [
        (-0.275, 0.018),
        ( 0.275, 0.018),
        ( 0.275, 0.305),
        ( 0.125, 0.415),
        (-0.045, 0.415),
        (-0.275, 0.165),
    ]
    b.add_prism_x(profile, -0.292, 0.292, mat='cabinet', bevel=0.012, segments=3, smooth=False)

    # 4 heavy molded rubber isolation feet under the wedge
    for sx in (-0.23, 0.23):
        for sy in (-0.21, 0.21):
            b.add_cyl(0.026, 0.022, 0.018, loc=(sx, sy, 0.009), segs=16, mat='rubber')

    # Angled front acoustic plane center & normal (from (-0.045, 0.415) to (-0.275, 0.165))
    dy = -0.275 - (-0.045)  # -0.230
    dz = 0.165 - 0.415     # -0.250
    face_len = math.hypot(dy, dz)  # 0.3397 m
    # Outward normal points (-Y, +Z); tilt angle around X so local +Z aligns with outward normal
    # Local +Z rotated by rx gives (0, -sin(rx), cos(rx)); match (-0.250, 0.230)/len -> sin(rx)=+0.736, cos(rx)=+0.677
    rx = math.atan2(-dz, -dy)  # ~0.827 rad (~47.4 deg)
    cy = (-0.045 + -0.275) * 0.5  # -0.160
    cz = (0.415 + 0.165) * 0.5    # 0.290
    ny, nz = -math.sin(rx), math.cos(rx)

    # Recessed acoustic baffle cavity + curved perforated steel grille sitting proud of baffle
    b.add_box((0.500, face_len * 0.86, 0.016), loc=(0.0, cy + ny * 0.006, cz + nz * 0.006),
              rot=(rx, 0, 0), mat='grille', bevel=0.004, segments=2)

    # Chamfered brushed bronze outer acoustic grille frame (4 bars)
    frame_y_off = face_len * 0.435
    # Top & bottom frame rails along X
    ty_v, tz_v = math.cos(rx), math.sin(rx)  # unit vector along face up-slope (+Y, +Z)
    for s in (-1.0, 1.0):
        b.add_box((0.528, 0.018, 0.022),
                  loc=(0.0, cy + s * frame_y_off * ty_v + ny * 0.009, cz + s * frame_y_off * tz_v + nz * 0.009),
                  rot=(rx, 0, 0), mat='bronze', bevel=0.003, segments=2)
    # Left & right frame stiles
    for sx in (-0.256, 0.256):
        b.add_box((0.018, face_len * 0.89, 0.022),
                  loc=(sx, cy + ny * 0.009, cz + nz * 0.009),
                  rot=(rx, 0, 0), mat='bronze', bevel=0.003, segments=2)

    # Subtle structural acoustic louvers & internal 10" woofer + HF horn driver relief visible through/at grille
    for sx in (-0.115, 0.115):
        # Woofer surround ring + cone + dustcap
        b.add_cyl(0.098, 0.092, 0.012, loc=(sx, cy + ny * 0.002, cz + nz * 0.002), rot=(rx, 0, 0), segs=24, mat='cone')
        b.add_cyl(0.034, 0.018, 0.016, loc=(sx, cy + ny * 0.007, cz + nz * 0.007), rot=(rx, 0, 0), segs=18, mat='gunmetal')
    # Central machined bronze acoustic badge plate on lower nose edge
    b.add_box((0.092, 0.022, 0.008),
              loc=(0.0, cy - frame_y_off * 0.96 * ty_v + ny * 0.018, cz - frame_y_off * 0.96 * tz_v + nz * 0.018),
              rot=(rx, 0, 0), mat='bronze', bevel=0.002, segments=2)
    # Subtle micro-cyan active power indicator on front lower bezel
    b.add_box((0.022, 0.005, 0.005),
              loc=(0.205, cy - frame_y_off * 0.96 * ty_v + ny * 0.019, cz - frame_y_off * 0.96 * tz_v + nz * 0.019),
              rot=(rx, 0, 0), mat='cyan_led', bevel=0.001, segments=1)

    # Forged corner armor bumpers (8 corners along left/right side edges)
    for sx in (-0.292, 0.292):
        for (py, pz) in ((-0.268, 0.168), (0.268, 0.300), (-0.042, 0.408), (0.122, 0.408), (-0.268, 0.026), (0.268, 0.026)):
            b.add_box((0.024, 0.046, 0.046), loc=(sx, py, pz), mat='gunmetal', bevel=0.006, segments=2)

    # Twin recessed side carry handles with tubular steel grab bars
    for sx in (-0.294, 0.294):
        b.add_box((0.014, 0.138, 0.088), loc=(sx, 0.04, 0.185), mat='gunmetal', bevel=0.004, segments=2)
        b.add_cyl(0.011, 0.011, 0.116, loc=(sx + math.copysign(0.006, sx), 0.04, 0.185),
                  rot=(math.pi * 0.5, 0, 0), segs=14, mat='steel')

    # Rear recessed Speakon/XLR connector jack plate + heatsink fins + status LED
    b.add_box((0.200, 0.014, 0.110), loc=(0.0, 0.278, 0.145), mat='gunmetal', bevel=0.003, segments=2)
    for sx in (-0.052, 0.0, 0.052):
        b.add_cyl(0.014, 0.014, 0.012, loc=(sx, 0.285, 0.148), rot=(math.pi * 0.5, 0, 0), segs=14, mat='steel')
        b.add_cyl(0.007, 0.007, 0.015, loc=(sx, 0.287, 0.148), rot=(math.pi * 0.5, 0, 0), segs=12, mat='rubber')
    b.add_cyl(0.004, 0.004, 0.008, loc=(0.082, 0.286, 0.182), rot=(math.pi * 0.5, 0, 0), segs=10, mat='amber_led')
    # Vertical amplifier heatsink fins on upper rear deck
    for k in range(9):
        fx = -0.16 + k * 0.04
        b.add_box((0.008, 0.022, 0.072), loc=(fx, 0.278, 0.248), mat='gunmetal', bevel=0.001, segments=1)

    return b.build(uv_scale=3.0)


# ---------------------------------------------------------------------------
# 2. HP_LINE_ARRAY (5-Element Splayed J-Curve Concert Line Array + Fly Bumper)
#    Blender local: X in [-0.45, +0.45], Y in [-0.30, +0.30], Z in [-1.234, +3.00]
#    Front acoustic faces point toward Blender -Y -> glTF +Z (into dance floor).
# ---------------------------------------------------------------------------
def build_line_array():
    b = MultiMatBuilder('HP_LINE_ARRAY')

    # Heavy forged steel overhead fly-bumper frame at Z = -0.02..+0.08
    b.add_box((0.880, 0.580, 0.052), loc=(0.0, 0.0, 0.032), mat='gunmetal', bevel=0.006, segments=2)
    # Central spine I-beam & twin lifting shackle lugs
    b.add_box((0.095, 0.640, 0.086), loc=(0.0, -0.02, 0.058), mat='steel', bevel=0.005, segments=2)
    for sy in (-0.21, 0.21):
        b.add_box((0.055, 0.075, 0.068), loc=(0.0, sy, 0.115), mat='bronze', bevel=0.005, segments=2)
        b.add_cyl(0.018, 0.018, 0.070, loc=(0.0, sy, 0.130), rot=(0, math.pi * 0.5, 0), segs=14, mat='steel')

    # Twin braided steel suspension cables & turnbuckles rising cleanly to Z = +3.00
    for sx in (-0.34, 0.34):
        for sy in (-0.18, 0.18):
            # Turnbuckle housing near bumper
            b.add_cyl(0.015, 0.015, 0.16, loc=(sx, sy, 0.14), segs=14, mat='bronze')
            # Steel suspension rod up to ceiling truss at Z = +3.00
            b.add_cyl(0.0075, 0.0075, 2.84, loc=(sx, sy, 1.58), segs=12, mat='steel')
            # Shackle pin at bumper corner
            b.add_box((0.038, 0.044, 0.054), loc=(sx, sy, 0.052), mat='steel', bevel=0.004, segments=2)

    # 5 Progressively splayed J-curve line-array cabinets descending from Z = -0.04 to -1.23
    splay_degs = [0.0, 4.5, 9.5, 15.5, 22.0]
    cab_h = 0.205
    cab_d = 0.475
    cab_w = 0.840
    z_cursor = -0.105
    y_cursor = 0.0

    for idx, deg in enumerate(splay_degs):
        # Positive tilt around X pitches front (-Y) downward (-Z) toward audience
        rad = -math.radians(deg)
        # Main trapezoidal-chamfered line-array enclosure
        b.add_box((cab_w, cab_d, cab_h), loc=(0.0, y_cursor, z_cursor), rot=(rad, 0, 0),
                  mat='cabinet', bevel=0.011, segments=2)
        # Curved/stepped perforated front acoustic grille (facing -Y)
        ny, nz = -math.cos(rad), -math.sin(rad)
        b.add_box((cab_w * 0.90, 0.022, cab_h * 0.84),
                  loc=(0.0, y_cursor + ny * (cab_d * 0.49), z_cursor + nz * (cab_d * 0.49)),
                  rot=(rad, 0, 0), mat='grille', bevel=0.004, segments=2)
        # Central vertical HF waveguide horn slot + twin machined bronze trim strips
        b.add_box((0.115, 0.028, cab_h * 0.78),
                  loc=(0.0, y_cursor + ny * (cab_d * 0.50), z_cursor + nz * (cab_d * 0.50)),
                  rot=(rad, 0, 0), mat='gunmetal', bevel=0.003, segments=2)
        for sx in (-0.068, 0.068):
            b.add_box((0.014, 0.030, cab_h * 0.80),
                      loc=(sx, y_cursor + ny * (cab_d * 0.502), z_cursor + nz * (cab_d * 0.502)),
                      rot=(rad, 0, 0), mat='bronze', bevel=0.002, segments=1)
        # Twin side machined aluminum rigging splay-bars + quick-release locking pins
        for sx in (-0.434, 0.434):
            b.add_box((0.024, 0.072, cab_h * 1.06),
                      loc=(sx, y_cursor - 0.145 * math.cos(rad), z_cursor - 0.145 * math.sin(rad)),
                      rot=(rad, 0, 0), mat='steel', bevel=0.003, segments=2)
            b.add_box((0.024, 0.064, cab_h * 1.06),
                      loc=(sx, y_cursor + 0.155 * math.cos(rad), z_cursor + 0.155 * math.sin(rad)),
                      rot=(rad, 0, 0), mat='gunmetal', bevel=0.003, segments=2)
            # Lock pins with bronze knurled knobs
            for sy_off in (-0.145, 0.155):
                b.add_cyl(0.011, 0.011, 0.038,
                          loc=(sx + math.copysign(0.012, sx), y_cursor + sy_off * math.cos(rad), z_cursor + sy_off * math.sin(rad)),
                          rot=(0, math.pi * 0.5, 0), segs=12, mat='bronze')
        # Subtle rear amp module plate + micro status LED
        b.add_box((0.28, 0.018, cab_h * 0.68),
                  loc=(0.0, y_cursor - ny * (cab_d * 0.49), z_cursor - nz * (cab_d * 0.49)),
                  rot=(rad, 0, 0), mat='gunmetal', bevel=0.003, segments=1)
        if idx in (0, 4):
            b.add_box((0.034, 0.008, 0.008),
                      loc=(0.35, y_cursor + ny * (cab_d * 0.506), z_cursor + nz * (cab_d * 0.506) - 0.06),
                      rot=(rad, 0, 0), mat='cyan_led' if idx == 0 else 'amber_led', bevel=0.001, segments=1)

        # Advance J-curve pivot cleanly downward & slightly backward for authentic curve
        z_cursor -= (cab_h + 0.022)
        y_cursor += 0.014 * idx

    return b.build(uv_scale=2.5)


# ---------------------------------------------------------------------------
# 3. HP_BAR_POS_AND_MATS (World-Baked East Bar POS Terminal + Rubber Bar Mat)
#    Exact R5 world bounds (Engine Y-up):
#      POS : X in [10.55..10.85], Y in [1.100..1.355], Z in [-12.90..-12.60]
#      Mat : X in [10.50..10.90], Y in [1.100..1.114], Z in [-5.65..-5.40]
#    Remember Blender (x, y, z) -> Engine (x, z, -y), so Engine Z = -12.75 => Blender Y = +12.75!
# ---------------------------------------------------------------------------
def build_bar_pos_and_mats():
    b = MultiMatBuilder('HP_BAR_POS_AND_MATS')
    explicit_uv_faces = []

    # ---- A. Sleek Cyberpunk Touchscreen POS Terminal (center: X=10.70, Y=12.75, Z_base=1.100) ----
    px, py, pz = 10.70, 12.75, 1.100

    # Weighted chamfered cast-gunmetal pedestal base + brushed bronze perimeter trim
    b.add_box((0.205, 0.220, 0.018), loc=(px, py, pz + 0.009), mat='gunmetal', bevel=0.005, segments=3)
    b.add_box((0.212, 0.226, 0.006), loc=(px, py, pz + 0.004), mat='bronze', bevel=0.002, segments=2)
    # Recessed rubber anti-slip pad under base
    b.add_box((0.188, 0.202, 0.004), loc=(px, py, pz + 0.002), mat='rubber', bevel=0.001, segments=1)

    # Articulated twin-spine anodized aluminum support neck rising from rear of base
    b.add_box((0.056, 0.095, 0.118), loc=(px - 0.030, py, pz + 0.074), rot=(0, math.radians(-18), 0),
              mat='gunmetal', bevel=0.006, segments=2)
    # Horizontal brushed bronze pivot hinge barrel at top of neck
    b.add_cyl(0.017, 0.017, 0.128, loc=(px - 0.010, py, pz + 0.132), rot=(math.pi * 0.5, 0, 0), segs=18, mat='bronze')
    b.add_cyl(0.012, 0.012, 0.140, loc=(px - 0.010, py, pz + 0.132), rot=(math.pi * 0.5, 0, 0), segs=16, mat='steel')

    # Main slim chamfered display housing tilted toward bartender (+X) at 36 deg from vertical
    # (normal points +X, +Z) -> rotate around Y by +36 deg? Wait:
    # Let's verify: local +X rotated by +ry around Y maps (1,0,0) -> (cos(ry), 0, -sin(ry));
    # so ry = -36 deg maps local +X -> (+cos 36, 0, +sin 36) = UP & EAST (toward bartender)!
    tilt = math.radians(-36.0)
    sc_x, sc_y, sc_z = px + 0.018, py, pz + 0.168
    scr_w_y = 0.272   # width along bar (Y)
    scr_h_z = 0.178   # height along tilted screen plane
    scr_t_x = 0.018   # slim chassis thickness

    # Machined gunmetal display chassis + brushed bronze chamfered edge trim
    b.add_box((scr_t_x, scr_w_y, scr_h_z), loc=(sc_x, sc_y, sc_z), rot=(0, tilt, 0),
              mat='gunmetal', bevel=0.0045, segments=3)
    b.add_box((scr_t_x * 0.55, scr_w_y + 0.006, scr_h_z + 0.006), loc=(sc_x - 0.003, sc_y, sc_z), rot=(0, tilt, 0),
              mat='bronze', bevel=0.003, segments=2)
    # Edge-to-edge glossy smoked glass bezel on front (+local X)
    rot_m = Euler((0, tilt, 0), 'XYZ').to_matrix().to_4x4()
    ctr = Vector((sc_x, sc_y, sc_z))
    nx_vec = (rot_m @ Vector((1, 0, 0))).normalized()
    b.add_box((0.005, scr_w_y - 0.008, scr_h_z - 0.008), loc=ctr + nx_vec * (scr_t_x * 0.5 + 0.001),
              rot=(0, tilt, 0), mat='glass', bevel=0.0012, segments=2)

    # Explicit UV-mapped Cyberpunk Cocktail POS UI active screen panel on bartender side (+local X)
    ui_w = (scr_w_y - 0.024) * 0.5
    ui_h = (scr_h_z - 0.022) * 0.5
    u_off = scr_t_x * 0.5 + 0.0052
    p0 = ctr + (rot_m @ Vector((u_off, -ui_w, -ui_h)))
    p1 = ctr + (rot_m @ Vector((u_off,  ui_w, -ui_h)))
    p2 = ctr + (rot_m @ Vector((u_off,  ui_w,  ui_h)))
    p3 = ctr + (rot_m @ Vector((u_off, -ui_w,  ui_h)))
    ui_face = b.add_uv_quad(p0, p1, p2, p3, mat='pos_ui')
    ui_face.normal_update()
    if ui_face.normal.dot(nx_vec) < 0.0:
        ui_face.normal_flip()
    explicit_uv_faces.append(ui_face)

    # Customer-facing sleek mini OLED tab bar on rear (-local X) facing guests (-X)
    b.add_box((0.008, 0.142, 0.048), loc=ctr - nx_vec * (scr_t_x * 0.5 + 0.003), rot=(0, tilt, 0),
              mat='glass', bevel=0.002, segments=2)
    b.add_box((0.004, 0.118, 0.010), loc=ctr - nx_vec * (scr_t_x * 0.5 + 0.0065), rot=(0, tilt, 0),
              mat='cyan_led', bevel=0.001, segments=1)

    # Side-mounted NFC / Credchip Tap Reader Dock on South (+Y in Engine = -Y in Blender) edge
    nfc_pos = ctr + (rot_m @ Vector((0.004, -(scr_w_y * 0.5 + 0.015), -0.012)))
    b.add_box((0.022, 0.028, 0.098), loc=nfc_pos, rot=(0, tilt, 0), mat='gunmetal', bevel=0.004, segments=2)
    b.add_box((0.006, 0.012, 0.048), loc=nfc_pos + nx_vec * 0.011, rot=(0, tilt, 0), mat='cyan_led', bevel=0.001, segments=1)
    # Tiny amber ready LED at bottom-right bezel
    led_pos = ctr + (rot_m @ Vector((u_off + 0.001, ui_w - 0.010, -(ui_h + 0.005))))
    b.add_box((0.003, 0.012, 0.003), loc=led_pos, rot=(0, tilt, 0), mat='amber_led')

    # ---- B. Molded Commercial Rubber Bartender Spill Mat (X=[10.50..10.90], Y=[5.40..5.65], Z=1.100) ----
    mx, my, mz = 10.70, 5.525, 1.100
    mw_x, mw_y = 0.400, 0.250
    # Flat vulcanized rubber base membrane
    b.add_box((mw_x, mw_y, 0.0045), loc=(mx, my, mz + 0.00225), mat='rubber', bevel=0.0015, segments=2)
    # Raised perimeter spill-containment border rim (4 rails)
    rim_h = 0.0125
    rim_t = 0.012
    b.add_box((mw_x, rim_t, rim_h), loc=(mx, my - mw_y * 0.5 + rim_t * 0.5, mz + rim_h * 0.5), mat='rubber', bevel=0.0025, segments=2)
    b.add_box((mw_x, rim_t, rim_h), loc=(mx, my + mw_y * 0.5 - rim_t * 0.5, mz + rim_h * 0.5), mat='rubber', bevel=0.0025, segments=2)
    b.add_box((rim_t, mw_y - 2 * rim_t, rim_h), loc=(mx - mw_x * 0.5 + rim_t * 0.5, my, mz + rim_h * 0.5), mat='rubber', bevel=0.0025, segments=2)
    b.add_box((rim_t, mw_y - 2 * rim_t, rim_h), loc=(mx + mw_x * 0.5 - rim_t * 0.5, my, mz + rim_h * 0.5), mat='rubber', bevel=0.0025, segments=2)
    # Commercial grid of molded cylindrical drainage nubs (16 x 9 = 144 tapered studs!)
    nx_studs, ny_studs = 16, 9
    for ix in range(nx_studs):
        sx = mx - (mw_x * 0.5 - 0.026) + ix * ((mw_x - 0.052) / (nx_studs - 1))
        for iy in range(ny_studs):
            sy = my - (mw_y * 0.5 - 0.024) + iy * ((mw_y - 0.048) / (ny_studs - 1))
            b.add_cyl(0.0048, 0.0034, 0.0082, loc=(sx, sy, mz + 0.0082), segs=8, mat='rubber', smooth=True)
    # Embossed brushed-bronze club badge inset on one corner rim
    b.add_box((0.062, 0.010, 0.003), loc=(mx - 0.135, my - mw_y * 0.5 + 0.006, mz + rim_h + 0.001), mat='bronze', bevel=0.001, segments=1)

    return b.build(uv_scale=3.0, explicit_uv_faces=explicit_uv_faces)


# ---------------------------------------------------------------------------
# Build, Save .blend, Export GLB, Orthogonalize Tangents & Report Stats
# ---------------------------------------------------------------------------
objs = [
    build_stage_monitor(),
    build_line_array(),
    build_bar_pos_and_mats(),
]

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

for o in scene.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]

bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_yup=True,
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

stats = {}
for o in objs:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    tris = len(bm.faces)
    bm.free()
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    # Report in Engine Y-up metres (x, z, -y)
    ex = [p.x for p in bb]
    ey = [p.z for p in bb]
    ez = [-p.y for p in bb]
    stats[o.name] = {
        'tris': tris,
        'materials': len(o.data.materials),
        'engineBoundsM': {
            'x': [round(min(ex), 4), round(max(ex), 4)],
            'y': [round(min(ey), 4), round(max(ey), 4)],
            'z': [round(min(ez), 4), round(max(ez), 4)],
        },
    }

(ROOT / 'step1-highpoly-stats.json').write_text(json.dumps(stats, indent=2))
print('STEP1_HIGHPOLY_OK', json.dumps(stats))
