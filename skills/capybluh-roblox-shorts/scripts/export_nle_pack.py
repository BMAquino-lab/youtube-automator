#!/usr/bin/env python3
"""Bloxbluh NLE Handoff Pack Exporter (DaVinci Resolve + CapCut) & Real-SFX Auto-Sync CLI.

Supports BOTH audio workflows from one portable command:

1. NLE Handoff Pack (Manual editing in DaVinci Resolve or CapCut):
     python3 studio/export_nle_pack.py all
     python3 studio/export_nle_pack.py oreo

   Exports into `nle_packs/<ep>/`:
     - `<ep>_VIDEO_ONLY_SILENT.mp4`   (lossless 1080x1920 30fps, zero audio tracks)
     - `<ep>_resolve_markers.edl`     (CMX 3600 color-coded DaVinci Resolve markers)
     - `<ep>_resolve_timeline.fcpxml` (1-click DaVinci Resolve FCPXML v1.9 vertical timeline)
     - `<ep>_capcut_beat_guide.mp4`   (compact 540x960 visual beat-flash guide for CapCut Track 2)
     - `<ep>_SFX_CUE_SHEET.md`        (human-readable frame/timecode table + viral SFX search ideas)
     - `<ep>_SFX_CUE_SHEET.csv`       (spreadsheet/script-friendly cue data)

2. Automated Real Viral SFX Auto-Sync (Zero NLE editing required!):
     python3 studio/export_nle_pack.py all --mix-sfx
     python3 studio/export_nle_pack.py oreo --mix-sfx --overwrite

   Reads your dropped `.mp3`/`.wav`/`.m4a`/`.ogg`/`.flac` files from `assets/custom_sfx/`,
   auto-trims leading silence, syncs every hit to exact frames, hard-cuts BGM at the punchline,
   masters to YouTube Shorts -14 LUFS (two-pass linear), and lossless-remuxes (`-c:v copy`)!
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import textwrap
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, List, Optional

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import (
    AUDIO_DIR,
    CUSTOM_SFX_DIR,
    FONT_TITLE,
    FONT_WATERMARK,
    NLE_PACKS_DIR,
    OUTPUTS_DIR,
)
import post_and_audio as pa
import sfx_library as sfxlib

FPS = 30

CATEGORY_STYLE = {
    "act": {
        "resolve_color": "ResolveColorBlue",
        "rgb": (52, 152, 245),
        "tag": "ACT / CUT",
    },
    "foley": {
        "resolve_color": "ResolveColorGreen",
        "rgb": (46, 204, 113),
        "tag": "FOLEY / EAT",
    },
    "comedy": {
        "resolve_color": "ResolveColorYellow",
        "rgb": (245, 196, 40),
        "tag": "COMEDY BEAT",
    },
    "punchline": {
        "resolve_color": "ResolveColorRed",
        "rgb": (239, 68, 68),
        "tag": "PUNCHLINE",
    },
}

VIRAL_SFX_SUGGESTIONS = {
    "bgm_start": "Fluffing a Duck / Monkeys Spinning Monkeys / Wii Shop / Sneaky Snitch",
    "bgm_cut": "HARD CUT BGM TO 100% DEAD SILENCE (no reverb tail!)",
    "crinkle": "Crisp snack wrapper / plastic bag crinkle",
    "foil_rip": "Snack bag foil tear / crisp rip open",
    "whoosh": "Fast anime whip whoosh / swish transition",
    "pop": "Cartoon cork pop / bubbly bloop pop",
    "pop_tiny": "Tiny high-pitched squeak / micro plink / mini coin",
    "sparkle": "Anime sparkle chime / heavenly choir 'Aaaah'",
    "crunch": "Minecraft eat crunch / loud crispy potato chip cronch",
    "chew": "Cartoon nom nom / Roblox nom munch",
    "skeptical": "Cartoon 'Huh?' / Bruh / Sad Trombone / Record Scratch",
    "air_blast": "Massive balloon air deflate / wind blast / reverb fart",
    "vine_boom": "Classic Vine Boom bass drop (loud & punchy!)",
    "eye_twitch": "Sharp eye-twitch snap / cartoon blink pop / woodblock tick",
}


# ==============================================================================
# CANONICAL FRAME-SYNCED CUE SHEETS FOR EPISODES 1, 2, AND 3
# ==============================================================================

EPISODE_SPECS: Dict[str, Dict] = {
    "oreo": {
        "title": "Oreo 2000 vs 2026 vs 2050",
        "video_filename": "oreo_2000_2026_2050.mp4",
        "fps": 30,
        "total_frames": 480,
        "act3_start_sec": 10.64,
        "bgm_mute_sec": 13.20,
        "cues": [
            {"time": 0.00, "slot": "bgm_start", "cat": "act", "label": "ACT 1: 2000 (BGM START)", "note": "Opening shot on 2000 Mega-Cream Oreo pack"},
            {"time": 0.15, "slot": "crinkle", "cat": "foley", "label": "2000 WRAPPER CRINKLE", "note": "Noob grabs & crinkles 2000 Oreo wrapper", "gain": 0.75, "synth_dur": 0.55, "seed": 1},
            {"time": 0.82, "slot": "foil_rip", "cat": "foley", "label": "2000 FOIL RIP", "note": "Tears open 2000 Oreo wrapper", "gain": 0.86, "synth_dur": 0.28, "seed": 2},
            {"time": 1.60, "slot": "pop", "cat": "foley", "label": "MEGA OREO POP-OUT", "note": "Thick 2000 Mega-Cream Oreo pops out of wrapper", "gain": 0.90, "synth_dur": 0.14},
            {"time": 1.96, "slot": "sparkle", "cat": "comedy", "label": "STAR-EYES SPARKLE", "note": "Noob gets starry eyes admiring giant cream layer", "gain": 0.92, "synth_dur": 0.95},
            {"time": 3.26, "slot": "crunch", "cat": "foley", "label": "BIG OREO CRUNCH", "note": "First massive crunchy bite into 2000 Oreo", "gain": 0.96, "synth_dur": 0.24, "seed": 10},
            {"time": 3.68, "slot": "chew", "cat": "foley", "label": "CHEW 1 (2000)", "note": "Happy chewing bounce #1", "gain": 0.72, "pitch": 210, "seed": 11},
            {"time": 3.98, "slot": "chew", "cat": "foley", "label": "CHEW 2 (2000)", "note": "Happy chewing bounce #2", "gain": 0.72, "pitch": 225, "seed": 12},
            {"time": 4.28, "slot": "chew", "cat": "foley", "label": "CHEW 3 (2000)", "note": "Happy chewing bounce #3", "gain": 0.72, "pitch": 202, "seed": 13},
            {"time": 4.58, "slot": "chew", "cat": "foley", "label": "CHEW 4 (2000)", "note": "Happy chewing bounce #4", "gain": 0.72, "pitch": 228, "seed": 14},
            {"time": 4.88, "slot": "chew", "cat": "foley", "label": "CHEW 5 (2000)", "note": "Happy chewing bounce #5", "gain": 0.66, "pitch": 214, "seed": 15},

            {"time": 5.30, "slot": "whoosh", "cat": "act", "label": "ACT 2: 2026 CUT WHOOSH", "note": "Title pops to 2026 (scene transition)", "gain": 0.84, "synth_dur": 0.22, "seed": 30},
            {"time": 5.68, "slot": "crinkle", "cat": "foley", "label": "2026 WRAPPER CRINKLE", "note": "Grabs thinner 2026 Oreo pack", "gain": 0.72, "synth_dur": 0.50, "seed": 3},
            {"time": 6.38, "slot": "foil_rip", "cat": "foley", "label": "2026 FOIL RIP", "note": "Tears open 2026 pack", "gain": 0.84, "synth_dur": 0.26, "seed": 4},
            {"time": 7.25, "slot": "pop", "cat": "foley", "label": "THIN OREO POP", "note": "Noticeably thinner 2026 Oreo slides out", "gain": 0.86, "synth_dur": 0.12},
            {"time": 8.00, "slot": "skeptical", "cat": "comedy", "label": "2026 SKEPTICAL HUH?", "note": "Noob squints skeptically at skimpy cream", "gain": 0.84, "synth_dur": 0.40},
            {"time": 9.35, "slot": "crunch", "cat": "foley", "label": "2026 OREO CRUNCH", "note": "Disappointed bite into thin 2026 Oreo", "gain": 0.86, "synth_dur": 0.20, "seed": 20},
            {"time": 9.72, "slot": "chew", "cat": "foley", "label": "CHEW 1 (2026)", "note": "Unimpressed chew #1", "gain": 0.62, "pitch": 175, "seed": 21},
            {"time": 10.05, "slot": "chew", "cat": "foley", "label": "CHEW 2 (2026)", "note": "Unimpressed chew #2", "gain": 0.62, "pitch": 168, "seed": 22},
            {"time": 10.38, "slot": "chew", "cat": "foley", "label": "CHEW 3 (2026)", "note": "Unimpressed chew #3", "gain": 0.58, "pitch": 172, "seed": 23},

            {"time": 10.64, "slot": "whoosh", "cat": "act", "label": "ACT 3: 2050 CUT WHOOSH", "note": "Red 2050 title pops in", "gain": 0.86, "synth_dur": 0.24, "seed": 31},
            {"time": 11.15, "slot": "crinkle", "cat": "foley", "label": "2050 WRAPPER CRINKLE", "note": "Noob picks up oversized 2050 wrapper", "gain": 0.68, "synth_dur": 0.45, "seed": 5},
            {"time": 11.92, "slot": "foil_rip", "cat": "foley", "label": "2050 FOIL RIP", "note": "Tears open 2050 wrapper", "gain": 0.80, "synth_dur": 0.25, "seed": 6},
            {"time": 12.88, "slot": "pop_tiny", "cat": "comedy", "label": "MICRO-CRUMB TINY POP", "note": "Microscopic 2050 Oreo crumb drops out", "gain": 0.72, "synth_dur": 0.08},
            {"time": 13.20, "slot": "bgm_cut", "cat": "punchline", "label": "BGM HARD CUT -> SILENCE", "note": "SLAM background music to 0% right before Vine Boom!"},
            {"time": 13.23, "slot": "vine_boom", "cat": "punchline", "label": "VINE BOOM #1 (SHOCK)", "note": "Shocked freeze on microscopic Oreo crumb!", "gain": 1.00, "synth_dur": 1.65},
            {"time": 14.33, "slot": "eye_twitch", "cat": "comedy", "label": "EYE TWITCH #1", "note": "Left eye rage-twitch #1", "gain": 0.78, "synth_dur": 0.08},
            {"time": 14.83, "slot": "eye_twitch", "cat": "comedy", "label": "EYE TWITCH #2", "note": "Left eye rage-twitch #2", "gain": 0.80, "synth_dur": 0.08},
            {"time": 15.22, "slot": "vine_boom", "cat": "punchline", "label": "VINE BOOM #2 (4TH WALL)", "note": "Final dramatic 4th-wall stare at viewer!", "gain": 0.78, "synth_dur": 0.85, "max_dur": 0.85},
        ],
    },
    "chips": {
        "title": "Chips 2000 vs 2026 vs 2050",
        "video_filename": "chips_2000_2026_2050.mp4",
        "fps": 30,
        "total_frames": 480,
        "act3_start_sec": 10.64,
        "bgm_mute_sec": 13.24,
        "cues": [
            {"time": 0.00, "slot": "bgm_start", "cat": "act", "label": "ACT 1: 2000 (BGM START)", "note": "Opening shot on overflowing 2000 potato chip bag"},
            {"time": 0.18, "slot": "crinkle", "cat": "foley", "label": "2000 BAG CRINKLE", "note": "Grabs stuffed 2000 chip bag", "gain": 0.78, "synth_dur": 0.55, "seed": 41},
            {"time": 0.95, "slot": "foil_rip", "cat": "foley", "label": "2000 BAG RIP OPEN", "note": "Pops open 2000 chip bag top", "gain": 0.88, "synth_dur": 0.28, "seed": 42},
            {"time": 1.48, "slot": "pop", "cat": "foley", "label": "OVERFLOWING CHIPS POP", "note": "Giant mound of golden chips springs out!", "gain": 0.92, "synth_dur": 0.15},
            {"time": 1.62, "slot": "sparkle", "cat": "comedy", "label": "STAR-EYES SPARKLE", "note": "Noob gets starry eyes at huge 2000 chip pile", "gain": 0.95, "synth_dur": 0.95},
            {"time": 3.22, "slot": "crunch", "cat": "foley", "label": "BIG CHIP CRUNCH", "note": "Massive crunchy bite of golden chips", "gain": 0.98, "synth_dur": 0.26, "seed": 43},
            {"time": 3.64, "slot": "chew", "cat": "foley", "label": "CHEW 1 (2000)", "note": "Happy chewing bounce #1", "gain": 0.72, "pitch": 218, "seed": 44},
            {"time": 3.94, "slot": "chew", "cat": "foley", "label": "CHEW 2 (2000)", "note": "Happy chewing bounce #2", "gain": 0.72, "pitch": 232, "seed": 45},
            {"time": 4.24, "slot": "chew", "cat": "foley", "label": "CHEW 3 (2000)", "note": "Happy chewing bounce #3", "gain": 0.72, "pitch": 208, "seed": 46},
            {"time": 4.54, "slot": "chew", "cat": "foley", "label": "CHEW 4 (2000)", "note": "Happy chewing bounce #4", "gain": 0.72, "pitch": 230, "seed": 47},
            {"time": 4.84, "slot": "chew", "cat": "foley", "label": "CHEW 5 (2000)", "note": "Happy chewing bounce #5", "gain": 0.66, "pitch": 216, "seed": 48},

            {"time": 5.30, "slot": "whoosh", "cat": "act", "label": "ACT 2: 2026 CUT WHOOSH", "note": "Title pops to 2026", "gain": 0.84, "synth_dur": 0.22, "seed": 50},
            {"time": 5.70, "slot": "crinkle", "cat": "foley", "label": "2026 BAG CRINKLE", "note": "Grabs half-air 2026 chip bag", "gain": 0.74, "synth_dur": 0.48, "seed": 51},
            {"time": 6.36, "slot": "foil_rip", "cat": "foley", "label": "2026 BAG RIP OPEN", "note": "Opens 2026 bag", "gain": 0.82, "synth_dur": 0.24, "seed": 52},
            {"time": 6.55, "slot": "air_blast", "cat": "comedy", "label": "2026 AIR PUFF", "note": "Puff of air escapes half-empty 2026 bag", "gain": 0.72, "synth_dur": 0.32, "seed": 53, "max_dur": 0.40},
            {"time": 7.80, "slot": "skeptical", "cat": "comedy", "label": "2026 SKEPTICAL HUH?", "note": "Noob squints into half-empty bag", "gain": 0.86, "synth_dur": 0.40},
            {"time": 9.38, "slot": "crunch", "cat": "foley", "label": "2026 SINGLE CHIP CRUNCH", "note": "Small bite of lonely 2026 chip", "gain": 0.85, "synth_dur": 0.20, "seed": 54},
            {"time": 9.74, "slot": "chew", "cat": "foley", "label": "CHEW 1 (2026)", "note": "Unimpressed chew #1", "gain": 0.62, "pitch": 175, "seed": 55},
            {"time": 10.08, "slot": "chew", "cat": "foley", "label": "CHEW 2 (2026)", "note": "Unimpressed chew #2", "gain": 0.60, "pitch": 168, "seed": 56},
            {"time": 10.40, "slot": "chew", "cat": "foley", "label": "CHEW 3 (2026)", "note": "Unimpressed chew #3", "gain": 0.56, "pitch": 172, "seed": 57},

            {"time": 10.64, "slot": "whoosh", "cat": "act", "label": "ACT 3: 2050 CUT WHOOSH", "note": "Red 2050 title pops in (inflated balloon bag!)", "gain": 0.86, "synth_dur": 0.24, "seed": 60},
            {"time": 11.12, "slot": "crinkle", "cat": "foley", "label": "2050 BALLOON BAG CRINKLE", "note": "Grabs hyper-inflated 2050 balloon bag", "gain": 0.74, "synth_dur": 0.48, "seed": 61},
            {"time": 11.82, "slot": "foil_rip", "cat": "foley", "label": "2050 BAG POP OPEN", "note": "Opens pressurized 2050 bag", "gain": 0.88, "synth_dur": 0.22, "seed": 62},
            {"time": 11.88, "slot": "air_blast", "cat": "comedy", "label": "MASSIVE AIR BLAST!!", "note": "Giant pressurized air cloud erupts out of 2050 bag!", "gain": 1.00, "synth_dur": 0.55, "seed": 63},
            {"time": 12.90, "slot": "pop_tiny", "cat": "comedy", "label": "MICRO CRUMB TINY POP", "note": "One tiny lone chip crumb appears", "gain": 0.72, "synth_dur": 0.08},
            {"time": 13.24, "slot": "bgm_cut", "cat": "punchline", "label": "BGM HARD CUT -> SILENCE", "note": "SLAM background music to 0% right before Vine Boom!"},
            {"time": 13.26, "slot": "vine_boom", "cat": "punchline", "label": "VINE BOOM #1 (SHOCK)", "note": "Shocked freeze staring at tiny crumb!", "gain": 1.00, "synth_dur": 1.65},
            {"time": 14.34, "slot": "eye_twitch", "cat": "comedy", "label": "EYE TWITCH #1", "note": "Left eye rage-twitch #1", "gain": 0.80, "synth_dur": 0.08},
            {"time": 14.86, "slot": "eye_twitch", "cat": "comedy", "label": "EYE TWITCH #2", "note": "Left eye rage-twitch #2", "gain": 0.82, "synth_dur": 0.08},
            {"time": 15.24, "slot": "vine_boom", "cat": "punchline", "label": "VINE BOOM #2 (4TH WALL)", "note": "Final dramatic 4th-wall stare at viewer!", "gain": 0.80, "synth_dur": 0.85, "max_dur": 0.85},
        ],
    },
    "burger": {
        "title": "Burger 2000 vs 2026 vs 2050",
        "video_filename": "burger_2000_2026_2050.mp4",
        "fps": 30,
        "total_frames": 480,
        "act3_start_sec": 10.64,
        "bgm_mute_sec": 13.24,
        "cues": [
            {"time": 0.00, "slot": "bgm_start", "cat": "act", "label": "ACT 1: 2000 (BGM START)", "note": "Opening shot on classic 2000 red burger clamshell box"},
            {"time": 0.16, "slot": "crinkle", "cat": "foley", "label": "2000 BOX GRAB / TAP", "note": "Noob reaches for & taps 2000 burger clamshell", "gain": 0.72, "synth_dur": 0.45, "seed": 71},
            {"time": 0.95, "slot": "whoosh", "cat": "foley", "label": "2000 LID FLIPS OPEN", "note": "Clamshell lid swings open fast", "gain": 0.80, "synth_dur": 0.20, "seed": 72},
            {"time": 1.38, "slot": "pop", "cat": "foley", "label": "TRIPLE BURGER POP-UP", "note": "Towering 2000 triple cheeseburger springs up!", "gain": 0.94, "synth_dur": 0.15},
            {"time": 1.50, "slot": "sparkle", "cat": "comedy", "label": "STAR-EYES SPARKLE", "note": "Noob gets starry eyes admiring triple burger", "gain": 0.95, "synth_dur": 0.95},
            {"time": 3.22, "slot": "crunch", "cat": "foley", "label": "BIG JUICY BURGER BITE", "note": "Massive first chomp into towering 2000 burger", "gain": 0.96, "synth_dur": 0.26, "seed": 73},
            {"time": 3.64, "slot": "chew", "cat": "foley", "label": "CHEW 1 (2000)", "note": "Happy chewing bounce #1", "gain": 0.74, "pitch": 215, "seed": 74},
            {"time": 3.94, "slot": "chew", "cat": "foley", "label": "CHEW 2 (2000)", "note": "Happy chewing bounce #2", "gain": 0.74, "pitch": 230, "seed": 75},
            {"time": 4.24, "slot": "chew", "cat": "foley", "label": "CHEW 3 (2000)", "note": "Happy chewing bounce #3", "gain": 0.74, "pitch": 206, "seed": 76},
            {"time": 4.54, "slot": "chew", "cat": "foley", "label": "CHEW 4 (2000)", "note": "Happy chewing bounce #4", "gain": 0.74, "pitch": 228, "seed": 77},
            {"time": 4.84, "slot": "chew", "cat": "foley", "label": "CHEW 5 (2000)", "note": "Happy chewing bounce #5", "gain": 0.68, "pitch": 214, "seed": 78},

            {"time": 5.30, "slot": "whoosh", "cat": "act", "label": "ACT 2: 2026 CUT WHOOSH", "note": "Title pops to 2026", "gain": 0.84, "synth_dur": 0.22, "seed": 80},
            {"time": 5.68, "slot": "crinkle", "cat": "foley", "label": "2026 BOX GRAB", "note": "Noob grabs 2026 clamshell box", "gain": 0.68, "synth_dur": 0.40, "seed": 81},
            {"time": 6.38, "slot": "whoosh", "cat": "foley", "label": "2026 LID FLIPS OPEN", "note": "2026 lid opens revealing flat mini burger", "gain": 0.76, "synth_dur": 0.18, "seed": 82},
            {"time": 7.80, "slot": "skeptical", "cat": "comedy", "label": "2026 SKEPTICAL HUH?", "note": "Noob squints unimpressed at flat mini slider", "gain": 0.88, "synth_dur": 0.42},
            {"time": 9.36, "slot": "crunch", "cat": "foley", "label": "2026 MINI BURGER BITE", "note": "Small disappointed bite", "gain": 0.84, "synth_dur": 0.20, "seed": 84},
            {"time": 9.74, "slot": "chew", "cat": "foley", "label": "CHEW 1 (2026)", "note": "Unimpressed chew #1", "gain": 0.62, "pitch": 174, "seed": 85},
            {"time": 10.08, "slot": "chew", "cat": "foley", "label": "CHEW 2 (2026)", "note": "Unimpressed chew #2", "gain": 0.60, "pitch": 168, "seed": 86},
            {"time": 10.40, "slot": "chew", "cat": "foley", "label": "CHEW 3 (2026)", "note": "Unimpressed chew #3", "gain": 0.56, "pitch": 172, "seed": 87},

            {"time": 10.64, "slot": "whoosh", "cat": "act", "label": "ACT 3: 2050 CUT WHOOSH", "note": "Red 2050 title pops in (oversized hype box!)", "gain": 0.86, "synth_dur": 0.24, "seed": 90},
            {"time": 11.12, "slot": "crinkle", "cat": "foley", "label": "2050 GIANT BOX GRAB", "note": "Noob touches giant 2050 burger box", "gain": 0.70, "synth_dur": 0.42, "seed": 91},
            {"time": 11.84, "slot": "whoosh", "cat": "foley", "label": "2050 LID FLIPS OPEN (EMPTY!)", "note": "Giant box opens — completely empty!", "gain": 0.86, "synth_dur": 0.26, "seed": 92},
            {"time": 12.60, "slot": "crinkle", "cat": "comedy", "label": "UPSIDE-DOWN EMPTY SHAKE", "note": "Noob tips & shakes empty box upside-down", "gain": 0.68, "synth_dur": 0.32, "seed": 93},
            {"time": 12.92, "slot": "pop_tiny", "cat": "comedy", "label": "SINGLE SESAME SEED POP", "note": "One microscopic sesame seed falls out!", "gain": 0.74, "synth_dur": 0.08},
            {"time": 13.24, "slot": "bgm_cut", "cat": "punchline", "label": "BGM HARD CUT -> SILENCE", "note": "SLAM background music to 0% right before Vine Boom!"},
            {"time": 13.26, "slot": "vine_boom", "cat": "punchline", "label": "VINE BOOM #1 (SHOCK)", "note": "Shocked freeze staring at single sesame seed!", "gain": 1.00, "synth_dur": 1.65},
            {"time": 14.34, "slot": "eye_twitch", "cat": "comedy", "label": "EYE TWITCH #1", "note": "Left eye rage-twitch #1", "gain": 0.80, "synth_dur": 0.08},
            {"time": 14.86, "slot": "eye_twitch", "cat": "comedy", "label": "EYE TWITCH #2", "note": "Left eye rage-twitch #2", "gain": 0.82, "synth_dur": 0.08},
            {"time": 15.24, "slot": "vine_boom", "cat": "punchline", "label": "VINE BOOM #2 (4TH WALL)", "note": "Final dramatic 4th-wall stare at viewer!", "gain": 0.82, "synth_dur": 0.85, "max_dur": 0.85},
        ],
    },
}


# ==============================================================================
# TIMECODE & MARKER FORMATTERS
# ==============================================================================

def frame_to_tc(frame: int, fps: int = 30, start_hour: int = 0) -> str:
    """Convert 0-based frame index to SMPTE non-drop-frame timecode `HH:MM:SS:FF`."""
    total_frames = max(0, frame) + start_hour * 3600 * fps
    ff = total_frames % fps
    total_sec = total_frames // fps
    ss = total_sec % 60
    mm = (total_sec // 60) % 60
    hh = total_sec // 3600
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def export_resolve_edl(ep_key: str, spec: Dict, out_edl: str):
    """Export color-coded CMX 3600 DaVinci Resolve Timeline Markers EDL (`01:00:00:00`)."""
    fps = int(spec["fps"])
    lines = [
        f"TITLE: BLOXBLUH_{ep_key.upper()}_SFX_MARKERS",
        "FCM: NON-DROP FRAME",
        "",
    ]
    for idx, cue in enumerate(spec["cues"], start=1):
        frame = int(round(float(cue["time"]) * fps))
        tc_in = frame_to_tc(frame, fps=fps, start_hour=1)
        tc_out = frame_to_tc(frame + 1, fps=fps, start_hour=1)
        style = CATEGORY_STYLE[cue["cat"]]
        color = style["resolve_color"]
        label = cue["label"].replace("|", "-").replace(":", " -")
        note = f"[{cue['slot']}] {cue['note']}".replace("|", "-")
        lines.append(f"{idx:03d}  001      V     C        {tc_in} {tc_out} {tc_in} {tc_out}")
        lines.append(f" {note} |C:{color}|M:{label}|D:1")
        lines.append("")

    os.makedirs(os.path.dirname(os.path.abspath(out_edl)), exist_ok=True)
    with open(out_edl, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def export_resolve_fcpxml(ep_key: str, spec: Dict, silent_mp4_name: str, out_xml: str):
    """Export 1-click FCPXML v1.9 vertical 1080x1920 30fps timeline with beat markers."""
    fps = int(spec["fps"])
    total_frames = int(spec["total_frames"])
    dur_str = f"{total_frames}/{fps}s"
    clip_name = f"{ep_key}_VIDEO_ONLY_SILENT"

    fcpxml = ET.Element("fcpxml", version="1.9")
    resources = ET.SubElement(fcpxml, "resources")
    ET.SubElement(
        resources,
        "format",
        id="r1",
        name="FFVideoFormat1080p30",
        frameDuration=f"1/{fps}s",
        width="1080",
        height="1920",
        colorSpace="1-1-1 (Rec. 709)",
    )
    ET.SubElement(
        resources,
        "asset",
        id="r2",
        name=clip_name,
        src=f"file://./{silent_mp4_name}",
        start="0s",
        duration=dur_str,
        hasVideo="1",
        format="r1",
    )

    library = ET.SubElement(fcpxml, "library")
    event = ET.SubElement(library, "event", name="Bloxbluh Shorts Audio Mix")
    project = ET.SubElement(event, "project", name=f"Bloxbluh - {spec['title']}")
    seq = ET.SubElement(
        project,
        "sequence",
        format="r1",
        duration=dur_str,
        tcStart="3600s",
        tcFormat="NDF",
        audioLayout="stereo",
        audioRate="48k",
    )
    spine = ET.SubElement(seq, "spine")
    aclip = ET.SubElement(
        spine,
        "asset-clip",
        ref="r2",
        offset="3600s",
        name=clip_name,
        duration=dur_str,
        start="0s",
        tcFormat="NDF",
    )

    for cue in spec["cues"]:
        frame = int(round(float(cue["time"]) * fps))
        # Clamp marker inside valid clip range [0, total_frames - 1]
        frame = max(0, min(total_frames - 1, frame))
        slot = cue["slot"]
        idea = VIRAL_SFX_SUGGESTIONS.get(slot, "")
        note = f"[{slot}] {cue['note']}" + (f" | Ideas: {idea}" if idea else "")
        ET.SubElement(
            aclip,
            "marker",
            start=f"{frame}/{fps}s",
            duration=f"1/{fps}s",
            value=cue["label"],
            note=note,
        )

    rough = ET.tostring(fcpxml, encoding="utf-8")
    pretty = minidom.parseString(rough).toprettyxml(indent="  ", encoding="utf-8")
    # Insert standard FCPXML DOCTYPE cleanly
    pretty_text = pretty.decode("utf-8").replace(
        '<?xml version="1.0" encoding="utf-8"?>\n',
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n',
        1,
    )
    os.makedirs(os.path.dirname(os.path.abspath(out_xml)), exist_ok=True)
    with open(out_xml, "w", encoding="utf-8") as fh:
        fh.write(pretty_text)


def export_cue_sheets(ep_key: str, spec: Dict, out_md: str, out_csv: str, silent_mp4_name: str):
    """Export both Markdown and CSV beat-by-beat cue sheets."""
    fps = int(spec["fps"])
    cues = spec["cues"]
    os.makedirs(os.path.dirname(os.path.abspath(out_md)), exist_ok=True)

    # 1. CSV
    with open(out_csv, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "frame",
            "time_sec",
            "tc_capcut_00",
            "tc_resolve_01",
            "category",
            "resolve_color",
            "slot",
            "label",
            "visual_beat",
            "viral_sfx_ideas",
        ])
        for cue in cues:
            f = int(round(float(cue["time"]) * fps))
            style = CATEGORY_STYLE[cue["cat"]]
            writer.writerow([
                f,
                f"{float(cue['time']):.2f}",
                frame_to_tc(f, fps=fps, start_hour=0),
                frame_to_tc(f, fps=fps, start_hour=1),
                cue["cat"],
                style["resolve_color"],
                cue["slot"],
                cue["label"],
                cue["note"],
                VIRAL_SFX_SUGGESTIONS.get(cue["slot"], ""),
            ])

    # 2. Markdown
    md_lines = [
        f"# SFX & BGM Cue Sheet — {spec['title']}",
        "",
        f"- **Canvas Video (Silent, 0 Audio Tracks):** `{silent_mp4_name}` (`1080×1920`, `{fps}fps`, `{spec['total_frames'] / fps:.2f}s`)",
        f"- **BGM Hard Cutoff (100% Silence):** `{spec['bgm_mute_sec']:.2f}s` (Frame `{int(round(spec['bgm_mute_sec'] * fps))}`)",
        f"- **DaVinci Resolve 1-Click Timeline:** `{ep_key}_resolve_timeline.fcpxml` *(or import `{ep_key}_resolve_markers.edl` for color-coded timeline markers)*",
        f"- **CapCut Helper Overlay Track:** `{ep_key}_capcut_beat_guide.mp4` *(drop on Track 2, align SFX to flashing beat cards, hide/delete Track 2 before export!)*",
        "",
        "## Frame-Exact Beat Table",
        "",
        "| Frame | Sec | CapCut TC (`00:`) | Resolve TC (`01:`) | Slot | Marker Label | Visual Beat | GOATED Viral SFX Ideas |",
        "|---:|---:|---|---|---|---|---|---|",
    ]
    for cue in cues:
        f = int(round(float(cue["time"]) * fps))
        tc0 = frame_to_tc(f, fps=fps, start_hour=0)
        tc1 = frame_to_tc(f, fps=fps, start_hour=1)
        idea = VIRAL_SFX_SUGGESTIONS.get(cue["slot"], "")
        md_lines.append(
            f"| `F{f:03d}` | `{float(cue['time']):.2f}s` | `{tc0}` | `{tc1}` | `{cue['slot']}` | **{cue['label']}** | {cue['note']} | {idea} |"
        )

    md_lines.extend([
        "",
        "## Quick Import Steps",
        "",
        "### DaVinci Resolve (1-Click)",
        f"1. Open DaVinci Resolve → `File` → `Import` → `Timeline...` → pick **`{ep_key}_resolve_timeline.fcpxml`** (keep `{silent_mp4_name}` in the same folder).",
        f"2. *(Optional for colored Resolve markers)* Right-click the timeline in the Media Pool → `Timelines` → `Import` → `Timeline Markers from EDL...` → pick **`{ep_key}_resolve_markers.edl`**.",
        "3. Drop your BGM on `A1` (cut dead at the red `BGM HARD CUT` marker!) and your meme SFX on `A2`/`A3` snapped right to each marker.",
        "",
        "### CapCut (Desktop or Mobile)",
        f"1. Drag **`{silent_mp4_name}`** onto the Main Video Track (`1080×1920`, `30fps`).",
        f"2. Drag **`{ep_key}_capcut_beat_guide.mp4`** onto Overlay Track 2 (shrink to corner or set Opacity `60%`).",
        "3. Scrub to every bright beat flash (`VINE BOOM #1`, `BIG CRUNCH`, `BGM HARD CUT`) and drop your sound effects on the exact frame.",
        "4. Mute/delete Overlay Track 2 and export `1080p @ 30fps`!",
    ])

    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(md_lines) + "\n")


def export_capcut_beat_guide(ep_key: str, spec: Dict, out_mp4: str):
    """Render compact 540x960 30fps visual beat-guide overlay MP4 for CapCut Track 2."""
    w, h = 540, 960
    fps = int(spec["fps"])
    total_frames = int(spec["total_frames"])
    bgm_mute_frame = int(round(float(spec["bgm_mute_sec"]) * fps))

    # Precompute cue frames
    cue_items = []
    for c in spec["cues"]:
        cf = int(round(float(c["time"]) * fps))
        cue_items.append((cf, c))

    font_title = ImageFont.truetype(FONT_TITLE, 24)
    font_big = ImageFont.truetype(FONT_TITLE, 32)
    font_med = ImageFont.truetype(FONT_WATERMARK, 22)
    font_small = ImageFont.truetype(FONT_WATERMARK, 18)
    font_tiny = ImageFont.truetype(FONT_WATERMARK, 15)

    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}",
        "-r", str(fps),
        "-i", "pipe:0",
        "-an",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "26",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        for f in range(total_frames):
            t_sec = f / fps
            img = Image.new("RGB", (w, h), (16, 18, 24))
            draw = ImageDraw.Draw(img)

            # Top HUD bar
            draw.rectangle([0, 0, w, 124], fill=(24, 28, 38))
            draw.text((20, 14), f"CAPCUT BEAT GUIDE — {ep_key.upper()}", font=font_title, fill=(245, 247, 252))
            tc = frame_to_tc(f, fps=fps, start_hour=0)
            draw.text((20, 52), f"FRAME F{f:03d}/{total_frames}   |   {t_sec:05.2f}s   |   {tc}", font=font_small, fill=(180, 194, 220))

            # BGM status pill
            bgm_on = f < bgm_mute_frame
            pill_bg = (34, 150, 88) if bgm_on else (215, 42, 42)
            pill_txt = "BGM: PLAYING" if bgm_on else "BGM: HARD CUT (SILENCE!)"
            draw.rounded_rectangle([20, 84, 340, 114], radius=8, fill=pill_bg)
            draw.text((32, 88), pill_txt, font=font_small, fill=(255, 255, 255))

            # Find active cue(s) triggered recently (within 11 frames / 0.36s)
            active = None
            age = 999
            for cf, c in cue_items:
                if 0 <= (f - cf) <= 11:
                    if (f - cf) <= age:
                        active = (cf, c)
                        age = f - cf

            # Next upcoming cue
            upcoming = None
            for cf, c in cue_items:
                if cf > f:
                    upcoming = (cf, c)
                    break

            # Main Beat Flash Card (middle band)
            card_top, card_bot = 210, 500
            if active is not None:
                cf, c = active
                style = CATEGORY_STYLE[c["cat"]]
                rgb = style["rgb"]
                # Bright flash on exact trigger frame (age <= 2), smooth settle after
                if age <= 2:
                    draw.rectangle([0, 124, w, h], fill=(min(255, rgb[0] // 4), min(255, rgb[1] // 4), min(255, rgb[2] // 4)))
                draw.rounded_rectangle([22, card_top, w - 22, card_bot], radius=22, fill=rgb, outline=(255, 255, 255), width=4 if age <= 2 else 2)
                hit_tag = ">>> HIT NOW! <<<" if age <= 1 else style["tag"]
                draw.text((42, card_top + 20), f"{hit_tag}   [SLOT: {c['slot']}]", font=font_small, fill=(15, 17, 22))
                draw.text((42, card_top + 62), c["label"], font=font_big, fill=(255, 255, 255))
                draw.text((42, card_top + 124), f"Trigger: F{cf:03d} ({float(c['time']):.2f}s)", font=font_med, fill=(245, 248, 255))
                # Wrap note cleanly on word boundaries
                wrapped = textwrap.wrap(c["note"], width=36)[:2]
                for wi, wline in enumerate(wrapped):
                    draw.text((42, card_top + 170 + wi * 30), wline, font=font_med, fill=(20, 24, 30))
                idea = VIRAL_SFX_SUGGESTIONS.get(c["slot"], "")
                if idea:
                    idea_line = textwrap.shorten(f"Idea: {idea}", width=48, placeholder="...")
                    draw.text((42, card_top + 242), idea_line, font=font_tiny, fill=(250, 250, 250))
            else:
                draw.rounded_rectangle([22, card_top, w - 22, card_bot], radius=22, fill=(30, 35, 48), outline=(70, 80, 102), width=2)
                draw.text((42, card_top + 36), "LISTENING / BETWEEN BEATS", font=font_med, fill=(138, 152, 178))
                if upcoming is not None:
                    uf, uc = upcoming
                    dt_s = (uf - f) / fps
                    ustyle = CATEGORY_STYLE[uc["cat"]]
                    draw.text((42, card_top + 96), f"NEXT IN {dt_s:.2f}s  (F{uf:03d}):", font=font_small, fill=ustyle["rgb"])
                    draw.text((42, card_top + 130), uc["label"], font=font_title, fill=(245, 247, 252))
                    next_note = textwrap.shorten(f"Slot: {uc['slot']} — {uc['note']}", width=44, placeholder="...")
                    draw.text((42, card_top + 176), next_note, font=font_small, fill=(185, 198, 220))
                else:
                    draw.text((42, card_top + 110), "END OF SHORT — HOLD PUNCHLINE", font=font_title, fill=(239, 68, 68))

            # Bottom scrolling playhead beat strip (-0.5s to +2.0s window)
            strip_y0, strip_y1 = 620, 830
            draw.rounded_rectangle([20, strip_y0, w - 20, strip_y1], radius=16, fill=(24, 28, 38), outline=(58, 68, 88), width=2)
            draw.text((34, strip_y0 + 12), "UPCOMING BEAT TIMELINE  (-0.5s  <-- PLAYHEAD -->  +2.0s)", font=font_tiny, fill=(160, 174, 200))

            px_left, px_right = 34, w - 34
            win_lo, win_hi = -0.5, 2.0
            playhead_x = int(px_left + (0.0 - win_lo) / (win_hi - win_lo) * (px_right - px_left))

            # Track line
            mid_y = strip_y0 + 116
            draw.line([px_left, mid_y, px_right, mid_y], fill=(72, 82, 104), width=3)

            # Plot cues within window with automatic vertical label staggering so close cues never collide
            last_top_x = -999
            for cf, c in cue_items:
                dt = (cf - f) / fps
                if win_lo <= dt <= win_hi:
                    cx = int(px_left + (dt - win_lo) / (win_hi - win_lo) * (px_right - px_left))
                    rgb = CATEGORY_STYLE[c["cat"]]["rgb"]
                    draw.line([cx, strip_y0 + 58, cx, strip_y1 - 36], fill=rgb, width=4)
                    draw.ellipse([cx - 7, mid_y - 7, cx + 7, mid_y + 7], fill=rgb, outline=(255, 255, 255), width=2)

                    slot_abbr = {
                        "eye_twitch": "twitch",
                        "bgm_start": "bgm",
                        "bgm_cut": "CUT",
                        "pop_tiny": "tiny",
                        "vine_boom": "boom",
                    }
                    short_lbl = slot_abbr.get(c["slot"], c["slot"])
                    bb = draw.textbbox((0, 0), short_lbl, font=font_tiny)
                    lw = bb[2] - bb[0]
                    lx = max(px_left, min(px_right - lw, cx - lw // 2))
                    if c["slot"] == "bgm_cut" or lx < (last_top_x + 6):
                        ly = strip_y1 - 26
                    else:
                        ly = strip_y0 + 36
                        last_top_x = lx + lw
                    draw.text((lx, ly), short_lbl, font=font_tiny, fill=rgb)

            # Playhead vertical cursor
            draw.line([playhead_x, strip_y0 + 48, playhead_x, strip_y1 - 26], fill=(255, 255, 255), width=3)
            draw.polygon([(playhead_x - 8, strip_y0 + 48), (playhead_x + 8, strip_y0 + 48), (playhead_x, strip_y0 + 60)], fill=(255, 255, 255))

            # Footer reminder
            draw.text((22, 868), "HOW TO USE IN CAPCUT:", font=font_small, fill=(245, 196, 40))
            draw.text((22, 896), "1. Put *_VIDEO_ONLY_SILENT.mp4 on Main Track", font=font_tiny, fill=(195, 206, 224))
            draw.text((22, 918), "2. Drop this clip on Track 2, align SFX, then hide Track 2!", font=font_tiny, fill=(195, 206, 224))

            proc.stdin.write(img.tobytes())
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg beat-guide render failed with code {ret}")


# ==============================================================================
# ORCHESTRATION
# ==============================================================================

def load_custom_spec(json_path: str) -> Dict:
    with open(json_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def run_episode(
    ep_key: str,
    spec: Dict,
    video_override: Optional[str],
    do_nle: bool,
    do_mix_sfx: bool,
    sfx_dir: str,
    overwrite: bool,
    skip_beat_guide: bool = False,
):
    src_video = video_override or os.path.join(OUTPUTS_DIR, spec["video_filename"])
    if not os.path.isfile(src_video):
        raise FileNotFoundError(f"Source MP4 not found for '{ep_key}': {src_video}")

    if do_nle:
        pack_dir = os.path.join(NLE_PACKS_DIR, ep_key)
        os.makedirs(pack_dir, exist_ok=True)
        silent_name = f"{ep_key}_VIDEO_ONLY_SILENT.mp4"
        silent_mp4 = os.path.join(pack_dir, silent_name)
        edl_path = os.path.join(pack_dir, f"{ep_key}_resolve_markers.edl")
        xml_path = os.path.join(pack_dir, f"{ep_key}_resolve_timeline.fcpxml")
        md_path = os.path.join(pack_dir, f"{ep_key}_SFX_CUE_SHEET.md")
        csv_path = os.path.join(pack_dir, f"{ep_key}_SFX_CUE_SHEET.csv")
        guide_mp4 = os.path.join(pack_dir, f"{ep_key}_capcut_beat_guide.mp4")

        print(f"\n--- Exporting NLE Handoff Pack [{ep_key}] -> {pack_dir} ---")
        pa.strip_audio_to_silent_mp4(src_video, silent_mp4)
        export_resolve_edl(ep_key, spec, edl_path)
        export_resolve_fcpxml(ep_key, spec, silent_name, xml_path)
        export_cue_sheets(ep_key, spec, md_path, csv_path, silent_name)
        if not skip_beat_guide:
            export_capcut_beat_guide(ep_key, spec, guide_mp4)
        print(f"  [OK] Silent MP4       : {silent_mp4}")
        print(f"  [OK] Resolve EDL      : {edl_path}")
        print(f"  [OK] Resolve FCPXML   : {xml_path}")
        if not skip_beat_guide:
            print(f"  [OK] CapCut BeatGuide : {guide_mp4}")
        print(f"  [OK] Cue Sheet MD/CSV : {md_path}")

    if do_mix_sfx:
        total_dur = float(spec["total_frames"]) / float(spec["fps"])
        out_wav = os.path.join(AUDIO_DIR, f"{ep_key}_custom_sfx_master.wav")
        if overwrite:
            out_mp4 = src_video
        else:
            stem, ext = os.path.splitext(src_video)
            out_mp4 = f"{stem}_custom_sfx{ext}"

        print(f"\n--- Auto-Syncing Real Viral SFX [{ep_key}] from {sfx_dir} ---")
        status = sfxlib.mix_episode_with_custom_sfx(
            cues=spec["cues"],
            total_dur=total_dur,
            out_wav=out_wav,
            bgm_mute_sec=spec.get("bgm_mute_sec"),
            act3_start_sec=spec.get("act3_start_sec"),
            sfx_dir=sfx_dir,
            episode=ep_key,
            apply_loudnorm=True,
        )
        sfxlib.print_slot_report(ep_key, status)
        sfxlib.remux_audio_onto_mp4(src_video, out_wav, out_mp4)
        print(f"  [OK] Mastered WAV (-14 LUFS): {out_wav}")
        print(f"  [OK] Remuxed MP4 (-c:v copy): {out_mp4}")


def main():
    parser = argparse.ArgumentParser(
        description="Export DaVinci Resolve / CapCut NLE Handoff Packs and/or auto-sync real viral SFX."
    )
    parser.add_argument(
        "episode",
        help="Episode key ('oreo', 'chips', 'burger', 'all', or custom name with --cues-json)",
    )
    parser.add_argument("--cues-json", help="Custom episode cue spec JSON (for Episode #4+)")
    parser.add_argument("--video", help="Override source MP4 path")
    parser.add_argument(
        "--nle",
        action="store_true",
        help="Export DaVinci Resolve + CapCut NLE pack (default when --mix-sfx is not specified)",
    )
    parser.add_argument(
        "--mix-sfx",
        action="store_true",
        help="Auto-sync custom SFX from --sfx-dir, master to -14 LUFS, and lossless-remux MP4",
    )
    parser.add_argument(
        "--skip-beat-guide",
        action="store_true",
        help="Skip rendering CapCut visual beat-guide MP4",
    )
    parser.add_argument(
        "--sfx-dir",
        default=CUSTOM_SFX_DIR,
        help=f"Folder containing custom SFX/BGM files (default: {CUSTOM_SFX_DIR})",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="With --mix-sfx, replace the source MP4 in place instead of writing *_custom_sfx.mp4",
    )
    args = parser.parse_args()

    do_nle = args.nle or (not args.mix_sfx)
    if args.cues_json:
        spec = load_custom_spec(args.cues_json)
        run_episode(
            ep_key=args.episode,
            spec=spec,
            video_override=args.video,
            do_nle=do_nle,
            do_mix_sfx=args.mix_sfx,
            sfx_dir=args.sfx_dir,
            overwrite=args.overwrite,
            skip_beat_guide=args.skip_beat_guide,
        )
        return

    if args.episode == "all":
        targets = list(EPISODE_SPECS.keys())
    elif args.episode in EPISODE_SPECS:
        targets = [args.episode]
    else:
        raise SystemExit(
            f"Unknown episode '{args.episode}'. Choose from: {', '.join(EPISODE_SPECS.keys())}, all (or pass --cues-json)."
        )

    for ep in targets:
        run_episode(
            ep_key=ep,
            spec=EPISODE_SPECS[ep],
            video_override=args.video if len(targets) == 1 else None,
            do_nle=do_nle,
            do_mix_sfx=args.mix_sfx,
            sfx_dir=args.sfx_dir,
            overwrite=args.overwrite,
            skip_beat_guide=args.skip_beat_guide,
        )


if __name__ == "__main__":
    main()
