"""Deterministic numerical acceptance tests for the production 4K rFFT.

No PortAudio device or graphics context is created. AudioProcessor is allocated
without __init__ so the tests exercise its production calcFFT implementation
while avoiding hardware discovery and worker startup.
"""

import numpy as np
import pytest

from pyvisualiser.core.processaudio import AudioProcessor, FFT_SIZE, RATE, WINDOW


def make_processor():
    processor = AudioProcessor.__new__(AudioProcessor)
    processor.fft_size = FFT_SIZE
    processor.window = np.kaiser(FFT_SIZE, WINDOW).astype(np.float32)
    processor.window_scale = float(max(np.sum(processor.window) / 2.0, 1e-9) * 32768.0)
    processor.fft_history = {
        "left": np.zeros(FFT_SIZE, dtype=np.float32),
        "right": np.zeros(FFT_SIZE, dtype=np.float32),
    }
    return processor


def tone(bin_number, amplitude=0.6, phase=0.0, size=FFT_SIZE):
    n = np.arange(size, dtype=np.float64)
    return (amplitude * 32768.0 * np.sin(2.0 * np.pi * bin_number * n / FFT_SIZE + phase)).astype(np.float32)


def peak_bin(spectrum, low=1):
    return int(np.argmax(spectrum[low:]) + low)


def test_fft_has_expected_4k_real_transform_shape_and_resolution():
    processor = make_processor()
    result = processor.calcFFT(np.zeros(FFT_SIZE, dtype=np.float32))

    assert processor.fft_size == 4096
    assert result.shape == (FFT_SIZE // 2 + 1,)
    assert processor.bin_bandwidth == pytest.approx(RATE / FFT_SIZE)
    assert processor.bin_bandwidth == pytest.approx(10.7666015625)


def test_silence_produces_zero_spectral_magnitude():
    result = make_processor().calcFFT(np.zeros(FFT_SIZE, dtype=np.float32))
    np.testing.assert_array_equal(result, np.zeros(FFT_SIZE // 2 + 1, dtype=np.float32))


def test_bin_centred_sine_has_correct_peak_and_amplitude_calibration():
    processor = make_processor()
    k = 40
    amplitude = 0.6
    result = processor.calcFFT(tone(k, amplitude=amplitude))

    assert peak_bin(result) == k
    assert result[k] == pytest.approx(amplitude, rel=0.015, abs=0.002)


def test_two_tones_produce_two_distinct_spectral_peaks():
    processor = make_processor()
    signal = tone(31, 0.35) + tone(173, 0.2, phase=0.37)
    result = processor.calcFFT(signal)

    assert result[31] == pytest.approx(0.35, rel=0.02)
    assert result[173] == pytest.approx(0.2, rel=0.02)
    # A Kaiser window has a multi-bin main lobe, so adjacent-bin ratios
    # are not a valid peak-separation criterion. Check each tone in a
    # narrow neighbourhood and ensure the two maxima remain distinct.
    left_region = result[28:35]
    right_region = result[170:177]
    assert int(np.argmax(left_region)) + 28 == 31
    assert int(np.argmax(right_region)) + 170 == 173
    assert left_region.max() > 0.30
    assert right_region.max() > 0.17


def test_left_and_right_fft_histories_are_independent():
    processor = make_processor()
    processor.fft_history["left"][:] = tone(25, 0.5)
    processor.fft_history["right"][:] = tone(120, 0.25)

    left = processor.calcFFT("left")
    right = processor.calcFFT("right")

    assert peak_bin(left) == 25
    assert peak_bin(right) == 120
    assert left[25] == pytest.approx(0.5, rel=0.02)
    assert right[120] == pytest.approx(0.25, rel=0.02)


def test_short_raw_input_is_right_aligned_and_zero_padded():
    processor = make_processor()
    short = tone(16, 0.4, size=1024)
    padded = np.zeros(FFT_SIZE, dtype=np.float32)
    padded[-len(short):] = short

    actual = processor.calcFFT(short)
    expected = np.abs(np.fft.rfft(padded * processor.window)) / processor.window_scale
    np.testing.assert_allclose(actual, expected, rtol=2e-6, atol=3e-8)


def test_long_raw_input_uses_only_the_latest_fft_window():
    processor = make_processor()
    old = tone(12, 0.9)
    latest = tone(90, 0.3)
    combined = np.concatenate((old, latest))

    actual = processor.calcFFT(combined)
    expected = processor.calcFFT(latest)
    np.testing.assert_allclose(actual, expected, rtol=2e-6, atol=3e-8)
    assert peak_bin(actual) == 90


def test_sliding_history_result_matches_direct_windowed_reference():
    processor = make_processor()
    signal = tone(67, 0.42, phase=0.2)
    processor.fft_history["left"][:] = signal

    actual = processor.calcFFT("left")
    expected = np.abs(np.fft.rfft(signal * processor.window)) / processor.window_scale
    np.testing.assert_allclose(actual, expected, rtol=2e-6, atol=3e-8)


def test_off_bin_tone_remains_finite_and_peaks_near_its_true_frequency():
    processor = make_processor()
    # Half-bin offset intentionally exercises the Kaiser window's leakage shape.
    result = processor.calcFFT(tone(55.5, 0.5))

    assert np.isfinite(result).all()
    assert peak_bin(result) in (55, 56)
    assert result.max() > 0.2
    assert np.count_nonzero(result > result.max() * 0.01) > 1


def test_fft_output_is_finite_for_full_scale_and_clipped_integer_range_inputs():
    processor = make_processor()
    full_scale = np.where(np.arange(FFT_SIZE) % 2, 32767.0, -32768.0).astype(np.float32)
    result = processor.calcFFT(full_scale)

    assert np.isfinite(result).all()
    assert np.all(result >= 0.0)


def test_empty_input_is_handled_as_silence():
    result = make_processor().calcFFT(np.array([], dtype=np.float32))
    assert result.shape == (FFT_SIZE // 2 + 1,)
    np.testing.assert_array_equal(result, np.zeros_like(result))
