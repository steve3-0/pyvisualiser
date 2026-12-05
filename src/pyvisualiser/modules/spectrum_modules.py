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
from pyvisualiser.styles.profiles import ProfileManager
from pyvisualiser.styles.ballistics import MeterBallistics, BarBallistics
from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.spectrum_presets import SpectrumPresets
from pyvisualiser.visualisers.spectrum import SpectrumFrame, Diamondiser, Octaviser


class StereoSpectrumFrame(Frame):
    """Dual-channel vertical split spectrum analyzer."""
    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=SpectrumPresets.DEFAULT,
        )

        super().__init__(parent, config=resolved_config)
        self.spectrum_style = resolved_visuals if resolved_visuals is not None else SpectrumStyle(barw_min=15, barsize_pc=0.5)
        self.configure()

    def configure(self):
        style_r = SpectrumStyle(
            barsize_pc=self.spectrum_style.barsize_pc,
            barw_min=self.spectrum_style.barw_min,
            bar_style=BarStyle(led_gap=5, peak_h=3, radius=0)
        )
        style_l = SpectrumStyle(
            barsize_pc=self.spectrum_style.barsize_pc,
            barw_min=self.spectrum_style.barw_min,
            bar_style=BarStyle(led_gap=5, peak_h=3, radius=0)
        )
        self += SpectrumFrame(
            self,
            channel=Channel.RIGHT,
            config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'top')),
            visuals=style_r
        )
        self += SpectrumFrame(
            self,
            channel=Channel.LEFT,
            config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'bottom')),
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
    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[SpectrumStyle] = None
    ):
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=SpectrumPresets.DEFAULT,
        )
        super().__init__(parent, config=resolved_config)
        self.spectrum_style = visuals
        self.configure()

    def configure(self):
        from pyvisualiser.core.framecore import ColFramer
        cols = ColFramer(self, col_ratios=(1, 1), config=FrameConfig(scalers=(0.7, 0.7), padding=10))
        cols += SpectrumFrame(cols, channel=Channel.LEFT, visuals=self.spectrum_style)
        cols += SpectrumFrame(cols, channel=Channel.RIGHT, visuals=self.spectrum_style)



class SpectrumStereoFrame(Frame):

    def __init__(self, parent, scalers=None, align=None, config=None):
        Frame.__init__(self, parent, config=config)
        bar = BarStyle(flip=False, led_gap=2, peak_h=0, radius=2, colour_mode='vert')
        col = ColFramer(self)
        col += SpectrumFrame(col, 'left', config=FrameConfig(theme='rainbow', background=None), visuals=SpectrumStyle(barw_min=10, barsize_pc=0.4, flip=True, bar_style=bar))
        col += SpectrumFrame(col, 'right', config=FrameConfig(theme='rainbow', background=None), visuals=SpectrumStyle(barw_min=10, barsize_pc=0.4, bar_style=bar))

class SpectrumStereoLRFrame(Frame):

    def __init__(self, parent, config=None):
        Frame.__init__(self, parent, config=config)
        bar = BarStyle(flip=True, led_gap=1, peak_h=1, radius=2)
        self += SpectrumFrame(self, 'right', config=FrameConfig(theme='white',scalers=(1.0, 0.5), align=('left', 'top')), visuals=SpectrumStyle(barw_min=12, bar_style=bar))
        self += SpectrumFrame(self, 'left', config=FrameConfig(scalers=(1.0, 0.5), theme='red',align=('left', 'bottom')), visuals=SpectrumStyle(barw_min=12, bar_style=bar))

class SpectrumStereoSplitFrame(Frame):

    def __init__(self, parent, config=None):
        Frame.__init__(self, parent, config=config)
        rows = RowFramer(self)
        bar_style = BarStyle(led_gap=0, flip=False, tip=True)
        rows += SpectrumFrame(rows, 'right', config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'top')), visuals=SpectrumStyle(barw_min=5, barsize_pc=0.5, bar_style=bar_style))
        bar_style = BarStyle(led_gap=0, flip=True, tip=True)
        rows += SpectrumFrame(self, 'left', config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'bottom')), visuals=SpectrumStyle(barw_min=5, barsize_pc=0.5, bar_style=bar_style))

class SpectrumStereoOffsetFrame(Frame):

    def __init__(self, parent, config=None):
        Frame.__init__(self, parent, config=config)
        self += SpectrumFrame(self, 'right', config=FrameConfig(scalers=(1.0, 1.0), align=('left', 'top'), theme='red', background=None), visuals=SpectrumStyle(barw_min=8, barsize_pc=1.5, bar_style=BarStyle(led_gap=0, tip=True, right_offset=2)))
        self += SpectrumFrame(self, 'left', config=FrameConfig(scalers=(1.0, 1.0), align=('left', 'bottom'), theme='blue', background=None), visuals=SpectrumStyle(barw_min=8, barsize_pc=1.5, bar_style=BarStyle(led_gap=0, tip=True)))

class StereoSpectrumFrame(Frame):

    def __init__(self, parent):
        super().__init__(parent)
        self += SpectrumFrame(self, 'right', config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'top')), 
                              visuals=SpectrumStyle(barw_min=15, barsize_pc=0.5, bar_style=BarStyle(led_gap=5, peak_h=3, radius=0)))
        self += SpectrumFrame(self, 'left', config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'bottom')), 
                              visuals=SpectrumStyle(barw_min=15, barsize_pc=0.5, bar_style=BarStyle(led_gap=5, peak_h=3, radius=0, flip=True)))
' Spectrum Analyser based Screens '

class Spectrum2chFrame(Frame):

    def __init__(self, parent,config=None):
        Frame.__init__(self, parent, config=config)
        rows = ColFramer(self, config=FrameConfig(scalers=(0.7, 0.7), padding=10, outline=OutlineStyle(width= 4, colour='light')))
        rows += SpectrumFrame(rows, 'left')
        rows += SpectrumFrame(rows, 'right')