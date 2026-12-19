"""
pyvisualiser.core.profile
Profile specifications and ProfileManager for hardware context, theme binding,
and screen priority resolution.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Tuple, Type, Union, List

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
    screens: Optional[List[Any]] = None  # Pre-defined screen list for this profile

    _cached_palette: Optional[ThemePalette] = field(default=None, init=False, repr=False)

    background: Optional[Any] = None
    outline: Optional[Any] = None

    def __post_init__(self) -> None:
        self._bind_theme(self.active_theme_name)

    def _bind_theme(self, theme_name_or_palette: Union[str, ThemePalette]) -> None:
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
        if self._cached_palette is None:
            self._bind_theme(self.active_theme_name)
        assert self._cached_palette is not None
        return self._cached_palette

    def set_theme(self, theme_name_or_palette: Union[str, ThemePalette]) -> None:
        self._bind_theme(theme_name_or_palette)

    def resolve_color(
        self,
        token_or_rgb: Union[ThemeColour, Tuple[int, int, int], Tuple[int, int, int, int], str]
    ) -> RGB:
        if token_or_rgb is None:
            return (0, 0, 0)
        if isinstance(token_or_rgb, (tuple, list)):
            if len(token_or_rgb) in (3, 4):
                return (int(token_or_rgb[0]), int(token_or_rgb[1]), int(token_or_rgb[2]))
            raise ValueError(f"RGB tuple must have 3 or 4 elements, got {len(token_or_rgb)}")
        if isinstance(token_or_rgb, (ThemeColour, str)):
            return self.theme.get_rgb(token_or_rgb)

        raise TypeError(f"Cannot resolve color from type: {type(token_or_rgb)}")

    def resolve_color_float(
        self,
        token_or_rgb: Union[ThemeColour, Tuple[int, int, int], Tuple[int, int, int, int], str]
    ) -> Tuple[float, float, float]:
        r, g, b = self.resolve_color(token_or_rgb)
        return (r / 255.0, g / 255.0, b / 255.0)

    def register_default(self, component: Union[Type, str], preset_or_visuals: Any) -> None:
        key = component if isinstance(component, str) else component.__name__
        self.defaults[key] = preset_or_visuals

    def get_default_visuals(self, component: Union[Type, str, Any]) -> Optional[Any]:
        if not self.defaults:
            return None

        if component in self.defaults:
            return self.defaults[component]

        name = component if isinstance(component, str) else getattr(component, "__name__", str(component))
        if name in self.defaults:
            return self.defaults[name]

        if f"{name}Frame" in self.defaults:
            return self.defaults[f"{name}Frame"]
        if name.endswith("Frame") and name[:-5] in self.defaults:
            return self.defaults[name[:-5]]

        style_type = getattr(component, "STYLE_TYPE", None)
        if style_type is not None:
            if style_type in self.defaults:
                return self.defaults[style_type]
            if style_type.__name__ in self.defaults:
                return self.defaults[style_type.__name__]

        if name.lower() in ("outline", "outlineframe"):
            for alt in ("Outline", "OutlineFrame", "OutlineStyle"):
                if alt in self.defaults:
                    return self.defaults[alt]

        if name.lower() in ("background", "backgroundframe"):
            for alt in ("Background", "BackgroundFrame", "BackgroundStyle"):
                if alt in self.defaults:
                    return self.defaults[alt]

        q_lower = name.strip().lower()
        for k, v in self.defaults.items():
            k_name = k if isinstance(k, str) else getattr(k, "__name__", str(k))
            if k_name.strip().lower() == q_lower:
                return v

        return None


class ProfileManager:
    """Central singleton engine managing loaded profiles and screen priorities."""

    _profiles: Dict[str, VisualiserProfile] = {}
    _profile_screens_override: Dict[str, List[Any]] = {}
    _active_profile: Optional[VisualiserProfile] = None

    @classmethod
    def register(
        cls,
        profile: VisualiserProfile,
        set_active: bool = False,
        screens: Optional[List[Any]] = None
    ) -> None:
        cls._profiles[profile.name] = profile
        if screens is not None:
            cls._profile_screens_override[profile.name] = list(screens)
        print("[*] ProfileManager.register >", profile.name)
        if set_active or cls._active_profile is None:
            cls._active_profile = profile

    @classmethod
    def get_screens_override(cls, profile_name: str) -> Optional[List[Any]]:
        return cls._profile_screens_override.get(profile_name)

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
            cls._active_profile = VisualiserProfile(name="Default", active_theme_name="hifi")
            cls.register(cls._active_profile, set_active=True)
        return cls._active_profile

    @classmethod
    def get(cls, name: str) -> Optional[VisualiserProfile]:
        return cls._profiles.get(name)

    @classmethod
    def reset(cls) -> None:
        cls._profiles.clear()
        cls._profile_screens_override.clear()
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
        return list(cls._profiles.values())

    @classmethod
    def list_profile_names(cls) -> list[VisualiserProfile]:
        return list(cls._profiles.keys())

    @classmethod
    def cycle_profile(cls, delta: int = 1) -> VisualiserProfile:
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