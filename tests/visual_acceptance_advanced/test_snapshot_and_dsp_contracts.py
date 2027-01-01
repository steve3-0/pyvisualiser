import numpy as np
import pytest

from pyvisualiser.styles.base_defs import Channel
from pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot


@pytest.mark.parametrize(
    "channel,expected",
    [
        ("left", 0.25),
        ("right", 0.75),
        (Channel.LEFT, 0.25),
        (Channel.RIGHT, 0.75),
    ],
)
def test_vu_channel_lookup_accepts_string_and_enum(channel, expected):
    snapshot = AudioSnapshot(vu={"left": 0.25, "right": 0.75})
    assert snapshot.get_vu(channel) == pytest.approx(expected)


def test_peak_and_sample_channel_lookup():
    samples = np.array([3, -4, 5], dtype=np.int16)
    snapshot = AudioSnapshot(
        peaks={"left": 0.4, "right": 0.9},
        samples={"left": np.array([1, 2], dtype=np.int16), "right": samples},
    )
    assert snapshot.get_peak(Channel.RIGHT) == pytest.approx(0.9)
    np.testing.assert_array_equal(snapshot.get_samples("right"), samples)


def test_fft_packing_is_deterministic_bounded_and_band_count_preserving():
    bins = np.full(2049, 0.1, dtype=np.float32)
    bins[12:18] = 0.9
    snapshot = AudioSnapshot(
        bins={"left": bins},
        bin_bandwidth=44100 / 4096,
    )
    bands = [100, 200, 400, 800, 1600, 3200, 6400, 12000]
    first = snapshot.pack_fft(bands, "left")
    second = snapshot.pack_fft(bands, "left")
    assert len(first) == len(bands)
    assert first == pytest.approx(second)
    assert all(0.0 <= value <= 1.0 for value in first)


def test_fft_silence_maps_to_zero():
    snapshot = AudioSnapshot(
        bins={"mono": np.zeros(2049, dtype=np.float32)},
        bin_bandwidth=44100 / 4096,
    )
    assert snapshot.pack_fft([100, 200, 400, 800], "mono") == pytest.approx([0.0] * 4)


def test_media_progress_clamps_all_transport_boundaries():
    assert MediaSnapshot(duration=100, elapsed=0).progress_pc == pytest.approx(0.0)
    assert MediaSnapshot(duration=100, elapsed=25).progress_pc == pytest.approx(0.25)
    assert MediaSnapshot(duration=100, elapsed=100).progress_pc == pytest.approx(1.0)
    assert MediaSnapshot(duration=100, elapsed=140).progress_pc == pytest.approx(1.0)
    assert MediaSnapshot(duration=100, elapsed=-10).progress_pc == pytest.approx(0.0)
    assert MediaSnapshot(duration=0, elapsed=20).progress_pc == pytest.approx(0.0)


def test_get_bins_accepts_direct_numpy_array_input():
    expected = np.array([0.1, 0.2, 0.3], dtype=np.float32)
    snapshot = AudioSnapshot(bins=expected)
    np.testing.assert_allclose(snapshot.get_bins(), expected, rtol=1e-6, atol=1e-7)


def test_snapshot_dataclasses_reject_attribute_reassignment():
    audio = AudioSnapshot()
    media = MediaSnapshot()
    with pytest.raises((AttributeError, TypeError)):
        audio.bpm = 120
    with pytest.raises((AttributeError, TypeError)):
        media.track = "changed"
