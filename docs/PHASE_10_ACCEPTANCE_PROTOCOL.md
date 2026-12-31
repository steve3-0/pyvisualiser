# Phase 10 — Acceptance and measurement protocol

This document complements `PHASE_10_PROJECT_SPEC.md`, `TESTING.md`, and
`PHASE_10_API_TEST_MATRIX.md`. It separates repeatable automated tests from
measurements that must be taken on the target hardware.

## 1. Test layers

| Layer | Environment | Entry point | Expected use |
|---|---|---|---|
| Deterministic unit/API | Mac or Linux | `python -m pytest` | Every change |
| CPU integration | Mac or Linux | `python -m pytest` | Every change affecting data flow |
| GL resource contracts | Fake context | `python -m pytest` | Every rendering change |
| Real GL/shader acceptance | Mac + Pi | Hardware/backend test procedure | Shader or compositor changes |
| Performance baseline | Mac + Pi | `benchmark_audio_ring_buffer.py` plus application instrumentation | Before optimisation and before release |
| Soak | Mac + Pi | `PYVISUALISER_RUN_SOAK=1 python -m pytest tests/phase10/test_ring_buffer_soak.py` | Before release |
| Visual regression | Fixed Mac and fixed Pi | Screenshot capture + `tools/compare_render.py` | Visual changes and release candidates |

## 2. Functional acceptance areas

### Geometry and layout

- Geometry remains within parent bounds after scaling and aspect locking.
- Parent origins are retained when converting local to normalised coordinates.
- Margin, outline and padding are applied consistently to the content rectangle.
- `FrameConfig` remains immutable and changes produce a new configuration.
- Nested dataclass patches preserve unspecified values and do not mutate the base style.

### Audio and DSP

- Snapshot payloads resolve left, right and mono channels consistently.
- Empty telemetry has safe zero/empty defaults.
- Windowed analysis and queueing do not block the capture callback.
- The accepted FFT design is 4,096 points. Test the actual current implementation for:
  - output length and bin spacing at each supported sample rate;
  - DC and Nyquist handling;
  - coherent sine amplitude and frequency-bin placement;
  - leakage/window behaviour;
  - silence, white noise and pink-noise response;
  - stereo isolation and mono aggregation;
  - end-to-end hop latency and update cadence.
- Do not infer the 4,096-point transform length solely from the input frame size. Assert the actual `rfft` length used by the implementation.

### Rendering

- Display metrics distinguish logical and physical pixel dimensions.
- Render targets allocate at the expected scale and update the viewport when bound.
- Ping-pong buffers exchange read/write targets without reallocating.
- On real GL backends, compile every shader variant used by supported profiles.
- Verify render-target, texture, framebuffer, buffer and shader release on shutdown and resize.
- Check the intended pass order and that GL blend/depth/viewport state does not leak between passes.

### Visualiser and metadata integration

- `AudioSnapshot` and `MediaSnapshot` are stable payloads for one render tick.
- Album/artist artwork selection and playback progress are deterministic.
- Profile changes do not mutate registered defaults or existing style instances.
- Track changes, source changes and reconnects do not leave stale metadata or artwork.

## 3. Performance measurement

Record results separately for Mac and Pi; do not compare unlike GPUs as if they were identical.

For each workload, collect at least 60 seconds after warm-up:

- frame-time median, p95 and p99;
- percentage of frames exceeding 16.67 ms;
- count of stalls exceeding 33.3 ms and 50 ms;
- CPU utilisation and process RSS;
- GPU utilisation where the platform exposes a reliable measurement;
- audio callback duration, underruns and reconnect events;
- temperature and throttling state on Pi.

Workloads should include a static frame, spectrum, analogue VU, full-screen shader,
background texture plus effects, transitions/profile changes, and the most demanding
production visualisers. Keep resolution, refresh rate, power mode, software versions
and test duration with each result.

The ring-buffer benchmark reports distributions but intentionally has no universal
pass/fail threshold. Establish separate Mac and Pi baselines first, then agree regression
limits from measured behaviour.

## 4. Visual regression protocol

1. Fix the resolution, scaling, profile, artwork, audio input and animation time/state.
2. Capture screenshots on the same machine/backend for strict pixel comparisons.
3. Keep separate golden images for macOS OpenGL and Pi GLES; do not require exact
   cross-GPU pixel equality.
4. Review changed-pixel percentage, mean error and p95 error using
   `tests/phase10/tools/compare_render.py`.
5. Inspect the difference image for layout shifts, clipping, missing layers, banding,
   unexpected bloom and text changes. A numeric score alone is not acceptance.

## 5. Pi hardware acceptance checklist

Run on the actual Pi 5 and display, not an emulated desktop:

- KMSDRM initialisation and correct selected display device;
- expected GLES version and renderer reported at startup;
- correct logical dimensions, drawable dimensions and panel rotation;
- stable 60 Hz operation under representative workloads;
- no persistent audio underruns, buffer growth or metadata stalls;
- resize/reinitialisation and clean shutdown;
- thermal and throttling observations under sustained load;
- extended playback/soak with track changes and reconnects.

Record the exact OS image, kernel, Mesa version, pygame-ce/SDL version, Python version,
GPU renderer and display configuration with the results.

## 6. Known scope boundary

The source archive originally supplied for Phase 10 predates the user's confirmed 4K FFT
change. The audio tests in this increment cover analysis primitives and telemetry
contracts, not the complete 4K FFT acceptance suite. The FFT tests should be added against
the current `processaudio.py` from the user's active branch, not against an older snapshot.
