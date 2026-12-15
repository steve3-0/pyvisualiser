'''
Analogue VU meters have image based background and scale based background.  The rendering and light effects are  cruicial to get 
a good simulation of Analogue VU meters

Mar 2026 Baloothebear4. v1.0
- refectored from frames.py and subframes.py

'''

from pyvisualiser.styles.base_defs import Channel
import pygame.image
from    pyvisualiser.core.framecore  import Frame, get_asset_path, Smoother, RowFramer, ColFramer
from    pyvisualiser.core.components import Text, Line, Image, Bar
from pyvisualiser.styles.snapshots import AudioSnapshot
from    pyvisualiser.core.frame_config import FrameConfig, Centred, PI


from    pyvisualiser.styles.styles   import *
from    pyvisualiser.styles.ballistics import MeterBallistics
from    pyvisualiser.visualisers.metadata   import TextFrame
from pyvisualiser.presets.vua_presets import *
from pyvisualiser.presets.vud_presets import *
from pyvisualiser.core.profile import ProfileManager
from dataclasses import replace
import math

import logging
logger = logging.getLogger(__name__)

class VU:
    """Calculates instantaneous audio level, smoothed ballistics, and floating peaks."""

    def __init__(
        self,
        platform,
        channel: str,
        ballistics: Optional[MeterBallistics] = None
    ):
        self.platform = platform
        self.channel = str(channel)

        self.ballistics = ballistics if ballistics is not None else MeterBallistics()

        self.current = Smoother(1.0, self.ballistics.smoothing_samples)
        self.peaks = 0.0
        self.peak_hold_counter = 0

    def read(self, audio_snapshot: Optional[AudioSnapshot] = None) -> tuple[float, float]:
        """
        Calculates instantaneous ballistic deflection and peak values.
        Accepts optional AudioSnapshot; falls back to self.platform.vu if omitted.
        """
        if audio_snapshot is not None:
            target_height = audio_snapshot.get_vu(self.channel)
        else:
            target_height = 0.0
            print("VU.read > WARNING: audio_snapshot is None, defaulting to 0.0 for channel", self.channel)

        smoothed_val = self.current.smoothed()

        # 1. Rising or sustained signal tracking
        if target_height >= smoothed_val:
            self.current.add(target_height)
        else:
            # Falling response (exponential decay)
            decay_step = smoothed_val * (1.0 - self.ballistics.decay_rate)
            if decay_step < (self.ballistics.decay_rate / 100.0):
                self.current.add(0.0)
            else:
                self.current.add(decay_step)

        height = self.current.smoothed()

        # 2. Peak hold tracking: keep hold counter fully charged on sustained peaks
        if height >= self.peaks:
            self.peaks = height
            self.peak_hold_counter = self.ballistics.peak_hold_frames
        else:
            # Fall-off phase: count down hold window before releasing peak
            if self.peak_hold_counter > 0:
                self.peak_hold_counter -= 1
            else:
                self.peaks *= (1.0 - self.ballistics.peak_decay_rate)

        if height < (self.ballistics.decay_rate / 3.0):
            self.peaks = 0.0

        return height, self.peaks

