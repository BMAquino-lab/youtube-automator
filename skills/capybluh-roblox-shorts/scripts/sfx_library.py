#!/usr/bin/env python3
"""Real Viral SFX & BGM Auto-Sync + Two-Pass -14 LUFS Mastering Engine.

Drop real viral `.mp3`/`.wav`/`.m4a`/`.ogg`/`.flac` audio files into `assets/custom_sfx/`
(optionally with episode overrides in `assets/custom_sfx/<episode>/` and multi-variants like
`crunch_1.mp3`, `crunch_2.mp3`), and this engine:

1. Decodes any audio format cleanly via FFmpeg into stereo 44.1 kHz float32 PCM.
2. Auto-trims dead leading silence so downloaded MP3s snap to the exact animation frame.
3. Cycles multi-variant files organically on repeated cues (crunches, chews, twitches).
4. Ducks BGM smoothly under hero hits and hard-cuts BGM to 100% silence before Vine Boom #1.
5. Gracefully falls back to synthesized cartoon Foley (`post_and_audio.py`) for any empty slot
   and prints a clear `[REAL]` vs `[SYNTH]` status table.
6. Masters using two-pass linear FFmpeg `loudnorm` (`-14 LUFS`, `-1.0 dBTP`) — zero dynamic
   pumping — and lossless-remuxes (`-c:v copy`) onto any existing MP4 in ~1.5 seconds!
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import wave
from typing import Dict, List, Optional, Tuple

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import CUSTOM_SFX_DIR
import post_and_audio as pa

SR = pa.SR
SUPPORTED_EXTS = (".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac", ".opus")

DEFAULT_CONFIG: Dict = {
    "target_lufs": -14.0,
    "true_peak_db": -1.0,
    "loudness_range": 9.0,
    "bgm_gain_db": -10.5,
    "bgm_act3_gain_db": -10.5,
    "bgm_duck_db": -3.5,
    "bgm_cutoff_fade_ms": 25.0,
    "auto_trim_silence": True,
    "trim_threshold_db": -40.0,
    "fade_in_ms": 3.0,
    "fade_out_ms": 18.0,
    "duck_slots": ["sparkle", "skeptical", "air_blast", "vine_boom"],
    "slots": {},
}


def db_to_lin(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def _natural_key(path: str):
    base = os.path.basename(path).lower()
    return [int(tok) if tok.isdigit() else tok for tok in re.split(r"(\d+)", base)]


def load_sfx_config(sfx_dir: str = CUSTOM_SFX_DIR) -> Dict:
    """Load `sfx_config.json` from `sfx_dir`, merged cleanly over safe defaults."""
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    cfg_path = os.path.join(sfx_dir, "sfx_config.json")
    if os.path.isfile(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as fh:
            user_cfg = json.load(fh)
        for k, v in user_cfg.items():
            if k == "slots" and isinstance(v, dict):
                cfg["slots"].update(v)
            else:
                cfg[k] = v
    return cfg


def discover_slot_files(
    sfx_dir: str,
    slot_name: str,
    episode: Optional[str] = None,
) -> List[str]:
    """Find matching audio file(s) for `slot_name` (exact or `_1`, `_2`, `-1` variants).

    Searches `<sfx_dir>/<episode>/` first (if `episode` is given), then `<sfx_dir>/`.
    """
    pattern = re.compile(rf"^{re.escape(slot_name)}(?:[_-]\d+)?$", re.IGNORECASE)
    search_dirs = []
    if episode:
        ep_dir = os.path.join(sfx_dir, episode)
        if os.path.isdir(ep_dir):
            search_dirs.append(ep_dir)
    if os.path.isdir(sfx_dir):
        search_dirs.append(sfx_dir)

    for folder in search_dirs:
        matches = []
        for entry in os.listdir(folder):
            full = os.path.join(folder, entry)
            if not os.path.isfile(full):
                continue
            stem, ext = os.path.splitext(entry)
            if ext.lower() not in SUPPORTED_EXTS:
                continue
            if pattern.match(stem):
                matches.append(full)
        if matches:
            matches.sort(key=_natural_key)
            return matches
    return []


def load_audio_stereo_f32(filepath: str, sr: int = SR) -> np.ndarray:
    """Decode any audio file via FFmpeg into stereo float32 array of shape `(N, 2)`."""
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", filepath,
        "-vn",
        "-ac", "2",
        "-ar", str(sr),
        "-f", "f32le",
        "pipe:1",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if res.returncode != 0 or not res.stdout:
        err = res.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"FFmpeg failed decoding '{filepath}': {err or 'empty audio stream'}")
    samples = np.frombuffer(res.stdout, dtype=np.float32)
    n_frames = len(samples) // 2
    if n_frames == 0:
        raise RuntimeError(f"Decoded zero audio frames from '{filepath}'")
    return samples[: n_frames * 2].reshape((n_frames, 2)).copy()


def trim_leading_silence(
    stereo: np.ndarray,
    sr: int = SR,
    threshold_db: float = -40.0,
    pad_ms: float = 2.0,
) -> np.ndarray:
    """Strip dead leading air from downloaded SFX while preserving attack transients."""
    if len(stereo) == 0:
        return stereo
    env = np.max(np.abs(stereo), axis=1)
    peak = float(np.max(env))
    if peak < 1e-6:
        return stereo
    thresh = max(peak * db_to_lin(threshold_db), 1e-4)
    hits = np.flatnonzero(env >= thresh)
    if len(hits) == 0:
        return stereo
    pad = int(sr * pad_ms / 1000.0)
    start = max(0, int(hits[0]) - pad)
    return stereo[start:].copy()


def apply_edge_fades(
    stereo: np.ndarray,
    sr: int = SR,
    fade_in_ms: float = 3.0,
    fade_out_ms: float = 18.0,
) -> np.ndarray:
    """Apply smooth anti-click fade-in and fade-out ramps."""
    out = stereo.copy()
    n = len(out)
    if n == 0:
        return out
    fi = min(n // 2, int(sr * fade_in_ms / 1000.0))
    fo = min(n // 2, int(sr * fade_out_ms / 1000.0))
    if fi > 1:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        out[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return out


def prepare_real_sfx(
    filepath: str,
    cfg: Dict,
    slot_cfg: Dict,
    max_dur_override: Optional[float] = None,
    sr: int = SR,
) -> np.ndarray:
    """Load, trim, peak-normalize, cap duration, and edge-fade a real SFX file."""
    audio = load_audio_stereo_f32(filepath, sr=sr)

    trim_start_ms = float(slot_cfg.get("trim_start_ms", 0.0))
    if trim_start_ms > 0.0:
        cut = int(sr * trim_start_ms / 1000.0)
        if cut < len(audio):
            audio = audio[cut:].copy()

    if cfg.get("auto_trim_silence", True):
        audio = trim_leading_silence(
            audio,
            sr=sr,
            threshold_db=float(cfg.get("trim_threshold_db", -40.0)),
        )

    max_dur = max_dur_override if max_dur_override is not None else slot_cfg.get("max_dur_sec")
    if max_dur is not None and max_dur > 0:
        max_n = int(sr * float(max_dur))
        if len(audio) > max_n:
            audio = audio[:max_n].copy()

    # Normalize SFX peak to -1.4 dBFS so mixed downloads balance predictably
    peak = float(np.max(np.abs(audio)))
    if peak > 1e-6:
        audio = audio * (0.85 / peak)

    slot_gain = db_to_lin(float(slot_cfg.get("gain_db", 0.0)))
    audio = audio * slot_gain
    return apply_edge_fades(
        audio,
        sr=sr,
        fade_in_ms=float(cfg.get("fade_in_ms", 3.0)),
        fade_out_ms=float(cfg.get("fade_out_ms", 18.0)),
    )


def synth_fallback_stereo(slot: str, cue: Dict, variant_idx: int) -> np.ndarray:
    """Synthesize a clean stereo cartoon Foley fallback from `post_and_audio.py`."""
    seed = int(cue.get("seed", 10 + variant_idx * 7))
    dur = cue.get("synth_dur")

    if slot == "crinkle":
        mono = pa.sfx_wrapper_crinkle(dur=float(dur or 0.48), seed=seed)
    elif slot == "foil_rip":
        mono = pa.sfx_foil_rip(dur=float(dur or 0.26), seed=seed)
    elif slot == "whoosh":
        mono = pa.sfx_whoosh(dur=float(dur or 0.24), seed=seed)
    elif slot == "pop":
        mono = pa.sfx_cartoon_pop(215.0, 900.0, dur=float(dur or 0.14))
    elif slot == "pop_tiny":
        mono = pa.sfx_cartoon_pop(540.0, 1300.0, dur=float(dur or 0.08))
    elif slot == "sparkle":
        mono = pa.sfx_sparkle_wow(dur=float(dur or 0.95))
    elif slot == "crunch":
        mono = pa.sfx_cookie_crunch(dur=float(dur or 0.24), seed=seed)
    elif slot == "chew":
        pitches = [212.0, 228.0, 204.0, 224.0, 175.0, 168.0]
        pitch = float(cue.get("pitch", pitches[variant_idx % len(pitches)]))
        mono = pa.sfx_chew_nom(pitch=pitch, dur=float(dur or 0.16), seed=seed)
    elif slot == "skeptical":
        mono = pa.sfx_skeptical_uh(dur=float(dur or 0.40))
    elif slot == "air_blast":
        mono = pa.sfx_whoosh(dur=float(dur or 0.50), seed=seed)
    elif slot == "vine_boom":
        mono = pa.sfx_vine_boom(dur=float(dur or 1.65))
    elif slot == "eye_twitch":
        mono = pa.sfx_eye_twitch_click(dur=float(dur or 0.08))
    else:
        mono = pa.sfx_cartoon_pop(260.0, 740.0, dur=0.12)

    m32 = mono.astype(np.float32)
    return np.column_stack([m32, m32])


def _loop_or_slice_bgm(audio: np.ndarray, target_n: int, sr: int = SR) -> np.ndarray:
    """Loop a stereo BGM bed seamlessly with a 40ms crossfade until `target_n` samples."""
    if len(audio) >= target_n:
        return audio[:target_n].copy()
    xf = min(int(sr * 0.04), len(audio) // 4)
    out = np.zeros((target_n, 2), dtype=np.float32)
    pos = 0
    first = True
    while pos < target_n:
        chunk = audio
        rem = target_n - pos
        take = min(len(chunk), rem)
        if first or xf <= 1:
            out[pos : pos + take] = chunk[:take]
            first = False
        else:
            ov = min(xf, take, pos)
            ramp_in = np.linspace(0.0, 1.0, ov, dtype=np.float32)[:, None]
            ramp_out = 1.0 - ramp_in
            out[pos - ov : pos] = out[pos - ov : pos] * ramp_out + chunk[:ov] * ramp_in
            tail = min(len(chunk) - ov, target_n - pos)
            if tail > 0:
                out[pos : pos + tail] = chunk[ov : ov + tail]
            pos += tail
            continue
        pos += take
    return out


def _normalize_bgm_bed(audio: np.ndarray, gain_db: float, sr: int = SR) -> np.ndarray:
    """RMS-normalize BGM to consistent broadcast reference then apply `gain_db`."""
    audio = trim_leading_silence(audio, sr=sr, threshold_db=-45.0, pad_ms=5.0)
    rms = float(np.sqrt(np.mean(audio ** 2)))
    if rms > 1e-6:
        # Target -14 dBFS RMS reference before user `bgm_gain_db` attenuation
        scale = min(0.20 / rms, 0.92 / (float(np.max(np.abs(audio))) + 1e-6))
        audio = audio * scale
    return audio * db_to_lin(gain_db)


def build_bgm_track(
    total_dur: float,
    sfx_dir: str,
    cfg: Dict,
    bgm_mute_sec: Optional[float],
    act3_start_sec: Optional[float] = None,
    episode: Optional[str] = None,
    sr: int = SR,
) -> Tuple[np.ndarray, Dict[str, str]]:
    """Build stereo BGM bed (real `bgm_main` + optional `bgm_act3`, or synth fallback)."""
    n = int(sr * total_dur)
    status: Dict[str, str] = {}

    main_files = discover_slot_files(sfx_dir, "bgm_main", episode=episode)
    act3_files = discover_slot_files(sfx_dir, "bgm_act3", episode=episode)

    if main_files:
        raw_main = load_audio_stereo_f32(main_files[0], sr=sr)
        norm_main = _normalize_bgm_bed(raw_main, float(cfg.get("bgm_gain_db", -10.5)), sr=sr)
        bgm = _loop_or_slice_bgm(norm_main, n, sr=sr)
        status["bgm_main"] = f"REAL ({os.path.relpath(main_files[0], sfx_dir)})"
    else:
        mono = pa.gen_quirky_bgm(total_dur, mute_after_sec=bgm_mute_sec).astype(np.float32)
        bgm = np.column_stack([mono, mono])
        status["bgm_main"] = "SYNTH fallback"

    # Optional Act 3 music switch (e.g. dramatic/suspense track before hard Vine Boom cutoff)
    if act3_files and act3_start_sec is not None:
        raw_a3 = load_audio_stereo_f32(act3_files[0], sr=sr)
        norm_a3 = _normalize_bgm_bed(raw_a3, float(cfg.get("bgm_act3_gain_db", -10.5)), sr=sr)
        start_i = max(0, min(n, int(act3_start_sec * sr)))
        rem_n = n - start_i
        if rem_n > 0:
            a3_bed = _loop_or_slice_bgm(norm_a3, rem_n, sr=sr)
            xf = min(int(sr * 0.03), start_i, rem_n)
            if xf > 1:
                bgm[start_i - xf : start_i] *= np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
                a3_bed[:xf] *= np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
            bgm[start_i:] = a3_bed
        status["bgm_act3"] = f"REAL ({os.path.relpath(act3_files[0], sfx_dir)})"

    # Razor-sharp cutoff right before Vine Boom #1 -> 100% dead silence!
    if bgm_mute_sec is not None:
        cut_i = int(bgm_mute_sec * sr)
        fade_n = int(sr * float(cfg.get("bgm_cutoff_fade_ms", 25.0)) / 1000.0)
        if 0 <= cut_i < n:
            s_i = max(0, cut_i - fade_n)
            if cut_i > s_i:
                bgm[s_i:cut_i] *= np.linspace(1.0, 0.0, cut_i - s_i, dtype=np.float32)[:, None]
            bgm[cut_i:] = 0.0

    return bgm, status


def _build_duck_envelope(
    n: int,
    duck_windows: List[Tuple[int, int]],
    duck_db: float,
    sr: int = SR,
) -> np.ndarray:
    """Smooth attack/release gain envelope that gently ducks BGM during hero SFX."""
    env = np.ones(n, dtype=np.float32)
    if not duck_windows or duck_db >= -0.05:
        return env
    floor = db_to_lin(duck_db)
    atk = max(1, int(sr * 0.015))
    rel = max(1, int(sr * 0.180))
    for start_i, end_i in duck_windows:
        s0 = max(0, start_i - atk)
        s1 = min(n, start_i)
        e0 = min(n, end_i)
        e1 = min(n, end_i + rel)
        if s1 > s0:
            env[s0:s1] = np.minimum(env[s0:s1], np.linspace(1.0, floor, s1 - s0, dtype=np.float32))
        if e0 > s1:
            env[s1:e0] = np.minimum(env[s1:e0], floor)
        if e1 > e0:
            env[e0:e1] = np.minimum(env[e0:e1], np.linspace(floor, 1.0, e1 - e0, dtype=np.float32))
    return env


def _write_stereo_wav_16bit(stereo: np.ndarray, out_wav: str, sr: int = SR):
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _measure_loudnorm(wav_path: str, target_i: float, target_tp: float, target_lra: float) -> Optional[Dict[str, str]]:
    """Run FFmpeg loudnorm Pass 1 analysis to collect exact linear mastering stats."""
    af = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    cmd = ["ffmpeg", "-v", "info", "-i", wav_path, "-af", af, "-f", "null", "-"]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stderr = res.stderr
    m = re.search(r"\{\s*\"input_i\"\s*:\s*.*?\}", stderr, flags=re.DOTALL)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def master_wav_loudnorm(
    in_wav: str,
    out_wav: str,
    target_lufs: float = -14.0,
    true_peak_db: float = -1.0,
    lra: float = 9.0,
) -> Dict[str, str]:
    """Master WAV to YouTube Shorts `-14 LUFS` using two-pass linear FFmpeg `loudnorm`."""
    stats = _measure_loudnorm(in_wav, target_lufs, true_peak_db, lra)
    if stats and stats.get("input_i") not in (None, "-inf"):
        af = (
            f"loudnorm=I={target_lufs}:TP={true_peak_db}:LRA={lra}"
            f":measured_I={stats['input_i']}"
            f":measured_TP={stats['input_tp']}"
            f":measured_LRA={stats['input_lra']}"
            f":measured_thresh={stats['input_thresh']}"
            f":offset={stats['target_offset']}"
            f":linear=true"
        )
    else:
        af = f"loudnorm=I={target_lufs}:TP={true_peak_db}:LRA={lra}"

    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", in_wav,
        "-af", af,
        "-ar", str(SR),
        "-ac", "2",
        "-c:a", "pcm_s16le",
        out_wav,
    ]
    subprocess.run(cmd, check=True)
    return stats or {}


def mix_episode_with_custom_sfx(
    cues: List[Dict],
    total_dur: float,
    out_wav: str,
    bgm_mute_sec: Optional[float] = None,
    act3_start_sec: Optional[float] = None,
    sfx_dir: str = CUSTOM_SFX_DIR,
    episode: Optional[str] = None,
    apply_loudnorm: bool = True,
) -> Dict[str, str]:
    """Mix an episode's full cue list using real custom SFX where present and synth fallback otherwise.

    Each cue dict supports:
      - `time` (float, seconds)
      - `slot` (str, e.g. 'crinkle', 'vine_boom', 'crunch', 'bgm_cut')
      - `gain` (float, optional multiplier, default 1.0)
      - `max_dur` (float, optional max clip duration override)
      - `synth_dur` (float, optional synth duration)
      - `seed` (int, optional synth seed)
      - `pitch` (float, optional chew pitch)
    """
    cfg = load_sfx_config(sfx_dir)
    n = int(SR * total_dur)

    bgm, slot_status = build_bgm_track(
        total_dur=total_dur,
        sfx_dir=sfx_dir,
        cfg=cfg,
        bgm_mute_sec=bgm_mute_sec,
        act3_start_sec=act3_start_sec,
        episode=episode,
    )

    sfx_bus = np.zeros((n, 2), dtype=np.float32)
    duck_slots = set(cfg.get("duck_slots", []))
    duck_windows: List[Tuple[int, int]] = []

    # Cache loaded real clips per (filepath, max_dur_override)
    clip_cache: Dict[Tuple[str, Optional[float]], np.ndarray] = {}
    slot_files_cache: Dict[str, List[str]] = {}
    slot_counters: Dict[str, int] = {}

    for cue in cues:
        slot = cue["slot"]
        if slot in ("bgm_cut", "bgm_start"):
            continue
        t_sec = float(cue["time"])
        gain = float(cue.get("gain", 1.0))
        idx = int(round(t_sec * SR))
        if idx < 0 or idx >= n:
            continue

        if slot not in slot_files_cache:
            slot_files_cache[slot] = discover_slot_files(sfx_dir, slot, episode=episode)

        v_idx = slot_counters.get(slot, 0)
        slot_counters[slot] = v_idx + 1

        files = slot_files_cache[slot]
        if files:
            fpath = files[v_idx % len(files)]
            max_dur_ov = cue.get("max_dur")
            key = (fpath, max_dur_ov)
            if key not in clip_cache:
                slot_cfg = cfg.get("slots", {}).get(slot, {})
                clip_cache[key] = prepare_real_sfx(fpath, cfg, slot_cfg, max_dur_override=max_dur_ov)
            clip = clip_cache[key]
            if slot not in slot_status:
                if len(files) == 1:
                    slot_status[slot] = f"REAL ({os.path.relpath(files[0], sfx_dir)})"
                else:
                    slot_status[slot] = f"REAL ({len(files)} variants)"
        else:
            clip = synth_fallback_stereo(slot, cue, v_idx)
            if slot not in slot_status:
                slot_status[slot] = "SYNTH fallback"

        end = min(n, idx + len(clip))
        sfx_bus[idx:end] += clip[: end - idx] * gain

        if slot in duck_slots and (bgm_mute_sec is None or t_sec < bgm_mute_sec):
            duck_end = min(n, idx + min(len(clip), int(SR * 0.90)))
            duck_windows.append((idx, duck_end))

    duck_env = _build_duck_envelope(n, duck_windows, float(cfg.get("bgm_duck_db", -3.5)))
    mix = bgm * duck_env[:, None] + sfx_bus

    # Gentle safety soft-clipper before loudnorm prevents harsh digital overs
    peak = float(np.max(np.abs(mix)))
    if peak > 0.92:
        mix = np.tanh(mix * (0.98 / peak) * 1.12) * 0.92

    if apply_loudnorm:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            tmp_raw = tf.name
        try:
            _write_stereo_wav_16bit(mix, tmp_raw)
            master_wav_loudnorm(
                tmp_raw,
                out_wav,
                target_lufs=float(cfg.get("target_lufs", -14.0)),
                true_peak_db=float(cfg.get("true_peak_db", -1.0)),
                lra=float(cfg.get("loudness_range", 9.0)),
            )
        finally:
            if os.path.exists(tmp_raw):
                os.remove(tmp_raw)
    else:
        _write_stereo_wav_16bit(mix, out_wav)

    return slot_status


def remux_audio_onto_mp4(video_mp4: str, wav_path: str, out_mp4: str):
    """Losslessly replace audio on an existing MP4 (`-c:v copy` — zero video quality loss!)."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    # Handle in-place replacement safely via temporary file
    in_place = os.path.abspath(video_mp4) == os.path.abspath(out_mp4)
    target = out_mp4 + ".tmp_remux.mp4" if in_place else out_mp4
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", video_mp4,
        "-i", wav_path,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", str(SR),
        "-shortest",
        "-movflags", "+faststart",
        target,
    ]
    subprocess.run(cmd, check=True)
    if in_place:
        os.replace(target, out_mp4)


def print_slot_report(episode: str, slot_status: Dict[str, str]):
    real_cnt = sum(1 for v in slot_status.values() if v.startswith("REAL"))
    total_cnt = len(slot_status)
    print(f"\n=== Audio Mix Slot Report [{episode}] ({real_cnt}/{total_cnt} real custom clips) ===")
    for slot, status in slot_status.items():
        tag = "REAL " if status.startswith("REAL") else "SYNTH"
        print(f"  [{tag}] {slot:<12s} -> {status}")
