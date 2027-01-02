"""Hardware-free integration tests for Platform's audio boundary."""
from types import SimpleNamespace

import numpy as np
import pytest

from pyvisualiser.core.screenhandler import Platform


class FakeAudio:
    def __init__(self):
        self.vu = {"left": 0.2, "right": 0.3, "mono": 0.25}
        self.peak = {"left": 0.4, "right": 0.5, "mono": 0.45}
        self.bins = {"mono": np.array([0.0, 0.1, 0.2], dtype=np.float32)}
        self.samples = {"mono": np.array([1, 2, 3], dtype=np.int16)}
        self.bass = 0.12
        self.treble = 0.34
        self.bpm = 120.0
        self.trigger_detected = ["beat"]
        self.is_silent = False
        self.rate = 44100
        self.bin_bandwidth = 44100 / 4096
        self.floor_db = 70.0
        self.dyn_scale = 50.0
        self.analysis = SimpleNamespace(get_state=lambda: {"beat": True, "flux": 0.2})
        self.started = 0
        self.stopped = 0

    def get_analysis(self):
        return self.analysis.get_state()

    def start_capture(self):
        self.started += 1

    def stop_capture(self):
        self.stopped += 1

    def process(self):
        return "processed"


@pytest.fixture
def platform():
    value = Platform.__new__(Platform)
    value.audio = FakeAudio()
    value.media = object()
    value.gfx = object()
    value.hw = object()
    return value


def test_platform_delegates_audio_methods_and_properties(platform):
    assert platform.process() == "processed"
    assert platform.vu is platform.audio.vu
    assert platform.bin_bandwidth == pytest.approx(44100 / 4096)
    with pytest.raises(AttributeError):
        _ = platform.not_an_audio_attribute


def test_platform_capture_lifecycle_delegates_to_audio(platform):
    platform.start_capture()
    platform.stop_capture()
    assert platform.audio.started == 1
    assert platform.audio.stopped == 1


def test_audio_snapshot_carries_audio_state_and_isolated_dicts(platform):
    snapshot = platform.get_audio_snapshot()
    assert snapshot.vu == {"left": 0.2, "right": 0.3, "mono": 0.25}
    assert snapshot.analysis == {"beat": True, "flux": 0.2}
    assert snapshot.peaks["right"] == 0.5
    assert snapshot.bass == pytest.approx(0.12)
    assert snapshot.treble == pytest.approx(0.34)
    assert snapshot.is_beat is True
    assert snapshot.sample_rate == 44100
    assert snapshot.bin_bandwidth == pytest.approx(44100 / 4096)

    # Snapshot dictionaries must not alias mutable top-level audio dictionaries.
    platform.audio.vu["mono"] = 0.99
    platform.audio.peak["right"] = 0.99
    assert snapshot.vu["mono"] == pytest.approx(0.25)
    assert snapshot.peaks["right"] == pytest.approx(0.5)


def test_audio_snapshot_falls_back_when_optional_audio_fields_are_missing():
    value = Platform.__new__(Platform)
    value.audio = SimpleNamespace()
    snapshot = value.get_audio_snapshot()
    assert snapshot.vu == {}
    assert snapshot.analysis == {}
    assert snapshot.peaks == {}
    assert snapshot.bass == 0.0
    assert snapshot.treble == 0.0
    assert snapshot.sample_rate == 44100
    assert snapshot.bin_bandwidth == pytest.approx(43.066)
