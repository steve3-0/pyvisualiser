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
    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None
    ):
        resolved_config = config if config is not None else FrameConfig()
        super().__init__(parent, config=resolved_config)
        self.vubar_style = visuals if visuals is not None else VUBarStyle()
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



class VUFlipFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""
    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None,
        flip_order: tuple[bool, bool] = (True, False)
    ):
        resolved_config = config if config is not None else FrameConfig()
        super().__init__(parent, config=resolved_config)
        self.vubar_style = visuals if visuals is not None else VUBarStyle()
        self.flip_order = flip_order
        self.configure()

    def configure(self):
        import dataclasses
        from pyvisualiser.core.framecore import ColFramer, RowFramer

        flip_l, flip_r = self.flip_order
        style_l = dataclasses.replace(self.vubar_style, bar_style=replace(self.vubar_style.bar_style, flip=flip_l))
        style_r = dataclasses.replace(self.vubar_style, bar_style=replace(self.vubar_style.bar_style,flip=flip_r))

        if self.vubar_style.bar_style.orient == 'horz':
            cols = ColFramer(self, col_ratios=(1, 1))
            cols += VUBar(cols, channel=Channel.LEFT, visuals=style_l)
            cols += VUBar(cols, channel=Channel.RIGHT, visuals=style_r)
        else:
            rows = RowFramer(self, row_ratios=(1, 1))
            rows += VUBar(rows, channel=Channel.LEFT, visuals=style_l)
            rows += VUBar(rows, channel=Channel.RIGHT, visuals=style_r)



class VUHorzFrame(Frame):
    """Horizontal stereo/mono channel meter row with a channel label prefix."""
    def __init__(
        self,
        parent,
        channel: Channel | str = Channel.LEFT,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None
    ):
        super().__init__(parent, config=config or FrameConfig())
        self.channel = Channel.from_str(str(channel))
        
        # Ensure the passed BarStyle is configured for horizontal orientation
        base_vubar_style = visuals if visuals is not None else VUBarStyle()
        self.vubar_style = replace( base_vubar_style, bar_style=replace(base_vubar_style.bar_style, orient='horz'))
        
        self.configure()

    def configure(self):
        # Use fluent add_cols helper (ColFramer with ratios 1:3 for label vs bar)
        cols = self.add_cols(ratios=(1, 3), padpc=0.0, config=FrameConfig(padding=0))

        channel_text = ' L' if self.channel == Channel.LEFT else ' R'
        
        # Add channel text label
        cols += TextFrame(
            cols,
            text=channel_text,
            config=FrameConfig(align=(HorizontalAlign.CENTRE, VerticalAlign.MIDDLE)),
            visuals=TextStyle(colour='light')
        )
        cols += VUBar(cols, channel=self.channel, visuals=self.vubar_style)

class VU2chHorzFrame(Frame):
    def __init__(self, parent, tip=False, config=None, visuals=None):
        # Pass the FrameConfig object directly to the parent Frame constructor 
        # using your existing bridge layer (config=frameconfig)
        super().__init__(parent, config=config)

        # Pass style, tip, and component-specific arguments down to the subframes
        rows = RowFramer(self)
        rows += VUHorzFrame(rows, Channel.LEFT, visuals=visuals)
        rows += VUHorzFrame(rows, Channel.RIGHT, visuals=visuals)
        # self += VUBar(self, channel='left', visuals=visuals)