"""
Bar & Segment Styling Presets.
Hardware-optimised geometry for solid and segmented LED indicator ladders.
"""

from __future__ import annotations

from ..base_defs import Orientation, ThemeColour
from ..styles.styles import BarEffects, BarStyle


# 1. Vintage Hi-Fi Segmented Ladder (Amber/Green/Red split with visible gap)
VINTAGE_LED_LADDER_BAR = BarStyle(
    colour=ThemeColour.AMBER,
    orientation=Orientation.VERTICAL,
    barsize_pc=0.75,
    gap_pc=0.25,
    segmented=True,
    num_segments=24,
    segment_gap=2.0,
    border_radius=1.5,
    effects=BarEffects(
        hot_tip=True,
        hot_tip_colour=(1.0, 0.95, 0.8, 1.0),
        hot_tip_decay=0.85,
        bloom_intensity=0.35,
    ),
)

# 2. Studio Broadcast Console (High density, strict linear response, muted green)
STUDIO_BROADCAST_BAR = BarStyle(
    colour=ThemeColour.GREEN,
    orientation=Orientation.VERTICAL,
    barsize_pc=0.88,
    gap_pc=0.12,
    segmented=True,
    num_segments=48,
    segment_gap=1.0,
    border_radius=0.0,
    effects=BarEffects(
        hot_tip=True,
        hot_tip_colour=(1.0, 0.2, 0.1, 1.0),
        hot_tip_decay=0.92,
        bloom_intensity=0.15,
    ),
)

# 3. Minimalist OLED (Solid unsegmented blade with subtle hot-tip bloom)
MINIMAL_OLED_BAR = BarStyle(
    colour=ThemeColour.WHITE,
    orientation=Orientation.VERTICAL,
    barsize_pc=0.60,
    gap_pc=0.40,
    segmented=False,
    num_segments=1,
    segment_gap=0.0,
    border_radius=3.0,
    effects=BarEffects(
        hot_tip=True,
        hot_tip_colour=(0.7, 0.85, 1.0, 1.0),
        hot_tip_decay=0.70,
        bloom_intensity=0.45,
    ),
)

# 4. Cyberpunk Neon Horizon (High-bloom emissive cyan/magenta driver)
CYBERPUNK_NEON_BAR = BarStyle(
    colour=ThemeColour.CYAN,
    orientation=Orientation.VERTICAL,
    barsize_pc=0.80,
    gap_pc=0.20,
    segmented=False,
    num_segments=1,
    segment_gap=0.0,
    border_radius=2.0,
    effects=BarEffects(
        hot_tip=True,
        hot_tip_colour=(1.0, 0.1, 0.8, 1.0),
        hot_tip_decay=0.95,
        bloom_intensity=0.90,
    ),
)


class BarPresets:
    """Namespace for BarStyle factory lookups."""

    VINTAGE_LADDER = VINTAGE_LED_LADDER_BAR
    STUDIO_BROADCAST = STUDIO_BROADCAST_BAR
    MINIMAL_OLED = MINIMAL_OLED_BAR
    CYBERPUNK_NEON = CYBERPUNK_NEON_BAR