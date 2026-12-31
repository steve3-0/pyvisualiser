"""
Digital Bar & LED VU Meter Presets (`vud_presets.py`)
===================================================
Predefined aesthetic specifications for digital level meters and LED ladders.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from ..styles.base_defs import Orientation, ThemeColour
from ..styles.ballistics import MeterBallistics
from ..styles.styles import BarEffects, BarStyle, VUBarStyle


class VUDigitalPresets:
# 1. Mastering Studio Peak Bar (High precision, segmented blocks, sharp peaks)


    MASTERING_PEAK_BAR_VU = VUBarStyle(
        barsize_pc=0.85,
        bar_style=BarStyle(
            orient='vert',
            led_h=8,
            led_gap=1,
            radius=0,
            tip=True,
            effects=BarEffects(
                threshold=0.75,
                scale=2.0,
                blur=1.0,
                alpha=180
            )
        ),
        ballistics=MeterBallistics(
            decay_rate=0.25,
            peak_decay_rate=0.01,
            smoothing_samples=5,
            peak_hold_frames=45,
            overshoot_damping=0.85
        ),
    )

    # 2. OLED Minimal Dual Blade (Ultra-clean solid bar with smooth edges)
    OLED_MINIMAL_VU = VUBarStyle(
        barsize_pc=0.7,
        bar_style=BarStyle(
            orient='vert',
            led_h=8,
            led_gap=2,
            radius=3,
            peak_h=2,
            tip=True,
            edge_softness=0,
            effects=BarEffects(
                threshold=0.80,
                scale=0.5,
                blur=0.7,
                alpha=100
            ),
        ),
        ballistics=MeterBallistics(
            decay_rate=0.35,
            peak_decay_rate=0.015,
            smoothing_samples=8,
            peak_hold_frames=30,
            overshoot_damping=0.90
        )
    )
    DEFAULT = OLED_MINIMAL_VU

    # 3. Retro Gas-Plasma Ladder (Segmented orange/amber discharge tube style)
    RETRO_PLASMA_VU = VUBarStyle(
        barsize_pc=0.80,
        bar_style=BarStyle(
            orient='vert',
            led_h=6,
            led_gap=6,
            radius=3,
            tip=False,
            effects=BarEffects(
                threshold=0.65,
                scale=3.0,
                blur=2.0,
                alpha=220,
                power=1.8
            )
        ),
        ballistics=MeterBallistics(
            decay_rate=0.10,
            peak_decay_rate=0.008,
            smoothing_samples=6,
            peak_hold_frames=40,
            overshoot_damping=0.80
        ),
    )

    # 4. Neon Horizon Horizontal Bar (Tailored for 1280x400 ultrawide horizontal bounds)
    NEON_HORIZON_VU = VUBarStyle(
        barsize_pc=0.70,
        bar_style=BarStyle(
            orient='horz',
            led_h=10,
            led_gap=0,
            radius=4,
            tip=True,
            edge_softness=0.15,
            effects=BarEffects(
                threshold=0.50,
                scale=3.0,
                blur=1.5,
                alpha=200
            )
        ),
        ballistics=MeterBallistics(
            decay_rate=0.30,
            peak_decay_rate=0.01,
            smoothing_samples=10,
            peak_hold_frames=35,
            overshoot_damping=0.85
        ),
    )

    MASTERING_PEAK_BAR_VU2 = VUBarStyle(
        barsize_pc=0.85,
        bar_style=BarStyle(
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
        ),
        ballistics=MeterBallistics(
            decay_rate=0.25,
            peak_decay_rate=0.01,
            smoothing_samples=5,
            peak_hold_frames=45,
            overshoot_damping=0.85,
        ),
    )



seen: set[int] = set()
VUDPresetList: list[VUBarStyle] = []

for obj in vars(VUDigitalPresets).values():
    if isinstance(obj, VUBarStyle) and id(obj) not in seen:
        seen.add(id(obj))
        VUDPresetList.append(obj)