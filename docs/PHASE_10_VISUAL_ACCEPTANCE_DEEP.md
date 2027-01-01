# Phase 10 — Deeper visual acceptance increment

## Why this increment exists

The original VA-01–VA-15 screens are component demonstrations. This increment
adds controlled state matrices so one screenshot can compare four known input
states using the real production visualisers.

## New screens

| ID | Screen | Controlled states |
|---|---|---|
| VA-16 | Meter state matrix | Silence, low, nominal, near full scale |
| VA-17 | Spectrum state matrix | Silence, bass dominant, treble dominant, broadband |
| VA-18 | Waveform state matrix | Silence, sine, dual tone, clipped waveform |
| VA-19 | Progress state matrix | 0%, 25%, 75%, 100% |
| VA-20 | Metadata state matrix | Empty, normal, long, Unicode |

The runner reuses the established production `ScreenController` and the
existing synthetic audio/media adapters. Each panel receives its own fixed
`AudioSnapshot` or `MediaSnapshot`. No Roon, network, microphone or loopback
device is needed.

## Run

```bash
python tools/visual_acceptance_advanced.py --list
python tools/visual_acceptance_advanced.py --group states
python tools/visual_acceptance_advanced.py --group state-meters
python tools/visual_acceptance_advanced.py --group state-spectrum
python tools/visual_acceptance_advanced.py --group state-waveform
python tools/visual_acceptance_advanced.py --group state-progress
python tools/visual_acceptance_advanced.py --group state-metadata
python -m pytest -q tests/visual_acceptance_advanced
```

The extended runner accepts `--group all`, which combines the original 15
screens with VA-16–VA-20. Capture screenshots on Mac and Pi separately.

## Correct the two test-report issues

The preceding test output was 8 passed, 1 xfailed and 2 failed, not all passed.

1. `GraphicsDriverPi` raised `XPASS(strict)`. The import succeeds in the tested
   working tree, so remove the obsolete xfail marker and keep this as a normal
   public API regression test.
2. `AudioSnapshot.get_bins()` returns float32 values. Exact array equality
   against Python float literals is inappropriate; use `assert_allclose` with
   a small explicit tolerance.

A ready-to-apply unified diff is provided at
`patches/phase10-visual-acceptance-test-fixes.patch`. It modifies only those
two existing test files when deliberately applied.

The deeper tests also exercise direct NumPy-array FFT input. The supplied source
currently performs boolean truth testing on `self.bins` and on
`audio_snapshot.bins`; that raises `ValueError` for a NumPy array even though
the dataclass explicitly declares ndarray as a supported type. The proposed
production fix is isolated in
`patches/phase10-audio-snapshot-ndarray-fix.patch`.

## Punchlist update

### Closed by evidence
- **GraphicsDriverPi public import:** the user's test process imported the symbol
  successfully. Convert the strict xfail to a normal pass. This does not prove
  the Pi hardware backend itself works; it verifies the public alias.

### Still open
- **P0 startup race:** metadata callback can arrive before `screenmenu` exists.
  The existing strict xfail remains until the controller lifecycle is fixed.
- **Direct ndarray bins:** `AudioSnapshot.get_bins()` and `Spectrum.read()`
  currently boolean-test NumPy arrays. The new tests exercise this path; apply
  `patches/phase10-audio-snapshot-ndarray-fix.patch` before expecting them to pass.
- **Pi hardware acceptance:** KMSDRM, GLES, rotation, physical panel and audio
  input still require execution on the Pi.
- **Screenshot baselines:** current images are human-review baselines only.
  No pixel-diff tolerance is enabled yet.

## What this suite does not claim

A screenshot matrix verifies rendering across the supplied test states. It does
not prove every shader, every profile, every source transition, every hardware
configuration or long-duration stability. Those require separate targeted
acceptance groups and real-hardware runs.
