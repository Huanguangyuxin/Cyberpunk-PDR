"""D189 phase-2 ring corridor: editable, metre-scale Blender source.

Run with Blender 5 in background:
  blender --background --factory-startup --python build.py

Source coordinates are Blender Z-up (x, d, h): `d` is the depth from the front
door toward the stage, `h` is height.  glTF export uses Y-up, so the Engine
sees (x, h, -d) directly -- exactly the existing club's coordinate system.
No axis or unit compensation is applied anywhere else.

Outputs, all inside the isolated worktree (never the default dist):
  D189-Phase2-Ring.blend              editable assembly + packed maps
  ../../assets/D189-Phase2-Ring.glb   ring / stairs / portals / bridges scene
  D189-Phase2-Wall.glb                source mesh for the hall shell with real openings
  phase2-names.json                   collision roster + geometry contract
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from shell_joints import finish_shell
from suite_plan import ROOMS, INNER, THICK
from corridor_finish import REAR_PLANT_OPENINGS, rear_floor_extensions, rear_pocket_shells
from vip_fitout import (
    EAST_DOORS, EAST_PLANTS, ROOM_HEAD, WEST_DOORS,
    WEST_PLANTS, add_fitout, batch_corridor_for_export, finish_set, stretches,
)
ASSETS = SRC.parents[1] / 'assets'
OUT_BLEND = SRC / 'D189-Phase2-Ring.blend'
OUT_RING = ASSETS / 'D189-Phase2-Ring.glb'
OUT_WALL = SRC / 'D189-Phase2-Wall.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
bpy.context.preferences.filepaths.save_version = 0

# ---------------------------------------------------------------------------
# Geometry contract -- see 测量复核.md.
# ---------------------------------------------------------------------------
XI = 14.3          # existing hall outer wall face
XO = 17.6          # ring lane outer face / outer wall inner face
XW = 17.85         # outer wall outer face
XP = 21.2          # stair pocket outer face
DF = -0.3          # front hall wall face (south)
DFO = -3.6         # front lane outer face
DFW = -3.85        # front outer wall outer face
DR = 44.3          # rear hall wall face (north, behind stage)
DRO = 47.6         # rear lane outer face
DRW = 47.85        # rear outer wall outer face
FLOOR_BOT, FLOOR_TOP = -0.012, 0.012
CEIL_BOT, CEIL_TOP = 3.00, 3.20
DECK_BOT, DECK = 3.35, 3.65
POCKET_TOP = 6.40
HALL_TOP = 9.25

PORTAL_D = (13.8, 16.6)        # former stair opening -> level door
UPPER_D = (20.0, 22.4)         # upper connector door, aligned with bridge ends
FOOT_D = (10.0, 12.4)          # stair foot door, offset toward the front door
ENTRANCE_X = (-1.6, 1.6)       # separate street entrance
DOOR_H = 2.80
UPPER_H = (DECK_BOT, POCKET_TOP)
N_STEPS = 22
RISER = DECK / N_STEPS
TREAD = 0.29
STEP_D0 = FOOT_D[1] + 0.42
LANDING_TOP_D = STEP_D0 + N_STEPS * TREAD
STAIR_OUTER_WALL = 0.25
STAIR_X = (XW, XP - STAIR_OUTER_WALL)
POCKET_D = (9.5, 22.4)

SOLID: list[str] = []          # names registered as static trimesh colliders
ALL: list[str] = []            # every exported ring-scene mesh node

# ---------------------------------------------------------------------------
# Procedural maps.
# ---------------------------------------------------------------------------
def write_image(name, rgb):
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    rgba = np.concatenate([rgb.astype(np.float32) / 255.0,
                           np.ones((h, w, 1), np.float32)], axis=2)
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def make_maps():
    # High-resolution 2048x2048 procedural terrazzo & microcement maps
    # (upgraded from 256x256 to eliminate stair/shell pixelation at close range).
    n = 2048
    rng = np.random.default_rng(1892)
    v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n

    def smooth_noise(cols, rows, seed):
        r = np.random.default_rng(seed)
        g = r.uniform(-1.0, 1.0, (rows, cols)).astype(np.float32)
        x = u * cols
        y = v * rows
        ix = x.astype(int) % cols
        iy = y.astype(int) % rows
        tx = x - np.floor(x)
        ty = y - np.floor(y)
        tx = tx * tx * (3.0 - 2.0 * tx)
        ty = ty * ty * (3.0 - 2.0 * ty)
        a = g[iy, ix] * (1.0 - tx) + g[iy, (ix + 1) % cols] * tx
        b = g[(iy + 1) % rows, ix] * (1.0 - tx) + g[(iy + 1) % rows, (ix + 1) % cols] * tx
        return a * (1.0 - ty) + b * ty

    # Multi-scale honed terrazzo: warm dark-grey binder + fine mineral chips + polished quartz flecks
    cloud = 0.55 * smooth_noise(8, 8, 1893) + 0.30 * smooth_noise(32, 32, 1894) + 0.15 * smooth_noise(128, 128, 1895)
    fine = rng.normal(0.0, 1.0, (n, n)).astype(np.float32)
    chip_a = smooth_noise(180, 180, 1896)
    chip_b = smooth_noise(310, 310, 1897)
    dark_chips = np.clip((chip_a - 0.52) * 3.8, 0.0, 1.0)
    light_chips = np.clip((chip_b - 0.58) * 4.5, 0.0, 1.0)
    brass_chips = np.clip((smooth_noise(240, 240, 1898) - 0.78) * 6.0, 0.0, 1.0)
    # Subtle expansion joints every 1.0m (tile spans 2m)
    seam_x = np.abs((u * 2.0) - np.rint(u * 2.0))
    seam_y = np.abs((v * 2.0) - np.rint(v * 2.0))
    joint = np.clip(1.0 - np.minimum(seam_x, seam_y) / 0.0022, 0.0, 1.0)

    base_luma = 124.0 + 11.0 * cloud + 3.2 * fine - 34.0 * dark_chips + 26.0 * light_chips - 42.0 * joint
    terra_r = np.clip(base_luma + 3.0 + 28.0 * brass_chips, 0, 255)
    terra_g = np.clip(base_luma + 1.0 + 16.0 * brass_chips, 0, 255)
    terra_b = np.clip(base_luma - 2.0 - 10.0 * brass_chips, 0, 255)
    terra = np.dstack([terra_r, terra_g, terra_b]).astype(np.uint8)

    # Trowelled architectural graphite microcement with directional trowel passes
    trowel = 0.52 * smooth_noise(6, 18, 1899) + 0.30 * smooth_noise(24, 64, 1900) + 0.18 * smooth_noise(96, 160, 1901)
    micro_pore = np.clip((smooth_noise(320, 320, 1902) - 0.62) * 3.2, 0.0, 1.0)
    g = np.clip(48.0 + 7.5 * trowel + 2.1 * fine - 12.0 * micro_pore, 0, 255)
    graphite = np.dstack([g, np.clip(g + 1.5, 0, 255), np.clip(g + 3.5, 0, 255)]).astype(np.uint8)

    return {'terrazzo': write_image('P2R_Terrazzo_256', terra),
            'graphite': write_image('P2R_Graphite_256', graphite)}


MAPS = make_maps()


def material(name, color, roughness=0.8, metallic=0.0, texture=None,
             emission=None, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1.0)
    bs.inputs['Roughness'].default_value = roughness
    bs.inputs['Metallic'].default_value = metallic
    if texture:
        tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = MAPS[texture]
        tex.extension = 'REPEAT'
        m.node_tree.links.new(tex.outputs['Color'], bs.inputs['Base Color'])
    if emission:
        bs.inputs['Emission Color'].default_value = (*emission, 1.0)
        bs.inputs['Emission Strength'].default_value = strength
        bs.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1.0)
    m.diffuse_color = (*color, 1.0)
    return m


M = {
    'floor': material('P2R Pale grey terrazzo', (0.66, 0.66, 0.68), 0.36, texture='terrazzo'),
    'graphite': material('P2R Graphite microcement', (0.18, 0.19, 0.21), 0.84, texture='graphite'),
    'brick': material('P2R Wine glazed brick skirt', (0.29, 0.055, 0.075), 0.78),
    'bronze': material('P2R Smoked bronze', (0.42, 0.29, 0.14), 0.32, 0.86),
    'gun': material('P2R Satin gunmetal', (0.10, 0.11, 0.13), 0.44, 0.72),
    'acoustic': material('P2R Rear acoustic brushed metal', (0.085, 0.09, 0.105), 0.58, 0.62),
    'amber': material('P2R Amber cove emissive', (0.02, 0.015, 0.01),
                      emission=(1.0, 0.59, 0.24), strength=7.0),
    'downlight': material('P2R Warm ceiling downlight', (0.02, 0.02, 0.02),
                          emission=(1.0, 0.82, 0.60), strength=3.2),
    'wall': material('WB015_M_WALL_NAVY', (0.105, 0.118, 0.145), 0.82),
}
VIP, RELIEF = finish_set(material, write_image, MAPS)

# ---------------------------------------------------------------------------
# Quad-based mesh helpers: 6 quads per box, 24 loops, 24 UV coordinates.
# Flat shading + valid UVs survive the glTF importer unchanged.
# ---------------------------------------------------------------------------
def _faces(a, b):
    x0, d0, h0 = a
    x1, d1, h1 = b
    return [
        ((x0, d0, h1), (x1, d0, h1), (x1, d1, h1), (x0, d1, h1)),  # +h
        ((x0, d0, h0), (x0, d1, h0), (x1, d1, h0), (x1, d0, h0)),  # -h
        ((x0, d1, h0), (x0, d1, h1), (x1, d1, h1), (x1, d1, h0)),  # +d
        ((x0, d0, h0), (x1, d0, h0), (x1, d0, h1), (x0, d0, h1)),  # -d
        ((x1, d0, h0), (x1, d1, h0), (x1, d1, h1), (x1, d0, h1)),  # +x
        ((x0, d0, h0), (x0, d0, h1), (x0, d1, h1), (x0, d1, h0)),  # -x
    ]


def _assemble(name, face_coords, mat, solid):
    verts, quads, uvs = [], [], []
    for f in face_coords:
        i = len(verts)
        verts.extend(f)
        quads.append((i, i + 1, i + 2, i + 3))
        e0 = Vector(f[1]) - Vector(f[0])
        e1 = Vector(f[3]) - Vector(f[0])
        u, v = e0.length / 2.0, e1.length / 2.0
        uvs.extend(((0, 0), (u, 0), (u, v), (0, v)))
    mesh = bpy.data.meshes.new(name + '_mesh')
    mesh.from_pydata(verts, [], quads)
    mesh.update()
    uv = mesh.uv_layers.new(name='UVMap')
    loops = [l for p in mesh.polygons for l in p.loop_indices]
    for loop, coord in zip(loops, uvs):
        uv.data[loop].uv = coord
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.data.polygons.foreach_set('use_smooth', [0] * len(mesh.polygons))
    ALL.append(name)
    if solid:
        SOLID.append(name)
    return obj


def box(name, a, b, mat, solid=False):
    return _assemble(name, _faces(a, b), mat, solid)


def merged(name, parts, mat, solid=False):
    faces = [f for a, b in parts for f in _faces(a, b)]
    return _assemble(name, faces, mat, solid)


def wall_along_d(name, xlo, xhi, d0, d1, h0, h1, openings, mat, solid=True):
    parts, cursor = [], d0
    for da, db, ha, hb in sorted(openings):
        if da > cursor:
            parts.append(((xlo, cursor, h0), (xhi, da, h1)))
        if ha > h0:
            parts.append(((xlo, da, h0), (xhi, db, ha)))
        if hb < h1:
            parts.append(((xlo, da, hb), (xhi, db, h1)))
        cursor = db
    if cursor < d1:
        parts.append(((xlo, cursor, h0), (xhi, d1, h1)))
    return merged(name, parts, mat, solid)


def wall_along_x(name, dlo, dhi, x0, x1, h0, h1, openings, mat, solid=True):
    parts, cursor = [], x0
    for xa, xb, ha, hb in sorted(openings):
        if xa > cursor:
            parts.append(((cursor, dlo, h0), (xa, dhi, h1)))
        if ha > h0:
            parts.append(((xa, dlo, h0), (xb, dhi, ha)))
        if hb < h1:
            parts.append(((xa, dlo, hb), (xb, dhi, h1)))
        cursor = xb
    if cursor < x1:
        parts.append(((cursor, dlo, h0), (x1, dhi, h1)))
    return merged(name, parts, mat, solid)


def strip_d(name, x, d0, d1, h0, h1, thick, mat):
    if d1 - d0 > 0.001:
        box(name, (x - thick / 2, d0, h0), (x + thick / 2, d1, h1), mat)


def strip_x(name, d, x0, x1, h0, h1, thick, mat):
    if x1 - x0 > 0.001:
        box(name, (x0, d - thick / 2, h0), (x1, d + thick / 2, h1), mat)


def frame_x(name, xlo, xhi, d0, d1, h0, h1, mat=M['bronze']):
    """Continuous liner, proud of the wall's door reveal by 6 mm."""
    lining = 0.006
    return merged(name, [
        ((xlo - 0.04, d0 - 0.09, h0), (xhi + 0.04, d0 + lining, h1 + 0.12)),
        ((xlo - 0.04, d1 - lining, h0), (xhi + 0.04, d1 + 0.09, h1 + 0.12)),
        ((xlo - 0.04, d0 + lining, h1 - lining), (xhi + 0.04, d1 - lining, h1 + 0.12)),
    ], mat)