"""
Mixin in Class for Analogue VU Meter frames ie swinging needles
"""
class VUMeter(Frame):
    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DEFAULT
    INTRINSIC_ASPECT_RATIO = 4/3

    def __init__(
        self,
        parent: Any,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        aspect = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[Any] = None,
    ) -> None:

        super().__init__(parent=parent, config=config, visuals=visuals, patch_config=patch_config, 
                         patch_visuals=FrameConfig(lock_aspect=aspect) if aspect else None )
        self.channel = channel


        self.ballistics = self.style.ballistics
        self.path = get_asset_path('VU Images', self.style.texture_path) if self.style.texture_path else None



    def configure_radius(self):
        self.shape = self.abs_wh

        # 1. Radius constrained by height and pivot anchor
        r_from_h = self.abs_h * (0.5 - self.style.pivot)

        # 2. Radius constrained by width spread to prevent left/right spillover
        start_a, end_a = self.style.endstops
        max_sin = max(abs(math.sin(start_a)), abs(math.sin(end_a)), 0.707)
        r_from_w = (self.abs_w * 0.5 - 20) / max(0.1, max_sin * self.style.scale.scale_radius)

        self.radius= min(r_from_h, r_from_w)
        
        # self.radius= self.abs_h * (0.5 - self.style.pivot)
        self.anglescale(self.radius, self.style.endstops, self.style.pivot)



    def configure_dial(self):
        self.path = None
        current_marks = self.style.scale.marks if self.style.scale and self.style.scale.marks is not None else {}
        current_arcs = self.style.scale.arcs if self.style.scale and self.style.scale.arcs is not None else {}
        current_annotate = self.style.scale.annotate if self.style.scale and self.style.scale.annotate is not None else {}

        self.scales = {
            mark: Text(self, text=current_marks[mark]['text'], 
                            style= TextStyle(fontmax=self.abs_h * self.style.scale.font_height,
                            colour=current_marks[mark]['colour'],
                            endstops=self.style.endstops,
                            centre_offset=self.style.pivot,
                            radius=self.radius* self.style.scale.scale_radius,
                            reset=False))
            for mark in current_marks
        }
        
        if current_annotate and current_annotate.get('text'):
            self.dB = Text(self, 
                            text=current_annotate.get('text', ''),
                            style = TextStyle(
                                fontmax=self.abs_h * self.style.scale.font_height * 2,
                                justify=('centre', current_annotate.get('Valign', 'middle')),
                                colour=current_annotate.get('colour', 'mid'),
                                reset=True)
                            )
        else:
            self.dB = None

        self.ticks = Line(
            self, 
            width=self.style.scale.tick_width, 
            endstops=self.style.endstops, 
            colour=self.style.scale.tick_colour,
            tick_pc=self.style.scale.tick_radius_pc, 
            centre_offset=self.style.pivot, 
            radius=self.radius* self.style.scale.tick_length
        )
        # Guarantee ticks, needles, and text share the exact same angular calibration
        self.ticks.min_offset = self.min_offset
        self.ticks.circle_scale = self.circle_scale


        self.arclines = []
        if current_arcs:
            for rad_pc, arc in current_arcs.items():
                self.arclines.append(
                    Line(self, width=arc['width'], colour=arc['colour'],
                            endstops=self.style.endstops, tick_pc=self.style.scale.tick_radius_pc,
                            centre_offset=self.style.pivot, radius=self.radius* rad_pc)
                )

    def configure_needle(self):
        effective_ballistics = self.style.ballistics if self.style.ballistics is not None else MeterBallistics(
            decay_rate=self.style.decay,
            smoothing_samples=self.style.smooth
        )

        self.VU = VU(
            self.platform,
            self.channel,
            ballistics=effective_ballistics
        )
        
        self.needle = Line(self, width=self.style.needle.width, tick_pc=self.style.needle.radius_pc, 
                           centre_offset=self.style.pivot, endstops=self.style.endstops, 
                           radius=self.radius* self.style.needle.length, 
                           colour=self.style.needle.colour)
        
        self.peak = Line(self, width=self.style.needle.width, tick_pc=self.style.needle.radius_pc, 
                         centre_offset=self.style.pivot, endstops=self.style.endstops, 
                         radius=self.radius* self.style.needle.length, 
                         colour='alert')

    def configure_image(self):
        if self.style.texture_path is not None:
            self.path = get_asset_path('VU Images', self.style.texture_path)
            self.bgdimage = Image(self, path=self.path, opacity=int(self.style.texture_opacity))


    def _calculate_image_aspect(self, visuals: VUMeterStyle):
        # Resolve style candidate to check if there is an image texture
        target_visuals = visuals or ProfileManager.get_active().get_default_visuals(self.__class__) or self.DEFAULT_PRESET
        texture = getattr(target_visuals, "texture_path", None)
        if texture:
            try:
                path = get_asset_path('VU Images', texture)
                surf = pygame.image.load(path)
                w, h = surf.get_size()
                if h > 0:
                    aspect = float(w) / float(h)
            except Exception as e:
                logger.warning(f"VUMeter> Could not probe aspect for '{texture}': {e}")
        return aspect


    def _calculate_natural_aspect(self,visuals: VUMeterStyle) -> float:
        """
        Derives the exact minimum aspect ratio (W / H) so that scale labels
        never spill outside the frame boundaries.
        """
        style = visuals or ProfileManager.get_active().get_default_visuals(self.__class__) or self.DEFAULT_PRESET

        # 1. Effective radius as a multiple of frame height H
        pivot = float(getattr(style, 'pivot', -0.5))
        # Distance from bottom pivot to top of arc:
        r_mult = max(0.5, 0.5 - pivot)  # Typically 1.0 when pivot = -0.5

        # 2. Maximum angle divergence from vertical center
        # endstops are typically (3*pi/4, 5*pi/4) or (pi/2, 3*pi/2)
        # Angle from vertical (12 o'clock) is abs(angle - pi)
        start_a, end_a = style.endstops
        dev_start = abs(math.sin(start_a))
        dev_end = abs(math.sin(end_a))
        max_sin = max(dev_start, dev_end, 0.75)

        # 3. Scale radius factor (how far out ticks and text sit)
        scale_r = 0.9
        if hasattr(style, 'scale') and style.scale and hasattr(style.scale, 'scale_radius'):
            scale_r = float(style.scale.scale_radius)

        # 4. Font width headroom (e.g. for "-40" text width)
        font_h = 0.05
        if hasattr(style, 'scale') and style.scale and hasattr(style.scale, 'font_height'):
            font_h = float(style.scale.font_height)
        font_headroom = font_h * 2.5  # padding for 2-3 characters

        # 5. Exact total width as a multiple of H:
        half_w_mult = (r_mult * max_sin * scale_r) + font_headroom
        total_w_mult = 2.0 * half_w_mult

        # The aspect ratio W / H:
        aspect = total_w_mult
        
        # Round cleanly and ensure it stays within standard Hi-Fi dial ratios
        return max(1.4, min(2.5, round(aspect, 2)))
        

    def drawVUBackground(self):
        # Optimization: Group draw calls to batch geometry and reduce GPU flushes
        # 1. Draw all Lines (Ticks and Arcs) first
        current_marks = self.style.scale.marks if self.style.scale and self.style.scale.marks is not None else {}
        
        for val, mark in current_marks.items():
            self.ticks.drawFrameCentredVector(val, width=mark['width'])

        for arc in self.arclines:
            arc.drawFrameCentredArc(0)

        # 2. Draw all Text (Scales and dB) second
        if self.scales:
            for val, mark in current_marks.items():
                if val in self.scales:
                    self.scales[val].drawVectoredText(val, colour=mark['colour'])

        if self.dB:
            self.dB.draw()

    def drawNeedle(self, audio):
        # print("VUeter._drawNeedle", self.framestr(), "\n", self.needle.framestr(),audio)
        vu, peaks   = self.VU.read(audio)

        frame_rect = self.abs_rect()
        frame_bottom = frame_rect[1] + frame_rect[3]
        
        # 0. Draw Shadow
        if self.style.needle.shadow:
            xy = self.needle.anglexy(vu, self.needle.radius)
            ab = self.needle.anglexy(vu, self.needle.radius*(1-self.needle.tick_pc))
            
            # Offset shadow by 4 pixels
            offset = 5
            shadow_xy = (xy[0] + offset, xy[1] + offset)
            shadow_ab = (ab[0] + offset, ab[1] + offset)

            # Clip shadow base to frame boundary
            margin = self.style.needle.width / 2.0
            limit_y = frame_bottom - margin
            if shadow_ab[1] > limit_y:
                dy = shadow_xy[1] - shadow_ab[1]
                if abs(dy) > 0.1:
                    t = (limit_y - shadow_ab[1]) / dy
                    if 0 <= t <= 1:
                        shadow_ab = (shadow_ab[0] + t * (shadow_xy[0] - shadow_ab[0]), limit_y)
            
            if shadow_ab[1] <= limit_y:
                self.platform.renderer.draw_line((0, 0, 0, 100), shadow_ab, shadow_xy, width=self.style.needle.width, softness=1.0)

        # 1. Draw Glow (Behind)
        if self.style.needle.glow_intensity > 0:
            # Draw a tighter, controlled glow
            glow_opacity = int(255 * self.style.needle.glow_intensity)
            self.needle.drawFrameCentredVector(vu, colour=self.style.needle.glow_colour, 
                                               width=self.style.needle.width * 3, 
                                               softness=1.0, additive=True, opacity=glow_opacity)

        # 2. Draw Main Needle
        self.needle.drawFrameCentredVector(vu, softness=0.1)
        
        # 3. Draw Peak Needle
        if self.style.show_peak and peaks > 0: self.peak.drawFrameCentredVector(peaks)

        # 4. Draw Tip Glow (High Level)
        if self.style.needle.tip_glow and vu > 0.8:
            tip_xy = self.needle.anglexy(vu, self.needle.radius)
            col = self.colours.get(self.style.needle.glow_colour)
            # Draw a small glowing dot at the tip
            self.platform.renderer.draw_rect(col, (tip_xy[0]-6, tip_xy[1]-6, 12, 12), border_radius=6, softness=1.0, additive=True)

        # 5. Draw Pivot Cover
        if self.style.pivotcoverpc > 0:
            radius = self.abs_h * (0.5 - self.style.pivot)
            pc_radius = radius * self.style.pivotcoverpc
            cx, cy = self.abs_centre()

            # 1. Calculate 3D Depth Colors
            base_rgb = self.colours.get_rgb(self.style.pivotcovercolour)
            opacity = int(self.style.pivotcoveropacity * 255)
            
            # Create highlight and shadow versions for a dome effect
            col_light = [min(255, int(c * 1.4 + 30)) for c in base_rgb] + [opacity]
            col_dark  = [int(c * 0.6) for c in base_rgb] + [opacity]

            # Clipping logic to stay within frame bounds
            rect_y_start = cy - pc_radius
            rect_height = pc_radius * 2
            
            # Calculate clipping level (0.0 to 1.0) to hide anything below the frame bottom
            level = (frame_bottom - rect_y_start) / rect_height
            if level > 0:
                rect = (cx - pc_radius, rect_y_start, pc_radius * 2, rect_height)
                
                # 1.5. Draw Drop Shadow (Beneath the cover, above the needle)
                shadow_offset = 4
                shadow_rect = (cx - pc_radius + shadow_offset, rect_y_start + shadow_offset, pc_radius * 2, rect_height)
                shadow_level = (frame_bottom - shadow_rect[1]) / shadow_rect[3]
                if shadow_level > 0:
                    shadow_col = (0, 0, 0, int(100 * self.style.pivotcoveropacity))
                    self.platform.renderer.draw_rect(shadow_col, shadow_rect, border_radius=pc_radius, 
                                                     softness=0.8, level=min(1.0, shadow_level), axis=1.0)

                # 2. Draw Base Dome (with vertical depth gradient)
                self.platform.renderer.draw_rect(col_light, rect, border_radius=pc_radius, 
                                                 level=min(1.0, level), axis=1.0, 
                                                 gradient=(col_light, col_dark))
                
                # 2.5. Draw Metallic Rim (Outer Ring highlight)
                # rim_col = [min(255, int(c * 1.8 + 40)) for c in base_rgb] + [opacity]
                # self.platform.renderer.draw_rect(rim_col, rect, border_radius=pc_radius, 
                #                                  width=1, level=min(1.0, level), axis=1.0)
                
                # 3. Draw Specular Shine (Catch-light at the top-left)
                shine_r = pc_radius * 0.4
                shine_col = (255, 255, 255, int(160 * self.style.pivotcoveropacity))
                shine_rect = (cx - shine_r * 1.5, cy - pc_radius * 0.8, shine_r * 2, shine_r * 2)

                # Calculate clipping level for the shine specifically to respect frame boundaries
                shine_level = (frame_bottom - shine_rect[1]) / shine_rect[3]
                if shine_level > 0:
                    self.platform.renderer.draw_rect(shine_col, shine_rect, border_radius=shine_r, 
                                                     softness=0.4, additive=True, 
                                                     level=min(1.0, shine_level), axis=1.0)


