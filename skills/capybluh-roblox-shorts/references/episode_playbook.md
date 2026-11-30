# Capybluh Viral Formula, Expression Catalog, SFX Catalog & Episode Playbook

## 1. The 5-Part Viral `@capybluh` Formula
1. **Zero Spoken Dialogue:** Universal visual slapstick + bold 2D cartoon expressions + punchy Foley SFX works across every language worldwide.
2. **Instant 0.0s Visual Hook + Signature Set:** Always open inside the exact same cozy daylight living room (oak tabletop at bottom 27%, mottled plaster wall, 11–12% right Venetian blinds, chevron pillow) for instant channel recognition.
3. **Rule-of-Three Escalation (16.0s = 480 frames @ 30fps, 9:16):**
   - **Act 1 (`F1–F160`, White Title e.g. `2000`):** Joyful anticipation → absurd abundance reveal (`shocked_huge` + camera shake + sparkle chime) → blissful puffy-cheek `)m(` chewing.
   - **Act 2 (`F161–F320`, White Title e.g. `2026`):** Hard cut reset (`whoosh`) → relatable underwhelming modern reality → iconic raised-eyebrow side-eye (`skeptical_brow` + slide-whistle "huh?") → grumpy `chew_meh`.
   - **Act 3 (`F321–F480`, RED `#E81A1A` Title e.g. `2050`):** Hard cut reset → absurd extreme exaggeration → **BGM suddenly cuts dead** → sub-bass **Vine Boom** + camera shake + twitching `crazy_disbelief` double-take → deadly 4th-wall stare straight at the viewer.
4. **Snappy Motion Polish:** 5-frame title scale pop-in (`0.76 → 1.09 → 1.03 → 0.99 → 1.00`), decaying camera shakes on reveals/booms, natural 4-frame eye blinks, and rhythmic squash-and-stretch chewing.
5. **Consistent Branding:** Translucent `Fredoka-Bold` channel handle watermark centered at `y=87%` on the honey-oak tabletop (easily re-stamped on existing raw renders in ~35s via `--post`).

## 2. All 14 Cartoon Face Presets (`scripts/face_engine.py`)

Pass `(frame, preset_name, kwargs_dict)` tuples to `render_face_sequence()`:

| Preset | Comedy Beat |
|---|---|
| `neutral_roblox` | Friendly classic Roblox establishing smile |
| `curious_cat` | Cute `:3` cat mouth inspecting a snack/object |
| `excited_open` | Happy `^ ^` curved eyes + wide joyful grin |
| `happy_squint` | Energetic `> <` squeeze-eyes while ripping/pouring |
| `shocked_huge` | Giant asymmetric bug-eyes + jaw drop reveal |
| `bliss_eat` | Joyful `^ ^` eyes + open mouth chomping food |
| `chew_happy` | Signature `^ ^` + animated puffy-cheek `)m(` chewing |
| `pour_tiny_o` | Focused tall ovals + surprised tiny `o` mouth |
| `skeptical_brow` | Raised-eyebrow + flat half-lidded side-eye glare |
| `chew_meh` | Tired squinting eyes + slow unimpressed `)m(` chewing |
| `suspicious` | Narrowed angled brows staring down suspiciously |
| `crazy_disbelief` | Signature giant twitching bug-eye + furious squint-eye punchline |
| `scream_panic` | Extreme wide-eye + open screaming mouth (air blast / shock) |
| `smug_rizz` | Confident arched-brow smirk (lucky / flex skits) |

**Useful kwargs:** `look_x` (`-1..+1`), `look_y` (`-1..+1`), `eye_l_scale`, `eye_r_scale`, `jitter_amp` (`1.4..2.3`), `snap: True` (instant cut), `trans_frames` (morph frames), `mouth_style`, `mouth_open`, `brow_r_y`.

## 3. Copyright-Free Cartoon Foley SFX & BGM (`scripts/post_and_audio.py`)

Pass `(time_sec, sfx_array, gain)` tuples to `mix_and_save_wav(total_dur, events, out_wav, bgm_mute_sec=...)`:

