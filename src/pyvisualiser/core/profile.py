"""
pyvisualiser.core.profile
~~~~~~~~~~~~~~~~~~~~~~~~~
Profile specifications and ProfileManager for hardware context, theme binding,
and visualizer component preset resolution.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Tuple, Type, Union

from pyvisualiser.styles.base_defs import ThemeColour
from pyvisualiser.styles.colour_palette import ThemePalette, ThemeRegistry

RGB = Tuple[int, int, int]


@dataclass
class VisualiserProfile:
    """Master hardware and environment profile."""
    name: str
    target_resolution: Tuple[int, int] = (1280, 400)
    fullscreen: bool = False
    fps_limit: int = 60
    clear_color: Tuple[float, float, float, float] = (0.02, 0.02, 0.03, 1.0)
    active_theme_name: str = "hifi"
    defaults: Dict[str, Any] = field(default_factory=dict)

    _cached_palette: Optional[ThemePalette] = field(default=None, init=False, repr=False)

    # Surface Atmosphere (Global console background & frame borders)
    background: Optional[Any] = None    # BackgroundStyle or preset
    outline: Optional[Any] = None       # OutlineStyle / OutlineConfig or preset

    def __post_init__(self) -> None:
        self._bind_theme(self.active_theme_name)

    # -------------------------------------------------------------------------
    # Theme Binding & Semantic Color Resolution
    # -------------------------------------------------------------------------

    def _bind_theme(self, theme_name_or_palette: Union[str, ThemePalette]) -> None:
        """Bind and cache the active theme palette via ThemeRegistry."""
        if isinstance(theme_name_or_palette, ThemePalette):
            self._cached_palette = theme_name_or_palette
            self.active_theme_name = theme_name_or_palette.name.lower()
        elif isinstance(theme_name_or_palette, str):
            palette = ThemeRegistry.get(theme_name_or_palette)
            self._cached_palette = palette
            self.active_theme_name = palette.name.lower()
        else:
            palette = ThemeRegistry.get("hifi")
            self._cached_palette = palette
            self.active_theme_name = palette.name.lower()

    @property
    def theme(self) -> ThemePalette:
        """Access the current active ThemePalette."""
        if self._cached_palette is None:
            self._bind_theme(self.active_theme_name)
        assert self._cached_palette is not None
        return self._cached_palette

    def set_theme(self, theme_name_or_palette: Union[str, ThemePalette]) -> None:
        """Switch active theme dynamically at runtime."""
        self._bind_theme(theme_name_or_palette)

    def resolve_color(
        self,
        token_or_rgb: Union[ThemeColour, Tuple[int, int, int], Tuple[int, int, int, int], str]
    ) -> RGB:
        """Resolves a ThemeColour token, string role, or raw RGB(A) to a concrete RGB 8-bit tuple.
            Delegates directly to ThemePalette.get_rgb() for semantic roles.
        
            Resolves a ThemeColour token, string name, or raw RGB(A) to an 8-bit RGB tuple (0-255)."""
        if token_or_rgb is None:
            return (0, 0, 0)
        
        # 1. Raw RGB or RGBA tuples passthrough
        if isinstance(token_or_rgb, (tuple, list)):
            if len(token_or_rgb) in (3, 4):
                return (int(token_or_rgb[0]), int(token_or_rgb[1]), int(token_or_rgb[2]))
            raise ValueError(f"RGB tuple must have 3 or 4 elements, got {len(token_or_rgb)}")

        # 2. ThemeColour enum or string role ('alert', 'background', etc.)
        if isinstance(token_or_rgb, (ThemeColour, str)):
            return self.theme.get_rgb(token_or_rgb)

        raise TypeError(f"Cannot resolve color from type: {type(token_or_rgb)}")

    def resolve_color_float(
        self,
        token_or_rgb: Union[ThemeColour, Tuple[int, int, int], Tuple[int, int, int, int], str]
    ) -> Tuple[float, float, float]:
        """Resolves to normalized (0.0 - 1.0) RGB float tuple for OpenGL / ModernGL uniforms."""
        r, g, b = self.resolve_color(token_or_rgb)
        return (r / 255.0, g / 255.0, b / 255.0)


    # -------------------------------------------------------------------------
    # Component Default Lookups
    # -------------------------------------------------------------------------

    def register_default(self, component: Union[Type, str], preset_or_visuals: Any) -> None:
        key = component if isinstance(component, str) else component.__name__
        self.defaults[key] = preset_or_visuals


# In src/pyvisualiser/core/profile.py (inside VisualiserProfile)

    def get_default_visuals(self, component: Union[Type, str, Any]) -> Optional[Any]:
        """Resolves visualizer and surface defaults from the profile defaults dictionary.

        Supports:
        - Exact class object (e.g. defaults[VUMeter])
        - Exact class name string (e.g. defaults['VUMeter'])
        - Bidirectional 'Frame' suffix matching:
            query 'Background' -> matches 'BackgroundFrame'
            query 'BackgroundFrame' -> matches 'Background'
        - Case-insensitive & whitespace-stripped lookups
        """
        if not self.defaults:
            return None

        # 1. Direct object lookup if component is already in dictionary
        if not isinstance(component, str) and component in self.defaults:
            return self.defaults[component]

        # Extract string name from Class, Instance, or String
        if isinstance(component, str):
            query = component.strip()
        elif hasattr(component, "__name__"):
            query = component.__name__.strip()
        elif hasattr(component, "__class__"):
            query = component.__class__.__name__.strip()
        else:
            query = str(component).strip()

        # 2. Exact match in defaults (e.g. "VUMeter", "VUFrame", "Diamondiser")
        if query in self.defaults:
            return self.defaults[query]

        # 3. Bidirectional "Frame" suffix check
        # Case A: Query is "Background" -> check "BackgroundFrame"
        query_with_frame = f"{query}Frame"
        if query_with_frame in self.defaults:
            return self.defaults[query_with_frame]

        # Case B: Query is "BackgroundFrame" -> check "Background"
        if query.endswith("Frame"):
            query_without_frame = query[:-5]
            if query_without_frame in self.defaults:
                return self.defaults[query_without_frame]

        # 4. Normalized Case-Insensitive Search
        # Pre-normalize dictionary keys
        q_lower = query.lower()
        q_lower_with_frame = f"{q_lower}frame"
        q_lower_without_frame = q_lower[:-5] if q_lower.endswith("frame") else q_lower

        for k, v in self.defaults.items():
            k_name = k if isinstance(k, str) else getattr(k, "__name__", str(k))
            k_clean = k_name.strip().lower()

            if k_clean == q_lower:
                return v
            if k_clean == q_lower_with_frame:
                return v
            if k_clean == q_lower_without_frame:
                return v

        return None


# -----------------------------------------------------------------------------
# Profile Manager Singleton
# -----------------------------------------------------------------------------

class ProfileManager:
    """Central singleton engine managing loaded profiles and the active profile context."""

    _profiles: Dict[str, VisualiserProfile] = {}
    _active_profile: Optional[VisualiserProfile] = None

    @classmethod
    def register(cls, profile: VisualiserProfile, set_active: bool = False) -> None:
        cls._profiles[profile.name] = profile
        print("[*] ProfileManager.register >",profile.name)
        if set_active or cls._active_profile is None:
            cls._active_profile = profile

    @classmethod
    def set_active(cls, name_or_profile: Union[str, VisualiserProfile]) -> VisualiserProfile:
        if isinstance(name_or_profile, VisualiserProfile):
            cls._profiles[name_or_profile.name] = name_or_profile
            cls._active_profile = name_or_profile
            return cls._active_profile

        if isinstance(name_or_profile, str):
            if name_or_profile not in cls._profiles:
                raise KeyError(f"Profile '{name_or_profile}' is not registered in ProfileManager.")
            cls._active_profile = cls._profiles[name_or_profile]
            return cls._active_profile

        raise TypeError(f"Expected VisualiserProfile or str, got {type(name_or_profile)}")

    @classmethod
    def get_active(cls) -> VisualiserProfile:
        if cls._active_profile is None:
            # Fallback to default generic profile if none registered yet
            cls._active_profile = VisualiserProfile(name="Default", active_theme_name="hifi")
            cls.register(cls._active_profile, set_active=True)
        return cls._active_profile

    @classmethod
    def get(cls, name: str) -> Optional[VisualiserProfile]:
        return cls._profiles.get(name)

    @classmethod
    def reset(cls) -> None:
        cls._profiles.clear()
        cls._active_profile = None

    @classmethod
    def resolve_color(
        cls,
        token_or_rgb: Union[ThemeColour, Tuple[int, int, int], Tuple[int, int, int, int], str]
    ) -> RGB:
        return cls.get_active().resolve_color(token_or_rgb)

    @classmethod
    def resolve_color_float(cls, token_or_rgb: Any) -> Tuple[float, float, float]:
        return cls.get_active().resolve_color_float(token_or_rgb)

    @classmethod
    def get_default_visuals(cls, component: Union[Type, str]) -> Optional[Any]:
        return cls.get_active().get_default_visuals(component)

    @classmethod
    def switch_theme(cls, theme_name_or_palette: Union[str, ThemePalette]) -> None:
        cls.get_active().set_theme(theme_name_or_palette)

    @classmethod
    def list_profiles(cls) -> list[VisualiserProfile]:
        """Return list of all registered profiles."""
        return list(cls._profiles.values())

    @classmethod
    def list_profile_names(cls) -> list[VisualiserProfile]:
        """Return list of all registered profile names."""
        return list(cls._profiles.keys())

    @classmethod
    def cycle_profile(cls, delta: int = 1) -> VisualiserProfile:
        """Cycle active profile by delta (+1 for next, -1 for previous)."""
        profiles = cls.list_profiles()
        if not profiles:
            return cls.get_active()

        current = cls.get_active()
        names = [p.name for p in profiles]
        try:
            curr_idx = names.index(current.name)
        except ValueError:
            curr_idx = 0

        new_idx = (curr_idx + delta) % len(profiles)
        new_profile = profiles[new_idx]
        cls.set_active(new_profile)
        return new_profile