"""Pure helpers shared by the visual acceptance runner and its tests."""
from __future__ import annotations


def screen_caption(profile_name: str, screen) -> str:
    title = getattr(screen, "title", None)
    if callable(title):
        title = title()
    title = str(title or type(screen).__name__)
    return f"Profile -> [ {profile_name} ] : {title} > {type(screen).__name__}"


def build_inventory(controller, screen_classes):
    """Instantiate every selected screen through ScreenController's lazy loader.

    ScreenController intentionally caches only the active screen at startup.
    Reading controller.screens[class_name] directly is therefore incorrect.
    """
    inventory = []
    for screen_cls in screen_classes:
        name = screen_cls.__name__
        instance = controller._get_or_build_screen(name)
        if instance is None:
            raise RuntimeError(f"ScreenController could not resolve screen class {name}")
        inventory.append({
            "class": type(instance).__name__,
            "module": type(instance).__module__,
            "title": str(getattr(instance, "title", type(instance).__name__)),
            "caption": screen_caption(controller.active_profile.name, instance),
        })
    return inventory
