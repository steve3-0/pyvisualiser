#!/usr/bin/env python3
"""
Test Harness for Task 5.4: Presets & Profile Binding Validation
Verifies:
1. ProfileManager correctly stores and retrieves VisualiserProfile instances.
2. VisualiserProfile resolves default presets for all component types ("VUDialMeter", "SpectrumFrame", etc.).
3. ThemeRegistry successfully retrieves color palettes.
"""

import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
SRC_PATH = os.path.join(REPO_ROOT, "src")
if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)

import pygame
pygame.init()

from pyvisualiser.styles.profiles import ProfileManager, VisualiserProfile
from pyvisualiser.styles.colour_palette import ThemeRegistry
from pyvisualiser.presets import (
    VUAnalogPresets, SpectrumPresets, ImagePresets, ShaderPresets
)


def test_presets_and_profiles():
    print("=" * 70)
    print("Running Task 5.4 Verification Test: Presets & Profiles Integration")
    print("=" * 70)

    # 1. Test Theme Registry
    print("[*] Test 1: Testing ThemeRegistry...")
    theme = ThemeRegistry.get("ocean")
    assert theme.name == "ocean"
    assert theme.background == (0, 34, 54)
    print("[+] ThemeRegistry verified.")

    # 2. Test Profile Initialization & Preset Defaults
    print("\n[*] Test 2: Testing VisualiserProfile & Component Preset Mappings...")
    profile = VisualiserProfile(
        name="Test Preamp Profile",
        target_resolution=(1280, 400)
    )
    ProfileManager.set_profile(profile)

    active_prof = ProfileManager.get_profile()
    assert active_prof.name == "Test Preamp Profile"

    # Verify preset resolution through profile
    vu_default = active_prof.get_default_visuals("VUDialMeter")
    assert vu_default == VUAnalogPresets.NEVE

    spec_default = active_prof.get_default_visuals("SpectrumFrame")
    assert spec_default == SpectrumPresets.OCTAVE_31

    shader_default = active_prof.get_default_visuals("ShaderFrame")
    assert shader_default == ShaderPresets.LIQUID_ORB
    print("[+] Profile preset lookup bindings verified.")

    print("\n" + "=" * 70)
    print("[+] TASK 5.4 TEST PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    test_presets_and_profiles()