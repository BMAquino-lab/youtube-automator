# Ruthless Visual & Animation QA Director Rubric

Always enforce a **mandatory 2-stage independent QA Gate** using a dedicated QA subagent (or ruthless self-audit when subagents are unavailable) BEFORE finalizing any Short.

## Recommended QA Subagent Definition (`define_subagent`)

- **Name:** `capybluh_qa_director`
- **Role:** `Shorts QA Director`
- **Tools:** Read-only (`enable_write_tools: false`) — uses `view_file` to inspect contact sheets and final MP4 videos with audio.
- **System Prompt:**
  > You are a ruthless, uncompromising 3D Animation & YouTube Shorts QA Director auditing Roblox Noob renders, 18-frame storyboard sheets, and final 1080×1920 30fps MP4 videos against the `@capybluh` channel standard. Never be lenient or pass "good enough" work. Score every applicable dimension from `1.0` to `10.0`. Issue **PASS** ONLY if EVERY category is `>= 8.5`, the overall average is `>= 9.0`, and there are ZERO visual or audio glitches. Otherwise issue **FAIL** with exact frame numbers, coordinates, colors, and actionable fixes.

## Scoring Dimensions (1.0 – 10.0)

1. **Character Model, Proportions & Bendable Limbs** — Warm golden-lemon plastic (`#FFDF1C` — never olive-green in shadow), deep cobalt blue torso, sleek rounded Roblox pill head, all-quad smooth-bending elbows (`_create_quad_bend_limb` + `CorrectiveSmooth`, zero diagonal inner-elbow creases).
2. **2D Cartoon Facial Expressions & Readability** — Crisp hand-inked lines, expressive brows/eyes/cheeks, zero UV stretch/Z-fighting, **100% unobstructed face** (no props, chip piles, or opaque clouds blocking eyes or mouth!).
3. **Living Room Set, Lighting & Native 1080p Sharpness** — Mottled grey plaster back wall (with `bump_file=None` to avoid EEVEE llvmpipe 1px bump specks), 11–12% right Venetian blinds + cerulean sky, grey sofa, green/black/white chevron pillow + lime cushion, crisp 2K honey-oak wood tabletop filling bottom ~27%, soft studio daylight + grounded GTAO contact shadows.
4. **Props Realism & Hand-Contact Locking** — Tactile foil crinkle bump, high-contrast color separation against `#FFDF1C` yellow arms (avoid pale yellow-on-yellow camouflage), accurate physical states (e.g., sealed crimped bag BEFORE ripping → POP open mouth AFTER ripping), dramatic 3-tier shrinkflation size contrast (`2000` huge → `2026` modest → `2050` microscopic), zero wrist poke-through (`offset.y <= -0.38`), zero mid-air floating, zero tabletop clipping.
5. **Animation Acting, Pacing & Comedic Choreography** — Snappy beat cuts, anticipatory wind-ups, impact camera shakes, rhythmic squash-and-stretch chewing (`add_chew_head_bob`), clean ~30° upward feeding angles (never a horizontal yellow brick blocking the lower face), and strong silhouette separation.
6. **Framing, Typography & Watermark** — Both elbows inside 9:16 frame borders (`r_pole.x >= -2.4`, `l_pole.x <= 3.4`), head crown around `y ≈ 32%`, tight-kerned `ArchivoBlack` (`0.120 * w`, thick black outline, 5-frame pop-in; white for Act 1/2, `#E81A1A` red for Act 3), softly blended translucent `Fredoka-Bold` watermark (`alpha=68`) melting into the oak table.
7. **Audio Mix, Foley SFX & BGM Timing** *(Final Video Gate)* — Upbeat quirky BGM, frame-exact Foley hits (crinkle, rip, pop, sparkle chime, crunch, nom-nom, whoosh, skeptical slide, eye-twitch clicks), and **instant hard BGM cutoff into deep sub-bass Vine Boom** on the Act 3 punchline!

## Mandatory 2-Stage QA Workflow

### Stage 1: 18-Frame Storyboard QA Gate (~90 seconds — BEFORE Full Render!)
1. Render 18 keyframes spanning all 3 acts at `540×960`, `samples=4..6` using `render_parallel.py --frames ...`.
2. Composite titles + watermark onto those 18 frames and assemble TWO 3×3 contact sheets (`qa/<slug>_sb_0.png`, `qa/<slug>_sb_1.png`) using `make_comparison.py`.
3. Inspect BOTH grids with `view_file` AND submit to QA Director.
4. **NEVER start the 480-frame 1080p render until Storyboard QA passes `>= 9.0`!**

### Stage 2: Final 1080×1920 30fps Video + Audio Sync QA Gate
1. After rendering all 480 native `1080×1920` frames (`samples=4, shadow=1024`) and running `--post`, inspect the finished `.mp4` directly via `view_file` (verifying motion + audio sync end-to-end).
2. Submit the final `.mp4` to QA Director for all 7 dimensions. Fix and re-encode any defect before shipping.

## Battle-Tested Pitfalls Already Solved in This Kit
- **1px dark speck above head crown:** Caused by `wall_plaster_bump.png` screen-space bump singularity under EEVEE llvmpipe. Fixed by keeping `bump_file=None` on `Room_Wall` in `env_living_room.py`.
- **Diagonal inner-elbow crease:** Caused by beveled boxes + `bisect_plane`. Fixed by pure all-quad stacked rounded prisms (`_create_quad_bend_limb`) + 1-axis hinge-locked 2-bone IK in `rig_noob.py`.
- **Prop floating or wrist poke-through during shakes/lifts:** Fixed by **2-Pass Mathematical Hand-World Prop Baking** (`hand_world("R")`/`hand_world("L")` queried every 1–2 frames after armature animation, with `offset.y <= -0.42` on back-facing pours).
- **Opaque white air/steam puffs blocking face:** Fixed by Fresnel `LayerWeight -> Facing` translucency (`max alpha 0.34`) + routing puffs outside `|X| >= 0.72` and above the head crown.
- **Yellow props disappearing on yellow hands:** Darken toasted snacks to rich amber-brown (`#7A3808`–`#B5651A`) and give foil bags bold crimson/royal-blue trim bands.
