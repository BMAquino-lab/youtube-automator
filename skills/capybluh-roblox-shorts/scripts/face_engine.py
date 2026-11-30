#!/usr/bin/env python3
"""Capybluh-style 2D Vector Cartoon Facial Expression Engine (v2 - Full QA Overhaul).

Upgrades from QA Audit #1:
- 1.65x bolder, larger, hand-drawn comic ink lines filling the Roblox head boldly & slightly higher
- ZERO duplicate presets (14 genuinely distinct, hyper-expressive Capybluh meme faces!)
- Overhauled shocked_huge: massive stretched asymmetric bug-eyes + huge wide triangular dropped-jaw gasp!
- Overhauled pour_tiny_o: closer, higher classic pill eyes + cute hollow curious/cat mouth (no mole dot!)
- Overhauled crazy_disbelief: thick 2x bold ink ring + heavy diagonal angry slash brows cutting across BOTH eyes!
- Overhauled smug_rizz: real sleek raised smug brow + half-lidded side-eye + confident lopsided grin (no worm bug!)
- Overhauled skeptical_brow: bold high arch + low angry brow + sharp side-eye pupils looking straight at cookie!
- Overhauled chew_happy / chew_meh: 1.6x bigger expressive )m( puffy cheeks matching 7F6wam1G8r4_oar2.jpg!
- Overhauled scream_panic: massive panicked eyes + wide-open stretched jagged-teeth screaming mouth!
"""
import math
import os
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw

