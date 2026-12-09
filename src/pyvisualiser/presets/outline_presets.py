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
        width=1,
        radius=10,
        colour='foreground',
        opacity=0.8,
        glow_intensity=0.2,
        softness=0.5
    )

    # 2. Heavy Chassis Bezel (Clean industrial metallic look)
    CHASSIS_BEZEL = OutlineStyle(
        width=2,
        radius=12,
        colour='mid',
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
        width=4, opacity=1.0, 
        radius=25, 
        glow_intensity=0.1, 
        softness=0.5)

    # Aliases
    SUBTLE = SUBTLE_GLOW
    CHASSIS = CHASSIS_BEZEL
    GLASS = GLASS_CARD
    SHARP = SHARP_BOX
    DEFAULT = SUBTLE_GLOW

seen: set[int] = set()
OutlinePresetList: list[OutlineStyle] = []

for obj in vars(OutlinePresets).values():
    if isinstance(obj, OutlineStyle) and id(obj) not in seen:
        seen.add(id(obj))
        OutlinePresetList.append(obj)