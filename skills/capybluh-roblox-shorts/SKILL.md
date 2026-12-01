---
name: capybluh-roblox-shorts
description: Produces viral @capybluh-style 3D Roblox Noob YouTube Shorts (1080x1920, 30fps, H.264 + AAC) using Blender 4.0 EEVEE, all-quad bendable R6 limbs with 2-bone Arm IK, a 14-preset 30fps 2D cartoon facial animation engine, the signature living room set, procedural props, tight-kerned title pop-ins, copyright-free cartoon Foley SFX/BGM, and a mandatory 2-stage QA Director gate. Use whenever the user wants to create a Roblox Noob animation Short, "2000 vs 2026 vs 2050" shrinkflation skit, Capybluh-style visual comedy video, custom channel watermark re-stamp, or new daily Shorts episodes.
---
# Capybluh-Style 3D Roblox Shorts Production Studio

This skill packages a complete, QA-verified (9.50/10) Blender 4.0 + Python + FFmpeg studio pipeline for producing daily viral `@capybluh`-style vertical YouTube Shorts (`1080×1920`, `30fps`, `16.0s`, zero spoken dialogue, pure universal visual comedy + Foley SFX + quirky BGM).

## Bundled Resources

Retrieve files from this skill using `get_skill_resources(name="capybluh-roblox-shorts", filenames=[...])`:

- **Core Studio Engine (`scripts/`):**
  - `scripts/setup_env.sh` — Idempotent environment installer (`blender`, `ffmpeg`, `xvfb`, `pillow`, `numpy`, `scipy`, `ArchivoBlack-Regular.ttf`, `Fredoka-Bold.ttf`, and 2K textures)
  - `scripts/paths.py` — Portable path resolver (`CAPYBLUH_WORKDIR` or `<work_dir>/studio` auto-detection)
  - `scripts/gen_textures.py` — Procedural 2K oak tabletop (color/bump/roughness), plaster wall, sofa fabric, chevron & lime pillows, Oreo wrapper & embossed wafer textures
  - `scripts/rig_noob.py` — All-quad bendable R6 Roblox Noob rig (`_create_quad_bend_limb` + `CorrectiveSmooth`, native 2-bone Arm IK with 1-axis hinge lock, curved 30fps face decal)
  - `scripts/env_living_room.py` — Signature Capybluh living room set, warm studio daylight, GTAO contact shadows, 9:16 camera (zero wall-bump specks)
  - `scripts/face_engine.py` — Parametric 30fps 2x-supersampled cartoon face renderer (14 presets, smooth morphs, pupil gaze tracking, auto-blinking, animated `)m(` chewing, twitch jitter)
  - `scripts/anim_helpers.py` — Keyframing helpers (`kf_bone`, `kf_obj`, `kf_visibility`, `kf_cam`), impact camera shake (`add_cam_shake`), chewing head-bob (`add_chew_head_bob`)
  - `scripts/post_and_audio.py` — Tight-kerned black-stroked title pop-ins (`ArchivoBlack`, `0.120 * w`, configurable `font_scale`), translucent `Fredoka-Bold` watermark, 10 copyright-free cartoon Foley SFX + quirky pizzicato BGM with Vine Boom music cutoff, FFmpeg H.264 Shorts encoder, and lossless silent-MP4 NLE canvas helpers
  - `scripts/sfx_library.py` — Real viral SFX & BGM drop-in engine (`assets/custom_sfx/`): FFmpeg multi-format decoder, leading-silence auto-trimmer, multi-variant cycling, BGM ducking + hard punchline cutoff, two-pass linear `-14 LUFS` loudnorm mastering, and lossless `-c:v copy` remux
  - `scripts/export_nle_pack.py` — One-command DaVinci Resolve (`.fcpxml` v1.9 + color-coded `.edl` markers) & CapCut (lossless zero-audio MP4 + visual beat-guide overlay MP4 + `.md`/`.csv` cue sheets) exporter AND `--mix-sfx` auto-sync CLI
  - `scripts/render_parallel.py` — Core-pinned (`LP_NUM_THREADS=1`), resumable (`--resume`) multi-worker Blender EEVEE renderer
  - `scripts/make_comparison.py` — 3×3 storyboard QA contact sheet & side-by-side comparison grid builder
- **Complete Reference Episodes & Prop Kits (`scripts/`):**
  - `scripts/props_oreo.py` & `scripts/scene_oreo.py` — Benchmark Short (*Oreo 2000 vs 2026 vs 2050*, QA 9.36/10)
  - `scripts/props_chips.py` & `scripts/scene_chips.py` — Pilot Short #2 (*Chips 2000 vs 2026 vs 2050*, QA 9.39/10; demonstrates multi-state sealed/balloon/open bags, toasted high-contrast snacks, and translucent side-sweeping air puffs)
  - `scripts/props_burger.py` & `scripts/scene_burger.py` — Pilot Short #3 (*Burger 2000 vs 2026 vs 2050*, QA 9.50/10; demonstrates hinged fast-food clamshell cartons, multi-layer triple cheeseburger vs flat mini-burger vs flush palm sesame seed, wider 18/18 in-frame elbow camera framing, and zero-overlap BVH validation)
