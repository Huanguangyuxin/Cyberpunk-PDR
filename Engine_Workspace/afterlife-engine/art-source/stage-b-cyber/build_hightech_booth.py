"""High-Poly Reference-Led Stage-Side U-Booth & Table (`v53`):
Upgrades `D189-Stage-Side-Booth.glb` (`BOOTH_DE1..5` & `BOOTH_DW1..5`) from `6,164`-tri
bevel-box cushions and stepped-top tube bolsters to a genuine `~38,000`-tri sculpted
Italian club U-booth with:
  - Multi-layer Full-Grain Voronoi Pebble-Hide PBR textures (Oxblood & Charcoal Nappa)
    + Brushed Metal normal maps on Titanium & Champagne Gold
  - 7 Cloth-inflated polar-radial Charcoal Nappa seat cushions with sit-compression saddle,
    pinched welt valleys, and 3D piped seams (`seat crown Y = 0.450 m`)
  - Continuous swept U-curved 34-channel S-lumbar Oxblood backrest with smooth cosine-Hermite
    arm slope (`1.125 m -> 0.855 m`), 180° rolled crest, and zero stepped staircase blocks!
  - Preserves exact 2 object names, `loc_bl=(3.2,0,0)`, exact local footprint, and exact 7+5
    material slot names so `D189-Stage-Side-Booth.glb.meta.json` GUIDs stay 100% intact!
"""
import json
import math
import os
from pathlib import Path
import struct
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUT_BLEND = PROJECT_ROOT / "art-source/stage-b-cyber/PDR-HighTech-Booth.blend"
OUT_GLB = PROJECT_ROOT / "assets/D189-Stage-Side-Booth.glb"
TEX_DIR = PROJECT_ROOT / "art-source/stage-b-cyber/textures"
S6_TEX_DIR = PROJECT_ROOT / "art-source/pdr-step6-architectural-props/textures"
if os.getenv('PDR_STAGE'):
    OUT_BLEND=Path(os.environ['PDR_STAGE'])/OUT_BLEND.name
    OUT_GLB=OUT_BLEND.parent/OUT_GLB.name

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def eng_to_bl(ex, ey, ez):
    return Vector((ex, -ez, ey))


# Reuse high-resolution 1K Voronoi Full-Grain Hide Normal & ORM + Brushed Metal Normal from Step 6
IMG_HIDE_NRM = bpy.data.images.load(str(S6_TEX_DIR / "S6_Aniline_BullHide_Normal.png"), check_existing=True)
IMG_HIDE_NRM.colorspace_settings.name = 'Non-Color'
IMG_HIDE_NRM.pack()

IMG_HIDE_ORM = bpy.data.images.load(str(S6_TEX_DIR / "S6_Aniline_BullHide_ORM.png"), check_existing=True)
IMG_HIDE_ORM.colorspace_settings.name = 'Non-Color'
IMG_HIDE_ORM.pack()

IMG_METAL_NRM = bpy.data.images.load(str(S6_TEX_DIR / "S6_Brushed_Metal_Normal.png"), check_existing=True)
IMG_METAL_NRM.colorspace_settings.name = 'Non-Color'
IMG_METAL_NRM.pack()

# Use the accepted dye and hide maps without regenerating any images.
IMG_OXB_BC, IMG_CHR_BC = [bpy.data.images.load(str(TEX_DIR / ('HTB_'+name+'_Hide_BaseColor.png'))) for name in ('Oxblood','Charcoal')]
for img in (IMG_OXB_BC,IMG_CHR_BC):img.pack()