def frame_d(name, dlo, dhi, x0, x1, h0, h1, mat=M['bronze']):
    """Frame for an opening in a wall running along x."""
    return merged(name, [
        ((x0 - 0.09, dlo - 0.04, h0+.003), (x0+.009, dhi + 0.04, h1 + 0.12)),
        ((x1-.009, dlo - 0.04, h0+.003), (x1 + 0.09, dhi + 0.04, h1 + 0.12)),
        ((x0+.009, dlo - 0.04, h1-.012), (x1-.009, dhi + 0.04, h1 + 0.12)),
    ], mat)


# ---------------------------------------------------------------------------
# 1. Replacement hall wall (west / east / north) with four real door openings.
#    Exported separately; at runtime its mesh is bound onto ARCH_WALLS_WEN.
# ---------------------------------------------------------------------------
wall_parts = []
for side in (-1, 1):
    xlo, xhi = ((-XI, -XI + 0.30) if side < 0 else (XI - 0.30, XI))
    for da, db, ha, hb in [
        (DF, PORTAL_D[0], 0.0, HALL_TOP),
        (PORTAL_D[0], PORTAL_D[1], DOOR_H, HALL_TOP),
        (PORTAL_D[1], UPPER_D[0], 0.0, HALL_TOP),
        (UPPER_D[0], UPPER_D[1], 0.0, UPPER_H[0]),
        (UPPER_D[0], UPPER_D[1], UPPER_H[1], HALL_TOP),
        (UPPER_D[1], DR, 0.0, HALL_TOP),
    ]:
        wall_parts.append(((xlo, da, ha), (xhi, db, hb)))