- **Production Guides & QA Standards (`references/`):**
  - `references/qa_rubric.md` — Ruthless QA Director subagent prompt, 7-dimension scoring rubric (`>= 9.0` avg, `>= 8.5` every category), mandatory 2-stage gate rules, and solved pitfalls
  - `references/episode_playbook.md` — Viral formula, 14-expression table, 10-SFX catalog, calibrated LookDev v7b rig/camera/hand coordinates, and 15 ready-to-produce episode ideas

---

## Step-by-Step Production Workflow

### Step 1: Bootstrap Workspace & Environment
1. Choose a workspace directory (e.g. `WORK_DIR=/home/antigravity/roblox_shorts_studio`, or reuse an existing one if present).
2. Fetch the needed bundled scripts via `get_skill_resources` and write them into `$WORK_DIR/studio/`.
3. Run the idempotent bootstrapper once:
   ```bash
   bash "$WORK_DIR/studio/setup_env.sh" "$WORK_DIR"
   ```
   > **Important Python Environment Note:** Blender uses system Python (which has `bpy`/`bmesh`/`mathutils` only), while `--prep` and `--post` use the workspace `python3` (which has `PIL`, `numpy`, `scipy`). Always keep every episode script cleanly split into `--prep` (regular `python3`), `--build-blend` (`blender --background`), and `--post` (regular `python3`), and guard `bpy` imports with `try/except ImportError` inside prop files that also generate textures.

### Step 2: Design the Episode & Build Procedural Props
Read `references/episode_playbook.md` for the 14 facial expressions, 10 Foley SFX, and calibrated v7b coordinates.
- **Fast Watermark Re-Brand:** To stamp a custom channel handle onto an already-rendered Short without re-rendering Blender (~35s):
  ```bash
  CAPYBLUH_WORKDIR="$WORK_DIR" python3 "$WORK_DIR/studio/scene_oreo.py" --post "$WORK_DIR/renders/oreo_raw" "$WORK_DIR/outputs/oreo_branded.mp4" "yourhandle"
  ```
- **New Episode (`scene_<topic>.py` + `props_<topic>.py`):** Duplicate `scripts/scene_chips.py` (for multi-state bags/particles) or `scripts/scene_oreo.py` (for pour/sleeve skits).
  - **Prop Contrast Rule:** Roblox Noob hands are bright golden-lemon (`#FFDF1C`). Always give food/snacks rich contrasting tones (dark cocoa, toasted golden-brown `#6B2F08`–`#B5651A`, crimson-red/royal-blue packaging trim) so props pop sharply off the yellow hands.
  - **Multi-State Packaging Rule:** If a character opens a sealed bag/wrapper, parent a **sealed crimped mesh** and an **open mouth mesh** under a shared root Empty and toggle visibility cleanly on the rip frame (never show a gaping open hole before ripping!).
  - **Air/Steam/Particle Rule:** Never place opaque white spheres in front of the face! Use Fresnel `LayerWeight -> Facing` translucency (`max alpha 0.34`) and route streams outside `|X| >= 0.72` and above the head crown so facial expressions stay 100% unobstructed.

### Step 3: Animate with the 2-Pass Mathematical Hand-World Baking Pattern
To guarantee **ZERO prop floating, ZERO wrist poke-through, and ZERO elbow clipping**:
1. **Pass 1 (Body, Head, Camera, IK Arms):** Keyframe `cam`, `Torso`, `Head`, `hik_r`, `hik_l`, `pole_r`, `pole_l` across all 480 frames (`16.0s @ 30fps`). Keep `r_pole.x >= -2.4` on zoomed beats so elbows stay inside the 9:16 frame edges. Use ~30° upward feeding angles (`hik_l=(0.30, -1.24, 3.64)`) on eating frames so the forearm never hides the food/mouth.
2. **Pass 2 (Prop Baking):** After Pass 1, loop through each segment every 1–2 frames, call `scene.frame_set(f)` + `bpy.context.view_layer.update()`, compute `hr = arm.matrix_world @ arm.pose.bones["Forearm.R"].tail` (and `hl` for `Forearm.L`), and keyframe held props directly relative to `hr`/`hl` (`offset.y <= -0.42` for back-facing pours so yellow wrists never poke through wrappers).
3. Run `--prep` and `--build-blend`:
   ```bash
   CAPYBLUH_WORKDIR="$WORK_DIR" python3 "$WORK_DIR/studio/scene_<topic>.py" --prep
   CAPYBLUH_WORKDIR="$WORK_DIR" blender --background --python "$WORK_DIR/studio/scene_<topic>.py" -- --build-blend
   ```

