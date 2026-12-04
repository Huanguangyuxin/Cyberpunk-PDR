"""Generate high-DPI physical-scale artwork for the Black Sapphire VIP Punto Banco (Cyber-Baccarat) table.
Matches the #1b2026 dark slate-charcoal anti-glare glass, #928673 champagne gold keylines,
#ae273c crimson, and #19795e/#16697a sapphire-jade palette of `roulette_print.py`.
"""
import math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parent / 'textures'
ROOT.mkdir(parents=True, exist_ok=True)

BG_DARK = '#191e25'
PANEL_DARK = '#212831'
PANEL_DEEP = '#141920'
GOLD_KEY = '#b8a483'
GOLD_BRIGHT = '#dfc79a'
GOLD_DIM = '#6d6352'
CYAN_INK = '#38b6d6'
CYAN_FILL = '#133946'
CRIMSON_INK = '#d14358'
CRIMSON_FILL = '#3c1923'
JADE_FILL = '#163d35'
JADE_INK = '#45c49e'
WHITE_INK = '#f5f1e6'


@lru_cache
def font_bold(px: int):
    for name in (
        '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf',
        '/System/Library/Fonts/HelveticaNeue.ttc',
        'DejaVuSans-Bold.ttf',
    ):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default()


@lru_cache
def font_mono(px: int):
    for name in (
        '/System/Library/Fonts/Supplemental/Andale Mono.ttf',
        '/System/Library/Fonts/Menlo.ttc',
        '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf',
    ):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_rotated_text(base_img: Image.Image, center_xy, text: str, px: int, color: str, angle_deg: float, mono=False):
    fnt = font_mono(px) if mono else font_bold(px)
    pad_w = max(120, int(len(text) * px * 0.95) + 40)
    pad_h = max(80, int(px * 2.0) + 24)
    layer = Image.new('RGBA', (pad_w, pad_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((pad_w // 2, pad_h // 2), text, anchor='mm', font=fnt, fill=color)
    rot = layer.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    cx, cy = center_xy
    base_img.paste(rot, (int(round(cx - rot.width / 2)), int(round(cy - rot.height / 2))), rot)


def make_table_layout():
    """Physical table inner surface: width U = 1.08 m (X: -0.54..+0.54), length V = 2.22 m (Z: -1.11..+1.11).
    U < 0 is West (Dealer side), U > 0 is East (Hall-facing VIP Player side).
    """
    w, h = 1024, 2048
    # Subtle micro-woven anti-glare slate glass grain
    rng = np.random.default_rng(207705)
    base_rgb = np.array([25, 30, 37], dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    weave = (np.sin(xx * 0.85) * np.cos(yy * 0.85)) * 1.4 + rng.normal(0.0, 0.9, (h, w))
    arr = np.clip(base_rgb[None, None, :] + weave[:, :, None], 0, 255).astype(np.uint8)
    img = Image.fromarray(arr).convert('RGBA')
    pen = ImageDraw.Draw(img)

    def xy(u: float, v: float):
        return (round((u / 1.08 + 0.5) * w), round((v / 2.22 + 0.5) * h))

    # 1. Outer stadium double keyline matching Roulette tables (`inset 10mm & 22mm`)
    for inset, col, width_px in ((0.012, GOLD_KEY, 4), (0.024, '#3d4852', 2), (0.034, GOLD_DIM, 2)):
        x0, y0 = xy(-0.54 + inset, -1.11 + inset)
        x1, y1 = xy(0.54 - inset, 1.11 - inset)
        rad = max(20, int(round((0.54 - inset) / 1.08 * w)))
        pen.rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=col, width=width_px)

    # 2. Central Punto vs. Banco Optical Dealing Arena (`u in [-0.135, +0.115], v in [-0.47, +0.47]`)
    ax0, ay0 = xy(-0.135, -0.475)
    ax1, ay1 = xy(0.115, 0.475)
    pen.rounded_rectangle([ax0, ay0, ax1, ay1], radius=34, fill=PANEL_DEEP, outline=GOLD_KEY, width=3)
    pen.rounded_rectangle([ax0 + 8, ay0 + 8, ax1 - 8, ay1 - 8], radius=28, outline='#2d3b46', width=2)

    # Note: Hall viewer stands at East (+U, right of image) looking West (-U, left of image),
    # so +90 deg CCW rotation puts text right-side-up for the hall viewer & East-side players!
    # North Bay: PUNTO (PLAYER) Card Optical Zone (`v in [-0.44, -0.09]`)
    px0, py0 = xy(-0.112, -0.445)
    px1, py1 = xy(0.092, -0.095)
    pen.rounded_rectangle([px0, py0, px1, py1], radius=18, fill='#102631', outline=CYAN_INK, width=2)
    draw_rotated_text(img, xy(-0.088, -0.270), 'PUNTO / PLAYER', 21, CYAN_INK, 90)
    for vc in (-0.345, -0.195):
        cx0, cy0 = xy(-0.052, vc - 0.058)
        cx1, cy1 = xy(0.068, vc + 0.058)
        pen.rounded_rectangle([cx0, cy0, cx1, cy1], radius=8, outline='#2a7c96', width=2)

    # South Bay: BANCO (BANKER) Card Optical Zone (`v in [+0.095, +0.445]`)
    bx0, by0 = xy(-0.112, 0.095)
    bx1, by1 = xy(0.092, 0.445)
    pen.rounded_rectangle([bx0, by0, bx1, by1], radius=18, fill='#2b141c', outline=CRIMSON_INK, width=2)
    draw_rotated_text(img, xy(-0.088, 0.270), 'BANCO / BANKER', 21, CRIMSON_INK, 90)
    for vc in (0.195, 0.345):
        cx0, cy0 = xy(-0.052, vc - 0.058)
        cx1, cy1 = xy(0.068, vc + 0.058)
        pen.rounded_rectangle([cx0, cy0, cx1, cy1], radius=8, outline='#8f3242', width=2)

    # Center Crown / Tie Optical Medallion (`v = 0`)
    mcx, mcy = xy(-0.010, 0.0)
    for r_px, col, wp in ((66, GOLD_KEY, 3), (52, CYAN_INK, 2), (36, GOLD_DIM, 2)):
        pen.ellipse([mcx - r_px, mcy - r_px, mcx + r_px, mcy + r_px], fill='#151d24' if r_px == 66 else None, outline=col, width=wp)
    draw_rotated_text(img, (mcx, mcy), 'TIE 8:1', 16, GOLD_BRIGHT, 90)

    # 3. Dealer Hardware Silkscreen Frame (`u in [-0.43, -0.19], v in [-0.76, +0.76]`)
    sx0, sy0 = xy(-0.42, -0.24)
    sx1, sy1 = xy(-0.20, 0.24)
    pen.rounded_rectangle([sx0, sy0, sx1, sy1], radius=12, fill='#12161c', outline=GOLD_DIM, width=2)
    draw_rotated_text(img, xy(-0.165, 0.0), 'BLACK SAPPHIRE  |  HIGH LIMIT', 17, GOLD_KEY, 90, mono=True)

    # Commission / Pair Side Bonus Strip (`u in [+0.145, +0.215], v in [-0.45, +0.45]`)
    for label, v0, v1, fill_c, out_c, txt_c in (
        ('P PAIR  11:1', -0.455, -0.165, CYAN_FILL, CYAN_INK, WHITE_INK),
        ('EGALITE  8:1', -0.145, 0.145, JADE_FILL, JADE_INK, GOLD_BRIGHT),
        ('B PAIR  11:1', 0.165, 0.455, CRIMSON_FILL, CRIMSON_INK, WHITE_INK),
    ):
        rx0, ry0 = xy(0.142, v0)
        rx1, ry1 = xy(0.216, v1)
        pen.rounded_rectangle([rx0, ry0, rx1, ry1], radius=10, fill=fill_c, outline=out_c, width=2)
        draw_rotated_text(img, xy(0.179, (v0 + v1) * 0.5), label, 18, txt_c, 90)

    # 4. Four VIP Player Betting Stations (generous spacing, zero overlap, right-side-up for each seat!)
    def draw_east_station(vc: float, seat_no: str):
        tiers = [
            (0.248, 0.322, CRIMSON_FILL, CRIMSON_INK, 'BANCO', WHITE_INK),
            (0.334, 0.412, CYAN_FILL, CYAN_INK, 'PUNTO', WHITE_INK),
        ]
        for u0, u1, fc, oc, title, tc in tiers:
            bx0, by0 = xy(u0, vc - 0.255)
            bx1, by1 = xy(u1, vc + 0.255)
            pen.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=fc, outline=oc, width=3)
            pen.rounded_rectangle([bx0 + 6, by0 + 6, bx1 - 6, by1 - 6], radius=10, outline=GOLD_DIM, width=1)
            draw_rotated_text(img, xy((u0 + u1) * 0.5, vc), title, 25, tc, 90)
        scx, scy = xy(0.456, vc)
        pen.ellipse([scx - 23, scy - 23, scx + 23, scy + 23], fill=PANEL_DARK, outline=GOLD_KEY, width=2)
        draw_rotated_text(img, (scx, scy), seat_no, 22, GOLD_BRIGHT, 90)

    draw_east_station(-0.37, '1')
    draw_east_station(0.37, '2')

    def draw_end_station(vc: float, sign_v: float, seat_no: str, rot_deg: float):
        b_v0 = vc - sign_v * 0.115
        b_v1 = vc - sign_v * 0.032
        p_v0 = vc + sign_v * 0.032
        p_v1 = vc + sign_v * 0.115
        for va, vb, fc, oc, title in (
            (min(b_v0, b_v1), max(b_v0, b_v1), CRIMSON_FILL, CRIMSON_INK, 'BANCO'),
            (min(p_v0, p_v1), max(p_v0, p_v1), CYAN_FILL, CYAN_INK, 'PUNTO'),
        ):
            bx0, by0 = xy(-0.16, va)
            bx1, by1 = xy(0.20, vb)
            pen.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=fc, outline=oc, width=3)
            draw_rotated_text(img, xy(0.02, (va + vb) * 0.5), title, 22, WHITE_INK, rot_deg)
        scx, scy = xy(0.02, vc + sign_v * 0.175)
        pen.ellipse([scx - 21, scy - 21, scx + 21, scy + 21], fill=PANEL_DARK, outline=GOLD_KEY, width=2)
        draw_rotated_text(img, (scx, scy), seat_no, 20, GOLD_BRIGHT, rot_deg)

    # Top of image is North (-Z); player at North chair looks South (+Z, down image) -> 180 deg!
    # Bottom of image is South (+Z); player at South chair looks North (-Z, up image) -> 0 deg!
    draw_end_station(-0.80, -1.0, '3', 180)
    draw_end_station(0.80, 1.0, '5', 0)

    out_path = ROOT / 'BC_PuntoBanco_Table_Print.png'
    img.convert('RGB').save(out_path, optimize=True)
    print('Saved', out_path)


def make_rail_scoreboard():
    """High-contrast OLED Baccarat Bead-Plate & Live Natural-9 Scoreboard for the East apron register."""
    w, h = 1024, 224
    img = Image.new('RGB', (w, h), '#091016')
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle([6, 6, w - 7, h - 7], radius=18, fill='#0d161f', outline='#8d7c62', width=3)
    pen.rounded_rectangle([14, 14, w - 15, h - 15], radius=13, outline='#234252', width=2)

    # Left: Live Hand Totals
    pen.rounded_rectangle([28, 28, 228, h - 28], radius=10, fill='#102936', outline=CYAN_INK, width=2)
    pen.text((78, 62), 'PUNTO', anchor='mm', font=font_bold(24), fill=CYAN_INK)
    pen.text((176, 112), '9', anchor='mm', font=font_bold(92), fill='#aaf3ff')
    pen.text((78, 152), 'NATURAL', anchor='mm', font=font_mono(18), fill=GOLD_BRIGHT)

    pen.rounded_rectangle([244, 28, 444, h - 28], radius=10, fill='#2b131b', outline=CRIMSON_INK, width=2)
    pen.text((298, 62), 'BANCO', anchor='mm', font=font_bold(24), fill=CRIMSON_INK)
    pen.text((394, 112), '7', anchor='mm', font=font_bold(92), fill='#ff9aa8')
    pen.text((298, 152), 'STAND', anchor='mm', font=font_mono(18), fill='#b89e98')

    # Center-Right: Baccarat Big Road / Bead Plate Matrix (12 cols x 5 rows)
    gx0, gy0 = 468, 30
    cell = 32
    outcomes = [
        'P','P','B','B','B','T','P','B','P','P','B','P',
        'P','B','B','P','B','P','P','B','B','P','P','P',
        'B','P','T','P','B','P','B','P','P','B','P','B',
        'P','P','B','P','T','B','P','B','P','P','T','P',
        'B','P','P','B','P','P','B','T','P','B','P','P',
    ]
    for c in range(12):
        for r in range(5):
            x = gx0 + c * cell
            y = gy0 + r * cell
            pen.rectangle([x, y, x + cell - 3, y + cell - 3], fill='#0b131b', outline='#1b2c38', width=1)
            k = outcomes[(c * 5 + r) % len(outcomes)]
            col = CYAN_INK if k == 'P' else CRIMSON_INK if k == 'B' else JADE_INK
            cx, cy = x + (cell - 3) // 2, y + (cell - 3) // 2
            pen.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], outline=col, width=3)
            pen.text((cx, cy), k, anchor='mm', font=font_bold(13), fill=WHITE_INK)

    # Far Right: Table Limit & Shoe Telemetry
    pen.text((936, 54), 'VIP TABLE 02', anchor='mm', font=font_mono(19), fill=GOLD_BRIGHT)
    pen.text((936, 96), 'MIN   500', anchor='mm', font=font_mono(18), fill=WHITE_INK)
    pen.text((936, 126), 'MAX 50000', anchor='mm', font=font_mono(18), fill=CYAN_INK)
    pen.text((936, 168), 'SHOE 8D · OK', anchor='mm', font=font_mono(16), fill=JADE_INK)

    out_path = ROOT / 'BC_Rail_Scoreboard.png'
    img.save(out_path, optimize=True)
    print('Saved', out_path)


if __name__ == '__main__':
    make_table_layout()
    make_rail_scoreboard()
