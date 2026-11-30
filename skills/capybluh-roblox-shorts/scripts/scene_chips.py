#!/usr/bin/env python3
"""Original Channel-Pilot Short #2 (16s, 480 frames @ 30fps): 'Chips 2000 vs 2026 vs 2050' (v2 QA-polished).

Upgraded per Chips Storyboard QA #1 to clear 9.2+:
- Crimson-red + deep golden-amber foil bag separates sharply from #FFDF1C yellow Roblox arms!
- Sealed crimped bag top (F1, F161) -> POP open -> Comically HUGE taut 2050 balloon bag (F321) -> flat deflated bag!
- Dramatic 3-tier toasted golden-brown shrinkflation sizes: HUGE 2000 chip -> modest 2026 chip -> TINY jagged 2050 crumb!
- Translucent Fresnel-faded side-sweeping cartoon wind jets leave a 100% unobstructed face window on F200 & F360!
- Clean ~30° eating forearm angle (F96, F281), elevated upside-down empty bag above tabletop (F382..F468), smooth elbows!
"""
import math
import os
import sys

STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, STUDIO_DIR)
from paths import WORK_DIR as BASE_DIR
SCENE_DIR = os.path.join(BASE_DIR, "scenes")
FACE_DIR = os.path.join(SCENE_DIR, "chips_faces")
AUDIO_WAV = os.path.join(BASE_DIR, "assets/audio/chips_master.wav")
BLEND_PATH = os.path.join(SCENE_DIR, "chips_2000_2026_2050.blend")
TOTAL_FRAMES = 480
FPS = 30

sys.path.insert(0, STUDIO_DIR)

TITLE_SEGMENTS = [
    {"start": 1,   "end": 160, "text": "2000", "color": (255, 255, 255), "font_scale": 1.0},
    {"start": 161, "end": 320, "text": "2026", "color": (255, 255, 255), "font_scale": 1.0},
    {"start": 321, "end": 480, "text": "2050", "color": (232, 26, 26),   "font_scale": 1.0},
]


