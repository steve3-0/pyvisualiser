"""
pyvisualiser.presets
====================

Curated, hardware-optimised style presets and ballistics profiles for
the pyvisualiser engine. All presets strictly adhere to the frozen dataclass
architecture and British English nomenclature.
"""

from __future__ import annotations

from .bar_presets import (
    BarPresets,
    CYBERPUNK_NEON_BAR,
    MINIMAL_OLED_BAR,
    STUDIO_BROADCAST_BAR,
    VINTAGE_LED_LADDER_BAR,
)
from .vu_analog_presets import (
    VUAnalogPresets,
    ACCUPHASE_CHAMPAGNE_VU,
    BBC_BROADCAST_PPM_VU,
    MCINTOSH_BLUE_VU,
    NAGRA_PRECISION_VU,
    NEVE_CONSOLE_VU,
)
from .vu_digital_presets import (
    VUDigitalPresets,
    MASTERING_PEAK_BAR_VU,
    NEON_HORIZON_VU,
    OLED_MINIMAL_VU,
    RETRO_PLASMA_VU,
)
from .spectrum_presets import (
    SpectrumPresets,
    CYBERPUNK_DUAL_SPECTRUM,
    HIRES_LAB_ANALYZER_SPECTRUM,
    OCTAVE_31_STUDIO_SPECTRUM,
    PHOSPHOR_CRT_SPECTRUM,
    REFLECTIVE_HORIZON_SPECTRUM,
)
from .background_presets import (
    BackgroundPresets,
    BRUSHED_ALUMINIUM_BACKGROUND,
    DEEP_SPACE_STARFIELD_BACKGROUND,
    HOT_VALVE_VAPOUR_BACKGROUND,
    MINIMAL_DARK_VIGNETTE_BACKGROUND,
    STUDIO_RACK_BEZEL_BACKGROUND,
)
from .outline_presets import (
    OutlinePresets,
    CHAMFERED_HARDWARE_OUTLINE,
    DOUBLE_PINSTRIPE_OUTLINE,
    GLOWING_NEON_CHASSIS_OUTLINE,
    PRECISION_HAIRLINE_OUTLINE,
    VALVE_CAGE_OUTLINE,
)

__all__ = [
    # Bar Presets
    "BarPresets",
    "CYBERPUNK_NEON_BAR",
    "MINIMAL_OLED_BAR",
    "STUDIO_BROADCAST_BAR",
    "VINTAGE_LED_LADDER_BAR",
    # VU Analogue Presets
    "VUAnalogPresets",
    "ACCUPHASE_CHAMPAGNE_VU",
    "BBC_BROADCAST_PPM_VU",
    "MCINTOSH_BLUE_VU",
    "NAGRA_PRECISION_VU",
    "NEVE_CONSOLE_VU",
    # VU Digital Presets
    "VUDigitalPresets",
    "MASTERING_PEAK_BAR_VU",
    "NEON_HORIZON_VU",
    "OLED_MINIMAL_VU",
    "RETRO_PLASMA_VU",
    # Spectrum Presets
    "SpectrumPresets",
    "CYBERPUNK_DUAL_SPECTRUM",
    "HIRES_LAB_ANALYZER_SPECTRUM",
    "OCTAVE_31_STUDIO_SPECTRUM",
    "PHOSPHOR_CRT_SPECTRUM",
    "REFLECTIVE_HORIZON_SPECTRUM",
    # Background Presets
    "BackgroundPresets",
    "BRUSHED_ALUMINIUM_BACKGROUND",
    "DEEP_SPACE_STARFIELD_BACKGROUND",
    "HOT_VALVE_VAPOUR_BACKGROUND",
    "MINIMAL_DARK_VIGNETTE_BACKGROUND",
    "STUDIO_RACK_BEZEL_BACKGROUND",
    # Outline Presets
    "OutlinePresets",
    "CHAMFERED_HARDWARE_OUTLINE",
    "DOUBLE_PINSTRIPE_OUTLINE",
    "GLOWING_NEON_CHASSIS_OUTLINE",
    "PRECISION_HAIRLINE_OUTLINE",
    "VALVE_CAGE_OUTLINE",
]