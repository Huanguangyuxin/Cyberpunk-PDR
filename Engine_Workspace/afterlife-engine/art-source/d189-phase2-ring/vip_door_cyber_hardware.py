"""High-poly machined Cyberpunk VIP corridor access terminal & floating standoff room plaque.

Authored in Blender metres (x, d, h) -> glTF/Engine (x, h, -d).
Every piece is manifold, box-UV-projected in metre scale, bevelled, and triangulated cleanly
to match the approved Black Sapphire / Cyberpunk industrial reference.
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector


WALL_FACE_X = 17.546  # Limestone corridor panel outer face (17.516 + 0.030 setback)


def _uv_box_project(mesh, scale=2.0):
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        nx, ny, nz = poly.normal
        ax, ay, az = abs(nx), abs(ny), abs(nz)
        if ax >= ay and ax >= az:
            u_ax, v_ax, sgn = 1, 2, math.copysign(1.0, nx)
        elif ay >= az:
            u_ax, v_ax, sgn = 0, 2, -math.copysign(1.0, ny)
        else:
            u_ax, v_ax, sgn = 0, 1, math.copysign(1.0, nz)
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv = (sgn * co[u_ax] * scale, co[v_ax] * scale)


class HardwareBuilder:
    """Accumulates chamfered boxes & turned cylinders in local wall-mounted coordinates.

    Local space:
      u : proud distance into the corridor from WALL_FACE_X (0 = flush on limestone wall)
      v : horizontal coordinate along corridor depth relative to center_d
      w : vertical coordinate relative to z_base (metres)
    """

    def __init__(self, side, center_d, z_base):
        self.side = side
        self.center_d = center_d
        self.z_base = z_base
        self.bm = bmesh.new()

    def _to_world(self, u, v, w):
        x = self.side * (WALL_FACE_X - u)
        d = self.center_d + v
        z = self.z_base + w
        return Vector((x, d, z))

    def add_box(self, u0, u1, v0, v1, w0, w1, bevel=0.0, segments=2):
        """Add a solid box spanning [u0..u1] x [v0..v1] x [w0..w1], optionally bevelled."""
        x0, x1 = sorted((self.side * (WALL_FACE_X - u0), self.side * (WALL_FACE_X - u1)))
        d0, d1 = sorted((self.center_d + v0, self.center_d + v1))
        z0, z1 = sorted((self.z_base + w0, self.z_base + w1))
        sx, sy, sz = max(1e-5, x1 - x0), max(1e-5, d1 - d0), max(1e-5, z1 - z0)
        cx, cy, cz = (x0 + x1) * 0.5, (d0 + d1) * 0.5, (z0 + z1) * 0.5
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=mat)
        verts = res['verts']
        if bevel > 0.0:
            max_b = min(sx, sy, sz) * 0.42
            b = min(bevel, max_b)
            vert_set = set(verts)
            edges = [e for e in self.bm.edges if e.verts[0] in vert_set and e.verts[1] in vert_set]
            bmesh.ops.bevel(
                self.bm,
                geom=edges,
                offset=b,
                offset_type='OFFSET',
                segments=segments,
                profile=0.5,
                affect='EDGES',
                clamp_overlap=True,
            )

    def add_cyl_u(self, u0, u1, vc, wc, r0, r1=None, segs=18):
        """Add a cylinder whose axis runs along wall normal u (proud into corridor)."""
        if r1 is None:
            r1 = r0
        x0 = self.side * (WALL_FACE_X - u0)
        x1 = self.side * (WALL_FACE_X - u1)
        depth = abs(x1 - x0)
        if depth < 1e-5:
            return
        cx = (x0 + x1) * 0.5
        cy = self.center_d + vc
        cz = self.z_base + wc
        # Cylinder default axis is Z; rotate around Y by ±90 deg so +Z points into corridor (-side, 0, 0).
        rot_y = Matrix.Rotation(-self.side * math.pi * 0.5, 4, 'Y')
        mat = Matrix.Translation((cx, cy, cz)) @ rot_y
        bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            cap_tris=False,
            segments=segs,
            radius1=r0,
            radius2=r1,
            depth=depth,
            matrix=mat,
        )

    def add_cyl_w(self, uc, vc, w0, w1, r0, r1=None, segs=18):
        """Add a vertical cylinder (axis along Z/w) for bottom conduit & collar."""
        if r1 is None:
            r1 = r0
        depth = abs(w1 - w0)
        if depth < 1e-5:
            return
        cx = self.side * (WALL_FACE_X - uc)
        cy = self.center_d + vc
        cz = self.z_base + (w0 + w1) * 0.5
        mat = Matrix.Translation((cx, cy, cz))
        bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            cap_tris=False,
            segments=segs,
            radius1=r0,
            radius2=r1,
            depth=depth,
            matrix=mat,
        )

    def build(self, name, material, collection, all_names, smooth=False):
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        mesh = bpy.data.meshes.new(name + '_mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        if smooth:
            for poly in mesh.polygons:
                poly.use_smooth = True
        mesh.update()
        _uv_box_project(mesh, scale=2.0)
        mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        all_names.append(name)
        return obj


def _build_milled_lettering(name, text, side, center_d, u_front, z_pos, size, extrude, bevel, material, collection, all_names):
    """Build precision-milled 3D bevelled room letters facing the corridor."""
    data = bpy.data.curves.new('VIP milled ' + name, 'FONT')
    data.body = text
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.size = size
    data.space_character = 1.06
    data.extrude = extrude
    data.bevel_depth = bevel
    data.bevel_resolution = 2
    data.resolution_u = 10
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = (side * (WALL_FACE_X - u_front), center_d, z_pos)
    obj.rotation_euler = (math.pi * 0.5, 0.0, -side * math.pi * 0.5)
    data.materials.append(material)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mesh = obj.data
    _uv_box_project(mesh, scale=3.0)
    obj.select_set(False)
    all_names.append(obj.name)
    return obj


def install_vip_door_hardware(code, side, side_id, door_hi, materials, collection, all_names):
    """Replace flat VIP door badge + reader with high-poly Cyberpunk terminal & floating plaque."""
    # Centered cleanly on the limestone pier beside each VIP door jamb (fits W04, W01, E01, E04).
    center_d = door_hi + 0.275
    prefix = f'P2R_VIP_{side_id}_{code}'

    # =========================================================================
    # 1. LOWER CYBERPUNK ACCESS TERMINAL (z_center = 1.275 m, 144 x 304 mm)
    # =========================================================================
    z_term = 1.275
    gun_r = HardwareBuilder(side, center_d, z_term)
    cop_r = HardwareBuilder(side, center_d, z_term)
    gls_r = HardwareBuilder(side, center_d, z_term)
    cyn_r = HardwareBuilder(side, center_d, z_term)
    led_r = HardwareBuilder(side, center_d, z_term)

    # Rear recessed mounting flange (sits 1 mm into stone face to eliminate light gap)
    gun_r.add_box(-0.002, 0.007, -0.068, 0.068, -0.148, 0.148, bevel=0.002, segments=2)
    # Main heavy-chamfered dark-anodized chassis (upper & lower housings separated by waist reveal)
    gun_r.add_box(0.006, 0.028, -0.064, 0.064, 0.004, 0.144, bevel=0.0055, segments=3)
    gun_r.add_box(0.006, 0.027, -0.064, 0.064, -0.144, -0.004, bevel=0.0055, segments=3)
    # Recessed mid-waist bridge linking upper scanner & lower keypad modules
    gun_r.add_box(0.006, 0.022, -0.058, 0.058, -0.012, 0.012, bevel=0.0015, segments=1)
    # Raised protective hood lip above scanner glass
    gun_r.add_box(0.022, 0.035, -0.055, 0.055, 0.128, 0.140, bevel=0.0025, segments=2)
    # Micro-machined horizontal speaker louver slats across the mid-waist (5 crisp ribs)
    for i in range(5):
        wz = -0.007 + i * 0.0042
        gun_r.add_box(0.020, 0.0285, -0.044, 0.026, wz, wz + 0.0021, bevel=0.0005, segments=1)
    # Lower armored cable conduit collar + stepped gland descending cleanly below unit
    gun_r.add_cyl_w(0.015, 0.0, -0.174, -0.142, 0.014, 0.015, segs=18)
    gun_r.add_cyl_w(0.015, 0.0, -0.188, -0.172, 0.0095, 0.011, segs=16)

    # Satin dark-bronze side bevel rails + corner hex mounting bolts
    for sv in (-1.0, 1.0):
        cop_r.add_box(0.010, 0.0305, sv * 0.061, sv * 0.072, -0.136, 0.136, bevel=0.0032, segments=2)
        # Stepped shoulder chamfer tabs on side rails
        cop_r.add_box(0.013, 0.0325, sv * 0.063, sv * 0.073, 0.018, 0.122, bevel=0.002, segments=2)
        cop_r.add_box(0.013, 0.0325, sv * 0.063, sv * 0.073, -0.122, -0.018, bevel=0.002, segments=2)
    # 4 corner machined bronze hex-socket bolts (cylinder + chamfered cap)
    for sv in (-1.0, 1.0):
        for sw in (-1.0, 1.0):
            cop_r.add_cyl_u(0.026, 0.0315, sv * 0.054, sw * 0.133, 0.0048, 0.0042, segs=6)
            gun_r.add_cyl_u(0.0312, 0.0326, sv * 0.054, sw * 0.133, 0.0023, 0.0023, segs=6)
    # Precision bronze scanner inner bezel frame (4 chamfered bars)
    cop_r.add_box(0.026, 0.0325, -0.051, 0.051, 0.118, 0.124, bevel=0.0012, segments=1)
    cop_r.add_box(0.026, 0.0325, -0.051, 0.051, 0.022, 0.028, bevel=0.0012, segments=1)
    cop_r.add_box(0.026, 0.0325, -0.051, -0.045, 0.024, 0.122, bevel=0.0012, segments=1)
    cop_r.add_box(0.026, 0.0325, 0.045, 0.051, 0.024, 0.122, bevel=0.0012, segments=1)
    # Knurled bronze locknut rings on lower cable conduit
    cop_r.add_cyl_w(0.015, 0.0, -0.160, -0.148, 0.0175, 0.0175, segs=16)
    cop_r.add_cyl_w(0.015, 0.0, -0.172, -0.166, 0.0155, 0.0155, segs=16)
    # 12 sculpted circular/beveled tactile numeric keypad buttons (3 cols x 4 rows)
    for row in range(4):
        wz = -0.036 - row * 0.0225
        for col in range(3):
            vc = (col - 1) * 0.026
            # Recessed collar + raised tapered tactile keycap
            cop_r.add_cyl_u(0.0265, 0.0318, vc, wz, 0.0086, 0.0070, segs=14)
    # Thin bronze keypad lower divider bar
    cop_r.add_box(0.026, 0.0295, -0.048, 0.048, -0.121, -0.118, bevel=0.0005, segments=1)

    # Recessed smoked-obsidian biometric scanner pane & keypad faceplate backing
    gls_r.add_box(0.024, 0.0292, -0.0455, 0.0455, 0.0275, 0.1185, bevel=0.001, segments=1)
    gls_r.add_box(0.024, 0.0278, -0.048, 0.048, -0.116, -0.021, bevel=0.001, segments=1)

    # Emissive cyber-cyan optical laser scan bar & micro-reticle + bottom telemetry bar
    cyn_r.add_box(0.0285, 0.0318, -0.041, 0.041, 0.0705, 0.0750, bevel=0.0006, segments=1)
    # Twin flanking vertical optical reticle ticks inside scanner bay
    for sv in (-1.0, 1.0):
        cyn_r.add_box(0.0285, 0.0308, sv * 0.034, sv * 0.037, 0.095, 0.107, bevel=0.0004, segments=1)
        cyn_r.add_box(0.0285, 0.0308, sv * 0.034, sv * 0.037, 0.038, 0.050, bevel=0.0004, segments=1)
    # Sleek horizontal cyber-cyan status bar beneath keypad
    cyn_r.add_box(0.0265, 0.0305, -0.036, 0.036, -0.132, -0.1275, bevel=0.0005, segments=1)

    # Warm-amber status LED diode beside speaker louvers + bronze collar
    cop_r.add_cyl_u(0.026, 0.0305, 0.040, 0.0015, 0.0052, 0.0046, segs=12)
    led_r.add_cyl_u(0.029, 0.0316, 0.040, 0.0015, 0.0032, 0.0028, segs=12)

    gun_r.build(prefix + '_READER', materials['gun'], collection, all_names)
    cop_r.build(prefix + '_READER_TRIM', materials['copper'], collection, all_names)
    gls_r.build(prefix + '_READER_GLASS', materials['screen'], collection, all_names)
    cyn_r.build(prefix + '_READER_LENS', materials['cyan'], collection, all_names)
    led_r.build(prefix + '_READER_LED', materials['warm'], collection, all_names)

    # =========================================================================
    # 2. UPPER FLOATING STANDOFF VIP ROOM NUMBER PLAQUE (z_center = 1.69 m)
    # =========================================================================
    z_plq = 1.690
    gun_p = HardwareBuilder(side, center_d, z_plq)
    halo_p = HardwareBuilder(side, center_d, z_plq)
    gls_p = HardwareBuilder(side, center_d, z_plq)
    cop_p = HardwareBuilder(side, center_d, z_plq)
    cyn_p = HardwareBuilder(side, center_d, z_plq)

    # Heavy chamfered gunmetal architectural wall backplate (216 x 268 x 11 mm)
    gun_p.add_box(-0.002, 0.011, -0.108, 0.108, -0.134, 0.134, bevel=0.0042, segments=3)
    # Subtle stepped inner architectural recess frame on the backplate face
    gun_p.add_box(0.009, 0.014, -0.094, 0.094, -0.120, 0.120, bevel=0.002, segments=2)

    # Recessed warm-amber perimeter halo light tucked cleanly behind backplate edge
    halo_p.add_box(0.0005, 0.0045, -0.111, 0.111, 0.131, 0.1365, bevel=0.0008, segments=1)
    halo_p.add_box(0.0005, 0.0045, -0.111, 0.111, -0.1365, -0.131, bevel=0.0008, segments=1)
    halo_p.add_box(0.0005, 0.0045, -0.111, -0.1055, -0.133, 0.133, bevel=0.0008, segments=1)
    halo_p.add_box(0.0005, 0.0045, 0.1055, 0.111, -0.133, 0.133, bevel=0.0008, segments=1)

    # Floating dark smoked-obsidian bevelled glass plate (200 x 250 x 8 mm, proud at u=22..30 mm)
    gls_p.add_box(0.022, 0.030, -0.100, 0.100, -0.125, 0.125, bevel=0.0028, segments=2)

    # 4 turned machined bronze standoff barrels + flanged front cap nuts
    for sv in (-1.0, 1.0):
        for sw in (-1.0, 1.0):
            vc, wc = sv * 0.081, sw * 0.106
            # Rear base collar on backplate
            cop_p.add_cyl_u(0.011, 0.0155, vc, wc, 0.0085, 0.0072, segs=18)
            # Standoff barrel spanning air gap to glass
            cop_p.add_cyl_u(0.014, 0.023, vc, wc, 0.0062, 0.0062, segs=18)
            # Front flanged bronze cap nut proud of glass face
            cop_p.add_cyl_u(0.0295, 0.0342, vc, wc, 0.0088, 0.0082, segs=18)
            cop_p.add_cyl_u(0.0338, 0.0360, vc, wc, 0.0072, 0.0056, segs=18)

    # Brushed bronze architectural hairline trim bars on glass face
    cop_p.add_box(0.0295, 0.0322, -0.068, 0.068, 0.076, 0.079, bevel=0.0006, segments=1)
    cop_p.add_box(0.0295, 0.0322, -0.072, 0.072, -0.056, -0.0525, bevel=0.0006, segments=1)

    # Sleek cyber-cyan horizontal telemetry micro-bar + 3 indicator ticks beneath bronze rule
    cyn_p.add_box(0.0295, 0.0326, -0.044, 0.044, -0.078, -0.0735, bevel=0.0006, segments=1)
    for sv in (-1.0, 1.0):
        cyn_p.add_box(0.0295, 0.0322, sv * 0.052, sv * 0.058, -0.078, -0.0735, bevel=0.0005, segments=1)

    gun_p.build(prefix + '_BADGE', materials['gun'], collection, all_names)
    halo_p.build(prefix + '_BADGE_HALO', materials['warm'], collection, all_names)
    gls_p.build(prefix + '_BADGE_GLASS', materials['screen'], collection, all_names)
    cop_p.build(prefix + '_BADGE_HARDWARE', materials['copper'], collection, all_names)
    cyn_p.build(prefix + '_BADGE_TELEMETRY', materials['cyan'], collection, all_names)

    # Precision-milled brushed-bronze 3D lettering standing cleanly off smoked glass
    _build_milled_lettering(
        f'P2R_VIP_{code}_NUMBER',
        code,
        side,
        center_d,
        u_front=0.0355,
        z_pos=z_plq + 0.012,
        size=0.088,
        extrude=0.0036,
        bevel=0.0010,
        material=materials['copper'],
        collection=collection,
        all_names=all_names,
    )
    # Subtle warm backlit rim tucked 2 mm behind the milled letters so code stays crisp from afar
    _build_milled_lettering(
        f'P2R_VIP_{code}_NUMBER_BACKLIT',
        code,
        side,
        center_d,
        u_front=0.0314,
        z_pos=z_plq + 0.012,
        size=0.088,
        extrude=0.0012,
        bevel=0.0015,
        material=materials['warm'],
        collection=collection,
        all_names=all_names,
    )