wall_parts.append(((-XI + 0.30, DR - 0.30, 0.0), (XI - 0.30, DR, HALL_TOP)))
WALL_OBJ = merged('P2R_HALL_WALL', wall_parts, M['wall'])
ALL.remove('P2R_HALL_WALL')   # not part of the ring scene

# ---------------------------------------------------------------------------
# 2. Continuous four-sided ring: floor, outer walls, ceiling.
# ---------------------------------------------------------------------------
merged('P2R_RING_FLOOR', [
    ((-XO, DFO, FLOOR_BOT), (-XI, DRO, FLOOR_TOP)),
    ((XI, DFO, FLOOR_BOT), (XO, DRO, FLOOR_TOP)),
    ((-XI, DFO, FLOOR_BOT), (XI, DF, FLOOR_TOP)),
    ((-XI, DR, FLOOR_BOT), (XI, DRO, FLOOR_TOP)),
    # The 250 mm wall thickness is itself part of the walking surface at
    # both stair entrances. Butt the thresholds into the two floor slabs.
    ((-XW, FOOT_D[0], FLOOR_BOT), (-XO, FOOT_D[1], FLOOR_TOP)),
    ((XO, FOOT_D[0], FLOOR_BOT), (XW, FOOT_D[1], FLOOR_TOP)),
    *[((min(side*XO,side*XW),lo,FLOOR_BOT),(max(side*XO,side*XW),hi,FLOOR_TOP))
      for side,rooms in ((-1,WEST_DOORS),(1,EAST_DOORS)) for lo,hi in rooms.values()],
    *[((-18.09, lo, FLOOR_BOT), (-XO, hi, FLOOR_TOP)) for lo, hi in WEST_PLANTS],
    *[((XO, lo, FLOOR_BOT), (18.09, hi, FLOOR_TOP)) for lo, hi in EAST_PLANTS],
    *rear_floor_extensions(FLOOR_BOT, FLOOR_TOP),
], VIP['aggregate'], solid=True)

