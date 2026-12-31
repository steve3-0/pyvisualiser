"""Audio analysis primitives that do not open an input device or start threads."""

import pytest

pytest.importorskip("pyaudio")
pytest.importorskip("aubio")
pytest.importorskip("events")

from pyvisualiser.core.processaudio import AudioAnalyser, WindowAve


def test_window_average_tracks_recent_values():
    average = WindowAve(3)

    assert average.average(4.0) == pytest.approx(2.0)
    assert average.average(7.0) == pytest.approx(4.0)


def test_window_average_reset_silence_uses_zero_baseline():
    average = WindowAve(4)
    average.reset("silence")

    assert average.average(0.0) == pytest.approx(0.0)


def test_audio_analyser_get_state_returns_copy_and_clears_beat_flag():
    analyser = AudioAnalyser(rate=44100, hop_s=512, win_s=4096)
    analyser.audioanalysis["beat"] = True

    state = analyser.get_state()

    assert state["beat"] is True
    assert analyser.audioanalysis["beat"] is False
    state["volume"] = 99.0
    assert analyser.audioanalysis["volume"] != 99.0

    analyser.stop()
