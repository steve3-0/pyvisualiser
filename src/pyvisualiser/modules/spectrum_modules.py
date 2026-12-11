#!/usr/bin/env python
"""
Module for spectrum visualiser frames, including dual-channel and side-by-side spectrum analyzers.
These are pre-built compound frames that can be used in a visualiser application to display audio spectrum data.

 Part of mVista preDAC

 v1.0 Baloothebear4 Dec 26 - Original

"""


from typing import Optional

from pyvisualiser.core.framecore  import Frame, Smoother, RowFramer, ColFramer
from pyvisualiser.core.frame_config import FrameConfig, PI, Centred
from pyvisualiser.core.components import Bar, Text, Line, Box, Image, ArcsOctaves, BarStyle, SpectrumStyle
from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.styles.ballistics import MeterBallistics, BarBallistics
from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.spectrum_presets import SpectrumPresets
from pyvisualiser.presets.bar_presets import BarPresets, ReflectionPresets, BarEffectsPresets
from pyvisualiser.visualisers.spectrum import SpectrumFrame, Diamondiser, Octaviser

from dataclasses import replace

class StereoSpectrumFrame(Frame):
    """Dual-channel vertical split spectrum analyzer."""
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        # if self.style is None: raise ValueError("no visuals")
        style_r = SpectrumStyle(
            barsize_pc=self.style.barsize_pc,
            barw_min=self.style.barw_min,
            bar_style=BarStyle(led_gap=5, peak_h=3, radius=0)
        )
        style_l = SpectrumStyle(
            barsize_pc=self.style.barsize_pc,
            barw_min=self.style.barw_min,
            bar_style=BarStyle(led_gap=5, peak_h=3, radius=0, flip=True)
        )
        self += SpectrumFrame(
            self,
            channel=Channel.RIGHT,
            config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'top'), outline=False),
            visuals=style_r
        )
        self += SpectrumFrame(
            self,
            channel=Channel.LEFT,
            config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'bottom'), outline=False),
            visuals=style_l
        )

    def update_screen(self, audio=None, media=None):
        self.draw_outline()
        self.draw_background()
        draw_list = sorted(self.frames, key=lambda x: getattr(x, 'z_order', 0))
        for f in draw_list:
            f.draw_outline()
            f.draw_background()
            f.update_screen(audio=audio, media=media)
        return True


class Spectrum2chFrame(Frame):
    """Dual-channel side-by-side vertical split spectrum."""
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        from pyvisualiser.core.framecore import ColFramer
        cols = ColFramer(self, col_ratios=(1, 1), config=FrameConfig(padding=10))
        cols += SpectrumFrame(cols, channel=Channel.LEFT)
        cols += SpectrumFrame(cols, channel=Channel.RIGHT)



class SpectrumStereoFrame(Frame):
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        bar = BarStyle(flip=False, led_gap=2, peak_h=2, led_h=2,radius=2, colour_mode='vert')
        col = ColFramer(self)
        col += SpectrumFrame(col, 'left', config=FrameConfig(outline=False), visuals=SpectrumStyle(colour_mode='horz',barw_min=1, barsize_pc=0.4, flip=True, bar_style=bar))
        col += SpectrumFrame(col, 'right', config=FrameConfig(outline=False), visuals=SpectrumStyle(colour_mode='horz',barw_min=1, barsize_pc=0.4, bar_style=bar))

class SpectrumStereoLRFrame(Frame):
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        bar = BarStyle(flip=False, led_gap=1, peak_h=1, radius=2)
        spect=SpectrumStyle(barsize_pc=0.1,barw_min=5, bar_style=bar)
        row = self.add_rows()
        row += SpectrumFrame(row, 'right', config=FrameConfig(), visuals=spect)
        row += SpectrumFrame(row, 'left', config=FrameConfig(), visuals=spect)

class SpectrumStereoSplitFrame(Frame):
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        rows = RowFramer(self)
        r_bar_style = BarStyle(led_gap=0, flip=False, tip=True)
        rows += SpectrumFrame(rows, 'right', config=FrameConfig(outline=False), visuals=SpectrumStyle(barw_min=5, barsize_pc=0.5, bar_style=r_bar_style))
        l_bar_style = BarStyle(led_gap=0, flip=True, tip=True)
        rows += SpectrumFrame(self, 'left', config=FrameConfig(outline=False), visuals=SpectrumStyle(barw_min=5, barsize_pc=0.5, bar_style=l_bar_style))

class SpectrumStereoOffsetFrame(Frame):
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        self += SpectrumFrame(self, 'right', config=FrameConfig(outline=False))


        profile_style = ProfileManager.get_active().get_default_visuals(SpectrumFrame)
        # print("REFRACTION CHECK:", profile_style.bar_style.effects.reflection)
        visuals=replace(profile_style, bar_style=replace(profile_style.bar_style, right_offset=20))


        self += SpectrumFrame(self, 'right', config=FrameConfig(outline=False,theme='meter1'),  visuals=visuals)
        self += SpectrumFrame(self, 'left', config=FrameConfig(outline=False,theme='ocean'))

class MonoSpectrumLEDFrame(Frame):
    """ Volume/Source on left - Stereo Spectrum overlaid """
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))

        self += SpectrumFrame(self, 'mono', patch_config=FrameConfig(outline=False, margin=40),
                              visuals=SpectrumStyle(barw_min=6, barsize_pc=0.2, 
                                                    bar_style=BarStyle(peak_h=2, led_gap=3, led_h=4, 
                                                                       effects=BarEffectsPresets.LOW_REFLECT),
                             ballistics=BarBallistics(attack_rate=0.9, decay_rate=0.05, peak_decay_rate=0.005, smoothing_factor=0.5)))

class MonoSpectrumFrame(Frame):
    """ Volume/Source on left - Stereo Spectrum overlaid """
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = SpectrumPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))

        self += SpectrumFrame(self, channel='mono', visuals=SpectrumStyle(barsize_pc=1, bar_style=BarStyle(led_gap=0)))