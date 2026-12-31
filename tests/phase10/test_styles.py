"""Contract tests for the declarative style dataclasses."""

from dataclasses import FrozenInstanceError

import pytest

from pyvisualiser.styles.styles import (
    BackgroundStyle,
    BarStyle,
    ImageStyle,
    ReflectionStyle,
    SpectrumStyle,
    VUMeterScale,
)


def test_background_style_supplies_an_effective_image_style():
    style = BackgroundStyle()
    assert isinstance(style.effective_image_style, ImageStyle)
    assert style.effective_image_style.opacity == pytest.approx(0.5)


def test_background_style_nested_default_is_not_shared_between_instances():
    first = BackgroundStyle()
    second = BackgroundStyle()

    assert first.texture_style is not second.texture_style
    assert first.texture_style == second.texture_style


def test_bar_style_populates_legacy_aliases_from_canonical_fields():
    style = BarStyle(led_h=12, led_gap=5, radius=3)

    assert style.segment_size == 12
    assert style.segment_gap == 5
    assert style.corner_radius == 3


def test_bar_style_accepts_explicit_legacy_aliases():
    style = BarStyle(led_h=12, segment_size=8, led_gap=5, segment_gap=2, radius=3, corner_radius=6)

    assert style.led_h == 12
    assert style.segment_size == 8
    assert style.led_gap == 5
    assert style.segment_gap == 2
    assert style.radius == 3
    assert style.corner_radius == 6


def test_spectrum_style_has_independent_bar_style_defaults():
    first = SpectrumStyle()
    second = SpectrumStyle()

    assert first.bar_style is not second.bar_style
    assert first.bar_style == second.bar_style


def test_style_dataclasses_are_frozen_at_the_top_level():
    style = ReflectionStyle()
    with pytest.raises(FrozenInstanceError):
        style.opacity = 0.8


def test_vumeter_scale_uses_independent_top_level_default_dictionaries():
    first = VUMeterScale()
    second = VUMeterScale()

    first.marks[0.99] = {"text": "test"}
    first.annotate["extra"] = "test"

    assert 0.99 not in second.marks
    assert "extra" not in second.annotate
