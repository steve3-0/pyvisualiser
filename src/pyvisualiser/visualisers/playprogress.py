#!/usr/bin/env python
"""
 Visualiser classes for MetaData
    - album/track/artist 
    - source
    - volume
    - data rate

 Part of pyvisualiser

 v1.0 Baloothebear4 Apr 2026
   - refactored from frames.py
   -added source & volume classes
   
"""

from collections.abc import Callable
from typing import Optional, Union, Tuple, Dict, Any
from dataclasses import replace

from    pyvisualiser.core.framecore  import Frame, RowFramer, ColFramer, get_asset_path, Smoother
from    pyvisualiser.core.components import Line, Box, Image, Text
from    pyvisualiser.visualisers.glvisualisers import ShaderFrame
from    pyvisualiser.visualisers.text import TextFrame
from    pyvisualiser.core.frame_config import FrameConfig, CENTRED, FullScale, PI, SQUARE
from    pyvisualiser.styles.styles import TextStyle, PlayProgressStyle, ImageStyle, BarStyle, ShaderStyle
# from    pyvisualiser.styles.profiles import ProfileManager
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.snapshots import MediaSnapshot
from pyvisualiser.presets.playprogress_presets import *


""" Play progress indicators frame for displaying elapsed and remaining time with a visual progress bar."""


MAX_WIDTH_TEXT = "22:22"

class TimecodeMixin:
    """Mixin providing formatted elapsed, remaining, and duration timecodes."""

    @staticmethod
    def _format_seconds(seconds: float) -> str:
        total_seconds = max(0, int(seconds))
        minutes, secs = divmod(total_seconds, 60)
        return f"{minutes:2d}:{secs:02d}"

    def _resolve_platform(self, platform: Optional[Any] = None) -> Any:
        return platform if platform is not None else getattr(self, "platform", None)

    def _update_elapsed(self, platform: Optional[Any] = None, audio = None, media = None) -> str:
        # print("TimecodeMixin",audio, media)
        if media is not None:
            elapsed = media.elapsed
        else:
            print("TimecodeMixin > WARNING: audio is None",audio)

        return f"{self._format_seconds(elapsed)}"

    def _update_remaining(self, platform: Optional[Any] = None, audio = None, media = None) -> str:
        if media is not None:
            duration = media.duration
            elapsed = media.elapsed
        else:
            print("TimecodeMixin > WARNING: audio is None",audio)
        return f"{self._format_seconds(duration - elapsed)}"

    def _update_duration(self, platform: Optional[Any] = None, audio = None, media = None) -> str:
        if media is not None:
            duration = media.duration
        else:
            print("TimecodeMixin > WARNING: audio is None",audio)
        return f"{self._format_seconds(duration)}"


class CircularProgress(TimecodeMixin,Frame):
    """Circular progress dial with centered timecode readout."""
    @property
    def title(self):
        return 'GLSL Shader Test - Circular Progress'

    @property
    def type(self):
        return 'Test'

    INTRINSIC_ASPECT_RATIO = SQUARE  # Circular progress is inherently square

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[PlayProgressStyle] = None,
        update_elapsed: Optional[Callable[[], str]] = None,
        update_remaining: Optional[Callable[[], str]] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ):
        aspect = True if config is not None else 1.0
        super().__init__(parent, config=config, visuals=visuals, patch_visuals=patch_visuals, patch_config=FrameConfig(lock_aspect=aspect, outline=False))

        self._elapsed_fn = update_elapsed
        self._remaining_fn = update_remaining
        self.configure()

    def configure(self):
        self += ShaderFrame(
            self,
            shader='progressdial',
            config=self.config,
            visuals=ShaderStyle(shader_name='progressdial', colour=self.style.colour)
        )
        # text_style = replace(self.visuals.text_style, justify=('centre', 'middle'), colour=self.visuals.colour)
        self += TextFrame(
            self,
            text=MAX_WIDTH_TEXT,
            patch_config=FrameConfig(scalers=(0.6, 0.6), align=('centre', 'middle')),
            patch_visuals=TextStyle(justify=('centre', 'middle'), colour=self.style.colour),
            update_fn=self._remaining_fn
        )



