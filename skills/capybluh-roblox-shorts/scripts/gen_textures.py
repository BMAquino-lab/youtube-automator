#!/usr/bin/env python3
"""Generate ultra-crisp 2K/4K procedural textures calibrated to @capybluh's living room & props (v2)."""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import TEX_DIR, FONT_TITLE as FONT_BLACK
os.makedirs(TEX_DIR, exist_ok=True)


def value_noise_2d(h, w, grid_h, grid_w, seed=0):
    rng = np.random.default_rng(seed)
    grid = rng.random((grid_h + 1, grid_w + 1), dtype=np.float32)
    grid[-1, :] = grid[0, :]
    grid[:, -1] = grid[:, 0]

    ys = np.linspace(0, grid_h, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0, grid_w, w, endpoint=False, dtype=np.float32)
    y0 = np.floor(ys).astype(np.int32)
    x0 = np.floor(xs).astype(np.int32)
    fy = ys - y0
    fx = xs - x0
    sy = fy * fy * (3 - 2 * fy)
    sx = fx * fx * (3 - 2 * fx)

    g00 = grid[y0[:, None], x0[None, :]]
    g01 = grid[y0[:, None], (x0 + 1)[None, :]]
    g10 = grid[(y0 + 1)[:, None], x0[None, :]]
    g11 = grid[(y0 + 1)[:, None], (x0 + 1)[None, :]]

    top = g00 * (1 - sx[None, :]) + g01 * sx[None, :]
    bot = g10 * (1 - sx[None, :]) + g11 * sx[None, :]
    return top * (1 - sy[:, None]) + bot * sy[:, None]


def fbm_2d(h, w, octaves, seed=42):
    out = np.zeros((h, w), dtype=np.float32)
    total = 0.0
    for idx, (gh, gw, amp) in enumerate(octaves):
        out += amp * value_noise_2d(h, w, gh, gw, seed=seed + idx * 17)
        total += amp
    return out / max(total, 1e-6)


def gen_wall_plaster():
    """Bright painterly mottled light-grey Venetian plaster wall matching Capybluh's room."""
    h, w = 1024, 1024
    # Broader, softer painterly clouds + brighter value (+10% lift)
    n_broad = fbm_2d(h, w, ((2, 2, 0.45), (5, 5, 0.32), (11, 11, 0.15), (28, 28, 0.08)), seed=101)
    n_fine = fbm_2d(h, w, ((44, 44, 0.6), (110, 110, 0.4)), seed=202)
    base = 0.76 + (n_broad - 0.5) * 0.22 + (n_fine - 0.5) * 0.045
    r = np.clip(base * 255 + 1, 0, 255).astype(np.uint8)
    g = np.clip(base * 255 + 0, 0, 255).astype(np.uint8)
    b = np.clip(base * 255 + 3, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=-1)).save(os.path.join(TEX_DIR, "wall_plaster.png"))

    bump = np.clip((n_broad * 0.6 + n_fine * 0.4) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(bump).save(os.path.join(TEX_DIR, "wall_plaster_bump.png"))
    print("Generated wall_plaster.png")


def gen_wood_table():
    """Ultra-crisp 2K honey-walnut oak plank wood with organic cathedral grain swirls & rich oak depth!"""
    h, w = 2048, 2048
    n_warp = fbm_2d(h, w, ((4, 3, 0.62), (9, 6, 0.38)), seed=311)
    n_swirl = fbm_2d(h, w, ((6, 4, 0.55), (16, 10, 0.45)), seed=316)
    n_fibers1 = fbm_2d(h, w, ((260, 16, 0.55), (540, 34, 0.45)), seed=313)
    n_fibers2 = value_noise_2d(h, w, 900, 64, seed=314)
    n_pores = value_noise_2d(h, w, 1024, 160, seed=315)

    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]

    # Organic flowing oak cathedral grain arches (breaks up overly parallel stripe repetition!)
    cathedral = np.sin(x * math.pi * 2.0 + n_swirl * 3.2) * 0.65
    ring_coord = y * 28.0 + n_warp * 2.4 + cathedral
    rings = 0.5 + 0.5 * np.sin(ring_coord * 2.0 * math.pi)
    rings = np.power(rings, 0.58)

    pores = np.where(n_pores < 0.24, 0.36, 1.0).astype(np.float32)

    n_planks = 6.0
    p_idx = np.floor(y * n_planks).astype(np.int32)
    p_tints = np.array([0.94, 1.05, 0.91, 1.06, 0.96, 1.02], dtype=np.float32)[np.clip(p_idx, 0, 5)]
    seam_d = np.abs((y * n_planks) - np.round(y * n_planks))
    seam_mask = np.clip(seam_d / 0.007, 0.20, 1.0)

    grain = (0.34 * rings + 0.40 * n_fibers1 + 0.26 * n_fibers2)
    grain = np.clip((grain - 0.5) * 1.72 + 0.5, 0.0, 1.0)
    grain = grain * pores * p_tints * seam_mask

    r = np.clip((0.23 + grain * 0.62) * 255, 0, 255).astype(np.uint8)
    g = np.clip((0.12 + grain * 0.44) * 255, 0, 255).astype(np.uint8)
    b = np.clip((0.04 + grain * 0.24) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=-1)).save(os.path.join(TEX_DIR, "wood_table.png"))

    bump = np.clip((0.45 * grain + 0.35 * n_fibers2 + 0.20 * pores) * seam_mask * 255, 0, 255).astype(np.uint8)
    Image.fromarray(bump).save(os.path.join(TEX_DIR, "wood_table_bump.png"))

    rough = np.clip((0.80 - grain * 0.32) * 255, 45, 240).astype(np.uint8)
    Image.fromarray(rough).save(os.path.join(TEX_DIR, "wood_table_rough.png"))
    print("Generated crisp 2K organic cathedral wood_table.png")


