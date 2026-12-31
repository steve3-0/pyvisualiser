"""Integration contracts for nested immutable style/configuration patches."""

from pyvisualiser.core.framecore import merge_dataclass
from pyvisualiser.styles.styles import BarStyle, SpectrumStyle


def test_nested_style_patch_changes_only_explicit_values():
    base = SpectrumStyle(
        barw_min=3,
        barw_max=40,
        bar_style=BarStyle(led_h=8, led_gap=4, radius=2),
    )
    patch = SpectrumStyle(
        barw_min=3,
        barw_max=60,
        flip=False,
        bar_style=BarStyle(led_h=12, led_gap=4, radius=2),
        ballistics=base.ballistics,
        colour_mode=base.colour_mode,
    )

    merged = merge_dataclass(base, patch)

    assert merged is not base
    assert merged.barw_min == 3
    assert merged.barw_max == 60
    assert merged.bar_style.led_h == 12
    assert merged.bar_style.led_gap == 4
    assert merged.bar_style.radius == 2
    assert base.barw_max == 40
    assert base.bar_style.led_h == 8


def test_merge_with_missing_base_or_patch_is_defined():
    style = BarStyle(led_h=9)
    assert merge_dataclass(None, style) is style
    assert merge_dataclass(style, None) is style