for side, tag, plants in ((-1,'W',WEST_PLANTS),(1,'E',EAST_PLANTS)):
    xlo, xhi = sorted((side*XO, side*XW))
    openings = [(*FOOT_D, 0.0, DOOR_H)]
    openings.extend((lo,hi,0.0,ROOM_HEAD) for lo,hi in (WEST_DOORS if side<0 else EAST_DOORS).values())
    openings.extend((lo, hi, 0.0, 2.45) for lo, hi in plants)
    wall_along_d(f'P2R_RING_WALL_{tag}', xlo, xhi, DFO, DRO, 0.0, CEIL_TOP,
                 openings, M['graphite'])
    near_x, far_x = sorted((side*XO, side*18.09))
    bx0, bx1 = sorted((side*18.022, side*18.09))
    backing = []
    for lo, hi in plants:
        backing.extend([
            ((bx0,lo,0.0),(bx1,hi,2.45)),
            ((near_x,lo-.019,0.0),(far_x,lo,2.45)),
            ((near_x,hi,0.0),(far_x,hi+.019,2.45)),
            ((near_x,lo,2.45),(far_x,hi,2.48)),
        ])
    merged(f'P2R_VIP_{tag}_PLANT_WELLS',backing,VIP['stone'],True)
wall_along_x('P2R_RING_WALL_FRONT', DFW, DFO, -XW, XW, 0.0, CEIL_TOP,
             [(ENTRANCE_X[0], ENTRANCE_X[1], 0.0, DOOR_H)], M['graphite'])