def gen_sofa_fabric():
    h, w = 1024, 1024
    n_broad = fbm_2d(h, w, ((6, 6, 0.5), (16, 16, 0.3), (40, 40, 0.2)), seed=401)
    y = np.arange(h)[:, None]
    x = np.arange(w)[None, :]
    weave = 0.5 + 0.25 * np.sin(x * 1.4) + 0.25 * np.sin(y * 1.4)
    val = 0.51 + (n_broad - 0.5) * 0.10 + (weave - 0.5) * 0.045
    r = np.clip((val * 1.02) * 255, 0, 255).astype(np.uint8)
    g = np.clip((val * 0.97) * 255, 0, 255).astype(np.uint8)
    b = np.clip((val * 0.94) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=-1)).save(os.path.join(TEX_DIR, "sofa_fabric.png"))
    bump = np.clip((weave * 0.7 + n_broad * 0.3) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(bump).save(os.path.join(TEX_DIR, "sofa_fabric_bump.png"))
    print("Generated sofa_fabric.png")


def gen_pillow_chevron():
    """Bold horizontal Capybluh chevron throw pillow with chunky dark black bands matching NL4Hrvis-_8_oar2.jpg."""
    h, w = 1024, 1024
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]

    zig_freq = 4.2
    t = (x * zig_freq) % 1.0
    tri = 2.0 * np.abs(t - 0.5)
    zig = tri * 0.068

    phase = ((y + zig) * 7.5) % 1.0

    img = np.zeros((h, w, 3), dtype=np.float32)
    c_black = np.array([12, 14, 10], dtype=np.float32)
    c_dark_green = np.array([26, 62, 14], dtype=np.float32)
    c_lime = np.array([116, 212, 26], dtype=np.float32)
    c_white = np.array([242, 246, 234], dtype=np.float32)

    # Chunkier black bands matching Panel 1 reference!
    img[phase < 0.36] = c_black
    img[(phase >= 0.36) & (phase < 0.49)] = c_lime
    img[(phase >= 0.49) & (phase < 0.66)] = c_white
    img[(phase >= 0.66) & (phase < 0.84)] = c_black
    img[(phase >= 0.84) & (phase < 0.92)] = c_dark_green
    img[phase >= 0.92] = c_lime

    fabric = fbm_2d(h, w, ((32, 32, 0.5), (128, 128, 0.5)), seed=501)
    img = np.clip(img * (0.90 + 0.20 * fabric[:, :, None]), 0, 255).astype(np.uint8)
    Image.fromarray(img).filter(ImageFilter.GaussianBlur(radius=0.6)).save(os.path.join(TEX_DIR, "pillow_chevron.png"))
    print("Generated bold horizontal pillow_chevron.png")


def gen_pillow_lime_solid():
    """Soft solid lime-sage throw cushion peeking behind top-left of chevron pillow (NL4Hrvis-_8_oar2.jpg)."""
    h, w = 512, 512
    fabric = fbm_2d(h, w, ((12, 12, 0.5), (48, 48, 0.5)), seed=601)
    r = np.clip((0.52 + (fabric - 0.5) * 0.08) * 255, 0, 255).astype(np.uint8)
    g = np.clip((0.76 + (fabric - 0.5) * 0.08) * 255, 0, 255).astype(np.uint8)
    b = np.clip((0.36 + (fabric - 0.5) * 0.06) * 255, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=-1)).save(os.path.join(TEX_DIR, "pillow_lime.png"))
    print("Generated pillow_lime.png")