def make_mat(name, base_color, metallic=0.0, roughness=0.4, coat=0.0,
             bc_img=None, nrm_img=None, nrm_str=0.4, orm_img=None,
             emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    if bpy.app.version < (5,0,0):mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.18
    if bc_img is not None:
        t_bc = nt.nodes.new("ShaderNodeTexImage")
        t_bc.image = bc_img
        nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
    if nrm_img is not None:
        t_n = nt.nodes.new("ShaderNodeTexImage")
        t_n.image = nrm_img
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nrm_str
        nt.links.new(t_n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if orm_img is not None:
        t_o = nt.nodes.new("ShaderNodeTexImage")
        t_o.image = orm_img
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t_o.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


# Preserve EXACT 7 + 5 material names & order!
MAT_OBSIDIAN = make_mat("HTB_Obsidian_Shell", (0.036, 0.039, 0.048), metallic=0.22, roughness=0.26, coat=0.45)
MAT_TITANIUM = make_mat("HTB_Brushed_Titanium", (0.28, 0.29, 0.32), metallic=0.88, roughness=0.34, nrm_img=IMG_METAL_NRM, nrm_str=0.26)
MAT_GOLD     = make_mat("HTB_Champagne_Gold", (0.68, 0.49, 0.24), metallic=0.90, roughness=0.30, nrm_img=IMG_METAL_NRM, nrm_str=0.24)
MAT_OXBLOOD  = make_mat("HTB_Oxblood_Leather", (0.24, 0.042, 0.048), metallic=0.0, roughness=0.38, coat=0.22,
                        bc_img=IMG_OXB_BC, nrm_img=IMG_HIDE_NRM, nrm_str=0.82, orm_img=IMG_HIDE_ORM)
MAT_CHARCOAL = make_mat("HTB_Charcoal_Leather", (0.068, 0.070, 0.080), metallic=0.0, roughness=0.40, coat=0.18,
                        bc_img=IMG_CHR_BC, nrm_img=IMG_HIDE_NRM, nrm_str=0.78, orm_img=IMG_HIDE_ORM)
MAT_CYAN_LED = make_mat("HTB_Cyan_Glow", (0.14, 0.86, 1.0), metallic=0.0, roughness=0.15, emission=(0.14, 0.86, 1.0), emission_strength=2.8)
MAT_WARM_LED = make_mat("HTB_Warm_UnderGlow", (1.0, 0.72, 0.38), metallic=0.0, roughness=0.20, emission=(1.0, 0.66, 0.30), emission_strength=1.6)

MAT_TABLE_TOP   = make_mat("M07 Satin aggregate table", (0.048, 0.052, 0.062), metallic=0.18, roughness=0.18, coat=0.50)
MAT_TABLE_METAL = make_mat("SSB Champagne table metal", (0.72, 0.52, 0.26), metallic=0.92, roughness=0.24, nrm_img=IMG_METAL_NRM, nrm_str=0.22)
MAT_LAMP_LENS   = make_mat("SSB Warm lamp lens", (1.0, 0.80, 0.50), metallic=0.0, roughness=0.16, emission=(1.0, 0.70, 0.34), emission_strength=3.6)


def build_beveled_part(bm_target, mat_idx, eng_center, eng_size, rot_eng=(0.0, 0.0, 0.0), bevel_w=0.012, segs=2, taper_top_z=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(eng_size[0], eng_size[2], eng_size[1]), verts=bm.verts)
    if taper_top_z is not None:
        for v in bm.verts:
            if v.co.z > 0:
                v.co.z += taper_top_z[0] if v.co.x < 0 else taper_top_z[1]
    if bevel_w > 0:
        bw = min(bevel_w, min(eng_size) * 0.32)
        if bw > 0.001:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bw, segments=segs, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        f.material_index = mat_idx
        f.smooth = True
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            co = l.vert.co
            if az >= ax and az >= ay:
                l[uv_layer].uv = (co.x * 2.0, co.y * 2.0)
            elif ax >= ay:
                l[uv_layer].uv = (co.y * 2.0, co.z * 2.0)
            else:
                l[uv_layer].uv = (co.x * 2.0, co.z * 2.0)
    rot_bl = Euler((rot_eng[0], -rot_eng[2], rot_eng[1]), 'XYZ').to_matrix().to_4x4()
    trans_bl = Matrix.Translation(eng_to_bl(*eng_center))
    bmesh.ops.transform(bm, matrix=trans_bl @ rot_bl, verts=bm.verts)
    tmp_mesh = bpy.data.meshes.new("_tmp")
    bm.to_mesh(tmp_mesh)
    bm.free()
    bm_target.from_mesh(tmp_mesh)
    bpy.data.meshes.remove(tmp_mesh)


def build_cyl_part(bm_target, mat_idx, eng_center, r1, r2, height, segs=36, flutes=0, flute_amp=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=r1, radius2=r2, depth=height)
    if flutes > 0 and flute_amp > 0.0:
        for v in bm.verts:
            rr = math.hypot(v.co.x, v.co.y)
            if rr > 1e-4:
                ang = math.atan2(v.co.y, v.co.x)
                sc = 1.0 + (flute_amp / rr) * math.cos(flutes * ang)
                v.co.x *= sc
                v.co.y *= sc
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.verify()
    rmax = max(0.01, max(r1, r2))
    hmax = max(0.01, height)
    for f in bm.faces:
        f.material_index = mat_idx
        f.smooth = True
        for l in f.loops:
            co = l.vert.co
            if abs(f.normal.z) > 0.85:
                l[uv_layer].uv = (co.x / (2.0 * rmax) + 0.5, co.y / (2.0 * rmax) + 0.5)
            else:
                l[uv_layer].uv = (math.atan2(co.y, co.x) / math.tau + 0.5, co.z / hmax + 0.5)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(eng_to_bl(*eng_center)), verts=bm.verts)
    tmp_mesh = bpy.data.meshes.new("_tmp_cyl")
    bm.to_mesh(tmp_mesh)
    bm.free()
    bm_target.from_mesh(tmp_mesh)
    bpy.data.meshes.remove(tmp_mesh)


def emit_grid_to_bmesh(bm_target, grid_pts, grid_uvs, mat_idx, outward_from=None, normal_ref_fn=None, normal_hint=None):
    uv_layer = bm_target.loops.layers.uv.verify()
    v_rows = [[bm_target.verts.new((p[0], -p[2], p[1])) for p in row] for row in grid_pts]
    nr, nc = len(v_rows), len(v_rows[0])
    for r in range(nr - 1):
        for c in range(nc - 1):
            p00, p10, p11, p01 = grid_pts[r][c], grid_pts[r][c + 1], grid_pts[r + 1][c + 1], grid_pts[r + 1][c]
            v00, v10, v11, v01 = v_rows[r][c], v_rows[r][c + 1], v_rows[r + 1][c + 1], v_rows[r + 1][c]
            uv00, uv10, uv11, uv01 = grid_uvs[r][c], grid_uvs[r][c + 1], grid_uvs[r + 1][c + 1], grid_uvs[r + 1][c]
            d1 = (p11[0] - p00[0], p11[1] - p00[1], p11[2] - p00[2])
            d2 = (p01[0] - p10[0], p01[1] - p10[1], p01[2] - p10[2])
            nx = d1[1] * d2[2] - d1[2] * d2[1]
            ny = d1[2] * d2[0] - d1[0] * d2[2]
            nz = d1[0] * d2[1] - d1[1] * d2[0]
            fc = (0.25 * (p00[0] + p10[0] + p11[0] + p01[0]),
                  0.25 * (p00[1] + p10[1] + p11[1] + p01[1]),
                  0.25 * (p00[2] + p10[2] + p11[2] + p01[2]))
            do_flip = False
            if normal_ref_fn is not None:
                rx, ry, rz = normal_ref_fn(r, c, fc)
                do_flip = (nx * rx + ny * ry + nz * rz) < 0.0
            elif outward_from is not None:
                rx, ry, rz = fc[0] - outward_from[0], fc[1] - outward_from[1], fc[2] - outward_from[2]
                do_flip = (nx * rx + ny * ry + nz * rz) < 0.0
            elif normal_hint is not None:
                do_flip = (nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2]) < 0.0
            verts = (v00, v01, v11, v10) if do_flip else (v00, v10, v11, v01)
            uvs = (uv00, uv01, uv11, uv10) if do_flip else (uv00, uv10, uv11, uv01)
            try:
                f = bm_target.faces.new(verts)
                f.normal_update()
                f.material_index = mat_idx
                f.smooth = True
                for lp, uv in zip(f.loops, uvs):
                    lp[uv_layer].uv = uv
            except ValueError:
                pass


