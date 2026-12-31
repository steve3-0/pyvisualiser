"""Opt-in bounded-memory stress test; enable with PYVISUALISER_RUN_SOAK=1."""

import os

import numpy as np
import pytest

from pyvisualiser.core.audio_ring_buffer import AudioRingBuffer


pytestmark = pytest.mark.skipif(
    os.getenv("PYVISUALISER_RUN_SOAK") != "1",
    reason="Long-running soak test; set PYVISUALISER_RUN_SOAK=1 to enable",
)


def test_ring_buffer_remains_bounded_under_repeated_overwrite_and_reads():
    capacity = 32768
    ring = AudioRingBuffer(capacity=capacity, max_chunk=4096)
    chunk = np.arange(1024, dtype=np.int16)

    for _ in range(20_000):
        ring.write(chunk)
        if ring.available_read >= 2048:
            data = ring.read(2048)
            assert data is not None
            assert len(data) == 2048
        assert 0 <= ring.available_read <= capacity
        assert 0 <= ring.available_write <= capacity

    assert ring._buffer.size == capacity + ring.max_chunk
