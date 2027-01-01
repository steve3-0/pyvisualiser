"""
Mar 2026 Baloothebear4 v1

Collating all the classes that hold the styles of how visualisers work enables:
- standardisation & consistency
- use of presets
- the ability to carefully curate themes or overall profiles for finished visualisers
"""

from dataclasses import dataclass, field
import traceback
from typing import Optional, Union, Tuple, Dict, Any
from pyvisualiser.styles.ballistics import BarBallistics, MeterBallistics
from numpy import pi as PI

from dataclasses import dataclass
import logging
logger = logging.getLogger(__name__)

class Float:
    def __init__(self, default: float, min: float = 0.0, max: float = 1.0, clamp: bool = True):
        self.default = default
        self.min = min
        self.max = max
        self.clamp = clamp

    def __set_name__(self, owner, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, obj, objtype=None) -> float:
        if obj is None:
            return self.default
        return getattr(obj, self.private_name)

    def __set__(self, obj, value: float) -> None:
        value = float(value)
        if not (self.min <= value <= self.max):
            if self.clamp:
                logger.error(f"[***] {self.private_name[1:]} must be in [{self.min}, {self.max}], got {value} > clamped")
                value = max(self.min, min(self.max, value))
            else:
                raise ValueError(f"{self.private_name[1:]} must be in [{self.min}, {self.max}], got {value}")
        object.__setattr__(obj, self.private_name, value)


@dataclass(frozen=True)
class VignetteStyle:
    strength: float = 0.0
    radius: float = 0.8
    softness: float = 0.5


@dataclass(frozen=True)
class NoiseStyle:
    strength: float = 0.0
    speed: float = 1.0


@dataclass(frozen=True)
class AmbientGlowStyle:
    colour: str = 'light'
    opacity: float = 0.5
    radius: float = 1.6
    softness: float = 0.8


@dataclass(frozen=True)
class ReactiveGlowStyle:
    colour: str = 'foreground'
    attack: float = 0.5
    decay: float = 0.1
    threshold: float = 0.2


@dataclass(frozen=True)
class PeakAccentStyle:
    colour: str = 'alert'
    attack: float = 0.1
    decay: float = 0.5
    threshold: float = 0.9


@dataclass(frozen=True)
class StarfieldStyle:
    density: float = 50.0
    speed: float = 0.5

@dataclass(frozen=True)
class StardriveStyle:
    density: float = 100.0        # Number of stars
    speed: float = 1.0            # Baseline drift speed
    warp_sensitivity: float = 0.5 # How much bass/vu affects warp speed
    comet_length: float = 0.5  # <--- NEW: Controls the streak/tail length

@dataclass(frozen=True)
class CloudStyle:
    opacity: float = 0.0


@dataclass(frozen=True)
class EdgeLightStyle:
    enabled: bool = False
    intensity: float = 0.3
    width: float = 0.15
    softness: float = 2.0
    audio_reactivity: float = 0.2

@dataclass(frozen=True)
class ShadowStyle:
    """Offset drop shadow for cards and frames."""
    colour: Union[Tuple[int, int, int], str] = (0, 0, 0)
    opacity: float = 1.0
    offset: Tuple[int, int] = (10, 10)
    softness: float = 0.5


@dataclass(frozen=True)
class ReflectionStyle:
    size: float = 0.5
    opacity: float = 0.2


@dataclass(frozen=True)
class ImageStyle:
    """Aesthetic styling for album art and artist photography."""
    opacity: float = 1.0
    reflection: Optional[ReflectionStyle] = None
    default_texture: str = 'blank_art.png'
    blur: float = 0.0 # >5 is very blurred optional gaussian blur to apply to the image, useful for background images or album art reflections
    
