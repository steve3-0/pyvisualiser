# Handover Briefing & Continuation Prompt

```markdown
# Architectural Handover: `pyvisualiser`

## 1. Project Background & Context
* **Repository:** `pyvisualiser` — a high-performance, GPU-accelerated audio visualization framework written in Python (ModernGL 5.8+ / Pygame 2.6+ / OpenGL Core 3.3).
* **Dual Target Platforms:** Embedded Hi-Fi preamplifier console (Raspberry Pi 5 / Broadcom VideoCore VII KMS-DRM/Wayland on an ultrawide 1280x400 panel) and Desktop floating audio widget (macOS Cocoa/OpenGL Core 3.3).
* **Current Status:** Phases 1 through 6 are fully complete, verified, and committed. Phase 7 has completed Tasks 7.1 (the `/modules` library extraction), 7.2 (`lock_aspect` geometry hardening), and 7.3 (state-machine envelope resolution). All regression suites and hero screens (`--hero`, `--meta`, `--vua`, `--spectrum`, `--back`, `--presets`) pass cleanly.

---

## 2. Core Architectural Design Decisions & Invariants

### 1. The 4-Tier Hierarchy (The Core Mental Model)
```
[Profiles (Tier 1)]  ───► Hardware contexts, themes, atmosphere & master defaults.
         │
[Modules (Tier 2)]   ───► Reusable compound building blocks (Layout + Pre-bound Visuals).
         │
[Presets (Tier 3)]   ───► Immutable material styling packages (VUMeterStyle, BarStyle).
         │
[Primitives (Tier 4)]───► Atomic visualizers (VUDialMeter, SpectrumFrame) & framers (Col/Row).
```

### 2. State-Machine Envelope Resolution (`resolve_frame_envelope`)
Every visualizer calls `self.resolve_frame_envelope(parent, config, visuals, *, patch_config, patch_visuals)`.
* **Resolution Precedence:**
  $$\text{Caller (config/visuals)} > \text{Component Patch} > \text{Parent Context} > \text{Profile Defaults} > \text{Class Fallbacks}$$
* **Direct Style Binding (`STYLE_TYPE`):** Component classes declare their target style class (e.g. `VUDialMeter.STYLE_TYPE = VUMeterStyle`, `MetaImages.STYLE_TYPE = ImageStyle`). The profile lookup matches directly on `STYLE_TYPE`, eliminating fuzzy string aliasing.
* **Component Blacklist (`NON_CARD_TYPES`):** Text lines (`TextFrame`, `MetaText`), layout framers (`ColFramer`, `RowFramer`), and internal timecode scrubbers (`PlayProgressFrame`, `TimecodeFrame`) are blacklisted from auto-outlines, preventing the "Russian nesting doll" matrix of boxes inside boxes.
* **Declarative Opt-Out (`config=NOPROFILE`):** Passing `config=NOPROFILE` or `FrameConfig(outline=False)` provides an explicit, self-documenting mechanism to strip profile styling and render raw visual primitives.

### 3. The Classical Box Model in `Geometry`
Four concentric rectangular boundaries are computed mathematically:
$$\text{Cell Bounds} \xrightarrow{\text{margin}} \text{Outline / Glow (abs\_outline)} \xrightarrow{\text{padding}} \text{Content (abs\_rect / canvas\_coords)}$$
* `abs_outline()` renders at `bounds - margin` (giving glowing bezels breathing room).
* `abs_background()` renders inside `outline_w`.
* `abs_rect()` / `canvas_coords()` insets by `margin + outline_w + padding`.
* `lock_aspect`: Tri-state `Union[float, bool, None]`:
  * `False` / `None`: Fluid stretch across allocated cell.
  * `float`: Strict mathematical width/height constraint (e.g. `1.0` for square, `4/3` for VU dials).
  * `True`: Automatic resolution matching the component's `INTRINSIC_ASPECT_RATIO` or image asset dimensions.

### 4. Telemetry Snapshot Ingestion (Decoupled from `self.platform.*`)
* `AudioSnapshot` and `MediaSnapshot` are immutable, frozen, thread-safe value objects pumped top-down once per frame: `ScreenController.run()` ➔ `Screen.update_screen(audio, media)` ➔ `Frame.draw()`.
* `AudioSnapshot` is self-describing: it carries dynamic sample-rate metadata (`bin_bandwidth`, `floor_db`, `dyn_scale`) so `pack_fft()` calculates calibrated octave bands at 44.1 kHz, 96 kHz, or 192 kHz without referencing hardware.
* All leaf components (`vumeters.py`, `spectrum.py`, `oscillogramme.py`, `backgrounds.py`) consume snapshots directly.

### 5. Multi-Pass Decoupled Surface Rendering (`backgrounds.py`)
* Card drop shadows and additive glows render via `geometry_pass` *before* the card surface renders, allowing cards to have both drop shadows and complex procedural GLSL shader surfaces without mutual exclusion.
* `BackgroundStyle` embeds `image: Optional[ImageStyle]` (replacing `texture_opacity`), unlocking native C-accelerated Gaussian blur (`pygame.transform.gaussian_blur`) for ambient backdrops and album art reflections.

---

## 3. Pending Architectural Decisions & Parked Items

1. **Decouple `Image` from `Frame` (Task 7.4):**
   * *Problem:* `Image` in `components.py` currently accepts `parent: Frame` and calls `parent.abs_rect()` to determine target size, which ties an asset loader to the layout tree and caused premature initialization bugs in `VUDialMeter`.
   * *Target State:* Make `Image` a pure surface loading/scaling/caching utility. Introduce a shared static surface cache (`Image._surface_cache`) and a static dimension inspector (`Image.get_aspect_ratio(path)`), moving sizing responsibility strictly to the calling frame (`ArtFrame`).
2. **Component vs. Visualizer Classification for `Bar`:**
   * *Analysis:* `Bar` in `components.py` currently inherits from `Frame` just to borrow coordinate scaling, causing it to register as a subframe in `parent.frames`.
   * *Target State:* `Bar` is a **Component Primitive** (like `Line` or `Box`), not a Data Visualizer. It should inherit from `Geometry` (or be a pure component), while data-binding lives exclusively in `VUFrame` and `BarFrame`.
3. **Phase 8: Rationalization of `backgrounds.py`:**
   * *Problem:* A 400-line GLSL fragment shader (`FRAGMENT_TEMPLATE`) is embedded directly in Python strings inside `backgrounds.py`.
   * *Target State:* Extract raw shader templates into `.frag` asset files in `assets/shaders/`. `backgrounds.py` will purely act as a uniform bridge and compositor pass manager.

---

## 4. Master Overall Phase & Task Plan

```
[Phase 1 to 6: Foundations, Presets, Profiles & Snapshots] ─────► COMPLETED & COMMITTED
                                      │
                                      ▼
