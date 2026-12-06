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

from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.oscillogramme_presets import *
from pyvisualiser.presets.text_presets import *
from pyvisualiser.visualisers.metadata import MetaText
from pyvisualiser.visualisers.playprogress import PlayProgressFrame

from typing import Optional
from dataclasses import replace
from pyvisualiser.styles.base_defs import Channel, HorizontalAlign, VerticalAlign


class MetaDataFrame(Frame):

    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    """
    Structured multi-row container displaying Track Title, Album, Artist,
    and a PlayProgress bar in a clean vertical hierarchy.
    """
    def __init__(
        self,
        parent: Any,
        visuals: Optional[TextStyle] = None, 
        config: Optional[FrameConfig] = None
    ) -> None:
        resolved_config, self.visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals
        )

        super().__init__(parent=parent, config=resolved_config)
        self.configure()

    def configure(self) -> None:
        rows = RowFramer(self, row_ratios=(1.5, 1, 1, 1), padpc=0.3, config=FrameConfig(padding=0))
        visuals = replace(self.visuals, colour='foreground', justify=CENTRED)
        rows += MetaText(rows, MetadataKey.TRACK,  visuals=visuals)
        rows += MetaText(rows, MetadataKey.ALBUM,  visuals=replace(self.visuals, colour='light',justify=CENTRED))
        rows += MetaText(rows, MetadataKey.ARTIST, visuals=replace(self.visuals, colour='light',justify=CENTRED))

        # Composite frame shielding: internal progress bar does not take card outline
        rows += PlayProgressFrame(rows, config=FrameConfig(outline=False))


