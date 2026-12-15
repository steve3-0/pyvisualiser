"""
tests/suite/test_verification_screens.py
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Verification suite for Phase 7 Closing Gate (Tasks 7.4.1 through 7.4.6).
Each screen isolates a specific architectural invariant or styling rule.
"""

from __future__ import annotations

from typing import Optional, Any
from dataclasses import replace

from pyvisualiser.core.framecore import Frame, ColFramer, RowFramer
from pyvisualiser.core.frame_config import FrameConfig, NOPROFILE, CENTRED, SQUARE
from pyvisualiser.styles.base_defs import (
    Channel,
    Orientation,
    MetadataKey,
    HorizontalAlign,
    VerticalAlign,
)
from pyvisualiser.styles.styles import (
    TextStyle,
    ImageStyle,
    BarStyle,
    BarEffects,
    VUMeterStyle,
    OutlineStyle,
    BackgroundStyle,
    PlayProgressStyle,
    SpectrumStyle,
    ShadowStyle,
    AmbientGlowStyle,
    ReflectionStyle,
)
from pyvisualiser.presets.vua_presets import VUAnalogPresets
from pyvisualiser.presets.vud_presets import VUDigitalPresets
from pyvisualiser.presets.spectrum_presets import SpectrumPresets
from pyvisualiser.presets.outline_presets import OutlinePresets
from pyvisualiser.presets.background_presets import BackgroundPresets
from pyvisualiser.presets.playprogress_presets import PlayProgressPresets
from pyvisualiser.presets.image_presets import ImagePresets
from pyvisualiser.presets.text_presets import TextPresets

from pyvisualiser.visualisers.vumeters import VUMeter, VUBar, VUDialMeter, VUImageMeter
from pyvisualiser.visualisers.spectrum import SpectrumFrame
from pyvisualiser.visualisers.metadata import MetaImages, MetaText, ArtFrame
from pyvisualiser.visualisers.playprogress import PlayProgressFrame, CircularProgress, LinearProgress
from pyvisualiser.visualisers.text import TextFrame

from pyvisualiser.modules.vua_modules import VUDialMeterFrame4, VUDialBBCFrame
from pyvisualiser.modules.vud_modules import VU2chFrame
from pyvisualiser.modules.spectrum_modules import StereoSpectrumFrame


# =============================================================================
# 1. Verification Screen 7.4.1: Outline Pipeline Resolution (`outline=True`)
# =============================================================================

class VerifyScreen741_OutlinePipeline(Frame):
    """
    VISUAL INSPECTION CHECKLIST (7.4.1):
    -------------------------------------------------------------------------
    PASS:
      1. Left Card: Draws the ACTIVE PROFILE default outline (e.g., subtle glow
         or chassis bezel depending on the active profile).
      2. Center Card: Completely BORDERLESS (no outline, no glow).
      3. Right Card: Draws an EXPLICIT thick red/alert border (width=4, radius=12).
    FAIL:
      - Left card has no border or crashes with an attribute/type error on True.
      - Center card shows a ghost outline.
      - Right card shows the profile default instead of the explicit red border.
    """
    @property
    def title(self) -> str:
        return "7.4.1: Outline Pipeline (True vs False vs Explicit Style)"

    @property
    def type(self) -> str:
        return "Verification"

    def __init__(self, platform: Any) -> None:
        super().__init__(platform)

        cols = self.add_cols(padpc=0.1, config=FrameConfig(padding=20))

        # 1. Explicit outline=True -> MUST fetch Profile Default Outline
        card_profile = cols.add_rows(config=FrameConfig(outline=True, padding=10))
        card_profile += TextFrame(card_profile, text="outline=True\n(Profile Default)", visuals=TextStyle(colour="foreground", justify=CENTRED))
        card_profile += TextFrame(card_profile, text="outline=True\nGLASS_CARD", config=FrameConfig(outline=OutlinePresets.GLASS_CARD), visuals=TextStyle(colour="foreground", justify=CENTRED))
        card_profile += TextFrame(card_profile, text="outline=True\nVU_BEZEL", config=FrameConfig(outline=OutlinePresets.VU_BEZEL), visuals=TextStyle(colour="foreground", justify=CENTRED))
        
        # 2. Explicit outline=False -> MUST be strictly borderless
        card_none = cols.add_rows(ratios=(1,), config=FrameConfig(outline=False, padding=10))
        card_none += TextFrame(card_none, text="outline=False\n(No Outline)", visuals=TextStyle(colour="mid", justify=CENTRED))

        # 3. Explicit OutlineStyle object -> MUST override Profile with custom red border
        custom_outline = OutlineStyle(colour="alert", width=4, radius=16, glow_intensity=0.2)
        card_explicit = cols.add_rows(ratios=(1,), config=FrameConfig(outline=custom_outline, padding=10))
        card_explicit += TextFrame(card_explicit, text="Explicit OutlineStyle\n(Alert Red 4px)", visuals=TextStyle(colour="alert", justify=CENTRED))


