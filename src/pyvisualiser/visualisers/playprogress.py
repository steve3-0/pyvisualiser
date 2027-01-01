#!/usr/bin/env python
"""
Visualiser classes for MetaData and Play Progress
    - Linear progress bars (capsule/square SDF)
    - Circular progress dials
    - Dynamic elapsed/remaining timecode formatting

Part of pyvisualiser

v1.0 Baloothebear4 Apr 2026   Refactored from frames.py
v2.3 Baloothebear4 Dec 2026   Standardized GLES/GL shaders & dynamic uniform propagation
"""

from collections.abc import Callable
from typing import Optional, Union, Tuple, Dict, Any
from dataclasses import replace

from pyvisualiser.core.framecore import Frame, RowFramer, ColFramer, get_asset_path, Smoother
from pyvisualiser.core.components import Line, Box, Image, Text
from pyvisualiser.visualisers.glvisualisers import ShaderFrame
from pyvisualiser.visualisers.text import TextFrame
from pyvisualiser.core.frame_config import FrameConfig, CENTRED, FullScale, PI, SQUARE
from pyvisualiser.styles.styles import TextStyle, PlayProgressStyle, ImageStyle, BarStyle, ShaderStyle
from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.styles.base_defs import *
from pyvisualiser.styles.snapshots import MediaSnapshot
from pyvisualiser.presets.playprogress_presets import *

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

    def _update_elapsed(self, platform: Optional[Any] = None, audio=None, media: Optional[MediaSnapshot] = None) -> str:
        elapsed = media.elapsed if media is not None else 0.0
        return f"{self._format_seconds(elapsed)}"

    def _update_remaining(self, platform: Optional[Any] = None, audio=None, media: Optional[MediaSnapshot] = None) -> str:
        if media is not None:
            remaining = max(0.0, media.duration - media.elapsed)
        else:
            remaining = 0.0
        return f"{self._format_seconds(remaining)}"

    def _update_duration(self, platform: Optional[Any] = None, audio=None, media: Optional[MediaSnapshot] = None) -> str:
        duration = media.duration if media is not None else 0.0
        return f"{self._format_seconds(duration)}"


class ProgressShaderFrame(ShaderFrame):
    """
    Specialized ShaderFrame that extracts progress and styling from MediaSnapshot
    and PlayProgressStyle, binding uniforms cleanly every frame.
    """
    def __init__(self, parent, shader: str, progress_style: PlayProgressStyle, **kwargs):
        self.parent_frame = parent
        self.progress_style = progress_style
        self._current_progress = 0.0
        super().__init__(
            parent,
            shader=shader,
            visuals=ShaderStyle(shader_name=shader, colour=progress_style.bar_colour),
            **kwargs
        )

    def update_screen(self, audio=None, media: Optional[MediaSnapshot] = None):
        if media is not None:
            if hasattr(media, 'progress_pc') and media.progress_pc is not None:
                self._current_progress = float(media.progress_pc)
            elif hasattr(media, 'duration') and media.duration > 0:
                self._current_progress = float(media.elapsed / media.duration)

        return super().update_screen(audio=audio, media=media)

    def update_uniforms(self):
        super().update_uniforms()
        if not self.prog:
            return

        prog = self.prog

        # 1. Normalized progress ratio (0.0 to 1.0)
        if 'u_progress' in prog:
            prog['u_progress'].value = max(0.0, min(1.0, float(self._current_progress)))

        # 2. Track thickness percentage
        thick = getattr(self.progress_style, 'thickness_pc', 0.6)
        if 'u_thickness_pc' in prog:
            prog['u_thickness_pc'].value = float(thick if thick is not None else 0.6)
        elif 'u_thickness' in prog:
            prog['u_thickness'].value = float(thick if thick is not None else 0.6)

        # 3. Corner radius / cap roundness
        # radius <= 0 means straight / sharp; radius > 0 means rounded
        rad_style = getattr(self.progress_style, 'radius', 30)
        cap_roundness = 0.0 if (rad_style is not None and rad_style <= 0) else 1.0

        if 'u_corner_radius' in prog:
            prog['u_corner_radius'].value = float(cap_roundness)
        if 'u_radius' in prog:
            prog['u_radius'].value = float(rad_style if rad_style is not None else 30.0)

        # 4. Resolved foreground color with theme precedence
        if 'u_colour' in prog:
            col_token = self.progress_style.bar_colour
            frame_colours = getattr(self, 'colours', None)
            if not frame_colours and hasattr(self, 'parent_frame') and self.parent_frame is not None:
                frame_colours = getattr(self.parent_frame, 'colours', None)

            if frame_colours and isinstance(frame_colours, dict) and col_token in frame_colours:
                raw = frame_colours[col_token]
                if isinstance(raw, (tuple, list)) and len(raw) >= 3:
                    prog['u_colour'].value = (raw[0] / 255.0, raw[1] / 255.0, raw[2] / 255.0)
                else:
                    prog['u_colour'].value = ProfileManager.resolve_color_float(col_token)
            else:
                prog['u_colour'].value = ProfileManager.resolve_color_float(col_token)


