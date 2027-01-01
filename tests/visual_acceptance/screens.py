"""Independent, deterministic visual acceptance screens for pyvisualiser.

These screens intentionally avoid Roon, artwork downloads and live audio. The
runner supplies a synthetic audio/media platform while retaining the real GL
renderer and the production ScreenController.
"""

from pyvisualiser.core.framecore import Frame
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.styles.base_defs import Channel, MetadataKey
from pyvisualiser.styles.styles import (
    BackgroundStyle, OutlineStyle, TextStyle, BarStyle, BarEffects, ImageStyle, PlayProgressStyle, ShaderStyle,
    VUMeterStyle, VUNeedleStyle, VUBarStyle, SpectrumStyle, OscillogrammeStyle,
    AmbientGlowStyle, VignetteStyle, NoiseStyle,
)
from pyvisualiser.visualisers.text import TextFrame
from pyvisualiser.visualisers.vumeters import VUDialMeter, VUBar
from pyvisualiser.visualisers.spectrum import SpectrumFrame
from pyvisualiser.visualisers.oscillogramme import OscilogrammeBar
from pyvisualiser.visualisers.playprogress import PlayProgressFrame
from pyvisualiser.visualisers.metadata import MetaImages
from pyvisualiser.visualisers.glvisualisers import ShaderFrame


class AcceptanceScreen(Frame):
    """Base class: a stable human-readable title is mandatory for every test."""
    acceptance_id = "VA-00"

    @property
    def title(self):
        return f"{self.acceptance_id} | {type(self).__name__}"

    @property
    def type(self):
        return "Visual Acceptance"


class VA01GeometryScreen(AcceptanceScreen):
    acceptance_id = "VA-01"
    @property
    def title(self): return "VA-01 | Geometry, alignment, spacing and clipping"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        sections = self.add_rows(ratios=(2, 1), padpc=0.03, config=FrameConfig(padding=4))
        cols = sections.add_cols(ratios=(1, 1, 1), padpc=0.06, config=FrameConfig(padding=8))
        for label, align in (("TOP LEFT", ("left", "top")), ("CENTRE", ("centre", "middle")), ("BOTTOM RIGHT", ("right", "bottom"))):
            cols += TextFrame(cols, text=label, config=FrameConfig(padding=12, outline=OutlineStyle(colour="alert", width=2)), visuals=TextStyle(justify=align, colour="foreground"))
        sections += TextFrame(sections, text="INSET / PADDING / FULL WIDTH BASELINE", config=FrameConfig(margin=12, padding=24, outline=OutlineStyle(colour="mid", width=2)), visuals=TextStyle(colour="light"))


class VA02TypographyScreen(AcceptanceScreen):
    acceptance_id = "VA-02"
    @property
    def title(self): return "VA-02 | Typography, hierarchy, wrapping and long strings"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        rows = self.add_rows(ratios=(1, 1, 1, 1), padpc=0.015, config=FrameConfig(padding=4))
        for label, size in (("DISPLAY 48", 48), ("TITLE 32", 32), ("BODY 22", 22), ("A deliberately long track title that should remain within its allocated area", 18)):
            rows += TextFrame(rows, text=label, visuals=TextStyle(font_size=size, colour="foreground", wrap=False), config=FrameConfig(padding=4, outline=OutlineStyle(colour="mid", width=1)))


class VA03ColourPaletteScreen(AcceptanceScreen):
    acceptance_id = "VA-03"
    @property
    def title(self): return "VA-03 | Palette tokens, contrast and colour consistency"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=10, background=BackgroundStyle(colour="background")))
        cols = self.add_cols(ratios=(1, 1, 1, 1, 1), padpc=0.02, config=FrameConfig(padding=6))
        for token in ("foreground", "light", "mid", "dark", "alert"):
            cols += TextFrame(cols, text=token.upper(), visuals=TextStyle(colour=token), config=FrameConfig(background=BackgroundStyle(colour="dark", colour_opacity=0.35), outline=OutlineStyle(colour=token, width=2), padding=8))


