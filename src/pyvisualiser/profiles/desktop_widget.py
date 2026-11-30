"""Desktop Floating Audio Widget Profile (macOS Cocoa / Desktop 800x480 window)."""

from pyvisualiser.core.profile import VisualiserProfile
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
                "VUMeter": VUAnalogPresets.ACCUPHASE_CHAMPAGNE_VU,
                "VUFrame": VUDigitalPresets.RETRO_PLASMA_VU,
                "SpectrumFrame": SpectrumPresets.REFLECTIVE_HORIZON_SPECTRUM,
                "BarVisualiser": BarPresets.SOLID_ANALOG,
                "BarFrame": BarPresets.SOLID_ANALOG,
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