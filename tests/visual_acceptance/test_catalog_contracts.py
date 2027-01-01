import importlib.util
from pathlib import Path


_SCREEN_PATH = Path(__file__).with_name("screens.py")
_SPEC = importlib.util.spec_from_file_location("phase10_visual_acceptance_screens", _SCREEN_PATH)
_SCREENS_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_SCREENS_MODULE)
VISUAL_ACCEPTANCE_SCREENS = _SCREENS_MODULE.VISUAL_ACCEPTANCE_SCREENS
AcceptanceScreen = _SCREENS_MODULE.AcceptanceScreen


def test_catalog_has_independent_screen_for_each_acceptance_area():
    assert len(VISUAL_ACCEPTANCE_SCREENS) == 15
    assert len({screen.__name__ for screen in VISUAL_ACCEPTANCE_SCREENS}) == 15
    assert len({screen.acceptance_id for screen in VISUAL_ACCEPTANCE_SCREENS}) == 15
    assert all(issubclass(screen, AcceptanceScreen) for screen in VISUAL_ACCEPTANCE_SCREENS)


def test_every_screen_exposes_a_nonempty_title_property_and_acceptance_id():
    for screen_cls in VISUAL_ACCEPTANCE_SCREENS:
        instance = object.__new__(screen_cls)
        assert isinstance(instance.title, str) and instance.title.strip()
        assert screen_cls.acceptance_id.startswith("VA-")
        assert screen_cls.acceptance_id in instance.title
