#!/usr/bin/env python3
"""
API Test Script
Tests instantiation and layout of presets to be used with multiple profiles

This is with a set of simple screens with just layout - styling is all to be done via presets and profiles

Part of pyvisualiser v2.1.0 (Refactored to pristine dataclass API)
"""


from typing import Optional, Union, Tuple, Dict, Any

# from pyvisualiser.styles.presets import NeonGlow
from pyvisualiser.styles.styles import *

from pyvisualiser.visualisers.vumeters import VUBar, VUDialMeter
from pyvisualiser.core.frame_config import Centred, FullScale, PI, FrameConfig, NOPROFILE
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
from pyvisualiser.modules import *

from pyvisualiser.styles.base_defs import Channel, Orientation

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



class BasicScreen1(Frame):
    """Test screen for validating presets."""
    @property
    def title(self): return 'Generic Preset Test Harness'
    @property
    def type(self): return 'Test'

    def __init__(self, parent, config: Optional[FrameConfig] = None):

        cfg=config or FrameConfig(background=BackgroundStyle(texture_path='carbonfibre.jpg', texture_style=ImageStyle(opacity=0.7)))
        super().__init__(parent)

        # One Row: Left VU, MetaData & Right VU
        # Two Row: PlayProgressFrame
        
        # rows = self.add_rows(padpc=0.1, config=FrameConfig(padding=2), ratios=(5,1))
        
        colsr1 = self.add_cols(padpc=0.1, config=FrameConfig(padding=0))
        visuals = VUMeterStyle(texture_path='blue-bgr.png')
        # colsr1 += VUDialMeter(colsr1, channel=Channel.LEFT, visuals=None)
        # colsr1 += VUDialMeter(colsr1, channel=Channel.RIGHT, visuals=None)
        colsr1 += VUImageMeter(colsr1, channel=Channel.LEFT, visuals=visuals)
        colsr1 += VUImageMeter(colsr1, channel=Channel.RIGHT, visuals=visuals)
        # colsr1 += MetaDataFrame(colsr1,config=FrameConfig(outline=False))
        # colsr1 += VUDialMeter(colsr1, channel=Channel.RIGHT)

        # colsr1 += VUBar(colsr1, channel=Channel.MONO,visuals=VUDigitalPresets.OLED_MINIMAL_VU)

        # rows += PlayProgressFrame(rows)


class BasicScreen2(Frame):
    """Test screen for validating presets."""
    @property
    def title(self): return 'Generic Preset Test Harness'
    @property
    def type(self): return 'Test'

    def __init__(self, parent, config: Optional[FrameConfig] = None, presets=None, visualisercls = None):

        # cfg=FrameConfig(background=BackgroundStyle(texture_path='carbonfibre.jpg', texture_style=ImageStyle(opacity=0.7)))
        super().__init__(parent)

        # One Row: Artist Image | Metadata | VUDigital

        colsr1 = self.add_cols(padpc=0.1, ratios=(2, 3, 1), config=FrameConfig(padding=2))

        visuals = ImageStyle(opacity=1.0)        
        colsr1 += MetaImages(colsr1, visuals=visuals, config=FrameConfig(padding=0, outline=False, margin=40,background=BackgroundPresets.SOFT_GLOW))
        colsr1 += MetaDataFrame(colsr1)
        colsr1 += VUBar(colsr1, channel=Channel.MONO,visuals=VUDigitalPresets.OLED_MINIMAL_VU)



class BasicScreen3(Frame):
    """Test screen for validating presets."""
    @property
    def title(self): return 'Generic Preset Test Harness'
    @property
    def type(self): return 'Test'

    def __init__(self, parent, config: Optional[FrameConfig] = None, presets=None, visualisercls = None):

        cfg=FrameConfig(background=BackgroundStyle(texture_path='carbonfibre.jpg', texture_style=ImageStyle(opacity=0.3)))
        super().__init__(parent, config=None)

        # One Row: Spectrum Display
        # Two Row: PlayProgressFrame
        
        rows = self.add_rows(padpc=0.1, ratios=(9,1))
        
        rows += SpectrumFrame(rows, channel=Channel.MONO)
        rows += PlayProgressFrame(rows)



