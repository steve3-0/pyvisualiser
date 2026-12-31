"""Immutable audio/media snapshot payload contracts."""

import numpy as np
import pytest

from pyvisualiser.styles.base_defs import Channel
from pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot


@pytest.mark.parametrize(
    ("channel", "expected"),
    [("left", 0.25), ("right", 0.75), ("mono", 0.5), (Channel.LEFT, 0.25)],
)
def test_audio_snapshot_resolves_vu_by_channel(channel, expected):
    snapshot = AudioSnapshot(vu={"left": 0.25, "right": 0.75, "mono": 0.5})
    assert snapshot.get_vu(channel) == pytest.approx(expected)


def test_audio_snapshot_returns_empty_defaults_without_measurements():
    snapshot = AudioSnapshot()
    assert snapshot.get_vu("left") == 0.0
    assert snapshot.get_peak("left") == 0.0
    assert snapshot.get_samples("left") is None
    assert snapshot.get_bins("left").size == 0


def test_audio_snapshot_coerces_channel_bins_to_float32():
    snapshot = AudioSnapshot(bins={"left": [0, 1, 2], "right": [3, 4, 5]})

    bins = snapshot.get_bins("right")

    assert bins.dtype == np.float32
    np.testing.assert_array_equal(bins, np.array([3, 4, 5], dtype=np.float32))


def test_audio_snapshot_returns_channel_samples():
    left = np.array([1, 2], dtype=np.int16)
    right = np.array([3, 4], dtype=np.int16)
    snapshot = AudioSnapshot(samples={"left": left, "right": right})

    assert snapshot.get_samples(Channel.RIGHT) is right


def test_media_progress_is_clamped_and_handles_zero_duration():
    assert MediaSnapshot(duration=0, elapsed=5).progress_pc == 0.0
    assert MediaSnapshot(duration=100, elapsed=-10).progress_pc == 0.0
    assert MediaSnapshot(duration=100, elapsed=25).progress_pc == 0.25
    assert MediaSnapshot(duration=100, elapsed=150).progress_pc == 1.0


def test_media_snapshot_selects_album_or_artist_artwork():
    album_art = object()
    artist_art = object()
    snapshot = MediaSnapshot(album_art=album_art, artist_art=artist_art)

    assert snapshot.get_art("album") is album_art
    assert snapshot.get_art("artist") is artist_art
