"""
Image & Media Artwork Presets (`image_presets.py`)
==================================================
Predefined visual configurations for album covers and artist portraits.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import ImageStyle, ReflectionStyle

class ImagePresets:
    """Standard material presets for album art and photography."""

    # Plain clean artwork without reflection or margin
    DEFAULT = ImageStyle(
        opacity=1.0,
        reflection=None,
        default_texture='blank_art.png',
        blur=0.0
    )

    # Standard album art card with 12px breathing room for glowing bezels
    ALBUM_CARD = ImageStyle(
        opacity=1.0,
        reflection=None,
        default_texture='blank_art.png',
        blur=0.0
    )

    # Album art with mirror floor reflection
    ALBUM_REFLECTIVE = ImageStyle(
        opacity=1.0,
        reflection=ReflectionStyle(size=0.4, opacity=0.35),
        default_texture='blank_art.png',
        blur=0.0
    )

    # Blurred backdrop preset for full-screen ambient artwork
    BACKGROUND_BLUR = ImageStyle(
        opacity=0.35,
        reflection=None,
        default_texture='blank_art.png',
        blur=12.0
    )

seen: set[int] = set()
ImagePresetList: list[ImageStyle] = []

for obj in vars(ImagePresets).values():
    if isinstance(obj, ImageStyle) and id(obj) not in seen:
        seen.add(id(obj))
        ImagePresetList.append(obj)