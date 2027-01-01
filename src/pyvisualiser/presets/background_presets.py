"""
Background & Atmosphere Presets (`background_presets.py`)
=========================================================
Predefined background styles for multi-pass OpenGL rendering, edge lighting,
procedural starfields, stardrives, and cloud fields.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations

from dataclasses import dataclass
from ..styles.styles import (
    BackgroundStyle,
    VignetteStyle,
    NoiseStyle,
    AmbientGlowStyle,
    ReactiveGlowStyle,
    PeakAccentStyle,
    StarfieldStyle,
    StardriveStyle,
    CloudStyle,
    EdgeLightStyle,
    ShadowStyle,
    ImageStyle
)

class AmbientGlowPresets:

    VUGLOW =AmbientGlowStyle(
        colour="foreground",
        radius=0.2, 
        softness=0.5)

    BIGGLOW =AmbientGlowStyle(
        colour="foreground",
        radius=0.4, 
        softness=0.7)

class EdgeLightPresets:
    DEFAULT = EdgeLightStyle(
            enabled=True,
            intensity=0.6,
            width=0.3,
            softness=1.0,
            audio_reactivity=0
    )

    SUBTLE = EdgeLightStyle(
            enabled=True,
            intensity=0.4,
            width=0.1,
            softness=0.5,
            audio_reactivity=0
    )

    STRONG = EdgeLightStyle(
            enabled=True,
            intensity=0.8,
            width=0.3,
            softness=1.8,
            audio_reactivity=0
        )

class ShadowPresets:
    BACK_GLOW = ShadowStyle(colour="background", opacity=0.3, softness=0.5, offset=(0.0, 0.0))

    IMAGE_GLOW = ShadowStyle(colour='foreground', softness=0.2, opacity=0.8, offset=(0.0, 0.0))

#-----------------------------------
class BackgroundPresets:
    """Curated presets for background atmospheres, shaders, and lighting."""

    # 1. Pure OLED Black Void with Subtle Edge Lighting
    OLED_PURE_BLACK = BackgroundStyle(
        colour="background",
        texture_style=ImageStyle(opacity=0.8),
        texture_path="carbonfibre.jpg",
        ambient_glow=AmbientGlowStyle(colour="light",radius=0.3, softness=0.5),
        colour_opacity=0,
        edge_light=EdgeLightPresets.STRONG
    )

    VU_BACKLIGHT = BackgroundStyle(
        colour="background",
        ambient_glow=AmbientGlowPresets.VUGLOW,
        colour_opacity=0.7,
        # shadow=ShadowPresets.IMAGE_GLOW

    )
    VU_GLOW = VU_BACKLIGHT
    

    # 2. Cinematic Warm Vignette with Film Grain Noise
    CINEMATIC_VIGNETTE = BackgroundStyle(
        colour="dark",
        colour_opacity=1.0,
        vignette=VignetteStyle(strength=0.8, radius=0.4, softness=0.6),
        noise=NoiseStyle(strength=0.15, speed=1.0)
    )

    # 3. Deep Space Starfield Drift
    STARFIELD_DRIFT = BackgroundStyle(
        colour="background",
        colour_opacity=0.9,
        starfield=StarfieldStyle(density=60.0, speed=0.4),
        vignette=VignetteStyle(strength=0.5, radius=0.7, softness=0.5)
    )

    # 4. Hyperdrive Stardrive Warp (Audio-Reactive)
    STARDRIVE_WARP = BackgroundStyle(
        colour="background",
        colour_opacity=0.95,
        stardrive=StardriveStyle(
            density=120.0,
            speed=1.5,
            warp_sensitivity=0.8,
            comet_length=0.7
        ),
        vignette=VignetteStyle(strength=0.7, radius=0.5, softness=0.8)
    )

    # 5. Volumetric Vapor Cloud Atmosphere
    VAPOR_CLOUD = BackgroundStyle(
        colour="background",
        colour_opacity=1.0,
        cloud=CloudStyle(opacity=0.6),
        ambient_glow=AmbientGlowStyle(colour="light", opacity=0.4, radius=1.2, softness=0.8)
    )

    # 6. Audio-Reactive Pulse Ambient Stage
    REACTIVE_STAGE = BackgroundStyle(
        colour="dark",
        colour_opacity=1.0,
        ambient_glow=AmbientGlowStyle(colour="mid", opacity=0.5, radius=1.5, softness=0.7),
        reactive_glow=ReactiveGlowStyle(colour="light", threshold=0.3, attack=0.6, decay=0.2),
        peak_accent=PeakAccentStyle(colour="alert", threshold=0.85)
    )

    SOFT_GLOW = BackgroundStyle(
        shadow=ShadowStyle(colour='alert', softness=0.5, opacity=0.5, offset=(0.0, 0.0))
    )

    VUBACKGROUND = BackgroundStyle(
        colour='background', colour_opacity=0.1, 
        ambient_glow=AmbientGlowPresets.VUGLOW,
        texture_style=ImageStyle(opacity=0.5), 
        texture_path='particles.jpg')

    ARCHBACKGROUND = BackgroundStyle(
        texture_path='particles.jpg',
        texture_style=ImageStyle(opacity=0.3),
        # colour='background', 
        # colour_opacity=0.9, 
        cloud = CloudStyle(opacity=0.6),
        edge_light=EdgeLightPresets.DEFAULT,
        ambient_glow=AmbientGlowPresets.BIGGLOW
    )

    BALATROBACKGROUND = BackgroundStyle(
            colour='background', 
            colour_opacity=0.1, 
            shader='balatro',
            # shader='pinkball',
            # shader='milkdrop',
            edge_light=EdgeLightPresets.DEFAULT,
            ambient_glow=AmbientGlowPresets.BIGGLOW
    )

    CSSLIKE = BackgroundStyle(
            colour='dark', 
            colour_opacity=0.3, 
            # shader='balatro',
            # shader='pinkball',
            # shader='milkdrop',
            # edge_light=EdgeLightPresets.DEFAULT,
            # ambient_glow=AmbientGlowPresets.BIGGLOW
    )

    # Aliases
    OLED = OLED_PURE_BLACK
    VIGNETTE = CINEMATIC_VIGNETTE
    STARFIELD = STARFIELD_DRIFT
    STARDRIVE = STARDRIVE_WARP
    CLOUD = VAPOR_CLOUD
    STAGE = REACTIVE_STAGE
    DEFAULT = ARCHBACKGROUND


seen: set[int] = set()
BackgroundPresetList: list[BackgroundStyle] = []

for obj in vars(BackgroundPresets).values():
    if isinstance(obj, BackgroundStyle) and id(obj) not in seen:
        seen.add(id(obj))
        BackgroundPresetList.append(obj)

# class BackgroundStyle:
#     colour: str = 'background'
#     colour_opacity: float = 1.0
#     texture_path: Optional[str] = None
#     texture_style: ImageStyle = field(default_factory=lambda: ImageStyle(opacity=0.5))
#     vignette: Union[VignetteStyle, bool] = False
#     noise: Union[NoiseStyle, bool] = False
#     ambient_glow: Union[AmbientGlowStyle, bool] = False
#     reactive_glow: Union[ReactiveGlowStyle, bool] = False
#     peak_accent: Union[PeakAccentStyle, bool] = False
#     starfield: Optional[StarfieldStyle] = None
#     stardrive: Optional[StardriveStyle] = None
#     cloud: Union[CloudStyle, bool] = False
#     edge_light: Union[EdgeLightStyle, bool] = False
#     shader: Union[str, bool] = False
#     shadow: Optional[ShadowStyle] = None