"""
Outline & Bezel Presets (`outline_presets.py`)
============================================
Predefined specifications for component borders, cards, and glass panels.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import OutlineStyle


class OutlinePresets:
    """Curated presets for component outlines, glowing borders, and cards."""

    # 1. Subtle Glow Border
    SUBTLE_GLOW = OutlineStyle(
        width=2,
        radius=20,
        colour="mid",
        opacity=0.5,
        glow_intensity=0.8,
        softness=0.3
    )

    # 2. Heavy Chassis Bezel (Clean industrial metallic look)
    VU_BEZEL = OutlineStyle(
        width=1,
        radius=12,
        colour='dark',
        opacity=1.0,
        glow_intensity=0.4,
        softness=0.8
    )

    # 3. Glass Inset Card Border (Soft minimalist outline)
    GLASS_CARD = OutlineStyle(
        width=1,
        radius=16,
        colour='light',
        opacity=0.5,
        glow_intensity=0.6,
        softness=1.0
    )

    # 4. Sharp High-Contrast Border (No glow)
    SHARP_BOX = OutlineStyle(
        width=2,
        radius=4,
        colour='foreground',
        opacity=1.0,
        glow_intensity=0.0,
        softness=0.0
    )

    VUOUTLINE = OutlineStyle(
        colour='mid', 
        width=1, opacity=0.3, 
        radius=25, 
        glow_intensity=0.4, 
        softness=1.5)

    CSSLIKE = OutlineStyle(
        colour='mid', 
        width=1, 
        opacity=1.0, 
        radius=25, 
        glow_intensity=0.0, 
        # softness=1.5)
    )

    BASIC = OutlineStyle(
        width=1,
        radius=0,
        colour="foreground",
        opacity=1.0,
        glow_intensity=0.0,
        softness=0.0
    )

    # Aliases
    SUBTLE = SUBTLE_GLOW
    VU = VU_BEZEL
    GLASS = GLASS_CARD
    SHARP = SHARP_BOX
    DEFAULT = SUBTLE_GLOW

seen: set[int] = set()
OutlinePresetList: list[OutlineStyle] = []

for obj in vars(OutlinePresets).values():
    if isinstance(obj, OutlineStyle) and id(obj) not in seen:
        seen.add(id(obj))
        OutlinePresetList.append(obj)