### Step 4: MANDATORY Stage 1 — 18-Frame Storyboard QA Gate (~90s)
**NEVER launch a 480-frame 1080p render before passing the 18-frame Storyboard QA Gate!**
1. Render 18 keyframes spanning every beat of Acts 1, 2, and 3 at `540×960`, `samples=4..6`:
   ```bash
   python3 "$WORK_DIR/studio/render_parallel.py" \
     "$WORK_DIR/scenes/<topic>.blend" "$WORK_DIR/qa/<topic>_sb_raw" \
     --frames 1,28,54,76,96,125,161,200,248,281,302,321,360,382,394,405,436,468 \
     --res 540x960 --samples 4 --shadow 1024 --workers 2
   ```
2. Composite titles + watermark onto those 18 frames and build two 3×3 contact sheets (`qa/<topic>_sb_0.png` and `qa/<topic>_sb_1.png`) using `scripts/make_comparison.py`.
3. Inspect BOTH grids via `view_file`, AND define/invoke a read-only `capybluh_qa_director` subagent (using `references/qa_rubric.md`) to audit them ruthlessly.
4. Fix EVERY flagged clipping, contrast, framing, or face-blocking defect and re-verify until **PASS (`>= 9.0` average, `>= 8.5` every category, zero glitches)**.

### Step 5: Full Native `1080×1920 30fps` Production Render & Compositing
- **Optimal Quality/Speed Profile (Verified pixel-identical to 2048/s8 at 1:1 zoom, ~2× faster):**
  - `--res 1080x1920 --samples 4 --shadow 1024 --workers 2 --resume`
  - Remember: Always use `BLENDER_EEVEE` via `xvfb-run` (Ubuntu apt Blender 4.0 has no OpenImageDenoiser for Cycles).
- **CPU-Only VM Reliability Rule:** On a 2-core CPU VM without GPU, 480 native 1080p frames take ~55–65 minutes (~7–8.5s/frame effective across 2 core-pinned `LP_NUM_THREADS=1` workers). Individual shell commands may time out around 10 minutes, so wrap the full render + `--post` command in a shell script launched with `IsDaemon: true`, and monitor completion cleanly with spaced non-polling milestone checks (`--resume` guarantees zero lost frames if restarted).
- Run `--post` to composite 2x-supersampled title pop-ins, translucent bottom watermark, and mastered WAV audio into final YouTube Shorts H.264 MP4 (`-crf 17`, `yuv420p`, `aac 192k`, `+faststart`):
  ```bash
  CAPYBLUH_WORKDIR="$WORK_DIR" python3 "$WORK_DIR/studio/scene_<topic>.py" \
    --post "$WORK_DIR/renders/<topic>_raw" "$WORK_DIR/outputs/<topic>.mp4" "<channel_handle>"
  ```

### Step 6: MANDATORY Stage 2 — Final Video + Audio Sync QA Gate
1. Verify stream specs (`1080×1920`, `30/1 fps`, matching video/audio duration) via `ffprobe`.
2. Watch and listen to the complete finished `.mp4` directly via `view_file`.
3. Submit the finished `.mp4` to the `capybluh_qa_director` subagent to score all 7 dimensions (including SFX timing and sudden BGM cutoff into the Act 3 Vine Boom). Only deliver the video to the user once it achieves **FINAL PASS (`>= 9.0` average, `>= 8.5` every category, zero visual/audio glitches)**.

### Step 7: Upgrading to Real Viral SFX/BGM or NLE Handoff (DaVinci Resolve / CapCut)
- **Workflow A — Drop-In Real Viral SFX Auto-Sync (Zero NLE editing):**
  Drop real `.mp3`/`.wav`/`.m4a`/`.ogg`/`.flac` files into `$WORK_DIR/assets/custom_sfx/` using canonical slot names (`bgm_main`, optional `bgm_act3`, `crinkle`, `foil_rip`, `whoosh`, `pop`, `pop_tiny`, `sparkle`, `crunch`, `chew`, `skeptical`, `air_blast`, `vine_boom`, `eye_twitch`; multi-variants like `chew_1.wav`, `chew_2.wav` and per-episode folders `assets/custom_sfx/<ep>/` supported), then run:
  ```bash
  CAPYBLUH_WORKDIR="$WORK_DIR" python3 "$WORK_DIR/studio/export_nle_pack.py" all --mix-sfx
  ```
  Automatically trims leading silence, cycles multi-variants, hard-cuts BGM to 0% before Vine Boom #1, masters with two-pass linear `-14 LUFS` loudnorm, and lossless-remuxes (`-c:v copy`) in ~2 seconds. Empty slots cleanly fall back to synthesized Foley.
- **Workflow B — DaVinci Resolve & CapCut Manual Audio Pack:**
  ```bash
  CAPYBLUH_WORKDIR="$WORK_DIR" python3 "$WORK_DIR/studio/export_nle_pack.py" all
  ```
  Exports lossless silent `1080×1920` MP4s (`-an -c:v copy`), 1-click Resolve `.fcpxml` v1.9 timelines, color-coded Resolve `.edl` markers, compact `540×960` CapCut visual beat-guide tracks, and frame-exact `.md`/`.csv` cue sheets into `$WORK_DIR/nle_packs/<ep>/`. Custom episodes can pass `--cues-json <cues.json>`.