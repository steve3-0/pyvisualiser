

from pyvisualiser.core.framecore import Frame, ColFramer, RowFramer
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.styles.base_defs import CENTRED
from pyvisualiser.visualisers.text import *
from pyvisualiser.visualisers.glvisualisers import *

class ScreenSaver(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(background=None))

#        visuals = TextStyle(colour='dark')
#        self += TextFrame(self, text="Screen Saver", config=FrameConfig(padding=30), visuals=visuals)
        self += ShaderFrame(self, shader='pinkball')
