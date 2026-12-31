"""Report ring-buffer operation timing without imposing machine-specific limits.

Run from the repository root:
    python tests/phase10/benchmarks/benchmark_audio_ring_buffer.py

The output is a measurement baseline, not a pass/fail performance gate.
"""

from __future__ import annotations

import statistics
import time

import numpy as np

from pyvisualiser.core.audio_ring_buffer import AudioRingBuffer


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((len(ordered) - 1) * p)))
    return ordered[index]


def main(iterations: int = 20_000, chunk_size: int = 1024) -> None:
    ring = AudioRingBuffer(capacity=32768, max_chunk=4096)
    chunk = np.arange(chunk_size, dtype=np.int16)
    timings_us: list[float] = []

    for _ in range(iterations):
        started = time.perf_counter_ns()
        ring.write(chunk)
        if ring.available_read >= chunk_size:
            ring.read(chunk_size)
        timings_us.append((time.perf_counter_ns() - started) / 1000.0)

    print(f"iterations: {iterations}")
    print(f"chunk_size: {chunk_size}")
    print(f"median_us: {statistics.median(timings_us):.3f}")
    print(f"p95_us: {percentile(timings_us, 0.95):.3f}")
    print(f"p99_us: {percentile(timings_us, 0.99):.3f}")
    print(f"max_us: {max(timings_us):.3f}")
    print(f"available_read_end: {ring.available_read}")


if __name__ == "__main__":
    main()
