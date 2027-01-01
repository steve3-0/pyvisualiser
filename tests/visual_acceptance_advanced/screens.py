"""State-matrix screens: one screenshot compares multiple known input states.

These screens use the production visualiser components. Each panel supplies
its own immutable AudioSnapshot or MediaSnapshot, so the states are isolated
and repeatable rather than depending on live audio or track timing.
"""
from __future__ import annotations

import numpy as np

from pyvisualiser.core.framecore import Frame
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.styles.base_defs import Channel, MetadataKey
from pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot
from pyvisualiser.styles.styles import (
    BackgroundStyle,
    OutlineStyle,
    TextStyle,
    VUBarStyle,
    BarStyle,
    SpectrumStyle,
    OscillogrammeStyle,
    PlayProgressStyle,
)
from pyvisualiser.visualisers.text import TextFrame
from pyvisualiser.visualisers.vumeters import VUBar
from pyvisualiser.visualisers.spectrum import SpectrumFrame
from pyvisualiser.visualisers.oscillogramme import OscilogrammeBar
from pyvisualiser.visualisers.playprogress import PlayProgressFrame
from pyvisualiser.visualisers.metadata import MetaText


class StatePanel(Frame):
    """Frame that feeds a fixed telemetry state to its child visualisers."""
    def __init__(self, parent, label, *, audio=None, media=None):
        self.state_audio = audio
        self.state_media = media
        super().__init__(
            parent=parent,
            config=FrameConfig(
                theme="hifi",
                padding=5,
                background=BackgroundStyle(colour="dark", colour_opacity=0.72),
                outline=OutlineStyle(colour="mid", width=1),
            ),
        )
        content = self.add_rows(
            ratios=(0.22, 0.78),
            padpc=0.04,
            config=FrameConfig(padding=3),
        )
        content += TextFrame(
            content,
            text=label,
            visuals=TextStyle(font_size=15, colour="foreground"),
            config=FrameConfig(padding=2),
        )
        self.content = content

    def update_screen(self, audio=None, media=None):
        # The production Frame implementation performs normal z-order,
        # background and outline handling, but with this panel's own snapshot.
        return super().update_screen(
            audio=self.state_audio,
            media=self.state_media,
        )


