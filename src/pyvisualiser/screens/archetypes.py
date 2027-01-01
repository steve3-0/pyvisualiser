"""

A test of the base Archetypes pyvisualiser is design for.  This time based solely on Modules and Presets

Dec 26 Baloothebear4

"""


from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.styles.base_defs import CENTRED
from pyvisualiser.visualisers.vumeters import *
from pyvisualiser.visualisers.metadata import *
from pyvisualiser.visualisers.spectrum import *
from pyvisualiser.visualisers.glvisualisers import *
from pyvisualiser.visualisers.oscillogramme import *
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.styles import *
from pyvisualiser.core.framecore import Frame, RowFramer, ColFramer

from pyvisualiser.modules import *
from pyvisualiser.modules.metadata_modules import MetaDataFrame, MetaSourceFrame, MetaTrackArtistFrame, MetaTrackFrame
from pyvisualiser.modules.oscillogramme_modules import StereoOscillogrammeFrame
from pyvisualiser.modules.vua_modules import *
from pyvisualiser.modules.vud_modules import *
from pyvisualiser.modules.spectrum_modules import *
from pyvisualiser.modules.image_modules import *

from pyvisualiser.presets.background_presets import *



"""
Arch1:  Image : Metadata :Shader. --> ALbum First
Arch2:  Ambient shader on top of simple metadata row
Arch3:  VUA -L |. Art & Metadata. |. VUA- R. |. Vol, Source metadata in rows
Arch4:  Metadata, VOl & Source in rows | Full spectrum
Arch5:  Larger Metadata cols.  |. Powerful ambient shader
Arch6:  Art |. Title over playprogress over source  |. Vol over micro visualiser 

"""


class Arch1(Frame):

    @property
    def title(self):
        return 'Art, Visualiser, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)
    
        colframe = ColFramer(self, padpc=0.0, col_ratios=(3, 4, 1), patch_config=FrameConfig(padding=10))

        colframe += MetaImages(colframe, key=MetadataKey.ALBUM, 
                            config=FrameConfig(margin=30,background=BackgroundStyle(shadow=ShadowPresets.BACK_GLOW, colour_opacity=0.8),
                                               outline=True), 
                            visuals=ImageStyle(reflection=True))
        colframe += MetaDataFrame(colframe, config=FrameConfig(margin=20))
#        colframe += ShaderFrame(colframe, shader='pinkball')
        colframe += VU2chFrame(colframe, config=FrameConfig(margin=20))



"""Arch2:  Ambient shader on top of simple metadata row"""
class Arch2(Frame):

    @property
    def title(self):
        return 'Ambient shader on top of simple metadata row'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)

        rows = RowFramer(self, padpc=0.0, row_ratios=(1, 6, 1), config=FrameConfig(padding=10))

        rows += MetaTrackFrame(rows)
        rows += StereoOscillogrammeFrame(rows,  visuals=OscillogrammePresets.SMOOTH_TRACE)

        rows += MetaSourceFrame(rows)



class Arch3(Frame):

    @property
    def title(self):
        return 'VUA -L |. Art & Metadata. |. VUA- R. |. Vol, Source metadata in rows'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)    

        rows = RowFramer(self, padpc=0.00, row_ratios=(1, 6, 1),config=FrameConfig(padding=10))

        rows += MetaTrackFrame(rows)

        cols = ColFramer(rows, padpc=0.1, col_ratios=(3,1.5,3), config=FrameConfig(padding=10))
        cols += VUDialMeterFrame4(cols, channel='left')
        cols += BackGlowImageFrame(cols, key=MetadataKey.ALBUM)
        cols += VUDialMeterFrame4(cols, channel='right')

        rows += MetaSourceFrame(rows)

class Arch4(Frame):

    @property
    def title(self):
        return 'Metadata, VOl & Source in rows | Full spectrum'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)    

        rows = RowFramer(self, padpc=0.0, row_ratios=(1,6,1), config=FrameConfig(padding=10))
        rows += MetaTrackFrame(rows)

        rows += SpectrumStereoFrame(rows, config=FrameConfig(margin=10, theme='hifi'))

        rows += MetaSourceFrame(rows)

class Arch5(Frame):

    @property
    def title(self):
        return 'Larger Metadata cols.  |. Powerful ambient shader'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):

        super().__init__(platform,
               config=FrameConfig(background=BackgroundStyle(shader='milkdrop', 
                                  edge_light=EdgeLightPresets.DEFAULT)))
        # SpectrumGlow = None
        # SpectrumReact = None
        # edge = EdgeLightStyle(enabled=True, intensity=0.7, width=0.2, softness=1.2, audio_reactivity=0.0)
        # SpectrumBackground = BackgroundStyle(colour='background', ambient_glow=SpectrumGlow, edge_light=edge, texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.6))
        # SimpleOutline = OutlineStyle(colour='mid', width=1, radius=10, opacity=1.0, glow_intensity=0.0, softness=0.0)

        # cols = ColFramer(self, col_ratios=(4, 1), padpc=0.05, config=FrameConfig(padding=0))

        # self += ShaderFrame(self, shader='milkdrop')

        rows = RowFramer(self, row_ratios=(1,6, 1), padpc=0.0, patch_config=FrameConfig(padding=10))
        rows += MetaTrackFrame(rows)
        rows += MonoSpectrumLEDFrame(rows, config=FrameConfig(margin=20, align=('left','middle')))
        rows += MetaSourceFrame(rows)




class Arch6(Frame):

    @property
    def title(self):
        return 'Art |. Title over playprogress over source  |. Vol over micro visualiser'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)    


        rows = RowFramer(self, ratios=(1,6,1), patch_config=FrameConfig(padding=10))
        rows += MetaTrackFrame(rows)

        cols = ColFramer(rows,ratios=(1,2))
        cols += BackGlowImageFrame(cols, key=MetadataKey.ALBUM)
        cols += StereoSpectrumFrame(cols, config=FrameConfig(margin=0))


        rows += MetaSourceFrame(rows)


class Arch7(Frame):

    @property
    def title(self):
        return 'Radius and filled spaces on baclground - CSS like '

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform)    


        cfg =FrameConfig(margin=5, outline=OutlinePresets.CSSLIKE, background=BackgroundPresets.CSSLIKE)
        rows = RowFramer(self, ratios=(1,6,1), padpc=0.0, patch_config=FrameConfig(padding=5))

        rows += MetaTrackFrame(rows)

        cols = ColFramer(rows,ratios=(3,3,1), padpc=0.0,patch_config=FrameConfig(padding=0))
        cols += BackGlowImageFrame(cols, key=MetadataKey.ARTIST, config=cfg)
        cols += StereoSpectrumFrame(cols, config=cfg)
        cols += VU2chHorzFrame(cols, config = cfg)

        rows += MetaSourceFrame(rows)