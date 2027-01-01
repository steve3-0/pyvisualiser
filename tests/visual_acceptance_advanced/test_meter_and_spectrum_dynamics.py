"""Deterministic behavioural tests for the production VU and Spectrum engines.

These tests deliberately avoid pygame display creation. They exercise the
numerical state machines which feed the rendered meters and spectrum bars.
"""

import pytest

from pyvisualiser.styles.ballistics import BarBallistics, MeterBallistics
from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.visualisers.vumeters import VU
from pyvisualiser.visualisers.spectrum import Spectrum


class FakePlatform:
    def __init__(self, bins=None):
        self.bins = list(bins or [])

    def packFFT(self, _bands, _channel):
        return list(self.bins)


def test_vu_silence_starts_at_zero_and_remains_bounded():
    meter = VU(FakePlatform(), "left", MeterBallistics(smoothing_samples=1))
    silent = AudioSnapshot(vu={"left": 0.0})

    for _ in range(20):
        level, peak = meter.read(silent)
        assert level == pytest.approx(0.0)
        assert peak == pytest.approx(0.0)
        assert 0.0 <= level <= 1.0
        assert 0.0 <= peak <= 1.0


def test_vu_attack_tracks_signal_and_peak_never_falls_below_level():
    meter = VU(FakePlatform(), "left", MeterBallistics(smoothing_samples=1))
    signal = AudioSnapshot(vu={"left": 0.8})

    observed = [meter.read(signal) for _ in range(8)]
    levels = [item[0] for item in observed]
    peaks = [item[1] for item in observed]

    assert levels == sorted(levels)
    assert levels[-1] == pytest.approx(0.8)
    assert all(peak >= level for level, peak in observed)
    assert peaks[-1] == pytest.approx(0.8)


def test_vu_peak_holds_then_releases_after_hold_window():
    ballistics = MeterBallistics(
        decay_rate=0.2,
        peak_decay_rate=0.1,
        smoothing_samples=1,
        peak_hold_frames=2,
    )
    meter = VU(FakePlatform(), "left", ballistics)
    loud = AudioSnapshot(vu={"left": 0.9})
    quiet = AudioSnapshot(vu={"left": 0.0})

    _, initial_peak = meter.read(loud)
    assert initial_peak == pytest.approx(0.9)

    # The peak remains held while the counter is consumed.
    _, held_peak_1 = meter.read(quiet)
    _, held_peak_2 = meter.read(quiet)
    assert held_peak_1 == pytest.approx(initial_peak)
    assert held_peak_2 == pytest.approx(initial_peak)

    # Once the hold expires, the peak marker must release monotonically.
    _, released_1 = meter.read(quiet)
    _, released_2 = meter.read(quiet)
    assert released_1 < held_peak_2
    assert released_2 <= released_1


def test_vu_left_and_right_channels_are_independent():
    left = VU(FakePlatform(), "left", MeterBallistics(smoothing_samples=1))
    right = VU(FakePlatform(), "right", MeterBallistics(smoothing_samples=1))
    snapshot = AudioSnapshot(vu={"left": 0.25, "right": 0.75})

    left_level, _ = left.read(snapshot)
    right_level, _ = right.read(snapshot)

    assert left_level == pytest.approx(0.25)
    assert right_level == pytest.approx(0.75)


def test_spectrum_initialises_consistent_per_band_state():
    spectrum = Spectrum(width=640, ballistics=BarBallistics())

    assert spectrum.bars == len(spectrum.bar_freqs)
    assert len(spectrum.current) == spectrum.bars
    assert len(spectrum.peaks) == spectrum.bars
    assert len(spectrum.peak_hold_counters) == spectrum.bars
    assert spectrum.barw >= 1
    assert spectrum.bar_gap >= 0


def test_spectrum_rises_in_response_to_nonzero_fft_and_stays_bounded():
    spectrum = Spectrum(width=640, ballistics=BarBallistics(decay_rate=0.1))
    platform = FakePlatform([0.8] * spectrum.bars)
    spectrum.platform = platform

    for _ in range(12):
        overall = spectrum.read("left")

    values = [item.smoothed() for item in spectrum.current]
    assert overall > 0.0
    assert all(0.0 <= value <= 1.0 for value in values)
    assert all(value == pytest.approx(values[0]) for value in values)


def test_spectrum_silence_decays_towards_zero():
    spectrum = Spectrum(width=640, ballistics=BarBallistics(decay_rate=0.2))
    platform = FakePlatform([0.9] * spectrum.bars)
    spectrum.platform = platform

    for _ in range(15):
        spectrum.read("left")
    before = [item.smoothed() for item in spectrum.current]

    platform.bins = [0.0] * spectrum.bars
    for _ in range(30):
        spectrum.read("left")
    after = [item.smoothed() for item in spectrum.current]

    assert all(a <= b for a, b in zip(after, before))
    assert all(a >= 0.0 for a in after)
    assert max(after) < max(before)


def test_spectrum_channel_selection_is_forwarded_to_platform():
    class RecordingPlatform(FakePlatform):
        def __init__(self):
            super().__init__([0.2] * 24)
            self.channels = []

        def packFFT(self, bands, channel):
            self.channels.append(channel)
            return super().packFFT(bands, channel)

    platform = RecordingPlatform()
    spectrum = Spectrum(width=640, platform=platform)
    spectrum.read("right")

    assert platform.channels == ["right"]