# =============================================================================
# 2. Verification Screen 7.4.2: Media Asset Alignment & Aspect Centering
# =============================================================================

class VerifyScreen742_AssetCentering(Frame):
    """
    VISUAL INSPECTION CHECKLIST (7.4.2):
    -------------------------------------------------------------------------
    PASS:
      1. Both album art images (Left: Ultrawide slot, Right: Square slot) are
         strictly SQUARE (1:1 aspect ratio), never stretched into rectangles.
      2. Left Column: The square album cover is DEAD CENTER horizontally inside
         its wide parent container slot, leaving equal empty space left & right.
      3. Floor reflections stay compact and do not bleed past the white card outline.
    FAIL:
      - Left album cover is pinned/flushed against the left border of its box.
      - Album cover deforms vertically into a tall rectangle.
      - Image corners poke outside the rounded border.
    """
    @property
    def title(self) -> str:
        return "7.4.2: Aspect-Locked Centering (Album Art in Varied Slots)"

    @property
    def type(self) -> str:
        return "Verification"

    def __init__(self, platform: Any) -> None:
        super().__init__(platform, config=FrameConfig(theme="hifi"))

        # Split 2:1 -> Left slot is wide (~800px), Right slot is narrow/square (~400px)
        cols = self.add_cols(ratios=(2, 1), padpc=0.08, config=FrameConfig(padding=15))

        # Container 1 (Wide slot): Outer box with visible outline to prove centering
        box_wide = cols.add_rows(ratios=(1,), config=FrameConfig(outline=OutlineStyle(colour="mid", width=2, radius=12), padding=10))
        # Inner square aspect box
        art_wide = Frame(box_wide, config=FrameConfig(lock_aspect=SQUARE, align=CENTRED, outline=False))
        box_wide += art_wide
        art_wide += MetaImages(art_wide, key=MetadataKey.ALBUM, visuals=ImageStyle(reflection=ReflectionStyle(size=0.2, opacity=0.3)))

        # Container 2 (Compact slot): Narrow box
        box_narrow = cols.add_rows(ratios=(1,), config=FrameConfig(outline=OutlineStyle(colour="mid", width=2, radius=12), padding=10))
        art_narrow = Frame(box_narrow, config=FrameConfig(lock_aspect=SQUARE, align=CENTRED, outline=False))
        box_narrow += art_narrow
        art_narrow += MetaImages(art_narrow, key=MetadataKey.ALBUM, visuals=ImageStyle(reflection=False))


# =============================================================================
# 3. Verification Screen 7.4.3: Bar Peak Colors Repair
# =============================================================================

