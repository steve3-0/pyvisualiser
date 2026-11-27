"""
Analogue Needle VU Meter Presets.
Configures ballistic physics, needle dimensions, dial arcs, and skeuomorphic pivot caps.
"""

from __future__ import annotations

from dataclasses import dataclass
from ..base_defs import ThemeColour
from ..styles.ballistics import MeterBallistics
from ..styles.styles import NeedleStyle, PivotStyle, TickStyle, VUMeterStyle


@dataclass(frozen=True)
class AnalogueVUBundle:
    """Cohesive bundle coupling mechanical meter ballistics with visual styling."""
    style: VUMeterStyle
    ballistics: MeterBallistics


# 1. Accuphase Champagne Gold (Warm amber backlight, long damped needle, 300ms ANSI integration)
ACCUPHASE_CHAMPAGNE_VU = AnalogueVUBundle(
    style=VUMeterStyle(
        dial_colour=(0.96, 0.93, 0.85, 1.0),
        arc_start_deg=-45.0,
        arc_sweep_deg=90.0,
        needle=NeedleStyle(
            colour=(0.10, 0.10, 0.12, 1.0),
            length_pc=0.88,
            width_px=2.0,
            tip_width_px=0.8,
            drop_shadow=True,
            shadow_offset=(2.0, -3.0),
            shadow_alpha=0.35,
        ),
        pivot=PivotStyle(
            radius_px=14.0,
            colour=(0.78, 0.70, 0.48, 1.0),
            specular_highlight=True,
            screw_detail=True,
        ),
        ticks=TickStyle(
            major_colour=(0.12, 0.12, 0.12, 1.0),
            minor_colour=(0.40, 0.40, 0.40, 0.8),
            overload_colour=(0.85, 0.15, 0.10, 1.0),
            overload_threshold_db=0.0,
            font_size_pt=10.0,
        ),
    ),
    ballistics=MeterBallistics(
        attack_ms=300.0,
        decay_ms=300.0,
        peak_hold_ms=1500.0,
        peak_decay_rate=0.85,
        inertia=0.18,
    ),
)

# 2. McIntosh Signature Blue (Striking cobalt blue face, high contrast red overload needle)
MCINTOSH_BLUE_VU = AnalogueVUBundle(
    style=VUMeterStyle(
        dial_colour=(0.02, 0.35, 0.65, 1.0),
        arc_start_deg=-50.0,
        arc_sweep_deg=100.0,
        needle=NeedleStyle(
            colour=(0.95, 0.20, 0.10, 1.0),
            length_pc=0.90,
            width_px=2.2,
            tip_width_px=1.0,
            drop_shadow=True,
            shadow_offset=(3.0, -4.0),
            shadow_alpha=0.45,
        ),
        pivot=PivotStyle(
            radius_px=16.0,
            colour=(0.10, 0.10, 0.10, 1.0),
            specular_highlight=True,
            screw_detail=False,
        ),
        ticks=TickStyle(
            major_colour=(1.0, 1.0, 1.0, 0.95),
            minor_colour=(0.8, 0.9, 1.0, 0.60),
            overload_colour=(1.0, 0.2, 0.2, 1.0),
            overload_threshold_db=0.0,
            font_size_pt=11.0,
        ),
    ),
    ballistics=MeterBallistics(
        attack_ms=280.0,
        decay_ms=320.0,
        peak_hold_ms=1800.0,
        peak_decay_rate=0.75,
        inertia=0.22,
    ),
)

