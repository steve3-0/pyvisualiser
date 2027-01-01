# Visual review — VA-01 to VA-15 (Mac Retina capture, 31 Dec 2026)

## Capture characteristics

The supplied PNGs are 2560 × 862 pixels, including the macOS title bar.
This is consistent with a 1280 × 400 logical render at 2× Retina scale,
plus window chrome. It is not, by itself, a resolution mismatch.

## Findings from the supplied images

### VA-09 — waveform brightness / bloom is a concern

The waveform bars are strongly saturated and the glow merges into broad white
bands. Much of the waveform's fine structure is difficult to distinguish.
This is the clearest visual issue in the supplied set.

**Follow-up:** compare the same input with glow disabled, then with the normal
production glow settings. Check the raw bar heights before post-processing.
The test should distinguish signal amplitude clipping from bloom/compositor
overexposure; do not simply reduce brightness until the cause is understood.

### VA-15 — shader scale and hierarchy need a closer look

The liquid orb occupies a relatively small area of the shader panel, while the
caption is very large and visually dominant. This may be intentional, but the
screen currently gives limited evidence about the shader's motion, range and
edge behaviour.

**Follow-up:** capture a short sequence at several time offsets and add
controlled size/position variants. Verify the shader responds to time uniforms
and remains inside its allocated frame.

### VA-12 — boundary coverage is incomplete

The image visibly labels the top-left and bottom-right corners. It does not
independently mark all four corners or test a full-bleed element touching each
edge.

**Follow-up:** add top-right and bottom-left markers, edge-aligned rules, and
a deliberate near-clipping case. Keep the existing safe-inset case too.

### VA-08 and VA-09 — static states are insufficient

The spectrum and waveform screenshots show one synthetic signal state each.
They cannot establish silence handling, stereo isolation, low/high frequency
response, clipping, attack, release or peak decay.

**Follow-up:** use VA-17 and VA-18 state matrices. Review all four states in
each screenshot and then test temporal behaviour separately.

### VA-05 and VA-11 — bloom/compositing should be checked at multiple levels

The high-intensity outline and composite visualiser show bright regions where
glow can dominate adjacent content.

**Follow-up:** compare low, nominal and deliberately excessive effect settings.
Check whether text, artwork boundaries and meter detail remain legible.

## Positive observations

- The screen captions consistently identify the test ID, descriptive title
  and Python class name.
- All supplied screenshots show a consistent 2× Retina capture size.
- The palette is coherent and the dark background is consistent across the set.
- VA-01/02 provide a useful initial geometry and typography baseline.
- VA-06/07 provide a useful starting point for analogue and digital meter review.
- VA-14 confirms that the artwork fallback path produces a visible result.

## Punchlist additions

| Priority | Item | Status |
|---|---|---|
| P1 | Diagnose waveform saturation vs bloom overexposure | Open |
| P1 | Verify shader time response, scale and frame clipping | Open |
| P2 | Expand boundary screen to all four corners and edges | Open |
| P2 | Add state-matrix captures for spectrum, waveform, meters and progress | Added as VA-16–VA-20 |
| P2 | Add controlled glow/compositor intensity comparison | Open |
