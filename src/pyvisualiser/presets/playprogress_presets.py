"""
PlayProgress Frame Presets (`playprogress_presets.py`)
======================================================
Predefined styling configurations for linear and circular playback progress indicators.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import PlayProgressStyle, TextStyle


class PlayProgressPresets:
    """Standardized material presets for PlayProgressFrame indicators."""

    LINEAR_ENDS = PlayProgressStyle(
        format='linear_ends',
        radius=4,
        text_colour='mid', bar_colour='light',
        text_style=TextStyle(font_size=14, colour='light')
    )

    LINEAR_UNDER = PlayProgressStyle(
        format='linear_under',
        radius=6,
        text_colour='light', bar_colour='light',
        text_style=TextStyle(font_size=12, colour='mid')
    )

    CIRCULAR_DIAL = PlayProgressStyle(
        format='circular',
        radius=30,
        text_colour='mid', bar_colour='light',
        text_style=TextStyle(font_size=16, colour='foreground', justify=('centre', 'middle'))
    )

    AUTO = PlayProgressStyle(
        format='auto',
        radius=4,
        text_colour='mid', bar_colour='light',
        text_style=TextStyle(colour='light')
    )

    DEFAULT = AUTO
    
seen: set[int] = set()
PlayProgressPresetList: list[PlayProgressStyle] = []

for obj in vars(PlayProgressPresets).values():
    if isinstance(obj, PlayProgressStyle) and id(obj) not in seen:
        seen.add(id(obj))
        PlayProgressPresetList.append(obj)