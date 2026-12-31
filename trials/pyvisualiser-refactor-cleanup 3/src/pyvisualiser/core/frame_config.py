"""
pyvisualiser - Frame Configuration
==================================

Strongly-typed, immutable configuration container for layout, hierarchy,
and styling across all Frame subclasses.
"""

from dataclasses import dataclass, replace
from typing import Optional, Tuple, Union, Any
from ..styles.base_defs import HorizontalAlign, VerticalAlign, CENTRED
from ..styles.styles import BackgroundStyle, OutlineStyle
from numpy import pi as PI



@dataclass(frozen=True)
class FrameConfig:
    scalers: Optional[Tuple[float, float]] = None
    align: Tuple[str, str] = CENTRED
    padding: int = 0
    margin: int = 0
    square: bool = False #DEPRECATED: Use lock_aspect=SQUARE instead
    lock_aspect: Union[float, bool, None] = None  # Accepts float, True, False, or None
    z_order: int = 0
    theme: Optional[str] = None
    background: Optional[Any] = None
    outline: Optional[Any] = None
    no_profile: bool = False

    def resolve_aspect_ratio(self, default_ratio: Optional[float] = None) -> Optional[float]:
        """Resolves lock_aspect configuration into a concrete float ratio or None."""
        if self.lock_aspect is True:
            # If set to True, use component default or square (1.0)
            return default_ratio if default_ratio is not None else 1.0
        if isinstance(self.lock_aspect, (int, float)) and self.lock_aspect > 0.0:
            return float(self.lock_aspect)
        if self.square:
            return 1.0
        return None

    def change(self, **changes) -> "FrameConfig":
        """
        Create a new FrameConfig based on this instance with specified attributes changed.
        
        Example:
            child_config = parent.config.clone(align=('centre', 'middle'), padding=10)
        """
        return replace(self, **changes)


    def __post_init__(self):
        # Default scalers to (1.0, 1.0) if None
        if self.scalers is not None:
            sw, sh = self.scalers
            if sw <= 0.0 or sh <= 0.0:
                raise ValueError(f"Frame scalers must be strictly positive floats, got {self.scalers}")
        else:
            object.__setattr__(self, "scalers", (1.0, 1.0))

        # Enforce non-negative padding
        if self.padding is not None:
            if self.padding < 0:
                object.__setattr__(self, "padding", 0)
        else:
            object.__setattr__(self, "padding", 0)

        # Enforce non-negative margin
        if self.margin is not None:
            if self.margin < 0:
                object.__setattr__(self, "margin", 0)
        else:
            object.__setattr__(self, "margin", 0)

    @classmethod
    def default(cls) -> "FrameConfig":
        """Default full-scale, centered configuration."""
        return cls()

    @classmethod
    def centered(
        cls,
        scalers: Tuple[float, float] = (1.0, 1.0),
        padding: int = 0,
        theme: Optional[str] = None,
        background: Optional[BackgroundStyle] = None,
        outline: Optional[OutlineStyle] = None,
    ) -> "FrameConfig":
        """Convenience constructor for centered frames."""
        return cls(
            scalers=scalers,
            align=(HorizontalAlign.CENTRE, VerticalAlign.MIDDLE),
            padding=padding,
            theme=theme,
            background=background,
            outline=outline,
        )

FullScale      = (1.0,1.0)
Centred        = ('centre', 'middle')
# Global sentinel for zero profile styling / raw primitive rendering
NOPROFILE = FrameConfig(no_profile=True, outline=False) 
SQUARE = 1.0  # Global sentinel for square aspect ratio