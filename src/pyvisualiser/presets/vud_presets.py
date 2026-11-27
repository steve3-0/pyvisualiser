"""
Digital Bar & LED VU Meter Presets.
Fast-response, multichannel peak level indicators.
"""

from __future__ import annotations

from dataclasses import dataclass
from ..base_defs import Orientation, ThemeColour
from ..styles.ballistics import MeterBallistics
from ..styles.styles import BarEffects, BarStyle, VUDigitalStyle


@dataclass(frozen=True)
class DigitalVUBundle:
    """Cohesive bundle coupling digital level ballistics with bar and ladder styling."""
    style: VUDigitalStyle
    ballistics: MeterBallistics


# 1. Mastering Studio Peak Bar (High precision, instant peak hold, true dB markings)
MASTERING_PEAK_BAR_VU = DigitalVUBundle(
    style=VUDigitalStyle(
        bar_style=BarStyle(
            colour=ThemeColour.GREEN,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.85,
            gap_pc=0.15,
            segmented=True,
            num_segments=60,
            segment_gap=1.0,
            border_radius=0.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(1.0, 0.25, 0.15, 1.0),
                hot_tip_decay=0.96,
                bloom_intensity=0.20,
            ),
        ),
        peak_indicator_colour=(1.0, 0.9, 0.2, 1.0),
        peak_line_width_px=2.0,
        db_readout_visible=True,
    ),
    ballistics=MeterBallistics(
        attack_ms=5.0,
        decay_ms=450.0,
        peak_hold_ms=2200.0,
        peak_decay_rate=0.90,
        inertia=0.0,
    ),
)

# 2. OLED Minimal Dual Blade (Ultra-clean solid dual channel with glowing tip)
OLED_MINIMAL_VU = DigitalVUBundle(
    style=VUDigitalStyle(
        bar_style=BarStyle(
            colour=ThemeColour.WHITE,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.55,
            gap_pc=0.45,
            segmented=False,
            num_segments=1,
            segment_gap=0.0,
            border_radius=2.5,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(0.7, 0.85, 1.0, 1.0),
                hot_tip_decay=0.80,
                bloom_intensity=0.50,
            ),
        ),
        peak_indicator_colour=(1.0, 1.0, 1.0, 0.9),
        peak_line_width_px=1.5,
        db_readout_visible=False,
    ),
    ballistics=MeterBallistics(
        attack_ms=20.0,
        decay_ms=350.0,
        peak_hold_ms=1000.0,
        peak_decay_rate=0.85,
        inertia=0.05,
    ),
)

# 3. Retro Gas-Plasma Ladder (Orange emissive gas discharge tube style)
RETRO_PLASMA_VU = DigitalVUBundle(
    style=VUDigitalStyle(
        bar_style=BarStyle(
            colour=ThemeColour.AMBER,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.80,
            gap_pc=0.20,
            segmented=True,
            num_segments=36,
            segment_gap=1.5,
            border_radius=1.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(1.0, 0.65, 0.1, 1.0),
                hot_tip_decay=0.90,
                bloom_intensity=0.75,
            ),
        ),
        peak_indicator_colour=(1.0, 0.35, 0.1, 1.0),
        peak_line_width_px=2.5,
        db_readout_visible=True,
    ),
    ballistics=MeterBallistics(
        attack_ms=15.0,
        decay_ms=400.0,
        peak_hold_ms=1400.0,
        peak_decay_rate=0.88,
        inertia=0.02,
    ),
)

# 4. Neon Horizon Horizontal Bar (Tailored for 1280x400 ultrawide horizontal bounds)
NEON_HORIZON_VU = DigitalVUBundle(
    style=VUDigitalStyle(
        bar_style=BarStyle(
            colour=ThemeColour.CYAN,
            orientation=Orientation.HORIZONTAL,
            barsize_pc=0.70,
            gap_pc=0.30,
            segmented=False,
            num_segments=1,
            segment_gap=0.0,
            border_radius=3.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(1.0, 0.15, 0.85, 1.0),
                hot_tip_decay=0.92,
                bloom_intensity=0.85,
            ),
        ),
        peak_indicator_colour=(1.0, 0.2, 0.9, 1.0),
        peak_line_width_px=3.0,
        db_readout_visible=True,
    ),
    ballistics=MeterBallistics(
        attack_ms=25.0,
        decay_ms=380.0,
        peak_hold_ms=1600.0,
        peak_decay_rate=0.82,
        inertia=0.08,
    ),
)


class VUDigitalPresets:
    """Namespace for digital VU meter bundle lookups."""

    MASTERING = MASTERING_PEAK_BAR_VU
    OLED = OLED_MINIMAL_VU
    PLASMA = RETRO_PLASMA_VU
    NEON_HORIZON = NEON_HORIZON_VU