wall_along_x('P2R_RING_WALL_REAR', DRO, DRW, -XW, XW, 0.0, CEIL_TOP,
             [(lo, hi, .70, 2.39) for lo, hi in REAR_PLANT_OPENINGS], M['graphite'])
merged('P2R_VIP_R_PLANT_BACKS', rear_pocket_shells(), VIP['stone'], True)

merged('P2R_RING_CEILING', [
    ((-XO, DFO, CEIL_BOT), (-XI, DRO, CEIL_TOP)),
    ((XI, DFO, CEIL_BOT), (XO, DRO, CEIL_TOP)),
    ((-XI, DFO, CEIL_BOT), (XI, DF, CEIL_TOP)),
    ((-XI, DR, CEIL_BOT), (XI, DRO, CEIL_TOP)),
], M['graphite'], solid=True)

# Baseboard light and burgundy dado stop at door and planter reveals.
for side, tag, doors, plants in ((-1,'W',WEST_DOORS,WEST_PLANTS),(1,'E',EAST_DOORS,EAST_PLANTS)):
    x = side * XO
    cuts = [FOOT_D, *doors.values(), *plants]
    spans = list(stretches(DFO, DRO, [(a-.04,b+.04) for a,b in cuts]))
    merged(f'P2R_AMBER_{tag}', [
        ((x-side*.040-.012,da,FLOOR_TOP+.009),(x-side*.040+.012,db,FLOOR_TOP+.034))
        for da,db in spans
    ], VIP['gallery_gold'])
    merged(f'P2R_SKIRT_{tag}', [
        ((x-.012,da,FLOOR_TOP+.06),(x+.012,db,.95))
        for da,db in spans
    ], VIP['ebony'])
# Bronze skirting on the hall-wall side of the ring (the inner boundary).
merged('P2R_INNER_SKIRT', [
    ((-XI - 0.02, DF, FLOOR_TOP), (-XI + 0.02, PORTAL_D[0], 0.14)),
    ((-XI - 0.02, PORTAL_D[1], FLOOR_TOP), (-XI + 0.02, DR, 0.14)),
    ((XI - 0.02, DF, FLOOR_TOP), (XI + 0.02, PORTAL_D[0], 0.14)),
    ((XI - 0.02, PORTAL_D[1], FLOOR_TOP), (XI + 0.02, DR, 0.14)),
    ((-XI, DR - 0.02, FLOOR_TOP), (XI, DR + 0.02, 0.14)),
], M['bronze'])

# ---------------------------------------------------------------------------
# 3. Door frames, street entrance, AFTERIMAGE inner-door threshold.
# ---------------------------------------------------------------------------
for side, tag in ((-1, 'W'), (1, 'E')):
    fxo, fxi = ((-XW, -XO) if side < 0 else (XO, XW))
    frame_x(f'P2R_FOOT_{tag}_FRAME', fxo, fxi, *FOOT_D, 0.0, DOOR_H)

frame_d('P2R_STREET_DOOR_FRAME', DFW, DFO, *ENTRANCE_X, 0.0, DOOR_H, VIP['gun'])
merged('P2R_AFTERIMAGE_THRESHOLD', [
    ((-2.45, DF, FLOOR_TOP), (2.45, DF + 0.14, 0.032)),
], M['bronze'])

add_fitout(box=box, merged=merged, materials=VIP,
           collection=scene.collection, all_names=ALL, relief=RELIEF, solids=SOLID)
