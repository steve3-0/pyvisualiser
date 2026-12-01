#!/usr/bin/env python
"""
 Visualiser classes for MetaData
    - album/track/artist 
    - source
    - volume
    - data rate

 Part of pyvisualiser

 v1.0 Baloothebear4 Apr 2026
   - refactored from frames.py
   -added source & volume classes
   
"""

from collections.abc import Callable
from typing import Optional, Union, Tuple, Dict, Any
from dataclasses import replace

from    pyvisualiser.core.framecore  import Frame, RowFramer, ColFramer, get_asset_path, Smoother
from    pyvisualiser.core.components import Line, Box, Image, Text
from    pyvisualiser.visualisers.text import TextFrame
from    pyvisualiser.visualisers.playprogress import PlayProgressFrame
from    pyvisualiser.core.frame_config import FrameConfig, Centred, FullScale, PI   
from    pyvisualiser.styles.styles import TextStyle, PlayProgressStyle, ImageStyle, BarStyle, ShaderStyle
from    pyvisualiser.styles.profiles import ProfileManager
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.state import MediaSnapshot
from pyvisualiser.presets.image_presets import *
from pyvisualiser.presets.text_presets import *

""" Text based frames for displaying metadata such as track title, album, artist, and play progress."""
# class TextFrame(Frame):
#     def __init__(
#         self,
#         parent,
#         text: str = "Default Text",
#         config: Optional[FrameConfig] = None,
#         visuals: Optional[TextStyle] = None,
#         update_fn: Optional[Callable[..., str]] = None
#     ):
#         self.text = text
#         self.update_fn = update_fn
#         self.style = visuals if visuals is not None else TextStyle()

#         resolved_config = config if config is not None else FrameConfig()
#         super().__init__(parent, config=resolved_config)
#         self.configure()

#     def configure(self):
#         self.textcomp = Text(
#             self,
#             text=self.text,
#             fontmax=self.style.font_size or self.h,
#             reset=True,
#             colour=self.style.colour,
#             wrap=self.style.wrap,
#             justify=self.style.justify,
#             z_order=self.z_order
#         )

#     def update_screen(self, text=None, colour=None, fontmax=None, audio=None, media=None):
#         if text is None and self.update_fn is not None:
#             try:
#                 text = self.update_fn(media)
#             except TypeError:
#                 text = self.update_fn()
#         elif text is None:
#             text = self.text

#         self.textcomp.draw(text=text, colour=colour or self.style.colour, fontmax=fontmax)
#         return True


class MetaText(TextFrame):
    def __init__(
        self,
        parent,
        key: MetadataKey | str = MetadataKey.TRACK,
        config: Optional[FrameConfig] = None,
        visuals: Optional[TextStyle] = None
    ):
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=TextPresets.DEFAULT,
        )
        # self.justify = Centred if resolved_visuals is None else resolved_visuals.justify
        # # self.justify = Centred if self.justify is None else self.justify
        # super().__init__(parent, config=config)
        self.metadata_key = str(key).lower()
        # align = config.align if config is not None else Centred
        # colour= visuals.colour if visuals is not None else 'mid'
        # style = visuals if visuals is not None else TextStyle()
        # style = TextStyle(justify=align, colour=colour)

        def _resolver(media=None):
            if media is not None:
                return str(getattr(media, self.metadata_key, ""))
            return str(getattr(parent.platform, self.metadata_key, ""))

        super().__init__(
            parent,
            text="",
            config=resolved_config,
            visuals=resolved_visuals,
            update_fn=_resolver
        )

class MetaDataFrame(Frame):
    """
    Structured multi-row container displaying Track Title, Album, Artist,
    and a PlayProgress bar in a clean vertical hierarchy.
    """
    def __init__(
        self,
        parent,
        visuals: Optional[TextStyle] = None, 
        config: Optional[FrameConfig] = None
    ):
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=TextPresets.DEFAULT,
        )
        self.visuals = resolved_visuals if resolved_visuals is not None else TextStyle()
        super().__init__(parent, config=resolved_config)
        self.configure()

    def configure(self):
        # Build 4-row stack: Track, Album, Artist, Progress Bar
        rows = RowFramer(self, row_ratios=(1.5, 1, 1, 1), padpc=0.3, config=FrameConfig(padding=0.0))
        visuals = replace(self.visuals, colour='foreground', justify=Centred)
        rows += MetaText(rows, MetadataKey.TRACK,  visuals=visuals)
        rows += MetaText(rows, MetadataKey.ALBUM,  visuals=replace(self.visuals, colour='light'))
        rows += MetaText(rows, MetadataKey.ARTIST, visuals=replace(self.visuals, colour='light'))

        rows += PlayProgressFrame(rows)


""" Play progress indicators frame for displaying elapsed and remaining time with a visual progress bar."""
'''
Image based meta data frames
'''

class ArtFrame(Frame):
    """
    Base container for rendering album art or artist photography
    with optional floor reflections and rounded corners.
    """
    def __init__(
        self,
        parent,
        update_fn: Optional[Callable[..., str]] = None,
        config: Optional[FrameConfig] = None,
        visuals: Optional[ImageStyle] = None
    ):
        self.update_fn = update_fn
        self.image_style = visuals if visuals is not None else ImageStyle()

        super().__init__(parent, config=config)
        self.configure()

    def configure(self):
        self.image_container = Image(
            self,
            opacity=self.image_style.opacity,
            reflection=self.image_style.reflection,
            default_image=self.image_style.default_texture
        )

    def update_screen(self, audio=None, media=None):
        art_ref = None
        if self.update_fn is not None:
            try:
                art_ref = self.update_fn(media)
            except TypeError:
                art_ref = self.update_fn()
        
        self.image_container.draw(art_ref)
        return True

class MetaImages(ArtFrame):
    def __init__(
        self,
        parent,
        key: MetadataKey | str = MetadataKey.ALBUM,
        config: Optional[FrameConfig] = None,
        visuals: Optional[ImageStyle] = None
    ):
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            default_preset=ImagePresets.ALBUM_GLOW_BEZEL,
        )

        super().__init__(parent=parent, config=resolved_config)

        art_key = str(key).lower()
        attr_name = f"{'album' if 'album' in art_key else 'artist'}_art"
        is_square = 'album' in art_key

        self.image_style = resolved_visuals if resolved_visuals is not None else ImageStyle()
        resolved_config = resolved_config.change(square=is_square)

        ArtFrame.__init__(
            self,
            parent,
            update_fn=lambda *args: getattr(parent.platform, attr_name, None),
            visuals = self.image_style,
            config=resolved_config
        )


'''
Control, Source & Quality metadata
- Volume
- Source
- Quality
'''

# Not implemented yet - will be a set of icons for source, volume, and quality
 
