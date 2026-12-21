"""
pyvisualiser.profiles
~~~~~~~~~~~~~~~~~~~~~
Standard hardware and visualizer environment profiles.
Registers default profiles for embedded hi-fi panels, desktop widgets, and studio meters.
"""

from __future__ import annotations
from typing import Dict, Any

from pyvisualiser.core.profile import VisualiserProfile, ProfileManager
from pyvisualiser.presets.bar_presets import BarPresets

from pyvisualiser.presets.background_presets import BackgroundPresets
from pyvisualiser.presets.bar_presets import BarPresets
from pyvisualiser.presets.image_presets import ImagePresets
from pyvisualiser.presets.oscillogramme_presets import OscillogrammePresets
from pyvisualiser.presets.outline_presets import OutlinePresets
from pyvisualiser.presets.playprogress_presets import PlayProgressPresets
from pyvisualiser.presets.shader_presets import ShaderPresets
from pyvisualiser.presets.spectrum_presets import SpectrumPresets
from pyvisualiser.presets.text_presets import TextPresets
from pyvisualiser.presets.vua_presets import VUAnalogPresets
from pyvisualiser.presets.vud_presets import VUDigitalPresets


# temp code
from pyvisualiser.screens.archetypes import Arch1, Arch2, Arch3, Arch4, Arch5, Arch6
from pyvisualiser.screens.hero import *
from pyvisualiser.screens.meters import *


# -----------------------------------------------------------------------------
# 1. Embedded Hi-Fi Console Profile (1280x400 Ultrawide Panel)
# -----------------------------------------------------------------------------
class EmbeddedHiFiProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="EmbeddedHiFi",
            target_resolution=(1280, 400),
            fullscreen=True,
            fps_limit=60,
            clear_color=(0.015, 0.015, 0.02, 1.0),
            active_theme_name="HiFi",   # Resolves via ThemeRegistry.get("MCINTOSH") in colour_palette.py
            screens=(H1,),
            defaults={
                "VUBar": VUDigitalPresets.DEFAULT,
                "VUDialMeter": VUAnalogPresets.MCINTOSH_BLUE_VU,
                "BarFrame": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON,
                "BackgroundFrame" : BackgroundPresets.OLED_PURE_BLACK,
                "PlayProgressFrame" : PlayProgressPresets.AUTO,
                "ImageFrame" : ImagePresets.ALBUM_REFLECTIVE,
                "OscillogrammeFrame" : OscillogrammePresets.SMOOTH_TRACE,
                "ShaderFrame": ShaderPresets.MILKDROP,
                "TextFrame" : TextPresets.HEADER_LARGE,
                "OutlineFrame" : OutlinePresets.SUBTLE_GLOW,
                "Diamondiser" : SpectrumPresets.REFLECTIVE_HORIZON,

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
            screens=(VU1, VU2,VU3,VU4,VU5,VU6,VU7,VU8,VU9),
            defaults={
                "VUBar": VUDigitalPresets.DEFAULT,
                "VUDialMeter": VUAnalogPresets.MCINTOSH,
                "BarVisualiser": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON,
                "BackgroundFrame" : BackgroundPresets.OLED_PURE_BLACK,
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
                "VUBar": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUDialMeter": VUAnalogPresets.MCINTOSH,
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
                "VUBar": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUDialMeter": VUAnalogPresets.MCINTOSH,
                "BarVisualiser": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.CYBERPUNK,
            },
        )

class DesktopWidgetProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="DesktopWidget",
            target_resolution=(800, 480),
            fullscreen=False,
            fps_limit=60,
            clear_color=(0.05, 0.05, 0.06, 0.95),
            active_theme_name="Ocean",       # Resolves via ThemeRegistry.get("DARK") in colour_palette.py
            defaults={
                "VUDialMeter": VUAnalogPresets.ACCUPHASE_CHAMPAGNE_VU,
                "VUBar": VUDigitalPresets.RETRO_PLASMA_VU,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON_SPECTRUM,
                # "BarVisualiser": BarPresets.SOLID_ANALOG,
                # "BarFrame": BarPresets.SOLID_ANALOG,
                "BackgroundFrame" : BackgroundPresets.STARFIELD_DRIFT,
                "PlayProgressFrame" : PlayProgressPresets.AUTO,
                "ImageFrame" : ImagePresets.ALBUM_REFLECTIVE,
                "OscillogrammeFrame" : OscillogrammePresets.SMOOTH_TRACE,
                "ShaderFrame": ShaderPresets.MILKDROP,
                "TextFrame" : TextPresets.HEADER_LARGE,
                "OutlineFrame" : OutlinePresets.GLASS_CARD,
                "Diamondiser" : SpectrumPresets.REFLECTIVE_HORIZON,

            },
        )

