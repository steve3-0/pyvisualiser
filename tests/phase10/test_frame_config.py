"""Deterministic tests for FrameConfig's immutable configuration contract."""

from dataclasses import FrozenInstanceError

import pytest

from pyvisualiser.core.frame_config import FrameConfig


def test_default_config_is_full_scale_and_centred():
    config = FrameConfig.default()
    assert config.scalers == (1.0, 1.0)
    assert config.align == ("centre", "middle")
    assert config.padding == 0
    assert config.margin == 0


@pytest.mark.parametrize("scalers", [(0.0, 1.0), (1.0, 0.0), (-0.1, 1.0), (1.0, -0.1)])
def test_non_positive_scalers_are_rejected(scalers):
    with pytest.raises(ValueError):
        FrameConfig(scalers=scalers)


def test_negative_padding_and_margin_are_normalised_to_zero():
    config = FrameConfig(padding=-5, margin=-10)
    assert config.padding == 0
    assert config.margin == 0


def test_aspect_ratio_resolution_handles_true_numeric_and_square_modes():
    assert FrameConfig(lock_aspect=True).resolve_aspect_ratio() == 1.0
    assert FrameConfig(lock_aspect=True).resolve_aspect_ratio(16 / 9) == pytest.approx(16 / 9)
    assert FrameConfig(lock_aspect=2.35).resolve_aspect_ratio() == pytest.approx(2.35)
    assert FrameConfig(square=True).resolve_aspect_ratio() == 1.0
    assert FrameConfig().resolve_aspect_ratio() is None


def test_change_returns_a_new_config_and_preserves_original():
    original = FrameConfig(padding=4, theme="hifi")
    changed = original.change(padding=12, align=("left", "top"))

    assert changed is not original
    assert original.padding == 4
    assert original.align == ("centre", "middle")
    assert changed.padding == 12
    assert changed.align == ("left", "top")
    assert changed.theme == "hifi"


def test_config_is_frozen():
    config = FrameConfig()
    with pytest.raises(FrozenInstanceError):
        config.padding = 10
