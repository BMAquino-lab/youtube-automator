#!/usr/bin/env python3
"""Episode #3 (16s, 480 frames @ 30fps): 'Burger 2000 vs 2026 vs 2050'.

Built on the capybluh-roblox-shorts skill pipeline (LookDev v7b + 2-Pass Mathematical Hand-World Baking):
- ACT 1 (2000, white): Flips open crimson-red BURGER DELUXE clamshell box -> TOWERING TRIPLE CHEESEBURGER
  springs up tall! Shocked bug-eyes -> lifts giant triple burger -> blissful puffy-cheek )m( chomping!
- ACT 2 (2026, white): Flips open 2026 red clamshell box -> peers suspiciously down inside -> pulls out
  one sad squashed pancake-flat mini burger -> iconic skeptical raised-eyebrow side-eye -> reluctant meh chew!
- ACT 3 (2050, RED!): Comically GIANT luxury closed red burger box -> flips lid wide open (EMPTY!) ->
  flips huge empty box upside-down & double-shakes over flat yellow hand -> ONE SINGLE ROASTED SESAME SEED
  drops onto palm -> BGM CUTS DEAD + VINE BOOM #1 -> twitching crazy-eye double-take -> VINE BOOM #2 4th-wall stare!
"""
import math
import os
import sys

STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, STUDIO_DIR)
from paths import WORK_DIR as BASE_DIR
SCENE_DIR = os.path.join(BASE_DIR, "scenes")
FACE_DIR = os.path.join(SCENE_DIR, "burger_faces")
AUDIO_WAV = os.path.join(BASE_DIR, "assets/audio/burger_master.wav")
BLEND_PATH = os.path.join(SCENE_DIR, "burger_2000_2026_2050.blend")
TOTAL_FRAMES = 480
FPS = 30

TITLE_SEGMENTS = [
    {"start": 1,   "end": 160, "text": "2000", "color": (255, 255, 255), "font_scale": 1.12},
    {"start": 161, "end": 320, "text": "2026", "color": (255, 255, 255), "font_scale": 1.12},
    {"start": 321, "end": 480, "text": "2050", "color": (232, 26, 26),   "font_scale": 1.12},
]


