"""Known regression: metadata can arrive while the first screen is compiling."""
from types import SimpleNamespace

import pytest

import pyvisualiser.core.screenhandler as screenhandler


class DummyTelemetry:
    def record_frame(self, **kwargs): pass


class FakePlatform:
    def __init__(self, events, hw_platform):
        self.events = events
        self.gfx = SimpleNamespace(driver=SimpleNamespace(clear_color=None))


class MetadataDuringConstructionScreen:
    @property
    def title(self):
        return "Metadata callback during startup"
    def __init__(self, platform):
        # Simulate the asynchronous Roon callback arriving during initial
        # screen construction, before ScreenController.reload_screens has
        # finished creating its screen menu.
        platform.events.Metadata("new_track")


# @pytest.mark.xfail(
#     strict=True,
#     raises=AttributeError,
#     reason="Known startup race: screenmenu is assigned after first screen construction",
# )
def test_metadata_callback_during_first_screen_construction_is_safe(monkeypatch):
    profile = SimpleNamespace(name="RaceTest", clear_color=(0, 0, 0, 1))
    monkeypatch.setattr(screenhandler, "Platform", FakePlatform)
    monkeypatch.setattr(screenhandler, "TelemetryEngine", DummyTelemetry)
    monkeypatch.setattr(screenhandler, "ScreenSaver", None)
    monkeypatch.setattr(screenhandler.ProfileManager, "get_active", lambda: profile)
    monkeypatch.setattr(screenhandler.ProfileManager, "get_screens_override", lambda _name: None)

    screenhandler.ScreenController((MetadataDuringConstructionScreen,), hw_platform={})
