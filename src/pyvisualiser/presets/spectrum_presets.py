"""
Audio Spectrum Visualizer Presets.
Configures FFT smoothing physics, band divisions, and emissive gradient palettes.
"""

from __future__ import annotations

from dataclasses import dataclass
from ..base_defs import Orientation, ThemeColour
from ..styles.ballistics import FFTBallistics
from ..styles.styles import BarEffects, BarStyle, ReflectionStyle, SpectrumStyle


@dataclass(frozen=True)
class SpectrumBundle:
    """Cohesive bundle coupling FFT dynamics with nested spectrum styles."""
    style: SpectrumStyle
    ballistics: FFTBallistics


# 1. 31-Band 1/3-Octave Studio Equalizer (Standard ISO centre frequencies)
OCTAVE_31_STUDIO_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        bar_style=BarStyle(
            colour=ThemeColour.GREEN,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.75,
            gap_pc=0.25,
            segmented=True,
            num_segments=32,
            segment_gap=1.5,
            border_radius=1.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(1.0, 0.9, 0.3, 1.0),
                hot_tip_decay=0.88,
                bloom_intensity=0.30,
            ),
        ),
        num_bands=31,
        frequency_min_hz=20.0,
        frequency_max_hz=20000.0,
        log_scale=True,
        mirror_stereo=False,
    ),
    ballistics=FFTBallistics(
        attack=0.65,
        decay=0.18,
        peak_hold_ms=1200.0,
        peak_decay=0.08,
    ),
)

# 2. Reflective Horizon Spectrum (64 dense bars with water/mirror floor reflection for 3.2:1 ultrawide panel)
REFLECTIVE_HORIZON_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        bar_style=BarStyle(
            colour=ThemeColour.CYAN,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.82,
            gap_pc=0.18,
            segmented=False,
            num_segments=1,
            segment_gap=0.0,
            border_radius=2.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(0.3, 0.8, 1.0, 1.0),
                hot_tip_decay=0.92,
                bloom_intensity=0.75,
            ),
        ),
        num_bands=64,
        frequency_min_hz=25.0,
        frequency_max_hz=18000.0,
        log_scale=True,
        mirror_stereo=False,
        reflection=ReflectionStyle(
            enabled=True,
            height_pc=0.45,
            start_alpha=0.40,
            end_alpha=0.0,
            blur_passes=2,
            vertical_offset_px=-2.0,
        ),
    ),
    ballistics=FFTBallistics(
        attack=0.75,
        decay=0.14,
        peak_hold_ms=1500.0,
        peak_decay=0.06,
    ),
)

# 3. High-Resolution Lab RTA (128 continuous bars, rapid response, precision measurement)
HIRES_LAB_ANALYZER_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        bar_style=BarStyle(
            colour=ThemeColour.WHITE,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.90,
            gap_pc=0.10,
            segmented=False,
            num_segments=1,
            segment_gap=0.0,
            border_radius=0.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(1.0, 0.3, 0.2, 1.0),
                hot_tip_decay=0.95,
                bloom_intensity=0.25,
            ),
        ),
        num_bands=128,
        frequency_min_hz=16.0,
        frequency_max_hz=22000.0,
        log_scale=True,
        mirror_stereo=False,
    ),
    ballistics=FFTBallistics(
        attack=0.90,
        decay=0.25,
        peak_hold_ms=800.0,
        peak_decay=0.12,
    ),
)

# 4. Cyberpunk Dual-Gradient Mirror Spectrum (Mirror stereo L/R, vibrant magenta/cyan)
CYBERPUNK_DUAL_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        bar_style=BarStyle(
            colour=ThemeColour.MAGENTA,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.78,
            gap_pc=0.22,
            segmented=False,
            num_segments=1,
            segment_gap=0.0,
            border_radius=2.5,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(0.2, 1.0, 0.9, 1.0),
                hot_tip_decay=0.90,
                bloom_intensity=0.85,
            ),
        ),
        num_bands=48,
        frequency_min_hz=30.0,
        frequency_max_hz=16000.0,
        log_scale=True,
        mirror_stereo=True,
    ),
    ballistics=FFTBallistics(
        attack=0.80,
        decay=0.16,
        peak_hold_ms=1800.0,
        peak_decay=0.05,
    ),
)

# 5. Phosphor CRT Green (Vintage oscillographic phosphor decay rate)
PHOSPHOR_CRT_SPECTRUM = SpectrumBundle(
    style=SpectrumStyle(
        bar_style=BarStyle(
            colour=ThemeColour.GREEN,
            orientation=Orientation.VERTICAL,
            barsize_pc=0.70,
            gap_pc=0.30,
            segmented=True,
            num_segments=40,
            segment_gap=2.0,
            border_radius=1.0,
            effects=BarEffects(
                hot_tip=True,
                hot_tip_colour=(0.85, 1.0, 0.85, 1.0),
                hot_tip_decay=0.97,
                bloom_intensity=0.65,
            ),
        ),
        num_bands=40,
        frequency_min_hz=20.0,
        frequency_max_hz=15000.0,
        log_scale=True,
        mirror_stereo=False,
    ),
    ballistics=FFTBallistics(
        attack=0.85,
        decay=0.08,
        peak_hold_ms=2500.0,
        peak_decay=0.03,
    ),
)


class SpectrumPresets:
    """Namespace for audio spectrum bundle lookups."""

    OCTAVE_31 = OCTAVE_31_STUDIO_SPECTRUM
    REFLECTIVE_HORIZON = REFLECTIVE_HORIZON_SPECTRUM
    HIRES_LAB = HIRES_LAB_ANALYZER_SPECTRUM
    CYBERPUNK = CYBERPUNK_DUAL_SPECTRUM
    PHOSPHOR_CRT = PHOSPHOR_CRT_SPECTRUM