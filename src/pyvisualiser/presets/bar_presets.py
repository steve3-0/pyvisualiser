"""
pyvisualiser - Bar & LED Indicator Presets
==========================================
Predefined visual specifications for digital bars, LED ladders, and level meters.
"""

from ..styles.styles import BarStyle, BarEffects, ReflectionStyle
from ..styles.base_defs import ThemeColour


class ReflectionPresets:
    SOFT_REFLECTION = ReflectionStyle(size=0.2, opacity=0.05)

class BarEffectsPresets:
    LOW_REFLECT = BarEffects(
        reflection=ReflectionPresets.SOFT_REFLECTION, 
        threshold=0.6, scale=2.0, alpha=200, blur=1.5)

class BarPresets:
    """Standardized material presets for digital bars and LED ladders."""

    # 1. Discrete hardware-style segmented LED block ladder
    SEGMENTED_LED = BarStyle(
        led_h=8,
        led_gap=2,
        peak_h=2,
        radius=1,
        tip=False,
        effects=BarEffects(threshold=0.8, scale=1.5, blur=0.5, alpha=150)
    )

    # 2. Continuous analog-style smooth bar with rounded tip
    SOLID_ANALOG = BarStyle(
        led_gap=0,
        radius=4,
        tip=True,
        edge_softness=0.1,
        effects=BarEffects(threshold=0.7, scale=2.0, blur=1.0, alpha=180)
    )

    # 3. High-intensity neon bloom bar for reactive audio displays
    NEON_BLOOM = BarStyle(
        led_gap=1,
        tip=True,
        effects=BarEffects(
            threshold=0.6,
            scale=3.0,
            blur=1.5,
            alpha=200,
            power=2.0
        )
    )

    # 4. Ultra-thin indicator bar for dense multichannel dashboards
    THIN_LINE = BarStyle(
        led_gap=0,
        radius=0,
        tip=False,
        effects=BarEffects(threshold=0.9, scale=1.0, blur=0.2, alpha=100)
    )

    THIN_GAP=BarStyle(
        orient='vert',
        led_h=8,
        led_gap=1,
        radius=0,
        tip=True,
        colour_mode='vert',
        effects=BarEffects(
            threshold=0.75,
            scale=2.0,
            blur=1.0,
            alpha=180,
        ),
    )

    DEFAULT = SEGMENTED_LED

seen: set[int] = set()
BarPresetList: list[BarStyle] = []

for obj in vars(BarPresets).values():
    if isinstance(obj, BarStyle) and id(obj) not in seen:
        seen.add(id(obj))
        BarPresetList.append(obj)