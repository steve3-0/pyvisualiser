import numpy as np
import pytest

from pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot


def test_audio_snapshot_returns_stable_channel_values():
    snapshot = AudioSnapshot(
        vu={"left": 0.25, "right": 0.75},
        peaks={"left": 0.4, "right": 0.9},
        bins={"left": np.array([0.1, 0.2]), "right": np.array([0.3, 0.4])},
        samples={"left": np.array([1, 2], dtype=np.int16), "right": np.array([3, 4], dtype=np.int16)},
    )
    assert snapshot.get_vu("left") == pytest.approx(0.25)
    assert snapshot.get_vu("right") == pytest.approx(0.75)
    assert snapshot.get_peak("right") == pytest.approx(0.9)
    np.testing.assert_allclose(snapshot.get_bins("left"), [0.1, 0.2], rtol=1e-6, atol=1e-7)
    np.testing.assert_array_equal(snapshot.get_samples("right"), [3, 4])


def test_audio_snapshot_empty_input_has_safe_defaults():
    snapshot = AudioSnapshot()
    assert snapshot.get_vu("left") == 0.0
    assert snapshot.get_peak("right") == 0.0
    assert snapshot.get_bins("mono").size == 0
    assert snapshot.get_samples("mono") is None


def test_media_progress_is_bounded_and_handles_unknown_duration():
    assert MediaSnapshot(duration=100, elapsed=25).progress_pc == pytest.approx(0.25)
    assert MediaSnapshot(duration=100, elapsed=150).progress_pc == 1.0
    assert MediaSnapshot(duration=100, elapsed=-10).progress_pc == 0.0
    assert MediaSnapshot(duration=0, elapsed=20).progress_pc == 0.0


def test_snapshots_are_immutable_value_objects():
    audio = AudioSnapshot()
    media = MediaSnapshot()
    with pytest.raises((AttributeError, TypeError)):
        audio.bpm = 120
    with pytest.raises((AttributeError, TypeError)):
        media.track = "mutated"
