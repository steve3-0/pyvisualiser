"""
Audio Spectrum Visualizer Presets (`spectrum_presets.py`)
=========================================================
Predefined specifications for frequency spectrum analysers and RTAs.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations

from dataclasses import dataclass
from ..styles.base_defs import Orientation, ThemeColour
from ..styles.ballistics import FFTBallistics
from ..styles.styles import BarEffects, BarStyle, ReflectionStyle, SpectrumStyle


@dataclass(frozen=True)
class SpectrumBundle:
    """Cohesive bundle coupling FFT dynamics with nested spectrum styles."""
    style: SpectrumStyle
    ballistics: FFTBallistics


# 1. Studio Equalizer Spectrum (Clean standard frequency distribution)
OCTAVE_31_STUDIO_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        barsize_pc=0.75,
        barw_min=3,
        barw_max=30,
        bar_style=BarStyle(
            orient='vert',
            led_h=8,
            led_gap=2,
            radius=1,
            tip=False,
            effects=BarEffects(
                threshold=0.75,
                scale=2.0,
                blur=1.0,
                alpha=150
            )
        )
    ),
    ballistics=FFTBallistics(
        attack_rate=0.85,
        decay_rate=0.25,
        peak_decay_rate=0.02,
        smoothing_factor=0.5
    ),
)

# 2. Reflective Horizon Spectrum (Ultrawide panel setup with floor reflection)
REFLECTIVE_HORIZON_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        barsize_pc=0.82,
        barw_min=2,
        barw_max=20,
        bar_style=BarStyle(
            orient='vert',
            led_h=10,
            led_gap=1,
            radius=2,
            tip=True,
            effects=BarEffects(
                threshold=0.6,
                scale=2.5,
                blur=1.5,
                alpha=200,
                reflection=ReflectionStyle(size=0.4, opacity=0.4)
            )
        )
    ),
    ballistics=FFTBallistics(
        attack_rate=0.90,
        decay_rate=0.20,
        peak_decay_rate=0.015,
        smoothing_factor=0.4
    ),
)

# 3. High-Resolution Lab RTA (Rapid response, precision measurement bars)
HIRES_LAB_ANALYZER_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        barsize_pc=0.90,
        barw_min=1,
        barw_max=15,
        bar_style=BarStyle(
            orient='vert',
            led_h=12,
            led_gap=0,
            radius=0,
            tip=False,
            effects=BarEffects(
                threshold=0.8,
                scale=1.5,
                blur=0.8,
                alpha=180
            )
        )
    ),
    ballistics=FFTBallistics(
        attack_rate=0.95,
        decay_rate=0.30,
        peak_decay_rate=0.03,
        smoothing_factor=0.3
    ),
)

# 4. Cyberpunk Dual-Gradient Mirror Spectrum (Vibrant multi-segment bars)
CYBERPUNK_DUAL_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        barsize_pc=0.78,
        barw_min=4,
        barw_max=25,
        flip=False,
        bar_style=BarStyle(
            orient='vert',
            led_h=6,
            led_gap=2,
            radius=2,
            tip=True,
            effects=BarEffects(
                threshold=0.5,
                scale=3.0,
                blur=2.0,
                alpha=220
            )
        )
    ),
    ballistics=FFTBallistics(
        attack_rate=0.85,
        decay_rate=0.22,
        peak_decay_rate=0.018,
        smoothing_factor=0.5
    ),
)

# 5. Phosphor CRT Green (Vintage oscillographic phosphor decay rate)
PHOSPHOR_CRT_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        barsize_pc=0.70,
        barw_min=5,
        barw_max=35,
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
            )
        )
    ),
    ballistics=FFTBallistics(
        attack_rate=0.80,
        decay_rate=0.15,
        peak_decay_rate=0.01,
        smoothing_factor=0.6
    ),
)


class SpectrumPresets:
    """Namespace for audio spectrum bundle lookups."""

    OCTAVE_31 = OCTAVE_31_STUDIO_SPECTRUM
    REFLECTIVE_HORIZON = REFLECTIVE_HORIZON_SPECTRUM
    HIRES_LAB = HIRES_LAB_ANALYZER_SPECTRUM
    CYBERPUNK = CYBERPUNK_DUAL_SPECTRUM
    PHOSPHOR_CRT = PHOSPHOR_CRT_SPECTRUM

    # Aliases
    OCTAVE_31_STUDIO_SPECTRUM = OCTAVE_31_STUDIO_SPECTRUM
    REFLECTIVE_HORIZON_SPECTRUM = REFLECTIVE_HORIZON_SPECTRUM
    HIRES_LAB_ANALYZER_SPECTRUM = HIRES_LAB_ANALYZER_SPECTRUM
    CYBERPUNK_DUAL_SPECTRUM = CYBERPUNK_DUAL_SPECTRUM
    PHOSPHOR_CRT_SPECTRUM = PHOSPHOR_CRT_SPECTRUM