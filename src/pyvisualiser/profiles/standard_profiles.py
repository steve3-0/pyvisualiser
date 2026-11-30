"""
pyvisualiser.profiles
~~~~~~~~~~~~~~~~~~~~~
Standard hardware and visualizer environment profiles.
Registers default profiles for embedded hi-fi panels, desktop widgets, and studio meters.
"""

from __future__ import annotations
from typing import Dict, Any

from pyvisualiser.core.profile import VisualiserProfile, ProfileManager
from pyvisualiser.presets.vud_presets import VUDigitalPresets
from pyvisualiser.presets.vua_presets import VUAnalogPresets
from pyvisualiser.presets.spectrum_presets import SpectrumPresets
from pyvisualiser.presets.bar_presets import BarPresets

# -----------------------------------------------------------------------------
# 1. Embedded Hi-Fi Console Profile (1280x400 Ultrawide Panel)
# -----------------------------------------------------------------------------
class EmbeddedHiFiProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="Embedded Hi-Fi",
            target_resolution=(1280, 400),
            fullscreen=True,
            fps_limit=60,
            clear_color=(0.015, 0.015, 0.02, 1.0),
            active_theme_name="hifi",   # Built-in theme in colour_palette.py
            defaults={
                "VUFrame": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUMeter": VUAnalogPresets.MCINTOSH,
                "BarVisualiser": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.OCTAVE_31,
            },
        )

# -----------------------------------------------------------------------------
# 2. Studio Master Meter Profile (High-contrast meter theme)
# -----------------------------------------------------------------------------
class StudioMeterProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="Studio Master",
            target_resolution=(1280, 400),
            fullscreen=True,
            fps_limit=60,
            clear_color=(0.04, 0.04, 0.04, 1.0),
            active_theme_name="meter1",  # High-contrast white/red/grey theme
            defaults={
                "VUFrame": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUMeter": VUAnalogPresets.MCINTOSH,
                "BarVisualiser": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON,
            },
        )


# -----------------------------------------------------------------------------
# 3. Ocean Studio / Desktop Widget Profile (Compact windowed mode)
# -----------------------------------------------------------------------------
class DesktopOceanProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="Desktop Ocean",
            target_resolution=(800, 480),
            fullscreen=False,
            fps_limit=60,
            clear_color=(0.0, 0.04, 0.08, 0.95),
            active_theme_name="ocean",  # Teal/ocean theme from colour_palette.py
            defaults={
                "VUFrame": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUMeter": VUAnalogPresets.MCINTOSH,
                "BarVisualiser": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.HIRES_LAB,
            },
        )


# -----------------------------------------------------------------------------
# 4. Vintage Tape / Parchment Profile (Meter 2 warm parchment palette)
# -----------------------------------------------------------------------------
class VintageTapeProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="Vintage Tape",
            target_resolution=(1280, 400),
            fullscreen=False,
            fps_limit=60,
            clear_color=(0.06, 0.05, 0.04, 1.0),
            active_theme_name="meter2",  # Warm cream/parchment theme
            defaults={
                "VUFrame": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUMeter": VUAnalogPresets.MCINTOSH,
                "BarVisualiser": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.CYBERPUNK,
            },
        )


def register_standard_profiles() -> None:
    """Populates ProfileManager with the standard profiles catalogue."""
    ProfileManager.register(EmbeddedHiFiProfile(), set_active=True)
    ProfileManager.register(StudioMeterProfile(), set_active=False)
    ProfileManager.register(DesktopOceanProfile(), set_active=False)
    ProfileManager.register(VintageTapeProfile(), set_active=False)


# Auto-register standard profiles on module import
# register_standard_profiles()