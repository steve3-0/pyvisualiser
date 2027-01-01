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
    """Calculates octave-band frequency distribution, temporal smoothing, and peak hold."""

    def __init__(
        self,
        width,
        barsize_pc=0.5,
        barw_min=1,
        barw_max=20,
        bandwidth=None,
        ballistics: Optional[BarBallistics] = None,
        platform=None
    ):
        self.barsize_pc = barsize_pc
        self.barw_min = barw_min
        self.barw_max = barw_max
        if platform is not None:
            self.platform = platform

        # 1. Resolve ballistics
        if ballistics is not None:
            self.ballistics = ballistics
        else:
            self.ballistics = BarBallistics()

        # 2. Original Algorithm: Calculate how many bars can be drawn in width available
        barw = self.barw_min
        for self.spacing in (48, 24, 12, 6, 3, 2, 1):
            if hasattr(self, 'platform') and self.platform is not None and hasattr(self.platform, 'createBands'):
                self.bar_freqs = self.platform.createBands(self.spacing, flast=bandwidth)
            else:
                self.bar_freqs = [100.0 * (i + 1) for i in range(24)]

            self.bars = len(self.bar_freqs)
            for barw in range(self.barw_max, self.barw_min, -1):
                self.bar_gap = int(barw * self.barsize_pc)
                self.max_bars = int(width / (self.bar_gap + barw))
                if self.bars <= self.max_bars:
                    break
            if self.bars <= self.max_bars:
                break

        self.barw = barw
        spectrum_width = self.bars * (self.bar_gap + self.barw)
        if spectrum_width < width and self.bars > 0:
            gaptofill = width - spectrum_width
            self.bar_gap = self.bar_gap + int(gaptofill / self.bars)

        # 3. Always initialize dynamics arrays
        self.peaks = [0.0] * self.bars
        self.peak_hold_counters = [0] * self.bars
        self.current = [Smoother(1.0, 5) for _ in range(self.bars)]

        # 4. Count octaves
        self.octaves = [0]
        for freq_bin in range(1, len(self.bar_freqs)):
            if self.bar_freqs[freq_bin] >= 2 * self.bar_freqs[self.octaves[-1]]:
                if freq_bin - self.octaves[-1] < 12:
                    continue
                else:
                    self.octaves.append(freq_bin)

    def read(self, channel: Union[Channel, str] = 'left', audio_snapshot: Optional[AudioSnapshot] = None):
        """
        Updates frequency bins and peaks with temporal ballistics.
        """
        chan_key = channel.value if hasattr(channel, 'value') else str(channel).lower()

        # Original DSP delegation to AudioProcessor
        if hasattr(self, 'platform') and self.platform is not None and hasattr(self.platform, 'packFFT'):
            fft = self.platform.packFFT(self.bar_freqs, chan_key)
        elif audio_snapshot is not None and hasattr(audio_snapshot, 'pack_fft'):
            raw_bins = getattr(audio_snapshot, 'bins', None)
            if isinstance(raw_bins, dict):
                has_bins = bool(raw_bins)
            else:
                has_bins = raw_bins is not None and len(raw_bins) > 0
            if has_bins:
                fft = audio_snapshot.pack_fft(self.bar_freqs, chan_key)
            else:
                fft = [0.0] * self.bars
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
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[SpectrumStyle] = None,
    ):

        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)
        self.channel = channel
        self.configure()

    def configure(self):
        spectrum_w, spectrum_h = self.abs_wh
        Spectrum.__init__(
            self,
            spectrum_w,
            barsize_pc=self.style.barsize_pc,
            barw_min=self.style.barw_min,
            barw_max=self.style.barw_max,
            ballistics=self.style.ballistics
        )
        self.bar = Bar(self, box_size=(self.width, spectrum_h), bar_style=self.style.bar_style)

    def update_screen(self, audio=None, media=None):
        self.read(self.channel, audio_snapshot=audio)

        is_flipped = getattr(self.style, 'flip', False)
        col_mode = getattr(self.style, 'colour_mode', 'vert')
        right_offset = getattr(self.style.bar_style, 'right_offset', 0)
        total_w = max(1, self.width)
        num_cols = self.bar.colours.num_colours
        n = len(self.current)
        if n == 0:
            return True

        # Calculate exact geometry span of all bars combined
        step = self.barw + self.bar_gap
        total_bars_w = (n - 1) * step + self.barw
        remaining_w = max(0, total_w - total_bars_w)

        # Inspect alignment
        align_horz = None
        if hasattr(self.config, 'align') and self.config.align:
            align_horz = self.config.align[0] if isinstance(self.config.align, (tuple, list)) else self.config.align

        if is_flipped or align_horz == 'right':
            start_x = remaining_w
        elif align_horz == 'left':
            start_x = 0
        elif align_horz in ('centre', 'center', 'middle'):
            start_x = remaining_w // 2
        else:
            # Default fallback: left-align for unflipped, right-align for flipped
            start_x = remaining_w if is_flipped else 0

        if is_flipped:
            for i, item in enumerate(reversed(self.current)):
                x = start_x + i * step
                orig_idx = n - 1 - i
                
                if col_mode == 'horz':
                    ratio = orig_idx / max(1, n - 1)
                    colour_index = int(ratio * (num_cols - 1))
                else:
                    colour_index = None

                peak_val = self.peaks[orig_idx]
                self.bar.draw(x + right_offset, item.smoothed(), self.barw, peak_val, colour_index=colour_index)
        else:
            for i in range(n):
                x = start_x + i * step
                orig_idx = i

                if col_mode == 'horz':
                    ratio = orig_idx / max(1, n - 1)
                    colour_index = int(ratio * (num_cols - 1))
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
        visuals: Optional[SpectrumStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[SpectrumStyle] = None,
    ):

        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)
        self.channel = channel

        self.configure()

    def configure(self):
        Spectrum.__init__(
            self,
            self.w,
            barsize_pc=self.style.barsize_pc,
            bandwidth=8000,
            ballistics=self.style.ballistics,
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
                width=int(self.style.barsize_pc * 2),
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
        visuals: Optional[SpectrumStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[SpectrumStyle] = None,
    ):

        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)
        self.channel = Channel.from_str(str(channel))

        self.configure()

    def configure(self):
        Spectrum.__init__(
            self,
            self.w,
            barsize_pc=5,
            ballistics=self.style.ballistics,
        )
        self.num_octaves = len(self.octaves)
        self.arcs = ArcsOctaves(self, NumOcts=self.num_octaves)
    # def __init__(self, parent, wh=None, colour=None,  NumOcts=5):

    def update_screen(self, audio=None, media=None):
        self.read(self.channel, audio_snapshot=audio)
        # Delegate draw to arcs
        return True





        
