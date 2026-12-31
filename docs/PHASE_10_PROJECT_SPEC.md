# Phase 10 — Project and Acceptance Specification

**Status:** Initial baseline, derived from the repository snapshot supplied for Phase 10.  
**Target release:** To be agreed after the baseline and platform acceptance runs.  
**Scope:** The `pyvisualiser` Python package, its public API, real-time audio analysis, rendering pipeline, visualiser components, metadata integration, and supported desktop/embedded display environments.

## 1. Product definition

`pyvisualiser` is a Python framework for building real-time audio-led visual displays. It combines audio capture and analysis, reusable layout and visualiser components, configurable styles and presets, media metadata, and a rendering/display layer. The intended deployment contexts include desktop playback and embedded Hi-Fi front panels.

The project should be evaluated as both:

- a reusable Python library with a stable, understandable public API; and
- a real-time application subsystem that must remain responsive, stable, and visually correct while audio and metadata change.

## 2. Design principles

1. **Cross-platform behaviour:** common library and DSP behaviour should not depend on the host display backend.
2. **Real-time responsiveness:** audio acquisition and analysis must not introduce avoidable blocking or unbounded backlog into the render loop.
3. **Predictable resource ownership:** graphics resources, audio streams, threads, and external endpoint connections must have explicit and testable lifecycles.
4. **Declarative composition:** frames, components, styles, and presets should support composition without requiring application-specific rendering code.
5. **Compatibility:** public exports and documented constructor/configuration behaviour must be tested. Breaking changes require an explicit versioning and migration decision.
6. **Measured performance:** performance changes are judged against repeatable workloads and recorded baselines, not visual impression alone.
7. **Graceful degradation:** unavailable audio devices, metadata endpoints, optional assets, or unsupported rendering capabilities should produce controlled errors or documented fallback behaviour.

## 3. Architecture inventory (snapshot)

| Area | Main source location | Responsibility |
|---|---|---|
| Package facade | `src/pyvisualiser/__init__.py` | Public imports and `__all__` exports |
| Audio capture / DSP | `core/processaudio.py` | PyAudio capture, analysis, FFT, VU and spectral data |
| Audio buffering | `core/audio_ring_buffer.py` | Circular sample buffer between capture and processing |
| Display / backend | `core/displaydriver.py` | Pygame display setup, graphics drivers and geometry rendering |
| Rendering | `core/render.py`, `core/glwrapper.py` | ModernGL context, render targets, passes and compositing |
| Backgrounds | `core/backgrounds.py` | Background textures and shader effects |
| Layout / components | `core/framecore.py`, `core/frame_config.py`, `core/components.py` | Frame hierarchy, geometry, declarative configuration and primitives |
| Styles | `styles/` | Style definitions, palettes, snapshots and ballistics |
| Visualisers | `visualisers/` | Spectrum, VU, metadata, progress, text and advanced visualisers |
| Modules | `modules/` | Higher-level reusable visualiser modules |
| Presets / profiles | `presets/`, `profiles/`, `core/profile.py` | Reusable configurations and display profiles |
| Metadata endpoint | `endpoints/roon.py` | Roon integration |

This inventory is a starting point, not a guarantee that every module is independently reusable or that all listed functionality is covered by the current public API.

## 4. Platform support model

Platform support must be described at three distinct levels:

- **Portable functional support:** data processing, layout calculations, style validation, profile logic, and API behaviour that can be tested without a physical display.
- **Backend support:** rendering and window/display behaviour exercised against the actual graphics and SDL backend available on the host.
- **Hardware acceptance:** tests that require the target device, display, audio interface, operating-system configuration, or long-running operation.

The supplied snapshot contains a `GraphicsDriverPi` implementation using a Pygame surface and KMS/DRM display path, and a separate `GraphicsDriverGL` implementation using ModernGL. The repository must not be documented as using a unified Pi OpenGL ES driver until the checked-in implementation confirms that architecture. Reconcile this with the current working tree before publishing a platform support claim.

The macOS and Raspberry Pi test environments should be recorded with OS version, Python version, dependency versions, SDL video driver, graphics API/version, GPU/renderer, display resolution, and audio device/sample rate.

## 5. Functional acceptance

### 5.1 Public API

- Package imports and documented public exports are available in a supported installation.
- Public constructors accept documented inputs and reject invalid inputs predictably.
- Defaults, enum values, aliases, and legacy compatibility behaviour are covered by tests.
- `__all__` and API documentation agree with the actual package facade.
- Examples in the documentation can be imported or executed in a controlled environment.

### 5.2 Layout and components

- Frame hierarchies can be composed, resized, and traversed deterministically.
- Geometry calculations are correct for representative aspect ratios, padding, alignment, scaling, and nested frames.
- Components handle boundary values, empty content, missing assets, and repeated updates.
- Drawing operations are submitted to the intended renderer and do not leak state into later operations.