@dataclass(frozen=True)
class BackgroundStyle:
    colour: str = 'background'
    colour_opacity: float = 1.0
    texture_path: Optional[str] = None
    texture_style: ImageStyle = field(default_factory=lambda: ImageStyle(opacity=0.5))
    vignette: Union[VignetteStyle, bool] = False
    noise: Union[NoiseStyle, bool] = False
    ambient_glow: Union[AmbientGlowStyle, bool] = False
    reactive_glow: Union[ReactiveGlowStyle, bool] = False
    peak_accent: Union[PeakAccentStyle, bool] = False
    starfield: Optional[StarfieldStyle] = None
    stardrive: Optional[StardriveStyle] = None
    cloud: Union[CloudStyle, bool] = False
    edge_light: Union[EdgeLightStyle, bool] = False
    shader: Union[str, bool] = False
    shadow: Optional[ShadowStyle] = None

    @property
    def effective_image_style(self) -> ImageStyle:
        return self.texture_style if self.texture_style is not None else ImageStyle()

@dataclass(frozen=True)
class TextStyle:
    """Complete typographic visual specification."""
    typeface: str = 'Inter/Inter-VariableFont_opsz,wght.ttf'
    font_size: Optional[int] = None
    fontmax: Optional[int] = None
    colour: str = 'foreground'
    justify: Tuple[str, str] = ('centre', 'middle')
    wrap: bool = False
    max_lines: int = 1
    glow_intensity: float = 0.0
    min_size: int = 18
    reset: bool = True
    radius: int = 100
    z_order: int = 10
    endstops: Tuple[float, float] = (PI / 2, 3 * PI / 2)
    centre_offset: int=0


@dataclass(frozen=True)
class ShaderStyle:
    """Aesthetic configuration for emissive GLSL shaders (`ShaderFrame`)."""
    shader_name: str = 'liquidorb'
    colour: str = 'mid'
    speed_multiplier: float = 1.0
    fold_offset: float = 0.5
    audio_reactivity: float = 1.0
    extra_uniforms: Dict[str, Any] = field(default_factory=dict)




@dataclass(frozen=True)
class BarEffects:
    threshold: float = 0.85
    scale: float = 2.5
    blur: float = 1.0
    alpha: int = 150
    attack: float = 0.4
    decay: float = 0.3
    power: float = 2.0
    inner_glow_scale: float = 0.2
    outer_glow_scale_min: float = 0.6
    outer_glow_scale_max: float = 0.5
    outer_glow_alpha_mult: float = 0.6
    outer_glow_blur_mult: float = 2.5
    reflection: Union[ReflectionStyle, bool] = False


@dataclass(frozen=True)
class BarStyle:
    led_h: int = 10
    led_gap: int = 10
    peak_h: int = 1
    right_offset: int = 0
    flip: bool = False
    radius: int = 0
    orient: str = 'vert'
    tip: bool = False
    effects: BarEffects = BarEffects()
    brightness: float = 0.2
    edge_softness: float = 0.0
    #legacy API
    colour_mode: Optional[str] = 'horz'
    segment_size: Optional[int] = None
    segment_gap: Optional[int] = None
    corner_radius: Optional[int] = None


    def __post_init__(self):
        if self.segment_size is None: object.__setattr__(self, 'segment_size', self.led_h)
        if self.segment_gap is None: object.__setattr__(self, 'segment_gap', self.led_gap)
        if self.corner_radius is None: object.__setattr__(self, 'corner_radius', self.radius)
        if self.colour_mode is None: object.__setattr__(self, 'colour_mode', self.orient)


@dataclass(frozen=True)
class SpectrumStyle:
    barsize_pc: float = Float(default=0.8, min=0.0, max=10.0)
    barw_min: int = 2
    barw_max: int = 50
    flip: bool = False
    bar_style: BarStyle = field(default_factory=BarStyle)
    ballistics: BarBallistics = field(default_factory=BarBallistics)
    colour_mode: Optional[str] = 'vert'

@dataclass(frozen=True)
class PlayProgressStyle:
    format: str = "auto" # "linear_under", "linear_under", "circular", "auto"
    radius: int = 30 # rounded end type or - for straight
    text_style: TextStyle = field(default_factory=TextStyle) # formatting applied to the text represented
    text_colour: str = 'mid' 
    bar_colour: str = 'light'
    thickness_pc: float = 0.3


