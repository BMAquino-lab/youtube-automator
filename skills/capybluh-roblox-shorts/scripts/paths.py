#!/usr/bin/env python3
"""Portable workspace & asset path resolver for the Capybluh Roblox Shorts studio kit.

Resolution order for WORK_DIR:
1. Environment variable `CAPYBLUH_WORKDIR` (if set)
2. Parent directory of the `studio/` folder when scripts live inside `<work_dir>/studio/`
3. Current working directory (`os.getcwd()`)
"""
import os

STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))


def get_work_dir() -> str:
    env = os.environ.get("CAPYBLUH_WORKDIR")
    if env:
        return os.path.abspath(env)
    if os.path.basename(STUDIO_DIR) == "studio":
        return os.path.dirname(STUDIO_DIR)
    return os.path.abspath(os.getcwd())


WORK_DIR = get_work_dir()
ASSETS_DIR = os.path.join(WORK_DIR, "assets")
TEX_DIR = os.path.join(ASSETS_DIR, "textures")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
CUSTOM_SFX_DIR = os.path.join(ASSETS_DIR, "custom_sfx")
SCENES_DIR = os.path.join(WORK_DIR, "scenes")
RENDERS_DIR = os.path.join(WORK_DIR, "renders")
OUTPUTS_DIR = os.path.join(WORK_DIR, "outputs")
NLE_PACKS_DIR = os.path.join(WORK_DIR, "nle_packs")
QA_DIR = os.path.join(WORK_DIR, "qa")


def resolve_font(filename: str, fallback: str = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") -> str:
    cand = os.path.join(FONTS_DIR, filename)
    if os.path.isfile(cand) and os.path.getsize(cand) > 1000:
        return cand
    return fallback


FONT_TITLE = resolve_font("ArchivoBlack-Regular.ttf")
FONT_WATERMARK = resolve_font("Fredoka-Bold.ttf")
