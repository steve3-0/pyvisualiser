"""Hardware-free integration tests for the production audio capture pipeline."""

from types import SimpleNamespace

import numpy as np
import pyaudio
import pytest

from pyvisualiser.core.audio_ring_buffer import AudioRingBuffer
from pyvisualiser.core.processaudio import (
    AudioProcessor,
    FFT_SIZE,
    FRAME,
    FRAMESIZE,
)


class RecordingAnalyser:
    """Small stand-in for the asynchronous aubio analyser."""

    hop_s = FRAME // 2

    def __init__(self):
        self.chunks = []

    def add_samples(self, samples):
        self.chunks.append(np.array(samples, copy=True))


@pytest.fixture
def processor():
    """Build AudioProcessor without opening a physical audio device."""
    audio = AudioProcessor.__new__(AudioProcessor)
    audio.ring_buffer = AudioRingBuffer(capacity=32768, max_chunk=FRAMESIZE)
    audio.samples = {
        "left": np.zeros(FRAME, dtype=np.int16),
        "right": np.zeros(FRAME, dtype=np.int16),
        "mono": np.zeros(FRAME, dtype=np.int16),
    }
    audio.fft_size = FFT_SIZE
    audio.fft_history = {
        "left": np.zeros(FFT_SIZE, dtype=np.float32),
        "right": np.zeros(FFT_SIZE, dtype=np.float32),
    }
    audio.analysis = RecordingAnalyser()
    audio.recording = []
    audio.audio_available = False
    return audio


def interleaved(left, right):
    data = np.empty(FRAMESIZE, dtype=np.int16)
    data[0::2] = left
    data[1::2] = right
    return data


def test_callback_writes_capture_bytes_and_returns_continue(processor):
    left = np.arange(FRAME, dtype=np.int16)
    right = -left
    data = interleaved(left, right)

    result = processor.callback(data.tobytes(), FRAME, {}, 0)

    assert result == (None, pyaudio.paContinue)
    assert processor.ring_buffer.available_read == FRAMESIZE
    np.testing.assert_array_equal(processor.ring_buffer.read(FRAMESIZE), data)


def test_callback_accepts_input_overflow_status_without_losing_contract(processor):
    data = np.arange(FRAMESIZE, dtype=np.int16)

    result = processor.callback(
        data.tobytes(), FRAME, {}, pyaudio.paInputOverflow
    )

    assert result == (None, pyaudio.paContinue)
    assert processor.ring_buffer.available_read == FRAMESIZE


def test_audio_is_unavailable_until_a_complete_interleaved_frame_exists(processor):
    initial_left = processor.fft_history["left"].copy()
    processor.ring_buffer.write(np.arange(FRAMESIZE - 1, dtype=np.int16))

    assert processor.is_audio_available() is False
    assert processor.audio_available is False
    assert processor.analysis.chunks == []
    np.testing.assert_array_equal(processor.fft_history["left"], initial_left)


def test_complete_frame_splits_stereo_builds_mono_and_hands_off_two_hops(processor):
    left = np.arange(FRAME, dtype=np.int16) - 400
    right = 300 - np.arange(FRAME, dtype=np.int16)
    data = interleaved(left, right)
    processor.callback(data.tobytes(), FRAME, {}, 0)

    assert processor.is_audio_available() is True
    np.testing.assert_array_equal(processor.samples["left"], left)
    np.testing.assert_array_equal(processor.samples["right"], right)
    expected_mono = np.mean(data.reshape(-1, 2), axis=1).astype(np.int16)
    np.testing.assert_array_equal(processor.samples["mono"], expected_mono)

    assert len(processor.analysis.chunks) == 2
    for index, chunk in enumerate(processor.analysis.chunks):
        expected = expected_mono[index * 512:(index + 1) * 512].astype(np.float32) / 32768.0
        assert chunk.dtype == np.float32
        np.testing.assert_allclose(chunk, expected, rtol=0, atol=0)

    np.testing.assert_array_equal(
        processor.fft_history["left"][-FRAME:], left.astype(np.float32)
    )
    np.testing.assert_array_equal(
        processor.fft_history["right"][-FRAME:], right.astype(np.float32)
    )


def test_callback_and_consumer_drain_multiple_queued_frames_in_order(processor):
    frames = []
    for value in (10, 20, 30):
        left = np.full(FRAME, value, dtype=np.int16)
        right = np.full(FRAME, -value, dtype=np.int16)
        data = interleaved(left, right)
        frames.append(data)
        processor.callback(data.tobytes(), FRAME, {}, 0)

    assert processor.ring_buffer.available_read == 3 * FRAMESIZE
    for expected in frames:
        assert processor.is_audio_available() is True
        np.testing.assert_array_equal(processor.samples["left"], expected[0::2])
        np.testing.assert_array_equal(processor.samples["right"], expected[1::2])

    assert processor.is_audio_available() is False
    assert processor.ring_buffer.available_read == 0
    assert len(processor.analysis.chunks) == 6


def test_four_frames_fill_the_4096_sample_sliding_fft_history(processor):
    expected_left = []
    expected_right = []

    for value in (1, 2, 3, 4):
        left = np.full(FRAME, value, dtype=np.int16)
        right = np.full(FRAME, -value, dtype=np.int16)
        data = interleaved(left, right)
        processor.callback(data.tobytes(), FRAME, {}, 0)
        assert processor.is_audio_available() is True
        expected_left.append(left.astype(np.float32))
        expected_right.append(right.astype(np.float32))

    np.testing.assert_array_equal(
        processor.fft_history["left"], np.concatenate(expected_left)
    )
    np.testing.assert_array_equal(
        processor.fft_history["right"], np.concatenate(expected_right)
    )