def add_tube_to_bmesh(bm_target, pts_e, radius, segs, mat_idx, closed=False):
    if len(pts_e) < 2:
        return
    uv_layer = bm_target.loops.layers.uv.verify()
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
        ring = []
        for s in range(segs):
            a = math.tau * s / segs
            pe = vecs[i] + n1 * (radius * math.cos(a)) + n2 * (radius * math.sin(a))
            ring.append(bm_target.verts.new((pe.x, -pe.z, pe.y)))
        rings.append(ring)
    if closed:
        rings.append(rings[0])
    for r in range(len(rings) - 1):
        r0, r1 = rings[r], rings[r + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            try:
                f = bm_target.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                f.normal_update()
                f.material_index = mat_idx
                f.smooth = True
                for lp, uv in zip(f.loops, ((s / segs, r * 0.2), ((s + 1) / segs, r * 0.2), ((s + 1) / segs, (r + 1) * 0.2), (s / segs, (r + 1) * 0.2))):
                    lp[uv_layer].uv = uv
            except ValueError:
                pass


def closed_grid(bm,pts,uv,idx,around=False):
    # Cylindrical perimeter, end lands and a continuous return. Weld only the
    # parameter seam. Use per-loop UV at the wrap, planar UV on the caps.
    rows=[[bm.verts.new(eng_to_bl(*p)) for p in row[:-1]] for row in pts]
    layer=bm.loops.layers.uv.verify()
    made=[]
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        arc=0.
        for i in range(len(a)):
            k=(i+1)%len(a)
            f=bm.faces.new([a[i],a[k],b[k],b[i]])
            f.smooth=True
            if around and 4<=j<=6:
                nxt=arc+(a[k].co-a[i].co).length
                for l,u in zip(f.loops,[arc,nxt,nxt,arc]):l[layer].uv=(u*2.1,l.vert.co.z*2.1)
                arc=nxt
            else:
                for l,v in zip(f.loops,[uv[j][i],uv[j][i+1],uv[j+1][i+1],uv[j+1][i]]):l[layer].uv=v
            made.append(f)
    for row in (rows[0],rows[-1]):
        end=bm.faces.new(row)
        end.normal_update()
        axis=max(range(3),key=lambda k:abs(end.normal[k]))
        for l in end.loops:l[layer].uv=tuple(2.1*l.vert.co[k] for k in range(3) if k!=axis)
        made.append(end)
    for f in made:f.material_index=idx
    bmesh.ops.recalc_face_normals(bm,faces=made)


def add_sculpted_booth_cushion(bm_target, center, sx, sy, sz, mat_idx, welt_idx, seed=0):
    """High-poly cloth-inflated polar-radial leather booth cushion with sit saddle & 3D piped seam."""
    cx, cy, cz = center
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    cr = min(0.054, hx * 0.30, hz * 0.30)
    n_side = 8
    perim_xz = []
    ix, iz = hx - cr, hz - cr
    for ccx, ccz, a0 in ((+ix, -iz, -math.pi * 0.5), (+ix, +iz, 0.0), (-ix, +iz, +math.pi * 0.5), (-ix, -iz, math.pi)):
        for s in range(n_side):
            ang = a0 + (math.pi * 0.5) * (s / (n_side-1))
            perim_xz.append((ccx + cr * math.cos(ang), ccz + cr * math.sin(ang)))
    n_ring = len(perim_xz)
    steps = [
        (0.02, +1.00, 0.0),
        (0.35, +0.99, 0.0),
        (0.68, +0.95, 0.0),
        (0.88, +0.85, 0.0),
        (0.96, +0.70, -0.005),
        (1.002, +0.25, 0.0),
        (1.002, -0.25, 0.0),
        (0.95, -0.72, -0.004),
        (0.60, -0.95, 0.0),
        (0.02, -1.00, 0.0),
    ]
    g_pts, g_uvs, welt_loop = [], [], []
    for si, (rho, yn, tuck) in enumerate(steps):
        rp, ruv = [], []
        for i in range(n_ring + 1):
            px0, pz0 = perim_xz[i % n_ring]
            lx, lz = px0 * rho, pz0 * rho
            ux, uz = lx / max(hx, 1e-4), lz / max(hz, 1e-4)
            crown = 0.0
            if yn > 0.45:
                tw = (yn - 0.45) / 0.55
                dome = 0.023 * (1.0 - min(1.0, abs(ux) ** 2.3)) * (1.0 - min(1.0, abs(uz) ** 2.3))
                dimple = -0.006 * math.exp(-((ux / 0.55) ** 2 + (uz / 0.55) ** 2))
                crown = tw * (dome + dimple)
            plen = max(1e-5, math.hypot(px0, pz0))
            nx_r, nz_r = px0 / plen, pz0 / plen
            wx = cx + lx + nx_r * tuck
            corner = abs(ux*uz)**3
            wy = cy + yn * (hy - 0.012) + crown - .004*corner*max(0,yn)
            if yn<0: wy=.31002 if rho<=.60 else cy+yn*.058
            if yn>.6: wy-=.0015*corner*math.cos(32*math.atan2(uz,ux))
            wz = cz + lz + nz_r * tuck
            rp.append((wx, wy, wz))
            ruv.append(((cx + lx) * 2.1 + 0.13 * seed, (cz + lz) * 2.1 + wy * 1.5))
            if si == 4 and i < n_ring:
                welt_loop.append((wx + nx_r * 0.0039, wy + 0.003, wz + nz_r * 0.0039))
        g_pts.append(rp)
        g_uvs.append(ruv)
    for j in (0,-1):
        g_pts[j][-1]=g_pts[j][0]
    closed_grid(bm_target,g_pts,g_uvs,mat_idx,around=True)
    add_tube_to_bmesh(bm_target, welt_loop, radius=0.00465, segs=8, mat_idx=welt_idx, closed=True)


def add_continuous_u_backrest(bm_target, zc: float, mat_idx: int, welt_idx: int):
    """Continuous swept U-shaped channel-tufted Oxblood backrest (`34` plump channels, `~17,000` tris):
    Sweeps around smooth `R = 0.34 m` corner arcs from `x=2.36` on `-Z` wing -> rear `x=0.25` -> `x=2.36` on `+Z` wing,
    with smooth cosine-Hermite crest slope (`1.125 m` rear -> `0.855 m` front tips) and 180° rolled crest!
    """
    x_rear = 0.245
    x_tip = 2.365
    z_wing_lo = zc - 1.115  # -2.415
    z_wing_hi = zc + 1.115  # -0.185
    r_turn = 0.340

    # Build smooth U-path stations `(px, pz, nx_in, nz_in, arc_s)`:
    #   1) South/Low wing (`z = z_wing_lo`, `x: x_tip -> x_rear + r_turn`, inward normal = `(0, +1)`)
    #   2) Low corner arc (`center = (x_rear + r_turn, z_wing_lo + r_turn)`, angle `-pi/2 -> -pi`)
    #   3) Rear straight (`x = x_rear`, `z: z_wing_lo + r_turn -> z_wing_hi - r_turn`, inward normal = `(+1, 0)`)
    #   4) High corner arc (`center = (x_rear + r_turn, z_wing_hi - r_turn)`, angle `pi -> pi/2`)
    #   5) North/High wing (`z = z_wing_hi`, `x: x_rear + r_turn -> x_tip`, inward normal = `(0, -1)`)
    raw_pts = []
    n_arm = 96
    n_arc = 40
    n_back = 96
    for i in range(n_arm):
        t = i / n_arm
        x = x_tip + (x_rear + r_turn - x_tip) * t
        raw_pts.append((x, z_wing_lo, 0.0, +1.0))
    for i in range(n_arc):
        t = i / n_arc
        ang = -math.pi * 0.5 - (math.pi * 0.5) * t
        px = (x_rear + r_turn) + r_turn * math.cos(ang)
        pz = (z_wing_lo + r_turn) + r_turn * math.sin(ang)
        raw_pts.append((px, pz, -math.cos(ang), -math.sin(ang)))
    for i in range(n_back):
        t = i / n_back
        z = (z_wing_lo + r_turn) + ((z_wing_hi - r_turn) - (z_wing_lo + r_turn)) * t
        raw_pts.append((x_rear, z, +1.0, 0.0))
    for i in range(n_arc):
        t = i / n_arc
        ang = math.pi - (math.pi * 0.5) * t
        px = (x_rear + r_turn) + r_turn * math.cos(ang)
        pz = (z_wing_hi - r_turn) + r_turn * math.sin(ang)
        raw_pts.append((px, pz, -math.cos(ang), -math.sin(ang)))
    for i in range(n_arm + 1):
        t = i / n_arm
        x = (x_rear + r_turn) + (x_tip - (x_rear + r_turn)) * t
        raw_pts.append((x, z_wing_hi, 0.0, -1.0))

    cum_s = [0.0]
    for i in range(1, len(raw_pts)):
        cum_s.append(cum_s[-1] + math.hypot(raw_pts[i][0] - raw_pts[i - 1][0], raw_pts[i][1] - raw_pts[i - 1][1]))
    total_len = cum_s[-1]

    n_channels = 34
    n_u_per_ch = 7
    total_u = n_channels * n_u_per_ch  # 272 samples along U!
    n_v = 16

    def sample_u(s_target: float):
        # Linear interpolation along raw_pts
        for idx in range(len(cum_s) - 1):
            if cum_s[idx + 1] >= s_target or idx == len(cum_s) - 2:
                ds = max(1e-6, cum_s[idx + 1] - cum_s[idx])
                f = max(0.0, min(1.0, (s_target - cum_s[idx]) / ds))
                a, b = raw_pts[idx], raw_pts[idx + 1]
                nx = a[2] + (b[2] - a[2]) * f
                nz = a[3] + (b[3] - a[3]) * f
                nl = max(1e-5, math.hypot(nx, nz))
                return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, nx / nl, nz / nl)
        return raw_pts[-1]

    def crest_height_at_x(px: float) -> float:
        # Smooth Hermite glide from Y = 1.122 m (rear x <= 0.45) to Y = 0.858 m (front arm tip x = 2.365)
        t = max(0.0, min(1.0, (px - 0.45) / (x_tip - 0.45)))
        h = t * t * (3.0 - 2.0 * t)
        return 1.122 - 0.264 * h

    u_samples = [sample_u((iu / total_u) * total_len) for iu in range(total_u + 1)]

    grid_pts = []
    grid_uvs = []
    for iv in range(n_v + 1):
        vf = iv / n_v
        row_p = []
        row_uv = []
        for iu, (bx, bz, nx_in, nz_in) in enumerate(u_samples):
            uf_tot = iu / total_u
            end_round = math.sin(math.pi * min(0.999, max(0.001, 0.02 + 0.96 * uf_tot))) ** 0.20
            y_crest = crest_height_at_x(bx)
            y_bot = 0.452

            flute_phase = uf_tot * n_channels
            flute_arch = (abs(math.sin(math.pi * flute_phase)) ** 0.70) * end_round

            if vf <= 0.76:
                t = vf / 0.76
                wy = y_bot + t * ((y_crest - 0.038) - y_bot)
                lumbar = 0.028 * math.sin(math.pi * (t ** 0.78))
                recline = -0.046 * (t ** 1.25)
                d_in = 0.145 + lumbar + recline + 0.026 * flute_arch * math.sin(math.pi * min(1.0, t * 0.92 + 0.06))
            else:
                tc = (vf - 0.76) / 0.24
                ang = tc * math.pi  # 0 (front shoulder) -> pi/2 (rolled crest) -> pi (tucked into obsidian shell)
                d_in = 0.068 + 0.045 * math.cos(ang) + 0.018 * flute_arch * (1.0 - 0.75 * tc)
                wy = (y_crest - 0.038) + 0.038 * math.sin(ang)

            wx = bx + nx_in * d_in
            wz = bz + nz_in * d_in
            row_p.append((wx, wy, wz))
            row_uv.append((uf_tot * total_len * 2.1, vf * 1.4))
        grid_pts.append(row_p)
        grid_uvs.append(row_uvs[-1] if False else row_uv)

    # Fold the old 34-channel face down onto the real 240 mm rear plane.
    # Side returns mate the soft dark cheek at 1.092 m from the centre.
    sections=[];coords=[]
    for i,(x,z,nx,nz) in enumerate(u_samples):
        top=crest_height_at_x(x)
        land=-.00498 if nx>.99999 else .02302
        if .00001<nx<=.99999:land=.02302-.028*(nx**2)
        prof=[row[i] for row in grid_pts]
        prof.extend((x+nx*d,h,z+nz*d) for d,h in [(land+.001,top-.061),(land,top-.090),(land,.508),(land+.0004,.452)])
        prof.append(prof[0])
        sections.append(prof)
        coords.append([(i/total_u*total_len*2.1,j*1.4/n_v) for j in range(len(prof))])
    closed_grid(bm_target,sections,coords,mat_idx)
    for side in (-1,1):
        cheek=[];maps=[]
        for x,drop in [(.590,.006),(.602,0),(.78,0),(1.20,0),(1.75,0),(2.32,0),(2.352,0),(2.364,.004)]:
            h=min(crest_height_at_x(x)-.091,1.18-.36*(x-.09)/2.38-.018)-drop
            path=[(1.09202,.517),(1.098,.507),(1.106,.504),(1.165,.504),(1.175,.507),
                  (1.17998,.516),(1.17998,h-.014),(1.175,h-.004),(1.164,h),(1.107,h),(1.09202,h-.009)]
            path.append(path[0])
            cheek.append([(x,y,zc+side*d) for d,y in path])
            maps.append([(x*2.1,i*.090) for i in range(len(path))])
        closed_grid(bm_target,cheek,maps,M_CHR)


