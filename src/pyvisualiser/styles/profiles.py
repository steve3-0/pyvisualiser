# """
# Core Profile definitions for pyvisualiser.
# A Profile is the top-level configuration hierarchy that defines the target environment
# (e.g. Embedded HiFi Preamp, Desktop) and its default aesthetic styling and preset bindings.
# """


# #************DEPRECATED SEE .core.profile.py **********************

# from dataclasses import dataclass, field
# from typing import Optional, Any, Dict
# import logging

# from .styles import BarEffects, BackgroundStyle, BarStyle, SpectrumStyle, VUMeterStyle, TextStyle
# from .colour_palette import ThemePalette, ThemeRegistry
# from ..presets import (
#     VUAnalogPresets,
#     VUDigitalPresets,
#     SpectrumPresets,
#     BarPresets,
#     ImagePresets,
#     PlayProgressPresets,
#     OscillogrammePresets,
#     TextPresets,
#     ShaderPresets,
#     BackgroundPresets,
#     OutlinePresets
# )

# logger = logging.getLogger(__name__)


# @dataclass(frozen=True)
# class ParameterSpec:
#     name: str
#     min_val: float
#     max_val: float
#     default: float
#     step: float
#     description: str = ""


# PARAMETER_SPECS: Dict[str, ParameterSpec] = {
#     'intensity': ParameterSpec(name='intensity', min_val=0.0, max_val=3.0, default=0.8, step=0.05, description='Overall brightness/bloom intensity'),
#     'softness': ParameterSpec(name='softness', min_val=0.0, max_val=1.0, default=0.5, step=0.05, description='Glow spread and blur factor'),
#     'threshold': ParameterSpec(name='threshold', min_val=0.1, max_val=2.0, default=1.0, step=0.05, description='Bloom extraction floor threshold'),
#     'energy': ParameterSpec(name='energy', min_val=0.0, max_val=1.0, default=0.5, step=0.05, description='Audio reactivity scaling'),
#     'vignette': ParameterSpec(name='vignette', min_val=0.0, max_val=1.0, default=0.2, step=0.02, description='Cinematic border shadow strength'),
#     'sharpness': ParameterSpec(name='sharpness', min_val=0.0, max_val=1.0, default=0.6, step=0.05, description='FXAA / detail balance'),
#     'warmth': ParameterSpec(name='warmth', min_val=0.0, max_val=1.0, default=0.5, step=0.05, description='Color palette color grading temperature'),
#     'saturation': ParameterSpec(name='saturation', min_val=0.0, max_val=2.0, default=0.8, step=0.05, description='Color richness'),
# }


# @dataclass
# class ProfileControls:
#     intensity: float = PARAMETER_SPECS['intensity'].default
#     softness: float = PARAMETER_SPECS['softness'].default
#     threshold: float = PARAMETER_SPECS['threshold'].default
#     energy: float = PARAMETER_SPECS['energy'].default
#     smoothness: float = 0.7
#     warmth: float = PARAMETER_SPECS['warmth'].default
#     saturation: float = PARAMETER_SPECS['saturation'].default
#     depth: float = 0.3
#     vignette: float = PARAMETER_SPECS['vignette'].default
#     sharpness: float = PARAMETER_SPECS['sharpness'].default


# class ProfileController:
#     def __init__(self, controls: Optional[ProfileControls] = None):
#         if controls is None:
#             controls = ProfileControls()
#         self.controls = controls
#         self.selected_index = 0
#         self.parameters = list(PARAMETER_SPECS.keys())

#     def select_next(self):
#         self.selected_index = (self.selected_index + 1) % len(self.parameters)

#     def select_prev(self):
#         self.selected_index = (self.selected_index - 1) % len(self.parameters)

#     @property
#     def selected_parameter(self) -> str:
#         return self.parameters[self.selected_index]

#     def adjust(self, key: Optional[str], delta: float):
#         target = key if key is not None else self.selected_parameter
#         if hasattr(self.controls, target) and target in PARAMETER_SPECS:
#             spec = PARAMETER_SPECS[target]
#             current = getattr(self.controls, target)
#             new_val = max(spec.min_val, min(spec.max_val, current + delta))
#             setattr(self.controls, target, new_val)

#     def apply_profile(self, compositor, style=None):
#         if not compositor:
#             return
#         compositor.active_controls = self.controls
#         compositor.fxaa_enabled = self.controls.sharpness > 0.3


# @dataclass(frozen=True)
# class VisualiserProfile:
#     """
#     Base class for a complete Visualiser Profile.
#     Defines target hardware context, theme palette, background styling,
#     and default preset bindings for all core visualizer classes.
#     """
#     name: str = "Base Profile"
#     target_resolution: tuple[int, int] = (1280, 400)
#     fullscreen: bool = True
#     framerate: int = 60
    
#     default_palette: str = 'hifi'
#     effects: Any = None
#     background_style: BackgroundStyle = field(default_factory=BackgroundStyle)
#     bar_style: Optional[Any] = None
#     spectrum_style: Optional[Any] = None
#     vu_meter_style: Optional[Any] = None
#     text_style: Optional[Any] = None
    
#     theme: ThemePalette = field(default_factory=lambda: ThemeRegistry.get("hifi"))
    
#     # Master preset mapping dictionary: Component Class Name -> Default Preset Style
#     defaults: Dict[str, Any] = field(default_factory=lambda: {
#         "VUMeter": VUAnalogPresets.NEVE,
#         "VUBar": VUDigitalPresets.DEFAULT,
#         "SpectrumFrame": SpectrumPresets.OCTAVE_31,
#         "MetaImages": ImagePresets.ALBUM_REFLECTIVE,
#         "TextFrame": TextPresets.ARTIST_SUBTITLE,
#         "MetaData": TextPresets.TRACK_TITLE,
#         "PlayProgressFrame": PlayProgressPresets.LINEAR_ENDS,
#         "Oscillogramme": OscillogrammePresets.SMOOTH_TRACE,
#         "ShaderFrame": ShaderPresets.LIQUID_ORB,
#     })

#     def __post_init__(self):
#         # If default_palette string is provided, auto-bind theme if theme wasn't explicitly overridden
#         if self.default_palette and self.theme.name == "hifi" and self.default_palette != "hifi":
#             object.__setattr__(self, "theme", ThemeRegistry.get(self.default_palette))

#     def get_default_visuals(self, component_name: str) -> Optional[Any]:
#         """Resolves the default preset style for a given component class name."""
#         return self.defaults.get(component_name, None)

#     def get_style(self, component_type: str) -> Any:
#         return getattr(self, f"{component_type}_style", None)


# class ProfileManager:
#     """Singleton manager for the active application profile and live controller."""
#     _active_profile: Optional[VisualiserProfile] = None
#     _controller: Optional[ProfileController] = None
    
#     @classmethod
#     def set_profile(cls, profile: VisualiserProfile):
#         cls._active_profile = profile
        
#     @classmethod
#     def get_profile(cls) -> VisualiserProfile:
#         if cls._active_profile is None:
#             # Fallback default profile if uninitialized
#             cls._active_profile = VisualiserProfile(name="Default Fallback Profile")
#         return cls._active_profile

#     @classmethod
#     def get_controller(cls) -> ProfileController:
#         if cls._controller is None:
#             cls._controller = ProfileController()
#         return cls._controller