"""Tests for profile theme resolution and ProfileManager lifecycle."""

import pytest

from pyvisualiser.core.profile import ProfileManager, VisualiserProfile
from pyvisualiser.styles.colour_palette import ThemePalette


@pytest.fixture(autouse=True)
def reset_profile_manager():
    ProfileManager.reset()
    yield
    ProfileManager.reset()


def test_profile_binds_builtin_theme_and_resolves_semantic_colour():
    profile = VisualiserProfile(name="test", active_theme_name="hifi")

    assert profile.theme.name.lower() == "hifi"
    assert profile.resolve_color("foreground") == (230, 240, 255)
    assert profile.resolve_color_float("foreground") == pytest.approx(
        (230 / 255, 240 / 255, 1.0)
    )


def test_profile_can_switch_to_a_different_builtin_theme():
    profile = VisualiserProfile(name="test", active_theme_name="hifi")
    profile.set_theme("ocean")

    assert profile.theme.name.lower() == "ocean"
    assert profile.resolve_color("background") == (0, 34, 54)


def test_profile_resolves_raw_rgb_and_rgba_tuples():
    profile = VisualiserProfile(name="test")

    assert profile.resolve_color((1, 2, 3)) == (1, 2, 3)
    assert profile.resolve_color((4, 5, 6, 255)) == (4, 5, 6)
    assert profile.resolve_color(None) == (0, 0, 0)


def test_profile_rejects_malformed_colour_values():
    profile = VisualiserProfile(name="test")

    with pytest.raises(ValueError):
        profile.resolve_color((1, 2))
    with pytest.raises(TypeError):
        profile.resolve_color(object())


def test_profile_default_visuals_support_name_and_frame_suffix_aliases():
    profile = VisualiserProfile(name="test")
    outline = object()
    background = object()
    profile.register_default("Outline", outline)
    profile.register_default("BackgroundFrame", background)

    assert profile.get_default_visuals("OutlineFrame") is outline
    assert profile.get_default_visuals("Background") is background


def test_profile_manager_registers_and_activates_profiles():
    first = VisualiserProfile(name="first")
    second = VisualiserProfile(name="second")

    ProfileManager.register(first, set_active=True)
    ProfileManager.register(second)

    assert ProfileManager.get("first") is first
    assert ProfileManager.get("second") is second
    assert ProfileManager.get_active() is first
    assert ProfileManager.set_active("second") is second
    assert ProfileManager.get_active() is second


def test_profile_manager_rejects_unknown_active_profile_name():
    with pytest.raises(KeyError):
        ProfileManager.set_active("not-registered")


def test_profile_manager_creates_default_when_no_profile_is_active():
    active = ProfileManager.get_active()
    assert isinstance(active, VisualiserProfile)
    assert active.name == "Default"
