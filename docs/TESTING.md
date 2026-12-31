# Testing pyvisualiser

## Test layers

| Layer | Location | Purpose | Hardware required |
|---|---|---|---|
| Unit / deterministic | `tests/phase10/` | Pure logic, data structures, validation, DSP contracts | No |
| API / package | `tests/phase10/` | Public imports, exports, constructors and compatibility | No display; package dependencies installed |
| Rendering integration | `tests/phase10/` and backend jobs | Context creation, shaders, passes, resource lifecycle | Graphics backend |
| Platform acceptance | `tests/platform/` (to be added) | SDL, KMS/DRM, display orientation, audio devices | Target hardware |
| Soak / performance | `tests/performance/` (to be added) | Frame-time distributions, memory, audio latency, thermal stability | Target hardware for final results |
| Visual regression | `tests/visual/` (to be added) | Reference-image comparison | Backend-specific renderer |

## Running the deterministic Phase 10 tests

Install the development dependencies, then run:

```bash
python -m pip install -e '.[dev]'
python -m pytest
```

The default pytest configuration deliberately limits automatic collection to `tests/phase10/`. The existing `tests/suite`, `tests/api_hard`, `tests/3goals`, demo scripts, and `trials/` contain useful historical and interactive material, but they are not yet a coherent automatically collected suite. Run individual legacy scripts explicitly when their environment and hardware requirements are satisfied.

For verbose output:

```bash
python -m pytest -vv
```

For coverage (after adding `pytest-cov` to the development extras):

```bash
python -m pytest --cov=pyvisualiser --cov-report=term-missing
```

## Test conventions

- Tests must be deterministic and must not require a live Roon Core, audio device, display, network, or GPU unless explicitly classified as an integration/hardware test.
- Use generated audio samples and mocks/fakes for ordinary DSP and endpoint tests.
- Do not use wall-clock performance assertions in ordinary unit tests. Performance belongs in controlled benchmark jobs with recorded environment metadata.
- Test both expected results and failure behaviour.
- Keep tests small enough to identify the failing subsystem.
- Avoid importing demo modules as a side effect of test collection.
- Never silently skip a platform test that is expected in that platform's CI job; report the skip reason and environment.
- Store visual goldens per backend/renderer where necessary. Compare with explicit image tolerances rather than assuming different GPUs produce identical pixels.

## Platform matrix

| Test category | macOS desktop | Raspberry Pi 5 |
|---|---|---|
| Pure Python / DSP / API | Required | Required |
| Graphics context and shader compilation | Required for declared GL backend | Required for declared Pi backend |
| SDL display backend | Desktop/window backend | KMS/DRM and any explicitly supported Wayland/X11 path |
| Audio capture | Selected desktop input device or fixture | ALSA/PyAudio device and configured sample rate |
| Full-resolution performance | Record baseline | Record baseline on production panel/resolution |
| Long-running soak | Recommended | Required before release |

## Current limitations of the supplied repository snapshot

- There is no root pytest configuration; default collection discovers demo/experiment scripts under `trials/` and interactive screens under `tests/`.
- Several legacy test files import the package during collection, which imports optional/native dependencies through `pyvisualiser.__init__`.
- The current environment used for the initial review does not have the full pygame/PyAudio dependency stack, so the existing broad collection cannot run here.
- The supplied `processaudio.py` does not match the agreed 4,096-point FFT design. See `PHASE_10_PROJECT_SPEC.md` before adding the DSP golden tests.

## Planned expansion

Add focused test modules in this order:

1. `test_audio_ring_buffer.py` — wrap, overflow, byte input, latest-read and clear semantics.
2. `test_api_contract.py` — package exports, public names, constructor contracts and compatibility.
3. `test_styles.py` — defaults, validation, immutability and alias behaviour.
4. `test_geometry.py` — coordinate calculations, scaling, alignment and nested frames.
5. `test_audio_dsp.py` — FFT size/bin mapping, normalisation, channel handling and synthetic signals, after the 4K implementation is reconciled.
6. `test_components.py` and `test_profiles.py` — composition and profile application.
7. `test_backgrounds.py` and `test_render.py` — shader compilation, effect combinations, render state and resource lifecycle.
8. `test_metadata.py` and `test_integration.py` — endpoint state transitions and full application wiring.
9. Separate performance, visual-regression, platform, and soak suites.