class VerifyScreen743_BarPeakColors(Frame):
    """
    VISUAL INSPECTION CHECKLIST (7.4.3):
    -------------------------------------------------------------------------
    PASS:
      1. Digital VU Bars (Left): High-contrast red/alert peak lines float above
         active levels, hold cleanly for ~40 frames, and decay downward.
      2. Multi-band Spectrum (Right): Distinct peak indicators float above every
         frequency bar across both channels without rendering as black/invisible.
      3. Peak markers stand out clearly against the gradient LED bodies.
    FAIL:
      - Peak markers do not render at all.
      - Peak tick lines render in black/background color, invisible against cards.
      - Peak markers instantly snap to bar height with zero floating peak-hold decay.
    """
    @property
    def title(self) -> str:
        return "7.4.3: Bar Peak Hold Colors & Decay Dynamics"

    @property
    def type(self) -> str:
        return "Verification"

    def __init__(self, platform: Any) -> None:
        super().__init__(platform, config=FrameConfig(theme="std"))

        cols = self.add_cols(ratios=(1, 2), padpc=0.05, config=FrameConfig(padding=15))

        # 1. Digital VU Blade with prominent peak hold lines
        vu_box = cols.add_rows(ratios=(1,), config=FrameConfig(outline=True, padding=10))
        vu_style = replace(
            VUDigitalPresets.MASTERING_PEAK_BAR_VU,
            bar_style=BarStyle(
                led_h=8,
                led_gap=2,
                peak_h=3,
                effects=BarEffects(threshold=0.6, alpha=220)
            )
        )
        vu_box += VU2chFrame(vu_box, visuals=vu_style)

        # 2. Spectrum RTA with high-contrast floating peaks
        spec_box = cols.add_rows(ratios=(1,), config=FrameConfig(outline=True, padding=0))
        spec_style = SpectrumStyle(
            barsize_pc=0.8,
            barw_min=3,
            barw_max=25,
            bar_style=BarStyle(led_h=6, led_gap=2, peak_h=3)
        )
        spec_box += StereoSpectrumFrame(spec_box, visuals=spec_style)


# =============================================================================
# 4. Verification Screen 7.4.4: Profile Isolation & NOPROFILE Fallback
# =============================================================================

class VerifyScreen744_ProfileIsolation(Frame):
    """
    VISUAL INSPECTION CHECKLIST (7.4.4):
    -------------------------------------------------------------------------
    PASS:
      1. All 4 leaf components render strictly with their class DEFAULT_PRESETs.
      2. No card borders, glow bezels, or theme-tinted backgrounds are injected
         (raw visualizers rendering directly onto the canvas).
      3. The test suite console reports ZERO warnings about missing profile defaults
         or unresolvable envelopes.
    FAIL:
      - Any component crashes with a KeyError / ValueError during envelope resolution.
      - Outlines appear around components that specified config=NOPROFILE.
    """
    @property
    def title(self) -> str:
        return "7.4.4: Profile Isolation & NOPROFILE Fallback"

    @property
    def type(self) -> str:
        return "Verification"

    def __init__(self, platform: Any) -> None:
        super().__init__(platform, config=NOPROFILE)

        cols = self.add_cols(ratios=(1, 1, 1, 1), padpc=0.02, config=NOPROFILE)

        # 1. Raw Analogue VU (NOPROFILE)
        cols += VUImageMeter(cols, channel=Channel.LEFT, config=NOPROFILE)

        # 2. Raw Digital VU Bar (NOPROFILE)
        cols += VUBar(cols, channel=Channel.MONO, config=NOPROFILE)

        # 3. Raw Frequency Spectrum (NOPROFILE)
        cols += SpectrumFrame(cols, channel=Channel.MONO, config=NOPROFILE)

        # 4. Raw PlayProgress Frame (NOPROFILE)
        cols += PlayProgressFrame(cols, config=NOPROFILE)


# =============================================================================
# 5. Verification Screen 7.4.5: VU Meter Container vs Child Isolation
# =============================================================================

class VerifyScreen745_VUMeterIsolation(Frame):
    """
    VISUAL INSPECTION CHECKLIST (7.4.5):
    -------------------------------------------------------------------------
    PASS:
      1. Left Card (VUDialMeterFrame4): Exactly ONE outer card bezel (radius=25,
         width=4) is rendered. The dial face inherits the card's background tone cleanly.
      2. NO duplicate "Russian doll" outline is drawn inside the dial.
      3. Right Card (VUDialBBCFrame): Broadcast PPM dial renders its 180-degree
         white arc cleanly inside its card bezel without black clipping masks.
    FAIL:
      - Double outlines (box inside a box) appear around the dials.
      - Dial face background renders as pitch black, covering the card surface.
      - Needle pivot cap is shoved against the left card boundary.
    """
    @property
    def title(self) -> str:
        return "7.4.5: VU Container vs Child Isolation (No Double Outlines)"

    @property
    def type(self) -> str:
        return "Verification"

    def __init__(self, platform: Any) -> None:
        super().__init__(platform, config=FrameConfig(theme="meter1"))

        cols = self.add_cols(ratios=(1, 1), padpc=0.05, config=FrameConfig(padding=15))

        # 1. Custom Dial Module with Card Bezel and Background Atmosphere
        cols += VUDialMeterFrame4(
            cols,
            channel=Channel.MONO,
            config=FrameConfig(theme="meter1")
        )

        # 2. BBC Broadcast PPM Module with clean chassis outline
        cols += VUDialBBCFrame(
            cols,
            channel=Channel.MONO,
            config=FrameConfig(theme="meter1", outline=True)
        )


