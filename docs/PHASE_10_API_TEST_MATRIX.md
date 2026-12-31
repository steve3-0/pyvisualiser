# Phase 10 — Functional API and Core Test Matrix

**Status:** Initial test expansion. This document describes the next layer of automated coverage; it is not a declaration that every item is already implemented or passing.

## Scope

This phase expands the initial repository and audio-ring-buffer checks into deterministic tests of the library's public contract and core configuration objects. Tests in this layer must not create a window, open an audio device, initialise a GPU context, contact Roon, or depend on a Raspberry Pi.

The repository currently has a package facade in `src/pyvisualiser/__init__.py`, core layout/configuration modules, a dataclass-based style system, theme/profile handling, and a ModernGL render pipeline. This matrix follows those actual module boundaries.

## Test files added in this increment

| File | Coverage | Hardware required |
|---|---|---:|
| `test_public_api.py` | Package import, version, essential facade exports | No; full Python dependencies installed |
| `test_frame_config.py` | Defaults, validation, aspect-ratio resolution, immutable changes | No |
| `test_styles.py` | Style defaults, nested defaults, legacy BarStyle aliases, frozen dataclasses | No |
| `test_profiles.py` | Theme resolution, profile defaults, registration and active-profile lifecycle | No |
| `test_render_metrics.py` | Logical/physical display metrics and DPI calculations | No |

## Functional coverage roadmap

### Public API and compatibility

- Import the installed/source package using the supported public import path.
- Verify version metadata and the essential public symbols used by the documented examples.
- Audit every entry in `pyvisualiser.__all__` against actual module bindings. This is a separate API-hardening task because the current facade contains legacy and commented-out profile exports; do not silently remove or rename them as part of testing.
- Exercise documented constructors and aliases as compatibility tests once their intended signatures are confirmed.

### Configuration and styles

- `FrameConfig`: defaults, positive scalers, non-negative padding/margin policy, aspect-ratio resolution, `change()` and frozen behaviour.
- Style dataclasses: default values, nested default-factory isolation, equality/repr, and frozen top-level behaviour.
- `BarStyle`: compatibility aliases `segment_size`, `segment_gap`, `corner_radius` and their canonical fields.
- `VUMeterScale`: current tests check independent top-level dictionaries. Nested dictionary values remain mutable; deep immutability is not currently promised by the implementation and needs a design decision.
- Numeric ranges: add parameterised validation tests only after each field's intended clamp/reject policy is documented. Do not infer a universal range from the `Float` descriptor alone.

### Geometry and layout

Planned next files: `test_geometry.py`, `test_layout_frames.py`.

Coverage should include coordinate conversion, bounds, alignment, scaling, aspect constraints, row/column allocation, padding, margins, empty layouts, and degenerate dimensions. These tests should use explicit parent/display dimensions and must not rely on an implicit global display profile.

### Rendering and graphics

Planned next files: `test_display_metrics.py` is started here; GPU-backed tests remain separate.

- Pure tests: display metrics and coordinate-space calculations.
- Mocked tests: driver selection, capability reporting, resource ownership and close semantics where the driver can be constructed without a native context.
- Context tests: shader compilation, render-target allocation, framebuffer completeness, blend/depth/scissor/viewport state contracts, and cleanup.
- Platform acceptance: macOS OpenGL 3.3 and Raspberry Pi GLES 3.1 must be run on their actual target environments. A successful mocked test is not a substitute.

### Audio and DSP

The selected visualisation FFT design target is **4,096 points**, balancing spectral detail and latency. This is a project-level acceptance target, not a value to hard-code into tests until the current `processaudio.py` implementation and its public output contract are confirmed.

Planned tests must establish:

- Actual transform length and hop size from the running implementation.
- Frequency-bin mapping for supported sample rates.
- Correct peak location for deterministic sine waves at bin-centred and off-bin frequencies.
- DC and Nyquist handling, stereo/mono behaviour, silence and clipping behaviour.
- Window function and amplitude/coherent-gain normalisation.
- White-noise and pink-noise response, with the expected octave-energy convention explicitly chosen.
- Responsiveness/latency measured from the real hop interval, not inferred from FFT size alone.

No test should assume an 8,192-point transform or apply a +3 dB/octave correction without first defining whether the displayed quantity is per-bin spectral density or integrated octave energy.

### Performance and reliability

These are benchmark/acceptance tests, not ordinary unit tests. Record platform, Python version, display resolution, graphics backend, sample rate, workload and thermal state with every result. Report frame-time median/p95/p99, missed-frame percentage, long stalls, CPU, memory growth, audio underruns and reconnect behaviour. Avoid hard pass/fail thresholds until repeatable baselines exist for both Mac and Pi.

## Test execution

Run the deterministic Phase 10 suite from the repository root:

```bash
python -m pytest
```

Run an individual group while developing:

```bash
python -m pytest tests/phase10/test_frame_config.py -q
python -m pytest tests/phase10/test_styles.py -q
python -m pytest tests/phase10/test_profiles.py -q
```

These tests import the package facade, so the project's declared runtime dependencies must be installed in the active virtual environment. Tests that need a native display, GPU or audio input will be added to separate marked suites and will not be part of this deterministic layer.

## Acceptance rule

A test should describe an intended, stable contract. If a test exposes an ambiguity, record it as an API decision rather than choosing behaviour arbitrarily. Known defects should be represented as explicit expected failures only when the defect is understood and tracked; do not use `xfail` to conceal unexplained failures.
