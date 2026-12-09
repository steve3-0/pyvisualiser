#!/usr/bin/env python
"""
Module for VU Bar visualiser frames, including dual-channel and side-by-side spectrum analyzers.
These are pre-built compound frames that can be used in a visualiser application to display audio spectrum data.



 Part of mVista preDAC

 v1.0 Baloothebear4 Dec 26 - Original

"""


from typing import Optional

from pyvisualiser.core.framecore  import Frame, Smoother, RowFramer, ColFramer
from pyvisualiser.core.frame_config import FrameConfig, PI, Centred
# from pyvisualiser.core.components import Bar, Text, Line, Box, Image, ArcsOctaves, BarStyle, SpectrumStyle
# from pyvisualiser.core.profile import ProfileManager
# from pyvisualiser.styles.ballistics import MeterBallistics, BarBallistics
# from pyvisualiser.styles.snapshots import AudioSnapshot
from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.vud_presets import VUDigitalPresets
from pyvisualiser.visualisers.vumeters import VUBar
from pyvisualiser.visualisers.text import TextFrame


from typing import Optional
from dataclasses import replace
from pyvisualiser.styles.base_defs import Channel, HorizontalAlign, VerticalAlign


class VU2chFrame(Frame):
    """Stereo dual-channel level bar meter."""
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None
    ):

        self.vubar_style = super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        if self.vubar_style.bar_style.orient == 'horz':
            self += VUBar(
                self,
                channel=Channel.LEFT,
                config=FrameConfig(scalers=(1.0, 0.5), align=('centre', 'top')),
                visuals=self.vubar_style
            )
            self += VUBar(
                self,
                channel=Channel.RIGHT,
                config=FrameConfig(scalers=(1.0, 0.5), align=('left', 'bottom')),
                visuals=self.vubar_style
            )
        else:
            self += VUBar(
                self,
                channel=Channel.LEFT,
                config=FrameConfig(scalers=(0.5, 1.0), align=('left', 'middle')),
                visuals=self.vubar_style
            )
            self += VUBar(
                self,
                channel=Channel.RIGHT,
                config=FrameConfig(scalers=(0.5, 1.0), align=('right', 'bottom')),
                visuals=self.vubar_style
            )



class VU2chFlipFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""

    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None,
        flip = False,
        orient = 'vert'
    ):

        self.flip_l, self.flip_r = flip, not flip
        self.orient = orient
        self.vubar_style = super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):

        style_l = replace(self.vubar_style, bar_style=replace(self.vubar_style.bar_style, flip=self.flip_l,orient=self.orient))
        style_r = replace(self.vubar_style, bar_style=replace(self.vubar_style.bar_style,flip=self.flip_r, orient=self.orient))
        config = replace(self.config, outline=False)

        if self.vubar_style.bar_style.orient == 'horz' or self.orient == 'horz':
            cols = ColFramer(self, col_ratios=(1, 1))
            cols += VUBar(cols, channel=Channel.LEFT, config=config, visuals=style_l)
            cols += VUBar(cols, channel=Channel.RIGHT, config=config, visuals=style_r)
        else:
            rows = RowFramer(self, row_ratios=(1, 1))
            rows += VUBar(rows, channel=Channel.LEFT, config=config, visuals=style_l)
            rows += VUBar(rows, channel=Channel.RIGHT, config=config, visuals=style_r)

class VU2chFlipInFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""
 
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None,
    ):
        self.vubar_style = super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        self += VU2chFlipFrame(self, flip=True, orient='vert')

class VU2chHorzFlipFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""
 
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None,
    ):
        self.vubar_style = super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        self += VU2chFlipFrame(self, flip=True, orient='horz')

class VU2chHorzFlipInFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""
 
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None,
    ):
        self.vubar_style = super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        self += VU2chFlipFrame(self, flip=False, orient='horz')

class VUHorzFrame(Frame):
    """Horizontal stereo/mono channel meter row with a channel label prefix."""
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        channel: Channel = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None
    ):
        self.channel = channel
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        cols = self.add_cols(ratios=(1, 3))

        channel_text = ' L' if self.channel == Channel.LEFT else ' R'
        self.vubar_style = replace(self.style, bar_style=replace(self.style.bar_style, orient='horz'))
        
        # Add channel text label
        cols += TextFrame(
            cols,
            text=channel_text,
            config=FrameConfig(align=(HorizontalAlign.CENTRE, VerticalAlign.MIDDLE)),
            visuals=TextStyle(colour='light')
        )
        cols += VUBar(cols, channel=self.channel, visuals=self.vubar_style)

class VU2chHorzFrame(Frame):
    STYLE_TYPE = SpectrumStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None
    ):

        self.vubar_style = super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):

        # Pass style, tip, and component-specific arguments down to the subframes
        rows = RowFramer(self)
        rows += VUHorzFrame(rows, Channel.LEFT)
        rows += VUHorzFrame(rows, Channel.RIGHT)