INK = (10, 10, 14, 255)
WHITE = (254, 254, 252, 255)
TONGUE = (212, 54, 68, 255)
MOUTH_DARK = (24, 10, 14, 255)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def eval_cubic(p0, p1, p2, p3, steps=36):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def eval_quad(p0, p1, p2, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**2 * p0[0] + 2 * mt * t * p1[0] + t**2 * p2[0]
        y = mt**2 * p0[1] + 2 * mt * t * p1[1] + t**2 * p2[1]
        pts.append((x, y))
    return pts


def draw_ink_stroke(draw: ImageDraw.ImageDraw, pts: List[Tuple[float, float]], width: float,
                    color=INK, taper_ends: float = 0.50):
    """Draw bold organic hand-drawn comic ink stroke with smooth round tapered tips."""
    n = len(pts)
    if n < 2:
        return
    for i in range(n - 1):
        t = i / max(1, n - 2)
        edge = min(t, 1.0 - t) * 4.2
        scale = taper_ends + (1.0 - taper_ends) * min(1.0, edge)
        r = max(1.5, (width * scale) * 0.5)
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        sub = max(1, int(dist / max(1.5, r * 0.40)))
        for s in range(sub + 1):
            f = s / sub
            cx = x0 + (x1 - x0) * f
            cy = y0 + (y1 - y0) * f
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def draw_filled_outlined_ellipse(draw: ImageDraw.ImageDraw, cx: float, cy: float,
                                 rx: float, ry: float, fill, outline=INK, stroke=28.0):
    if rx < 1 or ry < 1:
        return
    draw.ellipse([cx - rx - stroke * 0.5, cy - ry - stroke * 0.5,
                  cx + rx + stroke * 0.5, cy + ry + stroke * 0.5], fill=outline)
    irx = max(1.0, rx - stroke * 0.5)
    iry = max(1.0, ry - stroke * 0.5)
    draw.ellipse([cx - irx, cy - iry, cx + irx, cy + iry], fill=fill)


@dataclass
class FaceState:
    # Eye styles: 'roblox_oval', 'happy_arc', 'happy_tight', 'caret_arc', 'white_wide',
    #             'white_bug', 'white_squint', 'closed_curve', 'sly_half', 'side_eye_oval'
    eye_l_style: str = "roblox_oval"
    eye_r_style: str = "roblox_oval"
    eye_l_scale: float = 1.0
    eye_r_scale: float = 1.0
    eye_l_open: float = 1.0
    eye_r_open: float = 1.0
    eye_spacing: float = 1.0
    look_x: float = 0.0
    look_y: float = 0.0
    pupil_l_scale: float = 1.0
    pupil_r_scale: float = 1.0
    brow_l_vis: float = 0.0
    brow_r_vis: float = 0.0
    brow_l_y: float = 0.0
    brow_r_y: float = 0.0
    brow_l_angle: float = 0.0
    brow_r_angle: float = 0.0
    brow_l_arch: float = 0.0
    brow_r_arch: float = 0.0
    # Mouth styles: 'smile_small', 'smile_cat', 'open_happy', 'cheeky_grin', 'jaw_drop',
    #               'chew', 'frown_flat', 'smug_smirk', 'scream_open', 'hollow_o'
    mouth_style: str = "smile_small"
    mouth_open: float = 0.5
    mouth_width: float = 1.0
    mouth_y: float = 0.0
    chew_phase: float = 0.0
    offset_x: float = 0.0
    offset_y: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    jitter_amp: float = 0.0
    frame_seed: int = 0


# 14 Distinct, Hyper-Expressive Signature Capybluh Presets (ZERO duplicates!)
PRESETS: Dict[str, FaceState] = {
    "neutral_roblox": FaceState(
        eye_l_style="roblox_oval", eye_r_style="roblox_oval",
        eye_spacing=0.88,
        mouth_style="smile_small", mouth_width=0.95, mouth_y=-0.05,
    ),
    "curious_cat": FaceState(
        eye_l_style="roblox_oval", eye_r_style="roblox_oval",
        eye_l_scale=1.06, eye_r_scale=1.06,
        eye_spacing=0.86,
        mouth_style="smile_cat", mouth_width=1.08, mouth_y=-0.04,
    ),
    "excited_open": FaceState(
        # Joyful thick curved squint ovals + BIG laughing D-mouth with red tongue (sb0_0 row1 col1-2!)
        eye_l_style="happy_arc", eye_r_style="happy_arc",
        eye_l_scale=1.14, eye_r_scale=1.14,
        eye_spacing=0.90,
        mouth_style="open_happy", mouth_open=1.0, mouth_width=1.18, mouth_y=-0.02,
    ),
    "happy_squint": FaceState(
        # Distinct cheeky tight laughing > < squint + wide toothy/cheeky grin!
        eye_l_style="happy_tight", eye_r_style="happy_tight",
        eye_l_scale=1.08, eye_r_scale=1.08,
        eye_spacing=0.92,
        mouth_style="cheeky_grin", mouth_open=0.82, mouth_width=1.15, mouth_y=0.0,
    ),
    "shocked_huge": FaceState(
        # MASSIVE tall stretched-oval asymmetric bug-eyes + HUGE wide dropped-jaw gasp! (sb0_0 row1 col3!)
        eye_l_style="white_bug", eye_r_style="white_bug",
        eye_l_scale=1.34, eye_r_scale=1.20,
        eye_spacing=0.82,
        pupil_l_scale=0.45, pupil_r_scale=0.45,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=-0.42, brow_r_y=-0.50,
        brow_l_angle=-0.30, brow_r_angle=-0.32,
        brow_l_arch=0.35, brow_r_arch=0.40,
        mouth_style="jaw_drop", mouth_open=1.0, mouth_width=1.28, mouth_y=0.16,
    ),
    "bliss_eat": FaceState(
        # Huge bold ^ ^ blissful eyes + big excited open bite mouth (sb0_0 row2 col1!)
        eye_l_style="caret_arc", eye_r_style="caret_arc",
        eye_l_scale=1.28, eye_r_scale=1.28,
        eye_spacing=0.88,
        mouth_style="open_happy", mouth_open=0.95, mouth_width=1.08, mouth_y=0.02,
    ),
    "chew_happy": FaceState(
        # Huge ^ ^ eyes + BIG bold )m( puffy-cheek chewing mouth (sb0_0 row2 col2!)
        eye_l_style="caret_arc", eye_r_style="caret_arc",
        eye_l_scale=1.22, eye_r_scale=1.22,
        eye_spacing=0.90,
        mouth_style="chew", mouth_width=1.34, mouth_y=0.08,
    ),
    "pour_tiny_o": FaceState(
        # Exact NL4Hrvis-_8_oar2.jpg: closer higher tall pill eyes + cute hollow curious mouth!
        eye_l_style="roblox_oval", eye_r_style="roblox_oval",
        eye_l_scale=1.08, eye_r_scale=1.08,
        eye_spacing=0.80,
        mouth_style="hollow_o", mouth_open=0.72, mouth_width=0.92, mouth_y=0.02,
    ),
    "skeptical_brow": FaceState(
        # Exact sb0_0 bottom-right / sb0_1 top-left: sharp side-eye looking at cookie + high arched brow!
        eye_l_style="side_eye_oval", eye_r_style="side_eye_oval",
        eye_l_scale=1.05, eye_r_scale=1.12,
        eye_spacing=0.88,
        look_x=0.68, look_y=0.05,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=0.35, brow_r_y=-0.38,
        brow_l_angle=0.58, brow_r_angle=-0.20,
        brow_l_arch=0.05, brow_r_arch=0.92,
        mouth_style="frown_flat", mouth_width=1.02, mouth_y=0.06,
    ),
    "chew_meh": FaceState(
        # Exact 7F6wam1G8r4_oar2.jpg / sb0_1 top-mid: angled furrowed brows over squeezed curves + big )m( chew!
        eye_l_style="closed_curve", eye_r_style="closed_curve",
        eye_l_scale=1.14, eye_r_scale=1.14,
        eye_spacing=0.92,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=0.08, brow_r_y=0.08,
        brow_l_angle=0.44, brow_r_angle=0.44,
        mouth_style="chew", mouth_width=1.32, mouth_y=0.10,
    ),
    "suspicious": FaceState(
        # Exact sb0_1 top-right (2050 intro): heavy flat low eyelids with dark focused pupils!
        eye_l_style="sly_half", eye_r_style="sly_half",
        eye_l_scale=1.14, eye_r_scale=1.14,
        eye_spacing=0.88,
        look_y=0.22,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=0.32, brow_r_y=0.32,
        brow_l_angle=0.24, brow_r_angle=0.24,
        mouth_style="frown_flat", mouth_width=0.86, mouth_y=0.06,
    ),
    "crazy_disbelief": FaceState(
        # Exact sb0_1 row2 col3 & row3 col2: huge thick-ring bulging eye + heavy slash brows cutting across BOTH eyes!
        eye_l_style="white_wide", eye_r_style="white_squint",
        eye_l_scale=1.30, eye_r_scale=1.22,
        eye_spacing=0.88,
        pupil_l_scale=0.46, pupil_r_scale=0.65,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=0.06, brow_r_y=0.34,
        brow_l_angle=0.58, brow_r_angle=0.78,
        brow_l_arch=0.10, brow_r_arch=0.05,
        mouth_style="frown_flat", mouth_width=1.04, mouth_y=0.14,
        jitter_amp=1.0,
    ),
    "scream_panic": FaceState(
        # Massive panicked eyes + HUGE stretched wide-open screaming mouth with upper & lower teeth!
        eye_l_style="white_bug", eye_r_style="white_squint",
        eye_l_scale=1.32, eye_r_scale=1.24,
        eye_spacing=0.86,
        pupil_l_scale=0.42, pupil_r_scale=0.58,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=0.02, brow_r_y=0.28,
        brow_l_angle=0.62, brow_r_angle=0.82,
        mouth_style="scream_open", mouth_open=1.0, mouth_width=1.36, mouth_y=0.14,
        jitter_amp=1.3,
    ),
    "smug_rizz": FaceState(
        # Clean bold raised cocky left brow + furrowed right brow + sly half-lidded eyes + confident lopsided smirk!
        eye_l_style="sly_half", eye_r_style="sly_half",
        eye_l_scale=1.15, eye_r_scale=1.18,
        eye_spacing=0.90,
        look_x=0.32, look_y=-0.05,
        brow_l_vis=1.0, brow_r_vis=1.0,
        brow_l_y=-0.42, brow_r_y=0.24,
        brow_l_angle=-0.26, brow_r_angle=0.55,
        brow_l_arch=0.88, brow_r_arch=0.15,
        mouth_style="smug_smirk", mouth_width=1.28, mouth_y=0.08,
    ),
}


def blend_face_states(a: FaceState, b: FaceState, t: float) -> FaceState:
    s = smoothstep(t)
    da = asdict(a)
    db = asdict(b)
    out = {}
    for k, va in da.items():
        vb = db[k]
        if isinstance(va, str):
            out[k] = va if t < 0.5 else vb
        elif isinstance(va, int) and not isinstance(va, bool):
            out[k] = vb
        else:
            out[k] = lerp(float(va), float(vb), s)
    return FaceState(**out)


def _draw_eye(draw: ImageDraw.ImageDraw, cx: float, cy: float, side: int,
              style: str, scale: float, open_amt: float,
              look_x: float, look_y: float, pupil_scale: float,
              jitter_x: float, jitter_y: float):
    u = 92.0 * scale

    if open_amt < 0.15 and style in ("roblox_oval", "white_wide", "white_bug", "white_squint", "sly_half", "side_eye_oval"):
        pts = eval_quad((cx - u * 0.65, cy), (cx, cy + u * 0.16), (cx + u * 0.65, cy))
        draw_ink_stroke(draw, pts, 30.0 * scale)
        return

    if style == "roblox_oval":
        rx = u * 0.44
        ry = u * 1.42 * max(0.12, open_amt)
        ex = cx + look_x * 46.0
        ey = cy + look_y * 36.0
        draw.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=INK)

    elif style == "happy_arc":
        w = u * 0.78
        h = u * 0.52
        pts = eval_cubic(
            (cx - w, cy + h * 0.45),
            (cx - w * 0.48, cy - h * 1.05),
            (cx + w * 0.48, cy - h * 1.05),
            (cx + w, cy + h * 0.45),
        )
        draw_ink_stroke(draw, pts, 36.0 * scale)

    elif style == "happy_tight":
        # Distinct > < laughing squint eyes!
        w = u * 0.68
        h = u * 0.54
        if side == -1:
            p_top = [(cx - w, cy - h), (cx + w * 0.72, cy)]
            p_bot = [(cx + w * 0.72, cy), (cx - w, cy + h)]
        else:
            p_top = [(cx + w, cy - h), (cx - w * 0.72, cy)]
            p_bot = [(cx - w * 0.72, cy), (cx + w, cy + h)]
        draw_ink_stroke(draw, p_top, 32.0 * scale)
        draw_ink_stroke(draw, p_bot, 32.0 * scale)

    elif style == "caret_arc":
        w = u * 0.62
        h = u * 0.96
        pts_l = [(cx - w, cy + h * 0.48), (cx, cy - h * 0.58)]
        pts_r = [(cx, cy - h * 0.58), (cx + w, cy + h * 0.48)]
        draw_ink_stroke(draw, pts_l, 34.0 * scale, taper_ends=0.65)
        draw_ink_stroke(draw, pts_r, 34.0 * scale, taper_ends=0.65)

    elif style == "closed_curve":
        # Squeezed curved closed eyes matching 7F6wam1G8r4_oar2.jpg!
        w = u * 0.85
        dip = u * 0.28
        pts = eval_quad((cx - w, cy - dip * 0.35), (cx, cy + dip), (cx + w, cy - dip * 0.35))
        draw_ink_stroke(draw, pts, 32.0 * scale)

    elif style == "white_bug":
        # MASSIVE tall stretched-oval bug eye for 2000 Shock & Scream Panic!
        rx = u * 1.02
        ry = u * 1.56 * max(0.25, open_amt)
        jx = jitter_x * 6.0
        jy = jitter_y * 6.0
        draw_filled_outlined_ellipse(draw, cx + jx, cy + jy, rx, ry, fill=WHITE, outline=INK, stroke=30.0 * scale)
        pr = u * 0.28 * pupil_scale
        px = cx + jx + look_x * rx * 0.44 + jitter_x * 8.0
        py = cy + jy + look_y * ry * 0.40 + jitter_y * 8.0
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)

    elif style == "white_wide":
        # Bulging round cartoon crazy eye with ultra-bold black ink ring!
        rx = u * 1.08
        ry = u * 1.24 * max(0.25, open_amt)
        jx = jitter_x * 6.0
        jy = jitter_y * 6.0
        draw_filled_outlined_ellipse(draw, cx + jx, cy + jy, rx, ry, fill=WHITE, outline=INK, stroke=32.0 * scale)
        pr = u * 0.28 * pupil_scale
        px = cx + jx + look_x * rx * 0.42 + jitter_x * 8.0
        py = cy + jy + look_y * ry * 0.38 + jitter_y * 8.0
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)

    elif style == "white_squint":
        rx = u * 1.06
        ry = u * 0.48 * max(0.25, open_amt)
        top_pts = eval_quad((cx - rx, cy + ry * 0.14), (cx, cy - ry * 1.15), (cx + rx, cy + ry * 0.14), steps=20)
        bot_pts = eval_quad((cx + rx, cy + ry * 0.14), (cx, cy + ry * 1.08), (cx - rx, cy + ry * 0.14), steps=20)
        draw.polygon(top_pts + bot_pts, fill=WHITE)
        pr = u * 0.26 * pupil_scale
        px = cx + look_x * rx * 0.48 + jitter_x * 5.0
        py = cy + look_y * ry * 0.28 + jitter_y * 3.0
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
        draw_ink_stroke(draw, top_pts, 30.0 * scale, taper_ends=0.72)
        draw_ink_stroke(draw, bot_pts, 26.0 * scale, taper_ends=0.72)

    elif style == "side_eye_oval":
        # Unmistakable skeptical side-eye white half-oval with sharp pupil staring sideways!
        rx = u * 0.96
        ry = u * 0.62 * max(0.25, open_amt)
        top_pts = eval_quad((cx - rx, cy - ry * 0.15), (cx, cy - ry * 0.28), (cx + rx, cy - ry * 0.15), steps=18)
        bot_pts = eval_cubic((cx + rx, cy - ry * 0.15), (cx + rx * 0.85, cy + ry * 1.25),
                             (cx - rx * 0.85, cy + ry * 1.25), (cx - rx, cy - ry * 0.15), steps=24)
        draw.polygon(top_pts + bot_pts, fill=WHITE)
        pr = u * 0.34 * pupil_scale
        px = cx + look_x * rx * 0.56
        py = cy + ry * 0.22 + look_y * ry * 0.25
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
        draw_ink_stroke(draw, top_pts, 32.0 * scale, taper_ends=0.8)
        draw_ink_stroke(draw, bot_pts, 24.0 * scale, taper_ends=0.75)

    elif style == "sly_half":
        rx = u * 0.92
        ry = u * 0.58 * max(0.25, open_amt)
        lid_y = cy - ry * 0.22
        ex = cx + look_x * 42.0
        ey = cy + ry * 0.18 + look_y * 18.0
        draw.ellipse([ex - rx * 0.46, lid_y - 4, ex + rx * 0.46, ey + ry * 0.68], fill=INK)
        lid = eval_quad(
            (cx - rx, lid_y + side * 12.0),
            (cx, lid_y - 14.0),
            (cx + rx, lid_y - side * 14.0),
        )
        draw_ink_stroke(draw, lid, 34.0 * scale)


