from pyvisualiser.core.frame_config import FrameConfig
'\n All top level screens.  Screens are comprised of Frames\n\n v1.0 Baloothebear4 Mar 2026\n\n\n'
from pyvisualiser.visualisers.vumeters import *
from pyvisualiser.visualisers.metadata import *
from pyvisualiser.visualisers.spectrum import *
from pyvisualiser.visualisers.glvisualisers import *
from pyvisualiser.visualisers.oscillogramme import *
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.styles import *
from pyvisualiser.core.framecore import Frame, RowFramer, ColFramer
from pyvisualiser.modules import *
from pyvisualiser.modules.metadata_modules import MetaDataFrame


' Common styles for this profile'
SimpleOutline = OutlineStyle(colour='mid', width=1, radius=10, opacity=1.0, glow_intensity=0.2, softness=1.0)
Edge = EdgeLightStyle(enabled=True, intensity=0.7, width=0.2, softness=1.2, audio_reactivity=0.0)
ArtOutline = OutlineStyle(colour='mid', width=5, radius=10, opacity=1.0, glow_intensity=0.3, softness=1.0)
Cloud = CloudStyle(opacity=0.5)
ScreenBackground = BackgroundStyle(starfield=False, cloud=Cloud, edge_light=Edge)
' A Floating frame that sits on top of a screen on the RHS same'