""" Analogue Dial VU made from vector graphics """
class VUDialMeter(VUMeter):
    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.DEFAULT

    def __init__(
        self,
        parent: Any,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[Any] = None,
    ) -> None:

        aspect = self._calculate_natural_aspect(visuals)
        base_patch_cfg = patch_config if patch_config is not None else FrameConfig()
        if aspect:
            base_patch_cfg = replace(base_patch_cfg, lock_aspect=False)

        super().__init__(parent=parent, channel=channel, config=config, visuals=visuals, 
                         patch_config=base_patch_cfg,
                         patch_visuals=patch_visuals )

        self.configure()


    def configure(self):
        self.configure_radius()
        self.configure_dial()
        self.configure_needle()

    def update_screen(self, audio=None, media=None):
        self.drawVUBackground()
        self.drawNeedle(audio)  

""" Analogue VU meter with an image as the background"""
class VUImageMeter(VUMeter):
    STYLE_TYPE = VUMeterStyle
    DEFAULT_PRESET = VUAnalogPresets.MCINTOSH_BLUE_VU

    def __init__(
        self,
        parent: Any,
        channel: Channel | str = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[Any] = None,
    ) -> None:

        aspect = self._calculate_image_aspect(visuals)
        base_patch_cfg = patch_config if patch_config is not None else FrameConfig()
        if aspect:
            base_patch_cfg = replace(base_patch_cfg, lock_aspect=aspect)

        super().__init__(parent=parent, channel=channel, config=config, visuals=visuals, 
                         patch_config=base_patch_cfg,
                         patch_visuals=patch_visuals )

        self.configure()

    def configure(self):
        self.configure_radius()
        self.configure_image()
        self.configure_needle()

    def update_screen(self, audio=None, media=None):
        self.bgdimage.draw()
        self.drawNeedle(audio)



