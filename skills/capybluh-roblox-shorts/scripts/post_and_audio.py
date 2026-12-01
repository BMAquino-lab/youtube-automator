#!/usr/bin/env python3
"""Capybluh-style Post-Production Compositor & Synthesized Cartoon SFX/BGM Audio Engine.

Handles:
1. Crisp 2x-supersampled top title overlays (ArchivoBlack, white or vivid red fill, thick smooth
   black outline, snappy 4-frame scale pop-in animation on cuts) matching @capybluh 1:1.
2. Subtle translucent rounded bottom watermark (customizable channel handle).
3. High-craft synthesized cartoon Foley SFX & comedic pizzicato/marimba background music
   with exact frame-synced triggers and dramatic punchline music cut!
4. Final FFmpeg H.264 high-profile 1080x1920 30fps MP4 encoding ready for YouTube Shorts.
"""
import math
import os
import subprocess
import wave
from typing import List, Tuple, Dict, Optional
import numpy as np
from scipy.signal import butter, filtfilt
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import FONT_TITLE, FONT_WATERMARK
SR = 44100


# ==============================================================================
# 1. VIDEO TEXT OVERLAY & WATERMARK COMPOSITOR
# ==============================================================================

def _render_stroked_text_layer(text: str, w: int, h: int, font_size: int,
                               fill_rgb=(255, 255, 255), stroke_px: int = 16,
                               y_frac: float = 0.132, scale: float = 1.0) -> Image.Image:
    """Render ultra-clean 2x-supersampled heavy black-stroked title text with tight Capybluh kerning."""
    ss = 2
    cw, ch = w * ss, h * ss
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    fsize = max(12, int(font_size * scale * ss))
    swidth = max(2, int(stroke_px * scale * ss))
    font = ImageFont.truetype(FONT_TITLE, fsize)

    # Tighten kerning slightly (~-6%) on short titles/years so black outlines nearly kiss like @capybluh!
    tight_kern = -int(fsize * 0.055) if len(text) <= 6 else -int(fsize * 0.02)
    advs = []
    for ch_i in text:
        bb = draw.textbbox((0, 0), ch_i, font=font)
        advs.append((ch_i, bb[2] - bb[0], bb[0]))
    total_w = sum(a[1] for a in advs) + tight_kern * max(0, len(advs) - 1)
    full_bb = draw.textbbox((0, 0), text, font=font, stroke_width=swidth)
    th = full_bb[3] - full_bb[1]
    cur_x = (cw - total_w) * 0.5
    ty = ch * y_frac - th * 0.5 - full_bb[1]

    # Pass 1: Crisp solid black outline across all glyphs so strokes merge seamlessly!
    px = cur_x
    for ch_i, cw_i, xoff in advs:
        draw.text((px - xoff, ty), ch_i, font=font, fill=(8, 8, 10, 255),
                  stroke_width=swidth, stroke_fill=(8, 8, 10, 255))
        px += cw_i + tight_kern
    # Pass 2: Pure crisp fill on top
    px = cur_x
    for ch_i, cw_i, xoff in advs:
        draw.text((px - xoff, ty), ch_i, font=font, fill=fill_rgb + (255,))
        px += cw_i + tight_kern

    return layer.resize((w, h), Image.LANCZOS)