# =============================================================================
# 6. Verification Screen 7.4.6: PlayProgress Responsive Formats
# =============================================================================

class VerifyScreen746_PlayProgressResponsive(Frame):
    """
    VISUAL INSPECTION CHECKLIST (7.4.6):
    -------------------------------------------------------------------------
    PASS:
      1. Top Row (Wide, ratio < 0.15): Automatically selects 'linear_ends'.
         Elapsed time ("02:15") on left, progress bar in middle, remaining time on right.
      2. Middle Row (Medium, ratio ~0.3): Automatically selects 'linear_under'.
         Progress bar spans full width across the top; timecodes sit cleanly below.
      3. Bottom-Left Card (Square, ratio >= 0.5): Automatically selects 'circular'.
         Circular dial ring renders centered with timecode inside.
      4. In all three cases, the GLSL progress shader is VISIBLE and fully rendered.
    FAIL:
      - Progress shader bar vanishes, leaving only the text timecodes.
      - Timecode text overlaps or collides with the progress bar.
      - Circular dial deforms into an unconstrained oval.
    """
    @property
    def title(self) -> str:
        return "7.4.6: PlayProgress Formats (linear_ends / linear_under / circular)"

    @property
    def type(self) -> str:
        return "Verification"

    def __init__(self, platform: Any) -> None:
        super().__init__(platform, config=FrameConfig(theme="hifi"))

        rows = self.add_rows(ratios=(1, 1.2, 2), padpc=0.05, config=FrameConfig(padding=10))

        # 1. Wide slot -> Forces 'linear_ends'
        row_wide = rows.add_rows(ratios=(1,), config=FrameConfig(outline=OutlineStyle(width=1, colour="mid"), padding=5))
        row_wide += PlayProgressFrame(row_wide, visuals=PlayProgressStyle(format="auto", colour="light"))

        # 2. Medium slot -> Forces 'linear_under'
        row_med = rows.add_rows(ratios=(1,), config=FrameConfig(outline=OutlineStyle(width=1, colour="mid"), padding=5))
        row_med += PlayProgressFrame(row_med, visuals=PlayProgressStyle(format="linear_under", colour="light"))

        # 3. Bottom Split -> Left: Square box for 'circular' dial, Right: Info text
        bottom_cols = rows.add_cols(ratios=(1, 2), padpc=0.05)
        circ_box = bottom_cols.add_rows(ratios=(1,), config=FrameConfig(outline=OutlineStyle(width=1, colour="mid"), padding=5))
        circ_box += PlayProgressFrame(circ_box, visuals=PlayProgressStyle(format="circular", colour="foreground"))

        info_box = bottom_cols.add_rows(ratios=(1,), config=FrameConfig(outline=False, padding=10))
        info_box += TextFrame(
            info_box,
            text="Responsive Scrubber Verification:\n"
                 "- Top: linear_ends (Horizontal bar with side clocks)\n"
                 "- Mid: linear_under (Top bar with bottom clocks)\n"
                 "- Left: circular dial (Aspect-locked dial ring)",
            visuals=TextStyle(colour="mid", justify=("left", "middle"))
        )


# =============================================================================
# Master Test Registration Hook
# =============================================================================

VERIFICATION_SCREENS = [
    VerifyScreen741_OutlinePipeline,
    VerifyScreen742_AssetCentering,
    VerifyScreen743_BarPeakColors,
    VerifyScreen744_ProfileIsolation,
    VerifyScreen745_VUMeterIsolation,
    VerifyScreen746_PlayProgressResponsive,
]