class S1(Frame):

    @property
    def title(self):
        return 'Hero 1: Analogue VU Meters, Roon Album Art, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        EDGE = EdgeLightStyle(enabled=True, intensity=0.9, width=0.2, softness=1.2, audio_reactivity=0.0)
        BACKGROUND = BackgroundStyle(colour='background', ambient_glow=None, texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.4), reactive_glow=None, starfield=False, edge_light=EDGE)
        Frame.__init__(self, platform, config=FrameConfig(background=BACKGROUND, theme='hifi', padding=0, outline=None))
        NEEDLE = VUNeedleStyle(colour='foreground', width=2, length=0.8, radius_pc=1.0, glow_intensity=0.2, glow_colour='foreground', tip_glow=True, shadow=True)
        ENDSTOPS = (3 * PI / 4, 5 * PI / 4)
        PIVOT = -0.5
        ANNOTATE = {'Valign': 'middle', 'text': 'dB', 'colour': 'foreground'}
        FONTH = 0.06
        PIVOT = -0.5
        NEEDLELEN = 0.8
        TICKLEN = 0.75
        SCALESLEN = 0.8
        ARCLEN = TICKLEN
        TICK_PC = 0.1
        TICK_W = 3
        TICKCOLOUR = 'light'
        MARKCOLOUR = 'foreground'
        MARKS = {0.0: {'text': '-20', 'width': TICK_W, 'colour': MARKCOLOUR}, 0.3: {'text': '-10', 'width': TICK_W, 'colour': MARKCOLOUR}, 0.5: {'text': '-3', 'width': TICK_W, 'colour': MARKCOLOUR}, 0.6: {'text': '-1', 'width': TICK_W, 'colour': MARKCOLOUR}, 0.7: {'text': '+0', 'width': TICK_W, 'colour': MARKCOLOUR}, 0.8: {'text': '+1', 'width': TICK_W, 'colour': MARKCOLOUR}, 0.9: {'text': '+2', 'width': TICK_W, 'colour': MARKCOLOUR}, 1.0: {'text': '+3', 'width': TICK_W, 'colour': MARKCOLOUR}}
        ARCS = {ARCLEN * 0.9: {'width': TICK_W - 1, 'colour': TICKCOLOUR}}
        VIS_OPACITY = 0.8
        VUGlow = AmbientGlowStyle(colour='foreground', radius=0.3, softness=0.4, opacity=0.7)
        VUOutline = OutlineStyle(colour='mid', width=4, opacity=1.0, radius=25, glow_intensity=0.1, softness=0.05)
        VUBackground = BackgroundStyle(colour='background', colour_opacity=VIS_OPACITY, ambient_glow=VUGlow)
        VUscale = VUMeterScale(marks=MARKS, arcs=ARCS, annotate=ANNOTATE, tick_width=TICK_W, scale_radius=SCALESLEN, tick_colour=TICKCOLOUR, font_height=FONTH, tick_length=TICKLEN, tick_radius_pc=TICK_PC)
        meter = VUMeterStyle(pivot=PIVOT, endstops=ENDSTOPS, needle=NEEDLE, scale=VUscale)
        BAR_STYLE = BarStyle(led_gap=2, peak_h=2, radius=0, led_h=4, colour_mode='vert')
        SPECTRUM_STYLE = SpectrumStyle(barsize_pc=0.3, barw_min=10,  bar_style=BAR_STYLE)
        SPECTRUM_STYLE_FLIP = SpectrumStyle(barsize_pc=0.3, barw_min=10, bar_style=BAR_STYLE, flip=True)
        SPECTRUM_BACKGROUND = BackgroundStyle(colour='background', colour_opacity=VIS_OPACITY, ambient_glow=None)
        METERPAD = 0
        METAPAD = 0
        cols = ColFramer(self, col_ratios=(1, 2, 1), padpc=0.1)
        row_l = RowFramer(cols, row_ratios=(2, 1), padpc=0.15)
        row_l += VUDialMeter(row_l, Channel.LEFT, visuals=meter, config=FrameConfig(square=False, background=VUBackground, outline=SimpleOutline, padding=METERPAD))
        source = RowFramer(row_l, row_ratios=(2, 1, 1))
        source += MetaText(source, key=MetadataKey.SOURCE, visuals=TextStyle(colour='light'))
        source += MetaText(source, key=MetadataKey.FORMAT, visuals=TextStyle(colour='light'))
        source += MetaText(source, key=MetadataKey.SAMPLE_RATE, visuals=TextStyle(colour='light'))
        centre = RowFramer(cols, row_ratios=(3, 1, 0.4), padpc=0.15)
        stereo = ColFramer(centre, col_ratios=(1, 1), config=FrameConfig(outline=SimpleOutline, padding=10), padpc=0.0)
        stereo += SpectrumFrame(centre, 'left', visuals=SPECTRUM_STYLE_FLIP)
        stereo += SpectrumFrame(centre, 'right', visuals=SPECTRUM_STYLE)
        metadata = RowFramer(centre, padpc=0.0, config=FrameConfig(padding=10, outline=SimpleOutline, background=BackgroundStyle(colour_opacity=0.2, reactive_glow=ReactiveGlowStyle(colour='mid'))))
        metadata += MetaText(metadata, key=MetadataKey.TRACK, visuals=TextStyle(justify='left', colour='foreground'))
        metadata += MetaText(metadata, key=MetadataKey.ARTIST, visuals=TextStyle(justify='left', colour='light'))
        centre += PlayProgressFrame(centre)
        rows_r = RowFramer(cols, row_ratios=(2, 1), padpc=0.15)
        rows_r += VUDialMeter(rows_r, Channel.RIGHT, visuals=meter, config=FrameConfig(square=False, background=VUBackground, outline=SimpleOutline, padding=METERPAD))
        rows_r += MetaText(rows_r, key=MetadataKey.VOLUME, visuals=TextStyle(colour='foreground'), config=FrameConfig(padding=METAPAD))

class S2(Frame):

    @property
    def title(self):
        return 'Spectrum, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        SpectrumGlow = None
        SpectrumReact = None
        edge = EdgeLightStyle(enabled=True, intensity=0.7, width=0.2, softness=1.2, audio_reactivity=0.0)
        SpectrumBackground = BackgroundStyle(colour='background', ambient_glow=SpectrumGlow, edge_light=Edge, texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.6))
        SimpleOutline = OutlineStyle(colour='mid', width=1, radius=10, opacity=1.0, glow_intensity=0.0, softness=0.0)
        Frame.__init__(self, platform, config=FrameConfig(theme='hifi', background=SpectrumBackground))
        cols = ColFramer(self, col_ratios=(1, 2), padpc=0.05, config=FrameConfig(padding=10))
        cols += MetaImages(cols, key=MetadataKey.ALBUM, visuals=ImageStyle(opacity=1.0), config=FrameConfig(margin=20, background=None, outline=ArtOutline))
        centre = RowFramer(cols, row_ratios=(1.5, 3, 1), padpc=0.0, config=FrameConfig(padding=0))
        metadata = RowFramer(centre, padpc=0.0)
        metadata += MetaText(metadata, key=MetadataKey.TRACK, visuals=TextStyle(justify='left', colour='foreground'))
        metadata += MetaText(metadata, key=MetadataKey.ARTIST, visuals=TextStyle(justify='left', colour='light'))
        reflection_style = ReflectionStyle(size=0.5, opacity=0.05)
        effects_style = BarEffects(reflection=reflection_style, threshold=0.6, scale=2.0, alpha=200, blur=1.5)
        bar_style = BarStyle(led_gap=0, peak_h=2, radius=3, tip=True, flip=False, effects=effects_style)
        spectrum_style = SpectrumStyle(barw_min=3, barsize_pc=1, barw_max=10, bar_style=bar_style)
        centre += SpectrumFrame(centre, 'mono', config=FrameConfig(padding=0), visuals=spectrum_style)
        centre += Frame(centre)
        self += VolumeSource(self)







