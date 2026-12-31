"""Pure tests for display coordinate and DPI metrics (no GL context)."""

import pytest

from pyvisualiser.core.render import DisplayMetrics


def test_default_metrics_describe_reference_display():
    metrics = DisplayMetrics()
    assert metrics.logical_size == (1280, 400)
    assert metrics.physical_size == (1280, 400)
    assert metrics.aspect_ratio == pytest.approx(3.2)


def test_high_dpi_metrics_separate_logical_and_physical_dimensions():
    metrics = DisplayMetrics(logical_w=1280, logical_h=400, dpi_scale=2.0)

    assert metrics.logical_size == (1280, 400)
    assert metrics.physical_size == (2560, 800)
    assert metrics.physical_w == 2560
    assert metrics.physical_h == 800
    assert metrics.aspect_ratio == pytest.approx(3.2)


def test_physical_dimensions_round_to_nearest_integer():
    metrics = DisplayMetrics(logical_w=101, logical_h=51, dpi_scale=1.5)
    assert metrics.physical_size == (152, 76)


def test_zero_logical_height_does_not_divide_by_zero():
    metrics = DisplayMetrics(logical_w=1280, logical_h=0)
    assert metrics.aspect_ratio == 1280.0