class BasicScreen4(Frame):
    """Atmospheric particle background with offset album art and spectrum"""
    @property
    def title(self): return 'Basic visualisers with NOPROFILE testing'
    @property
    def type(self): return 'Test'

    def __init__(self, parent):

        super().__init__(parent, config=FrameConfig(theme='tea'))

        back = BackgroundStyle(colour='background', colour_opacity=0.0)
        cols = self.add_cols(ratios=(1, 2), config=FrameConfig(padding=5))
        
        cols += MetaImages(cols, key=MetadataKey.ALBUM, config=FrameConfig(padding=10), visuals=ImagePresets.DEFAULT)
        
        rows = cols.add_rows(ratios=(3, 1), padpc=0.0)
        rows += MetaDataFrame(rows, config=FrameConfig(background=back))
        
        spec_style = SpectrumStyle(barsize_pc=4, bar_style=BarStyle(led_gap=0))
        rows += SpectrumFrame(cols, channel=Channel.MONO, visuals=spec_style, config=NOPROFILE)


class BasicScreen5(Frame):
    """Analogue VU Meters paired with metadata card"""
    @property
    def title(self): return 'Analogue VU Meters, Roon Album Art, Metadata and progress bar'
    @property
    def type(self): return 'Test'

    def __init__(self, platform):

        super().__init__(platform, config=FrameConfig(theme='meter1', padding=30))

        ENDSTOPS = (3 * PI / 4, 5 * PI / 4)
        PIVOT = -0.5
        OUTLINE = OutlineStyle(colour='foreground', width=5, opacity=1.0, radius=10)
        BACK = BackgroundStyle(colour='dark', colour_opacity=0.04, ambient_glow=True)

        cols = self.add_cols(padpc=0.05)
        meter_style = VUMeterStyle(pivot=PIVOT, scale=VUMeterScale(arcs={}), endstops=ENDSTOPS, needle=VUNeedleStyle())

        cols += VUDialMeter(cols, channel=Channel.LEFT, visuals=meter_style, 
                        config=FrameConfig(background=BackgroundPresets.VU_BACKLIGHT))
        cols += MetaDataFrame(cols)
        cols += VUDialMeter(cols, channel=Channel.RIGHT, visuals=meter_style, 
                        config=FrameConfig(background=BackgroundPresets.VU_BACKLIGHT))


class BasicScreen6(Frame):
    """Volume/Source on left - Spectrum on left - one channel"""
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme='hifi', background=BackgroundStyle(texture_path='waves.png'), padding=20))       
        rows = self.add_rows(ratios=(1, 7), padpc=0.1)
        rows += MetaText(rows, key=MetadataKey.TRACK, config=FrameConfig(background=None))
        rows += SpectrumFrame(
            rows,
            channel=Channel.MONO,
            config=FrameConfig(
                outline=OutlineStyle(width=0),
                background=BackgroundStyle(colour='background', colour_opacity=0.6, ambient_glow=True)
            ),
            visuals=SpectrumStyle(bar_style=BarStyle(edge_softness=0.1))
        )


class BasicScreen7(Frame):
    """Oscillogram, Roon Album Art, Metadata and progress bar"""
    @property
    def title(self): return 'Oscillogram, Roon Album Art, Metadata and progress bar'
    @property
    def type(self): return 'Test'

    def __init__(self, platform):
        super().__init__(platform)
        rows = self.add_rows(ratios=(3, 1))
        
        subframe = rows.add_cols(ratios=(1.5, 4, 0.1), padpc=0.1)
        subframe += MetaImages(subframe, key=MetadataKey.ALBUM, config=FrameConfig(background=None))
        subframe += MetaDataFrame(subframe, config=FrameConfig(scalers=(1.0, 1.0), background=None))
        
        rows += Oscilogramme(rows, channel=Channel.MONO, config=FrameConfig(background=None))