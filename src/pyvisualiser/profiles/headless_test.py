"""Headless Test Profile for deterministic unit and CI harness testing."""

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
                "VUFrame": VUDigitalPresets.OLED_MINIMAL_VU,
                "VUMeter": VUAnalogPresets.MCINTOSH,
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