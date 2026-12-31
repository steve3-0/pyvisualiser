# Phase 10 — Visual acceptance

## Purpose

This is a human visual acceptance pass over the real screen implementations. It is intentionally separate from the pytest unit/contract suite: a passing unit suite cannot establish that typography, composition, colour, shader output, bloom, or image placement looks right on a physical display.

The runner delegates to the existing `tests/run.py` screen catalogue and the production `ScreenController`, `GraphicsDriver`, compositor, and screen classes. It does not use mock frames or a substitute rendering path.

## Run

From the repository root, with the project's normal virtual environment active:

```bash
python tools/visual_acceptance.py --list
python tools/visual_acceptance.py --group all
python tools/visual_acceptance.py --group hero --group main
python tools/visual_acceptance.py --class H1 TrackScreen
python tools/visual_acceptance.py --group all --manifest artifacts/visual-acceptance-mac.json
```

The default is the `all` group. `--group` can be repeated. `--class` selects explicitly exported classes from `tests/run.py`. `--list` is metadata-only and does not initialise graphics, audio capture, or Roon.

Select the profile explicitly when useful:

```bash
python tools/visual_acceptance.py --group all --profile embedded
python tools/visual_acceptance.py --group all --profile desktop
```

## Title and screenshot identification

Each screen's `title` property is read from the instantiated screen. The normal controller loop already composes the active profile, `screen.title`, and `type(screen).__name__`, then sends that string through the normal `loop_start` event. The graphics driver uses it as the display/window caption. The runner preserves this production path and prints the same class/title inventory before starting.

**Important limitation:** a window caption is not part of the framebuffer. A screenshot cropped to the display pixels—especially on a fullscreen Pi/KMSDRM display—will not necessarily contain the caption. The JSON manifest gives an unambiguous mapping from screenshot filename to class and title. Use filenames such as `001_H1.png` and keep the manifest alongside the captures. Do not claim that a title-bar caption is burned into the rendered pixels.

## Capture protocol

1. Run the same selected screen group on the Mac and Pi, recording platform, profile, resolution, and date.
2. Use a consistent capture method and native display resolution. Avoid scaling or image enhancement.
3. Navigate in order with LEFT/RIGHT (UP/DOWN changes profile); press SPACE to exit. Allow each screen to settle before capture. For animated/audio-reactive screens, capture a representative moment and note whether the source was live audio, loopback, or silence.
4. Name captures with the class name, not just the human title. Titles are sometimes intentionally shared by related variants.
5. Keep Mac OpenGL and Pi GLES captures as separate reference sets. Do not demand pixel-identical output across different GPU drivers.
6. Review the capture against the checklist below. A screenshot is not accepted merely because the application did not crash.

## Visual review checklist

For every screen:

- [ ] Correct screen and intended content are visible.
- [ ] No missing assets, placeholder blocks, unexpected blank areas, or stale content.
- [ ] No clipping at the panel edges; margins and alignment are intentional.
- [ ] Text is legible at the actual viewing distance and does not overlap.
- [ ] Images preserve aspect ratio and crop/position correctly.
- [ ] Colours, contrast, and hierarchy are balanced; no unintended colour shifts.
- [ ] Gradients and backgrounds show no obvious banding, seams, or tiling.
- [ ] Bloom/glow is controlled and does not wash out text or artwork.
- [ ] Meters, spectrum bars, needles, and waveforms have plausible ranges and no stray geometry.
- [ ] No flicker, tearing, transient artefacts, or unexplained frame-to-frame instability.
- [ ] Overall result looks deliberate and production-quality on the target display.

For dynamic screens, also verify response, decay, symmetry, stereo separation, and behaviour at silence/low level/strong signal where applicable.

## Acceptance record

For each platform/profile combination, retain:

- `visual-acceptance-<platform>.json` manifest;
- screenshots named by class;
- a completed checklist or issue list;
- any known exceptions, with the screen class and a screenshot reference.

Do not replace an approved reference image until the change has been reviewed and explicitly accepted. Keep historical captures when a visual regression is being investigated.

## Scope and known constraints

- This tool inventories and runs the screen classes already exported by `tests/run.py`; it does not silently discover/import arbitrary Python classes from every file in `tests/suite`.
- It uses the same normal interactive controller path as a user. It does not automatically click through screens or capture pixels. Screenshot capture remains an explicit human action, which is the intended independent visual judgement step.
- Audio-dependent screens still depend on the configured audio source and any connected Roon service. A screen that launches successfully but has no meaningful signal should be reviewed again with an appropriate signal source.
