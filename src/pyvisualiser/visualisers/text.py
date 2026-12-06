#!/usr/bin/env python
"""
 Visualiser classes for Text

 Part of pyvisualiser

 v1.0 Baloothebear4 Nov 2026

   
"""

from collections.abc import Callable
from typing import Optional, Union, Tuple, Dict, Any

from pyvisualiser.core.framecore  import Frame, RowFramer, ColFramer, get_asset_path, Smoother
from pyvisualiser.core.components import Line, Box, Image, Text
from pyvisualiser.core.frame_config import FrameConfig, Centred, FullScale, PI   
from pyvisualiser.styles.styles import TextStyle, PlayProgressStyle, ImageStyle, BarStyle, ShaderStyle
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.snapshots import MediaSnapshot
from pyvisualiser.presets.text_presets import TextPresets


# @dataclass(frozen=True)
# class TextStyle:
#     """Complete typographic visual specification."""
#     typeface: str = 'Inter/Inter-VariableFont_opsz,wght.ttf'
#     font_size: Optional[int] = None
#     colour: str = 'foreground'
#     justify: Tuple[str, str] = ('centre', 'middle')
#     wrap: bool = False
#     max_lines: int = 1
#     glow_intensity: float = 0.0
#     min_size: int = 18

""" Text based frames for displaying metadata such as track title, album, artist, and play progress."""
class TextFrame(Frame):

    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    def __init__(
        self,
        parent,
        text: str = "Default Text",
        config: Optional[FrameConfig] = None,
        visuals: Optional[TextStyle] = None,
        update_fn: Optional[Callable[..., str]] = None
    ):
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
        )

        self.style: TextStyle = resolved_visuals        
        self.text = text
        self.update_fn = update_fn

        super().__init__(parent=parent, config=resolved_config)
        self.configure()

    def configure(self):
        self.textcomp = Text(
            self,
            text = self.text,
            style= self.style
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