# 3. BBC Broadcast PPM (Peak Programme Meter: instant attack 10ms, slow logarithmic decay 2.8s)
BBC_BROADCAST_PPM_VU = AnalogueVUBundle(
    style=VUMeterStyle(
        dial_colour=(0.08, 0.08, 0.09, 1.0),
        arc_start_deg=-40.0,
        arc_sweep_deg=80.0,
        needle=NeedleStyle(
            colour=(1.0, 1.0, 1.0, 1.0),
            length_pc=0.92,
            width_px=1.8,
            tip_width_px=0.6,
            drop_shadow=False,
        ),
        pivot=PivotStyle(
            radius_px=12.0,
            colour=(0.25, 0.25, 0.25, 1.0),
            specular_highlight=False,
            screw_detail=True,
        ),
        ticks=TickStyle(
            major_colour=(0.95, 0.95, 0.95, 1.0),
            minor_colour=(0.60, 0.60, 0.60, 0.7),
            overload_colour=(0.90, 0.10, 0.10, 1.0),
            overload_threshold_db=6.0,
            font_size_pt=9.5,
        ),
    ),
    ballistics=MeterBallistics(
        attack_ms=10.0,
        decay_ms=2800.0,
        peak_hold_ms=0.0,
        peak_decay_rate=0.0,
        inertia=0.04,
    ),
)

# 4. Nagra Precision Field Recorder (Silver circular enclosure, ruby pivot, taut motion)
NAGRA_PRECISION_VU = AnalogueVUBundle(
    style=VUMeterStyle(
        dial_colour=(0.88, 0.89, 0.90, 1.0),
        arc_start_deg=-42.0,
        arc_sweep_deg=84.0,
        needle=NeedleStyle(
            colour=(0.05, 0.05, 0.05, 1.0),
            length_pc=0.86,
            width_px=1.5,
            tip_width_px=0.5,
            drop_shadow=True,
            shadow_offset=(1.5, -2.0),
            shadow_alpha=0.25,
        ),
        pivot=PivotStyle(
            radius_px=11.0,
            colour=(0.65, 0.15, 0.18, 1.0),
            specular_highlight=True,
            screw_detail=False,
        ),
        ticks=TickStyle(
            major_colour=(0.10, 0.10, 0.10, 1.0),
            minor_colour=(0.45, 0.45, 0.45, 0.7),
            overload_colour=(0.80, 0.15, 0.15, 1.0),
            overload_threshold_db=0.0,
            font_size_pt=9.0,
        ),
    ),
    ballistics=MeterBallistics(
        attack_ms=180.0,
        decay_ms=220.0,
        peak_hold_ms=1200.0,
        peak_decay_rate=0.90,
        inertia=0.12,
    ),
)

# 5. Neve Vintage Console (Cream face, matte black needle, studio console damping)
NEVE_CONSOLE_VU = AnalogueVUBundle(
    style=VUMeterStyle(
        dial_colour=(0.92, 0.90, 0.82, 1.0),
        arc_start_deg=-45.0,
        arc_sweep_deg=90.0,
        needle=NeedleStyle(
            colour=(0.15, 0.14, 0.13, 1.0),
            length_pc=0.87,
            width_px=2.0,
            tip_width_px=0.7,
            drop_shadow=True,
            shadow_offset=(2.0, -2.5),
            shadow_alpha=0.30,
        ),
        pivot=PivotStyle(
            radius_px=13.0,
            colour=(0.35, 0.35, 0.38, 1.0),
            specular_highlight=True,
            screw_detail=True,
        ),
        ticks=TickStyle(
            major_colour=(0.12, 0.12, 0.12, 1.0),
            minor_colour=(0.50, 0.48, 0.45, 0.7),
            overload_colour=(0.82, 0.18, 0.12, 1.0),
            overload_threshold_db=0.0,
            font_size_pt=10.0,
        ),
    ),
    ballistics=MeterBallistics(
        attack_ms=300.0,
        decay_ms=300.0,
        peak_hold_ms=2000.0,
        peak_decay_rate=0.80,
        inertia=0.20,
    ),
)


class VUAnalogPresets:
    """Namespace for analogue VU meter bundle lookups."""

    ACCUPHASE = ACCUPHASE_CHAMPAGNE_VU
    MCINTOSH = MCINTOSH_BLUE_VU
    BBC_PPM = BBC_BROADCAST_PPM_VU
    NAGRA = NAGRA_PRECISION_VU
    NEVE = NEVE_CONSOLE_VU