"""
Atmospheric Surface & Background Presets.
GPU background pipeline combining solid/gradient tones, film grain noise,
volumetric vapour clouds, starfield drifts, and edge-lit bezels.
"""

from __future__ import annotations

from ..styles.styles import (
    BackgroundStyle,
    CloudStyle,
    EdgeLightStyle,
    NoiseStyle,
    StarfieldStyle,
    VignetteStyle,
)


# 1. Brushed Dark Aluminium Chassis (Subtle horizontal grain noise and gentle corner falloff)
BRUSHED_ALUMINIUM_BACKGROUND = BackgroundStyle(
    colour=(0.06, 0.06, 0.07, 1.0),
    secondary_colour=(0.02, 0.02, 0.03, 1.0),
    gradient_angle_deg=90.0,
    noise=NoiseStyle(
        enabled=True,
        intensity=0.04,
        monochrome=True,
        grain_size_px=1.2,
    ),
    vignette=VignetteStyle(
        enabled=True,
        radius=0.85,
        softness=0.45,
        intensity=0.60,
    ),
)

# 2. Deep Space Cosmic Starfield (Floating micro-particle stars on pure OLED black)
DEEP_SPACE_STARFIELD_BACKGROUND = BackgroundStyle(
    colour=(0.00, 0.00, 0.01, 1.0),
    starfield=StarfieldStyle(
        enabled=True,
        star_count=180,
        speed=0.05,
        drift_direction_deg=220.0,
        twinkle_speed=1.5,
        max_size_px=2.0,
        colour=(0.85, 0.92, 1.0, 0.8),
    ),
    vignette=VignetteStyle(
        enabled=True,
        radius=0.90,
        softness=0.30,
        intensity=0.80,
    ),
)

# 3. Hot Valve Vacuum Tube Vapour (Volumetric warm glow shifting behind instruments)
HOT_VALVE_VAPOUR_BACKGROUND = BackgroundStyle(
    colour=(0.04, 0.02, 0.01, 1.0),
    secondary_colour=(0.10, 0.03, 0.01, 1.0),
    gradient_angle_deg=45.0,
    clouds=CloudStyle(
        enabled=True,
        octaves=3,
        speed=0.08,
        scale=2.2,
        density=0.35,
        colour=(0.85, 0.35, 0.05, 0.15),
    ),
    vignette=VignetteStyle(
        enabled=True,
        radius=0.75,
        softness=0.55,
        intensity=0.70,
    ),
)

# 4. Studio Rack Mount Bezel (Edge-lit optical acrylic frame on dark graphite)
STUDIO_RACK_BEZEL_BACKGROUND = BackgroundStyle(
    colour=(0.08, 0.08, 0.09, 1.0),
    edge_light=EdgeLightStyle(
        enabled=True,
        inset_px=4.0,
        thickness_px=2.0,
        colour=(0.15, 0.70, 0.95, 0.50),
        bloom_spread=8.0,
    ),
    noise=NoiseStyle(
        enabled=True,
        intensity=0.025,
        monochrome=True,
        grain_size_px=1.0,
    ),
    vignette=VignetteStyle(
        enabled=True,
        radius=0.80,
        softness=0.40,
        intensity=0.50,
    ),
)

# 5. Minimal Dark Vignette (Clean studio backdrop with zero chromatic noise)
MINIMAL_DARK_VIGNETTE_BACKGROUND = BackgroundStyle(
    colour=(0.03, 0.03, 0.035, 1.0),
    secondary_colour=(0.01, 0.01, 0.015, 1.0),
    gradient_angle_deg=0.0,
    vignette=VignetteStyle(
        enabled=True,
        radius=0.70,
        softness=0.60,
        intensity=0.85,
    ),
)


class BackgroundPresets:
    """Namespace for atmospheric background style lookups."""

    BRUSHED_ALUMINIUM = BRUSHED_ALUMINIUM_BACKGROUND
    STARFIELD = DEEP_SPACE_STARFIELD_BACKGROUND
    VALVE_VAPOUR = HOT_VALVE_VAPOUR_BACKGROUND
    STUDIO_BEZEL = STUDIO_RACK_BEZEL_BACKGROUND
    MINIMAL_DARK = MINIMAL_DARK_VIGNETTE_BACKGROUND