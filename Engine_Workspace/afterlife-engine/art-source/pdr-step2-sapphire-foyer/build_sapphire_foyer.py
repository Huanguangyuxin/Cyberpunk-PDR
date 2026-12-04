"""Step 2 Black Sapphire (宝石青) Foyer, Column-Free Steel-Truss Skybridge & West Casino Generator.

Editable Blender 5.2 LTS generator (1 unit = 1 m, Blender Z-up -> glTF/Engine Y-up):
  Mapping: Blender (X, Y, Z) -> Engine (X, Z, -Y)
  Therefore Engine Z_eng = -Y_blender  =>  Blender Y = -Z_eng, Blender Z = Y_eng!

Assets authored in this file (matching Black Sapphire visual boards 02 & 05):
  1. SF_BRIDGE_TRUSS       : Column-free full-span exposed forged-steel & rebar Warren truss +
                             wall cantilever haunch brackets + cross-transom soffit under y = 3.65 m bridge.
  2. SF_BRIDGE_BALUSTRADE  : Sculpted satin-bronze & obsidian bridge fascia + fluted bronze newel posts +
                             illuminated etched-gold-mesh glass balustrades (South & North bridge rails).
  3. SF_CASINO_PLINTH      : Stepped black-obsidian marble casino stage (2 climbable 0.12 m steps, lit
                             bronze nosings, framed Art-Deco geometric carpet deck).
  4. SF_CASINO_FEATURE_WALL: Patinated bronze slab field, deep rolled-metal sides and a single radial bronze fan.
  5. SF_CASINO_BANQUETTE   : Continuous curved deep-oxblood diamond-quilted leather lounge banquette.
  6. SF_CASINO_TABLES      : 3 high-poly luxury Black Sapphire gaming tables (2 Cyber-Roulette with 3D
                             wheels + 1 High-Roller Baccarat/Poker) + lounge chairs. Original pillars
                             and gold stacks remain only on the central baccarat table.
  7. SF_CASINO_CHANDELIERS : 2 multi-tiered brushed-bronze & fluted crystal-rod luxury chandeliers.
  8. SF_ENTRANCE_PORTAL    : Monumental Black Sapphire obsidian-marble & brushed-bronze Art-Deco portal
                             framing the retained openable AFTERIMAGE glass doors + flush steel dust-grille.
  9. SF_SOUTH_FOYER_WALL   : Warm mineral and folded gunmetal foyer walls with bundled flutes and bronze reveals.
  Further hall elevations are produced by sapphire_wall_bays.py.

Outputs:
  - art-source/pdr-step2-sapphire-foyer/textures/*.png  (editable layered PBR maps)
  - art-source/pdr-step2-sapphire-foyer/PDR-Step2-Sapphire-Foyer.blend
  - assets/PDR-Step2-Sapphire-Foyer.glb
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
TEX_DIR = ROOT / 'textures'
TEX_DIR.mkdir(exist_ok=True)
ENGINE = ROOT.parent.parent
ASSETS = ENGINE / 'assets'
OUT_BLEND = ROOT / 'PDR-Step2-Sapphire-Foyer.blend'
OUT_GLB = ASSETS / 'PDR-Step2-Sapphire-Foyer.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
collection = bpy.data.collections.new('PDR_Step2_Sapphire_Foyer')
scene.collection.children.link(collection)


# ---------------------------------------------------------------------------
# Coordinate helper: Engine (x, y_up, z_depth) -> Blender (x, -z_depth, y_up)
# ---------------------------------------------------------------------------
def e2b(x, y_eng, z_eng):
    return (x, -z_eng, y_eng)


# ---------------------------------------------------------------------------
# Layered Procedural PBR Texture Synthesis (Saved to disk & reloaded cleanly!)
# ---------------------------------------------------------------------------
def fbm_2d(size, seed, octaves=5, freq=4.0):
    """Tileable multi-octave periodic value noise for rich stone & fabric maps."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 0.5
    f = int(freq)
    for _ in range(octaves):
        grid = rng.uniform(0.0, 1.0, (f, f)).astype(np.float32)
        gx = (xx * f) % f
        gy = (yy * f) % f
        x0 = np.floor(gx).astype(np.int32)
        y0 = np.floor(gy).astype(np.int32)
        x1 = (x0 + 1) % f
        y1 = (y0 + 1) % f
        tx = gx - x0
        ty = gy - y0
        sx = tx * tx * (3.0 - 2.0 * tx)
        sy = ty * ty * (3.0 - 2.0 * ty)
        n00 = grid[y0, x0]
        n10 = grid[y0, x1]
        n01 = grid[y1, x0]
        n11 = grid[y1, x1]
        nx0 = n00 * (1.0 - sx) + n10 * sx
        nx1 = n01 * (1.0 - sx) + n11 * sx
        acc += (nx0 * (1.0 - sy) + nx1 * sy) * amp
        amp *= 0.5
        f *= 2
    acc = (acc - acc.min()) / max(1e-6, acc.max() - acc.min())
    return acc