[PHASE 7: ARCHITECTURE HARDENING, MODULE LIBRARY & MASTER PURGE]  <══ CURRENT FOCUS
  ├── 7.1 Compound Frame Migration to `/modules` Library        ► COMPLETED & VERIFIED
  │     ├── `spectrum_modules.py`: StereoSpectrumModule, DualSpectrumModule
  │     ├── `vu_modules.py`: StereoVUBarModule, DualAnalogueVUModule, FlippedVUModule
  │     ├── `metadata_modules.py`: TrackHeroModule, ProgressScrubberModule
  │     └── `oscillogramme_modules.py`: MirroredWaveformModule
  ├── 7.2 Core Aspect & Geometry Hardening (`lock_aspect`)      ► COMPLETED & VERIFIED
  ├── 7.3 Rule-Driven State Machine for `resolve_frame_envelope()`► COMPLETED & VERIFIED
  │
  ├── 7.4 Decouple `Image` from `Frame` & Clean `Bar` Component  <══ IMMEDIATE FOCUS
  │     ├── Add shared `Image._surface_cache` & static `Image.get_aspect_ratio()`
  │     ├── Remove `parent: Frame` dependency from `Image`
  │     └── Re-base `Bar` to inherit from `Geometry` rather than `Frame`
  ├── 7.5 Master Purge: Dictionary Unpacks & Loose Args/Kwargs
  │     ├── Eliminate `**kwargs` & legacy dict unpacking in Outlines & Backgrounds
  │     └── Purge loose `*args` and `**kwargs` across Frame & Framers
  └── 7.6 Eliminate Platform Attribute Snooping & Dead Code
                                      │
                                      ▼
[PHASE 8: GLSL SHADER PIPELINE & BACKGROUND RATIONALISATION]
  ├── 8.1 Clean GLSL Preamble & Dynamic Uniform Bridge (Audio/Time/Resolution)
  ├── 8.2 Rationalise `backgrounds.py` (Strip 400-line embedded shader into asset files)
  ├── 8.3 Full-Screen Multi-Pass Bloom (Dual Kawase FBO Pyramid)
  └── 8.4 Hardware Optical Passes (Dial glass sheen, dynamic shadows, CRT decay)
                                      │
                                      ▼
[PHASE 9: QA SUITE, SYSTEM INTEGRATION & THREE-TIER DOCUMENTATION]
  ├── 9.1 Master Unified Test Runner (`run_tests.py` / pytest harness)
  ├── 9.2 Headless Full-System Integration Test (Audio + Metadata + Render loop)
  ├── 9.3 Three-Tier `docs/API_REFERENCE.md` (Tutorial -> Advanced -> Reference)
  └── 9.4 Baseline Freeze & v2.1.0 Tagging
                                      │
                                      ▼
[PHASE 10: REAL-TIME INTERACTIVE DESIGN TOOL (HUD)]
  ├── 10.1 Zero-leak persistent texture HUD overlay pass
  ├── 10.2 Dynamic parameter propagation engine (live tuning of bloom, edge-light, shadows)
  └── 10.3 Single-Key Python Preset Code Serializer ('S' key)
```

---

## 5. Continuation Prompt for the New Thread

Copy and paste the prompt below into the next session to resume work seamlessly:

```markdown
You are acting as an Elite Principal Software Architect and Lead Systems Engineer on the `pyvisualiser` project.

We are continuing development under Phase 7: Architecture Hardening, Module Library & Master Purge.

### Status Checkpoint
1. Phases 1 through 6 are completed and committed.
2. The `/modules` library (Task 7.1) has been extracted and verified with the new module test harness.
3. The box model (`margin`, `padding`, `lock_aspect`) and the state-machine `resolve_frame_envelope()` (Tasks 7.2 & 7.3) are operating cleanly.

### Immediate Objective
Execute Task 7.4 (Decoupling `Image` from `Frame` & cleaning the `Bar` component primitive):
1. Convert `Image` in `src/pyvisualiser/core/components.py` into a pure, decoupled surface loader/scaler/cacher with a class-level `_surface_cache` and static `get_aspect_ratio(path)` inspection, removing its direct `parent: Frame` dependency.
2. Re-base `Bar` in `src/pyvisualiser/core/components.py` to inherit from `Geometry` instead of `Frame`, formalizing it as a pure rendering primitive.
3. Verify changes using the test suite (`python tests/run.py --hero --meta --vua --presets`).

Please review the codebase state and proceed with the execution of Task 7.4.
```
```