class VA04BackgroundsScreen(AcceptanceScreen):
    acceptance_id = "VA-04"
    @property
    def title(self): return "VA-04 | Background layers, vignette, noise and ambient light"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        cols = self.add_cols(ratios=(1, 1, 1), padpc=0.025, config=FrameConfig(padding=8))
        variants = (
            BackgroundStyle(colour="dark", colour_opacity=1.0),
            BackgroundStyle(colour="dark", colour_opacity=0.9, vignette=VignetteStyle(strength=0.75, radius=0.72, softness=0.5)),
            BackgroundStyle(colour="dark", colour_opacity=0.9, noise=NoiseStyle(strength=0.035, speed=0.0), ambient_glow=AmbientGlowStyle(colour="mid", radius=0.35, softness=0.4, opacity=0.35)),
        )
        for i, bg in enumerate(variants, 1):
            cols += TextFrame(cols, text=f"BACKGROUND {i}", config=FrameConfig(background=bg, outline=OutlineStyle(colour="mid", width=1), padding=10), visuals=TextStyle(colour="foreground"))


class VA05OutlineAndGlowScreen(AcceptanceScreen):
    acceptance_id = "VA-05"
    @property
    def title(self): return "VA-05 | Outline radius, softness, glow and clipping"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=14, background=BackgroundStyle(colour="background")))
        cols = self.add_cols(ratios=(1, 1, 1, 1), padpc=0.025, config=FrameConfig(padding=12))
        for i, outline in enumerate((
            OutlineStyle(colour="light", width=1, radius=0),
            OutlineStyle(colour="mid", width=3, radius=8),
            OutlineStyle(colour="foreground", width=4, radius=18, glow_intensity=0.4, softness=1.0),
            OutlineStyle(colour="alert", width=5, radius=30, glow_intensity=0.8, softness=2.0),
        ), 1):
            cols += TextFrame(cols, text=f"STYLE {i}", config=FrameConfig(outline=outline, padding=10), visuals=TextStyle(colour="foreground"))


class VA06AnalogueMetersScreen(AcceptanceScreen):
    acceptance_id = "VA-06"
    @property
    def title(self): return "VA-06 | Analogue VU meter scales, needles and stereo symmetry"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=8, background=BackgroundStyle(colour="background")))
        cols = self.add_cols(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=6))
        meter_style = VUMeterStyle(needle=VUNeedleStyle(colour="foreground", width=3, length=0.82, tip_glow=True, shadow=True), show_peak=True)
        cols += VUDialMeter(cols, Channel.LEFT, visuals=meter_style, config=FrameConfig(padding=4))
        cols += VUDialMeter(cols, Channel.RIGHT, visuals=meter_style, config=FrameConfig(padding=4))


class VA07DigitalMetersScreen(AcceptanceScreen):
    acceptance_id = "VA-07"
    @property
    def title(self): return "VA-07 | Digital VU bars, stereo channels and peak hold"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        rows = self.add_rows(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=8))
        horizontal = VUBarStyle(bar_style=BarStyle(orient="horz", led_h=8, led_gap=3, peak_h=2, tip=True))
        vertical = VUBarStyle(bar_style=BarStyle(orient="vert", led_h=8, led_gap=3, peak_h=2, flip=True, effects=BarEffects(threshold=0.65, scale=1.5, blur=0.8, alpha=170)))
        rows += VUBar(rows, Channel.LEFT, visuals=horizontal, config=FrameConfig(padding=4))
        rows += VUBar(rows, Channel.RIGHT, visuals=vertical, config=FrameConfig(padding=4))


