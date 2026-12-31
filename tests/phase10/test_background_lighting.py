"""CPU-side background lighting state tests; no OpenGL context is created."""

import pytest

pytest.importorskip("pygame")
pytest.importorskip("moderngl")

from pyvisualiser.core.backgrounds import BackgroundLighting
from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.styles.styles import BackgroundStyle, PeakAccentStyle, ReactiveGlowStyle


def test_background_lighting_copies_audio_metrics_and_reacts_to_vu():
    style = BackgroundStyle(
        reactive_glow=ReactiveGlowStyle(threshold=0.1, attack=1.0, decay=1.0),
        peak_accent=PeakAccentStyle(threshold=0.8, attack=1.0, decay=1.0),
    )
    lighting = BackgroundLighting(style)
    audio = AudioSnapshot(vu={"mono": 0.55}, bass=0.3, treble=0.7, analysis={"flux": 0.2})

    lighting.update(audio)

    assert lighting.audio_vu == pytest.approx(0.55)
    assert lighting.bass == pytest.approx(0.3)
    assert lighting.treble == pytest.approx(0.7)
    assert lighting.audio_analysis == {"flux": 0.2}
    assert 0.0 < lighting.reactive_intensity <= 1.0
    assert lighting.peak_intensity == 0.0


def test_background_lighting_peak_accent_activates_above_threshold():
    style = BackgroundStyle(
        peak_accent=PeakAccentStyle(threshold=0.8, attack=1.0, decay=1.0)
    )
    lighting = BackgroundLighting(style)

    lighting.update(AudioSnapshot(vu={"mono": 0.95}))

    assert lighting.peak_intensity == pytest.approx(1.0)


def test_background_lighting_ignores_missing_audio_snapshot():
    lighting = BackgroundLighting(BackgroundStyle())
    before = (lighting.reactive_intensity, lighting.peak_intensity, lighting.audio_vu)

    lighting.update(None)

    after = (lighting.reactive_intensity, lighting.peak_intensity, lighting.audio_vu)
    assert after == before
