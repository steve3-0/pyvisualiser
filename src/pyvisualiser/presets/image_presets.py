"""
Image & Media Artwork Presets (`image_presets.py`)
==================================================
Predefined visual configurations for album covers and artist portraits.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import ImageStyle, ReflectionStyle


class ImagePresets:
    """Curated presets for album art and artist photography rendering."""

    ALBUM_REFLECTIVE = ImageStyle(
        opacity=1.0,
        reflection=ReflectionStyle(size=0.35, opacity=0.35),
        corner_radius=8,
        border_width=0
    )

    ALBUM_GLOW_BEZEL = ImageStyle(
        opacity=1.0,
        reflection=ReflectionStyle(size=0.25, opacity=0.20),
        corner_radius=10,
        border_width=1,
        border_colour='light',
        glow_intensity=0.4,
        glow_colour='light'
    )

    ALBUM_FLAT_CLEAN = ImageStyle(
        opacity=1.0,
        reflection=None,
        corner_radius=4,
        border_width=0
    )

    ARTIST_PORTRAIT = ImageStyle(
        opacity=0.9,
        reflection=None,
        corner_radius=20,
        border_width=1,
        border_colour='mid'
    )

    BACKDROP_WASH = ImageStyle(
        opacity=0.4,
        reflection=None,
        corner_radius=0,
        border_width=0
    )

    #Add blur capability

seen: set[int] = set()
ImagePresetList: list[ImageStyle] = []

for obj in vars(ImagePresets).values():
    if isinstance(obj, ImageStyle) and id(obj) not in seen:
        seen.add(id(obj))
        ImagePresetList.append(obj)