def gen_oreo_pack():
    """Authentic deep royal-navy Oreo sleeve with detailed embossed front cookie + milk splash + dense back print!"""
    w, h = 2048, 1024
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    grad = 0.5 + 0.5 * np.sin(y * math.pi)

    # Rich deep royal-navy Oreo blue (#0D3286 -> #1546AA)
    r = np.clip((10 + 14 * grad) * np.ones_like(x), 0, 255).astype(np.uint8)
    g = np.clip((38 + 30 * grad) * np.ones_like(x), 0, 255).astype(np.uint8)
    b = np.clip((114 + 50 * grad) * np.ones_like(x), 0, 255).astype(np.uint8)
    im = Image.fromarray(np.stack([r, g, b], axis=-1))
    draw = ImageDraw.Draw(im)

    for cx in range(0, 64, 6):
        col = (22, 60, 146) if (cx // 6) % 2 == 0 else (8, 28, 86)
        draw.rectangle([cx, 0, cx + 6, h], fill=col)
        draw.rectangle([w - cx - 6, 0, w - cx, h], fill=col)

    font_logo = ImageFont.truetype(FONT_BLACK, 178)
    font_sub = ImageFont.truetype(FONT_BLACK, 38)
    font_med = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    font_micro = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)

    # === FRONT HALF (y = 0..512): Dynamic milk splash + HIGH-DETAIL embossed Oreo cookie! ===
    ccx, ccy = 1475, 258
    # Soft blue glow halo
    draw.ellipse([ccx - 360, ccy - 195, ccx + 360, ccy + 195], fill=(24, 82, 186))
    draw.ellipse([ccx - 285, ccy - 155, ccx + 285, ccy + 155], fill=(50, 120, 218))

    # Dynamic multi-arc glossy white milk splash swooshes + flying milk droplets!
    splash_pts = [
        (ccx - 260, ccy + 70), (ccx - 190, ccy + 152), (ccx + 15, ccy + 162),
        (ccx + 245, ccy + 112), (ccx + 305, ccy - 45), (ccx + 210, ccy + 30),
        (ccx + 40, ccy + 95), (ccx - 145, ccy + 58),
    ]
    draw.polygon(splash_pts, fill=(246, 250, 255))
    # Flying glossy milk droplets
    for (dx, dy, drx, dry) in [(275, -88, 26, 15), (328, -22, 20, 12), (-248, 24, 24, 14), (170, -130, 18, 10), (-150, -118, 22, 12)]:
        draw.ellipse([ccx + dx - drx, ccy + dy - dry, ccx + dx + drx, ccy + dy + dry], fill=(248, 252, 255))

    # Detailed embossed front sandwich Oreo cookie (scaled ~1.85x in X for perfect 3D circularity on sleeve!)
    crx, cry = 205, 114
    # Cream layer peeking cleanly on lower-left edge of tilted sandwich cookie
    draw.ellipse([ccx - crx - 14, ccy - cry + 12, ccx + crx - 14, ccy + cry + 12], fill=(246, 244, 236))
    # Dark chocolate rear wafer rim
    draw.ellipse([ccx - crx - 22, ccy - cry + 20, ccx + crx - 22, ccy + cry + 20], fill=(26, 17, 13))
    # Front embossed Oreo wafer face with ridges, clover ring, and center OREO emblem!
    draw.ellipse([ccx - crx, ccy - cry, ccx + crx, ccy + cry], fill=(32, 22, 17), outline=(74, 54, 44), width=5)
    for a in range(0, 360, 10):
        rad = math.radians(a)
        draw.line([
            (ccx + math.cos(rad) * crx * 0.84, ccy + math.sin(rad) * cry * 0.84),
            (ccx + math.cos(rad) * crx * 0.97, ccy + math.sin(rad) * cry * 0.97),
        ], fill=(68, 50, 42), width=3)
    draw.ellipse([ccx - crx * 0.80, ccy - cry * 0.80, ccx + crx * 0.80, ccy + cry * 0.80], outline=(82, 62, 52), width=4)
    for i in range(10):
        rad = math.radians(i * 36)
        px = ccx + math.cos(rad) * crx * 0.62
        py = ccy + math.sin(rad) * cry * 0.62
        draw.ellipse([px - 14, py - 8, px + 14, py + 8], outline=(78, 58, 48), width=3)
    draw.ellipse([ccx - 86, ccy - 36, ccx + 86, ccy + 36], outline=(92, 70, 58), width=4)
    draw.text((ccx - 58, ccy - 18), "OREO", font=font_med, fill=(96, 74, 62))

    # Bold OREO front title
    draw.text((210, 128), "OREO", font=font_logo, fill=(255, 255, 255), stroke_width=18, stroke_fill=(8, 26, 80))
    draw.text((228, 342), "ORIGINAL", font=font_sub, fill=(182, 216, 252), stroke_width=6, stroke_fill=(8, 26, 80))
    draw.polygon([(105, 16), (365, 16), (318, 80), (105, 80)], fill=(192, 22, 32))
    draw.text((130, 34), "ORIGINAL CREME", font=font_sm, fill=(255, 255, 255))

    # === BACK HALF (y = 512..1024): Deep royal navy + muted TWIST LICK DUNK + compact barcode + dense print! ===
    draw.rectangle([66, 510, w - 66, 526], fill=(8, 26, 76))
    draw.rectangle([66, 748, w - 66, 766], fill=(9, 30, 86))

    # Muted authentic slate-teal TWIST LICK DUNK badge (NO neon cyan glare!)
    draw.rounded_rectangle([140, 560, 650, 644], radius=10, fill=(68, 128, 152), outline=(185, 208, 226), width=3)
    draw.text((174, 586), "TWIST  LICK  DUNK", font=font_med, fill=(10, 30, 76))
    draw.rectangle([572, 576, 622, 630], fill=(224, 232, 240), outline=(14, 38, 86), width=3)

    # Dense fine-print legal/ingredients blocks filling left/center back cleanly like Panel 1!
    col1 = [
        "CHOCOLATEY SANDWICH BISCUITS WITH VANILLA FLAVOURED CREME (29%)",
        "INGREDIENTS: REFINED WHEAT FLOUR (MAIDA), SUGAR, PALMOLEIN OIL,",
        "INVERT SUGAR SYRUP, COCOA SOLIDS (4.2%), LEAVENING AGENTS (500(ii),",
        "503(ii)), IODISED SALT, EMULSIFIER (322), ARTIFICIAL FLAVOURING",
        "SUBSTANCES (VANILLA). CONTAINS WHEAT & SOY. MAY CONTAIN MILK.",
        "STORE IN A COOL, HYGIENIC AND DRY PLACE AWAY FROM DIRECT SUNLIGHT.",
        "CONSUMER CARE: 1800-22-7080  |  SUGGESTIONS@MDLZINDIA.COM",
    ]
    for i, ln in enumerate(col1):
        draw.text((140, 668 + i * 23), ln, font=font_micro, fill=(184, 206, 236))

    col2 = [
        "BEST BEFORE 9 MONTHS FROM MANUFACTURE  |  SERVINGS PER PACK: 4",
        "NET WEIGHT: 120 g (12 SANDWICH COOKIES)  |  PACKED IN PROTECTIVE ATM.",
        "MANUFACTURED BY: MONDELEZ SNACKS DIVISION, INDUSTRIAL ESTATE",
        "BATCH NO. B26049A  |  LOT 04-2026  |  FSSAI LIC. NO. 10014022002711",
        "PLEASE DISPOSE OF WRAPPER RESPONSIBLY  |  RECYCLE WHERE AVAILABLE",
    ]
    for i, ln in enumerate(col2):
        draw.text((140, 845 + i * 22), ln, font=font_micro, fill=(172, 196, 228))

    # Compact realistic nutrition table
    draw.rectangle([1060, 554, 1500, 950], fill=(12, 40, 108), outline=(176, 202, 234), width=3)
    draw.text((1080, 566), "NUTRITIONAL INFORMATION", font=font_sm, fill=(230, 240, 252))
    draw.line([(1070, 594), (1490, 594)], fill=(176, 202, 234), width=2)
    for idx, (k, v) in enumerate([
        ("Energy", "482 kcal"), ("Protein", "5.1 g"), ("Carbohydrate", "71.4 g"),
        ("Total Sugars", "37.8 g"), ("Total Fat", "19.6 g"), ("Saturated Fat", "9.4 g"),
        ("Trans Fat", "0.0 g"), ("Sodium", "385 mg"),
    ]):
        yy = 604 + idx * 41
        draw.text((1082, yy), k, font=font_micro, fill=(202, 222, 246))
        draw.text((1395, yy), v, font=font_micro, fill=(235, 244, 255))
        draw.line([(1072, yy + 27), (1488, yy + 27)], fill=(72, 112, 178), width=1)

    # Compact realistic barcode (~18% smaller than v6 so it doesn't overpower back print!)
    draw.rectangle([1590, 628, 1860, 822], fill=(230, 235, 242))
    rng = np.random.default_rng(123)
    bx = 1612
    while bx < 1838:
        bw = int(rng.choice([3, 4, 6, 9]))
        draw.rectangle([bx, 644, min(bx + bw, 1838), 792], fill=(14, 18, 24))
        bx += bw + int(rng.choice([3, 4, 6]))
    draw.text((1634, 798), "7 622201 142506", font=font_micro, fill=(14, 18, 24))

    im.save(os.path.join(TEX_DIR, "oreo_pack.png"))

    # Stronger longitudinal crumpled-foil normal/bump creases + roughness map!
    crinkle_long = fbm_2d(h, w, ((6, 24, 0.45), (14, 52, 0.35), (36, 96, 0.20)), seed=709)
    crinkle_fine = fbm_2d(h, w, ((28, 28, 0.5), (72, 72, 0.5)), seed=710)
    crinkle = np.clip(0.70 * crinkle_long + 0.30 * crinkle_fine, 0.0, 1.0)
    Image.fromarray(np.clip(crinkle * 255, 0, 255).astype(np.uint8)).save(os.path.join(TEX_DIR, "oreo_pack_bump.png"))
    print("Generated upgraded oreo_pack.png & crumpled foil bump")


