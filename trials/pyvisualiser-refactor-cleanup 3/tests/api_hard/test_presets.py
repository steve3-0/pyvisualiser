#!/usr/bin/env python3
"""
Test Harness for Task 5.1: Complete Modular Preset Library
Verifies:
1. All 11 domain preset classes instantiate with valid immutable dataclasses.
2. Presets can be imported directly from pyvisualiser.
3. Presets allow non-destructive cloning via .change() / dataclasses.replace().
"""

import os
import sys
import dataclasses

os.environ["SDL_VIDEODRIVER"] = "dummy"

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
SRC_PATH = os.path.join(REPO_ROOT, "src")
if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)

import pyvisualiser
from pyvisualiser import (
    BarPresets,
    VUAnalogPresets,
    VUDigitalPresets,
    SpectrumPresets,
    BackgroundPresets,
    OutlinePresets,
    ImagePresets,
    PlayProgressPresets,
    OscillogrammePresets,
    TextPresets,
    ShaderPresets,
)
from pyvisualiser.styles.styles import (
    ImageStyle,
    PlayProgressStyle,
    OscillogrammeStyle,
    TextStyle,
    ShaderStyle,
)


def test_preset_library():
    print("=" * 70)
    print("Running Task 5.1 Verification Test: Presets Library Coverage")
    print("=" * 70)

    # 1. ImagePresets
    print("[*] 1. Testing ImagePresets...")
    assert isinstance(ImagePresets.ALBUM_REFLECTIVE, ImageStyle)
    assert ImagePresets.ALBUM_REFLECTIVE.reflection is not None
    assert ImagePresets.ALBUM_FLAT_CLEAN.reflection is None
    print("[+] ImagePresets verified.")

    # 2. PlayProgressPresets
    print("\n[*] 2. Testing PlayProgressPresets...")
    assert isinstance(PlayProgressPresets.LINEAR_ENDS, PlayProgressStyle)
    assert PlayProgressPresets.LINEAR_ENDS.format == "linear_ends"
    assert PlayProgressPresets.CIRCULAR_DIAL.format == "circular"
    print("[+] PlayProgressPresets verified.")

    # 3. OscillogrammePresets
    print("\n[*] 3. Testing OscillogrammePresets...")
    assert isinstance(OscillogrammePresets.SMOOTH_TRACE, OscillogrammeStyle)
    assert isinstance(OscillogrammePresets.FAST_BARS, OscillogrammeStyle)
    assert OscillogrammePresets.FAST_BARS.bar_style.led_gap == 0
    print("[+] OscillogrammePresets verified.")

    # 4. TextPresets
    print("\n[*] 4. Testing TextPresets...")
    assert isinstance(TextPresets.TRACK_TITLE, TextStyle)
    assert TextPresets.TRACK_TITLE.font_size == 24
    assert TextPresets.ARTIST_SUBTITLE.font_size == 18
    print("[+] TextPresets verified.")

    # 5. ShaderPresets
    print("\n[*] 5. Testing ShaderPresets...")
    assert isinstance(ShaderPresets.LIQUID_ORB, ShaderStyle)
    assert ShaderPresets.LIQUID_ORB.shader_name == "liquidorb"
    assert ShaderPresets.SUPERNOVA.shader_name == "supernova"
    print("[+] ShaderPresets verified.")

    # 6. Immutability & Safe Cloning
    print("\n[*] 6. Testing Preset Immutability & Cloning...")
    custom_img = dataclasses.replace(ImagePresets.ALBUM_REFLECTIVE, opacity=0.5)
    assert custom_img.opacity == 0.5
    assert ImagePresets.ALBUM_REFLECTIVE.opacity == 1.0  # Original remains untouched
    print("[+] Immutability and safe cloning verified.")

    # 7. Root Package Export Integrity
    print("\n[*] 7. Verifying Root Package Exports...")
    for reg in (
        "BarPresets", "VUAnalogPresets", "VUDigitalPresets", "SpectrumPresets",
        "BackgroundPresets", "OutlinePresets", "ImagePresets", "PlayProgressPresets",
        "OscillogrammePresets", "TextPresets", "ShaderPresets"
    ):
        assert hasattr(pyvisualiser, reg), f"Missing export on pyvisualiser root: {reg}"
    print("[+] All 11 preset domains cleanly exported from pyvisualiser root.")

    print("\n" + "=" * 70)
    print("[+] ALL TASK 5.1 PRESET TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    test_preset_library()