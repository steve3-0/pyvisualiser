from pyvisualiser.core.frame_config import FrameConfig
'\nTest Screens for Spectrum Analyser Frames\n\n'
from pyvisualiser.modules import *
from pyvisualiser.visualisers.spectrum import *
from pyvisualiser.modules.spectrum_modules import *
"\nSpectrum Analyser Frames - variants on\n    1. Full frame - mono\n    2. Horz Split screen\n    3. Horz Split screen - right flipped\n    4. Vert split - L/R\n    5. Full frame, right channel offset\n\n    SpectrumFrame API:\n    # def __init__(self, parent, channel, scale, align=('left','bottom'), right_offset=0, theme='std', flip=False,     #                 led_h=5, led_gap=1, peak_h=1, radius=0, barsize_pc=0.5, barw_min=12, barw_max=20, tip=False, decay=DECAY):\n"

from pyvisualiser.modules.spectrum_modules import *

class StereoSpectrumLRScreen(Frame):
    """ Volume/Source on left - Spectrum on left - one channel """

    def __init__(self, platform):
        Frame.__init__(self, platform)
        self += Spectrum2chFrame(self, config=FrameConfig(padding=30))

class FullSpectrumOffsetScreen(Frame):
    """ Volume/Source on left - Spectrum on left - one channel """

    def __init__(self, platform):
        Frame.__init__(self, platform,config=FrameConfig(padding=60) )
        cols=self
        cols += SpectrumStereoOffsetFrame(cols)

class StereoSpectrumScreen(Frame):
    """ Volume/Source on left - Stereo Spectrum overlaid """

    def __init__(self, platform):
        Frame.__init__(self, platform,)
        self += SpectrumStereoFrame(self,config=FrameConfig(padding=10))

class StereoSpectrumSplitScreen(Frame):
    """ Volume/Source on left - Stereo Spectrum overlaid """

    @property
    def title(self):
        return 'Full Spectrum Analyser, Roon Album Art, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        Frame.__init__(self, platform)
        self += SpectrumStereoSplitFrame(self)

class MonoSpectrumScreen(Frame):
    """ Volume/Source on left - Stereo Spectrum overlaid """

    def __init__(self, platform):
        Frame.__init__(self, platform)
        self += SpectrumFrame(self, 'left', visuals=SpectrumStyle(colour_mode='horz',flip=False,barw_min=2, bar_style=BarStyle(led_gap=0, tip=True)))

class MonoSpectrumLEDScreen(Frame):
    """ Volume/Source on left - Stereo Spectrum overlaid """

    def __init__(self, platform):
        Frame.__init__(self, platform, 
                       config=FrameConfig(outline=OutlineStyle(colour='alert', width= 5), theme='hifi', padding=30, background=BackgroundStyle(colour='background')))
        col = ColFramer(self)
        col += SpectrumFrame(col, 'mono', visuals=SpectrumStyle(barw_min=6, barsize_pc=0.2, bar_style=BarStyle(peak_h=2, led_gap=3, led_h=4),
                             ballistics=BarBallistics(attack_rate=0.9, decay_rate=0.05, peak_decay_rate=0.005, smoothing_factor=0.5)))

class TestSpectrumScreen(Frame):

    @property
    def title(self):
        return 'Tests out multiple configurations of spectrum analysers'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        Frame.__init__(self, platform, config=FrameConfig(padding=0))
        cols = ColFramer(self, col_ratios=(1, 1), config=FrameConfig(padding=10))
        row1 = RowFramer(cols, row_ratios=(1, 1), config=FrameConfig(padding=10))
        row2 = RowFramer(cols, row_ratios=(1, 1), config=FrameConfig(padding=10))
        row1 += SpectrumStereoSplitFrame(row1)
        row1 += SpectrumStereoOffsetFrame(row1)
        row2 += MonoSpectrumScreen(row2)
        row2 += SpectrumStereoFrame(row2)

class TestDiamondiser(Frame):
    @property
    def title(self):
        return 'Tests out multiple configurations of spectrum analysers'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        Frame.__init__(self, platform, config=FrameConfig(padding=0))
        cols = ColFramer(self, config=FrameConfig(padding=10))

        cols += Diamondiser(cols, channel=Channel.MONO)
        cols += Diamondiser(cols, channel=Channel.MONO)
        cols += Diamondiser(cols, channel=Channel.MONO)

class TestOctaviser(Frame):
    @property
    def title(self):
        return 'Tests out multiple configurations of spectrum analysers'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        Frame.__init__(self, platform, config=FrameConfig(padding=0))
        cols = ColFramer(self, config=FrameConfig(padding=10))

        cols += Octaviser(cols, channel=Channel.MONO)
        cols += Octaviser(cols, channel=Channel.MONO)
        cols += Octaviser(cols, channel=Channel.MONO)