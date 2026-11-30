"""
GLSL Shader Presets (`shader_presets.py`)
=========================================
Predefined configurations for emissive GPU background and hero visualizer shaders.
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from __future__ import annotations
from ..styles.styles import ShaderStyle


class ShaderPresets:
    """Standardized configurations for ShaderFrame instances."""

    LIQUID_ORB = ShaderStyle(
        shader_name='liquidorb',
        colour='mid',
        speed_multiplier=1.0,
        fold_offset=0.5,
        audio_reactivity=1.0
    )

    SUPERNOVA = ShaderStyle(
        shader_name='supernova',
        colour='light',
        speed_multiplier=1.2,
        fold_offset=0.4,
        audio_reactivity=1.2
    )

    WARPING = ShaderStyle(
        shader_name='warping',
        colour='dark',
        speed_multiplier=0.8,
        fold_offset=0.6,
        audio_reactivity=0.8
    )

    BALATRO = ShaderStyle(
        shader_name='balatro',
        colour='mid',
        speed_multiplier=1.0,
        fold_offset=0.5,
        audio_reactivity=1.0
    )

    MILKDROP = ShaderStyle(
        shader_name='milkdrop',
        colour='light',
        speed_multiplier=1.0,
        fold_offset=0.5,
        audio_reactivity=1.1
    )

seen: set[int] = set()
ShaderPresetList: list[ShaderStyle] = []

for obj in vars(ShaderPresets).values():
    if isinstance(obj, ShaderStyle) and id(obj) not in seen:
        seen.add(id(obj))
        ShaderPresetList.append(obj)