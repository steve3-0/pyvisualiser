"""
tests/api_hard/test_resolve_envelope.py
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Verification suite for Task 6.2: Frame.resolve_frame_envelope() Deep Integration.
"""

from __future__ import annotations
import sys
from typing import Any, Optional
import pytest

from pyvisualiser.core.profile import ProfileManager, VisualiserProfile
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.presets.vua_presets import VUAnalogPresets
from pyvisualiser.presets.spectrum_presets import SpectrumPresets
from pyvisualiser.presets.bar_presets import BarPresets
from pyvisualiser.visualisers.vumeters import VUFrame
from pyvisualiser.visualisers.spectrum import SpectrumFrame
from pyvisualiser.visualisers.vumeters import VUFrame

try:
    from pyvisualiser.core.framecore import Boundary
except ImportError:
    Boundary = None


class MockBoundary:
    """Mock boundary providing spatial coordinates, rect protocols, and slicing."""
    def __init__(self, x: int = 0, y: int = 0, width: int = 1280, height: int = 400) -> None:
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.w = width
        self.h = height

    def __getitem__(self, idx: int) -> int:
        return (self.x, self.y, self.width, self.height)[idx]

    def __iter__(self):
        return iter((self.x, self.y, self.width, self.height))

    def __len__(self) -> int:
        return 4

    def shrink(self, *args: Any, **kwargs: Any) -> "MockBoundary":
        return self

    def pad(self, *args: Any, **kwargs: Any) -> "MockBoundary":
        return self


def create_mock_boundary() -> Any:
    if Boundary is not None:
        try:
            return Boundary(0, 0, 1280, 400)
        except Exception:
            pass
    return MockBoundary(0, 0, 1280, 400)


class MockParent:
    """Mock container node implementing Frame parent protocols (boundary, outline, children)."""
    def __init__(self, theme: Optional[str] = "ocean") -> None:
        self.theme = theme
        self.boundary = create_mock_boundary()
        self.bounds = self.boundary
        self.config = FrameConfig(theme=theme)
        self.subframes: list[Any] = []
        self.children: list[Any] = []
        self.platform = None
        self.driver = None

    # --- Container outline hooks called by Frame.__init__ (line 562) ---
    def create_outline(self, *args: Any, **kwargs: Any) -> Any:
        """Mock outline generator for child frames."""
        return None

    def add_outline(self, *args: Any, **kwargs: Any) -> None:
        pass

    # --- Container hierarchy registration ---
    def add_subframe(self, frame: Any) -> None:
        self.subframes.append(frame)

    def add_child(self, frame: Any) -> None:
        self.children.append(frame)

    def __iadd__(self, child: Any) -> "MockParent":
        self.children.append(child)
        return self

    def __getattr__(self, name: str) -> Any:
        """Safe fallback for non-state container hooks."""
        if name.startswith("_"):
            raise AttributeError(name)
        def _noop(*args: Any, **kwargs: Any) -> Any:
            return None
        return _noop


@pytest.fixture(autouse=True)
def reset_profiles():
    ProfileManager.reset()
    yield
    ProfileManager.reset()


def test_explicit_visuals_precedence():
    """Explicit visuals must always override profile defaults and default presets."""
    parent = MockParent()
    explicit_visuals = VUAnalogPresets.RETRO_AMBER

    vu = VUFrame(parent=parent, channel=0, visuals=explicit_visuals)
    assert vu.visuals == explicit_visuals


def test_profile_default_precedence_over_builtin_preset():
    """Profile defaults must take precedence when no explicit visuals are provided."""
    profile = VisualiserProfile(
        name="CustomHiFi",
        defaults={"VUFrame": VUAnalogPresets.DARK_MINIMAL}
    )
    ProfileManager.register(profile, set_active=True)

    parent = MockParent()
    vu = VUFrame(parent=parent, channel=0)
    assert vu.visuals == VUAnalogPresets.DARK_MINIMAL


def test_builtin_preset_fallback():
    """When no explicit visuals and no profile default exists, built-in preset is used."""
    profile = VisualiserProfile(name="EmptyDefaults", defaults={})
    ProfileManager.register(profile, set_active=True)

    parent = MockParent()
    vu = VUFrame(parent=parent, channel=0)
    assert vu.visuals == VUAnalogPresets.MCINTOSH


def test_parent_theme_inheritance():
    """FrameConfig without explicit theme inherits parent's theme."""
    parent = MockParent(theme="tea")
    vu = VUFrame(parent=parent, channel=0)
    assert vu.config.theme == "tea"


def test_explicit_theme_not_overwritten():
    """Explicitly specified theme in FrameConfig must not be overwritten by parent."""
    parent = MockParent(theme="tea")
    custom_config = FrameConfig(theme="space")
    vu = VUFrame(parent=parent, channel=0, config=custom_config)
    assert vu.config.theme == "space"


def test_all_core_visualisers_resolve():
    """Validate VUFrame, SpectrumFrame, and BarVisualiser all execute resolve_frame_envelope cleanly."""
    parent = MockParent()

    vu = VUFrame(parent=parent, channel=0)
    assert vu.visuals is not None
    assert vu.ballistics is not None

    spectrum = SpectrumFrame(parent=parent, channel=0)
    assert spectrum.visuals is not None
    assert spectrum.ballistics is not None

    bar = BarVisualiser(parent=parent, channel=0)
    assert bar.visuals is not None
    assert bar.ballistics is not None


if __name__ == "__main__":
    sys.exit(pytest.main([__file__]))