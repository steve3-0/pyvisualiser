#!/usr/bin/env python3
"""
Analogue & Digital VU Meter Test Screens
Part of pyvisualiser v2.1.0 (Refactored to pristine dataclass API)
"""

from pyvisualiser.visualisers.vumeters import *
from pyvisualiser.modules import *
from pyvisualiser.styles.styles import *
from pyvisualiser.styles.base_defs import Channel
from pyvisualiser.core.framecore import Frame, ColFramer, RowFramer
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.visualisers.metadata import PlayProgressFrame, TextFrame
from pyvisualiser.presets.vua_presets import *
from pyvisualiser.presets.background_presets import *
from pyvisualiser.presets.outline_presets import *
from pyvisualiser.modules.vua_modules import *

"""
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
"""

class VU1(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUDialMeterFrame1(self, channel='left')
        colframe += VUDialMeterFrame1(self, channel='right')

class VU2(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUDialMeterFrame2(self, channel='left')
        colframe += VUDialMeterFrame2(self, channel='right')

class VU3(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUDialMeterFrame3(self, channel='left')
        colframe += VUDialMeterFrame3(self, channel='right')

class VU4(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUDialMeterFrame4(self, channel='left')
        colframe += VUDialMeterFrame4(self, channel='right')

class VU5(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)

        METER = 'blueVU'
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUImageFrame(self, channel='left', meter_ref=METER)
        colframe += VUImageFrame(self, channel='right', meter_ref=METER)


class VU6(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)

        METER = 'goldVU'
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUImageFrame(self, channel='left', meter_ref=METER)
        colframe += VUImageFrame(self, channel='right', meter_ref=METER)


class VU7(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'vintVU'

    def __init__(self, platform):
        super().__init__(platform)

        METER = 'vintVU'
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUImageFrame(self, channel='left', meter_ref=METER)
        colframe += VUImageFrame(self, channel='right', meter_ref=METER)

class VU8(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'OldVU'

    def __init__(self, platform):
        super().__init__(platform)

        METER = 'OldVU'
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUImageFrame(self, channel='left', meter_ref=METER)
        colframe += VUImageFrame(self, channel='right', meter_ref=METER)

class VU9(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)

        METER = 'blackVU'
    
        colframe = ColFramer(self, padpc=0.1, config=FrameConfig(padding=30))

        colframe += VUImageFrame(self, channel='left', meter_ref=METER)
        colframe += VUImageFrame(self, channel='right', meter_ref=METER)