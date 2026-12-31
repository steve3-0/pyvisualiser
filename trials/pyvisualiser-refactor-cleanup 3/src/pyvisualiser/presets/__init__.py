"""
pyvisualiser - Presets Subsystem
================================
Modular library of predefined visual specifications for visualizers, primitives,
atmospheres, outlines, artwork, and typography.
"""

from .bar_presets import BarPresets
from .vua_presets import VUAnalogPresets
from .vud_presets import VUDigitalPresets
from .spectrum_presets import SpectrumPresets
from .background_presets import BackgroundPresets
from .outline_presets import OutlinePresets
from .image_presets import ImagePresets
from .playprogress_presets import PlayProgressPresets
from .oscillogramme_presets import OscillogrammePresets
from .text_presets import TextPresets
from .shader_presets import ShaderPresets

__all__ = [
    "BarPresets",
    "VUAnalogPresets",
    "VUDigitalPresets",
    "SpectrumPresets",
    "BackgroundPresets",
    "OutlinePresets",
    "ImagePresets",
    "PlayProgressPresets",
    "OscillogrammePresets",
    "TextPresets",
    "ShaderPresets",
]