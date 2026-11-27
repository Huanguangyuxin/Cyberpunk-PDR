"""Build the editable D189 stage-side booth module + independent round table.

Run with Blender 5 in background:
  blender --background --factory-startup --python build.py

Outputs (both in this folder / the game's assets folder):
  D189-Stage-Side-Booth.blend   two editable mesh objects, packed images
  assets/D189-Stage-Side-Booth.glb   two mesh nodes, stable node names

v2 keeps the validated seat height (0.504 m) and back crown (1.063 m) but makes
both arms of the horseshoe equal and enlarges the plan (X 1.20, Y 1.08) so the
sofa reads at full booth scale.  The low screen, end stiles, plinth light and
floor spill share the same vertex buffer and therefore stay registered.
"""
from pathlib import Path
import json
import math
import shutil
import struct
import sys
import zlib

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

SRC = Path(__file__).resolve().parent
ASSETS = SRC.parents[1] / 'assets'
BOOTH_SRC = SRC.parent / 'afterimage-booths'
MAPS = SRC / 'maps'
BORROWED = BOOTH_SRC / 'maps'
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(BOOTH_SRC))

from stage_bench import plan, build_bench        # noqa: E402
from stage_upholstery import build_backrest     # noqa: E402
import stage_module                              # noqa: E402
from bake_table_light import bake                # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bpy.context.preferences.filepaths.save_version = 0


# ----------------------------------------------------------------------------
# Metre-scale PBR maps authored here (no dependency on the older booth's palette).
# ----------------------------------------------------------------------------
def write_png(path, rgb, alpha=None):
    rgb = np.asarray(rgb, np.uint8)
    h, w, _ = rgb.shape
    if alpha is None:
        rows = np.concatenate([np.zeros((h, 1), np.uint8), rgb.reshape(h, -1)], axis=1)
        color_type = 2
    else:
        a = np.asarray(alpha, np.uint8).reshape(h, w, 1)
        rows = np.concatenate([np.zeros((h, 1), np.uint8),
                               np.concatenate([rgb, a], axis=2).reshape(h, -1)], axis=1)
        color_type = 6

    def chunk(kind, payload):
        return (struct.pack('>I', len(payload)) + kind + payload +
                struct.pack('>I', zlib.crc32(kind + payload) & 0xffffffff))

    ihdr = struct.pack('>2I5B', w, h, 8, color_type, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
           chunk(b'IDAT', zlib.compress(rows.tobytes(), 9)) + chunk(b'IEND', b''))
    path.write_bytes(png)


