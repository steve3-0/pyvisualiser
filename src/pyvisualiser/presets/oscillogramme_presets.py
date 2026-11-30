"""
Oscillogramme & Waveform Presets (`oscillogramme_presets.py`)
=============================================================
Predefined styling configurations for time-domain oscilloscopes and sample bars.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import OscillogrammeStyle, BarStyle


class OscillogrammePresets:
    """Standardized material presets for Oscilogramme and OscilogrammeBar."""

    SMOOTH_TRACE = OscillogrammeStyle(
        delay=0.5,
        samplesperframe=512,
        barsize_pc=2.0,
        decay=0.4
    )

    FAST_BARS = OscillogrammeStyle(
        delay=0.2,
        samplesperframe=256,
        barsize_pc=2.0,
        decay=0.5,
        bar_style=BarStyle(led_gap=0)
    )

    SEGMENTED_LEDS = OscillogrammeStyle(
        delay=0.3,
        samplesperframe=256,
        barsize_pc=1.5,
        decay=0.4,
        bar_style=BarStyle(led_h=6, led_gap=2, radius=1)
    )


seen: set[int] = set()
OscillogrammePresetList: list[OscillogrammeStyle] = []

for obj in vars(OscillogrammePresets).values():
    if isinstance(obj, OscillogrammeStyle) and id(obj) not in seen:
        seen.add(id(obj))
        OscillogrammePresetList.append(obj)