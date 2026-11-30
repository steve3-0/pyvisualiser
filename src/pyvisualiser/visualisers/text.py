#!/usr/bin/env python
"""
 Visualiser classes for Text

 Part of pyvisualiser

 v1.0 Baloothebear4 Nov 2026

   
"""

from collections.abc import Callable
from typing import Optional, Union, Tuple, Dict, Any

from    pyvisualiser.core.framecore  import Frame, RowFramer, ColFramer, get_asset_path, Smoother
from    pyvisualiser.core.components import Line, Box, Image, Text
from    pyvisualiser.core.frame_config import FrameConfig, Centred, FullScale, PI   
from    pyvisualiser.styles.styles import TextStyle, PlayProgressStyle, ImageStyle, BarStyle, ShaderStyle
from    pyvisualiser.styles.profiles import ProfileManager
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.state import MediaSnapshot


""" Text based frames for displaying metadata such as track title, album, artist, and play progress."""
class TextFrame(Frame):
    def __init__(
        self,
        parent,
        text: str = "Default Text",
        config: Optional[FrameConfig] = None,
        visuals: Optional[TextStyle] = None,
        update_fn: Optional[Callable[..., str]] = None
    ):
        self.text = text
        self.update_fn = update_fn
        self.style = visuals if visuals is not None else TextStyle()

        resolved_config = config if config is not None else FrameConfig()
        super().__init__(parent, config=resolved_config)
        self.configure()

    def configure(self):
        self.textcomp = Text(
            self,
            text=self.text,
            fontmax=self.style.font_size or self.h,
            reset=True,
            colour=self.style.colour,
            wrap=self.style.wrap,
            justify=self.style.justify,
            z_order=self.z_order
        )

    def update_screen(self, text=None, colour=None, fontmax=None, audio=None, media=None):
        if text is None and self.update_fn is not None:
            try:
                text = self.update_fn(audio=audio,media=media)
            except TypeError:
                text = self.update_fn()
        elif text is None:
            text = self.text

        self.textcomp.draw(text=text, colour=colour or self.style.colour, fontmax=fontmax)
        return True