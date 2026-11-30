"""
tests/api_hard/test_profile_manager.py
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Verification suite for Task 6.1: ProfileManager & Theme Binding Harmonisation.
Runs via pytest or standalone via `python tests/api_hard/test_profile_manager.py`.
"""

from __future__ import annotations
import sys
import pytest

from pyvisualiser.core.profile import ProfileManager, VisualiserProfile
from pyvisualiser.styles.base_defs import ThemeColour
from pyvisualiser.styles.colour_palette import ThemePalette, ThemeRegistry
from pyvisualiser.profiles.embedded_hifi import EmbeddedHiFiProfile
from pyvisualiser.profiles.desktop_widget import DesktopWidgetProfile
from pyvisualiser.profiles.headless_test import HeadlessTestProfile


@pytest.fixture(autouse=True)
def reset_profiles():
    """Ensure test isolation across ProfileManager state."""
    ProfileManager.reset()
    yield
    ProfileManager.reset()


def test_profile_registration_and_activation() -> None:
    hifi = EmbeddedHiFiProfile()
    desktop = DesktopWidgetProfile()

    ProfileManager.register(hifi)
    ProfileManager.register(desktop)

    assert ProfileManager.get_active().name == "EmbeddedHiFi"

    ProfileManager.set_active("DesktopWidget")
    assert ProfileManager.get_active().name == "DesktopWidget"
    assert ProfileManager.get_active().target_resolution == (800, 480)

    ProfileManager.set_active(hifi)
    assert ProfileManager.get_active().name == "EmbeddedHiFi"
    assert ProfileManager.get_active().target_resolution == (1280, 400)


def test_theme_token_resolution() -> None:
    ProfileManager.register(EmbeddedHiFiProfile(), set_active=True)

    # Valid ThemeColour enum role (ALERT)
    alert_rgb = ProfileManager.resolve_color(ThemeColour.ALERT)
    assert isinstance(alert_rgb, tuple)
    assert len(alert_rgb) == 3
    assert alert_rgb == (0, 191, 255)  # Expected for hifi theme

    # String role
    bg_rgb = ProfileManager.resolve_color("background")
    assert isinstance(bg_rgb, tuple)
    assert bg_rgb == (0, 15, 30)       # Expected for hifi theme

    # Raw RGB and RGBA passthrough
    assert ProfileManager.resolve_color((255, 128, 0)) == (255, 128, 0)
    assert ProfileManager.resolve_color((255, 128, 0, 255)) == (255, 128, 0)


def test_dynamic_theme_switching() -> None:
    profile = ProfileManager.set_active(EmbeddedHiFiProfile())

    initial_bg = ProfileManager.resolve_color(ThemeColour.BACKGROUND)
    assert initial_bg == (0, 15, 30)

    # Switch theme dynamically to 'std'
    ProfileManager.switch_theme("std")
    assert profile.theme.name == "std"

    switched_bg = ProfileManager.resolve_color(ThemeColour.BACKGROUND)
    assert switched_bg == (10, 5, 5)


def test_default_component_binding_lookup() -> None:
    ProfileManager.register(EmbeddedHiFiProfile(), set_active=True)

    vu_preset = ProfileManager.get_default_visuals("VUFrame")
    assert vu_preset is not None

    bar_preset = ProfileManager.get_default_visuals("BarVisualiser")
    assert bar_preset is not None

    assert ProfileManager.get_default_visuals("NonExistentWidget") is None


def test_unregistered_profile_lookup_raises() -> None:
    with pytest.raises(KeyError):
        ProfileManager.set_active("NonExistentProfile")


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__]))