class StateMatrixScreen(Frame):
    """Common two-by-two layout for controlled state comparisons."""
    acceptance_family = "State matrix"

    def __init__(self, platform, title):
        self._title = title
        super().__init__(
            platform,
            config=FrameConfig(
                theme="hifi",
                padding=8,
                background=BackgroundStyle(colour="background"),
            ),
        )
        self.rows = self.add_rows(
            ratios=(1, 1),
            padpc=0.03,
            config=FrameConfig(padding=3),
        )
        self._row_cursor = 0

    @property
    def title(self):
        return self._title

    @property
    def type(self):
        return "Visual Acceptance"

    def add_panel(self, label, *, audio=None, media=None, visualiser=None, row=None):
        row_index = self._row_cursor if row is None else row
        if row is None:
            self._row_cursor += 1
        if row_index > 3:
            raise ValueError("A state matrix supports at most four panels")
        row_framer = self.rows.frames[row_index // 2]
        if not hasattr(row_framer, "_state_cols"):
            row_framer._state_cols = row_framer.add_cols(
                ratios=(1, 1),
                padpc=0.03,
                config=FrameConfig(padding=3),
            )
        panel = StatePanel(
            row_framer._state_cols,
            label,
            audio=audio,
            media=media,
        )
        row_framer._state_cols += panel
        if visualiser is not None:
            panel.content += visualiser(panel.content)
        return panel


def _vu(level, peak):
    return AudioSnapshot(
        vu={"mono": float(level)},
        peaks={"mono": float(peak)},
    )


def _spectrum_bins(peaks=()):
    """Build deterministic 4096-point FFT magnitude bins."""
    bins = np.full(2049, 1e-6, dtype=np.float32)
    for centre, amplitude, width in peaks:
        lo = max(1, centre - width * 3)
        hi = min(len(bins), centre + width * 3 + 1)
        x = np.arange(lo, hi, dtype=np.float32)
        bins[lo:hi] = np.maximum(
            bins[lo:hi],
            amplitude * np.exp(-0.5 * ((x - centre) / max(1, width)) ** 2),
        )
    return bins


def _wave(kind):
    n = 4096
    x = np.arange(n, dtype=np.float32)
    if kind == "silence":
        signal = np.zeros(n, dtype=np.float32)
    elif kind == "sine":
        signal = 0.55 * np.sin(2 * np.pi * 24 * x / n)
    elif kind == "dual tone":
        signal = 0.35 * np.sin(2 * np.pi * 18 * x / n) + 0.25 * np.sin(2 * np.pi * 71 * x / n)
    elif kind == "clipped":
        signal = np.clip(1.6 * np.sin(2 * np.pi * 32 * x / n), -0.75, 0.75)
    else:
        raise ValueError(kind)
    return np.asarray(np.round(signal * 32767), dtype=np.int16)


class VA16MeterStateMatrix(StateMatrixScreen):
    def __init__(self, platform):
        super().__init__(platform, "VA-16 | Meter state matrix — silence, low, nominal and near full scale")
        style = VUBarStyle(
            bar_style=BarStyle(orient="horz", led_h=7, led_gap=2, peak_h=2, tip=True)
        )
        states = (
            ("SILENCE  0.00", 0.00, 0.00),
            ("LOW  0.15", 0.15, 0.20),
            ("NOMINAL  0.60", 0.60, 0.68),
            ("NEAR FULL SCALE  0.95", 0.95, 1.00),
        )
        for label, level, peak in states:
            snapshot = _vu(level, peak)
            self.add_panel(
                label,
                audio=snapshot,
                visualiser=lambda parent, s=style: VUBar(
                    parent, Channel.MONO, visuals=s,
                    config=FrameConfig(padding=3),
                ),
            )


class VA17SpectrumStateMatrix(StateMatrixScreen):
    def __init__(self, platform):
        super().__init__(platform, "VA-17 | Spectrum state matrix — silence, bass, treble and broadband")
        style = SpectrumStyle(
            barsize_pc=0.65,
            barw_min=2,
            barw_max=12,
            bar_style=BarStyle(led_h=5, led_gap=2, peak_h=2, tip=True),
        )
        states = (
            ("SILENCE", _spectrum_bins()),
            ("BASS DOMINANT", _spectrum_bins(((12, 0.85, 5), (24, 0.35, 7)))),
            ("TREBLE DOMINANT", _spectrum_bins(((150, 0.85, 12), (185, 0.45, 8)))),
            ("BROADBAND", np.linspace(0.03, 0.55, 2049, dtype=np.float32)),
        )
        for label, bins in states:
            snapshot = AudioSnapshot(
                bins={"mono": bins},
                bin_bandwidth=44100 / 4096,
            )
            self.add_panel(
                label,
                audio=snapshot,
                visualiser=lambda parent, s=style: SpectrumFrame(
                    parent, Channel.MONO, visuals=s,
                    config=FrameConfig(padding=3),
                ),
            )


class VA18WaveformStateMatrix(StateMatrixScreen):
    def __init__(self, platform):
        super().__init__(platform, "VA-18 | Waveform state matrix — silence, sine, dual tone and clipping")
        style = OscillogrammeStyle(
            barsize_pc=0.35,
            barw_min=2,
            barw_max=8,
            resolution=1024,
            amp_scale=0.8,
        )
        for label, kind in (
            ("SILENCE", "silence"),
            ("SINE WAVE", "sine"),
            ("DUAL TONE", "dual tone"),
            ("CLIPPED WAVE", "clipped"),
        ):
            snapshot = AudioSnapshot(samples={"mono": _wave(kind)})
            self.add_panel(
                label,
                audio=snapshot,
                visualiser=lambda parent, s=style: OscilogrammeBar(
                    parent, Channel.MONO, visuals=s,
                    config=FrameConfig(padding=3),
                ),
            )


class VA19ProgressStateMatrix(StateMatrixScreen):
    def __init__(self, platform):
        super().__init__(platform, "VA-19 | Playback progress matrix — 0%, 25%, 75% and complete")
        style = PlayProgressStyle(
            format="linear_ends",
            colour="foreground",
            thickness_pc=0.30,
        )
        for label, elapsed in (
            ("START  0%", 0.0),
            ("QUARTER  25%", 60.0),
            ("THREE QUARTERS  75%", 180.0),
            ("COMPLETE  100%", 240.0),
        ):
            media = MediaSnapshot(
                track="Deterministic progress test",
                duration=240.0,
                elapsed=elapsed,
                playing=True,
            )
            self.add_panel(
                label,
                media=media,
                visualiser=lambda parent, s=style: PlayProgressFrame(
                    parent, visuals=s,
                    config=FrameConfig(padding=3),
                ),
            )


class VA20MetadataStateMatrix(StateMatrixScreen):
    def __init__(self, platform):
        super().__init__(platform, "VA-20 | Metadata matrix — empty, normal, long and Unicode text")
        cases = (
            ("EMPTY METADATA", ""),
            ("NORMAL", "Debussy — Clair de Lune"),
            ("LONG TITLE", "The Quietest Passage: An Extended Live Performance Recorded in the Concert Hall"),
            ("UNICODE", "Björk • Sigur Rós • 東京 • naïve façade"),
        )
        for label, track in cases:
            media = MediaSnapshot(track=track)
            self.add_panel(
                label,
                media=media,
                visualiser=lambda parent: MetaText(
                    parent,
                    key=MetadataKey.TRACK,
                    visuals=TextStyle(font_size=19, colour="light", wrap=False),
                    config=FrameConfig(padding=3),
                ),
            )


ADVANCED_VISUAL_ACCEPTANCE_SCREENS = (
    VA16MeterStateMatrix,
    VA17SpectrumStateMatrix,
    VA18WaveformStateMatrix,
    VA19ProgressStateMatrix,
    VA20MetadataStateMatrix,
)