from vestibule_portal import fit_vestibule_portal
fit_vestibule_portal(VIP, scene.collection, ALL)

# ---------------------------------------------------------------------------
# 4. Two mirrored external stair pockets + level portals + upper connectors.
# ---------------------------------------------------------------------------
for side, tag in ((-1, 'W'), (1, 'E')):
    if side > 0:
        px0, px1 = XW, XP
        sx0, sx1 = STAIR_X
        cx0, cx1 = XI - 0.30, XW
        outer_x = (sx1, px1)
        inner_x = (XO, XW)
    else:
        px0, px1 = -XP, -XW
        sx0, sx1 = -STAIR_X[1], -STAIR_X[0]
        cx0, cx1 = -XW, -XI + 0.30
        outer_x = (px0, sx0)
        inner_x = (-XW, -XO)

    merged(f'P2R_POCKET_{tag}_FLOOR', [
        ((px0, STEP_D0, FLOOR_BOT), (px1, POCKET_D[1], FLOOR_TOP)),
    ], M['floor'], solid=True)
    merged(f'P2R_POCKET_{tag}_WALLS', [
        ((outer_x[0], POCKET_D[0], 0.0), (outer_x[1], POCKET_D[1], POCKET_TOP)),
        ((px0, POCKET_D[0] - 0.25, 0.0), (px1, POCKET_D[0], POCKET_TOP)),
        ((px0, POCKET_D[1], 0.0), (px1, POCKET_D[1] + 0.25, POCKET_TOP)),
    ], M['graphite'], solid=True)
    merged(f'P2R_POCKET_{tag}_CEILING', [
        ((px0, POCKET_D[0] - 0.25, POCKET_TOP), (px1, POCKET_D[1] + 0.25, POCKET_TOP + 0.22)),
    ], M['graphite'], solid=True)

    merged(f'P2R_STAIR_{tag}_LANDING_BOTTOM', [
        ((px0, POCKET_D[0], FLOOR_BOT), (px1, STEP_D0, FLOOR_TOP)),
    ], M['floor'], solid=True)
    steps = [((sx0, STEP_D0 + i * TREAD, FLOOR_TOP - 0.02),
              (sx1, STEP_D0 + (i + 1) * TREAD, (i + 1) * RISER))
             for i in range(N_STEPS)]
    merged(f'P2R_STAIR_{tag}_TREADS', steps, M['floor'], solid=True)
    merged(f'P2R_STAIR_{tag}_NOSING', [
        ((sx0+.005, STEP_D0 + i * TREAD-.006, (i + 1) * RISER - 0.012),
         (sx1-.005, STEP_D0 + i * TREAD + 0.035, (i + 1) * RISER + 0.004))
        for i in range(N_STEPS)
    ], M['bronze'])
    merged(f'P2R_STAIR_{tag}_LANDING_TOP', [
        ((sx0, LANDING_TOP_D, DECK_BOT), (sx1, POCKET_D[1], DECK)),
    ], M['floor'], solid=True)

    # Short level connector at +3.65 m across the ground ring into the gallery.
    merged(f'P2R_CONNECTOR_{tag}_FLOOR', [
        ((cx0, UPPER_D[0], DECK_BOT), (cx1, UPPER_D[1], DECK)),
    ], M['floor'], solid=True)

    # Level, step-free threshold slab through the former stair opening.
    tx = (13.9, XI) if side > 0 else (-XI, -13.9)
    merged(f'P2R_PORTAL_{tag}_THRESHOLD', [
        ((tx[0], PORTAL_D[0], FLOOR_TOP),
         (tx[1], PORTAL_D[1], FLOOR_TOP + 0.016)),
    ], M['floor'], solid=True)

    # Stack the upper stair wall on the ring wall. The only high opening
    # aligns to the connector deck; the two lower openings are separate.
    ix0, ix1 = inner_x
    wall_along_d(f'P2R_STAIR_{tag}_INNER_WALL', ix0, ix1,
                 POCKET_D[0] - 0.25, POCKET_D[1] + 0.25, CEIL_TOP, POCKET_TOP,
                 [(*UPPER_D, DECK, POCKET_TOP)], M['graphite'])
    da, db = UPPER_D
    # Solid side walls pick up the deck slab and the corridor ceiling below.
    # The roof and return walls meet the stair enclosure at x = +/-17.85.
    merged(f'P2R_CONNECTOR_{tag}_ENCLOSURE', [
        ((cx0, da - 0.20, CEIL_TOP), (cx1, da, POCKET_TOP)),
        ((cx0, db, CEIL_TOP), (cx1, db + 0.20, POCKET_TOP)),
        ((cx0, da - 0.20, POCKET_TOP), (cx1, db + 0.20, POCKET_TOP + 0.22)),
        ((cx0, da, CEIL_TOP), (cx1, db, DECK_BOT)),
    ], M['graphite'], solid=True)

    # Paired fixture housings and lenses remain visible from the treads and
    # the upper passage even with both rooms screened off from the hall.
    body, lens = [], []
    stair_center = (sx0 + sx1) / 2
    connector_center = (cx0 + cx1) / 2
    for xc, d, half_x, half_d in [
        (stair_center, 14.9, 0.12, 2.40),
        (stair_center, 20.9, 0.12, 0.85),
        (connector_center, (da + db) / 2, 1.25, 0.12),
    ]:
        body.append(((xc - half_x, d - half_d, POCKET_TOP - 0.082),
                     (xc + half_x, d + half_d, POCKET_TOP)))
        lens.append(((xc - half_x + 0.025, d - half_d + 0.025, POCKET_TOP - 0.101),
                     (xc + half_x - 0.025, d + half_d - 0.025, POCKET_TOP - 0.080)))
    merged(f'P2R_STAIR_{tag}_LIGHT_HOUSINGS', body, M['gun'])
    merged(f'P2R_STAIR_{tag}_LIGHT_DIFFUSERS', lens, M['downlight'])
    merged(f'P2R_STAIR_{tag}_NOSING_LENSES', [
        ((sx0 + 0.12, STEP_D0 + i * TREAD - 0.009, (i + 1) * RISER - 0.011),
         (sx1 - 0.12, STEP_D0 + i * TREAD - 0.0065, (i + 1) * RISER - 0.004))
        for i in range(N_STEPS)
    ], M['downlight'])

