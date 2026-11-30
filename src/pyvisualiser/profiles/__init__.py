"""pyvisualiser standard profiles."""

from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.profiles.embedded_hifi import EmbeddedHiFiProfile
from pyvisualiser.profiles.desktop_widget import DesktopWidgetProfile
from pyvisualiser.profiles.headless_test import HeadlessTestProfile


def register_standard_profiles() -> None:
    """Register all standard built-in profiles into the ProfileManager."""
    ProfileManager.register(EmbeddedHiFiProfile(), set_active=True)
    ProfileManager.register(DesktopWidgetProfile(), set_active=False)
    ProfileManager.register(HeadlessTestProfile(), set_active=False)


# Auto-register on import
register_standard_profiles()

__all__ = [
    "EmbeddedHiFiProfile",
    "DesktopWidgetProfile",
    "HeadlessTestProfile",
    "register_standard_profiles",
]