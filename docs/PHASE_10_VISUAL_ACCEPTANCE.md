# Phase 10 — Independent Visual Acceptance Suite

## Purpose

This suite is deliberately separate from `tests/suite`. The existing screens remain a useful application gallery, but they are not an independent acceptance specification. These new screens isolate rendering concerns and use repeatable inputs so visual changes are easier to identify.

The suite uses the production `ScreenController` and production graphics backend. It replaces only external inputs:

- Audio is a deterministic synthetic stereo signal (no BlackHole, ALSA, microphone or Roon audio capture).
- Metadata is fixed test data (no Roon Core, network connection or callback thread).
- The web-control server is disabled (no port 8765 listener).
- The actual GL renderer, compositor, frame hierarchy, visualiser components and screen navigation remain in use.

This isolates rendering from external services; it is not a substitute for end-to-end Roon, audio-device or Raspberry Pi hardware tests.

## Run

From the repository root, in the project's virtual environment:

```bash
python tools/visual_acceptance.py --list
python tools/visual_acceptance.py --group all
```

Run a subset:

```bash
python tools/visual_acceptance.py --group geometry --group typography
python tools/visual_acceptance.py --group meters --group spectrum
python tools/visual_acceptance.py --class VA06AnalogueMetersScreen VA08SpectrumScreen
```

The default window is 1280×400. `--gfx mac_cpu` is available for a CPU fallback diagnostic, but the normal acceptance run should use `--gfx gl`.

Navigation uses LEFT/RIGHT; SPACE exits. The production controller sets the OS window caption on every frame using the screen's `title` property and appends the Python class name. The manifest repeats both fields. Window captions are not framebuffer pixels, so do not assume they will appear in a screenshot captured on a fullscreen display.

## Screens

| ID | Screen | Acceptance focus |
|---|---|---|
| VA-01 | Geometry | Alignment, margins, padding, nested layout, edge clipping |
| VA-02 | Typography | Hierarchy, font sizes, long strings and text fit |
| VA-03 | Colour | Theme tokens, contrast and consistency |
| VA-04 | Backgrounds | Solid layers, vignette, noise and ambient glow |
| VA-05 | Outlines/glow | Radius, width, softness, glow spread and clipping |
| VA-06 | Analogue meters | Dial geometry, scale, needles and stereo symmetry |
| VA-07 | Digital meters | Bar orientation, segment spacing and stereo channels |
| VA-08 | Spectrum | FFT distribution, stereo separation and bar layout |
| VA-09 | Waveform | Time-domain samples, channel alignment and decay |
| VA-10 | Metadata | Text hierarchy, long names and missing-art fallback |
| VA-11 | Composite | Multiple components sharing one layout |
| VA-12 | Boundaries | 1280×400 edge behaviour and long labels |
| VA-13 | Progress | Playback progress, elapsed/remaining time and shader bar |
| VA-14 | Artwork fallback | Missing album art, default image and crop behaviour |
| VA-15 | Shader | GLSL compilation, uniforms and compositing |

## Screenshot protocol

The runner writes `artifacts/visual_acceptance.json` by default. It records the profile, resolution, screen title, class name, window caption and suggested screenshot filename. Capture one screenshot per screen and use the exact suggested filename, e.g. `01_VA01GeometryScreen.png`.

For each screenshot, inspect:

1. No exception, blank frame, missing component or stale previous frame.
2. No clipping at the four display edges unless the test explicitly demonstrates a boundary.
3. Text is legible, correctly aligned and not unintentionally truncated.
4. Meter scales, needles, bars and stereo channels are balanced and proportionate.
5. Spectrum and waveform are populated by the synthetic signal and remain stable.
6. Backgrounds, outlines, glow and bloom have no unexpected halos, seams or banding.
7. Layer order and transparency are correct.
8. The window caption and manifest identify the same screen.

Keep Mac and Pi reference captures separate. Different GPU drivers, OpenGL implementations, panel rotation and font rasterisation mean exact pixel equality across platforms is not a valid expectation. Compare geometry and appearance within each platform's own baseline.

## Automated checks

Run the independent contract tests:

```bash
python -m pytest -q tests/visual_acceptance
```

Two strict `xfail` checks are intentionally retained for issues visible in the supplied archive: the ScreenController startup race and the package-level `GraphicsDriverPi` export. Convert each to a normal passing regression test when the corresponding production issue is fixed. An unexpected XPASS means the working tree may already contain the fix and the marker should be removed.

## Scope and limitations

- This is a deterministic visual acceptance gallery, not an automated screenshot-diff system. A person still judges the rendered images.
- It does not claim that Roon, live audio capture, AirPlay, ALSA or the Pi KMSDRM path are validated.
- The runner intentionally does not import `tests/run.py`; it has its own screen catalog and therefore cannot inherit the lazy-cache assumptions that caused the previous `KeyError: 'H2'`.
- All screen instances are built through `ScreenController._get_or_build_screen()`, which respects the controller's lazy compilation model.