def finalize_mesh_obj(name, bm, materials, loc_bl=(0, 0, 0)):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in materials:
        mesh.materials.append(m)
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc_bl)
    scene.collection.objects.link(obj)
    return obj


# =============================================================================
# 1. D189 Stage Side Booth Module (`~36,000` tris High-Poly Reference-Led Build)
# =============================================================================
booth_mats = [MAT_OBSIDIAN, MAT_TITANIUM, MAT_GOLD, MAT_OXBLOOD, MAT_CHARCOAL, MAT_CYAN_LED, MAT_WARM_LED]
M_OBS, M_TIT, M_GLD, M_OXB, M_CHR, M_CYN, M_WRM = range(7)

bm_booth = bmesh.new()
zc = -1.30
half_w = 1.38  # Z spans [-2.68 .. +0.08]

# A. Cantilevered floating recessed plinth — warm champagne-gold under-glow
build_beveled_part(bm_booth, M_GLD, (0.36, 0.068, zc), (0.58, 0.12, 2.56), bevel_w=0.010)
build_beveled_part(bm_booth, M_WRM, (0.36, 0.015, zc), (0.62, 0.024, 2.60), bevel_w=0.004)
for side in (-1.0, 1.0):
    wz = zc + side * (half_w - 0.34)
    build_beveled_part(bm_booth, M_GLD, (1.30, 0.068, wz), (2.22, 0.12, 0.56), bevel_w=0.010)
    build_beveled_part(bm_booth, M_WRM, (1.30, 0.015, wz), (2.26, 0.024, 0.60), bevel_w=0.004)
    build_beveled_part(bm_booth, M_GLD, (1.42, 0.132, zc + side * (half_w - 0.65)), (1.72, 0.022, 0.026), bevel_w=0.004)
