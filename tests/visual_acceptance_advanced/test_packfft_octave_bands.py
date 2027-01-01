"""Acceptance tests for AudioProcessor octave-band generation and packing.

These tests isolate the production numerical methods without opening audio
devices or starting worker threads. They deliberately test the current
contract: FFT magnitudes are squared, bins are grouped by upper-frequency
boundaries, band power is RSS, pink tilt is applied in dB, and the result is
passed through the processor's dynamic normaliser.
"""

import math

import numpy as np
import pytest

from pyvisualiser.core.processaudio import (
    AudioProcessor,
    FFT_SIZE,
    RATE,
    FIRSTCENTREFREQ,
    LASTCENTREFREQ,
    OCTAVE,
)


def make_processor(bin_values=None, *, min_db=-70.0, peak_db=0.0):
    processor = AudioProcessor.__new__(AudioProcessor)
    processor.fft_size = FFT_SIZE
    processor.minC = float(min_db)
    processor.peakC = float(peak_db)
    processor.bins = {
        "left": np.zeros(FFT_SIZE // 2 + 1, dtype=np.float32),
        "right": np.zeros(FFT_SIZE // 2 + 1, dtype=np.float32),
        "mono": np.zeros(FFT_SIZE // 2 + 1, dtype=np.float32),
    }
    if bin_values is not None:
        processor.bins["left"][: len(bin_values)] = np.asarray(bin_values, dtype=np.float32)
    return processor


def expected_band_db(values, start_bin, upper_hz, bw, tilt):
    end_bin = start_bin
    while end_bin < len(values) and end_bin * bw <= upper_hz:
        end_bin += 1
    if end_bin > start_bin:
        power = float(np.sum(np.square(values[start_bin:end_bin])))
        centre = math.sqrt(max(start_bin * bw, bw) * max(upper_hz, bw))
    else:
        power = float(values[min(start_bin, len(values) - 1)] ** 2)
        centre = max(upper_hz, bw)
    level = 10.0 * math.log10(power + 1e-14)
    if centre > 0:
        level += tilt * math.log2(centre / 1000.0)
    return level, end_bin


def test_create_bands_are_strictly_increasing_and_below_requested_limit():
    processor = make_processor()
    bands = processor.createBands(OCTAVE)

    assert len(bands) > 10
    assert all(a < b for a, b in zip(bands, bands[1:]))
    assert bands[-1] < LASTCENTREFREQ
    assert bands[0] > FIRSTCENTREFREQ
    assert all(math.isfinite(value) for value in bands)


@pytest.mark.parametrize("spacing", [1, 2, 3, 6, 12])
def test_create_bands_supports_common_fractional_octave_spacings(spacing):
    processor = make_processor()
    bands = processor.createBands(spacing)

    assert bands
    assert all(math.isfinite(value) and value > 0 for value in bands)
    assert all(a < b for a, b in zip(bands, bands[1:]))


def test_create_bands_respects_custom_final_frequency():
    processor = make_processor()
    bands = processor.createBands(3, fcentre=100.0, flast=2000.0)

    assert bands
    assert bands[-1] < 2000.0


def test_packfft_uses_inclusive_upper_bin_boundary_and_rss(monkeypatch):
    processor = make_processor([0, 1, 2, 3, 4, 5])
    bw = processor.bin_bandwidth
    monkeypatch.setattr(processor, "normalise", lambda level: level)

    upper_edges = [2 * bw, 4 * bw]
    result = processor.packFFT(upper_edges, tilt_db_per_oct=0.0)

    expected = [
        10.0 * math.log10(1**2 + 2**2 + 1e-14),
        10.0 * math.log10(3**2 + 4**2 + 1e-14),
    ]
    np.testing.assert_allclose(result, expected, rtol=1e-6, atol=1e-6)


def test_packfft_uses_independent_channel_bins(monkeypatch):
    processor = make_processor()
    processor.bins["left"][1:3] = [1.0, 1.0]
    processor.bins["right"][1:3] = [3.0, 4.0]
    monkeypatch.setattr(processor, "normalise", lambda level: level)

    edge = [2 * processor.bin_bandwidth]
    left = processor.packFFT(edge, channel="left", tilt_db_per_oct=0.0)
    right = processor.packFFT(edge, channel="right", tilt_db_per_oct=0.0)

    assert right[0] > left[0]
    assert right[0] == pytest.approx(10.0 * math.log10(25.0 + 1e-14))


def test_packfft_pink_tilt_changes_level_by_expected_octave_slope(monkeypatch):
    processor = make_processor()
    processor.bins["left"][1:5] = 1.0
    monkeypatch.setattr(processor, "normalise", lambda level: level)

    edge_1 = [1000.0]
    edge_2 = [2000.0]
    level_1 = processor.packFFT(edge_1, tilt_db_per_oct=3.0)[0]
    level_2 = processor.packFFT(edge_2, tilt_db_per_oct=3.0)[0]

    # Different band widths change the summed power, so compare against the
    # explicit tilt contribution rather than assuming equal raw band power.
    raw_1, _ = expected_band_db(processor.bins["left"], 1, 1000.0,
                                processor.bin_bandwidth, 0.0)
    raw_2, _ = expected_band_db(processor.bins["left"], 1, 2000.0,
                                processor.bin_bandwidth, 0.0)
    assert level_1 - raw_1 == pytest.approx(
        3.0 * math.log2(math.sqrt(max(processor.bin_bandwidth, processor.bin_bandwidth)
                                  * max(1000.0, processor.bin_bandwidth)) / 1000.0)
    )
    assert level_2 - raw_2 == pytest.approx(
        3.0 * math.log2(math.sqrt(max(processor.bin_bandwidth, processor.bin_bandwidth)
                                  * max(2000.0, processor.bin_bandwidth)) / 1000.0)
    )


def test_packfft_zero_tilt_matches_uncompensated_band_power(monkeypatch):
    processor = make_processor([0, 0.5, 1.0, 1.5, 2.0])
    monkeypatch.setattr(processor, "normalise", lambda level: level)

    edge = [2 * processor.bin_bandwidth]
    actual = processor.packFFT(edge, tilt_db_per_oct=0.0)[0]
    expected = 10.0 * math.log10(0.5**2 + 1.0**2 + 1e-14)
    assert actual == pytest.approx(expected)


def test_packfft_empty_band_list_returns_empty_list():
    processor = make_processor()
    assert processor.packFFT([]) == []


def test_packfft_normalised_output_is_finite_and_clamped():
    processor = make_processor()
    processor.bins["left"][1:] = np.linspace(0.0, 1.0, FFT_SIZE // 2,
                                               dtype=np.float32)
    bands = processor.createBands(OCTAVE)
    result = processor.packFFT(bands)

    assert len(result) == len(bands)
    assert np.isfinite(result).all()
    assert all(0.0 <= value <= 1.0 for value in result)


def test_packfft_silence_remains_finite_and_within_normalised_range():
    processor = make_processor()
    result = processor.packFFT(processor.createBands(OCTAVE))

    assert result
    assert np.isfinite(result).all()
    assert all(0.0 <= value <= 1.0 for value in result)


def test_packfft_does_not_mutate_fft_magnitude_input():
    processor = make_processor()
    rng = np.random.default_rng(20261231)
    bins = rng.random(FFT_SIZE // 2 + 1, dtype=np.float32)
    processor.bins["left"][:] = bins
    before = processor.bins["left"].copy()

    processor.packFFT(processor.createBands(OCTAVE))

    np.testing.assert_array_equal(processor.bins["left"], before)


def test_bin_bandwidth_tracks_configured_fft_size():
    processor = make_processor()
    assert processor.bin_bandwidth == pytest.approx(RATE / FFT_SIZE)