@dataclass(frozen=True)
class OutlineStyle:
    width: int = 1
    radius: int = 0
    colour: str = 'foreground'
    opacity: float = 1.0
    glow_intensity: float = 0.0
    softness: float = 0.1
    glow_colour: Optional[str] = None


# --- Analogue VU Meter Dataclasses ---
ANNOTATE = {'Valign': 'middle', 'text': 'dB', 'colour': 'mid'}
FONTH = 0.06   # Font size
PIVOT = -0.5   # relative offset for needle pivot
NEEDLELEN = 0.85
TICKLEN = 0.85    # distance of ticks
SCALESLEN = 0.95 # distance of text
ARCLEN = TICKLEN
TICK_PC = 0.1
TICK_W = 3
MARKS = {
    0.12: {'text': '-20', 'width': TICK_W, 'colour': 'foreground'},
    0.3: {'text': '-10', 'width': TICK_W, 'colour': 'foreground'},
    0.5: {'text': '-3', 'width': TICK_W, 'colour': 'foreground'},
    0.6: {'text': '-1', 'width': TICK_W, 'colour': 'foreground'},
    0.7: {'text': '+0', 'width': TICK_W, 'colour': 'foreground'},
    0.8: {'text': '+1', 'width': TICK_W * 2, 'colour': 'alert'},
    0.9: {'text': '+3', 'width': TICK_W * 2, 'colour': 'alert'}
}
ARCS = {ARCLEN * 0.9: {'width': TICK_W - 1, 'colour': 'mid'}}


@dataclass(frozen=True)
class VUNeedleStyle:
    colour: str = 'foreground'
    width: int = 4
    length: float = NEEDLELEN
    radius_pc: float = 1.0
    glow_intensity: float = 0.0
    glow_colour: str = 'alert'
    tip_glow: bool = False
    shadow: bool = False


@dataclass(frozen=True)
class VUMeterScale:
    marks: dict = field(default_factory=lambda: MARKS.copy())
    arcs: Optional[dict] = field(default_factory=lambda: ARCS.copy())
    annotate: dict = field(default_factory=lambda: ANNOTATE.copy())
    tick_width: int = TICK_W
    tick_length: float = TICKLEN
    tick_radius_pc: float = TICK_PC
    tick_colour: str = 'mid'
    scale_radius: float = SCALESLEN
    font_height: float = FONTH



@dataclass(frozen=True)
class VUMeterStyle:
    endstops: tuple = (3 * PI / 4, 5 * PI / 4)
    pivot: float = PIVOT
    needle: VUNeedleStyle = field(default_factory=VUNeedleStyle)
    scale: VUMeterScale = field(default_factory=VUMeterScale)
    pivotcoverpc: float = 0.1
    pivotcovercolour: str = 'dark'
    pivotcoveropacity: float = 1.0
    texture_path: Optional[str] = None # if this is populated then an image background is drawn, else a graphic scaled meter
    texture_opacity: float = 1.0
    show_peak: bool = False
    decay: float = 0.1
    smooth: int = 15
    ballistics: MeterBallistics = field(default_factory=MeterBallistics)


""" Digital Bar VU Meter"""
@dataclass(frozen=True)
class VUBarStyle:
    barsize_pc: float = Float(default=0.8)
    bar_style: BarStyle = field(default_factory=BarStyle)
    ballistics: MeterBallistics = field(default_factory=MeterBallistics)


"""Oscillogramme and sample based frames"""
@dataclass(frozen=True)
class OscillogrammeStyle:
    barsize_pc: float = Float(default=0.8)
    barw_min: int = 2
    barw_max: int = 50
    bar_style: BarStyle = field(default_factory=BarStyle)
    circle: bool = False
    amp_scale: float = 0.6
    colour: str = 'foreground'
    resolution: int = 1024  # Samples per frame, must be a power of 2
    ballistics: BarBallistics = field(default_factory=BarBallistics)