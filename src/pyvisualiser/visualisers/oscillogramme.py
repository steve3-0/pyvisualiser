#!/usr/bin/env python
"""
Visualiser classes for time-domain waveforms and oscillogrammes.
Part of pyvisualiser.
"""

from typing import Optional, Union, Any
from dataclasses import replace
import numpy as np

from pyvisualiser.core.framecore import Frame, Smoother
from pyvisualiser.core.components import Bar, Line
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.styles.base_defs import Channel
from pyvisualiser.styles.styles import OscillogrammeStyle, BarStyle
from pyvisualiser.presets.oscillogramme_presets import OscillogrammePresets


class OscilogrammeBar(Frame):
    """
    Displays vertical time-domain sample bars with decay dynamics,
    configured via OscillogrammeStyle (encapsulating BarStyle).
    """
    def __init__(
        self,
        parent: Any,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[OscillogrammeStyle] = None
    ) -> None:
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=OscillogrammePresets.DEFAULT,
        )

        super().__init__(parent, config=resolved_config)
        self.channel = channel if isinstance(channel, Channel) else Channel.from_str(str(channel))
        self.oscillograme: OscillogrammeStyle = resolved_visuals
        self.bar_style = self.oscillograme.bar_style
        self.configure()

    def configure(self) -> None:
        for barw in range(self.oscillograme.barw_min, self.oscillograme.barw_max):
            self.bar_gap = int(barw * self.oscillograme.barsize_pc)
            self.bars = int(self.w / max(1, (self.bar_gap + barw)))
            if self.bars <= self.oscillograme.resolution:
                break

        self.barw = barw

        oscillograme_width = self.bars * (self.bar_gap + self.barw)
        if oscillograme_width < self.w and self.bars > 0:
            gaptofill = self.w - oscillograme_width
            self.bar_gap = self.bar_gap + gaptofill / self.bars

        self.current = [Smoother(1.0) for _ in range(self.bars)]
        self.bar = Bar(self, box_size=(self.width, self.h), bar_style=self.bar_style)

    @property
    def width(self) -> int:
        return int(self.bars * (self.bar_gap + self.barw))

    def update_screen(self, audio=None, media=None) -> bool:
        chan_key = self.channel.value if hasattr(self.channel, 'value') else str(self.channel).lower()

        # 1. Ingest audio samples
        if audio is not None and hasattr(audio, 'samples') and audio.samples:
            raw = audio.samples.get(self.channel, audio.samples.get(chan_key, None))
        else:
            raw = None

        if raw is not None and len(raw) > 0:
            normalised = raw / 32768.0
            # Split buffer into exactly self.bars chunks to span 100% of frame width
            chunks = np.array_split(normalised, max(1, self.bars))
            samples = [float(np.sqrt(np.mean(c**2)) / 0.2) if len(c) > 0 else 0.0 for c in chunks]
        elif hasattr(self.platform, 'reduceSamples'):
            reduce_by = max(1, 1024 // max(1, self.bars))
            samples = self.platform.reduceSamples(self.channel, reduce_by)
        else:
            samples = [0.0] * self.bars

        # 2. Check colour mode (Vertical vs Horizontal)
        col_mode = getattr(self.bar_style, 'colour_mode', 'vert')

        # 3. Apply ballistics smoothing and draw
        num_bars = min(self.bars, len(samples))
        for i in range(num_bars):
            target_height = min(1.0, samples[i])
            smoothed_val = self.current[i].smoothed()

            if target_height >= smoothed_val:
                self.current[i].add(target_height)
            elif smoothed_val < (self.oscillograme.ballistics.decay_rate / 100.0):
                self.current[i].add(0.0)
            else:
                self.current[i].add(smoothed_val * (1.0 - self.oscillograme.ballistics.decay_rate))

            x = i * (self.barw + self.bar_gap)
            colour_index = x if col_mode == 'horz' else None
            self.bar.draw(x, self.current[i].smoothed(), self.barw, colour_index=colour_index)

        return True


class Oscilogramme(Frame):
    """
    Renders continuous live audio waveform with zero-crossing phase stabilization
    and smooth continuous polyline tracking.
    """
    def __init__(
        self,
        parent: Any,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[OscillogrammeStyle] = None
    ) -> None:
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=OscillogrammePresets.DEFAULT,
        )

        super().__init__(parent, config=resolved_config)
        self.channel = channel if isinstance(channel, Channel) else Channel.from_str(str(channel))
        self.oscillograme: OscillogrammeStyle = resolved_visuals
        self.configure()

    def configure(self) -> None:
        self.lines = Line(self, circle=self.oscillograme.circle, amp_scale=self.oscillograme.amp_scale)
        self.resolution = getattr(self.oscillograme, 'resolution', 512) or 512
        # Use an interpolation target matching the pixel width of the frame for gapless drawing
        self.draw_points = min(max(64, int(self.w)), 1024)

    def update_screen(self, audio=None, media=None) -> bool:
        chan_key = self.channel.value if hasattr(self.channel, 'value') else str(self.channel).lower()

        # 1. Ingest audio samples
        raw = None
        if audio is not None and hasattr(audio, 'samples') and audio.samples:
            raw = audio.samples.get(self.channel, audio.samples.get(chan_key, None))

        if raw is not None and len(raw) > 32:
            # Convert 16-bit PCM to [-1.0, 1.0]
            normalised = np.asarray(raw, dtype=np.float32) / 32768.0

            # 2. Phase-Lock Trigger: Find rising zero-crossing
            search_len = min(len(normalised) // 2, 512)
            trigger_idx = 0
            threshold = 0.01

            for i in range(search_len - 1):
                if normalised[i] <= 0.0 and normalised[i + 1] > threshold:
                    trigger_idx = i
                    break

            # 3. Slice window: take a window that displays ~1-3 full audio cycles
            # 512 to 1024 samples at 44.1kHz is ~12-23ms (covers down to 50Hz bass)
            window_len = min(len(normalised) - trigger_idx, 1024)
            sliced = normalised[trigger_idx : trigger_idx + window_len]

            # 4. Apply Gain (boost so peaks fill frame vertically without clipping)
            gain = (self.oscillograme.amp_scale if hasattr(self.oscillograme, 'amp_scale') else 1.0) * 3.5
            sliced = np.clip(sliced * gain, -1.0, 1.0)

            # 5. Continuous Resampling across exact display points (No gaps or missed pixels)
            orig_indices = np.linspace(0, 1.0, len(sliced))
            target_indices = np.linspace(0, 1.0, self.draw_points)
            resampled = np.interp(target_indices, orig_indices, sliced)

            # 6. Light 3-tap Gaussian filter to guarantee smooth continuous line without spikes
            if len(resampled) > 4:
                resampled = np.convolve(resampled, [0.15, 0.7, 0.15], mode='same')

            samples = resampled.tolist()

        elif hasattr(self.platform, 'reduceSamples'):
            reduce_by = max(1, getattr(self.platform, 'framesize', 1024) // self.resolution)
            samples = self.platform.reduceSamples(self.channel, reduce_by, rms=False)
        else:
            samples = [0.0] * self.draw_points

        # Draw the continuous waveform
        self.lines.draw_mod_line(samples, colour=self.oscillograme.colour)
        return True


class SamplesFrame(Frame):
    """
    Dual-channel flipped time-domain oscillogramme stack.
    """
    def __init__(
        self,
        parent: Any,
        config: Optional[FrameConfig] = None,
        visuals: Optional[OscillogrammeStyle] = None
    ) -> None:
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=OscillogrammePresets.DEFAULT,
        )

        super().__init__(parent, config=resolved_config)
        self.oscillograme: OscillogrammeStyle = resolved_visuals

        self.oscillograme_l = replace(
            self.oscillograme,
            bar_style=replace(self.oscillograme.bar_style, led_gap=0, colour_mode='horz')
        )
        self.oscillograme_r = replace(
            self.oscillograme,
            bar_style=replace(self.oscillograme.bar_style, led_gap=0, flip=True, colour_mode='horz')
        )
        self.configure()

    def configure(self) -> None:
        rows = self.add_rows(padpc=0.0, ratios=(1, 1), config=FrameConfig(padding=0, margin=0))
        rows += OscilogrammeBar(rows, channel=Channel.LEFT, visuals=self.oscillograme_l)
        rows += OscilogrammeBar(rows, channel=Channel.RIGHT, visuals=self.oscillograme_r)