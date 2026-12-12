#!/usr/bin/env python
"""
Module for spectrum visualiser frames, including dual-channel and side-by-side spectrum analyzers.
These are pre-built compound frames that can be used in a visualiser application to display audio spectrum data.

 Part of mVista preDAC

 v1.0 Baloothebear4 Dec 26 - Original

"""


from typing import Optional

from pyvisualiser.core.framecore  import Frame, Smoother, RowFramer, ColFramer
from pyvisualiser.core.frame_config import FrameConfig, PI, Centred

from pyvisualiser.styles.base_defs import Channel, Orientation
from pyvisualiser.styles.styles import *
from pyvisualiser.presets.vua_presets import VUAnalogPresets
from pyvisualiser.presets.background_presets import AmbientGlowPresets, BackgroundPresets
from pyvisualiser.presets.outline_presets import OutlinePresets
from pyvisualiser.visualisers.vumeters import VUDialMeter, VUImageMeter



class VUImageFrame(Frame):
    """ Image background based class - the """

    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DEFAULT

    METERS_THEME = { 'blueVU' :  'blue',
                    'goldVU' :  'white',
                    'blackVU': 'meter1',
                    'rainVU' : 'meter1',
                    'redVU'  : 'meter1',
                    'vintVU' : 'meter1',
                    'whiteVU': 'meter1',
                    'OldVU': 'meter2',
                    'ModVU': 'meter1',
                    'greenVU': 'meter1'}

    def __init__(self, 
            parent,
            config: Optional[FrameConfig] = None,
            visuals: Optional[VUMeterStyle] = None,
            channel = Channel.MONO,
            meter_ref='blueVU'
        ):

        self.meter_ref   = meter_ref
        self.channel     = channel
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        NEEDLE      = VUNeedleStyle(colour='dark', width=3, length=0.9, radius_pc = 0.9)
                                    # { 'width':3, 'colour': 'dark', 'length': 0.7, 'radius_pc': 0.7 }
        NEEDLE2     = VUNeedleStyle(colour='mid', width=3, length=0.8, radius_pc = 0.9)
                            # { 'width':3, 'colour': 'mid', 'length': 0.8, 'radius_pc': 0.55 }
        NEEDLE3     = VUNeedleStyle(colour='foreground', width=3, length=0.7, radius_pc = 0.5)
                        # { 'width':3, 'colour': 'foreground', 'length': 0.7, 'radius_pc': 0.5 }
        NEEDLE4     = VUNeedleStyle(colour='alert', width=4, length=0.85, radius_pc = 0.75)
                        # { 'width':4, 'colour': 'alert', 'length': 0.85, 'radius_pc': 0.75 }

        ENDSTOPS    = (3*PI/4, 5*PI/4)
        METERS      = { 'blueVU' : VUMeterStyle(texture_path='blue-bgr.png', needle=NEEDLE, endstops=(3*PI/4, 5*PI/4), pivot=-0.75),
                        'goldVU' : VUMeterStyle(texture_path='gold-bgr.png', needle=NEEDLE2, endstops=ENDSTOPS, pivot=-0.35),
                        'blackVU': VUMeterStyle(texture_path='black-white-bgr.png', needle=NEEDLE3, endstops=ENDSTOPS, pivot=-0.65),
                        'rainVU' : VUMeterStyle(texture_path='rainbow-bgr.png', needle=NEEDLE4, endstops=ENDSTOPS, pivot=-0.75),
                        'redVU'  : VUMeterStyle(texture_path='red-bgr.jpeg', needle=VUNeedleStyle(width=3, colour='dark', length=0.8, radius_pc=0.65), endstops=ENDSTOPS, pivot=-0.76),
                        'vintVU' : VUMeterStyle(texture_path='vintage-bgr.jpeg', needle=VUNeedleStyle(width=3, colour='alert', length=0.9, radius_pc=0.9), endstops=ENDSTOPS, pivot=-0.6),
                        'whiteVU': VUMeterStyle(texture_path='white-red-bgr.png', needle=VUNeedleStyle(width=2, colour='foreground', length=0.75, radius_pc=0.65), endstops=ENDSTOPS, pivot=-0.75),
                        'OldVU': VUMeterStyle(texture_path='vintage-VU.png', needle=VUNeedleStyle(width=3, colour='alert', length=0.8, radius_pc=0.65), endstops=ENDSTOPS, pivot =-0.75),
                        'ModVU': VUMeterStyle(texture_path='modern-VU.png', needle=VUNeedleStyle(width=2, colour='foreground', length=0.85, radius_pc=0.25), endstops=ENDSTOPS, pivot=-0.2),
                        'greenVU': VUMeterStyle(texture_path='emerald-bgr.jpeg', needle=VUNeedleStyle(width=2, colour='foreground', length=0.63, radius_pc=0.60), endstops=ENDSTOPS, pivot=-0.6) }




        style = METERS[self.meter_ref]
        theme = VUImageFrame.METERS_THEME[self.meter_ref]
        outline = OutlineStyle(width=4, radius=10, colour='light', glow_intensity=0.1, softness=0.2)
        # cols = ColFramer(self, config=FrameConfig(padding=0), padpc=0.05)
        self += VUImageMeter(self, Channel.LEFT, visuals=style, config=FrameConfig(outline=outline, theme=theme))
        # cols += VUDialMeter(cols, Channel.RIGHT, visuals=style, config=FrameConfig(outline=outline, theme=theme)) 


class VUNagraFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""

    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.NAGRA_PRECISION_VU

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        channel = Channel.MONO
    ):

        self.channel = channel
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        METER_BACKGROUND = BackgroundStyle(
            colour='dark',
            ambient_glow=AmbientGlowStyle(colour='light', opacity=0.6, radius=1.5, softness=0.7)
        )

        METER_OUTLINE = OutlineStyle(width=15, radius=25, colour='dark', glow_intensity=0.05)
        self += VUImageMeter(self, channel=self.channel, visuals=VUAnalogPresets.NAGRA_PRECISION_VU, 
                        config=FrameConfig(outline=METER_OUTLINE, background=METER_BACKGROUND))
        
class VUDialPPMFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""

    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.PPM_VU

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        channel = Channel.MONO
    ):

        self.channel = channel
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        METER_BACKGROUND = BackgroundStyle(
            colour='dark',
            ambient_glow=AmbientGlowStyle(colour='light', opacity=0.6, radius=1.5, softness=0.7)
        )

        METER_OUTLINE = OutlineStyle(width=15, radius=25, colour='dark', glow_intensity=0.05)
        self += VUDialMeter(self, channel=self.channel, visuals=self.style, 
                        config=FrameConfig(outline=METER_OUTLINE, background=METER_BACKGROUND))


class VUDialNeveFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""

    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.NEVE_CONSOLE_VU

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        channel = Channel.MONO
    ):

        self.channel = channel
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        METER_BACKGROUND = BackgroundStyle(
            colour='dark',
            ambient_glow=AmbientGlowStyle(colour='light', opacity=0.6, radius=1.5, softness=0.7)
        )

        METER_OUTLINE = OutlineStyle(width=3, radius=25, colour='dark', glow_intensity=0.05)
        self += VUDialMeter(self, channel=self.channel,
                        config=FrameConfig(outline=METER_OUTLINE, background=METER_BACKGROUND))


class VUDialBBCFrame(Frame):
    """Stereo level bar meter where channels grow away from or towards each other."""

    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.BBC_BROADCAST_PPM_VU

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        channel = Channel.MONO
    ):

        self.channel = channel
        super().__init__(parent, config=config, visuals=visuals, patch_config=FrameConfig(outline=False))
        self.configure()

    def configure(self):
        METER_BACKGROUND = BackgroundStyle(
            colour='light',
            ambient_glow=AmbientGlowStyle(colour='light', opacity=0.6, radius=1.5, softness=0.7)
        )

        METER_OUTLINE = OutlineStyle(width=15, radius=25, colour='dark', glow_intensity=0.05)
        self += VUDialMeter(self, channel=self.channel, visuals=self.style, 
                        config=FrameConfig(outline=METER_OUTLINE, background=METER_BACKGROUND))



class VUDialMeterFrame1(Frame):
    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DEFAULT

    def __init__(self, parent, config=None, visuals=None, channel=Channel.MONO):

        super().__init__(parent, config=config, visuals=visuals)
        style = VUMeterStyle(
            endstops=(3 * PI / 4 - 0.2, 5 * PI / 4 + 0.2), 
            needle=VUNeedleStyle(width=4, colour='foreground', length=0.8, radius_pc=1.0),
            scale=VUMeterScale(arcs={})
        )
        self += VUDialMeter(self, channel=channel, visuals=style, 
                            patch_config=FrameConfig(background=BackgroundPresets.VU_BACKLIGHT,
                                                     outline=OutlinePresets.VU_BEZEL,
                                                     margin=0))
        # self += VUDialMeter(self, channel=Channel.RIGHT, config=FrameConfig(scalers=(0.5, 1.0), align=('right', 'bottom')), visuals=style)


class VUDialMeterFrame2(Frame):
    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DIAL2    
    def __init__(self, parent, config=None, visuals=None, channel=Channel.MONO,):

        super().__init__(parent, config=config, visuals=visuals)
        
        self += VUDialMeter(self, channel=channel, visuals=self.style, patch_config=FrameConfig(background=BackgroundPresets.VU_BACKLIGHT))
        # self += VUDialMeter(self, channel=Channel.RIGHT, config=FrameConfig(scalers=(0.5, 1.0), align=('right', 'bottom')), visuals=style)


class VUDialMeterFrame3(Frame):
    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DIAL3
    def __init__(self, parent, config=None, visuals=None, channel=Channel.MONO,):

        super().__init__(parent, config=config, visuals=visuals)
        
        self += VUDialMeter(self, channel=channel, visuals=self.style, 
                            patch_config=FrameConfig(background=BackgroundPresets.VU_BACKLIGHT))
        # self += VUDialMeter(self, channel=Channel.RIGHT, config=FrameConfig(scalers=(0.5, 1.0), align=('right', 'bottom')), visuals=style)



class VUDialMeterFrame4(Frame):

    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DIAL4

    def __init__(self, parent, config=FrameConfig(theme='meter1'), channel=Channel.MONO, visuals=None):

        super().__init__(parent, config=config, visuals=visuals)
        self.channel = channel
        self.configure()

    def configure(self):

        cfg = FrameConfig(background=BackgroundPresets.VUBACKGROUND, outline=OutlinePresets.VUOUTLINE, margin=10 ) 
        patch_config=FrameConfig(background=BackgroundPresets.VU_BACKLIGHT,
                                                     outline=OutlinePresets.VU_BEZEL,
                                                     margin=0)
        self += VUDialMeter(self, channel=self.channel, visuals=self.style, patch_config=patch_config)