def run_prep():
    """Generate burger box texture, 480 30fps cartoon face frames, and mastered 16.0s Foley/BGM audio."""
    from face_engine import render_face_sequence
    import post_and_audio as pa
    from props_burger import gen_burger_box_texture

    gen_burger_box_texture()

    face_kfs = [
        # --- ACT 1: 2000 (F1..F160) ---
        (1,   "excited_open",    {"look_x": 0.0,  "look_y": 0.16}),
        (24,  "happy_squint",    {"look_x": 0.0,  "look_y": 0.14, "trans_frames": 6}),
        # Lid pops open -> TOWERING TRIPLE DELUXE BURGER ERUPTS UPWARD!
        (42,  "shocked_huge",    {"look_x": 0.0,  "look_y": 0.14, "trans_frames": 4}),
        (68,  "shocked_huge",    {"look_x": 0.34, "look_y": 0.00, "eye_l_scale": 1.42, "eye_r_scale": 1.28, "trans_frames": 10}),
        (86,  "shocked_huge",    {"look_x": 0.36, "look_y": -0.02, "eye_l_scale": 1.44, "eye_r_scale": 1.28, "trans_frames": 10}),
        # Blissful chomp & puffy-cheek )m( chew!
        (93,  "bliss_eat",       {"trans_frames": 4}),
        (108, "chew_happy",      {"trans_frames": 4}),
        (160, "chew_happy",      {"trans_frames": 6}),

        # --- ACT 2: 2026 (F161..F320) ---
        (161, "curious_cat",     {"snap": True, "look_x": 0.0, "look_y": 0.14}),
        (190, "pour_tiny_o",     {"look_x": 0.0,  "look_y": 0.22, "trans_frames": 6}),
        # Peers suspiciously down inside the box looking for the burger!
        (206, "suspicious",      {"look_x": 0.0,  "look_y": 0.32, "trans_frames": 6}),
        # Lifts sad flat mini-burger -> iconic raised-eyebrow side-eye!
        (234, "skeptical_brow",  {"look_x": 0.68, "look_y": 0.04, "trans_frames": 6}),
        (270, "skeptical_brow",  {"look_x": 0.72, "look_y": 0.08, "brow_r_y": -0.48, "trans_frames": 14}),
        # Reluctant bite & meh chew
        (279, "chew_meh",        {"mouth_style": "hollow_o", "mouth_open": 0.80, "trans_frames": 4}),
        (286, "chew_meh",        {"trans_frames": 4}),
        (320, "chew_meh",        {"trans_frames": 6}),

        # --- ACT 3: 2050 (F321..F480) ---
        (321, "neutral_roblox",  {"snap": True, "look_x": 0.0, "look_y": 0.14}),
        (342, "excited_open",    {"look_x": 0.0,  "look_y": 0.16, "trans_frames": 8}),  # excited by HUGE luxury box!
        # Opens giant box -> COMPLETELY EMPTY!!
        (356, "pour_tiny_o",     {"look_x": 0.0,  "look_y": 0.26, "mouth_open": 0.62, "trans_frames": 5}),
        # Flips empty box upside-down & shakes!
        (374, "suspicious",      {"look_x": 0.14, "look_y": 0.26, "trans_frames": 6}),
        (391, "pour_tiny_o",     {"look_x": 0.18, "look_y": 0.32, "mouth_open": 0.45, "trans_frames": 5}),
        # ONE SINGLE SESAME SEED LANDS -> MUSIC CUTS + VINE BOOM + CRAZY DISBELIEF!!
        (398, "crazy_disbelief", {"snap": True, "look_x": 0.18, "look_y": 0.34, "jitter_amp": 1.4}),
        (430, "crazy_disbelief", {"look_x": -0.40, "look_y": -0.22, "jitter_amp": 1.6, "trans_frames": 5}),
        (446, "crazy_disbelief", {"look_x": 0.18,  "look_y": 0.34,  "jitter_amp": 1.8, "trans_frames": 4}),
        (458, "crazy_disbelief", {"look_x": 0.0,   "look_y": 0.0,   "eye_l_scale": 1.40, "jitter_amp": 2.1, "trans_frames": 5}),
        (480, "crazy_disbelief", {"look_x": 0.0,   "look_y": 0.0,   "eye_l_scale": 1.44, "jitter_amp": 2.3, "trans_frames": 10}),
    ]

    render_face_sequence(
        face_kfs,
        total_frames=TOTAL_FRAMES,
        out_dir=FACE_DIR,
        out_size=768,
        blink_frames=[174, 210, 334],
        chew_speed=0.74,
    )

    events = [
        # ACT 1: 2000
        (0.16, pa.sfx_wrapper_crinkle(0.45, seed=71), 0.72),
        (0.95, pa.sfx_whoosh(0.20, seed=72), 0.80),          # clamshell lid flips open!
        (1.38, pa.sfx_cartoon_pop(210, 920, 0.15), 0.94),    # towering triple burger springs up!
        (1.50, pa.sfx_sparkle_wow(0.95), 0.95),              # magical sparkle reveal!
        (3.22, pa.sfx_cookie_crunch(0.26, seed=73), 0.96),   # juicy big bite!
        (3.64, pa.sfx_chew_nom(215, 0.16, seed=74), 0.74),
        (3.94, pa.sfx_chew_nom(230, 0.16, seed=75), 0.74),
        (4.24, pa.sfx_chew_nom(206, 0.16, seed=76), 0.74),
        (4.54, pa.sfx_chew_nom(228, 0.16, seed=77), 0.74),
        (4.84, pa.sfx_chew_nom(214, 0.16, seed=78), 0.68),

        # CUT -> ACT 2: 2026
        (5.30, pa.sfx_whoosh(0.22, seed=80), 0.84),
        (5.68, pa.sfx_wrapper_crinkle(0.40, seed=81), 0.68),
        (6.38, pa.sfx_whoosh(0.18, seed=82), 0.76),          # 2026 lid flips open!
        (7.80, pa.sfx_skeptical_uh(0.42), 0.88),             # skeptical huh? at flat mini burger!
        (9.36, pa.sfx_cookie_crunch(0.20, seed=84), 0.84),
        (9.74, pa.sfx_chew_nom(174, 0.16, seed=85), 0.62),
        (10.08, pa.sfx_chew_nom(168, 0.16, seed=86), 0.60),
        (10.40, pa.sfx_chew_nom(172, 0.16, seed=87), 0.56),

        # CUT -> ACT 3: 2050
        (10.64, pa.sfx_whoosh(0.24, seed=90), 0.86),
        (11.12, pa.sfx_wrapper_crinkle(0.42, seed=91), 0.70),
        (11.84, pa.sfx_whoosh(0.26, seed=92), 0.86),         # giant 2050 box flips open (EMPTY!)
        (12.60, pa.sfx_wrapper_crinkle(0.32, seed=93), 0.68),# empty box upside-down shake!
        (12.92, pa.sfx_cartoon_pop(580, 1340, 0.08), 0.74),  # tiny high-pitched single sesame seed blip!
        (13.26, pa.sfx_vine_boom(1.65), 1.00),               # BGM CUTS DEAD -> MASSIVE VINE BOOM #1!!
        (14.34, pa.sfx_eye_twitch_click(0.08), 0.80),
        (14.86, pa.sfx_eye_twitch_click(0.08), 0.82),
        (15.24, pa.sfx_vine_boom(0.85), 0.82),               # FINAL VINE BOOM #2 ON 4TH-WALL STARE!!
    ]
    pa.mix_and_save_wav(TOTAL_FRAMES / FPS, events, AUDIO_WAV, bgm_mute_sec=13.24)