class S3(Frame):

    @property
    def title(self):
        return 'Analogue VU Meters, Roon Album Art, Metadata and progress bar'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        Frame.__init__(self, platform, config=FrameConfig(background=ScreenBackground, theme='hifi', padding=0))
        TICK_W = 3
        TICK_PC = 0.1
        ARCLEN = 0.8
        SCALESLEN = 0.87
        FONTHEIGHT = 0.06
        TICKLEN = 0.8
        VUTEXT = 'foreground'
        MARKCOLOUR = 'light'
        MARKS = {0.0: {'text': '-40', 'width': TICK_W, 'colour': VUTEXT}, 0.2: {'text': '-20', 'width': TICK_W, 'colour': VUTEXT}, 0.3: {'text': '-10', 'width': TICK_W, 'colour': VUTEXT}, 0.4: {'text': '-5', 'width': TICK_W, 'colour': VUTEXT}, 0.5: {'text': '-3', 'width': TICK_W, 'colour': VUTEXT}, 0.6: {'text': '-1', 'width': TICK_W, 'colour': VUTEXT}, 0.7: {'text': '0', 'width': TICK_W * 2, 'colour': VUTEXT}, 0.8: {'text': '+1', 'width': TICK_W * 2, 'colour': VUTEXT}, 0.9: {'text': '+2', 'width': TICK_W * 2, 'colour': VUTEXT}, 1.0: {'text': '+3', 'width': TICK_W * 2, 'colour': VUTEXT}}
        ARCS = {ARCLEN * (1 - TICK_PC): {'width': TICK_W - 1, 'colour': MARKCOLOUR}}
        ANNOTATE = {'Valign': 'middle', 'text': 'dB', 'colour': VUTEXT}
        vuglow = AmbientGlowStyle(colour='foreground', radius=0.4, softness=0.3, opacity=0.5)
        vuoutline = OutlineStyle(colour='light', width=1.0, opacity=1.0, radius=25, glow_intensity=0.4, softness=1.5)
        vubackground = BackgroundStyle(colour='background', colour_opacity=0.3, ambient_glow=vuglow, texture_style=ImageStyle(opacity=0.0), texture_path='particles.jpg')
        style = VUMeterStyle(pivot=-0.7, endstops=(3 * PI / 4, 5 * PI / 4), pivotcoverpc=0.25, pivotcovercolour='dark', needle=VUNeedleStyle(width=3, colour='foreground', length=0.8, radius_pc=0.75, glow_intensity=0.0, glow_colour='foreground', tip_glow=True, shadow=True), scale=VUMeterScale(marks=MARKS, arcs=ARCS, annotate=ANNOTATE, scale_radius=SCALESLEN, font_height=FONTHEIGHT, tick_length=TICKLEN, tick_width=TICK_W, tick_radius_pc=TICK_PC, tick_colour=MARKCOLOUR))
        cols_all = ColFramer(self, col_ratios=(10, 1))
        rows = RowFramer(cols_all, row_ratios=(4, 1), padpc=0.0, config=FrameConfig(padding=10))
        cols = ColFramer(rows, padpc=0.22, config=FrameConfig(padding=20))
        cols += VUDialMeter(cols, Channel.LEFT, visuals=style, config=FrameConfig(background=vubackground, outline=vuoutline))
        cols += VUDialMeter(cols, Channel.RIGHT, visuals=style, config=FrameConfig(background=vubackground, outline=vuoutline))
        metadata = RowFramer(rows, padpc=0.05, config=FrameConfig(outline=None))
        metadata += MetaText(metadata, key=MetadataKey.TRACK, visuals=TextStyle(justify='centre', colour='foreground'))
        metadata += MetaText(metadata, key=MetadataKey.ARTIST, visuals=TextStyle(justify='centre', colour='light'))
        cols_all += Frame(cols_all)
        self += VolumeSource(self)