class VA08SpectrumScreen(AcceptanceScreen):
    acceptance_id = "VA-08"
    @property
    def title(self): return "VA-08 | FFT spectrum, stereo separation and frequency distribution"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=10, background=BackgroundStyle(colour="background")))
        rows = self.add_rows(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=8))
        style = SpectrumStyle(barsize_pc=0.65, barw_min=2, barw_max=12, bar_style=BarStyle(led_h=5, led_gap=2, peak_h=2, tip=True))
        rows += SpectrumFrame(rows, Channel.LEFT, visuals=style, config=FrameConfig(padding=4))
        rows += SpectrumFrame(rows, Channel.RIGHT, visuals=style, config=FrameConfig(padding=4))


class VA09WaveformScreen(AcceptanceScreen):
    acceptance_id = "VA-09"
    @property
    def title(self): return "VA-09 | Time-domain waveform, channel alignment and decay"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=10, background=BackgroundStyle(colour="background")))
        rows = self.add_rows(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=8))
        style = OscillogrammeStyle(barsize_pc=0.35, barw_min=2, barw_max=8, resolution=1024, amp_scale=0.8, bar_style=BarStyle(led_gap=2, led_h=5, tip=True))
        rows += OscilogrammeBar(rows, Channel.LEFT, visuals=style, config=FrameConfig(padding=4))
        rows += OscilogrammeBar(rows, Channel.RIGHT, visuals=style, config=FrameConfig(padding=4))


class VA10MetadataLayoutScreen(AcceptanceScreen):
    acceptance_id = "VA-10"
    @property
    def title(self): return "VA-10 | Metadata hierarchy, long names and missing artwork fallback"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        rows = self.add_rows(ratios=(1, 1, 1, 1), padpc=0.02, config=FrameConfig(padding=6))
        rows += TextFrame(rows, text="A VERY LONG TRACK TITLE — THE QUIETEST PASSAGE", visuals=TextStyle(font_size=26, colour="foreground"), config=FrameConfig(outline=OutlineStyle(colour="mid", width=1), padding=6))
        rows += TextFrame(rows, text="Artist Name / Ensemble", visuals=TextStyle(font_size=22, colour="light"), config=FrameConfig(padding=6))
        rows += TextFrame(rows, text="Album title • 2026 • FLAC 24-bit / 96 kHz", visuals=TextStyle(font_size=18, colour="mid"), config=FrameConfig(padding=6))
        rows += TextFrame(rows, text="NO ARTWORK / EMPTY METADATA FALLBACK", visuals=TextStyle(font_size=16, colour="alert"), config=FrameConfig(padding=6, outline=OutlineStyle(colour="alert", width=1)))


class VA11CompositeScreen(AcceptanceScreen):
    acceptance_id = "VA-11"
    @property
    def title(self): return "VA-11 | Composite layout: artwork zone, meters, spectrum and metadata"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=10, background=BackgroundStyle(colour="background")))
        cols = self.add_cols(ratios=(2, 3, 2), padpc=0.025, config=FrameConfig(padding=6))
        cols += TextFrame(cols, text="ARTWORK\nPLACEHOLDER", visuals=TextStyle(colour="light", justify=("centre", "middle")), config=FrameConfig(background=BackgroundStyle(colour="dark"), outline=OutlineStyle(colour="mid", width=2), padding=8))
        centre = cols.add_rows(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=4))
        centre += TextFrame(centre, text="TRACK / ARTIST / ALBUM", visuals=TextStyle(colour="foreground"), config=FrameConfig(padding=4))
        centre += SpectrumFrame(centre, Channel.MONO, visuals=SpectrumStyle(barw_min=2, barw_max=10), config=FrameConfig(padding=4))
        meters = cols.add_rows(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=4))
        meters += VUBar(meters, Channel.LEFT, config=FrameConfig(padding=4))
        meters += VUBar(meters, Channel.RIGHT, config=FrameConfig(padding=4))


