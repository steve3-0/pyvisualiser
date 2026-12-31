#!/usr/bin/env python
"""
Module for Oscillogramme visualiser frames, 
These are pre-built compound frames that can be used



 Part of mVista preDAC

 v1.0 Baloothebear4 Dec 26 - Original

"""


from typing import Optional

from pyvisualiser.core.framecore  import Frame, Smoother, RowFramer, ColFramer
from pyvisualiser.core.frame_config import FrameConfig, PI, Centred

from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.oscillogramme_presets import *
from pyvisualiser.visualisers.oscillogramme import *
from pyvisualiser.visualisers.text import TextFrame


from typing import Optional
from dataclasses import replace
from pyvisualiser.styles.base_defs import Channel, HorizontalAlign, VerticalAlign


class StereoOscillogrammeFrame(Frame):
    """
    Dual-channel flipped time-domain oscillogramme stack.
    """
    STYLE_TYPE = OscillogrammeStyle
    DEFAULT_PRESET = OscillogrammePresets.DEFAULT
    def __init__(
        self,
        parent: Any,
        config: Optional[FrameConfig] = None,
        visuals: Optional[OscillogrammeStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[OscillogrammeStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals )

        self.oscillograme_l = replace(
            self.style,
            bar_style=replace(self.style.bar_style, led_gap=0, colour_mode='horz')
        )
        self.oscillograme_r = replace(
            self.style,
            bar_style=replace(self.style.bar_style, led_gap=0, flip=True, colour_mode='horz')
        )
        self.configure()

    def configure(self) -> None:
        rows = self.add_rows(padpc=0.0, ratios=(1, 1), config=FrameConfig(padding=0, margin=0))
        rows += OscilogrammeBar(rows, channel=Channel.LEFT, visuals=self.oscillograme_l, patch_config=FrameConfig(outline=False))
        rows += OscilogrammeBar(rows, channel=Channel.RIGHT, visuals=self.oscillograme_r, patch_config=FrameConfig(outline=False))