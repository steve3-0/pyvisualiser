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



class EmbeddedHiFiProfile(VisualiserProfile):
    def __init__(self) -> None:
        super().__init__(
            name="EmbeddedHiFi",
            target_resolution=(1280, 400),
            fullscreen=True,
            fps_limit=60,
            clear_color=(0.015, 0.015, 0.02, 1.0),
            active_theme_name="HiFi",   # Resolves via ThemeRegistry.get("MCINTOSH") in colour_palette.py
            defaults={
                "VUFrame": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUMeter": VUAnalogPresets.MCINTOSH_BLUE_VU,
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