### 5.3 Styles, presets, and profiles

- Style defaults and validation are tested for each public style type.
- Nested configuration objects do not unintentionally share mutable state between instances.
- Presets and profiles can be loaded and applied consistently.
- Deprecated aliases remain tested for the documented compatibility period.

### 5.4 Audio and DSP

- Ring-buffer reads/writes preserve sample order across wrap boundaries and overflow.
- Audio capture callback work is bounded and does not perform avoidable blocking operations.
- Audio processing handles silence, full-scale input, stereo channels, and expected sample formats.
- FFT output has the documented length, frequency-bin mapping, normalisation, and channel semantics.
- Spectrum band aggregation handles empty bands, DC exclusion, and the Nyquist boundary safely.
- DSP tests use deterministic generated signals: silence, impulse, bin-centred sine, off-bin sine, two-tone signal, white noise, and pink noise.
- Latency is measured from the actual capture window and hop configuration; the configured transform size alone is not treated as end-to-end latency.

**FFT decision:** the accepted product choice is a 4,096-point FFT as a practical balance between spectral information and visual responsiveness. The supplied archive does not currently implement that decision: `processaudio.py` declares `FRAME = 1024`, `NUMPADS = FRAME`, and computes `padded_len = FRAMESIZE//2 + NUMPADS` with `FRAMESIZE = FRAME * CHANNELS`. This currently evaluates to 2,048, not 4,096. The implementation and the intended meaning of `FRAME` (per-channel samples versus interleaved stereo samples) must be reconciled before FFT acceptance tests are finalised. Tests must assert the actual transform length and bin spacing from the agreed DSP contract, not infer them from a comment.

### 5.5 Rendering and graphics resources

- Shader source compiles on each supported graphics backend/version.
- Shader failures report the pass/effect, backend, generated source or source identifier, and driver diagnostic.
- Render targets and textures are created, resized, replaced, and released without leaks.
- Render passes establish or restore the GL state they depend on.
- Compositing order, alpha convention, blend mode, bloom, tone mapping, FXAA, masks, and UI ordering are specified and tested.
- Visual regression uses platform-specific reference images and tolerances where GPU output is not bit-identical.

### 5.6 Metadata and external integrations

- Metadata parsing and state transitions are tested independently of a live Roon Core.
- Endpoint reconnect, missing metadata, artwork failure, and track changes are exercised with mocks or fixtures.
- Live endpoint/hardware tests are kept separate from deterministic unit tests.

## 6. Non-functional acceptance

### 6.1 Frame performance

Record, for each workload and platform:

- median, p95, and p99 frame time;
- percentage of frames exceeding the target frame budget;
- count and duration of stalls above 33 ms and 50 ms;
- CPU utilisation and process RSS;
- GPU utilisation or available proxy metrics;
- startup and first-frame time.

Do not adopt a universal numeric threshold until target FPS, display resolution, workload, and hardware have been fixed. The first run establishes the baseline; later release gates should use explicit budgets and a documented tolerance.

### 6.2 Audio performance

Record callback duration, input overflows/underruns, processing backlog, capture-to-visualisation latency, and recovery after device loss/reconnection.

### 6.3 Stability and resource use

- No monotonic growth in texture, buffer, framebuffer, thread, or process memory counts during a defined soak run.
- Repeated profile changes, screen changes, artwork changes, and display resizes do not accumulate resources.
- Shutdown closes audio streams, worker threads, endpoint clients, and graphics resources deterministically.
- Thermal state and throttling are recorded during Raspberry Pi acceptance runs.

## 7. Workload matrix

At minimum, performance and visual acceptance should cover:

1. Static/simple screen with minimal drawing.
2. Spectrum display with stereo and mono aggregation.
3. Analogue VU meter and digital/segmented meter.
4. Metadata and album-art screen with repeated artwork changes.
5. Full-screen procedural shader background.
6. Texture plus background effects and bloom/compositing.
7. Advanced/high-fill-rate visualisers (including the project's demanding showcase screens).
8. Screen transitions and profile changes while audio is active.
9. Silence and low-level audio, where noise-floor behaviour is visible.

## 8. Release gates

A release candidate is acceptable only when:

- deterministic unit and API tests pass on the supported Python versions;
- common integration tests pass on macOS and Raspberry Pi;
- backend-specific graphics tests pass on each declared backend;
- no known critical resource leak or unbounded queue/backlog remains;
- performance results meet agreed budgets or have an explicitly accepted exception;
- hardware acceptance and soak results are recorded;
- documentation and examples match the shipped API and implementation.

## 9. Explicitly out of scope for the initial Phase 10 baseline

New visual effects, Ambilight, screen morphing, live preset tuning, and other feature expansion should not be mixed into the initial test-baseline work. They can be separately prioritised after the current architecture and acceptance criteria are measurable.
