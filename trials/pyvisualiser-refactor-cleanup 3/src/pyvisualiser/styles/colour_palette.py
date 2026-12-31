"""
pyvisualiser - Modernised Theme Palette Engine
==============================================

Provides validated, immutable ThemePalette dataclasses, a global ThemeRegistry,
and backwards-compatible dictionary lookups for Colour.
"""

from dataclasses import dataclass, field
from typing import Tuple, Dict, Union, Any
from pyvisualiser.styles.base_defs import ThemeColour

RGB = Tuple[int, int, int]


@dataclass(frozen=True)
class ThemePalette:
    """Immutable, validated semantic colour scheme for pyvisualiser profiles."""
    name: str
    foreground: RGB
    background: RGB
    light: RGB
    mid: RGB
    dark: RGB
    alert: RGB
    gradient_range: Tuple[RGB, ...]

    def get_rgb(self, role: Union[ThemeColour, str]) -> RGB:
        """Resolves an RGB tuple from a ThemeColour enum or string."""
        clean_role = str(role).lower().replace("themecolour.", "")
        if hasattr(self, clean_role):
            return getattr(self, clean_role)
        raise KeyError(f"Theme '{self.name}' has no colour role '{clean_role}'")

    def to_legacy_dict(self) -> Dict[str, Any]:
        """Converts to legacy dictionary representation for framecore.Colour backwards compatibility."""
        return {
            'foreground': list(self.foreground),
            'background': list(self.background),
            'light': list(self.light),
            'mid': list(self.mid),
            'dark': list(self.dark),
            'alert': list(self.alert),
            'range': [list(c) for c in self.gradient_range]
        }


class ThemeRegistry:
    """Global registry of built-in and user-defined colour themes."""
    _themes: Dict[str, ThemePalette] = {}

    @classmethod
    def register(cls, palette: ThemePalette) -> None:
        cls._themes[palette.name.lower()] = palette

    @classmethod
    def get(cls, name: str) -> ThemePalette:
        key = name.lower()
        if key not in cls._themes:
            # Fallback to default 'hifi'
            return cls._themes.get("hifi", cls._default_hifi())
        return cls._themes[key]

    @classmethod
    def all_themes(cls) -> Dict[str, ThemePalette]:
        return dict(cls._themes)

    @staticmethod
    def _default_hifi() -> ThemePalette:
        return ThemePalette(
            name="hifi",
            foreground=(230, 240, 255),
            background=(0, 15, 30),
            light=(0, 190, 240),
            mid=(40, 80, 160),
            dark=(30, 45, 65),
            alert=(0, 191, 255),
            gradient_range=((30, 45, 65), (40, 80, 160), (0, 120, 200), (0, 191, 255), (240, 255, 255))
        )


# --- Register Core Built-In Themes ---

white = (255, 255, 255)
grey = (125, 125, 125)
green = (0, 128, 0)
amber = (255, 215, 0)
red = (255, 0, 0)
purple = (128, 0, 128)
blue = (0, 0, 255)
black = (0, 0, 0)
yellow = (255, 255, 0)

# ThemeRegistry.register(ThemePalette(
#     name="hifi",
#     foreground=(230, 240, 255),
#     background=(0, 15, 30),
#     light=(0, 190, 240),
#     mid=(40, 80, 160),
#     dark=(30, 45, 65),
#     alert=(0, 191, 255),
#     gradient_range=((30, 45, 65), (40, 80, 160), (0, 120, 200), (0, 191, 255), (240, 255, 255))
# ))

ThemeRegistry.register(ThemePalette(
    name="hifi",
    foreground=(230, 240, 255),
    background=(0, 15, 30),
    light=(0, 190, 240),
    mid=(40, 80, 160),
    dark=(30, 45, 65),
    alert=(0, 191, 255),
    gradient_range=(
        # (10, 25, 55),    # Deep Inky Blue
        # (20, 60, 120),   # Rich Cobalt Blue
        # (0, 110, 190),   # Medium Azure
        # (0, 180, 230),   # Electric Cyan
        # (130, 225, 255), # Soft Ice Blue
        # (240, 250, 255)  # White-Hot Peak
        # (10, 30, 80),    # Deep Midnight Blue
        # (0, 130, 180),   # Electric Teal
        # (0, 200, 220),   # Bright Cyan
        # (255, 180, 0),   # Warm Amber (adds striking contrast)
        # (255, 255, 255)  # White-Hot Peak
        (15, 15, 45),    # Deep Indigo / Midnight
        (30, 75, 150),   # Royal Blue
        (0, 140, 210),   # Vivid Cerulean
        (50, 215, 255),  # Glowing Aqua
        (200, 245, 255), # Pale Frost
        (255, 255, 255)  # Pure White
    )
))

ThemeRegistry.register(ThemePalette(
    name="std",
    foreground=white,
    background=(10, 5, 5),
    light=(120, 0, 0),
    mid=grey,
    dark=(50, 50, 50),
    alert=red,
    gradient_range=(green, amber, red, purple)
))

ThemeRegistry.register(ThemePalette(
    name="meter1",
    foreground=white,
    background=(10, 10, 10),
    light=(200, 200, 200),
    mid=grey,
    dark=(50, 50, 50),
    alert=red,
    gradient_range=(white, red, grey)
))

ThemeRegistry.register(ThemePalette(
    name="meter2",
    foreground=(26, 24, 22),
    background=(253, 245, 230),
    light=(255, 252, 224),
    mid=(140, 126, 109),
    dark=(61, 54, 45),
    alert=(192, 57, 43),
    gradient_range=((50, 50, 50), (200, 0, 0))
))

ThemeRegistry.register(ThemePalette(
    name="ocean",
    foreground=(242, 247, 183),
    background=(0, 34, 54),
    light=(167, 231, 173),
    mid=(19, 135, 177),
    dark=(0, 54, 74),
    alert=(82, 208, 187),
    gradient_range=((0, 54, 74), (17, 96, 128), (19, 135, 177), (0, 173, 209), (82, 208, 187), (167, 231, 173), (242, 247, 183))
))

ThemeRegistry.register(ThemePalette(
    name="space",
    foreground=(243, 223, 193),
    background=black,
    light=(54, 143, 139),
    mid=(63, 89, 156),
    dark=(39, 70, 144),
    alert=purple,
    gradient_range=((27, 38, 79), (39, 70, 144), (63, 89, 156), (54, 143, 139), (243, 223, 193))
))

ThemeRegistry.register(ThemePalette(
    name="tea",
    foreground=(248, 141, 173),
    background=(29, 47, 111),
    light=(249, 233, 236),
    mid=(250, 199, 72),
    dark=(131, 144, 250),
    alert=white,
    gradient_range=((29, 47, 111), (131, 144, 250), (250, 199, 72), (249, 233, 236), (248, 141, 173))
))

ThemeRegistry.register(ThemePalette(
    name="zomp",
    foreground=(192, 212, 97),
    background=(46, 64, 87),
    light=(174, 247, 142),
    mid=(202, 255, 185),
    dark=(102, 161, 130),
    alert=white,
    gradient_range=((46, 64, 87), (102, 161, 130), (202, 255, 185), (174, 247, 142), (192, 212, 97))
))


# Legacy COLOUR_THEMES dictionary compatibility bridge
class _LegacyColourThemesDict(dict):
    def __getitem__(self, key):
        palette = ThemeRegistry.get(str(key))
        return palette.to_legacy_dict()

    def __contains__(self, key):
        return str(key).lower() in ThemeRegistry.all_themes()

COLOUR_THEMES = _LegacyColourThemesDict()