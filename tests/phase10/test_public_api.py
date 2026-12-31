"""Smoke tests for the supported package facade.

These tests intentionally import the real package. They therefore verify that
its declared runtime dependencies and public import graph are usable in the
active environment, but they do not initialise audio, a window or a GL context.
"""

import pyvisualiser as pv


def test_package_version_is_consistent():
    assert isinstance(pv.__version__, str)
    assert pv.__version__
    assert pv.get_version() == pv.__version__


def test_essential_public_api_symbols_are_exposed():
    expected = (
        "Frame",
        "ColFramer",
        "RowFramer",
        "FrameConfig",
        "ScreenController",
        "AudioProcessor",
        "AudioAnalyser",
        "GraphicsDriver",
        "GraphicsDriverGL",
        "GraphicsDriverPi",
        "RenderContext",
        "RenderTarget",
        "Compositor",
        "SpectrumFrame",
        "Octaviser",
        "BarStyle",
        "BackgroundStyle",
        "ProfileManager",
    )
    missing = [name for name in expected if not hasattr(pv, name)]
    assert not missing, f"Missing essential package exports: {missing}"


def test_public_api_exports_are_unique():
    exports = pv.__all__
    assert len(exports) == len(set(exports)), "__all__ contains duplicate names"