def build_blend():
    """Construct complete animated 480-frame Blender scene calibrated 1:1 to LookDev v7b."""
    import bpy
    from mathutils import Vector
    from rig_noob import build_roblox_noob
    from env_living_room import build_living_room
    from props_burger import create_burger_box, create_burger, create_single_sesame_seed_2050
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

    box_dict = create_burger_box("BurgerBox")
    box = box_dict["root"]
    lid = box_dict["lid_hinge"]

    b_2000 = create_burger("Burger_2000", variant="2000")
    b_2026 = create_burger("Burger_2026", variant="2026")
    seed_2050 = create_single_sesame_seed_2050("SesameSeed_2050")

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
    # Pulled back ~8-10% (Y=-9.18..-8.88, lens=42.8..43.4, rot_x=82.8) so BOTH elbows stay 100% inside 9:16 borders
    # while preserving exact ~27-28% foreground oak wood table & ~12% right Venetian blinds sliver!
    kf_cam(cam, 1,   loc=(0.04, -9.18, 5.44), rot_deg=(82.8, 0, 0), lens=42.8)
    kf_cam(cam, 40,  loc=(0.04, -9.04, 5.41), rot_deg=(82.8, 0, 0), lens=43.1)
    kf_cam(cam, 50,  loc=(0.04, -8.88, 5.38), rot_deg=(82.8, 0, 0), lens=43.4)
    add_cam_shake(cam, 45, 55, (0.04, -8.88, 5.38), (82.8, 0, 0), amp_loc=0.045, amp_rot=0.55)
    kf_cam(cam, 159, loc=(0.04, -8.94, 5.39), rot_deg=(82.8, 0, 0), lens=43.3)

    kf_bone(arm, "Torso", 1, rot_deg=(4, 0, 0))
    kf_bone(arm, "Head",  1, rot_deg=(6, -3, 0))
    set_hands(1,  (-0.74, -1.32, 3.04), (0.74, -1.32, 3.04), r_pole=(-1.90, -0.15, 2.90), l_pole=(1.90, -0.15, 2.90))

    # F26..F38: L-hand physically touches outer-right lid rim and flips clamshell lid wide open!
    set_hands(26, (-0.74, -1.32, 3.04), (0.74, -1.40, 3.12), r_pole=(-1.90, -0.15, 2.90), l_pole=(1.92, -0.10, 3.00))
    set_hands(32, (-0.76, -1.26, 3.04), (0.74, -1.26, 3.44), r_pole=(-1.90, -0.05, 2.92), l_pole=(1.96,  0.00, 3.25))
    set_hands(38, (-0.82, -1.20, 3.05), (0.78, -1.16, 3.66), r_pole=(-1.90,  0.10, 2.92), l_pole=(2.00,  0.10, 3.40))

    # F48: Shocked recoil as TOWERING TRIPLE BURGER springs tall inside wide-open centered box!
    kf_bone(arm, "Torso", 48, rot_deg=(-5, 0, 0))
    kf_bone(arm, "Head",  48, rot_deg=(-8, 0, 0), scale=(1.06, 1.06, 1.08))
    kf_bone(arm, "Head",  58, rot_deg=(-6, -3, -6), scale=(1.0, 1.0, 1.0))
    set_hands(48, (-0.92, -1.08, 3.06), (0.88, -1.10, 3.24), r_pole=(-1.90, 0.28, 2.90), l_pole=(1.96, 0.22, 3.08))

    # F68..F86: Proudly holds GIANT TRIPLE BURGER on L-hand, R-hand resting cleanly LEFT of centered open box!
    kf_bone(arm, "Torso", 68, rot_deg=(-4, 2, -2))
    kf_bone(arm, "Head",  68, rot_deg=(-6, -5, -12))
    set_hands(68, (-0.90, -1.06, 3.04), (0.72, -1.24, 3.52), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.88, -0.05, 3.00))
    set_hands(86, (-0.90, -1.06, 3.04), (0.70, -1.24, 3.54), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.88, -0.05, 3.00))

    # F96: Smooth crease-free ~75° feeding elbow offset lower & screen-right; Head turns right so BOTH eyes & mouth stay 100% CLEAR!
    set_hands(96, (-0.90, -1.06, 3.04), (0.58, -1.34, 3.36), r_pole=(-1.88, 0.35, 2.86), l_pole=(2.02, -0.15, 2.92))
    kf_bone(arm, "Torso", 96, rot_deg=(5, 2, -4))
    kf_bone(arm, "Head",  96, rot_deg=(10, -6, -18), scale=(1.05, 1.05, 0.95))

    # F112..F159: Joyful puffy-cheek )m( chewing — both hands cleanly framing centered open box (ZERO overlap, elbows in-frame!)
    set_hands(112, (-0.90, -1.06, 3.04), (0.88, -1.06, 3.04), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.92, 0.35, 2.86))
    set_hands(159, (-0.90, -1.06, 3.04), (0.88, -1.06, 3.04), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.92, 0.35, 2.86))
    add_chew_head_bob(arm, 110, 156, base_head_rot=(2, 0, 0), base_torso_rot=(3, 0, 0), freq=0.74, amp_pitch=5.0, amp_scale=0.05)

    # --- HARD CUT -> ACT 2: 2026 (F161..F320) ---
    kf_cam(cam, 160, loc=(0.04, -8.94, 5.39), rot_deg=(82.8, 0, 0), lens=43.3, interp="CONSTANT")
    kf_cam(cam, 161, loc=(0.04, -9.18, 5.44), rot_deg=(82.8, 0, 0), lens=42.8)
    kf_cam(cam, 236, loc=(0.04, -8.90, 5.38), rot_deg=(82.8, 0, 0), lens=43.4)
    kf_cam(cam, 319, loc=(0.04, -8.92, 5.38), rot_deg=(82.8, 0, 0), lens=43.4)

    kf_bone(arm, "Torso", 160, rot_deg=(3, 0, 0), interp="CONSTANT")
    kf_bone(arm, "Head",  160, rot_deg=(2, 0, 0), scale=(1, 1, 1), interp="CONSTANT")
    kf_bone(arm, "Torso", 161, rot_deg=(4, 0, 0))
    kf_bone(arm, "Head",  161, rot_deg=(7, 0, 0), scale=(1, 1, 1))
    set_hands(160, (-0.90, -1.06, 3.04), (0.88, -1.06, 3.04), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.92, 0.35, 2.86), interp="CONSTANT")
    set_hands(161, (-0.74, -1.32, 3.04), (0.74, -1.32, 3.04), r_pole=(-1.90, -0.15, 2.90), l_pole=(1.90, -0.15, 2.90))

    # F189..F214: L-hand physically lifts 2026 box lid open -> leans forward peering down suspiciously!
    set_hands(189, (-0.74, -1.32, 3.04), (0.74, -1.40, 3.12), r_pole=(-1.90, -0.15, 2.90), l_pole=(1.92, -0.10, 3.00))
    set_hands(196, (-0.78, -1.24, 3.04), (0.74, -1.26, 3.44), r_pole=(-1.90, -0.05, 2.92), l_pole=(1.96,  0.00, 3.25))
    set_hands(202, (-0.84, -1.16, 3.04), (0.78, -1.16, 3.64), r_pole=(-1.90,  0.10, 2.92), l_pole=(2.00,  0.10, 3.38))
    set_hands(208, (-0.88, -1.10, 3.04), (0.86, -1.12, 3.18), r_pole=(-1.88,  0.25, 2.88), l_pole=(1.96,  0.20, 3.02))
    kf_bone(arm, "Torso", 210, rot_deg=(9, 0, 0))
    kf_bone(arm, "Head",  210, rot_deg=(16, 0, 0))

    # F236..F268: Lifts out SAD FLAT MINI 2026 BURGER -> skeptical raised-eyebrow side-eye (centered box stays put!)
    kf_bone(arm, "Torso", 236, rot_deg=(2, 2, -2))
    kf_bone(arm, "Head",  236, rot_deg=(3, -6, -12))
    set_hands(236, (-0.90, -1.06, 3.04), (0.70, -1.24, 3.60), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.82, -0.15, 2.95))
    kf_bone(arm, "Head",  268, rot_deg=(5, 5, -14))
    set_hands(268, (-0.90, -1.06, 3.04), (0.68, -1.24, 3.58), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.82, -0.15, 2.95))

    # F281..F319: Crease-free reluctant mini-burger bite (100% unobstructed face!) -> grumpy meh chew!
    kf_bone(arm, "Torso", 281, rot_deg=(5, 2, -4))
    kf_bone(arm, "Head",  281, rot_deg=(10, -5, -16))
    set_hands(281, (-0.90, -1.06, 3.04), (0.54, -1.28, 3.42), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.92, -0.10, 2.92))
    set_hands(296, (-0.90, -1.06, 3.04), (0.86, -1.06, 3.04), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.86, 0.35, 2.86))
    set_hands(319, (-0.90, -1.06, 3.04), (0.86, -1.06, 3.04), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.86, 0.35, 2.86))
    add_chew_head_bob(arm, 286, 316, base_head_rot=(4, 0, 0), base_torso_rot=(3, 0, 0), freq=0.58, amp_pitch=3.2, amp_scale=0.03)

    # --- HARD CUT -> ACT 3: 2050 (F321..F480) ---
    kf_cam(cam, 320, loc=(0.04, -8.92, 5.38), rot_deg=(82.8, 0, 0), lens=43.4, interp="CONSTANT")
    kf_cam(cam, 321, loc=(0.04, -9.24, 5.45), rot_deg=(82.8, 0, 0), lens=42.6)
    kf_cam(cam, 355, loc=(0.04, -9.14, 5.43), rot_deg=(82.8, 0, 0), lens=42.8)
    kf_cam(cam, 392, loc=(0.04, -8.96, 5.40), rot_deg=(82.8, 0, 0), lens=43.2)
    # VINE BOOM PUNCH-IN AT F398 (stays comfortably wide so BOTH elbows & empty open box stay 100% in-frame!)
    kf_cam(cam, 398, loc=(0.04, -8.82, 5.37), rot_deg=(82.6, 0, 0), lens=43.6)
    add_cam_shake(cam, 399, 411, (0.04, -8.82, 5.37), (82.6, 0, 0), amp_loc=0.052, amp_rot=0.68)
    kf_cam(cam, 456, loc=(0.04, -8.76, 5.36), rot_deg=(82.6, 0, 0), lens=43.8)
    kf_cam(cam, 480, loc=(0.04, -8.66, 5.34), rot_deg=(82.5, 0, 0), lens=44.1)

    kf_bone(arm, "Torso", 320, rot_deg=(3, 0, 0), interp="CONSTANT")
    kf_bone(arm, "Head",  320, rot_deg=(4, 0, 0), scale=(1, 1, 1), interp="CONSTANT")
    kf_bone(arm, "Torso", 321, rot_deg=(3, 0, 0))
    kf_bone(arm, "Head",  321, rot_deg=(4, 0, 0), scale=(1, 1, 1))
    set_hands(320, (-0.90, -1.06, 3.04), (0.86, -1.06, 3.04), r_pole=(-1.88, 0.35, 2.86), l_pole=(1.86, 0.35, 2.86), interp="CONSTANT")
    # Wide clear grip hugging OUTER walls of COMICALLY GIANT LUXURY 2050 BURGER BOX (ZERO clipping, elbows in-frame!)
    set_hands(321, (-0.86, -1.26, 3.10), (0.86, -1.26, 3.10), r_pole=(-1.90, 0.15, 2.95), l_pole=(1.90, 0.15, 2.95))

    # F352..F364: L-hand lifts outer-right rim of giant lid wide open -> COMPLETELY EMPTY! ZERO hand/lid clipping!
    set_hands(352, (-0.88, -1.22, 3.08), (0.84, -1.32, 3.22), r_pole=(-1.90, 0.20, 2.94), l_pole=(1.84, 0.10, 3.00))
    set_hands(358, (-0.90, -1.16, 3.06), (0.84, -1.20, 3.50), r_pole=(-1.88, 0.25, 2.92), l_pole=(1.82, 0.05, 3.12))
    set_hands(364, (-0.90, -1.16, 3.06), (0.86, -1.14, 3.62), r_pole=(-1.88, 0.25, 2.92), l_pole=(1.84, 0.08, 3.18))
    kf_bone(arm, "Torso", 360, rot_deg=(-2, 0, 0))
    kf_bone(arm, "Head",  360, rot_deg=(2, 0, 0))

    # F374..F392: Lifts WIDE-OPEN EMPTY BOX high on screen-left (ArmR cleanly BEHIND box, ZERO poke-through!),
    # tilted diagonally down-right toward wide sunlit flat horizontal yellow L-palm!
    kf_bone(arm, "Torso", 374, rot_deg=(5, -3, 2))
    set_hands(374, (-0.62, -1.04, 3.84), (0.38, -1.42, 3.04), r_pole=(-1.56, 0.25, 3.74), l_pole=(2.65, -0.50, 2.72))
    set_hands(381, (-0.56, -1.04, 3.96), (0.38, -1.42, 3.04), r_pole=(-1.52, 0.25, 3.88), l_pole=(2.65, -0.50, 2.72))
    set_hands(388, (-0.64, -1.04, 3.72), (0.38, -1.42, 3.04), r_pole=(-1.56, 0.25, 3.64), l_pole=(2.65, -0.50, 2.72))

    # F398..F480: VINE BOOM CRAZY-EYE DISBELIEF DOUBLE-TAKE + 4TH-WALL STARE!
    # Wide-open hollow empty box & BOTH elbows 100% INSIDE frame borders; wide flat sunny palm holding lone sesame seed!
    set_hands(398, (-0.62, -1.04, 3.76), (0.38, -1.42, 3.04), r_pole=(-1.48, 0.25, 3.66), l_pole=(2.65, -0.50, 2.72))
    set_hands(480, (-0.62, -1.04, 3.76), (0.38, -1.42, 3.04), r_pole=(-1.48, 0.25, 3.66), l_pole=(2.65, -0.50, 2.72))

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
    # PASS 2: HINGED LID ANIMATION + MATHEMATICAL HAND-WORLD PROP BAKING!
    # =========================================================================
    # Keep Burger_2000 visible from F1 (packed inside closed box) & Burger_2026 from F161 -> ZERO empty-box pop-in!
    kf_visibility(b_2000,    1, True)
    kf_visibility(b_2026,    1, False)
    kf_visibility(seed_2050, 1, False)

    # --- HINGED CLAMSHELL LID ROTATION (0° CLOSED -> -114°/-122°/-148° WIDE OPEN, ZERO ARM-LID OVERLAP!) ---
    kf_obj(lid, 1,   rot_deg=(0, 0, 0))
    kf_obj(lid, 26,  rot_deg=(0, 0, 0))
    kf_obj(lid, 38,  rot_deg=(-114, 0, 0))
    kf_obj(lid, 160, rot_deg=(-114, 0, 0), interp="CONSTANT")
    kf_obj(lid, 161, rot_deg=(0, 0, 0))
    kf_obj(lid, 189, rot_deg=(0, 0, 0))
    kf_obj(lid, 202, rot_deg=(-114, 0, 0))
    kf_obj(lid, 320, rot_deg=(-114, 0, 0), interp="CONSTANT")
    # Act 3 (2050): Lid opens WIDE (-122° on tabletop -> -148° WIDE OPEN continuously through F480!)
    kf_obj(lid, 321, rot_deg=(0, 0, 0))
    kf_obj(lid, 352, rot_deg=(0, 0, 0))
    kf_obj(lid, 364, rot_deg=(-122, 0, 0))
    kf_obj(lid, 374, rot_deg=(-148, 0, 0))
    kf_obj(lid, 480, rot_deg=(-148, 0, 0))

    # --- BOX LOCATION & ROTATION BAKING ---
    # Box stays CLEANLY CENTERED & FORWARD on oak tabletop (Y=-1.94 / -1.96 -> ZERO Arm-Lid BVH overlap across all 480 frames!)
    TABLE_BOX = Vector((0.04, -1.94, 2.77))
    TABLE_BOX_3 = Vector((0.04, -1.96, 2.77))

    kf_obj(box, 1,   loc=TABLE_BOX, rot_deg=(0, 0, 0), scale=(1.0, 1.0, 1.0))
    kf_obj(box, 160, loc=TABLE_BOX, rot_deg=(0, 0, 0), scale=(1.0, 1.0, 1.0), interp="CONSTANT")

    kf_obj(box, 161, loc=TABLE_BOX, rot_deg=(0, 0, 0), scale=(1.0, 1.0, 1.0))
    kf_obj(box, 320, loc=TABLE_BOX, rot_deg=(0, 0, 0), scale=(1.0, 1.0, 1.0), interp="CONSTANT")

    # Act 3 Box: COMICALLY GIANT LUXURY RED BOX on tabletop -> lifted & tilted WIDE-OPEN EMPTY toward waiting palm!
    kf_obj(box, 321, loc=TABLE_BOX_3, rot_deg=(0, 0, 0), scale=(1.18, 1.14, 1.26))
    kf_obj(box, 364, loc=TABLE_BOX_3, rot_deg=(0, 0, 0), scale=(1.18, 1.14, 1.26))

    last_box = [TABLE_BOX_3.copy()]

    def bake_box_r(f0, f1, off0, off1, rot0, rot1, sc0, sc1, step=2):
        frames = list(range(f0, f1 + 1, step))
        if frames[-1] != f1:
            frames.append(f1)
        span = max(1, f1 - f0)
        if off0 is None:
            scene.frame_set(f0)
            off0 = last_box[0] - hand_world("R")
        for f in frames:
            scene.frame_set(f)
            t = smoothstep((f - f0) / span)
            pos = hand_world("R") + lerp_vec(off0, off1, t)
            kf_obj(box, f, loc=pos, rot_deg=lerp_rot(rot0, rot1, t), scale=lerp_rot(sc0, sc1, t), interp="LINEAR")
            if f == f1:
                last_box[0] = pos.copy()

    # Smooth lift & tilt WIDE-OPEN brightly-lit cream cavity toward camera & diagonally down-right at palm:
    # rot=(96, -34, 18) + lid=-148° catches warm studio light inside cream cavity & displays open hinged lid!
    # Offset y=-0.74 keeps box 0.20+ units CLEANLY IN FRONT OF ArmR (ZERO yellow poke-through anywhere!)
    bake_box_r(364, 374, None, ( 0.02, -0.74, -0.06), (0, 0, 0),       ( 96, -34, 18), (1.18, 1.14, 1.26), (0.72, 0.72, 0.76), step=1)
    bake_box_r(374, 381, None, ( 0.06, -0.74, -0.06), ( 96, -34, 18),  (102, -38, 20), (0.72, 0.72, 0.76), (0.72, 0.72, 0.76), step=1)
    bake_box_r(381, 388, None, ( 0.00, -0.74, -0.06), (102, -38, 20),  ( 94, -32, 16), (0.72, 0.72, 0.76), (0.72, 0.72, 0.76), step=1)
    bake_box_r(388, 398, None, (-0.02, -0.74, -0.08), ( 94, -32, 16),  ( 96, -34, 18), (0.72, 0.72, 0.76), (0.72, 0.72, 0.76), step=2)
    bake_box_r(398, 480, None, (-0.02, -0.74, -0.08), ( 96, -34, 18),  ( 96, -34, 18), (0.72, 0.72, 0.76), (0.72, 0.72, 0.76), step=6)

    # --- BURGER 2000 (TOWERING TRIPLE DELUXE): Packed inside closed box F1..F26 -> Springs tall as lid opens -> Lifted -> CHOMP! ---
    kf_obj(b_2000, 1,  loc=TABLE_BOX + Vector((0, 0, 0.03)), rot_deg=(0, 0, 0),  scale=(0.76, 0.76, 0.44))
    kf_obj(b_2000, 26, loc=TABLE_BOX + Vector((0, 0, 0.03)), rot_deg=(0, 0, 0),  scale=(0.76, 0.76, 0.44))
    kf_obj(b_2000, 32, loc=TABLE_BOX + Vector((0, 0, 0.05)), rot_deg=(1, 0, 4),  scale=(0.90, 0.90, 0.76))
    kf_obj(b_2000, 44, loc=TABLE_BOX + Vector((0, 0, 0.09)), rot_deg=(4, 0, 12), scale=(1.08, 1.08, 1.18))
    kf_obj(b_2000, 52, loc=TABLE_BOX + Vector((0, 0, 0.08)), rot_deg=(2, 0, 16), scale=(1.02, 1.02, 1.06))

    # Smooth lift from centered open box onto raised L-hand (F52..F68), hold flush (F68..F86), feed cleanly beside mouth (F86..F97)!
    start_b2000 = TABLE_BOX + Vector((0, 0, 0.08))
    for f in range(54, 98, 2):
        scene.frame_set(f)
        hl = hand_world("L")
        if f <= 68:
            t = smoothstep((f - 52) / 16.0)
            target = hl + Vector((0.08, -0.06, 0.43))
            pos = start_b2000.lerp(target, t)
            rot = lerp_rot((2, 0, 16), (4, -4, 10), t)
            sc = (1.02, 1.02, 1.02)
        elif f <= 86:
            pos = hl + Vector((0.08, -0.06, 0.43))
            rot = lerp_rot((4, -4, 10), (6, -7, 16), (f - 68) / 18.0)
            sc = (1.02, 1.02, 1.02)
        else:
            t = smoothstep((f - 86) / 11.0)
            off = lerp_vec((0.08, -0.06, 0.43), (-0.02, -0.06, 0.42), t)
            pos = hl + off
            rot = lerp_rot((6, -7, 16), (12, -10, 8), t)
            s = 1.02 - 0.12 * t
            sc = (s, s, s)
        kf_obj(b_2000, f, loc=pos, rot_deg=rot, scale=sc, interp="LINEAR")
    kf_visibility(b_2000, 99, False)

    # --- BURGER 2026 (SAD FLAT MINI BURGER): Seated inside box from F161 (immediately visible over low 0.22 rim at F206!) ---
    kf_visibility(b_2026, 161, True)
    start_b2026 = TABLE_BOX + Vector((0.0, 0.05, 0.032))
    kf_obj(b_2026, 161, loc=start_b2026, rot_deg=(0, 0, 0), scale=(1.0, 1.0, 1.0))
    kf_obj(b_2026, 224, loc=start_b2026, rot_deg=(0, 0, 0), scale=(1.0, 1.0, 1.0))
    for f in range(226, 282, 2):
        scene.frame_set(f)
        hl = hand_world("L")
        if f <= 238:
            t = smoothstep((f - 224) / 14.0)
            target = hl + Vector((0.18, -0.14, 0.44))
            pos = start_b2026.lerp(target, t)
            rot = lerp_rot((0, 0, 0), (8, -4, 8), t)
        elif f <= 268:
            pos = hl + Vector((0.18, -0.14, 0.44))
            rot = lerp_rot((8, -4, 8), (12, 8, -6), (f - 238) / 30.0)
        else:
            t = smoothstep((f - 268) / 13.0)
            off = lerp_vec((0.18, -0.14, 0.44), (-0.02, -0.06, 0.43), t)
            pos = hl + off
            rot = lerp_rot((12, 8, -6), (18, -8, 6), t)
        kf_obj(b_2026, f, loc=pos, rot_deg=rot, scale=(1.0, 1.0, 1.0), interp="LINEAR")
    kf_visibility(b_2026, 283, False)

    # --- SESAME SEED 2050: Falls right out of open empty box DEAD-CENTER & 0.000mm FLUSH on sunlit flat yellow L-palm! ---
    kf_visibility(seed_2050, 386, True)
    scene.frame_set(386)
    kf_obj(seed_2050, 386, loc=Vector((-0.34, -1.68, 3.60)), rot_deg=(30, 20, 20))
    scene.frame_set(394)
    deps = bpy.context.evaluated_depsgraph_get()
    deps.update()
    hl394 = hand_world("L")
    # Place dead-center on sunlit flat palm face (like scene_chips.py MicroCrumb_2050) & snap Z 0.000mm flush onto ArmL mesh!
    seed_xy = hl394 + Vector((0.20, -0.22, 0.0))
    arm_l_obj = bpy.data.objects["Noob_ArmL"].evaluated_get(deps)
    arm_l_me = arm_l_obj.to_mesh()
    near_z = [
        (arm_l_obj.matrix_world @ v.co).z
        for v in arm_l_me.vertices
        if abs((arm_l_obj.matrix_world @ v.co).x - seed_xy.x) < 0.14
        and abs((arm_l_obj.matrix_world @ v.co).y - seed_xy.y) < 0.14
    ]
    arm_l_obj.to_mesh_clear()
    palm_z = max(near_z) if near_z else (hl394.z + 0.62)
    seed_pos = Vector((seed_xy.x, seed_xy.y, palm_z + 0.002))
    kf_obj(seed_2050, 394, loc=seed_pos, rot_deg=(10, -4, 24))
    kf_obj(seed_2050, 480, loc=seed_pos, rot_deg=(10, -4, 24))

    scene.frame_set(1)
    os.makedirs(SCENE_DIR, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved Episode #3 Blender scene: {BLEND_PATH} ({TOTAL_FRAMES} frames @ {FPS}fps)")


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
