"""
Geometry Frame Outlines & Chassis Border Presets.
SDF rounded and chamfered vector borders for structural containers and cutouts.
"""

from __future__ import annotations

from ..base_defs import ThemeColour
from ..styles.styles import OutlineStyle


# 1. Chamfered Precision Hardware Cutout (Inner bevel shadow with crisp top highlight)
CHAMFERED_HARDWARE_OUTLINE = OutlineStyle(
    thickness_px=1.5,
    colour=(0.28, 0.28, 0.32, 1.0),
    border_radius_px=6.0,
    glow_intensity=0.0,
    glow_colour=(0.0, 0.0, 0.0, 0.0),
    chamfer_top_light=(0.60, 0.60, 0.65, 0.8),
    chamfer_bottom_shadow=(0.02, 0.02, 0.03, 0.9),
)

# 2. Glowing Neon Cyberpunk Border (Emissive cyan perimeter driving bloom pass)
GLOWING_NEON_CHASSIS_OUTLINE = OutlineStyle(
    thickness_px=2.0,
    colour=(0.10, 0.90, 1.00, 1.0),
    border_radius_px=8.0,
    glow_intensity=0.85,
    glow_colour=(0.05, 0.80, 1.00, 0.75),
    glow_radius_px=12.0,
)

# 3. Precision Thin Hairline (Subtle 1px boundary for modern high-DPI panels)
PRECISION_HAIRLINE_OUTLINE = OutlineStyle(
    thickness_px=1.0,
    colour=(1.0, 1.0, 1.0, 0.12),
    border_radius_px=4.0,
    glow_intensity=0.0,
    glow_colour=(0.0, 0.0, 0.0, 0.0),
)

# 4. Double Pinstripe Studio Console (Double-track border reminiscent of vintage rack units)
DOUBLE_PINSTRIPE_OUTLINE = OutlineStyle(
    thickness_px=1.5,
    colour=(0.75, 0.68, 0.45, 0.85),
    border_radius_px=4.0,
    double_border=True,
    double_border_gap_px=3.0,
    glow_intensity=0.15,
    glow_colour=(0.75, 0.68, 0.45, 0.30),
)

# 5. Valve Tube Amp Cage Outline (Warm amber glowing boundary)
VALVE_CAGE_OUTLINE = OutlineStyle(
    thickness_px=2.0,
    colour=(1.0, 0.55, 0.15, 0.90),
    border_radius_px=10.0,
    glow_intensity=0.60,
    glow_colour=(1.0, 0.45, 0.05, 0.50),
    glow_radius_px=8.0,
)


class OutlinePresets:
    """Namespace for container outline style lookups."""

    CHAMFERED_HARDWARE = CHAMFERED_HARDWARE_OUTLINE
    GLOWING_NEON = GLOWING_NEON_CHASSIS_OUTLINE
    PRECISION_HAIRLINE = PRECISION_HAIRLINE_OUTLINE
    DOUBLE_PINSTRIPE = DOUBLE_PINSTRIPE_OUTLINE
    VALVE_CAGE = VALVE_CAGE_OUTLINE