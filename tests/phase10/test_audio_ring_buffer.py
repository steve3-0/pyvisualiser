"""Deterministic tests for the standalone audio ring buffer.

Import the module by file path so these data-structure tests do not need to
initialise the package facade (which imports the native audio/graphics stack).
"""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import pytest


MODULE_PATH = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "pyvisualiser"
    / "core"
    / "audio_ring_buffer.py"
)
_spec = spec_from_file_location("_phase10_audio_ring_buffer", MODULE_PATH)
_module = module_from_spec(_spec)
assert _spec is not None and _spec.loader is not None
_spec.loader.exec_module(_module)
AudioRingBuffer = _module.AudioRingBuffer


def test_read_returns_none_when_insufficient_samples():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    ring.write(np.array([1, 2, 3], dtype=np.int16))
    assert ring.read(4) is None
    assert ring.available_read == 3


def test_write_and_read_preserve_sample_order():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    source = np.arange(6, dtype=np.int16)

    assert ring.write(source) == 6
    result = ring.read(6)

    np.testing.assert_array_equal(result, source)
    assert ring.available_read == 0
    assert ring.available_write == 8


def test_read_crosses_wrap_boundary_as_contiguous_view():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    ring.write(np.arange(6, dtype=np.int16))
    np.testing.assert_array_equal(ring.read(4), np.array([0, 1, 2, 3], dtype=np.int16))
    ring.write(np.array([6, 7, 8, 9], dtype=np.int16))

    result = ring.read(6)
    np.testing.assert_array_equal(result, np.array([4, 5, 6, 7, 8, 9], dtype=np.int16))
    assert np.shares_memory(result, ring._buffer)


def test_overflow_discards_oldest_unread_samples():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    ring.write(np.arange(6, dtype=np.int16))
    ring.write(np.arange(6, 12, dtype=np.int16))

    assert ring.available_read == 8
    np.testing.assert_array_equal(
        ring.read(8), np.arange(4, 12, dtype=np.int16)
    )


def test_oversized_write_keeps_newest_capacity_samples():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    written = ring.write(np.arange(12, dtype=np.int16))

    assert written == 8
    np.testing.assert_array_equal(
        ring.read(8), np.arange(4, 12, dtype=np.int16)
    )


def test_read_latest_returns_latest_samples_and_discards_backlog():
    ring = AudioRingBuffer(capacity=16, max_chunk=8)
    ring.write(np.arange(12, dtype=np.int16))

    latest = ring.read_latest(5)

    np.testing.assert_array_equal(latest, np.arange(7, 12, dtype=np.int16))
    assert ring.available_read == 0


def test_bytes_input_is_interpreted_as_int16_samples():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    source = np.array([-32768, -1, 0, 32767], dtype=np.int16)

    assert ring.write(source.tobytes()) == 4
    np.testing.assert_array_equal(ring.read(4), source)


def test_clear_resets_indices_counts_and_storage():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    ring.write(np.array([1, 2, 3], dtype=np.int16))
    ring.clear()

    assert ring.available_read == 0
    assert ring.available_write == 8
    assert ring.read(1) is None
    assert np.count_nonzero(ring._buffer) == 0



def test_zero_length_read_returns_empty_view():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    result = ring.read(0)
    assert result is not None
    assert result.size == 0


def test_negative_read_count_is_rejected():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    with pytest.raises(ValueError):
        ring.read(-1)


def test_read_exact_capacity():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    source = np.arange(8, dtype=np.int16)
    ring.write(source)

    np.testing.assert_array_equal(ring.read(8), source)
    assert ring.available_read == 0


def test_read_more_than_capacity_is_rejected_without_state_change():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    source = np.arange(8, dtype=np.int16)
    ring.write(source)

    with pytest.raises(ValueError):
        ring.read(9)

    assert ring.available_read == 8
    np.testing.assert_array_equal(ring.read(8), source)


def test_zero_length_write_changes_nothing():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)
    ring.write(np.array([1, 2, 3], dtype=np.int16))
    before = ring.available_read

    assert ring.write(np.array([], dtype=np.int16)) == 0
    assert ring.available_read == before
    np.testing.assert_array_equal(
        ring.read(3), np.array([1, 2, 3], dtype=np.int16)
    )


def test_repeated_wraparound_preserves_order():
    ring = AudioRingBuffer(capacity=8, max_chunk=4)

    for i in range(100):
        source = np.array([i * 2, i * 2 + 1], dtype=np.int16)
        assert ring.write(source) == 2
        result = ring.read(2)
        np.testing.assert_array_equal(result, source)

    assert ring.available_read == 0