class VA12StressAndBoundaryScreen(AcceptanceScreen):
    acceptance_id = "VA-12"
    @property
    def title(self): return "VA-12 | Boundary conditions, long labels and edge-safe layout"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=0, background=BackgroundStyle(colour="background")))
        self += TextFrame(self, text="TOP-LEFT EDGE", config=FrameConfig(scalers=(0.28, 0.22), align=("left", "top"), outline=OutlineStyle(colour="alert", width=2), padding=2), visuals=TextStyle(font_size=16, colour="foreground"))
        self += TextFrame(self, text="BOTTOM-RIGHT EDGE", config=FrameConfig(scalers=(0.32, 0.22), align=("right", "bottom"), outline=OutlineStyle(colour="alert", width=2), padding=2), visuals=TextStyle(font_size=16, colour="foreground"))
        self += TextFrame(self, text="1280 × 400 — CHECK ALL FOUR EDGES", config=FrameConfig(scalers=(0.7, 0.2), align=("centre", "middle")), visuals=TextStyle(font_size=24, colour="light"))


class VA13ProgressScreen(AcceptanceScreen):
    acceptance_id = "VA-13"
    @property
    def title(self): return "VA-13 | Playback progress, elapsed and remaining time"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        rows = self.add_rows(ratios=(1, 1), padpc=0.04, config=FrameConfig(padding=8))
        rows += PlayProgressFrame(rows, visuals=PlayProgressStyle(format="linear_ends", colour="foreground", thickness_pc=0.25), config=FrameConfig(padding=4))
        rows += PlayProgressFrame(rows, visuals=PlayProgressStyle(format="linear_under", colour="light", thickness_pc=0.35), config=FrameConfig(padding=4))


class VA14ArtworkFallbackScreen(AcceptanceScreen):
    acceptance_id = "VA-14"
    @property
    def title(self): return "VA-14 | Artwork fallback, image scaling and crop behaviour"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=12, background=BackgroundStyle(colour="background")))
        cols = self.add_cols(ratios=(1, 1), padpc=0.05, config=FrameConfig(padding=8))
        cols += MetaImages(cols, key=MetadataKey.ALBUM, visuals=ImageStyle(opacity=1.0), config=FrameConfig(padding=8, outline=OutlineStyle(colour="mid", width=1)))
        cols += TextFrame(cols, text="NO ALBUM ART\nDEFAULT FALLBACK", visuals=TextStyle(colour="light"), config=FrameConfig(outline=OutlineStyle(colour="mid", width=1), padding=8))


class VA15ShaderScreen(AcceptanceScreen):
    acceptance_id = "VA-15"
    @property
    def title(self): return "VA-15 | GLSL shader compilation, uniforms and compositing"
    def __init__(self, platform):
        super().__init__(platform, config=FrameConfig(theme="hifi", padding=8, background=BackgroundStyle(colour="background")))
        self += ShaderFrame(self, shader="liquidorb", visuals=ShaderStyle(colour="mid", speed_multiplier=0.35, fold_offset=0.5), config=FrameConfig(padding=8))
        self += TextFrame(self, text="LIQUID ORB SHADER — VERIFY MOTION, COLOUR AND EDGE BEHAVIOUR", visuals=TextStyle(colour="foreground"), config=FrameConfig(scalers=(1.0, 0.12), align=("centre", "bottom"), padding=4))


VISUAL_ACCEPTANCE_SCREENS = (
    VA01GeometryScreen,
    VA02TypographyScreen,
    VA03ColourPaletteScreen,
    VA04BackgroundsScreen,
    VA05OutlineAndGlowScreen,
    VA06AnalogueMetersScreen,
    VA07DigitalMetersScreen,
    VA08SpectrumScreen,
    VA09WaveformScreen,
    VA10MetadataLayoutScreen,
    VA11CompositeScreen,
    VA12StressAndBoundaryScreen,
    VA13ProgressScreen,
    VA14ArtworkFallbackScreen,
    VA15ShaderScreen,
)