def _draw_brow(draw: ImageDraw.ImageDraw, cx: float, cy: float, side: int,
               vis: float, y_off: float, angle: float, arch: float):
    if vis < 0.05:
        return
    w = 114.0
    by = cy - 145.0 + y_off * 115.0
    inner_x = cx - side * w
    outer_x = cx + side * w
    tilt = angle * 82.0
    inner_y = by + tilt
    outer_y = by - tilt * 0.55
    mid_x = cx + side * (arch * 12.0)
    mid_y = (inner_y + outer_y) * 0.5 - (14.0 + arch * 112.0)

    pts = eval_quad((outer_x, outer_y), (mid_x, mid_y), (inner_x, inner_y))
    draw_ink_stroke(draw, pts, 34.0 * min(1.0, vis))


def _draw_mouth(draw: ImageDraw.ImageDraw, cx: float, cy: float, st: FaceState, jx: float, jy: float):
    my = cy + st.mouth_y * 95.0 + jy * 4.0
    mx = cx + jx * 4.0
    w = 112.0 * st.mouth_width
    style = st.mouth_style

    if style == "smile_small":
        pts = eval_quad((mx - w, my - 18), (mx, my + 56), (mx + w, my - 18))
        draw_ink_stroke(draw, pts, 30.0)

    elif style == "smile_cat":
        pts1 = eval_quad((mx - w * 0.88, my - 10), (mx - w * 0.44, my + 58), (mx, my + 2))
        pts2 = eval_quad((mx, my + 2), (mx + w * 0.44, my + 58), (mx + w * 0.88, my - 10))
        draw_ink_stroke(draw, pts1, 28.0)
        draw_ink_stroke(draw, pts2, 28.0)

    elif style == "hollow_o":
        # Cute hollow-outlined curious mouth (NOT a tiny filled mole dot!)
        rx = 48.0 * st.mouth_width
        ry = 44.0 * max(0.4, st.mouth_open)
        draw_filled_outlined_ellipse(draw, mx, my + 8, rx, ry, fill=TONGUE, outline=INK, stroke=24.0)
        # Upper shadow inside open mouth so it reads clearly as an open surprised 'o'
        draw.pieslice([mx - rx + 10, my + 8 - ry + 10, mx + rx - 10, my + 8 + ry - 10], 180, 360, fill=MOUTH_DARK)

    elif style == "open_happy":
        h = 135.0 * max(0.35, st.mouth_open)
        top = eval_quad((mx - w, my - 14), (mx, my + 4), (mx + w, my - 14), steps=20)
        bot = eval_cubic((mx + w, my - 14), (mx + w * 0.85, my + h * 1.18),
                         (mx - w * 0.85, my + h * 1.18), (mx - w, my - 14), steps=28)
        draw.polygon(top + bot, fill=MOUTH_DARK)
        tr_x = w * 0.58
        tr_y = h * 0.36
        draw.ellipse([mx - tr_x, my + h * 0.44, mx + tr_x, my + h * 0.44 + tr_y * 1.4], fill=TONGUE)
        draw_ink_stroke(draw, top, 30.0)
        draw_ink_stroke(draw, bot, 30.0)

    elif style == "cheeky_grin":
        # Wide white toothy anime/Roblox cheeky grin!
        h = 105.0 * max(0.4, st.mouth_open)
        top = eval_quad((mx - w, my - 18), (mx, my + 12), (mx + w, my - 18), steps=20)
        bot = eval_cubic((mx + w, my - 18), (mx + w * 0.82, my + h * 1.1),
                         (mx - w * 0.82, my + h * 1.1), (mx - w, my - 18), steps=26)
        draw.polygon(top + bot, fill=WHITE)
        draw_ink_stroke(draw, top, 30.0)
        draw_ink_stroke(draw, bot, 30.0)

    elif style == "jaw_drop":
        # HUGE wide triangular/D-shaped dropped-jaw gasp mouth filling lower face! (sb0_0 row1 col3!)
        h = 188.0 * max(0.45, st.mouth_open)
        top = eval_quad((mx - w * 1.02, my + 24), (mx, my - 72), (mx + w * 1.02, my + 24), steps=24)
        bot = eval_cubic((mx + w * 1.02, my + 24), (mx + w * 1.05, my + h * 1.02),
                         (mx - w * 1.05, my + h * 1.02), (mx - w * 1.02, my + 24), steps=28)
        draw.polygon(top + bot, fill=MOUTH_DARK)
        draw.ellipse([mx - w * 0.58, my + h * 0.42, mx + w * 0.58, my + h * 0.90], fill=TONGUE)
        draw_ink_stroke(draw, top, 32.0)
        draw_ink_stroke(draw, bot, 32.0)

    elif style == "chew":
        # BIG BOLD SIGNATURE CAPYBLUH PUFFY-CHEEK CHEWING MOUTH: )m( (7F6wam1G8r4_oar2.jpg!)
        puff = 0.5 + 0.5 * math.sin(st.chew_phase)
        squash_y = math.cos(st.chew_phase) * 14.0
        cw = w * (1.02 + 0.22 * puff)
        l_cheek = eval_quad(
            (mx - cw * 1.08, my - 74 + squash_y * 0.4),
            (mx - cw * 0.42, my + 2 + squash_y),
            (mx - cw * 1.08, my + 78 + squash_y * 0.4),
        )
        r_cheek = eval_quad(
            (mx + cw * 1.08, my - 74 + squash_y * 0.4),
            (mx + cw * 0.42, my + 2 + squash_y),
            (mx + cw * 1.08, my + 78 + squash_y * 0.4),
        )
        mid_l = eval_quad(
            (mx - cw * 0.54, my + 18 + squash_y),
            (mx - cw * 0.25, my - 28 - puff * 18 + squash_y),
            (mx, my + 12 + squash_y),
        )
        mid_r = eval_quad(
            (mx, my + 12 + squash_y),
            (mx + cw * 0.25, my - 28 - puff * 18 + squash_y),
            (mx + cw * 0.54, my + 18 + squash_y),
        )
        draw_ink_stroke(draw, l_cheek, 32.0)
        draw_ink_stroke(draw, r_cheek, 32.0)
        draw_ink_stroke(draw, mid_l, 30.0)
        draw_ink_stroke(draw, mid_r, 30.0)

    elif style == "frown_flat":
        pts = eval_cubic(
            (mx - w * 0.96, my + 28),
            (mx - w * 0.30, my - 24),
            (mx + w * 0.36, my - 20),
            (mx + w * 0.96, my + 18),
        )
        draw_ink_stroke(draw, pts, 32.0)

    elif style == "scream_open":
        # HUGE stretched screaming mouth with crisp teeth cleanly enclosed inside bold black ink border!
        h = 185.0 * max(0.5, st.mouth_open)
        top = eval_quad((mx - w * 1.02, my + 14), (mx, my - 60), (mx + w * 1.02, my + 14), steps=24)
        bot = eval_cubic((mx + w * 1.02, my + 14), (mx + w * 0.90, my + h),
                         (mx - w * 0.90, my + h), (mx - w * 1.02, my + 14), steps=28)
        draw.polygon(top + bot, fill=MOUTH_DARK)
        # Tongue + teeth strictly inside mouth interior (zero overflow outside black outline!)
        draw.ellipse([mx - w * 0.48, my + h * 0.46, mx + w * 0.48, my + h * 0.80], fill=TONGUE)
        teeth_top = eval_quad((mx - w * 0.72, my + 8), (mx, my - 26), (mx + w * 0.72, my + 8), steps=18)
        teeth_bot = eval_quad((mx - w * 0.48, my + h * 0.68), (mx, my + h * 0.78), (mx + w * 0.48, my + h * 0.68), steps=18)
        draw_ink_stroke(draw, teeth_top, 22.0, color=WHITE, taper_ends=0.85)
        draw_ink_stroke(draw, teeth_bot, 16.0, color=WHITE, taper_ends=0.85)
        # Bold black outline drawn LAST so it cleanly seals every edge!
        draw_ink_stroke(draw, top, 34.0)
        draw_ink_stroke(draw, bot, 34.0)

    elif style == "smug_smirk":
        pts = eval_cubic(
            (mx - w * 1.12, my - 4),
            (mx - w * 0.25, my + 82),
            (mx + w * 0.62, my + 60),
            (mx + w * 1.12, my - 14),
        )
        draw_ink_stroke(draw, pts, 32.0)
        hook = eval_quad((mx + w * 0.88, my - 30), (mx + w * 1.22, my - 14), (mx + w * 1.08, my + 18))
        draw_ink_stroke(draw, hook, 24.0)


