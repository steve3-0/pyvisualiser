"""
Phase 5 Presets Contract Verification Suite.
Validates immutability, type conformance, and zero-boilerplate instantiability.
"""

from __future__ import annotations

import pytest
from pyvisualiser.base_defs import Orientation, ThemeColour
from pyvisualiser.presets import (
    BarPresets,
    VUAnalogPresets,
    VUDigitalPresets,
    SpectrumPresets,
    BackgroundPresets,
    OutlinePresets,
    ACCUPHASE_CHAMPAGNE_VU,
    REFLECTIVE_HORIZON_SPECTRUM,
    MASTERING_PEAK_BAR_VU,
    BRUSHED_ALUMINIUM_BACKGROUND,
    GLOWING_NEON_CHASSIS_OUTLINE,
)
from pyvisualiser.styles.ballistics import MeterBallistics, FFTBallistics
from pyvisualiser.styles.styles import (
    BarStyle,
    VUMeterStyle,
    VUDigitalStyle,
    SpectrumStyle,
    BackgroundStyle,
    OutlineStyle,
)


def test_bar_presets_conformance():
    """Verify BarStyle presets conform to nested properties and frozen constraints."""
    bar = BarPresets.VINTAGE_LADDER
    assert isinstance(bar, BarStyle)
    assert bar.barsize_pc == 0.75
    assert bar.gap_pc == 0.25
    assert bar.segmented is True
    assert bar.num_segments == 24
    assert bar.effects.hot_tip is True
    assert isinstance(bar.colour, ThemeColour)


def test_vu_analog_presets_ballistic_bundling():
    """Verify analogue VU meters bundle both VUMeterStyle and MeterBallistics."""
    bundle = ACCUPHASE_CHAMPAGNE_VU
    assert isinstance(bundle.style, VUMeterStyle)
    assert isinstance(bundle.ballistics, MeterBallistics)
    assert bundle.ballistics.attack_ms == 300.0
    assert bundle.ballistics.decay_ms == 300.0
    assert bundle.style.needle.drop_shadow is True
    assert bundle.style.pivot.specular_highlight is True


def test_vu_digital_presets_conformance():
    """Verify digital VU presets bundle VUDigitalStyle and MeterBallistics."""
    bundle = MASTERING_PEAK_BAR_VU
    assert isinstance(bundle.style, VUDigitalStyle)
    assert isinstance(bundle.ballistics, MeterBallistics)
    assert bundle.style.bar_style.orientation == Orientation.VERTICAL
    assert bundle.ballistics.attack_ms == 5.0
    assert bundle.style.db_readout_visible is True


def test_spectrum_presets_reflection_and_fft_ballistics():
    """Verify spectrum bundles couple nested BarStyle, ReflectionStyle, and FFTBallistics."""
    bundle = REFLECTIVE_HORIZON_SPECTRUM
    assert isinstance(bundle.style, SpectrumStyle)
    assert isinstance(bundle.ballistics, FFTBallistics)
    assert bundle.style.num_bands == 64
    assert bundle.style.reflection is not None
    assert bundle.style.reflection.enabled is True
    assert bundle.style.bar_style.colour == ThemeColour.CYAN
    assert bundle.ballistics.attack == 0.75


def test_background_and_outline_presets():
    """Verify background and outline presets initialize correctly with composite passes."""
    bg = BRUSHED_ALUMINIUM_BACKGROUND
    assert isinstance(bg, BackgroundStyle)
    assert bg.noise is not None
    assert bg.noise.enabled is True
    assert bg.vignette is not None
    assert bg.vignette.enabled is True

    outline = GLOWING_NEON_CHASSIS_OUTLINE
    assert isinstance(outline, OutlineStyle)
    assert outline.glow_intensity > 0.0
    assert outline.border_radius_px == 8.0


def test_preset_immutability():
    """Verify dataclasses enforce immutability against runtime tampering."""
    bundle = ACCUPHASE_CHAMPAGNE_VU
    with pytest.raises((AttributeError, TypeError)):
        bundle.style.arc_sweep_deg = 180.0  # type: ignore