#!/usr/bin/env python
"""
 Display classes:
    - base screens
    - screen frames
    - sub-frames

 Part of mVista preDAC

 v1.0 Baloothebear4 Sept 17 - Original
 v2.0 Baloothebear4  May 20 - Re-factored to use Frame class, simplifying & cleaning up
 v3.0 Baloothebear4 Dec 23 - Refactored for MacOS & DSI Display usage

"""
# from pyparsing import Optional
from typing import Optional, Union

from pyvisualiser.core.framecore  import Frame, Smoother, RowFramer, ColFramer
from pyvisualiser.core.frame_config import FrameConfig, PI, Centred
from pyvisualiser.core.components import Bar, Text, Line, Box, Image, ArcsOctaves, BarStyle, SpectrumStyle
# from pyvisualiser.styles.profiles import ProfileManager
from pyvisualiser.styles.ballistics import MeterBallistics, BarBallistics
from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.presets.spectrum_presets import SpectrumPresets

import math




"""
Spectrum Analyser Frames
"""
class Spectrum:
    """Calculates octave-band frequency distribution, temporal smoothing, and peak hold strictly from AudioSnapshot."""

    def __init__(
        self,
        width: int,
        barsize_pc: float = 0.5,
        barw_min: int = 1,
        barw_max: int = 20,
        bandwidth: Optional[float] = None,
        ballistics: Optional[BarBallistics] = None,
    ):
        self.barsize_pc = barsize_pc
        self.barw_min = max(1, int(barw_min))
        self.barw_max = max(self.barw_min, int(barw_max))

        self.ballistics = ballistics if ballistics is not None else BarBallistics()

        # 1. Generate octave bands
        flast = bandwidth if bandwidth is not None else 13500.0
        self.bar_freqs = self._create_octave_bands(spacing=3.0, fcentre=31.25, flast=flast)
        self.bars = len(self.bar_freqs)

        # 2. STRICT GEOMETRIC PROTECTION & CLAMPING
        available_w = max(1, int(width))
        
        # Guard: If barw_min * bars already exceeds available width, force barw down immediately
        if (self.barw_min * self.bars) > available_w:
            # Force fit all bars into available width with minimal gap
            self.barw = max(1, available_w // self.bars)
            self.bar_gap = 0
        else:
            # Try to fit using barw_max down to barw_min
            barw = self.barw_min
            for barw in range(self.barw_max, self.barw_min - 1, -1):
                self.bar_gap = int(barw * self.barsize_pc)
                item_total = self.bar_gap + barw
                total_req_w = self.bars * item_total
                if total_req_w <= available_w:
                    break
            
            self.barw = barw
            
            # Final Safety Clamp: Calculate exact gap to fill or shrink to bounds
            spectrum_width = self.bars * (self.barw + self.bar_gap)
            if spectrum_width > available_w:
                # Overflow protection: Shrink gap to 0 and reduce barw to fit exactly
                self.bar_gap = 0
                self.barw = max(1, available_w // self.bars)
            elif spectrum_width < available_w:
                # Fill remaining gap space cleanly
                gaptofill = available_w - spectrum_width
                self.bar_gap += gaptofill // self.bars

        # 3. Initialize dynamics arrays
        self.peaks = [0.0] * self.bars
        self.peak_hold_counters = [0] * self.bars
        self.current = [Smoother(1.0, 5) for _ in range(self.bars)]

        # 4. Octave tracking
        self.octaves = [0]
        for freq_bin in range(1, len(self.bar_freqs)):
            if self.bar_freqs[freq_bin] >= 2 * self.bar_freqs[self.octaves[-1]]:
                if freq_bin - self.octaves[-1] < 12:
                    continue
                else:
                    self.octaves.append(freq_bin)


    @staticmethod
    def _create_octave_bands(spacing: float = 3.0, fcentre: float = 31.25, flast: float = 13500.0) -> list[float]:
        """Pure mathematical generator for octave band upper frequency bounds."""
        interval_upper_f = []
        startbin = 1
        ffactor = math.pow(2.0, 1.0 / float(2.0 * spacing))
        interval_upper = fcentre * ffactor

        # Standard bin bandwidth assumption for fallback geometry calculation (~43.066 Hz)
        bin_bandwidth = 43.066

        while interval_upper < flast:
            bincount = startbin
            fcentre = fcentre * math.pow(2.0, float(1.0 / spacing))
            interval_upper = fcentre * ffactor

            if bincount * bin_bandwidth > interval_upper:
                continue
            else:
                while (bincount + 1) * bin_bandwidth <= interval_upper:
                    bincount += 1
                interval_upper_f.append(interval_upper)

            startbin = bincount + 1

        if not interval_upper_f:
            # Safe fallback if bounds are too tight
            interval_upper_f = [100.0 * (i + 1) for i in range(24)]

        return interval_upper_f

    def read(self, channel: Union[Channel, str] = Channel.MONO, audio_snapshot: Optional[AudioSnapshot] = None) -> float:
        """
        Updates frequency bins and peaks with temporal ballistics strictly from AudioSnapshot.
        """
        chan_key = channel.value if hasattr(channel, 'value') else str(channel).lower()

        if audio_snapshot is not None and hasattr(audio_snapshot, 'pack_fft') and audio_snapshot.bins:
            # Consume snapshot telemetry cleanly (No hardware snooping)
            fft = audio_snapshot.pack_fft(self.bar_freqs, chan_key)
            # print(f"DEBUG FFT MAX: {max(fft) if fft else 'EMPTY'}")  # <-- Add this
        else:
            fft = [0.0] * self.bars

        smoothed_peak = 0.0

        for i, target_height in enumerate(fft):
            smoothed_val = self.current[i].smoothed()

            # 1. Rising or sustained signal tracking
            if target_height >= smoothed_val:
                self.current[i].add(target_height)
            else:
                # 2. Exponential decay
                decay_step = smoothed_val * (1.0 - self.ballistics.decay_rate)
                if decay_step < (self.ballistics.decay_rate / 100.0):
                    self.current[i].add(0.0)
                else:
                    self.current[i].add(decay_step)

            height = self.current[i].smoothed()
            if height > smoothed_peak:
                smoothed_peak = height

            # 3. Peak hold & release dynamics
            if height >= self.peaks[i]:
                self.peaks[i] = height
                self.peak_hold_counters[i] = 15
            else:
                if self.peak_hold_counters[i] > 0:
                    self.peak_hold_counters[i] -= 1
                else:
                    self.peaks[i] *= (1.0 - self.ballistics.peak_decay_rate)

            if height < (self.ballistics.decay_rate / 3.0):
                self.peaks[i] = 0.0

        return smoothed_peak

class SpectrumFrame(Frame, Spectrum):

    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None,
    ) -> None:
        resolved_config, self.spectrum_style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals
        )

        super().__init__(parent=parent, config=resolved_config)
        self.channel = channel
        self.configure()

    def configure(self):
        spectrum_w, spectrum_h = self.abs_wh
        Spectrum.__init__(
            self,
            spectrum_w,
            barsize_pc=self.spectrum_style.barsize_pc,
            barw_min=self.spectrum_style.barw_min,
            barw_max=self.spectrum_style.barw_max,
            ballistics=self.spectrum_style.ballistics
        )
        self.bar = Bar(self, box_size=(self.width, spectrum_h), bar_style=self.spectrum_style.bar_style)

    def update_screen(self, audio=None, media=None):
        self.read(self.channel, audio_snapshot=audio)

        is_flipped = getattr(self.spectrum_style, 'flip', False)
        col_mode = getattr(self.spectrum_style, 'colour_mode', 'vert')
        right_offset = getattr(self.spectrum_style.bar_style, 'right_offset', 0)
        total_w = max(1, self.width)
        num_cols = self.bar.colours.num_colours

        if is_flipped:
            n = len(self.current)
            for i, item in enumerate(reversed(self.current)):
                x = i * (self.barw + self.bar_gap)
                orig_idx = n - 1 - i
                
                if col_mode == 'horz':
                    # Invert the color coordinate ratio so colors mirror horizontally when flipped
                    flipped_ratio = (total_w - x) / total_w
                    colour_index = int(flipped_ratio * num_cols)
                else:
                    colour_index = None

                peak_val = self.peaks[orig_idx]
                self.bar.draw(x + right_offset, item.smoothed(), self.barw, peak_val, colour_index=colour_index)
        else:
            for i in range(len(self.current)):
                x = i * (self.barw + self.bar_gap)
                
                if col_mode == 'horz':
                    colour_index = int((x / total_w) * num_cols)
                else:
                    colour_index = None

                self.bar.draw(x + right_offset, self.current[i].smoothed(), self.barw, self.peaks[i], colour_index=colour_index)
        
        return True
    
    @property
    def width(self):
        return self.bars * (self.bar_gap+self.barw)