def run_prep():
    from face_engine import render_face_sequence
    import post_and_audio as pa
    from props_chips import gen_chips_bag_texture

    gen_chips_bag_texture()

    face_kfs = [
        # --- ACT 1: 2000 (F1..F160) ---
        (1,   "excited_open",    {"look_x": 0.0,  "look_y": 0.16}),
        (26,  "happy_squint",    {"look_x": 0.0,  "look_y": 0.14, "trans_frames": 6}),
        (48,  "shocked_huge",    {"look_x": 0.0,  "look_y": 0.18, "trans_frames": 4}),
        (84,  "shocked_huge",    {"look_x": 0.28, "look_y": 0.02, "eye_l_scale": 1.42, "eye_r_scale": 1.28, "trans_frames": 14}),
        (94,  "bliss_eat",       {"trans_frames": 4}),
        (108, "chew_happy",      {"trans_frames": 4}),
        (160, "chew_happy",      {"trans_frames": 6}),

        # --- ACT 2: 2026 (F161..F320) ---
        (161, "curious_cat",     {"snap": True, "look_x": 0.0, "look_y": 0.14}),
        (190, "pour_tiny_o",     {"look_x": 0.0,  "look_y": 0.18, "trans_frames": 6}),
        (206, "suspicious",      {"look_x": 0.0,  "look_y": 0.28, "trans_frames": 6}),
        (234, "skeptical_brow",  {"look_x": 0.68, "look_y": 0.04, "trans_frames": 6}),
        (270, "skeptical_brow",  {"look_x": 0.72, "look_y": 0.08, "brow_r_y": -0.48, "trans_frames": 14}),
        (280, "chew_meh",        {"mouth_style": "hollow_o", "mouth_open": 0.80, "trans_frames": 4}),
        (286, "chew_meh",        {"trans_frames": 4}),
        (320, "chew_meh",        {"trans_frames": 6}),

        # --- ACT 3: 2050 (F321..F480) ---
        (321, "neutral_roblox",  {"snap": True, "look_x": 0.0, "look_y": 0.14}),
        (344, "suspicious",      {"look_x": 0.0,  "look_y": 0.16, "trans_frames": 8}),
        (356, "scream_panic",    {"snap": True, "look_x": 0.0, "look_y": -0.06, "jitter_amp": 1.6}),
        (376, "pour_tiny_o",     {"look_x": 0.14, "look_y": 0.24, "mouth_open": 0.45, "trans_frames": 6}),
        (392, "pour_tiny_o",     {"look_x": 0.18, "look_y": 0.30, "mouth_open": 0.45, "trans_frames": 6}),
        (398, "crazy_disbelief", {"snap": True, "look_x": 0.18, "look_y": 0.34, "jitter_amp": 1.4}),
        (430, "crazy_disbelief", {"look_x": -0.38, "look_y": -0.22, "jitter_amp": 1.6, "trans_frames": 5}),
        (446, "crazy_disbelief", {"look_x": 0.18,  "look_y": 0.34,  "jitter_amp": 1.8, "trans_frames": 4}),
        (458, "crazy_disbelief", {"look_x": 0.0,   "look_y": 0.0,   "eye_l_scale": 1.40, "jitter_amp": 2.1, "trans_frames": 5}),
        (480, "crazy_disbelief", {"look_x": 0.0,   "look_y": 0.0,   "eye_l_scale": 1.44, "jitter_amp": 2.3, "trans_frames": 10}),
    ]

    render_face_sequence(
        face_kfs,
        total_frames=TOTAL_FRAMES,
        out_dir=FACE_DIR,
        out_size=768,
        blink_frames=[174, 210, 336],
        chew_speed=0.74,
    )

    events = [
        # 2000
        (0.18, pa.sfx_wrapper_crinkle(0.55, seed=41), 0.78),
        (0.95, pa.sfx_foil_rip(0.28, seed=42), 0.88),
        (1.48, pa.sfx_cartoon_pop(200, 920, 0.15), 0.92),
        (1.62, pa.sfx_sparkle_wow(0.95), 0.95),
        (3.22, pa.sfx_cookie_crunch(0.26, seed=43), 0.98),
        (3.64, pa.sfx_chew_nom(218, 0.16, seed=44), 0.72),
        (3.94, pa.sfx_chew_nom(232, 0.16, seed=45), 0.72),
        (4.24, pa.sfx_chew_nom(208, 0.16, seed=46), 0.72),
        (4.54, pa.sfx_chew_nom(230, 0.16, seed=47), 0.72),
        (4.84, pa.sfx_chew_nom(216, 0.16, seed=48), 0.66),

        # 2026
        (5.30, pa.sfx_whoosh(0.22, seed=50), 0.84),
        (5.70, pa.sfx_wrapper_crinkle(0.48, seed=51), 0.74),
        (6.36, pa.sfx_foil_rip(0.24, seed=52), 0.82),
        (6.55, pa.sfx_whoosh(0.32, seed=53), 0.72),
        (7.80, pa.sfx_skeptical_uh(0.40), 0.86),
        (9.38, pa.sfx_cookie_crunch(0.20, seed=54), 0.85),
        (9.74, pa.sfx_chew_nom(175, 0.16, seed=55), 0.62),
        (10.08, pa.sfx_chew_nom(168, 0.16, seed=56), 0.60),
        (10.40, pa.sfx_chew_nom(172, 0.16, seed=57), 0.56),

        # 2050
        (10.64, pa.sfx_whoosh(0.24, seed=60), 0.86),
        (11.12, pa.sfx_wrapper_crinkle(0.48, seed=61), 0.74),
        (11.82, pa.sfx_foil_rip(0.22, seed=62), 0.88),
        (11.88, pa.sfx_whoosh(0.55, seed=63), 1.00),
        (12.90, pa.sfx_cartoon_pop(540, 1280, 0.08), 0.72),
        (13.26, pa.sfx_vine_boom(1.65), 1.00),
        (14.34, pa.sfx_eye_twitch_click(0.08), 0.80),
        (14.86, pa.sfx_eye_twitch_click(0.08), 0.82),
        (15.24, pa.sfx_vine_boom(0.85), 0.80),
    ]
    pa.mix_and_save_wav(TOTAL_FRAMES / FPS, events, AUDIO_WAV, bgm_mute_sec=13.24)