class LinearProgress(TimecodeMixin,Frame):
    """Linear progress dial with timecode readout."""
    @property
    def title(self):
        return ' Linear Progress pay bar'

    @property
    def type(self):
        return 'Test'

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[PlayProgressStyle] = None,
        update_elapsed: Optional[Callable[[], str]] = None,
        update_remaining: Optional[Callable[[], str]] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
        ):
        
        super().__init__(parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)

        self._elapsed_fn = update_elapsed
        self._remaining_fn = update_remaining 
        self.configure()

    def configure(self):

        if self.style.format in "linear_ends":
            self._linear_ends()
        elif self.style.format in "linear_under":
            self._linear_under()
        elif self.style.format in "linear_above":
            self._linear_above()
        else:
            print("LinearProgress.WARNING> unknown PlayProgressMode ", self.style.format)
        

    def _linear_ends(self):
        # 1. linear_end   :   elapsed time text |----elapsed bar--- | remainining time text
        # 
        # print("linear ends ", self.config, self.style)
        cols = ColFramer(self, ratios=(1,8,1))  # This set of ratios is key to proportion of text size

        cols += TextFrame(cols,
            text=MAX_WIDTH_TEXT,
            # patch_config=FrameConfig(outline=False),
            patch_visuals=TextStyle(colour=self.style.colour),
            update_fn=self._elapsed_fn
        )
        cols += ShaderFrame(cols, shader='linprogress', 
                            visuals=ShaderStyle(shader_name='linprogress', colour=self.style.colour),
                            patch_config=FrameConfig(outline=False))
        text_style = TextStyle(colour=self.style.colour)
        cols += TextFrame(cols,
            text=MAX_WIDTH_TEXT,
            # patch_config=FrameConfig(outline=False),
            visuals=TextStyle(colour=self.style.colour),
            update_fn=self._remaining_fn
        )

    def _linear_under(self):
        # 2. linear_under :   -----------------------elapsed bar---------------------------
        #                     elapsed time text |                   | remainining time text
        self += ShaderFrame(self, shader='linprogress', 
                            visuals=ShaderStyle(shader_name='linprogress', colour=self.style.colour),
                            patch_config=FrameConfig(align=('centre', 'top'), scalers=(1.0,0.5), outline=False))

        text_style = TextStyle(justify=('left', 'bottom'), colour=self.style.colour)
        self += TextFrame(self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('left', 'bottom'), scalers=(1.0,0.5)),
            visuals=text_style,
            update_fn=self._elapsed_fn
        )
        text_style = TextStyle(justify=('right', 'bottom'), colour=self.style.colour)
        self += TextFrame(self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('right', 'bottom'),scalers=(1.0,0.5)),
            visuals=text_style,
            update_fn=self._remaining_fn
        )

    def _linear_above(self):
        # 3. linear_above :   elapsed time text |                   | remainining time text
        #                     -----------------------elapsed bar---------------------------
        #                     
        text_style = TextStyle(justify=('left', 'top'), colour=self.style.colour)
        self += TextFrame(self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('left', 'top'), scalers=(1.0,0.5)),
            visuals=text_style,
            update_fn=self._elapsed_fn
        )
        text_style = TextStyle(justify=('right', 'top'), colour=self.style.colour)
        self += TextFrame(self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('right', 'top'),scalers=(1.0,0.5)),
            visuals=text_style,
            update_fn=self._remaining_fn
        )
        self += ShaderFrame(self, shader='linprogress', 
                            visuals=ShaderStyle(shader_name='linprogress', colour=self.style.colour),
                            patch_config=FrameConfig(align=('centre', 'bottom'), scalers=(1.0,0.5), outline=False))

"""

Playprogress Frame displays visually and in text, track time elapsed and remaining.
Comprises 3 formats to ensure that the text is always readable.  For narrow frames text will be reduced to become unreadable

1. linear_end   :   elapsed time text |----elapsed bar--- | remainining time text
2. linear_under :   -----------------------elapsed bar---------------------------
                    elapsed time text |                   | remainining time text
3. circular     :   elapased bar in a circle, remaining text in the centre

Plus
4. auto         : automatic selects the playprogress format dependent on the available width of the Frame:
                    - format 1 for wide frames > 2/3 of screen width
                    - format 2 for narrow frames for > 1/3 < 1/8 of screen width
                    - format 3 for very narrow frames <1/8 of screen width
>>> consider if there is a value of text height that is the trigger to switch formats rather than screen width %age?

"""



class PlayProgressFrame(TimecodeMixin, Frame):

    STYLE_TYPE = PlayProgressStyle
    DEFAULT_PRESET = PlayProgressPresets.DEFAULT

    _PROGRESS_CLASSES = (
            ("linear_ends", LinearProgress),
            ("linear_under", LinearProgress),
            ("linear_above", LinearProgress),
            ("circular", CircularProgress),
    )

    def __init__(
        self,
        parent: Any,
        source_key: str = "progress",
        config: Optional[FrameConfig] = None,
        visuals: Optional[PlayProgressStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals )
        self.source_key = source_key
        self.configure()


    def configure(self) -> None:
        # self.frames = []
        """Select and initialize the progress widget for the current format."""
        fmt = self._auto_select_format(self.style.format)

        for key, progress_class in self._PROGRESS_CLASSES:
            if key in fmt:
                # visuals=replace(self.progress_style, format=fmt)
                self += progress_class(self, visuals=self.style,
                                             update_elapsed=self._update_elapsed, 
                                             update_remaining=self._update_remaining,
                                             patch_config=FrameConfig(outline=False), 
                                             patch_visuals=PlayProgressStyle(format=key))
                return

        print(f"PlayProgressFrame.WARNING> unknown PlayProgressMode {fmt!r}")

    # """ Automatically Work out which format to use """

    def _auto_select_format(self, format):
        if "auto" not in format: return format

        framewidth_ratio = self.w/self.screen_wh[0]
        aspect_ratio = self.h/self.w
        if aspect_ratio < 0.15:
            format = "linear_ends"
            # best when frame is long and thin

        elif aspect_ratio > 0.5:
            format= "circular"
            # Best when its a square or tall thin frame

        else:
            format = "linear_under"
            # best when is a rectangle frame

        # print("auto =", format, framewidth_ratio, aspect_ratio)
        return format
    