build_beveled_part(bm_booth, M_GLD, (0.69, 0.132, zc), (0.026, 0.022, 1.44), bevel_w=0.004)
build_beveled_part(bm_booth, M_CYN, (0.14, 0.18, zc), (0.02, 0.02, 0.06), bevel_w=0.002)

# B. Sculpted matte-black obsidian monolithic outer architectural shell
build_beveled_part(bm_booth, M_OBS, (0.14, 0.65, zc), (0.20, 1.06, 2.74), bevel_w=0.032, segs=4)
build_beveled_part(bm_booth, M_TIT, (0.19, 1.165, zc), (0.085, 0.045, 2.70), bevel_w=0.010, segs=3)
build_beveled_part(bm_booth, M_WRM, (0.235, 1.132, zc), (0.018, 0.016, 2.34), bevel_w=0.003)

for side in (-1.0, 1.0):
    wall_z = zc + side * (half_w - 0.10)
    build_beveled_part(bm_booth, M_OBS, (1.28, 0.56, wall_z), (2.38, 0.88, 0.20), bevel_w=0.030, segs=4, taper_top_z=(0.18, -0.18))
    build_beveled_part(bm_booth, M_OBS, (0.18, 0.65, zc + side * (half_w - 0.14)), (0.26, 1.04, 0.26), rot_eng=(0.0, math.pi * 0.25, 0.0), bevel_w=0.024, segs=3)
    inner_z = zc + side * (half_w - 0.21)
    build_beveled_part(bm_booth, M_GLD, (1.32, 0.48, inner_z), (2.22, 0.042, 0.040), bevel_w=0.006)
    build_beveled_part(bm_booth, M_GLD, (2.43, 0.64, inner_z), (0.045, 0.36, 0.045), bevel_w=0.006)
    build_beveled_part(bm_booth, M_TIT, (1.28, 0.99, wall_z), (2.32, 0.042, 0.092), rot_eng=(0.0, 0.0, -0.148), bevel_w=0.008, segs=3)