- `sfx_wrapper_crinkle(dur, seed)` — Snack wrapper rustle
- `sfx_foil_rip(dur, seed)` — Snappy bag/foil tear open
- `sfx_cartoon_pop(f0, f1, dur)` — Bubbly pop (use higher pitches `520->1280` for microscopic items!)
- `sfx_sparkle_wow(dur)` — Magical harp arpeggio reveal (Act 1)
- `sfx_cookie_crunch(dur, seed)` — Multi-transient crisp snack bite
- `sfx_chew_nom(pitch, dur, seed)` — Rhythmic cartoon chew pulse
- `sfx_whoosh(dur, seed)` — Fast act cut transition / air puff / giant wind blast
- `sfx_skeptical_uh(dur)` — Descending slide-whistle "huh?"
- `sfx_vine_boom(dur)` — Deep sub-bass Vine Boom (set `bgm_mute_sec` 0.03s before this!)
- `sfx_eye_twitch_click(dur)` — Sharp comic eye-twitch click for double-takes

## 4. Calibrated LookDev v7b Coordinates (9.39/10 Approved)

- **Rig Location:** `RIG_LOC = Vector((0.06, 0.35, 0.08))` (head crown at `y ≈ 32%`)
- **Seated Legs:** `Thigh.L/R = (-86, 0, 0)`, `Shin.L/R = (86, 0, 0)`
- **Camera Wide Establish:** `loc=(0.04, -8.56, 5.33)`, `rot_deg=(82.4, 0, 0)`, `lens=44.6`
- **Camera Hero Medium:** `loc=(0.04, -8.20, 5.26)`, `rot_deg=(82.4, 0, 0)`, `lens=45.0`
- **Camera Punchline Zoom:** `loc=(0.04, -8.10..-7.88, 5.24..5.20)`, `rot_deg=(82.2..82.0, 0, 0)`, `lens=45.5..46.4`
- **Horizontal L-Forearm Along Oak Table:** `hik_l=(0.38, -1.42, 3.04)`, `l_pole=(3.4, -0.5, 2.75)`
- **Raised L-Hand Presentation:** `hik_l=(0.82, -1.24, 3.68)`, `l_pole=(3.0, -0.1, 3.2)`
- **Clean ~30° Upward Feeding Bite:** `hik_l=(0.30, -1.24, 3.64)`, `l_pole=(3.2, -0.2, 2.9)`
- **Flush Prop Seating on L-Hand (`hand_world("L") + offset`):**
  - Chunky tall item (height `~0.42`): `(+0.12, -0.06, +0.64)`
  - Normal item (height `~0.14`): `(+0.12, -0.06, +0.52)`
  - Flat wafer/crumb on horizontal L-hand: `(+0.18, -0.18, +0.635)`
- **In-Frame Elbow Guardrail:** Keep `r_pole.x >= -2.4` on zoomed beats so the screen-left elbow never clips the left edge!

## 5. 15 Ready-to-Produce Viral Episode Concepts
1. **Burger 2000 vs 2026 vs 2050** (towering triple cheeseburger → thin flat burger → single sesame seed on palm)
2. **Chocolate Bar 2000 vs 2026 vs 2050** (huge thick gold-foil brick → half-size bar → 1 microscopic square)
3. **Soda Can 2000 vs 2026 vs 2050** (giant frosty fizz can → slim half-can → 1 single drop)
4. **Pizza Slice 2000 vs 2026 vs 2050** (overflowing cheesy pepperoni slice → bare crust → single pepperoni crumb)
5. **Ice Cream Cone 2000 vs 2026 vs 2050** (5-scoop tower → 1 tiny scoop → completely empty cone)
6. **iPhone 2000 vs 2026 vs 2050** (indestructible brick → normal phone → invisible glass sheet)
7. **Cereal Box 2000 vs 2026 vs 2050** (overflowing bowl + free toy → half bowl → 1 lone Cheerio)
8. **Donut 2000 vs 2026 vs 2050** (massive frosted donut → tiny ring big hole → literally empty air)
9. **French Fries 2000 vs 2026 vs 2050** (overflowing golden carton → half empty → 1 tiny mini fry)
10. **Candy Wrapper Size vs Actual Candy** (enormous shiny wrapper → microscopic candy)
11. **What Parents See vs What I See** (fast cross-cut POV skit)
12. **When Were You The Luckiest?** (`smug_rizz` snack drop / lucky bounce skit)
13. **My Bed at 7:00 AM vs 3:00 AM** (`chew_meh` exhausted → `crazy_disbelief` wide awake)
14. **Video Games 2000 vs 2026 vs 2050** (instant disc play → 150GB update → `$99.99 DLC to Press Start`)
15. **Trying Not to Laugh at 3 AM** (`neutral_roblox` → `suspicious` → `crazy_disbelief` → `scream_panic`)