def render_face_image(state: FaceState, out_size: int = 1024, bg_rgba=(0, 0, 0, 0)) -> Image.Image:
    """Render bold supersampled cartoon face frame calibrated to Capybluh's exact Roblox head scale."""
    # Canvas 920 makes all eyes/brows/mouths BOLD, LARGE, and positioned cleanly slightly higher on the head!
    sz = 920
    im = Image.new("RGBA", (sz, sz), bg_rgba)
    draw = ImageDraw.Draw(im)

    jx = math.sin(state.frame_seed * 19.37) * state.jitter_amp
    jy = math.cos(state.frame_seed * 27.91) * state.jitter_amp

    cx = sz * 0.5 + state.offset_x * 120.0
    cy = sz * 0.50 + state.offset_y * 120.0

    eye_dx = 152.0 * state.eye_spacing * state.scale_x
    eye_y = cy - 68.0 * state.scale_y
    mouth_y = cy + 148.0 * state.scale_y

    _draw_eye(draw, cx - eye_dx, eye_y, -1, state.eye_l_style, state.eye_l_scale,
              state.eye_l_open, state.look_x, state.look_y, state.pupil_l_scale, jx, jy)
    _draw_eye(draw, cx + eye_dx, eye_y, +1, state.eye_r_style, state.eye_r_scale,
              state.eye_r_open, state.look_x, state.look_y, state.pupil_r_scale, -jx * 0.6, jy * 0.6)

    _draw_brow(draw, cx - eye_dx, eye_y, -1, state.brow_l_vis, state.brow_l_y,
               state.brow_l_angle, state.brow_l_arch)
    _draw_brow(draw, cx + eye_dx, eye_y, +1, state.brow_r_vis, state.brow_r_y,
               state.brow_r_angle, state.brow_r_arch)

    _draw_mouth(draw, cx, mouth_y, state, jx, jy)

    return im.resize((out_size, out_size), Image.LANCZOS)