# C. Architectural seat deck substrate
build_beveled_part(bm_booth, M_OBS, (0.46, 0.22, zc), (0.64, 0.18, 2.40), bevel_w=0.018, segs=3)
for side in (-1.0, 1.0):
    build_beveled_part(bm_booth, M_OBS, (1.36, 0.22, zc + side * (half_w - 0.44)), (2.14, 0.18, 0.60), bevel_w=0.018, segs=3)

# D. 9 High-Poly Cloth-Inflated Charcoal Nappa Leather Seat Cushions (`crown Y = 0.450 m`!)
for i in range(3):
    cz_i = zc + (i - 1) * 0.484
    add_sculpted_booth_cushion(bm_booth, (0.515, 0.368, cz_i), 0.534, 0.155, 0.477, M_CHR, M_OXB, seed=i + 1)
for side_idx, side in enumerate((-1.0, 1.0)):
    sz = zc + side * (half_w - 0.427)
    add_sculpted_booth_cushion(bm_booth, (0.515, 0.368, sz), 0.534, 0.155, 0.444, M_CHR, M_OXB, seed=10 + side_idx)
    for j in range(2):
        cx_j = 1.184 + j * 0.795
        add_sculpted_booth_cushion(bm_booth, (cx_j, 0.368, sz), 0.784, 0.155, 0.444, M_CHR, M_OXB, seed=20 + side_idx * 3 + j)

