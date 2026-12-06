#!/usr/bin/env python
"""
Visualiser classes for MetaData
 - album/track/artist text
 - album art and artist photography
 - play progress bar

Part of pyvisualiser.
"""

from collections.abc import Callable
from typing import Optional, Union, Any
from dataclasses import replace

from pyvisualiser.core.framecore import Frame, RowFramer, ColFramer
from pyvisualiser.core.components import Image, Text
from pyvisualiser.visualisers.text import TextFrame
from pyvisualiser.visualisers.playprogress import PlayProgressFrame
from pyvisualiser.core.frame_config import FrameConfig, CENTRED, SQUARE
from pyvisualiser.styles.styles import TextStyle, ImageStyle
from pyvisualiser.styles.base_defs import MetadataKey
from pyvisualiser.presets.image_presets import ImagePresets
from pyvisualiser.presets.text_presets import TextPresets


# -----------------------------------------------------------------------------
# Text-Based Metadata Elements
# -----------------------------------------------------------------------------

class MetaText(TextFrame):
    STYLE_TYPE = TextStyle
    DEFAULT_PRESET = TextPresets.DEFAULT

    """Single-line metadata text readout (Track, Album, Artist)."""
    def __init__(
        self,
        parent: Any,
        key: MetadataKey | str = MetadataKey.TRACK,
        config: Optional[FrameConfig] = None,
        visuals: Optional[TextStyle] = None
    ) -> None:
        resolved_config, resolved_visuals = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals
        )

        self.metadata_key = key if isinstance(key, MetadataKey) else MetadataKey(str(key).lower())
        key_name = self.metadata_key.value if hasattr(self.metadata_key, 'value') else str(self.metadata_key).lower().replace("metadatakey.", "")

        def _resolver(media=None, audio=None) -> str:
            if media is not None and hasattr(media, key_name):
                val = getattr(media, key_name, None)
                if val is not None:
                    return str(val)
            return str(getattr(parent.platform, key_name, ""))

        super().__init__(
            parent=parent,
            text="",
            config=resolved_config,
            visuals=resolved_visuals,
            update_fn=_resolver
        )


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


# -----------------------------------------------------------------------------
# Image-Based Metadata Elements
# -----------------------------------------------------------------------------
# In src/pyvisualiser/visualisers/metadata.py

class ArtFrame(Frame):

    STYLE_TYPE = ImageStyle
    DEFAULT_PRESET = ImagePresets.DEFAULT

    """
    Container for rendering album art or artist photography
    with optional floor reflections, blur, and margin insets.
    """
    def __init__(
        self,
        parent,
        update_fn: Optional[Callable[..., Any]] = None,
        config: Optional[FrameConfig] = None,
        visuals: Optional[ImageStyle] = None
    ):
        resolved_config, self.image_style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
        )
        self.update_fn = update_fn

        # If ImageStyle defines a margin and config didn't set padding/margin, adopt it:
        # style_margin = getattr(self.image_style, 'margin', 0) or 0
        # if style_margin > 0 and resolved_config.padding is None and resolved_config.margin is None:
        #     resolved_config = replace(resolved_config, margin=style_margin)

        super().__init__(parent, config=resolved_config)
        self.configure()

    def configure(self):
        blur_val = getattr(self.image_style, 'blur', 0.0) or 0.0
        self.image_container = Image(
            self,
            opacity=self.image_style.opacity,
            reflection=self.image_style.reflection,
            default_image=self.image_style.default_texture,
            blur=blur_val,                        # <--- Forward blur to Image component
        )

    def update_screen(self, audio=None, media=None):
        art_ref = None
        if self.update_fn is not None:
            try:
                art_ref = self.update_fn(media=media, audio=audio)
            except TypeError:
                try:
                    art_ref = self.update_fn(media)
                except TypeError:
                    art_ref = self.update_fn()
        
        self.image_container.draw(art_ref)
        return True


class MetaImages(ArtFrame):

    STYLE_TYPE = ImageStyle
    DEFAULT_PRESET = ImagePresets.DEFAULT

    """
    Top-level album art / artist photography card.
    Encapsulates aspect ratio handling (square for album, rectangular for artist)
    and passes outline & margin envelopes to ArtFrame.
    """
    def __init__(
        self,
        parent,
        key: MetadataKey | str = MetadataKey.ALBUM,
        config: Optional[FrameConfig] = None,
        visuals: Optional[ImageStyle] = None
    ):

        art_key = str(key).lower()
        attr_name = f"{'album' if 'album' in art_key else 'artist'}_art"
        aspect = SQUARE if 'album' in art_key else None

        art_config, self.image_style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            patch_config=FrameConfig(lock_aspect=aspect)
        )

        # super().__init__(parent=parent, config=FrameConfig(outline=False))



        # self.image_style = resolved_visuals if resolved_visuals is not None else ImageStyle()
        # art_config = replace(resolved_config, lock_aspect=aspect)

        def _art_resolver(media=None, audio=None):
            if media is not None and hasattr(media, attr_name):
                val = getattr(media, attr_name, None)
                if val is not None:
                    return val
            return getattr(parent.platform, attr_name, None)

        super().__init__(
            parent,
            update_fn=_art_resolver,
            visuals=self.image_style,
            config=art_config,
        )