def make_maps():
    MAPS.mkdir(exist_ok=True)
    size = 512
    rng = np.random.default_rng(1891)
    yy, xx = np.mgrid[:size, :size]
    grain = rng.normal(0, 1, (size, size))
    streak = rng.normal(0, 1, (1, size)) * 3.4
    soft = np.roll(grain, 1, 1) * .3 + np.roll(grain, -1, 1) * .3 + grain * .4

    # Deep wine-red channel leather.  The borrowed donor albedo read salmon under
    # the club's warm key lights, so this module owns a darker, more saturated map.
    # The donor's leather normal / ORM are reused verbatim, keeping the same grain.
    shutil.copyfile(BORROWED / 'merlot-normal.png', MAPS / 'merlot-normal.png')
    shutil.copyfile(BORROWED / 'merlot-orm.png', MAPS / 'merlot-orm.png')
    shade = soft * 5.0 + streak * 1.1
    merlot = np.array([56, 5, 16], float) + shade[:, :, None] * np.array([1., .48, .55])
    write_png(MAPS / 'merlot-color.png', np.clip(merlot, 0, 255))

    # Dark bronze: brushed, low-key, no champagne highlights.  The first pass
    # used [76,53,33] with .78 metal and read as polished copper from both sides.
    bronze = np.array([43, 31, 22], float) + (streak * .55 + soft * 1.5)[:, :, None]
    write_png(MAPS / 'dark-bronze-color.png', np.clip(bronze, 0, 255))
    height = streak + soft * .35
    dx = (np.roll(height, 1, 1) - np.roll(height, -1, 1)) * .11
    dy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * .11
    n = np.stack([dx, dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    write_png(MAPS / 'dark-bronze-normal.png', np.clip((n * .5 + .5) * 255, 0, 255))
    orm = np.stack([np.full((size, size), 255),
                    np.full((size, size), 168 + np.clip(soft * 6, -18, 18)),
                    np.full((size, size), 128)], -1)
    write_png(MAPS / 'dark-bronze-orm.png', np.clip(orm, 0, 255))

    # Smoked amber glass: vertical flutes in the normal, a near-black warm body.
    # Only the thin top rim should catch light; the panel itself stays smoked.
    flute = np.cos(2 * np.pi * xx / 24.)[:, :, None]
    amber = np.array([38, 21, 12], float) + (flute * 4 + soft[:, :, None] * 2.0)
    write_png(MAPS / 'smoked-amber-color.png', np.clip(amber, 0, 255))
    gx = np.sin(2 * np.pi * xx / 24.) * .34
    gn = np.stack([gx, np.zeros_like(gx), np.ones_like(gx)], -1)
    gn /= np.linalg.norm(gn, axis=-1, keepdims=True)
    write_png(MAPS / 'smoked-amber-normal.png', np.clip((gn * .5 + .5) * 255, 0, 255))
    write_png(MAPS / 'smoked-amber-orm.png',
              np.stack([np.full((size, size), 255), np.full((size, size), 96),
                        np.zeros((size, size))], -1))

    # Floor spill: a 2D soft pool, symmetric across the ribbon so PNG/UV V
    # orientation can never leave a hard edge.  Alpha vanishes at both width
    # edges and at both path ends; the bright core sits ~6 cm off the plinth.
    w, h = 256, 128
    u = np.linspace(0, 1, w)[None, :]
    v = np.linspace(0, 1, h)[:, None]
    across = np.clip(1 - np.abs(2 * v - 1), 0, 1) ** 1.45
    along = np.clip(np.minimum(u / .11, (1 - u) / .11), 0, 1)
    along = along * along * (3 - 2 * along)
    alpha = (188 * across * along)
    rgb = np.broadcast_to(np.array([255, 158, 68], np.uint8), (h, w, 3)).copy()
    write_png(MAPS / 'spill.png', rgb, alpha)


make_maps()


# ----------------------------------------------------------------------------
# Materials
# ----------------------------------------------------------------------------
def material(name, color, rough, metal=0, texture=None, texture_folder=None,
             emission=None, emit=0, trans=0, alpha=1, alpha_map=None, cull=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = (alpha >= 1) if cull is None else cull
    nt = m.node_tree
    s = nt.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value = (*color, 1)
    s.inputs['Roughness'].default_value = rough
    s.inputs['Metallic'].default_value = metal
    if texture:
        folder = texture_folder or MAPS

        def tex(channel):
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(str(folder / f'{texture}-{channel}.png'),
                                           check_existing=True)
            if channel not in ('color', 'spill'):
                t.image.colorspace_settings.name = 'Non-Color'
            return t
        nt.links.new(tex('color').outputs['Color'], s.inputs['Base Color'])
        n = nt.nodes.new('ShaderNodeNormalMap')
        n.inputs['Strength'].default_value = .42
        nt.links.new(tex('normal').outputs['Color'], n.inputs['Color'])
        nt.links.new(n.outputs['Normal'], s.inputs['Normal'])
        orm = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(tex('orm').outputs['Color'], orm.inputs[0])
        nt.links.new(orm.outputs['Green'], s.inputs['Roughness'])
        nt.links.new(orm.outputs['Blue'], s.inputs['Metallic'])
    if emission:
        s.inputs['Emission Color'].default_value = (*emission, 1)
        s.inputs['Emission Strength'].default_value = emit
    if trans:
        s.inputs['Transmission Weight'].default_value = trans
        s.inputs['IOR'].default_value = 1.49
    if alpha_map:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(str(MAPS / alpha_map), check_existing=True)
        # Feed only Alpha from this image.  Also linking its Color to Emission
        # made Blender emit two identically named glTF images; ForgeaX then
        # rejected the package with duplicate-source-key texture:spill.
        # The warm tint stays a constant emission colour instead.
        nt.links.new(t.outputs['Alpha'], s.inputs['Alpha'])
    if alpha != 1:
        s.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    return m


leather = material('SSB Merlot channel leather', (.12, .017, .026), .56,
                   texture='merlot')
welt = material('SSB Merlot piping', (.085, .014, .022), .42)
enamel = material('SSB Graphite plinth', (.030, .024, .026), .48, .34)
bronze = material('SSB Dark bronze', (.085, .058, .036), .55, .48,
                  texture='dark-bronze')
# glTF forbids KHR_materials_transmission with alphaMode BLEND. The smoked glass
# uses a single BLEND layer (back faces culled) instead; see AGENTS.md asset chain.
# The panel stays near-black; only the thin bronze rim and the flutes catch light.
glass = material('SSB Smoked amber fluted glass', (.075, .040, .022), .32,
                 texture='smoked-amber', emission=(.30, .115, .035), emit=.16,
                 alpha=.62, cull=True)
toe_lens = material('SSB Warm plinth light', (.42, .155, .035), .46,
                    emission=(1., .40, .115), emit=1.30)
reflector = material('SSB Plinth reflector', (.12, .062, .030), .46, .36,
                     emission=(.28, .075, .012), emit=.16)
spill = material('SSB Floor warm spill', (.12, .075, .035), .9,
                 emission=(1., .44, .13), emit=.27, alpha=.9,
                 alpha_map='spill.png', cull=True)

stone = material('M07 Satin aggregate table', (.09, .08, .08), .32, .13,
                 texture='stone', texture_folder=BORROWED)
champagne = material('SSB Champagne table metal', (.13, .09, .055), .50, .55,
                     texture='dark-bronze')
opal = material('SSB Warm lamp lens', (.86, .53, .22), .36,
                emission=(1., .58, .26), emit=2.25)

mats = [leather, welt, enamel, bronze, glass, toe_lens, reflector, spill,
        stone, champagne, opal]


# ----------------------------------------------------------------------------
# Mesh assembly helpers
# ----------------------------------------------------------------------------
class Assembly:
    def __init__(self, name):
        self.name = name
        self.vertices = []
        self.faces = []
        self.face_mats = []
        self.face_uvs = {}

    def add_surface(self, points, polygons, uvs, smooth, materials):
        start = len(self.vertices)
        self.vertices.extend(points)
        for indices, coords, rounded, mat in zip(polygons, uvs, smooth, materials):
            self.face_uvs[len(self.faces)] = (coords, rounded)
            self.faces.append(tuple(start + v for v in indices))
            self.face_mats.append(mats.index(mat))

    def add_upholstery(self, points, polygons, uvs, smooth):
        self.add_surface(points, polygons, uvs, smooth, [leather] * len(polygons))

    def append_mesh(self, b, mat, origin=(0, 0, 0), angle=0):
        transform = Matrix.Translation(Vector(origin)) @ Matrix.Rotation(angle, 4, 'Z')
        b.transform(transform)
        bmesh.ops.triangulate(b, faces=list(b.faces))
        b.normal_update()
        b.verts.index_update()
        offset = len(self.vertices)
        self.vertices.extend(tuple(v.co) for v in b.verts)
        for f in b.faces:
            self.faces.append(tuple(offset + v.index for v in f.verts))
            self.face_mats.append(mats.index(mat))
        b.free()

    def box(self, mat, position, size, radius=.008, angle=0, segments=2):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1)
        for v in b.verts:
            for i in range(3):
                v.co[i] *= size[i]
        if radius:
            bmesh.ops.bevel(b, geom=list(b.edges),
                            offset=min(radius, min(size) * .48),
                            segments=segments, affect='EDGES', profile=.52)
        self.append_mesh(b, mat, position, angle)

    def cyl(self, mat, xy, z, r, height, verts=24, ry=None):
        b = bmesh.new()
        bmesh.ops.create_cone(b, cap_ends=True, cap_tris=False,
                              segments=verts, radius1=r, radius2=r, depth=height)
        if ry is not None:
            for v in b.verts:
                v.co.y *= ry / r
        self.append_mesh(b, mat, (*xy, z))

    def object(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        for m in mats:
            mesh.materials.append(m)
        mesh.update()
        uv = mesh.uv_layers.new()
        for f, index in zip(mesh.polygons, self.face_mats):
            f.material_index = index
            if f.index in self.face_uvs:
                coords, rounded = self.face_uvs[f.index]
                f.use_smooth = rounded
                for li, coord in zip(f.loop_indices, coords):
                    uv.data[li].uv = coord
                continue
            axis = max(range(3), key=lambda j: abs(f.normal[j]))
            axes = [(1, 2), (0, 2), (0, 1)][axis]
            for li in f.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                uv.data[li].uv = (co[axes[0]] * 2.6, co[axes[1]] * 2.6)
        obj = bpy.data.objects.new(self.name, mesh)
        scene.collection.objects.link(obj)
        return obj


# ----------------------------------------------------------------------------
# The reusable module: sofa, low screen, end stiles, plinth and its light line.
# ----------------------------------------------------------------------------
# v2: symmetric horseshoe (both arms equally long) and a genuinely larger sofa.
# Hall bay centres are 3.0-3.9 m apart with only ~0.37 m between bays, so the
# along-wall axis can grow ~8%; the aisle-facing depth can grow 20%.  Heights
# are deliberately NOT scaled: 0.504 m seat / 1.063 m back stay put per
# SCALE_STANDARD.md (1 Unit = 1 m, furniture must keep human dimensions).
PLAN_X = 1.20
PLAN_Y = 1.08
module = Assembly('D189 Stage Side Booth Module')
shell, _ = build_bench(False, False, module.add_surface,
                       leather, welt, enamel, bronze, bronze,
                       toe_lens, bronze, reflector)
rail = plan(False, False)
screen_info = stage_module.build_low_screen(shell, module.add_surface,
                                            module.box, glass, bronze)
rib_info = stage_module.build_outer_ribs(shell, module.box, bronze)
build_backrest(False, False, module.add_upholstery)
spill_info = stage_module.build_floor_spill(rail, module.add_surface, spill)
# Enlarge only the plan: the upholstery, plinth, glass screen, end stiles and
# floor spill all share this vertex buffer, so they stay perfectly registered.
# Arc-length UVs stretch by the same factor; box/cylinder UVs are recomputed
# from the transformed positions inside Assembly.object().
module.vertices = [(x * PLAN_X, y * PLAN_Y, z) for x, y, z in module.vertices]
module_obj = module.object()

# ----------------------------------------------------------------------------
# Round table + table lamp: an independent, re-placeable object.
# Geometry and local coordinates are identical to the previous Hall donor.
# ----------------------------------------------------------------------------
table = Assembly('D189 Stage Side Booth Table')
# Keep the table's real ~1.0 m diameter AND its original local centre.  The
# scene's DRINK_BOOTH_D*_COUPE/TUMBLER roots are baked at (1.36,1.18) and
# (1.14,1.45); moving the table by the plan scale left the tumbler only ~25 mm
# from the rim and desynchronised the assembly's opal point light.  At the
# original centre the table still sits within ~80 mm of the enlarged U's plan
# centre, so all existing scene bindings stay valid.
xy = (1.34, 1.30)
table.cyl(champagne, xy, .028, .265, .048, 32, .245)
table.cyl(champagne, xy, .344, .071, .61)
table.cyl(champagne, xy, .651, .50, .043, 64, .50)
table.cyl(stone, xy, .679, .495, .022, 64, .495)
lx, ly = 1.53, 1.54
table.cyl(champagne, (lx, ly), .7025, .078, .025)
table.cyl(opal, (lx, ly), .797, .057, .162)
table.cyl(champagne, (lx, ly), .884, .071, .014)
for i in range(12):
    a = i * math.pi / 6
    table.cyl(champagne, (lx + .063 * math.cos(a), ly + .063 * math.sin(a)),
              .794, .0038, .166, 6)
table_obj = table.object()
# No offset: the engine reuses each booth root transform verbatim for its table.

# ----------------------------------------------------------------------------
# Save, export, bake the steady table lamp pool.
# ----------------------------------------------------------------------------
bpy.ops.file.pack_all()
blend = SRC / 'D189-Stage-Side-Booth.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
glb = ASSETS / 'D189-Stage-Side-Booth.glb'
# The validated Hall donor ("Afterimage Hall Booth") carries a 3.2 m node
# translation in D189-Afterimage-Booths.glb.  Match it verbatim on both new
# nodes so ForgeaX resolves this package identically whether or not its mesh
# sub-asset import carries node TRS.  The .blend stays at the origin for
# editing and for the isolated inspection renders.
module_obj.location.x = 3.2
table_obj.location.x = 3.2
bpy.ops.export_scene.gltf(filepath=str(glb), export_tangents=True, export_yup=True)
module_obj.location.x = 0.
table_obj.location.x = 0.
bake(glb)

report = {
    'module': {'object': module_obj.name, 'vertices': len(module.vertices),
               'triangles': len(module.faces)},
    'table': {'object': table_obj.name, 'vertices': len(table.vertices),
              'triangles': len(table.faces), 'tableTopM': .690},
    'screen': screen_info, 'outerRibs': rib_info, 'floorSpill': spill_info,
    'heightsM': {'seat': stage_module.SEAT_Z, 'back': stage_module.BACK_Z,
                 'glassTop': stage_module.GLASS_HIGH,
                 'postTop': stage_module.POST_HIGH},
    'materials': [m.name for m in mats],
    'footprint': {'xM': [0, round(2.13 * PLAN_X, 3)],
                  'yM': [0, round(2.55 * PLAN_Y, 3)],
                  'planScale': {'x': PLAN_X, 'y': PLAN_Y},
                  'symmetricArms': True,
                  'screenPathReportedBeforePlanScale': True,
                  'tablePlanScaled': False,
                  'glasswareAnchorsPreserved': True},
}
(SRC / 'build-report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
print('STAGE SIDE BOOTH BUILT', json.dumps(report, ensure_ascii=False))