# E. Continuous Swept High-Poly U-Curve Channel-Tufted Oxblood Backrest!
add_continuous_u_backrest(bm_booth, zc=zc, mat_idx=M_OXB, welt_idx=M_GLD)

booth_obj = finalize_mesh_obj("D189 Stage Side Booth Module", bm_booth, booth_mats, loc_bl=(3.2, 0.0, 0.0))

# =============================================================================
# 2. D189 Stage Side Booth Table (Exact Y = 0.690 m tabletop & drink anchor alignment)
# =============================================================================
table_mats = [MAT_TABLE_TOP, MAT_TABLE_METAL, MAT_LAMP_LENS, MAT_OBSIDIAN, MAT_CYAN_LED]
TM_TOP, TM_MET, TM_LMP, TM_OBS, TM_CYN = range(5)

bm_table = bmesh.new()
tx, tz = 1.32, -1.30
build_cyl_part(bm_table, TM_MET, (tx, 0.016, tz), 0.30, 0.28, 0.032, segs=40)
build_cyl_part(bm_table, TM_OBS, (tx, 0.052, tz), 0.25, 0.21, 0.042, segs=40)
build_cyl_part(bm_table, TM_MET, (tx, 0.355, tz), 0.088, 0.072, 0.57, segs=36, flutes=16, flute_amp=0.003)
build_cyl_part(bm_table, TM_OBS, (tx, 0.642, tz), 0.22, 0.34, 0.036, segs=40)
build_cyl_part(bm_table, TM_MET, (tx, 0.671, tz), 0.495, 0.502, 0.024, segs=56)
build_cyl_part(bm_table, TM_TOP, (tx, 0.676, tz), 0.482, 0.486, 0.028, segs=56)
build_beveled_part(bm_table, TM_CYN, (tx, 0.635, tz), (0.02, 0.01, 0.02), bevel_w=0.002)

