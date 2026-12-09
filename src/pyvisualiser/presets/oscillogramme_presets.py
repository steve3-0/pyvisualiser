"""
Oscillogramme & Waveform Presets (`oscillogramme_presets.py`)
=============================================================
Predefined styling configurations for time-domain oscilloscopes and sample bars.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import OscillogrammeStyle, BarStyle, BarBallistics, BarEffects


class OscillogrammePresets:
    """Standardized material presets for Oscilogramme and OscilogrammeBar."""

    SMOOTH_TRACE = OscillogrammeStyle(
        barsize_pc=0.5,
        barw_min=2,
        barw_max=20,
        circle = False,
        amp_scale = 0.6,
        resolution = 512,
        colour = 'alert',
        bar_style=BarStyle(
            orient='vert',
            led_h=5,
            led_gap=2,
            radius=1,
            tip=False,
            effects=BarEffects(
                threshold=0.7,
                scale=2.0,
                blur=1.2,
                alpha=160
            ),
        ),
       ballistics=BarBallistics(
            attack_rate=0.80,
            decay_rate=0.10,
            peak_decay_rate=0.01,
            smoothing_factor=0.6
        )
    )


    FAST_BARS = OscillogrammeStyle(
        barsize_pc = 0.2,
        barw_min = 2,
        barw_max = 50,
        circle = False,
        amp_scale = 0.6,
        resolution = 512,
        bar_style=BarStyle(
            orient='vert',
            led_h=5,
            led_gap=2,
            radius=1,
            tip=False,
            effects=BarEffects(
                threshold=0.7,
                scale=2.0,
                blur=0.2,
                alpha=160
            ),
        ),
       ballistics=BarBallistics(
            attack_rate=0.80,
            decay_rate=0.07,
            peak_decay_rate=0.01,
            smoothing_factor=0.6
        )
    )

    SEGMENTED_LEDS = OscillogrammeStyle(
        barsize_pc = 0.8,
        barw_min = 2,
        barw_max = 50,
        circle = False,
        amp_scale = 0.6,
        resolution = 512,
        bar_style=BarStyle(
            orient='vert',
            led_h=6,
            led_gap=2,
            radius=1,
            tip=False,
            effects=BarEffects(
                threshold=0.7,
                scale=2.0,
                blur=0.2,
                alpha=160
            ),
        ),
       ballistics=BarBallistics(
            attack_rate=0.80,
            decay_rate=0.15,
            peak_decay_rate=0.01,
            smoothing_factor=0.6
        )
    )

    DEFAULT = SMOOTH_TRACE

seen: set[int] = set()
OscillogrammePresetList: list[OscillogrammeStyle] = []

for obj in vars(OscillogrammePresets).values():
    if isinstance(obj, OscillogrammeStyle) and id(obj) not in seen:
        seen.add(id(obj))
        OscillogrammePresetList.append(obj)