class CircularProgress(TimecodeMixin, Frame):
    """Circular progress dial with centered timecode readout."""
    @property
    def title(self):
        return 'GLSL Shader Test - Circular Progress'

    @property
    def type(self):
        return 'Test'

    INTRINSIC_ASPECT_RATIO = SQUARE

    def __init__(
        self,
        parent,
        config: Optional[FrameConfig] = None,
        visuals: Optional[PlayProgressStyle] = None,
        update_elapsed: Optional[Callable[[], str]] = None,
        update_remaining: Optional[Callable[[], str]] = None,
        *,
        patch_config: Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ):
        aspect = True if config is not None else 1.0
        super().__init__(
            parent,
            config=config,
            visuals=visuals,
            patch_visuals=patch_visuals,
            patch_config=FrameConfig(lock_aspect=aspect, outline=False)
        )

        self._elapsed_fn = update_elapsed
        self._remaining_fn = update_remaining
        self.configure()

    def configure(self):
        self += ProgressShaderFrame(
            self,
            shader='progressdial',
            progress_style=self.style,
            patch_config=FrameConfig(outline=False, align=('centre', 'middle'))
        )
        self += TextFrame(
            self,
            text=MAX_WIDTH_TEXT,
            patch_config=FrameConfig(scalers=(0.6, 0.6), align=('centre', 'middle')),
            patch_visuals=TextStyle(justify=('centre', 'middle'), colour=self.style.text_colour),
            update_fn=self._remaining_fn
        )


class LinearProgress(TimecodeMixin, Frame):
    """Linear progress bar with multiple text/track arrangement formats."""
    @property
    def title(self):
        return 'Linear Progress bar'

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
        patch_config: Optional[FrameConfig] = None,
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
            print("LinearProgress.WARNING> unknown PlayProgressMode", self.style.format)

    def _linear_ends(self):
        # Format 1: [ elapsed time ] |---- track ----| [ remaining time ]
        cols = ColFramer(self, ratios=(1, 8, 1))

        cols += TextFrame(
            cols,
            text=MAX_WIDTH_TEXT,
            patch_visuals=TextStyle(colour=self.style.text_colour),
            update_fn=self._elapsed_fn
        )
        cols += ProgressShaderFrame(
            cols,
            shader='linprogress',
            progress_style=self.style,
            patch_config=FrameConfig(outline=False)
        )
        cols += TextFrame(
            cols,
            text=MAX_WIDTH_TEXT,
            visuals=TextStyle(colour=self.style.text_colour),
            update_fn=self._remaining_fn
        )

    def _linear_under(self):
        # Format 2: [ ---------------- track ---------------- ]
        #           [ elapsed time ]           [ remaining time ]
        self += ProgressShaderFrame(
            self,
            shader='linprogress',
            progress_style=self.style,
            patch_config=FrameConfig(align=('centre', 'top'), scalers=(1.0, 0.5), outline=False)
        )

        text_style_l = TextStyle(justify=('left', 'bottom'), colour=self.style.text_colour)
        self += TextFrame(
            self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('left', 'bottom'), scalers=(1.0, 0.5)),
            visuals=text_style_l,
            update_fn=self._elapsed_fn
        )

        text_style_r = TextStyle(justify=('right', 'bottom'), colour=self.style.text_colour)
        self += TextFrame(
            self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('right', 'bottom'), scalers=(1.0, 0.5)),
            visuals=text_style_r,
            update_fn=self._remaining_fn
        )

    def _linear_above(self):
        # Format 3: [ elapsed time ]           [ remaining time ]
        #           [ ---------------- track ---------------- ]
        text_style_l = TextStyle(justify=('left', 'top'), colour=self.style.text_colour)
        self += TextFrame(
            self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('left', 'top'), scalers=(1.0, 0.5)),
            visuals=text_style_l,
            update_fn=self._elapsed_fn
        )

        text_style_r = TextStyle(justify=('right', 'top'), colour=self.style.text_colour)
        self += TextFrame(
            self,
            text=MAX_WIDTH_TEXT,
            config=FrameConfig(align=('right', 'top'), scalers=(1.0, 0.5)),
            visuals=text_style_r,
            update_fn=self._remaining_fn
        )

        self += ProgressShaderFrame(
            self,
            shader='linprogress',
            progress_style=self.style,
            patch_config=FrameConfig(align=('centre', 'bottom'), scalers=(1.0, 0.5), outline=False)
        )


class PlayProgressFrame(TimecodeMixin, Frame):
    """
    Master PlayProgress Frame displaying elapsed/remaining text and visual track.
    Automatically selects optimal arrangement format based on aspect ratio.
    """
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
        patch_config: Optional[FrameConfig] = None,
        patch_visuals: Optional[PlayProgressStyle] = None,
    ) -> None:
        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)
        self.source_key = source_key
        self.configure()

    def configure(self) -> None:
        fmt = self._auto_select_format(self.style.format)

        for key, progress_class in self._PROGRESS_CLASSES:
            if key in fmt:
                self += progress_class(
                    self,
                    visuals=self.style,
                    update_elapsed=self._update_elapsed,
                    update_remaining=self._update_remaining,
                    patch_config=FrameConfig(outline=False),
                    patch_visuals=PlayProgressStyle(format=key)
                )
                return

        print(f"PlayProgressFrame.WARNING> unknown PlayProgressMode {fmt!r}")

    def _auto_select_format(self, format_spec: str) -> str:
        if "auto" not in format_spec:
            return format_spec

        aspect_ratio = self.h / max(1.0, float(self.w))
        if aspect_ratio < 0.15:
            return "linear_ends"
        elif aspect_ratio > 0.5:
            return "circular"
        else:
            return "linear_under"