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


@dataclass(frozen=True)
class DigitalVUBundle:
    """Cohesive bundle coupling digital level ballistics with bar and ladder styling."""
    style: VUBarStyle
    ballistics: MeterBallistics


# 1. Mastering Studio Peak Bar (High precision, segmented blocks, sharp peaks)
MASTERING_PEAK_BAR_VU = DigitalVUBundle(
    style=VUBarStyle(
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
OLED_MINIMAL_VU = DigitalVUBundle(
    style=VUBarStyle(
        barsize_pc=0.55,
        bar_style=BarStyle(
            orient='vert',
            led_h=12,
            led_gap=0,
            radius=3,
            tip=True,
            edge_softness=0.1,
            effects=BarEffects(
                threshold=0.80,
                scale=2.5,
                blur=1.5,
                alpha=200
            )
        )
    ),
    ballistics=MeterBallistics(
        decay_rate=0.35,
        peak_decay_rate=0.015,
        smoothing_samples=8,
        peak_hold_frames=30,
        overshoot_damping=0.90
    ),
)

# 3. Retro Gas-Plasma Ladder (Segmented orange/amber discharge tube style)
RETRO_PLASMA_VU = DigitalVUBundle(
    style=VUBarStyle(
        barsize_pc=0.80,
        bar_style=BarStyle(
            orient='vert',
            led_h=6,
            led_gap=2,
            radius=1,
            tip=False,
            effects=BarEffects(
                threshold=0.65,
                scale=3.0,
                blur=2.0,
                alpha=220,
                power=1.8
            )
        )
    ),
    ballistics=MeterBallistics(
        decay_rate=0.20,
        peak_decay_rate=0.008,
        smoothing_samples=6,
        peak_hold_frames=40,
        overshoot_damping=0.80
    ),
)

# 4. Neon Horizon Horizontal Bar (Tailored for 1280x400 ultrawide horizontal bounds)
NEON_HORIZON_VU = DigitalVUBundle(
    style=VUBarStyle(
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


class VUDigitalPresets:
    """Namespace for digital VU meter bundle lookups."""

    MASTERING = MASTERING_PEAK_BAR_VU
    OLED = OLED_MINIMAL_VU
    PLASMA = RETRO_PLASMA_VU
    NEON_HORIZON = NEON_HORIZON_VU
    
    # Aliases
    MASTERING_PEAK_BAR_VU = MASTERING_PEAK_BAR_VU
    OLED_MINIMAL_VU = OLED_MINIMAL_VU
    RETRO_PLASMA_VU = RETRO_PLASMA_VU
    NEON_HORIZON_VU = NEON_HORIZON_VU