class S4(Frame):

    def __init__(self, parent):
        Frame.__init__(self, parent, config=FrameConfig(theme='hifi', background=ScreenBackground))
        cols = ColFramer(self, col_ratios=(4, 7, 1), padpc=0.05, config=FrameConfig(padding=10))
        # image = RowFramer(cols, row_ratios=(4, 1), config=FrameConfig(outline=None))
        cols += MetaImages(cols, key=MetadataKey.ALBUM, visuals=ImageStyle(reflection=True), 
                           config=FrameConfig(margin=50, background=BackgroundStyle(colour='background', colour_opacity=1.0), 
                                              outline=OutlineStyle(width=0, softness=1.8, glow_intensity=0.2, glow_colour='foreground')))
        # image += Frame(image)
        rows = RowFramer(cols, row_ratios=(3, 1), padpc=0.05, config=FrameConfig(padding=5))
        rows += MetaDataFrame(rows)
        # bar_style = BarStyle(led_gap=0, peak_h=2, radius=3, tip=True, flip=False, effects=effects_style)
        #         spectrum_style = SpectrumStyle(barw_min=3, barsize_pc=1, barw_max=10, bar_style=bar_style)
        rows += SpectrumFrame(rows, channel='mono', visuals=SpectrumStyle(barsize_pc=1, bar_style=BarStyle(led_gap=0)))
        cols += Frame(cols)
        self += VolumeSource(self)

class S5(Frame):

    @property
    def title(self):
        return 'GLSL Shader Test - as a background'

    @property
    def type(self):
        return 'Test'

    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme='hifi', background=BackgroundStyle(colour='background', shader='milkdrop', edge_light=Edge)))
        SpectrumGlow = None
        SpectrumReact = None
        edge = EdgeLightStyle(enabled=True, intensity=0.7, width=0.2, softness=1.2, audio_reactivity=0.0)
        SpectrumBackground = BackgroundStyle(colour='background', ambient_glow=SpectrumGlow, edge_light=edge, texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.6))
        SimpleOutline = OutlineStyle(colour='mid', width=1, radius=10, opacity=1.0, glow_intensity=0.0, softness=0.0)
        cols = ColFramer(self, col_ratios=(4, 1), padpc=0.05, config=FrameConfig(padding=0))
        centre = RowFramer(cols, row_ratios=(1.5, 3, 1), padpc=0.0, config=FrameConfig(padding=0))
        metadata = RowFramer(centre, padpc=0.0)
        metadata += MetaText(metadata, key=MetadataKey.TRACK, visuals=TextStyle(justify='left', colour='foreground'))
        metadata += MetaText(metadata, key=MetadataKey.ARTIST, visuals=TextStyle(justify='left', colour='light'))
        reflection_style = ReflectionStyle(size=0.5, opacity=0.05)
        effects_style = BarEffects(reflection=reflection_style, threshold=0.6, scale=2.0, alpha=200, blur=1.5)
        bar_style = BarStyle(led_gap=0, peak_h=2, radius=3, tip=True, flip=False, effects=effects_style)
        spectrum_style = SpectrumStyle(barw_min=3, barsize_pc=1, barw_max=10, bar_style=bar_style)
        centre += SpectrumFrame(centre, 'mono', config=FrameConfig(padding=0), visuals=spectrum_style)
        centre += Frame(centre)
        cols += Frame(cols)
        self += VolumeSource(self)