def _render_watermark_layer(handle: str, w: int, h: int) -> Image.Image:
    """Render chunky rounded softly translucent (~34% opacity) bottom channel watermark matching @capybluh."""
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if not handle:
        return layer
    draw = ImageDraw.Draw(layer)
    fsize = int(w * 0.065)
    font = ImageFont.truetype(FONT_WATERMARK, fsize)
    bbox = draw.textbbox((0, 0), handle, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (w - tw) * 0.5 - bbox[0]
    ty = h * 0.870 - th * 0.5 - bbox[1]
    # Softly blended translucent light grey-white (~32% opacity) matching capybluh's wood-blended watermark
    draw.text((tx + 1, ty + 2), handle, font=font, fill=(35, 22, 10, 24))
    draw.text((tx, ty), handle, font=font, fill=(242, 238, 232, 68))
    return layer.filter(ImageFilter.GaussianBlur(radius=0.5))


def composite_overlays_on_sequence(
    raw_dir: str,
    out_dir: str,
    total_frames: int,
    title_segments: List[dict],
    watermark: str = "bloxbluh",
):
    """Apply Capybluh-style top title overlays (with snappy pop-in) and bottom watermark to rendered PNGs.

    title_segments: list of {
        'start': int (1-indexed frame),
        'end': int (inclusive),
        'text': str,
        'color': (r,g,b),
        'font_scale': float (default 1.0 -> 130px at 1080p for short years, 0.72 for phrases),
    }
    """
    os.makedirs(out_dir, exist_ok=True)
    first = Image.open(os.path.join(raw_dir, "frame_0001.png")).convert("RGBA")
    w, h = first.size
    wm_layer = _render_watermark_layer(watermark, w, h)

    # Cache static title layers (after 5-frame pop-in completes) for ultra-fast compositing!
    title_cache: Dict[Tuple, Image.Image] = {}

    for f in range(1, total_frames + 1):
        src = os.path.join(raw_dir, f"frame_{f:04d}.png")
        im = Image.open(src).convert("RGBA")

        # Find active title segment
        active = None
        for seg in title_segments:
            if seg["start"] <= f <= seg["end"]:
                active = seg
                break

        if active:
            dt = f - active["start"]
            # Snappy 5-frame pop-in curve: 0.76 -> 1.09 -> 1.03 -> 0.99 -> 1.00
            pop_curve = [0.76, 1.09, 1.03, 0.99, 1.00]
            scale = pop_curve[dt] if dt < len(pop_curve) else 1.00
            fsize = int(w * 0.120 * active.get("font_scale", 1.0))
            stroke_px = int(w * 0.015 * active.get("font_scale", 1.0))
            key = (active["text"], active["color"], fsize, stroke_px, round(scale, 3))
            if key not in title_cache:
                title_cache[key] = _render_stroked_text_layer(
                    active["text"], w, h, fsize,
                    fill_rgb=active["color"],
                    stroke_px=stroke_px,
                    y_frac=0.132,
                    scale=scale,
                )
            im = Image.alpha_composite(im, title_cache[key])

        im = Image.alpha_composite(im, wm_layer)
        im.convert("RGB").save(os.path.join(out_dir, f"frame_{f:04d}.png"), compress_level=1)

    print(f"Composited {total_frames} frames with titles & watermark into {out_dir}")


# ==============================================================================
# 2. CARTOON FOLEY SFX & PLAYFUL BGM SYNTHESIZER
# ==============================================================================

def _bp(sig: np.ndarray, lo: float, hi: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    b, a = butter(order, [max(20.0, lo) / nyq, min(nyq - 50.0, hi) / nyq], btype="band")
    return filtfilt(b, a, sig)


def _lp(sig: np.ndarray, hi: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    b, a = butter(order, min(nyq - 50.0, hi) / nyq, btype="low")
    return filtfilt(b, a, sig)


def sfx_wrapper_crinkle(dur: float = 0.55, seed: int = 1) -> np.ndarray:
    """Crisp foil snack wrapper crinkle & tear sound."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.standard_normal(n)
    # Rapid bursty plastic crinkle transients
    env = np.zeros(n)
    for k in range(18):
        pos = int(rng.uniform(0.02, dur - 0.08) * SR)
        w = int(rng.uniform(0.006, 0.024) * SR)
        burst = np.exp(-np.linspace(0, 6, w))
        end = min(n, pos + w)
        env[pos:end] += burst[:end - pos] * rng.uniform(0.5, 1.2)
    crisp = _bp(noise, 2600, 9500) * env
    body = _bp(noise, 900, 2400) * env * 0.35
    fade = np.minimum(1.0, t / 0.02) * np.minimum(1.0, (dur - t) / 0.05)
    sig = (crisp + body) * fade
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.65


def sfx_foil_rip(dur: float = 0.28, seed: int = 2) -> np.ndarray:
    """Snappy plastic wrapper tear-open rip."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.standard_normal(n)
    # High-pitched serrated tearing modulation
    rip_mod = 0.55 + 0.45 * np.sin(2 * math.pi * (45 + 90 * (t / dur)) * t)
    env = np.sin(math.pi * (t / dur)) ** 0.6
    sig = _bp(noise, 1800, 8800) * rip_mod * env
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.78


def sfx_cartoon_pop(pitch_lo: float = 240.0, pitch_hi: float = 820.0, dur: float = 0.13) -> np.ndarray:
    """Classic bubbly YouTube Shorts cork/mouth POP when cookie slides out!"""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Exponential upward frequency sweep
    freq = pitch_lo * ((pitch_hi / pitch_lo) ** (t / dur))
    phase = 2 * math.pi * np.cumsum(freq) / SR
    env = np.sin(math.pi * np.power(t / dur, 0.55)) * np.exp(-t * 16.0)
    sig = np.sin(phase) * env + 0.25 * np.sin(2 * phase) * env
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.82


def sfx_sparkle_wow(dur: float = 0.95) -> np.ndarray:
    """Angelic magical chime + bubbly cartoon 'WHOA!' sparkle for 2000 Mega-Cream reveal!"""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n)
    # Rising major-9th celesta/harp arpeggio (C5, E5, G5, B5, D6, G6)
    notes = [523.25, 659.25, 783.99, 987.77, 1174.66, 1567.98]
    for i, f0 in enumerate(notes):
        start = int(i * 0.055 * SR)
        if start >= n:
            break
        lt = t[:n - start]
        env = np.minimum(1.0, lt / 0.008) * np.exp(-lt * 4.8)
        tone = (np.sin(2 * math.pi * f0 * lt)
                + 0.35 * np.sin(2 * math.pi * f0 * 2.0 * lt) * np.exp(-lt * 8.0)
                + 0.15 * np.sin(2 * math.pi * f0 * 3.0 * lt) * np.exp(-lt * 12.0))
        sig[start:] += tone * env * 0.38
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.85


def sfx_cookie_crunch(dur: float = 0.22, seed: int = 10) -> np.ndarray:
    """Crispy granular cookie CRONCH transient."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.standard_normal(n)
    # Multiple crisp bite crackles
    env = np.zeros(n)
    for k in range(14):
        pos = int(rng.uniform(0.0, dur * 0.65) * SR)
        w = int(rng.uniform(0.004, 0.016) * SR)
        end = min(n, pos + w)
        env[pos:end] += np.exp(-np.linspace(0, 7, end - pos)) * rng.uniform(0.6, 1.3)
    crunch_hi = _bp(noise, 1400, 7500) * env
    # Low-mid jaw chomp thud
    thud = np.sin(2 * math.pi * (145 * np.exp(-t * 14)) * t) * np.exp(-t * 24) * 0.55
    sig = crunch_hi * 0.85 + thud
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.82


def sfx_chew_nom(pitch: float = 190.0, dur: float = 0.16, seed: int = 20) -> np.ndarray:
    """Cute cartoon 'nom' chewy squash sound synced to each cheek bounce."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = pitch * (1.0 + 0.35 * np.sin(math.pi * t / dur))
    phase = 2 * math.pi * np.cumsum(freq) / SR
    env = np.sin(math.pi * t / dur) ** 1.4
    mouth = (np.sin(phase) + 0.3 * np.sin(2 * phase)) * env * 0.45
    crumb = _bp(rng.standard_normal(n), 1800, 6200) * env * 0.32
    sig = mouth + crumb
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.58


def sfx_whoosh(dur: float = 0.24, seed: int = 30) -> np.ndarray:
    """Snappy transition whip-whoosh between 2000 -> 2026 -> 2050."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.standard_normal(n)
    env = np.sin(math.pi * t / dur) ** 1.6
    # Swept resonant wind body
    lo = _bp(noise, 220, 1200) * env
    hi = _bp(noise, 1200, 4200) * (np.sin(math.pi * np.clip((t / dur - 0.15) / 0.7, 0, 1)) ** 2) * 0.65
    sig = lo + hi
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.72


def sfx_skeptical_uh(dur: float = 0.36) -> np.ndarray:
    """Comedic deadpan downward 'womp/huh?' woodwind slide for 2026 unimpressed reaction."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 390.0 * np.exp(-t * 2.2) + 140.0
    phase = 2 * math.pi * np.cumsum(freq) / SR
    env = np.minimum(1.0, t / 0.015) * np.exp(-t * 4.5)
    sig = (np.sin(phase) + 0.45 * np.sin(2 * phase) + 0.2 * np.sin(3 * phase)) * env
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.68


def sfx_vine_boom(dur: float = 1.65) -> np.ndarray:
    """ICONIC YouTube Shorts deep dramatic Vine Boom impact for 2050 punchline!!"""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    # Punchy sub-bass pitch drop 125Hz -> 38Hz
    freq = 38.0 + 88.0 * np.exp(-t * 15.0)
    phase = 2 * math.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 2.15)
    # Saturated low-mid boom punch + initial click
    punch = np.tanh(sub * 2.4) * 0.75
    rng = np.random.default_rng(99)
    impact_noise = _lp(rng.standard_normal(n), 380) * np.exp(-t * 14.0) * 0.75
    tail_noise = _bp(rng.standard_normal(n), 60, 260) * np.exp(-t * 2.5) * 0.22
    sig = punch + impact_noise + tail_noise
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.96


def sfx_eye_twitch_click(dur: float = 0.08) -> np.ndarray:
    """Sharp comedic woodblock / eyelid 'blink-twitch' tick."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    f = 980.0 * np.exp(-t * 28.0) + 420.0
    sig = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 45.0)
    return sig / (np.max(np.abs(sig)) + 1e-6) * 0.62


def gen_quirky_bgm(total_dur: float, mute_after_sec: Optional[float] = None) -> np.ndarray:
    """Playful bouncy pizzicato + marimba comedy bed (124 BPM), pausing abruptly on punchline!"""
    n = int(SR * total_dur)
    bgm = np.zeros(n)
    bpm = 124.0
    step = 60.0 / bpm / 2.0  # 8th-note grid

    # Cheerful bouncy C-major / A-minor comedic cartoon pizzicato loop
    bass_pattern = [130.81, 0, 196.00, 0, 146.83, 0, 196.00, 0,
                    130.81, 0, 164.81, 0, 174.61, 0, 196.00, 146.83]
    mel_pattern = [523.25, 0, 659.25, 587.33, 523.25, 0, 392.00, 0,
                   440.00, 523.25, 587.33, 0, 659.25, 587.33, 523.25, 0]

    num_steps = int(total_dur / step) + 1
    for i in range(num_steps):
        t0 = i * step
        if mute_after_sec is not None and t0 >= mute_after_sec:
            break
        idx = int(t0 * SR)
        if idx >= n:
            break

        # Plucky pizzicato bass
        bf = bass_pattern[i % len(bass_pattern)]
        if bf > 0:
            dur = min(0.22, total_dur - t0)
            ln = int(dur * SR)
            lt = np.linspace(0, dur, ln, endpoint=False)
            env = np.minimum(1.0, lt / 0.006) * np.exp(-lt * 13.0)
            note = (np.sin(2 * math.pi * bf * lt) + 0.4 * np.sin(2 * math.pi * bf * 2 * lt) * np.exp(-lt * 20)) * env
            bgm[idx:idx + ln] += note * 0.28

        # Playful marimba pluck melody
        mf = mel_pattern[i % len(mel_pattern)]
        if mf > 0:
            dur = min(0.20, total_dur - t0)
            ln = int(dur * SR)
            lt = np.linspace(0, dur, ln, endpoint=False)
            env = np.minimum(1.0, lt / 0.005) * np.exp(-lt * 16.0)
            note = (np.sin(2 * math.pi * mf * lt) + 0.22 * np.sin(2 * math.pi * mf * 4.0 * lt) * np.exp(-lt * 35)) * env
            bgm[idx:idx + ln] += note * 0.20

    # Clean sudden cutoff right at punchline
    if mute_after_sec is not None:
        cut_i = int(mute_after_sec * SR)
        fade_len = int(0.03 * SR)
        if cut_i < n:
            start_f = max(0, cut_i - fade_len)
            bgm[start_f:cut_i] *= np.linspace(1.0, 0.0, cut_i - start_f)
            bgm[cut_i:] = 0.0

    return bgm * 0.42


def mix_and_save_wav(total_dur: float, events: List[Tuple[float, np.ndarray, float]],
                     out_wav: str, bgm_mute_sec: Optional[float] = None):
    """Mix BGM + list of (time_sec, wave_array, gain) into clean mastered stereo 16-bit WAV."""
    n = int(SR * total_dur)
    mix = gen_quirky_bgm(total_dur, mute_after_sec=bgm_mute_sec)

    for t_sec, clip, gain in events:
        idx = int(t_sec * SR)
        if idx < 0 or idx >= n:
            continue
        end = min(n, idx + len(clip))
        mix[idx:end] += clip[:end - idx] * gain

    # Soft studio limiter (prevents any digital clipping while keeping SFX punchy!)
    mix = np.tanh(mix * 1.15) * 0.92
    pcm = (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).ravel()

    os.makedirs(os.path.dirname(out_wav), exist_ok=True)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())
    print(f"Saved mastered audio: {out_wav} ({total_dur:.2f}s)")


def encode_mp4(frames_dir: str, wav_path: str, out_mp4: str, fps: int = 30):
    """Encode final crisp YouTube Shorts H.264 1080x1920 30fps MP4 with AAC stereo audio."""
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(frames_dir, "frame_%04d.png"),
        "-i", wav_path,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"Encoded final Shorts MP4: {out_mp4}")


def encode_silent_mp4(frames_dir: str, out_mp4: str, fps: int = 30):
    """Encode crisp zero-audio H.264 1080x1920 30fps MP4 canvas for CapCut / DaVinci Resolve."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(frames_dir, "frame_%04d.png"),
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"Encoded silent NLE MP4: {out_mp4}")


def strip_audio_to_silent_mp4(in_mp4: str, out_mp4: str):
    """Losslessly strip audio (`-c:v copy -an`) from a rendered MP4 to create an NLE canvas."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", in_mp4,
        "-an",
        "-c:v", "copy",
        "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"Exported lossless silent NLE MP4: {out_mp4}")

