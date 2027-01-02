# Phase 10 — audio pipeline integration tests

This addition contains hardware-free integration tests for the production
`AudioProcessor.callback()` and `AudioProcessor.is_audio_available()` path.
It verifies callback-to-ring-buffer handoff, incomplete-frame handling,
stereo/mono extraction, analyser hop handoff, ordered draining of queued
frames, and the 4K sliding FFT history.

The tests instantiate `AudioProcessor` with `__new__` so they do not open
PyAudio devices or start the aubio worker thread. They exercise the real
`AudioRingBuffer` and the production capture/consumer methods.

From the repository root:

```bash
python -m pytest -q tests/visual_acceptance_advanced/test_audio_pipeline_integration.py
```

No production source files are changed by this ZIP.