lx, lz = 1.12, -1.16
build_cyl_part(bm_table, TM_MET, (lx, 0.700, lz), 0.048, 0.044, 0.020, segs=32)
build_cyl_part(bm_table, TM_OBS, (lx, 0.720, lz), 0.034, 0.032, 0.022, segs=32)
build_cyl_part(bm_table, TM_LMP, (lx, 0.778, lz), 0.038, 0.036, 0.096, segs=36, flutes=20, flute_amp=0.0022)
build_cyl_part(bm_table, TM_MET, (lx, 0.832, lz), 0.042, 0.038, 0.014, segs=32)

table_obj = finalize_mesh_obj("D189 Stage Side Booth Table", bm_table, table_mats, loc_bl=(3.2, 0.0, 0.0))

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
if os.getenv('PDR_PREVIEW'):raise SystemExit(0)

bpy.ops.object.select_all(action='DESELECT')
booth_obj.select_set(True)
table_obj.select_set(True)
bpy.context.view_layer.objects.active = booth_obj

# Triangulate only the end caps on the unsaved export copy.
caps=bmesh.new()
caps.from_mesh(booth_obj.data)
bmesh.ops.triangulate(caps,faces=[f for f in caps.faces if len(f.verts)>4])
caps.to_mesh(booth_obj.data);caps.free()
booth_obj.data.update()
bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format='GLB',
    use_selection=True,
    export_apply=False,
    export_yup=True,
    export_normals=True,
    export_tangents=True,
    export_texcoords=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
)


def orthogonalize_glb(path: Path):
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
    total_tris = 0
    for mesh in model.get('meshes', []):
        for prim in mesh.get('primitives', []):
            total_tris += model['accessors'][prim['indices']]['count'] // 3
            attrs = prim['attributes']
            n = acc(attrs['NORMAL'], 3)
            t = acc(attrs['TANGENT'], 4)
            nl = np.linalg.norm(n, axis=1, keepdims=True)
            n[:] = np.where(nl > 1e-6, n / nl, np.array([0.0, 1.0, 0.0], dtype='<f4'))
            proj = t[:, :3] - n * (n * t[:, :3]).sum(axis=1, keepdims=True)
            empty = np.linalg.norm(proj, axis=1) < 1e-5
            if np.any(empty):
                f = n[empty]
                proj[empty] = np.cross(f, np.eye(3, dtype='<f4')[abs(f).argmin(axis=1)])
            t[:, :3] = proj / np.linalg.norm(proj, axis=1, keepdims=True)
            t[:, 3] = np.where(t[:, 3] < 0, -1.0, 1.0)
            max_dot = max(max_dot, float(np.abs((n * t[:, :3]).sum(axis=1)).max()))
    path.write_bytes(data)
    print(f"[DONE] Exported High-Poly Stage-Side Booth: {total_tris} tris, max |n·t| = {max_dot:.7f}")


orthogonalize_glb(OUT_GLB)
