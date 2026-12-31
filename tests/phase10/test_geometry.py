"""Deterministic geometry and coordinate-space contract tests."""

import pytest

from pyvisualiser.core.framecore import Geometry


def test_scaled_geometry_stays_inside_parent_bounds():
    geometry = Geometry(
        bounds=(0, 0, 299, 99),
        screen_wh=(300, 100),
        scalers=(0.5, 1.0),
        align=("left", "bottom"),
    )

    assert geometry.wh == [150, 100]
    assert geometry.a >= 0 and geometry.b >= 0
    assert geometry.c < geometry.boundswh[0]
    assert geometry.d < geometry.boundswh[1]


def test_nonzero_parent_origin_is_preserved_in_normalised_coordinates():
    geometry = Geometry(
        bounds=(20, 30, 219, 129),
        screen_wh=(320, 200),
        scalers=(1.0, 1.0),
        align=("left", "bottom"),
    )

    assert geometry.norm() == [20, 30, 219, 129]


def test_aspect_lock_fits_inside_parent_without_exceeding_bounds():
    geometry = Geometry(
        bounds=(0, 0, 399, 199),
        screen_wh=(400, 200),
        scalers=(1.0, 1.0),
        lock_aspect=1.0,
    )

    assert geometry.w == pytest.approx(geometry.h, abs=1)
    assert geometry.w <= geometry.boundswh[0]
    assert geometry.h <= geometry.boundswh[1]


def test_content_rect_insets_margin_outline_and_padding():
    geometry = Geometry(
        bounds=(0, 0, 199, 99),
        screen_wh=(200, 100),
        scalers=(1.0, 1.0),
        align=("left", "bottom"),
        margin=2,
        outline_w=3,
        padding=4,
    )

    x, y, width, height = geometry.abs_rect()
    assert x == 9
    assert width == 182
    assert height == 82


def test_move_ab_preserves_current_width_and_height():
    geometry = Geometry(
        bounds=(0, 0, 199, 99),
        screen_wh=(200, 100),
        scalers=(0.5, 0.5),
        align=("left", "bottom"),
    )
    original_size = geometry.wh

    geometry.move_ab((10, 5))

    assert geometry.xy == (10, 5)
    assert geometry.wh == original_size
