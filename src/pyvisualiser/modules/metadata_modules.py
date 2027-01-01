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
from pyvisualiser.visualisers.text import TextFrame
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
        config: Optional[FrameConfig] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, 
                         patch_config=FrameConfig(outline=False), patch_visuals=patch_visuals )

        self.configure()

    def configure(self) -> None:
        rows = RowFramer(self, row_ratios=(1.5, 1, 1, 1), padpc=0.1, config=FrameConfig(padding=0))
        no_outline = replace(self.config, outline=False)
        rows += MetaText(rows, MetadataKey.TRACK,  patch_visuals=TextStyle(colour='foreground', justify=CENTRED))
        rows += MetaText(rows, MetadataKey.ALBUM,  patch_visuals=TextStyle(colour='light',justify=CENTRED))
        # rows += MetaText(rows, MetadataKey.ALBUM,  visuals=replace(self.style, colour='light',justify=CENTRED))
        rows += MetaText(rows, MetadataKey.ARTIST, visuals=TextStyle(colour='light',justify=CENTRED))

        # Composite frame shielding: internal progress bar does not take card outline
        progress_style = PlayProgressStyle(format="linear_ends", text_colour="light")
        rows += PlayProgressFrame(rows, visuals=progress_style, 
                                  config=None, 
                                  patch_config=FrameConfig(outline=False))


class MetaTrackFrame(Frame):

    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    """
    Structured simple Track control label
    """
    def __init__(
        self,
        parent: Any,
        visuals: Optional[TextStyle] = None, 
        config: Optional[FrameConfig] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, 
                            patch_config=FrameConfig(outline=False), patch_visuals=patch_visuals )
        self.configure()

    def configure(self) -> None:
        self += MetaText(self, key=MetadataKey.TRACK, patch_visuals=TextStyle(justify='centre'))
class MetaVolumeFrame(Frame):

    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    """
    Structured simple Volume control label
    """
    def __init__(
        self,
        parent: Any,
        visuals: Optional[TextStyle] = None, 
        config: Optional[FrameConfig] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, 
                            patch_config=FrameConfig(outline=False), patch_visuals=patch_visuals )
        self.configure()

    def configure(self) -> None:
        metacols = ColFramer(self, ratios=(1,1), padpc=0.0)
        metacols += TextFrame(metacols, text="Vol ", patch_visuals=TextStyle(colour='mid'))
        metacols += MetaText(metacols, key=MetadataKey.VOLUME, patch_visuals=TextStyle(colour='foreground'))

class MetaSourceFrame(Frame):

    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    """
    Structured multi-col container displaying Source, rTack Title, Album, Artist,
    and a PlayProgress bar in a clean vertical hierarchy.
    """
    def __init__(
        self,
        parent: Any,
        visuals: Optional[TextStyle] = None, 
        config: Optional[FrameConfig] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, 
                         patch_config=FrameConfig(outline=False), patch_visuals=patch_visuals )
        self.configure()

    def configure(self) -> None:
        metacols = ColFramer(self, ratios=(1, 10, 1), padpc=0.1)

        metacols += MetaText(metacols, key=MetadataKey.SOURCE, patch_visuals=TextStyle(colour='mid'))
        metacols += PlayProgressFrame(metacols, patch_config=FrameConfig(outline=False))
        metacols += MetaVolumeFrame(metacols)

class MetaTrackArtistFrame(Frame):

    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    """
    Structured multi-col container displaying Source, rTack Title, Album, Artist,
    and a PlayProgress bar in a clean vertical hierarchy.
    """
    def __init__(
        self,
        parent: Any,
        visuals: Optional[TextStyle] = None, 
        config: Optional[FrameConfig] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, 
                         patch_config=FrameConfig(outline=False), patch_visuals=patch_visuals )
        self.configure()

    def configure(self) -> None:
        metadata = ColFramer(self, ratios=(1.5,1), padpc=0.1)
        metadata += MetaText(metadata, key=MetadataKey.TRACK, visuals=TextStyle(justify='left', colour='foreground'))
        metadata += MetaText(metadata, key=MetadataKey.ARTIST, visuals=TextStyle(justify='left', colour='light'))