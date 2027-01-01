from types import SimpleNamespace

from tools.visual_acceptance_support import build_inventory, screen_caption


class FakeScreen:
    title = "Diagnostic title"


class FakeController:
    active_profile = SimpleNamespace(name="VisualAcceptance")
    def __init__(self):
        self.screens = {"FirstScreen": FakeScreen()}
        self.built = []
    def _get_or_build_screen(self, name):
        self.built.append(name)
        if name not in self.screens:
            self.screens[name] = FakeScreen()
        return self.screens[name]


class FirstScreen:
    pass


class SecondScreen:
    pass


def test_inventory_uses_lazy_controller_loader_not_cache_assumption():
    controller = FakeController()
    inventory = build_inventory(controller, (FirstScreen, SecondScreen))
    assert [item["class"] for item in inventory] == ["FakeScreen", "FakeScreen"]
    assert controller.built == ["FirstScreen", "SecondScreen"]
    assert len(controller.screens) == 2


def test_caption_contains_profile_title_and_python_class_name():
    screen = FakeScreen()
    caption = screen_caption("VisualAcceptance", screen)
    assert "VisualAcceptance" in caption
    assert "Diagnostic title" in caption
    assert "FakeScreen" in caption


def test_inventory_fails_clearly_if_controller_cannot_resolve_a_class():
    class BrokenController(FakeController):
        def _get_or_build_screen(self, name):
            return None
    try:
        build_inventory(BrokenController(), (SecondScreen,))
    except RuntimeError as exc:
        assert "SecondScreen" in str(exc)
    else:
        raise AssertionError("Expected an explicit inventory error")