""" A visualiser based on a circle display of spectrum lines """
class Diamondiser(Frame, Spectrum):
    """Circular radial spectrum analyzer."""

    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):

        resolved_config, self.spectrum_style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
        )

        super().__init__(parent=parent, config=resolved_config)
        self.channel = channel

        self.configure()

    def configure(self):
        Spectrum.__init__(
            self,
            self.w,
            barsize_pc=self.spectrum_style.barsize_pc,
            bandwidth=8000,
            ballistics=self.spectrum_style.ballistics,
            # platform=self.platform
        )
        self.max_radius = self.h / 2
        self.ray_angle = 1.0 / max(1, self.bars)
        self.centre_pc = 0.8
        from pyvisualiser.core.components import Line
        import numpy as np

        self.rays = [
            Line(
                self,
                endstops=(np.pi / 2, 5 * np.pi / 2),
                width=int(self.spectrum_style.barsize_pc * 2),
                tick_pc=self.centre_pc,
                centre_offset=0,
                radius=self.max_radius,
                colour='mid'
            )
            for _ in range(self.bars)
        ]

    def update_screen(self, audio=None, media=None):
        self.read(self.channel, audio_snapshot=audio)
        radius = self.centre_pc
        for ray_index, ray in enumerate(self.rays):
            col = self.max_radius * (ray_index / max(1, self.bars))
            amp = radius * self.current[ray_index].smoothed() if self.current[ray_index].smoothed() > 0 else 0
            ray.drawFrameCentredVector(ray_index * self.ray_angle, amplitude=amp, gain=1 - radius, colour=col)
        return True


class Octaviser(Frame, Spectrum):
    """Concentric radial octave arcs."""
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT
    def __init__(
        self,
        parent,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):

        resolved_config, self.spectrum_style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
        )
        self.channel = Channel.from_str(str(channel))

        self.ballistics = self.spectrum_style.ballistics
        super().__init__(parent, config=resolved_config)

        self.configure()

    def configure(self):
        Spectrum.__init__(
            self,
            self.w,
            barsize_pc=5,
            ballistics=self.ballistics,
            # platform=self.platform
        )
        self.num_octaves = len(self.octaves)
        self.arcs = ArcsOctaves(self, config=self.config, NumOcts=self.num_octaves)


    def update_screen(self, audio=None, media=None):
        self.read(self.channel, audio_snapshot=audio)
        # Delegate draw to arcs
        return True





        