""" Digital Bar VU"""

class VUBar(Frame):

    STYLE_TYPE = VUBarStyle
    DEFAULT_PRESET = VUDigitalPresets.DEFAULT
    
    """Bar Peak / Level Meter Frame."""
    def __init__(
        self,
        parent: Any,
        channel: Optional[str] = Channel.MONO,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUBarStyle] = None,
        *,
        patch_config:Optional[FrameConfig] = None,
        patch_visuals: Optional[OscillogrammeStyle] = None
        ) -> None:
        
        super().__init__(parent=parent, config=config,visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)
        self.channel = channel
        self.configure()

    def configure(self):

        barsize_pc = min(self.style.barsize_pc, 1.0) 

        box = (self.abs_w * barsize_pc, self.abs_h) if self.style.bar_style.orient == 'vert' else (self.abs_w, self.abs_h * barsize_pc)
        self.barw   = self.abs_w * barsize_pc if self.style.bar_style.orient == 'vert' else self.abs_h * barsize_pc 
   
        self.bar = Bar(self, config=FrameConfig(align=('centre', 'middle')), box_size=box, bar_style=self.style.bar_style)
        self.VU = VU(self.platform, self.channel, ballistics=self.style.ballistics)

    def update_screen(self, audio=None, media=None):
        height, peaks = self.VU.read(audio_snapshot=audio)
        self.bar.draw(0, height, self.barw if hasattr(self, 'barw') else self.w, peaks)
        return True