def gen_oreo_wafer_bump():
    """High-contrast embossed porous dark-cocoa Oreo biscuit bump & albedo."""
    sz = 1024
    im = Image.new("L", (sz, sz), 68)
    draw = ImageDraw.Draw(im)
    cx, cy = sz // 2, sz // 2

    # Crisp outer notched biscuit ridges
    for a in range(0, 360, 4):
        rad = math.radians(a)
        x1 = cx + math.cos(rad) * 425
        y1 = cy + math.sin(rad) * 425
        x2 = cx + math.cos(rad) * 492
        y2 = cy + math.sin(rad) * 492
        draw.line([(x1, y1), (x2, y2)], fill=245, width=12)

    draw.ellipse([cx - 415, cy - 415, cx + 415, cy + 415], outline=250, width=18)
    draw.ellipse([cx - 372, cy - 372, cx + 372, cy + 372], outline=210, width=10)

    for i in range(12):
        rad = math.radians(i * 30)
        px = cx + math.cos(rad) * 302
        py = cy + math.sin(rad) * 302
        draw.ellipse([px - 36, py - 36, px + 36, py + 36], outline=248, width=12)
        draw.ellipse([px - 12, py - 12, px + 12, py + 12], fill=252)

    draw.ellipse([cx - 195, cy - 118, cx + 195, cy + 118], outline=252, width=18)
    draw.line([(cx, cy - 118), (cx, cy - 215)], fill=248, width=16)
    draw.line([(cx - 50, cy - 178), (cx + 50, cy - 178)], fill=248, width=14)
    font = ImageFont.truetype(FONT_BLACK, 84)
    draw.text((cx - 135, cy - 48), "OREO", font=font, fill=252)

    arr = np.array(im, dtype=np.float32)
    crumb = fbm_2d(sz, sz, ((64, 64, 0.5), (180, 180, 0.5)), seed=808)
    pores = value_noise_2d(sz, sz, 256, 256, seed=809)
    arr = np.clip(arr * 0.72 + crumb * 78.0 - (pores < 0.18) * 38.0, 0, 255).astype(np.uint8)
    Image.fromarray(arr).filter(ImageFilter.GaussianBlur(radius=0.8)).save(os.path.join(TEX_DIR, "oreo_wafer_bump.png"))

    # Deep rich cocoa-black biscuit albedo with crisp embossed highlight variation (#1A120F -> #3D2B24)
    col = np.zeros((sz, sz, 3), dtype=np.uint8)
    c_val = 0.055 + (arr / 255.0) * 0.145
    col[:, :, 0] = np.clip(c_val * 1.24 * 255, 0, 255)
    col[:, :, 1] = np.clip(c_val * 0.88 * 255, 0, 255)
    col[:, :, 2] = np.clip(c_val * 0.72 * 255, 0, 255)
    Image.fromarray(col).save(os.path.join(TEX_DIR, "oreo_wafer_col.png"))
    print("Generated crisp embossed oreo_wafer_bump.png & oreo_wafer_col.png")


if __name__ == "__main__":
    gen_wall_plaster()
    gen_wood_table()
    gen_sofa_fabric()
    gen_pillow_chevron()
    gen_pillow_lime_solid()
    gen_oreo_pack()
    gen_oreo_wafer_bump()
    print("ALL V2 TEXTURES GENERATED.")
