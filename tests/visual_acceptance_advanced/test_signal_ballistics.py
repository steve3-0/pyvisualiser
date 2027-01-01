import numpy as np
import pytest

pytest.importorskip("pygame")

from pyvisualiser.styles.ballistics import BarBallistics, MeterBallistics
from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.visualisers.spectrum import Spectrum
from pyvisualiser.visualisers.vumeters import VU


def test_vu_attack_is_bounded_and_peak_tracks_signal():
    meter = VU(
        platform=None,
        channel="left",
        ballistics=MeterBallistics(smoothing_samples=1, peak_hold_frames=3),
    )
    level, peak = meter.read(AudioSnapshot(vu={"left": 0.72}))
    assert level == pytest.approx(0.72)
    assert peak == pytest.approx(0.72)


def test_vu_release_decays_and_peak_hold_precedes_peak_decay():
    meter = VU(
        platform=None,
        channel="left",
        ballistics=MeterBallistics(
            decay_rate=0.2,
            peak_decay_rate=0.1,
            smoothing_samples=1,
            peak_hold_frames=2,
        ),
    )
    _, initial_peak = meter.read(AudioSnapshot(vu={"left": 0.8}))
    first_release, held_peak = meter.read(AudioSnapshot(vu={"left": 0.0}))
    assert first_release < initial_peak
    assert held_peak == pytest.approx(initial_peak)
    meter.read(AudioSnapshot(vu={"left": 0.0}))
    _, released_peak = meter.read(AudioSnapshot(vu={"left": 0.0}))
    assert released_peak < initial_peak


def test_spectrum_layout_has_bars_and_consistent_internal_arrays():
    spectrum = Spectrum(width=1280, barsize_pc=0.5, barw_min=1, barw_max=20)
    assert spectrum.bars > 0
    assert len(spectrum.current) == spectrum.bars
    assert len(spectrum.peaks) == spectrum.bars
    assert len(spectrum.peak_hold_counters) == spectrum.bars
    assert spectrum.barw > 0
    assert spectrum.bar_gap >= 0


def test_spectrum_rises_on_signal_then_decays_on_silence():
    spectrum = Spectrum(width=800, barsize_pc=0.5, barw_min=1, barw_max=20)
    signal = AudioSnapshot(
        bins={"left": np.ones(2049, dtype=np.float32)},
        bin_bandwidth=44100 / 4096,
    )
    silence = AudioSnapshot(
        bins={"left": np.zeros(2049, dtype=np.float32)},
        bin_bandwidth=44100 / 4096,
    )
    levels = [spectrum.read("left", signal) for _ in range(12)]
    assert levels[-1] > levels[0]
    assert 0.0 <= levels[-1] <= 1.0
    decayed = [spectrum.read("left", silence) for _ in range(30)]
    assert decayed[-1] < levels[-1]


@pytest.mark.parametrize("kwargs", [
    {"decay_rate": 0.0},
    {"decay_rate": 1.0},
    {"decay_rate": -0.1},
])
def test_meter_ballistics_reject_invalid_decay_rate(kwargs):
    with pytest.raises(ValueError):
        MeterBallistics(**kwargs)


def test_bar_ballistics_reject_invalid_decay_rate():
    with pytest.raises(ValueError):
        BarBallistics(decay_rate=0.0)


def test_spectrum_accepts_direct_numpy_fft_array_snapshot():
    spectrum = Spectrum(width=640, barsize_pc=0.5, barw_min=1, barw_max=20)
    snapshot = AudioSnapshot(
        bins=np.ones(2049, dtype=np.float32),
        bin_bandwidth=44100 / 4096,
    )
    values = [spectrum.read("left", snapshot) for _ in range(8)]
    assert values[-1] > 0.0
    assert values[-1] <= 1.0