class HeadlessTestProfile(VisualiserProfile):
    """Profile for headless GL and snapshot pumping validation."""

    def __init__(self) -> None:
        super().__init__(
            name="HeadlessTest",
            target_resolution=(640, 360),
            fullscreen=False,
            fps_limit=0,
            clear_color=(0.0, 0.0, 0.0, 1.0),
            active_theme_name="Tea",
            defaults={
                "VUBar": VUDigitalPresets.MASTERING_PEAK_BAR_VU2,
                "VUDialMeter": VUAnalogPresets.NEVE_CONSOLE_VU,
                # "BarFrame": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON,
                "BackgroundFrame" : BackgroundPresets.VAPOR_CLOUD,
                "PlayProgressFrame" : PlayProgressPresets.AUTO,
                "ImageFrame" : ImagePresets.ALBUM_REFLECTIVE,
                "OscillogrammeFrame" : OscillogrammePresets.SMOOTH_TRACE,
                "ShaderFrame": ShaderPresets.MILKDROP,
                "TextFrame" : TextPresets.HEADER_LARGE,
                "OutlineFrame" : OutlinePresets.SHARP_BOX,
                "Diamondiser" : SpectrumPresets.REFLECTIVE_HORIZON,
            },
        )

# -----------------------------------------------------------------------------
# 1. Test Profile (1280x400 Ultrawide Panel)
# -----------------------------------------------------------------------------
class Test1Profile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="Test1Profile",
            target_resolution=(1280, 400),
            fullscreen=True,
            fps_limit=60,
            clear_color=(0.015, 0.015, 0.02, 1.0),
            active_theme_name="std",   # Resolves via ThemeRegistry.get("MCINTOSH") in colour_palette.py
            defaults={
                "VUBar": VUDigitalPresets.DEFAULT,
                "VUDialMeter": VUAnalogPresets.DEFAULT,
                # "BarFrame": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON,
                "BackgroundFrame" : BackgroundPresets.OLED_PURE_BLACK,
                "PlayProgressFrame" : PlayProgressPresets.AUTO,
                "ImageFrame" : ImagePresets.ALBUM_REFLECTIVE,
                "OscillogrammeFrame" : OscillogrammePresets.SMOOTH_TRACE,
                "ShaderFrame": ShaderPresets.MILKDROP,
                "TextFrame" : TextPresets.HEADER_LARGE,
                "OutlineFrame" : OutlinePresets.SUBTLE_GLOW,
                "Diamondiser" : SpectrumPresets.REFLECTIVE_HORIZON,

            },
        )

# -----------------------------------------------------------------------------
# 1. Archetypes Test Profile (1280x400 Ultrawide Panel)
# -----------------------------------------------------------------------------
class ArchetypesProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="ArchetypesProfile",
            target_resolution=(1280, 400),
            fullscreen=True,
            fps_limit=60,
            screens=(H1, H2, H4, H5, H6, H7, H8, H9, Arch1, Arch2,Arch3,Arch4,Arch5,Arch6),
            clear_color=(0.015, 0.015, 0.02, 1.0),
            active_theme_name="HiFi",   # Resolves via ThemeRegistry.get("MCINTOSH") in colour_palette.py
            defaults={
                "VUBar": VUDigitalPresets.DEFAULT,
                "VUDialMeter": VUAnalogPresets.DEFAULT,
                # "BarFrame": BarPresets.SEGMENTED_LED,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON,
                "BackgroundFrame" : BackgroundPresets.ARCHBACKGROUND,
                "PlayProgressFrame" : PlayProgressPresets.AUTO,
                "ImageFrame" : ImagePresets.ALBUM_REFLECTIVE,
                "OscillogrammeFrame" : OscillogrammePresets.SMOOTH_TRACE,
                "ShaderFrame": ShaderPresets.MILKDROP,
                "TextFrame" : TextPresets.HEADER_LARGE,
                "OutlineFrame" : OutlinePresets.SUBTLE_GLOW,
                "Diamondiser" : SpectrumPresets.REFLECTIVE_HORIZON,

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