# ---------------------------------------------------------------------------
# 5. Export, manifest, editable .blend.
# ---------------------------------------------------------------------------
ASSETS.mkdir(parents=True, exist_ok=True)
export_kw = dict(export_format='GLB', use_selection=True, export_yup=True,
                 export_apply=True, export_materials='EXPORT',
                 export_texcoords=True, export_normals=True, export_tangents=True,
                 export_cameras=False, export_lights=False,
                 export_image_format='AUTO')

bpy.ops.object.select_all(action='DESELECT')
finish_shell(list(scene.objects),set(SOLID))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
# Repeated luminaires share export geometry. Keep the full-resolution plant and
# machined profiles in the editable scene saved above.
from gallery_foliage_export import simplify_gallery_foliage
from export_cassette_instances import batch_with_shared_cassettes
simplify_gallery_foliage(ALL)
for obj in scene.objects:
    if obj.name.startswith('P2R_VIP_F_STREET_'):
        for modifier in obj.modifiers:
            if modifier.type == 'BEVEL':
                modifier.segments = 1 if modifier.width <= .005 else 2
batch_with_shared_cassettes(ALL, SOLID, batch_corridor_for_export)
# Tangent-space export needs tessellated end caps. Preserve the editable
# cushion, table and turned fitting profiles in the saved Blender file.
import bmesh
for obj in scene.objects:
    if obj.type != 'MESH' or not obj.name.startswith(('P2R_VIP_','P2R_CLUB_')):
        continue
    if not any(poly.loop_total > 4 for poly in obj.data.polygons):
        continue
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

for obj in scene.objects:
    obj.select_set(obj == WALL_OBJ)
bpy.context.view_layer.objects.active = WALL_OBJ
bpy.ops.export_scene.gltf(filepath=str(OUT_WALL), **{**export_kw, 'export_tangents': False})

for obj in scene.objects:
    obj.select_set(obj != WALL_OBJ)
bpy.context.view_layer.objects.active = next(o for o in scene.objects if o != WALL_OBJ)
exported = {obj.name for obj in scene.objects if obj.select_get() and obj.type == 'MESH'}
if len(ALL) != len(exported) or set(ALL) != exported:
    raise ValueError(f'Ring manifest disagrees with export: {exported.symmetric_difference(ALL)}')
bpy.ops.export_scene.gltf(filepath=str(OUT_RING), **export_kw)