class S6(Frame):

    def __init__(self, parent):
        Frame.__init__(self, parent, config=FrameConfig(theme='hifi', background=ScreenBackground))
        basepanel = BackgroundStyle(colour='background', colour_opacity=0.2, ambient_glow=None, texture_style=ImageStyle(opacity=0.0), texture_path='particles.jpg')
        baseoutline = OutlineStyle(colour='mid', width=0, radius=10, opacity=1.0, glow_intensity=0.2, softness=0.7)
        effects_style = BarEffects(reflection=None, threshold=0.6, scale=2.0, alpha=200, blur=1.5)
        left_bar_style = BarStyle(led_gap=2, peak_h=2, radius=3, tip=True, flip=False, effects=effects_style)
        right_bar_style = BarStyle(led_gap=2, peak_h=2, radius=3, tip=True, flip=True, effects=effects_style)
        spectrum_style_left = SpectrumStyle(barsize_pc=1.0, barw_min=3, barw_max=10,bar_style=left_bar_style)
        spectrum_style_right = SpectrumStyle(barsize_pc=1.0, barw_min=3, barw_max=10, bar_style=right_bar_style)
        cols = ColFramer(self, col_ratios=(1, 10, 1), padpc=0.1, config=FrameConfig(padding=10))
        vu_style = VUBarStyle(bar_style=BarStyle(orient='vert', flip=False, tip=True, led_h=10))
        vu_frame = ColFramer(cols, config=FrameConfig(padding=10, background=basepanel, outline=baseoutline))
        vu_frame += VUBar(vu_frame, 'left', visuals=vu_style)
        vu_frame += VUBar(vu_frame, 'right', visuals=vu_style)
        col2 = RowFramer(cols, row_ratios=(3, 0.3, 1), padpc=0.0, config=FrameConfig(padding=0))
        spectrum = RowFramer(col2, row_ratios=(1, 1), padpc=0.0, config=FrameConfig(padding=0, background=basepanel, outline=baseoutline))
        spectrum += SpectrumFrame(spectrum, channel='left', visuals=spectrum_style_left)
        spectrum += SpectrumFrame(spectrum, channel='right', visuals=spectrum_style_right)
        col2 += Frame(col2)
        col2 += MetaText(col2, key=MetadataKey.TRACK, config=FrameConfig(background=basepanel, outline=baseoutline), visuals=TextStyle(justify='centre', colour='foreground'))
        cols += Frame(cols)
        self += VolumeSource(self)

class S7(Frame):

    def __init__(self, parent):
        background = BackgroundStyle(colour='background', shader='balatro', edge_light=Edge)
        Frame.__init__(self, parent, config=FrameConfig(theme='hifi', background=ScreenBackground))
        cols = ColFramer(self, col_ratios=(10, 1), padpc=0.0, config=FrameConfig(padding=10))
        metadata = RowFramer(cols, row_ratios=(4, 2), padpc=0.2)
        metadata += MetaText(metadata, key=MetadataKey.TRACK, visuals=TextStyle(justify='left', colour='foreground'))
        metadata += MetaText(metadata, key=MetadataKey.ARTIST, visuals=TextStyle(justify='left', colour='light'))
  #      metadata += Frame(metadata)
#        cols += ShaderFrame(cols, shader='pinkball', visuals=ShaderStyle(colour='light'))
 #       cols += Frame(cols)
        cols += VolumeSource(cols)


class S8(Frame):
    """Horizontal VUs with full meta data"""
    @property
    def title(self): return 'Horizontal VUs with full meta data'
    @property
    def type(self): return 'Visualiser and metadata'

    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme='hifi', padding=0))

        BACK = BackgroundStyle(texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.5))
        cols = self.add_cols(ratios=(2, 3, 1.8), padpc=0.05, config=FrameConfig(outline=OutlineStyle(width=0, colour='light'), padding=0, background=BACK))

        cols += MetaImages(cols, key=MetadataKey.ALBUM, config=FrameConfig(background=None, outline=OutlineStyle(colour='light', width=5, opacity=1.0, radius=20)))
        cols += MetaDataFrame(cols, config=FrameConfig(background=None))
        cols += Diamondiser(cols, channel=Channel.MONO, config=FrameConfig(background=None))


class S9(Frame):
    """Base spectrum screen with artist background"""
    @property
    def title(self): return 'Base spectrum screen with artist background'
    @property
    def type(self): return 'Visualiser and metadata'

    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme='std', background=BackgroundStyle(colour='background', colour_opacity=0.0)))
        
        bg_art = BackgroundStyle(texture_path='artist', texture_style=ImageStyle(opacity=1.0))
        colframe = self.add_cols(config=FrameConfig(background=bg_art))
        
        colframe += StereoSpectrumFrame(colframe)
        colframe += MetaDataFrame(colframe, config=FrameConfig(background=None))