def height_to_normal_u8(h, strength=2.2):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nrm = np.dstack([-dx, -dy, np.ones_like(dx)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    return np.clip((nrm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)


def make_image(name, rgba_u8, non_color=False):
    h, w, c = rgba_u8.shape
    if c == 3:
        rgba = np.concatenate([rgba_u8, np.full((h, w, 1), 255, dtype=np.uint8)], axis=2)
    else:
        rgba = rgba_u8
    flat = np.ascontiguousarray(rgba[::-1], dtype=np.float32) / 255.0
    img = bpy.data.images.new(name, width=w, height=h, alpha=(c == 4))
    img.pixels.foreach_set(flat.ravel())
    img.update()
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


def make_mineral_finish(bronze=False, gunmetal=False):
    """Low-contrast limestone aggregate with directional honing and rough pores."""
    import zlib
    n=1024
    broad=fbm_2d(n,842,4,3)
    grains=fbm_2d(n,845,3,36)
    pore=np.clip((fbm_2d(n,848,2,105)-.68)*3.0,0,1)
    rng=np.random.default_rng(847)
    grit=rng.normal(0,.9,(n,n)).astype(np.float32)
    y,x=np.mgrid[:n,:n]
    bedding=(2.7*np.cos(2*np.pi*(x/n+y/n*2)+broad*5))
    field=(broad-.5)*13+(grains-.5)*7-7*pore+bedding+grit
    base=np.stack([q+field for q in (90,78,68)],axis=-1)
    height=.38*grains-.12*pore+.020*grit
    nrm=height_to_normal_u8(height,.85)
    rough=np.clip(134+22*grains+15*pore-6*broad,0,255)
    orm=np.stack([250-12*pore,rough,np.zeros_like(rough)],axis=-1)
    prefix='SF_HonedMineral_'
    if bronze:
        # Hammered rolled sheet: wide tonal bloom and short-wavelength brush marks.
        brush=rng.normal(0,1,(n,1)) + .35*grit
        finish=(broad-.5)*39+(grains-.5)*17+1.7*brush
        base=np.stack([q+finish*f for q,f in ((121,1.0),(89,.82),(62,.66))],axis=-1)
        nrm=height_to_normal_u8(.40*grains+.018*brush,1.05)
        rough=np.clip(119+34*(grains-.5)+18*(broad-.5)+2*brush,95,155)
        orm=np.stack([250-6*pore,rough,210+11*grains],axis=-1)
        prefix='SF_PatinatedBronze_'
    if gunmetal:
        # The dominant graphite lacquer is near-neutral; brushed highlights roll
        # across the jamb without reading like a timber grain or a gold border.
        brush=rng.normal(0,1,(n,1)) + .23*grit
        finish=(grains-.5)*4+1.1*brush
        base=np.stack([q+finish for q in (77,78,80)],axis=-1)
        nrm=height_to_normal_u8(.006*brush+.018*grains,.65)
        rough=np.clip(98+12*(broad-.5)+5*brush,75,124)
        orm=np.stack([np.full_like(rough,252),rough,np.full_like(rough,211)],axis=-1)
        prefix='SF_BrushedGunmetal_'
    def texture(kind,array,noncolor):
        data=np.uint8(np.clip(array,0,255))
        def chunk(tag,v):
            return struct.pack('!I',len(v))+tag+v+struct.pack('!I',zlib.crc32(tag+v)&0xffffffff)
        file=TEX_DIR/(prefix+kind+'.png')
        pixels=b''.join(b'\0'+row.tobytes() for row in data)
        file.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(pixels,6))+chunk(b'IEND',b''))
        im=bpy.data.images.load(str(file))
        im.colorspace_settings.name='Non-Color' if noncolor else 'sRGB'
        im.pack()
        return im
    return (texture('Base',base,False),texture('Normal',nrm,True),texture('ORM',orm,True))


def make_obsidian_marble_textures():
    """Honed dark obsidian marble with restrained champagne-gold veins."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    f1 = fbm_2d(n, 711, octaves=5, freq=4)
    f2 = fbm_2d(n, 712, octaves=4, freq=8)
    phase = (xx * 1.8 - yy * 1.2) * math.pi * 2.0 + f1 * 4.8
    vein = np.power(1.0 - np.abs(np.sin(phase)), 14.0)
    r = np.clip(14 + f1 * 12 + vein * 135, 0, 255)
    g = np.clip(16 + f1 * 13 + vein * 108, 0, 255)
    b = np.clip(20 + f1 * 15 + vein * 68, 0, 255)
    albedo = np.dstack([r, g, b]).astype(np.uint8)
    h = np.clip(0.5 + f2 * 0.10 - vein * 0.06, 0.0, 1.0)
    nrm = height_to_normal_u8(h, strength=1.2)
    rough = np.clip((0.20 + f2 * 0.12 - vein * 0.04) * 255, 35, 130).astype(np.uint8)
    metal = np.clip(vein * 90, 0, 140).astype(np.uint8)
    orm = np.dstack([np.full_like(rough, 250), rough, metal])
    return (
        make_image('SF_ObsidianMarble_Base', albedo),
        make_image('SF_ObsidianMarble_Normal', nrm, non_color=True),
        make_image('SF_ObsidianMarble_ORM', orm, non_color=True),
    )


def make_deco_carpet_textures():
    """Art-Deco interlocking champagne-gold geometric maze on deep charcoal wool pile."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    f = fbm_2d(n, 721, octaves=4, freq=16)
    cell = 64.0
    ux = (xx % cell) / cell
    uy = (yy % cell) / cell
    # Crisp Art-Deco nested diamond + keyline fretwork
    d1 = np.abs((ux - 0.5) + (uy - 0.5))
    d2 = np.abs((ux - 0.5) - (uy - 0.5))
    line_a = ((np.abs(d1 - 0.44) < 0.045) | (np.abs(d2 - 0.44) < 0.045)).astype(np.float32)
    line_b = ((np.abs(d1 - 0.22) < 0.032) | (np.abs(d2 - 0.22) < 0.032)).astype(np.float32)
    border = ((ux < 0.04) | (ux > 0.96) | (uy < 0.04) | (uy > 0.96)).astype(np.float32)
    gold = np.clip(line_a + line_b * 0.8 + border * 0.55, 0.0, 1.0)

    r = np.clip(20 + f * 12 + gold * 125, 0, 255)
    g = np.clip(21 + f * 12 + gold * 96, 0, 255)
    b = np.clip(24 + f * 13 + gold * 52, 0, 255)
    albedo = np.dstack([r, g, b]).astype(np.uint8)
    h = np.clip(0.45 + f * 0.25 + gold * 0.14, 0.0, 1.0)
    nrm = height_to_normal_u8(h, strength=2.6)
    rough = np.clip((0.90 - gold * 0.16 + (0.5 - f) * 0.08) * 255, 160, 250).astype(np.uint8)
    orm = np.dstack([np.clip(210 + gold * 40, 0, 255).astype(np.uint8), rough, np.zeros_like(rough)])
    return (
        make_image('SF_DecoCarpet_Base', albedo),
        make_image('SF_DecoCarpet_Normal', nrm, non_color=True),
        make_image('SF_DecoCarpet_ORM', orm, non_color=True),
    )


def make_quilted_leather_textures():
    """Deep wine-oxblood diamond-quilted tufted leather (chairs, table bumpers, banquette)."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    f = fbm_2d(n, 731, octaves=4, freq=12)
    # Diamond grid in rotated UV space
    u = ((xx + yy) % 64.0) / 64.0
    v = ((xx - yy) % 64.0) / 64.0
    du = np.minimum(u, 1.0 - u) * 2.0  # 0 at seam, 1 at pillow center
    dv = np.minimum(v, 1.0 - v) * 2.0
    pillow = np.sqrt(np.clip(du * dv, 0.0, 1.0))
    seam = np.clip((np.minimum(du, dv) - 0.04) / 0.08, 0.0, 1.0)
    h = np.clip(0.15 + pillow * 0.72 + f * 0.06, 0.0, 1.0)

    r = np.clip((18 + seam * 48 + pillow * 16 + f * 8), 0, 255)
    g = np.clip((5 + seam * 11 + pillow * 5 + f * 4), 0, 255)
    b = np.clip((8 + seam * 15 + pillow * 7 + f * 5), 0, 255)
    albedo = np.dstack([r, g, b]).astype(np.uint8)
    nrm = height_to_normal_u8(h, strength=3.2)
    rough = np.clip((0.58 - pillow * 0.16 + (1.0 - seam) * 0.25) * 255, 75, 225).astype(np.uint8)
    ao = np.clip((0.45 + seam * 0.55) * 255, 80, 255).astype(np.uint8)
    orm = np.dstack([ao, rough, np.full_like(rough, 10)])
    return (
        make_image('SF_QuiltedLeather_Base', albedo),
        make_image('SF_QuiltedLeather_Normal', nrm, non_color=True),
        make_image('SF_QuiltedLeather_ORM', orm, non_color=True),
    )


def make_gaming_felt_textures():
    """Velvety deep emerald-sapphire casino felt with crisp gold Art-Deco betting grid."""
    n = 512
    f = fbm_2d(n, 741, octaves=4, freq=16)
    r = np.clip(8 + f * 8, 0, 255).astype(np.float32)
    g = np.clip(54 + f * 18, 0, 255).astype(np.float32)
    b = np.clip(44 + f * 15, 0, 255).astype(np.float32)

    # Crisp gold casino table layout lines (outer stadium frame + 3x12 betting cells + oval)
    gold_mask = np.zeros((n, n), dtype=np.float32)
    # Outer double gold border
    gold_mask[24:30, 28:n - 28] = 1.0
    gold_mask[n - 30:n - 24, 28:n - 28] = 1.0
    gold_mask[24:n - 24, 28:34] = 1.0
    gold_mask[24:n - 24, n - 34:n - 28] = 1.0
    gold_mask[42:45, 46:n - 46] = 0.85
    gold_mask[n - 45:n - 42, 46:n - 46] = 0.85
    gold_mask[42:n - 42, 46:49] = 0.85
    gold_mask[42:n - 42, n - 49:n - 46] = 0.85
    # Betting grid cells (rows & columns)
    for k in range(4):
        yy = 132 + k * 76
        gold_mask[yy:yy + 3, 76:n - 76] = 0.95
    for c in range(9):
        xx = 76 + c * 45
        gold_mask[132:363, xx:xx + 3] = 0.95
    # Alternating subtle dark-crimson & obsidian betting box accents
    for r_idx in range(3):
        for c_idx in range(8):
            y0, y1 = 138 + r_idx * 76, 204 + r_idx * 76
            x0, x1 = 82 + c_idx * 45, 118 + c_idx * 45
            if (r_idx + c_idx) % 2 == 0:
                r[y0:y1, x0:x1] = 88
                g[y0:y1, x0:x1] = 18
                b[y0:y1, x0:x1] = 24
            else:
                r[y0:y1, x0:x1] = 14
                g[y0:y1, x0:x1] = 24
                b[y0:y1, x0:x1] = 26

    r = np.clip(r * (1.0 - gold_mask) + 215 * gold_mask, 0, 255)
    g = np.clip(g * (1.0 - gold_mask) + 170 * gold_mask, 0, 255)
    b = np.clip(b * (1.0 - gold_mask) + 86 * gold_mask, 0, 255)
    albedo = np.dstack([r, g, b]).astype(np.uint8)
    nrm = height_to_normal_u8(0.5 + f * 0.16, strength=1.8)
    rough = np.clip((0.88 - gold_mask * 0.32) * 255, 120, 240).astype(np.uint8)
    metal = np.clip(gold_mask * 165, 0, 200).astype(np.uint8)
    orm = np.dstack([np.full_like(rough, 240), rough, metal])
    return (
        make_image('SF_GamingFelt_Base', albedo),
        make_image('SF_GamingFelt_Normal', nrm, non_color=True),
        make_image('SF_GamingFelt_ORM', orm, non_color=True),
    )


def make_forged_steel_textures():
    """Architectural dark gunmetal forged steel / rebar surface."""
    n = 512
    f1 = fbm_2d(n, 751, octaves=5, freq=8)
    f2 = fbm_2d(n, 752, octaves=3, freq=32)
    base = np.clip(28 + f1 * 22 + f2 * 10, 18, 75)
    albedo = np.dstack([base * 0.94, base * 0.98, np.clip(base * 1.08, 0, 255)]).astype(np.uint8)
    nrm = height_to_normal_u8(0.5 + f1 * 0.22 + f2 * 0.12, strength=2.4)
    rough = np.clip((0.36 + f1 * 0.22) * 255, 65, 175).astype(np.uint8)
    metal = np.clip((0.82 - f2 * 0.10) * 255, 160, 245).astype(np.uint8)
    orm = np.dstack([np.full_like(rough, 245), rough, metal])
    base_tex = make_image('SF_ForgedSteel_Base', albedo)
    normal_tex = make_image('SF_ForgedSteel_Normal', nrm, non_color=True)
    # The bridge tension members use the same forging grain under a satin oxide finish.
    bar_orm = np.dstack([np.full_like(rough, 245),
                         (255 * (0.61 + 0.14 * f1)).astype(np.uint8),
                         (255 * (0.77 - 0.10 * f2)).astype(np.uint8)])
    return ((base_tex, normal_tex, make_image('SF_ForgedSteel_ORM', orm, non_color=True)),
            (base_tex, normal_tex, make_image('SF_SatinBrace_ORM', bar_orm, non_color=True)))


def cv_blur(a, passes=2):
    """Small separable wrap-around blur (pre-filter for grazing-angle mesh glass)."""
    out = a.astype(np.float32)
    for _ in range(passes):
        out = (np.roll(out, 1, 0) + 2 * out + np.roll(out, -1, 0)) * 0.25
        out = (np.roll(out, 1, 1) + 2 * out + np.roll(out, -1, 1)) * 0.25
    return out

def make_mesh_glass_textures(soft=False):
    """Warm illuminated etched-gold architectural wire-mesh glass (matching bridge board 02)."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    # A single laminated etch. Rounded strand profiles survive minification;
    # preserve mean opacity and luminance when replacing the former two sheets.
    def wire(coord,pitch,width):
        dist=np.abs((coord+.5*pitch) % pitch-.5*pitch)
        t=np.clip((width+.8-dist)/1.6,0,1)
        return t*t*(3-2*t)
    # Each 0.93 m-high panel retains a fine laminated etch at arm's length.
    # The horizontal spacing is 77.5 mm; the other dimension varies with bay width.
    pitch_x, pitch_y = n / 24, n / 12
    # Side galleries are seen at grazing angles: pre-filter strands (wider, softer)
    # so anisotropic minification cannot beat against the pixel grid.
    wscale = 1.7 if soft else 1.0
    gx = wire(xx, pitch_x, wscale * 2.15 * pitch_x / 16)
    gy = wire(yy, pitch_y, wscale * 1.7 * pitch_y / 16)
    if soft:
        gx = cv_blur(gx)
        gy = cv_blur(gy)
    strands = 1 - (1 - gx) * (1 - gy)
    if soft:
        strands = 0.55 * strands + 0.45 * strands.mean()
    # The glass carries a diffuse bronze veil between the strands. Trade peak
    # contrast for this veil without changing mean wire coverage or base tint.
    mesh_w = .17 + .66 * (.70 * strands + .30 * strands.mean())
    v_norm = yy / float(n)
    edge_glow = np.exp(-v_norm * 5.0) * 1.15 + np.exp(-(1.0 - v_norm) * 6.5) * 0.85 + 0.22
    lit = np.clip(mesh_w * edge_glow + edge_glow * 0.28, 0.0, 1.0)

    r = np.clip(24 + lit * 220, 0, 255).astype(np.uint8)
    g = np.clip(18 + lit * 165, 0, 255).astype(np.uint8)
    b = np.clip(14 + lit * 92, 0, 255).astype(np.uint8)
    single_alpha=np.clip((85+lit*145)/255.,0.,1.)
    a=np.rint((1-(1-single_alpha)**2)*255).astype(np.uint8)
    rgba = np.dstack([r, g, b, a])
    emis = np.dstack([
        np.clip(lit * 240, 0, 255).astype(np.uint8),
        np.clip(lit * 172, 0, 255).astype(np.uint8),
        np.clip(lit * 82, 0, 255).astype(np.uint8),
    ])
    return (
        make_image('SF_MeshGlassSide_Base' if soft else 'SF_MeshGlass_Base', rgba),
        make_image('SF_MeshGlassSide_Emissive' if soft else 'SF_MeshGlass_Emissive', emis),
    )


def make_holo_pillar_texture():
    """Translucent Cyberpunk sapphire-cyan vertical hologram scan matrix (board 05)."""
    w, h = 512, 512
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(771)
    scan = (np.sin(yy * 0.85) * 0.5 + 0.5) * 0.55 + 0.45
    vfade = np.sin(np.clip(yy / h, 0.0, 1.0) * math.pi)
    grid_v = ((xx % 32.0) < 2.0).astype(np.float32) * 0.5
    grid_h = ((yy % 32.0) < 2.0).astype(np.float32) * 0.45
    blocks = np.zeros((h, w), dtype=np.float32)
    for _ in range(95):
        bx = int(rng.integers(0, w - 36))
        by = int(rng.integers(24, h - 40))
        bw = int(rng.integers(8, 34))
        bh = int(rng.integers(4, 14))
        blocks[by:by + bh, bx:bx + bw] = float(rng.uniform(0.45, 1.0))
    intensity = np.clip((0.28 + grid_v + grid_h + blocks * 0.85) * scan * (0.35 + 0.65 * vfade), 0.0, 1.0)
    r = np.clip(intensity * 65, 0, 255).astype(np.uint8)
    g = np.clip(intensity * 238, 0, 255).astype(np.uint8)
    b = np.clip(intensity * 255, 0, 255).astype(np.uint8)
    a = np.clip(45 + intensity * 175, 25, 225).astype(np.uint8)
    return make_image('SF_HoloCyan_Matrix', np.dstack([r, g, b, a]))


def make_afterimage_sign_texture():
    """Crisp champagne-gold backlit Art-Deco 'AFTERIMAGE' portal header plaque (1024x256)."""
    w, h = 1024, 256
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[:, :] = (10, 13, 16)
    # Art-Deco double stepped bronze border
    img[14:22, 24:w - 24] = (205, 162, 88)
    img[h - 22:h - 14, 24:w - 24] = (205, 162, 88)
    img[14:h - 14, 24:32] = (205, 162, 88)
    img[14:h - 14, w - 32:w - 24] = (205, 162, 88)
    img[30:34, 44:w - 44] = (145, 112, 62)
    img[h - 34:h - 30, 44:w - 44] = (145, 112, 62)
    # Flanking Art-Deco sunburst fans (left & right)
    for side in (0, 1):
        cx = 128 if side == 0 else w - 128
        cy = h // 2
        for k in range(-3, 4):
            ang = k * 0.20 + (0.0 if side == 0 else math.pi)
            for rad in range(16, 78):
                px = int(cx + math.cos(ang) * rad)
                py = int(cy + math.sin(ang) * rad * 0.85)
                if 36 < py < h - 36 and 38 < px < w - 38:
                    img[py - 2:py + 2, px - 2:px + 2] = (225, 182, 102)
    # Crisp geometric 5x7 pixel-vector bitmap font for "AFTERIMAGE"
    FONT = {
        'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
        'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
        'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
        'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
        'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
        'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
        'M': ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
        'G': ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    }
    word = "AFTERIMAGE"
    cell = 10
    char_w = 5 * cell
    gap = 12
    total_w = len(word) * char_w + (len(word) - 1) * gap
    x_start = (w - total_w) // 2
    y_start = (h - 7 * cell) // 2
    for idx, ch in enumerate(word):
        glyph = FONT[ch]
        gx0 = x_start + idx * (char_w + gap)
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == '1':
                    py0 = y_start + ry * cell
                    px0 = gx0 + rx * cell
                    img[py0:py0 + cell - 1, px0:px0 + cell - 1] = (255, 224, 152)
    return make_image('SF_Afterimage_Header', img)


# ---------------------------------------------------------------------------
# PBR Material Library
# ---------------------------------------------------------------------------
def make_pbr_mat(name, base_color, roughness, metallic, textures=None,
                 emission=None, emission_strength=0.0, coat=0.0, alpha_tex=None, blend_alpha=False):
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
            nb = nt.nodes.new('ShaderNodeTexImage')
            nb.image = tex_base
            nt.links.new(nb.outputs['Color'], bsdf.inputs['Base Color'])
            if blend_alpha:
                nt.links.new(nb.outputs['Alpha'], bsdf.inputs['Alpha'])
        if tex_nrm:
            nn = nt.nodes.new('ShaderNodeTexImage')
            nn.image = tex_nrm
            nmap = nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(nn.outputs['Color'], nmap.inputs['Color'])
            nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
        if tex_orm:
            no = nt.nodes.new('ShaderNodeTexImage')
            no.image = tex_orm
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(no.outputs['Color'], sep.inputs['Color'])
            nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
            nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    if alpha_tex is not None:
        na = nt.nodes.new('ShaderNodeTexImage')
        na.image = alpha_tex
        nt.links.new(na.outputs['Color'], bsdf.inputs['Base Color'])
        nt.links.new(na.outputs['Alpha'], bsdf.inputs['Alpha'])
    if emission is not None:
        if isinstance(emission, bpy.types.Image):
            ne = nt.nodes.new('ShaderNodeTexImage')
            ne.image = emission
            nt.links.new(ne.outputs['Color'], bsdf.inputs['Emission Color'])
            if not textures and alpha_tex is None:
                nt.links.new(ne.outputs['Color'], bsdf.inputs['Base Color'])
        else:
            bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    if blend_alpha or alpha_tex is not None:
        if hasattr(mat, 'blend_method'):
            mat.blend_method = 'BLEND'
    return mat


obsidian_tex = make_obsidian_marble_textures()
carpet_tex = make_deco_carpet_textures()
leather_tex = make_quilted_leather_textures()
felt_tex = make_gaming_felt_textures()
steel_tex, bar_tex = make_forged_steel_textures()
mesh_glass_base, mesh_glass_emis = make_mesh_glass_textures()
mesh_glass_side_base, mesh_glass_side_emis = make_mesh_glass_textures(soft=True)
holo_cyan_tex = make_holo_pillar_texture()
sign_tex = make_afterimage_sign_texture()

MATS = {
    'mineral': make_pbr_mat('SF_Honed_Warm_Mineral',(0.16,.13,.11),.58,.0,textures=make_mineral_finish()),
    'patinated_sheet': make_pbr_mat('SF_Patinated_Bronze_Plate',(.36,.22,.12),.48,.84,textures=make_mineral_finish(bronze=True)),
    'smoked_sheet': make_pbr_mat('SF_Smoked_Folded_Metal',(.095,.081,.074),.45,.72),
    'portal_graphite': make_pbr_mat('SF_Brushed_Graphite_Jamb',(.08,.08,.085),.38,.83,textures=make_mineral_finish(gunmetal=True)),
    'obsidian_marble': make_pbr_mat('SF_Obsidian_Marble', (0.04, 0.045, 0.052), 0.24, 0.08, textures=obsidian_tex, coat=0.55),
    'deco_carpet': make_pbr_mat('SF_Deco_Carpet', (0.12, 0.11, 0.10), 0.88, 0.0, textures=carpet_tex),
    'leather': make_pbr_mat('SF_Oxblood_Leather', (0.20, 0.04, 0.06), 0.50, 0.04, textures=leather_tex, coat=0.18),
    'felt': make_pbr_mat('SF_Emerald_Felt', (0.04, 0.20, 0.15), 0.86, 0.02, textures=felt_tex),
    'steel': make_pbr_mat('SF_Forged_Steel', (0.11, 0.12, 0.14), 0.40, 0.86, textures=steel_tex),
    'dark_steel': make_pbr_mat('SF_Dark_Gunmetal', (0.055, 0.062, 0.074), 0.36, 0.88),
    'rebar': make_pbr_mat('SF_Structural_Rebar', (0.14, 0.15, 0.17), 0.68, 0.72, textures=bar_tex),
    'bronze': make_pbr_mat('SF_Champagne_Bronze', (0.52, 0.36, 0.17), 0.28, 0.92),
    'antique_bronze': make_pbr_mat('SF_Antique_Bronze', (0.26, 0.18, 0.09), 0.38, 0.88),
    'mesh_glass': make_pbr_mat('SF_Mesh_Glass', (0.35, 0.26, 0.15), 0.23, 0.25,
                               alpha_tex=mesh_glass_base, emission=mesh_glass_emis, emission_strength=0.95,
                               coat=0.40, blend_alpha=True),
    'mesh_glass_side': make_pbr_mat('SF_Mesh_Glass_Side', (0.35, 0.26, 0.15), 0.32, 0.20,
                                    alpha_tex=mesh_glass_side_base, emission=mesh_glass_side_emis, emission_strength=0.65,
                                    coat=0.20, blend_alpha=True),
    'warm_led': make_pbr_mat('SF_Warm_Gold_LED', (0.95, 0.72, 0.36), 0.18, 0.0,
                             emission=(1.0, 0.72, 0.32), emission_strength=2.8),
    'bridge_diffuser': make_pbr_mat('SF_Bridge_Satin_Diffuser', (0.61, 0.45, 0.26), 0.62, 0.0,
                                    emission=(1.0, 0.72, 0.32), emission_strength=0.85),
    'crystal_rod': make_pbr_mat('SF_Crystal_Chandelier_Rod', (0.96, 0.84, 0.62), 0.08, 0.05,
                                emission=(1.0, 0.78, 0.46), emission_strength=1.3, coat=0.40),
    'holo_cyan': make_pbr_mat('SF_Holo_Cyan_Pillar', (0.12, 0.85, 0.96), 0.12, 0.0,
                              alpha_tex=holo_cyan_tex, emission=holo_cyan_tex, emission_strength=2.3,
                              blend_alpha=True),
    'holo_gold': make_pbr_mat('SF_Holo_Gold_Chips', (0.95, 0.72, 0.24), 0.16, 0.30,
                              emission=(1.0, 0.74, 0.24), emission_strength=1.9),
    'emitter_cyan': make_pbr_mat('SF_Holo_Emitter_Diode', (0.08, 0.84, 1.0), 0.18, 0.0,
                                 emission=(0.08, 0.84, 1.0), emission_strength=1.55),
    'sign_header': make_pbr_mat('SF_Afterimage_Sign', (0.10, 0.10, 0.10), 0.20, 0.35,
                                emission=sign_tex, emission_strength=1.55, coat=0.6),
    'void_cavity': make_pbr_mat('SF_Vent_Cavity', (0.012, 0.014, 0.016), 0.92, 0.10),
}


# ---------------------------------------------------------------------------
# High-Poly Multi-Material BMesh Builder (Engine-coord convenience helpers)
# ---------------------------------------------------------------------------
class SapphireBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_idx = {}
        self.explicit_uv_faces = []

    def _slot(self, mat_key):
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_list)
            self.mat_list.append(MATS[mat_key])
        return self.mat_idx[mat_key]

    def _tag(self, verts, mat_key, smooth=False):
        idx = self._slot(mat_key)
        vset = set(verts)
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = idx
                f.smooth = smooth

    def add_box_e(self, size_e, center_e, rot_e=(0, 0, 0), mat='dark_steel', bevel=0.0, segments=2, smooth=False):
        """Add box specified in Engine Y-up coordinates (sx, sy_up, sz_depth)."""
        sx, sy_e, sz_e = size_e
        cx, cy_e, cz_e = center_e
        # Blender sizes: (sx, sz_e, sy_e), center: (cx, -cz_e, cy_e)
        # Rotation around Engine Y (yaw) = rotation around Blender Z!
        rx_e, ry_e, rz_e = rot_e
        m = (Matrix.Translation((cx, -cz_e, cy_e))
             @ Euler((rx_e, -rz_e, ry_e), 'XYZ').to_matrix().to_4x4()
             @ Matrix.Diagonal((sx, sz_e, sy_e, 1.0)))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        verts = res['verts']
        if bevel > 0.0:
            b = min(bevel, min(sx, sy_e, sz_e) * 0.38)
            vset = set(verts)
            edges = [e for e in self.bm.edges if e.verts[0] in vset and e.verts[1] in vset]
            out = bmesh.ops.bevel(self.bm, geom=edges, offset=b, offset_type='OFFSET',
                                  segments=segments, profile=0.5, affect='EDGES', clamp_overlap=True)
            verts = list(vset | set(out['verts']))
        self._tag(verts, mat, smooth=smooth)
        return verts

    def add_cyl_e(self, r1, r2, height, center_e, axis='Y', segs=20, mat='bronze', smooth=True):
        """Add cylinder in Engine Y-up coords. axis in ('X', 'Y', 'Z') -> Engine axis."""
        cx, cy_e, cz_e = center_e
        if axis == 'Y':
            rot = Euler((0, 0, 0), 'XYZ')
        elif axis == 'X':
            rot = Euler((0, math.pi * 0.5, 0), 'XYZ')
        else:  # Engine Z -> Blender -Y
            rot = Euler((math.pi * 0.5, 0, 0), 'XYZ')
        m = Matrix.Translation((cx, -cz_e, cy_e)) @ rot.to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs,
                                    radius1=r1, radius2=r2, depth=height, matrix=m)
        self._tag(res['verts'], mat, smooth=smooth)
        return res['verts']

    def add_strut_e(self, p0_e, p1_e, radius, segs=12, mat='rebar', collars=True):
        """Add a 3D cylindrical structural rebar/steel rod between two Engine points."""
        a = Vector(e2b(*p0_e))
        b = Vector(e2b(*p1_e))
        dv = b - a
        length = dv.length
        if length < 1e-4:
            return
        mid = (a + b) * 0.5
        q = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        m = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs,
                                    radius1=radius, radius2=radius, depth=length, matrix=m)
        self._tag(res['verts'], mat, smooth=True)
        if mat == 'rebar':
            for v in res['verts']:
                for face in v.link_faces:
                    if len(face.verts) == segs:
                        face.smooth = False
        if collars and length > 0.35:
            # Machined turnbuckle / forged clevis collars near ends
            for t in (0.12, 0.50, 0.88):
                cm = Matrix.Translation(a.lerp(b, t)) @ q.to_matrix().to_4x4()
                cres = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=10,
                                             radius1=radius * 1.42, radius2=radius * 1.42, depth=0.055, matrix=cm)
                self._tag(cres['verts'], 'bronze' if t == 0.50 else 'dark_steel', smooth=False)

    def add_open_cyl_e(self, radius, height, center_e, segs=28, mat='holo_cyan'):
        """Add open vertical hollow cylinder with explicit [0,1] cylindrical UVs for holograms."""
        cx, cy_e, cz_e = center_e
        z0 = cy_e - height * 0.5
        z1 = cy_e + height * 0.5
        ring_lo = []
        ring_hi = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            px = cx + math.cos(ang) * radius
            py = -cz_e + math.sin(ang) * radius
            ring_lo.append(self.bm.verts.new((px, py, z0)))
            ring_hi.append(self.bm.verts.new((px, py, z1)))
        idx = self._slot(mat)
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new([ring_lo[i], ring_lo[j], ring_hi[j], ring_hi[i]])
            f.material_index = idx
            f.smooth = True
            u0 = i / segs
            u1 = (i + 1) / segs
            self.explicit_uv_faces.append((f, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))))

    def add_uv_quad_e(self, p0_e, p1_e, p2_e, p3_e, expected_normal_e, mat='sign_header'):
        """Add explicitly UV-mapped quad in Engine coords with guaranteed outward normal."""
        pts = [Vector(e2b(*p)) for p in (p0_e, p1_e, p2_e, p3_e)]
        v = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(v)
        f.material_index = self._slot(mat)
        f.smooth = False
        f.normal_update()
        exp_b = Vector(e2b(*expected_normal_e)).normalized()
        if f.normal.dot(exp_b) < 0.0:
            f.normal_flip()
        self.explicit_uv_faces.append((f, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))))
        return f

    def add_stadium_plate_e(self, len_z, wid_x, thick_y, center_e, mat='felt', segs=16, flat_uv=False):
        """Add rounded-end stadium prism (gaming table top/base) centered at Engine center_e."""
        cx, cy_e, cz_e = center_e
        r = wid_x * 0.5
        straight_half = max(0.01, (len_z - wid_x) * 0.5)
        pts2d = []
        # Half circle at -Z_eng (+Y_bl)
        for i in range(segs + 1):
            a = math.pi * i / segs
            pts2d.append((cx + math.cos(a) * r, -cz_e + straight_half + math.sin(a) * r))
        # Half circle at +Z_eng (-Y_bl)
        for i in range(segs + 1):
            a = math.pi + math.pi * i / segs
            pts2d.append((cx + math.cos(a) * r, -cz_e - straight_half + math.sin(a) * r))
        z0 = cy_e - thick_y * 0.5
        z1 = cy_e + thick_y * 0.5
        v_lo = [self.bm.verts.new((px, py, z0)) for (px, py) in pts2d]
        v_hi = [self.bm.verts.new((px, py, z1)) for (px, py) in pts2d]
        f_bot = self.bm.faces.new(v_lo[::-1])
        f_top = self.bm.faces.new(v_hi)
        n = len(pts2d)
        side_faces = []
        for i in range(n):
            j = (i + 1) % n
            side_faces.append(self.bm.faces.new([v_lo[i], v_lo[j], v_hi[j], v_hi[i]]))
        idx = self._slot(mat)
        f_bot.material_index = idx
        f_top.material_index = idx
        for sf in side_faces:
            sf.material_index = idx
            sf.smooth = True
        if flat_uv:
            # Store bounding UV mapping for top face (will triangulate cleanly later)
            xs = [p[0] for p in pts2d]
            ys = [p[1] for p in pts2d]
            x0, x1 = min(xs), max(xs)
            y0, y1 = min(ys), max(ys)
            f_top_tag = (x0, x1, y0, y1)
            return f_top, f_top_tag
        return f_top, None

    def add_stadium_bumper_e(self, len_z, wid_x, tube_r, y_e, cx, cz_e, mat='leather', segs=16, ring_segs=10):
        """Swept 3D tubular stadium padded armrest around a gaming table."""
        r = wid_x * 0.5
        straight_half = max(0.01, (len_z - wid_x) * 0.5)
        path = []
        for i in range(segs):
            a = math.pi * i / segs
            path.append(Vector((cx + math.cos(a) * r, -cz_e + straight_half + math.sin(a) * r, y_e)))
        for i in range(segs):
            a = math.pi + math.pi * i / segs
            path.append(Vector((cx + math.cos(a) * r, -cz_e - straight_half + math.sin(a) * r, y_e)))
        n = len(path)
        rings = []
        up = Vector((0, 0, 1))
        for i in range(n):
            prev_p = path[(i - 1) % n]
            next_p = path[(i + 1) % n]
            tang = (next_p - prev_p).normalized()
            out = tang.cross(up).normalized()
            ring = []
            for k in range(ring_segs):
                th = 2.0 * math.pi * k / ring_segs
                pt = path[i] + out * (math.cos(th) * tube_r * 1.15) + up * (math.sin(th) * tube_r * 0.85)
                ring.append(self.bm.verts.new(pt))
            rings.append(ring)
        idx = self._slot(mat)
        for i in range(n):
            ni = (i + 1) % n
            for k in range(ring_segs):
                nk = (k + 1) % ring_segs
                f = self.bm.faces.new([rings[i][k], rings[ni][k], rings[ni][nk], rings[i][nk]])
                f.material_index = idx
                f.smooth = True

    def build(self, uv_scale=1.2, felt_uv_boxes=None):
        explicit_map = {f: uvs for (f, uvs) in self.explicit_uv_faces}
        solid_faces = [f for f in self.bm.faces if f not in explicit_map]
        bmesh.ops.recalc_face_normals(self.bm, faces=solid_faces)
        self.bm.normal_update()

        # Assign explicit UVs BEFORE triangulating ngons (preserve exact quad UVs)
        uv_layer = self.bm.loops.layers.uv.verify()
        felt_set = dict(felt_uv_boxes or [])

        # First tag custom felt planar UV boxes on top ngons before triangulation
        for f, (x0, x1, y0, y1) in felt_set.items():
            if not f.is_valid:
                continue
            dx = max(1e-4, x1 - x0)
            dy = max(1e-4, y1 - y0)
            for loop in f.loops:
                co = loop.vert.co
                loop[uv_layer].uv = ((co.x - x0) / dx, (co.y - y0) / dy)

        for f, uvs in explicit_map.items():
            if f.is_valid and len(f.loops) == len(uvs):
                for loop, uv in zip(f.loops, uvs):
                    loop[uv_layer].uv = uv

        # Triangulate ngons (preserves loop UVs on felt tops!)
        ngons = [f for f in self.bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(self.bm, faces=ngons)

        # Box-project remaining faces that didn't have explicit UVs
        protected_mats = {self.mat_idx[k] for k in ('felt', 'holo_cyan', 'sign_header', 'mesh_glass', 'mesh_glass_side') if k in self.mat_idx}
        for f in self.bm.faces:
            if f in explicit_map:
                continue
            if f.material_index in protected_mats and f.normal.z > 0.85 and self.mat_idx.get('felt') == f.material_index:
                continue
            if f.material_index == self.mat_idx.get('holo_cyan') or f.material_index == self.mat_idx.get('sign_header'):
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
                loop[uv_layer].uv = (co[u_ax] * sgn * uv_scale, co[v_ax] * uv_scale)

        mesh = bpy.data.meshes.new(self.name + '_mesh')
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.validate(clean_customdata=False)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        return obj


# ===========================================================================
# 1. SF_BRIDGE_TRUSS: Column-Free Exposed Steel & Rebar Truss Skybridge
#    Span: X in [-13.98, +13.98], Z in [-22.62, -19.78], Y_deck_top = 3.65 m
#    Under-deck arch clearance: Y = 2.94 m center -> 2.58 m haunches -> wall corbels
# ===========================================================================
def build_bridge_truss():
    b = SapphireBuilder('SF_BRIDGE_TRUSS')
    z_south = -19.86
    z_north = -22.54
    z_mid = -21.20
    y_top_chord = 3.30

    def arch_y(x):
        """Graceful shallow structural steel arch: 2.96 m center, 2.52 m at |x|=13.0."""
        u = min(1.0, abs(x) / 13.4)
        return 2.96 - 0.48 * (u ** 2.15)

    # Full-span longitudinal top I-beam chords + cross soffit ceiling frame
    for zs in (z_south, z_north):
        # Upper & lower I-beam flanges + web directly under ARCH_UPPER_DECK (y = 3.35)
        b.add_box_e((27.94, 0.042, 0.24), (0.0, 3.33, zs), mat='dark_steel', bevel=0.005, segments=1)
        b.add_box_e((27.94, 0.14, 0.055), (0.0, 3.24, zs), mat='steel', bevel=0.004, segments=1)
        b.add_box_e((27.94, 0.042, 0.22), (0.0, 3.16, zs), mat='dark_steel', bevel=0.005, segments=1)

    # 16-bay Warren steel/rebar truss along South & North edges (X from -13.5 to +13.5)
    n_bays = 16
    xs = [-13.50 + i * (27.0 / n_bays) for i in range(n_bays + 1)]
    for zs in (z_south, z_north):
        for i in range(n_bays):
            x0, x1 = xs[i], xs[i + 1]
            xm = 0.5 * (x0 + x1)
            y0, y1, ym = arch_y(x0), arch_y(x1), arch_y(xm)
            # Twin bottom forged steel chord tubes (rebar tension chords!)
            for dz in (-0.055, 0.055):
                b.add_strut_e((x0, y0, zs + dz), (x1, y1, zs + dz), 0.032, segs=6, mat='rebar', collars=False)
            # The near and far spans each have a continuous Warren load path.
            # Gusset-to-gusset V members avoid crossing four rods in one plane.
            b.add_strut_e((x0, y_top_chord, zs), (xm, ym, zs), 0.036, segs=12, mat='rebar', collars=False)
            b.add_strut_e((xm, ym, zs), (x1, y_top_chord, zs), 0.036, segs=12, mat='rebar', collars=False)
            # Vertical stiffener strut + forged steel gusset plates at every panel node
            b.add_strut_e((x0, y0, zs), (x0, y_top_chord, zs), 0.020, segs=6, mat='dark_steel', collars=False)
            # Gusset plate & hex bolt cluster at lower chord node
            b.add_box_e((0.20, 0.14, 0.16), (x0, y0 + 0.04, zs), mat='dark_steel', bevel=0.0, segments=1)
            b.add_cyl_e(0.018, 0.018, 0.19, (x0, y0 + 0.04, zs), axis='Z', segs=6, mat='bronze', smooth=False)
            # Gusset plate at upper chord node
            b.add_box_e((0.22, 0.12, 0.18), (x0, y_top_chord - 0.06, zs), mat='dark_steel', bevel=0.0, segments=1)

        # Final end gusset at x = +13.5
        b.add_strut_e((xs[-1], arch_y(xs[-1]), zs), (xs[-1], y_top_chord, zs), 0.024, segs=6, mat='dark_steel', collars=False)

    # Transverse cross-transom steel I-beams + diagonal underside X-bracing rods between South & North trusses
    for i in range(0, n_bays + 1):
        x = xs[i]
        yb = arch_y(x)
        # Main transverse steel tie-beam under soffit
        b.add_box_e((0.12, 0.16, 2.72), (x, y_top_chord - 0.08, z_mid), mat='steel', bevel=0.0, segments=1)
        # Bottom transverse rebar strut linking South & North lower chords
        b.add_strut_e((x, yb, z_south), (x, yb, z_north), 0.022, segs=6, mat='rebar', collars=False)
        if i < n_bays:
            xn = xs[i + 1]
            ybn = arch_y(xn)
            # Stagger the underside diaphragm ties. Every deck bay is still
            # triangulated while the central sightline reads through the truss.
            z_start, z_end = (z_south, z_north) if i % 2 == 0 else (z_north, z_south)
            b.add_strut_e((x, yb + 0.03, z_start), (xn, ybn + 0.03, z_end),
                          0.032, segs=12, mat='rebar', collars=False)

    # Heavy Wall-Anchored Haunched Cantilever Corbel Brackets at West (x = -13.96) & East (x = +13.96) walls
    # Clearly showing structural load transfer into the perimeter walls without any floor pillars!
    for side in (-1.0, 1.0):
        wx = side * 13.92
        # Vertical heavy bolted steel wall anchor plate
        b.add_box_e((0.14, 1.85, 3.05), (wx, 2.65, z_mid), mat='dark_steel', bevel=0.012, segments=1)
        # Brushed-bronze bolt bosses along wall plate
        for zb in (-22.45, -21.20, -19.95):
            for yb in (1.92, 2.45, 3.15):
                b.add_cyl_e(0.032, 0.032, 0.19, (wx, yb, zb), axis='X', segs=6, mat='bronze', smooth=False)
        # Twin angled forged steel knee-brace struts kicking out from wall anchor (y=1.95) to truss chord (|x|=11.4, y=2.66)
        for zb in (z_south, z_mid, z_north):
            b.add_strut_e((side * 13.86, 1.98, zb), (side * 11.40, arch_y(11.40), zb), 0.052, segs=8, mat='rebar', collars=True)
            b.add_strut_e((side * 13.86, 2.38, zb), (side * 12.15, arch_y(12.15), zb), 0.036, segs=8, mat='steel', collars=True)

    # Architectural satin-obsidian under-bridge coffered soffit ceiling + warm bronze cove glow strips
    b.add_box_e((27.80, 0.04, 2.50), (0.0, 3.33, z_mid), mat='obsidian_marble', bevel=0.005, segments=1)
    for z_led in (-20.42, -21.98):
        b.add_box_e((26.20, 0.035, 0.09), (0.0, 3.29, z_led), mat='bronze', bevel=0.004, segments=1)
        b.add_box_e((26.00, 0.014, 0.070), (0.0, 3.272, z_led), mat='bridge_diffuser')

    return b.build(uv_scale=1.5)


# ===========================================================================
# 2. SF_BRIDGE_BALUSTRADE: Black Sapphire Sculpted Fascia & Illuminated Gold-Mesh Glass Rails
#    Directly modeled after Board 02 (02-sapphire-2f-mezzanine-bridge-ceiling.jpg)
# ===========================================================================
def build_bridge_balustrade():
    b = SapphireBuilder('SF_BRIDGE_BALUSTRADE')
    y_deck = 3.65

    # ---- Sculpted Multi-Stepped Black Sapphire Bridge Fascia (South full 27.9 m, North 16.7 m span) ----
    fascia_specs = [
        (-19.77, 27.94, 0.0, 1.0),   # South fascia facing foyer (+Z_eng)
        (-22.63, 16.76, 0.0, -1.0),  # North fascia facing dance floor (-Z_eng)
    ]
    for z_edge, span_x, cx, nz_out in fascia_specs:
        # Main obsidian-steel fascia apron (y = 3.26..3.68)
        b.add_box_e((span_x, 0.44, 0.14), (cx, 3.47, z_edge), mat='dark_steel', bevel=0.010, segments=2)
        # Upper & lower brushed champagne-bronze stepped Art-Deco cornice moldings
        b.add_box_e((span_x + 0.02, 0.068, 0.19), (cx, 3.66, z_edge + nz_out * 0.02), mat='bronze', bevel=0.008, segments=2)
        b.add_box_e((span_x + 0.02, 0.058, 0.18), (cx, 3.26, z_edge + nz_out * 0.018), mat='bronze', bevel=0.008, segments=2)
        # Center recessed brushed-bronze trim band + subtle warm-gold linear architectural edge wash
        b.add_box_e((span_x - 0.12, 0.032, 0.045), (cx, 3.47, z_edge + nz_out * 0.072), mat='bronze', bevel=0.004, segments=1)
        b.add_box_e((span_x - 0.24, 0.040, 0.018), (cx, 3.31, z_edge + nz_out * 0.078), mat='bridge_diffuser')

    # ---- High-Tech Cyberpunk x Black Sapphire Holographic Barrier Balustrades (y = 3.65..4.78 m) ----
    # South rail: full gallery+bridge edge x in [-13.4, +13.4] at z = -19.83
    # North rail: bridge opening x in [-8.32, +8.32] at z = -22.57 (meets West/East gallery rails cleanly!)
    rail_runs = [
        (-19.83, [-13.4, -10.8, -8.32, -5.55, -2.78, 0.0, 2.78, 5.55, 8.32, 10.8, 13.4], 1.0),
        (-22.57, [-8.32, -5.55, -2.78, 0.0, 2.78, 5.55, 8.32], -1.0),
    ]
    for z_rail, post_xs, nz_out in rail_runs:
        x_lo, x_hi = post_xs[0], post_xs[-1]
        total_w = x_hi - x_lo
        mid_x = 0.5 * (x_lo + x_hi)
        # Armored dark-gunmetal mounting spine + stepped brushed-bronze emitter shoe track
        b.add_box_e((total_w + 0.04, 0.068, 0.162), (mid_x, y_deck + 0.034, z_rail), mat='dark_steel', bevel=0.008, segments=2)
        b.add_box_e((total_w, 0.062, 0.128), (mid_x, y_deck + 0.092, z_rail), mat='bronze', bevel=0.008, segments=2)
        b.add_box_e((total_w - 0.16, 0.026, 0.062), (mid_x, y_deck + 0.122, z_rail), mat='bridge_diffuser')
        # Continuous ergonomic brushed-bronze top cap handrail + dark-gunmetal optical receiver spine
        b.add_box_e((total_w + 0.08, 0.066, 0.146), (mid_x, y_deck + 1.106, z_rail), mat='bronze', bevel=0.015, segments=3, smooth=True)
        b.add_box_e((total_w + 0.02, 0.036, 0.116), (mid_x, y_deck + 1.060, z_rail), mat='dark_steel', bevel=0.006, segments=2)
        b.add_box_e((total_w - 0.12, 0.024, 0.064), (mid_x, y_deck + 1.044, z_rail), mat='bridge_diffuser')

        # Cybernetic Art-Deco champagne-bronze & dark-titanium emitter pylons
        for px in post_xs:
            is_major = abs(abs(px) - 8.32) < 0.05 or abs(px) < 0.05 or abs(abs(px) - 13.4) < 0.05
            pw = 0.19 if is_major else 0.118
            pd = 0.21 if is_major else 0.146
            # Tiered antique-bronze & gunmetal pedestal foot
            b.add_box_e((pw + 0.065, 0.085, pd + 0.065), (px, y_deck + 0.042, z_rail), mat='antique_bronze', bevel=0.010, segments=2)
            b.add_box_e((pw + 0.032, 0.055, pd + 0.032), (px, y_deck + 0.105, z_rail), mat='dark_steel', bevel=0.007, segments=2)
            # Main fluted bronze post core + recessed dark-gunmetal armor side-plates
            b.add_box_e((pw, 1.02, pd), (px, y_deck + 0.57, z_rail), mat='bronze', bevel=0.012, segments=2)
            b.add_box_e((pw + 0.014, 0.84, pd * 0.62), (px, y_deck + 0.58, z_rail), mat='dark_steel', bevel=0.006, segments=2)
            # Vertical glowing crystal/cyan optical core on major pylons, status diodes on minor pylons
            if is_major:
                b.add_box_e((0.052, 0.84, pd + 0.018), (px, y_deck + 0.58, z_rail), mat='crystal_rod', bevel=0.006, segments=2)
                b.add_box_e((0.026, 0.72, pd + 0.026), (px, y_deck + 0.58, z_rail), mat='emitter_cyan', bevel=0.004, segments=1)
            else:
                for dy_led in (0.26, 0.90):
                    b.add_box_e((0.044, 0.036, pd + 0.016), (px, y_deck + dy_led, z_rail), mat='emitter_cyan', bevel=0.004, segments=1)
            # Stepped capital crown on top of post
            b.add_box_e((pw + 0.052, 0.058, pd + 0.052), (px, y_deck + 1.122, z_rail), mat='bronze', bevel=0.010, segments=2)

        # Holographic force-field infill panels + CNC micro-collimator emitter pods between every pair of posts
        for i in range(len(post_xs) - 1):
            xa, xb = post_xs[i] + 0.09, post_xs[i + 1] - 0.09
            pw = xb - xa
            if pw < 0.2:
                continue
            # Side-cheek optical clamp brackets gripping left & right edges of the force-field
            for x_cheek, dir_x in ((xa + 0.012, 1.0), (xb - 0.012, -1.0)):
                b.add_box_e((0.028, 0.90, 0.068), (x_cheek, y_deck + 0.585, z_rail), mat='dark_steel', bevel=0.004, segments=1)
                b.add_box_e((0.014, 0.80, 0.038), (x_cheek + dir_x * 0.010, y_deck + 0.585, z_rail), mat='emitter_cyan')
            # Precision CNC collimator projector pods along bottom emitter rail & top phase-lock rail
            n_pods = max(3, int(round(pw / 0.44)))
            for k in range(n_pods):
                ux = xa + (k + 0.5) * (pw / n_pods)
                b.add_box_e((0.11, 0.032, 0.098), (ux, y_deck + 0.126, z_rail), mat='dark_steel', bevel=0.004, segments=1)
                b.add_box_e((0.068, 0.014, 0.044), (ux, y_deck + 0.141, z_rail), mat='emitter_cyan')
                b.add_box_e((0.095, 0.026, 0.090), (ux, y_deck + 1.042, z_rail), mat='dark_steel', bevel=0.004, segments=1)
            y0, y1 = y_deck + 0.125, y_deck + 1.045
            b.add_uv_quad_e((xa, y0, z_rail), (xb, y0, z_rail),
                            (xb, y1, z_rail), (xa, y1, z_rail), (0, 0, 1), mat='mesh_glass')

    # ---- Unified Longitudinal West & East 2F Side Gallery Fascia + Holographic Barrier Balustrades ----
    gal_post_zs = [-22.57, -25.61, -28.66, -31.70, -34.75, -37.79, -40.84, -43.88]
    z_fas_hi, z_fas_lo = -22.64, -43.94
    span_z = z_fas_hi - z_fas_lo
    mid_z_fas = 0.5 * (z_fas_hi + z_fas_lo)

    for side in (-1.0, 1.0):
        nx_out = -side  # West (-8.32) faces +X (+1.0); East (+8.32) faces -X (-1.0)
        x_edge = side * 8.28
        x_rail = side * 8.32

        # Stepped Black Sapphire longitudinal gallery fascia apron & bronze cornice moldings
        b.add_box_e((0.14, 0.44, span_z), (x_edge, 3.47, mid_z_fas), mat='dark_steel', bevel=0.010, segments=2)
        b.add_box_e((0.19, 0.068, span_z + 0.02), (x_edge + nx_out * 0.02, 3.66, mid_z_fas), mat='bronze', bevel=0.008, segments=2)
        b.add_box_e((0.18, 0.058, span_z + 0.02), (x_edge + nx_out * 0.018, 3.26, mid_z_fas), mat='bronze', bevel=0.008, segments=2)
        b.add_box_e((0.045, 0.032, span_z - 0.12), (x_edge + nx_out * 0.072, 3.47, mid_z_fas), mat='bronze', bevel=0.004, segments=1)
        b.add_box_e((0.020, 0.056, span_z - 0.24), (x_edge + nx_out * 0.078, 3.31, mid_z_fas), mat='bridge_diffuser')

        # Continuous longitudinal armored gunmetal emitter spine + bronze shoe & ergonomic top handrail
        z_shoe_hi = gal_post_zs[0] - 0.105
        z_shoe_lo = gal_post_zs[-1]
        rail_len = z_shoe_hi - z_shoe_lo
        rail_mid_z = 0.5 * (z_shoe_hi + z_shoe_lo)
        b.add_box_e((0.162, 0.068, rail_len + 0.04), (x_rail, y_deck + 0.034, rail_mid_z), mat='dark_steel', bevel=0.008, segments=2)
        b.add_box_e((0.128, 0.062, rail_len), (x_rail, y_deck + 0.092, rail_mid_z), mat='bronze', bevel=0.008, segments=2)
        b.add_box_e((0.062, 0.026, rail_len - 0.14), (x_rail, y_deck + 0.122, rail_mid_z), mat='bridge_diffuser')
        b.add_box_e((0.146, 0.066, rail_len + 0.08), (x_rail, y_deck + 1.106, rail_mid_z), mat='bronze', bevel=0.015, segments=3, smooth=True)
        b.add_box_e((0.116, 0.036, rail_len + 0.02), (x_rail, y_deck + 1.060, rail_mid_z), mat='dark_steel', bevel=0.006, segments=2)
        b.add_box_e((0.064, 0.024, rail_len - 0.12), (x_rail, y_deck + 1.044, rail_mid_z), mat='bridge_diffuser')

        # Cybernetic Art-Deco gallery emitter pylons (skip idx=0 since bridge corner post sits at -22.57)
        for idx, pz in enumerate(gal_post_zs):
            if idx == 0:
                continue
            is_major = idx in (2, 4, 6, 7)
            pd_x = 0.21 if is_major else 0.146
            pw_z = 0.19 if is_major else 0.118
            b.add_box_e((pd_x + 0.065, 0.085, pw_z + 0.065), (x_rail, y_deck + 0.042, pz), mat='antique_bronze', bevel=0.010, segments=2)
            b.add_box_e((pd_x + 0.032, 0.055, pw_z + 0.032), (x_rail, y_deck + 0.105, pz), mat='dark_steel', bevel=0.007, segments=2)
            b.add_box_e((pd_x, 1.02, pw_z), (x_rail, y_deck + 0.57, pz), mat='bronze', bevel=0.012, segments=2)
            b.add_box_e((pd_x * 0.62, 0.84, pw_z + 0.014), (x_rail, y_deck + 0.58, pz), mat='dark_steel', bevel=0.006, segments=2)
            if is_major:
                b.add_box_e((pd_x + 0.018, 0.84, 0.052), (x_rail, y_deck + 0.58, pz), mat='crystal_rod', bevel=0.006, segments=2)
                b.add_box_e((pd_x + 0.026, 0.72, 0.026), (x_rail, y_deck + 0.58, pz), mat='emitter_cyan', bevel=0.004, segments=1)
            else:
                for dy_led in (0.26, 0.90):
                    b.add_box_e((pd_x + 0.016, 0.036, 0.044), (x_rail, y_deck + dy_led, pz), mat='emitter_cyan', bevel=0.004, segments=1)
            b.add_box_e((pd_x + 0.052, 0.058, pw_z + 0.052), (x_rail, y_deck + 1.122, pz), mat='bronze', bevel=0.010, segments=2)

        # Holographic force-field infill panels + CNC micro-collimator emitter pods along West/East gallery
        y0, y1 = y_deck + 0.125, y_deck + 1.045
        for i in range(len(gal_post_zs) - 1):
            za = gal_post_zs[i] - (0.105 if i == 0 else 0.09)
            zb = gal_post_zs[i + 1] + 0.09
            plen = za - zb
            if plen < 0.2:
                continue
            for z_cheek, dir_z in ((za - 0.012, -1.0), (zb + 0.012, 1.0)):
                b.add_box_e((0.068, 0.90, 0.028), (x_rail, y_deck + 0.585, z_cheek), mat='dark_steel', bevel=0.004, segments=1)
                b.add_box_e((0.038, 0.80, 0.014), (x_rail, y_deck + 0.585, z_cheek + dir_z * 0.010), mat='emitter_cyan')
            n_pods = max(4, int(round(plen / 0.46)))
            for k in range(n_pods):
                uz = za - (k + 0.5) * (plen / n_pods)
                b.add_box_e((0.098, 0.032, 0.11), (x_rail, y_deck + 0.126, uz), mat='dark_steel', bevel=0.004, segments=1)
                b.add_box_e((0.044, 0.014, 0.068), (x_rail, y_deck + 0.141, uz), mat='emitter_cyan')
                b.add_box_e((0.090, 0.026, 0.095), (x_rail, y_deck + 1.042, uz), mat='dark_steel', bevel=0.004, segments=1)
            if nx_out > 0:
                b.add_uv_quad_e((x_rail, y0, za), (x_rail, y0, zb),
                                (x_rail, y1, zb), (x_rail, y1, za),
                                (nx_out, 0, 0), mat='mesh_glass_side')
            else:
                b.add_uv_quad_e((x_rail, y0, zb), (x_rail, y0, za),
                                (x_rail, y1, za), (x_rail, y1, zb),
                                (nx_out, 0, 0), mat='mesh_glass_side')

    return b.build(uv_scale=1.2)


# ===========================================================================
# 3. SF_CASINO_PLINTH: Stepped Black-Obsidian Marble & Lit-Bronze Casino Stage
#    Footprint: X in [-13.92, -6.50], Z in [-12.60, -1.00], 2 climbable steps (0.12 m each)
# ===========================================================================
def build_casino_plinth():
    b = SapphireBuilder('SF_CASINO_PLINTH')
    # Step 1 (lower broad tier): X in [-13.92, -6.50], Z in [-12.60, -1.00], Y in [0.00, 0.12]
    s1_w = 13.92 - 6.50
    s1_cx = -0.5 * (13.92 + 6.50)
    s1_d = 12.60 - 1.00
    s1_cz = -0.5 * (12.60 + 1.00)
    b.add_box_e((s1_w, 0.12, s1_d), (s1_cx, 0.06, s1_cz), mat='obsidian_marble', bevel=0.008, segments=2)
    # Recessed warm-gold LED nosing strips along the 3 exposed edges of Step 1
    b.add_box_e((0.022, 0.022, s1_d - 0.04), (-6.495, 0.104, s1_cz), mat='warm_led')
    b.add_box_e((s1_w - 0.04, 0.022, 0.022), (s1_cx, 0.104, -0.995), mat='warm_led')
    b.add_box_e((s1_w - 0.04, 0.022, 0.022), (s1_cx, 0.104, -12.605), mat='warm_led')
    # Brushed-bronze perimeter nosing trim on Step 1
    b.add_box_e((0.055, 0.018, s1_d + 0.02), (-6.515, 0.122, s1_cz), mat='bronze', bevel=0.004, segments=1)
    b.add_box_e((s1_w + 0.02, 0.018, 0.055), (s1_cx, 0.122, -1.015), mat='bronze', bevel=0.004, segments=1)
    b.add_box_e((s1_w + 0.02, 0.018, 0.055), (s1_cx, 0.122, -12.585), mat='bronze', bevel=0.004, segments=1)

    # Step 2 (upper casino lounge deck): X in [-13.92, -6.96], Z in [-12.14, -1.46], Y in [0.12, 0.24]
    s2_w = 13.92 - 6.96
    s2_cx = -0.5 * (13.92 + 6.96)
    s2_d = 12.14 - 1.46
    s2_cz = -0.5 * (12.14 + 1.46)
    b.add_box_e((s2_w, 0.12, s2_d), (s2_cx, 0.18, s2_cz), mat='obsidian_marble', bevel=0.008, segments=2)
    # Recessed warm-gold LED nosing strips on Step 2
    b.add_box_e((0.022, 0.022, s2_d - 0.04), (-6.955, 0.224, s2_cz), mat='warm_led')
    b.add_box_e((s2_w - 0.04, 0.022, 0.022), (s2_cx, 0.224, -1.455), mat='warm_led')
    b.add_box_e((s2_w - 0.04, 0.022, 0.022), (s2_cx, 0.224, -12.145), mat='warm_led')
    # Brushed-bronze border frame around upper deck
    b.add_box_e((0.14, 0.014, s2_d + 0.02), (-7.02, 0.244, s2_cz), mat='bronze', bevel=0.004, segments=1)
    b.add_box_e((s2_w + 0.02, 0.014, 0.14), (s2_cx, 0.244, -1.52), mat='bronze', bevel=0.004, segments=1)
    b.add_box_e((s2_w + 0.02, 0.014, 0.14), (s2_cx, 0.244, -12.08), mat='bronze', bevel=0.004, segments=1)

    # Framed Art-Deco geometric wool carpet inlay across upper casino deck (y = 0.24..0.252)
    b.add_box_e((s2_w - 0.42, 0.012, s2_d - 0.42), (s2_cx - 0.06, 0.246, s2_cz), mat='deco_carpet', bevel=0.003, segments=1)

    return b.build(uv_scale=0.65)


# ===========================================================================
# 5. SF_CASINO_BANQUETTE: Continuous Quilted Deep-Oxblood Wall Banquette Bench
#    Seat height = 0.46 m above plinth (0.70 m world Y), Back height = 1.02 m (1.26 m world Y)
# ===========================================================================
def build_casino_banquette():
    b = SapphireBuilder('SF_CASINO_BANQUETTE')
    y0 = 0.24  # casino plinth top
    z_ctr = -6.80
    length_z = 9.40

    # Recessed brushed-bronze toe-kick + fluted dark-obsidian base plinth
    b.add_box_e((0.68, 0.08, length_z - 0.16), (-13.34, y0 + 0.04, z_ctr), mat='bronze', bevel=0.006, segments=1)
    b.add_box_e((0.78, 0.26, length_z), (-13.30, y0 + 0.21, z_ctr), mat='obsidian_marble', bevel=0.010, segments=2)
    # Thick quilted deep-oxblood leather seat cushions (6 segmented tufted bays)
    n_bays = 6
    bay_z = length_z / n_bays
    for i in range(n_bays):
        zc = (z_ctr - length_z * 0.5) + (i + 0.5) * bay_z
        # Seat cushion (top at y0 + 0.46 = 0.70 m)
        b.add_box_e((0.80, 0.14, bay_z - 0.025), (-13.28, y0 + 0.40, zc), mat='leather', bevel=0.032, segments=3, smooth=True)
        # Tall diamond-quilted backrest (top at y0 + 1.04 = 1.28 m)
        b.add_box_e((0.22, 0.62, bay_z - 0.025), (-13.56, y0 + 0.74, zc), mat='leather', bevel=0.035, segments=3, smooth=True)
        # Brushed-bronze vertical divider ribs between banquette bays
        if i > 0:
            z_div = (z_ctr - length_z * 0.5) + i * bay_z
            b.add_box_e((0.82, 0.88, 0.028), (-13.28, y0 + 0.62, z_div), mat='bronze', bevel=0.005, segments=1)
    # Brushed-bronze top capping rail & end bolsters
    b.add_box_e((0.26, 0.055, length_z + 0.08), (-13.56, y0 + 1.07, z_ctr), mat='bronze', bevel=0.010, segments=2)
    for sz in (-1.0, 1.0):
        b.add_box_e((0.84, 0.72, 0.14), (-13.28, y0 + 0.40, z_ctr + sz * (length_z * 0.5 + 0.05)),
                    mat='obsidian_marble', bevel=0.014, segments=2)
        b.add_box_e((0.86, 0.04, 0.16), (-13.28, y0 + 0.78, z_ctr + sz * (length_z * 0.5 + 0.05)),
                    mat='bronze', bevel=0.008, segments=2)

    return b.build(uv_scale=1.6)


# ===========================================================================
# 6. SF_CASINO_TABLES: 3 High-Poly Black Sapphire Gaming Tables + 12 Tufted Chairs +
#    3D Translucent Sapphire-Cyan Holographic Data Pillars & Chip Stacks
# ===========================================================================
def add_tufted_casino_chair(b, cx, cz, y0, yaw_rad):
    """High-poly Art-Deco quilted leather casino lounge chair (seat 0.46 m, back 0.82 m)."""
    cos_y, sin_y = math.cos(yaw_rad), math.sin(yaw_rad)

    def loc(lx, ly, lz):
        # Rotate local (lx, lz) around Y by yaw_rad
        wx = cx + lx * cos_y + lz * sin_y
        wz = cz - lx * sin_y + lz * cos_y
        return (wx, y0 + ly, wz)

    # 4 tapered brushed-bronze tubular legs
    for (lx, lz) in ((-0.20, -0.20), (0.20, -0.20), (-0.20, 0.20), (0.20, 0.20)):
        b.add_strut_e(loc(lx * 1.12, 0.0, lz * 1.12), loc(lx * 0.92, 0.40, lz * 0.92), 0.016, segs=6, mat='bronze', collars=False)
    # Cross stretcher ring under seat
    b.add_box_e((0.40, 0.032, 0.40), loc(0.0, 0.37, 0.0), rot_e=(0, yaw_rad, 0), mat='antique_bronze', bevel=0.0, segments=1)
    # Plump circular/squircle quilted leather seat cushion (top at +0.46 m)
    b.add_box_e((0.50, 0.095, 0.48), loc(0.0, 0.415, 0.0), rot_e=(0, yaw_rad, 0), mat='leather', bevel=0.032, segments=1, smooth=True)
    # Curved wraparound barrel backrest (3 angled tufted segments facing +local Z toward table)
    b.add_box_e((0.44, 0.38, 0.095), loc(0.0, 0.63, -0.21), rot_e=(0, yaw_rad, 0), mat='leather', bevel=0.030, segments=1, smooth=True)
    for sx in (-1.0, 1.0):
        b.add_box_e((0.095, 0.34, 0.28), loc(sx * 0.23, 0.61, -0.07), rot_e=(0, yaw_rad + sx * 0.25, 0),
                    mat='leather', bevel=0.028, segments=1, smooth=True)
    # Brushed-bronze exterior spine clasp on back of chair
    b.add_box_e((0.42, 0.035, 0.045), loc(0.0, 0.78, -0.26), rot_e=(0, yaw_rad, 0), mat='bronze', bevel=0.0, segments=1)


def build_casino_tables():
    b = SapphireBuilder('SF_CASINO_TABLES')
    felt_uv_boxes = []
    y0 = 0.24  # top of stepped casino plinth

    # 3 Spacious Luxury Black Sapphire Gaming Tables (Z = -3.40, -6.80, -10.20; X = -9.60)
    # Table dimensions: length_Z = 2.38 m, width_X = 1.24 m, height = 0.78 m (top Y = 1.02 m)
    table_specs = [
        (-9.55, -3.35, 'roulette', 0),
        (-9.25, -6.80, 'baccarat', 1),
        (-9.55, -10.25, 'roulette', 2),
    ]

    for (tx, tz, kind, t_idx) in table_specs:
        t_len = 2.36
        t_wid = 1.22
        # 1. Stepped bronze-trimmed obsidian stadium base plinth (y0 .. y0 + 0.14)
        b.add_stadium_plate_e(t_len - 0.38, t_wid - 0.34, 0.10, (tx, y0 + 0.05, tz), mat='obsidian_marble', segs=10)
        b.add_stadium_plate_e(t_len - 0.32, t_wid - 0.28, 0.028, (tx, y0 + 0.016, tz), mat='bronze', segs=10)
        # Recessed tubular brushed-bronze guest footrail around base
        b.add_stadium_bumper_e(t_len - 0.14, t_wid - 0.10, 0.017, y0 + 0.16, tx, tz, mat='bronze', segs=10, ring_segs=6)

        # 2. Fluted dark-obsidian & brushed-bronze double architectural pedestals (y0 + 0.10 .. y0 + 0.68)
        b.add_stadium_plate_e(t_len - 0.54, t_wid - 0.48, 0.56, (tx, y0 + 0.38, tz), mat='obsidian_marble', segs=10)
        # Vertical bronze fluted ribs wrapping the pedestal body
        for k in range(12):
            ang = 2.0 * math.pi * k / 12
            rx = (t_wid - 0.44) * 0.5 * math.cos(ang)
            rz = (t_len - 0.50) * 0.5 * math.sin(ang)
            b.add_cyl_e(0.014, 0.014, 0.54, (tx + rx, y0 + 0.38, tz + rz), axis='Y', segs=6, mat='bronze')
        # Upper bronze table apron collar & recessed warm under-table LED lip
        b.add_stadium_plate_e(t_len - 0.12, t_wid - 0.12, 0.095, (tx, y0 + 0.69, tz), mat='antique_bronze', segs=10)
        b.add_stadium_plate_e(t_len - 0.24, t_wid - 0.24, 0.018, (tx, y0 + 0.642, tz), mat='warm_led', segs=10)

        # 3. Recessed Emerald-Sapphire Gaming Felt Surface (flat explicit UV top!)
        f_top, uv_box = b.add_stadium_plate_e(t_len - 0.14, t_wid - 0.14, 0.04, (tx, y0 + 0.745, tz),
                                              mat='felt', segs=10, flat_uv=True)
        felt_uv_boxes.append((f_top, uv_box))

        # 4. Sculpted Deep-Oxblood Quilted Leather Padded Bumper Armrest (top at y0 + 0.81 = 1.05 m)
        b.add_stadium_bumper_e(t_len - 0.06, t_wid - 0.06, 0.068, y0 + 0.765, tx, tz, mat='leather', segs=12, ring_segs=6)
        # Brushed-bronze recessed drink coaster rings embedded along outer armrest rail
        for (dx_c, dz_c) in ((0.56, -0.58), (0.56, 0.0), (0.56, 0.58), (-0.56, -0.45), (-0.56, 0.45)):
            b.add_cyl_e(0.042, 0.042, 0.016, (tx + dx_c, y0 + 0.818, tz + dz_c), axis='Y', segs=8, mat='bronze')

        # 5. Authentic 3D Table Centerpiece Props (Spun-Bronze Roulette Wheel OR Baccarat Chip Bank)
        if kind == 'baccarat':
            # High-roller Baccarat / Cyber-Poker brushed-bronze dealer chip rack & card shoe
            b.add_box_e((0.28, 0.045, 0.52), (tx - 0.24, y0 + 0.785, tz), mat='bronze', bevel=0.008, segments=1)
            for k in range(6):
                b.add_cyl_e(0.020, 0.020, 0.055, (tx - 0.24, y0 + 0.82, tz - 0.18 + k * 0.072), axis='Y', segs=8,
                            mat='holo_gold' if k % 2 == 0 else 'bronze')
            # Angled smoked-obsidian card dealing shoe
            b.add_box_e((0.12, 0.095, 0.24), (tx - 0.16, y0 + 0.81, tz - 0.52), rot_e=(0, 0.35, 0),
                        mat='dark_steel', bevel=0.008, segments=1)

        # Roulette settling hardware has its own feed and receiver. Retain the original baccarat installation.
        if kind == 'baccarat':
            pillar_specs = [
                (tx + 0.06, tz + 0.28, 0.135, 0.92),
                (tx - 0.08, tz - 0.18, 0.105, 0.68),
            ]
            for (hx, hz, hr, hh) in pillar_specs:
                # Machined bronze optical projector lens ring embedded in table surface
                b.add_cyl_e(hr + 0.025, hr + 0.025, 0.022, (hx, y0 + 0.775, hz), axis='Y', segs=24, mat='bronze')
                b.add_cyl_e(hr - 0.01, hr - 0.01, 0.014, (hx, y0 + 0.785, hz), axis='Y', segs=24, mat='holo_cyan')
                b.add_open_cyl_e(hr, hh, (hx, y0 + 0.84 + hh * 0.5, hz), segs=24, mat='holo_cyan')
                b.add_open_cyl_e(hr * 0.55, hh * 0.72, (hx, y0 + 0.84 + hh * 0.42, hz), segs=18, mat='holo_cyan')
            for (cx_s, cz_s, ch) in ((tx + 0.26, tz - 0.08, 0.22), (tx + 0.24, tz + 0.04, 0.14), (tx - 0.22, tz + 0.42, 0.18)):
                b.add_cyl_e(0.032, 0.032, ch, (cx_s, y0 + 0.77 + ch * 0.5, cz_s), axis='Y', segs=14, mat='holo_gold')

        # 7. Four Curved Quilted Leather Casino Lounge Chairs around the open East/South/North sides of each table
        chair_spots = [
            (tx + 1.02, tz - 0.52, -math.pi * 0.52),
            (tx + 1.02, tz + 0.52, -math.pi * 0.48),
            (tx + 0.18, tz + 1.48, math.pi),
            (tx + 0.18, tz - 1.48, 0.0),
        ]
        for (ch_x, ch_z, ch_yaw) in chair_spots:
            # Keep chairs comfortably inside plinth bounds (z in [-11.8, -1.8], x in [-12.2, -7.4])
            if -11.75 <= ch_z <= -1.85 and -12.1 <= ch_x <= -7.45:
                add_tufted_casino_chair(b, ch_x, ch_z, y0, ch_yaw)

    import runpy
    return runpy.run_path(str(ROOT / 'roulette_hardware.py'))['refit'](
        b.build(uv_scale=1.2, felt_uv_boxes=felt_uv_boxes))


# ===========================================================================
# 7. SF_CASINO_CHANDELIERS: 2 Soaring Tiered Black Sapphire Crystal-Rod Chandeliers
#    Directly inspired by Boards 01, 02, 05 & 06!
# ===========================================================================
def build_casino_chandelier(b, cx, cz, y_ceil=8.25, y_bot=5.05):
    """Build a 4-tier Art-Deco brushed-bronze & fluted crystal-rod luxury chandelier."""
    # Sculpted bronze ceiling medallion + central suspension stem
    b.add_cyl_e(0.88, 0.96, 0.14, (cx, y_ceil - 0.07, cz), axis='Y', segs=16, mat='antique_bronze')
    b.add_cyl_e(0.54, 0.54, 0.18, (cx, y_ceil - 0.14, cz), axis='Y', segs=14, mat='bronze')
    stem_h = y_ceil - y_bot - 0.65
    b.add_cyl_e(0.045, 0.045, stem_h, (cx, y_bot + 0.65 + stem_h * 0.5, cz), axis='Y', segs=8, mat='bronze')

    # 4 descending concentric chandelier drum tiers (hexagonal cut-crystal light rods!)
    tiers = [
        (1.08, 0.62, y_bot + 1.62, 22),
        (0.82, 0.58, y_bot + 1.12, 18),
        (0.56, 0.54, y_bot + 0.64, 14),
        (0.32, 0.46, y_bot + 0.24, 10),
    ]
    for (rad, rod_h, yc, n_rods) in tiers:
        # Upper & lower brushed-bronze circular suspension hoops (12-segment octagon-plus)
        n_hoop = 12
        for dy in (rod_h * 0.42, -rod_h * 0.42):
            for i in range(n_hoop):
                a0 = 2.0 * math.pi * i / n_hoop
                a1 = 2.0 * math.pi * (i + 1) / n_hoop
                p0 = (cx + math.cos(a0) * rad, yc + dy, cz + math.sin(a0) * rad)
                p1 = (cx + math.cos(a1) * rad, yc + dy, cz + math.sin(a1) * rad)
                b.add_strut_e(p0, p1, 0.022, segs=6, mat='bronze', collars=False)
        # Ring of glowing vertical hexagonal cut-crystal diffuser rods
        for i in range(n_rods):
            ang = 2.0 * math.pi * i / n_rods
            rx = cx + math.cos(ang) * (rad + 0.015)
            rz = cz + math.sin(ang) * (rad + 0.015)
            b.add_cyl_e(0.025, 0.025, rod_h, (rx, yc, rz), axis='Y', segs=6, mat='crystal_rod')
        # 4 radial bronze spokes tying tier ring to central stem
        for k in range(4):
            ang = k * math.pi * 0.5 + 0.4
            b.add_strut_e((cx, yc + rod_h * 0.42, cz),
                          (cx + math.cos(ang) * rad, yc + rod_h * 0.42, cz + math.sin(ang) * rad),
                          0.016, segs=6, mat='antique_bronze', collars=False)
    # Central lower warm finial cone
    b.add_cyl_e(0.14, 0.02, 0.22, (cx, y_bot - 0.05, cz), axis='Y', segs=10, mat='bronze')


def build_all_chandeliers():
    b = SapphireBuilder('SF_CASINO_CHANDELIERS')
    # Symmetric 2x2 Foyer Grand Chandeliers:
    # - 2 over West Gambling Area (`x = -9.45`, centered on `-6.80 ± 2.35`)
    # - 2 over East Bar Area (`x = +9.45`, centered on `-8.80 ± 2.35`), removing the middle `(0, -9.50)` fixture!
    build_casino_chandelier(b, -9.45, -4.45, y_ceil=8.25, y_bot=4.95)
    build_casino_chandelier(b, -9.45, -9.15, y_ceil=8.25, y_bot=4.95)
    build_casino_chandelier(b, 9.45, -6.45, y_ceil=8.25, y_bot=4.95)
    build_casino_chandelier(b, 9.45, -11.15, y_ceil=8.25, y_bot=4.95)
    return b.build(uv_scale=1.5)


# ===========================================================================
# 8. SF_ENTRANCE_PORTAL: Monumental Black Sapphire Obsidian & Bronze Portal
#    Strictly clears openable glass doors: X in [-1.12, +1.12], Y in [0.00, 2.70]!
# ===========================================================================
def build_entrance_portal():
    b = SapphireBuilder('SF_ENTRANCE_PORTAL')

    # Heavy stepped obsidian-marble & fluted bronze flanking portal piers (|x| in [1.13..3.15], z in [-0.34..+0.02])
    for s in (-1.0, 1.0):
        # Inner stepped brushed-bronze door jamb casing (strictly outside x = ±1.12!)
        b.add_box_e((0.20, 2.86, 0.34), (s * 1.23, 1.43, -0.15), mat='portal_graphite', bevel=0.012, segments=2)
        b.add_box_e((0.016,2.72,0.02),(s*1.158,1.36,-.328),mat='bronze',bevel=.003,segments=2)
        # Recessed vertical warm-gold architectural cove slot inside jamb reveal
        b.add_box_e((0.026, 2.66, 0.022), (s * 1.35, 1.38, -0.29), mat='warm_led')
        # Main monumental dark obsidian-marble portal pier (x = 1.36..2.58, y = 0..4.25)
        b.add_box_e((1.22, 4.25, 0.32), (s * 1.97, 2.125, -0.16), mat='mineral', bevel=0.016, segments=2)
        # Folded smoke-black metal flange and single narrow return on the pier.
        b.add_box_e((0.095, 3.15, 0.045), (s * 1.97, 1.88, -0.32), mat='portal_graphite', bevel=0.008, segments=2)
        b.add_box_e((0.016, 3.15, 0.055),(s * 2.025,1.88,-.325),mat='dark_steel',bevel=.005,segments=2)
        # Outer stepped bronze flank pilaster & vertical bronze flutes (x = 2.58..3.08)
        b.add_box_e((0.46, 4.05, 0.24), (s * 2.82, 2.025, -0.13), mat='dark_steel', bevel=0.012, segments=2)
        for k in range(3):
            fx = s * (2.66 + k * 0.13)
            b.add_box_e((0.042, 3.72, 0.055), (fx, 1.95, -0.255), mat='portal_graphite', bevel=0.005, segments=1)
        # Fluted Art-Deco Crystal-Glass Entrance Sconce Lantern on outer pier (Y = 1.65..2.85)
        b.add_box_e((0.26, 1.18, 0.14), (s * 2.82, 2.24, -0.29), mat='antique_bronze', bevel=0.010, segments=2)
        for dx_c in (-0.072, -0.024, 0.024, 0.072):
            b.add_cyl_e(0.015, 0.015, 0.94, (s * 2.82 + dx_c, 2.24, -0.35), axis='Y', segs=10, mat='crystal_rod')
        for yc in (1.72, 2.24, 2.76):
            b.add_box_e((0.30, 0.062, 0.18), (s * 2.82, yc, -0.32), mat='bronze', bevel=0.006, segments=2)

    # Monumental Portal Header Entablature & Transom Frieze (Y = 2.72..4.35, X in [-3.12, +3.12])
    b.add_box_e((6.24, 1.56, 0.34), (0.0, 3.50, -0.17), mat='mineral', bevel=0.018, segments=2)
    # Stepped Art-Deco bronze lintel directly above door opening (Y = 2.72..2.88)
    b.add_box_e((2.74, 0.16, 0.40), (0.0, 2.80, -0.17), mat='portal_graphite', bevel=0.012, segments=2)
    b.add_box_e((2.332,.016,.02),(0,2.728,-.378),mat='bronze',bevel=.003,segments=2)
    b.add_box_e((2.36, 0.024, 0.032), (0.0, 2.715, -0.28), mat='warm_led')
    # Stepped bronze crown cornice at Y = 4.24..4.42
    b.add_box_e((6.48, 0.16, 0.44), (0.0, 4.32, -0.21), mat='portal_graphite', bevel=0.014, segments=2)
    b.add_box_e((4.40, 0.18, 0.38), (0.0, 4.46, -0.19), mat='dark_steel', bevel=0.012, segments=2)
    b.add_box_e((4.52, 0.06, 0.42), (0.0, 4.56, -0.20), mat='portal_graphite', bevel=0.008, segments=2)

    # Backlit 'AFTERIMAGE' Art-Deco Plaque centered in transom frieze (facing -Z_eng into main hall!)
    b.add_box_e((3.24, 0.86, 0.09), (0.0, 3.54, -0.36), mat='bronze', bevel=0.012, segments=2)
    # Explicit UV quad facing -Z_eng (normal = (0, 0, -1))
    # Looking from inside hall toward South (+Z_eng): Left is +X, Right is -X!
    # Wait: viewer at z=-6 looking +Z: forward=(0,0,+1), up=(0,1,0) -> right = forward x up = (0,0,1)x(0,1,0) = (-1,0,0) = -X!
    # So Left on screen is +X, Right on screen is -X!
    # Therefore UV (0,0)=bottom-left=(+1.52, 3.16), (1,0)=bottom-right=(-1.52, 3.16)!
    b.add_uv_quad_e((1.52, 3.16, -0.408), (-1.52, 3.16, -0.408),
                    (-1.52, 3.92, -0.408), (1.52, 3.92, -0.408),
                    (0, 0, -1), mat='sign_header')

    # Flush Architectural Embedded Dust-Grille Threshold Mat (X in [-1.72, +1.72], Z in [-1.62, -0.14])
    b.add_box_e((3.48, 0.010, 1.50), (0.0, 0.007, -0.88), mat='bronze', bevel=0.004, segments=1)
    b.add_box_e((3.34, 0.011, 1.36), (0.0, 0.008, -0.88), mat='void_cavity', bevel=0.002, segments=1)
    # 18 linear brushed dark-steel scraper bars flush at y = 0.013 m
    for k in range(18):
        gz = -1.50 + k * (1.24 / 17.0)
        b.add_box_e((3.26, 0.006, 0.030), (0.0, 0.012, gz), mat='dark_steel', bevel=0.002, segments=1)

    return b.build(uv_scale=0.65)


# ===========================================================================
# 9. SF_SOUTH_FOYER_WALL: Full South Wall Architectural Black Sapphire Renewal
#    Covers flat red brick dado & pasted vents across X in [-13.92, -3.08] & [+3.08, +13.92]
# ===========================================================================
# Build All 9 High-Poly Black Sapphire Architectural Modules, Save & Export
# ===========================================================================
objs = [
    build_bridge_truss(),
    build_bridge_balustrade(),
    build_casino_plinth(),
    build_casino_banquette(),
    build_casino_tables(),
    build_all_chandeliers(),
    build_entrance_portal(),
]

import runpy
wall_module = runpy.run_path(str(ROOT / "sapphire_wall_bays.py"))
objs.extend(wall_module["build_walls"](SapphireBuilder))
bpy.context.preferences.filepaths.save_version = 0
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
total_tris = 0
for o in objs:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    tris = len(bm.faces)
    total_tris += tris
    bm.free()
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    ex = [p.x for p in bb]
    ey = [p.z for p in bb]
    ez = [-p.y for p in bb]
    stats[o.name] = {
        'tris': tris,
        'materials': len(o.data.materials),
        'engineBoundsM': {
            'x': [round(min(ex), 3), round(max(ex), 3)],
            'y': [round(min(ey), 3), round(max(ey), 3)],
            'z': [round(min(ez), 3), round(max(ez), 3)],
        },
    }

(ROOT / 'sapphire-foyer-stats.json').write_text(json.dumps({'totalTris': total_tris, 'objects': stats}, indent=2))
print('SAPPHIRE_FOYER_OK', json.dumps({'totalTris': total_tris, 'count': len(objs), 'glbBytes': OUT_GLB.stat().st_size}))