def build_blend():
    import bpy
    from mathutils import Vector
    from rig_noob import build_roblox_noob
    from env_living_room import build_living_room
    from props_chips import create_chips_bag, create_potato_chip, create_chip_mountain, create_air_puff_cloud
    from anim_helpers import kf_bone, kf_obj, kf_visibility, kf_cam, add_cam_shake, add_chew_head_bob

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100

    room = build_living_room()
    cam = room["camera"]

    RIG_LOC = Vector((0.06, 0.35, 0.08))
    noob = build_roblox_noob("Noob", face_seq_dir=FACE_DIR, total_frames=TOTAL_FRAMES,
                             location=tuple(RIG_LOC), use_arm_ik=True)
    arm = noob["armature"]
    hik_r, hik_l = noob["hand_ik"]["R"], noob["hand_ik"]["L"]
    pole_r, pole_l = noob["elbow_pole"]["R"], noob["elbow_pole"]["L"]

    for bn, rot in [("Thigh.L", (-86, 0, 0)), ("Thigh.R", (-86, 0, 0)),
                    ("Shin.L", (86, 0, 0)), ("Shin.R", (86, 0, 0))]:
        kf_bone(arm, bn, 1, rot_deg=rot)

    # Parent root for all 3 bag states (Sealed -> Balloon -> Open) so trajectories stay 100% locked!
    bag_root = bpy.data.objects.new("ChipsBag_Root", None)
    bpy.context.collection.objects.link(bag_root)

    bag_sealed = create_chips_bag("ChipsBag_Sealed", width=0.94, height=1.24, puffiness=0.36, open_top=False, balloon=False)
    bag_balloon = create_chips_bag("ChipsBag_Balloon", width=1.32, height=1.32, puffiness=0.72, open_top=False, balloon=True)
    bag_open = create_chips_bag("ChipsBag_Open", width=0.94, height=1.24, puffiness=0.36, open_top=True, balloon=False)
    for b_obj in (bag_sealed, bag_balloon, bag_open):
        b_obj.parent = bag_root
        b_obj.location = (0, 0, 0)

    # Dramatic 3-Tier Shrinkflation Sizes!
    mtn_2000 = create_chip_mountain("ChipMountain_2000", count=24)
    chip_2000 = create_potato_chip("HeroChip_2000", radius=0.33, curl=0.082, thickness=0.030, jagged_crumb=False)
    chip_2026 = create_potato_chip("HeroChip_2026", radius=0.19, curl=0.055, thickness=0.024, jagged_crumb=False)
    crumb_2050 = create_potato_chip("MicroCrumb_2050", radius=0.072, curl=0.015, thickness=0.024, jagged_crumb=True)
    air_puff = create_air_puff_cloud("AirPuff")

    def set_hands(f, r_loc, l_loc, r_pole=(-2.4, 0.1, 4.0), l_pole=(3.2, -0.3, 3.0), interp="BEZIER"):
        kf_obj(hik_r, f, loc=r_loc, interp=interp)
        kf_obj(hik_l, f, loc=l_loc, interp=interp)
        kf_obj(pole_r, f, loc=r_pole, interp=interp)
        kf_obj(pole_l, f, loc=l_pole, interp=interp)

    def hand_world(side: str) -> Vector:
        bpy.context.view_layer.update()
        return arm.matrix_world @ arm.pose.bones[f"Forearm.{side}"].tail

    def lerp_vec(a, b, t):
        return Vector(a).lerp(Vector(b), t)

    def lerp_rot(a, b, t):
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

    def smoothstep(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    # =========================================================================
    # PASS 1: ANIMATE CAMERA + CHARACTER BODY, HEAD, AND IK ARMS (ALL 480 FRAMES)
    # =========================================================================

    # --- ACT 1: 2000 (F1..F160) ---
    kf_cam(cam, 1,   loc=(0.04, -8.56, 5.33), rot_deg=(82.4, 0, 0), lens=44.6)
    kf_cam(cam, 44,  loc=(0.04, -8.38, 5.29), rot_deg=(82.4, 0, 0), lens=44.8)
    kf_cam(cam, 54,  loc=(0.04, -8.14, 5.26), rot_deg=(82.4, 0, 0), lens=45.3)
    add_cam_shake(cam, 49, 58, (0.04, -8.14, 5.26), (82.4, 0, 0), amp_loc=0.045, amp_rot=0.55)
    kf_cam(cam, 159, loc=(0.04, -8.22, 5.27), rot_deg=(82.4, 0, 0), lens=45.0)

    kf_bone(arm, "Torso", 1, rot_deg=(4, 0, 0))
    kf_bone(arm, "Head",  1, rot_deg=(6, -3, 0))
    set_hands(1,  (-0.56, -1.28, 3.16), (0.56, -1.28, 3.16), r_pole=(-2.8, -0.2, 3.0), l_pole=(2.8, -0.2, 3.0))

    # Rip bag open at F28!
    set_hands(28, (-0.54, -1.28, 3.24), (0.76, -1.24, 3.52), r_pole=(-2.6, 0.0, 3.2), l_pole=(2.8, 0.0, 3.6))

    # F54: Shocked lean-back as 24-chip mountain erupts!
    kf_bone(arm, "Torso", 54, rot_deg=(-5, 0, 0))
    kf_bone(arm, "Head",  54, rot_deg=(-8, 0, 0), scale=(1.06, 1.06, 1.08))
    kf_bone(arm, "Head",  62, rot_deg=(-6, -3, -6), scale=(1.0, 1.0, 1.0))
    set_hands(54, (-0.64, -1.26, 3.18), (0.76, -1.24, 3.30), r_pole=(-2.5, 0.2, 3.0), l_pole=(2.8, 0.1, 3.2))

    # F74..F86: Presents MASSIVE crispy 2000 chip!
    kf_bone(arm, "Torso", 74, rot_deg=(-4, 2, -2))
    kf_bone(arm, "Head",  74, rot_deg=(-6, -5, -12))
    set_hands(74, (-0.80, -1.24, 3.16), (0.78, -1.24, 3.68), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.0, -0.1, 3.2))
    set_hands(86, (-0.80, -1.24, 3.16), (0.76, -1.24, 3.70), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.0, -0.1, 3.2))

    # F96: Clean ~30° upward feeding angle so HUGE toasted chip entering mouth is 100% visible!
    set_hands(96, (-0.80, -1.24, 3.16), (0.30, -1.24, 3.64), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.2, -0.2, 2.9))
    kf_bone(arm, "Torso", 96, rot_deg=(5, 0, 0))
    kf_bone(arm, "Head",  96, rot_deg=(8, 0, -4), scale=(1.06, 1.06, 0.94))

    # F110..F159: Joyful puffy-cheek chewing!
    set_hands(112, (-0.80, -1.24, 3.16), (0.48, -1.40, 3.04), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.4, -0.5, 2.75))
    set_hands(159, (-0.80, -1.24, 3.16), (0.48, -1.40, 3.04), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.4, -0.5, 2.75))
    add_chew_head_bob(arm, 110, 156, base_head_rot=(2, 0, 0), base_torso_rot=(3, 0, 0), freq=0.74, amp_pitch=5.0, amp_scale=0.05)

    # --- HARD CUT -> ACT 2: 2026 (F161..F320) ---
    kf_cam(cam, 160, loc=(0.04, -8.22, 5.27), rot_deg=(82.4, 0, 0), lens=45.0, interp="CONSTANT")
    kf_cam(cam, 161, loc=(0.04, -8.56, 5.33), rot_deg=(82.4, 0, 0), lens=44.6)
    kf_cam(cam, 236, loc=(0.04, -8.18, 5.26), rot_deg=(82.4, 0, 0), lens=45.2)
    kf_cam(cam, 319, loc=(0.04, -8.20, 5.26), rot_deg=(82.4, 0, 0), lens=45.2)

    kf_bone(arm, "Torso", 160, rot_deg=(3, 0, 0), interp="CONSTANT")
    kf_bone(arm, "Head",  160, rot_deg=(2, 0, 0), scale=(1, 1, 1), interp="CONSTANT")
    kf_bone(arm, "Torso", 161, rot_deg=(4, 0, 0))
    kf_bone(arm, "Head",  161, rot_deg=(7, 0, 0), scale=(1, 1, 1))
    set_hands(160, (-0.80, -1.24, 3.16), (0.48, -1.40, 3.04), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.4, -0.5, 2.75), interp="CONSTANT")
    set_hands(161, (-0.56, -1.28, 3.16), (0.56, -1.28, 3.16), r_pole=(-2.8, -0.2, 3.0), l_pole=(2.8, -0.2, 3.0))

    # Rip open -> wispy side-billowing puff of air -> peers inside!
    set_hands(193, (-0.54, -1.28, 3.22), (0.76, -1.24, 3.52), r_pole=(-2.6, 0.0, 3.2), l_pole=(2.8, 0.0, 3.6))
    kf_bone(arm, "Head",  210, rot_deg=(14, 0, 0))

    # F236..F268: Pulls out one modest 2026 chip & gives skeptical side-eye!
    kf_bone(arm, "Torso", 236, rot_deg=(2, 2, -2))
    kf_bone(arm, "Head",  236, rot_deg=(3, -6, -12))
    set_hands(236, (-0.80, -1.24, 3.16), (0.82, -1.24, 3.68), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.0, -0.1, 3.2))
    kf_bone(arm, "Head",  268, rot_deg=(5, 5, -14))
    set_hands(268, (-0.80, -1.24, 3.16), (0.78, -1.24, 3.66), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.0, -0.1, 3.2))

    # F281: Clean ~30° upward feeding angle so modest 2026 chip is clearly visible entering mouth!
    kf_bone(arm, "Torso", 281, rot_deg=(5, 0, 0))
    kf_bone(arm, "Head",  281, rot_deg=(7, 0, -4))
    set_hands(281, (-0.80, -1.24, 3.16), (0.30, -1.24, 3.64), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.2, -0.2, 2.9))
    set_hands(296, (-0.80, -1.24, 3.16), (0.48, -1.40, 3.04), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.4, -0.5, 2.75))
    set_hands(319, (-0.80, -1.24, 3.16), (0.48, -1.40, 3.04), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.4, -0.5, 2.75))
    add_chew_head_bob(arm, 286, 316, base_head_rot=(4, 0, 0), base_torso_rot=(3, 0, 0), freq=0.58, amp_pitch=3.2, amp_scale=0.03)

    # --- HARD CUT -> ACT 3: 2050 (F321..F480) ---
    kf_cam(cam, 320, loc=(0.04, -8.20, 5.26), rot_deg=(82.4, 0, 0), lens=45.2, interp="CONSTANT")
    kf_cam(cam, 321, loc=(0.04, -8.62, 5.34), rot_deg=(82.4, 0, 0), lens=44.5)
    kf_cam(cam, 355, loc=(0.04, -8.40, 5.30), rot_deg=(82.4, 0, 0), lens=44.9)
    add_cam_shake(cam, 356, 368, (0.04, -8.40, 5.30), (82.4, 0, 0), amp_loc=0.068, amp_rot=0.85)
    kf_cam(cam, 392, loc=(0.04, -8.26, 5.27), rot_deg=(82.4, 0, 0), lens=45.0)
    kf_cam(cam, 398, loc=(0.04, -8.10, 5.24), rot_deg=(82.2, 0, 0), lens=45.5)
    add_cam_shake(cam, 399, 411, (0.04, -8.10, 5.24), (82.2, 0, 0), amp_loc=0.058, amp_rot=0.76)
    kf_cam(cam, 456, loc=(0.04, -8.04, 5.23), rot_deg=(82.2, 0, 0), lens=45.8)
    kf_cam(cam, 480, loc=(0.04, -7.88, 5.20), rot_deg=(82.0, 0, 0), lens=46.4)

    kf_bone(arm, "Torso", 320, rot_deg=(3, 0, 0), interp="CONSTANT")
    kf_bone(arm, "Head",  320, rot_deg=(4, 0, 0), scale=(1, 1, 1), interp="CONSTANT")
    kf_bone(arm, "Torso", 321, rot_deg=(5, 0, 0))
    kf_bone(arm, "Head",  321, rot_deg=(7, 0, 0), scale=(1, 1, 1))
    set_hands(320, (-0.80, -1.24, 3.16), (0.48, -1.40, 3.04), r_pole=(-2.35, 0.4, 2.9), l_pole=(3.4, -0.5, 2.75), interp="CONSTANT")
    # Smooth wide wrap around COMICALLY HUGE taut 2050 balloon bag (zero elbow pinch!)
    set_hands(321, (-0.76, -1.26, 3.22), (0.76, -1.26, 3.22), r_pole=(-3.2, 0.25, 3.05), l_pole=(3.2, 0.25, 3.05))

    # F356..F368: KABOOM! MASSIVE SIDE-SWEEPING AIR BLAST -> SCREAM PANIC 100% VISIBLE!!
    kf_bone(arm, "Torso", 358, rot_deg=(-10, 0, 0))
    kf_bone(arm, "Head",  358, rot_deg=(-12, 0, 0), scale=(0.95, 0.95, 1.08))
    kf_bone(arm, "Head",  372, rot_deg=(10, 3, -6), scale=(1.0, 1.0, 1.0))
    set_hands(358, (-0.72, -1.24, 3.24), (0.80, -1.24, 3.44), r_pole=(-2.5, 0.1, 3.2), l_pole=(2.8, 0.1, 3.5))

    # F376..F394: Elevated upside-down flat bag shake ABOVE tabletop & LEFT of face!
    kf_bone(arm, "Torso", 376, rot_deg=(5, -3, 2))
    set_hands(376, (-0.84, -1.20, 3.86), (0.38, -1.42, 3.04), r_pole=(-2.35, 0.2, 4.1), l_pole=(3.4, -0.5, 2.75))
    set_hands(382, (-0.88, -1.20, 4.00), (0.38, -1.42, 3.04), r_pole=(-2.35, 0.2, 4.3), l_pole=(3.4, -0.5, 2.75))
    set_hands(388, (-0.82, -1.20, 3.74), (0.38, -1.42, 3.04), r_pole=(-2.35, 0.2, 3.9), l_pole=(3.4, -0.5, 2.75))

    # F398..F480: VINE BOOM CRAZY-EYE DISBELIEF (elevated flat bag clearly ABOVE table, 100% CLEAR OF FACE!)
    set_hands(398, (-0.84, -1.20, 3.76), (0.38, -1.42, 3.04), r_pole=(-2.35, 0.25, 3.9), l_pole=(3.4, -0.5, 2.75))
    set_hands(480, (-0.84, -1.20, 3.76), (0.38, -1.42, 3.04), r_pole=(-2.35, 0.25, 3.9), l_pole=(3.4, -0.5, 2.75))

    kf_bone(arm, "Torso", 398, rot_deg=(6, -3, 2))
    kf_bone(arm, "Head",  398, rot_deg=(14, 5, -11), scale=(1.05, 1.05, 0.96))
    kf_bone(arm, "Head",  405, rot_deg=(13, 5, -10), scale=(1.0, 1.0, 1.0))
    kf_bone(arm, "Head",  425, rot_deg=(13, 5, -10))

    kf_bone(arm, "Head",  431, rot_deg=(-4, -8, 14))
    kf_bone(arm, "Head",  441, rot_deg=(-4, -8, 14))

    kf_bone(arm, "Head",  446, rot_deg=(14, 5, -11))
    kf_bone(arm, "Head",  453, rot_deg=(14, 5, -11))

    kf_bone(arm, "Torso", 460, rot_deg=(4, 0, 0))
    kf_bone(arm, "Head",  460, rot_deg=(2, 0, 0))
    kf_bone(arm, "Head",  480, rot_deg=(3, 0, 0))

    # =========================================================================
    # PASS 2: BAG STATE VISIBILITY + MATHEMATICAL HAND-WORLD PROP BAKING!
    # =========================================================================
    # Bag states:
    # - F1..F27:     SEALED crimped top (normal)
    # - F28..F160:   OPEN top (2000)
    # - F161..F191:  SEALED crimped top (2026)
    # - F192..F320:  OPEN top (2026)
    # - F321..F355:  COMICALLY HUGE SEALED BALLOON BAG (2050!)
    # - F356..F480:  OPEN DEFLATED FLAT BAG (2050!)
    kf_visibility(bag_sealed,  1,   True)
    kf_visibility(bag_balloon, 1,   False)
    kf_visibility(bag_open,    1,   False)

    kf_visibility(bag_sealed,  28,  False)
    kf_visibility(bag_open,    28,  True)

    kf_visibility(bag_open,    161, False)
    kf_visibility(bag_sealed,  161, True)

    kf_visibility(bag_sealed,  192, False)
    kf_visibility(bag_open,    192, True)

    kf_visibility(bag_open,    321, False)
    kf_visibility(bag_balloon, 321, True)

    kf_visibility(bag_balloon, 356, False)
    kf_visibility(bag_open,    356, True)

    kf_visibility(mtn_2000,   1, False)
    kf_visibility(chip_2000,  1, False)
    kf_visibility(chip_2026,  1, False)
    kf_visibility(crumb_2050, 1, False)
    kf_visibility(air_puff,   1, False)

    last_bag_world = [None]

    def bake_bag_seg(f0, f1, off0, off1, rot0, rot1, sc0, sc1, mode="R", step=2):
        frames = list(range(f0, f1 + 1, step))
        if frames[-1] != f1:
            frames.append(f1)
        span = max(1, f1 - f0)
        if off0 is None and last_bag_world[0] is not None:
            scene.frame_set(f0)
            base0 = 0.5 * (hand_world("R") + hand_world("L")) if mode == "MID" else hand_world("R")
            off0 = last_bag_world[0] - base0
        for f in frames:
            scene.frame_set(f)
            t = smoothstep((f - f0) / span)
            off = lerp_vec(off0, off1, t)
            rot = lerp_rot(rot0, rot1, t)
            sc = lerp_rot(sc0, sc1, t)
            base = 0.5 * (hand_world("R") + hand_world("L")) if mode == "MID" else hand_world("R")
            pos = base + off
            kf_obj(bag_root, f, loc=pos, rot_deg=rot, scale=sc, interp="LINEAR")
            if f == f1:
                last_bag_world[0] = pos.copy()

    # --- ACT 1 BAG & 24-CHIP OVERFLOWING MOUNTAIN (F1..F160) ---
    bake_bag_seg(1,  28, (0.56, -0.34, 0.24), (0.48, -0.34, 0.24), (6, 0, 0),  (6, 0, 0),  (1.0, 1.0, 1.0),  (1.04, 1.04, 0.96), mode="R")
    bake_bag_seg(28, 54, None,                (0.50, -0.34, 0.20), (6, 0, 0),  (6, 0, 0),  (1.04, 1.04, 0.96),(0.96, 1.0, 0.96),  mode="R")
    bake_bag_seg(54, 74, None,                (0.24, -0.38, 0.22), (6, 0, 0),  (8, -12, 6),(0.96, 1.0, 0.96),(0.96, 1.0, 0.96),  mode="R")
    bake_bag_seg(74, 159,None,                (0.24, -0.38, 0.22), (8, -12, 6),(8, -12, 6),(0.96, 1.0, 0.96),(0.96, 1.0, 0.96),  mode="R", step=4)
    scene.frame_set(160)
    kf_obj(bag_root, 160, loc=hand_world("R") + Vector((0.24, -0.38, 0.22)), rot_deg=(8, -12, 6), scale=(0.96, 1.0, 0.96), interp="CONSTANT")

    # Lock ChipMountain_2000 cleanly at top mouth of ChipsBag
    kf_visibility(mtn_2000, 44, True)
    for f in range(44, 160, 2):
        scene.frame_set(f)
        bp = bag_root.location.copy()
        if f <= 52:
            t = smoothstep((f - 44) / 8.0)
            s = 0.22 + 0.72 * t
            dz = 0.24 + 0.24 * t
            rot = (4 * t, 0, 18 * t)
        elif f <= 58:
            t = smoothstep((f - 52) / 6.0)
            s = 0.94 - 0.10 * t
            dz = 0.48 - 0.04 * t
            rot = (4 - 2 * t, 0, 18 + 4 * t)
        elif f <= 74:
            t = smoothstep((f - 58) / 16.0)
            s = 0.84
            dz = 0.44
            rot = lerp_rot((2, 0, 22), (8, -12, 26), t)
        else:
            s = 0.84
            dz = 0.44
            rot = (8, -12, 26)
        kf_obj(mtn_2000, f, loc=bp + Vector((0.0, -0.02, dz)), rot_deg=rot, scale=(s, s, s), interp="LINEAR")
    kf_visibility(mtn_2000, 161, False)

    # Act 1 HUGE 2000 Chip: Presented on L-hand -> Clean visible bite at F96!
    kf_visibility(chip_2000, 70, True)
    for f in range(70, 97, 2):
        scene.frame_set(f)
        hl = hand_world("L")
        if f <= 86:
            off = Vector((0.12, -0.08, 0.54))
            rot = (26, -12, 10)
            sc = (1.0, 1.0, 1.0)
        else:
            t = smoothstep((f - 86) / 10.0)
            off = lerp_vec((0.12, -0.08, 0.54), (-0.12, -0.02, 0.62), t)
            rot = lerp_rot((26, -12, 10), (55, -10, 8), t)
            sc = (1.0, 1.0, 1.0)
        kf_obj(chip_2000, f, loc=hl + off, rot_deg=rot, scale=sc, interp="LINEAR")
    kf_visibility(chip_2000, 98, False)

    # --- ACT 2 BAG, WISPY AIR PUFF & MODEST 2026 CHIP (F161..F320) ---
    bake_bag_seg(161, 193, (0.56, -0.34, 0.24), (0.48, -0.34, 0.24), (6, 0, 0),   (6, 0, 0),   (1.04, 1.24, 1.0), (0.94, 0.80, 1.0), mode="R")
    bake_bag_seg(193, 236, None,                (0.32, -0.38, 0.24), (6, 0, 0),   (8, -14, 6), (0.94, 0.80, 1.0), (0.92, 0.78, 1.0), mode="R")
    bake_bag_seg(236, 319, None,                (0.32, -0.38, 0.24), (8, -14, 6), (8, -14, 6), (0.92, 0.78, 1.0), (0.92, 0.78, 1.0), mode="R", step=4)
    scene.frame_set(320)
    kf_obj(bag_root, 320, loc=hand_world("R") + Vector((0.32, -0.38, 0.24)), rot_deg=(8, -14, 6), scale=(0.92, 0.78, 1.0), interp="CONSTANT")

    # Translucent side-sweeping puff of air at F194..F210 (ZERO overlap with eyes/mouth!)
    kf_visibility(air_puff, 194, True)
    scene.frame_set(194)
    bp194 = bag_root.location.copy()
    kf_obj(air_puff, 194, loc=bp194 + Vector((0, 0.08, 0.56)), scale=(0.45, 0.45, 0.45))
    kf_obj(air_puff, 206, loc=bp194 + Vector((0, 0.08, 0.72)), scale=(0.88, 0.88, 0.88))
    kf_visibility(air_puff, 210, False)

    # Act 2 Modest 2026 Chip on raised L-hand -> Clean visible bite at F281!
    kf_visibility(chip_2026, 232, True)
    for f in range(232, 281, 2):
        scene.frame_set(f)
        hl = hand_world("L")
        if f <= 268:
            off = Vector((0.12, -0.08, 0.50))
            rot = lerp_rot((22, -8, 10), (28, 10, -8), max(0.0, (f - 236) / 32.0))
        else:
            t = smoothstep((f - 268) / 12.0)
            off = lerp_vec((0.12, -0.08, 0.50), (-0.12, -0.02, 0.62), t)
            rot = lerp_rot((28, 10, -8), (58, -8, 6), t)
        kf_obj(chip_2026, f, loc=hl + off, rot_deg=rot, scale=(1.0, 1.0, 1.0), interp="LINEAR")
    kf_visibility(chip_2026, 282, False)

    # --- ACT 3 GIANT BALLOON BAG -> MASSIVE SIDE-SWEEPING AIR BLAST -> ELEVATED FLAT UPSIDE-DOWN BAG -> TINY CRUMB! ---
    bake_bag_seg(321, 355, (0.0, -0.40, 0.28),  (0.0, -0.40, 0.28),   (4, 0, 0),    (4, 0, 0),     (1.06, 1.06, 1.04), (1.14, 1.14, 1.08), mode="MID")
    bake_bag_seg(355, 360, None,                (0.46, -0.38, 0.22),  (4, 0, 0),    (8, -8, 4),    (0.92, 0.28, 0.92), (0.86, 0.24, 0.88), mode="R", step=1)
    # Elevated flat empty bag held cleanly ABOVE tabletop & LEFT of face!
    bake_bag_seg(360, 376, None,                (-0.10, -0.44, 0.06), (8, -8, 4),   (170, 28, -12),(0.86, 0.24, 0.88), (0.86, 0.24, 0.88), mode="R")
    bake_bag_seg(376, 382, None,                (-0.10, -0.44, 0.06), (170, 28, -12),(170, 36, -12),(0.86, 0.24, 0.88),(0.86, 0.24, 0.88), mode="R", step=1)
    bake_bag_seg(382, 388, None,                (-0.10, -0.44, 0.06), (170, 36, -12),(170, 24, -12),(0.86, 0.24, 0.88),(0.86, 0.24, 0.88), mode="R", step=1)
    bake_bag_seg(388, 398, None,                (-0.12, -0.44, 0.04), (170, 24, -12),(170, 28, -12),(0.86, 0.24, 0.88),(0.86, 0.24, 0.88), mode="R", step=2)
    bake_bag_seg(398, 480, None,                (-0.12, -0.44, 0.04), (170, 28, -12),(170, 28, -12),(0.86, 0.24, 0.88),(0.86, 0.24, 0.88), mode="R", step=6)

    # MASSIVE SIDE-SWEEPING TRANSLUCENT AIR BLAST AT F356..F372 (100% CLEAR SCREAMING FACE!)
    kf_visibility(air_puff, 356, True)
    scene.frame_set(356)
    bp356 = bag_root.location.copy()
    kf_obj(air_puff, 356, loc=bp356 + Vector((0, 0.10, 0.56)), scale=(0.65, 0.65, 0.65))
    kf_obj(air_puff, 364, loc=bp356 + Vector((0, 0.14, 0.72)), scale=(1.30, 1.30, 1.30))
    kf_visibility(air_puff, 372, False)

    # ONE TRULY TINY PATHETIC DARK-TOASTED CRUMB SPECK ON BRIGHT YELLOW HAND!
    kf_visibility(crumb_2050, 386, True)
    scene.frame_set(386)
    hl386 = hand_world("L")
    kf_obj(crumb_2050, 386, loc=hl386 + Vector((-0.24, -0.26, 0.86)), rot_deg=(40, 20, 0))
    scene.frame_set(394)
    hl394 = hand_world("L")
    kf_obj(crumb_2050, 394, loc=hl394 + Vector((0.18, -0.18, 0.635)), rot_deg=(12, -4, 15))
    scene.frame_set(480)
    hl480 = hand_world("L")
    kf_obj(crumb_2050, 480, loc=hl480 + Vector((0.18, -0.18, 0.635)), rot_deg=(12, -4, 15))

    scene.frame_set(1)
    os.makedirs(SCENE_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved QA-polished v2 Pilot Short #2 Blender scene: {BLEND_PATH}")


def run_post(raw_dir: str, out_mp4: str, watermark: str = "bloxbluh"):
    import post_and_audio as pa
    comp_dir = raw_dir.rstrip("/") + "_comp"
    pa.composite_overlays_on_sequence(raw_dir, comp_dir, TOTAL_FRAMES, TITLE_SEGMENTS, watermark=watermark)
    pa.encode_mp4(comp_dir, AUDIO_WAV, out_mp4, fps=FPS)


if __name__ == "__main__":
    argv = sys.argv
    if "--prep" in argv:
        run_prep()
    elif "--build-blend" in argv:
        build_blend()
    elif "--post" in argv:
        idx = argv.index("--post")
        run_post(argv[idx + 1], argv[idx + 2], argv[idx + 3] if len(argv) > idx + 3 else "bloxbluh")
    else:
        print("Specify --prep, --build-blend, or --post <raw_dir> <out_mp4> [watermark]")
