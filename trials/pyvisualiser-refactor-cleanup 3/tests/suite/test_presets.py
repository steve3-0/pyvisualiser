#!/usr/bin/env python3
"""
Presets Test Script
Tests instantiation and layout of presets to be used with multiple profiles

Part of pyvisualiser v2.1.0 (Refactored to pristine dataclass API)
"""


from typing import Optional, Union, Tuple, Dict, Any

# from pyvisualiser.styles.presets import NeonGlow
from pyvisualiser.styles.styles import *

from pyvisualiser.visualisers.vumeters import VUBar, VUDialMeter
from pyvisualiser.core.frame_config import Centred, FullScale, PI, FrameConfig
from pyvisualiser.core.framecore import Frame   

from pyvisualiser.presets.background_presets import *
from pyvisualiser.presets.bar_presets import *
from pyvisualiser.presets.image_presets import *
from pyvisualiser.presets.oscillogramme_presets import *
from pyvisualiser.presets.outline_presets import *
from pyvisualiser.presets.playprogress_presets import *
from pyvisualiser.presets.shader_presets import *
from pyvisualiser.presets.spectrum_presets import * 
from pyvisualiser.presets.text_presets import *
from pyvisualiser.presets.vua_presets import *
from pyvisualiser.presets.vud_presets import *

from pyvisualiser.visualisers.vumeters import *
from pyvisualiser.visualisers.metadata import *
from pyvisualiser.visualisers.spectrum import *
from pyvisualiser.visualisers.oscillogramme import *
from pyvisualiser.visualisers.playprogress import *
from pyvisualiser.core.backgrounds import *
from pyvisualiser.core.components import *

"""test_presets.py - Testing profile cycling across VU and digital bar presets."""

# from pyvisualiser.core.profile import ProfileManager, VisualiserProfile

# # Profile A: McIntosh Hi-Fi Cyan
# profile_a = VisualiserProfile(
#     name="McIntosh Hi-Fi",
#     active_theme_name="hifi",
#     clear_color=(0.01, 0.02, 0.03, 1.0),
#     defaults={
#         "BarVisualiser": BarPresets.MASTERING_PEAK_BAR_VU,
#         "VUBar": VUAnalogPresets.MCINTOSH,
#     }
# )

# # Profile B: Ocean Studio Pro
# profile_b = VisualiserProfile(
#     name="Ocean Studio",
#     active_theme_name="ocean",
#     clear_color=(0.0, 0.05, 0.08, 1.0),
#     defaults={
#         "BarVisualiser": BarPresets.COMPACT,
#         "VUBar": VUAnalogPresets.MCINTOSH,
#     }
# )

# # Register both into ProfileManager
# ProfileManager.register(profile_a, set_active=True)
# ProfileManager.register(profile_b, set_active=False)

# Launch ScreenController with your test screen
# Press UP / DOWN to cycle between profile_a and profile_b
# Press LEFT / RIGHT to switch screens



class PresetTestFrame(Frame):
    """Test screen for validating presets."""
    @property
    def title(self): return 'Generic Preset Test Harness'
    @property
    def type(self): return 'Test'

    def __init__(self, parent, config: Optional[FrameConfig] = None, presets=None, visualisercls = None):
        cfg=FrameConfig(background=BackgroundStyle(texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.1)))
        super().__init__(parent, config=cfg)

        # Assume up to six presets per screen and layout them in a 2x3 or 4-column layout as appropriate.
        # presets is a list of presets
        # visualisercls is the class to instantiate

        num_presets = len(presets)
        
        rows = self.add_rows(padpc=0.1, config=FrameConfig(padding=2))
        
        colsr1 = rows.add_cols(padpc=0.1, config=FrameConfig(padding=2))
        colsr2 = rows.add_cols(padpc=0.1, config=FrameConfig(padding=2))

        preset_counter = 0
        for preset in presets:
            if preset_counter < num_presets // 2:
                colsr1 += visualisercls(colsr1,visuals=preset)
                # preset_name = getattr(preset, "name", None) or preset_names.get(id(preset), type(preset).__name__)

            else:
                colsr2 += visualisercls(colsr2,visuals=preset)
            preset_counter += 1
        print(f"Added {preset_counter} presets for: {type(preset).__name__ }")


class VUDPresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=VUDPresetList, 
                         visualisercls=VUBar
                         )

class VUAPresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=VUAPresetList, 
                         visualisercls=VUDialMeter
                         )

class SpectrumPresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=SpectrumPresetList, 
                         visualisercls=SpectrumFrame
                         )

class TextPresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=TextPresetList, 
                         visualisercls=TextFrame
                         )

# class MetaPresetTestScreen(PresetTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          presets=TextPresetList, 
#                          visualisercls=MetaDataFrame
#                          )

class OscPresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=OscillogrammePresetList, 
                         visualisercls=Oscilogramme
                         )


class BackgroundT(Frame):
    def __init__(self, platform, config: Optional[FrameConfig] = None, visuals=None):
        Frame.__init__(self, platform, config=FrameConfig(theme='zomp'))
        # cols = ColFramer(self, config=FrameConfig(        background = BackgroundStyle(colour='background')))
        # cols += MetaImages(cols, key='artist', config=FrameConfig(outline=None))
        self += TextFrame(self,"background", visuals=None, config=FrameConfig(background=visuals))
class BackgroundPresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=BackgroundPresetList, 
                         visualisercls=BackgroundT)

class OutlineT(Frame):
    def __init__(self, platform, config: Optional[FrameConfig] = None, visuals=None):
        Frame.__init__(self, platform, config=FrameConfig(theme='zomp'))
        # cols = ColFramer(self, config=FrameConfig(        background = BackgroundStyle(colour='background')))
        # cols += MetaImages(cols, key='artist', config=FrameConfig(outline=None))
        self += TextFrame(self,"outline", visuals=None, config=FrameConfig(outline=visuals))
class OutlinePresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=OutlinePresetList, 
                         visualisercls=OutlineT)

class ShaderPresetTestScreen(PresetTestFrame):                        
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=ShaderPresetList, 
                         visualisercls=ShaderFrame
        )

class ImagePresetTestScreen(PresetTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         presets=ImagePresetList, 
                         visualisercls=MetaImages)


# class BarPresetTestScreen(PresetTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          presets=BarPresetList, 
#                          visualisercls=VUBar)