def orthogonalize_export_tangents(path):
    # MikkTSpace can yield an empty tangent for a rounded corner's vanishing
    # wedge. Keep its handedness and use a face-plane tangent only there.
    data = bytearray(path.read_bytes())
    json_length = struct.unpack_from('<I', data, 12)[0]
    model = json.loads(data[20:20 + json_length])
    binary_offset = 28 + json_length

    def accessor(index, components):
        entry = model['accessors'][index]
        view = model['bufferViews'][entry['bufferView']]
        offset = binary_offset + view.get('byteOffset', 0) + entry.get('byteOffset', 0)
        return np.ndarray((entry['count'], components), dtype='<f4', buffer=data,
                          offset=offset, strides=(view.get('byteStride', components * 4), 4))

    for mesh in model['meshes']:
        for primitive in mesh['primitives']:
            attributes = primitive['attributes']
            if 'TANGENT' not in attributes:
                continue
            normals = accessor(attributes['NORMAL'], 3)
            vectors = accessor(attributes['TANGENT'], 4)
            tangent = vectors[:, :3] - normals * (normals * vectors[:, :3]).sum(axis=1, keepdims=True)
            empty = np.linalg.norm(tangent, axis=1) < 1e-5
            facing = normals[empty]
            tangent[empty] = np.cross(facing, np.eye(3)[abs(facing).argmin(axis=1)])
            vectors[:, :3] = tangent / np.linalg.norm(tangent, axis=1, keepdims=True)
            vectors[:, 3] = np.where(vectors[:, 3] < 0, -1., 1.)
    path.write_bytes(data)


orthogonalize_export_tangents(OUT_RING)
from export_samplers import name_display_sampler
name_display_sampler(OUT_RING)
from export_cat_skin import share_cat_joint_table
share_cat_joint_table(OUT_RING)

manifest = {
    'coordinateContract': 'Blender (x,d,h) -> glTF/Engine (x,h,-d), 1 unit = 1 m',
    'baseline': '810ad7fe356fcd76ad18525bb0c5372c81d16927',
    'measurements': {
        'hallShell': {'x': [-XI, XI], 'd': [DF, DR], 'height': HALL_TOP},
        'upperDeck': DECK, 'crossBridgeZ': [-22.6, -19.8],
        'ringClearWidth': round(XO - XI, 3),
        'rearClearFinished': round(47.153 - 44.860, 3),
        'rearPlanterOpenings': REAR_PLANT_OPENINGS, 'ringCeiling': CEIL_TOP,
        'portalD': list(PORTAL_D), 'upperDoorD': list(UPPER_D),
        'stairFootD': list(FOOT_D), 'stairEnclosed': True,
        'stairCeiling': POCKET_TOP,
        'entranceX': list(ENTRANCE_X),
        'vipDoors': {**WEST_DOORS, **EAST_DOORS},
        'suiteInteriors': {k: {'frontageM': hi-lo-2*THICK, 'depthM': far-INNER, 'clearAreaM2': (hi-lo-2*THICK)*(far-INNER), 'heightM': h-.012} for k,(lo,hi,far,h,palette) in ROOMS.items()},
        'w04': {'x': [-ROOMS['W04'][2], -INNER], 'd': [ROOMS['W04'][0]+THICK, ROOMS['W04'][1]-THICK], 'openDoorD': WEST_DOORS['W04']},

        'stair': {'steps': N_STEPS, 'riser': round(RISER, 5), 'tread': TREAD,
                  'startD': STEP_D0, 'topLandingD': round(LANDING_TOP_D, 3),
                  'rise': DECK, 'clearWidth': round(STAIR_X[1] - STAIR_X[0], 3)},
    },
    'wallMesh': 'P2R_HALL_WALL',
    'sceneMeshCount': len(ALL),
    'solidMeshes': SOLID,
    'allMeshes': ALL,
    'outputs': {'blend': str(OUT_BLEND), 'ringGlb': str(OUT_RING),
                'wallGlb': str(OUT_WALL)},
}
(SRC / 'phase2-names.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
(ASSETS / 'pdr-phase2-export-count.ts').write_text(
    '// Generated from the selected GLB mesh nodes by art-source/d189-phase2-ring/build.py.\n'
    f'export const RING_MESH_COUNT = {len(exported)};\n'
    f'export const RING_SOLID_NODES: readonly string[] = {json.dumps(SOLID,indent=2)};\n'
)
print('PHASE2_BUILD_OK', json.dumps({'sceneMeshes': len(ALL), 'solid': len(SOLID),
                                     'ring': str(OUT_RING), 'wall': str(OUT_WALL)}))
