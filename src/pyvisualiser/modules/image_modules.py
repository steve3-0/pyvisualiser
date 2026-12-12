#!/usr/bin/env python
"""
Module for Image visualiser frames, 
These are pre-built compound frames that can be used in a visualiser application to display audio spectrum data.



 Part of mVista preDAC

 v1.0 Baloothebear4 Dec 26 - Original

"""


from typing import Optional

from pyvisualiser.core.framecore  import Frame, Smoother, RowFramer, ColFramer
from pyvisualiser.core.frame_config import FrameConfig, PI, Centred

from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.background_presets import ShadowPresets, BackgroundPresets
from pyvisualiser.presets.image_presets import ImagePresets
from pyvisualiser.visualisers.vumeters import VUBar
from pyvisualiser.visualisers.text import TextFrame
from pyvisualiser.visualisers.metadata import MetaImages

from typing import Optional
from dataclasses import replace
from pyvisualiser.styles.base_defs import Channel, HorizontalAlign, VerticalAlign

class BackGlowImageFrame(Frame):

    STYLE_TYPE = ImageStyle
    DEFAULT_PRESET = ImagePresets.DEFAULT

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[ImageStyle] = None,
        key = 'album'
    ):

        self.key = key
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):

        self += MetaImages(self, key=self.key, config=FrameConfig(outline=False, margin=20,
                                                                 background=BackgroundStyle(shadow=ShadowPresets.IMAGE_GLOW)), 
                                                                 visuals=self.style)