"""
Typographic Presets (`text_presets.py`)
=======================================
Predefined typographic visual specifications for metadata readouts and headers.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import TextStyle

class TextPresets:
    """Standardized typographic styles for TextFrame and MetaData."""
    DEFAULT = TextStyle(
        font_size=16,
        colour='foreground',
        justify=('left', 'middle'),
        wrap=False
    )

    TRACK_TITLE = TextStyle(
        font_size=24,
        colour='foreground',
        justify=('left', 'middle'),
        wrap=False
    )

    ARTIST_SUBTITLE = TextStyle(
        font_size=18,
        colour='light',
        justify=('left', 'middle'),
        wrap=False
    )

    ALBUM_DIMMED = TextStyle(
        font_size=14,
        colour='mid',
        justify=('left', 'middle'),
        wrap=False
    )

    TIMECODE = TextStyle(
        font_size=14,
        colour='mid',
        justify=('centre', 'middle'),
        wrap=False
    )

    HEADER_LARGE = TextStyle(
        font_size=32,
        colour='foreground',
        justify=('centre', 'middle'),
        wrap=False
    )

seen: set[int] = set()
TextPresetList: list[TextStyle] = []

for obj in vars(TextPresets).values():
    if isinstance(obj, TextStyle) and id(obj) not in seen:
        seen.add(id(obj))
        TextPresetList.append(obj)