def render_face_sequence(
    keyframes: List[Tuple[int, str, dict]],
    total_frames: int,
    out_dir: str,
    out_size: int = 768,
    blink_frames: List[int] = None,
    chew_speed: float = 0.72,
):
    os.makedirs(out_dir, exist_ok=True)
    blink_set = set(blink_frames or [])

    def build_state(preset_name: str, overrides: dict) -> FaceState:
        base = asdict(PRESETS[preset_name])
        for k, v in overrides.items():
            if k in base:
                base[k] = v
        return FaceState(**base)

    kfs = sorted(keyframes, key=lambda x: x[0])

    for f in range(1, total_frames + 1):
        idx = 0
        for i, (kf_f, _, _) in enumerate(kfs):
            if kf_f <= f:
                idx = i
            else:
                break

        f0, p0, ov0 = kfs[idx]
        st0 = build_state(p0, ov0)

        if idx + 1 < len(kfs):
            f1, p1, ov1 = kfs[idx + 1]
            st1 = build_state(p1, ov1)
            if ov1.get("snap", False):
                st = st0
            else:
                trans = int(ov1.get("trans_frames", max(1, f1 - f0)))
                start_blend = max(f0, f1 - trans)
                if f < start_blend:
                    st = st0
                else:
                    t = (f - start_blend) / max(1, f1 - start_blend)
                    st = blend_face_states(st0, st1, t)
        else:
            st = st0

        if st.mouth_style == "chew":
            st.chew_phase = (f - f0) * chew_speed

        for bf in blink_set:
            df = abs(f - bf)
            if df <= 2:
                blink_mul = [0.04, 0.35, 0.78][df]
                st.eye_l_open *= blink_mul
                st.eye_r_open *= blink_mul
                break

        st.frame_seed = f
        im = render_face_image(st, out_size=out_size, bg_rgba=(0, 0, 0, 0))
        im.save(os.path.join(out_dir, f"face_{f:04d}.png"), compress_level=1)

    print(f"Rendered {total_frames} v2 face frames to {out_dir}")


def generate_expression_sheet(out_path: str):
    names = list(PRESETS.keys())
    cols = 4
    rows = math.ceil(len(names) / cols)
    cell = 384
    sheet = Image.new("RGB", (cols * cell, rows * cell), (255, 224, 34))
    draw = ImageDraw.Draw(sheet)
    for idx, name in enumerate(names):
        st = PRESETS[name]
        face = render_face_image(st, out_size=cell, bg_rgba=(255, 224, 34, 255)).convert("RGB")
        x = (idx % cols) * cell
        y = (idx // cols) * cell
        sheet.paste(face, (x, y))
        draw.rectangle([x, y, x + cell - 1, y + cell - 1], outline=(190, 155, 20), width=2)
        draw.rectangle([x + 6, y + 6, x + 220, y + 32], fill=(20, 20, 20))
        draw.text((x + 12, y + 12), name, fill=(255, 255, 255))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path)
    print(f"Saved v2 expression sheet: {out_path} ({sheet.size})")


if __name__ == "__main__":
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from paths import QA_DIR
    generate_expression_sheet(os.path.join(QA_DIR, "face_expression_sheet.png"))