class S10(Frame):
    """Multi-column structured layout with spectrum and progress bars"""
    @property
    def title(self): return 'Structured Multi-Column Dashboard'
    @property
    def type(self): return 'Visualiser and metadata'

    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme='space', padding=5))

        colframe = self.add_cols(ratios=(1, 2, 1), padpc=0.1, config=FrameConfig(padding=10))

        row1 = colframe.add_rows(ratios=(5, 1))
        row1 += MetaImages(row1, key=MetadataKey.ALBUM, config=FrameConfig(outline=OutlineStyle(colour='light', width=5, opacity=0.8, radius=10)))
        row1 += MetaText(row1, key=MetadataKey.ALBUM, visuals=TextStyle(justify=('centre', 'middle'), colour='mid'))

        row2 = colframe.add_rows(ratios=(5, 0.3, 1), padpc=0.0)
        spec_style = SpectrumStyle(barw_min=3, barsize_pc=1, bar_style=BarStyle(led_gap=5, peak_h=3, radius=4, tip=True))
        row2 += SpectrumFrame(row2, channel=Channel.MONO, visuals=spec_style)
        row2 += PlayProgressFrame(row2)
        row2 += MetaText(row2, key=MetadataKey.TRACK, visuals=TextStyle(justify=('centre', 'middle')))

        row3 = colframe.add_rows(ratios=(5, 1), padpc=0.0)
        row3 += MetaImages(row3, key=MetadataKey.ARTIST, config=FrameConfig(outline=OutlineStyle(colour='light', width=5, opacity=0.8, radius=10)))
        row3 += MetaText(row3, key=MetadataKey.ARTIST, visuals=TextStyle(justify=('centre', 'middle'), colour='mid'))


class S11(Frame):
    """Atmospheric particle background with offset album art and spectrum"""
    def __init__(self, parent):
        bg = BackgroundStyle(colour='background', colour_opacity=0.0)
        super().__init__(parent, config=FrameConfig(background=bg, theme='tea'))

        back = BackgroundStyle(colour='background', colour_opacity=0.0)
        cols = self.add_cols(ratios=(1, 2), config=FrameConfig(padding=5))
        
        cols += MetaImages(cols, key=MetadataKey.ALBUM, config=FrameConfig(outline=OutlineStyle(colour='mid', width=3, radius=10), padding=10, background=BackgroundStyle(colour_opacity=0.0)))
        
        rows = cols.add_rows(ratios=(3, 1), padpc=0.0)
        rows += MetaDataFrame(rows, config=FrameConfig(background=back))
        
        spec_style = SpectrumStyle(barsize_pc=4, bar_style=BarStyle(led_gap=0))
        rows += SpectrumFrame(cols, channel=Channel.MONO, visuals=spec_style, config=FrameConfig(background=back))


class S12(Frame):
    """Analogue VU Meters paired with metadata card"""
    @property
    def title(self): return 'Analogue VU Meters, Roon Album Art, Metadata and progress bar'
    @property
    def type(self): return 'Test'

    def __init__(self, platform):
        back = BackgroundStyle(texture_path='carbonfibre.jpg', texture_style=ImageStyle(opacity=1.0))
        super().__init__(platform, config=FrameConfig(background=back, theme='meter1', padding=30))

        ENDSTOPS = (3 * PI / 4, 5 * PI / 4)
        PIVOT = -0.5
        OUTLINE = OutlineStyle(colour='foreground', width=5, opacity=1.0, radius=10)
        BACK = BackgroundStyle(colour='dark', colour_opacity=0.04, ambient_glow=True)

        cols = self.add_cols(padpc=0.05)
        meter_style = VUMeterStyle(pivot=PIVOT, scale=VUMeterScale(arcs={}), endstops=ENDSTOPS, needle=VUNeedleStyle())

        cols += VUDialMeter(cols, channel=Channel.LEFT, visuals=meter_style, config=FrameConfig(square=False, outline=OUTLINE, background=BACK))
        cols += MetaDataFrame(cols, config=FrameConfig(padding=0, background=None))
        cols += VUDialMeter(cols, channel=Channel.RIGHT, visuals=meter_style, config=FrameConfig(square=False, outline=OUTLINE, background=BACK))
